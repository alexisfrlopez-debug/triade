#!/bin/bash
# TRIADE — le build de l'autotest du module natif de zéroïsation (prompt 7, tâche 3).
# Trois niveaux (-O0, -O2, -O3) : la zéroïsation passe AU TRAVERS d'un pointeur
# volatile ET est relue octet par octet — le compilateur ne peut ni l'élider ni
# la réordonner, à quelque niveau d'optimisation que ce soit.
set -e
cd "$(dirname "$0")"
for opt in -O0 -O2 -O3; do
    gcc "$opt" -Wall -Wextra -o "autotest_${opt#-}" autotest_secure_zero.c
    echo "=== $opt ==="
    "./autotest_${opt#-}" | tail -2
done
echo "=== l'autotest canonique (-O2) : la sortie intégrale consignée ==="
./autotest_O2 > autotest-sortie.txt
tail -3 autotest-sortie.txt
