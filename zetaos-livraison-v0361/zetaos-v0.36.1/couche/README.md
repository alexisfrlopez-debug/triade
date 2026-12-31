# La Couche ZetaOS · The ZetaOS Layer (v1.3.0)

**ZetaOS sur n'importe quel Linux** — dans le domicile de l'utilisateur, sans droit administrateur : le cœur TRIADE, la session de bureau ZetaOS, le confinement du monde Windows, la sauvegarde chiffrée côté client, le mode focus et le diagnostic. Toute distribution (apt, dnf, pacman, zypper, apk, nix, portage…), avec systemd ou sans, sous X11 ou Wayland. L'Image ZetaOS (dérivée de Bazzite, immuable) reste la forme intégrée ; la Couche est la forme portable — et le produit réutilisable.

**ZetaOS on any Linux** — in the user's home, without administrator rights: the TRIADE core, the ZetaOS desktop session, the Windows world's confinement, the client-side encrypted backup, the focus mode and the diagnosis. Every distribution, with or without systemd, under X11 or Wayland. The ZetaOS Image (derived from Bazzite, immutable) remains the integrated form; the Layer is the portable form — and the reusable product.

## Poser · Laying

```bash
# sans le navigateur (le cœur, la session, les outils) · without the browser (core, session, tools)
./installer.sh --prefix ~/.local --without-zeta
# avec Zeta : le dépôt du navigateur et son jeton viennent de l'environnement, jamais affichés
# with Zeta: the browser's repository and token come from the environment, never displayed
ZETA_REPO_URL=https://github.com/<compte>/<depot>.git ZETA_TOKEN_FILE=~/jeton.txt ./installer.sh
```

`installer.sh` détecte la distribution, le gestionnaire de paquets, systemd, l'affichage, WSL ; il pose le cœur TRIADE (`~/.local/share/zetaos/triade`, signature Ed25519, enveloppe des clés), les outils (`~/.local/bin/triade`, `zetaos-session`, `zetaos-confine`, `zetaos-focus`, `zetaos-doctor`, `zetaos-triade-anchor`), les fichiers de session (`wayland-sessions/` et `xsessions/`), le minuteur systemd quand il existe, et Zeta depuis sa sortie publiée (`linux-vX.Y.Z`, AppImage, sha256 vérifié contre le digest publié, extrait sans FUSE).

`installer.sh` detects the distribution, the package manager, systemd, the display, WSL; it lays the TRIADE core, the tools, the session files, the systemd timer where it exists, and Zeta from its published release.

## Ouvrir · Opening

- **Session entière** : se déconnecter, choisir « ZetaOS » au gestionnaire de connexion (GDM, SDDM, LightDM). · **Whole session**: log out and choose "ZetaOS" at the display manager.
- **Dans le bureau courant** : `~/.local/bin/zetaos-session --windowed`. · **Inside the current desktop**: `zetaos-session --windowed`.
- **Sous WSL** : `wsl.exe -d <distro> -u <utilisateur> -- ~/.local/bin/zetaos-session` depuis Windows — la fenêtre reste ouverte tant que cette commande vit. · **Under WSL**: run the same from Windows; the window stays open while the command lives.

La session vérifie le journal TRIADE, consigne l'ouverture, écrit l'ancre, contrôle que le profil est inscriptible, puis essaie l'échelle de lancement (Wayland d'abord — l'isolation de l'affichage —, puis X11, puis X11 sans GPU ; le barreau sans bac à sable n'existe que derrière le magasin d'exception détenu par root) : le premier mode qui survit quinze secondes reste, chaque mort est consignée avec ses preuves (`~/.local/state/zetaos/session/`).

The session verifies the TRIADE journal, records the opening, writes the anchor, checks the profile is writable, then tries the launching ladder: the first mode surviving fifteen seconds stays, every death is recorded with its evidence.

## Les outils · The tools

| Outil · Tool | Rôle · Role |
|---|---|
| `triade` | Le journal chaîné, scellé, signé ; les sessions IA à effacement par destruction de clé ; l'export chiffré, l'ancrage chez un journal de transparence (`triade --help`, `SPEC-v2.md` du module) · The chained, sealed, signed journal; AI sessions erased by key destruction; the encrypted export; anchoring at a transparency log |
| `zetaos-confine -- <programme>` | Lance un programme Windows sans jamais lui montrer le profil du shell, le domicile TRIADE, les jetons, `~/.ssh`, `~/.gnupg` — un domicile factice et un préfixe Wine **par bouteille** (`--bottle`), un seul dossier d'échange (`--exchange`), le GPU et le son, le réseau à la demande (`--share-net`) ; **affichage isolé** : le socket Wayland seul entre au bac, `DISPLAY`, `DBUS_SESSION_BUS_ADDRESS` et `AT_SPI_BUS_ADDRESS` en sont retirés (`--allow-x11`, consigné au journal, pour une session X11) ; sans bubblewrap ni utilisateur dédié, refus nommé — l'exception exige un fichier posé à la main (`confine.allow-unconfined`, mode 0600) **et** le drapeau `--allow-unconfined`, consignée, jamais mémorisée, jamais une variable d'environnement. `--probe` prouve le cloisonnement sur la machine : un marqueur du vrai domicile et du domicile TRIADE doit être invisible du bac · Runs a Windows program without ever showing it the shell profile, the TRIADE home, the tokens — a fake home and a Wine prefix per bottle, a single exchange folder, the GPU and the sound, the network on request; without bubblewrap nor the dedicated user, a named refusal. `--probe` proves the confinement on the machine: a marker from the real home and the TRIADE home must be invisible from the sandbox |
| `zetaos-sync` | La sauvegarde **chiffrée côté client** : un dépôt `crypt` rclone chiffre noms et contenus AVANT l'envoi ; les secrets (0600, hors du profil) voyagent par l'environnement du seul processus ; sans dépôt chiffré, la sauvegarde refuse de partir · The **client-side encrypted** backup: an rclone `crypt` remote encrypts names and contents BEFORE upload; the secrets (0600, off the profile) travel through the single process's environment; without an encrypted remote, the backup refuses to leave |
| `zetaos-focus -- <programme>` | Le mode focus jeu : le jeu dans son propre compositeur (gamescope) ; le shell reste en mémoire, hors du chemin d'affichage · The game focus mode: the game in its own compositor; the shell stays in memory, off the display path |
| `zetaos-doctor` | La posture dite sans rien taire : LUKS, SELinux/AppArmor, ntsync, **état réel du bac à sable et défaut d'isolation de l'affichage**, journal, **résidu d'effacement**, **lieu et âge de l'ancre**, **reçus du journal de transparence**, branche d'Electron et **plancher calculé par la date** (`electron-releases.tsv`), place des jetons, sauvegarde (**clés dans une sauvegarde**, âge de la synchronisation), **serveurs d'IA et leur mode d'écoute** ; un défaut vaut un code de sortie non nul (`--json` : état structuré) · The posture told, hiding nothing; a defect yields a non-zero exit code |
| `zetaos-triade-anchor` | Vérifie le journal et écrit l'ancre **hors de l'arbre de la Couche** (`~/ZetaOS-ancres`, jamais auprès des clés) — à recopier ailleurs ; `--rekor` la soumet au journal de transparence public, geste explicite · Verifies the journal and writes the anchor **outside the Layer's tree** (`~/ZetaOS-ancres`, never beside the keys) — to be copied elsewhere; `--rekor` submits it to the public transparency log, an explicit gesture |

## Épreuves · Trials

```bash
couche/tests/run-tests.sh       # les épreuves se tiennent sur la machine où elles tournent (bubblewrap et rclone réels quand ils y vivent)
triade/tests : python3 tests/run.py             # 194 épreuves · 194 trials ; conformity/run.py : la suite gelée · the frozen suite (--backend python : la voie pure · the pure route)
python3 tools/manifeste-epreuves.py        # les comptes naissent des harnais · counts are born from the harnesses
python3 tools/verif-coherence-docs.py     # aucune pièce ne cite un compte hors manifeste · no piece quotes a count off the manifest
```

Éprouvée le 29/12/2026 sur Debian 13 (x86_64, sans systemd utilisateur, sous Xvfb) : installation, session vivante avec Zeta 2.31.0 officiel (AppImage, sha256 vérifié) en mode kiosk, programme de remplacement vivant puis mourant (code et preuve consignés), politique de confinement, ancre, altération détectée, diagnostic en français et en anglais ; au soir, **sous bubblewrap et rclone réels** (versions à la fiche d'environnement du manifeste · versions in the manifest's environment sheet) : la sonde du bac (le vrai domicile et le domicile TRIADE invisibles du bac, le domicile factice et l'échange seuls en écriture) et l'aller-retour de la sauvegarde chiffrée (noms et contenus chiffrés chez le fournisseur, restauration identique à l'original) — 103 réussites, 0 échec, 3 sauts dits.

Proven on 29/12/2026 on Debian 13 (x86_64, no user systemd, under Xvfb): installation, session alive with the official Zeta 2.31.0 in kiosk mode, a stand-in program alive then dying (code and evidence recorded), confinement policy, anchor, alteration detected, diagnosis in French and English; in the evening, **under real bubblewrap and rclone** (versions in the manifest's environment sheet): the sandbox probe (the real home and the TRIADE home invisible from the sandbox, the fake home and the exchange alone writable) and the encrypted backup round trip (names and contents encrypted at the provider's, restoration identical to the original) — 103 passes, 0 failures, 3 told skips.

L'épreuve réelle a nommé une faute que le faux bwrap ne pouvait pas voir : `--unshare-pids` n'existe pas (c'est `--unshare-pid`). · The real trial named a fault the fake bwrap could not see: `--unshare-pids` does not exist (it is `--unshare-pid`).

## Ce que la Couche exige · What the Layer requires

bash, coreutils, sed, grep, python3 ≥ 3.8 ; pour Zeta : curl ou wget, sha256sum ou shasum, git. Recommandés : `bubblewrap` (confinement), `gamescope` (mode focus), un compositeur Wayland (KWin, Weston) si la session se veut native Wayland — sinon la session passe par X11. Aucun droit administrateur n'est requis ; les outils système se posent avec le gestionnaire de paquets de la distribution.

bash, coreutils, sed, grep, python3 ≥ 3.8; for Zeta: curl or wget, sha256sum or shasum, git. Recommended: bubblewrap, gamescope, a Wayland compositor for a native Wayland session — otherwise the session goes through X11. No administrator rights are required.
