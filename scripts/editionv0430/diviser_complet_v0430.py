#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA DIVISION DU COMPLET v0.43.0 — le miroir de transport (le complet
393 902 588 o excède le plafond GitHub des 100 Mo par fichier — la coupe
binaire pure en QUATRE parties égales, comme la v0.42.0 en deux : l'original
ENTIER demeure au coffre /livrables et à Zenodo ; les parties vivent au
depot-zenodo-v0430/ du dépôt git ; le remontage 1-clic aux côtés des
parties ; le cat des parties rend l'octet pour octet le md5 du manifeste)."""
import hashlib
import json
import pathlib

R = pathlib.Path(__file__).resolve().parents[2]
SRC = R / "depot-zenodo-v0430" / "TRIADE_complet_v0.43.0.zip"
DST = R / "depot-zenodo-v0430"
N_PARTIES = 4

MD5 = hashlib.md5(SRC.read_bytes()).hexdigest()
SHA = hashlib.sha256(SRC.read_bytes()).hexdigest()
OCT = SRC.stat().st_size
taille_partie = (OCT + N_PARTIES - 1) // N_PARTIES

donnees = SRC.read_bytes()
parties = []
for i in range(N_PARTIES):
    bout = donnees[i * taille_partie:(i + 1) * taille_partie]
    nom = f"TRIADE_complet_v0.43.0.zip.part{i + 1}"
    (DST / nom).write_bytes(bout)
    parties.append({
        "fichier": nom,
        "octets": len(bout),
        "md5": hashlib.md5(bout).hexdigest(),
        "sha256": hashlib.sha256(bout).hexdigest(),
    })
    print(f"[division] {nom} — {len(bout):,} o (md5 {parties[-1]['md5'][:12]}…)")

# LA RECOUPE : le cat des parties rend l'octet pour octet l'original
remonte = b"".join((DST / p["fichier"]).read_bytes() for p in parties)
assert hashlib.md5(remonte).hexdigest() == MD5 and len(remonte) == OCT, \
    "[division] ROUGE : le remontage ne rend pas l'original"
print(f"[division] le cat des {N_PARTIES} parties rend l'octet pour octet — md5 {MD5} VERT")

# LE MANIFESTE DE DIVISION
manifeste = {
    "edition": "v0.43.0",
    "division": {
        "cause": "le complet excede le plafond GitHub des 100 Mo par fichier",
        "source": {
            "fichier": "TRIADE_complet_v0.43.0.zip",
            "octets": OCT,
            "md5": MD5,
            "sha256": SHA,
        },
        "parties": parties,
        "remontage": "le cat des parties rend l'octet pour octet l'original "
                     "(reconstruire_complet.py au meme dossier — le kit 1-clic)",
    },
}
(DST / "MANIFESTE-DIVISION-v0.43.0.json").write_text(
    json.dumps(manifeste, ensure_ascii=False, indent=1), encoding="utf-8")
print("[division] MANIFESTE-DIVISION-v0.43.0.json")

# LE RECONSTRUCTEUR (le kit 1-clic — le patron v0.42.0)
reconstruire = f'''#!/usr/bin/env python3
import hashlib, os, sys
MD5, SHA, OCT = "{MD5}", "{SHA}", {OCT}
P = {json.dumps([(p["fichier"], p["octets"], p["md5"]) for p in parties])}
def emp(c, a):
    h = hashlib.new(a)
    with open(c, "rb") as f:
        for b in iter(lambda: f.read(4194304), b""):
            h.update(b)
    return h.hexdigest()
ok = all(os.path.getsize(n) == t and emp(n, "md5") == m for n, t, m in P)
if not ok:
    sys.exit(1)
with open("TRIADE_complet_v0.43.0.zip", "wb") as o:
    for nom, _, _ in P:
        with open(nom, "rb") as f:
            o.write(f.read())
sys.exit(0 if emp("TRIADE_complet_v0.43.0.zip", "md5") == MD5 else 1)
'''
(DST / "reconstruire_complet.py").write_text(reconstruire, encoding="utf-8")
print("[division] reconstruire_complet.py")

# LE REMONTAGE 1-CLIC (Windows + Unix)
bat = f'''@echo off
copy /b TRIADE_complet_v0.43.0.zip.part1+TRIADE_complet_v0.43.0.zip.part2+TRIADE_complet_v0.43.0.zip.part3+TRIADE_complet_v0.43.0.zip.part4 TRIADE_complet_v0.43.0.zip >nul
for /f "delims=" %i in ('certutil -hashfile TRIADE_complet_v0.43.0.zip MD5 ^| findstr /v /i "hash certificat"') do set H=%i
if "%H%"=="{MD5}" (echo VERT : reconstruit octet pour octet) else (echo ROUGE : empreinte fausse)
'''
(DST / "REASSEMBLER-1CLIC.bat").write_text(bat, encoding="utf-8")
sh = f'''#!/bin/sh
cat TRIADE_complet_v0.43.0.zip.part1 TRIADE_complet_v0.43.0.zip.part2 TRIADE_complet_v0.43.0.zip.part3 TRIADE_complet_v0.43.0.zip.part4 > TRIADE_complet_v0.43.0.zip
[ "$(md5sum TRIADE_complet_v0.43.0.zip | cut -d" " -f1)" = "{MD5}" ] && echo "VERT : reconstruit octet pour octet" || echo "ROUGE : empreinte fausse"
'''
(DST / "REASSEMBLER-1CLIC.sh").write_text(sh, encoding="utf-8")
(DST / "REASSEMBLER-1CLIC.sh").chmod(0o755)
print("[division] REASSEMBLER-1CLIC.bat / .sh")

# L'ÉPREUVE DU KIT : le reconstructeur rejoué au bac (exit 0)
import subprocess
r = subprocess.run(["python3", "reconstruire_complet.py"], cwd=DST,
                   capture_output=True, text=True)
assert r.returncode == 0, f"[division] le reconstructeur ÉCHOUA : {r.stderr}"
print("[division] le reconstructeur rejoué au bac — exit 0 VERT")
