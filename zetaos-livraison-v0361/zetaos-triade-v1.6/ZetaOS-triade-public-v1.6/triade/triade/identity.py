"""La continuité d'identité — clef longue durée, déclaration de rotation pré-signée, séquestre à seuil · identity continuity — long-lived key, pre-signed rotation statement, threshold escrow.

FR — Trois gestes, aucun ne sortant la graine du domicile :
  1. LA DÉCLARATION DE ROTATION. La clef d'identité signe, de son vivant, un énoncé canonique : le projet, la clef
     (from), sa successeur si elle est déjà connue (to, sinon null), la date, la règle — « une clef n'est remplacée
     que par une clef nommée dans une déclaration signée par elle et ancrée chez un tiers ». L'énoncé est ancré au
     registre et chez l'autorité de temps comme un manifeste (`anchor.rekor_submit`, `anchor.tsa_submit`) : un tiers
     vérifie la signature avec la clef publique AUCUNE SECRETE, puis l'ancre.
  2. LE SÉQUESTRE À SEUIL. La graine (32 octets) est partagée en n morceaux par le schéma de Shamir sur GF(2^8),
     octet à octet ; k morceaux reconstruisent la graine, k−1 ne révèlent rien. Les morceaux partent en des lieux
     distincts ; aucun ne vit dans le domicile.
  3. LA RÉVOCATION. `revoke` écrit la déclaration de rotation signée (to = successeur) sous `keys/ROTATION` et
     l'entrée `identity.rotation` au journal ; `status` la relit. Un tiers vérifie la chaîne : déclaration signée par
     l'ancienne clef, ancrée, nommant la nouvelle — et la nouvelle clef signe un domicile dont la clef publiée est
     bien celle-là.
EN — Three steps, none taking the seed out of the home:
  1. THE ROTATION STATEMENT. The identity key signs, while it lives, a canonical statement: the project, the key
     (from), its successor when already known (to, else null), the date, the rule — "a key is replaced only by a key
     named in a statement it signed and anchored at a third party". The statement is anchored at the log and the time
     authority like a manifest; a third party verifies the signature with the PUBLIC key — no secret — then the anchor.
  2. THE THRESHOLD ESCROW. The seed (32 bytes) is split into n shares by Shamir's scheme over GF(2^8), byte by byte;
     k shares rebuild the seed, k−1 reveal nothing. The shares leave for distinct places; none lives in the home.
  3. THE REVOCATION. `revoke` writes the signed rotation statement (to = successor) under `keys/ROTATION` and the
     journal entry `identity.rotation`; `status` reads it back. A third party verifies the chain: statement signed by
     the former key, anchored, naming the new one — and the new key signs a home whose published key is that one.
"""
import datetime
import json
import os
import re
import secrets as _secrets

from . import crypto
from .journal import canonical_json, Journal, JournalError

DOMAIN = b"triale-rotation-v1\x00"
RULE = {"fr": "une clef n'est remplacée que par une clef nommée dans une déclaration signée par elle et ancrée chez un tiers",
        "en": "a key is replaced only by a key named in a statement it signed and anchored at a third party"}


class IdentityError(Exception):
    pass


# ------------------------------------------------------------------ la déclaration · the statement
def make_statement(project: str, from_pub: bytes, to_pub: bytes | None, issued: str | None = None) -> dict:
    issued = issued or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"_type": "triale-rotation-statement/v1", "project": project, "from": from_pub.hex(), "to": to_pub.hex() if to_pub else None,
            "issued": issued, "rule": RULE["fr"], "rule_en": RULE["en"]}


def sign_statement(statement: dict, seed: bytes) -> dict:
    from_pub = crypto.ed25519_publickey(seed)
    if statement["from"] != from_pub.hex():
        raise IdentityError("statement: the signing seed is not the key named as 'from' · la graine qui signe n'est pas la clef dite « from »")
    doc = dict(statement)
    sig = crypto.ed25519_sign(seed, DOMAIN + canonical_json(doc).encode("utf-8")).hex()
    doc["signature"] = {"algorithm": "Ed25519", "domain": "triale-rotation-v1", "public_key": from_pub.hex(), "value": sig}
    return doc


def statement_hash(doc: dict) -> str:
    """L'empreinte de l'énoncé signé (sans la signature), celle qu'ancre le registre · the signed statement's fingerprint (without the signature), the one the log anchors."""
    return crypto.sha256(DOMAIN + canonical_json({k: v for k, v in doc.items() if k != "signature"}).encode("utf-8")).hex()


def verify_statement(doc: dict, expected_from: str | None = None) -> dict:
    """Vérifie une déclaration sans aucun secret · verifies a statement with no secret at all."""
    errors = []
    if doc.get("_type") != "triale-rotation-statement/v1":
        errors.append("type: not a rotation statement · n'est pas une déclaration de rotation")
    sig = doc.get("signature") if isinstance(doc.get("signature"), dict) else {}
    body = {k: v for k, v in doc.items() if k != "signature"}
    try:
        pub = bytes.fromhex(doc.get("from", ""))
        ok = crypto.ed25519_verify(pub, DOMAIN + canonical_json(body).encode("utf-8"), bytes.fromhex(sig.get("value", "")))
    except (ValueError, TypeError) as exc:
        ok, errors = False, errors + ["signature: malformed · mal formée (%s)" % exc]
    if not ok:
        errors.append("signature: does not hold for the key named as 'from' · ne tient pas pour la clef dite « from »")
    if sig.get("public_key") and sig.get("public_key") != doc.get("from"):
        errors.append("signature: names another key than 'from' · nomme une autre clef que « from »")
    if expected_from and doc.get("from") != expected_from:
        errors.append("from: not the expected key · n'est pas la clef attendue (%s)" % expected_from)
    if doc.get("to") is not None and not re.fullmatch(r"[0-9a-f]{64}", str(doc.get("to"))):
        errors.append("to: malformed public key · clef publique mal formée")
    return {"ok": not errors, "errors": errors, "from": doc.get("from"), "to": doc.get("to"), "issued": doc.get("issued"), "hash": statement_hash(doc)}


# ------------------------------------------------------------------ le séquestre de Shamir · Shamir's escrow
# tables de Galois GF(2^8), polynôme 0x11B (celui de AES) · Galois tables GF(2^8), polynomial 0x11B (AES's)
# (2 n'est pas générateur pour ce polynôme ; 3 l'est) · (2 is no generator for this polynomial; 3 is)
_EXP = [0] * 510
_LOG = [0] * 256
_x = 1
for _i in range(255):
    _EXP[_i] = _x
    _LOG[_x] = _i
    _x = (_x ^ ((_x << 1) ^ (0x11B if _x & 0x80 else 0))) & 0xFF   # multiplier par 3 · multiply by 3
for _i in range(255, 510):
    _EXP[_i] = _EXP[_i - 255]


def _mul(a: int, b: int) -> int:
    return 0 if a == 0 or b == 0 else _EXP[_LOG[a] + _LOG[b]]


def _div(a: int, b: int) -> int:
    return 0 if a == 0 else _EXP[(_LOG[a] - _LOG[b]) % 255]


def _poly_at(coeffs: list[int], x: int) -> int:
    y = 0
    for c in reversed(coeffs):
        y = _mul(y, x) ^ c
    return y


def escrow(seed: bytes, n: int = 3, k: int = 2, rng=None) -> list[str]:
    """Partage la graine en n morceaux, k nécessaires · splits the seed into n shares, k needed."""
    if not 1 < k <= n <= 255:
        raise IdentityError("escrow: 1 < k <= n <= 255 required · il faut 1 < k <= n <= 255")
    if len(seed) != 32:
        raise IdentityError("escrow: the seed must be 32 bytes · la graine doit faire 32 octets")
    rng = rng or _secrets.token_bytes
    shares = [bytearray() for _ in range(n)]
    for b in seed:
        coeffs = [b] + list(rng(k - 1))
        for i in range(1, n + 1):
            shares[i - 1].append(_poly_at(coeffs, i))
    return ["TRIADE-ESCROW-1; k=%d; n=%d; i=%d; s=%s" % (k, n, i + 1, bytes(s).hex()) for i, s in enumerate(shares)]


def parse_share(text: str) -> dict:
    m = re.fullmatch(r"\s*TRIADE-ESCROW-1; k=(\d+); n=(\d+); i=(\d+); s=([0-9a-f]{64})\s*", text)
    if not m:
        raise IdentityError("escrow: malformed share · morceau mal formé")
    k, n, i = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if not (1 < k <= n <= 255 and 1 <= i <= n):
        raise IdentityError("escrow: inconsistent share · morceau incohérent")
    return {"k": k, "n": n, "i": i, "s": bytes.fromhex(m.group(4))}


def reconstruct(shares: list) -> bytes:
    """Reconstruit la graine de k morceaux ; k−1 morceaux lèvent une erreur · rebuilds the seed from k shares; k−1 shares raise."""
    parsed = [parse_share(s) if isinstance(s, str) else s for s in shares]
    if not parsed:
        raise IdentityError("escrow: no share · aucun morceau")
    k, n = parsed[0]["k"], parsed[0]["n"]
    if any(p["k"] != k or p["n"] != n for p in parsed) or len({p["i"] for p in parsed}) != len(parsed):
        raise IdentityError("escrow: shares of different escrows · morceaux de séquestres distincts")
    if len(parsed) < k:
        raise IdentityError("escrow: %d share(s), %d needed · %d morceau(x), %d requis" % (len(parsed), k, len(parsed), k))
    parsed = parsed[:k]
    seed = bytearray(32)
    for b in range(32):
        # interpolation de Lagrange en x = 0 · Lagrange interpolation at x = 0
        acc = 0
        for j, pj in enumerate(parsed):
            num, den = 1, 1
            for m, pm in enumerate(parsed):
                if m == j:
                    continue
                num = _mul(num, pm["i"])
                den = _mul(den, pj["i"] ^ pm["i"])
            acc ^= _mul(pj["s"][b], _div(num, den))
        seed[b] = acc
    return bytes(seed)


# ------------------------------------------------------------------ le domicile · the home
ROTATION_FILE = "ROTATION"


def write_rotation(home: str, doc: dict, journal: Journal | None = None) -> str:
    """Écrit la déclaration de rotation sous keys/ROTATION (0600) et, si un journal est donné, l'entrée `identity.rotation` · writes the rotation statement under keys/ROTATION (0600) and, given a journal, the entry `identity.rotation`."""
    path = os.path.join(home, "keys", ROTATION_FILE)
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    Journal._write_private(path, (json.dumps(doc, indent=1, sort_keys=True) + "\n").encode("utf-8"))
    if journal is not None:
        journal.append("identity.rotation", {"from": doc["from"], "to": doc.get("to"), "issued": doc.get("issued"), "hash": statement_hash(doc)}, stream="system")
    return path


def read_rotation(home: str) -> dict | None:
    path = os.path.join(home, "keys", ROTATION_FILE)
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def status(home: str) -> dict:
    """La posture d'identité d'un domicile, lue sans secret · a home's identity posture, read without a secret."""
    j = Journal(home)
    pub = j.public_key()
    rot = read_rotation(home)
    out = {"home": os.path.abspath(home), "public_key": pub.hex() if pub else None, "signing_key_present": j.has_private_key(),
           "rotated": rot is not None, "rotation": verify_statement(rot, pub.hex() if (rot and pub) else None) if rot else None}
    return out


# ------------------------------------------------------------------ les entrées du journal · the journal entries
# La liaison identité/scellement vit dans le journal, jamais dans un champ du manifeste (format 2 intact) ·
# The identity/sealing binding lives in the journal, never in a manifest field (format 2 intact)
ENTRY_DOMAIN = b"triale-identity-entry-v1\x00"
GENESIS, AUTHORIZATION, ROTATION, REVOCATION = "identity.genesis", "identity.authorization", "identity.rotation", "identity.revocation"
SCHEMA = 1


def _signed(seed: bytes, payload: dict) -> dict:
    """Signe la charge utile canonique avec la graine donnée ; la clef signataire se nomme dans l'entrée · signs the canonical payload with the given seed; the signing key names itself in the entry."""
    pub = crypto.ed25519_publickey(seed).hex()
    body = {"schema": SCHEMA, **payload, "signed_by": pub}
    body["sig"] = crypto.ed25519_sign(seed, ENTRY_DOMAIN + canonical_json(body).encode("utf-8")).hex()
    return body


def _check_signed(entry: dict) -> list[str]:
    """Les fautes d'une entrée d'identité : signature, clef, schéma · the faults of an identity entry: signature, key, schema."""
    errors = []
    if entry.get("schema") != SCHEMA:
        errors.append("schema: unknown · inconnu (%r)" % entry.get("schema"))
    body = {k: v for k, v in entry.items() if k != "sig"}
    try:
        ok = crypto.ed25519_verify(bytes.fromhex(entry.get("signed_by", "")), ENTRY_DOMAIN + canonical_json(body).encode("utf-8"), bytes.fromhex(entry.get("sig", "")))
    except (ValueError, TypeError) as exc:
        ok = False
        errors.append("signature: malformed · mal formée (%s)" % exc)
    if not ok:
        errors.append("signature: does not hold for signed_by · ne tient pas pour signed_by")
    return errors


def genesis_payload(seal_pub: bytes, issued: str | None = None) -> dict:
    return {"seal_pub": seal_pub.hex(), "issued": issued or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "rule": "the sealing key signs the manifests; the identity key signs the identity entries; at genesis they are one key"}


def authorization_payload(statement_hash: str, log_index: int | None, tsa_time: str | None, issued: str | None = None) -> dict:
    return {"statement_hash": statement_hash, "log_index": log_index, "time_authority": tsa_time,
            "issued": issued or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "rule": "this key may be replaced only by a key named in the statement of this hash, which this key signed and anchored"}


def rotation_payload(new_pub: bytes, reason: str, authorization_hash: str | None, issued: str | None = None) -> dict:
    return {"new_pub": new_pub.hex(), "reason": reason, "authorization": authorization_hash,
            "issued": issued or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}


def revocation_payload(reason: str, issued: str | None = None) -> dict:
    return {"reason": reason, "issued": issued or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}


def append_genesis(journal: Journal) -> dict:
    journal._load_keys()
    entry = _signed(journal._seed, genesis_payload(journal.public_key()))
    e = journal.append(GENESIS, entry, stream="system")
    return {"seq": e.seq, **entry}


def append_authorization(journal: Journal, statement_hash: str, log_index: int | None, tsa_time: str | None) -> dict:
    journal._load_keys()
    entry = _signed(journal._seed, authorization_payload(statement_hash, log_index, tsa_time))
    e = journal.append(AUTHORIZATION, entry, stream="system")
    return {"seq": e.seq, **entry}


def append_rotation(journal: Journal, old_seed: bytes, new_pub: bytes, reason: str, authorization_hash: str | None) -> dict:
    """La rotation : signée par l'ANCIENNE clef, référence l'autorisation · the rotation: signed by the OLD key, references the authorization."""
    entry = _signed(old_seed, rotation_payload(new_pub, reason, authorization_hash))
    e = journal.append(ROTATION, entry, stream="system")
    return {"seq": e.seq, **entry}


def append_revocation(journal: Journal, seed: bytes, reason: str) -> dict:
    entry = _signed(seed, revocation_payload(reason))
    e = journal.append(REVOCATION, entry, stream="system")
    return {"seq": e.seq, **entry}


def entry_hash(entry: dict) -> str:
    return crypto.sha256(ENTRY_DOMAIN + canonical_json({k: v for k, v in entry.items() if k != "sig"}).encode("utf-8")).hex()


def continuity(home: str) -> dict:
    """Le verdict de continuité d'identité d'un journal, lu sans secret · a journal's identity-continuity verdict, read without a secret.

    FR — `linked` : chaque rotation est signée par la clef d'identité courante et précédée d'une autorisation qu'elle a signée ;
    `unlinked` : une rotation sans autorisation préalable (ou signée par une autre clef) — nommée, jamais tue ;
    `revoked` : la clef courante s'est révoquée ; `none` : aucune entrée d'identité (journal d'avant la règle).
    EN — `linked`: every rotation is signed by the current identity key and preceded by an authorization it signed;
    `unlinked`: a rotation without prior authorization (or signed by another key) — named, never silenced;
    `revoked`: the current key revoked itself; `none`: no identity entry (a journal from before the rule)."""
    j = Journal(home)
    current = None
    authorized: set[str] = set()          # les empreintes d'autorisations signées par la clef courante · authorization hashes signed by the current key
    errors, trail, verdict = [], [], "none"
    for e in j.iter_entries():
        if e["type"] not in (GENESIS, AUTHORIZATION, ROTATION, REVOCATION):
            continue
        p = e["payload"]
        faults = []
        if not isinstance(p, dict):   # une charge utile qui n'est pas un objet : faute nommée, jamais un effondrement · a payload that is not an object: a named fault, never a collapse
            faults.append("payload: not an object · n'est pas un objet")
            p = {}
        faults += [f for f in _check_signed(p) if not f.startswith("schema")]
        signer = p.get("signed_by")
        if e["type"] == GENESIS:
            if current is not None:
                faults.append("genesis: a second genesis · un second genesis")
            current = signer
            trail.append({"seq": e["seq"], "type": e["type"], "key": signer, "faults": faults})
            if verdict == "none":
                verdict = "linked"
        elif e["type"] == AUTHORIZATION:
            if current is not None and signer != current:
                faults.append("authorization: signed by another key than the current identity · signée par une autre clef que l'identité courante")
            else:
                authorized.add(entry_hash(p))
            trail.append({"seq": e["seq"], "type": e["type"], "key": signer, "faults": faults})
        elif e["type"] == ROTATION:
            new_pub = p.get("new_pub")
            if current is not None and signer != current:
                faults.append("rotation: signed by another key than the current identity · signée par une autre clef que l'identité courante")
            if current is None:
                faults.append("rotation: no identity precedes it · aucune identité ne la précède")
            if p.get("authorization") not in authorized:
                faults.append("rotation: no prior authorization signed by the rotating key — named UNLINKED · aucune autorisation préalable signée par la clef qui tourne — dite NON LIÉE")
                verdict = "unlinked"
            trail.append({"seq": e["seq"], "type": e["type"], "key": signer, "new_key": new_pub, "authorization": p.get("authorization"), "faults": faults})
            current = new_pub
            authorized = set()
        elif e["type"] == REVOCATION:
            if current is not None and signer != current:
                faults.append("revocation: signed by another key than the current identity · signée par une autre clef que l'identité courante")
            trail.append({"seq": e["seq"], "type": e["type"], "key": signer, "faults": faults})
            if not faults:
                verdict = "revoked"
                current = None
                authorized = set()
        errors += ["seq %d: %s" % (e["seq"], f) for f in faults]
    return {"verdict": "unlinked" if errors else verdict, "identity": current, "trail": trail, "errors": errors,
            "journal_verified": j.verify().ok, "public_key": (j.public_key() or b"").hex() or None}


# ------------------------------------------------------------------ la comparaison des ancres · comparing the anchors
def compare_homes(homes: list[str]) -> dict:
    """Compare des domiciles qui se réclament d'une même identité : une seule chaîne de manifestes, ou l'équivocation nommée ·
    compares homes claiming one identity: one manifest chain, or equivocation named.

    FR — Deux journaux signés par la même clef d'identité doivent être l'un le début de l'autre : au premier manifeste qui diffère
    à la même position, il y a équivocation — deux histoires sous une même signature. Si un reçu (registre ou autorité de temps)
    ancre l'un des manifestes divergents, l'équivocation est prouvable à un tiers. Une autorité de temps prouve l'existence à un
    instant, jamais l'unicité : ce contrôle la cherche.
    EN — Two journals signed by one identity key must each be the beginning of the other: at the first manifest that differs at
    the same position, there is equivocation — two histories under one signature. When a receipt (log or time authority) anchors
    one of the divergent manifests, the equivocation is provable to a third party. A time authority proves existence at an
    instant, never uniqueness: this check looks for it."""
    states = []
    for h in homes:
        present = os.path.isdir(os.path.join(h, "journal"))
        j = Journal(h) if present else None
        ms = j._read_manifests() if present else []
        states.append({"home": h, "public_key": ((j.public_key() or b"").hex() or None) if present else None,
                       "head": list(j.head()) if present else [0, "0" * 64],
                       "manifests": [{"seg": m.get("seg"), "hash": m.get("hash")} for m in ms]})
    pubs = {s["public_key"] for s in states}
    out: dict = {"verdict": None, "homes": [{k: s[k] for k in ("home", "public_key", "head")} for s in states]}
    if None in pubs or len(pubs) != 1:
        out["verdict"] = "different-identities"
        return out
    seqs = [[m["hash"] for m in s["manifests"]] for s in states]
    n = min(len(q) for q in seqs)
    i = 0
    while i < n and len({q[i] for q in seqs}) == 1:
        i += 1
    out["common_manifests"] = i
    if i >= n:
        out["verdict"] = "consistent"
        if n == 0:
            out["note"] = "no sealed manifest to compare · aucun manifeste scellé à comparer"
        return out
    divergent = {q[i] for q in seqs if len(q) > i}
    receipts = []
    for s in states:
        for kind in ("rekor", "tsa"):
            d = os.path.join(s["home"], "anchors", kind)
            for name in (sorted(os.listdir(d)) if os.path.isdir(d) else []):
                if not name.endswith(".json"):
                    continue
                try:
                    with open(os.path.join(d, name), encoding="utf-8") as fh:
                        r = json.load(fh)
                except (OSError, ValueError):
                    continue
                if isinstance(r, dict) and r.get("manifest_hash") in divergent:
                    receipts.append({"home": s["home"], "kind": kind, "file": name, "manifest_hash": r.get("manifest_hash")})
    out["verdict"] = "equivocation"
    out["divergence"] = {"position": i, "manifests": [{"home": s["home"], "seg": s["manifests"][i]["seg"], "hash": s["manifests"][i]["hash"]} for s in states if len(s["manifests"]) > i]}
    out["anchored"] = bool(receipts)
    out["receipts"] = receipts
    return out


# ------------------------------------------------------------------ le domicile durable · the durable home
EPHEMERAL_PREFIXES = ("/tmp/", "/var/tmp/", "/dev/shm/", "/run/", "/run/user/", "/proc/", "/sys/")


def home_durability(home: str) -> dict:
    """Un domicile sous un chemin éphémère ou recyclé se nomme — jamais tu · a home under an ephemeral or recycled path is named — never hidden."""
    p = os.path.realpath(os.path.abspath(home))
    for prefix in EPHEMERAL_PREFIXES:
        if p == prefix.rstrip("/") or p.startswith(prefix):
            return {"durable": False, "why": "under %s — a temporary or memory-backed place, lost at reboot or recycle · sous %s — lieu temporaire ou en mémoire, perdu au redémarrage ou au recyclage" % (prefix, prefix)}
    parent = p
    while not os.path.exists(parent):
        parent = os.path.dirname(parent)
    try:
        st = os.statvfs(parent)
        kind = "tmpfs or memory · tmpfs ou mémoire" if st.f_blocks and (os.path.ismount(parent) and _is_tmpfs(parent)) else "a mounted filesystem · un système de fichiers monté" if os.path.ismount(parent) else "the root filesystem · le système de fichiers racine"
    except OSError as exc:
        kind = "unknown · inconnu (%s)" % exc
    return {"durable": True, "why": kind, "resolved": p}


def _is_tmpfs(path: str) -> bool:
    try:
        with open("/proc/mounts", encoding="utf-8") as fh:
            for line in fh:
                parts = line.split()
                if len(parts) > 2 and parts[1] == path and parts[2] in ("tmpfs", "ramfs", "devtmpfs"):
                    return True
    except OSError:
        pass
    return False
