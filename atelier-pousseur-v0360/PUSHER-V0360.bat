@echo off
rem TRIADE - Pousseur Zenodo (l'edition v0.36.0 - la vague de l'audit) - le clic unique.
rem Double-cliquer ce fichier : la fenetre s'ouvre, UN CLIC sur le bouton vert publie
rem l'edition v0.36.0 (le parent v0.35.0 = record 24701234 resolu au bord - jamais un
rem numero invente) - idempotent, la garde UTC 2026-12-02. La participation v1.3.0
rem (24701284) est MINTee ET CONFORME - hors du lot.
setlocal
cd /d "%~dp0"
title TRIADE - Pousseur Zenodo (1 clic) - edition v0.36.0
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0gui_v0360.ps1"
if errorlevel 1 (
  echo.
  echo La fenetre s'est fermee avec une erreur. Relance, ou lis PUSHER-V0360-JOURNAL.log.
  pause
)
endlocal
