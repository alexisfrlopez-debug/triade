# LE LANCEUR WINDOWS DU KIT PHASE 0 · THE PHASE 0 KIT'S WINDOWS LAUNCHER — v1.2

## POURQUOI · WHY

La politique d'exécution de PowerShell (par défaut « Restricted » sur Windows client) refuse les scripts `.ps1` du kit ; un fichier `.bat`, lui, ne lui est jamais soumis. Le lanceur appelle donc les scripts du kit avec l'option `-ExecutionPolicy Bypass` — sans droits d'administrateur, sans rien modifier à la politique de la machine. · The PowerShell execution policy (by default "Restricted" on Windows client) refuses the kit's `.ps1` scripts; a `.bat` file is never subject to it. The launcher therefore invokes the kit's scripts with the `-ExecutionPolicy Bypass` switch — no administrator rights, the machine's policy left untouched.

## LES PIÈCES · THE PIECES

- **`lancer-phase0.bat`** — le menu complet du kit : vérifications (WSL), import du distro Fedora `ZetaOS-P0`, bootstrap (systemd, WSLg, Vulkan, umu), installation de Zeta à sa dernière version, mise à jour Zeta + Triade, crible des dix jeux de référence, inventaire HCL, chaîne complète. · the kit's full menu: (WSL) checks, `ZetaOS-P0` Fedora distro import, bootstrap (systemd, WSLg, Vulkan, umu), Zeta installed at its latest version, Zeta + Triade update, ten reference games screening, HCL inventory, full chain.
- **`lancer-phase0.exe`** — l'enveloppe compilée du même lanceur : elle lance `lancer-phase0.bat` s'il est présent à côté d'elle, sinon `setup-wsl2-fedora.ps1` directement. · the compiled shell of the same launcher: it runs `lancer-phase0.bat` if present beside it, otherwise `setup-wsl2-fedora.ps1` directly.
- **`source/lancer-phase0.c`** — la source de l'enveloppe (compilation croisée : `zig cc -target x86_64-windows-gnu`). · the shell's source (cross-compiled with `zig cc -target x86_64-windows-gnu`).

## PLACEMENT ET USAGE · PLACEMENT AND USE

Décompresser à côté des scripts du kit (`setup-wsl2-fedora.ps1`, `bootstrap-sandbox.sh`…), puis double-clic sur `lancer-phase0.exe` ou `lancer-phase0.bat`. Dans l'arbre du dépôt, il vit dans `sandbox/windows-launcher/` et remonte d'un cran pour trouver les scripts. Les étapes Linux passent par `wsl.exe -d ZetaOS-P0 --cd <dossier> -- bash <script>` ; si `--cd` est refusé, mettre WSL à jour (`wsl --update`). · Extract beside the kit's scripts (`setup-wsl2-fedora.ps1`, `bootstrap-sandbox.sh`…), then double-click `lancer-phase0.exe` or `lancer-phase0.bat`. In the repository tree it lives in `sandbox/windows-launcher/` and looks one level up for the scripts. The Linux steps go through `wsl.exe -d ZetaOS-P0 --cd <folder> -- bash <script>`; if `--cd` is refused, update WSL (`wsl --update`).

## LA CORRECTION PERMANENTE, SI VOUS LA VOULEZ · THE PERMANENT FIX, SHOULD YOU WANT IT

`powershell.exe -NoProfile -Command "Set-ExecutionPolicy -Scope CurrentUser RemoteSigned"` — après quoi les scripts du kit s'exécutent directement, sans lanceur. Aucun droit d'administrateur requis. · after which the kit's scripts run directly, without the launcher. No administrator rights required.
