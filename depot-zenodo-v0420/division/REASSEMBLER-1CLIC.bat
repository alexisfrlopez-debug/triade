@echo off
copy /b TRIADE_complet_v0.42.0.zip.part1+TRIADE_complet_v0.42.0.zip.part2 TRIADE_complet_v0.42.0.zip >nul
for /f "delims=" %i in ('certutil -hashfile TRIADE_complet_v0.42.0.zip MD5 ^| findstr /v /i "hash certificat"') do set H=%i
if "%H%"=="f4ffd7c4e864360fb77fdcfe910b9e06" (echo VERT : reconstruit octet pour octet) else (echo ROUGE : empreinte fausse)
