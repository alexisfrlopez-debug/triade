@echo off
rem TRIADE - Pousseur Suite Zenodo (les TROIS mintings restants de la vague 30) - le clic unique.
rem Double-cliquer ce fichier : la fenetre s'ouvre, UN CLIC sur le bouton vert publie
rem l'edition v0.34.0 (le brouillon vivant repris), TRIADE-TRAIN v1.1.0 et le kit
rem developpeur v1.4.0 - chacun idempotent, la garde UTC commune (01:00 Paris).
setlocal
cd /d "%~dp0"
title TRIADE - Pousseur Suite Zenodo (1 clic)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0gui_suite.ps1"
if errorlevel 1 (
  echo.
  echo La fenetre s'est fermee avec une erreur. Relance, ou lis PUSHER-SUITE-JOURNAL.log.
  pause
)
endlocal
