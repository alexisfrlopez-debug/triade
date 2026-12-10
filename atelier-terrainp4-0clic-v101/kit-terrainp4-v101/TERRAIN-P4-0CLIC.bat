@echo off
chcp 65001 >nul
title TRIADE TERRAIN P4 - REPLI MANUEL
echo ==================================================================
echo  TRIADE - LA PIECE DE TERRAIN P4 - LE REPLI MANUEL (v101)
echo  la sequence K6F que l'exe GUI 0 clic pilote seul - ici, tes mains
echo ==================================================================
echo.
echo  LE GESTE : loupe.exe va s'ouvrir sur temoin-rejeu.bin :
echo    1. presse End            (le curseur a la colonne 15)
echo    2. clique 24 FOIS dans l'ascenseur sous le pouce
echo       (chaque clic = une page : la vue glisse AU-DELA du curseur)
echo    3. tape 4d               (l'octet 0x4D - l'ecriture a indice NEGATIF)
echo    4. OBSERVE : le plantage ou la corruption - puis ferme
echo       (le premier Alt+F4 peut etre REFUSE : ecritures non
echo        sauvegardees - le protocole MODIFIE : Alt+F4 encore)
echo.
echo  AU RETOUR : depose le dossier preuves-terrain-p4 (s'il vit)
echo  AU /test DU COFFRE Drive - le verdict de terrain t'appartient.
echo.
pause
start "" "%~dp0loupe.exe" "%~dp0temoin-rejeu.bin"
