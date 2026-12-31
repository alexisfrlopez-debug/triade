"""Le cœur réutilisable préparé pour la publication — `ZetaOS-triade-public-v*.zip` (le nom vient de NAME) · the reusable core prepared for publication (the name comes from NAME).

Archive reproductible (entrées triées, heures fixées, modes normalisés — identique octet pour octet depuis toute copie du dépôt, quel que soit son emplacement ou l'umask) :
la licence, un lisez-moi bilingue, le chemin des cinq minutes, la spécification TRIADE v2,
la suite de conformité (suite gelée, vecteurs adversariaux et vecteurs d'identité), le cœur Python et son serveur `triade-mcp` en lecture
seule, le cœur Rust, le dossier public des ancres (clefs publiques, reçus du registre et de l'autorité de temps),
la liste des composants. Rien d'autre : aucun jeton, aucune clef privée, aucun document du projet hors la spécification.
"""
import os
import re
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # relatif au script : toute copie du dépôt construit · relative to the script: any copy of the repository builds
NAME = "ZetaOS-triade-public-v1.6"
OUT = os.path.join(ROOT, "build", "public", NAME + ".zip")
FILES = ["LICENSE", "triade/SPEC-v2.md", "triade/README.md", "triade/MCP.md", "triade/mcp-write-route.md", "triade/sbom.cdx.json"]
DIRS = ["conformity", "triade/triade", "triade/tests", "triade-rs/src", "triade-rs/tests", "docs/ancres-projet"]
EXTRA = ["triade-rs/Cargo.toml", "triade-rs/Cargo.lock", "triade-rs/README.md"]
README = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public-README.md")
QUICKSTART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public-QUICKSTART.md")   # le chemin des cinq minutes · the five-minute path

files = list(FILES) + list(EXTRA)
for d in DIRS:
    for root, _, fs in os.walk(os.path.join(ROOT, d)):
        if "__pycache__" in root:
            continue
        for f in fs:
            if f.endswith((".pyc", ".pyo")):
                continue
            files.append(os.path.relpath(os.path.join(root, f), ROOT))
files = sorted(set(files))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    zi = zipfile.ZipInfo(NAME + "/", (1980, 1, 1, 0, 0, 0))
    zi.external_attr = 0o755 << 16 | 0x10
    z.writestr(zi, b"")
    data = open(README, "rb").read()
    # le titre du lisez-moi porte la version du paquet, lue à NAME — aucune version en retard ne s'y glisse · the readme's title carries the bundle's version, read from NAME — no stale version slips in
    _v = NAME.rsplit("-v", 1)[1]
    data = re.sub(rb"v\d+\.\d+ (du paquet public|of the public bundle)", ("v" + _v + " \1").encode(), data, count=2)
    zi = zipfile.ZipInfo(NAME + "/README.md", (1980, 1, 1, 0, 0, 0))
    zi.external_attr = (0o644 | 0o100000) << 16
    z.writestr(zi, data)
    if os.path.exists(QUICKSTART):
        qs = open(QUICKSTART, "rb").read()
        # le chemin des cinq minutes porte le nom du dossier qu'il décompresse, lu à NAME — jamais un numéro en retard · the five-minute path carries the folder it unzips, read from NAME — never a stale number
        qs = re.sub(rb"cd ZetaOS-triade-public-v\d+\.\d+", ("cd " + NAME).encode(), qs, count=1)
        zi = zipfile.ZipInfo(NAME + "/QUICKSTART.md", (1980, 1, 1, 0, 0, 0))
        zi.external_attr = (0o644 | 0o100000) << 16
        z.writestr(zi, qs)
    for rel in files:
        p = os.path.join(ROOT, rel)
        zi = zipfile.ZipInfo(NAME + "/" + rel, (1980, 1, 1, 0, 0, 0))
        # le bit d'exécution seul est gardé : l'umask de la machine ne doit pas entrer dans l'empreinte · only the execution bit is kept: the machine's umask must not enter the digest
        zi.external_attr = ((0o755 if os.stat(p).st_mode & 0o111 else 0o644) | 0o100000) << 16
        with open(p, "rb") as fh:
            z.writestr(zi, fh.read())
print(OUT, len(files) + 1 + (1 if os.path.exists(QUICKSTART) else 0), "fichiers · files", os.path.getsize(OUT), "octets · bytes")
