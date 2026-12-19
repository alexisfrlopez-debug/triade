@echo off
rem TRIADE - Remontage 1-clic du pack de participation v1.5.0 (les trois parties).
rem Le cat des trois rend l'octet pour octet le md5 du manifeste de division.
setlocal
cd /d "%~dp0"
copy /b TRIADE_participer_v1.5.0.zip.part1+TRIADE_participer_v1.5.0.zip.part2+TRIADE_participer_v1.5.0.zip.part3 TRIADE_participer_v1.5.0.zip
if errorlevel 1 ( echo ERREUR au remontage & pause & exit /b 1 )
echo Le pack remonte : TRIADE_participer_v1.5.0.zip
certutil -hashfile TRIADE_participer_v1.5.0.zip MD5 | findstr /v hash
echo (attendu : f354f6127dccd652d8235d32c955b0d7)
pause
endlocal
