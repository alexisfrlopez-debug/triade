#!/usr/bin/env bash
# hcl-inventory.sh — ZetaOS Phase 0: hardware inventory, Linux side + HCL mapping
# Pass 1 (Windows side) : hcl-inventory.ps1 -> rapport-hcl-windows.json
# Pass 2 (this script)  : état vu de Linux + mise en correspondance des périphériques avec
#                         leurs drivers Linux attendus -> rapport-hcl.md (premières entrées de la HCL).
# Usage: bash hcl-inventory.sh [rapport-hcl-windows.json]
set -euo pipefail

WIN_JSON="${1:-}"
OUT_MD="${OUT_MD:-rapport-hcl.md}"
OUT_JSON="${OUT_JSON:-rapport-hcl-linux.json}"

# ---- Linux-side state -------------------------------------------------------
collect() {
    echo "-- cpu"
    lscpu 2>/dev/null | grep -E 'Model name|^CPU\(s\)|Vendor ID|Architecture' || true
    echo "-- memory"
    free -h | sed -n '1,2p'
    echo "-- kernel"
    uname -r
    echo "-- dmi"
    for f in /sys/class/dmi/id/sys_vendor /sys/class/dmi/id/product_name /sys/class/dmi/id/product_version; do
        [ -r "$f" ] && echo "$(basename "$f") = $(cat "$f")"
    done
    echo "-- vgpu"
    [ -e /dev/dxg ] && echo "/dev/dxg present (GPU paravirtualisation)" || echo "/dev/dxg ABSENT"
    echo "-- vulkan"
    vulkaninfo --summary 2>/dev/null | grep -E 'deviceName|driver|apiVersion' | head -6 || echo "vulkaninfo: no summary"
    echo "-- usb"
    lsusb 2>/dev/null || echo "lsusb: no devices (USB passthrough requires usbipd-win)"
    echo "-- pci"
    lspci 2>/dev/null | head -12 || echo "lspci: not available"
}

collect | tee "$OUT_JSON.txt" >/dev/null
LINUX_STATE="$(cat "$OUT_JSON.txt")"; rm -f "$OUT_JSON.txt"

# ---- device -> Linux driver mapping (the HCL's first entries) ---------------
gpu_driver() {
    case "$(echo "$1" | tr '[:upper:]' '[:lower:]')" in
        *nvidia*)  echo "nouveau / nvidia (propriétaire, image cible)" ;;
        *amd*|*radeon*|*radv*) echo "amdgpu + Mesa RADV" ;;
        *intel*|*arc*|*iris*)  echo "i915/xe + Mesa ANV/Iris" ;;
        *) echo "à qualifier · to qualify" ;;
    esac
}
net_driver() {
    case "$(echo "$1" | tr '[:upper:]' '[:lower:]')" in
        *intel*)   echo "iwlwifi / i915" ;;
        *atheros*|*qualcomm*) echo "ath11k / ath10k" ;;
        *realtek*) echo "rtw89 / rtw88" ;;
        *broadcom*) echo "brcmfmac (à vérifier · to verify)" ;;
        *) echo "à qualifier · to qualify" ;;
    esac
}

# ---- merge with the Windows inventory --------------------------------------
declare -a HCL_ROWS=()
if [ -n "$WIN_JSON" ] && [ -f "$WIN_JSON" ] && command -v jq >/dev/null 2>&1; then
    # one row per inventoried device, mapped to its expected Linux driver
    while IFS=$'\t' read -r cls name; do
        [ -z "$name" ] && continue
        case "$cls" in
            gpu)  drv="$(gpu_driver "$name")"; cls_fr="GPU" ;;
            wifi) drv="$(net_driver "$name")"; cls_fr="Wi-Fi" ;;
            *)    drv="à qualifier · to qualify"; cls_fr="$cls" ;;
        esac
        HCL_ROWS+=("$cls_fr|$name|$drv")
    done < <(jq -r '.devices[] | .[] as $item | "\(.class)\t\($item.Name // empty)"' "$WIN_JSON" 2>/dev/null || true)
fi

# ---- bilingual report --------------------------------------------------------
{
    echo "# Rapport HCL — ZetaOS phase 0 · HCL report — ZetaOS phase 0"
    echo
    echo "Machine de référence, collecte du $(date '+%Y-%m-%d %H:%M') · Reference machine, collected $(date '+%Y-%m-%d %H:%M')."
    echo "Pass 1 : inventaire Windows (hcl-inventory.ps1). Pass 2 : état Linux (ce script)."
    echo
    echo "## État vu de Linux · State as Linux sees it"
    echo
    echo '```'
    echo "$LINUX_STATE"
    echo '```'
    echo
    if [ ${#HCL_ROWS[@]} -gt 0 ]; then
        echo "## Premières entrées de la HCL · First HCL entries"
        echo
        echo "| Classe | Périphérique · Device | Driver Linux attendu · Expected Linux driver |"
        echo "|---|---|---|"
        for row in "${HCL_ROWS[@]}"; do IFS='|' read -r c n d <<<"$row"; echo "| $c | $n | $d |"; done
        echo
    fi
    echo "## Limites dites · Stated limits"
    echo
    echo "- Sous WSL2, GPU et USB passent par la virtualisation : l'inventaire Windows fait foi pour la correspondance des périphériques ; l'épreuve native des drivers a lieu au premier amorçage de l'image."
    echo "- Under WSL2, GPU and USB pass through virtualisation: the Windows-side inventory is authoritative for device matching; the drivers' native trial happens at the image's first boot."
} > "$OUT_MD"

echo "HCL report written: $OUT_MD"
[ -n "$WIN_JSON" ] && [ ! -f "$WIN_JSON" ] && echo "NOTE: the given Windows JSON ($WIN_JSON) was not found — only the Linux-side state was recorded."
echo "File this report to the project journal (the phase 0 gate's first instrument)."
