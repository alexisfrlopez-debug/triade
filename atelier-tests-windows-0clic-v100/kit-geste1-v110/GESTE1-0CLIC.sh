#!/usr/bin/env bash
# ============================================================================
# TRIADE — LE GESTE MACHINE 0 CLIC (v100) — GESTE1-0CLIC.sh
# LE CLIC DU LABORATOIRE (Linux/mac — le bac éprouve le mécanisme ici) :
# le même moteur autonome, la même loi. Au labo : --smoke (le mécanisme
# seul, jamais un verdict de machine).
# ============================================================================
set -euo pipefail
cd "$(dirname "$0")"
echo "[labo] le moteur autonome (Linux — le mode SMOKE par défaut au bac) :"
python3 moteur_geste1.py --smoke "$@"
