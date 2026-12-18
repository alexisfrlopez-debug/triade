@echo off
rem TRIADE - Pousseur KIT DEV v1.2.3 - le clic unique (le minting du kit développeur v1.4.5).
rem Double-cliquer ce fichier : la fenetre s'ouvre, UN CLIC sur le bouton vert
rem pousse LE KIT DÉVELOPPEUR v1.4.5 (le concept 10.5281/zenodo.24457514).
rem v1.2.3 : le portage du pousseur ÉDITION v1.2.2 (l'éprouvé du minting v0.42.0
rem vécu à ton poste) - seule la cible change : le concept KIT DÉVELOPPEUR.
rem La fenetre
rem demande le jeton Zenodo dans une boite masquee AU CLIC et le pose elle-meme.
rem (Si tu as deja token-zenodo.txt a cote du moteur, il est pris tel quel.)
setlocal
cd /d "%~dp0"
title TRIADE - Pousseur KIT DEV v1.2.3 (1 clic)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0gui_kitdev.ps1"
if errorlevel 1 (
  echo.
  echo La fenetre s'est fermee avec une erreur. Relance, ou lis PUSHER-KITDEV-V123-JOURNAL.log.
  pause
)
endlocal
