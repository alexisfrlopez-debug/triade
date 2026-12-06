@echo off
rem ============================================================================
rem TRIADE — LE GESTE MACHINE 0 CLIC (v100) — GESTE1-0CLIC.bat
rem LE REPLI ÉPROUVÉ de l'exe : le même geste, le clic du maître.
rem Le geste : WSL s'ouvre, le moteur AUTONOME court (la chaîne se bâtit
rem seule, les dix paires puis la composition), le zip des preuves naît
rem au dossier du kit — AUCUN clic, aucune question, aucun sudo.
rem ============================================================================
chcp 65001 >nul
setlocal
cd /d "%~dp0"

rem -- le chemin Windows du kit, sans le antislash final (pour wslpath)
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
wsl.exe bash -lc "cd \"$(wslpath '%KITWIN%')\" && python3 moteur_geste1.py --auto"
if errorlevel 1 goto :fin

echo [3/3] le dossier des preuves s'ouvre...
start "" explorer "%~dp0"
goto :fin

:fin
echo.
echo Le zip des preuves (preuves-geste1-*.zip) vit au dossier du kit :
echo   %~dp0
echo Depose-le AU COFFRE /archive/test — le labo lira les pieces.
pause
endlocal
