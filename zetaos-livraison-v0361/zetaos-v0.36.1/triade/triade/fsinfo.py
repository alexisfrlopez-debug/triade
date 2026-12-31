"""TRIADE v2 — le système de fichiers des clés, lu sans rien présumer · the keys'
filesystem, read without presuming.

L'effacement par destruction de clé suppose que l'écrasement d'un fichier
détruit ses octets. Ce n'est vrai que sur certains supports : sur un système
à écriture différée (btrfs, ZFS, superpositions de conteneurs), l'écrasement
écrit une copie neuve et laisse l'ancienne aux blocs libres ; sur une mémoire
flash (SSD, eMMC, NVMe), l'usure régulière garde elle aussi des copies
physiques. La destruction reste cryptographiquement réelle — la clé ne vit
plus nulle part où le système la lise — mais ses octets peuvent subsister sur
le support, lisibles par qui l'examine physiquement. Le certificat d'effacement
dit ce risque, lu sur la machine même, plutôt que de le taire.

Erasure by key destruction presumes that overwriting a file destroys its
bytes. That holds only on some media: on a copy-on-write filesystem (btrfs,
ZFS, container overlays) the overwrite writes a new copy and leaves the old one
in free blocks; on flash memory (SSD, eMMC, NVMe) wear-levelling likewise keeps
physical copies. The destruction remains cryptographically real — the key no
longer lives anywhere the system reads it — but its bytes may subsist on the
medium, readable by whoever examines it physically. The erasure certificate
states this risk, read on the very machine, rather than hiding it.
"""
from __future__ import annotations

import os
import re

#: systèmes à écriture différée · copy-on-write filesystems
COW_TYPES = {"btrfs", "zfs", "overlay", "overlayfs", "bcachefs"}

#: risque par type · risk by type
_RISK = {
    "tmpfs": "none", "ramfs": "none", "devtmpfs": "none",
    "btrfs": "copy-on-write", "zfs": "copy-on-write", "bcachefs": "copy-on-write",
    "overlay": "copy-on-write", "overlayfs": "copy-on-write",
}


def _mount_table() -> list[tuple[str, str, str]]:
    """(point de montage, type, options) lus de /proc/mounts · read from /proc/mounts."""
    out = []
    try:
        with open("/proc/mounts", "r", encoding="utf-8") as fh:
            for line in fh:
                parts = line.split()
                if len(parts) >= 4:
                    out.append((_unescape(parts[1]), parts[2], parts[3]))
    except OSError:
        pass
    return out


def _unescape(s: str) -> str:
    # /proc/mounts échappe l'espace, la tabulation, etc. en \0xx · escapes space, tab, etc. as \0xx
    return re.sub(r"\\([0-7]{3})", lambda m: chr(int(m.group(1), 8)), s)


def filesystem_type(path: str) -> str:
    """Le type du système de fichiers qui porte `path` · the filesystem type holding `path`."""
    try:
        st = os.stat(path)
    except OSError:
        # le dossier n'existe pas encore : son parent fait foi · the folder does not exist yet: its parent rules
        parent = os.path.dirname(os.path.abspath(path))
        if not parent or parent == path:
            return "unknown"
        return filesystem_type(parent)
    target = os.path.abspath(path)
    best = ("", "unknown")
    for mount, fstype, _opts in _mount_table():
        if (target == mount or target.startswith(mount.rstrip("/") + "/")) and len(mount) > len(best[0]):
            best = (mount, fstype)
    return best[1] or "unknown"


def flash_backed(path: str) -> str:
    """"yes" | "no" | "unknown" : le support tourne-t-il ? · does the medium rotate?"""
    try:
        st = os.stat(path)
    except OSError:
        return "unknown"
    base = "/sys/dev/block/%d:%d" % (os.major(st.st_dev), os.minor(st.st_dev))
    try:
        real = os.path.realpath(base)
    except OSError:
        return "unknown"
    candidates = [real]
    # un volume logique (dm-N, LVM, LUKS) tient ses données sur un support sous-jacent
    # a logical volume (dm-N, LVM, LUKS) holds its data on an underlying medium
    try:
        slaves = os.listdir(os.path.join(real, "slaves"))
    except OSError:
        slaves = []
    candidates += [os.path.join(real, "slaves", s) for s in slaves]
    rotational = set()
    for c in candidates:
        try:
            with open(os.path.join(c, "queue", "rotational"), "r", encoding="ascii") as fh:
                rotational.add(fh.read().strip())
        except OSError:
            pass
    if rotational == {"0"}:
        return "no"  # mémoire flash · flash memory
    if rotational == {"1"}:
        return "yes"
    return "unknown"


def erasure_risk(path: str) -> dict:
    """Le risque de résidu de l'écrasement à `path`, lu sur la machine · the overwrite residue risk at `path`."""
    fstype = filesystem_type(path)
    risk = _RISK.get(fstype)
    if risk is None:
        flash = flash_backed(path)
        risk = "flash" if flash == "no" else ("low" if flash == "yes" else "unknown")
    return {"filesystem": fstype, "flash": flash_backed(path) if fstype not in ("tmpfs", "ramfs", "devtmpfs") else "n/a",
            "residue": risk}


__all__ = ["filesystem_type", "flash_backed", "erasure_risk", "COW_TYPES"]
