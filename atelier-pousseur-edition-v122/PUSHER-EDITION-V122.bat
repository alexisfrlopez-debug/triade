@echo off
rem TRIADE - Pousseur ÉDITION v1.2.2 - le clic unique (le minting de l'édition v0.42.0).
rem Double-cliquer ce fichier : la fenetre s'ouvre, UN CLIC sur le bouton vert
rem pousse L'ÉDITION v0.42.0 (le concept 10.5281/zenodo.24367343).
rem v1.2.2 : le portage du pousseur v1.2.1 corrige - la fenetre
rem demande le jeton Zenodo dans une boite masquee AU CLIC et le pose elle-meme.
rem (Si tu as deja token-zenodo.txt a cote du moteur, il est pris tel quel.)
setlocal
cd /d "%~dp0"
title TRIADE - Pousseur ÉDITION v1.2.2 (1 clic)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0gui_edition.ps1"
if errorlevel 1 (
  echo.
  echo La fenetre s'est fermee avec une erreur. Relance, ou lis PUSHER-EDITION-V122-JOURNAL.log.
  pause
)
endlocal
