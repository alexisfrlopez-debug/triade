# Triade Browser

Navigateur leger multi-sessions optimise pour **z.ai** et **Google Drive**.
Un seul ensemble fenetre+onglets, mais **chaque session possede ses propres
cookies, son stockage et son cache** : un compte Google ou z.ai different par
onglet, sans multiplier les fenetres Chrome.

Nee de l'epreuve Triade du 18/12/2026 (session S03 - Alpha) : remplacer
plusieurs fenetres Chrome gourmandes (frappe avec plus de 10 s de latence)
par une seule fenetre, avec isolation d'identite par onglet et mise en veille
automatique des onglets en arriere-plan.

## Pourquoi c'est plus leger

- **Une seule fenetre / une seule barre d'onglets** : plus de N fenetres Chrome
  concurrentes, donc un seul jeu de processus principaux (navigateur, GPU,
  reseau) au lieu d'un par fenetre.
- **Hibernation automatique** : un onglet en arriere-plan depuis X minutes est
  decharge de la memoire (le renderer est detruit). Au clic, la page est
  rechargee telle quelle et la connexion est conservee (cookies persistants).
- **Aucune extension**, aucun service additionnel : l'interface locale est une
  page HTML privee d'acces Node ; les pages web tournent en sandbox.
- Les sessions utilisent des **partitions Chromium persistantes**
  (`persist:triade-<id>`) : les connexions survivent aux redemarrages.

## Prerequis

- Node.js 20 LTS ou plus recent (https://nodejs.org)
- npm (fourni avec Node.js)

## Installation

```bash
cd triade-browser
npm install
npm start
```

`npm install` telecharge la version binaire d'Electron (~120 Mo, une seule fois).

## Premier lancement, en 4 gestes

1. **Nouvelle session** : bouton rond "+" dans la barre d'outils (ou Ctrl+Maj+N).
   Une session = une identite isolee. Renommez-la depuis les Parametres
   (bouton triple barre) : "Perso", "Pro", "Client X"...
2. Sur l'ecran d'accueil, cliquez **z.ai - Chat** (ou **Google Drive**) avec la
   session selectionnee, puis connectez le compte correspondant.
3. **Repetez** : "+ nouvelle session" + Drive avec le deuxieme compte Google.
   Chaque session garde son propre compte, definitivement.
4. Fermez, rouvrez : tout est encore connecte. La session possede ses cookies.

Plusieurs onglets peuvent partager la meme session (meme compte, pas de
reconnexion) ou vivre dans des sessions differentes.

## Raccourcis clavier

| Raccourci | Action |
|---|---|
| Ctrl+T | Nouvel onglet |
| Ctrl+Maj+N | Nouvel onglet dans une nouvelle session isolee |
| Ctrl+W | Fermer l'onglet |
| Ctrl+Tab / Ctrl+Maj+Tab | Onglet suivant / precedent |
| Ctrl+L | Barre d'adresse |
| Ctrl+R / Ctrl+Maj+R | Recharger / sans cache |
| Alt+Gauche / Alt+Droite | Precedent / Suivant |
| F11 | Plein ecran |
| F12 | Outils de developpement (onglet actif) |
| Ctrl+Q | Quitter |
| Clic molette sur un onglet | Fermer l'onglet |

Sur macOS, remplacer Ctrl par Cmd (sauf Ctrl+Tab).

## Mise en veille (memoire)

Parametres (bouton triple barre) :
- activer / desactiver la mise en veille automatique ;
- delai : 2 a 60 minutes d'inactivite en arriere-plan (10 min par defaut).

Un onglet en veille affiche "(en veille)" et se reveille au clic.
Regle pratique : garder un delai court (5 a 10 min) sur une machine chargee.

## Ou vivent les donnees

Profil Electron de l'application (dossiers de sessions, cookies, caches) :

- Windows : `%APPDATA%\triade-browser`
- macOS : `~/Library/Application Support/triade-browser`
- Linux : `~/.config/triade-browser`

Reglages : `settings.json` ; registre des sessions : `sessions.json` ;
journal d'erreurs : `error.log`. Supprimer le dossier = remise a zero complete.
"Vider les donnees" d'une session (Parametres) la deconnecte sans toucher
aux autres.

Les telechargements sont enregistres directement dans le dossier
**Telechargements** de l'utilisateur (pas de barre de progression en v1).

## Test sans affichage (diagnostic)

```bash
TRIADE_SMOKE=1 npm run smoke        # Linux / macOS
# Windows PowerShell :
$env:TRIADE_SMOKE='1'; npm run smoke
```

L'application demarre en headless, cree la fenetre et l'onglet initial, puis
se termine apres 4 secondes en affichant `TRIADE_SMOKE_OK` si tout est sain.

## Construire un executable (optionnel)

```bash
npm i -D electron-builder
npx electron-builder --win     # ou --mac, --linux
```

L'installateur arrive dans `dist/`.

## Architecture (pour le RETEX)

```
main.js      processus principal : fenetre, sessions (partitions persistantes),
             vues WebContentsView par onglet, hibernation, menu, IPC
preload.js   pont contextBridge : API window.triade (invoke + evenements)
renderer/    interface locale : index.html, styles.css, app.js
             (barre d'onglets, barre d'adresse, accueil, parametres)
```

- Isolation : `partition: "persist:triade-<sessionId>"` par session ;
  `sandbox: true`, `nodeIntegration: false`, pas de preload pour les pages web.
- Hibernation : destruction de la vue (`webContents.destroy/close`), URL
  memorisee, recreation au clic avec la meme partition (reconnexion transparente).
- Telechargements : gestionnaire `will-download` par session, sinon Electron
  les annule silencieusement.
- Etat : le processus principal pousse l'etat complet a l'UI (`state:sync`)
  apres chaque evenement de navigation ou action ; l'UI ne garde aucune
  donnee critique.

## Limites v1

- Pas de restauration des onglets au redemarrage (les sessions, elles, persistent).
- Pas de barre de progression des telechargements.
- Pas d'indicateur audio : un onglet en veille couperait un son en cours
  (allonger le delai ou desactiver la veille en ce cas).
- La baseline Electron reste un Chromium complet : le gain vient surtout de
  la fin du multi-fenetres, de l'hibernation et de l'absence d'extensions.
