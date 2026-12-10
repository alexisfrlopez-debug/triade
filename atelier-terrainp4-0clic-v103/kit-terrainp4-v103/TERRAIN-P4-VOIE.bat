@echo off
chcp 65001 >nul
title TRIADE TERRAIN P4 - LA VOIE v103
cd /d "%~dp0"
setlocal EnableDelayedExpansion

echo ==================================================================
echo  TRIADE - LA VOIE v103 (CH-10, P4 les chemins non exerces)
echo  v102 NOMMA LE SITE (le demarrage du moteur au poste)
echo  v103 NOMME LA VOIE : le code de sortie de loupe-voie.exe
echo  (la copie INSTRUMENTEE de loupe.exe - jamais la piece)
echo ==================================================================
echo.
echo  [CONSTAT] le poste :
ver
echo.
echo  LA TABLE DE DECHIFFREMENT des codes :
echo    273        = WM_QUIT DEJA DANS LA FILE
echo    65536 + X  = GetMessageW rendit -1, GetLastError = X
echo    0          = la mort AVANT la boucle (un fait nouveau)
echo    1          = la vitrine impossible (MessageBox - improbable)
echo    autre      = un fait nouveau, nomme tel quel
echo.
echo  [1/4] LE CONTROLE - VITRINE-REF.exe : elle vit ~2 s puis se
echo        referme seule (C EST VOULU - etalon de l instrument).
VITRINE-REF.exe
set CODE_REF=!ERRORLEVEL!
echo        le controle ferma au code !CODE_REF! (0 attendu)
echo.
echo  [2/4] ESSAI 1 - loupe-voie.exe temoin-rejeu.bin (LA LIGNE DU HARNAIS)
loupe-voie.exe temoin-rejeu.bin
set CODE1=!ERRORLEVEL!
echo        le code de sortie : !CODE1!
echo.
echo  [3/4] ESSAI 2 - loupe-voie.exe SEUL (la vitrine vide)
loupe-voie.exe
set CODE2=!ERRORLEVEL!
echo        le code de sortie : !CODE2!
echo.
echo  [4/4] ESSAI 3 - loupe-voie.exe "chemin absolu du temoin" (la ligne du .bat)
loupe-voie.exe "%~dp0temoin-rejeu.bin"
set CODE3=!ERRORLEVEL!
echo        le code de sortie : !CODE3!
echo.
echo ==================================================================
echo  LE VERDICT DE LA VOIE :
goto :debut
:dechiffrer
set C=%~1
set E=%~2
if "!C!"=="273" (
  echo   !E! : LA VOIE = WM_QUIT DEJA DANS LA FILE - la boucle rendit la main a sa premiere iteration.
) else (
  if !C! GEQ 65536 (
    if !C! LSS 131072 (
      set /a GLE=!C! - 65536
      echo   !E! : LA VOIE = GetMessageW RENDIT -1 - GetLastError = !GLE! - L ERREUR NOMMEE.
    ) else (
      echo   !E! : LE CODE !C! - ni WM_QUIT ni -1 : un fait nouveau, nomme tel quel.
    )
  ) else (
    echo   !E! : LE CODE !C! - ni WM_QUIT ni -1 : un fait nouveau, nomme tel quel.
  )
)
goto :eof
:debut
call :dechiffrer !CODE1! "ESSAI 1 (la ligne du harnais)"
call :dechiffrer !CODE2! "ESSAI 2 (la vitrine vide)"
call :dechiffrer !CODE3! "ESSAI 3 (le chemin absolu)"
echo.
> journal-voie-terrain-p4-v103.txt (
echo LE JOURNAL DE LA VOIE v103 - TRIADE TERRAIN P4 - CH-10
echo ==================================================
echo le poste :
ver
echo.
echo le controle VITRINE-REF : code !CODE_REF! (0 attendu)
echo essai 1 (harnais)  : code !CODE1!
echo essai 2 (seul)     : code !CODE2!
echo essai 3 (absolu)   : code !CODE3!
echo.)
echo.
echo  LE RETOUR : depose journal-voie-terrain-p4-v103.txt au /test
echo  du coffre Drive (ou copie son contenu au chat) - le verdict
echo  de terrain T APPARTIENT (la C43).
echo.
echo  SI UNE FENETRE VIVAIT au contraire : fais LA SEQUENCE K6F a
echo  la main (End - puis 24 clics dans l ascenseur sous le pouce -
echo  puis tape 4d - observe - puis Alt+F4, peut-etre DEUX FOIS) :
echo  la piece de terrain serait servie au meme geste.
echo.
pause
endlocal
