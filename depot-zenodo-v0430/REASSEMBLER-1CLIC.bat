@echo off
copy /b TRIADE_complet_v0.43.0.zip.part1+TRIADE_complet_v0.43.0.zip.part2+TRIADE_complet_v0.43.0.zip.part3+TRIADE_complet_v0.43.0.zip.part4 TRIADE_complet_v0.43.0.zip >nul
for /f "delims=" %i in ('certutil -hashfile TRIADE_complet_v0.43.0.zip MD5 ^| findstr /v /i "hash certificat"') do set H=%i
if "%H%"=="407c15300be4888c07ea951d92d457f1" (echo VERT : reconstruit octet pour octet) else (echo ROUGE : empreinte fausse)
