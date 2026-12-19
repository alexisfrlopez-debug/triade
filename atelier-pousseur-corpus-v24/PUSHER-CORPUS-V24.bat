@echo off
rem TRIADE - Pousseur CORPUS v1.2.5 - le clic unique (le minting du corpus v2.4 des deux règles).
rem Double-cliquer ce fichier : la fenetre s'ouvre, UN CLIC sur le bouton vert
rem pousse LE CORPUS DES DEUX RÈGLES v2.4 (le concept 10.5281/zenodo.24457524).
rem v1.2.5 : le portage du pousseur ÉDITION v1.2.2 (l'éprouvé du minting v0.42.0
rem vécu à ton poste) - seule la cible change : le concept CORPUS DES DEUX RÈGLES.
rem La fenetre
rem demande le jeton Zenodo dans une boite masquee AU CLIC et le pose elle-meme.
rem (Si tu as deja token-zenodo.txt a cote du moteur, il est pris tel quel.)
setlocal
cd /d "%~dp0"
title TRIADE - Pousseur CORPUS v1.2.5 (1 clic)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0gui_corpus.ps1"
if errorlevel 1 (
  echo.
  echo La fenetre s'est fermee avec une erreur. Relance, ou lis PUSHER-CORPUS-V24-JOURNAL.log.
  pause
)
endlocal
