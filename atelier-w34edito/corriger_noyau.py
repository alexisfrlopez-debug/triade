#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CORRECTIONS DU NOYAU après la première compilation (la porte de reconstruction).

1. LES RÉFÉRENCES CROISÉES : neuf labels vivent aux annexes (sec:v150 à A.3,
   les huit tables de preuves à B) — le package xr résout les numéros depuis
   annexes.aux, et la prose porte la mention « of the companion annexes » à
   chaque renvoi (quinze endroits).

2. LA TABLE DES STATUTS portée aux formulations exactes de la pièce v0.37.0 :
   le statut trois-bras « measured (n=7, pre-registered) » et l'évidence
   oracle complétée de la phrase CIB-EDIT-AMORTI (la clôture du coût à la
   même vague, les gains recomposés) — le statut oracle « measured,
   hypothesis REFUTED ».
"""
import pathlib
import re

ICI = pathlib.Path(__file__).resolve().parent
NOYAU = ICI / "sources/noyau.tex"
STATUTS = ICI / "sources/donnees/statuts_v238.tex"
PORTEUR = ICI / "porter_statuts_v238.py"

# ---------------------------------------------------------------------------
# 1) le porteur de statuts corrigé aux formulations exactes de la pièce
# ---------------------------------------------------------------------------
CORRECTIONS_PORTEUR = [
    # le statut trois-bras : « measured (n=7, pre-registered) »
    (r'("Three-arm baseline vs.\\ the standard workflow (wave 32)", "measured",',
     r'("Three-arm baseline vs.\\ the standard workflow (wave 32)", '
     r'"measured ($n{=}7$, pre-registered)",'),
    # le statut oracle : « measured, hypothesis REFUTED »
    (r'("Oracle inter-family independence (wave 32)", "measured, FALSIFIED",',
     r'("Oracle inter-family independence (wave 32)", '
     r'"measured, hypothesis REFUTED",'),
    # l'évidence oracle : la phrase CIB-EDIT-AMORTI de la pièce
    (r'"memorised public RFC digests and the IV --- falsified at replay, "'
     '\n     ' r'"published as such"',
     r'"memorised public RFC digests and the IV --- falsified at replay, "'
     '\n     ' r'"published as a clean negative; the cost target CIB-EDIT-AMORTI closed "'
     '\n     ' r'"the same wave (101.7/121.6/121.3 at account v3 $\\leq$ 150, the "'
     '\n     ' r'"refactured reading and the earlier miss 501.8/496.9/491.6 published "'
     '\n     ' r'"beside, gains 4.93$\\times$/4.09$\\times$/4.05$\\times$ recomposed)"'),
]

# ---------------------------------------------------------------------------
# 2) les renvois du noyau vers la pièce compagne (quinze endroits)
# ---------------------------------------------------------------------------
REMPLOI = [
    ("(Table~\\ref{tab:empreintes} lists the sealed artifacts",
     "(Table~\\ref{tab:empreintes} of the companion annexes lists the sealed artifacts"),
    ("criteria (Table~\\ref{tab:jalons}); M0 established",
     "criteria (Table~\\ref{tab:jalons} of the companion annexes); M0 established"),
    ("(Table~\\ref{tab:runs}). Verification volumes",
     "(Table~\\ref{tab:runs} of the companion annexes). Verification volumes"),
    ("consolidated in Table~\\ref{tab:oracles}.",
     "consolidated in Table~\\ref{tab:oracles} of the companion annexes."),
    ("Table~\\ref{tab:campagne}\nreports the complete campaign",
     "Table~\\ref{tab:campagne} of the companion annexes\nreports the complete campaign"),
    ("Table~\\ref{tab:runs} reports the twelve terrain runs",
     "Table~\\ref{tab:runs} of the companion annexes reports the twelve terrain runs"),
    ("(Table~\\ref{tab:campagne-d210}) read:",
     "(Table~\\ref{tab:campagne-d210} of the companion annexes) read:"),
    ("Table~\\ref{tab:budgets} shows the M1 instrumentation",
     "Table~\\ref{tab:budgets} of the companion annexes shows the M1 instrumentation"),
    ("re-measurement (Table~\\ref{tab:preuves}): the three operations",
     "re-measurement (Table~\\ref{tab:preuves} of the companion annexes): the three operations"),
    ("(Table~\\ref{tab:empreintes}); the 0.1.1 release",
     "(Table~\\ref{tab:empreintes} of the companion annexes); the 0.1.1 release"),
    ("(Table~\\ref{tab:empreintes}) while every code block",
     "(Table~\\ref{tab:empreintes} of the companion annexes) while every code block"),
    ("Section~\\ref{sec:v150}; Tables~\\ref{tab:preuves} and~\\ref{tab:statuts})",
     "Section~\\ref{sec:v150} of the companion annexes; "
     "Tables~\\ref{tab:preuves} (companion annexes) and~\\ref{tab:statuts})"),
    ("the v0.15.0 programme (Section~\\ref{sec:v150}) has since lifted",
     "the v0.15.0 programme (Section~\\ref{sec:v150} of the companion annexes) has since lifted"),
    ("Section~\\ref{sec:v150}, Tables~\\ref{tab:preuves} and~\\ref{tab:statuts});",
     "Section~\\ref{sec:v150} of the companion annexes, "
     "Tables~\\ref{tab:preuves} (companion annexes) and~\\ref{tab:statuts});"),
]

# le préambule : xr pour les références externes
XR = ("\\usepackage[numbers,sort&compress]{natbib}\n",
      "\\usepackage[numbers,sort&compress]{natbib}\n"
      "\\usepackage{xr}\n\\externaldocument{annexes}\n")


def corriger_porteur():
    s = PORTEUR.read_text(encoding="utf-8")
    for old, new in CORRECTIONS_PORTEUR:
        if old in s:
            s = s.replace(old, new)
        else:
            assert new in s, f"ni l'ancre ni la correction du porteur : {old[:60]}"
    PORTEUR.write_text(s, encoding="utf-8")
    # re-rend la table des statuts corrigée
    import subprocess
    r = subprocess.run(["python3", str(PORTEUR)], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout.strip().splitlines()[-1]


def corriger_noyau():
    s = NOYAU.read_text(encoding="utf-8")
    if XR[0] in s:
        s = s.replace(XR[0], XR[1], 1)
    else:
        assert XR[1] in s, "le préambule xr est introuvable"
    faits = 0
    for old, new in REMPLOI:
        if old in s:
            s = s.replace(old, new)
            faits += 1
        else:
            assert new in s, f"le renvoi est introuvable : {old[:60]}"
    NOYAU.write_text(s, encoding="utf-8")
    return faits


if __name__ == "__main__":
    print(corriger_porteur())
    print("Renvois corrigés :", corriger_noyau())
