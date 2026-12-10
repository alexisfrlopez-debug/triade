#!/bin/sh
# REASSEMBLER-1CLIC.sh — reconstruire le complet v0.41.0 depuis ses deux parties
# (la division du 10/12/2026 : le complet 112,47 Mio excedait le plafond GitHub
#  des 100 Mo ; les deux moities de ~56 Mio chacune le portent au depot git.
#  Empreintes de la source : md5 f66430e110fa3875f082a3f15ed7e661,
#  sha256 2d4e0daa2303688a7808c9d49a043fc7eeeac30079e09e0b7cc3c34674d168b3)
# Usage : sh REASSEMBLER-1CLIC.sh  (depuis le dossier qui tient les deux parties)
set -e
MD5_ATTENDU=f66430e110fa3875f082a3f15ed7e661
P1=TRIADE_complet_v0.41.0.zip.part1
P2=TRIADE_complet_v0.41.0.zip.part2
OUT=TRIADE_complet_v0.41.0.zip
for f in "$P1" "$P2"; do
  [ -f "$f" ] || { echo "ROUGE : $f absent"; exit 2; }
done
cat "$P1" "$P2" > "$OUT"
MD5=$(md5sum "$OUT" 2>/dev/null | cut -d' ' -f1 || md5 -q "$OUT")
if [ "$MD5" = "$MD5_ATTENDU" ]; then
  echo "VERT : $OUT reconstruit, md5 $MD5 == $MD5_ATTENDU"
else
  echo "ROUGE : md5 $MD5 != $MD5_ATTENDU — ne pas faire confiance au fichier"
  rm -f "$OUT"
  exit 1
fi
