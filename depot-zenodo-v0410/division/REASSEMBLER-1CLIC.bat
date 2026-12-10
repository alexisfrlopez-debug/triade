@echo off
REM REASSEMBLER-1CLIC.bat - reconstruire le complet v0.41.0 depuis ses deux parties
REM (la division du 10/12/2026 : le complet 112,47 Mio excedait le plafond GitHub
REM  des 100 Mo ; les deux moities de ~56 Mio chacune le portent au depot git)
REM Usage : double-cliquer, depuis le dossier qui tient les deux parties.
setlocal
set MD5_ATTENDU=f66430e110fa3875f082a3f15ed7e661
set P1=TRIADE_complet_v0.41.0.zip.part1
set P2=TRIADE_complet_v0.41.0.zip.part2
set OUT=TRIADE_complet_v0.41.0.zip
if not exist %P1% ( echo ROUGE : %P1% absent & goto :err )
if not exist %P2% ( echo ROUGE : %P2% absent & goto :err )
copy /b %P1%+%P2% %OUT% >nul
set "HASH="
for /f "delims=" %%i in ('certutil -hashfile %OUT% MD5 ^| findstr /v /i "hash certificat"') do set HASH=%%i
set HASH=%HASH: =%
if "%HASH%"=="%MD5_ATTENDU%" (
  echo VERT : %OUT% reconstruit, md5 %HASH%
  pause
  exit /b 0
) else (
  echo ROUGE : md5 %HASH% ^!= %MD5_ATTENDU% - ne pas faire confiance au fichier
  del %OUT%
  goto :err
)
:err
pause
exit /b 1
