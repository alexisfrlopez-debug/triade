# Triade Browser v1.2.0

Navigateur leger multi-sessions, optimise pour z.ai et Google Drive.
Chaque session possede ses propres cookies et son stockage isole : vous pouvez
ouvrir plusieurs comptes du meme site en parallele, sans contamination.

## Nouveautes de la v1.2.0

1. **Exe d'installation + exe portable** : `npm run dist` produit deux fichiers
   dans `dist\` — `Triade-Setup-1.2.0.exe` (installateur classique : dossier au
   choix, raccourci bureau et menu Demarrer) et `Triade-1.2.0-portable.exe`
   (autonome, aucune installation, se lance ou vous voulez). Voir ci-dessous
   « Fabriquer l'exe ».
2. **Restauration au demarrage** : au prochain lancement, Triade rouvre les
   onglets qui etaient ouverts a la fermeture, sur l'onglet actif, a la meme
   position et taille de fenetre (y compris si elle etait maximisee). Les
   onglets d'arriere-plan reviennent en veille — comme l'hibernation existante :
   la page se recharge au clic, connexion conservee, memoire non gaspillee.
3. **Renommage des sessions plus accessible** : sur la page de demarrage,
   survolez une puce et cliquez sur le crayon (ou double-cliquez / clic droit
   sur la puce) ; dans la barre d'outils, cliquez sur le badge de session
   (pastille coloree) ; et toujours Parametres > Sessions > Renommer.
   Le nouveau nom s'affiche partout immediatement, les connexions ne changent pas.

## Fabriquer l'exe (Windows)

Prerequis : Node.js LTS (https://nodejs.org) et le dossier du projet decompresse.

```powershell
cd C:\Users\Alek\Downloads\triade-browser-v1.1.0\triade-browser   # ou votre dossier
npm install          # installe electron, sql.js et electron-builder
npm run dist         # fabrique les deux exe dans dist\
```

Resultat dans `dist\` :
- `Triade-Setup-1.2.0.exe` : installateur (assistant, dossier modifiable,
  raccourcis bureau + menu Demarrer, donnees conservees a la desinstallation) ;
- `Triade-1.2.0-portable.exe` : version autonome, aucun fichier copie ailleurs.

### Si le telechargement echoue pendant la fabrication

electron-builder recupere des archives (electron, NSIS...) depuis GitHub ; si
GitHub est lent ou bloque, forcez les miroirs avant `npm run dist` :

```powershell
$env:ELECTRON_MIRROR = "https://npmmirror.com/mirrors/electron/"
$env:ELECTRON_BUILDER_BINARIES_MIRROR = "https://npmmirror.com/mirrors/electron-builder-binaries/"
npm run dist
```

### Avertissements attendus

- **SmartScreen** : l'exe n'est pas signe (pas de certificat), Windows affiche
  « Windows a protege votre PC ». Cliquez sur Informations complementaires puis
  Executer quand meme. Signer l'exe coute un certificat ; pour un usage
  personnel, ce message est normal et sans risque.
- **Antivirus** : certains antivirus n'aiment pas les installecteurs non signes.
  Si la fabrication est interrompue ou l'exe supprime, ajoutez le dossier du
  projet et `dist\` aux exclusions, puis relancez `npm run dist`.
- Vos **sessions et connexions sont conservees** entre le mode developpeur
  (`npm start`) et l'exe installe : les donnees vivent dans `%APPDATA%\Triade`,
  independamment du mode de lancement. La desinstallation ne les supprime pas ;
  pour repartir de zero, supprimez ce dossier.

## Lancement rapide sans fabriquer l'exe

```powershell
npm install
node node_modules\electron\install.js   # seulement si npm barre le postinstall
npm start
```

Note : les npm recents bloquent par defaut les scripts d'installation des
dependances. Si apres `npm install` la commande `npm start` echoue avec
« Electron failed to install correctly », lancez
`node node_modules\electron\install.js` (telecharge le binaire ~130 Mo),
eventuellement avec le miroir `$env:ELECTRON_MIRROR = "https://npmmirror.com/mirrors/electron/"`.

## Utilisation

- **Sessions** : chaque puce de la page de demarrage est une session isolee
  (partition Chromium persistante `persist:triade-<id>`). Cliquez pour la rouvrir.
  Ctrl+Maj+N cree une session neuve. Les sessions survivent aux redemarrages.
- **Isolement** : ouvrez la meme session dans plusieurs onglets (meme compte),
  ou des sessions differentes cote a cote (comptes differents) — zero melange.
- **Restauration** : fermez Triade, relancez-le : onglets, onglet actif,
  position et taille de fenetre reviennent. Un onglet d'arriere-plan restaure
  se recharge au premier clic (marque « en veille »).
- **Renommage** : crayon au survol d'une puce, double-clic, clic droit, badge
  de session dans la barre d'outils, ou Parametres > Sessions > Renommer.
- **Hibernation** : les onglets en arriere-plan sont mis en veille apres le delai
  choisi (Parametres) ; au clic, la page se recharge a l'identique, connexion conservee.
- **Import** : menu Favoris > Importer depuis un autre navigateur. Choisissez la
  session cible, puis importez cookies et/ou favoris de chaque profil detecte.
  Fermez le navigateur source pour un import complet.
- **Raccourcis** : Ctrl+T onglet, Ctrl+Maj+N session, Ctrl+D favori, Ctrl+B barre,
  Ctrl+L adresse, Ctrl+Tab change d'onglet, F12 outils de developpement.

## Rappel des nouveautes v1.1.0

1. Correctif « seule la session 1 s'ouvrait » : un onglet vierge accepte la
   session choisie sur la page de demarrage.
2. Barre de favoris (etoile Ctrl+D, affichage Ctrl+B, import).
3. Import favoris/cookies depuis Chrome, Edge, Brave, Vivaldi, Opera, Firefox
   et fichiers cookies.txt ; secours cookies.txt pour le chiffrement renforce
   « v20 » de Chrome/Edge.
4. Duplication et suppression reelle (dossier de partition) d'une session.
5. Autotest embarque : `TRIADE_SMOKE=2` verifie a chaque evolution les points
   sensibles (regression session, favoris, cookies, duplication, suppression,
   et depuis la v1.2.0 la restauration des onglets).

## Mise a jour depuis la v1.1.0 / v1.0.0

Remplacez le contenu de votre dossier par la v1.2.0 (ou dezipsez dans un
NOUVEAU dossier), puis `npm install`. Vos sessions, favoris, reglages — et
desormais vos onglets ouverts — sont conserves : tout vit dans le dossier de
profil de Triade (`%APPDATA%\Triade` sous Windows), pas dans le dossier de
l'application.

## Structure

```
main.js        processus principal : fenetre, onglets, sessions, favoris, import,
               restauration des onglets et de la fenetre (tabs-state.json)
importers.js   lecture des profils Chrome/Edge/Brave/Vivaldi/Opera/Firefox (sans Electron)
preload.js     pont securise vers l'interface (contextBridge)
renderer/      interface locale (onglets, barre d'outils, favoris, import, renommage)
build/         icon.ico (icone de l'exe et de la fenetre) + make_icon.py (regenerer l'icone)
dist/          sortie de electron-builder (cree par npm run dist)
```

## Securite et confidentialite

- Les pages web sont chargees en `sandbox` avec `contextIsolation`, sans Node.
- L'import lit les profils localement ; aucune valeur de cookie n'est journalisee.
- Les mots de passe enregistres dans les autres navigateurs ne sont jamais lus :
  c'est le cookie qui porte la connexion, c'est lui qui est importe.
- Les donnees des sessions (et l'etat des onglets) restent sur votre machine.

## Licence

MIT - Projet Triade.
