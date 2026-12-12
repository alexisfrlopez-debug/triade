#!/usr/bin/env python3
"""S03-Alpha — CONSTRUIRE LA v16 (le médecin de garde + la couveuse).

La v16 naît de la v15 ARCHIVÉE au dépôt (md5 recoupé) par QUATRE gestes
seuls : (1) le titre porté à v16 + le bloc du remède appendé ; (2) la
cellule 2ter (markdown + code) insérée après la 2bis ; (3) la note de
tête au markdown de la cellule 8 ; (4) la garde de tête PREPENDÉE au code
de la cellule 8 — le reste de la loi BYTE POUR BYTE (vérifié cellule par
cellule à la construction même)."""
import json
import pathlib
import sys

RACINE = pathlib.Path("/home/z/my-project")
V15 = RACINE / "depot-git" / "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v15.ipynb"
DOSSIER_V16 = RACINE / "scripts" / "v16"
NOM_V16 = "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-medecin-couveuse-v16.ipynb"
MD5_V15_ATTENDU = "1356b6c354e5bf258fb52781aa21f986"

sys.path.insert(0, str(DOSSIER_V16))
from markdowns_v16 import (ANCIEN_TITRE_V15, TITRE_V16, BLOC_REMEDE_V16,
                           MARKDOWN_2TER, NOTE_CELLULE_8)

# ------------------------------------------------------------------ les pièces
import hashlib

md5 = hashlib.md5(V15.read_bytes()).hexdigest()
assert md5 == MD5_V15_ATTENDU, f"la v15 du dépôt n'est pas l'archivée ({md5})"
src_2ter = (DOSSIER_V16 / "cellule_2ter.py").read_text(encoding="utf-8").rstrip("\n")
garde_8 = (DOSSIER_V16 / "garde_cellule_8.py").read_text(encoding="utf-8").rstrip("\n")

v15 = json.loads(V15.read_text(encoding="utf-8"))
cellules = v15["cells"]


def en_liste(texte):
    "le format source du nbformat : une liste de lignes portant leurs \\n"
    lignes = texte.splitlines(keepends=True)
    return lignes if lignes else [""]


def code_cell(source):
    return {"cell_type": "code", "execution_count": None,
            "metadata": {}, "outputs": [], "source": en_liste(source)}


def md_cell(source):
    return {"cell_type": "markdown", "metadata": {}, "source": en_liste(source)}


def texte(cellule):
    return "".join(cellule["source"])


# ------------------------------------------------------------- LE TITRE (idx 0)
assert texte(cellules[0]).startswith(ANCIEN_TITRE_V15), "le titre v15 inattendu"
nouveau_titre = (TITRE_V16 + texte(cellules[0])[len(ANCIEN_TITRE_V15):]
                 + BLOC_REMEDE_V16)

# ------------------------------------- LA 2ter APRÈS LA 2bis (code = idx 8)
assert texte(cellules[7]).startswith("## Cellule 2bis"), "l'index 2bis dérivé"
assert cellules[8]["cell_type"] == "code", "l'index 8 doit être le code 2bis"
IDX_2BIS_CODE = 8

# --------------------------- LA NOTE DE TÊTE au markdown de la cellule 8 (idx 19)
assert texte(cellules[19]).startswith("## Cellule 8 — LA BOUCLE RL"), \
    "l'index 19 doit être le markdown de la cellule 8"
MARKDOWN_8_AVANT = texte(cellules[19])
MARKDOWN_8_V16 = NOTE_CELLULE_8 + MARKDOWN_8_AVANT

# --------------------------------- LA GARDE DE TÊTE au code de la cellule 8 (idx 20)
assert cellules[20]["cell_type"] == "code" and texte(cellules[20]).startswith("import gc"), \
    "l'index 20 doit être le code de la cellule 8 (v15)"
BOUCLE_V15 = texte(cellules[20])
CODE_8_V16 = garde_8 + "\n" + BOUCLE_V15

# ------------------------------------------------------------- L'ASSEMBLAGE
nouvelles = []
for i, c in enumerate(cellules):
    if i == 0:
        nouvelles.append(md_cell(nouveau_titre))
    elif i == IDX_2BIS_CODE:
        nouvelles.append(c)                    # la 2bis demeure TELLE QUELLE
        nouvelles.append(md_cell(MARKDOWN_2TER))
        nouvelles.append(code_cell(src_2ter))
    elif i == 19:
        nouvelles.append(md_cell(MARKDOWN_8_V16))
    elif i == 20:
        nouvelles.append(code_cell(CODE_8_V16))
    else:
        nouvelles.append(c)

v16 = {"nbformat": v15["nbformat"], "nbformat_minor": v15["nbformat_minor"],
       "metadata": v15["metadata"], "cells": nouvelles}
assert len(nouvelles) == len(cellules) + 2, "le compte des cellules dévie"

# ============================================================ LES VÉRIFICATIONS
echecs = []


def verifie(nom, condition):
    print(("VERT  " if condition else "ROUGE ") + nom)
    if not condition:
        echecs.append(nom)


# 1. LA LOI BYTE POUR BYTE : toute cellule ni touchée ni nouvelle == v15
# (les index v16 : 0 titre touché ; 9-10 la 2ter née ; 21-22 la cellule 8
# touchée ; le reste = la loi)
touches_v15 = {0, 19, 20}
touches_v16 = {0, 9, 10, 21, 22}
pour_la_loi = [texte(a) for i, a in enumerate(cellules) if i not in touches_v15]
pour_la_loi_v16 = [texte(b) for i, b in enumerate(nouvelles)
                   if i not in touches_v16]
verifie(f"LA LOI BYTE POUR BYTE : {len(pour_la_loi)} cellules inchangées",
        pour_la_loi == pour_la_loi_v16)

# 2. la cellule 8 : la garde PREPENDÉE, la boucle v15 INTACTE dessous
c8 = texte(nouvelles[22])
verifie("la cellule 8 : la boucle v15 INTACTE sous la garde",
        c8 == garde_8 + "\n" + BOUCLE_V15)
verifie("la cellule 8 : la garde porte SystemExit et les constantes",
        all(s in c8 for s in ("raise SystemExit", "_couveuse_superviser()",
                              "_reposer_point_au_noyau()", "COUVEUSE_ACTIVEE")))

# 3. les constantes de la garde == les constantes de la loi (la boucle même)
import re
c8_loi = BOUCLE_V15
verifie("K=4 à la garde ET à la loi", "K, LR, BETA_DPO = 4, 2e-5, 0.1" in c8
        and re.search(r"^K = 4 ", c8_loi, re.M) is not None)
verifie("PAS à la garde == PAS de la loi",
        "PAS = 240 if MODE == \"RUN\" else 2" in c8
        and re.search(r"^PAS = 240 if MODE == \"RUN\" else 2", c8_loi, re.M) is not None)
verifie("SAUVEGARDE_TOUS=1 et REPRISE à la garde comme à la loi",
        "SAUVEGARDE_TOUS, REPRISE = 1, SORTIES / \"reprise-rl\"" in c8
        and re.search(r'^SAUVEGARDE_TOUS = 1 ', c8_loi, re.M) is not None
        and re.search(r'^REPRISE = SORTIES / "reprise-rl"', c8_loi, re.M) is not None)
verifie("LR = 2e-5, BETA_DPO = 0,1 à la loi",
        re.search(r"^LR = 2e-5", c8_loi, re.M) is not None
        and re.search(r"^BETA_DPO = 0.1", c8_loi, re.M) is not None)

# 4. les clés de _LIGNES_CELLULES == les premières lignes des cellules v16
ns = {"_A": True, "_B": True, "_C": True, "_D": True}
exec(src_2ter, ns)          # les sondes vertes : le médecin ne court pas de cure
cles = ns["_LIGNES_CELLULES"]
premieres = {}
for c in nouvelles:
    if c["cell_type"] == "code":
        prem = texte(c).splitlines()[0].strip()
        premieres[prem] = premieres.get(prem, 0) + 1
absentes = [(nom, premiere) for nom, premiere in cles
            if premieres.get(premiere) != 1]
verifie(f"les {len(cles)} clés de la couveuse vivent chacune à UNE cellule code",
        not absentes)
for nom, premiere in absentes:
    print(f"    | clé en défaut : {nom} -> « {premiere[:60]} » vue "
          f"{premieres.get(premiere, 0)} fois")
verifie("la clé « cellule 8 » == la première ligne de la garde v16",
        dict(cles)["cellule 8 — la boucle RL"] == garde_8.splitlines()[0].strip())
verifie("la clé « cellule 2ter » == la première ligne de la 2ter",
        dict(cles)["cellule 2ter — le médecin de garde"]
        == src_2ter.splitlines()[0].strip())

# 5. la 2ter compile et vit à UNE cellule
verifie("la 2ter : importlib.metadata + escalier + chien de garde + fail-closed",
        all(s in src_2ter for s in ("_escalier_des_cures", "_courir_le_fils",
                                    "FAIL-CLOSED", "CURE_PIN_IMAGE",
                                    "MEDECIN", "journal-couveuse.json")))

# 6. le JSON : écrit puis RELU — la structure du nbformat respectée
sorties = [RACINE / "download" / NOM_V16, RACINE / "depot-git" / NOM_V16]
for chemin in sorties:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(v16, f, ensure_ascii=False, indent=1)
    relu = json.load(open(chemin, encoding="utf-8"))
    assert relu == v16, f"la relecture diverge : {chemin}"
    assert len(relu["cells"]) == 29, "29 cellules attendues"
    codes = [c for c in relu["cells"] if c["cell_type"] == "code"]
    assert all("source" in c and "outputs" in c and "execution_count" in c
               for c in codes), "une cellule code dégénérée"

# 7. LA GARDE SECRETS (celle du dépôt même : empreintes + motifs + entropie)
import subprocess
r = subprocess.run([sys.executable, str(RACINE / "depot-git" / "scan_secrets.py"),
                    str(sorties[0])], capture_output=True, text=True)
verifie("la garde des secrets du dépôt : 0 détection sur le notebook v16",
        r.returncode == 0 and "0 détection" in r.stdout)
if r.returncode != 0:
    print(r.stdout[-800:])

# -------------------------------------------------------------------- LE BILAN
print()
if echecs:
    print("ÉCHECS :", echecs)
    sys.exit(1)
tailles = {str(p): p.stat().st_size for p in sorties}
print(f"[v16] CONSTRUITE ET VÉRIFIÉE — {len(nouvelles)} cellules "
      f"(v15 : {len(cellules)} + markdown 2ter + code 2ter) ; "
      f"{tailles[str(sorties[0])]} octets à download/ et au dépôt git")
