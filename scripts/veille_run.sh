#!/bin/bash
# VEILLE DU RUN RL (chantier CH-01, session S03-Alpha)
# Sonde : dernier pas (sur 240), verdict, solde d'unités.
# VEILLE:SAIN — le run vit, ne rien toucher.
# COUVEUSE_MORTE — la session vit mais le run est arrêté : sonde_vm.py.
# SESSION_MORTE — plus de session : relance complète (protocole).
# RUN_FINI — pas 240 : annonce + PRENEUR-DE-CH-01 + purge des crons.
set -u
export PATH=/home/z/my-project/tools/colab-cli-venv/bin:$PATH
SESSION=maitre-t4
FRAIS_S=7200   # le miroir est frais s'il bouge depuis moins de 2 h

echo "=== LE MIROIR (au jeton relais) ==="
MIROIR=$(python3 /home/z/my-project/scripts/lecteur_miroir.py 2>&1)
echo "$MIROIR"
PAS=$(echo "$MIROIR" | sed -n 's/^PAS=\([0-9]*\).*/\1/p' | head -1)
MTIME=$(echo "$MIROIR" | sed -n 's/^MTIME_JOURNAL=//p' | head -1)

echo "=== LES UNITÉS ==="
USAGE=$(colab --auth adc usage 2>&1)
echo "$USAGE"
UNITES=$(echo "$USAGE" | sed -n 's/Current balance: \([0-9.]*\).*/\1/p')
TAUX=$(echo "$USAGE" | sed -n 's/Usage rate: \([0-9.]*\).*/\1/p')

echo "=== LA SESSION ==="
SESSIONS=$(colab --auth adc sessions 2>&1)
echo "$SESSIONS"
if echo "$SESSIONS" | grep -qi "No active sessions"; then
  SESSION_VIVANTE=0
else
  SESSION_VIVANTE=1
fi

# fraîcheur du miroir
FRAIS=1
if [ -n "${MTIME:-}" ] && [ "$MTIME" != "?" ]; then
  AGE=$(( $(date -u +%s) - $(date -u -d "$MTIME" +%s 2>/dev/null || echo 0) ))
  [ "$AGE" -gt "$FRAIS_S" ] && FRAIS=0
  echo "AGE_MIROIR_S=$AGE"
else
  FRAIS=0
fi

echo "=== LE VERDICT ==="
if [ "${PAS:-0}" -ge 240 ] 2>/dev/null; then
  echo "VERDICT=RUN_FINI"
elif [ "$SESSION_VIVANTE" = "0" ]; then
  echo "VERDICT=SESSION_MORTE"
elif [ "$FRAIS" = "1" ]; then
  echo "VERDICT=VEILLE:SAIN"
else
  echo "VERDICT=COUVEUSE_MORTE"
fi
echo "PAS=${PAS:-?}/240 UNITES=${UNITES:-?} TAUX=${TAUX:-?}"
