#!/usr/bin/env python3
"""S03-Alpha — CONSTRUIRE LA v18 (le praticien : le mal JIT tué à la racine).

La v18 naît de la v17 (md5 recoupé — la pharmacie vécue au compute par le
maître le 12/12 : DEUX fils tombèrent du même mal JIT, la pharmacie
ÉPUISÉE d'office) par CINQ gestes seuls : (1) le titre porté à v18 + le
bloc du remède v18 appendé ; (2) le markdown de la 2ter remplacé ; (3) le
CODE de la 2ter remplacé (LE PRATICIEN + la pharmacie affinée) ; (4) le
markdown de la cellule 5 remplacé ; (5) le CODE de la cellule 5 EXTENDU —
la loi v15 du gym INTACTE EN TÊTE, le suffixe du pansement appendé — le
reste, LA CELLULE 8 ENTIERE (la garde + la boucle) comprise, demeure BYTE
POUR BYTE la v17 (elle-même la v16, la couveuse vécue)."""
import json
import pathlib
import sys
import tempfile

RACINE = pathlib.Path("/home/z/my-project")
V17 = RACINE / "depot-git" / \
    "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-pharmacie-v17.ipynb"
DOSSIER_V18 = RACINE / "scripts" / "v18"
NOM_V18 = "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-praticien-v18.ipynb"
MD5_V17_ATTENDU = "c297fa3e388b5d979439e05b96f8ffbb"

sys.path.insert(0, str(DOSSIER_V18))
from markdowns_v18 import (TITRE_V18, ANCIEN_TITRE_V17, BLOC_REMEDE_V18,
                           MARKDOWN_2TER_V18, MARKDOWN_GYM_V18)

# ------------------------------------------------------------------ les pièces
import hashlib

md5 = hashlib.md5(V17.read_bytes()).hexdigest()
assert md5 == MD5_V17_ATTENDU, f"la v17 du dépôt a dérivé ({md5})"
src_2ter = (DOSSIER_V18 / "cellule_2ter.py").read_text(encoding="utf-8").rstrip("\n")
suffixe_5 = (DOSSIER_V18 / "cellule_5_suffixe.py").read_text(encoding="utf-8").rstrip("\n")

v17 = json.loads(V17.read_text(encoding="utf-8"))
cellules = v17["cells"]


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
assert texte(cellules[0]).startswith(ANCIEN_TITRE_V17), "le titre v17 inattendu"
nouveau_titre = (TITRE_V18 + texte(cellules[0])[len(ANCIEN_TITRE_V17):]
                 + BLOC_REMEDE_V18)

# ---- LES CELLULES REMPLACÉES (2ter md = idx 9, 2ter code = idx 10,
# ---- gym md = idx 15, gym code = idx 16 EXTENDU du suffixe)
assert texte(cellules[9]).startswith("## Cellule 2ter"), "l'index 2ter md dérivé"
assert cellules[10]["cell_type"] == "code", "l'index 10 doit être le code 2ter"
assert texte(cellules[10]).startswith("import importlib.metadata"), \
    "l'index 10 doit être le code 2ter v17"
assert texte(cellules[15]).startswith("## Cellule 5"), "l'index 15 md dérivé"
assert cellules[16]["cell_type"] == "code", "l'index 16 doit être le code gym"
assert texte(cellules[16]).startswith("import hashlib, json, sys"), \
    "l'index 16 doit être le code gym v15/v17"
gym_v17 = texte(cellules[16])          # LA LOI v15 du gym — le suffixe appendu
gym_v18 = gym_v17 + "\n" + suffixe_5
assert gym_v18.startswith(gym_v17), "la loi v15 du gym doit demeurer en tête"

# ------------------------------------------------------------- L'ASSEMBLAGE
nouvelles = []
for i, c in enumerate(cellules):
    if i == 0:
        nouvelles.append(md_cell(nouveau_titre))
    elif i == 9:
        nouvelles.append(md_cell(MARKDOWN_2TER_V18))
    elif i == 10:
        nouvelles.append(code_cell(src_2ter))
    elif i == 15:
        nouvelles.append(md_cell(MARKDOWN_GYM_V18))
    elif i == 16:
        nouvelles.append(code_cell(gym_v18))
    else:
        nouvelles.append(c)                # LA LOI — byte pour byte la v17
v18 = {"nbformat": v17["nbformat"], "nbformat_minor": v17["nbformat_minor"],
       "metadata": v17["metadata"], "cells": nouvelles}
assert len(nouvelles) == len(cellules) == 29, "le compte des cellules dévie"

# ============================================================ LES VÉRIFICATIONS
echecs = []


def verifie(nom, condition):
    print(("VERT  " if condition else "ROUGE ") + nom)
    if not condition:
        echecs.append(nom)


# 1. LA LOI BYTE POUR BYTE : toute cellule ni touchée ni remplacée == v17
# (les index v18 : 0 titre porté ; 9-10 la 2ter née ; 15-16 le gym pansé —
# LA CELLULE 8 ENTIERE (idx 21-22 : la garde + la boucle au fils) DEMEURE
# CELLE DE LA v17)
touches_v17 = {0, 9, 10, 15, 16}
verifie(f"LA LOI BYTE POUR BYTE : {29 - 5} cellules inchangées "
        "(la cellule 8 comprise)",
        [texte(a) for i, a in enumerate(cellules) if i not in touches_v17]
        == [texte(b) for i, b in enumerate(nouvelles) if i not in touches_v17])
verifie("la cellule 8 (idx 22) == v17 BYTE POUR BYTE (la couveuse vécue)",
        texte(nouvelles[22]) == texte(cellules[22]))
verifie("la cellule 8 markdown (idx 21) == v17 BYTE POUR BYTE",
        texte(nouvelles[21]) == texte(cellules[21]))
verifie("la loi v15 du gym INTACTE EN TÊTE de la cellule 5 v18 (idx 16)",
        texte(nouvelles[16]).startswith(gym_v17))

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
verifie("la boucle appelle triade_gym.episode (le pansement lui répond)",
        "v = triade_gym.episode(bloc, logique)" in c8_loi)

# 3. la 2ter v18 : la pharmacie v17 PORTÉE + le praticien + les affinages
verifie("la 2ter : pharmacie v17 (diagnosticien, mémoire, image) INTACTE",
        all(s in src_2ter for s in ("_PHARMACOPEE", "_diagnostiquer",
                                     "_poser_la_cure", "_juger_les_cures",
                                     "_lire_la_mémoire", "_préposer_la_cure_au_boot",
                                     "image_guérie", "_état_du_socle",
                                     "_mémoire_du_journal_v16", "journal-couveuse.json",
                                     "FAIL-CLOSED", "CURE_PIN_IMAGE",
                                     "PHARMACIE_MEMOIRE")))
verifie("la 2ter v18 : LE PRATICIEN entier (sandbox, mots, épreuve)",
        all(s in src_2ter for s in ("_pansement_episode", "_praticien_demander",
                                     "_praticien_ressusciter",
                                     "_épreuve_de_la_batterie",
                                     "_consigner_mot_du_mal", "_lire_mots_du_mal",
                                     "mots-du-mal.jsonl", "_BATTERIE_MAL",
                                     "FORME-INENCODABLE", "CUDA_VISIBLE_DEVICES",
                                     "TROP DE MORTS", "_porter_les_mots_au_journal")))
verifie("la 2ter v18 : les affinages de la pharmacie (le run vécu)",
        all(s in src_2ter for s in ("RELANCE NUE SAUTÉE",
                                     "ÉPINGLES DU PÈRE SANS MUNITION",
                                     "LES MOTS DU MAL")))
verifie("la 2ter : les réglages v17 intacts + les nouveaux",
        all(s in src_2ter for s in ("COUVEUSE_ACTIVEE = True", "COUVEUSE_MAX_ESSAIS = 4",
                                    "COUVEUSE_SILENCE_S = 7200", "CURE_PIN_IMAGE = None",
                                    "_PRATICIEN_ACTIVE = True",
                                    "_PRATICIEN_MORTS_MAX = 100")))

# 4. la cellule 5 v18 : la loi v15 en tête + le pansement appendé
c5 = texte(nouvelles[16])
verifie("la cellule 5 : les essais à vue NUS v15 INTACTS (la loi)",
        all(s in c5 for s in ("r = triade_gym.episode(la_verte[\"bloc\"], la_verte[\"reponse\"])",
                              "assert r[\"recompense_totale\"] == 5.0",
                              "cmp qword ptr [rax], qword ptr [rbx]",
                              "drive_pousser_si_actif(\"plan-headline-gele.json\")")))
verifie("la cellule 5 v18 : LE PANSEMENT posé + L'ÉPREUVE courue",
        all(s in c5 for s in ("_l_episode_nu = triade_gym.episode",
                              "triade_gym.episode = _pansement_episode(_l_episode_nu)",
                              "_épreuve_de_la_batterie(triade_gym.episode)",
                              "_praticien_reposer()",
                              "LA FIDÉLITÉ PROUVÉE",
                              "L'ÉPREUVE PASSÉE")))
verifie("la cellule 5 v18 : le suffixe EXACTEMENT le fichier source",
        c5.endswith(suffixe_5))
compile(suffixe_5, "<suffixe 5>", "exec")     # le suffixe compile seul

# 5. les clés de _LIGNES_CELLULES == les premières lignes des cellules v18
#    (la 2ter exécutée au noyau du constructeur : sondes vertes, mémoire absente)
bac = pathlib.Path(tempfile.mkdtemp(prefix="construire-v18-"))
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
verifie("la clé « cellule 2ter » == la première ligne de la 2ter v18",
        dict(cles)["cellule 2ter — la pharmacie automatique"]
        == src_2ter.splitlines()[0].strip())
verifie("la clé « cellule 5 » == la première ligne v15 (inchangée)",
        dict(cles)["cellule 5 — le gym"] == "import hashlib, json, sys")

# 6. le JSON : écrit puis RELU — la structure du nbformat respectée
sorties = [RACINE / "download" / NOM_V18, RACINE / "depot-git" / NOM_V18]
for chemin in sorties:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(v18, f, ensure_ascii=False, indent=1)
    relu = json.load(open(chemin, encoding="utf-8"))
    assert relu == v18, f"la relecture diverge : {chemin}"
    assert len(relu["cells"]) == 29, "29 cellules attendues"
    codes = [c for c in relu["cells"] if c["cell_type"] == "code"]
    assert all("source" in c and "outputs" in c and "execution_count" in c
               for c in codes), "une cellule code dégénérée"

# 7. LA GARDE SECRETS (celle du dépôt même : empreintes + motifs + entropie)
import subprocess
r = subprocess.run([sys.executable, str(RACINE / "depot-git" / "scan_secrets.py"),
                    str(sorties[0])], capture_output=True, text=True)
verifie("la garde des secrets du dépôt : 0 détection sur le notebook v18",
        r.returncode == 0 and "0 détection" in r.stdout)
if r.returncode != 0:
    print(r.stdout[-800:])

# -------------------------------------------------------------------- LE BILAN
print()
if echecs:
    print("ÉCHECS :", echecs)
    sys.exit(1)
md5_v18 = hashlib.md5(sorties[0].read_bytes()).hexdigest()
tailles = {str(p): p.stat().st_size for p in sorties}
print(f"[v18] CONSTRUITE ET VÉRIFIÉE — 29 cellules (v17 : 29 ; SEULES touchées "
      f"le titre + la 2ter markdown + la 2ter code + le gym markdown + le gym "
      f"code EXTENDU du pansement) ; {tailles[str(sorties[0])]} "
      f"octets à download/ et au dépôt git ; md5 {md5_v18}")
