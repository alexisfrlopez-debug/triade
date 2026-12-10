#!/bin/bash
# lanceur-batterie.sh — LE LANCEUR DE LA BATTERIE TEMPS CONSTANT (W30, l'Axe 5).
# L'ORDRE IMPOSÉ : N=60 → N=200 → N=400, n=10 runs par N (le protocole
# pré-enregistré du kit d'antan reconduit). Le cœur épinglé par taskset si
# disponible ; l'EMPREINTE DU CPU consignée (model name + drapeaux, hashés).
# Usage : lanceur-batterie.sh <étiquette-machine>   → mesures-<machine>.csv
set -u
ETIQ="${1:-bac}"
ICI="$(cd "$(dirname "$0")" && pwd)"
cd "$ICI" || exit 2

# l'empreinte du CPU (la consigne de l'évaluation : fingerprint consigné)
{
  grep "model name" /proc/cpuinfo 2>/dev/null | head -1
  grep "model name" /proc/cpuinfo 2>/dev/null | head -1 >/dev/null || \
    grep -m1 "^CPU part\|cpu model" /proc/cpuinfo 2>/dev/null
  sort -u /proc/cpuinfo | grep flags | head -1
  echo "cœurs: $(nproc)"
} > empreinte-cpu-"$ETIQ".txt 2>/dev/null
sha256sum empreinte-cpu-"$ETIQ".txt >> empreinte-cpu-"$ETIQ".txt

BIN="./batterie_tc"
PIN=""
command -v taskset >/dev/null 2>&1 && PIN="taskset -c 0"

PRIMITIFS="sha256 md5 hmac-sha256 hkdf-sha256 x25519 aes-256-gcm temoin-fautif"
: > mesures-"$ETIQ".csv
for p in $PRIMITIFS; do
  for N in 60 200 400; do          # L'ORDRE IMPOSÉ — jamais re-tiré
    $PIN $BIN "$p" "$N" 10 >> mesures-"$ETIQ".csv
  done
done
wc -l mesures-"$ETIQ".csv
echo "[lanceur] la batterie close — l'analyse suit (stats_tc.py)"
