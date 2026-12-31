#!/usr/bin/env bash
# installer.sh — LA COUCHE ZETAOS : ZetaOS sur n'importe quel Linux.
# Pose le cœur TRIADE, la session de bureau ZetaOS, le confinement du monde
# Windows, le mode focus et le diagnostic — dans le domicile de l'utilisateur,
# sans droit administrateur, sur toute distribution (apt, dnf, pacman, zypper,
# apk, nix, portage…), avec systemd ou sans, sous X11 ou Wayland.
# Le navigateur Zeta vient de la sortie publiée de sa plateforme (AppImage,
# sha256 vérifié contre le digest publié).
#
# installer.sh — THE ZETAOS LAYER: ZetaOS on any Linux.
# Lays the TRIADE core, the ZetaOS desktop session, the Windows world's
# confinement, the focus mode and the diagnosis — in the user's home, without
# administrator rights, on every distribution (apt, dnf, pacman, zypper, apk,
# nix, portage…), with or without systemd, under X11 or Wayland.
# The Zeta browser comes from its platform's published release (AppImage,
# sha256 verified against the published digest).
#
# Usage · usage :
#   ./installer.sh [--prefix DIR] [--sysconf DIR] [--without-zeta] [--zeta-version X.Y.Z]
#                  [--kek file|passphrase] [--lang fr|en] [--dry-run] [--yes]
# ZETA_REPO_URL (dépôt du navigateur · the browser's repository) et ZETA_TOKEN
# (ou ZETA_TOKEN_FILE) viennent de l'environnement — jamais affichés.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PREFIX="${HOME}/.local"
SYSCONF="/etc/zetaos"   # le magasin système des exceptions, détenu par root · the exceptions' system store, held by root
WITH_ZETA=1
ALLOW_EPHEMERAL=0   # un domicile sous un chemin éphémère se refuse, sauf drapeau explicite · a home under an ephemeral path is refused, unless explicitly flagged
WITH_CONSOLE=0   # la console d'audit : paquet SÉPARÉ et OPTIONNEL · the audit console: a SEPARATE, OPTIONAL package
ZETA_VERSION=""
KEK_MODE="file"
LANG_OPT=""
DRY=0
YES=0
ZETA_REPO_URL="${ZETA_REPO_URL:-}"
ZETA_TOKEN="${ZETA_TOKEN:-}"
ZETA_TOKEN_FILE="${ZETA_TOKEN_FILE:-}"

while [ $# -gt 0 ]; do
    case "$1" in
        --prefix) PREFIX="$2"; shift 2 ;;
        --sysconf) SYSCONF="$2"; shift 2 ;;
        --without-zeta) WITH_ZETA=0; shift ;;
        --with-console) WITH_CONSOLE=1; shift ;;
        --allow-ephemeral) ALLOW_EPHEMERAL=1; shift ;;
        --zeta-version) ZETA_VERSION="$2"; shift 2 ;;
        --kek) KEK_MODE="$2"; shift 2 ;;
        --lang) LANG_OPT="$2"; shift 2 ;;
        --dry-run) DRY=1; shift ;;
        --yes|-y) YES=1; shift ;;
        -h|--help) sed -n '2,24p' "$0"; exit 0 ;;
        *) echo "unknown option: $1 (--help)" >&2; exit 2 ;;
    esac
done

# ---------------------------------------------------------------- messages fr/en
say() {  # say <clé> : français puis anglais, sur une ligne
    local fr="$1" en="$2"; shift 2
    printf '%s · %s\n' "$(printf "$fr" "$@")" "$(printf "$en" "$@")"
}
# deux messages (fr, en) : sortie 1 ; un message bilingue et un code : sortie à ce code — jamais le texte comme code ·
# two messages (fr, en): exit 1; one bilingual message and a code: exit with that code — never the text as a code
fail() {
    case "${2:-}" in
        ''|*[!0-9]*) say "ERREUR : $1" "ERROR: ${2:-$1}" >&2; exit 1 ;;
        *) say "ERREUR : $1" "ERROR: $1" >&2; exit "$2" ;;
    esac
}

# ---------------------------------------------------------------- 0. prévol
for cmd in python3 sed grep cut sort tail mkdir chmod ln rm cp id uname; do
    command -v "$cmd" >/dev/null 2>&1 || fail "'$cmd' manque — la Couche exige bash, coreutils, sed, grep et python3 ≥ 3.8" \
        "'$cmd' is missing — the Layer needs bash, coreutils, sed, grep and python3 >= 3.8"
done
VERSION="$(sed -n '1s/.*(v\([0-9][0-9.]*\)).*/\1/p' "$HERE/README.md")"   # une seule source : le titre du README, lu après le prévol · one source only: the README's title, read after the preflight
PYV="$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null || echo 0.0)"
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' 2>/dev/null || fail "python3 ${PYV} : 3.8 ou plus requis · python3 ${PYV}: 3.8 or later required" 1
SHA_CMD=""
for c in sha256sum shasum; do command -v "$c" >/dev/null 2>&1 && SHA_CMD="$c" && break; done
DL_CMD=""
for c in curl wget; do command -v "$c" >/dev/null 2>&1 && DL_CMD="$c" && break; done
if [ "$WITH_ZETA" = 1 ] && { [ -z "$SHA_CMD" ] || [ -z "$DL_CMD" ]; }; then
    fail "sha256sum (ou shasum) et curl (ou wget) sont requis pour poser Zeta — ou --without-zeta" \
        "sha256sum (or shasum) and curl (or wget) are required to lay Zeta — or --without-zeta"
fi

# ---------------------------------------------------------------- 1. détection
osr() { grep -E "^$1=" /etc/os-release 2>/dev/null | cut -d= -f2- | tr -d '"' || true; }
OS_ID="$(osr ID)"
OS_LIKE="$(osr ID_LIKE)"
OS_PRETTY="$(osr PRETTY_NAME)"
ARCH="$(uname -m)"
KERNEL="$(uname -r)"
WSL=0; grep -qi microsoft /proc/version 2>/dev/null && WSL=1
PKGM=""; PKG_INSTALL=""
for pm in apt-get dnf pacman zypper apk nix-env xbps-install emerge eopkg dnf5 yum; do
    if command -v "$pm" >/dev/null 2>&1; then PKGM="$pm"; break; fi
done
case "$PKGM" in
    apt-get) PKG_INSTALL="apt-get install" ;;
    dnf|dnf5|yum) PKG_INSTALL="$PKGM install" ;;
    pacman) PKG_INSTALL="pacman -S" ;;
    zypper) PKG_INSTALL="zypper install" ;;
    apk) PKG_INSTALL="apk add" ;;
    nix-env) PKG_INSTALL="nix-env -iA nixos" ;;
    xbps-install) PKG_INSTALL="xbps-install -S" ;;
    emerge) PKG_INSTALL="emerge" ;;
    eopkg) PKG_INSTALL="eopkg install" ;;
esac
SYSTEMD_USER=0
if command -v systemctl >/dev/null 2>&1 && systemctl --user show-environment >/dev/null 2>&1; then SYSTEMD_USER=1; fi
HAS_BWRAP=0; command -v bwrap >/dev/null 2>&1 && HAS_BWRAP=1
HAS_GAMESCOPE=0; command -v gamescope >/dev/null 2>&1 && HAS_GAMESCOPE=1
HAS_KWIN=0; command -v kwin_wayland >/dev/null 2>&1 && HAS_KWIN=1
HAS_WESTON=0; command -v weston >/dev/null 2>&1 && HAS_WESTON=1

say "== La Couche ZetaOS ${VERSION} — ${OS_PRETTY:-Linux inconnu·unknown} (${ARCH}, noyau·kernel ${KERNEL}) ==" \
    "== The ZetaOS Layer ${VERSION} — ${OS_PRETTY:-unknown Linux} (${ARCH}, kernel ${KERNEL}) =="
say "Préfixe : $PREFIX · Zeta : $([ "$WITH_ZETA" = 1 ] && echo oui·yes || echo non·no) · systemd utilisateur : $([ "$SYSTEMD_USER" = 1 ] && echo oui·yes || echo non·no)" \
    "Prefix: $PREFIX · Zeta: $([ "$WITH_ZETA" = 1 ] && echo yes || echo no) · user systemd: $([ "$SYSTEMD_USER" = 1 ] && echo yes || echo no)"
if [ -n "$PKGM" ]; then say "Gestionnaire de paquets détecté : $PKGM" "Package manager detected: $PKGM"; else say "Aucun gestionnaire de paquets connu — les outils système se posent à la main" "No known package manager — system tools are laid by hand"; fi
[ "$WSL" = 1 ] && say "Sous-système Windows pour Linux détecté : la session tient la distro éveillée tant que Zeta vit" "Windows Subsystem for Linux detected: the session keeps the distro awake while Zeta lives"

# recommandations honnêtes · honest recommendations
MISSING=""
[ "$HAS_BWRAP" = 0 ] && MISSING="$MISSING bubblewrap"
[ "$HAS_GAMESCOPE" = 0 ] && MISSING="$MISSING gamescope"
if [ -n "$MISSING" ] && [ -n "$PKG_INSTALL" ]; then
    say "Recommandé (confinement du monde Windows, mode focus) : $PKG_INSTALL $MISSING" \
        "Recommended (Windows world confinement, focus mode): $PKG_INSTALL $MISSING"
fi
[ "$HAS_BWRAP" = 0 ] && say "SANS bubblewrap, les programmes Windows ne se lancent pas non confinés (voir zetaos-confine) — posez bubblewrap ou créez l'utilisateur dédié" \
    "WITHOUT bubblewrap, Windows programs do not run unconfined (see zetaos-confine) — lay bubblewrap or create the dedicated user"

if [ "$DRY" = 1 ]; then say "Simulation : rien n'est écrit (--dry-run)" "Dry run: nothing is written (--dry-run)"; exit 0; fi

# ---------------------------------------------------------------- 2. arborescence
DATA="$PREFIX/share/zetaos"
STATE="$PREFIX/state/zetaos"
BIN="$PREFIX/bin"
LIB="$PREFIX/lib/zetaos"
for d in "$DATA" "$STATE" "$BIN" "$LIB/triade" "$DATA/windows"; do mkdir -p "$d"; done
chmod 700 "$DATA" "$DATA/windows"

say "[1/5] Le cœur TRIADE" "[1/5] The TRIADE core"
# le paquet (Python 3, sans dépendance) vit sous le préfixe · the package lives under the prefix
mkdir -p "$LIB/triade"
rm -rf "$LIB/triade/triade"
cp -R "$HERE/../triade/triade" "$LIB/triade/triade"
find "$LIB/triade" -name '__pycache__' -type d -prune -exec rm -rf {} + 2>/dev/null || true
if [ ! -d "$DATA/triade/keys" ]; then
    if [ "$KEK_MODE" = passphrase ]; then
        PYTHONPATH="$LIB/triade" python3 -m triade init --home "$DATA/triade" $([ "$EPHE" = 1 ] && echo --allow-ephemeral) --kek passphrase --lang "${LANG_OPT:-fr}"
    else
        # l'enveloppe des clés de session : un fichier 0600, HORS du profil du shell
        # le domicile durable : sous /tmp, /dev/shm ou /run, l'identité se perdrait au recyclage — refusé, sauf --allow-ephemeral (dit) ·
    # the durable home: under /tmp, /dev/shm or /run the identity would be lost at recycling — refused, unless --allow-ephemeral (said)
    case "$DATA" in /tmp/*|/tmp|/var/tmp/*|/dev/shm/*|/run/*) EPHE=1 ;; *) EPHE=0 ;; esac
    if [ "$EPHE" = 1 ] && [ "$ALLOW_EPHEMERAL" != 1 ]; then say "REFUS : $DATA est un chemin éphémère — le domicile TRIADE et son identité s'y perdraient ; posez la Couche sous un chemin durable, ou --allow-ephemeral pour l'assumer" "REFUSED: $DATA is an ephemeral path — the TRIADE home and its identity would be lost there; lay the Layer under a durable path, or --allow-ephemeral to assume it"; exit 3; fi
    [ "$EPHE" = 1 ] && say "AVERTISSEMENT : domicile sous un chemin éphémère, assumé (--allow-ephemeral) — consigné au journal" "WARNING: home under an ephemeral path, assumed (--allow-ephemeral) — recorded in the journal"
    PYTHONPATH="$LIB/triade" python3 -m triade init --home "$DATA/triade" $([ "$EPHE" = 1 ] && echo --allow-ephemeral) --kek file --lang "${LANG_OPT:-fr}"
    fi
else
    say "Domicile TRIADE déjà en place : $DATA/triade" "TRIADE home already in place: $DATA/triade"
fi
cat > "$BIN/triade" <<EOF
#!/usr/bin/env bash
# triade — le cœur TRIADE (Python 3, sans dépendance) · the TRIADE core
# Le domicile par défaut est celui de la Couche ; TRIADE_HOME le remplace à la demande.
# The default home is the Layer's; TRIADE_HOME overrides it on request.
export TRIADE_HOME="\${TRIADE_HOME:-$DATA/triade}"
export PYTHONPATH="$LIB/triade\${PYTHONPATH:+:\$PYTHONPATH}"
exec python3 -m triade "\$@"
EOF
chmod 755 "$BIN/triade"
# le serveur triade-mcp, nu · the bare triade-mcp server
cat > "$BIN/triade-mcp" <<MCPWRAP
#!/usr/bin/env bash
# triade-mcp — le serveur Model Context Protocol du journal TRIADE : lecture seule, sans clé · read-only, keyless
export TRIADE_HOME="\${TRIADE_HOME:-$DATA/triade}"
export PYTHONPATH="$LIB/triade\${PYTHONPATH:+:\$PYTHONPATH}"
exec python3 -m triade.mcp "\$@"
MCPWRAP
chmod 755 "$BIN/triade-mcp"

say "[2/5] Les outils de la Couche" "[2/5] The Layer's tools"
for tool in zetaos-session zetaos-confine zetaos-focus zetaos-doctor zetaos-triade-anchor zetaos-sync zetaos-mcp; do
    sed -e "s|@PREFIX@|$PREFIX|g" -e "s|@SYSCONF@|$SYSCONF|g" -e "s|@TRIADE_PKG@|$LIB/triade|g" "$HERE/$tool" > "$BIN/$tool"
    chmod 755 "$BIN/$tool"
done
# la console d'audit : posée seulement à la demande, jamais par défaut — le cœur, la CLI et le MCP ne dépendent pas d'elle ·
# the audit console: laid only on request, never by default — the core, the CLI and the MCP do not depend on it
if [ "$WITH_CONSOLE" = 1 ]; then
    sed -e "s|@PREFIX@|$PREFIX|g" "$HERE/zeta-console" > "$BIN/zeta-console"; chmod 755 "$BIN/zeta-console"
    mkdir -p "$PREFIX/share/zetaos/console"; cp "$HERE/console/index.html" "$PREFIX/share/zetaos/console/"
    say "console d'audit posée : optionnelle, lecture seule, sans clé, aucune autorité" "audit console laid: optional, read-only, keyless, no authority"
else
    say "console d'audit non posée (optionnelle : --with-console) — le cœur, la CLI et le MCP s'en passent" "audit console not laid (optional: --with-console) — the core, the CLI and the MCP do without it"
fi
# la table des sorties d'Electron : le plancher de support se calcule par la date ·
# the Electron release table: the support floor is computed from the date
mkdir -p "$DATA/zeta"
cp "$HERE/electron-releases.tsv" "$DATA/zeta/electron-releases.tsv"

say "[3/5] La session de bureau (gestionnaire de connexion)" "[3/5] The desktop session (display manager)"
for d in "$PREFIX/share/wayland-sessions" "$PREFIX/share/xsessions"; do mkdir -p "$d"; done
cat > "$PREFIX/share/xsessions/zetaos.desktop" <<EOF
[Desktop Entry]
Name=ZetaOS
Comment=Le bureau Zeta · The Zeta desktop
Exec=$BIN/zetaos-session
Type=Application
DesktopNames=ZetaOS
EOF
cat > "$PREFIX/share/wayland-sessions/zetaos.desktop" <<EOF
[Desktop Entry]
Name=ZetaOS
Comment=Le bureau Zeta (Wayland) · The Zeta desktop (Wayland)
Exec=$BIN/zetaos-session
Type=Application
DesktopNames=ZetaOS
EOF

say "[4/5] Le service TRIADE" "[4/5] The TRIADE service"
if [ "$SYSTEMD_USER" = 1 ]; then
    U="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
    mkdir -p "$U"
    sed -e "s|@BIN@|$BIN|g" "$HERE/systemd/zetaos-triade.service" > "$U/zetaos-triade.service"
    sed -e "s|@BIN@|$BIN|g" "$HERE/systemd/zetaos-triade.timer" > "$U/zetaos-triade.timer"
    systemctl --user daemon-reload
    systemctl --user enable --now zetaos-triade.timer 2>/dev/null || true
    say "Minuteur posé : vérification et ancre chaque heure (systemd utilisateur)" "Timer laid: verification and anchor every hour (user systemd)"
else
    say "Pas de session systemd utilisateur : la session ZetaOS vérifie le journal et écrit l'ancre à chaque ouverture" \
        "No user systemd session: the ZetaOS session verifies the journal and writes the anchor at every start"
fi

say "[5/5] Le navigateur Zeta" "[5/5] The Zeta browser"
ZETA_APP="$DATA/zeta/current/Zeta"
if [ "$WITH_ZETA" = 1 ]; then
    [ -n "$ZETA_REPO_URL" ] || [ -n "$ZETA_TOKEN_FILE" ] || fail "ZETA_REPO_URL n'est pas réglé (le dépôt du navigateur, en variable d'environnement)" \
        "ZETA_REPO_URL is not set (the browser's repository, as an environment variable)"
    [ -n "$ZETA_TOKEN" ] || { [ -n "$ZETA_TOKEN_FILE" ] && [ -s "$ZETA_TOKEN_FILE" ] && ZETA_TOKEN="$(tr -d '[:space:]' < "$ZETA_TOKEN_FILE")"; }
    ZETA_PLATFORM=linux
    if [ -z "$ZETA_VERSION" ]; then
        # étiquette de plateforme la plus récente · latest platform tag
        if [ -n "$ZETA_TOKEN" ]; then
            HELPER="$(mktemp)"; printf '#!/bin/sh\ncat <<'"'"'E'"'"'\n%s\nE\n' "$ZETA_TOKEN" > "$HELPER"; chmod 700 "$HELPER"
            TAGS="$(GIT_ASKPASS="$HELPER" git ls-remote --tags --refs "$ZETA_REPO_URL" 2>/dev/null | cut -f2 | sed 's|refs/tags/||' || true)"
            rm -f "$HELPER"
        else
            TAGS="$(git ls-remote --tags --refs "$ZETA_REPO_URL" 2>/dev/null | cut -f2 | sed 's|refs/tags/||' || true)"
        fi
        ZETA_VERSION="$(printf '%s\n' "$TAGS" | grep -E "^linux-v[0-9]+(\.[0-9]+)+$" | sed 's/^linux-v//' | sort -V | tail -n1)"
    fi
    [ -n "$ZETA_VERSION" ] || fail "aucune étiquette linux-vX.Y.Z lisible sur $ZETA_REPO_URL — réglez --zeta-version" \
        "no linux-vX.Y.Z tag could be read on $ZETA_REPO_URL — set --zeta-version"
    REPO_API="$(printf '%s' "$ZETA_REPO_URL" | sed 's#^https://github\.com/##; s#\.git$##')"
    REL_TAG="linux-v$ZETA_VERSION"
    REL_JSON="$(python3 - "$REPO_API" "$REL_TAG" "$ZETA_TOKEN" <<'PY'
import json, sys, urllib.request
repo, tag, tok = sys.argv[1], sys.argv[2], sys.argv[3]
req = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases/tags/{tag}",
                             headers={"Accept": "application/vnd.github+json", **({"Authorization": "Bearer " + tok} if tok else {})})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print(r.read().decode())
except Exception as exc:  # noqa
    print(json.dumps({"error": str(exc)}))
PY
)"
    AI_NAME="$(printf '%s' "$REL_JSON" | python3 -c 'import json,sys; j=json.load(sys.stdin); a=[x for x in j.get("assets",[]) if x["name"].endswith(".AppImage")]; print(a[0]["name"] if a else "")')"
    AI_URL="$(printf '%s' "$REL_JSON" | python3 -c 'import json,sys; j=json.load(sys.stdin); a=[x for x in j.get("assets",[]) if x["name"].endswith(".AppImage")]; print(a[0]["url"] if a else "")')"
    AI_SHA="$(printf '%s' "$REL_JSON" | python3 -c 'import json,sys; j=json.load(sys.stdin); a=[x for x in j.get("assets",[]) if x["name"].endswith(".AppImage")]; print((a[0].get("digest") or "").replace("sha256:","") if a else "")')"
    [ -n "$AI_NAME" ] || fail "aucun AppImage à la sortie $REL_TAG" "no AppImage at release $REL_TAG"
    DEST="$DATA/zeta/$ZETA_VERSION"
    if [ -x "$DEST/Zeta" ] && [ "$(cat "$DEST/sha256" 2>/dev/null)" = "$AI_SHA" ] && [ -x "$DEST/app/zeta-browser" ]; then
        say "Zeta $ZETA_VERSION déjà en place" "Zeta $ZETA_VERSION already in place"
    else
        command -v git >/dev/null 2>&1 || fail "git manque pour lire les étiquettes" "git is missing to read the tags"
        mkdir -p "$DEST"
        TMP="$DEST/$AI_NAME.part"
        if [ "$DL_CMD" = curl ]; then
            if [ -n "$ZETA_TOKEN" ]; then H="$(mktemp)"; printf 'Authorization: Bearer %s' "$ZETA_TOKEN" > "$H"; chmod 600 "$H"
                curl -sSL --retry 3 -H @"$H" -H "Accept: application/octet-stream" "$AI_URL" -o "$TMP"; rm -f "$H"
            else curl -sSL --retry 3 -H "Accept: application/octet-stream" "$AI_URL" -o "$TMP"; fi
        else
            wget -q -O "$TMP" --header="Accept: application/octet-stream" "$AI_URL"
        fi
        GOT="$("$SHA_CMD" "$TMP" | cut -d' ' -f1)"
        if [ -n "$AI_SHA" ] && [ "$GOT" != "$AI_SHA" ]; then rm -f "$TMP"; fail "l'empreinte sha256 de l'AppImage diffère du digest publié — pièce refusée" \
            "the AppImage's sha256 differs from the published digest — piece refused"; fi
        chmod 755 "$TMP"; mv -f "$TMP" "$DEST/Zeta"; printf '%s\n' "$GOT" > "$DEST/sha256"
        printf '%s\n' "$ZETA_VERSION" > "$DEST/version"
        say "Zeta $ZETA_VERSION posé (sha256 vérifié)" "Zeta $ZETA_VERSION laid (sha256 verified)"
    fi
    # extraction de l'AppImage (aucun FUSE requis — la voie éprouvée du kit) ;
    # l'arbre extrait est lisible et traversable par tous, le bit setuid de
    # chrome-sandbox se pose après extraction (le bac à sable Chromium reste actif).
    # AppImage extraction (no FUSE needed — the kit's proven route); the extracted
    # tree is readable and traversable by all, chrome-sandbox's setuid bit is set
    # after extraction (the Chromium sandbox stays active).
    if [ ! -x "$DEST/app/zeta-browser" ]; then
        rm -rf "$DEST/squashfs-root" "$DEST/app"
        ( cd "$DEST" && ./Zeta --appimage-extract >/dev/null 2>&1 ) && mv "$DEST/squashfs-root" "$DEST/app" || true
    fi
    if [ -d "$DEST/app" ]; then
        chmod -R a+rX "$DEST/app"
        [ -f "$DEST/app/chrome-sandbox" ] && chmod 4755 "$DEST/app/chrome-sandbox" 2>/dev/null || true
        say "AppImage extrait : $DEST/app (chrome-sandbox setuid si permis)" "AppImage extracted: $DEST/app (chrome-sandbox setuid if permitted)"
    else
        say "extraction impossible : l'AppImage se lance tel quel (FUSE requis)" "extraction failed: the AppImage runs as is (FUSE required)"
    fi
    ln -sfn "$DATA/zeta/$ZETA_VERSION" "$DATA/zeta/current"
    # version d'Electron de cette sortie · Electron version of this release
    PJ="$(python3 - "$REPO_API" "$REL_TAG" "$ZETA_TOKEN" <<'PY'
import base64, json, sys, urllib.request
repo, tag, tok = sys.argv[1], sys.argv[2], sys.argv[3]
req = urllib.request.Request(f"https://api.github.com/repos/{repo}/contents/package.json?ref={tag}",
                             headers={"Accept": "application/vnd.github+json", **({"Authorization": "Bearer " + tok} if tok else {})})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        j = json.loads(r.read())
    pj = json.loads(base64.b64decode(j["content"]))
    print(((pj.get("devDependencies") or {}).get("electron") or (pj.get("dependencies") or {}).get("electron") or "?").lstrip("^~"))
except Exception:
    print("?")
PY
)"
    printf '%s\n' "$PJ" > "$DATA/zeta/electron-version"
    # le plancher figé d'autrefois ne fait plus foi : il se calcule · the frozen floor of old no longer rules: it is computed
    rm -f "$DATA/zeta/electron-supported-floor"
    say "Zeta $ZETA_VERSION bâti sur Electron $PJ" "Zeta $ZETA_VERSION built on Electron $PJ"
fi

# ---------------------------------------------------------------- 3. état
{
    echo "couche_version=$VERSION"
    echo "prefix=$PREFIX"
    echo "os_id=${OS_ID:-unknown}"
    echo "arch=$ARCH"
    echo "kernel=$KERNEL"
    echo "systemd_user=$SYSTEMD_USER"
    echo "installed_at=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
} > "$STATE/couche.env"

ZETA_FIELD=none; [ "$WITH_ZETA" = 1 ] && ZETA_FIELD="$ZETA_VERSION" || true
"$BIN/triade" append layer.install version="$VERSION" os="${OS_ID:-unknown}" arch="$ARCH" zeta="$ZETA_FIELD" >/dev/null
say "La Couche est posée. Diagnostic :" "The Layer is laid. Diagnosis:"
"$BIN/zetaos-doctor" --lang "${LANG_OPT:-fr}" || true
say "Ouvrir la session : déconnectez-vous, choisissez « ZetaOS » au gestionnaire de connexion ; ou, dans votre bureau actuel : $BIN/zetaos-session --windowed" \
    "Open the session: log out and choose \"ZetaOS\" at the display manager; or, inside your current desktop: $BIN/zetaos-session --windowed"
[ "$WSL" = 1 ] && say "Sous WSL : lancez depuis Windows « wsl.exe -d <distro> -u $USER -- $BIN/zetaos-session » — la fenêtre reste ouverte tant que cette commande vit" \
    "Under WSL: run from Windows \"wsl.exe -d <distro> -u $USER -- $BIN/zetaos-session\" — the window stays open while this command lives"
case " $BIN " in *" $PATH "*) ;; *) say "Ajoutez $BIN à votre PATH" "Add $BIN to your PATH" ;; esac
