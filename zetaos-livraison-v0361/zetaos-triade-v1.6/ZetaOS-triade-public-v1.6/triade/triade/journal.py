"""TRIADE v2 — le journal chaîné, scellé et signé.

Format sur disque (voir SPEC-v2.md) :

    journal/
      FORMAT                 "TRIADE-2\n" — le marqueur du format ; absent d'un
                             journal de format v1, qui se lit et se refuse, nommé
      seg-00000001.jl        segment actif, puis scellé (0444) — JSON lignes canoniques
      manifests.jl           les scellés, chaînés entre eux et signés ; chacun porte
                             la racine de Merkle de son segment
    keys/
      identity.seed          graine Ed25519 (32 octets, 0600) — absente : journal non signé
      identity.pub           clé publique (partagée, ancrée hors de la machine)

Chaque entrée porte `prev` (le hachage de l'entrée précédente) et `hash`
(SHA-256 à domaine séparé de l'entrée canonique RFC 8785 sans `hash`,
préfixée par `prev`). Réécrire, réordonner, retirer ou tronquer casse la
chaîne ; un scellé signé détecte la réécriture d'un segment entier ; l'ancrage
externe (`anchor`, reçu Rekor) détecte la réécriture intégrale par qui possède
la machine — mais pas la clé publique. L'arbre de Merkle du manifeste permet
de prouver l'inclusion d'UNE entrée sans livrer son segment.

The chained, sealed and signed journal. Every entry carries `prev` and `hash`
(a domain-separated SHA-256 over the RFC 8785 canonical entry without `hash`,
prefixed by `prev`). Rewriting, reordering, removing or truncating breaks the
chain; a signed seal detects the rewriting of a whole segment; external
anchoring (`anchor`, Rekor receipt) detects a full rewrite by someone holding
the machine — but not the public key. The manifest's Merkle tree proves the
inclusion of ONE entry without delivering its segment.
"""
from __future__ import annotations

import datetime as _dt
import fcntl
import json
import os
import re
import stat
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Iterator

from . import crypto, merkle

ZERO = "0" * 64
FORMAT_VERSION = 2
FORMAT_MARKER = "TRIADE-%d\n" % FORMAT_VERSION
MAX_PAYLOAD_BYTES = 4 * 1024 * 1024


class JournalError(Exception):
    """Erreur d'intégrité ou de format · integrity or format error."""


class PayloadError(JournalError):
    """Charge utile non canonique · non-canonical payload."""


def _jcs_string(s: str) -> str:
    """Chaîne selon ECMAScript JSON.stringify (RFC 8785 §3.2.2.2) · a string per JSON.stringify."""
    try:
        s.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise PayloadError("strings must be valid Unicode (no unpaired surrogate): %r" % s)
    return json.dumps(s, ensure_ascii=False)


def _jcs_key(key: str) -> bytes:
    """Clé de tri : la chaîne en unités UTF-16 (RFC 8785 §3.2.3) · sort key: UTF-16 code units."""
    return key.encode("utf-16-be", "surrogatepass")


MAX_SAFE_INT = 2 ** 53 - 1


def canonical_json(obj: Any) -> str:
    """JSON canonique (RFC 8785, JCS) : clés triées par unités UTF-16, séparateurs
    compacts, UTF-8, chaînes selon JSON.stringify ; les flottants et les entiers
    au-delà de ±(2^53−1) sont refusés (forme non stable entre implémentations).

    Le sous-ensemble accepté est I-JSON : un entier qui ne tient pas exactement
    dans un double IEEE 754 voyage en chaîne, jamais en nombre.

    Canonical JSON (RFC 8785, JCS): keys sorted by UTF-16 code units, compact
    separators, UTF-8, strings per JSON.stringify; floats and integers beyond
    ±(2^53−1) are refused (a form not stable across implementations).

    The accepted subset is I-JSON: an integer that does not fit exactly in an
    IEEE 754 double travels as a string, never as a number.
    """
    parts: list[str] = []

    def enc(o: Any) -> None:
        if o is None:
            parts.append("null")
        elif o is True:
            parts.append("true")
        elif o is False:
            parts.append("false")
        elif isinstance(o, int):
            if not -MAX_SAFE_INT <= o <= MAX_SAFE_INT:
                raise PayloadError("integers beyond +/-(2^53-1) must travel as strings, not numbers")
            parts.append(str(o))
        elif isinstance(o, float):
            raise PayloadError("floats are not allowed in a canonical payload (use ints or strings)")
        elif isinstance(o, str):
            parts.append(_jcs_string(o))
        elif isinstance(o, (list, tuple)):
            parts.append("[")
            for i, item in enumerate(o):
                if i:
                    parts.append(",")
                enc(item)
            parts.append("]")
        elif isinstance(o, dict):
            if not all(isinstance(k, str) for k in o):
                raise PayloadError("object keys must be strings")
            parts.append("{")
            for i, k in enumerate(sorted(o, key=_jcs_key)):
                if i:
                    parts.append(",")
                parts.append(_jcs_string(k))
                parts.append(":")
                enc(o[k])
            parts.append("}")
        else:
            raise PayloadError("unsupported type in payload: %s" % type(o).__name__)

    enc(obj)
    return "".join(parts)


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "Z"


def entry_hash(prev: str, body: dict) -> str:
    """H_dom("entry", prev_ascii ‖ corps_canonique_utf8), en hexadécimal · as hex."""
    return crypto.domain_hash("entry", prev.encode("ascii") + canonical_json(body).encode("utf-8")).hex()


def manifest_hash(prev_manifest: str, body: dict) -> str:
    """H_dom("manifest", prev_manifest_ascii ‖ corps_canonique_utf8) · the manifest's hash."""
    return crypto.domain_hash("manifest", prev_manifest.encode("ascii") + canonical_json(body).encode("utf-8")).hex()


@dataclass
class Report:
    """Résultat d'une vérification · the outcome of a verification."""
    ok: bool = True
    entries: int = 0
    segments: int = 0
    sealed: int = 0
    head_seq: int = 0
    head_hash: str = ZERO
    last_manifest_hash: str = ZERO
    signed: bool = False
    torn_bytes: int = 0
    errors: list[str] = field(default_factory=list)
    duration_s: float = 0.0

    def as_dict(self) -> dict:
        return {
            "ok": self.ok, "entries": self.entries, "segments": self.segments, "sealed": self.sealed,
            "head_seq": self.head_seq, "head_hash": self.head_hash, "last_manifest_hash": self.last_manifest_hash,
            "signed": self.signed, "torn_bytes": self.torn_bytes, "errors": self.errors,
            "duration_s": round(self.duration_s, 3),
        }


@dataclass
class Entry:
    seq: int
    ts: str
    type: str
    stream: str
    prev: str
    hash: str
    payload: dict

    def to_dict(self) -> dict:
        return {"seq": self.seq, "ts": self.ts, "type": self.type, "stream": self.stream,
                "prev": self.prev, "hash": self.hash, "payload": self.payload}


def _fsync_dir(path: str) -> None:
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)


def _mode(path: str) -> int:
    return stat.S_IMODE(os.stat(path).st_mode)


class Journal:
    """Le journal append-only d'un domicile TRIADE · the append-only journal of a TRIADE home."""

    def __init__(self, home: str, *, max_entries: int = 10_000, max_bytes: int = 64 * 1024 * 1024,
                 fsync: str = "always", sign: bool = True, lock_timeout: float = 10.0):
        if fsync not in ("always", "segment", "never"):
            raise ValueError("fsync must be 'always', 'segment' or 'never'")
        self.home = os.path.abspath(home)
        self.jdir = os.path.join(self.home, "journal")
        self.kdir = os.path.join(self.home, "keys")
        self.max_entries = max_entries
        self.max_bytes = max_bytes
        self.fsync = fsync
        self.sign = sign
        self.lock_timeout = lock_timeout
        self._lock_fd: int | None = None
        self._pubkey: bytes | None = None
        self._seed: bytes | None = None
        self._manifests: list[dict] | None = None
        self._active: int | None = None
        self._active_count = 0
        self._active_bytes = 0
        self._base_seq = 0
        self._last_hash = ZERO
        self.on_torn: Callable[[int], None] | None = None
        # le domicile naît en 0700 : ses parents aussi, quand c'est ici qu'ils naissent
        # the home is born 0700: its parents too, when it is here that they are born
        if not os.path.isdir(self.home):
            os.makedirs(self.home, mode=0o700, exist_ok=True)
            os.chmod(self.home, 0o700)
        os.makedirs(self.jdir, mode=0o700, exist_ok=True)
        os.makedirs(self.kdir, mode=0o700, exist_ok=True)
        self._manifests_path = os.path.join(self.jdir, "manifests.jl")
        self._format_path = os.path.join(self.jdir, "FORMAT")
        if not os.path.exists(self._format_path):
            if self.segments() or os.path.exists(self._manifests_path):
                raise JournalError(
                    "journal without a format marker at %s: a format v1 journal (TRIADE 1.0.x). "
                    "This release reads format %d only — a v1 journal stays verifiable by TRIADE 1.0.x; "
                    "re-initialise a v2 home and export what must be kept" % (self.jdir, FORMAT_VERSION))
            self._write_format_marker()
        else:
            # le marqueur présent se LIT : un journal d'un autre format se refuse nommément, jamais ne se lit comme format 2 ·
            # a present marker is READ: a journal of another format is refused by name, never read as format 2
            with open(self._format_path, encoding="ascii", errors="replace") as fh:
                marker = fh.read()
            if marker != FORMAT_MARKER:
                found = re.match(r"TRIADE-(\d+)\s*$", marker)
                raise JournalError(
                    ("journal de format %s à %s : cette lecture ne tient que le format %d · journal of format %s at %s: this release reads format %d only"
                     % (found.group(1), self.jdir, FORMAT_VERSION, found.group(1), self.jdir, FORMAT_VERSION)) if found else
                    ("marqueur de format mal formé à %s · malformed format marker at %s" % (self._format_path, self._format_path)))

    def _write_format_marker(self) -> None:
        fd = os.open(self._format_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            os.write(fd, FORMAT_MARKER.encode("ascii"))
            os.fsync(fd)
        finally:
            os.close(fd)
        _fsync_dir(self.jdir)

    def format_version(self) -> int:
        """Le format lu au marqueur · the format read at the marker."""
        with open(self._format_path, "r", encoding="ascii") as fh:
            marker = fh.read()
        if not marker.startswith("TRIADE-"):
            raise JournalError("malformed format marker at %s" % self._format_path)
        return int(marker[7:].strip())

    # ------------------------------------------------------------------ clés
    def _load_keys(self) -> None:
        if self._seed is not None or self._pubkey is not None:
            return
        seed_path = os.path.join(self.kdir, "identity.seed")
        pub_path = os.path.join(self.kdir, "identity.pub")
        if os.path.exists(seed_path):
            with open(seed_path, "rb") as fh:
                self._seed = fh.read(32)
            if len(self._seed) != 32:
                raise JournalError("identity.seed is not 32 bytes")
            self._pubkey = crypto.ed25519_publickey(self._seed)
        elif os.path.exists(pub_path):
            with open(pub_path, "rb") as fh:
                self._pubkey = fh.read(32)

    def ensure_identity(self) -> bytes:
        """Crée la paire de signature si elle manque · creates the signing pair if missing."""
        self._load_keys()
        if self._pubkey is not None:
            return self._pubkey
        seed = crypto.random_bytes(32)
        pub = crypto.ed25519_publickey(seed)
        self._write_private(os.path.join(self.kdir, "identity.seed"), seed)
        self._write_public(os.path.join(self.kdir, "identity.pub"), pub)
        self._seed, self._pubkey = seed, pub
        return pub

    @staticmethod
    def _write_private(path: str, data: bytes) -> None:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        try:
            os.write(fd, data)
            os.fsync(fd)
        finally:
            os.close(fd)
        os.chmod(path, 0o600)

    @staticmethod
    def _write_public(path: str, data: bytes) -> None:
        tmp = path + ".tmp"
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
        try:
            os.write(fd, data)
            os.fsync(fd)
        finally:
            os.close(fd)
        os.replace(tmp, path)

    def public_key(self) -> bytes | None:
        self._load_keys()
        return self._pubkey

    def has_private_key(self) -> bool:
        self._load_keys()
        return self._seed is not None

    # ------------------------------------------------------------------ verrou
    def lock(self) -> None:
        """Verrou d'écriture inter-processus (flock) · inter-process write lock."""
        if self._lock_fd is not None:
            return
        fd = os.open(os.path.join(self.jdir, ".lock"), os.O_RDWR | os.O_CREAT, 0o600)
        deadline = time.monotonic() + self.lock_timeout
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() > deadline:
                    os.close(fd)
                    raise JournalError("journal is locked by another writer (timeout %.0fs)" % self.lock_timeout)
                time.sleep(0.02)
        self._lock_fd = fd
        try:
            self._refresh()
        except BaseException:
            # un domicile illisible rend le verrou avant de refuser · an unreadable home gives the lock back before refusing
            self.unlock()
            raise

    def unlock(self) -> None:
        if self._lock_fd is not None:
            fcntl.flock(self._lock_fd, fcntl.LOCK_UN)
            os.close(self._lock_fd)
            self._lock_fd = None
            self._manifests = None
            self._active = None

    def __enter__(self) -> "Journal":
        self.lock()
        return self

    def __exit__(self, *exc) -> None:
        self.unlock()

    def _refresh(self) -> None:
        """Sous le verrou : état du segment actif et des scellés · under the lock: active segment state."""
        self._manifests = self._read_manifests()
        self._base_seq = self._manifests[-1]["last_seq"] if self._manifests else 0
        segs = self.segments()
        sealed = {m["seg"] for m in self._manifests}
        if not segs or segs[-1] in sealed:
            new = (segs[-1] + 1) if segs else 1
            path = self._segment_path(new)
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            os.close(fd)
            _fsync_dir(self.jdir)
            self._active = new
            self._active_count = 0
            self._active_bytes = 0
            # un domicile ENTIEREMENT scellé, rouvert par un processus neuf : le segment neuf enchaîne sur le dernier
            # hachage scellé — jamais sur zéro (défaut de la référence relevé par la voie Rust, 30/12/2026)
            # a FULLY sealed home, reopened by a new process: the new segment chains onto the last sealed hash — never
            # onto zero (a reference defect found by the Rust route, 30/12/2026)
            self._last_hash = self._manifests[-1]["last_hash"] if self._manifests else ZERO
        else:
            self._active = segs[-1]
            path = self._segment_path(self._active)
            torn = self._recover_torn_tail(path)
            if torn:
                self.on_torn and self.on_torn(torn)
            self._active_count = 0
            # un segment actif VIDE enchaîne sur le dernier hachage scellé — jamais sur zéro
            # an EMPTY active segment chains onto the last sealed hash — never onto zero
            last = self._manifests[-1]["last_hash"] if self._manifests else ZERO
            for obj in self._read_entries(path):
                self._active_count += 1
                last = obj["hash"]
            self._last_hash = last
            self._active_bytes = os.path.getsize(path)

    # ------------------------------------------------------------------ segments
    def _segment_path(self, num: int) -> str:
        return os.path.join(self.jdir, "seg-%08d.jl" % num)

    def segments(self) -> list[int]:
        nums = []
        for name in os.listdir(self.jdir):
            if name.startswith("seg-") and name.endswith(".jl"):
                try:
                    nums.append(int(name[4:12]))
                except ValueError:
                    pass
        return sorted(nums)

    def manifests(self) -> list[dict]:
        if self._manifests is None:
            self._manifests = self._read_manifests()
        return self._manifests

    def _read_manifests(self) -> list[dict]:
        out = []
        if not os.path.exists(self._manifests_path):
            return out
        with open(self._manifests_path, "rb") as fh:
            for raw in fh:
                if not raw.endswith(b"\n"):
                    break
                try:
                    out.append(json.loads(raw.decode("utf-8")))
                except ValueError as exc:
                    raise JournalError("manifests.jl: malformed line (%s)" % exc)
        for m in out:
            if m.get("v") != FORMAT_VERSION:
                raise JournalError("manifest of segment %d declares format %r, this release reads format %d"
                                   % (m.get("seg"), m.get("v"), FORMAT_VERSION))
        return out

    def _recover_torn_tail(self, path: str) -> int:
        """Une dernière ligne sans sa fin de ligne est une écriture coupée : elle
        n'a jamais été une entrée. Le fichier est ramené à la dernière entrée
        complète ; le nombre d'octets rejetés est dit.

        A last line without its newline is a torn write: it never was an entry.
        The file is brought back to the last complete entry; the rejected byte
        count is told."""
        size = os.path.getsize(path)
        if size == 0:
            return 0
        with open(path, "rb") as fh:
            fh.seek(size - 1)
            if fh.read(1) == b"\n":
                return 0
            fh.seek(0)
            data = fh.read()
        cut = data.rfind(b"\n")
        keep = cut + 1 if cut >= 0 else 0
        with open(path, "r+b") as fh:
            fh.truncate(keep)
            fh.flush()
            os.fsync(fh.fileno())
        return size - keep

    def _read_entries(self, path: str) -> Iterator[dict]:
        with open(path, "rb") as fh:
            data = fh.read()
        for raw in data.split(b"\n"):
            if not raw:
                continue
            try:
                obj = json.loads(raw.decode("utf-8"))
            except ValueError as exc:
                raise JournalError("%s: malformed line (%s)" % (os.path.basename(path), exc))
            if not isinstance(obj, dict):
                # une ligne lisible mais qui n'est pas un objet (null, [], 5, "texte") : refus nommé, jamais une faute de lecteur ·
                # a readable line that is not an object (null, [], 5, "text"): a named refusal, never a reader fault
                raise JournalError("%s: line is not a JSON object · la ligne n'est pas un objet JSON" % os.path.basename(path))
            for key in ("seq", "ts", "type", "stream", "prev", "hash", "payload"):
                if key not in obj:
                    raise JournalError("%s: entry missing '%s'" % (os.path.basename(path), key))
            # les types se lisent à la porte : un numéro qui n'en est pas (chaîne, booléen, nul) est refusé nommément ·
            # types are read at the gate: a number that is none (string, boolean, null) is refused by name
            if not isinstance(obj["seq"], int) or isinstance(obj["seq"], bool) or obj["seq"] < 1:
                raise JournalError("%s: 'seq' is not a positive integer · « seq » n'est pas un entier positif" % os.path.basename(path))
            if not all(isinstance(obj[k], str) for k in ("ts", "type", "stream", "prev", "hash")) or not isinstance(obj["payload"], dict):
                raise JournalError("%s: entry fields of wrong types · champs d'entrée d'un autre type que celui du format" % os.path.basename(path))
            yield obj

    # ------------------------------------------------------------------ état
    def head(self) -> tuple[int, str]:
        """Dernier numéro et dernier hachage, sans verrou · last seq and hash, without the lock."""
        ms = self._read_manifests()
        segs = self.segments()
        if segs:
            path = self._segment_path(segs[-1])
            seq, h = 0, ZERO
            try:
                for obj in self._read_entries(path):
                    seq, h = obj["seq"], obj["hash"]
            except JournalError:
                seq, h = 0, ZERO
            if seq:
                return seq, h
        if ms:
            return ms[-1]["last_seq"], ms[-1]["last_hash"]
        return 0, ZERO

    # ------------------------------------------------------------------ écriture
    def append(self, type: str, payload: dict | None = None, *, stream: str = "system",
               ts: str | None = None) -> Entry:
        """Ajoute une entrée ; retourne l'entrée telle qu'écrite · appends one entry."""
        if self._lock_fd is None:
            self.lock()
        payload = {} if payload is None else payload
        if not isinstance(type, str) or not type or len(type) > 128:
            raise PayloadError("type must be a non-empty string (<= 128 chars)")
        if not isinstance(stream, str) or not stream or len(stream) > 128:
            raise PayloadError("stream must be a non-empty string (<= 128 chars)")
        if not isinstance(payload, dict):
            raise PayloadError("payload must be an object")
        if len(canonical_json(payload).encode("utf-8")) > MAX_PAYLOAD_BYTES:
            raise PayloadError("payload exceeds %d bytes" % MAX_PAYLOAD_BYTES)
        seq = self._base_seq + self._active_count + 1
        prev = self._last_hash
        ts = ts or _now()
        body = {"seq": seq, "ts": ts, "type": type, "stream": stream, "prev": prev, "payload": payload}
        h = entry_hash(prev, body)
        line = (canonical_json({**body, "hash": h}) + "\n").encode("utf-8")
        path = self._segment_path(self._active)
        fd = os.open(path, os.O_WRONLY | os.O_APPEND)
        try:
            written = os.write(fd, line)
            if written != len(line):
                raise JournalError("short write on %s" % path)
            if self.fsync == "always":
                os.fsync(fd)
        finally:
            os.close(fd)
        self._active_count += 1
        self._active_bytes += len(line)
        self._last_hash = h
        if self._active_count >= self.max_entries or self._active_bytes >= self.max_bytes:
            self.seal(reason="threshold")
        return Entry(seq, ts, type, stream, prev, h, payload)

    # ------------------------------------------------------------------ scellement
    def seal(self, reason: str = "manual") -> dict | None:
        """Scelle le segment actif : manifeste signé, fichier en 0444 · seals the active segment."""
        if self._lock_fd is None:
            self.lock()
        if self._active is None or self._active_count == 0:
            return None
        seg = self._active
        path = self._segment_path(seg)
        first_seq = last_seq = 0
        first_hash = last_hash = ZERO
        count = 0
        for obj in self._read_entries(path):
            if count == 0:
                first_seq, first_hash = obj["seq"], obj["hash"]
            last_seq, last_hash = obj["seq"], obj["hash"]
            count += 1
        with open(path, "rb") as fh:
            digest = crypto.sha256(fh.read()).hex()
        prev_manifest = self._manifests[-1]["hash"] if self._manifests else ZERO
        manifest = {
            "v": FORMAT_VERSION, "seg": seg, "first_seq": first_seq, "last_seq": last_seq,
            "first_hash": first_hash, "last_hash": last_hash, "entries": count,
            "bytes": os.path.getsize(path), "sha256": digest, "sealed_at": _now(), "reason": reason,
            "prev_manifest": prev_manifest,
            "merkle_root": merkle.root_of([obj["hash"] for obj in self._read_entries(path)]).hex(),
        }
        manifest["hash"] = manifest_hash(prev_manifest, manifest)
        self._load_keys()
        if self.sign and self._seed is None:
            self.ensure_identity()
        if self._seed is not None:
            manifest["sig"] = crypto.ed25519_sign(self._seed, bytes.fromhex(manifest["hash"])).hex()
            manifest["algo"] = "ed25519"
        with open(self._manifests_path, "ab") as fh:
            fh.write((canonical_json(manifest) + "\n").encode("utf-8"))
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(path, 0o444)
        _fsync_dir(self.jdir)
        self._manifests.append(manifest)
        self._base_seq = last_seq
        self._active = None
        self._refresh()
        return manifest

    # ------------------------------------------------------------------ vérification
    def verify(self, *, against_head: tuple[int, str] | None = None,
               against_manifest: str | None = None, expected_pubkey: bytes | None = None) -> Report:
        """Revérifie tout : chaîne, segments scellés, manifestes, signatures, ancrage.

        `against_head` : (seq, hash) d'un ancrage externe — l'entrée de ce numéro
        doit porter ce hachage, sinon le journal fut réécrit ou tronqué depuis.
        """
        t0 = time.monotonic()
        rep = Report()
        prev = ZERO
        expected_seq = 1
        manifests = self._read_manifests()
        sealed = {m["seg"]: m for m in manifests}
        rep.sealed = len(manifests)
        segs = self.segments()
        last_seq_seen = 0
        last_hash_seen = ZERO
        for seg in segs:
            path = self._segment_path(seg)
            rep.segments += 1
            count = 0
            first_hash = last_hash = None
            try:
                iterator = self._read_entries(path)
                objs = list(iterator)
            except JournalError as exc:
                rep.errors.append(str(exc))
                rep.ok = False
                objs = []
            for obj in objs:
                if obj["seq"] != expected_seq:
                    rep.errors.append("seg %d: seq %d found, %d expected (removed or reordered entry)" % (seg, obj["seq"], expected_seq))
                    rep.ok = False
                if obj["prev"] != prev:
                    rep.errors.append("seg %d: entry %d: prev mismatch (rewritten or removed entry)" % (seg, obj["seq"]))
                    rep.ok = False
                body = {k: obj[k] for k in ("seq", "ts", "type", "stream", "prev", "payload")}
                if entry_hash(obj["prev"], body) != obj["hash"]:
                    rep.errors.append("seg %d: entry %d: hash mismatch (rewritten entry)" % (seg, obj["seq"]))
                    rep.ok = False
                if count == 0:
                    first_hash = obj["hash"]
                last_hash = obj["hash"]
                count += 1
                prev = obj["hash"]
                expected_seq = obj["seq"] + 1
                last_seq_seen, last_hash_seen = obj["seq"], obj["hash"]
                rep.entries += 1
            if seg in sealed:
                m = sealed[seg]
                with open(path, "rb") as fh:
                    digest = crypto.sha256(fh.read()).hex()
                # un manifeste forgé peut perdre un champ : le désaccord se nomme, jamais la faute KeyError ne se lève
                # (nommé par l'épreuve différentielle : la référence tombait, le Rust rendait un verdict)
                # a forged manifest may lose a field: the mismatch is named, the KeyError fault is never raised (named by
                # the differential trial: the reference fell, Rust returned a verdict)
                if digest != m.get("sha256"):
                    rep.errors.append("seg %d: sealed file digest mismatch (rewritten sealed segment)" % seg)
                    rep.ok = False
                if first_hash != m.get("first_hash") or last_hash != m.get("last_hash") or count != m.get("entries"):
                    rep.errors.append("seg %d: sealed bounds mismatch" % seg)
                    rep.ok = False
                # un hachage d'entrée qui n'est plus 64 caractères hexadécimaux se nomme, il ne fait pas
                # pas tomber le vérificateur (faute nommée par le croisement avec l'implantation Rust)
                # an entry hash that is no longer 64 hex characters is named, it does not bring the
                # verifier down (a fault named by the crossing with the Rust implementation)
                hashes = [obj["hash"] for obj in objs]
                if all(isinstance(h, str) and len(h) == 64 and all(c in "0123456789abcdef" for c in h) for h in hashes):
                    if m.get("merkle_root") != merkle.root_of(hashes).hex():
                        rep.errors.append("seg %d: Merkle root mismatch (sealed segment rewritten or manifest forged)" % seg)
                        rep.ok = False
                else:
                    rep.errors.append("seg %d: malformed entry hash (not 64 lowercase hex characters)" % seg)
                    rep.ok = False
                if _mode(path) & 0o222:
                    rep.errors.append("seg %d: sealed segment is writable" % seg)
                    rep.ok = False
            elif seg != segs[-1]:
                rep.errors.append("seg %d: unsealed segment before the last one" % seg)
                rep.ok = False
        self._load_keys()
        pub = expected_pubkey or self._pubkey
        prev_m = ZERO
        for m in manifests:
            mseg = m.get("seg")
            mseg = mseg if isinstance(mseg, int) else "?"
            prev_manifest = m.get("prev_manifest")
            if prev_manifest != prev_m:
                rep.errors.append("manifest seg %s: prev_manifest mismatch" % mseg)
                rep.ok = False
            if not isinstance(prev_manifest, str):
                prev_manifest = ""
            body = {k: v for k, v in m.items() if k not in ("hash", "sig", "algo")}
            if manifest_hash(prev_manifest, body) != m.get("hash"):
                rep.errors.append("manifest seg %s: hash mismatch" % mseg)
                rep.ok = False
            if "sig" in m:
                mhash, msig = m.get("hash"), m.get("sig")
                if pub is None:
                    rep.errors.append("manifest seg %s: signed but no public key is known" % mseg)
                    rep.ok = False
                elif not isinstance(mhash, str) or not isinstance(msig, str):
                    rep.errors.append("manifest seg %s: signature malformed (hash or sig is not a string)" % mseg)
                    rep.ok = False
                else:
                    try:
                        holds = crypto.ed25519_verify(pub, bytes.fromhex(mhash), bytes.fromhex(msig))
                    except (ValueError, TypeError):
                        holds = False
                    if not holds:
                        rep.errors.append("manifest seg %s: signature invalid" % mseg)
                        rep.ok = False
            mhash = m.get("hash") if isinstance(m.get("hash"), str) else ""
            prev_m = mhash
            rep.last_manifest_hash = mhash
            if "sig" in m:
                rep.signed = True
        rep.head_seq, rep.head_hash = last_seq_seen, last_hash_seen
        if rep.head_seq == 0 and manifests:
            last = manifests[-1]
            rep.head_seq = last.get("last_seq") if isinstance(last.get("last_seq"), int) else 0
            rep.head_hash = last.get("last_hash") if isinstance(last.get("last_hash"), str) else ZERO
        if against_head is not None:
            aseq, ahash = against_head
            if aseq > rep.head_seq:
                rep.errors.append("anchor: entry %d missing (journal truncated: last seq %d)" % (aseq, rep.head_seq))
                rep.ok = False
            else:
                found = None
                for seg in segs:
                    for obj in self._read_entries(self._segment_path(seg)):
                        if obj["seq"] == aseq:
                            found = obj["hash"]
                if found != ahash:
                    rep.errors.append("anchor: entry %d differs from the external anchor" % aseq)
                    rep.ok = False
        if against_manifest is not None and not any(m["hash"] == against_manifest for m in manifests):
            rep.errors.append("anchor: manifest %s… absent from the chain" % against_manifest[:12])
            rep.ok = False
        rep.duration_s = time.monotonic() - t0
        return rep

    def anchor(self) -> dict:
        """L'état à publier hors de la machine · the state to publish outside the machine."""
        rep = self.verify()
        return {
            "v": FORMAT_VERSION, "head_seq": rep.head_seq, "head_hash": rep.head_hash,
            "last_manifest_hash": rep.last_manifest_hash, "manifests": rep.sealed,
            "public_key": (self.public_key() or b"").hex() or None, "verified_ok": rep.ok,
        }

    # ------------------------------------------------------------------ divulgation sélective · selective disclosure
    def proof(self, seq: int) -> dict:
        """Une entrée, sa preuve d'inclusion de Merkle et le manifeste signé de son
        segment — de quoi vérifier un acte sans livrer le journal."""
        manifests = self._read_manifests()
        m = next((x for x in manifests if x["first_seq"] <= seq <= x["last_seq"]), None)
        if m is None:
            raise JournalError("entry %d is not in a sealed segment — seal it first ('triade seal')" % seq)
        objs = list(self._read_entries(self._segment_path(m["seg"])))
        index = seq - m["first_seq"]
        return {
            "v": FORMAT_VERSION, "seg": m["seg"], "seq": seq, "entry": objs[index],
            "merkle_path": merkle.inclusion_proof([o["hash"] for o in objs], index),
            "manifest": m, "manifest_chain": [x["hash"] for x in manifests],
        }

    @staticmethod
    def verify_proof(proof: dict, expected_pubkey: bytes | None = None) -> Report:
        """Vérifie une preuve de divulgation sélective · verifies a selective-disclosure proof.

        Une preuve forgée peut perdre un champ, ou en porter un qui ne se décode pas : la faute se nomme, jamais la faute
        KeyError, TypeError ou ValueError ne se lève — les genres d'erreur sont ceux du lecteur Rust, nommés par les
        vecteurs gelés de la preuve (`conformity/fixtures/proof/`).
        A forged proof may lose a field, or carry one that does not decode: the fault is named, the KeyError, TypeError or
        ValueError fault is never raised — the error kinds are the Rust reader's, named by the proof's frozen vectors
        (`conformity/fixtures/proof/`)."""
        rep = Report()
        if not isinstance(proof.get("entry"), dict):
            rep.errors.append("proof: entry missing")
            rep.ok = False
            return rep
        if not isinstance(proof.get("manifest"), dict):
            rep.errors.append("proof: manifest absent")
            rep.ok = False
            return rep
        e, m = proof["entry"], proof["manifest"]
        eseg = e.get("seq") if isinstance(e.get("seq"), int) else "?"
        mseg = m.get("seg") if isinstance(m.get("seg"), int) else "?"
        body = {k: e.get(k) for k in ("seq", "ts", "type", "stream", "prev", "payload")}
        if any(k not in e for k in body):
            rep.errors.append("entry %s: malformed" % eseg)
        elif entry_hash(e["prev"] if isinstance(e["prev"], str) else "", body) != e["hash"]:
            rep.errors.append("entry %s: hash mismatch" % eseg)
        if not merkle.verify_proof(e.get("hash") if isinstance(e.get("hash"), str) else "", proof.get("merkle_path") or [], m.get("merkle_root", "")):
            rep.errors.append("entry %s: Merkle inclusion proof does not reach the manifest root" % eseg)
        mbody = {k: v for k, v in m.items() if k not in ("hash", "sig", "algo")}
        prev_manifest = m.get("prev_manifest") if isinstance(m.get("prev_manifest"), str) else ""
        if manifest_hash(prev_manifest, mbody) != m.get("hash"):
            rep.errors.append("manifest seg %s: hash mismatch" % mseg)
        msig = m.get("sig")
        if not isinstance(msig, str):
            rep.errors.append("manifest seg %s: unsigned" % mseg)
        else:
            pub = expected_pubkey
            mhash = m.get("hash") if isinstance(m.get("hash"), str) else ""
            if pub is None:
                rep.errors.append("manifest seg %s: no expected public key given — the proof is not bound to an identity" % mseg)
            else:
                try:
                    holds = crypto.ed25519_verify(pub, bytes.fromhex(mhash), bytes.fromhex(msig))
                except ValueError:
                    holds = False
                if not holds:
                    rep.errors.append("manifest seg %s: signature invalid for the expected public key" % mseg)
        rep.ok = not rep.errors
        rep.head_seq, rep.head_hash = e.get("seq"), e.get("hash")
        return rep

    def iter_entries(self) -> Iterator[dict]:
        for seg in self.segments():
            yield from self._read_entries(self._segment_path(seg))

    def read(self, since_seq: int = 0) -> Iterator[dict]:
        for obj in self.iter_entries():
            if obj["seq"] > since_seq:
                yield obj


__all__ = ["Journal", "JournalError", "PayloadError", "Report", "Entry", "canonical_json", "entry_hash", "manifest_hash",
           "ZERO", "FORMAT_VERSION", "FORMAT_MARKER", "MAX_SAFE_INT"]
