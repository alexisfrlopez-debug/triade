@echo off
rem ============================================================================
rem COMMENCER-PAIRES.bat - LE LANCEUR DU KIT PAIRES A JOUER (TRIADE, v1)
rem [le rejeu local des paires DPO v2.1 au juge du gym - la suite du travail
rem Colab : le gym importe, les paires se jouent, la chaine se prouve].
rem
rem LE GESTE : DOUBLE-CLIQUEZ. Ce lanceur fait pour vous les SEPT gestes du
rem LISEZMOI-PAIRES.txt : il trouve Python 3.8+ (py / python / python3 -
rem dans cet ordre), reconstruit le depot attendu par le gym
rem (C:\home\my-project\depot - le chemin ancre, identique au Colab),
rem installe keystone-engine + capstone (les wheels Windows existent),
rem joue les 48 paires DPO v2.1 au juge (96 membres, ~1 a 3 minutes,
rem AUCUN LLM, AUCUN GPU - le juge est deterministe, le cout DOMINE au CPU)
rem et vous dit OU sont le rapport et le journal.
rem
rem CE QUE CE KIT N'EST PAS : il n'entraine rien, ne mesure aucun modele, ne
rem touche aucun scelle du depot (LECTURE SEULE - la garde JUGE-INTACT le
rem prouve avant/apres) et ne decide rien a votre place.
rem
rem RESEAU : le premier run telecharge le depot (clonage eparse du GitHub
rem public, ~250 pieces, quelques dizaines de secondes) - aucun jeton, aucun
rem compte. Les runs suivants reprennent le depot EN PLACE tel quel.
rem ============================================================================

setlocal EnableExtensions
title TRIADE - le kit paires a jouer (le rejeu au juge du gym)
cd /d "%~dp0"
set "RC=2"

echo ============================================================================
echo  LE KIT PAIRES A JOUER - les 48 paires DPO v2.1 rejouees au juge du gym
echo  La chaine complete a chaque membre : syntaxe, expansion, round-trip
echo  keystone/capstone, oracle, mutation - la recompense typEE par niveau.
echo  Aucun LLM, aucun GPU, aucun compte : le juge est deterministe.
echo ============================================================================

rem ---- les pieces (un kit incomplet est un refus nomme, jamais un crash) ----
if not exist jouer_paires.py goto piece_absente
if not exist LISEZMOI-PAIRES.txt goto piece_absente
echo [pieces] jouer_paires.py + LISEZMOI-PAIRES.txt : presents.

rem ---- Python 3.8+ (py / python / python3, dans cet ordre) ----
set "PY="
py -3 -c "import sys; sys.exit(0 if sys.version_info>=(3,8) else 1)" >nul 2>&1 && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(0 if sys.version_info>=(3,8) else 1)" >nul 2>&1 && set "PY=python"
if not defined PY python3 -c "import sys; sys.exit(0 if sys.version_info>=(3,8) else 1)" >nul 2>&1 && set "PY=python3"
if not defined PY goto python_absent
echo [python] trouve : %PY%

rem ---- LE RUN (premier run : le depot se telecharge ; ensuite ~1-3 minutes) ----
echo.
echo [run] %PY% jouer_paires.py  -  ne fermez pas, chaque geste s'imprime...
echo.
%PY% jouer_paires.py %*
set "RC=%errorlevel%"

echo.
echo ============================================================================
if "%RC%"=="0" (
    echo  LE VERDICT : code %RC% - VERT. La chaine du juge discriminate les
    echo  paires DPO v2.1 sur CETTE machine.
) else (
    echo  LE VERDICT : code %RC% - un ECART NOMME est un RESULTAT : le rapport
    echo  consigne la lecture defavorable TELLE QUELLE ^(la loi du projet^).
)
echo  rapport-paires-jouees.txt       le rapport auto-portant
echo  journal-paires-jouees.jsonl     le journal append-only ^(un membre/ligne^)
echo  C:\home\my-project\depot\       le depot ^(lecture seule, repris tel quel^)
echo.
echo  A VOTRE MAIN : consignez les empreintes du rapport au journal de bord.
echo ============================================================================
pause
exit /b %RC%

:piece_absente
echo.
echo [REFUS] une piece du kit est ABSENTE - extrayez le zip COMPLET dans un
echo         dossier NEUF ^(ne melangez jamais les runs^).
pause
exit /b 2

:python_absent
echo.
echo [REFUS] Python 3.8+ est INTROUVABLE ^(py / python / python3 essayes^).
echo         Installez-le depuis https://www.python.org ^(cochez 'Add to
echo         PATH'^) puis relancez ce lanceur. Aucun autre outil n'est requis
echo         ^(git est optionnel : le kit sait telecharger sans git^).
pause
exit /b 2
