#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""reconstruire_complet_v0410.py — LE KIT DE RECONSTRUCTION 1-CLIC (v0.41.0)

La division du 10/12/2026 (la commande du maître) : le complet v0.41.0
(117 934 241 o = 112,47 Mio) excédait le plafond GitHub des 100 Mo par
fichier — le premier de l'histoire du dépôt. La division en deux moitiés
(~56 Mio chacune) referme l'écart du miroir : les deux parties vivent au
dépôt git (depot-zenodo-v0410/), au coffre Drive (/livrables) et à
Zenodo (DOI 10.5281/zenodo.25045491 porte l'original entier).

Ce script : vérifie chaque partie (taille + md5), les concatène, vérifie
le résultat (taille + md5 + sha256). Codes de sortie :
  0 = VERT (l'original reconstruit, octet pour octet)
  1 = ROUGE (empreinte fausse — ne jamais faire confiance au résultat)
  2 = pièce manquante

Usage : python3 reconstruire_complet_v0410.py [dossier_des_parties]
"""
import hashlib
import os
import sys

MD5_ATTENDU = "f66430e110fa3875f082a3f15ed7e661"
SHA256_ATTENDU = "2d4e0daa2303688a7808c9d49a043fc7eeeac30079e09e0b7cc3c34674d168b3"
OCTETS_ATTENDUS = 117934241
PARTIES = [
    ("TRIADE_complet_v0.41.0.zip.part1", 58967121,
     "d897bd8f9ea5fc55f99f372a6eefbb26"),
    ("TRIADE_complet_v0.41.0.zip.part2", 58967120,
     "dcc80c76907553815399ffb86e2debdd"),
]
SORTIE = "TRIADE_complet_v0.41.0.zip"


def empreinte(chemin, algo):
    h = hashlib.new(algo)
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bloc)
    return h.hexdigest()


def main(dossier="."):
    print("RECONSTRUIRE LE COMPLET v0.41.0 — la division en deux parties")
    for nom, octets, md5 in PARTIES:
        chemin = os.path.join(dossier, nom)
        if not os.path.isfile(chemin):
            print("ROUGE : %s absent" % nom)
            return 2
        taille = os.path.getsize(chemin)
        if taille != octets:
            print("ROUGE : %s fait %d o, attendus %d o" % (nom, taille, octets))
            return 1
        lu = empreinte(chemin, "md5")
        if lu != md5:
            print("ROUGE : %s md5 %s != %s" % (nom, lu, md5))
            return 1
        print("VERIFIEE : %s (%d o, md5 %s)" % (nom, taille, lu))

    sortie = os.path.join(dossier, SORTIE)
    with open(sortie, "wb") as out:
        for nom, _, _ in PARTIES:
            with open(os.path.join(dossier, nom), "rb") as f:
                for bloc in iter(lambda: f.read(1024 * 1024), b""):
                    out.write(bloc)
    taille = os.path.getsize(sortie)
    if taille != OCTETS_ATTENDUS:
        print("ROUGE : le reconstruit fait %d o, attendus %d o" % (taille, OCTETS_ATTENDUS))
        return 1
    md5 = empreinte(sortie, "md5")
    sha = empreinte(sortie, "sha256")
    if md5 != MD5_ATTENDU or sha != SHA256_ATTENDU:
        print("ROUGE : md5 %s / sha256 %s — empreintes fausses" % (md5, sha))
        os.remove(sortie)
        return 1
    print("VERT : %s reconstruit octet pour octet (%d o)" % (SORTIE, taille))
    print("       md5    = %s" % md5)
    print("       sha256 = %s" % sha)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
