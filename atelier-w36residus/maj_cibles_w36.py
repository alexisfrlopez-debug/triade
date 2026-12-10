#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MISE À JOUR DU REGISTRE DES CIBLES — LA VAGUE 36, LE PROMPT P1, RÉSIDU n° 4 :
la ligne intégrale CIB-AES-512 PORTE désormais la mesure métal de la vague 32
(4,92×/4,90× à l'EVP 100,7/100,2 ns — atelier-w32vaes512metal/analyse-metal.json,
la même source consignée que le manuscrit §3.7), et la tête compacte SE
RECOMPOSE de la ligne (recomposer_tetes.py : la mesure courante = le premier
opérande de la colonne mesure — 4,92 désormais).

LA LOI (la partition D.11) : AUCUNE valeur mesurée touchée, AUCUNE cible
re-tirée ; la ligne GAGNE la mesure qui fonde le verdict courant publié au
manuscrit depuis la vague 32 ; le verdict DEMEURE MANQUÉE (la cible ≤ 1,05×,
jamais re-tirée).

Chaque remplacement EST ANCRÉ ; les nombres sont RECALCULÉS du json consigné
(jamais retapés)."""
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
CIBLES = REPO / "CIBLES.md"
SRC_MÉTAL = REPO / "atelier-w32vaes512metal" / "analyse-metal.json"

FAITS = []


def remplace(txt, ancien, nouveau, nom):
    if ancien not in txt:
        raise SystemExit(f"[w36cibles] ANCRE INTROUVABLE — {nom}")
    if txt.count(ancien) != 1:
        raise SystemExit(f"[w36cibles] ANCRE NON UNIQUE — {nom}")
    FAITS.append(nom)
    return txt.replace(ancien, nouveau)


# ---------------------------------------------------------------------------
# LES NOMBRES RECALCULÉS du json consigné (jamais retapés)
# ---------------------------------------------------------------------------
d = json.loads(SRC_MÉTAL.read_text(encoding="utf-8"))
v2A = d["sessions"]["A"]["pieces"]["sched512v2"]["contexte_pose"]["mediane"]
v2B = d["sessions"]["B"]["pieces"]["sched512v2"]["contexte_pose"]["mediane"]
evpA = d["sessions"]["A"]["pieces"]["evp"]["contexte_pose"]["mediane"]
evpB = d["sessions"]["B"]["pieces"]["evp"]["contexte_pose"]["mediane"]
rA, rB = round(v2A / evpA, 2), round(v2B / evpB, 2)
assert (v2A, v2B, evpA, evpB, rA, rB) == (495.7, 490.8, 100.7, 100.2, 4.92, 4.9), \
    f"[w36cibles] les nombres du métal divergent du consigné : {v2A}/{v2B} {evpA}/{evpB} {rA}/{rB}"

# ---------------------------------------------------------------------------
# (1) LA LIGNE INTÉGRALE : la mesure métal de la vague 32 EN TÊTE de la
#     colonne mesure (la mesure courante — celle qui fonde le verdict publié)
# ---------------------------------------------------------------------------
ANCRE_MESURE = ("| ≤ 1,05 × EVP à contexte posé | 3,66 × (524,8/143,4) le portage C [vague 29] ; ")
MESURE_MÉTAL = (f"| ≤ 1,05 × EVP à contexte posé | {str(rA).replace('.', ',')} × "
                f"({str(v2A).replace('.', ',')}/{str(evpA).replace('.', ',')}) / "
                f"{str(rB).replace('.', ',')} × ({str(v2B).replace('.', ',')}/{str(evpB).replace('.', ',')}) "
                f"LE SCHEDULE v2 AU MÉTAL NU [vague 32 — atelier-w32vaes512metal, la mesure fondant le "
                f"verdict courant publié au manuscrit §3.7 ; l'EVP AU MÉTAL 100,7/100,2 ns — un AUTRE "
                f"silicium que le plafond d'ère du bac 143,4/143,6 ns : les DEUX empreintes nommées, "
                f"jamais confondues] ; 3,66 × (524,8/143,4) le portage C [vague 29] ; ")
T = remplace(CIBLES.read_text(encoding="utf-8"), ANCRE_MESURE, MESURE_MÉTAL,
             "(4) la ligne intégrale CIB-AES-512 porte la mesure métal de la "
             "vague 32 (4,92×/4,90× à l'EVP 100,7/100,2 ns — recalculée du json "
             "consigné, jamais retapée)")

# ---------------------------------------------------------------------------
# (2) LE VERDICT : la note datée porte la vague 32 au métal (le verdict
#     DEMEURE MANQUÉE — la cible jamais re-tirée)
# ---------------------------------------------------------------------------
ANCRE_VERDICT = ("| MANQUÉE (vague 29 à 5,30×, vague 30 à 4,24× — atelier-w30vaes512opt : "
                 "CIB-AES-105 DEMEURE manquée et datée, jamais re-tirée ; ")
VERDICT_NOUVEAU = ("| MANQUÉE (vague 32 au métal nu à 4,92×/4,90× — atelier-w32vaes512metal, "
                    "l'écart exact publié ; vague 29 à 5,30×, vague 30 à 4,24× — atelier-w30vaes512opt : "
                    "CIB-AES-105 DEMEURE manquée et datée, jamais re-tirée ; ")
T = remplace(T, ANCRE_VERDICT, VERDICT_NOUVEAU,
             "le verdict CIB-AES-512 : la vague 32 au métal datée à la note "
             "(MANQUÉE demeure, la cible jamais re-tirée)")

CIBLES.write_text(T, encoding="utf-8")

# ---------------------------------------------------------------------------
# (3) LA TÊTE RECOMPOSÉE — l'épreuve immédiate (recomposer_tetes.py)
# ---------------------------------------------------------------------------
sys.path.insert(0, str(REPO / "scripts/vague35"))
import recomposer_tetes as rt  # noqa: E402
for c in rt.lignes_cibles(CIBLES):
    if c[0] == "CIB-AES-512":
        tete = rt.tete(c, CIBLES)
        assert tete.startswith("CIB-AES-512 — MANQUÉE · mesuré 4,92 ·"), \
            f"[w36cibles] la tête ne se recompose pas comme attendu : {tete}"
        print(f"[w36cibles] la tête recomposée : {tete[:96]}…")
        break
else:
    raise SystemExit("[w36cibles] la ligne CIB-AES-512 introuvable")

print("[w36cibles] le registre mis à jour :")
for f in FAITS:
    print("  -", f)
