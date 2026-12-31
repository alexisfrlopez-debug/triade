# ZetaOS — Phase 0 : plan d'exécution du bac à sable WSL2 · Phase 0: WSL2 sandbox execution plan

*(pièce de cadrage de la phase 0, posée le 27 décembre 2026 ; rédigée en français puis en anglais — règle permanente, article quatrième ; la version française prévaut en cas de divergence)*

*(the phase 0 framing piece, laid down on December 27, 2026; written in French then in English — permanent rule, fourth article; should the versions diverge, the French prevails)*

---

# PARTIE I — VERSION FRANÇAISE

## 1. Le commandement et la portée

La phase 0 attendait sa commande depuis la fondation ; elle la reçoit. La direction du projet ordonne le démarrage du premier geste de travail neuf : les trois gestes du chapitre 7.1 du dossier de conception v1.2 — vérifier le matériel de référence contre la liste de compatibilité matériel (HCL) ; construire l'image dérivée minimale par la CI ; y lancer Zeta en autostart et passer dix jeux de référence au crible de Proton. À cette commande s'attache une décision de terrain nouvelle : les tests de bac à sable se font **sous WSL2**, la GUI étant **Zeta lancé depuis WSL2**.

La présente pièce fixe le cadrage de la phase ainsi adaptée : ce que le bac à sable représente et ce qu'il ne représente pas, le choix de sa distribution, les versions à la frontière du projet, les trois gestes mis en œuvre, la liste proposée des dix jeux de référence, le kit d'exécution livré avec la pièce, la recette CI de l'image dérivée minimale, les risques propres à l'adaptation et l'état de la livraison. La portée reste volontairement petite, comme le dossier l'exige : la preuve décisionnelle tient toujours en une session de jeu sur la machine réelle de référence — le bac à sable prépare cette session, il ne la remplace pas.

## 2. La décision de terrain : le bac à sable WSL2

WSL2 offre un environnement Linux réel au sein de l'hôte Windows : un noyau Linux authentique, l'exécution de systemd, l'interface graphique par WSLg (serveurs Wayland et X11 intégrés, dont bénéficie tout programme lancé depuis WSL2 — Zeta y compris), et le GPU par virtualisation partielle (périphérique /dev/dxg, drivers Mesa côté invité). C'est un terrain d'itération rapide : ni repartitionnement, ni clé USB, ni redémarrage — la même machine de référence sert d'hôte.

Ce que le bac à sable **n'est pas** doit être dit avec la même netteté : WSL2 n'est pas l'image dérivée. Le noyau est celui de l'hôte, non celui de l'image ; l'amorçage (systemd-boot, retours arrière A/B, ostree) n'existe pas dans WSL2 ; le GPU est paravirtualisé, non natif. Le bac à sable éprouve donc les couches hautes du système — la compatibilité (C3), les services (C4) et le shell (C5) — il n'éprouve pas les couches basses (C0 à C2). La répartition du travail en découle : le bac à sable WSL2 itère sur l'autostart de Zeta plein écran et sur le crible fonctionnel des dix jeux ; la CI construit l'image réelle ; la machine réelle de référence rend la preuve décisionnelle à la porte P0, comme le dossier la définit (« image bootable portant Zeta plein écran + rapport de test »).

Une borne d'honnêteté complète le cadrage : les mesures de performance sous GPU paravirtualisé ne sont pas représentatives du métal nu ; les verdicts du bac à sable sont donc **fonctionnels** (installation, lancement, stabilité, rendu), et les conclusions de performance demeurent le domaine de l'image sur la machine réelle. Les verdicts anti-cheat obtenus dans une machine virtuelle peuvent être faussement négatifs : les murs déclarés demeurent des murs déclarés, et les cas EAC n'y sont qu'indicatifs.

## 3. La distribution du bac à sable : Fedora

La distribution du bac à sable doit être **fidèle à l'objectif** : l'image dérivée vit dans la famille Fedora Atomic (Universal Blue), dont l'espace utilisateur est celui de Fedora — dnf, systemd, Mesa, et les mêmes familles de versions de paquets. Fedora 44 est la version courante au jour de la pièce (la 43 a atteint sa fin de vie le 2 décembre 2026) ; Fedora publie des images WSL officielles depuis Fedora 42 (images « Fedora-WSL-Base » sous `releases/N/Container/x86_64/images/`).

Le choix s'est posé contre deux candidates sérieuses. **Arch** est une distribution excellente, à la documentation remarquable ; mais son espace utilisateur **roulant** — un autre gestionnaire de paquets (pacman), une cadence et des versions de Mesa et de noyau différentes de celles de l'image cible — ajouterait une variable au lieu d'en retrancher une : le bac à sable éprouverait « Arch + Proton », non l'espace utilisateur de ZetaOS. **Ubuntu**, dont l'intégration WSL est la plus éprouvée, présente le même écart (espace utilisateur de la famille Debian, apt, versions divergentes). Le bac à sable retient donc **Fedora** : la même base de paquets que l'image cible, importée depuis l'image WSL officielle. Ce qui en diffère demeure — le noyau de l'hôte, l'amorçage propre à WSL — et c'est précisément ce que les couches basses gardent en charge.

## 4. Les versions à la frontière : Zeta et Triade au dernier

La commande de la direction du projet est explicite : l'intégration de Zeta se fait **à la dernière version publiée**, avec **mise à jour automatique à chaque nouvelle version** — et il en va de même pour Triade. Le kit ne fige donc aucune version : le script d'installation résout la dernière version publiée du navigateur (étiquettes du dépôt, interrogation des releases) à chaque exécution, et le script de mise à jour re-résout et redéploie la dernière version de Zeta et de Triade de façon idempotente — relancer le script, c'est être à jour. Zeta v2.14.0 est le minimum courant à la date de la pièce ; le kit suit d'office toute version qui la remplace.

Les dépôts à la frontière du projet sont privés : les scripts prennent le jeton dans l'environnement, jamais affiché, jamais committé — la discipline du projet, la garde `.gitignore` veillant au dépôt. Les adresses des dépôts de Zeta et de Triade se règlent dans le fichier de configuration du kit (`sandbox.env`), au gît de chaque maison ; aucune n'est devinée à leur place.

## 5. Les trois gestes adaptés

### 5.1 Premier geste — la HCL de la machine de référence

Le script d'inventaire matériel tourne sur la machine de référence en deux passes : côté Windows (PowerShell), la liste des périphériques — GPU, processeur, mémoire, Wi-Fi, audio, USB — avec leurs identifiants ; côté WSL2 (bash), l'état vu de Linux — ponts PCI, périphérique /dev/dxg, rapport Vulkan (vulkaninfo), noyau en service. Le rapport produit (`rapport-hcl.md`, bilingue) met chaque périphérique en correspondance avec son driver Linux attendu (amdgpu, i915, xe, Nouveau ; iwlwifi, ath11k, rtw89 ; snd_hda_intel, snd_sof) : ce sont les **premières entrées de la HCL**, que le dossier commande de publier dès la phase 0, périphérique par périphérique. Une limite est dite d'emblée : sous WSL2, GPU et USB passent par la virtualisation — l'inventaire Windows fait foi pour la correspondance des périphériques, l'épreuve native des drivers restant au premier amorçage de l'image.

### 5.2 Deuxième geste — l'image dérivée minimale par la CI

La recette CI se compose d'un Containerfile (base de la famille Universal Blue — le membre jeu porte noyau, Mesa, drivers et Proton préconfigurés — sur laquelle ZetaOS ajoute ses couches propres : Zeta, l'unité d'autostart du shell, les outils du crible) et d'un workflow GitHub Actions qui construit l'image OCI et la pousse au registre du projet. La session livre la recette au dossier documentaire ; sa poussée au dépôt attend le retour du jeton git, absent du gîte durable de l'environnement de travail ce tour — pièce manquante, dite et non tue.

### 5.3 Troisième geste — Zeta en autostart et le crible des dix jeux

Dans le bac à sable : Fedora importé, systemd activé, WSLg vérifié (Wayland, Vulkan), puis Zeta à la dernière version, lancé en **autostart plein écran** par une unité systemd utilisateur — la maquette du geste que l'image devra tenir sur la machine réelle. Le crible des dix jeux passe par **umu** (lanceur unifié qui exécute Proton **hors du client Steam**, avec WINEPREFIX par jeu et téléchargement automatique de GE-Proton) : le harnais installe ou localise chaque jeu, le lance, tient une durée d'observation, consigne journaux et stabilité, et produit le rapport (`rapport-crible.md`, bilingue) — huit jeux éprouvés, deux murs déclarés.

## 6. Les dix jeux de référence

La liste ci-dessous est la proposition du projet, amendable par la direction : elle couvre la gamme graphique de DX9 à DX12 et au Vulkan natif, l'anti-cheat activé pour Proton, et **deux murs déclarés** — la carte honnête du dossier, en miniature. Les jeux éprouvés doivent être présents dans la bibliothèque de la machine de référence ; la direction amende la liste à sa bibliothèque réelle, les murs déclarés demeurant.

| # | Jeu | Monde graphique | Cas couvert | Verdict attendu |
|---|-----|-----------------|-------------|-----------------|
| 1 | Cyberpunk 2077 | DX12 (et ray tracing) | AAA lourd, DX12 | Jouable |
| 2 | Elden Ring | DX12, EAC activé pour Proton | Anti-cheat éditeur activé | Jouable |
| 3 | The Witcher 3: Wild Hunt | DX11 (voie DX12) | Référence DX11 | Jouable |
| 4 | Counter-Strike 2 | Vulkan natif | Pipeline Vulkan | Jouable |
| 5 | DOOM Eternal | Vulkan | AAA Vulkan | Jouable |
| 6 | Baldur's Gate 3 | DX11 | Jeu contemporain | Jouable |
| 7 | Fallout: New Vegas | DX9 | Héritage DX9 | Jouable |
| 8 | Cuphead | DX11, 2D | Charge légère | Jouable |
| 9 | Fortnite | EAC noyau | Mur déclaré | Fermé |
| 10 | Valorant | Vanguard noyau | Mur déclaré | Fermé |

Tableau 1 — Les dix jeux de référence proposés : huit cas éprouvés et deux murs déclarés.

## 7. Le kit de bac à sable

| Pièce | Rôle |
|-------|------|
| `setup-wsl2-fedora.ps1` | Côté Windows : prépare WSL2, télécharge l'image WSL officielle de Fedora, importe la distro dédiée |
| `bootstrap-sandbox.sh` | Côté Fedora : systemd, WSLg, Vulkan, dépendances de Zeta et du crible |
| `install-zeta-latest.sh` | Installe la dernière version de Zeta et l'unité d'autostart plein écran |
| `update-latest.sh` | Met à jour Zeta et Triade vers leurs dernières versions (idempotent) |
| `hcl-inventory.ps1` / `hcl-inventory.sh` | Inventaire matériel double face ; produit `rapport-hcl.md` |
| `games-screening.sh` + `games-list.conf` | Le crible des dix jeux par umu ; produit `rapport-crible.md` |
| `sandbox.env.example` | Configuration : dépôts de Zeta et de Triade, jeton, bibliothèque Steam |
| `README.md` | Le mode d'emploi du kit (bilingue) |

Tableau 2 — Le kit de bac à sable WSL2, version 1.0.

L'usage tient en cinq pas : (1) exécuter `setup-wsl2-fedora.ps1` sous Windows ; (2) entrer dans la distro (`wsl -d ZetaOS-P0`) ; (3) exécuter `bootstrap-sandbox.sh` ; (4) régler `sandbox.env` puis exécuter `install-zeta-latest.sh` ; (5) exécuter les deux instruments (`hcl-inventory`, `games-screening`) et verser leurs rapports au journal du projet. Aucun jeton ne s'affiche ; aucun ne se committe.

## 8. La recette CI de l'image dérivée minimale

Le Containerfile dérive de la base de la famille Universal Blue (le membre jeu : noyau, Mesa, drivers, Proton préconfigurés — le travail lourd fait en amont, conformément au dossier) et ajoute les couches propres : Zeta (résolu à sa dernière version au moyen du secret de CI), l'unité `zeta-shell.service` (autostart du navigateur en session plein écran Wayland), et les outils du crible (umu, instruments de rapport). Le workflow GitHub Actions construit l'image (podman build) et la pousse au registre du projet avec ses étiquettes de version ; l'étape disque (bootc-image-builder) reste à la clé, pour la porte P0. La recette vit dans le kit livré à `livrables/` en attendant la poussée au dépôt.

## 9. Les risques de l'adaptation

| # | Risque | Trait |
|---|-------|-------|
| 1 | Écart de performance du GPU paravirtualisé | Verdicts du bac à sable limités au fonctionnel ; la machine réelle tranche |
| 2 | Anti-cheat en machine virtuelle : faux négatifs possibles | Murs déclarés inchangés ; cas EAC indicatifs seulement |
| 3 | WSLg diffère du compositeur natif (latence, plein écran) | Retours kiosk qualifiés d'indicatifs jusqu'à l'image réelle |
| 4 | Noyau de l'hôte ≠ noyau de l'image | HCL limitée à la correspondance des périphériques ; épreuve native au premier amorçage |
| 5 | Dérive entre Fedora du bac à sable et release de l'image | Version de Fedora du bac à sable réglable (FEDORA_RELEASE) sur celle de l'image |
| 6 | Jeton git absent du gîte durable ce tour | Recette CI livrée au dossier documentaire ; poussée au dépôt reportée au retour du jeton |

Tableau 3 — Les risques propres à l'adaptation WSL2 et leurs traitements.

## 10. La porte de sortie, les retombées et l'état de la livraison

La porte ne bouge pas : **P0 (3 à 4 semaines) — image minimale + Zeta plein écran + rapport des dix jeux + premières retombées**. Les retombées attendues demeurent celles du tableau 6 du dossier : pour Zeta, le plein écran et l'autostart éprouvés — les retours d'expérience et correctifs pour le mode kiosk du navigateur, l'éprouvette WSLg en servant de première pierre ; pour Triade, le cahier des charges du journal système posé sur cas réels — le présent geste livre déjà ses premiers formats : les rapports HCL et crible, leurs champs et leurs volumes, sont les premières entrées réelles dont le journal du système tâtera le cahier des charges.

L'état de la livraison : la présente pièce (PDF et source markdown) et le kit de bac à sable version 1.0 (scripts, instruments, recette CI) sont versés au dossier `livrables/` du dossier Drive du projet ; le journal reçoit son entrée ; le bloc d'état passe à v0.4.0 — le démarrage de la phase 0. Une pièce manque et se dit : la poussée au dépôt git, faute de jeton dans le gîte durable de l'environnement de travail ce tour ; elle se fera au retour du jeton ou du connecteur.

---

# PART II — ENGLISH VERSION

## 1. The command and the scope

Phase 0 had awaited its command since the founding; it receives it. The project leadership orders the first new work move to begin: the three moves of section 7.1 of the v1.2 design document — check the reference hardware against the hardware compatibility list (HCL); build the minimal derived image through CI; run Zeta in autostart on it and screen ten reference games through Proton. To that command attaches a new field decision: the sandbox tests run **under WSL2**, the GUI being **Zeta launched from WSL2**.

This piece sets the framing of the phase thus adapted: what the sandbox is and is not, its distribution choice, the versions at the project's frontier, the three moves as implemented, the proposed list of ten reference games, the execution kit delivered alongside, the minimal image's CI recipe, the risks specific to the adaptation, and the state of the delivery. The scope stays deliberately small, as the document demands: the decision-making proof still fits in one gaming session on the real reference machine — the sandbox prepares that session, it does not replace it.

## 2. The field decision: the WSL2 sandbox

WSL2 provides a real Linux environment inside the Windows host: a genuine Linux kernel, systemd, graphics through WSLg (built-in Wayland and X11 servers, from which any program launched from WSL2 benefits — Zeta included), and the GPU through partial virtualisation (/dev/dxg device, Mesa drivers on the guest side). It is a fast iteration ground: no repartitioning, no USB stick, no reboot — the very reference machine serves as host.

What the sandbox **is not** must be said just as plainly: WSL2 is not the derived image. The kernel is the host's, not the image's; booting (systemd-boot, A/B rollbacks, ostree) does not exist in WSL2; the GPU is paravirtualised, not native. The sandbox therefore proves the system's upper layers — compatibility (C3), services (C4) and the shell (C5) — it does not prove the lower layers (C0 to C2). The division of labour follows: the WSL2 sandbox iterates on Zeta's full-screen autostart and on the ten games' functional screening; the CI builds the real image; the real reference machine renders the decision-making proof at the P0 gate, as the document defines it ("bootable image carrying full-screen Zeta + test report").

A bound of honesty completes the framing: performance measured under a paravirtualised GPU is not representative of bare metal; the sandbox's verdicts are therefore **functional** (install, launch, stability, rendering), and performance conclusions remain the bare-metal image's domain. Anti-cheat verdicts obtained inside a virtual machine can be falsely negative: declared walls remain declared walls, and EAC cases there are indicative only.

## 3. The sandbox distribution: Fedora

The sandbox distribution must be **faithful to the target**: the derived image lives in the Fedora Atomic family (Universal Blue), whose userland is Fedora's — dnf, systemd, Mesa, and the same families of package versions. Fedora 44 is the current release as of this piece (43 reached end of life on December 2, 2026); Fedora has published official WSL images since Fedora 42 ("Fedora-WSL-Base" images under `releases/N/Container/x86_64/images/`).

The choice weighed two serious candidates. **Arch** is an excellent distribution with remarkable documentation; but its **rolling** userland — another package manager (pacman), Mesa and kernel cadences and versions unlike the target image's — would add a variable instead of removing one: the sandbox would prove "Arch + Proton", not ZetaOS's userland. **Ubuntu**, whose WSL integration is the best proven, shows the same gap (Debian-family userland, apt, diverging versions). The sandbox therefore takes **Fedora**: the same package base as the target image, imported from the official WSL image. What differs remains — the host's kernel, WSL's own boot — and is precisely what the lower layers keep in charge.

## 4. The frontier versions: Zeta and Triade at latest

The leadership's command is explicit: Zeta's integration happens **at the latest published version**, with **automatic update at each new version** — and the same for Triade. The kit therefore pins no version: the installation script resolves the browser's latest published release (repository tags, release query) on every run, and the update script re-resolves and redeploys the latest version of Zeta and Triade idempotently — rerunning the script is being up to date. Zeta v2.14.0 is the current minimum at this piece's date; the kit tracks any version superseding it of its own accord.

The frontier repositories are private: the scripts take the token from the environment, never displayed, never committed — the project's discipline, the repository's `.gitignore` guard watching. The Zeta and Triade repository addresses are set in the kit's configuration file (`sandbox.env`), at each home's own store; none is guessed on their behalf.

## 5. The three moves as adapted

### 5.1 First move — the reference machine's HCL

The hardware inventory script runs on the reference machine in two passes: on the Windows side (PowerShell), the device list — GPU, processor, memory, Wi-Fi, audio, USB — with their identifiers; on the WSL2 side (bash), the state as Linux sees it — PCI bridges, the /dev/dxg device, the Vulkan report (vulkaninfo), the running kernel. The report produced (`rapport-hcl.md`, bilingual) maps each device to its expected Linux driver (amdgpu, i915, xe, Nouveau; iwlwifi, ath11k, rtw89; snd_hda_intel, snd_sof): these are the **first HCL entries**, which the document orders published from phase 0, device by device. One limit is said up front: under WSL2, GPU and USB pass through virtualisation — the Windows-side inventory is authoritative for device matching, the drivers' native trial belonging to the image's first boot.

### 5.2 Second move — the minimal derived image through CI

The CI recipe comprises a Containerfile (base of the Universal Blue family — the gaming member carries kernel, Mesa, drivers and preconfigured Proton — onto which ZetaOS adds its own layers: Zeta, the shell's autostart unit, the screening tools) and a GitHub Actions workflow that builds the OCI image and pushes it to the project's registry. This session delivers the recipe to the documentary folder; its push to the repository awaits the git token's return, absent from the work environment's durable store this turn — a missing piece, said, not silenced.

### 5.3 Third move — Zeta in autostart and the ten-game screening

Inside the sandbox: Fedora imported, systemd enabled, WSLg verified (Wayland, Vulkan), then Zeta at its latest version, launched in **full-screen autostart** by a systemd user unit — the rehearsal of the move the image must hold on the real machine. The ten-game screening goes through **umu** (the unified launcher running Proton **outside the Steam client**, with a per-game WINEPREFIX and GE-Proton auto-download): the harness installs or locates each game, launches it, holds an observation window, records logs and stability, and produces the report (`rapport-crible.md`, bilingual) — eight games proved, two declared walls.

## 6. The ten reference games

The list below is the project's proposal, amendable by the leadership: it covers the graphics range from DX9 to DX12 and native Vulkan, the anti-cheat enabled for Proton, and **two declared walls** — the document's honest map, in miniature. The proved games must be present in the reference machine's library; the leadership amends the list to its real library, the declared walls standing.

| # | Game | Graphics world | Case covered | Expected verdict |
|---|------|----------------|--------------|------------------|
| 1 | Cyberpunk 2077 | DX12 (and ray tracing) | Heavy AAA, DX12 | Playable |
| 2 | Elden Ring | DX12, EAC enabled for Proton | Publisher-enabled anti-cheat | Playable |
| 3 | The Witcher 3: Wild Hunt | DX11 (DX12 path) | DX11 reference | Playable |
| 4 | Counter-Strike 2 | Native Vulkan | Vulkan pipeline | Playable |
| 5 | DOOM Eternal | Vulkan | Vulkan AAA | Playable |
| 6 | Baldur's Gate 3 | DX11 | Contemporary title | Playable |
| 7 | Fallout: New Vegas | DX9 | DX9 legacy | Playable |
| 8 | Cuphead | DX11, 2D | Light load | Playable |
| 9 | Fortnite | Kernel EAC | Declared wall | Closed |
| 10 | Valorant | Kernel Vanguard | Declared wall | Closed |

Table 1 — The proposed ten reference games: eight proved cases and two declared walls.

## 7. The sandbox kit

| Piece | Role |
|-------|------|
| `setup-wsl2-fedora.ps1` | Windows side: readies WSL2, downloads the official Fedora WSL image, imports the dedicated distro |
| `bootstrap-sandbox.sh` | Fedora side: systemd, WSLg, Vulkan, Zeta and screening dependencies |
| `install-zeta-latest.sh` | Installs Zeta's latest version and the full-screen autostart unit |
| `update-latest.sh` | Updates Zeta and Triade to their latest versions (idempotent) |
| `hcl-inventory.ps1` / `hcl-inventory.sh` | Two-sided hardware inventory; produces `rapport-hcl.md` |
| `games-screening.sh` + `games-list.conf` | The ten-game screening through umu; produces `rapport-crible.md` |
| `sandbox.env.example` | Configuration: Zeta and Triade repositories, token, Steam library |
| `README.md` | The kit's instructions (bilingual) |

Table 2 — The WSL2 sandbox kit, version 1.0.

Usage holds in five steps: (1) run `setup-wsl2-fedora.ps1` under Windows; (2) enter the distro (`wsl -d ZetaOS-P0`); (3) run `bootstrap-sandbox.sh`; (4) set `sandbox.env` then run `install-zeta-latest.sh`; (5) run the two instruments (`hcl-inventory`, `games-screening`) and file their reports to the project journal. No token is displayed; none is committed.

## 8. The minimal derived image's CI recipe

The Containerfile derives from the Universal Blue family base (the gaming member: kernel, Mesa, drivers, preconfigured Proton — the heavy lifting done upstream, per the document) and adds the proper layers: Zeta (resolved to its latest version through the CI secret), the `zeta-shell.service` unit (the browser's full-screen Wayland session autostart), and the screening tools (umu, the report instruments). The GitHub Actions workflow builds the image (podman build) and pushes it to the project's registry with its version tags; the disk step (bootc-image-builder) stays keyed, for the P0 gate. The recipe lives in the kit delivered to `livrables/` until the repository push.

## 9. The adaptation's risks

| # | Risk | Handling |
|---|------|----------|
| 1 | Paravirtualised GPU performance gap | Sandbox verdicts limited to the functional; the real machine decides |
| 2 | Anti-cheat in a virtual machine: possible false negatives | Declared walls unchanged; EAC cases indicative only |
| 3 | WSLg differs from the native compositor (latency, full screen) | Kiosk feedback qualified as indicative until the real image |
| 4 | Host kernel ≠ image kernel | HCL limited to device matching; native trial at first boot |
| 5 | Drift between the sandbox's Fedora and the image's release | The sandbox's Fedora version settable (FEDORA_RELEASE) to the image's |
| 6 | Git token absent from the durable store this turn | CI recipe delivered to the documentary folder; repository push deferred to the token's return |

Table 3 — The risks specific to the WSL2 adaptation and their handling.

## 10. The exit gate, the spin-offs and the delivery state

The gate does not move: **P0 (3 to 4 weeks) — minimal image + full-screen Zeta + ten-game report + first spin-offs**. The expected spin-offs remain those of the document's Table 6: for Zeta, full screen and autostart proven — feedback and fixes for the browser's kiosk mode, the WSLg trial serving as first stone; for Triade, the system journal's requirements laid on real cases — the present move already delivers its first formats: the HCL and screening reports, their fields and volumes, are the first real entries from which the system journal's requirements will be drafted.

The delivery state: this piece (PDF and markdown source) and the sandbox kit version 1.0 (scripts, instruments, CI recipe) are filed to the project's Drive folder's `livrables/`; the journal receives its entry; the state block moves to v0.4.0 — phase 0's start. One piece is missing and is said: the push to the git repository, for lack of a token in the work environment's durable store this turn; it will happen at the token's or the connector's return.
