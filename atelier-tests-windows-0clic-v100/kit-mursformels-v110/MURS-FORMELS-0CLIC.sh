#!/bin/sh
# TRIADE — LES MURS FORMELS 0 CLIC (v110) — le clic du laboratoire (le SMOKE)
cd "$(dirname "$0")" || exit 3
python3 moteur_formalwalls.py "$@"
