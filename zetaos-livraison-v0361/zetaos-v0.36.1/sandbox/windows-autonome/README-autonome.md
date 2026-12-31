# LISEZMOI — LA PIÈCE AUTONOME · THE AUTONOMOUS PIECE

*(ZetaOS phase 0 — la pièce `ZetaOS-phase0-autonome-v1.3.zip` ; l'exe `zetaos-phase0-autonome.exe` porte l'empreinte md5 `a4def481ee1f95470e8de3c8be20dfc1` (226 304 octets). Les deux langues du projet, le français puis l'anglais. · ZetaOS phase 0 — the `ZetaOS-phase0-autonome-v1.3.zip` piece; the exe `zetaos-phase0-autonome.exe` carries md5 `a4def481ee1f95470e8de3c8be20dfc1` (226,304 bytes). The project's two languages, French then English.)*

---

*(v1.6 — 29/12/2026 : le kit installe l'AppImage Linux OFFICIEL de la sortie (empreinte vérifiée), l'enveloppe zeta-shell règle DISPLAY toujours et place les drapeaux Chromium AVANT l'application (le séparateur -- les cachait : la GUI mourait à « Missing X server or $DISPLAY »), et la pièce vérifie que l'unité survit en consignant son journal — voir le CHANGELOG v0.14.0. · v1.6: the kit installs the release's OFFICIAL Linux AppImage (fingerprint verified), the zeta-shell wrapper always sets DISPLAY and places the Chromium switches BEFORE the application (the -- separator was hiding them: the GUI died at "Missing X server or $DISPLAY"), and the piece verifies the unit survives by consigning its journal — see CHANGELOG v0.14.0.)*

*(v1.4 — 29/12/2026 : la pièce se livre dans le KIT COMPLET `ZetaOS-phase0-kit-complet-v1.4.zip`, avec `LANCER-ZetaOS.bat` en lancement 0 clic ; la v1.4 pose le jeton git dans la distro, embarque un `sandbox.env` par défaut et reprend le `passerelle.txt` d'un kit précédent — voir le CHANGELOG v0.12.0. Les sept étapes ci-dessous demeurent. · v1.4: the piece ships in the ALL-IN-ONE KIT with `LANCER-ZetaOS.bat` as its zero-click launcher; v1.4 lays the git token inside the distro, embeds a default `sandbox.env` and reuses an earlier kit's `passerelle.txt` — see CHANGELOG v0.12.0. The seven steps below stand.)*

## VERSION FRANÇAISE

### CE QUE LA PIÈCE FAIT

L'autonome exécute la phase 0 en un seul geste, sans menu ni question — un double-clic et rien d'autre :

1. **Vérifications** — WSL présent, distro `ZetaOS-P0` présente ; `wsl --version` consigné au journal ;
2. **Le bac à sable** — la distro absente est installée de zéro (image WSL officielle de Fedora 44 importée, bootstrap systemd/WSLg/Vulkan/umu, redémarrage de la seule distro — `wsl --terminate ZetaOS-P0` — puis Zeta installé si `sandbox.env` est présent) ; la distro présente mais incomplète reçoit son bootstrap ;
3. **Zeta à sa dernière version** — mise à jour idempotente vers les dernières versions publiées de Zeta et Triade (requiert `sandbox.env`) ; la version tenue est consignée ;
4. **La GUI** — Zeta démarre plein écran sous WSLg par son unité systemd `zeta-shell` (machinectl, utilisateur `zeta`), avec repli sur le lancement direct détaché ; la chaîne continue pendant qu'elle vit ;
5. **Le rapport HCL double face** — l'inventaire Windows (`hcl-inventory.ps1`) puis l'état Linux et la mise en correspondance (`hcl-inventory.sh`) : `rapport-hcl-windows.json`, `rapport-hcl-windows.md`, `rapport-hcl-linux.json`, `rapport-hcl.md` ;
6. **Le crible des dix jeux** — `games-screening.sh` par umu (Proton hors du client Steam), journaux dans `journaux/`, rapport `rapport-crible.md` ;
7. **La consignation** — chaque pièce (synthèse, journal d'exécution, rapports, journaux) est envoyée au dossier Drive dédié **/ZetaOS/rapports**, un sous-dossier par passe (horodatage `AAAAMMJJ-HHMMSS`), l'index `INDEX-rapports.md` tenu à jour — puis bilan bilingue et fermeture automatique.

Les rapports demeurent aussi en local : `Documents\ZetaOS-P0\rapports\<passe>\`.

La pièce est **autosuffisante** : les neuf scripts du kit v1.4 et le code de la passerelle sont embarqués dans l'exe et déployés à chaque passe — aucune extraction préalable, aucune dépendance à installer (Windows 10 2004+/11, WSL 2.x et PowerShell suffisent). Elle est **neutre** : aucun jeton n'y est enfoui ; la consignation passe par la passerelle décrite ci-dessous.

### L'USAGE

```
zetaos-phase0-autonome.exe                  la passe complète (défaut)
zetaos-phase0-autonome.exe --sans-crible    sans le crible des dix jeux
zetaos-phase0-autonome.exe --sans-gui       sans lancer Zeta
zetaos-phase0-autonome.exe --self-test      l'autotest (WSL, distro, passerelle)
zetaos-phase0-autonome.exe --installer-passerelle   le réglage assisté de la passerelle
zetaos-phase0-autonome.exe --passerelle <URL> <clé>  écrit passerelle.txt puis teste
zetaos-phase0-autonome.exe --aide           l'aide
```

La fenêtre de la passe complète se ferme d'elle-même après quinze secondes — aucun clic requis ; les commandes de réglage laissent trente secondes (une touche abrège).

### LA PASSERELLE DRIVE — LE RÉGLAGE ASSISTÉ (UNE FOIS POUR TOUTES)

La consignation au dossier Drive dédié demande un geste unique (environ trois minutes, jamais à refaire). Le plus simple :

1. Lancer **`zetaos-phase0-autonome.exe --installer-passerelle`** — le code de la passerelle (`passerelle-drive.gs`) est posé à côté de l'exe, le modèle `passerelle-modele.txt` aussi, et script.google.com s'ouvre dans le navigateur ;
2. Sur script.google.com (connecté au compte propriétaire du dossier /ZetaOS) : **Nouveau projet** → coller le code de `passerelle-drive.gs` ;
3. **Déployer → Nouveau déploiement → Application Web** :
   - **Exécuter en tant que : Moi** ;
   - **Qui a accès : Tout le monde** ;
4. Autoriser l'accès à Drive ;
5. Copier l'URL fournie — **elle finit par `/exec`** ;
6. Revenir dans la console et lancer :
   **`zetaos-phase0-autonome.exe --passerelle https://script.google.com/macros/s/.../exec <clé>`**

La commande écrit `passerelle.txt` à côté de l'exe (l'URL en ligne 1, la clé partagée en ligne 2 — depuis la v1.3, la clé se donne à la suite de l'URL : `--passerelle <URL> <clé>`, la clé étant celle de l'actuel `passerelle.txt`, ligne 2 ; la pièce v1.3 ne porte aucune clé par défaut embarquée) puis teste la passerelle sur-le-champ. Sans ce réglage, la passe s'exécute intégralement et les rapports demeurent locaux — le message final dit où ils sont.

**Pourquoi une passerelle** — le mur est nommé : un compte de service Google lit et crée des dossiers dans un Drive partagé, mais **ne peut posséder aucun fichier** (« Service Accounts do not have storage quota ») ; tout envoi direct est refusé (403). Le script déployé, exécuté au nom du propriétaire, écrit les pièces au dossier dédié — la clé partagée borne l'accès à l'URL seule. Le dossier /ZetaOS restant privé, la pièce `passerelle.txt` se garde comme une pièce d'identification : à côté de l'exe, jamais dans le dépôt.

### DÉTAILS ET DÉPANNAGE

- **L'autotest** (`--self-test`) dit en trois lignes si WSL, la distro et la passerelle répondent ; l'étape 3 **nomme la cause exacte** d'une passerelle injoignable et le geste qui la répare ; depuis la v1.2, la réponse de la passerelle se lit au fil exact d'Apps Script ;
- **La correction v1.3 — le kit embarqué passe au v1.4.** La passe `20261228-152856` sur la machine de référence tombait encore au bootstrap sur « No matching distribution found for umu-launcher », puis au crible sur « umu-run not found » (code 1) : la pièce v1.2 embarque en octets les scripts du kit v1.2 et les redépose à chaque passe — le maillon [4/8] corrigé au kit v1.3 ne touchait jamais la distro. La v1.3 embarque le kit v1.4 : au maillon [4/8], curl dépose **le paquet officiel de la sortie publiée** d'umu-launcher (RPM Fedora 44 : `umu-launcher-1.4.4.fc44.x86_64.rpm`), `sha256sum` le vérifie à l'empreinte consignée, dnf l'installe avec ses dépendances des dépôts Fedora — rien ne se compile ; la construction source demeure le repli. L'exemple `sandbox.env` embarqué porte désormais la valeur quotée. Le geste sur un bac à sable déjà installé : remplacer l'exe par la v1.3 et relancer la passe — le maillon manquant se joue de lui-même ; la passerelle déployée et le `passerelle.txt` en place demeurent tels quels ;
- **La correction v1.2** — le fil réel, éprouvé au ping : le POST atteint `/exec` et **exécute** le script ; la réponse, elle, se lit **en GET** à l'URL du 302 (`script.googleusercontent.com`) — l'y re-POSTer vaut 405. La v1.1 re-POSTait le corps après le saut : la consignation **réussissait** (les pièces tombaient au dossier dédié — la passe du 28/12 au dossier `rapports/` le prouve) mais le verdict seul était faux — « INJOIGNABLE (http 405) ». La v1.2 suit le fil exact et rend le verdict vrai ; le même fil sert le ping de l'autotest et la consignation des rapports — aucun réglage à refaire, la passerelle déployée demeure telle quelle ;
- **Les signes et leurs causes** (vérifiés contre les réponses réelles de Google) :

| Signe | Cause | Le geste |
|---|---|---|
| `INJOIGNABLE (http 405)` suivi d'une page HTML | l'URL est celle d'une **page** (script.google.com sans déploiement) — ou l'exe est un v1.1 : sa réponse était relue en POST à l'URL du 302, qui ne la sert qu'au GET | reprendre l'URL du déploiement (`/exec`) ; puis, si le bandeau porte v1.1, prendre la v1.2 |
| `URL INADEQUATE` — lien d'un dossier Drive | l'URL du dossier /ZetaOS a été collée au lieu de celle de la web app | idem |
| `INJOIGNABLE (http 404)` | l'URL `/exec` n'existe pas (faute de frappe, déploiement supprimé) | redéployer et recoller l'URL |
| `INJOIGNABLE (http 401)` | l'URL est celle de l'**éditeur** Apps Script, pas du déploiement | prendre l'URL du bouton Déployer |
| La réponse est une page de connexion | le déploiement n'est pas réglé sur **Tout le monde** | nouveau déploiement, accès : Tout le monde |
| `CLE REFUSEE (http 200)` | la web app répond mais la clé diffère | `--passerelle <URL> <clé>` avec la clé de `passerelle-modele.txt` |
| `umu-run not found` au crible, ou `No matching distribution found for umu-launcher` au bootstrap | l'exe est une v1.2 : elle embarque le bootstrap v1.2 et sa voie pipx, morte — le paquet n'existe pas au PyPI | prendre la v1.3 (le paquet officiel se pose au maillon [4/8]) puis relancer la passe |
| `[NOTE] Zeta absent du bac a sable - la GUI restera fermee` | `sandbox.env` absent à côté de l'exe, ou `ZETA_REPO_URL` vide dans ce fichier ; un dépôt privé demande en outre le jeton git dans la distro | poser `sandbox.env` à côté de l'exe avec l'adresse du dépôt de Zeta ; poser le jeton à `/root/.zetaos/token_git.txt` dans la distro ; relancer la passe |
| `syntax error near unexpected token '('` au crible | l'exe est une v1.2 : son exemple `sandbox.env` embarqué porte la valeur non quotée, et aucun `sandbox.env` n'est posé à côté de l'exe | prendre la v1.3 (l'exemple embarqué est quoté) ou poser un `sandbox.env` à côté de l'exe |

- **Premier amorçage après installation** : la chaîne redémarre la distro elle-même (`wsl --terminate ZetaOS-P0` — les autres distros de la machine ne sont pas touchées) pour charger systemd, puis continue ;
- **SmartScreen** : l'exe n'étant pas signé, Windows peut demander « Informations complémentaires → Exécuter quand même » au premier lancement ;
- **La GUI ne s'ouvre pas** : vérifier WSLg (`wsl --update`, WSL 2.x récent) et la présence de Zeta (`wsl -d ZetaOS-P0 -- ls /opt/zeta`) ;
- **Reconstruire la pièce** : `bash source/construire.sh <dossier-du-kit>` avec la même chaîne que le lanceur v1.2 (`zig cc -target x86_64-windows-gnu`, zig 0.13) ; le script embarque les neuf scripts du kit v1.4, le code de la passerelle, et génère la clé par défaut depuis un fichier local (quatrième argument, par défaut `../.cle-passerelle.txt` — jamais commis ; absent, `--passerelle` exige la clé explicite) — la pièce v1.3 livrée fut construite sans fichier de clé : aucune clé par défaut n'y est embarquée.

### LES FICHIERS À CÔTÉ DE L'EXE (OPTIONNELS)

| Fichier | Rôle |
|---|---|
| `passerelle.txt` | ligne 1 : l'URL de la web app ; ligne 2 : la clé partagée — sans lui, rapports locaux seulement |
| `sandbox.env` | les adresses des dépôts (Zeta, Triade) — requis pour installer/mettre à jour Zeta sur une machine neuve ; `ZETA_REPO_URL` doit porter l'adresse du dépôt du navigateur Zeta (vide dans le modèle : aucune adresse n'est devinée) ; dépôt privé : le jeton git se pose dans la distro à `/root/.zetaos/token_git.txt` ; le fichier ne se committe jamais |

---

## ENGLISH VERSION

### WHAT THE PIECE DOES

The autonomous piece runs phase 0 in a single move, no menu, no question — one double-click and nothing more:

1. **Checks** — WSL present, `ZetaOS-P0` distro present; `wsl --version` recorded to the log;
2. **The sandbox** — a missing distro is installed from scratch (official Fedora 44 WSL image imported, systemd/WSLg/Vulkan/umu bootstrap, a restart of that distro alone — `wsl --terminate ZetaOS-P0` — then Zeta installed should `sandbox.env` be present); a present but incomplete distro receives its bootstrap;
3. **Zeta at its latest version** — idempotent update to the latest published versions of Zeta and Triade (`sandbox.env` required); the held version is recorded;
4. **The GUI** — Zeta starts full-screen under WSLg through its `zeta-shell` systemd unit (machinectl, user `zeta`), with a fallback to a direct detached launch; the chain carries on while it lives;
5. **The two-sided HCL report** — the Windows inventory (`hcl-inventory.ps1`) then the Linux-side state and mapping (`hcl-inventory.sh`): `rapport-hcl-windows.json`, `rapport-hcl-windows.md`, `rapport-hcl-linux.json`, `rapport-hcl.md`;
6. **The ten-games screening** — `games-screening.sh` through umu (Proton outside the Steam client), logs in `journaux/`, the `rapport-crible.md` report;
7. **The consignment** — every piece (summary, execution log, reports, logs) is sent to the dedicated Drive folder **/ZetaOS/rapports**, one subfolder per run (`YYYYMMDD-HHMMSS` stamp), the `INDEX-rapports.md` index kept current — then a bilingual summary and automatic closing.

The reports also remain local: `Documents\ZetaOS-P0\rapports\<run>\`.

The piece is **self-contained**: the kit v1.4's nine scripts and the gateway's code are embedded in the exe and deployed at every run — no prior extraction, no dependency to install (Windows 10 2004+/11, WSL 2.x and PowerShell suffice). It is **neutral**: no token is embedded; consignment goes through the gateway below.

### USAGE

```
zetaos-phase0-autonome.exe                  the full run (default)
zetaos-phase0-autonome.exe --sans-crible    without the ten-games screening
zetaos-phase0-autonome.exe --sans-gui       without launching Zeta
zetaos-phase0-autonome.exe --self-test      the self-test (WSL, distro, gateway)
zetaos-phase0-autonome.exe --installer-passerelle   the assisted gateway setup
zetaos-phase0-autonome.exe --passerelle <URL> <key>  write passerelle.txt then test
zetaos-phase0-autonome.exe --aide           the help
```

The full run's window closes by itself after fifteen seconds — no click required; the setup commands allow thirty seconds (a key shortens the wait).

### THE DRIVE GATEWAY — THE ASSISTED SETUP (ONCE AND FOR ALL)

Consignment to the dedicated Drive folder asks for a single gesture (about three minutes, never to be redone). The simplest path:

1. Run **`zetaos-phase0-autonome.exe --installer-passerelle`** — the gateway's code (`passerelle-drive.gs`) is laid beside the exe, the `passerelle-modele.txt` model too, and script.google.com opens in the browser;
2. On script.google.com (signed in with the /ZetaOS folder's owning account): **New project** → paste the `passerelle-drive.gs` code;
3. **Deploy → New deployment → Web app**:
   - **Execute as: Me**;
   - **Who has access: Anyone**;
4. Authorise Drive access;
5. Copy the provided URL — **it ends with `/exec`**;
6. Come back to the console and run:
   **`zetaos-phase0-autonome.exe --passerelle https://script.google.com/macros/s/.../exec <key>`**

The command writes `passerelle.txt` beside the exe (the URL on line 1, the shared key on line 2 — from v1.3 the key follows the URL: `--passerelle <URL> <key>`, the key being the current `passerelle.txt`'s, line 2; the v1.3 piece carries no embedded default key) then puts the gateway to the test at once. Without this setup, the run executes in full and the reports stay local — the closing message says where they are.

**Why a gateway** — the wall is named: a Google service account reads and creates folders in a shared Drive, but **can own no file** ("Service Accounts do not have storage quota"); every direct upload is refused (403). The deployed script, executed in the owner's name, writes the pieces to the dedicated folder — the shared key bounds access to the URL alone. The /ZetaOS folder remaining private, the `passerelle.txt` piece is kept like a piece of identification: beside the exe, never in the repository.

### DETAILS AND TROUBLESHOOTING

- **The self-test** (`--self-test`) says in three lines whether WSL, the distro and the gateway answer; step 3 **names the exact cause** of an unreachable gateway and the gesture that repairs it; from v1.2 the gateway's answer is read along Apps Script's exact wire;
- **The v1.3 correction — the embedded kit moves to v1.4.** Run `20261228-152856` on the reference machine still fell at the bootstrap on "No matching distribution found for umu-launcher", then at the screening on "umu-run not found" (code 1): the v1.2 piece embeds the kit v1.2's scripts byte for byte and deploys them at every run — the link [4/8] corrected in kit v1.3 never reached the distro. v1.3 embeds kit v1.4: at link [4/8], curl lays down **umu-launcher's published release official package** (Fedora 44 RPM: `umu-launcher-1.4.4.fc44.x86_64.rpm`), `sha256sum` verifies it against the recorded fingerprint, dnf installs it with its dependencies from the Fedora repositories — nothing is compiled; the source build remains the fallback. The embedded `sandbox.env` example now carries the quoted value. The gesture on an already installed sandbox: replace the exe with v1.3 and run the pass again — the missing link plays by itself; the deployed gateway and the `passerelle.txt` in place stand as they are;
- **The v1.2 correction** — the live wire, proven with the ping: the POST reaches `/exec` and **runs** the script; the answer itself is read **with a GET** at the 302's URL (`script.googleusercontent.com`) — re-POSTing there earns a 405. v1.1 re-POSTed the body after the hop: the consignment **succeeded** (the pieces landed in the dedicated folder — the 28/12 run in the `rapports/` folder proves it) but the verdict alone was wrong — "UNREACHABLE (http 405)". v1.2 follows the exact wire and renders a true verdict; the same wire serves the self-test's ping and the reports' consignment — no setup to redo, the deployed gateway stands as it is;
- **The signs and their causes** (checked against Google's actual answers):

| Sign | Cause | The gesture |
|---|---|---|
| `UNREACHABLE (http 405)` followed by an HTML page | the URL is a **page's** (script.google.com without a deployment) — or the exe is a v1.1: its answer was re-read with a POST at the 302's URL, which serves it to a GET only | take back the deployment's URL (`/exec`); then, should the banner carry v1.1, take v1.2 |
| `UNSUITABLE URL` — a Drive folder link | the /ZetaOS folder's URL was pasted instead of the web app's | same |
| `UNREACHABLE (http 404)` | the `/exec` URL does not exist (typo, deleted deployment) | redeploy and repaste the URL |
| `UNREACHABLE (http 401)` | the URL is the Apps Script **editor's**, not the deployment's | take the URL from the Deploy button |
| The answer is a sign-in page | the deployment is not set to **Anyone** | new deployment, access: Anyone |
| `KEY REFUSED (http 200)` | the web app answers but the key differs | `--passerelle <URL> <key>` with the key from `passerelle-modele.txt` |
| `umu-run not found` at the screening, or `No matching distribution found for umu-launcher` at the bootstrap | the exe is a v1.2: it embeds the v1.2 bootstrap and its dead pipx route — the package does not exist at PyPI | take v1.3 (the official package is laid at link [4/8]) then run the pass again |
| `[NOTE] Zeta absent du bac a sable - la GUI restera fermee` | no `sandbox.env` beside the exe, or `ZETA_REPO_URL` empty in that file; a private repository further asks for the git token inside the distro | lay `sandbox.env` beside the exe with the Zeta repository's address; lay the token at `/root/.zetaos/token_git.txt` inside the distro; run the pass again |
| `syntax error near unexpected token '('` at the screening | the exe is a v1.2: its embedded `sandbox.env` example carries the unquoted value, and no `sandbox.env` is laid beside the exe | take v1.3 (the embedded example is quoted) or lay a `sandbox.env` beside the exe |

- **First boot after installation**: the chain restarts the distro by itself (`wsl --terminate ZetaOS-P0` — the machine's other distros are untouched) to load systemd, then carries on;
- **SmartScreen**: the exe being unsigned, Windows may ask "More info → Run anyway" at the first launch;
- **The GUI does not open**: check WSLg (`wsl --update`, a recent WSL 2.x) and Zeta's presence (`wsl -d ZetaOS-P0 -- ls /opt/zeta`);
- **Rebuilding the piece**: `bash source/construire.sh <kit-folder>` with the same toolchain as the v1.2 launcher (`zig cc -target x86_64-windows-gnu`, zig 0.13); the script embeds the kit v1.4's nine scripts, the gateway's code, and generates the default key from a local file (fourth argument, by default `../.cle-passerelle.txt` — never committed; absent, `--passerelle` requires the explicit key) — the delivered v1.3 piece was built without a key file: no default key is embedded in it.

### FILES BESIDE THE EXE (OPTIONAL)

| File | Role |
|---|---|
| `passerelle.txt` | line 1: the web app's URL; line 2: the shared key — without it, local reports only |
| `sandbox.env` | the repositories' addresses (Zeta, Triade) — required to install/update Zeta on a fresh machine; `ZETA_REPO_URL` must carry the Zeta browser repository's address (empty in the model: no address is guessed); private repository: the git token is laid inside the distro at `/root/.zetaos/token_git.txt`; never committed |
