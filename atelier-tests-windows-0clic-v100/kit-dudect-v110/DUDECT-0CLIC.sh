#!/bin/sh
# ============================================================================
# TRIADE — LA BATTERIE DUDECT 0 CLIC (v110) — DUDECT-0CLIC.sh
# LE CLIC DU LABORATOIRE (Linux/macOS — le SMOKE). L'exe demeure LA VOIE DU
# MAÎTRE ; le .bat le repli éprouvé ; le .sh l'autotest du bac.
# ============================================================================
cd "$(dirname "$0")" || exit 3
python3 moteur_dudect.py "$@"
