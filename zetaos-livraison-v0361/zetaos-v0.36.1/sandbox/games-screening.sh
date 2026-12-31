#!/usr/bin/env bash
# games-screening.sh — ZetaOS Phase 0: the ten reference games through Proton (umu)
# Le crible : pour chaque jeu de games-list.conf, localiser l'exécutable (bibliothèque Steam
# Windows montée), le lancer sous Proton hors client Steam (umu-run, WINEPREFIX par jeu,
# GE-Proton résolu automatiquement), tenir une fenêtre d'observation, consigner journaux et
# stabilité. Produit rapport-crible.md (bilingue). Les verdicts sont FONCTIONNELS : les
# mesures de performance sous GPU paravirtualisé ne sont pas représentatives du métal nu.
set -euo pipefail

KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="${KIT_DIR}/sandbox.env"
[ -f "$ENV_FILE" ] || ENV_FILE="${KIT_DIR}/sandbox.env.example"
# shellcheck disable=SC1090
[ -f "$ENV_FILE" ] && . "$ENV_FILE"

LIST="${GAMES_LIST:-$KIT_DIR/games-list.conf}"
STEAM_LIBRARY_W="${STEAM_LIBRARY_W:-/mnt/c/Program Files (x86)/Steam/steamapps/common}"
OBSERVE_SECONDS="${OBSERVE_SECONDS:-300}"
REPORT="${REPORT:-rapport-crible.md}"
PREFIX_ROOT="${PREFIX_ROOT:-$HOME/Games/p0}"
UMU_BIN="${UMU_BIN:-umu-run}"

command -v "$UMU_BIN" >/dev/null 2>&1 || { echo "umu-run not found — run bootstrap-sandbox.sh first (the official Fedora package of umu-launcher is laid at step [4/8], kit v1.4; source build as fallback)."; exit 1; }

# ---- report scaffolding ------------------------------------------------------
TMPDIR_P0="$(mktemp -d)"
ROWS_FILE="$TMPDIR_P0/rows"; : > "$ROWS_FILE"
LOG_DIR="${LOG_DIR:-$HOME/rapports-crible}"; mkdir -p "$LOG_DIR"
STAMP="$(date '+%Y-%m-%d_%H%M')"

run_game() { # exe path, appid, name -> 0 launched and survived; 1 crash/exit; 2 not found
    local exe="$1" appid="$2" name="$3"
    local prefix="$PREFIX_ROOT/$appid"
    local log="$LOG_DIR/${STAMP}_${appid}.log"
    mkdir -p "$prefix" "$LOG_DIR"
    if [ ! -f "$exe" ]; then echo 2; return; fi
    echo "--- $name : lancement sous Proton (umu) — $(date '+%H:%M:%S') ---" > "$log"
    # DXVK_HUD records frames in the log; performance is INDICATIVE ONLY under vGPU.
    WINEPREFIX="$prefix" GAMEID="steam-$appid" STORE=none PROTONPATH=GE-Proton \
    DXVK_HUD=fps STEAM_COMPAT_MEDIA_PATH="$prefix" \
    timeout --signal=SIGTERM "$OBSERVE_SECONDS" "$UMU_BIN" "$exe" >> "$log" 2>&1
    rc=$?
    if [ $rc -eq 124 ]; then echo 0; elif [ $rc -eq 0 ]; then echo 0; else echo 1; fi
}

# ---- the screening -----------------------------------------------------------
while IFS='|' read -r appid name exerel case verdict; do
    [ -z "$appid" ] && continue
    case "$appid" in \#*) continue;; esac
    if [ "$verdict" = "mur" ]; then
        echo "WALL|$name|$case|fermé (mur déclaré · declared wall)" >> "$ROWS_FILE"
        continue
    fi
    exe="$STEAM_LIBRARY_W/$exerel"
    echo "-- screening: $name ($case)"
    rc="$(run_game "$exe" "$appid" "$name")"
    case $rc in
        0) row="jouable (fonctionnel · functional)";;
        1) row="échec de lancement (voir journal · see log)";;
        2) row="non installé dans la bibliothèque · not installed in the library";;
    esac
    echo "GAME|$name|$case|$row" >> "$ROWS_FILE"
done < "$LIST"

# ---- the bilingual report ----------------------------------------------------
{
    echo "# Rapport du crible des dix jeux — ZetaOS phase 0 · Ten-game screening report — ZetaOS phase 0"
    echo
    echo "Bac à sable WSL2 · WSL2 sandbox — $(date '+%Y-%m-%d %H:%M') — observation ${OBSERVE_SECONDS} s par jeu · per game."
    echo "umu-run (Proton hors du client Steam · Proton outside the Steam client), WINEPREFIX par jeu, GE-Proton résolu automatiquement."
    echo
    echo "| # | Jeu · Game | Cas · Case | Verdict fonctionnel · Functional verdict |"
    echo "|---|---|---|---|"
    i=0
    while IFS='|' read -r kind name case row; do
        i=$((i+1))
        echo "| $i | $name | $case | $row |"
    done < "$ROWS_FILE"
    echo
    echo "Journaux complets : $LOG_DIR · Full logs: $LOG_DIR"
    echo
    echo "## Bornes d'honnêteté · Honesty bounds"
    echo "- Verdicts fonctionnels seulement : la performance sous GPU paravirtualisé n'est pas représentative du métal nu ; les conclusions de performance relèvent de l'image sur la machine réelle."
    echo "- Functional verdicts only: paravirtualised-GPU performance is not representative of bare metal; performance conclusions belong to the image on the real machine."
    echo "- Les murs déclarés (EAC noyau, Vanguard) demeurent des murs déclarés ; les cas EAC activés n'y sont qu'indicatifs."
    echo "- Declared walls (kernel EAC, Vanguard) remain declared walls; enabled-EAC cases there are indicative only."
} > "$REPORT"

echo "Report written: $REPORT — file it to the project journal (phase 0 gate)."
