#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LA PRÉ-VÉRIFICATION DU PACK DE PARTICIPATION v1.5.0 (le 19/12/2026,
S02-Bêta) : l'arbre du participant REJOUÉ au bac AVANT le scellage — le
TRIADE_complet_v0.42.0.zip extrait, le complement-v0420 déposé (cp -r
complement-v0420/* .), puis les DIX COMMANDES de l'évaluation vécues une à une.

La discipline du projet (le précédent v1.4.0, l'Entrée 539) : jamais une
commande annoncée sans preuve — le texte d'EVALUATION.md suivra aux verdicts
OBSERVÉS ici, le scellage ensuite (sceller_v150.py).
"""
import json
import pathlib
import shutil
import subprocess
import zipfile

BAC = pathlib.Path("/home/z/my-project")
ATELIER = BAC / "atelier/participation-v150"
PACK = ATELIER / "pack/participation-v15"
STAGING = ATELIER / "preverification/arbre"

COMMANDES = [
    ("1", ["python3", "scripts/editionv0420/porte_generation_v0420.py"],
     "la porte de génération v0.42.0"),
    ("2", ["python3", "scripts/editionv0420/porte_generation_v0420.py", "--controle-negatif"],
     "les contrôles négatifs de la porte"),
    ("3", ["python3", "scripts/editionv0420/porte_valeurs_v0420.py"],
     "la porte des valeurs"),
    ("4", ["python3", "scripts/vague17/provenance_tableaux.py", "--verifier"],
     "la provenance des tableaux"),
    ("5", ["python3", "scripts/vague17/provenance_tableaux.py", "--controle-negatif"],
     "les contrôles négatifs de la provenance"),
    ("6", ["python3", "scripts/vague18/garde_prescriptif.py", "--scan"],
     "le scan prescriptif"),
    ("7", ["python3", "v06/sceau_I.py", "verifier"],
     "le sceau-I"),
    ("8", ["python3", "scripts/vague35/garde_release.py"],
     "la garde de release"),
    ("9", ["python3", "scripts/vague35/garde_release.py", "--negatifs"],
     "les cinq contrôles négatifs de la garde"),
]

# MOTIFS de verdict : la DERNIÈRE ligne qui matche un motif est le verdict
MOTIFS = [
    "[VERT] V1 ", "L1..L43", "[VERT] L1", "V1..V7",
    "/4", "/42", "42/42", "31/31", "5/5", "4/4",
    "CONFORME", "SCAN :", "arbres VERTS", "LA GARDE EST VERTE",
    "zéro perte", "aucune valeur", "valeurs nouvelles",
    "[autotest] VERT", "OK",
]


def lancer(cmd, cwd):
    r = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=900)
    return r.returncode, (r.stdout + r.stderr)


def verdict_de(sortie):
    candidats = []
    for ligne in sortie.splitlines():
        if any(m in ligne for m in MOTIFS) and len(ligne) < 400:
            candidats.append(ligne.strip())
    return candidats[:3]


# ── l'arbre : extraction du complet + pose du complément ─────────────────────
if STAGING.parent.exists():
    shutil.rmtree(STAGING.parent)
STAGING.mkdir(parents=True)
print("[arbre] extraction du TRIADE_complet_v0.42.0.zip …", flush=True)
with zipfile.ZipFile(PACK / "kits/TRIADE_complet_v0.42.0.zip") as z:
    assert z.testzip() is None
    z.extractall(STAGING)
n_entrees = sum(1 for p in STAGING.rglob("*") if p.is_file())
print(f"[arbre] {n_entrees:,} fichiers extraits — la pose du complément suit")
print("[pose] cp -r complement-v0420/* .", flush=True)
for src in (PACK / "complement-v0420").rglob("*"):
    if src.is_file():
        dst = STAGING / src.relative_to(PACK / "complement-v0420")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
print("[pose] le complément posé — les DIX commandes suivent\n", flush=True)

rapport = [
    "RAPPORT-V150 — LES DIX COMMANDES DE L'ÉVALUATION VÉCUES AU BAC (19/12/2026, S02-Bêta)",
    "l'arbre : TRIADE_complet_v0.42.0.zip extrait + complement-v0420 déposé (cp -r complement-v0420/* .)",
    "(la pré-vérification AVANT le scellage — le précédent v1.4.0, l'Entrée 539 : jamais une commande annoncée sans preuve)",
    "=" * 80,
    "",
]
verdicts = {}
codes = {}
for num, cmd, titre in COMMANDES:
    print(f"### {num}. {' '.join(cmd)}", flush=True)
    code, sortie = lancer(cmd, STAGING)
    codes[num] = code
    lignes = sortie.splitlines()
    for l in lignes[:28]:
        print("   " + l[:180])
    if len(lignes) > 28:
        print(f"   … ({len(lignes)} lignes — la suite au rapport)")
    v = verdict_de(sortie)
    verdicts[num] = {"commande": " ".join(cmd), "titre": titre, "code": code,
                     "verdict": v, "sortie": sortie}
    rapport += [f"### {num}. {' '.join(cmd)}"] + lignes + [""]

# la DIXIÈME commande : le κ, au pack même (sans extraction du complet)
print("\n### 10. python3 kits/kit-replication/annotateur-fl/calculateur_kappa.py", flush=True)
code, sortie = lancer(["python3", "kits/kit-replication/annotateur-fl/calculateur_kappa.py"],
                       PACK)
codes["10"] = code
for l in sortie.splitlines()[:12]:
    print("   " + l[:180])
verdicts["10"] = {"commande": "python3 kits/kit-replication/annotateur-fl/calculateur_kappa.py",
                  "titre": "le calculateur κ (le kit de réplication, sans extraction du complet)",
                  "code": code, "verdict": verdict_de(sortie), "sortie": sortie}
rapport += ["### 10 (sans extraction du complet). python3 kits/kit-replication/annotateur-fl/calculateur_kappa.py"] \
    + sortie.splitlines() + [""]

# le bonus du précédent : le test de restauration
print("\n### bonus : la garde --rejouer-v0380", flush=True)
code, sortie = lancer(["python3", "scripts/vague35/garde_release.py", "--rejouer-v0380"], STAGING)
codes["bonus"] = code
for l in sortie.splitlines()[:8]:
    print("   " + l[:180])
verdicts["bonus"] = {"commande": "python3 scripts/vague35/garde_release.py --rejouer-v0380",
                     "titre": "le test de restauration v0.38.0 (le bonus du précédent)",
                     "code": code, "verdict": verdict_de(sortie), "sortie": sortie}
rapport += ["### LE TEST DE RESTAURATION (bonus) — la garde --rejouer-v0380"] + sortie.splitlines() + [""]

rapport += ["", "=" * 80,
            f"LES CODES DE SORTIE : {codes}",
            f"{'TOUT VERT' if all(c == 0 for c in codes.values()) else 'AU MOINS UN ROUGE — VOIR CI-DESSUS'}"]

(ATELIER / "preverification/verdicts.json").write_text(json.dumps(verdicts, indent=1), encoding="utf-8")
(ATELIER / "preverification/rapport-v150.txt").write_text("\n".join(rapport) + "\n", encoding="utf-8")
print(f"\nles verdicts : {json.dumps({k: v['code'] for k, v in verdicts.items()})}")
print("écrits : preverification/verdicts.json + preverification/rapport-v150.txt")
