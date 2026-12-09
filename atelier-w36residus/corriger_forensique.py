#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CORRECTION DE LA FORENSIQUE DE L'ERRATUM D278 — LA VAGUE 36, LE PROMPT P1,
RÉSIDU n° 5 : la phrase d'antan « la division au diviseur glissé 1 024 000
eût donné 14,34 » NE SE RECOMPOSE PAS D'ELLE-MÊME (14 800 064 ÷ 1 024 000 =
14,45, PAS 14,34 — c'est le VRAI numérateur 14 680 064 qui donne 14,34 au
diviseur glissé).

LA CORRECTION, AUX DEUX SOURCES (la phrase vit au rapport d'atelier lu
verbatim par le preuves §7, et au module partagé recomposer_operandes.py
dont le champ « lecture » nourrit recomposition.json) : les DEUX glisses
nommées séparément et CHACUNE RECOMPOSÉE —
  (a) LE NUMÉRATEUR transcrit fautivement : 14 680 064 → 14 800 064 (sous
      AUCUN diviseur exact il ne rend le plafond : 14 800 064 ÷ 2²⁰ = 14,11 ;
      14 800 064 ÷ 1 024 000 = 14,45) ;
  (b) LE QUOTIENT « 14,3 » : il ne recompose QUE du VRAI numérateur au
      diviseur glissé : 14 680 064 ÷ 1 024 000 = 14,34 ≈ 14,3.

LA LOI (la partition D.11) : AUCUNE valeur mesurée touchée (l'octet mesuré
est le plafond 14 680 064 Kio même) ; la prose de dérivation CORRIGÉE, la
correction DATÉE au rapport (l'histoire citable demeure au worklog d'antan).

Chaque remplacement EST ANCRÉ ; les quotients sont RECALCULÉS en python
(jamais retapés)."""
import json
import pathlib
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
RAPPORT = ICI.parent / "atelier-w35p1requal" / "RAPPORT-W35P1REQUAL.md"
MODULE = ICI.parent / "atelier-w35p1requal" / "recomposer_operandes.py"

FAITS = []


# ---------------------------------------------------------------------------
# LES QUOTIENTS RECALCULÉS (jamais retapés)
# ---------------------------------------------------------------------------
def q(num, den):
    return round(num / den, 2)


N_VRAI, N_FAUTIF = 14_680_064, 14_800_064
D_EXACT, D_GLISSÉ = 1024 * 1024, 1024 * 1000
assert (q(N_FAUTIF, D_GLISSÉ), q(N_VRAI, D_GLISSÉ), q(N_FAUTIF, D_EXACT)) == (14.45, 14.34, 14.11), \
    "[w36forensique] les quotients divergent du recomposé attendu"
S = lambda x: str(x).replace(".", ",")     # 14.45 → « 14,45 » (la forme imprimée)

# ---------------------------------------------------------------------------
# (1) LE RAPPORT D'ATELIER — la phrase corrigée À LA SOURCE + la note datée
# ---------------------------------------------------------------------------
PHRASE_FAUTIVE = (
    "   les quatre autres plafonds s'y recomposent au millième (11,2000 · 22,0000\n"
    "   · 49,5000 · 82,0000). Le worklog d'antan porta « 14 800 064 Kio = 14,3\n"
    "   Gio » — deux glisses à la fois (les chiffres ET le quotient) ; la\n"
    "   division au diviseur glissé 1 024 000 eût donné 14,34. La correction est")
PHRASE_CORRIGÉE = (
    "   · 49,5000 · 82,0000). Le worklog d'antan porta « 14 800 064 Kio = 14,3\n"
    "   Gio » — deux glisses à la fois, CHACUNE NOMMÉE ET RECOMPOSÉE (correctif\n"
    "   vague 36, résidu n° 5 de l'évaluation) : LE NUMÉRATEUR transcrit\n"
    "   fautivement (14 680 064 → 14 800 064 : sous AUCUN diviseur exact il ne\n"
    f"   rend le plafond — 14 800 064 ÷ 2²⁰ = {S(q(N_FAUTIF, D_EXACT))} ; 14 800 064 ÷ 1 024 000 =\n"
    f"   {S(q(N_FAUTIF, D_GLISSÉ))}, JAMAIS « 14,3 Gio ») ; LE QUOTIENT « 14,3 » ne recompose QUE du\n"
    "   VRAI numérateur au diviseur glissé : 14 680 064 ÷\n"
    f"   1 024 000 = {S(q(N_VRAI, D_GLISSÉ))}. La correction est")

T = RAPPORT.read_text(encoding="utf-8")
if T.count(PHRASE_FAUTIVE) != 1:
    raise SystemExit("[w36forensique] l'ancre du rapport : absente ou non unique")
RAPPORT.write_text(T.replace(PHRASE_FAUTIVE, PHRASE_CORRIGÉE), encoding="utf-8")
FAITS.append("(5a) le rapport d'atelier : la phrase forensique corrigée à la "
             "source (les deux glisses nommées et recomposées : 14 800 064 ÷ 1 024 000 = "
             f"{S(q(N_FAUTIF, D_GLISSÉ))} ; 14 680 064 ÷ 1 024 000 = {S(q(N_VRAI, D_GLISSÉ))})")

# ---------------------------------------------------------------------------
# (2) LE MODULE PARTAGÉ — le champ « lecture » de l'écart d'opérande
# ---------------------------------------------------------------------------
LECTURE_FAUTIVE = (
    '                "la glisse nommée (le diviseur 1 024 000 eût donné 14,34), la correction "')
LECTURE_CORRIGÉE = (
    '                "les DEUX glisses nommées et recomposées (le numérateur transcrit "\n'
    '                "fautivement 14 680 064 → 14 800 064 : 14 800 064 ÷ 2²⁰ = 14,11 et '
    '14 800 064 ÷ 1 024 000 = 14,45, jamais « 14,3 Gio » ; le quotient « 14,3 » ne "\n'
    '                "recompose que du vrai numérateur au diviseur glissé : 14 680 064 ÷ '
    '1 024 000 = 14,34), la correction "')
M = MODULE.read_text(encoding="utf-8")
if M.count(LECTURE_FAUTIVE) != 1:
    raise SystemExit("[w36forensique] l'ancre du module : absente ou non unique")
MODULE.write_text(M.replace(LECTURE_FAUTIVE, LECTURE_CORRIGÉE), encoding="utf-8")
FAITS.append("(5b) le module partagé recomposer_operandes.py : le champ "
             "« lecture » porte les deux glisses recomposées")

# ---------------------------------------------------------------------------
# (3) RECOMPOSITION.JSON RÉGÉNÉRÉ (l'artefact du labo, à l'état corrigé)
# ---------------------------------------------------------------------------
r = subprocess.run([sys.executable, str(MODULE)], cwd=MODULE.parent,
                   capture_output=True, text=True, timeout=300)
if r.returncode != 0:
    print(r.stdout[-2000:], r.stderr[-2000:])
    raise SystemExit("[w36forensique] la régénération de recomposition.json ÉCHOUA")
lue = (MODULE.parent / "recomposition.json").read_text(encoding="utf-8")
assert "14,45" in lue and "14,34" in lue and "14,11" in lue, \
    "[w36forensique] recomposition.json ne porte pas les trois quotients"
FAITS.append("(5c) recomposition.json RÉGÉNÉRÉ — l'écart d'opérande porte les "
             "trois quotients (14,11 · 14,45 · 14,34)")

print("[w36forensique] la forensique corrigée :")
for f in FAITS:
    print("  -", f)
