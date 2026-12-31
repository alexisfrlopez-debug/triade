#!/usr/bin/env bash
# run-tests.sh — les épreuves de la Couche ZetaOS, sur la machine où elles tournent.
# Chaque épreuve se nomme ; un défaut se dit, ne se tait pas.
#
# run-tests.sh — the ZetaOS Layer's trials, on the machine where they run.
# Every trial is named; a defect is said, not silenced.
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COUCHE="$(dirname "$HERE")"
T="$(mktemp -d /tmp/zetaos-couche-tests-XXXXXX)"
PREFIX="$T/prefix"
PASS=0; FAIL=0
ok()   { PASS=$((PASS + 1)); echo "[OK ] $1"; }
ko()   { FAIL=$((FAIL + 1)); echo "[KO ] $1"; }
check() { if [ "$2" = "$3" ]; then ok "$1 ($2)"; else ko "$1 (got '$2', expected '$3')"; fi; }

# ---- 1. installation sans le navigateur · installation without the browser
"$COUCHE/installer.sh" --prefix "$PREFIX" --sysconf "$T/sysconf" --without-zeta --lang fr --allow-ephemeral > "$T/install.log" 2>&1; IRC=$?
check "installer.sh se termine (code)" "$IRC" "0"
[ "$IRC" = 0 ] || { echo "--- install.log (fin · tail) ---"; tail -n 12 "$T/install.log"; }   # la cause se lit dans le journal téléversé · the cause is read in the uploaded log
# ---- le domicile durable : sans --allow-ephemeral, un préfixe éphémère se refuse (code 3), dit · the durable home: without --allow-ephemeral, an ephemeral prefix is refused (code 3), said
PE="$T/prefix-ephemeral"; mkdir -p "$PE"
OUT="$("$COUCHE/installer.sh" --prefix "$PE" --sysconf "$T/sysconf-eph" --without-zeta --lang fr 2>&1)"; CODE=$?
check "installeur sous un chemin éphémère sans --allow-ephemeral : refus (code 3) · installer under an ephemeral path without --allow-ephemeral: refusal (code 3)" "$CODE" "3"
echo "$OUT" | grep -q "éphémère" && ok "le refus nomme le chemin éphémère et le geste · the refusal names the ephemeral path and the gesture" || ko "refus muet · silent refusal"
# ---- la console d'audit : ABSENTE par défaut — le cœur, la CLI et le MCP s'en passent (mode dégradé = mode ordinaire) · the audit console: ABSENT by default — the core, the CLI and the MCP do without it (degraded mode = ordinary mode)
[ ! -e "$PREFIX/bin/zeta-console" ] && ok "sans --with-console, la console n'est pas posée · without --with-console, the console is not laid" || ko "la console posée par défaut · the console laid by default"
"$PREFIX/bin/zetaos-doctor" --json | grep -q '"console":"absent"' && ok "le diagnostic dit la console absente · the diagnosis says the console is absent" || ko "le diagnostic ne dit pas la console · the diagnosis does not tell the console"
# ---- la console posée à la demande : lecture seule, sans clé, aucune autorité, domicile intact · the console laid on request: read-only, keyless, no authority, home untouched
PC="$T/prefix-console"; mkdir -p "$PC"
"$COUCHE/installer.sh" --prefix "$PC" --sysconf "$T/sysconf-console" --without-zeta --with-console --lang fr --allow-ephemeral > "$T/install-console.log" 2>&1
check "installeur --with-console se termine (code)" "$?" "0"
[ -x "$PC/bin/zeta-console" ] && ok "--with-console pose la console · --with-console lays the console" || ko "la console manque après --with-console · the console is missing after --with-console"
"$PC/bin/zetaos-doctor" --json | grep -q '"console":"present"' && ok "le diagnostic dit la console présente, optionnelle et sans clé · the diagnosis says the console present, optional and keyless" || ko "le diagnostic ne dit pas la console présente · the diagnosis does not tell the console present"
CH="$T/console-home"; "$PC/bin/triade" --home "$CH" init --allow-ephemeral --kek file >/dev/null 2>&1; "$PC/bin/triade" --home "$CH" append demo a=1 >/dev/null 2>&1
BEFORE="$(find "$CH" -type f -exec sha256sum {} + | sort)"
OUT="$("$PC/bin/zeta-console" --home "$CH" --out "$T/console-data.js" --no-open --lang fr 2>&1)"; CODE=$?
check "zeta-console rend ses données (code 0)" "$CODE" "0"
grep -q "LECTURE SEULE" "$T/console-data.js" && grep -q '"ok": true' "$T/console-data.js" && ok "la console porte son bandeau et le verdict du cœur · the console carries its banner and the core's verdict" || ko "bandeau ou verdict manquant · banner or verdict missing"
AFTER="$(find "$CH" -type f -exec sha256sum {} + | sort)"
[ "$BEFORE" = "$AFTER" ] && ok "la console laisse le domicile octet pour octet intact · the console leaves the home byte for byte untouched" || ko "la console a modifié le domicile · the console modified the home"
grep -qi "identity.seed\|kek.bin\|\.wrapped" "$T/console-data.js" && ko "la console rend du matériel de clé · the console renders key material" || ok "aucun matériel de clé dans les données de la console · no key material in the console's data"
grep -q '"session.key.destroyed"\|erasure_certificates' "$T/console-data.js" && ok "la console porte la table des certificats d'effacement (vide ici) · the console carries the erasure-certificate table (empty here)" || ko "pas de table d'effacement · no erasure table"
for f in triade zetaos-session zetaos-confine zetaos-focus zetaos-doctor zetaos-triade-anchor zetaos-sync; do
    [ -x "$PREFIX/bin/$f" ] && ok "outil posé · tool laid: $f" || ko "outil manquant · tool missing: $f"
done
[ -f "$PREFIX/share/xsessions/zetaos.desktop" ] && ok "session X11 déclarée · X11 session declared" || ko "session X11 absente · X11 session absent"
[ -f "$PREFIX/share/wayland-sessions/zetaos.desktop" ] && ok "session Wayland déclarée · Wayland session declared" || ko "session Wayland absente · Wayland session absent"
grep -q "^Name=ZetaOS$" "$PREFIX/share/xsessions/zetaos.desktop" && ok "fichier .desktop valide · valid .desktop" || ko ".desktop invalide · invalid .desktop"

# ---- 2. le cœur par l'enveloppe de la Couche · the core through the Layer's wrapper
"$PREFIX/bin/triade" append test.gesture name=one >/dev/null && ok "triade append (via l'enveloppe) · triade append (through the wrapper)" || ko "triade append"
"$PREFIX/bin/triade" verify >/dev/null && ok "triade verify" || ko "triade verify"
grep -q '"test.gesture"' "$PREFIX"/share/zetaos/triade/journal/seg-00000001.jl && ok "l'entrée vit au journal de la Couche · the entry lives in the Layer's journal" || ko "entrée absente du journal · entry absent from the journal"

# ---- 3. la session sous écran X factice, avec un programme de remplacement · the session under a virtual X screen with a stand-in program
XVFB_PID=""
if command -v Xvfb >/dev/null 2>&1; then
    export DISPLAY=":97"
    Xvfb "$DISPLAY" -screen 0 1280x800x24 >/dev/null 2>&1 &
    XVFB_PID=$!
    sleep 1
fi
if [ -n "$XVFB_PID" ]; then
    START_SEQ="$("$PREFIX/bin/triade" verify | python3 -c 'import json,sys; print(json.load(sys.stdin)["head_seq"])')"
    mkdir -p "$T/home"
    env HOME="$T/home" ZETAOS_LANG=fr "$PREFIX/bin/zetaos-session" --app "sleep 20" > "$T/session.log" 2>&1
    CODE=$?
    grep -q "bureau vivant (mode x11)" "$T/session.log" && ok "la session vit en x11 sous Xvfb · the session lives in x11 under Xvfb" || ko "la session n'a pas vécu · the session did not live: $(tail -n 3 "$T/session.log")"
    check "code de sortie du programme de remplacement rapporté · stand-in exit code reported" "$CODE" "0"
    check "mode mémorisé · mode remembered" "$(cat "$PREFIX/state/zetaos/session.mode" 2>/dev/null)" "x11"
    [ -f "$T/home/ZetaOS-ancres/anchor.json" ] && ok "ancre écrite à l'ouverture, HORS de l'arbre de la Couche · anchor written at start, OUTSIDE the Layer's tree" || ko "ancre absente hors de la Couche · anchor absent outside the Layer: $(ls "$T/home/ZetaOS-ancres" 2>&1)"
    [ ! -f "$PREFIX/state/zetaos/anchor.json" ] && ok "aucune ancre dans l'arbre de la Couche · no anchor inside the Layer's tree" || ko "une ancre vit encore dans l'arbre de la Couche · an anchor still lives inside the Layer's tree"
    grep -q '"sandbox":"on"' "$PREFIX"/share/zetaos/triade/journal/seg-*.jl && ok "l'ouverture consigne l'état du bac à sable du shell (on) · the opening records the shell's sandbox state (on)" || ko "l'état du bac à sable n'est pas consigné · the sandbox state is not recorded"
    grep -q 'ALLOW_UNSANDBOXED" = 1' "$PREFIX/bin/zetaos-session" && ok "le mode sans bac à sable n'existe que derrière le fichier posé à la main · the sandbox-less mode exists only behind the hand-laid file" || ko "le mode sans bac à sable n'est pas gardé · the sandbox-less mode is not guarded"
    grep -q 'TRIADE_FORCE_PURE' "$PREFIX"/lib/zetaos/triade/triade/*.py 2>/dev/null && ko "un réglage de sécurité vient encore de l'environnement · a security setting still comes from the environment" || ok "aucun réglage de sécurité par l'environnement (TRIADE_FORCE_PURE retiré) · no security setting through the environment (TRIADE_FORCE_PURE removed)"
    END_SEQ="$("$PREFIX/bin/triade" verify | python3 -c 'import json,sys; print(json.load(sys.stdin)["head_seq"])')"
    check "session.start et session.stop consignés · session.start and session.stop recorded" "$((END_SEQ - START_SEQ))" "2"
    # un programme qui meurt : chaque mort se nomme, la session échoue · a dying program: every death is named, the session fails
    printf '#!/bin/sh\necho je-meurs\nexit 7\n' > "$T/dying.sh"; chmod 755 "$T/dying.sh"
    env HOME="$T/home" ZETAOS_LANG=fr "$PREFIX/bin/zetaos-session" --app "$T/dying.sh" > "$T/session-dying.log" 2>&1
    CODE=$?
    check "la session rapporte l'échec · the session reports the failure" "$CODE" "1"
    grep -q "je-meurs" "$PREFIX/state/zetaos/session/x11.log" && ok "la preuve de la mort est consignée · the death's evidence is recorded" || ko "preuve de mort absente · death evidence absent"
    grep -q "died (code 7)" "$PREFIX/state/zetaos/session.log" && ok "le code de la mort est nommé · the death's code is named" || ko "code de mort absent · death code absent"
    rm -f "$PREFIX/state/zetaos/session.mode"
else
    echo "[SAUT] Xvfb absent : la session n'est pas éprouvée · Xvfb absent: the session is not tried"
fi
[ -n "$XVFB_PID" ] && kill "$XVFB_PID" 2>/dev/null
unset DISPLAY

# ---- 4. le confinement : jamais le profil ni le domicile TRIADE · confinement: never the profile nor the TRIADE home
FAKEBWRAP="$T/fakebin/bwrap"; mkdir -p "$T/fakebin"
printf '#!/usr/bin/env bash\nprintf "%%s " "$@"; echo\n' > "$FAKEBWRAP"; chmod 755 "$FAKEBWRAP"
mkdir -p "$T/exchange"
CONFINE_ENV=(PATH="$T/fakebin:$PATH" ZETAOS_WINDOWS_EXCHANGE="$T/exchange")
OUT="$(env "${CONFINE_ENV[@]}" "$PREFIX/bin/zetaos-confine" -- program.exe arg 2>&1)"
echo "$OUT" | grep -q -- '--ro-bind /usr /usr' && ok "bwrap : système en lecture seule · system read-only" || ko "bwrap : système absent · system absent"
echo "$OUT" | grep -q -- "--bind $PREFIX/share/zetaos/windows $PREFIX/share/zetaos/windows" && ok "bwrap : seul le dossier du monde Windows est lié en écriture · only the Windows world's folder is write-bound" || ko "bwrap : dossier de données absent · data folder absent"
echo "$OUT" | grep -q -- "--setenv HOME $PREFIX/share/zetaos/windows/home/default" && ok "bwrap : HOME remappé au domicile factice de la bouteille · HOME remapped to the bottle's fake home" || ko "bwrap : HOME non remappé · HOME not remapped"
echo "$OUT" | grep -q -- "--setenv WINEPREFIX $PREFIX/share/zetaos/windows/prefix/default" && ok "bwrap : un préfixe Wine par bouteille · a Wine prefix per bottle" || ko "bwrap : préfixe Wine absent · Wine prefix absent"
echo "$OUT" | grep -q -- "--bind $T/exchange $PREFIX/share/zetaos/windows/home/default/Echanges" && ok "un seul dossier d'échange, lié en écriture au domicile factice · one exchange folder, write-bound to the fake home" || ko "dossier d'échange absent · exchange folder absent"
if echo "$OUT" | grep -q -E -- "--(ro-)?bind (/home/[^ ]*/\.config/Zeta|/home/[^ ]*/\.local/share/zetaos/triade|/home/[^ ]*/\.ssh)"; then ko "bwrap : un lieu interdit est lié · a forbidden place is bound"; else ok "bwrap : ni le profil du shell, ni le domicile TRIADE, ni ~/.ssh ne sont liés · neither the shell profile, the TRIADE home nor ~/.ssh is bound"; fi
echo "$OUT" | grep -q -- "--unshare-net" && ok "bwrap : réseau fermé par défaut · network closed by default" || ko "bwrap : réseau ouvert par défaut · network open by default"
echo "$OUT" | tail -n 1 | grep -q "program.exe arg" && ok "bwrap : le programme et ses arguments passent · the program and its arguments pass" || ko "bwrap : programme perdu · program lost"
OUT="$(env "${CONFINE_ENV[@]}" "$PREFIX/bin/zetaos-confine" --share-net -- program.exe 2>&1)"
echo "$OUT" | grep -q -- "--unshare-net" && ko "--share-net ignoré · ignored" || ok "--share-net ouvre le réseau à la demande · --share-net opens the network on request"
# une autre bouteille : domicile et préfixe distincts · another bottle: a distinct home and prefix
OUT="$(env "${CONFINE_ENV[@]}" "$PREFIX/bin/zetaos-confine" --bottle jeux -- program.exe 2>&1)"
echo "$OUT" | grep -q -- "--setenv HOME $PREFIX/share/zetaos/windows/home/jeux" && echo "$OUT" | grep -q -- "--setenv WINEPREFIX $PREFIX/share/zetaos/windows/prefix/jeux" \
    && ok "la bouteille « jeux » a son propre domicile et son propre préfixe · the \"games\" bottle has its own home and prefix" || ko "les bouteilles ne sont pas distinctes · bottles are not distinct"
# le son, quand la machine le porte · the sound, when the machine carries it
if [ -e /dev/snd ]; then
    OUT="$(env "${CONFINE_ENV[@]}" "$PREFIX/bin/zetaos-confine" -- program.exe 2>&1)"
    echo "$OUT" | grep -q -- "--dev-bind-try /dev/snd /dev/snd" && ok "le son est lié au bac (un jeu doit tourner) · sound is bound to the sandbox (a game must run)" || ko "le son n'est pas lié · sound is not bound"
else
    echo "[SAUT] /dev/snd absent de cette machine : le son n'est pas éprouvé · /dev/snd absent from this machine: sound is not tried"
fi
# sans bubblewrap ni utilisateur dédié : refus nommé — l'épreuve ne se SAUTE plus quand bubblewrap est présent : elle
# le cache du PATH et tient toujours · without bubblewrap nor dedicated user: a named refusal — the trial is no longer
# SKIPPED when bubblewrap is present: it hides it from the PATH and always holds
SYSF="$T/sysconf/confine.allow-unconfined"; USRF="$PREFIX/share/zetaos/confine.allow-unconfined"
NOWRAP="$T/nobwrap"; mkdir -p "$NOWRAP"
for c in bash sh env id stat mkdir mv rmdir chmod ls rm mktemp dirname cat sed grep cut python3 tail head; do q="$(command -v "$c" 2>/dev/null)" && ln -sf "$q" "$NOWRAP/$c"; done; ln -sf "$(type -P true)" "$NOWRAP/true"
OUT="$(PATH="$NOWRAP" "$PREFIX/bin/zetaos-confine" -- program.exe 2>&1)"; CODE=$?
check "sans confinement (bubblewrap caché du PATH) : refus (code 3) · without confinement (bubblewrap hidden from the PATH): refusal (code 3)" "$CODE" "3"
echo "$OUT" | grep -q "REFUS" && ok "le refus se nomme · the refusal is named" || ko "refus muet · silent refusal"

# l'ancienne variable d'environnement ne fait plus rien · the former environment variable does nothing anymore
OUT="$(env ZETAOS_CONFINE=allow-unconfined PATH="$PATH" "$PREFIX/bin/zetaos-confine" -- program.exe 2>&1)"
# le refus peut citer l'option dans son usage ; ce qui compte est qu'aucun lancement non confiné ne soit assumé ·
# the refusal may quote the option in its usage; what matters is that no unconfined launch is assumed
echo "$OUT" | grep -q "NON CONFINÉ assumé\|UNCONFINED launch assumed" && ko "la variable d'environnement assume encore un lancement non confiné · the environment variable still assumes an unconfined launch" || ok "ZETAOS_CONFINE=allow-unconfined est ignoré · ignored"
# l'isolation de l'affichage par défaut : jamais X11, D-Bus ni AT-SPI · display isolation by default: never X11, D-Bus nor AT-SPI
OUT="$(env "${CONFINE_ENV[@]}" "$PREFIX/bin/zetaos-confine" -- program.exe 2>&1)"
echo "$OUT" | grep -q -- "--unsetenv DISPLAY --unsetenv DBUS_SESSION_BUS_ADDRESS --unsetenv AT_SPI_BUS_ADDRESS" && ok "DISPLAY, D-Bus et AT-SPI retirés du bac par défaut · DISPLAY, D-Bus and AT-SPI removed from the sandbox by default" || ko "l'environnement d'affichage de l'hôte passe au bac · the host's display environment reaches the sandbox"
echo "$OUT" | grep -q -- "/tmp/.X11-unix" && ko "la socket X11 passe au bac par défaut · the X11 socket reaches the sandbox by default" || ok "la socket X11 ne passe pas au bac par défaut · the X11 socket does not reach the sandbox by default"
# sous Wayland, la socket Wayland seule · under Wayland, the Wayland socket only
RUN="$T/runtime"; mkdir -p "$RUN"; python3 -c 'import socket,sys; socket.socket(socket.AF_UNIX).bind(sys.argv[1])' "$RUN/wayland-0"
OUT="$(env "${CONFINE_ENV[@]}" XDG_RUNTIME_DIR="$RUN" WAYLAND_DISPLAY=wayland-0 "$PREFIX/bin/zetaos-confine" -- program.exe 2>&1)"
echo "$OUT" | grep -q -- "--ro-bind-try $RUN/wayland-0 $RUN/wayland-0" && echo "$OUT" | grep -q -- "--setenv WAYLAND_DISPLAY wayland-0" && ok "sous Wayland : la socket Wayland seule passe au bac · under Wayland: the Wayland socket alone reaches the sandbox" || ko "la socket Wayland ne passe pas au bac · the Wayland socket does not reach the sandbox"
echo "$OUT" | grep -q -- "/tmp/.X11-unix" && ko "la socket X11 passe sous Wayland · the X11 socket reaches under Wayland" || ok "sous Wayland, jamais la socket X11 · under Wayland, never the X11 socket"
# --allow-x11 : plus bas, après le magasin système — le drapeau seul ne suffit plus · further down, after the system store — the flag alone no longer suffices
# l'exception non confinée : le drapeau seul ne suffit pas — deux étages · the unconfined exception: the flag alone does not suffice — two tiers
OUT="$(env PATH="$NOWRAP" "$PREFIX/bin/zetaos-confine" --allow-unconfined -- program.exe 2>&1)"; CODE=$?
check "--allow-unconfined sans fichier d'exception : refus (code 3) · without an exception file: refusal (code 3)" "$CODE" "3"
echo "$OUT" | grep -q "exige un fichier d'exception" && ok "le refus nomme le geste (le magasin système ou le fichier 0600) · the refusal names the gesture (the system store or the 0600 file)" || ko "refus muet sur le geste · silent refusal on the gesture"
# un pseudo-terminal pour la confirmation · a pseudo-terminal for the confirmation
pty_run() {  # $1 = la réponse tapée · the typed answer ; le reste : la commande · the rest: the command
    python3 - "$1" "${@:2}" <<'PY'
import os, pty, sys, subprocess
answer, cmd = sys.argv[1], sys.argv[2:]
pid, fd = pty.fork()
if pid == 0:
    os.execvp(cmd[0], cmd)
out = b""
os.write(fd, (answer + "\n").encode())
while True:
    try:
        chunk = os.read(fd, 4096)
    except OSError:
        break
    if not chunk:
        break
    out += chunk
_, status = os.waitpid(pid, 0)
sys.stdout.write(out.decode("utf-8", "replace"))
sys.exit(os.waitstatus_to_exitcode(status))
PY
}
# ---- l'étage UTILISATEUR : sans terminal, refus — un .desktop modifié n'ouvre pas l'exception · the USER tier: without a terminal, refusal — an edited .desktop does not open the exception
printf '%s\n' "assumé" > "$USRF"; chmod 600 "$USRF"
OUT="$(env PATH="$NOWRAP" "$PREFIX/bin/zetaos-confine" --allow-unconfined -- env true 2>&1)"; CODE=$?
check "fichier utilisateur + --allow-unconfined SANS terminal : refus (code 3) · user-tier file + --allow-unconfined WITHOUT a terminal: refusal (code 3)" "$CODE" "3"
echo "$OUT" | grep -q "niveau UTILISATEUR" && ok "le refus nomme l'étage utilisateur et le geste (terminal ou magasin root) · the refusal names the user tier and the gesture (a terminal or the root store)" || ko "refus muet sur l'étage · silent refusal on the tier"
# ---- l'étage UTILISATEUR : à un terminal, le mot exact ouvre ; un autre mot refuse · the USER tier: at a terminal, the exact word opens; another word refuses
OUT="$(pty_run non env PATH="$NOWRAP" "$PREFIX/bin/zetaos-confine" --allow-unconfined -- env true 2>&1)"; CODE=$?
check "fichier utilisateur, mauvais mot au terminal : refus (code 3) · user-tier file, wrong word at the terminal: refusal (code 3)" "$CODE" "3"
OUT="$(pty_run assumer env PATH="$NOWRAP" ZETAOS_LANG=fr "$PREFIX/bin/zetaos-confine" --allow-unconfined -- env true 2>&1)"; CODE=$?
check "fichier utilisateur, « assumer » au terminal : lancement assumé (code 0) · user-tier file, \"assumer\" at the terminal: assumed launch (code 0)" "$CODE" "0"
grep -q 'confine.assumed' "$PREFIX"/share/zetaos/triade/journal/seg-*.jl && grep -q '"kind":"unconfined"' "$PREFIX"/share/zetaos/triade/journal/seg-*.jl && grep -q '"tier":"user"' "$PREFIX"/share/zetaos/triade/journal/seg-*.jl && ok "l'exception de niveau utilisateur entre au journal, son étage dit · the user-tier exception enters the journal, its tier told" || ko "l'étage de l'exception n'est pas consigné · the exception's tier is not recorded"
grep -q 'confine.assumed.refused' "$PREFIX"/share/zetaos/triade/journal/seg-*.jl && ok "le refus (sans terminal, ou non confirmé) entre au journal · the refusal (no terminal, or unconfirmed) enters the journal" || ko "le refus n'est pas consigné · the refusal is not recorded"
rm -f "$USRF"
# ---- L'ÉCRAN X11 : le drapeau seul ne l'ouvre plus — la porte des deux étages, comme le non-confiné · the X11 SCREEN: the flag alone no longer opens it — the two-tier gate, like the unconfined case
OUT="$(env PATH="$NOWRAP" "$PREFIX/bin/zetaos-confine" --allow-x11 -- env true 2>&1)"; CODE=$?
check "--allow-x11 sans fichier d'exception : refus (code 3) · --allow-x11 without an exception file: refusal (code 3)" "$CODE" "3"
echo "$OUT" | grep -q "ÉCRAN X11" && ok "le refus nomme l'écran X11 et le geste (magasin root ou confirmation à un terminal) · the refusal names the X11 screen and the gesture (the root store or a confirmation at a terminal)" || ko "refus muet sur l'écran X11 · a mute refusal of the X11 screen"
# ---- le magasin SYSTÈME : un fichier qui n'appartient pas à root est refusé nommément — le compte ne le forge pas · the SYSTEM store: a file not owned by root is refused by name — the account does not forge it
mkdir -p "$T/sysconf"; printf '%s\n' "assumé" > "$SYSF"; chmod 644 "$SYSF"
# sous root (un conteneur d'intégration continue), le compte courant EST root : le fichier passe à un uid sans compte (1)
# pour que l'épreuve dise vrai · as root (an integration container), the current account IS root: the file passes
# to an account-less uid (1) so that the trial tells the truth
[ "$(id -u)" = 0 ] && chown 1:1 "$SYSF"
OUT="$(env PATH="$NOWRAP" "$PREFIX/bin/zetaos-confine" --allow-unconfined -- env true 2>&1)"; CODE=$?
check "magasin système non détenu par root : refus (code 3) · system store not held by root: refusal (code 3)" "$CODE" "3"
echo "$OUT" | grep -q "n'est pas détenu par root" && ok "le refus nomme le propriétaire exigé · the refusal names the required owner" || ko "refus muet sur le propriétaire · silent refusal on the owner"
rm -f "$SYSF"; printf '%s\n' "assumé" > "$SYSF"; chmod 644 "$SYSF"
# ---- le magasin SYSTÈME détenu par root ouvre sans terminal (éprouvé sous un espace de noms d'utilisateur où le fichier est root) · the SYSTEM store held by root opens without a terminal (proven under a user namespace where the file is root's)
if unshare -Ur true 2>/dev/null; then
    OUT="$(unshare -Ur env PATH="$NOWRAP" "$PREFIX/bin/zetaos-confine" --allow-unconfined -- env true 2>&1)"; CODE=$?
    check "magasin système détenu par root + --allow-unconfined : lancement assumé sans terminal (code 0) · root-held system store + --allow-unconfined: assumed launch without a terminal (code 0)" "$CODE" "0"
    grep -q '"tier":"system"' "$PREFIX"/share/zetaos/triade/journal/seg-*.jl && ok "l'exception de niveau système entre au journal, son étage dit · the system-tier exception enters the journal, its tier told" || ko "l'étage système n'est pas consigné · the system tier is not recorded"
    # --allow-x11 avec le magasin système détenu par root : l'écran X11 passe, à la demande, et la chose est consignée · --allow-x11 with the root-held system store: the X11 screen passes, on request, and the fact is recorded
    OUT="$(unshare -Ur env "${CONFINE_ENV[@]}" XDG_RUNTIME_DIR="$RUN" WAYLAND_DISPLAY=wayland-0 "$PREFIX/bin/zetaos-confine" --allow-x11 -- program.exe 2>&1)"
    echo "$OUT" | grep -q -- "--ro-bind-try /tmp/.X11-unix /tmp/.X11-unix" && ok "magasin système + --allow-x11 : la socket X11 passe, à la demande · system store + --allow-x11: the X11 socket passes, on request" || ko "--allow-x11 ignoré avec le magasin système · ignored with the system store"
    grep -q 'confine.x11' "$PREFIX"/share/zetaos/triade/journal/seg-*.jl && ok "l'exception X11 entre au journal · the X11 exception enters the journal" || ko "l'exception X11 n'est pas consignée · the X11 exception is not recorded"
    grep -q '"kind":"x11"' "$PREFIX"/share/zetaos/triade/journal/seg-*.jl && ok "l'exception X11 franchit la porte des deux étages, dite au journal · the X11 exception passes the two-tier gate, told in the journal" || ko "la porte des deux étages n'est pas consignée pour X11 · the two-tier gate is not recorded for X11"
else
    echo "[SAUT] unshare -Ur absent de cette machine : le magasin système détenu par root n'est pas éprouvé · unshare -Ur absent: the root-held system store is not tried"
fi
rm -f "$SYSF"
# ---- le diagnostic nomme l'étage · the diagnosis names the tier
printf '%s\n' "assumé" > "$USRF"; chmod 600 "$USRF"
"$PREFIX/bin/zetaos-doctor" --json | grep -q '"exception_store":"[^"]*+user"' && ok "le diagnostic nomme le fichier d'exception de niveau utilisateur · the diagnosis names the user-tier exception file" || ko "le diagnostic tait l'étage · the diagnosis silences the tier"
"$PREFIX/bin/zetaos-doctor" --json | grep -q '"defects":[1-9]' && ok "un fichier d'exception de niveau utilisateur vaut un défaut au diagnostic · a user-tier exception file is a defect at the diagnosis" || ko "le fichier utilisateur n'est pas un défaut · the user file is not a defect"
rm -f "$USRF"
"$PREFIX/bin/zetaos-doctor" --json | grep -q '"exception_store":"none"' && ok "sans fichier, le diagnostic dit aucun magasin · without a file, the diagnosis says no store" || ko "le diagnostic invente un magasin · the diagnosis invents a store"

# ---- 5. le mode focus · the focus mode
if command -v gamescope >/dev/null 2>&1; then echo "[SAUT] gamescope présent : l'épreuve se tient sur la machine de référence · present: the trial is held on the reference machine"; else
    OUT="$("$PREFIX/bin/zetaos-focus" -- sh -c 'echo lance' 2>&1)"
    echo "$OUT" | grep -q "lance" && ok "sans gamescope : le programme se lance et la chose est dite · without gamescope: the program runs and the fact is told" || ko "mode focus : programme non lancé · focus mode: program not launched"
    echo "$OUT" | grep -q "gamescope est absent" && ok "l'absence de gamescope est nommée · gamescope's absence is named" || ko "absence tue · silence"
fi

# ---- 6. l'ancre du service · the service's anchor
export ZETAOS_ANCHOR_DIR="$T/anchors"
"$PREFIX/bin/zetaos-triade-anchor"; check "zetaos-triade-anchor (code)" "$?" "0"
python3 - "$ZETAOS_ANCHOR_DIR/anchor.json" "$PREFIX/state/zetaos/anchor.json" <<'PY' && ok "l'ancre est un JSON portant tête, clé publique et verdict, écrite HORS de l'arbre de la Couche · the anchor is JSON carrying head, public key and verdict, written OUTSIDE the Layer's tree" || ko "ancre malformée ou absente · malformed or absent anchor"
import json, os, sys
a = json.load(open(sys.argv[1]))
assert a["head_seq"] >= 1 and len(a["head_hash"]) == 64 and a["public_key"] and a["verified_ok"] is True, a
sys.exit(1 if os.path.exists(sys.argv[2]) else 0)
PY
# une altération : l'ancre le dit · an alteration: the anchor tells it
SEG="$PREFIX/share/zetaos/triade/journal/seg-00000001.jl"
cp "$SEG" "$T/seg.bak"
python3 - "$SEG" <<'PY'
import sys
p = sys.argv[1]; d = open(p, "rb").read()
d = d.replace(b'"name":"one"', b'"name":"two"', 1)
open(p, "wb").write(d)
PY
if "$PREFIX/bin/triade" verify >/dev/null 2>&1; then ko "une entrée réécrite passe la vérification · a rewritten entry passes verification"; else ok "une entrée réécrite est détectée · a rewritten entry is detected"; fi
"$PREFIX/bin/zetaos-triade-anchor" >/dev/null 2>&1 && ko "l'ancre ne voit pas l'altération · the anchor does not see the alteration" || ok "l'ancre refuse d'être écrite sur un journal altéré · the anchor refuses to be written on an altered journal"
unset ZETAOS_ANCHOR_DIR
cp "$T/seg.bak" "$SEG"
"$PREFIX/bin/triade" verify >/dev/null && ok "restauré : le journal se vérifie de nouveau · restored: the journal verifies again" || ko "restauration échouée · restoration failed"

# ---- 7. le diagnostic · the diagnosis
"$PREFIX/bin/zetaos-doctor" --json > "$T/doctor.json"; CODE=$?
# le code du diagnostic se déduit de sa réponse : 0 si la posture est saine, 1 si un défaut est nommé
# the diagnosis's code follows its answer: 0 when the posture is sound, 1 when a defect is named
EXPECTED="$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(0 if int(d["defects"]) == 0 and d["triade"] not in ("altered","absent") else 1)' "$T/doctor.json")"
check "zetaos-doctor --json (code cohérent avec la réponse · code consistent with the answer)" "$CODE" "$EXPECTED"
python3 - "$T/doctor.json" <<'PY' && ok "le diagnostic est un JSON complet · the diagnosis is complete JSON" || ko "diagnostic incomplet · incomplete diagnosis"
import json, sys
d = json.load(open(sys.argv[1]))
for k in ("os", "kernel", "luks", "mac", "ntsync", "bwrap", "triade", "electron_status", "tokens_in_shell_profile", "backup",
          "userns", "shell_sandbox", "shell_mode", "erasure_residue", "anchor_location", "anchor_age_h", "log_receipts",
          "electron_floor", "electron_floor_date", "keys_in_backup", "sync_age_h", "ai_servers", "defects", "display_isolation_defect"):
    assert k in d, k
assert d["shell_sandbox"] in ("on", "off", "assumed-off", "not-launched"), d["shell_sandbox"]
assert d["userns"] in ("yes", "no", "unknown"), d["userns"]
PY
# le plancher d'Electron se calcule par la date · the Electron floor is computed from the date
F_JULY="$("$PREFIX/bin/zetaos-doctor" --json --today 2026-07-15 | python3 -c 'import json,sys; print(json.load(sys.stdin)["electron_floor"])')"
F_DEC="$("$PREFIX/bin/zetaos-doctor" --json --today 2026-12-29 | python3 -c 'import json,sys; print(json.load(sys.stdin)["electron_floor"])')"
check "plancher Electron au 15/07/2026 · Electron floor on 2026-07-15" "$F_JULY" "41"
check "plancher Electron au 29/12/2026 · Electron floor on 2026-12-29" "$F_DEC" "43"
printf '%s\n' "42.1.0" > "$PREFIX/share/zetaos/zeta/electron-version"
"$PREFIX/bin/zetaos-doctor" --json --today 2026-07-15 | grep -q '"electron_status":"supported"' && ok "Electron 42 soutenue au 15/07/2026 · Electron 42 supported on 2026-07-15" || ko "Electron 42 dit hors support au 15/07/2026 · Electron 42 said unsupported on 2026-07-15"
"$PREFIX/bin/zetaos-doctor" --json --today 2026-12-29 | grep -q '"electron_status":"unsupported"' && ok "Electron 42 hors support au 29/12/2026, calculé · Electron 42 unsupported on 2026-12-29, computed" || ko "le plancher ne se calcule pas · the floor is not computed"
"$PREFIX/bin/zetaos-doctor" --json --today 2026-12-29 >/dev/null; check "un défaut nommé vaut un code 1 · a named defect is worth code 1" "$?" "1"
rm -f "$PREFIX/share/zetaos/zeta/electron-version"
# le serveur triade-mcp : installé, et son lanceur dit son mode (bac ou garde seule) · the triade-mcp server: laid, and its launcher tells its mode (sandbox or guard alone)
[ -x "$PREFIX/bin/triade-mcp" ] && ok "triade-mcp est posé · triade-mcp is laid" || ko "triade-mcp absent · triade-mcp missing"
"$PREFIX/bin/triade" --home "$T/mcp-home" init --allow-ephemeral --kek file >/dev/null 2>&1
OUT="$(printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"épreuve","version":"0"}}}' | "$PREFIX/bin/zetaos-mcp" --home "$T/mcp-home" 2>"$T/mcp.err")"
echo "$OUT" | grep -q '"serverInfo"' && ok "zetaos-mcp répond au protocole · zetaos-mcp answers the protocol" || ko "zetaos-mcp muet · zetaos-mcp silent"
grep -q -E "bubblewrap" "$T/mcp.err" && ok "zetaos-mcp dit son mode (bac bubblewrap ou garde seule, dite) · zetaos-mcp tells its mode (bubblewrap sandbox or guard alone, stated)" || ko "zetaos-mcp ne dit pas son mode · zetaos-mcp does not tell its mode"
# le serveur MCP en Rust : huit outils par `triade-rs serve-mcp` (le binaire construit du dépôt) ; sans binaire, l'épreuve se saute, dite
# the Rust MCP server: eight tools through `triade-rs serve-mcp` (the repository's built binary); without the binary, the trial skips, stated
RS_BIN="$(dirname "$COUCHE")/triade-rs/target/release/triade-rs"
if [ -x "$RS_BIN" ]; then
    RS_OUT="$(printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}}}}' | "$RS_BIN" serve-mcp --home "$T/mcp-home" --lang en 2>"$T/rust-mcp.err")"
    check "triade-rs serve-mcp : tools/list rend huit outils · tools/list answers eight tools" "$(printf '%s' "$RS_OUT" | python3 -c 'import json,sys; print(len(json.load(sys.stdin)["result"]["tools"]))' 2>/dev/null)" "8"
    printf '%s' "$RS_OUT" | grep -q '"verify_tsa_receipt"' && ok "triade-rs serve-mcp : le huitième outil verify_tsa_receipt est listé · the eighth tool verify_tsa_receipt is listed" || ko "verify_tsa_receipt absent de triade-rs · verify_tsa_receipt absent from triade-rs"
else
    echo "[SAUT] triade-rs n'est pas construit (cargo build --release dans triade-rs/) : le serveur MCP en Rust n'est pas éprouvé · triade-rs is not built: the Rust MCP server is not tried"
fi
# --backend python sur la ligne de commande : l'argument de l'adversaire — la porte des deux étages tranche · --backend python on the command line: the adversary's argument — the two-tier gate decides
rm -f "$PREFIX/share/zetaos/confine.allow-unconfined"
OUT="$("$PREFIX/bin/zetaos-mcp" --home "$T/mcp-home" -- --backend python --version 2>&1)"; CODE=$?
check "zetaos-mcp --backend python sans fichier d'exception : refus (code 3) · without an exception file: refusal (code 3)" "$CODE" "3"
echo "$OUT" | grep -q "exige un fichier d'exception" && ok "le refus nomme le geste (magasin système ou confirmation à un terminal) · the refusal names the gesture (the system store or a confirmation at a terminal)" || ko "refus muet sur --backend python · a mute refusal of --backend python"
grep -q '"kind":"backend-python"' "$T/mcp-home"/journal/seg-*.jl 2>/dev/null && ok "le refus de la voie Python pur entre au journal · the refusal of the pure-Python route enters the journal" || ko "le refus de --backend python n'est pas consigné · the --backend python refusal is not recorded"
# le diagnostic dit l'état du bac à sable du shell et l'assomption posée à la main · the diagnosis tells the shell's sandbox state and the hand-laid assumption
printf '%s\n' "x11-nosandbox" > "$PREFIX/state/zetaos/session.mode"
"$PREFIX/bin/zetaos-doctor" --json | grep -q '"shell_sandbox":"off"' && ok "le diagnostic nomme un shell lancé sans bac à sable · the diagnosis names a shell launched without a sandbox" || ko "le diagnostic tait le mode sans bac à sable · the diagnosis silences the sandbox-less mode"
printf '%s\n' "assumé" > "$PREFIX/share/zetaos/allow-unsandboxed-shell"; chmod 600 "$PREFIX/share/zetaos/allow-unsandboxed-shell"
"$PREFIX/bin/zetaos-doctor" --json | grep -q '"shell_sandbox":"assumed-off"' && ok "le diagnostic nomme l'assomption posée à la main · the diagnosis names the hand-laid assumption" || ko "l'assomption posée à la main est tue · the hand-laid assumption is silenced"
rm -f "$PREFIX/share/zetaos/allow-unsandboxed-shell" "$PREFIX/state/zetaos/session.mode"
"$PREFIX/bin/zetaos-doctor" --lang en | grep -q "Disk encryption (LUKS)" && ok "diagnostic en anglais · diagnosis in English" || ko "diagnostic anglais absent · English diagnosis absent"
"$PREFIX/bin/zetaos-doctor" --lang fr | grep -q "Chiffrement du disque" && ok "diagnostic en français · diagnosis in French" || ko "diagnostic français absent · French diagnosis absent"

# ---- 8. l'épreuve du bac, sous bubblewrap réel · the sandbox's trial, under real bubblewrap
if command -v bwrap >/dev/null 2>&1; then
    OUT="$("$PREFIX/bin/zetaos-confine" --exchange "$T/exchange" --probe 2>&1)"; CODE=$?
    if [ "$CODE" = 3 ] && echo "$OUT" | grep -q "impropre"; then
        echo "[SAUT] bubblewrap est posé mais impropre sur cette machine (espaces de noms refusés) : le bac n'y est pas éprouvé · bubblewrap is laid but unusable on this machine (namespaces refused): the sandbox is not tried here"
    else
    check "la sonde du bac se termine (code)" "$CODE" "0"
    echo "$OUT" | grep -q "sonde : propre" && ok "sous bubblewrap réel : le vrai domicile et le domicile TRIADE sont invisibles du bac ; le domicile factice et l'échange sont en écriture · under real bubblewrap: the real home and the TRIADE home are invisible from the sandbox; the fake home and the exchange are writable" || ko "la sonde du bac échoue : $(echo "$OUT" | tail -n 2)"
    echo "$OUT" | grep -q "ni X11, ni D-Bus, ni AT-SPI ne passent" && ok "sous bubblewrap réel : ni la socket X11, ni D-Bus, ni AT-SPI ne passent au bac · under real bubblewrap: neither the X11 socket, nor D-Bus, nor AT-SPI reach the sandbox" || ko "la sonde ne nomme pas l'isolation d'affichage · the probe does not name the display isolation"
    echo "$OUT" | grep -q "FUITE" && ko "une fuite est nommée · a leak is named" || ok "aucune fuite nommée · no leak named"
    fi
else
    echo "[SAUT] bubblewrap absent : le bac n'est pas éprouvé sur cette machine · bubblewrap absent: the sandbox is not tried on this machine"
fi

# ---- 9. la sauvegarde chiffrée côté client · the client-side encrypted backup
# sans configuration : refus nommé, rien ne part · without configuration: a named refusal, nothing leaves
if [ -f "$PREFIX/share/zetaos/sync/sync.json" ]; then echo "[SAUT] une sauvegarde est déjà configurée sur ce préfixe · a backup is already configured on this prefix"; else
    OUT="$("$PREFIX/bin/zetaos-sync" run 2>&1)"; CODE=$?
    check "sans configuration, la sauvegarde refuse (code 3) · without configuration, the backup refuses (code 3)" "$CODE" "3"
    echo "$OUT" | grep -q "REFUS" && ok "le refus se nomme · the refusal is named" || ko "refus muet · silent refusal"
fi
if command -v rclone >/dev/null 2>&1; then
    # la pose : configuration, deux secrets neufs 0600, aucun secret dans la configuration rclone
    # the setup: a configuration, two fresh 0600 secrets, no secret inside the rclone configuration
    "$PREFIX/bin/zetaos-sync" setup >/dev/null 2>&1 && ok "zetaos-sync setup" || ko "zetaos-sync setup"
    check "les clés du chiffrement sont 0600 · the encryption keys are 0600" "$(stat -c %a "$PREFIX/share/zetaos/sync/crypt.key" 2>/dev/null)" "600"
    grep -q -E "password|salt" "$PREFIX/share/zetaos/sync/rclone.conf" && ko "un secret vit dans la configuration rclone · a secret lives inside the rclone configuration" || ok "aucun secret dans la configuration rclone (environnement du seul processus) · no secret inside the rclone configuration (the single process's environment)"
    # l'épreuve d'aller-retour : le fournisseur ne voit que du chiffré, la restauration est identique
    # the round trip: the provider sees ciphertext only, the restoration is identical
    sed -i "s|^remote = .*|remote = $T/provider|" "$PREFIX/share/zetaos/sync/rclone.conf"
    mkdir -p "$T/provider"
    echo "hunter2-triade-secret" > "$PREFIX/share/zetaos/triade/probe-secret.txt"
    "$PREFIX/bin/zetaos-sync" run >/dev/null 2>&1 && ok "zetaos-sync run (rclone réel)" || ko "zetaos-sync run"
    [ -n "$(ls -A "$T/provider" 2>/dev/null)" ] && ok "la sauvegarde est partie (le nom du dossier lui-même est chiffré chez le fournisseur) · the backup left (the folder's own name is encrypted at the provider's)" || ko "rien n'est parti · nothing left"
    if grep -r -q "hunter2-triade-secret" "$T/provider" 2>/dev/null; then ko "le fournisseur voit le clair · the provider sees plaintext"; else ok "le fournisseur ne voit pas le clair · the provider sees no plaintext"; fi
    if grep -r -q "test.gesture" "$T/provider" 2>/dev/null; then ko "le journal se lit chez le fournisseur · the journal is readable at the provider's"; else ok "le journal ne se lit pas chez le fournisseur · the journal is not readable at the provider's"; fi
    if ls -R "$T/provider" | grep -q -E "probe-secret|seg-00000001|identity"; then ko "les noms de fichiers se lisent chez le fournisseur · file names are readable at the provider's"; else ok "les noms de fichiers sont chiffrés · file names are encrypted"; fi
    PW="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["password"])' "$PREFIX/share/zetaos/sync/crypt.key")"
    SALT="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["salt"])' "$PREFIX/share/zetaos/sync/crypt.key")"
    RCLONE_CRYPT_PASSWORD="$(rclone obscure "$PW")" RCLONE_CRYPT_PASSWORD2="$(rclone obscure "$SALT")" \
        rclone copy zetaos-crypt:triade "$T/restore" --config "$PREFIX/share/zetaos/sync/rclone.conf" >"$T/restore.log" 2>&1
    if cmp -s "$PREFIX/share/zetaos/triade/probe-secret.txt" "$T/restore/probe-secret.txt"; then ok "la restauration est identique à l'original (rclone réel)"; else
        ko "la restauration diffère · the restoration differs — $(ls "$T/restore" 2>/dev/null | tr '\n' ' ') ; original $(stat -c %s "$PREFIX/share/zetaos/triade/probe-secret.txt" 2>/dev/null) o · B, restauré · restored $(stat -c %s "$T/restore/probe-secret.txt" 2>/dev/null) o · B ; md5 $(md5sum "$PREFIX/share/zetaos/triade/probe-secret.txt" 2>/dev/null | cut -c1-8) / $(md5sum "$T/restore/probe-secret.txt" 2>/dev/null | cut -c1-8) ; $(cmp "$PREFIX/share/zetaos/triade/probe-secret.txt" "$T/restore/probe-secret.txt" 2>&1 | head -n 1) ; rclone : $(tail -n 2 "$T/restore.log" | tr '\n' ' ')"
    fi
    rm -f "$PREFIX/share/zetaos/triade/probe-secret.txt"
    "$PREFIX/bin/zetaos-sync" run >/dev/null 2>&1   # le marqueur part du dépôt · the marker leaves the repository
    "$PREFIX/bin/zetaos-doctor" --json | grep -q '"backup":"crypt"' && ok "le diagnostic dit la sauvegarde chiffrée · the diagnosis tells the encrypted backup" || ko "le diagnostic ignore la sauvegarde · the diagnosis ignores the backup"
"$PREFIX/bin/zetaos-doctor" --json | grep -q '"keys_in_backup":"never"' && ok "le diagnostic dit les clés hors sauvegarde · the diagnosis tells the keys off the backup" || ko "le diagnostic ne dit pas l'exclusion des clés · the diagnosis does not tell the keys' exclusion"
# la boucle de suppression se ferme : le magasin de clés ne part jamais · the erasure loop closes: the key store never leaves
[ ! -e "$T/restore/keys" ] && ok "la restauration ne contient AUCUNE clé (keys/** exclu) · the restoration holds NO key (keys/** excluded)" || ko "des clés sont parties à la sauvegarde · keys left in the backup"
python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if d.get("keys_excluded") else 1)' "$PREFIX/share/zetaos/sync/sync.json" && ok "la configuration de sauvegarde porte l'exclusion des clés · the backup configuration carries the keys' exclusion" || ko "l'exclusion des clés n'est pas consignée · the keys' exclusion is not recorded"
else
    echo "[SAUT] rclone absent : l'aller-retour chiffré n'est pas éprouvé sur cette machine · rclone absent: the encrypted round trip is not tried on this machine"
fi

echo
echo "== $PASS réussites · passes, $FAIL échecs · failures — $T =="
[ "$FAIL" = 0 ]
