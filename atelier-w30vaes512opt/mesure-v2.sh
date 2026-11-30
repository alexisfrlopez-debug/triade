#!/bin/bash
# MESURE-W30VAES512OPT — la convention par-appel reconduite, RÉPÉTÉE :
# chaque pièce à SON process frais, n=20 par passe, CINQ passes entrelacées
# (l'ordre roté v2 → v1 → C → EVP annule la dérive d'état du bac VM-throttlé),
# la médiane rendue — la même convention aux DEUX côtés de chaque ratio.
cd /home/z/my-project/work/triade-repo/atelier-w30vaes512opt || exit 2
for passe in 1 2 3 4 5; do
  echo "--- passe $passe ---"
  ./sched512v2 --mesure 20
  (cd ../atelier-w29vaes512 && ./couloir_sched512 --mesure 20)
  (cd ../atelier-w29vaes512 && ./couloir_vaes512 --mesure 20)
  ./sched512v2 --mesure-evp 20
done
