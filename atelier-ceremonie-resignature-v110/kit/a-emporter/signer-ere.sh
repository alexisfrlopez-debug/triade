#!/usr/bin/env bash
# ============================================================================
# TRIADE — L'AIDE À LA RE-SIGNATURE HORS-LIGNE (la liste prescriptive)
# la machine hors ligne (Linux/mac) — les commandes du CEREMONIE-ERE-
# ED25519.md à LA MÊME clé d'ère que la cérémonie de la 550 (D279) ; la clé
# privée reste ICI, jamais elle ne repart. JAMAIS une clé neuve.
# ============================================================================
set -euo pipefail
cd "$(dirname "$0")"
ATTENDU=e3dc462eb4db5d2f35b89f15280dde419dbe36f38e6385bd698b9288c1b30060

echo "================================================================================"
echo " TRIADE — LA RE-SIGNATURE HORS-LIGNE DE LA LISTE PRESCRIPTIVE"
echo " la liste régénérée (l'état 589) signée à LA MÊME clé d'ère que la 550"
echo "================================================================================"
echo

command -v openssl >/dev/null 2>&1 || { echo "[ROUGE] openssl introuvable (3.x requis)."; exit 3; }
echo "[0] openssl du poste :"; openssl version; echo

echo "[1] le recoup de la liste — l'empreinte attendue ${ATTENDU:0:16}…"
EMP=$(sha256sum SOURCES-PRESCRIPTIVES.txt | cut -d' ' -f1)
if [ "$EMP" != "$ATTENDU" ]; then
    echo "[ROUGE] l'empreinte DIVERGE ($EMP) — NE SIGNEZ PAS cette copie ;"
    echo "        la liste fut modifiée en route ; l'écart sera nommé au retour."
    exit 5
fi
echo "     [VERT] l'empreinte recoupée — c'est la liste régénérée de l'état 589."
echo

if [ ! -f triade-cle-ere-ed25519.pem ]; then
    echo "[ROUGE] la clé d'ère triade-cle-ere-ed25519.pem est ABSENTE de ce dossier."
    echo "        La RETROUVER : la machine hors ligne de la cérémonie du matin,"
    echo "        la sauvegarde papier/USB. JAMAIS une clé neuve — une clé neuve"
    echo "        briserait la lignée D279 (le moteur du kit la refusera)."
    echo "        Si la clé est perdue : NE RIEN SIGNER — la décision de la suite"
    echo "        revient au maître et au registre."
    exit 7
fi
echo "[2] la clé d'ère triade-cle-ere-ed25519.pem est là — ELLE RESSERT (jamais une neuve)."
echo

echo "[3] la clé publique d'ère puis la signature de la liste régénérée..."
openssl pkey -in triade-cle-ere-ed25519.pem -pubout -out SOURCES-PRESCRIPTIVES.pub.pem
openssl pkeyutl -sign -in SOURCES-PRESCRIPTIVES.txt \
    -inkey triade-cle-ere-ed25519.pem -rawin -out SOURCES-PRESCRIPTIVES.sig
echo "     [SIGNÉE] SOURCES-PRESCRIPTIVES.sig"
echo

echo "[4] l'auto-vérification avant le retour — la commande exacte de la garde :"
openssl pkeyutl -verify -in SOURCES-PRESCRIPTIVES.txt \
    -sigfile SOURCES-PRESCRIPTIVES.sig -pubin \
    -inkey SOURCES-PRESCRIPTIVES.pub.pem -rawin
echo "     [VERT] Signature Verified Successfully."
echo

echo "================================================================================"
echo " AU RETOUR — NE RAPPORTEZ QUE DEUX FICHIERS :"
echo "   SOURCES-PRESCRIPTIVES.sig       la signature de la liste régénérée"
echo "   SOURCES-PRESCRIPTIVES.pub.pem   la clé publique d'ère (LA MÊME)"
echo " La clé privée triade-cle-ere-ed25519.pem RESTE sur cette machine."
echo " Les deux fichiers se déposent au dossier du kit, à côté du batch"
echo " RESIGNER-1CLIC.bat : le bouton VÉRIFIER, puis le bouton CONSIGNER."
echo "================================================================================"
