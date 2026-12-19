#!/bin/sh
cat TRIADE_complet_v0.43.0.zip.part1 TRIADE_complet_v0.43.0.zip.part2 TRIADE_complet_v0.43.0.zip.part3 TRIADE_complet_v0.43.0.zip.part4 > TRIADE_complet_v0.43.0.zip
[ "$(md5sum TRIADE_complet_v0.43.0.zip | cut -d" " -f1)" = "407c15300be4888c07ea951d92d457f1" ] && echo "VERT : reconstruit octet pour octet" || echo "ROUGE : empreinte fausse"
