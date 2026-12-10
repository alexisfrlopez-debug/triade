@echo off
rem ============================================================================
rem TRIADE — LES MURS FORMELS 0 CLIC (v110) — MURS-FORMELS-0CLIC.bat
rem LE REPLI ÉPROUVÉ de l'exe GUI : le même geste, le clic du maître.
rem Le geste : WSL s'ouvre, le moteur AUTONOME court (la chaîne tamarin+maude
rem se bâtit seule, les DIX PAIRES, la composition L1a aux CINQ tailles
rem prescrites, le rejeu L3, l'analyseur), le zip des preuves naît au dossier
rem du kit — AUCUN clic, aucune question, aucun sudo.
rem ============================================================================
chcp 65001 >nul
setlocal
cd /d "%~dp0"

set "KITWIN=%~dp0"
if "%KITWIN:~-1%"=="\" set "KITWIN=%KITWIN:~0,-1%"

echo [1/3] le WSL du poste (le geste exige WSL — Ubuntu conseille)...
wsl.exe --status >nul 2>&1
if errorlevel 1 (
    echo [ROUGE] WSL introuvable. Installe-le au PowerShell administrateur :
    echo         wsl --install -d Ubuntu
    echo         puis redemarre, rouvre Ubuntu UNE FOIS, et relance ce fichier.
    pause & exit /b 3
)

echo [2/3] le moteur autonome s'ouvre au WSL (python3 du WSL — aucun pip)...
wsl.exe bash -lc "cd \"$(wslpath '%KITWIN%')\" && python3 moteur_formalwalls.py --auto"
if errorlevel 1 goto :fin

echo [3/3] le dossier des preuves s'ouvre...
start "" explorer "%~dp0"

:fin
echo.
echo Le zip des preuves (preuves-mursformels-*.zip) vit au dossier du kit :
echo   %~dp0
echo Depose-le AU COFFRE /test — le labo lira les pieces.
pause
endlocal
