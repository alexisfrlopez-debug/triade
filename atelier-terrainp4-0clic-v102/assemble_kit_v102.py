#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""assemble_kit_v102.py — l'assemblage du kit d'instrument v102 au bac :
le .bat repli aux FINS DE LIGNE CRLF (le parseur cmd.exe), le MANIFESTE aux
empreintes sha256 calculées SUR LES PIÈCES MÊMES, le zip du kit recoupé par
« unzip -t » et sa propre empreinte imprimée. La source d'assemblage fait
foi : chaque valeur du manifeste se LIT de la pièce, jamais recopiée."""
import hashlib
import os
import zipfile

ICI = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(ICI, "kit-terrainp4-v102")
ZIP_KIT = os.path.join(ICI, "TRIADE_kit_terrain_p4_instrument_v102.zip")

BAT = (
    "@echo off\r\n"
    "chcp 65001 >nul\r\n"
    "title TRIADE TERRAIN P4 - REPLI MANUEL (v102)\r\n"
    "echo ==================================================================\r\n"
    "echo  TRIADE - LA PIECE DE TERRAIN P4 - LE REPLI MANUEL (v102)\r\n"
    "echo  la sequence K6F de l ecriture a indice negatif - tes mains\r\n"
    "echo ==================================================================\r\n"
    "echo.\r\n"
    "echo  LE GESTE : loupe.exe va s ouvrir sur temoin-rejeu.bin :\r\n"
    "echo    1. presse End            (le curseur a la colonne 15)\r\n"
    "echo    2. clique 24 FOIS dans l ascenseur sous le pouce\r\n"
    "echo       (chaque clic = une page : la vue glisse AU-DELA du curseur)\r\n"
    "echo    3. tape 4d               (l octet 0x4D - l ecriture a indice NEGATIF)\r\n"
    "echo    4. OBSERVE : le plantage ou la corruption - puis ferme\r\n"
    "echo       (le premier Alt+F4 peut etre REFUSE : ecritures non\r\n"
    "echo        sauvegardees - le protocole MODIFIE : Alt+F4 encore)\r\n"
    "echo.\r\n"
    "echo  SI LA FENETRE N APPARAIT PAS : c est le constat meme de\r\n"
    "echo  l instrument - double-clique TERRAIN-P4-INSTRUMENT.exe :\r\n"
    "echo  il guettera le demarrage a 10 ms pres et consignera les faits.\r\n"
    "echo.\r\n"
    "echo  AU RETOUR : depose preuves-terrain-p4-v102.zip (l instrument)\r\n"
    "echo  AU /test DU COFFRE Drive - le verdict de terrain t appartient.\r\n"
    "echo.\r\n"
    "pause\r\n"
    "start \"\" \"%~dp0loupe.exe\" \"%~dp0temoin-rejeu.bin\"\r\n"
)


def sha256_fichier(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(65536), b""):
            h.update(bloc)
    return h.hexdigest()


def main():
    # 1. le .bat aux CRLF
    chemin_bat = os.path.join(KIT, "TERRAIN-P4-0CLIC.bat")
    with open(chemin_bat, "wb") as f:
        f.write(BAT.encode("ascii"))
    print("[bat] TERRAIN-P4-0CLIC.bat ecrit aux CRLF (%d o)"
          % os.path.getsize(chemin_bat))

    # 2. le manifeste aux empreintes LUES DES PIÈCES
    pieces = [
        ("TERRAIN-P4-INSTRUMENT.exe",
         "le pilote-instrument v102 (PE32+ GUI, zig cc 0.17.1)"),
        ("VITRINE-REF.exe",
         "la vitrine de reference de l'instrument (le controle)"),
        ("loupe.exe",
         "le moteur, byte-byte du depot (JAMAIS touche : c'est LUI la piece)"),
        ("temoin-rejeu.bin",
         "le temoin, la formule scellee (2 000 octets)"),
        ("TERRAIN-P4-0CLIC.bat", "le repli manuel"),
        ("LISEZMOI-TERRAIN-P4-0CLIC.txt", "le present mode d'emploi"),
    ]
    lignes = [
        "LE MANIFESTE DU KIT D'INSTRUMENT TERRAIN P4 (v102)",
        "=".ljust(72, "="),
        "",
        "les pieces + les sha256 (chaque empreinte LUE de la piece meme) :",
        "",
    ]
    for nom, description in pieces:
        chemin = os.path.join(KIT, nom)
        if not os.path.isfile(chemin):
            raise SystemExit("[ROUGE] la piece manque : %s" % nom)
        lignes.append("  %-28s %8d o  sha256 %s" %
                       (nom, os.path.getsize(chemin), sha256_fichier(chemin)))
        lignes.append("  %-28s %s" % ("", description))
    lignes += [
        "",
        "la consigne au maitre : CONSIGNES/AU-MAITRE/C-20261210-terrain-p4-v102.md",
        "le retour attendu : preuves-terrain-p4-v102.zip AU /test DU COFFRE Drive",
    ]
    chemin_manifeste = os.path.join(KIT, "MANIFESTE-KIT.txt")
    with open(chemin_manifeste, "w", encoding="utf-8") as f:
        f.write("\n".join(lignes) + "\n")
    print("[manifeste] %d pieces recoupees" % len(pieces))

    # 3. le zip du kit (l'entree dossier comprise)
    if os.path.exists(ZIP_KIT):
        os.remove(ZIP_KIT)
    with zipfile.ZipFile(ZIP_KIT, "w", zipfile.ZIP_DEFLATED) as z:
        for nom in sorted(os.listdir(KIT)):
            z.write(os.path.join(KIT, nom), "kit-terrainp4-v102/" + nom)
    with zipfile.ZipFile(ZIP_KIT) as z:
        bad = z.testzip()
        noms = z.namelist()
    if bad is not None:
        raise SystemExit("[ROUGE] le zip est corrompu : %s" % bad)
    print("[zip] %s : %d entrees, testzip SANS erreur, %d o, sha256 %s"
          % (os.path.basename(ZIP_KIT), len(noms), os.path.getsize(ZIP_KIT),
             sha256_fichier(ZIP_KIT)))

    # 4. le recoup des pieces scellees (byte-byte fait foi)
    for nom, attendu in (
            ("loupe.exe",
             "c111510535767a40b0122d4e42261c9d8e1ec10d94d95ef666fd76ceb93e61d1"),
            ("temoin-rejeu.bin",
             "125282f6f95ac691d3c7bcbad682fba56f43302283037780c5de3bcab68ed0ff")):
        lu = sha256_fichier(os.path.join(KIT, nom))
        if lu != attendu:
            raise SystemExit("[ROUGE] %s DIVERGEA : %s" % (nom, lu))
        print("[recoup] %s BYTE-BYTE : %s" % (nom, lu[:16] + "…"))


if __name__ == "__main__":
    main()
