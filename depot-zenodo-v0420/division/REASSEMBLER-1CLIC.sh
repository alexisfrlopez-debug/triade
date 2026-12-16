#!/bin/sh
set -e
MD5_ATTENDU=f4ffd7c4e864360fb77fdcfe910b9e06
cat TRIADE_complet_v0.42.0.zip.part1 TRIADE_complet_v0.42.0.zip.part2 > TRIADE_complet_v0.42.0.zip
[ "$(md5sum TRIADE_complet_v0.42.0.zip | cut -d' ' -f1)" = "$MD5_ATTENDU" ] && echo 'VERT : reconstruit octet pour octet' || exit 1
