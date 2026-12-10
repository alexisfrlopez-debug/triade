#!/usr/bin/env bash
# ============================================================================
# lancer-paires-wsl.sh — LE MÊME GESTE SOUS WSL / LINUX / macOS
# [le chemin ancré du gym (/home/z/my-project/depot) y est NATIF — aucun
# épinglage de lecteur, aucun repli : la même mécanique que le Colab].
#
# LE GESTE : ./lancer-paires-wsl.sh   (ou : bash lancer-paires-wsl.sh)
# Sous Windows + WSL2 : ouvrez le terminal Ubuntu, cd jusqu'au dossier du
# kit, puis lancez. Le premier run peut demander sudo UNE fois pour créer
# /home/z/my-project (le chemin attendu par le gym).
# ============================================================================
set -u
cd "$(dirname "$0")"

PY=""
for c in python3 python; do
    if command -v "$c" >/dev/null 2>&1; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
    echo "[REFUS] Python 3 est INTROUVABLE (python3 / python essayés)."
    echo "        sudo apt install python3 python3-pip  puis relancez."
    exit 2
fi

echo "[python] trouvé : $PY"
exec "$PY" jouer_paires.py "$@"
