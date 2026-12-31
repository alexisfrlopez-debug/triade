@echo off
setlocal EnableExtensions
chcp 65001 >nul 2>&1
title ZetaOS Phase 0 - Bac a sable WSL2 / WSL2 sandbox

rem ================================================================
rem  ZETAOS PHASE 0 - LANCEUR DU KIT DE BAC A SABLE WSL2 (v1.2)
rem  La politique d'execution de PowerShell ne s'applique pas a un
rem  fichier .bat : les .ps1 du kit sont appeles ici avec l'option
rem  -ExecutionPolicy Bypass, sans droits d'administrateur.
rem ----------------------------------------------------------------
rem  ZETAOS PHASE 0 - WSL2 SANDBOX KIT LAUNCHER (v1.2)
rem  The PowerShell execution policy does not apply to a .bat file:
rem  the kit's .ps1 scripts are invoked here with the
rem  -ExecutionPolicy Bypass switch, no administrator rights.
rem  Placement : a cote des scripts du kit, ou dans l'arbre du depot
rem  (dossier sandbox/windows-launcher/ - le lanceur remonte alors
rem  d'un cran chercher les scripts).
rem  Placement: beside the kit's scripts, or in the repository tree
rem  (sandbox/windows-launcher/ folder - the launcher then looks one
rem  level up for the scripts).
rem ================================================================

set "DISTRO=ZetaOS-P0"
set "KITDIR=%~dp0"
if "%KITDIR:~-1%"=="\" set "KITDIR=%KITDIR:~0,-1%"
if not exist "%KITDIR%\setup-wsl2-fedora.ps1" (
    if exist "%KITDIR%\..\setup-wsl2-fedora.ps1" (
        for %%I in ("%KITDIR%\..") do set "KITDIR=%%~fI"
    )
)

:MENU
cls
echo ================================================================
echo   ZETAOS PHASE 0 - LANCEUR / LAUNCHER  (kit v1.2)
echo ================================================================
echo.
echo   [1] Verifications / Checks            (wsl --status, wsl -l -v)
echo   [2] Import du distro Fedora ZetaOS-P0 (setup-wsl2-fedora.ps1)
echo       Import the Fedora distro ZetaOS-P0
echo   [3] Bootstrap du bac a sable / Sandbox bootstrap
echo       (systemd, WSLg, Vulkan, umu)
echo   [4] Installation de Zeta, derniere version / Zeta install, latest
echo       (install-zeta-latest.sh)
echo   [5] Mise a jour Zeta + Triade / Update Zeta + Triade
echo       (update-latest.sh)
echo   [6] Crible des jeux de reference / Reference games screening
echo       (games-screening.sh)
echo   [7] Inventaire HCL / HCL inventory    (hcl-inventory)
echo   [8] Chaine complete / Full chain      (2 puis 3 puis 4 / 2, 3, 4)
echo.
echo   [Q] Quitter / Quit
echo.
set "CHOIX="
set /p "CHOIX=Choix / Choice: "
if /i "%CHOIX%"=="Q" goto :FIN
if "%CHOIX%"=="1" goto :ETAPE1
if "%CHOIX%"=="2" goto :ETAPE2
if "%CHOIX%"=="3" goto :ETAPE3
if "%CHOIX%"=="4" goto :ETAPE4
if "%CHOIX%"=="5" goto :ETAPE5
if "%CHOIX%"=="6" goto :ETAPE6
if "%CHOIX%"=="7" goto :ETAPE7
if "%CHOIX%"=="8" goto :ETAPE8
goto :MENU

:ETAPE1
where wsl.exe >nul 2>&1
if errorlevel 1 (
    echo.
    echo [ERREUR / ERROR] wsl.exe introuvable / not found.
    echo Installez WSL puis redemarrez / Install WSL then restart:  wsl --install
) else (
    wsl.exe --status
    wsl.exe --version
    wsl.exe -l -v
)
echo.
pause
goto :MENU

:ETAPE2
call :PS1RUN "setup-wsl2-fedora.ps1"
goto :MENU

:ETAPE3
call :WSLRUN "bootstrap-sandbox.sh"
goto :MENU

:ETAPE4
call :WSLRUN "install-zeta-latest.sh"
goto :MENU

:ETAPE5
call :WSLRUN "update-latest.sh"
goto :MENU

:ETAPE6
call :WSLRUN "games-screening.sh"
goto :MENU

:ETAPE7
if exist "%KITDIR%\hcl-inventory.ps1" call :PS1RUN "hcl-inventory.ps1"
call :WSLRUN "hcl-inventory.sh"
goto :MENU

:ETAPE8
echo.
echo [ENCHAINEMENT / CHAIN] 2 puis 3 puis 4 / 2 then 3 then 4.
echo.
call :PS1RUN "setup-wsl2-fedora.ps1"
call :WSLRUN "bootstrap-sandbox.sh"
call :WSLRUN "install-zeta-latest.sh"
echo.
echo [ENCHAINEMENT TERMINE / CHAIN DONE]
pause
goto :MENU

:PS1RUN
if not exist "%KITDIR%\%~1" (
    echo [ERREUR / ERROR] %~1 introuvable dans / not found in: %KITDIR%
    pause
    goto :eof
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%KITDIR%\%~1"
echo.
echo [CODE RETOUR / RETURN CODE] %~1 : %ERRORLEVEL%
pause
goto :eof

:WSLRUN
if not exist "%KITDIR%\%~1" (
    echo [ERREUR / ERROR] %~1 introuvable dans / not found in: %KITDIR%
    pause
    goto :eof
)
echo.
echo --- %~1 --- distro %DISTRO% ---
wsl.exe -d %DISTRO% --cd "%KITDIR%" -- bash "%~1"
echo.
echo [CODE RETOUR / RETURN CODE] %~1 : %ERRORLEVEL%
pause
goto :eof

:FIN
endlocal
exit /b 0
