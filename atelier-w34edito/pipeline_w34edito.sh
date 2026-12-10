#!/usr/bin/env bash
# PIPELINE W34EDITO — la construction complète, reproductible, de bout en bout.
# Le patron : chaque étape est idempotente ; la porte (porte_editorial.py)
# vient après la compilation. Usage : bash pipeline_w34edito.sh
set -euo pipefail
cd "$(dirname "$0")"
RACINE="$(cd .. && pwd)"

echo "=== 1. la table trois-bras engendrée de la pièce ==="
python3 generer_table_trois_bras.py

echo "=== 2. la construction du noyau et des annexes ==="
python3 construire_noyau.py

echo "=== 3. les corrections (statuts aux formulations de la pièce, renvois xr) ==="
python3 corriger_noyau.py

echo "=== 4. la compilation des annexes (l'aux conservé pour les renvois) ==="
cd sources
rm -f annexes.aux
tectonic -X compile --keep-intermediates annexes.tex 2>&1 | grep -E "error|Writing" || true

echo "=== 5. la compilation du noyau (les renvois résolus de l'aux) ==="
tectonic -X compile --keep-intermediates noyau.tex 2>&1 | grep -E "error|Writing" || true

echo "=== 5 bis. la passe 3 des annexes (les renvois D.8/D.9/changelog vers le noyau) ==="
tectonic -X compile --keep-intermediates annexes.tex 2>&1 | grep -E "error|Writing" || true

echo "=== 6. l'état des pièces ==="
pdfinfo noyau.pdf | grep -E "^Pages"
pdfinfo annexes.pdf | grep -E "^Pages"

echo "=== 7. la porte de l'éditorial ==="
cd "$RACINE"
python3 atelier-w34edito/porte_editorial.py
