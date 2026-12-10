#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""RECOMPOSER-TÊTES — la règle de la vague 35 (le prompt 1, tâche 3) : chaque
tête compacte du registre des cibles se RECOMPOSE de sa ligne intégrale —
« verdict + mesure courante + périmètre » — jamais l'inverse. LA SOURCE UNIQUE :
CIBLES.md ; chaque composant de la tête VÉRIFIÉ présent à sa ligne (la
recomposition est une dérivation, pas une retouche).

Partagé entre le générateur de pièces (generer_pieces_v0390.py) et la classe
C38 du linter (controles_w35) — la même règle des deux côtés."""
import pathlib
import re

# les quatre lignes dont la tête d'antan divergeait de la ligne intégrale (le
# constat de l'évaluation vague 35 §3.B) : la recomposition NOMMÉE, chaque
# composant VÉRIFIÉ à sa ligne
RÈGLES_PARTICULIÈRES = {
    "CIB-HARNAIS-200": ("229/235", ["229/235", "95/235"]),
    "CIB-EDIT-FAISAB": ("9/18 hors contrainte ; 18/18 · 16/18 · 17/18 aux familles mesurées",
                         ["9/18", "18/18", "16/18", "17/18"]),
    "CIB-EDIT-AMORTI": ("max 79,4 effectif / 121,6 nominal v3 (l'ère hors contrainte : 1 895,67)",
                        ["79,4", "121,6", "1 895,67"]),
    "CIB-LOC-BUDGET": ("51 M1 HISTORIQUE-DATÉ ; le périmètre courant : 627",
                       ["51", "627", "HISTORIQUE-DATÉ"]),
}


def lignes_cibles(chemin_cibles):
    """les lignes du registre : [[c0..c7] par ligne de table]."""
    t = pathlib.Path(chemin_cibles).read_text(encoding="utf-8")
    return [[c.strip() for c in l.strip("|").split("|")]
            for l in t.splitlines() if l.startswith("| CIB-")]


def tete(c, chemin_cibles=None):
    """la tête compacte RECOMPOSÉE de la ligne intégrale :
    « <id> — <verdict> · mesuré <mesure courante> · périmètre : <périmètre> »."""
    idc, sujet, perimetre, cible, mesure, verdict = c[0], c[1], c[2], c[3], c[4], c[5]
    mot_verdict = verdict.split(" ")[0]
    if idc in RÈGLES_PARTICULIÈRES:
        mot_mesure, composants = RÈGLES_PARTICULIÈRES[idc]
        # LA VÉRIFICATION : chaque composant vit à sa ligne intégrale
        ligne_integrale = " · ".join(c)
        for comp in composants:
            assert comp in ligne_integrale, \
                f"RECOMPOSITION MENTEUSE : {comp!r} absent de la ligne {idc}"
    else:
        mot_mesure = mesure.split(" ")[0] if mesure else "—"
    return f"{idc} — {mot_verdict} · mesuré {mot_mesure} · périmètre : {perimetre}"


def _norm(t):
    import re
    return re.sub(r"\s+", " ", t)


def verifier_correspondance(texte_preuves, chemin_cibles):
    """C38 : toute tête du §2 du preuves doit être la recomposition de sa
    ligne — la correspondance aux ESPACES NORMALISÉES (pdftotext coupe les
    lignes à la largeur de la pièce) — renvoie les refus nommés."""
    refus = []
    preuves = _norm(texte_preuves)
    for c in lignes_cibles(chemin_cibles):
        attendue = _norm(tete(c, chemin_cibles))
        if attendue not in preuves:
            refus.append(("C38", "preuves",
                          f"la tête recomposée absente ou divergente : {attendue[:80]}…"))
    return refus
