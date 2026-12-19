@echo off
rem TRIADE - Pousseur PARTICIPATION v1.2.4 - le clic unique (le minting du pack de participation v1.5.0).
rem Double-cliquer ce fichier : la fenetre s'ouvre, UN CLIC sur le bouton vert
rem pousse LE PACK DE PARTICIPATION v1.5.0 (le concept 10.5281/zenodo.24497299).
rem v1.2.4 : le portage du pousseur KIT DEV v1.2.3 (l'éprouvé du minting v1.4.5
rem vécu à ton poste le 18/12) - seule la cible change : le concept PARTICIPATION.
rem La fenetre
rem demande le jeton Zenodo dans une boite masquee AU CLIC et le pose elle-meme.
rem (Si tu as deja token-zenodo.txt a cote du moteur, il est pris tel quel.)
setlocal
cd /d "%~dp0"
title TRIADE - Pousseur PARTICIPATION v1.2.4 (1 clic)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0gui_participation.ps1"
if errorlevel 1 (
  echo.
  echo La fenetre s'est fermee avec une erreur. Relance, ou lis PUSHER-PARTICIPATION-V124-JOURNAL.log.
  pause
)
endlocal
