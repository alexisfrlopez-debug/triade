@echo off
rem TRIADE - Pousseur Zenodo MIS A JOUR (l'edition v0.35.0 + la participation v1.3.0) - le clic unique.
rem Double-cliquer ce fichier : la fenetre s'ouvre, UN CLIC sur le bouton vert publie
rem l'edition v0.35.0 (le parent v0.34.0 resolu au bord - jamais un numero invente)
rem et la participation v1.3.0 (record 24545356) - chacun idempotent, la garde UTC
rem commune (01:00 Paris).
setlocal
cd /d "%~dp0"
title TRIADE - Pousseur Zenodo MIS A JOUR (1 clic)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0gui_v0350.ps1"
if errorlevel 1 (
  echo.
  echo La fenetre s'est fermee avec une erreur. Relance, ou lis PUSHER-V0350-JOURNAL.log.
  pause
)
endlocal
