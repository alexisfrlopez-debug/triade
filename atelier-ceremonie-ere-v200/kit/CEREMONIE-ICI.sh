#!/bin/sh
# ============================================================================
# TRIADE — LE CLIC DU LABORATOIRE (Linux/mac) — la cérémonie d'ère v200
# (le même geste que CEREMONIE-1CLIC.exe / CEREMONIE-ICI.bat, côté Unix)
# ============================================================================
cd "$(dirname "$0")" || exit 3
if command -v python3 >/dev/null 2>&1; then
    PY=python3
elif command -v python >/dev/null 2>&1; then
    PY=python
else
    echo "[ROUGE] Python 3.8+ introuvable. Installe-le, puis relance."
    exit 3
fi
exec "$PY" -X utf8 gui_ceremonie.py
