# Triade Browser v1.1.0

Navigateur leger multi-sessions, optimise pour z.ai et Google Drive.
Chaque session possede ses propres cookies et son stockage isole : vous pouvez
ouvrir plusieurs comptes du meme site en parallele, sans contamination.

## Nouveautes de la v1.1.0

1. **Correctif « seule la session 1 s'ouvrait »** : un onglet encore vierge
   accepte maintenant la session choisie sur la page de demarrage. Cliquez
   directement sur une session pour la rouvrir dans un nouvel onglet.
2. **Barre de favoris** : bouton etoile (ou Ctrl+D) pour ajouter la page
   courante, croix au survol pour retirer, bouton dedans (ou Ctrl+B) pour
   montrer/masquer la barre, ouverture au meilleur endroit (onglet vierge
   sinon nouvel onglet de la meme session).
3. **Import depuis vos autres navigateurs** (menu Favoris) :
   - favoris de Chrome, Edge, Brave, Vivaldi, Opera (fichier Bookmarks) et Firefox (places.sqlite) ;
   - cookies de Firefox (lecture directe) ;
   - cookies Chromium (Chrome, Edge, Brave...) via le dechiffrement DPAPI + AES-256-GCM
     sous Windows ; les cookies au format renforce « v20 » (Chrome 127+) ne sont pas
     lisibles par un tiers : Triade les compte et les signale ;
   - **secours fiable a 100 %** : import d'un fichier `cookies.txt` exporte depuis
     n'importe quel navigateur via une extension dediee (ex. « Get cookies.txt LOCALLY »).
   Les cookies sont copies dans la session de votre choix, les mots de passe ne sont
   jamais lus ni copies.
4. **Duplication de session** (Parametres > Sessions > Dupliquer) : copie cookies,
   stockage et cache de la session — parfait pour cloner un compte avant un test.
   Pour une copie integrale, fermez d'abord les onglets de la session dupliquee.
5. **Suppression reelle** : supprimer une session efface desormais aussi son
   dossier de partition sur le disque (la v1.0.0 laissait les donnees en place).
6. **Autotest embarque** : `TRIADE_SMOKE=2` verifie a chaque evolution les
   points sensibles (regression session, favoris, cookies, duplication, suppression).

## Installation (Windows)

Prerequis : Node.js LTS (https://nodejs.org). Depuis le dossier dezipse :

```powershell
npm install          # electron + sql.js (module d'import, pur JS/WASM, sans compilation)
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
- **Hibernation** : les onglets en arriere-plan sont mis en veille apres le delai
  choisi (Parametres) ; au clic, la page se recharge a l'identique, connexion conservee.
- **Import** : menu Favoris > Importer depuis un autre navigateur. Choisissez la
  session cible, puis importez cookies et/ou favoris de chaque profil detecte.
  Fermez le navigateur source pour un import complet.
- **Raccourcis** : Ctrl+T onglet, Ctrl+Maj+N session, Ctrl+D favori, Ctrl+B barre,
  Ctrl+L adresse, Ctrl+Tab change d'onglet, F12 outils de developpement.

## Mise a jour depuis la v1.0.0

Dezipsez la v1.1.0 dans un NOUVEAU dossier, puis `npm install`. Vos sessions,
favoris et reglages sont conserves : ils vivent dans le dossier de profil de
Triade (`%APPDATA%\Triade` sous Windows), pas dans le dossier de l'application.
Les donnees de sessions existantes sont reprises telles quelles.

## Structure

```
main.js        processus principal : fenetre, onglets, sessions, favoris, import
importers.js   lecture des profils Chrome/Edge/Brave/Vivaldi/Opera/Firefox (sans Electron)
preload.js     pont securise vers l'interface (contextBridge)
renderer/      interface locale (onglets, barre d'outils, favoris, import)
```

## Securite et confidentialite

- Les pages web sont chargees en `sandbox` avec `contextIsolation`, sans Node.
- L'import lit les profils localement ; aucune valeur de cookie n'est journalisee.
- Les mots de passe enregistres dans les autres navigateurs ne sont jamais lus :
  c'est le cookie qui porte la connexion, c'est lui qui est importe.
- Les donnees des sessions restent sur votre machine.

## Licence

MIT - Projet Triade.
