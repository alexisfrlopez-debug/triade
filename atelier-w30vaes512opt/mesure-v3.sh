#!/bin/bash
# MESURE v3 — la même convention : process frais chacune, n=20, cinq passes entrelacées
cd /home/z/my-project/work/triade-repo/atelier-w30vaes512opt || exit 2
for passe in 1 2 3 4 5; do
  echo "--- passe $passe ---"
  ./sched512v3 --mesure 20
  ./sched512v2 --mesure 20
  (cd ../atelier-w29vaes512 && ./couloir_vaes512 --mesure 20)
  (cd ../atelier-w29vaes512 && ./couloir_sched512 --mesure 20)
  ./sched512v3 --mesure-evp 20
done
