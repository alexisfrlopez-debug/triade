"""TRIADE v2 — les sessions IA : effacement par destruction de clé et reprise vérifiable.

Le journal ne supprime rien ; le droit à l'effacement s'obtient autrement :
chaque session possède sa propre clé de données (SDK, 32 octets) ; seuls des
textes chiffrés entrent au journal ; la clé, voilée par une clé d'enveloppe
(KEK), vit dans un magasin de clés HORS du journal — le seul endroit mutable
du domicile. Détruire une session = écraser sa clé voilée et consigner la
destruction au journal : les entrées restent (la chaîne demeure intacte), leur
contenu devient illisible pour toujours.

The journal deletes nothing; the right to erasure is obtained otherwise: each
session owns a data key (SDK); only ciphertexts enter the journal; the key,
wrapped by a key-encryption key (KEK), lives in a key store OUTSIDE the journal
— the home's only mutable place. Destroying a session overwrites its wrapped
key and records the destruction: the entries stay (the chain stays intact),
their content is unreadable forever.
"""
from __future__ import annotations

import datetime as _dt
import hmac
import json
import os
import secrets
from typing import Any

from . import crypto, fsinfo
from .journal import Journal, JournalError, PayloadError, canonical_json, entry_hash


class SessionError(Exception):
    """Erreur de session · session error."""


class KeyDestroyed(SessionError):
    """La clé de la session fut détruite · the session's key was destroyed."""


class WrongPassphrase(SessionError):
    """La phrase secrète ne déballe pas le magasin · the passphrase does not open the store."""


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "Z"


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


class SessionStore:
    """Le magasin des sessions IA d'un journal · the AI session store of a journal."""

    CHECK_PLAINTEXT = b"triade-kek-check-v1"

    @staticmethod
    def _aad(sid: str, kind: str) -> bytes:
        """Donnée associée : un enregistement d'une sorte ne passe pas pour une autre ·
        associated data: a record of one kind cannot pose as another."""
        return ("TRIADE-v2/session/%s/%s" % (sid, kind)).encode("utf-8")

    def __init__(self, journal: Journal):
        self.j = journal
        self.keys_dir = os.path.join(journal.home, "keys", "sessions")
        os.makedirs(self.keys_dir, mode=0o700, exist_ok=True)
        self._kek: bytes | None = None
        self._sdks: dict[str, bytes] = {}

    # ------------------------------------------------------------------ KEK
    @property
    def kek_source(self) -> str | None:
        kdir = self.j.kdir
        if os.path.exists(os.path.join(kdir, "kek.bin")):
            return "file"
        if os.path.exists(os.path.join(kdir, "kek.json")):
            return "passphrase"
        return None

    def _new_kek(self) -> bytes:
        return crypto.random_bytes(32)

    def _kek_check(self, kek: bytes) -> tuple[bytes, bytes]:
        nonce = crypto.random_bytes(12)
        return nonce, crypto.aead_encrypt(kek, nonce, self.CHECK_PLAINTEXT)

    def setup_passphrase(self, passphrase: str) -> None:
        """Pose l'enveloppe à phrase secrète (scrypt N = 2^17) · sets the passphrase envelope."""
        kdir = self.j.kdir
        if os.path.exists(os.path.join(kdir, "kek.bin")):
            raise SessionError("a file-based KEK already exists; remove it to use a passphrase")
        salt = crypto.random_bytes(16)
        kdf = crypto.kdf_available()
        kek = crypto.derive_key(passphrase, salt, kdf)
        nonce, check = self._kek_check(kek)
        record = {"v": 1, "kdf": kdf, "salt": salt.hex(), "check_nonce": nonce.hex(), "check": check.hex()}
        tmp = os.path.join(kdir, "kek.json.tmp")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        os.write(fd, (json.dumps(record, sort_keys=True) + "\n").encode())
        os.fsync(fd)
        os.close(fd)
        os.replace(tmp, os.path.join(kdir, "kek.json"))
        self._kek = kek

    def setup_file(self, path: str | None = None) -> str:
        """Pose l'enveloppe en fichier (32 octets, 0600) hors du profil · sets a file-based envelope."""
        path = path or os.path.join(self.j.kdir, "kek.bin")
        if os.path.exists(path):
            raise SessionError("KEK file already exists: %s" % path)
        kek = self._new_kek()
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.write(fd, kek)
        os.fsync(fd)
        os.close(fd)
        self._kek = kek
        return path

    def unlock(self, passphrase: str | None = None, kek_file: str | None = None) -> None:
        """Déballe l'enveloppe en mémoire (jamais sur disque en clair) · unwraps the KEK in memory."""
        if kek_file:
            with open(kek_file, "rb") as fh:
                kek = fh.read(32)
            if len(kek) != 32:
                raise SessionError("KEK file must hold exactly 32 bytes")
            self._kek = kek
            return
        kdir = self.j.kdir
        bin_path = os.path.join(kdir, "kek.bin")
        json_path = os.path.join(kdir, "kek.json")
        if os.path.exists(bin_path):
            with open(bin_path, "rb") as fh:
                kek = fh.read(32)
            if len(kek) != 32:
                raise SessionError("KEK file must hold exactly 32 bytes")
            self._kek = kek
            return
        if os.path.exists(json_path):
            if passphrase is None:
                raise SessionError("the key store is sealed by a passphrase")
            with open(json_path, "r", encoding="utf-8") as fh:
                rec = json.load(fh)
            kek = crypto.derive_key(passphrase, bytes.fromhex(rec["salt"]), rec["kdf"])
            try:
                plain = crypto.aead_decrypt(kek, bytes.fromhex(rec["check_nonce"]), bytes.fromhex(rec["check"]))
            except crypto.InvalidTag:
                raise WrongPassphrase("the passphrase does not open the key store")
            if plain != self.CHECK_PLAINTEXT:
                raise WrongPassphrase("the passphrase does not open the key store")
            self._kek = kek
            return
        raise SessionError("no key store: call setup_passphrase() or setup_file() first")

    def lock(self) -> None:
        buf = bytearray(self._kek) if self._kek else bytearray()
        crypto.zeroize(buf)
        self._kek = None
        for k in list(self._sdks):
            crypto.zeroize(bytearray(self._sdks.pop(k)))

    @property
    def unlocked(self) -> bool:
        return self._kek is not None

    # ------------------------------------------------------------------ SDK
    def _wrapped_path(self, sid: str) -> str:
        if not sid or not all(c.isalnum() or c in "-_" for c in sid) or len(sid) > 64:
            raise SessionError("invalid session id (alphanumerics, '-' and '_', <= 64 chars)")
        return os.path.join(self.keys_dir, sid + ".wrapped")

    def _sdk(self, sid: str) -> bytes:
        if sid in self._sdks:
            return self._sdks[sid]
        path = self._wrapped_path(sid)
        if not os.path.exists(path):
            raise KeyDestroyed("no key for session %s (destroyed or never created)" % sid)
        if self._kek is None:
            raise SessionError("the key store is locked")
        with open(path, "rb") as fh:
            blob = fh.read()
        if len(blob) != 12 + 32 + 16:
            raise SessionError("wrapped key of %s is malformed" % sid)
        try:
            sdk = crypto.aead_decrypt(self._kek, blob[:12], blob[12:], sid.encode("ascii"))
        except crypto.InvalidTag:
            raise KeyDestroyed("the wrapped key of session %s does not open" % sid)
        self._sdks[sid] = sdk
        return sdk

    # ------------------------------------------------------------------ opérations
    def create(self, sid: str | None = None, title: str | None = None) -> str:
        """Crée une session : sa clé naît au magasin, l'acte entre au journal · creates a session."""
        sid = sid or ("s-" + secrets.token_hex(6))
        path = self._wrapped_path(sid)
        if os.path.exists(path):
            raise SessionError("session %s already exists" % sid)
        if self._kek is None:
            self.unlock()
        sdk = crypto.random_bytes(32)
        nonce = crypto.random_bytes(12)
        wrapped = nonce + crypto.aead_encrypt(self._kek, nonce, sdk, sid.encode("ascii"))
        tmp = path + ".tmp"
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.write(fd, wrapped)
        os.fsync(fd)
        os.close(fd)
        os.replace(tmp, path)
        self._sdks[sid] = sdk
        # le titre est un nom de fichier : il entre au journal SCELLÉ, comme les tours
        # the title is a file name: it enters the journal SEALED, like the turns
        meta = self._seal_record(sid, "meta", {"title": title, "created_at": _now()})
        with self.j:
            self.j.append("session.created", {"sid": sid, "key_fingerprint": crypto.sha256(wrapped).hex()[:16], "meta": meta}, stream="ai:" + sid)
        return sid

    def _seal_record(self, sid: str, kind: str, plaintext: dict) -> dict:
        sdk = self._sdk(sid)
        nonce = crypto.random_bytes(12)
        ct = crypto.aead_encrypt(sdk, nonce, canonical_json(plaintext).encode("utf-8"), self._aad(sid, kind))
        return {"sid": sid, "nonce": nonce.hex(), "ct": ct.hex()}

    def _seal(self, sid: str, plaintext: dict) -> dict:
        return self._seal_record(sid, "turn", plaintext)

    def _open_record(self, rec: dict, kind: str) -> dict:
        sid = rec["sid"]
        sdk = self._sdk(sid)
        pt = crypto.aead_decrypt(sdk, bytes.fromhex(rec["nonce"]), bytes.fromhex(rec["ct"]), self._aad(sid, kind))
        return json.loads(pt.decode("utf-8"))

    def _open(self, rec: dict) -> dict:
        return self._open_record(rec, "turn")

    def title(self, sid: str) -> str | None:
        """Le titre d'une session — seulement magasin ouvert ; fermé, None."""
        if not self.unlocked:
            return None
        with self.j:
            for obj in self.j.read():
                if obj["stream"] == "ai:" + sid and obj["type"] == "session.created":
                    meta = obj["payload"].get("meta")
                    return self._open_record(meta, "meta").get("title") if meta else None
        return None

    def append_turn(self, sid: str, role: str, text: str, meta: dict | None = None) -> int:
        """Ajoute un tour (chiffré) · appends an (encrypted) turn."""
        if role not in ("user", "assistant", "system", "tool"):
            raise PayloadError("role must be user, assistant, system or tool")
        rec = self._seal(sid, {"role": role, "text": text, "meta": meta or {}, "at": _now()})
        with self.j:
            e = self.j.append("session.turn", rec, stream="ai:" + sid)
        return e.seq

    def checkpoint(self, sid: str, state: dict) -> int:
        """Pose un bloc de reprise (chiffré) · lays an (encrypted) resume block."""
        rec = self._seal_record(sid, "checkpoint", {"state": state, "at": _now()})
        with self.j:
            e = self.j.append("session.checkpoint", rec, stream="ai:" + sid)
        return e.seq

    def read(self, sid: str) -> list[dict]:
        with self.j:
            out = []
            for obj in self.j.read():
                if obj["stream"] == "ai:" + sid and obj["type"] == "session.turn":
                    out.append(self._open(obj["payload"]))
            return out

    def resume(self, sid: str) -> dict:
        """Rejoue la session depuis le journal et dit jusqu'où, à quel hachage ·
        replays the session from the journal and tells how far, at which hash."""
        turns = []
        state = None
        last_checkpoint_seq = 0
        head_seq, head_hash = 0, "0" * 64
        with self.j:
            for obj in self.j.read():
                head_seq, head_hash = obj["seq"], obj["hash"]
                if obj["stream"] != "ai:" + sid:
                    continue
                if obj["type"] == "session.turn":
                    turns.append(self._open(obj["payload"]))
                elif obj["type"] == "session.checkpoint":
                    state = self._open_record(obj["payload"], "checkpoint")["state"]
                    last_checkpoint_seq = obj["seq"]
                elif obj["type"] == "session.key.destroyed":
                    raise KeyDestroyed("session %s was destroyed at seq %d" % (sid, obj["seq"]))
        rep = self.j.verify(against_head=(head_seq, head_hash))
        return {
            "sid": sid, "state": state, "turns": turns, "turn_count": len(turns),
            "last_checkpoint_seq": last_checkpoint_seq, "replayed_to": head_seq, "head_hash": head_hash,
            "verified": rep.ok,
        }

    def destroy(self, sid: str) -> int:
        """Efface par destruction de clé · erases by key destruction."""
        path = self._wrapped_path(sid)
        if not os.path.exists(path):
            raise KeyDestroyed("no key for session %s (already destroyed or never created)" % sid)
        with open(path, "rb") as fh:
            wrapped = fh.read()
        fingerprint = crypto.sha256(wrapped).hex()[:16]
        risk = fsinfo.erasure_risk(self.keys_dir)
        # écrasement du matériel voilé, puis retrait · overwrite the wrapped material, then remove
        with open(path, "r+b") as fh:
            fh.write(b"\x00" * len(wrapped))
            fh.flush()
            os.fsync(fh.fileno())
        os.remove(path)
        _fsync_dir(self.keys_dir)
        self._sdks.pop(sid, None)
        # le certificat d'effacement : ce qui fut détruit, comment, et le risque de résidu
        # lu sur le support même — dit, jamais tu
        # the erasure certificate: what was destroyed, how, and the residue risk read on
        # the very medium — said, never hidden
        certificate = {
            "sid": sid, "key_fingerprint": fingerprint, "method": "overwrite-then-unlink",
            "key_filesystem": risk["filesystem"], "residue_risk": risk["residue"],
            "bytes": len(wrapped), "destroyed_at": _now(),
        }
        with self.j:
            e = self.j.append("session.key.destroyed", certificate, stream="ai:" + sid)
        return e.seq

    def list(self) -> list[dict]:
        """Métadonnées seules — jamais de clair · metadata only, never plaintext."""
        out = {}
        for name in os.listdir(self.keys_dir):
            if name.endswith(".wrapped"):
                out[name[:-8]] = {"sid": name[:-8], "key": "present"}
        with self.j:
            for obj in self.j.read():
                if not obj["stream"].startswith("ai:"):
                    continue
                sid = obj["stream"][3:]
                rec = out.setdefault(sid, {"sid": sid, "key": "destroyed" if obj["type"] == "session.key.destroyed" else "absent"})
                if obj["type"] == "session.created":
                    rec["created_at"] = obj["ts"]
                    rec["title_sealed"] = True
                elif obj["type"] == "session.key.destroyed":
                    rec["key"] = "destroyed"
                    rec["destroyed_at"] = obj["ts"]
                elif obj["type"] == "session.turn":
                    rec["turns"] = rec.get("turns", 0) + 1
                elif obj["type"] == "session.checkpoint":
                    rec["checkpoints"] = rec.get("checkpoints", 0) + 1
        if self.unlocked:
            for sid, rec in out.items():
                try:
                    rec["title"] = self.title(sid)
                except (KeyDestroyed, SessionError, crypto.InvalidTag):
                    rec["title"] = None
        return [out[k] for k in sorted(out)]


__all__ = ["SessionStore", "SessionError", "KeyDestroyed", "WrongPassphrase"]
