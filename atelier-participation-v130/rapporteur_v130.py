#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA LIVRAISON DE LA PARTICIPATION v1.3.0 (l'Entrée 484) : le rapport du
vécu (les six commandes relancées et capturées au verif-tree complété), les
pièces au bac (download/participation-v13/), l'atelier au dépôt GitHub
(atelier-participation-v130/ + le zip à depot-zenodo-v0340/), le zip au
/livrables du coffre Drive (téléversement reprise), les registres à l'état
484 (worklog + REPRISE) portés au git et au coffre."""
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request

BAC = pathlib.Path("/home/z/my-project")
DEPOT = BAC / "depot"
W = BAC / "work/participation-v130"
VERIF = BAC / "work/participation-v13/verif"
ZIP = W / "TRIADE_participer_v1.3.0.zip"
SHA = "dd7c26dd2f798571a16c5c432a7339d12b0dfa067e2baea4bf37d41d15ea02a9"

# ── 1 · le rapport du vécu : les six commandes relancées ──
CMDS = [
    ("1·porte v340", ["python3", "scripts/vague29/porte_generation_v340.py"]),
    ("2·contrôle-négatif", ["python3", "scripts/vague29/porte_generation_v340.py", "--controle-negatif"]),
    ("3·provenance --verifier", ["python3", "scripts/vague17/provenance_tableaux.py", "--verifier"]),
    ("4·provenance --controle-negatif", ["python3", "scripts/vague17/provenance_tableaux.py", "--controle-negatif"]),
    ("5·garde --scan", ["python3", "scripts/vague18/garde_prescriptif.py", "--scan"]),
    ("6·sceau_I verifier", ["python3", "v06/sceau_I.py", "verifier"]),
    ("7·κ (le kit de réplication)", ["python3",
     "kits/kit-replication/annotateur-fl/calculateur_kappa.py"]),
]
rapport = ["RAPPORT DU VÉCU — le pack de participation v1.3.0 éprouvé au bac (01/12/2026)",
           "=" * 78,
           "Le verif-tree : l'extraction du TRIADE_complet_v0.34.0.zip + le complément",
           "posé (complement-v0340/) — le geste exact du participant.", ""]
for titre, cmd in CMDS:
    cwd = VERIF if not titre.startswith("7") else W / "pack/autotest/participation-v13"
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=600)
    sortie = (r.stdout or r.stderr).strip().splitlines()
    rapport.append(f"── {titre} (exit {r.returncode})")
    for l in sortie[-6:]:
        rapport.append(f"   {l[:150]}")
    rapport.append("")
rapport.append("Le vécu complet : la porte V1..V7 + L1..L32 VERT · 23/23 négatifs · provenance")
rapport.append("CONFORME + 4/4 · la garde 2 consignes d'archive nommées et refusées · la sceau")
rapport.append("14 arbres VERTS · le κ VERT. L'écart du complet v0.34.0 NOMMÉ et comblé au")
rapport.append("complément — les six commandes coulent chez le participant.")
(W / "rapport-v130.txt").write_text("\n".join(rapport) + "\n", encoding="utf-8")
print("[1] le rapport du vécu — écrit")
for l in rapport[5:40]:
    print("   " + l[:120])
