@echo off
rem ------------------------------------------------------------------
rem  ZetaOS phase 0 - KIT COMPLET / ALL-IN-ONE KIT v1.4
rem  Lancement 0 clic : double-cliquez, tout est automatique.
rem  Zero-click launch: double-click, everything is automatic.
rem ------------------------------------------------------------------
cd /d "%~dp0"
if not exist "%~dp0zetaos-phase0-autonome.exe" (
    echo [ERREUR / ERROR] zetaos-phase0-autonome.exe est absent de ce dossier.
    echo                      zetaos-phase0-autonome.exe is missing from this folder.
    echo Decompressez le kit EN ENTIER dans un seul dossier.
    echo Extract the WHOLE kit into a single folder.
    pause
    exit /b 1
)
"%~dp0zetaos-phase0-autonome.exe" %*
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" (
    echo.
    echo La piece s'est terminee avec le code %RC% - le dossier des rapports est indique plus haut.
    echo The piece ended with code %RC% - the reports folder is named above.
    pause
)
