#!/usr/bin/env python3
"""S03-Alpha — CONSTRUIRE LA v17 (la pharmacie automatique).

La v17 naît de la v16 du dépôt (md5 recoupé — la couveuse VÉCUE au compute
par le maître le 12/12 au matin) par TROIS gestes seuls : (1) le titre
porté à v17 + le bloc du remède v17 appendé ; (2) le markdown de la 2ter
remplacé ; (3) le CODE de la 2ter remplacé (le médecin diagnosticien + la
mémoire des cures + l'image qui guérit) — le reste, LA CELLULE 8 ENTIERE
(la garde + la boucle) comprise, demeure BYTE POUR BYTE la v16 (vérifié
cellule par cellule à la construction même)."""
import json
import pathlib
import sys
import tempfile

RACINE = pathlib.Path("/home/z/my-project")
V16 = RACINE / "depot-git" / \
    "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-medecin-couveuse-v16.ipynb"
DOSSIER_V17 = RACINE / "scripts" / "v17"
NOM_V17 = "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-pharmacie-v17.ipynb"
MD5_V16_ATTENDU = "0263f9a1bbd80502629114913904ba80"

sys.path.insert(0, str(DOSSIER_V17))
from markdowns_v17 import TITRE_V17, ANCIEN_TITRE_V16, BLOC_REMEDE_V17, MARKDOWN_2TER_V17

# ------------------------------------------------------------------ les pièces
import hashlib

md5 = hashlib.md5(V16.read_bytes()).hexdigest()
assert md5 == MD5_V16_ATTENDU, f"la v16 du dépôt a dérivé ({md5})"
src_2ter = (DOSSIER_V17 / "cellule_2ter.py").read_text(encoding="utf-8").rstrip("\n")

v16 = json.loads(V16.read_text(encoding="utf-8"))
cellules = v16["cells"]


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
assert texte(cellules[0]).startswith(ANCIEN_TITRE_V16), "le titre v16 inattendu"
nouveau_titre = (TITRE_V17 + texte(cellules[0])[len(ANCIEN_TITRE_V16):]
                 + BLOC_REMEDE_V17)

# ---------------------- LA 2ter REMPLACÉE (markdown = idx 9, code = idx 10)
assert texte(cellules[9]).startswith("## Cellule 2ter"), "l'index 2ter md dérivé"
assert cellules[10]["cell_type"] == "code", "l'index 10 doit être le code 2ter"
assert texte(cellules[10]).startswith("import importlib.metadata"), \
    "l'index 10 doit être le code 2ter v16"

# ------------------------------------------------------------- L'ASSEMBLAGE
nouvelles = []
for i, c in enumerate(cellules):
    if i == 0:
        nouvelles.append(md_cell(nouveau_titre))
    elif i == 9:
        nouvelles.append(md_cell(MARKDOWN_2TER_V17))
    elif i == 10:
        nouvelles.append(code_cell(src_2ter))
    else:
        nouvelles.append(c)                # LA LOI — byte pour byte la v16

v17 = {"nbformat": v16["nbformat"], "nbformat_minor": v16["nbformat_minor"],
       "metadata": v16["metadata"], "cells": nouvelles}
assert len(nouvelles) == len(cellules) == 29, "le compte des cellules dévie"

# ============================================================ LES VÉRIFICATIONS
echecs = []


def verifie(nom, condition):
    print(("VERT  " if condition else "ROUGE ") + nom)
    if not condition:
        echecs.append(nom)


# 1. LA LOI BYTE POUR BYTE : toute cellule ni touchée ni remplacée == v16
# (les index v17 : 0 titre porté ; 9-10 la 2ter née — LA CELLULE 8 ENTIERE
# (idx 21-22 : la garde + la boucle au fils) DEMEURE CELLE DE LA v16)
touches_v16 = {0, 9, 10}
verifie(f"LA LOI BYTE POUR BYTE : {29 - 3} cellules inchangées (la cellule 8 comprise)",
        [texte(a) for i, a in enumerate(cellules) if i not in touches_v16]
        == [texte(b) for i, b in enumerate(nouvelles) if i not in touches_v16])
verifie("la cellule 8 (idx 22) == v16 BYTE POUR BYTE (la couveuse vécue)",
        texte(nouvelles[22]) == texte(cellules[22]))
verifie("la cellule 8 markdown (idx 21) == v16 BYTE POUR BYTE",
        texte(nouvelles[21]) == texte(cellules[21]))

# 2. la boucle de la cellule 8 : la garde v16 + la boucle v15 INTACTE dessous
c8 = texte(nouvelles[22])
verifie("la cellule 8 : la garde v16 en tête (COUVEUSE + SystemExit)",
        all(s in c8 for s in ("raise SystemExit", "_couveuse_superviser()",
                              "_reposer_point_au_noyau()", "COUVEUSE_ACTIVEE")))
import re
c8_loi = c8[c8.index("# (v15) — la boucle de la loi"):]
verifie("la cellule 8 : la boucle v15 INTACTE sous la garde",
        c8_loi == texte(cellules[22])[texte(cellules[22]).index("# (v15) — la boucle de la loi"):])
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

# 3. la 2ter v17 : elle compile, vit à UNE cellule, et porte la pharmacie
verifie("la 2ter : pharmacopée + diagnosticien + mémoire + image qui guérit",
        all(s in src_2ter for s in ("_PHARMACOPEE", "_diagnostiquer",
                                     "_poser_la_cure", "_juger_les_cures",
                                     "_lire_la_mémoire", "_préposer_la_cure_au_boot",
                                     "image_guérie", "_état_du_socle",
                                     "_mémoire_du_journal_v16", "journal-couveuse.json",
                                     "FAIL-CLOSED", "CURE_PIN_IMAGE",
                                     "PHARMACIE_MEMOIRE")))
verifie("la 2ter : les réglages de la v16 intacts + le nouveau",
        all(s in src_2ter for s in ("COUVEUSE_ACTIVEE = True", "COUVEUSE_MAX_ESSAIS = 4",
                                    "COUVEUSE_SILENCE_S = 7200", "CURE_PIN_IMAGE = None")))

# 4. les clés de _LIGNES_CELLULES == les premières lignes des cellules v17
#    (la 2ter exécutée au noyau du constructeur : sondes vertes, mémoire absente)
bac = pathlib.Path(tempfile.mkdtemp(prefix="construire-v17-"))
(bac / "journal-absent").write_text("", encoding="utf-8")
ns = {"__name__": "__construire__", "_A": True, "_B": True, "_C": True,
      "_D": True, "SORTIES": bac,
      "sonde": lambda nom, code, timeout=300: True}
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
verifie("la clé « cellule 8 » == la première ligne de la garde v16 (inchangée)",
        dict(cles)["cellule 8 — la boucle RL"]
        == "# (v16) LA COUVEUSE — le noyau NE COURT PAS la boucle : il la lance en FILS")
verifie("la clé « cellule 2ter » == la première ligne de la 2ter v17",
        dict(cles)["cellule 2ter — la pharmacie automatique"]
        == src_2ter.splitlines()[0].strip())

# 5. le JSON : écrit puis RELU — la structure du nbformat respectée
sorties = [RACINE / "download" / NOM_V17, RACINE / "depot-git" / NOM_V17]
for chemin in sorties:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(v17, f, ensure_ascii=False, indent=1)
    relu = json.load(open(chemin, encoding="utf-8"))
    assert relu == v17, f"la relecture diverge : {chemin}"
    assert len(relu["cells"]) == 29, "29 cellules attendues"
    codes = [c for c in relu["cells"] if c["cell_type"] == "code"]
    assert all("source" in c and "outputs" in c and "execution_count" in c
               for c in codes), "une cellule code dégénérée"

# 6. LA GARDE SECRETS (celle du dépôt même : empreintes + motifs + entropie)
import subprocess
r = subprocess.run([sys.executable, str(RACINE / "depot-git" / "scan_secrets.py"),
                    str(sorties[0])], capture_output=True, text=True)
verifie("la garde des secrets du dépôt : 0 détection sur le notebook v17",
        r.returncode == 0 and "0 détection" in r.stdout)
if r.returncode != 0:
    print(r.stdout[-800:])

# -------------------------------------------------------------------- LE BILAN
print()
if echecs:
    print("ÉCHECS :", echecs)
    sys.exit(1)
md5_v17 = hashlib.md5(sorties[0].read_bytes()).hexdigest()
tailles = {str(p): p.stat().st_size for p in sorties}
print(f"[v17] CONSTRUITE ET VÉRIFIÉE — 29 cellules (v16 : 29 ; SEULES touchées "
      f"le titre + la 2ter markdown + la 2ter code) ; {tailles[str(sorties[0])]} "
      f"octets à download/ et au dépôt git ; md5 {md5_v17}")
