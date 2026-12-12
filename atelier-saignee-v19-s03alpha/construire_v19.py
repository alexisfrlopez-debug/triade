#!/usr/bin/env python3
"""S03-Alpha — CONSTRUIRE LA v19 (la saignée : le mal OOM guéri de sa
famille fausse).

La v19 naît de la v18 (md5 recoupé — le praticien vécu au compute par le
maître le 12/12 à 14h : LE MAL JIT TUÉ, mais QUATRE fils tombèrent du
MÊME mal OOM au pas 143, la pharmacie le crut transitoire et brûla les
quatre lancements contre le même mur) par TROIS gestes seuls : (1) le
titre porté à v19 + le bloc du remède v19 appendé ; (2) le markdown de la
2ter remplacé ; (3) le CODE de la 2ter remplacé (LA SAIGNÉE avant chaque
fils + LE MAL OOM À SA FAMILLE) — le reste, LA CELLULE 8 ENTIERE (la
garde + la boucle) ET LA CELLULE 5 (le praticien) comprises, demeure
BYTE POUR BYTE la v18 (elle-même la loi v15 sous la garde v16)."""
import json
import pathlib
import sys
import tempfile

RACINE = pathlib.Path("/home/z/my-project")
V18 = RACINE / "depot-git" / \
    "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-praticien-v18.ipynb"
DOSSIER_V19 = RACINE / "scripts" / "v19"
NOM_V19 = "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-saignee-v19.ipynb"
MD5_V18_ATTENDU = "e76504ed5ea2624ce74b9fcd8de5ee09"

sys.path.insert(0, str(DOSSIER_V19))
from markdowns_v19 import (TITRE_V19, ANCIEN_TITRE_V18, BLOC_REMEDE_V19,
                           MARKDOWN_2TER_V19)

# ------------------------------------------------------------------ les pièces
import hashlib

md5 = hashlib.md5(V18.read_bytes()).hexdigest()
assert md5 == MD5_V18_ATTENDU, f"la v18 du dépôt a dérivé ({md5})"
src_2ter = (DOSSIER_V19 / "cellule_2ter.py").read_text(
    encoding="utf-8").rstrip("\n")

v18 = json.loads(V18.read_text(encoding="utf-8"))
cellules = v18["cells"]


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
assert texte(cellules[0]).startswith(ANCIEN_TITRE_V18), "le titre v18 inattendu"
nouveau_titre = (TITRE_V19 + texte(cellules[0])[len(ANCIEN_TITRE_V18):]
                 + BLOC_REMEDE_V19)

# ---- LES CELLULES REMPLACÉES (2ter md = idx 9, 2ter code = idx 10)
assert texte(cellules[9]).startswith("## Cellule 2ter"), "l'index 2ter md dérivé"
assert cellules[10]["cell_type"] == "code", "l'index 10 doit être le code 2ter"
assert texte(cellules[10]).startswith("import importlib.metadata"), \
    "l'index 10 doit être le code 2ter v18"

# ------------------------------------------------------------- L'ASSEMBLAGE
nouvelles = []
for i, c in enumerate(cellules):
    if i == 0:
        nouvelles.append(md_cell(nouveau_titre))
    elif i == 9:
        nouvelles.append(md_cell(MARKDOWN_2TER_V19))
    elif i == 10:
        nouvelles.append(code_cell(src_2ter))
    else:
        nouvelles.append(c)                # LA LOI — byte pour byte la v18
v19 = {"nbformat": v18["nbformat"], "nbformat_minor": v18["nbformat_minor"],
       "metadata": v18["metadata"], "cells": nouvelles}
assert len(nouvelles) == len(cellules) == 29, "le compte des cellules dévie"

# ============================================================ LES VÉRIFICATIONS
echecs = []


def verifie(nom, condition):
    print(("VERT  " if condition else "ROUGE ") + nom)
    if not condition:
        echecs.append(nom)


# 1. LA LOI BYTE POUR BYTE : toute cellule ni touchée ni remplacée == v18
# (les index v19 : 0 titre porté ; 9-10 la 2ter née — LA CELLULE 8 ENTIERE
# (idx 21-22 : la garde + la boucle au fils) ET LA CELLULE 5 (idx 15-16 :
# le praticien) DEMEURENT celles de la v18)
touches_v18 = {0, 9, 10}
verifie(f"LA LOI BYTE POUR BYTE : {29 - 3} cellules inchangées "
        "(la cellule 8 et la cellule 5 comprises)",
        [texte(a) for i, a in enumerate(cellules) if i not in touches_v18]
        == [texte(b) for i, b in enumerate(nouvelles) if i not in touches_v18])
verifie("la cellule 8 (idx 22) == v18 BYTE POUR BYTE (la couveuse vécue)",
        texte(nouvelles[22]) == texte(cellules[22]))
verifie("la cellule 8 markdown (idx 21) == v18 BYTE POUR BYTE",
        texte(nouvelles[21]) == texte(cellules[21]))
verifie("la cellule 5 (idx 16) == v18 BYTE POUR BYTE (le praticien intact)",
        texte(nouvelles[16]) == texte(cellules[16]))
verifie("la cellule 7 (idx 20) == v18 BYTE POUR BYTE (les paliers intacts)",
        texte(nouvelles[20]) == texte(cellules[20]))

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
verifie("le décès OOM AVANT la paire relève TOUJOURS (la loi d'antan)",
        "AVANT la paire" in c8_loi)

# 3. la 2ter v19 : LA SAIGNÉE + LE MAL OOM À SA FAMILLE (la pharmacie portée)
verifie("la 2ter : pharmacie v17/v18 PORTÉE (diagnosticien, mémoire, image)",
        all(s in src_2ter for s in ("_PHARMACOPEE", "_diagnostiquer",
                                     "_poser_la_cure", "_juger_les_cures",
                                     "_lire_la_mémoire", "_préposer_la_cure_au_boot",
                                     "image_guérie", "_état_du_socle",
                                     "_mémoire_du_journal_v16", "journal-couveuse.json",
                                     "FAIL-CLOSED", "CURE_PIN_IMAGE",
                                     "PHARMACIE_MEMOIRE")))
verifie("la 2ter : LE PRATICIEN entier (sandbox, mots, épreuve) INTACT",
        all(s in src_2ter for s in ("_pansement_episode", "_praticien_demander",
                                     "_praticien_ressusciter",
                                     "_épreuve_de_la_batterie",
                                     "_consigner_mot_du_mal", "_lire_mots_du_mal",
                                     "mots-du-mal.jsonl", "_BATTERIE_MAL",
                                     "FORME-INENCODABLE", "CUDA_VISIBLE_DEVICES",
                                     "TROP DE MORTS", "_porter_les_mots_au_journal")))
verifie("la 2ter v19 : LA SAIGNÉE entière (marche des noms, Out, lavage doublé)",
        all(s in src_2ter for s in ("_saigner_le_noyau", "_tient_cuda",
                                     "LE NOYAU RENDU À NU", "Out.clear()",
                                     "ipc_collect", "mem_get_info",
                                     "le plafond du fils", "_gc.collect()",
                                     "_avant / 2**30", "lancement qui suit")))
verifie("la 2ter v19 : LE RECENSEMENT (jamais muet — les teneurs nommés)",
        all(s in src_2ter for s in ("recensement", "les plus ",
                                    "TENEURS NOMMÉS", "_gc.get_objects()",
                                    "most_common(5)")))
verifie("la 2ter v19 : LE MAL OOM À SA FAMILLE (plus jamais transitoire)",
        all(s in src_2ter for s in ("LE_MAL_OOM", "_FAMILLE_OOM",
                                     "la saignée du noyau",
                                     "deux lancements lui suffisent",
                                     "GPU PLUS GROS", "A100/L4",
                                     "SA famille est LA SAIGNÉE")))
verifie("la 2ter v19 : la saignée AVANT CHAQUE fils au superviseur",
        "_saigner_le_noyau(essai)" in src_2ter
        and "# (v19) LE NOYAU RENDU À NU avant CHAQUE fils" in src_2ter)
verifie("la 2ter : les réglages v18 intacts + les nouveaux",
        all(s in src_2ter for s in ("COUVEUSE_ACTIVEE = True", "COUVEUSE_MAX_ESSAIS = 4",
                                    "COUVEUSE_SILENCE_S = 7200", "CURE_PIN_IMAGE = None",
                                    "_PRATICIEN_ACTIVE = True",
                                    "_PRATICIEN_MORTS_MAX = 100")))

# 4. la cellule 5 v18 : LE PANSEMENT INTACT (byte pour byte — copiée telle
#    quelle, la preuve par morceaux choisis)
c5 = texte(nouvelles[16])
verifie("la cellule 5 : le praticien v18 INTACT (la loi v15 en tête)",
        all(s in c5 for s in ("assert r[\"recompense_totale\"] == 5.0",
                              "triade_gym.episode = _pansement_episode(_l_episode_nu)",
                              "LA FIDÉLITÉ PROUVÉE", "L'ÉPREUVE PASSÉE")))

# 5. les clés de _LIGNES_CELLULES == les premières lignes des cellules v19
#    (la 2ter exécutée au noyau du constructeur : sondes vertes, mémoire absente)
bac = pathlib.Path(tempfile.mkdtemp(prefix="construire-v19-"))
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
verifie("la clé « cellule 2ter » == la première ligne de la 2ter v19",
        dict(cles)["cellule 2ter — la pharmacie automatique"]
        == src_2ter.splitlines()[0].strip())
verifie("la clé « cellule 5 » == la première ligne v15 (inchangée)",
        dict(cles)["cellule 5 — le gym"] == "import hashlib, json, sys")

# 6. le JSON : écrit puis RELU — la structure du nbformat respectée
sorties = [RACINE / "download" / NOM_V19, RACINE / "depot-git" / NOM_V19]
for chemin in sorties:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(v19, f, ensure_ascii=False, indent=1)
    relu = json.load(open(chemin, encoding="utf-8"))
    assert relu == v19, f"la relecture diverge : {chemin}"
    assert len(relu["cells"]) == 29, "29 cellules attendues"
    codes = [c for c in relu["cells"] if c["cell_type"] == "code"]
    assert all("source" in c and "outputs" in c and "execution_count" in c
               for c in codes), "une cellule code dégénérée"

# 7. LA GARDE SECRETS (celle du dépôt même : empreintes + motifs + entropie)
import subprocess
r = subprocess.run([sys.executable, str(RACINE / "depot-git" / "scan_secrets.py"),
                    str(sorties[0])], capture_output=True, text=True)
verifie("la garde des secrets du dépôt : 0 détection sur le notebook v19",
        r.returncode == 0 and "0 détection" in r.stdout)
if r.returncode != 0:
    print(r.stdout[-800:])

# -------------------------------------------------------------------- LE BILAN
print()
if echecs:
    print("ÉCHECS :", echecs)
    sys.exit(1)
md5_v19 = hashlib.md5(sorties[0].read_bytes()).hexdigest()
tailles = {str(p): p.stat().st_size for p in sorties}
print(f"[v19] CONSTRUITE ET VÉRIFIÉE — 29 cellules (v18 : 29 ; SEULES touchées "
      f"le titre + la 2ter markdown + la 2ter code) ; {tailles[str(sorties[0])]} "
      f"octets à download/ et au dépôt git ; md5 {md5_v19}")
