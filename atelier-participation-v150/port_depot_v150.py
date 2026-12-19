#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE PORT AU DÉPÔT GIT de la participation v1.5.0 et du pousseur
v1.2.4 (le 19/12/2026, S02-Bêta) : les deux ateliers, LA DIVISION du pack en
trois parties (le plafond GitHub des 100 Mo — le précédent v0.42.0 en ses
deux), le miroir du lot, et LES NEUF REGISTRES portés (OU-TROUVER en tête,
INVENTAIRE post-scriptum 2, worklog Entrée 613 [le 612 saute — l'ère Zeta
excisée à la cure, l'écart nommé], TABLEAU [allocation 613 + ligne S02
battue], REPRISE bloc d'état, CHANTIERS, REGISTRE-GROS, SYNTHÈSE, journal
S02).
"""
import hashlib
import json
import pathlib
import shutil

BAC = pathlib.Path("/home/z/my-project")
DEPOT = BAC / "triade-git"
ATELIER = BAC / "atelier/participation-v150"
POUSSEUR = ATELIER / "pousseur-v124"
PACK_ZIP = ATELIER / "TRIADE_participer_v1.5.0.zip"
CONSTAT = json.load(open(ATELIER / "constat.json", encoding="utf-8"))
PORT_CONSTAT = json.load(open(ATELIER / "constat_pousseur_v124.json", encoding="utf-8"))


def sha256f(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def md5f(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ── 1 · l'atelier participation-v150 au dépôt ────────────────────────────────
D1 = DEPOT / "atelier-participation-v150"
if D1.exists():
    shutil.rmtree(D1)
D1.mkdir()
for nom in ("assembler_participation_v150.py", "preverifier_v150.py", "sceller_v150.py",
            "porter_pousseur_v124.py", "build_pousseur_v124.py", "livrer_participation_v150.py",
            "etat_assemblage.json", "constat.json", "constat_portage_v124.json",
            "constat_pousseur_v124.json"):
    shutil.copyfile(ATELIER / nom, D1 / nom)
(D1 / "preverification").mkdir()
shutil.copyfile(ATELIER / "preverification/rapport-v150.txt", D1 / "preverification/rapport-v150.txt")
shutil.copyfile(ATELIER / "preverification/verdicts.json", D1 / "preverification/verdicts.json")
print(f"[1] atelier-participation-v150/ — {len(list(D1.rglob('*')))} entrées (les 6 scripts, 4 constats, la pré-vérification)")

# ── 2 · l'atelier pousseur v124 au dépôt (le lot SANS les packs : le miroir) ─
D2 = DEPOT / "atelier-pousseur-participation-v124"
if D2.exists():
    shutil.rmtree(D2)
D2.mkdir()
for nom in ("LISEZMOI-PUSHER-PARTICIPATION-V124.txt", "MANIFESTE-LOT-PARTICIPATION-V124.json",
            "PUSHER-PARTICIPATION-V124.bat", "gui_participation.ps1", "moteur_participation.ps1"):
    shutil.copyfile(POUSSEUR / nom, D2 / nom)
(D2 / "lot-participation-v124").mkdir()
shutil.copyfile(POUSSEUR / "lot-participation-v124/EMPREINTES-LOT-PARTICIPATION-V124.json",
                D2 / "lot-participation-v124/EMPREINTES-LOT-PARTICIPATION-V124.json")
shutil.copyfile(POUSSEUR / "lot-participation-v124/zenodo-metadata-participation-v1.5.0.json",
                D2 / "lot-participation-v124/zenodo-metadata-participation-v1.5.0.json")
(D2 / "lot-participation-v124/LISEZMOI-LOT-MIROIR.txt").write_text("""LE LOT AU MIROIR GIT — OÙ VIT LE PACK (v1.2.4)
====================================================
(le plafond GitHub des 100 Mo par fichier : le pack du lot ne vit pas ici —
seuls les DEUX json du lot sont portés au miroir, le précédent vert v122)

OÙ TROUVER CHAQUE PIÈCE DU LOT :
- TRIADE_participer_v1.5.0.zip ...... EN TROIS PARTIES binaires ici :
                                      depot-participation-v15/TRIADE_participer_v1.5.0.zip.part1
                                      depot-participation-v15/TRIADE_participer_v1.5.0.zip.part2
                                      depot-participation-v15/TRIADE_participer_v1.5.0.zip.part3
                                      (le remontage 1-clic : REASSEMBLER-1CLIC.bat/.sh au même
                                      dossier ; le cat des trois rend l'octet pour octet le md5)
                                      + L'ORIGINAL ENTIER DANS LE ZIP DU POUSSEUR au coffre
                                      /livrables (md5 f354f612…) et à Zenodo au mint
- zenodo-metadata-participation-v1.5.0.json ... ICI (ce dossier) — la source
                                      unique que le moteur LIT (titre, version, description,
                                      type publication-other)
- EMPREINTES-LOT-PARTICIPATION-V124.json ..... ICI (ce dossier) — la table de recoup
- LE ZIP OPÉRATIONNEL ENTIER (le pousseur avec son lot complet, 202 Mo) :
  PUSHER-PARTICIPATION-WINDOWS-V124.zip au coffre /livrables — md5 73c95d8f4047b372…,
  sha256 312299d2eb900b6e….
  C'EST LUI que le maître télécharge pour le geste à un clic.
""", encoding="utf-8")
print("[2] atelier-pousseur-participation-v124/ — 5 pièces + le lot au miroir (2 json + le LISEZMOI)")

# ── 3 · LA DIVISION du pack (trois parties, le plafond GitHub) ───────────────
D3 = DEPOT / "depot-participation-v15"
if D3.exists():
    shutil.rmtree(D3)
D3.mkdir()
TAILLE = CONSTAT["taille"]
PART = TAILLE // 3
reste = TAILLE - PART * 3
parts = []
with open(PACK_ZIP, "rb") as f:
    for i in range(3):
        n = PART + (reste if i == 2 else 0)
        p = D3 / f"TRIADE_participer_v1.5.0.zip.part{i + 1}"
        with open(p, "wb") as out:
            out.write(f.read(n))
        parts.append(p)
assert sum(p.stat().st_size for p in parts) == TAILLE
# le remontage éprouvé AU BAC : le cat rend l'octet pour octet
remonte = D3 / "remonte.tmp"
with open(remonte, "wb") as out:
    for p in parts:
        out.write(p.read_bytes())
assert md5f(remonte) == CONSTAT["md5"] and remonte.stat().st_size == TAILLE, "LE REMONTAGE DIVERGE"
remonte.unlink()
print(f"[3] depot-participation-v15/ — le zip en TROIS parties ({parts[0].stat().st_size:,} o × "
      f"{parts[1].stat().st_size:,} o × {parts[2].stat().st_size:,} o), le cat == le md5 {CONSTAT['md5'][:12]}… ÉPROUVÉ")

(D3 / "REASSEMBLER-1CLIC.bat").write_bytes(
    "\ufeff".encode() + "\r\n".join([
        "@echo off",
        "rem TRIADE - Remontage 1-clic du pack de participation v1.5.0 (les trois parties).",
        "rem Le cat des trois rend l'octet pour octet le md5 du manifeste de division.",
        "setlocal",
        'cd /d "%~dp0"',
        "copy /b TRIADE_participer_v1.5.0.zip.part1+TRIADE_participer_v1.5.0.zip.part2+TRIADE_participer_v1.5.0.zip.part3 TRIADE_participer_v1.5.0.zip",
        "if errorlevel 1 ( echo ERREUR au remontage & pause & exit /b 1 )",
        "echo Le pack remonte : TRIADE_participer_v1.5.0.zip",
        "certutil -hashfile TRIADE_participer_v1.5.0.zip MD5 | findstr /v hash",
        "echo (attendu : " + CONSTAT["md5"] + ")",
        "pause",
        "endlocal",
    ]).encode() + "\r\n".encode())
(D3 / "REASSEMBLER-1CLIC.sh").write_text(
    "#!/bin/sh\n# TRIADE — Remontage 1-clic du pack de participation v1.5.0 (les trois parties).\n"
    "cd \"$(dirname \"$0\")\"\n"
    "cat TRIADE_participer_v1.5.0.zip.part1 TRIADE_participer_v1.5.0.zip.part2 TRIADE_participer_v1.5.0.zip.part3 > TRIADE_participer_v1.5.0.zip\n"
    f"md5sum TRIADE_participer_v1.5.0.zip   # attendu : {CONSTAT['md5']}\n", encoding="utf-8")
(D3 / "MANIFESTE-DIVISION-v1.5.0.json").write_text(json.dumps({
    "lot": "LA DIVISION DU PACK DE PARTICIPATION v1.5.0 (le plafond GitHub des 100 Mo — le précédent v0.42.0)",
    "original": {"octets": TAILLE, "sha256": CONSTAT["sha256"], "md5": CONSTAT["md5"]},
    "parties": {p.name: {"octets": p.stat().st_size, "sha256": sha256f(p)} for p in parts},
    "remontage": "cat part1 part2 part3 > TRIADE_participer_v1.5.0.zip (REASSEMBLER-1CLIC.bat/.sh) — le cat rend l'octet pour octet le md5, éprouvé au bac",
    "ou_vit_l_entier": "le coffre /livrables (dans PUSHER-PARTICIPATION-WINDOWS-V124.zip) et Zenodo au mint",
}, indent=1, ensure_ascii=False), encoding="utf-8")
print("[3b] le remontage 1-clic (bat CRLF+BOM, sh) + le MANIFESTE-DIVISION posés")

print("\nLE PORT AU DÉPÔT EST MONTÉ — les registres suivent (registres_v150.py).")
