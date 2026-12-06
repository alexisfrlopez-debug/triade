#!/bin/bash
# L'ÉPREUVE AD HOC DE LA VOIE DE SIGNATURE — la copie du kit (v100).
# Adaptée de l'atelier-w35p7garde/epreuve_adhoc_ed25519.sh (le dépôt) : seul
# LE CHEMIN change (le kit vit debout, la liste est CELLE DU KIT) — le geste
# et la commande de vérification demeurent CEUX DE LA GARDE. Une clé de
# LABORATOIRE jetable, JAMAIS la clé d'ère du maître. Le mécanisme est prouvé
# vert AVANT la cérémonie, seul le changement de clé restera au maître.
set -e
cd "$(dirname "$0")"
cp SOURCES-PRESCRIPTIVES.txt liste.txt

echo "ÉPREUVE AD HOC — LA VOIE ED25519 DE LA GARDE (clé de labo jetable)"
echo "===================================================================="
openssl genpkey -algorithm ed25519 -out labkey.pem 2>/dev/null
openssl pkey -in labkey.pem -pubout -out SOURCES-PRESCRIPTIVES.pub.pem 2>/dev/null
openssl pkeyutl -sign -in liste.txt -inkey labkey.pem -rawin -out SOURCES-PRESCRIPTIVES.sig 2>/dev/null

echo "1) la signature vérifiée à LA COMMANDE EXACTE DE LA GARDE :"
openssl pkeyutl -verify -in liste.txt -sigfile SOURCES-PRESCRIPTIVES.sig -pubin \
    -inkey SOURCES-PRESCRIPTIVES.pub.pem -rawin && echo "   → VERT (Signature Verified Successfully)" \
    || echo "   → ROUGE !"

echo "2) la liste MUTÉE (une ligne ajoutée) :"
cp liste.txt liste-mutee.txt
echo "LIGNE-FORGERE  $(printf '0%.0s' {1..64})" >> liste-mutee.txt
openssl pkeyutl -verify -in liste-mutee.txt -sigfile SOURCES-PRESCRIPTIVES.sig -pubin \
    -inkey SOURCES-PRESCRIPTIVES.pub.pem -rawin && echo "   → VERT (le mutant passe : ROUGE !)" \
    || echo "   → REFUSÉ (Signature Verification Failure) — la garde refusera LISTE-NON-SIGNEE"

echo "3) la signature MUTÉE (un octet retourné) :"
cp SOURCES-PRESCRIPTIVES.sig sig-mutee.sig
python3 - <<'EOF'
b = bytearray(open('sig-mutee.sig','rb').read()); b[5] ^= 0xFF
open('sig-mutee.sig','wb').write(bytes(b))
EOF
openssl pkeyutl -verify -in liste.txt -sigfile sig-mutee.sig -pubin \
    -inkey SOURCES-PRESCRIPTIVES.pub.pem -rawin && echo "   → VERT (le mutant passe : ROUGE !)" \
    || echo "   → REFUSÉ — la garde refusera LISTE-NON-SIGNEE"

echo "4) la clé privée de labo ne quitte jamais ce dossier de travail :"
echo "   (aucun fichier de clé commis au kit — la règle de la cérémonie)"
rm -f labkey.pem
echo "   labkey.pem détruite — seul .sig/.pub subsistent, temporaires de l'épreuve"
rm -f liste.txt liste-mutee.txt sig-mutee.sig SOURCES-PRESCRIPTIVES.sig SOURCES-PRESCRIPTIVES.pub.pem
echo "   le dossier du kit est rendu NET (l'épreuve n'y laisse RIEN)"
