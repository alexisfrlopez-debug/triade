"""Le paquet de la Couche et du cœur — `ZetaOS-couche-triade-<version Couche>.zip` · the Layer-and-core bundle.

    python3 tools/build-kit.py [--out build/kit]      (depuis la racine du dépôt · from the repository root)

FR — Copie une liste close de fichiers du dépôt (la Couche, le cœur Python et Rust, la suite de conformité et ses
vecteurs adversariaux et d'identité, le dossier public des ancres, la liste des composants, la licence, le README) dans un
dossier nommé par la version de la Couche, puis le ferme en une archive reproductible : entrées triées, heures
fixées, compression constante, modes normalisés (le bit d'exécution seul) — deux constructions du même arbre,
depuis tout emplacement et sous tout umask, donnent le même ZIP. Rien d'autre n'entre :
aucun jeton (le garde du dépôt a déjà passé), aucun fichier de rendu, aucune clef privée (le dossier des ancres
ne contient que des clefs publiques, l'exception motivée du garde le dit).
EN — Copies a closed list of the repository's files (the Layer, the Python and Rust cores, the conformity suite
and its adversarial and identity vectors, the public anchors folder, the component list, the licence, the README) into a
folder named after the Layer's version, then closes it as a reproducible archive: sorted entries, fixed times,
constant compression, normalised modes (the execution bit alone) — two builds of the same tree, from any
location and under any umask, give the same ZIP. Nothing else enters: no token (the
repository guard already passed), no render output, no private key (the anchors folder holds public keys only —
the guard's reasoned exception says so).
"""
import argparse
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "triade"))


def couche_version() -> str:
    """La version de la Couche, lue à son README (titre) · the Layer's version, read from its README (title)."""
    with open(os.path.join(ROOT, "couche", "README.md"), encoding="utf-8") as fh:
        m = re.search(r"v(\d+\.\d+\.\d+)", fh.readline() + fh.read(400))
    if not m:
        raise SystemExit("la version de la Couche est illisible · the Layer's version is unreadable")
    return m.group(1)


def file_list() -> list[str]:
    """La liste close · the closed list."""
    files = ["LICENSE", "README.md"]
    for base, names in (("couche", None), ("conformity", None), ("triade", None), ("triade-rs", ("Cargo.lock", "Cargo.toml", "README.md", "src", "tests")),
                        ("docs", ("ancres-projet",))):
        top = os.path.join(ROOT, base)
        if names is None:
            for d, _, fs in os.walk(top):
                rel = os.path.relpath(d, ROOT)
                if "__pycache__" in d or "/target" in d or d.endswith("/target"):
                    continue
                files += [os.path.join(rel, f) for f in fs if not f.endswith((".pyc", ".pyo"))]
        else:
            for n in names:
                p = os.path.join(top, n)
                if os.path.isdir(p):
                    for d, _, fs in os.walk(p):
                        files += [os.path.relpath(os.path.join(d, f), ROOT) for f in fs if not f.endswith((".pyc", ".pyo"))]
                else:
                    files.append(os.path.relpath(p, ROOT))
    return sorted(set(files))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(ROOT, "build", "kit"))
    a = ap.parse_args()
    import triade  # noqa: E402  (la version du cœur entre au nom · the core's version enters the name)
    name = "ZetaOS-couche-triade-v%s" % couche_version()
    out_dir = os.path.join(ROOT, a.out) if not os.path.isabs(a.out) else a.out
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, name + ".zip")
    files = file_list()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        zi = zipfile.ZipInfo(name + "/", (1980, 1, 1, 0, 0, 0))
        zi.external_attr = 0o755 << 16 | 0x10
        z.writestr(zi, b"")
        for rel in files:
            with open(os.path.join(ROOT, rel), "rb") as fh:
                data = fh.read()
            zi = zipfile.ZipInfo(name + "/" + rel.replace(os.sep, "/"), (1980, 1, 1, 0, 0, 0))
            # le bit d'exécution seul est gardé : l'umask de la machine ne doit pas entrer dans l'empreinte · only the execution bit is kept: the machine's umask must not enter the digest
            mode = 0o755 if os.stat(os.path.join(ROOT, rel)).st_mode & 0o111 else 0o644
            zi.external_attr = (mode | 0o100000) << 16
            z.writestr(zi, data)
    print("%s — %d fichiers · files, %d octets · bytes (cœur · core %s)" % (path, len(files), os.path.getsize(path), triade.__version__))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
