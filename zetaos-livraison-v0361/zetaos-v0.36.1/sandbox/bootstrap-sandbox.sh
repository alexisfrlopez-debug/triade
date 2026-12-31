#!/usr/bin/env bash
# bootstrap-sandbox.sh — ZetaOS Phase 0 sandbox bootstrap (Fedora/WSL2 side)
# Prépare la distro : systemd, WSLg, Vulkan, dépendances de Zeta et du crible.
# Prepares the distro: systemd, WSLg, Vulkan, Zeta and screening dependencies.
# Neutral project tooling — no token is displayed, none is committed.
#
# v1.4 : le maillon umu [4/8] prend le paquet officiel de la sortie publiée
# — la sortie 1.4.4 d'umu-launcher publie un RPM pour Fedora (fc44 x86_64 au
# bac à sable) ; curl le dépose, sha256sum le vérifie à l'empreinte consignée,
# dnf l'installe avec ses dépendances des dépôts Fedora. La construction
# source du v1.3 demeure le repli. Rien ne se compile sur la voie principale.
# v1.4: the umu link [4/8] takes the published release's official package —
# umu-launcher's 1.4.4 release ships an RPM for Fedora (fc44 x86_64 at the
# sandbox); curl lays it down, sha256sum verifies it against the recorded
# fingerprint, dnf installs it with its dependencies from the Fedora
# repositories. The v1.3 source build remains the fallback. Nothing is
# compiled on the main route.
# v1.3 : le maillon umu [4/8] réécrit à la construction source — le paquet
# umu-launcher ne vit plus au PyPI (l'index simple répond 404, le README
# officiel ne documente plus aucune voie pip). Aux pas du README officiel :
# dépendances de construction posées par dnf, clonage à l'étiquette publiée,
# configure.sh --prefix=/usr, make, make install — umu-run à /usr/bin.
# v1.3: the umu link [4/8] rewritten to the source build — the umu-launcher
# package no longer lives at PyPI (the simple index answers 404, the official
# README no longer documents any pip route). At the official README's steps:
# build dependencies laid by dnf, clone at the published tag,
# configure.sh --prefix=/usr, make, make install — umu-run at /usr/bin.
set -euo pipefail

[ "$(id -u)" -eq 0 ] || { echo "Run as root inside the distro: wsl -d ZetaOS-P0 -u root -- bash bootstrap-sandbox.sh"; exit 1; }

echo "== [1/8] systemd activation in /etc/wsl.conf =="
if ! grep -q "^\[boot\]" /etc/wsl.conf 2>/dev/null; then
cat > /etc/wsl.conf <<'EOF'
[boot]
systemd=true

[automount]
enabled=true

[interop]
enabled=true
EOF
else
    echo "   /etc/wsl.conf already carries [boot]; left as is."
fi

echo "== [2/8] dedicated session user 'zeta' =="
if ! id zeta >/dev/null 2>&1; then
    useradd -m -G wheel zeta
    echo "zeta ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/90-zetaos-sandbox
    chmod 0440 /etc/sudoers.d/90-zetaos-sandbox
fi

echo "== [3/8] base packages =="
dnf -y upgrade --refresh || dnf -y upgrade
dnf -y install git curl tar bzip2 xz unzip which less jq gawk file systemd-container \
    vulkan-tools mesa-vulkan-drivers mesa-dri-drivers \
    gtk3 nss atk at-spi2-atk cups-libs libdrm libxkbcommon \
    libXcomposite libXdamage libXrandr libXScrnSaver mesa-libgbm \
    alsa-lib pulseaudio-libs pipewire-utils \
    python3-pip pipx nodejs npm procps-ng pciutils usbutils
# v1.9 : les instruments de la preuve et de l'écran. strace lit les derniers appels
# système d'une mort muette (le binaire officiel d'Electron ne porte aucun message de
# CHECK : la mort est silencieuse par construction) ; les polices et le thème de
# curseur donnent à l'image minimale de quoi dessiner le texte et le pointeur.
# Cette passe est tolérante : un paquet absent du dépôt ne fait pas tomber le maillon.
# v1.9: the instruments of the evidence and of the screen. strace reads the last
# syscalls of a silent death (Electron's official binary carries no CHECK message:
# the death is silent by construction); the fonts and the cursor theme give the
# minimal image something to draw text and pointer with. This pass is tolerant: a
# package missing from the repository does not bring the link down.
dnf -y install strace xkeyboard-config google-noto-sans-fonts adwaita-cursor-theme \
    || echo "   NOTE : un paquet d'instrument manque au dépôt — la passe continue / NOTE: one instrument package is missing from the repository — the pass goes on"

echo "== [4/8] umu launcher (Proton outside the Steam client) =="
# v1.4 — le paquet officiel de la sortie publiée, posé par dnf. Ses
# dépendances (python3-pyzstd, python3-urllib3, python3-xlib) viennent des
# dépôts Fedora ; le RPM est téléchargé puis vérifié à l'empreinte sha256
# consignée (UMU_SHA256 : la pièce fc44 x86_64, la seule empreinte tenue —
# toute autre pièce se pose sans vérification, le journal le dit). Si la
# voie du paquet échoue, la construction source du v1.3 reste le repli
# (dépendances de construction posées par dnf, clonage à l'étiquette
# publiée, configure.sh, make, make install). Le maillon est idempotent :
# umu-run présent, lien sauté ; le clonage réutilisé d'une tentative à
# l'autre ; un échec laisse le bootstrap dire son code.
# v1.4 — the published release's official package, laid by dnf. Its
# dependencies (python3-pyzstd, python3-urllib3, python3-xlib) come from the
# Fedora repositories; the RPM is downloaded then verified against the
# recorded sha256 fingerprint (UMU_SHA256: the fc44 x86_64 piece, the only
# fingerprint held — any other piece is laid unverified, the log says so).
# Should the package route fail, the v1.3 source build remains the fallback
# (build dependencies laid by dnf, clone at the published tag, configure.sh,
# make, make install). The link is idempotent: umu-run present, link skipped;
# the clone reused from one attempt to the next; a failure lets the bootstrap
# speak its code.
UMU_TAG="${UMU_TAG:-1.4.4}"
UMU_SHA256="${UMU_SHA256:-f38dfe05c109a0ebeaecacad2ebe2e60fddc1fb2e50f7755023553ad256f8b32}"
UMU_RPM_BASE="https://github.com/Open-Wine-Components/umu-launcher/releases/download"

umu_source_build() {
    dnf -y install make scdoc cargo python3-xlib \
        python3-build python3-hatchling python3-installer \
        python3-pyzstd python3-urllib3
    if git -C /opt/umu-launcher rev-parse --is-inside-work-tree >/dev/null 2>&1; then
        echo "   /opt/umu-launcher already cloned - sources reused."
    else
        rm -rf /opt/umu-launcher
        git clone --recurse-submodules --branch "$UMU_TAG" \
            https://github.com/Open-Wine-Components/umu-launcher /opt/umu-launcher
    fi
    (cd /opt/umu-launcher \
        && ./configure.sh --prefix=/usr --use-system-pyzstd --use-system-urllib \
        && make && make install)
}

if command -v umu-run >/dev/null 2>&1; then
    echo "   umu-run already present ($(command -v umu-run)) - link skipped."
else
    umu_pose=0
    # --- voie 1 : le paquet officiel de la sortie / route 1: the release's official package ---
    # shellcheck disable=SC1091
    FC_REL="$(. /etc/os-release 2>/dev/null && echo "${VERSION_ID:-}")"
    UMU_ARCH="$(uname -m)"
    if [ -n "$FC_REL" ]; then
        UMU_RPM="umu-launcher-${UMU_TAG}.fc${FC_REL}.${UMU_ARCH}.rpm"
        umu_tmp="$(mktemp -d)"
        echo "   paquet officiel / official package: $UMU_RPM_BASE/$UMU_TAG/$UMU_RPM"
        if curl -fsSL --retry 3 --connect-timeout 20 -o "$umu_tmp/$UMU_RPM" \
                "$UMU_RPM_BASE/$UMU_TAG/$UMU_RPM"; then
            umu_verifie=1
            if [ "$UMU_RPM" = "umu-launcher-${UMU_TAG}.fc44.x86_64.rpm" ]; then
                if echo "$UMU_SHA256  $umu_tmp/$UMU_RPM" | sha256sum -c --quiet - >/dev/null 2>&1; then
                    echo "   empreinte sha256 vérifiée / sha256 fingerprint verified."
                else
                    echo "   EMPREINTE INATTENDUE — paquet refusé / UNEXPECTED FINGERPRINT — package refused."
                    umu_verifie=0
                fi
            else
                echo "   pas d'empreinte consignée pour cette pièce — posée sans vérification"
                echo "   no recorded fingerprint for this piece — laid unverified"
            fi
            if [ "$umu_verifie" -eq 1 ] && dnf -y install "$umu_tmp/$UMU_RPM"; then
                umu_pose=1
            fi
        else
            echo "   téléchargement refusé / download refused."
        fi
        rm -rf "$umu_tmp"
    fi
    # --- voie 2 : le repli, la construction source / route 2: the fallback, the source build ---
    if [ "$umu_pose" -eq 0 ] && ! command -v umu-run >/dev/null 2>&1; then
        echo "   repli : construction source à l'étiquette $UMU_TAG / fallback: source build at tag $UMU_TAG"
        umu_source_build
    fi
    if command -v umu-run >/dev/null 2>&1; then
        echo "   umu-run laid at $(command -v umu-run) — $(umu-run --version 2>/dev/null | head -n1)"
    else
        echo "   UMU-RUN NOT FOUND - see the failure above"
        exit 1
    fi
fi

echo "== [5/8] WSLg check =="
{
WSLG_OK=1
if [ -n "${WAYLAND_DISPLAY:-}" ]; then
    echo "   WAYLAND_DISPLAY=${WAYLAND_DISPLAY} — WSLg Wayland socket present."
elif [ -S /mnt/wslg/runtime-dir/wayland-0 ]; then
    echo "   /mnt/wslg/runtime-dir/wayland-0 present — WSLg Wayland socket usable."
else
    echo "   No Wayland socket found; WSLg will be retried through X11 (DISPLAY=${DISPLAY:-unset})."; WSLG_OK=0
fi
[ -n "${DISPLAY:-}" ] && echo "   DISPLAY=${DISPLAY} — WSLg X11 server present." || true
[ "$WSLG_OK" -eq 0 ] && [ -z "${DISPLAY:-}" ] && echo "   WARNING: neither Wayland nor X11 socket found — WSLg not available."
} || true

echo "== [6/8] GPU (paravirtualised) check =="
if [ -e /dev/dxg ]; then
    echo "   /dev/dxg present (vGPU passthrough)."
    vulkaninfo --summary 2>/dev/null | sed -n '1,24p' || echo "   vulkaninfo produced no summary (driver may need a WSL restart)."
else
    echo "   /dev/dxg NOT found: the Windows host driver does not expose GPU paravirtualisation."
    echo "   The sandbox will run on software rendering — functional verdicts only."
fi

echo "== [7/8] kernel / release markers =="
uname -r; grep -m1 PRETTY_NAME /etc/os-release

echo "== [8/8] done =="
echo "If systemd was just activated, close every WSL window then: wsl --shutdown; wsl -d ZetaOS-P0"
echo "Next: cp sandbox.env.example sandbox.env ; set ZETA_REPO_URL / TRIADE_REPO_URL ; bash install-zeta-latest.sh"
