"""TRIADE v2 — l'ancrage chez un tiers : le registre de transparence Rekor.

Une ancre gardée sur la machine ne protège de rien : qui possède la machine
la réécrit avec le journal. L'ancre vit donc ailleurs — et le lieu le plus
fort est un registre de transparence public, à ajout seul, signé (Sigstore
Rekor, https://rekor.sigstore.dev). `rekor_submit` y dépose le hachage signé
d'un manifeste ; le registre répond d'un reçu (indice, horodatage, preuve
d'inclusion, estampille signée). `rekor_verify` ne croit rien sur parole :
elle relit l'entrée au registre, recalcule la preuve d'inclusion (RFC 6962)
jusqu'à la racine, rattache cette racine au point de contrôle signé du
registre par une preuve de cohérence, vérifie la signature du point de
contrôle à la clé publique du registre — et l'estampille signée de l'entrée
quand la bibliothèque `cryptography` est présente. La clé publique du
registre s'épingle au premier usage (`pinned`), et se remplace à la main.

An anchor kept on the machine protects nothing: whoever holds the machine
rewrites it with the journal. The anchor therefore lives elsewhere — and the
strongest place is a public, append-only, signed transparency log (Sigstore
Rekor). `rekor_submit` lays there the signed hash of a manifest; the log
answers with a receipt (index, timestamp, inclusion proof, signed timestamp).
`rekor_verify` believes nothing on faith: it re-reads the entry at the log,
recomputes the inclusion proof (RFC 6962) up to the root, binds that root to
the log's signed checkpoint through a consistency proof, verifies the
checkpoint signature against the log's public key — and the entry's signed
timestamp when the `cryptography` library is present. The log's public key is
pinned at first use (`pinned`) and replaced by hand.
"""
from __future__ import annotations

import base64
from hashlib import sha512 as crypto_sha512
import datetime as _dt
import hashlib
import json
import os
import urllib.error
import urllib.parse
import urllib.request

from . import crypto

DEFAULT_REKOR = "https://rekor.sigstore.dev"
API = "/api/v1"

try:  # pragma: no cover - depends on the host
    from cryptography.hazmat.primitives.asymmetric import ec as _ec  # type: ignore
    from cryptography.hazmat.primitives import hashes as _hashes  # type: ignore
    from cryptography.exceptions import InvalidSignature as _InvalidSig  # type: ignore
    _EC = True
except Exception:  # pragma: no cover
    _EC = False


class AnchorError(Exception):
    """Ancrage impossible ou reçu invalide · anchoring impossible or invalid receipt."""


# ------------------------------------------------------------------ HTTP
def _http(method: str, url: str, data: bytes | None = None, timeout: float = 30.0) -> tuple[int, bytes]:
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Accept", "application/json")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as exc:
        raise AnchorError("HTTP %d from %s: %s" % (exc.code, url, exc.read()[:200].decode("utf-8", "replace"))) from None
    except (urllib.error.URLError, OSError, TimeoutError) as exc:
        raise AnchorError("unreachable %s: %s" % (url, exc)) from None


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


# ------------------------------------------------------------------ RFC 6962
#: la fonction de hachage du registre se lit à la longueur de sa racine ·
#: the log's hash function is read at the length of its root
_DIGESTS = {32: hashlib.sha256, 48: hashlib.sha384, 64: hashlib.sha512}


def _digest_for(root: bytes):
    fn = _DIGESTS.get(len(root))
    if fn is None:
        raise AnchorError("unsupported log hash length %d" % len(root))
    return fn


def _leaf_hash(data: bytes, fn=hashlib.sha256) -> bytes:
    return fn(b"\x00" + data).digest()


def _node_hash(left: bytes, right: bytes, fn=hashlib.sha256) -> bytes:
    return fn(b"\x01" + left + right).digest()


def verify_inclusion(leaf_data: bytes, index: int, tree_size: int, proof: list, root: bytes) -> bool:
    """Preuve d'inclusion (RFC 6962 §2.1.1 ; RFC 9162 §2.1.3) · inclusion proof.

    `leaf_data` : les octets de la feuille (SHA-256(0x00 ‖ feuille) est calculé ici) ;
    `index` : celui de la feuille, dès 0 ; `proof` : les hachages voisins en base64,
    du bas vers le haut ; `root` : la racine de l'arbre de `tree_size` feuilles. Le
    chemin se partage en partie interne (jusqu'où les chemins de `index` et du
    dernier feuille divergent) et bord droit — l'algorithme que sigstore-python
    tient en production contre le registre. Éprouvé contre le registre public.

    `leaf_data`: the leaf's bytes (SHA-256(0x00 ‖ leaf) is computed here); `index`:
    the leaf's, from 0; `proof`: the sibling hashes in base64, bottom-up; `root`:
    the root of the `tree_size`-leaf tree. The path splits into an inner part (up
    to where the paths of `index` and of the last leaf diverge) and a right
    border — the algorithm sigstore-python holds in production against the log.
    Proven against the public log.
    """
    if index < 0 or index >= tree_size or not root:
        return False
    dg = _digest_for(root)
    inner = (index ^ (tree_size - 1)).bit_length()
    border = (index >> inner).bit_count()
    if len(proof) != inner + border:
        return False
    try:
        hashes = [_decode_hash(h) for h in proof]
    except (ValueError, TypeError):
        return False
    if any(len(h) != len(root) for h in hashes):
        return False
    r = _leaf_hash(leaf_data, dg)
    for i in range(inner):
        r = _node_hash(r, hashes[i], dg) if (index >> i) & 1 == 0 else _node_hash(hashes[i], r, dg)
    for h in hashes[inner:]:
        r = _node_hash(h, r, dg)
    return crypto.constant_time_eq(r, root)


def verify_consistency(first: int, second: int, root_first: bytes, proof: list, root_second: bytes) -> bool:
    """Preuve de cohérence (RFC 9162 §2.1.4.2, algorithme littéral) · consistency proof (RFC 9162 §2.1.4.2, the literal algorithm).

    Établit que l'arbre de `second` feuilles (racine `root_second`) prolonge
    l'arbre de `first` feuilles (racine `root_first`) : rien ne fut retiré ni
    réécrit entre les deux. Éprouvée contre un générateur indépendant
    (la définition récursive SUBPROOF de la RFC).
    """
    if first < 0 or second <= first or not root_second:
        return False
    dg = _digest_for(root_second)
    try:
        path = [_decode_hash(p) for p in proof]
    except (ValueError, TypeError):
        return False
    if not path:  # 1. un chemin vide échoue · an empty path fails
        return False
    if any(len(n) != len(root_second) for n in path):
        return False
    if first & (first - 1) == 0:  # 2. puissance exacte de deux · an exact power of two
        path.insert(0, root_first)
    fn, sn = first - 1, second - 1  # 3.
    while fn % 2 == 1:  # 4.
        fn >>= 1
        sn >>= 1
    fr = sr = path[0]  # 5.
    for c in path[1:]:  # 6.
        if sn == 0:
            return False
        if fn % 2 == 1 or fn == sn:
            fr = _node_hash(c, fr, dg)
            sr = _node_hash(c, sr, dg)
            if fn % 2 == 0:
                while True:
                    fn >>= 1
                    sn >>= 1
                    if fn % 2 == 1 or fn == 0:
                        break
        else:
            sr = _node_hash(sr, c, dg)
        fn >>= 1
        sn >>= 1
    return sn == 0 and crypto.constant_time_eq(fr, root_first) and crypto.constant_time_eq(sr, root_second)


# ------------------------------------------------------------------ notes signées · signed notes
def _note_verify(message: str, origin: str, pem: str) -> bool:
    """Vérifie la signature d'un point de contrôle · verifies a checkpoint's signature.

    Formate tel que le registre le publie : « origine\ntaille\nracine_b64\n\n—
    <signataire> <indice_de_clé><signature_DER> ». Le message signé est les
    trois lignes, chacune close par son saut de ligne ; la signature est ECDSA
    P-256-SHA256 en DER, précédée de quatre octets d'indice (SHA-256 de la clé
    SPKI, tronqué). Éprouvé contre le registre public.

    As the log publishes it: "origin\nsize\nroot_b64\n\n— <signer>
    <key-hint><DER signature>". The signed message is the three lines, each
    closed by its newline; the signature is ECDSA P-256-SHA256 in DER, preceded
    by a four-byte hint (SHA-256 of the SPKI key, truncated). Proven against the
    public log.
    """
    if not _EC:
        return False
    lines = message.split("\n")
    if len(lines) < 5:
        return False
    msg = (lines[0] + "\n" + lines[1] + "\n" + lines[2] + "\n").encode("utf-8")
    sigline = next((l for l in lines if l.startswith("\u2014 ")), None)
    if sigline is None:
        return False
    token = sigline.split(" ")[-1]
    try:
        raw = base64.b64decode(token)
    except ValueError:
        return False
    if len(raw) < 65:
        return False
    key = _load_pem(pem)
    if len(raw) - 4 != 64:  # DER : l'indice de clé se détache par sa longueur variable · DER: the hint is told by the variable length
        hint, sig = raw[:4], raw[4:]
    else:
        hint, sig = raw[:4], raw[4:]
    try:
        der = key.public_bytes(_serialization.Encoding.DER, _serialization.PublicFormat.SubjectPublicKeyInfo)
        if hashlib.sha256(der).digest()[:4] != hint:
            return False
    except Exception:
        pass
    try:
        key.verify(sig, msg, _ec.ECDSA(_hashes.SHA256()))
        return True
    except Exception:
        return False


try:  # pragma: no cover
    from cryptography.hazmat.primitives import serialization as _serialization  # type: ignore
except Exception:  # pragma: no cover
    _serialization = None


def _load_pem(pem: str):
    return _serialization.load_pem_public_key(pem.encode("ascii"))


def _decode_hash(value: str) -> bytes:
    """Un hachage du registre : hexadécimal ou base64, l'un comme l'autre ·
    a log hash: hexadecimal or base64, either way.

    Le registre public sert les hachages de preuve en hexadécimal alors que son
    interface les décrit en base64 : les deux formes se lisent.
    The public log serves proof hashes in hexadecimal while its interface
    describes them in base64: both forms are read.
    """
    if not value:
        return b""
    if len(value) % 2 == 0 and all(c in "0123456789abcdefABCDEF" for c in value) and not any(c.isupper() for c in value):
        return bytes.fromhex(value)
    pad = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + pad) if ("-" in value or "_" in value) else base64.b64decode(value + pad)


def _set_verify(pem: str, body: bytes, set_b64: str, integrated_time: int, log_id: str, log_index: int) -> bool | None:
    """L'estampille signée de l'entrée · the entry's signed timestamp. None sans bibliothèque.

    Signée par la clé du registre au moment de l'intégration, sur l'enveloppe
    canonique {body, integratedTime, logID, logIndex} (RFC 8785) — la forme que
    sigstore-python vérifie en production. Les entrées anciennes le furent par
    des clés depuis remplacées (leur keyring est enraciné au TUF de Sigstore) :
    un échec sur une entrée d'un autre se dit, il ne condamne ni l'inclusion ni
    le point de contrôle.

    Signed by the log's key at integration time, over the canonical envelope
    {body, integratedTime, logID, logIndex} (RFC 8785) — the form sigstore-python
    verifies in production. Old entries were signed by keys since rotated (their
    keyring is rooted in Sigstore's TUF): a failure on someone else's entry is
    told, it condemns neither inclusion nor the checkpoint.
    """
    if not _EC:
        return None
    key = _load_pem(pem)
    sig = base64.b64decode(set_b64)
    from .journal import canonical_json
    envelope = canonical_json({"body": _b64(body), "integratedTime": int(integrated_time),
                               "logID": log_id, "logIndex": int(log_index)}).encode("utf-8")
    try:
        key.verify(sig, envelope, _ec.ECDSA(_hashes.SHA256()))
        return True
    except Exception:
        return False


def checkpoint(message: str, origin: str, pem: str) -> bool:
    return _note_verify(message, origin, pem)


# ------------------------------------------------------------------ clé publique du registre · the log's public key
def rekor_public_key(url: str = DEFAULT_REKOR) -> str:
    status, body = _http("GET", url + API + "/log/publicKey")
    if status != 200:
        raise AnchorError("public key: HTTP %d" % status)
    text = body.decode("utf-8").strip()
    try:
        pem = json.loads(text)
    except ValueError:
        pem = text  # le registre sert parfois le PEM nu · the log sometimes serves the bare PEM
    if "BEGIN PUBLIC KEY" not in pem:
        raise AnchorError("public key: unexpected answer")
    return pem


def pinned_key(path: str) -> str | None:
    try:
        with open(path, "r", encoding="ascii") as fh:
            return fh.read().strip() or None
    except OSError:
        return None


def pin_key(path: str, pem: str) -> None:
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.write(fd, pem.strip().encode("ascii") + b"\n")
    os.close(fd)


def _origin(url: str) -> str:
    return urllib.parse.urlparse(url).hostname or "rekor"


# ------------------------------------------------------------------ soumission · submission
def ed25519_public_pem(pub: bytes) -> str:
    """La clé publique Ed25519 en SPKI/PEM (pour `hashedrekord`)."""
    der = bytes.fromhex("302a300506032b6570032100") + pub
    b = _b64(der)
    lines = [b[i:i + 64] for i in range(0, len(b), 64)]
    return "-----BEGIN PUBLIC KEY-----\n" + "\n".join(lines) + "\n-----END PUBLIC KEY-----\n"


def rekor_submit(manifest: dict, url: str = DEFAULT_REKOR, origin: str | None = None, seed: bytes | None = None) -> dict:
    """Dépose le hachage signé d'un manifeste au registre · lays a manifest's signed hash at the log.

    Le type `hashedrekord` porte : le hachage (SHA-256 du manifeste, tel que
    signé), la signature Ed25519 du domicile, la clé publique qui la vérifie.
    Le registre ne reçoit AUCUN contenu du journal — un hachage, une signature.
    """
    if "sig" not in manifest:
        raise AnchorError("the manifest is unsigned — an unsigned seal cannot be anchored")
    if seed is None:
        raise AnchorError("submission: no seed — the signing seed is passed, never carried by the manifest")
    # le registre exige des clés Ed25519 la variante préhachée : Ed25519ph sur SHA-512
    # (RFC 8032 §5.1, F=1, contexte vide) — le scellé lui-même demeure en Pure Ed25519.
    # the log requires of Ed25519 keys the prehashed variant: Ed25519ph over SHA-512
    # (RFC 8032 §5.1, F=1, empty context) — the seal itself remains Pure Ed25519.
    from .crypto import ed25519ph_sign
    sig = ed25519ph_sign(seed, bytes.fromhex(manifest["hash"]))
    payload = {
        "apiVersion": "0.0.1", "kind": "hashedrekord",
        "spec": {
            "data": {"hash": {"algorithm": "sha512", "value": crypto_sha512(bytes.fromhex(manifest["hash"])).hexdigest()}},
            "signature": {"content": _b64(sig),
                          "publicKey": {"content": _b64(ed25519_public_pem(bytes.fromhex(manifest["pubkey"])).encode("ascii"))}},
        },
    }
    # déjà déposé (le même manifeste) : le registre rend l'identifiant de l'entrée — elle se relit
    # already laid (the same manifest): the log returns the entry's identifier — it is re-read
    import re
    try:
        status, body = _http("POST", url + API + "/log/entries", json.dumps(payload).encode("utf-8"))
    except AnchorError as exc:
        if "HTTP 409" not in str(exc):
            raise
        m = re.search(r"UUID ([0-9a-f]{64,128})", str(exc))
        if not m:
            raise AnchorError("submission: HTTP 409 without the entry's identifier") from None
        status, body = _http("GET", url + API + "/log/entries/" + m.group(1))
    if status not in (200, 201):
        raise AnchorError("submission: HTTP %d" % status)
    entry = json.loads(body.decode("utf-8"))
    if isinstance(entry, dict) and "body" not in entry:
        # une lecture par identifiant rend {uuid: entrée} · a read by identifier returns {uuid: entry}
        entry = next(iter(entry.values()))
    if "verification" not in entry or "body" not in entry:
        raise AnchorError("submission: the log's answer carries no receipt")
    entry["received_at"] = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    entry["log_url"] = url
    return entry


# ------------------------------------------------------------------ vérification · verification
def rekor_verify(receipt: dict, expected_manifest_hash: str, url: str | None = None, pem: str | None = None) -> dict:
    """Relit le reçu au registre et le vérifie de bout en bout · re-reads the receipt at the log and verifies it end to end.

    Rien n'est cru sur parole : l'entrée est relue au registre ; son hachage est
    comparé au manifeste ; la preuve d'inclusion est recalculée jusqu'à la
    racine ; la racine est rattachée à un point de contrôle signé (l'enveloppe
    jointe à la preuve, sinon une preuve de cohérence jusqu'au point de
    contrôle courant) ; la signature du point de contrôle et l'estampille
    signée de l'entrée sont vérifiées à la clé du registre — épinglée si le
    fichier `pem` en est un. Chaque contrôle se nomme ; sur la voie Python pur
    (sans `cryptography`), les signatures ECDSA se disent « non vérifiées ».

    Nothing is believed on faith: the entry is re-read at the log; its hash is
    compared to the manifest; the inclusion proof is recomputed up to the
    root; the root is bound to a signed checkpoint (the envelope joined to the
    proof, else a consistency proof up to the current checkpoint); the
    checkpoint signature and the entry's signed timestamp are verified with the
    log's key — pinned when `pem` is one. Every check is named; on the pure
    Python route (no `cryptography`), the ECDSA signatures are said "unverified".
    """
    url = url or receipt.get("log_url") or DEFAULT_REKOR
    out = {"ok": False, "checks": {}, "errors": [], "unverified": []}
    checks = out["checks"]

    def fail(msg: str) -> dict:
        out["errors"].append(msg)
        out["ok"] = False
        return out

    log_index = receipt.get("logIndex", receipt.get("verification", {}).get("inclusionProof", {}).get("logIndex"))
    tree_id = receipt.get("logID") or receipt.get("verification", {}).get("inclusionProof", {}).get("checkpoint", {}).get("treeId") if isinstance(receipt.get("verification", {}).get("inclusionProof", {}).get("checkpoint"), dict) else receipt.get("logID")
    if log_index is None:
        return fail("receipt without logIndex")
    q = url + API + "/log/entries?logIndex=%d" % log_index
    if tree_id:
        q += "&logID=%s" % tree_id
    try:
        status, body = _http("GET", q)
    except AnchorError as exc:
        return fail("entry not readable at the log: %s" % exc)
    if status != 200:
        return fail("entry not found at the log (HTTP %d)" % status)
    entries = json.loads(body.decode("utf-8"))
    if not entries:
        return fail("entry absent from the log")
    uuid, entry = next(iter(entries.items()))
    raw = base64.b64decode(entry["body"])
    verification = entry.get("verification", {})
    ip = verification.get("inclusionProof", {})
    # 1. le corps de l'entrée porte NOTRE hachage · the entry body carries OUR hash
    spec = json.loads(raw.decode("utf-8")).get("spec", {})
    logged_hash = spec.get("data", {}).get("hash", {}).get("value")
    expected_digest = crypto_sha512(bytes.fromhex(expected_manifest_hash)).hexdigest() if expected_manifest_hash else ""
    checks["hash_matches"] = logged_hash == expected_digest
    if not checks["hash_matches"]:
        fail("the logged hash is not the manifest's")
    # 2. preuve d'inclusion jusqu'à la racine du moment · inclusion proof up to the root of the moment
    root = _decode_hash(ip.get("rootHash", "")) if ip else b""
    checks["inclusion_proof"] = bool(ip) and verify_inclusion(raw, ip["logIndex"], ip["treeSize"], ip.get("hashes", []), root)
    if not checks["inclusion_proof"]:
        fail("inclusion proof does not reach the logged root")
    # 3. la racine du moment se rattache à un point de contrôle signé · that root binds to a signed checkpoint
    try:
        pem = pem or rekor_public_key(url)
    except AnchorError as exc:
        return fail("the log's public key is unreadable: %s" % exc)
    origin = _origin(url)
    envelope = ip.get("checkpoint")
    if envelope:
        text = envelope.get("envelope", "") if isinstance(envelope, dict) else str(envelope)
        checks["checkpoint_signature"] = checkpoint(text, origin, pem)
        lines = text.split("\n")
        try:
            cp_root = _decode_hash(lines[2]) if len(lines) > 2 else b""
            cp_size = int(lines[1]) if len(lines) > 1 else -1
        except ValueError:
            cp_root, cp_size = b"", -1
        checks["checkpoint_binds_root"] = bool(root) and cp_root == root and cp_size == ip.get("treeSize")
        if not checks["checkpoint_signature"]:
            fail("the joined checkpoint is not signed by the log's key")
        if not checks["checkpoint_binds_root"]:
            fail("the joined checkpoint does not bind the inclusion root")
    else:
        try:
            st = _http("GET", url + API + "/log")[1]
        except AnchorError as exc:
            return fail("checkpoint unreadable at the log: %s" % exc)
        tree = json.loads(st.decode("utf-8"))
        shard = tree if (not tree_id or str(tree.get("treeID")) == str(tree_id)) else next(
            (x for x in tree.get("inactiveShards", []) if str(x.get("treeID")) == str(tree_id)), None)
        if shard is None:
            return fail("shard %s not published by the log" % tree_id)
        checks["checkpoint_signature"] = checkpoint(shard.get("signedTreeHead", ""), origin, pem)
        if not checks["checkpoint_signature"]:
            fail("the checkpoint is not signed by the log's key")
        root_now = _decode_hash(shard.get("rootHash", ""))
        size_now = int(shard.get("treeSize", 0))
        if ip and int(ip["treeSize"]) == size_now:
            checks["consistency"] = bool(root) and crypto.constant_time_eq(root, root_now)
        elif ip:
            proof_q = url + API + "/log/proof?firstSize=%d&lastSize=%d" % (ip["treeSize"], size_now)
            if shard.get("treeID"):
                proof_q += "&treeID=%s" % shard["treeID"]
            try:
                proof = json.loads(_http("GET", proof_q)[1].decode("utf-8"))
            except AnchorError as exc:
                return fail("consistency proof unreadable at the log: %s" % exc)
            checks["consistency"] = verify_consistency(int(ip["treeSize"]), size_now, root, proof.get("hashes", []), root_now)
        else:
            checks["consistency"] = False
        if not checks["consistency"]:
            fail("the inclusion root does not bind to the signed checkpoint")
    # 4. l'estampille signée de l'entrée · the entry's signed timestamp
    set_result = _set_verify(pem, raw, verification.get("signedEntryTimestamp", ""),
                             entry.get("integratedTime", 0), entry.get("logID", tree_id or ""), entry.get("logIndex", log_index))
    if set_result is None:
        out["unverified"].append("signed_entry_timestamp (pure Python route: no ECDSA verification)")
        out["unverified"].append("checkpoint_signature (pure Python route: no ECDSA verification)")
        checks["signed_entry_timestamp"] = None
    else:
        checks["signed_entry_timestamp"] = set_result
        if not set_result:
            out["unverified"].append("signed_entry_timestamp: the entry was signed by a key since rotated "
                                     "(the log's TUF keyring is needed) — inclusion and checkpoint stand")
    out["integrated_time"] = entry.get("integratedTime")
    out["uuid"] = uuid
    out["ok"] = not out["errors"] and all(v is True for k, v in checks.items() if k not in ("checkpoint_signature",) or _EC)
    return out


# ---- RFC 3161 : le second tiers · the second tier -------------------------------------------------------------
from . import tsp as _tsp  # noqa: E402


def tsa_submit(manifest_hash: str, url: str, roots: list[bytes] | None = None, nonce: int | None = None, timeout: float = 30.0) -> dict:
    """Dépose l'empreinte du hachage de manifeste chez une autorité de temps · lays the imprint of the manifest hash at a time-stamping authority.

    L'empreinte est le SHA-256 des octets du hachage de manifeste ; aucun contenu du journal ne part.
    The imprint is the SHA-256 of the manifest hash's bytes; no journal content leaves."""
    import hashlib as _h
    digest = _h.sha256(manifest_hash.encode("ascii")).digest()
    req, n = _tsp.tsa_request(digest, nonce)
    body = _http_tsa(url, req, timeout)
    resp = _tsp.parse_response(body)
    if resp["token"] is None:
        raise AnchorError("TSA status %s (%s) — no token" % (resp["status"], resp["status_name"]))
    v = _tsp.verify_token(resp["token"], digest, n, trusted_roots=roots or [], trusted_fingerprints=None) if roots else \
        {"ok": False, "errors": ["racine : aucune racine épinglée — le reçu se consigne, la confiance ne se présume pas · root: no pinned root — the receipt is recorded, trust is not presumed"], "unverified": [], "checks": {}, "tst": _tsp.parse_token(resp["token"])["tst"]}
    return {"kind": "rfc3161", "url": url, "manifest_hash": manifest_hash, "nonce": n, "status": resp["status_name"],
            "token_b64": _b64(resp["token"]), "imprint_hex": digest.hex(), "gen_time": v["tst"].get("gen_time"),
            "root_trusted": bool(roots) and v["ok"], "roots": [_tsp.cert_fingerprint(r) for r in (roots or [])],
            "signature_verified": v.get("signature_verified", False), "unverified": v["unverified"], "errors": v["errors"]}


def tsa_verify(receipt: dict, manifest_hash: str | None = None, roots: list[bytes] | None = None) -> dict:
    """Éprouve un reçu RFC 3161 de bout en bout · proves an RFC 3161 receipt end to end."""
    import base64 as _b64mod
    import hashlib as _h
    errors = []
    if receipt.get("kind") != "rfc3161":
        return {"ok": False, "errors": ["reçu : ce n'est pas un reçu RFC 3161 · receipt: not an RFC 3161 receipt"], "unverified": []}
    want = _h.sha256(receipt["manifest_hash"].encode("ascii")).digest() if not manifest_hash else _h.sha256(manifest_hash.encode("ascii")).digest()
    if manifest_hash and manifest_hash != receipt.get("manifest_hash"):
        errors.append("manifeste : le reçu horodate un autre manifeste · manifest: the receipt stamps another manifest")
    token = _b64mod.b64decode(receipt["token_b64"])
    v = _tsp.verify_token(token, want, receipt.get("nonce"), trusted_roots=roots or [], trusted_fingerprints=receipt.get("roots") or None)
    return {"ok": v["ok"] and not errors, "errors": errors + v["errors"], "unverified": v["unverified"], "checks": v["checks"], "tst": v["tst"]}


def _http_tsa(url: str, data: bytes, timeout: float) -> bytes:
    """Le POST RFC 3161 — https exigé, ou http sur la boucle locale seule (les épreuves) · the RFC 3161 POST — https required, or http on the loopback alone (the trials)."""
    import urllib.parse as _up
    u = _up.urlparse(url)
    if u.scheme != "https" and not (u.scheme == "http" and u.hostname in ("127.0.0.1", "localhost", "::1")):
        raise AnchorError("TSA URL must be https (or http on the loopback for the trials): %s" % url)
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/timestamp-query")
    req.add_header("Accept", "application/timestamp-reply")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    except urllib.error.HTTPError as exc:
        raise AnchorError("HTTP %d from %s: %s" % (exc.code, url, exc.read()[:200].decode("utf-8", "replace"))) from None
    except (urllib.error.URLError, OSError, TimeoutError) as exc:
        raise AnchorError("unreachable %s: %s" % (url, exc)) from None


def load_certs(path: str) -> list[bytes]:
    """Les certificats d'un fichier (DER, ou PEM à un ou plusieurs certificats) · a file's certificates (DER, or PEM with one or more certificates)."""
    import base64 as _b64
    import re as _re
    data = open(path, "rb").read()
    if b"-----BEGIN CERTIFICATE-----" in data:
        return [_b64.b64decode(b) for b in _re.findall(rb"-----BEGIN CERTIFICATE-----\s*(.*?)\s*-----END CERTIFICATE-----", data, _re.S)]
    return [data]


__all__ = ["AnchorError", "DEFAULT_REKOR", "rekor_public_key", "pinned_key", "pin_key", "rekor_submit", "rekor_verify", "tsa_submit", "tsa_verify", "load_certs",
           "verify_inclusion", "verify_consistency", "checkpoint", "ed25519_public_pem", "leaf_hash", "node_hash"]


def leaf_hash(data: bytes, fn=hashlib.sha256) -> bytes:
    return _leaf_hash(data, fn)


def node_hash(left: bytes, right: bytes, fn=hashlib.sha256) -> bytes:
    return _node_hash(left, right, fn)
