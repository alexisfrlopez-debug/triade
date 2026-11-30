#!/bin/bash
# LE TIREUR SYNCHRONE — un appel = jusqu'à N essais (le bac tue les fils entre
# les appels ; la boucle vit DANS l'appel)
export GOOGLE_APPLICATION_CREDENTIALS=/home/z/my-project/triade/gcp-service-account.json
LOG=/home/z/my-project/v107/tireur-t4.log
N=${1:-2}
echo "[tireur] $(date -u +%Y-%m-%dT%H:%M:%SZ) — la boucle synchrone ($N essais)" >> "$LOG"
for i in $(seq 1 "$N"); do
  DEB=$(date +%s)
  S=$(timeout 280 colab --auth=adc new -s triade-rlvr --gpu T4 2>&1 | tail -1)
  DUR=$(( $(date +%s) - DEB ))
  echo "[tireur] $(date -u +%H:%M:%SZ) essai $i (${DUR}s) : $S" >> "$LOG"
  echo "essai $i (${DUR}s) : $S"
  case "$S" in
    *"Session READY"*|*"successfully"*|*"Connected"*|*"Kernel started"*)
      echo "[tireur] $(date -u +%Y-%m-%dT%H:%M:%SZ) — LA SESSION EST NÉE (essai $i)" >> "$LOG"
      echo "LA SESSION EST NÉE (essai $i)"
      exit 0;;
  esac
  [ "$i" -lt "$N" ] && sleep 30
done
exit 1
