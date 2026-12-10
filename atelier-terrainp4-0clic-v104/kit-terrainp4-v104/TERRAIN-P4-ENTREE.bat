@echo off
chcp 65001 >nul
title TRIADE TERRAIN P4 - L ENTREE v104
cd /d "%~dp0"
setlocal EnableDelayedExpansion

echo ==================================================================
echo  TRIADE - L ENTREE v104 (CH-10, P4 les chemins non exerces)
echo  v103 NOMMA LA VOIE : le code 0, la mort AVANT la boucle
echo  v104 NOMME L ENTREE : le point d entree courut-il jamais ?
echo  (la copie INSTRUMENTEE de loupe.exe - jamais la piece)
echo ==================================================================
echo.
echo  [CONSTAT] le poste :
ver
echo.
echo  LA TABLE DE DECHIFFREMENT des codes :
echo    1472       = L ENTREE VECUT - l image demarra au poste,
echo                 l instrument rendit la main a sa PREMIERE instruction
echo    0          = L ENTREE NE VECUT JAMAIS - LA MORT AVANT L ENTREE :
echo                 le processus vecut mais sa premiere instruction ne
echo                 courut jamais - la main du chargeur, pas la piece
echo    autre      = un fait nouveau, nomme tel quel
echo.
echo  [1/4] LE CONTROLE - VITRINE-REF.exe : l etalon de l instrument.
echo        Elle vit et NE SE REFERME PAS SEULE : REFERME-LA A LA MAIN
echo        (Alt+F4 ou le X - c est VOULU, l etalon n a pas de minuterie).
VITRINE-REF.exe
set CODE_REF=!ERRORLEVEL!
echo        le controle ferma au code !CODE_REF! - 0 attendu
echo.
echo  [2/4] ESSAI 1 - loupe-entree.exe SEUL (la ligne nue)
loupe-entree.exe
set CODE1=!ERRORLEVEL!
echo        le code de sortie : !CODE1!
echo.
echo  [3/4] ESSAI 2 - loupe-entree.exe temoin-rejeu.bin (la ligne du harnais)
loupe-entree.exe temoin-rejeu.bin
set CODE2=!ERRORLEVEL!
echo        le code de sortie : !CODE2!
echo.
echo ==================================================================
echo  LE VERDICT DE L ENTREE :
if "!CODE1!"=="1472" (
  echo   ESSAI 1 : L ENTREE VECUT - l image demarra au poste.
) else (
  if "!CODE1!"=="0" (
    echo   ESSAI 1 : L ENTREE NE VECUT JAMAIS - LA MORT AVANT L ENTREE - un fait nouveau, nomme tel quel.
  ) else (
    echo   ESSAI 1 : LE CODE !CODE1! - un fait nouveau, nomme tel quel.
  )
)
if "!CODE2!"=="1472" (
  echo   ESSAI 2 : L ENTREE VECUT - l image demarra au poste.
) else (
  if "!CODE2!"=="0" (
    echo   ESSAI 2 : L ENTREE NE VECUT JAMAIS - LA MORT AVANT L ENTREE - un fait nouveau, nomme tel quel.
  ) else (
    echo   ESSAI 2 : LE CODE !CODE2! - un fait nouveau, nomme tel quel.
  )
)
echo.
> journal-entree-terrain-p4-v104.txt echo LE JOURNAL DE L ENTREE v104 - TRIADE TERRAIN P4 - CH-10
>> journal-entree-terrain-p4-v104.txt echo ==================================================
>> journal-entree-terrain-p4-v104.txt echo le poste :
>> journal-entree-terrain-p4-v104.txt ver
>> journal-entree-terrain-p4-v104.txt echo.
>> journal-entree-terrain-p4-v104.txt echo le controle VITRINE-REF : code !CODE_REF! - 0 attendu
>> journal-entree-terrain-p4-v104.txt echo essai 1 - seul     : code !CODE1!
>> journal-entree-terrain-p4-v104.txt echo essai 2 - harnais  : code !CODE2!
>> journal-entree-terrain-p4-v104.txt echo.
echo  LE JOURNAL ECRIT : journal-entree-terrain-p4-v104.txt au dossier
echo  (ligne a ligne - la faute v103 du journal tronque est curee).
echo.
echo  LE RETOUR : depose le journal au /test du coffre Drive
echo  (ou copie son contenu au chat) - le verdict de terrain
echo  T APPARTIENT (la C43).
echo.
echo  AUCUNE FENETRE NE PEUT VIVRE de l instrument v104 - sa sortie est
echo  a sa premiere instruction. SI UNE FENETRE VIVAIT QUAND MEME :
echo  un fait nouveau - consigne-le au chat tel quel.
echo.
pause
endlocal
