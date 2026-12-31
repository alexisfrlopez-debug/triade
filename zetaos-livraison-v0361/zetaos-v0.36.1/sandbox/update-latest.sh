#!/usr/bin/env bash
# update-latest.sh — ZetaOS Phase 0: bring Zeta AND Triade to their latest published versions
# Met à jour Zeta et Triade vers leurs dernières versions publiées, de façon idempotente :
# relancer ce script, c'est être à jour. No version is pinned anywhere.
set -euo pipefail

KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="${KIT_DIR}/sandbox.env"
[ -f "$ENV_FILE" ] || ENV_FILE="${KIT_DIR}/sandbox.env.example"
# shellcheck disable=SC1090
[ -f "$ENV_FILE" ] && . "$ENV_FILE"

ZETA_TOKEN="${ZETA_TOKEN:-}"
ZETA_TOKEN_FILE="${ZETA_TOKEN_FILE:-$HOME/.zetaos/token_git.txt}"
[ -n "$ZETA_TOKEN" ] || { [ -f "$ZETA_TOKEN_FILE" ] && [ -s "$ZETA_TOKEN_FILE" ] && ZETA_TOKEN="$(tr -d '[:space:]' < "$ZETA_TOKEN_FILE")"; }

run_git() {
    helper="$(mktemp)"; printf '#!/bin/sh\ncat <<'"'"'EOF'"'"'\n%s\nEOF\n' "${ZETA_TOKEN}" > "$helper"; chmod 700 "$helper"
    GIT_ASKPASS="$helper" git "$@"
    rc=$?; rm -f "$helper"; return $rc
}

for cmd in git cut sed grep sort tail tr mktemp chmod; do
    command -v "$cmd" >/dev/null 2>&1 || { echo "ERROR: '$cmd' is missing inside the sandbox — the kit needs it (bootstrap-sandbox.sh [3/8] installs it; kit v1.5)."; exit 1; }
done

latest_tag() { # repo_url -> prints the highest semver tag (v prefix tolerated)
    run_git ls-remote --tags --refs "$1" | cut -f2 | sed 's|refs/tags/||' \
        | grep -E '^v?[0-9]+(\.[0-9]+)+$' | sed 's/^v//' | sort -V | tail -n1
}

echo "== Zeta: latest version =="
if [ -n "${ZETA_REPO_URL:-}" ]; then
    echo "   reinstalling through install-zeta-latest.sh (which resolves the latest tag)"
    bash "$KIT_DIR/install-zeta-latest.sh"
else
    echo "   ZETA_REPO_URL not set in sandbox.env — nothing to update for Zeta."
fi

echo "== Triade: latest version =="
TRIADE_REPO_URL="${TRIADE_REPO_URL:-}"
if [ -n "$TRIADE_REPO_URL" ]; then
    TRIADE_DIR="${TRIADE_INSTALL_DIR:-/opt/triade}"
    TAG="$(latest_tag "$TRIADE_REPO_URL")"
    if [ -z "$TAG" ]; then
        echo "   no version tag read from $TRIADE_REPO_URL — the default branch is pulled instead."
        if [ -d "$TRIADE_DIR/.git" ]; then run_git -C "$TRIADE_DIR" pull --ff-only; else run_git clone "$TRIADE_REPO_URL" "$TRIADE_DIR"; fi
    else
        echo "   latest tag: v$TAG"
        if [ -d "$TRIADE_DIR/.git" ]; then
            run_git -C "$TRIADE_DIR" fetch --tags --force
            run_git -C "$TRIADE_DIR" checkout -q "v$TAG" 2>/dev/null || run_git -C "$TRIADE_DIR" checkout -q "$TAG"
        else
            mkdir -p "$(dirname "$TRIADE_DIR")"
            run_git clone --depth 1 --branch "v$TAG" "$TRIADE_REPO_URL" "$TRIADE_DIR" 2>/dev/null \
                || run_git clone --depth 1 --branch "$TAG" "$TRIADE_REPO_URL" "$TRIADE_DIR"
        fi
        echo "$TAG" > "${TRIADE_DIR}/.zetaos-version"
    fi
    [ -f "${TRIADE_DIR}/.zetaos-version" ] && echo "   Triade now at v$(cat "${TRIADE_DIR}/.zetaos-version") at $TRIADE_DIR"
else
    echo "   TRIADE_REPO_URL not set in sandbox.env — nothing to update for Triade."
fi

echo "== Versions held in the sandbox =="
for d in /opt/zeta /opt/triade; do
    [ -f "$d/.zetaos-version" ] && echo "   $d -> v$(cat "$d/.zetaos-version")"
done
echo "Done. Rerunning this script is being up to date."
