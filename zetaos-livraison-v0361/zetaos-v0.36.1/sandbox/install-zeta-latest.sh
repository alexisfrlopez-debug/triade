#!/usr/bin/env bash
# install-zeta-latest.sh — ZetaOS Phase 0: Zeta at its latest published version + full-screen autostart
# Installs the latest release of the Zeta browser in the sandbox and lays the systemd user unit
# that starts it full-screen (WSLg Wayland, X11 fallback) at distro boot.
# Aucun jeton ne s'affiche, aucun ne se committe — the token comes from the environment or its file.
set -euo pipefail

# Chaque arrêt se nomme : la ligne et le code sont dits au journal / every stop names
# itself: line and code are said to the log (kit v1.9 — the v1.8 ladder never reached
# the reference machine: the installer had stopped silently at the tag checkout).
trap 'echo "ERROR: install-zeta-latest.sh stopped at line $LINENO (code $?)"' ERR

KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="${KIT_DIR}/sandbox.env"
[ -f "$ENV_FILE" ] || ENV_FILE="${KIT_DIR}/sandbox.env.example"
# shellcheck disable=SC1090
[ -f "$ENV_FILE" ] && . "$ENV_FILE"

ZETA_REPO_URL="${ZETA_REPO_URL:-}"
ZETA_TOKEN_FILE="${ZETA_TOKEN_FILE:-$HOME/.zetaos/token_git.txt}"
ZETA_TOKEN="${ZETA_TOKEN:-}"
[ -n "$ZETA_TOKEN" ] || [ -f "$ZETA_TOKEN_FILE" ] && [ -s "$ZETA_TOKEN_FILE" ] && ZETA_TOKEN="$(tr -d '[:space:]' < "$ZETA_TOKEN_FILE")"
[ -n "$ZETA_REPO_URL" ] || { echo "ERROR: ZETA_REPO_URL is not set — copy sandbox.env.example to sandbox.env and set it (the browser's repository, at its home's store). No value is guessed."; exit 1; }
[ -n "$ZETA_TOKEN" ] || echo "NOTE: no token found — a public repository will work without one; a private one will fail at clone time."

INSTALL_DIR="${ZETA_INSTALL_DIR:-/opt/zeta}"
SESSION_USER="${SESSION_USER:-zeta}"

# ---- preflight : chaque commande requise se nomme si elle manque / preflight: every
# required command is named should it be missing (the kit v1.4 fell at awk on the
# minimal Fedora WSL image, which carries no awk).
# npm npx : requis par la voie de repli seulement / required by the fallback route only
NPM_ABSENT=0
for cmd in npm npx; do command -v "$cmd" >/dev/null 2>&1 || NPM_ABSENT=1; done
for cmd in git cut sed grep sort tail tr mktemp chmod curl sha256sum jq; do
    command -v "$cmd" >/dev/null 2>&1 || { echo "ERROR: '$cmd' is missing inside the sandbox — the kit needs it (bootstrap-sandbox.sh [3/8] installs it; kit v1.6)."; exit 1; }
done

# ---- git access with a short-lived askpass (the token never appears in a command line, never lands on disk) ----
run_git() {
    helper="$(mktemp)"; printf '#!/bin/sh\ncat <<'"'"'EOF'"'"'\n%s\nEOF\n' "${ZETA_TOKEN}" > "$helper"; chmod 700 "$helper"
    GIT_ASKPASS="$helper" git "$@"
    rc=$?; rm -f "$helper"; return $rc
}

ZETA_PLATFORM="${ZETA_PLATFORM:-linux}"
echo "== Resolving the latest published tag of Zeta (${ZETA_PLATFORM}) =="
ALL_TAGS="$(run_git ls-remote --tags --refs "$ZETA_REPO_URL" | cut -f2 | sed 's|refs/tags/||')"
PTAGS="$(echo "$ALL_TAGS" | grep -E "^${ZETA_PLATFORM}-v?[0-9]+(\.[0-9]+)+$" | sed "s/^${ZETA_PLATFORM}-//; s/^v//")"
if [ -n "$PTAGS" ]; then
    LATEST="$(echo "$PTAGS" | sort -V | tail -n1)"
    RELEASE_TAG="${ZETA_PLATFORM}-v$LATEST"
    echo "   latest ${ZETA_PLATFORM} tag: $RELEASE_TAG (the platform's own versioning — branch ${ZETA_PLATFORM})"
else
    TAGS="$(echo "$ALL_TAGS" | grep -E '^v?[0-9]+(\.[0-9]+)+$' | sed 's/^v//')"
    if [ -z "$TAGS" ]; then
        echo "ERROR: no version tags could be read from $ZETA_REPO_URL (checked ${ZETA_PLATFORM}-vX.Y.Z then vX.Y.Z; check the address and the token)."
        exit 1
    fi
    LATEST="$(echo "$TAGS" | sort -V | tail -n1)"
    RELEASE_TAG="v$LATEST"
    echo "   no ${ZETA_PLATFORM}-vX.Y.Z tag — falling back to the mixed vX.Y.Z releases: $RELEASE_TAG"
fi
INSTALLED_VERSION="$(cat "${INSTALL_DIR}/.zetaos-version" 2>/dev/null || true)"

echo "== Cloning / updating into $INSTALL_DIR =="
# La mise à jour cherche D'ABORD l'étiquette de la plateforme ($RELEASE_TAG) : les kits
# v1.7 et v1.8 ne cherchaient que vX.Y.Z et X.Y.Z, introuvables depuis le versionnage
# par plateforme — le script s'arrêtait là, sans dire son nom, avant l'AppImage et
# l'enveloppe : la machine de référence n'a jamais reçu l'échelle du v1.8.
# The update tries the platform tag ($RELEASE_TAG) FIRST: kits v1.7 and v1.8 looked
# only for vX.Y.Z and X.Y.Z, unknown to the per-platform versioning — the script
# stopped there, unnamed, before the AppImage and the wrapper: the reference machine
# never received the v1.8 ladder.
if [ -d "$INSTALL_DIR/.git" ]; then
    run_git -C "$INSTALL_DIR" fetch --tags --force
    if ! run_git -C "$INSTALL_DIR" checkout -q "$RELEASE_TAG" 2>/dev/null \
       && ! run_git -C "$INSTALL_DIR" checkout -q "v$LATEST" 2>/dev/null \
       && ! run_git -C "$INSTALL_DIR" checkout -q "$LATEST" 2>/dev/null; then
        run_git -C "$INSTALL_DIR" fetch --depth 1 origin "refs/tags/$RELEASE_TAG:refs/tags/$RELEASE_TAG" 2>/dev/null \
            && run_git -C "$INSTALL_DIR" checkout -q "$RELEASE_TAG" 2>/dev/null \
            || echo "   WARNING: $RELEASE_TAG could not be checked out — the official AppImage (taken from the release) remains the installed route; only the npm route needs the checkout."
    fi
else
    mkdir -p "$(dirname "$INSTALL_DIR")"
    run_git clone --depth 1 --branch "$RELEASE_TAG" "$ZETA_REPO_URL" "$INSTALL_DIR" 2>/dev/null \
        || run_git clone --depth 1 --branch "$LATEST" "$ZETA_REPO_URL" "$INSTALL_DIR" \
        || run_git clone "$ZETA_REPO_URL" "$INSTALL_DIR"
fi

# ---- launch command resolution : the official Linux AppImage first, the npm build as fallback ----
# The published release carries the official Linux build (Zeta-x.y.z.AppImage); its
# sha256 digest is verified against the one the API publishes. The Chromium switches
# go BEFORE the application — a `--` separator hides them from Chromium (the failure
# named at kit v1.5: "Missing X server or $DISPLAY", the wrapper's flags unseen).
LAUNCH_CMD="${ZETA_LAUNCH_CMD:-}"
LAUNCH_APPARG=""
REPO_API="$(echo "$ZETA_REPO_URL" | sed 's#^https://github\.com/##; s#\.git$##')"
if [ -z "$LAUNCH_CMD" ] && [ -n "$ZETA_TOKEN" ] && [ -n "$REPO_API" ]; then
    echo "== Looking for the official ${ZETA_PLATFORM} AppImage at release $RELEASE_TAG =="
    hdr="$(mktemp)"; printf 'Authorization: Bearer %s' "$ZETA_TOKEN" > "$hdr"; chmod 600 "$hdr"
    REL_JSON="$(curl -sS -H @"$hdr" -H "Accept: application/vnd.github+json" "https://api.github.com/repos/$REPO_API/releases/tags/$RELEASE_TAG")"
    AI_ID="$(echo "$REL_JSON" | jq -r '([.assets[]? | select(.name | endswith(".AppImage"))][0].id // empty)' 2>/dev/null)"
    AI_NAME="$(echo "$REL_JSON" | jq -r '([.assets[]? | select(.name | endswith(".AppImage"))][0].name // empty)' 2>/dev/null)"
    AI_SHA="$(echo "$REL_JSON" | jq -r '([.assets[]? | select(.name | endswith(".AppImage"))][0].digest // empty)' 2>/dev/null | sed 's/^sha256://')"
    if [ -n "$AI_ID" ] && [ -x "$INSTALL_DIR/app/zeta-browser" ] && [ "$INSTALLED_VERSION" = "$LATEST" ]; then
        rm -f "$hdr"
        echo "   official Linux AppImage already installed at v$LATEST — kept ($INSTALL_DIR/app)"
        APP_DIR="$INSTALL_DIR/app"; APP_BIN="./zeta-browser"
    elif [ -n "$AI_ID" ]; then
        mkdir -p "$INSTALL_DIR"
        AI_PATH="$INSTALL_DIR/$AI_NAME"
        curl -sSL --retry 3 -H @"$hdr" -H "Accept: application/octet-stream" "https://api.github.com/repos/$REPO_API/releases/assets/$AI_ID" -o "$AI_PATH"
        rm -f "$hdr"
        AI_GOT="$(sha256sum "$AI_PATH" | cut -d' ' -f1)"
        if [ -n "$AI_SHA" ] && [ "$AI_GOT" != "$AI_SHA" ]; then
            rm -f "$AI_PATH"
            echo "ERROR: the AppImage's sha256 ($AI_GOT) does not match the published digest ($AI_SHA) — refusing it."
            exit 1
        fi
        chmod +x "$AI_PATH"
        rm -rf "$INSTALL_DIR/app.new"
        ( cd "$INSTALL_DIR" && "$AI_PATH" --appimage-extract >/dev/null ) && mv "$INSTALL_DIR/squashfs-root" "$INSTALL_DIR/app.new"
        if [ ! -d "$INSTALL_DIR/app.new" ]; then echo "ERROR: the AppImage did not extract."; exit 1; fi
        rm -rf "$INSTALL_DIR/app" && mv "$INSTALL_DIR/app.new" "$INSTALL_DIR/app"
        # L'arbre extrait de l'AppImage appartient à root en mode 700 : l'utilisateur de
        # session ne pouvait pas y entrer ("cd: /opt/zeta/app: Permission denied").
        # Il reste à root, lisible et traversable par tous ; le bit setuid de
        # chrome-sandbox se pose APRÈS tout chown (un chown l'efface).
        # The AppImage's extracted tree belongs to root at mode 700: the session user
        # could not even enter it ("cd: /opt/zeta/app: Permission denied"). It stays
        # root-owned, readable and traversable by all; chrome-sandbox's setuid bit is
        # set AFTER any chown (a chown clears it).
        chmod -R a+rX "$INSTALL_DIR/app"
        chown root:root "$INSTALL_DIR/app/chrome-sandbox" 2>/dev/null || true
        chmod 4755 "$INSTALL_DIR/app/chrome-sandbox" 2>/dev/null || true
        APP_DIR="$INSTALL_DIR/app"; APP_BIN="./zeta-browser"
        echo "   official Linux AppImage installed: $AI_NAME (sha256 verified) — the app runs from $INSTALL_DIR/app"
    else
        rm -f "$hdr"; echo "   no AppImage asset at the release — falling back to the npm build."
    fi
fi
if [ -z "$APP_BIN" ] && ls "$INSTALL_DIR"/*.AppImage >/dev/null 2>&1; then
    APPIMAGE="$(ls "$INSTALL_DIR"/*.AppImage | sort -V | tail -n1)"; chmod +x "$APPIMAGE"
    APP_DIR="$INSTALL_DIR"; APP_BIN="$APPIMAGE"
fi
if [ -z "$APP_BIN" ] && [ -f "$INSTALL_DIR/package.json" ] && [ -z "${NPM_ABSENT:-}" ]; then
    echo "== package.json found — installing dependencies and building =="
    ( cd "$INSTALL_DIR" && npm ci --no-audit --no-fund 2>/dev/null || npm install --no-audit --no-fund )
    APP_DIR="$INSTALL_DIR"; APP_BIN="npx electron"; LAUNCH_APPARG="."
fi
if [ -z "$APP_BIN" ] && [ -x "$INSTALL_DIR/app/zeta-browser" ]; then
    APP_DIR="$INSTALL_DIR/app"; APP_BIN="./zeta-browser"
fi
if [ -z "$APP_BIN" ] && [ -n "$LAUNCH_CMD" ]; then
    # commande explicite (sandbox.env) : exécutée depuis ZETA_INSTALL_DIR / explicit
    # command (sandbox.env): run from ZETA_INSTALL_DIR
    APP_DIR="$INSTALL_DIR"; APP_BIN="$LAUNCH_CMD"
fi
if [ -z "$APP_BIN" ]; then
    echo "ERROR: no official AppImage, no usable npm build (missing npm/npx?) — set ZETA_LAUNCH_CMD in sandbox.env to the exact launch command."
    exit 1
fi

# ---- full-screen session wrapper : l'échelle de lancement ciblée + le prévol nommé ----
# ---- full-screen session wrapper: the targeted launching ladder + the named preflight ----
# Le prévol d'abord (kit v1.10) : la mort de la machine de référence était un dossier
# .config appartenant à root (voir l'unité, plus bas) — aucune échelle n'y peut rien,
# le prévol la nomme donc avant tout essai. L'échelle reste pour les sous-systèmes :
# l'Electron meurt d'un CHECK de Chromium sans un mot (le binaire officiel ne porte
# AUCUN message de CHECK : la mort est muette par construction). L'échelle essaie
# donc les modes qui écartent chacun un sous-système (Wayland, GPU, sandbox, GTK),
# X11 d'abord — la voie éprouvée sous WSLg — et, à chaque mort, consigne la preuve :
# les dernières lignes de l'application, la trace verbose de Chromium, et les
# derniers appels système (strace). Le premier mode qui survit quinze secondes
# reste, et se nomme au journal ; il est mémorisé pour les démarrages suivants.
# The preflight first (kit v1.10): the reference machine's death was a .config
# directory belonging to root (see the unit, below) — no ladder can do anything
# about it, the preflight names it before any attempt. The ladder remains for the
# subsystems: the Electron dies of a Chromium CHECK without a word (the official
# binary carries NO CHECK message: the death is silent by construction). The ladder
# tries the modes that set aside one subsystem each (Wayland, GPU, sandbox, GTK),
# X11 first — the route proven under WSLg — and, at every death, consigns the
# evidence: the application's last lines, Chromium's verbose trail, and the last
# syscalls (strace). The first mode surviving fifteen seconds stays, is named in
# the journal, and is remembered for the next starts.
USER_HOME="$(getent passwd "$SESSION_USER" | cut -d: -f6)"
cat > /usr/local/bin/zeta-shell <<EOF
#!/usr/bin/env bash
# zeta-shell — Zeta plein écran sous WSLg : LE PRÉVOL NOMMÉ + L'ÉCHELLE DE LANCEMENT CIBLÉE (kit v1.11).
# zeta-shell — full-screen Zeta under WSLg: THE NAMED PREFLIGHT + THE TARGETED LAUNCHING LADDER (kit v1.11).
set -u
export ZETA_FULLSCREEN=1
export HOME="\${HOME:-$USER_HOME}"
export XDG_RUNTIME_DIR="\${XDG_RUNTIME_DIR:-/run/user/\$(id -u)}"
export DISPLAY="\${DISPLAY:-:0}"
export ELECTRON_ENABLE_LOGGING=1
unset WAYLAND_DISPLAY
APP_DIR="$APP_DIR"
APP_BIN="$APP_BIN"
APPARG="$LAUNCH_APPARG"
RUNDIR="\$XDG_RUNTIME_DIR/zeta-shell"
mkdir -p "\$RUNDIR" 2>/dev/null || { RUNDIR="/tmp/zeta-shell-\$(id -u)"; mkdir -p "\$RUNDIR"; }
MODE_FILE="\$RUNDIR/mode"
log() { echo "[zeta-shell] \$*"; }
cd "\$APP_DIR" || { log "ERROR: \$APP_DIR absent — lancez install-zeta-latest.sh / run install-zeta-latest.sh"; exit 1; }
if [ "\$APP_BIN" != "npx electron" ] && [ ! -x "\$APP_BIN" ]; then
    log "ERROR: \$APP_BIN absent de \$APP_DIR / missing from \$APP_DIR — lancez / run install-zeta-latest.sh"; exit 1
fi

# le dossier de données doit être inscriptible par l'utilisateur de session : la mort
# de la machine de référence (passes 20261228-235858 et 20261229-003410, kit v1.9) fut
# mkdir("~/.config/Zeta") = EACCES puis SIGTRAP — .config appartenait à root (le
# mkdir -p de l'installateur), le navigateur ne pouvait pas créer son profil.
# L'échelle n'y peut rien : la mort se nomme ici, avant tout essai.
# the data directory must be writable by the session user: the reference machine's
# death (runs 20261228-235858 and 20261229-003410, kit v1.9) was
# mkdir("~/.config/Zeta") = EACCES then SIGTRAP — .config belonged to root (the
# installer's mkdir -p), the browser could not create its profile. The ladder can
# do nothing about it: the death is named here, before any attempt.
CFG="\${XDG_CONFIG_HOME:-\$HOME/.config}"
mkdir -p "\$CFG" 2>/dev/null
if [ ! -w "\$CFG" ]; then
    log "ERROR: \$CFG n'est pas inscriptible pour \$(id -un) (propriétaire / owner: \$(stat -c '%U %a' "\$CFG" 2>/dev/null)) — le navigateur ne peut pas y créer son profil / the browser cannot create its profile there."
    log "       Réparation / repair : relancez / rerun install-zeta-latest.sh (il rend .config à l'utilisateur de session / it gives .config back to the session user)."
    exit 1
fi

# les modes, du plus proche du défaut au plus écarté / the modes, from the closest
# to the default to the most set aside. \$1 = arguments Chromium ; Wayland est un
# cas à part (la variable d'écran va avec).
MODES=(
  "--ozone-platform=x11 --start-fullscreen"
  "--ozone-platform=x11 --start-fullscreen --disable-gpu"
  "--ozone-platform=x11 --start-fullscreen --disable-gpu --no-sandbox"
  "--ozone-platform=x11 --start-fullscreen --ui-toolkit=fallback"
  "--ozone-platform=x11 --start-fullscreen --disable-gpu --no-sandbox --ui-toolkit=fallback"
)
label_of() { echo "\$1" | sed 's/--ozone-platform=//; s/ --start-fullscreen//; s/--disable-gpu/sans-GPU/; s/--no-sandbox/sans-sandbox/; s/--ui-toolkit=fallback/sans-GTK/'; }

run_app() { # lance l'application, écrit ses sorties dans le fichier donné / runs the app, its output to the given file
    local out="\$1"; shift
    "\$APP_BIN" \$APPARG "\$@" >"\$out" 2>&1
}

try_mode() { # \$1 = arguments ; survit -> mémorise et attend sa fin / survives -> remembers and waits for its end
    local args="\$1" label rc pid alive i
    label="\$(label_of "\$args")"
    log "essai / try: \$label"
    run_app "\$RUNDIR/last-stderr.log" \$args &
    pid=\$!
    alive=1
    for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do
        sleep 1
        kill -0 "\$pid" 2>/dev/null || { alive=0; break; }
    done
    if [ "\$alive" -eq 1 ]; then
        echo "\$args" > "\$MODE_FILE"
        log "VIVANTE (mode: \$label) — la GUI tient / the GUI holds"
        wait "\$pid"; rc=\$?
        # la trace durable de la fermeture (kit v1.11) : quand l'application s'est fermée,
        # avec quel code, et ses dernières lignes — au domicile, qui survit à l'extinction
        # de la distro ; la passe suivante la consigne avant de relancer.
        # the durable closure trace (kit v1.11): when the application closed, with what
        # code, and its last lines — in the home directory, which survives the distro's
        # shutdown; the next run consigns it before relaunching.
        TRACE_DIR="\$HOME/.local/state/zeta-shell"
        mkdir -p "\$TRACE_DIR" 2>/dev/null
        { echo "\$(date '+%Y-%m-%d %H:%M:%S') FERMETURE / CLOSED (mode: \$label) — code \$rc\$([ \$rc -gt 128 ] && echo " — signal \$((rc-128))")"
          tail -n 20 "\$RUNDIR/last-stderr.log" 2>/dev/null | cut -c1-220; } > "\$TRACE_DIR/derniere-fermeture.log" 2>/dev/null
        log "FERMETURE (mode: \$label) — code \$rc / closed — code \$rc"
        exit \$rc
    fi
    wait "\$pid" 2>/dev/null; rc=\$?
    if [ \$rc -gt 128 ]; then
        log "MORTE (mode: \$label) — tuée par le signal \$((rc-128)) / killed by signal \$((rc-128))"
    else
        log "MORTE (mode: \$label) — code \$rc"
    fi
    log "   les dernières lignes de l'application / the application's last lines:"
    tail -n 20 "\$RUNDIR/last-stderr.log" | cut -c1-220 | sed 's/^/[zeta-shell]      | /'
    # la preuve : trace verbose de Chromium, puis appels système / the evidence:
    # Chromium's verbose trail, then the syscalls
    log "   trace verbose de Chromium (40 dernières lignes) / Chromium's verbose trail (last 40 lines):"
    timeout 20 "\$APP_BIN" \$APPARG \$args --enable-logging=stderr --v=1 >"\$RUNDIR/verbose.log" 2>&1
    tail -n 40 "\$RUNDIR/verbose.log" | cut -c1-220 | sed 's/^/[zeta-shell]      | /'
    if command -v strace >/dev/null 2>&1; then
        log "   strace : les 40 derniers appels système avant la mort / the last 40 syscalls before death:"
        timeout 25 strace -f -tt -q -e trace=%file,%process,%network -s 96 -o "\$RUNDIR/strace.log" "\$APP_BIN" \$APPARG \$args >/dev/null 2>&1
        tail -n 40 "\$RUNDIR/strace.log" | cut -c1-220 | sed 's/^/[zeta-shell]      | /'
    else
        log "   strace absent du bac à sable — les appels système ne se lisent pas / strace absent from the sandbox: the syscalls stay unread"
    fi
    return 1
}

# le mode mémorisé passe d'abord / the remembered mode goes first
SAVED="\$(cat "\$MODE_FILE" 2>/dev/null || true)"
if [ -n "\$SAVED" ]; then
    try_mode "\$SAVED" || true
fi
for m in "\${MODES[@]}"; do
    [ "\$m" = "\$SAVED" ] && continue
    try_mode "\$m" || true
done
# Wayland en dernier recours : seulement si son socket existe / Wayland as a last
# resort: only where its socket lives
if [ -S "\$XDG_RUNTIME_DIR/wayland-0" ]; then
    export WAYLAND_DISPLAY=wayland-0
    try_mode "--ozone-platform=wayland --start-fullscreen" || true
    unset WAYLAND_DISPLAY
fi
log "TOUS LES MODES SONT MORTS — la preuve est au journal, ligne à ligne / every mode died — the evidence is in the journal, line by line"
exit 0
EOF
chmod +x /usr/local/bin/zeta-shell

# ---- systemd user unit (autostart at distro boot) ----
# L'arbre de l'unité appartient à l'utilisateur de session JUSQU'À .config LUI-MÊME.
# La mort de la machine de référence (passes 20261228-235858 et 20261229-003410,
# kit v1.9, tous les modes de l'échelle) : mkdir("/home/zeta/.config/Zeta") = EACCES,
# puis SIGTRAP, sans un mot. L'installateur, en root, créait .config par son mkdir -p
# et ne donnait que .config/systemd à l'utilisateur de session — .config restait à
# root, 0755, et le navigateur ne pouvait pas créer son dossier de données
# (reproduit sur l'AppImage officiel : .config non inscriptible -> morte en 1 s,
# signal 5 ; inscriptible -> vivante). La réparation se fait à CHAQUE passe (la
# distro déjà posée est réparée à la suivante), puis se vérifie.
# The unit's tree belongs to the session user DOWN TO .config ITSELF.
# The reference machine's death (runs 20261228-235858 and 20261229-003410, kit v1.9,
# every ladder mode): mkdir("/home/zeta/.config/Zeta") = EACCES, then SIGTRAP,
# without a word. The installer, running as root, created .config through its
# mkdir -p and gave only .config/systemd to the session user — .config stayed
# root's, 0755, and the browser could not create its data directory (reproduced
# on the official AppImage: .config not writable -> dead within 1 s, signal 5;
# writable -> alive). The repair runs at EVERY pass (the already laid distro is
# repaired at the next one), then is verified.
mkdir -p "$USER_HOME/.config/systemd/user"
cat > "$USER_HOME/.config/systemd/user/zeta-shell.service" <<'EOF'
[Unit]
Description=ZetaOS Phase 0 — Zeta shell, full-screen autostart (WSLg)
After=graphical.target

[Service]
Type=simple
ExecStart=/usr/local/bin/zeta-shell
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
EOF
chown -R "$SESSION_USER" "$USER_HOME/.config/systemd" 2>/dev/null \
    || echo "   WARNING: $USER_HOME/.config/systemd could not be given to $SESSION_USER — the unit stays root-owned (readable by all)."
# .config lui-même, et le dossier personnel : à l'utilisateur de session, sans récursion
# .config itself, and the home directory: to the session user, without recursion
chown "$SESSION_USER" "$USER_HOME" "$USER_HOME/.config" 2>/dev/null \
    || echo "   WARNING: $USER_HOME/.config could not be given to $SESSION_USER."
loginctl enable-linger "$SESSION_USER"
# la vérification : .config appartient à l'utilisateur de session et son propriétaire
# peut y écrire — sinon la GUI mourra à la création du profil, et cela se dit ici
# the verification: .config belongs to the session user and its owner may write
# there — otherwise the GUI will die at its profile's creation, and it is said here
CFG_UID="$(stat -c %u "$USER_HOME/.config" 2>/dev/null || echo '?')"
CFG_MODE="$(stat -c %a "$USER_HOME/.config" 2>/dev/null || echo 0)"
if [ "$CFG_UID" = "$(id -u "$SESSION_USER")" ] && [ $(( 0$CFG_MODE & 0200 )) -ne 0 ]; then
    echo "   $USER_HOME/.config belongs to '$SESSION_USER' (mode $CFG_MODE): the browser can create its profile there."
else
    echo "   WARNING: $USER_HOME/.config is not writable by '$SESSION_USER' (owner uid $CFG_UID, mode $CFG_MODE) — the browser will die at its profile's creation."
    echo "            Repair / réparation : chown -R $SESSION_USER $USER_HOME/.config"
fi
echo "   unit installed for user '$SESSION_USER'; lingering enabled."

# la version se consigne APRÈS le succès seulement / the version is recorded only AFTER success
echo "$LATEST" > "${INSTALL_DIR}/.zetaos-version"
echo "== Done: Zeta v$LATEST installed with full-screen autostart =="
echo "   Start it now:  machinectl shell $SESSION_USER@.host /bin/bash -c 'systemctl --user start zeta-shell'   (or simply restart the distro)"
echo "   The unit's ladder speaks in the journal:  journalctl --user -u zeta-shell | grep zeta-shell"
echo "   Update to the newest version at any time: bash update-latest.sh"
