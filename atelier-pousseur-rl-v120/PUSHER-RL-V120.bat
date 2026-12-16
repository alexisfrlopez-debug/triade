@echo off
rem TRIADE - Pousseur RL v1.2.0 - le clic unique (le minting du run RL-v1).
rem Double-cliquer ce fichier : la fenetre s'ouvre, UN CLIC sur le bouton vert
rem pousse TRIADE-TRAIN v1.2.0 (le concept 10.5281/zenodo.24495491).
rem POSE TON JETON token-zenodo.txt A COTE DU MOTEUR AVANT DE CLIQUER.
setlocal
cd /d "%~dp0"
title TRIADE - Pousseur RL v1.2.0 (1 clic)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0gui_rl.ps1"
if errorlevel 1 (
  echo.
  echo La fenetre s'est fermee avec une erreur. Relance, ou lis PUSHER-RL-V120-JOURNAL.log.
  pause
)
endlocal
