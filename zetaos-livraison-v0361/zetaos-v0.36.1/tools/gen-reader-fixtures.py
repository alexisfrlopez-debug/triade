"""Écrit les domiciles du lecteur gelés — par la référence Python, l'oracle — et le verdict attendu de chacun.
Writes the frozen reader homes — by the Python reference, the oracle — and each one's expected verdict.

Usage (racine du dépôt · repository root) : python3 -I tools/gen-reader-fixtures.py <dossier de sortie · output folder>

FR — Le lecteur d'un journal doit nommer l'écriture coupée, la ligne dédoublée, les lignes voisinées, l'octet basculé, le segment
scellé devenu inscriptible ou tronqué, le manifeste retouché ou privé de son compte, la clef absente, la ligne illisible. Ces vingt-trois domiciles couvrent
chaque cas ; la référence consigne son verdict (comptes, bornes, genres d'erreur) à côté de chacun, et le Rust doit le rendre.
Aucune clef privée n'entre dans un domicile gelé.
EN — A journal's reader must name the torn write, the doubled line, the neighbouring lines swapped, the flipped byte, the sealed
segment become writable or truncated, the retouched manifest or the manifest without its count, the absent key, the unreadable line. These twenty-three homes cover each
case; the reference records its verdict (counts, bounds, error kinds) beside each, and the Rust must return it.
No private key enters a frozen home.
"""
import json
import os
import shutil
import sys

ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "triade"))
sys.path.insert(0, os.path.join(ROOT, "triade", "tests"))
from triade import crypto  # noqa: E402
from triade.journal import Journal, JournalError  # noqa: E402
from test_differential import _kind  # noqa: E402  (le classifieur des genres, le même que le harnais différentiel · the kinds' classifier, the differential harness' own)

OUT = os.path.abspath(sys.argv[1])
SEED = bytes(range(32))   # une graine d'essai publique · a public trial seed
FIELDS = ("ok", "entries", "segments", "sealed", "head_seq", "head_hash", "last_manifest_hash", "signed", "torn_bytes")


def payload(i):
    return {"tool": "web.search", "query": "reader trial %d" % i, "result_count": i} if i % 2 == 0 else {"text": "note %d" % i, "lang": "fr"}


def base(name, plan, seal_last):
    """Un domicile écrit par la référence : la clef d'essai, des actes, un segment par tranche du plan, scellé sauf la dernière ·
    a home written by the reference: the trial key, acts, one segment per slice of the plan, sealed but the last one."""
    home = os.path.join(OUT, name)
    shutil.rmtree(home, ignore_errors=True)
    os.makedirs(home)
    with Journal(home, fsync="never") as j:
        j.ensure_identity()
    kdir = os.path.join(home, "keys")
    with open(os.path.join(kdir, "identity.seed"), "wb") as fh:
        fh.write(SEED)
    os.chmod(os.path.join(kdir, "identity.seed"), 0o600)
    with open(os.path.join(kdir, "identity.pub"), "wb") as fh:
        fh.write(crypto.ed25519_publickey(SEED))
    i = 0
    with Journal(home, fsync="never") as j:
        for k, n in enumerate(plan):
            for _ in range(n):
                j.append("act" if i % 2 == 0 else "note", payload(i), stream="system")
                i += 1
            if k < len(plan) - 1 or seal_last:
                j.seal()
    strip(home)
    return home


def strip(home):
    """Ni graine ni verrou ne demeurent · neither seed nor lock remains."""
    for f in os.listdir(os.path.join(home, "keys")):
        if f != "identity.pub":
            os.remove(os.path.join(home, "keys", f))
    lock = os.path.join(home, "journal", ".lock")
    if os.path.exists(lock):
        os.remove(lock)


def seg(home, n):
    return os.path.join(home, "journal", "seg-%08d.jl" % n)


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def write(path, data, mode=None):
    if mode is not None:
        os.chmod(path, 0o644)
    with open(path, "wb") as fh:
        fh.write(data)
    if mode is not None:
        os.chmod(path, mode)


def lines(data):
    return data.split(b"\n")


def joined(ls):
    return b"\n".join(ls)


def flip_hash_char(data):
    """Bascule un chiffre hexadécimal au milieu du fichier (jamais dans les tout premiers octets) · flips one hexadecimal digit in the middle of the file (never in its very first bytes)."""
    pos = [i for i, c in enumerate(data) if i > 200 and chr(c) in "0123456789abcdef"]
    assert pos, "no hexadecimal digit in the data · aucun chiffre hexadécimal dans les données"
    i = pos[len(pos) // 2]
    return data[:i] + (b"1" if data[i:i + 1] == b"0" else b"0") + data[i + 1:]


def copy_of(src, name):
    dst = os.path.join(OUT, name)
    shutil.copytree(src, dst, copy_function=shutil.copy2)
    return dst


def record(home):
    """Le verdict de l'oracle, lu sur le domicile tel qu'il sera gelé · the oracle's verdict, read on the home as it will be frozen."""
    try:
        rep = Journal(home).verify().as_dict()
    except JournalError as exc:
        rep = {"ok": False, "errors": [str(exc)]}
    expected = {k: rep.get(k) for k in FIELDS}
    expected["errors"] = sorted(_kind(e) for e in rep.get("errors") or [])
    with open(os.path.join(home, "expected.json"), "w", encoding="utf-8") as fh:
        json.dump(expected, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    return expected


shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)

# --- les domiciles intacts · the intact homes
for name, plan, last in (("intact", (6, 6, 4), False), ("open-only-intact", (5,), False), ("sealed-only-intact", (6,), True)):
    record(base(name, plan, last))
multi = os.path.join(OUT, "intact")
sealed_only = os.path.join(OUT, "sealed-only-intact")

# --- la queue ouverte · the open tail
h = copy_of(multi, "open-tail-cut-mid-line")
d = read(seg(h, 3)); last = lines(d)[-2] if d.endswith(b"\n") else lines(d)[-1]
write(seg(h, 3), d[: len(d) - len(last) // 2]); record(h)

h = copy_of(multi, "open-tail-without-newline")
write(seg(h, 3), read(seg(h, 3))[:-1]); record(h)

h = copy_of(multi, "open-extra-blank-line")
write(seg(h, 3), read(seg(h, 3)) + b"\n"); record(h)

h = copy_of(multi, "open-blank-line-between")
ls = lines(read(seg(h, 3))); write(seg(h, 3), joined([ls[0], b""] + ls[1:])); record(h)

h = copy_of(multi, "open-line-duplicated")
d = read(seg(h, 3)); ls = lines(d); assert ls[-1] == b""; write(seg(h, 3), joined(ls[:-1] + [ls[-2], b""])); record(h)

h = copy_of(multi, "open-lines-swapped")
d = read(seg(h, 3)); ls = lines(d); assert ls[-1] == b""; write(seg(h, 3), joined([ls[1], ls[0]] + ls[2:])); record(h)

h = copy_of(multi, "open-malformed-line")
write(seg(h, 3), read(seg(h, 3)) + b"not json\n"); record(h)

# --- le segment scellé · the sealed segment
h = copy_of(multi, "sealed-writable")
os.chmod(seg(h, 1), 0o644); record(h)

h = copy_of(multi, "sealed-tail-without-newline")
write(seg(h, 1), read(seg(h, 1))[:-1], 0o444); record(h)

h = copy_of(multi, "sealed-truncated")
write(seg(h, 1), read(seg(h, 1))[:-120], 0o444); record(h)

h = copy_of(multi, "sealed-byte-flipped")
write(seg(h, 1), flip_hash_char(read(seg(h, 1))), 0o444); record(h)

h = copy_of(multi, "second-segment-byte-flipped")
write(seg(h, 2), flip_hash_char(read(seg(h, 2))), 0o444); record(h)

h = copy_of(multi, "sealed-line-duplicated")
d = read(seg(h, 1)); ls = lines(d); assert ls[-1] == b""; write(seg(h, 1), joined(ls[:-1] + [ls[-2], b""]), 0o444); record(h)

h = copy_of(sealed_only, "sealed-last-tail-cut")
d = read(seg(h, 1)); last = lines(d)[-2]; write(seg(h, 1), d[: len(d) - len(last) // 3], 0o444); record(h)

# --- autour des segments · around the segments
h = copy_of(multi, "manifest-altered")
write(os.path.join(h, "journal", "manifests.jl"), flip_hash_char(read(os.path.join(h, "journal", "manifests.jl")))); record(h)

h = copy_of(multi, "no-manifests")
os.remove(os.path.join(h, "journal", "manifests.jl")); record(h)

# un segment scellé à UNE entrée dont le manifeste a perdu son compte : le désaccord des bornes se nomme quand même
# (la valeur vide n'est jamais un compte — ici un) · a sealed segment with ONE entry whose manifest lost its count: the
# bounds mismatch is named all the same (an empty value is never a count — here, one)
h = base("sealed-one-entry-manifest-without-entries", (1,), True)
mp = os.path.join(h, "journal", "manifests.jl")
m = json.loads(read(mp).split(b"\n")[0])
del m["entries"]
write(mp, json.dumps(m, separators=(",", ":"), sort_keys=True).encode("ascii") + b"\n"); record(h)

h = copy_of(multi, "keys-removed")
shutil.rmtree(os.path.join(h, "keys")); record(h)

h = copy_of(multi, "format-3-marker")
write(os.path.join(h, "journal", "FORMAT"), b"TRIADE-3\n"); record(h)

h = copy_of(multi, "format-marker-malformed")
write(os.path.join(h, "journal", "FORMAT"), b"TRIADE-journal-format-3\n"); record(h)

for name in sorted(os.listdir(OUT)):
    with open(os.path.join(OUT, name, "expected.json"), encoding="utf-8") as fh:
        e = json.load(fh)
    print("%-30s ok=%-5s entries=%-4s sealed=%s torn=%-3s %s" % (name, e["ok"], e["entries"], e["sealed"], e["torn_bytes"], "; ".join(e["errors"])[:110]))
