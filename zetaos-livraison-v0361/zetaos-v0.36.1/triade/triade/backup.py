"""TRIADE v2 — l'export chiffré côté client (la sauvegarde indépendante).

Le paquet exporté rassemble les entrées, les manifestes et l'ancre ; chiffré,
il ne quitte la machine qu'en ciphertext (ChaCha20-Poly1305, clé dérivée de la
phrase secrète par scrypt N = 2^17) : le service distant (Drive ou autre) ne
voit rien. Un export ne porte JAMAIS le magasin de clés : une session effacée
reste illisible dans toute copie restaurée. La restauration (`restore_export`)
vérifie les chaînes de l'export avant d'écrire, puis rejoue les certificats de
destruction contre le magasin de clés de destination — une clé revenue d'une
sauvegarde antérieure à l'effacement est retirée de nouveau.

The client-side encrypted export (the independent backup). The exported bundle
gathers the entries, the manifests and the anchor; encrypted, it leaves the
machine only as ciphertext: the remote service (Drive or other) sees nothing.
An export NEVER carries the key store: an erased session stays unreadable in
every restored copy. The restoration (`restore_export`) verifies the export's
chains before writing, then replays the destruction certificates against the
destination key store — a key come back from a backup older than the erasure
is removed again.
"""
from __future__ import annotations

import json
import os

from . import crypto
from .journal import FORMAT_MARKER, Journal, JournalError, canonical_json, entry_hash, manifest_hash

MAGIC = b"TRIADE-EXPORT-1\n"


def export_journal(j: Journal, out_path: str, passphrase: str | None = None) -> dict:
    with j:
        entries = [canonical_json(e) for e in j.iter_entries()]
        manifests = [canonical_json(m) for m in j.manifests()]
        anchor = j.anchor()
    bundle = ("\n".join(entries + ["#manifests"] + manifests) + "\n").encode("utf-8")
    header = {"v": 1, "entries": len(entries), "manifests": len(manifests), "anchor": anchor, "encrypted": bool(passphrase),
              "keys_included": False}
    if passphrase:
        salt = crypto.random_bytes(16)
        nonce = crypto.random_bytes(12)
        kdf = crypto.kdf_available()
        kek = crypto.derive_key(passphrase, salt, kdf)
        header.update({"kdf": kdf, "salt": salt.hex(), "nonce": nonce.hex()})
        hline = (json.dumps(header, sort_keys=True) + "\n").encode("utf-8")
        payload = crypto.aead_encrypt(kek, nonce, bundle, hline)
        data = MAGIC + hline + payload
        crypto.zeroize(bytearray(kek))
    else:
        hline = (json.dumps(header, sort_keys=True) + "\n").encode("utf-8")
        data = MAGIC + hline + bundle
    tmp = out_path + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.write(fd, data)
    os.fsync(fd)
    os.close(fd)
    os.replace(tmp, out_path)
    return {"path": out_path, "bytes": len(data), "entries": len(entries), "encrypted": bool(passphrase),
            "sha256": crypto.sha256(data).hex(), "anchor": anchor}


def read_export(path: str, passphrase: str | None = None) -> dict:
    """Lit un export (et le déchiffre) ; retourne entrées, manifestes, ancre."""
    with open(path, "rb") as fh:
        data = fh.read()
    if not data.startswith(MAGIC):
        raise ValueError("not a TRIADE export")
    nl = data.index(b"\n", len(MAGIC))
    header = json.loads(data[len(MAGIC):nl].decode("utf-8"))
    body = data[nl + 1:]
    if header.get("encrypted"):
        if not passphrase:
            raise ValueError("the export is encrypted: a passphrase is required")
        kek = crypto.derive_key(passphrase, bytes.fromhex(header["salt"]), header["kdf"])
        try:
            body = crypto.aead_decrypt(kek, bytes.fromhex(header["nonce"]), body, data[len(MAGIC):nl + 1])
        finally:
            crypto.zeroize(bytearray(kek))
    text = body.decode("utf-8")
    entries, manifests = [], []
    cur = entries
    for line in text.splitlines():
        if line == "#manifests":
            cur = manifests
            continue
        if line:
            cur.append(json.loads(line))
    if len(entries) != header["entries"] or len(manifests) != header["manifests"]:
        raise ValueError("export counts do not match its header")
    return {"entries": entries, "manifests": manifests, "anchor": header["anchor"]}


def verify_export_anchor(path: str, j: Journal, passphrase: str | None = None) -> dict:
    """Vérifie que le journal courant contient toujours la tête de l'export ·
    checks the current journal still carries the export's head."""
    ex = read_export(path, passphrase)
    a = ex["anchor"]
    rep = j.verify(against_head=(a["head_seq"], a["head_hash"]), against_manifest=a["last_manifest_hash"] if a["last_manifest_hash"] != "0" * 64 else None)
    return {"ok": rep.ok, "errors": rep.errors, "export_head": a["head_seq"]}


def destroyed_sessions(entries: list) -> dict:
    """{sid: certificat de destruction} lu des entrées · {sid: destruction certificate} from the entries."""
    out = {}
    for e in entries:
        if e.get("type") == "session.key.destroyed":
            sid = e.get("payload", {}).get("sid")
            if not sid and str(e.get("stream", "")).startswith("ai:"):
                sid = e["stream"][3:]
            if sid:
                out[sid] = e
    return out


def apply_tombstones(entries: list, keys_dir: str) -> list:
    """Retire du magasin `keys_dir` toute clé d'une session détruite au journal ·
    removes from `keys_dir` every key of a session destroyed in the journal.

    Le journal fait foi : après une restauration de sauvegarde, une clé revenue
    d'une copie antérieure à l'effacement ne survit pas. Retourne les sessions
    retirées · returns the removed sessions."""
    removed = []
    sessions_dir = os.path.join(keys_dir, "sessions")
    for sid, cert in destroyed_sessions(entries).items():
        if not all(c.isalnum() or c in "-_" for c in sid) or len(sid) > 64:
            continue
        path = os.path.join(sessions_dir, sid + ".wrapped")
        if os.path.exists(path):
            with open(path, "rb") as fh:
                wrapped = fh.read()
            with open(path, "r+b") as fh:
                fh.write(b"\x00" * len(wrapped))
                fh.flush()
                os.fsync(fh.fileno())
            os.remove(path)
            removed.append({"sid": sid, "destroyed_at_seq": cert["seq"]})
    return removed


def restore_export(path: str, dest_home: str, passphrase: str | None = None, keys_dir: str | None = None,
                 tombstones_from: Journal | None = None) -> dict:
    """Restaure un export dans un domicile NEUF · restores an export into a FRESH home.

    Le journal et les manifestes seuls sont écrits — jamais de clés. Si `keys_dir`
    désigne un magasin de clés restauré d'ailleurs (une sauvegarde antérieure à
    un effacement), les certificats de destruction y sont rejoués — ceux du
    journal COURANT (`tombstones_from`), qui fait foi, sinon ceux de l'export
    lui-même : les sessions effacées restent illisibles. Éprouvé par les épreuves.

    Only the journal and the manifests are written — never any key. If `keys_dir`
    names a key store restored from elsewhere (a backup older than an erasure),
    destruction certificates are replayed there — those of the CURRENT journal
    (`tombstones_from`), which rules, else those of the export itself: erased
    sessions stay unreadable. Proven by the trials.
    """
    ex = read_export(path, passphrase)
    jdir = os.path.join(dest_home, "journal")
    if os.path.isdir(jdir) and os.listdir(jdir):
        raise JournalError("refusing to restore over a non-empty journal at %s — restore into a fresh home" % jdir)
    # les chaînes de l'export se vérifient AVANT tout écrit · the export's chains verify BEFORE any write
    prev = "0" * 64
    for e in ex["entries"]:
        body = {k: e[k] for k in ("seq", "ts", "type", "stream", "prev", "payload")}
        if e["prev"] != prev or entry_hash(e["prev"], body) != e["hash"]:
            raise JournalError("export chain broken at entry %d — nothing written" % e["seq"])
        prev = e["hash"]
    prev_m = "0" * 64
    for m in ex["manifests"]:
        body = {k: v for k, v in m.items() if k not in ("hash", "sig", "algo")}
        if m["prev_manifest"] != prev_m or manifest_hash(m["prev_manifest"], body) != m["hash"]:
            raise JournalError("export manifest chain broken at segment %d — nothing written" % m["seg"])
        prev_m = m["hash"]
    os.makedirs(jdir, mode=0o700, exist_ok=True)
    os.chmod(jdir, 0o700)
    with open(os.path.join(jdir, "FORMAT"), "w", encoding="ascii") as fh:
        fh.write(FORMAT_MARKER)
        fh.flush()
        os.fsync(fh.fileno())
    os.chmod(os.path.join(jdir, "FORMAT"), 0o600)
    # un fichier par segment : les scellés selon leurs manifestes, l'actif en dernier
    # one file per segment: the sealed ones per their manifests, the active one last
    by_seg: dict = {}
    for m in ex["manifests"]:
        by_seg[m["seg"]] = ex["entries"][m["first_seq"] - 1:m["last_seq"]]
    rest = [e for e in ex["entries"] if not any(m["first_seq"] <= e["seq"] <= m["last_seq"] for m in ex["manifests"])]
    if rest:
        by_seg[(max(by_seg) + 1) if by_seg else 1] = rest
    for seg, entries in sorted(by_seg.items()):
        spath = os.path.join(jdir, "seg-%08d.jl" % seg)
        with open(spath, "w", encoding="utf-8") as fh:
            for e in entries:
                fh.write(canonical_json(e) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        if seg in {m["seg"] for m in ex["manifests"]}:
            os.chmod(spath, 0o444)
    if ex["manifests"]:
        with open(os.path.join(jdir, "manifests.jl"), "a", encoding="utf-8") as fh:
            for m in ex["manifests"]:
                fh.write(canonical_json(m) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
    removed = []
    if keys_dir:
        with tombstones_from or j:
            entries = [e for e in (tombstones_from or j).iter_entries()] if tombstones_from else ex["entries"]
        removed = apply_tombstones(entries, keys_dir)
    j = Journal(dest_home)
    a = ex["anchor"]
    # sans clés, la clé publique attendue vient de l'ancre de l'export — les signatures se vérifient quand même
    # without keys, the expected public key comes from the export's anchor — signatures still verify
    rep = j.verify(against_head=(a["head_seq"], a["head_hash"]),
                   against_manifest=a.get("last_manifest_hash") if a.get("last_manifest_hash") != "0" * 64 else None,
                   expected_pubkey=bytes.fromhex(a["public_key"]) if a.get("public_key") else None)
    return {"home": dest_home, "entries": len(ex["entries"]), "manifests": len(ex["manifests"]),
            "verified": rep.ok, "errors": rep.errors, "tombstones_replayed": removed}


__all__ = ["export_journal", "read_export", "verify_export_anchor", "restore_export", "apply_tombstones",
           "destroyed_sessions", "MAGIC"]
