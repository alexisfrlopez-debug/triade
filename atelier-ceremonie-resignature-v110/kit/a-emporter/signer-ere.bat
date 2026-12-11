@echo off
rem ============================================================================
rem TRIADE — L'AIDE À LA RE-SIGNATURE HORS-LIGNE (la liste prescriptive)
rem la machine hors ligne — les commandes du CEREMONIE-ERE-ED25519.md à
rem LA MÊME clé d'ère que la cérémonie de la 550 (D279) ; la clé privée
rem reste ICI, jamais elle ne repart. JAMAIS une clé neuve.
rem ============================================================================
chcp 65001 >nul
setlocal
cd /d "%~dp0"
set ATTENDU=32c76413d70b949598989d5ba085dc3bf4a527c6c9a7817e63a5169f9ecd15b4

echo ================================================================================
echo  TRIADE — LA RE-SIGNATURE HORS-LIGNE DE LA LISTE PRESCRIPTIVE
echo  la liste régénérée (l'état 594) signée à LA MÊME clé d'ère que la 550
echo ================================================================================
echo.

rem -- 0. openssl au poste : le PATH d'abord, puis le Git pour Windows
set "OSSL="
where openssl >nul 2>&1
if not errorlevel 1 set "OSSL=openssl"
if not defined OSSL if exist "%ProgramFiles%\Git\usr\bin\openssl.exe" set "OSSL=%ProgramFiles%\Git\usr\bin\openssl.exe"
if not defined OSSL if exist "%ProgramFiles(x86)%\Git\usr\bin\openssl.exe" set "OSSL=%ProgramFiles(x86)%\Git\usr\bin\openssl.exe"
if not defined OSSL if exist "%LOCALAPPDATA%\Programs\Git\usr\bin\openssl.exe" set "OSSL=%LOCALAPPDATA%\Programs\Git\usr\bin\openssl.exe"
if not defined OSSL (
    echo [ROUGE] openssl introuvable. Git pour Windows l'embarque :
    echo         installe Git depuis git-scm.com, ou appelle openssl par son
    echo         chemin complet, puis relance ce fichier.
    pause & exit /b 3
)
echo [0] openssl du poste :
"%OSSL%" version
echo.

rem -- 1. le recoup de la liste AVANT tout geste
echo [1] le recoup de la liste — l'empreinte attendue %ATTENDU:~0,16%...
certutil -hashfile SOURCES-PRESCRIPTIVES.txt SHA256 > "%TEMP%\triade-hash.txt" 2>&1
findstr /i /c:"%ATTENDU:~0,16%" "%TEMP%\triade-hash.txt" >nul
if errorlevel 1 (
    echo [ROUGE] l'empreinte DIVERGE — NE SIGNEZ PAS cette copie :
    type "%TEMP%\triade-hash.txt"
    echo         la liste fut modifiée en route ; l'écart sera nommé au retour.
    pause & exit /b 5
)
echo      [VERT] l'empreinte recoupée — c'est la liste régénérée de l'état 594.
echo.

rem -- 2. LA CLÉ D'ÈRE : elle EXISTE DÉJÀ (née à la 550) — elle RESSERT
if not exist triade-cle-ere-ed25519.pem (
    echo [ROUGE] la clé d'ère triade-cle-ere-ed25519.pem est ABSENTE de ce dossier.
    echo         La RETROUVER : la machine hors ligne de la cérémonie du matin,
    echo         la sauvegarde papier/USB. JAMAIS une clé neuve — une clé neuve
    echo         briserait la lignée D279 (le moteur du kit la refusera).
    echo         Si la clé est perdue : NE RIEN SIGNER — la décision de la suite
    echo         revient au maître et au registre.
    pause & exit /b 7
)
echo [2] la clé d'ère triade-cle-ere-ed25519.pem est là — ELLE RESSERT (jamais une neuve).
echo.

rem -- 3. la clé publique et la signature
echo [3] la clé publique d'ère puis la signature de la liste régénérée...
"%OSSL%" pkey -in triade-cle-ere-ed25519.pem -pubout -out SOURCES-PRESCRIPTIVES.pub.pem
if errorlevel 1 ( echo [ROUGE] l'extraction de la clé publique échoue. & pause & exit /b 6 )
"%OSSL%" pkeyutl -sign -in SOURCES-PRESCRIPTIVES.txt -inkey triade-cle-ere-ed25519.pem -rawin -out SOURCES-PRESCRIPTIVES.sig
if errorlevel 1 ( echo [ROUGE] la signature échoue. & pause & exit /b 6 )
echo      [SIGNÉE] SOURCES-PRESCRIPTIVES.sig
echo.

rem -- 4. l'auto-vérification : LA COMMANDE EXACTE DE LA GARDE
echo [4] l'auto-vérification avant le retour — la commande exacte de la garde :
"%OSSL%" pkeyutl -verify -in SOURCES-PRESCRIPTIVES.txt -sigfile SOURCES-PRESCRIPTIVES.sig -pubin -inkey SOURCES-PRESCRIPTIVES.pub.pem -rawin
if errorlevel 1 (
    echo [ROUGE] l'auto-vérification ÉCHOUE — ne rapportez rien, l'écart sera nommé.
    pause & exit /b 6
)
echo      [VERT] Signature Verified Successfully.
echo.

echo ================================================================================
echo  AU RETOUR — NE RAPPORTEZ QUE DEUX FICHIERS :
echo    SOURCES-PRESCRIPTIVES.sig       la signature de la liste régénérée
echo    SOURCES-PRESCRIPTIVES.pub.pem   la clé publique d'ère (LA MÊME)
echo  La clé privée triade-cle-ere-ed25519.pem RESTE sur cette machine.
echo  Les deux fichiers se déposent au dossier du kit, à côté du batch
echo  RESIGNER-1CLIC.bat : le bouton VÉRIFIER, puis le bouton CONSIGNER.
echo ================================================================================
pause
endlocal
