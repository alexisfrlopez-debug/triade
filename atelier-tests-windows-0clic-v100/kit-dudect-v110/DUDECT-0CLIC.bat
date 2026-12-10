@echo off
rem ============================================================================
rem TRIADE — LA BATTERIE DUDECT 0 CLIC (v110) — DUDECT-0CLIC.bat
rem LE REPLI ÉPROUVÉ de l'exe GUI : le même geste, le clic du maître.
rem Le geste : WSL s'ouvre, le moteur AUTONOME court (le constat, la
rem compilation du mesureur SCELLÉ, les n=10 runs x N{60,200,400} x les
rem QUATRE cibles, le scellé), le zip des preuves naît au dossier du kit —
rem AUCUN clic, aucune question, aucun sudo pendant le run.
rem La seconde machine : la MÊME chose au kit déployé sur l'AUTRE machine
rem (la machine se nomme à son empreinte — jamais fusionnée).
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
wsl.exe bash -lc "cd \"$(wslpath '%KITWIN%')\" && python3 moteur_dudect.py --auto"
if errorlevel 1 goto :fin

echo [3/3] le dossier des preuves s'ouvre...
start "" explorer "%~dp0"

:fin
echo.
echo Le zip des preuves (preuves-dudect-*.zip) vit au dossier du kit :
echo   %~dp0
echo Depose-le AU COFFRE /test — l'agregation attend les DEUX machines :
echo la meme chose au kit deploye sur l'AUTRE machine, puis la signature
echo du temoin a la main au retour.
pause
endlocal
