@echo off
rem TRIADE - Pousseur RL v1.2.1 - le clic unique (le minting du run RL-v1).
rem Double-cliquer ce fichier : la fenetre s'ouvre, UN CLIC sur le bouton vert
rem pousse TRIADE-TRAIN v1.2.0 (le concept 10.5281/zenodo.24495491).
rem v1.2.1 : le bouton n'est plus jamais coupe pour un jeton absent - la fenetre
rem demande le jeton Zenodo dans une boite masquee AU CLIC et le pose elle-meme.
rem (Si tu as deja token-zenodo.txt a cote du moteur, il est pris tel quel.)
setlocal
cd /d "%~dp0"
title TRIADE - Pousseur RL v1.2.1 (1 clic)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0gui_rl.ps1"
if errorlevel 1 (
  echo.
  echo La fenetre s'est fermee avec une erreur. Relance, ou lis PUSHER-RL-V121-JOURNAL.log.
  pause
)
endlocal
