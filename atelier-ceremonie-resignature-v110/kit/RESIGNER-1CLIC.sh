#!/usr/bin/env bash
# ============================================================================
# TRIADE — LE CLIC DU LABORATOIRE (Linux/mac) — la re-signature v110 :
# le moteur en mode menu (le labo n'a pas tkinter au bac).
# ============================================================================
set -euo pipefail
cd "$(dirname "$0")"
python3 moteur_resignature_v110.py "$@"
