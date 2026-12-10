#!/bin/bash
# relance_opt21.sh — LE RELAHEUR DE LA CAMPAGNE OPT-21 (le bac tue les processus
# d'arrière-plan entre les gestes — nommé à l'Entrée 488 ; le checkpoint fait
# la reprise : chaque tâche déjà consignée est sautée, la campagne est
# idempotent par tâche, le journal usage demeurant append-only).
cd /home/z/my-project/depot/atelier-w31opt21 || exit 2
for i in $(seq 1 60); do
  python3 campagne_opt21.py --budget 2700 >> /tmp/opt21-campagne.log 2>&1
  code=$?
  if [ $code -eq 0 ]; then
    echo "[relanceur] CAMPAGNE COMPLÈTE (code 0)" >> /tmp/opt21-campagne.log
    exit 0
  fi
  echo "[relanceur $i] code $code — reprise au checkpoint" >> /tmp/opt21-campagne.log
  sleep 20
done
echo "[relanceur] SOIXANTE relances — la campagne demeure à reprendre" >> /tmp/opt21-campagne.log
exit 3
