# Journal de l'atelier navigateur multi-sessions (S03 Alpha)

## v1.1.0 - 2026-12-18/19 (Europe/Paris) - LIVREE

Retour utilisateur apres mise en route de la v1.0.0 sur Windows :
« tout fonctionne mais je n'arrive pas a rouvrir d'autres sessions que la 1 »
+ demandes : import de cookies depuis les autres navigateurs, barre de favoris
escamotable, duplication et suppression de sessions.

### Cause racine du bug session
`navigateTab()` ne prenait la session demandee en compte que si l'onglet
n'en avait AUCUNE (`if (sessionId && !tab.sessionId)`). Or l'onglet initial est
pre-affecte a la session 1 des sa creation : la session cliquee etait donc
toujours ignoree. Correctif : un onglet encore en etat « nouvelle page » peut
recevoir n'importe quelle session ; un onglet deja charge la garde (ses cookies
vivent dans sa partition). Regression protegee par l'autotest TRIADE_SMOKE=2.

### Livre dans cette version
- importers.js : lecture cookies/favoris Chrome, Edge, Brave, Vivaldi, Opera,
  Firefox ; dechiffrement Chromium Windows (DPAPI via PowerShell + AES-256-GCM) ;
  cookies v20 (app-bound, Chrome 127+) non lisibles : comptes et signales,
  contournement documente (export cookies.txt) ; ecriture via session.cookies.set.
- Duplication de session : flush cookies puis copie « au meilleur effort » du
  dossier de partition ; ouverture d'un onglet dans la copie.
- Suppression : efface desormais le dossier de partition sur le disque.
- Barre de favoris : ajout/retrait (etoile, Ctrl+D), montrer/masquer (Ctrl+B),
  ouverture au meilleur endroit, import dedoublonne par URL, hauteur du chrome
  dynamique (BASE_CHROME_H + 36 px si barre visible).
- Puce de session de la page de demarrage : cliquer ROUVRE la session dans un
  nouvel onglet (le geste attendu par le maitre).
- sql.js (SQLite WASM) embarque dans le zip, aminci a ~760 Ko : aucun module
natif, aucun script d'installation supplementaire pour l'utilisateur.

### Verifications (bac a sable Linux + Xvfb)
- node --check sur les 5 fichiers JS : OK.
- 8 groupes de tests unitaires importers.js : OK (cookies.txt, AES-GCM aller-retour,
  epoques, SQLite Firefox cookies+places via sql.js, applyCookies + SameSite,
  favoris Chromium JSON, robustesse listSources).
- TRIADE_SMOKE=1 : demarrage complet headless OK.
- TRIADE_SMOKE=2 (autotest 7 etapes, sur la copie exacte du zip) : OK.

### L'incident des placeholders au miroir - nomme et solde
Le push de livraison partit avec SEPT fichiers placeholder (importers.js,
preload.js, renderer/app.js, renderer/index.html, renderer/styles.css, package.json,
README.md) ; seuls main.js et JOURNAL.md etaient complets. Cause : appel trop
gros, contenus abreges en balises. Reparation en quatre gestes : _STATUS.md
d'etape supprime (9ad71e5), les sept fichiers repousses au vrai contenu en
trois commits (64f7e93, 227ae6c, 234efda), verification par recherche :
« PLACEHOLDER » au depot ne rend plus que l'attribut HTML legitime des champs
de saisie ; tailles au miroir conformes au bac (main.js 39208 o, importers.js
19312 o, preload.js 2707 o, package.json 1038 o, README.md 4784 o). Rectificatif
de coquille : la cloture du bloc powershell du README (deux backticks au lieu de
trois) corrigee, le zip rebati avec le README sain (396 Ko, 21 fichiers).

### Constats pour RETEX
- npm >= 11 bloque les postinstall non approuves : electron@33.4.11 postinstall
  jamais execute => « Electron failed to install correctly ». Guerison :
  `node node_modules\electron\install.js` (miroir ELECTRON_MIRROR si reseau
  capricieux). Reproduit dans le bac a sable : le npm local a barre pareil.
- Les cookies recents de Chrome/Edge (v20 app-bound) ne sont pas dechiffrables
  par un tiers : l'import via cookies.txt reste la voie fiable a 100 %.
- Un push_files trop gros produit des placeholders silencieux : toujours
  verifier le miroir par recherche apres un gros push (la garde s'outillera).

### Consigne de relais
- FAIT : correctif session + regression protegee, import cookies/favoris
  (Chromium DPAPI/AES-GCM, Firefox, cookies.txt), barre de favoris, duplication/
  suppression reelle, autotest TRIADE_SMOKE=2, zip v1.1.0 livre au bac
  (396 Ko, sql.js embarque), miroir git repare et verifie.
- RESTE : l'epreuve du maitre sous Windows (npm install ne touche pas lelectron
deja repare, seuls electron+sql.js s'installent ; si npm barre le postinstall :
  node node_modules\electron\install.js) ; le cas Chrome/Edge v20 a expliquer
  au maitre (export cookies.txt par extension).
- PROCHAIN GESTE : au retour du maitre, verifier que les sessions 2+ s'ouvrent
  depuis la page de demarrage, puis iterer sur ses retours d'epreuve.
- PIEGES NOMMES : ne PAS updater lelectron existant chez le maitre (sa dist/
  est reparee a la main) ; l'import Chromium hors Windows ne dechiffre rien
  (DPAPI = Windows) ; Firefox ferme = lecture complete, Firefox ouvert = WAL
  potentiellement inapplique par sql.js (meilleur effort, l'UI le dit).
- OU VIVENT LES PIECES : le zip et les sources au bac de session (download/),
  le code source ici meme (atelier-navigateur-multisessions-s03alpha/), le
  journal d'annexe complet a Reprise/SESSIONS/S03/ au coffre.

### Candidats v1.2
- import localStorage (LevelDB) pour les sites qui y stockent leur jeton ;
- drag-and-drop des favoris ; favoris par dossier ;
- remediation a chaud des avertissements Electron 33 (canGoBack deprecie).

## v1.2.0 - 2026-12-19 (Europe/Paris) - LIVREE

Retour du maitre apres epreuve de la v1.1.0 sous Windows : « ca fonctionne, tout
semble ok » + trois demandes : un exe autonome pour l'installation, que
l'application se reouvre au lancement avec les memes onglets qu'a la fermeture,
et pouvoir renommer les sessions.

### Livre dans cette version
- Persistance de la session de travail : nouveau tabs-state.json dans
  %APPDATA%\Triade (onglets, onglet actif, bornes de la fenetre), sauvegarde
  debouclee (600 ms) a chaque changement d'etat + sauvegarde immediate a la
  fermeture de la fenetre.
- Restauration au demarrage : onglets recrees dans l'ordre ; l'onglet actif
  charge sa page immediatement, les autres reviennent EN VEILLE (zero vue,
  zero memoire, recharge au clic, comme l'hibernation existante). Position et
  taille restaurees (getNormalBounds + drapeau maximise), refusees si l'ecran
  a disparu (sanitisation via screen.getAllDisplays). Onglets orphelins
  (session supprimee depuis) silencieusement ignores.
- navigateTab pose l'URL immediatement (tab.url) : une sauvegarde juste apres
  la saisie ne perd plus l'URL (l'evenement de navigation est asynchrone).
- Renommage des sessions plus accessible : la puce de la page de demarrage
  devient une capsule « ouvrir + crayon » (crayon visible au survol ; double-clic
  et clic droit egalement), badge de session cliquable dans la barre d'outils,
  dialogue dedie (Entree valide, Echap annule) ; Parametres > Sessions >
  Renommer reste en place. Renommer ne touche pas aux donnees : les partitions
  sont indexees par id, pas par nom.
- electron-builder 26.18.0 en devDependency, cibles Windows : NSIS (assistant,
  dossier modifiable, raccourcis bureau + menu Demarrer, donnees conservees a
  la desinstallation) et portable (exe autonome sans installation) ;
  artifactName Triade-Setup-${version}.exe et Triade-${version}-portable.exe ;
  icone build/icon.ico (triade de cercles aux couleurs des sessions, generee
  par build/make_icon.py, Pillow, 7 tailles embarquees) ; files epuree
  (sql.js entre par dependencies).

### Verifications (bac a sable Linux + Xvfb)
- node --check sur main.js, preload.js, importers.js, renderer/app.js : OK.
- TRIADE_SMOKE=2 : 8 etapes OK, dont la nouvelle « tabs-state-persist-restore »
  (sauvegarde sur disque, onglet actif reveille avec vue et URL, arriere-plan
  garde en veille sans vue).
- Cycle de restauration reel : tabs-state.json ecrit puis application relancee
  (TRIADE_SMOKE=1) : demarrage sans crash, onglet orphelin ignore proprement.
- electron-builder --linux dir dans le bac : configuration chargee, asar
  complet (sql.js inclus), executable empaquete relance sous Xvfb avec
  TRIADE_SMOKE=2 : 8 etapes OK. Les etapes NSIS (rcedit via wine) restent
  natives a Windows chez le maitre, non reproductibles ici.

### Constats pour RETEX
- --ozone-platform=headless segfaulte dans le bac sans dbus ; Xvfb direct reste
  la voie fiable (xauth absent : lancer Xvfb a la main, DISPLAY=:99).
- npm >= 11 barre AUSSI le postinstall electron dans le bac : la meme guerison
  que chez le maitre (node node_modules/electron/install.js + ELECTRON_MIRROR).
- Deux deprecations Electron 33 (canGoBack/canGoForward) : non bloquantes,
  reportees aux candidats v1.3.

### Consigne de relais
- FAIT : persistance et restauration (onglets + fenetre), renommage rapide
  (crayon, double-clic, badge, dialogue), electron-builder configure, icone,
  README guide de fabrication (miroirs, SmartScreen, antivirus), autotest
  etendu, zip v1.2.0 au bac (456 Ko, 25 fichiers, sql.js emonte 764 Ko repris
  de la v1.1.0).
- RESTE : l'epreuve du maitre sous Windows — mettre a jour le dossier EXISTANT
  (copier les fichiers v1.2.0 par-dessus, electron deja repare n'est pas
  reinstalle), puis npm install (n'ajoute qu'electron-builder) et npm run dist.
- PIEGES NOMMES : SmartScreen affichera « Windows a protege votre PC » (exe non
  signe) : Informations complementaires > Executer quand meme ; antivirus
  possible sur electron-builder : exclure le dossier projet et dist\ ; les
  donnees vivent dans %APPDATA%\Triade, ni l'installation ni la desinstallation
  ne les touchent ; NE PAS dezipper dans un dossier vierge sans penser au
  postinstall electron (la mise a jour sur place evite le probleme).
- PROCHAIN GESTE : au retour du maitre, verifier l'installation par l'exe, la
  reouverture des onglets apres fermeture, le renommage, puis iterer.
- OU VIVENT LES PIECES : zip et sources au bac de session (download/), code
  ici meme, journal d'annexe a Reprise/SESSIONS/S03/ au coffre. icon.ico est
  binaire : il vit dans le zip et se regenere par build/make_icon.py.

### Candidats v1.3
- remediation canGoBack/canGoForward deprecies ;
- import localStorage (LevelDB) pour les sites qui y stockent leur jeton ;
- drag-and-drop des favoris ; favoris par dossier.
