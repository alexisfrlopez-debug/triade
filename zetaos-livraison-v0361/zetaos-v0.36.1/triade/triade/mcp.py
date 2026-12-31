"""TRIADE v2 — le serveur `triade-mcp` : le journal exposé aux agents IA, en lecture seule.

    python3 -m triade.mcp --home DOMICILE [--lang fr|en] [--backend auto|python|cryptography]

Le serveur parle le Model Context Protocol sur ses flux standard (stdio) : une
requête JSON-RPC 2.0 par ligne, une réponse par ligne ; la sortie standard ne
porte qu'elle · one JSON-RPC 2.0 request per line, one response per line;
standard output carries nothing else.

DEUX ÈRES, UN SERVEUR · TWO ERAS, ONE SERVER
  - moderne (révision 2026-07-28 et suivantes) : le protocole est sans état —
    chaque requête porte sa version et les capacités du client dans `params._meta`
    (`io.modelcontextprotocol/protocolVersion`, `io.modelcontextprotocol/clientCapabilities`),
    la découverte passe par `server/discover`, chaque résultat porte `resultType` ;
  - héritée (révisions 2024-11-05 à 2025-11-25) : la poignée de main `initialize`,
    puis `notifications/initialized`, `ping`, `tools/list`, `tools/call`.
Une requête qui porte les métadonnées modernes est servie sans état ; une
requête `initialize` fait basculer le processus vers l'ère héritée pour les
requêtes qui ne portent pas ces métadonnées.

LECTURE SEULE, SANS CLÉ · READ-ONLY, KEYLESS
Le serveur ne tient **aucune clé** : il n'ouvre jamais la graine de signature
(`keys/identity.seed`), ni l'enveloppe des sessions (`keys/kek.*`), ni les clés
voilées des sessions (`keys/sessions/*.wrapped`) ; sous le domicile, il ne lit
que le journal (`journal/`), la clé publique (`keys/identity.pub`) et les reçus
d'ancrage (`anchors/`). Il n'écrit **aucun fichier, nulle part** : tout ouvert en
écriture, toute mutation (création, renommage, retrait, chmod…) est refusée et
nommée. Un journal à la queue coupée (écriture interrompue) se dit, ne se répare
pas — la réparation appartient à `triade` (le porteur du domicile). La clé
publique attendue peut être donnée par l'appelant (`expected_pubkey`) : une
vérification n'est jamais liée à la seule parole du domicile.

The server speaks the Model Context Protocol over its standard streams (stdio).
It holds **no key**: it never opens the signing seed, the sessions' envelope or
their wrapped keys; under the home it reads only the journal, the public key
and the anchoring receipts. It writes **no file, anywhere**: any write open,
any mutation is refused and named. A torn journal is told, never repaired —
repair belongs to `triade`, the home's holder.
"""
from __future__ import annotations

import argparse
import builtins
import io
import json
import os
import re
import sys
from typing import Any, Callable

from . import __version__, crypto
from .anchor import AnchorError, DEFAULT_REKOR, pinned_key, rekor_verify, tsa_verify
from .i18n import detect_lang, t
from .journal import FORMAT_VERSION, Journal, JournalError

MCP_NAME = "triade-mcp"
MCP_VERSION = "0.1.0"
SERVER_VERSION = __version__

MODERN = "2026-07-28"                      # l'ère moderne · the modern era
LEGACY = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
SUPPORTED = [MODERN] + list(LEGACY)
META_VERSION = "io.modelcontextprotocol/protocolVersion"
META_CLIENT_CAPS = "io.modelcontextprotocol/clientCapabilities"
META_SERVER_INFO = "io.modelcontextprotocol/serverInfo"

PARSE_ERROR, INVALID_REQUEST, METHOD_NOT_FOUND, INVALID_PARAMS, INTERNAL_ERROR = -32700, -32600, -32601, -32602, -32603
UNSUPPORTED_PROTOCOL_VERSION = -32022

MAX_LINE = 16 * 1024 * 1024                # une requête n'excède pas 16 Mio · a request never exceeds 16 MiB
MAX_ENTRIES = 1000                         # au plus mille entrées relues par appel · at most 1000 entries re-read per call
MAX_OUTPUT = 8 * 1024 * 1024               # au plus 8 Mio d'entrées par réponse · at most 8 MiB of entries per response

HEX64 = re.compile(r"^[0-9a-f]{64}$")
SID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
# ce que le serveur lit sous le domicile — rien d'autre · what the server reads under the home — nothing else
READABLE = re.compile(r"^(journal/(FORMAT|manifests\.jl|seg-\d{8}\.jl)|keys/identity\.pub"
                      r"|anchors/rekor(/[\w.-]+\.json)?|anchors/tsa(/[\w.-]+\.json)?|anchors/rekor\.pem)$")
WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
MUTATIONS = ("remove", "unlink", "rename", "replace", "mkdir", "makedirs", "rmdir", "truncate", "ftruncate",
             "chmod", "fchmod", "chown", "fchown", "utime", "link", "symlink", "mknod", "setxattr", "removexattr",
             "system", "posix_spawn", "spawn", "spawnv", "spawnve", "execv", "execve", "execvp", "execvpe")


class ReadOnlyError(Exception):
    """Le serveur est en lecture seule · the server is read-only."""


# ---------------------------------------------------------------------------------------------- la garde
class Guard:
    """La garde de lecture seule : aucun fichier ne s'ouvre en écriture, aucune mutation ne
    passe, et sous le domicile seuls les fichiers lisibles s'ouvrent. Posée pour la vie du
    serveur ; les épreuves la posent et la retirent.

    The read-only guard: no file opens for writing, no mutation passes, and under
    the home only the readable files open. Laid for the server's life; the trials
    lay and lift it."""

    def __init__(self, home: str):
        self.home = os.path.abspath(home)
        self.opened: list[str] = []
        self._saved: dict[str, Any] = {}

    def _check(self, path: Any, writing: bool) -> None:
        if isinstance(path, int) or path is None:
            return
        p = os.path.abspath(os.fsdecode(path) if isinstance(path, bytes) else os.fspath(path))
        if writing:
            raise ReadOnlyError("the server is read-only: refusing to write %s" % p)
        if p == self.home or p.startswith(self.home + os.sep):
            rel = os.path.relpath(p, self.home)
            if not READABLE.match(rel):
                raise ReadOnlyError("the server holds no key and reads the journal only: refusing %s" % rel)
            self.opened.append(rel)

    def __enter__(self) -> "Guard":
        real_open = builtins.open

        def guarded_open(file, mode="r", *a, **k):
            self._check(file, any(c in mode for c in "wax+"))
            return real_open(file, mode, *a, **k)

        real_os_open = os.open

        def guarded_os_open(path, flags, *a, **k):
            self._check(path, bool(flags & WRITE_FLAGS))
            return real_os_open(path, flags, *a, **k)

        def mutator(name):
            def refused(*a, **k):
                raise ReadOnlyError("the server is read-only: os.%s is refused" % name)
            refused.__name__ = name
            return refused

        self._saved = {"open": builtins.open, "io.open": io.open, "os.open": os.open}
        builtins.open = guarded_open
        io.open = guarded_open
        os.open = guarded_os_open
        for name in MUTATIONS:
            self._saved["os." + name] = getattr(os, name, None)
            if hasattr(os, name):
                setattr(os, name, mutator(name))
        return self

    def __exit__(self, *exc) -> None:
        builtins.open = self._saved["open"]
        io.open = self._saved["io.open"]
        os.open = self._saved["os.open"]
        for name in MUTATIONS:
            key = "os." + name
            if self._saved.get(key) is not None:
                setattr(os, name, self._saved[key])


class ReadOnlyJournal(Journal):
    """Le journal vu du serveur : jamais créé, jamais verrouillé, jamais réparé ; la clé
    publique seule est lue — la graine de signature n'est jamais ouverte.

    The journal as the server sees it: never created, never locked, never repaired;
    the public key alone is read — the signing seed is never opened."""

    def __init__(self, home: str):
        self.home = os.path.abspath(home)
        self.jdir = os.path.join(self.home, "journal")
        self.kdir = os.path.join(self.home, "keys")
        self._manifests_path = os.path.join(self.jdir, "manifests.jl")
        self._format_path = os.path.join(self.jdir, "FORMAT")
        self.max_entries, self.max_bytes, self.fsync, self.sign, self.lock_timeout = 0, 0, "never", False, 0.0
        self._lock_fd = None
        self._pubkey = None
        self._seed = None            # jamais · never
        self._manifests = None
        self._active = None
        self._active_count = self._active_bytes = 0
        self._base_seq = 0
        self._last_hash = "0" * 64
        self.on_torn = None
        if not os.path.isdir(self.jdir) or not os.path.exists(self._format_path):
            raise JournalError("no TRIADE format-%d journal at %s" % (FORMAT_VERSION, self.jdir))

    def _load_keys(self) -> None:
        if self._pubkey is not None:
            return
        pub_path = os.path.join(self.kdir, "identity.pub")
        if os.path.exists(pub_path):
            with open(pub_path, "rb") as fh:
                self._pubkey = fh.read(32)

    def _refuse(self, *a, **k):
        raise ReadOnlyError("the server is read-only: the journal is never written, sealed or repaired here")

    lock = unlock = _refuse
    append = seal = ensure_identity = _refuse
    _write_format_marker = _recover_torn_tail = _refuse


# ---------------------------------------------------------------------------------------------- les outils
def _hex64(value, name: str) -> str:
    if not isinstance(value, str) or not HEX64.match(value):
        raise ValueError("%s must be 64 lowercase hex characters" % name)
    return value


def _pos_int(value, name: str, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError("%s must be an integer >= %d" % (name, minimum))
    return value

def _keys(args: dict, allowed: tuple) -> None:
    extra = sorted(set(args) - set(allowed))
    if extra:
        raise ValueError("unknown argument(s) %s — accepted: %s" % (", ".join(extra), ", ".join(allowed)))


def _log_url_ok(url: Any) -> bool:
    """https partout ; http seulement en boucle locale (un registre local d'épreuve) · https
    everywhere; http on loopback only (a local trial log)."""
    import urllib.parse
    if not isinstance(url, str):
        return False
    u = urllib.parse.urlsplit(url)
    if u.scheme == "https" and u.hostname:
        return True
    return u.scheme == "http" and u.hostname in ("127.0.0.1", "localhost", "::1")


def tool_journal_verify(j: ReadOnlyJournal, args: dict) -> dict:
    """Vérifie tout : chaîne, segments scellés, manifestes, signatures, ancre externe."""
    _keys(args, ("anchor", "expected_pubkey"))
    anchor = None
    if args.get("anchor") is not None:
        a = args["anchor"]
        if not isinstance(a, dict):
            raise ValueError("anchor must be an object {head_seq, head_hash, last_manifest_hash?}")
        _keys(a, ("head_seq", "head_hash", "last_manifest_hash"))
        anchor = (_pos_int(a.get("head_seq"), "anchor.head_seq"), _hex64(a.get("head_hash"), "anchor.head_hash"))
    pub = bytes.fromhex(_hex64(args["expected_pubkey"], "expected_pubkey")) if args.get("expected_pubkey") is not None else None
    against_manifest = args["anchor"].get("last_manifest_hash") if anchor else None
    if against_manifest is not None:
        _hex64(against_manifest, "anchor.last_manifest_hash")
    rep = j.verify(against_head=anchor, against_manifest=against_manifest, expected_pubkey=pub)
    out = rep.as_dict()
    out["public_key"] = (j.public_key() or b"").hex() or None
    out["pinned_public_key"] = pub.hex() if pub else None
    return out


def tool_journal_status(j: ReadOnlyJournal, args: dict) -> dict:
    """L'état à publier hors de la machine : tête, dernier manifeste, clé publique, vérifié."""
    _keys(args, ())
    a = j.anchor()
    a["format"] = j.format_version()
    rdir = os.path.join(j.home, "anchors", "rekor")
    a["log_receipts"] = len([n for n in os.listdir(rdir) if n.endswith(".json")]) if os.path.isdir(rdir) else 0
    return a


def tool_journal_read(j: ReadOnlyJournal, args: dict) -> dict:
    """Relit les entrées du journal, dans l'ordre de la chaîne — les charges utiles des
    sessions IA y sont scellées (chiffrées) : rien n'y paraît en clair."""
    _keys(args, ("since_seq", "limit", "stream", "type"))
    since = _pos_int(args.get("since_seq", 0), "since_seq")
    limit = _pos_int(args.get("limit", 100), "limit", 1)
    limit = min(limit, MAX_ENTRIES)
    stream, typ = args.get("stream"), args.get("type")
    for name, v in (("stream", stream), ("type", typ)):
        if v is not None and (not isinstance(v, str) or not v or len(v) > 128):
            raise ValueError("%s must be a non-empty string of at most 128 characters" % name)
    out, size, next_seq, truncated = [], 0, None, False
    try:
        for obj in j.read(since):
            if stream is not None and obj["stream"] != stream:
                continue
            if typ is not None and obj["type"] != typ:
                continue
            out.append(obj)
            size += len(json.dumps(obj, ensure_ascii=False))
            next_seq = obj["seq"] + 1
            if len(out) >= limit or size >= MAX_OUTPUT:
                truncated = True
                break
    except JournalError as exc:
        raise ValueError("the journal could not be read to its end (%s) — a torn write is suspected; "
                         "the holder repairs it with 'triade'; journal_verify names it" % exc)
    head_seq, head_hash = j.head()
    return {"entries": out, "count": len(out), "next_seq": next_seq, "truncated": truncated,
            "head_seq": head_seq, "head_hash": head_hash}


def tool_entry_proof(j: ReadOnlyJournal, args: dict) -> dict:
    """La preuve d'inclusion d'UNE entrée : l'entrée, son chemin de Merkle, le manifeste
    signé de son segment — de quoi vérifier un acte sans livrer le journal."""
    _keys(args, ("seq",))
    return j.proof(_pos_int(args.get("seq"), "seq", 1))


def tool_verify_proof(j: ReadOnlyJournal | None, args: dict) -> dict:
    """Vérifie une preuve d'inclusion contre une clé publique attendue — calcul seul, aucun
    fichier n'est lu."""
    _keys(args, ("proof", "expected_pubkey"))
    proof = args.get("proof")
    if not isinstance(proof, dict):
        raise ValueError("proof must be the object returned by entry_proof")
    for k in ("entry", "merkle_path", "manifest"):
        if k not in proof:
            raise ValueError("proof is missing '%s'" % k)
    pub = bytes.fromhex(_hex64(args.get("expected_pubkey"), "expected_pubkey"))
    try:
        rep = Journal.verify_proof(proof, pub)
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("proof is malformed: %s" % exc)
    out = rep.as_dict()
    out["expected_pubkey"] = pub.hex()
    return out


def tool_session_status(j: ReadOnlyJournal, args: dict) -> dict:
    """Le squelette vérifiable d'une session IA, lu au journal : actes, tours, points de
    reprise, destruction et son certificat — jamais le clair, jamais une clé."""
    _keys(args, ("sid",))
    sid = args.get("sid")
    if not isinstance(sid, str) or not SID.match(sid):
        raise ValueError("sid must be 1–64 characters among letters, digits, '-' and '_'")
    rec: dict[str, Any] = {"sid": sid, "exists": False}
    try:
        for obj in j.read():
            if obj["stream"] != "ai:" + sid:
                continue
            rec["exists"] = True
            rec.setdefault("first_seq", obj["seq"])
            rec["last_seq"] = obj["seq"]
            kind = obj["type"]
            if kind == "session.created":
                rec["created_at"] = obj["ts"]
                rec["title_sealed"] = True
            elif kind == "session.turn":
                rec["turns"] = rec.get("turns", 0) + 1
            elif kind == "session.checkpoint":
                rec["checkpoints"] = rec.get("checkpoints", 0) + 1
                rec["last_checkpoint_seq"] = obj["seq"]
            elif kind == "session.key.destroyed":
                rec["key"] = "destroyed"
                rec["destroyed_at"] = obj["ts"]
                rec["destroyed_seq"] = obj["seq"]
                rec["erasure_certificate"] = obj["payload"]
    except JournalError as exc:
        raise ValueError("the journal could not be read to its end (%s) — a torn write is suspected" % exc)
    rec.setdefault("key", "absent" if rec["exists"] else None)
    rec["head_seq"], rec["head_hash"] = j.head()
    rec["journal_verified"] = j.verify().ok
    return rec


def tool_verify_log_receipt(j: ReadOnlyJournal, args: dict) -> dict:
    """Éprouve un reçu du journal de transparence (Rekor) de bout en bout : l'entrée est
    relue au registre, sa preuve d'inclusion recalculée, le point de contrôle et
    l'estampille signée vérifiés — lecture seule au registre, rien n'y est déposé."""
    _keys(args, ("seg", "rekor_url"))
    rdir = os.path.join(j.home, "anchors", "rekor")
    names = sorted(n for n in os.listdir(rdir) if re.match(r"^seg-\d{8}\.json$", n)) if os.path.isdir(rdir) else []
    if not names:
        raise ValueError("no transparency-log receipt lives under this home's anchors/rekor/")
    if args.get("seg") is not None:
        want = "seg-%08d.json" % _pos_int(args["seg"], "seg", 1)
        if want not in names:
            raise ValueError("no receipt for segment %d — receipts held: %s" % (args["seg"], ", ".join(names)))
        names = [want]
    url = args.get("rekor_url") or DEFAULT_REKOR
    if not _log_url_ok(url):
        raise ValueError("rekor_url must be an https:// URL (http:// is tolerated on loopback only, for a local log)")
    with open(os.path.join(rdir, names[-1]), "r", encoding="utf-8") as fh:
        receipt = json.load(fh)
    pem = pinned_key(os.path.join(j.home, "anchors", "rekor.pem"))
    res = rekor_verify(receipt, receipt.get("manifest_hash", ""), url=url, pem=pem)
    res["seg"] = receipt.get("seg")
    res["manifest_hash"] = receipt.get("manifest_hash")
    res["pinned_log_key"] = bool(pem)
    return res


def _plain(value: Any) -> Any:
    """Bytes en hexadécimal, le reste tel quel · bytes as hexadecimal, the rest as is."""
    return value.hex() if isinstance(value, (bytes, bytearray)) else value


def tool_verify_tsa_receipt(j: ReadOnlyJournal, args: dict) -> dict:
    """Éprouve un reçu RFC 3161 (l'autorité de temps) de bout en bout, sans réseau : le jeton est
    relu, l'empreinte comparée à celle du hachage de manifeste, la chaîne de certificats
    rattachée à la racine dont l'APPELANT donne l'empreinte, la signature vérifiée, le rejeu
    (aléa) contrôlé. Aucune racine n'est présumée : sans `root_sha256`, le reçu se lit, la
    confiance ne se présume pas."""
    _keys(args, ("seg", "root_pem", "root_sha256"))
    rdir = os.path.join(j.home, "anchors", "tsa")
    names = sorted(n for n in os.listdir(rdir) if re.match(r"^seg-\d{8}\.json$", n)) if os.path.isdir(rdir) else []
    if not names:
        raise ValueError("no RFC 3161 receipt lives under this home's anchors/tsa/")
    if args.get("seg") is not None:
        want = "seg-%08d.json" % _pos_int(args["seg"], "seg", 1)
        if want not in names:
            raise ValueError("no receipt for segment %d — receipts held: %s" % (args["seg"], ", ".join(names)))
        names = [want]
    fp = args.get("root_sha256")
    if fp is not None:
        fp = _hex64(fp, "root_sha256")
    roots = []
    if args.get("root_pem") is not None:
        if not isinstance(args["root_pem"], str) or "-----BEGIN CERTIFICATE-----" not in args["root_pem"]:
            raise ValueError("root_pem must hold a PEM certificate · root_pem doit tenir un certificat PEM")
        import base64 as _b64
        roots = [_b64.b64decode("".join(l for l in args["root_pem"].splitlines() if not l.startswith("-----")))]
    with open(os.path.join(rdir, names[-1]), "r", encoding="utf-8") as fh:
        receipt = json.load(fh)
    raw = tsa_verify({**receipt, "roots": [fp] if fp else []}, receipt.get("manifest_hash"), roots)
    if roots and not fp:
        # une racine apportée sans empreinte épinglée : le certificat se vérifie, la confiance ne se présume pas ·
        # a root brought without a pinned fingerprint: the certificate verifies, trust is not presumed
        raw["ok"] = False
        raw["errors"].append("épinglage : la racine apportée n'est liée à aucune empreinte — root_sha256 manque · pin: the root brought is bound to no fingerprint — root_sha256 is missing")
    tst = raw.get("tst") or {}
    res = {"ok": bool(raw["ok"]), "errors": [str(e) for e in raw["errors"]], "unverified": [str(e) for e in raw["unverified"]],
           "checks": {str(k): (bool(v) if isinstance(v, (bool, int)) else str(v) if v is not None else None) for k, v in (raw.get("checks") or {}).items()},
           "seg": receipt.get("seg"), "manifest_hash": receipt.get("manifest_hash"), "url": receipt.get("url"),
           "gen_time": tst.get("gen_time"), "tsa": _plain(tst.get("tsa")), "policy": _plain(tst.get("policy")), "serial": _plain(tst.get("serial")),
           "root_named_by_caller": bool(roots) and bool(fp), "signature_verified": bool(raw["ok"]) and bool(fp),
           "network": "none — the token is verified here, nothing is asked of the authority"}
    return res


TOOLS: list[tuple] = [
    # (nom · name, fonction·function, lecture du domicile · reads the home, monde ouvert · open world,
    #  schéma d'entrée · input schema, description FR, description EN)
    ("journal_verify", tool_journal_verify, False, {
        "type": "object", "additionalProperties": False,
        "properties": {
            "anchor": {"type": "object", "additionalProperties": False,
                       "properties": {"head_seq": {"type": "integer", "minimum": 0},
                                      "head_hash": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
                                      "last_manifest_hash": {"type": "string", "pattern": "^[0-9a-f]{64}$"}},
                       "required": ["head_seq", "head_hash"],
                       "description": "an external anchor published elsewhere: the journal must still reach it · une ancre externe publiée ailleurs : le journal doit l'atteindre encore"},
            "expected_pubkey": {"type": "string", "pattern": "^[0-9a-f]{64}$",
                                "description": "the Ed25519 public key the seals MUST be signed with (64 hex) · la clé publique Ed25519 attendue des scellés (64 hex)"},
        },
     }, "Revérifie tout le journal : chaîne des entrées, segments scellés (empreinte, bornes, racine de Merkle), manifestes et leurs signatures, ancre externe facultative. Rien n'est cru sur parole : un `expected_pubkey` lie la vérification à une identité choisie par l'appelant.",
     "Re-verifies the whole journal: the entries' chain, sealed segments (digest, bounds, Merkle root), manifests and their signatures, an optional external anchor. Nothing is believed on faith: an `expected_pubkey` binds the verification to an identity chosen by the caller."),
    ("journal_status", tool_journal_status, False, {"type": "object", "additionalProperties": False, "properties": {}},
     "L'état du journal à publier hors de la machine : tête (numéro, hachage), hachage du dernier manifeste, nombre de scellés, clé publique, verdict de vérification, reçus du registre de transparence.",
     "The journal's state to publish outside the machine: head (seq, hash), last manifest hash, seal count, public key, verification verdict, transparency-log receipts."),
    ("journal_read", tool_journal_read, False, {
        "type": "object", "additionalProperties": False,
        "properties": {
            "since_seq": {"type": "integer", "minimum": 0, "description": "entries after this sequence number · les entrées au-delà de ce numéro"},
            "limit": {"type": "integer", "minimum": 1, "maximum": MAX_ENTRIES, "description": "at most this many entries (default 100) · au plus tant d'entrées (100 par défaut)"},
            "stream": {"type": "string", "description": "only this stream (e.g. system, ai:<sid>) · ce flux seul"},
            "type": {"type": "string", "description": "only this entry type · ce type d'entrée seul"},
        },
     }, "Relit les entrées du journal dans l'ordre de la chaîne, avec `prev` et `hash` : chaque entrée se recompte. Les charges utiles des sessions IA sont scellées (chiffrées) : rien n'y paraît en clair. `next_seq` et `truncated` disent où reprendre.",
     "Re-reads the journal's entries in chain order, with `prev` and `hash`: every entry can be recomputed. AI-session payloads are sealed (encrypted): nothing appears in the clear. `next_seq` and `truncated` tell where to resume."),
    ("entry_proof", tool_entry_proof, False, {
        "type": "object", "additionalProperties": False,
        "properties": {"seq": {"type": "integer", "minimum": 1, "description": "the entry's sequence number · le numéro de l'entrée"}},
        "required": ["seq"],
     }, "La preuve d'inclusion d'UNE entrée d'un segment scellé : l'entrée, son chemin de Merkle, le manifeste signé de son segment et la chaîne des manifestes. C'est la divulgation sélective — un acte se prouve sans livrer le journal.",
     "The inclusion proof of ONE entry of a sealed segment: the entry, its Merkle path, its segment's signed manifest and the manifest chain. This is selective disclosure — an act is proven without delivering the journal."),
    ("verify_proof", tool_verify_proof, False, {
        "type": "object", "additionalProperties": False,
        "properties": {"proof": {"type": "object", "description": "the object returned by entry_proof · l'objet rendu par entry_proof"},
                       "expected_pubkey": {"type": "string", "pattern": "^[0-9a-f]{64}$", "description": "the Ed25519 public key the manifest MUST be signed with · la clé publique Ed25519 attendue du manifeste"}},
        "required": ["proof", "expected_pubkey"],
     }, "Vérifie une preuve d'inclusion contre une clé publique attendue : hachage de l'entrée, chemin de Merkle jusqu'à la racine du manifeste, hachage du manifeste, signature. Calcul seul — aucun fichier, aucun journal n'est lu ; une preuve forgée échoue.",
     "Verifies an inclusion proof against an expected public key: entry hash, Merkle path up to the manifest root, manifest hash, signature. Computation only — no file, no journal is read; a forged proof fails."),
    ("session_status", tool_session_status, False, {
        "type": "object", "additionalProperties": False,
        "properties": {"sid": {"type": "string", "pattern": "^[A-Za-z0-9_-]{1,64}$", "description": "the AI session's identifier · l'identifiant de la session IA"}},
        "required": ["sid"],
     }, "Le squelette vérifiable d'une session IA, lu au journal seul : création, nombre de tours, points de reprise, destruction de clé et son certificat d'effacement (méthode, octets, support, résidu attendu), portée de relecture. Ni le clair ni une clé ne sortent jamais : le serveur n'en tient pas. C'est la preuve d'un effacement (RGPD art. 17) et la trace d'activité (AI Act art. 12).",
     "The verifiable skeleton of an AI session, read from the journal alone: creation, turn count, checkpoints, key destruction and its erasure certificate (method, bytes, medium, residue to expect), replay range. Neither plaintext nor a key ever leaves: the server holds none. This is the proof of an erasure (GDPR art. 17) and the activity trace (AI Act art. 12)."),
    ("verify_log_receipt", tool_verify_log_receipt, True, {
        "type": "object", "additionalProperties": False,
        "properties": {"seg": {"type": "integer", "minimum": 1, "description": "the sealed segment whose receipt is proven (default: the latest) · le segment scellé dont le reçu est éprouvé (le dernier par défaut)"},
                       "rekor_url": {"type": "string", "description": "the transparency log's https URL (default: the public Sigstore Rekor log) · l'URL https du registre de transparence (par défaut : le registre public Rekor de Sigstore)"}},
     }, "Éprouve un reçu du journal de transparence de bout en bout : l'entrée est RELUE au registre, son hachage comparé au manifeste, sa preuve d'inclusion recalculée, le point de contrôle signé et l'estampille signée vérifiés à la clé du registre (épinglée si le domicile l'épingle). Lecture seule : rien n'est jamais déposé au registre par ce serveur. Ce seul outil ouvre le réseau.",
     "Proves a transparency-log receipt end to end: the entry is RE-READ at the log, its hash compared to the manifest, its inclusion proof recomputed, the signed checkpoint and signed timestamp verified with the log's key (pinned if the home pins it). Read-only: this server never lays anything at the log. This tool alone opens the network."),
    ("verify_tsa_receipt", tool_verify_tsa_receipt, False, {
        "type": "object", "additionalProperties": False,
        "properties": {"seg": {"type": "integer", "minimum": 1, "description": "the sealed segment whose receipt is proven (default: the latest) · le segment scellé dont le reçu est éprouvé (le dernier par défaut)"},
                       "root_pem": {"type": "string", "description": "the time authority's root certificate (PEM) the CALLER brings — the server presumes no root · le certificat racine de l'autorité de temps (PEM) que l'APPELANT apporte — le serveur ne présume aucune racine"},
                       "root_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$", "description": "the SHA-256 fingerprint the CALLER pins for that root — the certificate brought must bear it · l'empreinte SHA-256 que l'APPELANT épingle pour cette racine — le certificat apporté doit la porter"}},
     }, "Éprouve un reçu RFC 3161 de l'autorité de temps, sans réseau : le jeton est relu, l'empreinte comparée à celle du hachage de manifeste, la chaîne rattachée à la racine que l'appelant apporte (`root_pem`) et dont l'empreinte est épinglée (`root_sha256`), la signature et le rejeu vérifiés. Sans racine apportée et épinglée, le reçu se lit et la confiance ne se présume pas. Ce seul outil ne lit ni ne touche le réseau.",
     "Proves an RFC 3161 receipt of the time authority with no network: the token is re-read, its imprint compared to the manifest hash's, the chain bound to the root the CALLER brings (`root_pem`) and whose fingerprint is pinned (`root_sha256`), signature and replay verified. Without a root brought and pinned, the receipt is read and trust is not presumed. This tool alone neither reads nor touches the network."),
]


def annotations(open_world: bool) -> dict:
    return {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": open_world}


def tool_list(lang: str) -> list[dict]:
    out = []
    for name, _fn, open_world, schema, fr, en in TOOLS:
        out.append({"name": name, "description": fr if lang == "fr" else en, "inputSchema": schema,
                    "outputSchema": {"type": "object"}, "annotations": annotations(open_world)})
    return out


def call_tool(j: ReadOnlyJournal | None, name: str, args: dict, lang: str) -> tuple[dict, bool]:
    """Exécute un outil : (contenu structuré, est-ce une erreur d'exécution) · (structured content, is it an execution error)."""
    spec = next((x for x in TOOLS if x[0] == name), None)
    if spec is None:
        raise _Rpc(INVALID_PARAMS, "Unknown tool: %s" % name)
    _name, fn, _open, schema, _fr, _en = spec
    missing = [k for k in schema.get("required", ()) if k not in args]
    if missing:
        return {"error": "missing required argument(s): %s" % ", ".join(missing), "tool": name}, True
    try:
        return fn(j, args), False
    except (ValueError, JournalError, AnchorError, ReadOnlyError) as exc:
        return {"error": str(exc), "tool": name}, True


# ---------------------------------------------------------------------------------------------- JSON-RPC
class _Rpc(Exception):
    def __init__(self, code: int, message: str, data: Any = None):
        super().__init__(message)
        self.code, self.message, self.data = code, message, data


def _result(rid, result: dict, modern: bool) -> dict:
    if modern:
        result = {"resultType": "complete", **result, "_meta": {META_SERVER_INFO: {"name": MCP_NAME, "version": MCP_VERSION}}}
    return {"jsonrpc": "2.0", "id": rid, "result": result}


def _error(rid, code: int, message: str, data: Any = None) -> dict:
    err = {"code": code, "message": message}
    if data is not None:
        err["data"] = data
    return {"jsonrpc": "2.0", "id": rid, "error": err}


def _instructions(lang: str) -> str:
    if lang == "fr":
        return ("TRIADE — journal chaîné, scellé et signé. Ce serveur est en LECTURE SEULE et ne détient aucune clé : "
                "il ne lit que le journal d'un domicile, sa clé publique et ses reçus d'ancrage ; il n'écrit aucun fichier et "
                "ne dépose rien au registre de transparence. Les écritures (append, scellement, sessions, ancrage) appartiennent "
                "à la ligne de commande `triade`, au porteur du domicile. Pour vérifier un acte : journal_verify (tout le journal), "
                "entry_proof puis verify_proof (une entrée seule, contre une clé publique attendue), session_status (l'effacement "
                "d'une session IA), verify_log_receipt (un reçu du registre), verify_tsa_receipt (un reçu de l'autorité de temps, sans réseau). Un résultat `ok: false` ou `isError: true` se lit, "
                "ne se contourne pas.")
    return ("TRIADE — a chained, sealed and signed journal. This server is READ-ONLY and holds no key: it reads only one "
            "home's journal, its public key and its anchoring receipts; it writes no file and lays nothing at the transparency "
            "log. Writes (append, seal, sessions, anchoring) belong to the `triade` command line, the home's holder. To verify "
            "an act: journal_verify (the whole journal), entry_proof then verify_proof (one entry alone, against an expected "
            "public key), session_status (an AI session's erasure), verify_log_receipt (a log receipt), verify_tsa_receipt (a time-authority receipt, no network). An `ok: false` result "
            "or `isError: true` is read, never worked around.")


def _modern_meta(params: dict) -> None:
    """Valide les métadonnées modernes d'une requête · validates a request's modern metadata."""
    meta = params.get("_meta") if isinstance(params, dict) else None
    if not isinstance(meta, dict) or not isinstance(meta.get(META_VERSION), str):
        raise _Rpc(INVALID_PARAMS, "invalid params: params._meta must carry '%s' and '%s' (protocol revision %s); "
                                   "a legacy client sends 'initialize' first" % (META_VERSION, META_CLIENT_CAPS, MODERN))
    if meta[META_VERSION] != MODERN:
        raise _Rpc(UNSUPPORTED_PROTOCOL_VERSION, "Unsupported protocol version",
                   {"supported": SUPPORTED, "requested": meta[META_VERSION]})
    if not isinstance(meta.get(META_CLIENT_CAPS), dict):
        raise _Rpc(INVALID_PARAMS, "invalid params: params._meta must carry '%s'" % META_CLIENT_CAPS)


class Server:
    """Le serveur : un domicile, deux ères · one home, two eras."""

    def __init__(self, home: str, lang: str = "en"):
        self.lang = lang
        self.j = ReadOnlyJournal(home)
        self.legacy_version: str | None = None

    def handle(self, msg: Any) -> dict | None:
        """Une requête → une réponse (ou None pour une notification) · one request → one response."""
        if not isinstance(msg, dict):
            raise _Rpc(INVALID_REQUEST, "invalid request: a JSON-RPC 2.0 object is expected, batching is not supported")
        rid = msg.get("id")
        if msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str) or "method" not in msg:
            raise _Rpc(INVALID_REQUEST, "invalid request: jsonrpc must be '2.0' and method a string")
        if rid is None and "id" in msg:
            raise _Rpc(INVALID_REQUEST, "invalid request: id must not be null")
        if rid is not None and not isinstance(rid, (str, int)):
            raise _Rpc(INVALID_REQUEST, "invalid request: id must be a string or an integer")
        if rid is None:
            return None                                  # une notification ne reçoit jamais de réponse · never answered
        params = msg.get("params", {})
        if params is None:
            params = {}
        if not isinstance(params, dict):
            raise _Rpc(INVALID_PARAMS, "invalid params: params must be an object")
        method = msg["method"]
        # moderne si et seulement si la requête porte sa version par requête · modern if and only if the request carries its per-request version
        meta = params.get("_meta")
        modern = (isinstance(meta, dict) and isinstance(meta.get(META_VERSION), str)) or method == "server/discover"
        try:
            return self._dispatch(rid, method, params, modern)
        except _Rpc:
            raise
        except ReadOnlyError as exc:
            raise _Rpc(INTERNAL_ERROR, str(exc))
        except Exception as exc:  # noqa: BLE001 — une faute interne se nomme, jamais une trace sur stdout
            raise _Rpc(INTERNAL_ERROR, "internal error: %s" % exc)

    def _dispatch(self, rid, method: str, params: dict, modern: bool) -> dict:
        if modern:
            _modern_meta(params)
            if method == "server/discover":
                return _result(rid, {"supportedVersions": SUPPORTED, "capabilities": {"tools": {"listChanged": False}},
                                     "instructions": _instructions(self.lang), "ttlMs": 3600000, "cacheScope": "public"}, True)
            if method == "tools/list":
                return _result(rid, {"tools": tool_list(self.lang)}, True)
            if method == "tools/call":
                return self._call(rid, params, True)
            if method == "ping":
                raise _Rpc(METHOD_NOT_FOUND, "Method not found: %s (removed in %s)" % (method, MODERN))
            raise _Rpc(METHOD_NOT_FOUND, "Method not found: %s" % method)
        # l'ère héritée · the legacy era
        if method == "initialize":
            requested = params.get("protocolVersion")
            self.legacy_version = requested if requested in LEGACY else LEGACY[0]
            return {"jsonrpc": "2.0", "id": rid, "result": {
                "protocolVersion": self.legacy_version, "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": MCP_NAME, "version": MCP_VERSION}, "instructions": _instructions(self.lang)}}
        if method == "ping":
            return {"jsonrpc": "2.0", "id": rid, "result": {}}   # permis avant la poignée de main · allowed before the handshake
        if self.legacy_version is None:
            raise _Rpc(INVALID_PARAMS, "invalid params: a request of protocol revision %s carries params._meta "
                                       "('%s', '%s'); a legacy client sends 'initialize' first"
                                       % (MODERN, META_VERSION, META_CLIENT_CAPS))
        if method == "ping":
            return {"jsonrpc": "2.0", "id": rid, "result": {}}
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": rid, "result": {"tools": tool_list(self.lang)}}
        if method == "tools/call":
            return self._call(rid, params, False)
        raise _Rpc(METHOD_NOT_FOUND, "Method not found: %s" % method)

    def _call(self, rid, params: dict, modern: bool) -> dict:
        name = params.get("name")
        if not isinstance(name, str):
            raise _Rpc(INVALID_PARAMS, "invalid params: tools/call needs a tool name")
        args = params.get("arguments", {})
        if args is None:
            args = {}
        if not isinstance(args, dict):
            raise _Rpc(INVALID_PARAMS, "invalid params: arguments must be an object")
        content, is_error = call_tool(self.j, name, args, self.lang)
        text = json.dumps(content, sort_keys=True, ensure_ascii=False, indent=1)
        res = {"content": [{"type": "text", "text": text}], "structuredContent": content}
        if is_error:
            res["isError"] = True
        return _result(rid, res, modern)


def serve(server: Server, instream=None, outstream=None, log=None) -> int:
    """La boucle stdio : une ligne, une requête ; fin de fichier sur l'entrée → sortie propre.

    The stdio loop: one line, one request; end of file on input → a clean exit."""
    instream = instream if instream is not None else sys.stdin.buffer
    outstream = outstream if outstream is not None else sys.stdout.buffer
    while True:
        raw = instream.readline(MAX_LINE + 1)
        if not raw:
            return 0                                    # fin de fichier : le client ferme, le serveur sort · EOF: the client closes, the server exits
        if len(raw) > MAX_LINE:
            outstream.write((json.dumps(_error(None, INVALID_REQUEST, "request exceeds %d bytes" % MAX_LINE)) + "\n").encode("utf-8"))
            outstream.flush()
            while raw and not raw.endswith(b"\n"):
                raw = instream.readline(MAX_LINE + 1)
            continue
        line = raw.strip()
        if not line:
            continue                                    # une ligne vide n'est pas un message · an empty line is not a message
        try:
            msg = json.loads(line.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            outstream.write((json.dumps(_error(None, PARSE_ERROR, "Parse error")) + "\n").encode("utf-8"))
            outstream.flush()
            continue
        rid = msg.get("id") if isinstance(msg, dict) else None
        try:
            resp = server.handle(msg)
        except _Rpc as exc:
            resp = _error(rid if isinstance(rid, (str, int)) else None, exc.code, exc.message, exc.data)
        except Exception as exc:  # noqa: BLE001
            resp = _error(rid if isinstance(rid, (str, int)) else None, INTERNAL_ERROR, "internal error: %s" % exc)
        if resp is not None:
            outstream.write((json.dumps(resp, ensure_ascii=False) + "\n").encode("utf-8"))
            outstream.flush()


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="triade-mcp", description="le journal TRIADE exposé aux agents IA, en lecture seule · the TRIADE journal exposed to AI agents, read-only")
    p.add_argument("--version", action="version", version="%s %s (TRIADE %s, MCP %s)" % (MCP_NAME, MCP_VERSION, SERVER_VERSION, MODERN))
    p.add_argument("--home", required=True, help="domicile TRIADE (un serveur, un journal) · TRIADE home (one server, one journal)")
    p.add_argument("--lang", choices=("fr", "en"), default="en", help="langue des descriptions · descriptions' language")
    p.add_argument("--backend", default="auto", choices=("auto", "python", "cryptography"),
                   help="voie cryptographique (jamais l'environnement) · cryptographic route (never the environment)")
    return p


def main(argv: list[str] | None = None) -> int:
    sys.dont_write_bytecode = True                     # aucun cache d'octets ne s'écrit · no bytecode cache is written
    args = build_parser().parse_args(argv)
    try:
        crypto.set_backend(args.backend)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    lang = detect_lang(args.lang)
    try:
        server = Server(args.home, lang)
    except (JournalError, OSError) as exc:
        print(t("error", lang, str(exc)), file=sys.stderr)
        return 1
    import http.client  # noqa: F401 — importés avant la garde · imported before the guard
    import socket  # noqa: F401
    import ssl  # noqa: F401
    import urllib.request  # noqa: F401
    with Guard(args.home):
        try:
            return serve(server)
        except BrokenPipeError:
            return 0


if __name__ == "__main__":
    sys.exit(main())
