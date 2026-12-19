#!/bin/sh
# TRIADE — Remontage 1-clic du pack de participation v1.5.0 (les trois parties).
cd "$(dirname "$0")"
cat TRIADE_participer_v1.5.0.zip.part1 TRIADE_participer_v1.5.0.zip.part2 TRIADE_participer_v1.5.0.zip.part3 > TRIADE_participer_v1.5.0.zip
md5sum TRIADE_participer_v1.5.0.zip   # attendu : f354f6127dccd652d8235d32c955b0d7
