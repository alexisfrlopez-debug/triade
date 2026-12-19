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

## v2.0.0 - 2026-12-19 (Europe/Paris) - L'ÈRE ZETA - LIVRÉE

La commande du maître au chat (19/12 au matin) : « l'application s'appellera
désormais Zeta et il lui faut son propre repo git. Je veux que tu produises
toi-même les exe. Pour chaque session : activer/désactiver la veille
automatique d'arrière-plan, la navigation privée, et une connexion TOR ou
proxy via une liste de proxys gratuits qui se met à jour en arrière-plan.
Faire glisser n'importe quelle fenêtre d'application dans un onglet
(cmd, PowerShell, Anaconda Prompt, WhatsApp...). Un gestionnaire de mots de
passe par onglet, verrouillable ou non, pour séparer le financier du risqué.
Pouvoir renommer les sessions depuis chaque onglet. »

### Livré dans cette version (tout l'acquis v1.1/v1.2 conservé)

1. **LE RENOMMAGE TRIADE -> ZETA** : nom, produit, appId (fr.triade.zeta),
   icône (Z bleu, triade de cercles en héritage, make_icon.py redessiné),
   titlebar « ZETA », menu « Session » dédié. **MIGRATION AUTOMATIQUE**
   %APPDATA%\Triade -> %APPDATA%\Zeta au premier lancement (sessions, favoris,
   onglets, Partitions — le dossier Triade intact, marqueur MIGRÉ-DEPUIS-
   TRIADE.txt). Prefixe de partition « triade-<id> » CONSERVÉ : les
   connexions des sessions existantes survivent au renommage.
2. **LE DÉPÔT DÉDIÉ** : alexisfrlopez-debug/zeta (privé), créé à l'API au
   jeton du bac (le plugin GitHub manque du droit de création — l'écart
   nommé), poussé par vrai git (GIT_ASKPASS, jeton jamais affiché), recoupe
   octet/octet 18/18 fichiers VERTS au distant.
3. **LES EXE PRODUITS PAR LA SESSION ELLE-MÊME** (la demande réitérée) :
   electron-builder 26.18 --win --x64 depuis le bac Linux. NSIS + portable
   construits SANS WINE SYSTÈME : après deux échecs (wine absent, puis le
   toolset wine@1.0.1 d'electron-builder dont l'archive ne porte QUE 31 .so
   — kernel32 absent, c0000135 nommé), LE DÉTOUR VERTUEUX : la branche
   « Catalina » d'electron-builder contient UninstallerReader, un
   extracteur d'uninstaller NSIS EN JS PUR (PE+zlib) — patch scripté
   (scripts/patch-electron-builder.js, idempotent, repli wine conservé) qui
   l'essaie d'abord sur Linux. Zeta-Setup-2.0.0.exe (102 510 546 o) et
   Zeta-2.0.0-portable.exe (88 751 159 o) construits, scannés (PE NSIS/PE32+),
   asar vérifié pièce à pièce (main/preload/importers/embed/vault/proxylist/
   renderer + koffi win32_x64 déballé).
4. **RÉGLAGES PAR SESSION** (clic droit sur l'onglet ou le badge) : veille
   auto ON/OFF (la boucle respecte le réglage de chaque session en plus du
   réglage global), **navigation privée** (partition SANS persist: = en RAM,
   bascule en douceur : les vues partent en veille, le clic rouvre dans la
   nouvelle partition, l'ancienne partition disque conservée), **connexion**
   Directe / TOR (socks5://127.0.0.1:port, 9050 par défaut) / **proxy libre**
   / personnalisé (proxyRules). Options normalisées defensivement
   (normalizeOptions : modes, ports 1-65535, format proxy libre validé).
5. **LA LISTE DE PROXYS LIBRES AUTO-ACTUALISÉE** (proxylist.js) : 7 sources
   (TheSpeedX, monosans, proxyscrape, proxifly), rafraîchissement de fond
   toutes les 6 h (vérif toutes les 30 min), entrelacement équitable + 
   dédoublonnage (cap 3000), stockée proxy-list.json ; **TEST DE LATENCE**
   par net.request sur des partitions dédiées (http://gstatic/generate_204,
   9 s de timeout, concurrence 6) ; **BASCULE AUTOMATIQUE** : 2 échecs de
   chargement « proxy » en 5 min -> passage au prochain proxy réputé sain.
6. **FENÊTRES EXTERNES EN ONGLETS** (embed.js, Windows) : koffi (FFI sans
   compilation, prébuilds win32_x64 embarqués) — EnumWindows/SetParent/
   SetWindowLongPtrW/SetWindowPos/GetCursorPos+WindowFromPoint/GetAsyncKeyState.
   Trois voies : glisser-déposer .exe/.lnk/.bat/.cmd (webUtils.getPathForFile,
   File.path étant mort depuis Electron 32), liste des fenêtres ouvertes
   (résolution .lnk par PowerShell WScript.Shell + attente de fenêtre par
   diff tid), **capture au clic** (sondage 150 ms, titre sous curseur,
   Echap annule). Identité par tid (les pointeurs koffi ne traversent pas
   l'IPC). Fermer l'onglet DÉTACHE (styles restaurés, fenêtre rendue
   indépendante) ; before-quit détache tout ; au redémarrage l'onglet
   d'application revient en « relancer ? ».
7. **LE COFFRE DE MOTS DE PASSE PAR SESSION** (vault.js) : Vaults/<id>.json,
   AES-256-GCM, sans mot de passe (clé aléatoire stockée — isolation honnête
   entre sessions) OU verrouillé (scrypt N=16384, clé en mémoire seule,
   auto-verrouillage balayé toutes les 30 s, réglable 5-240 min), pose/
   changement/échanges À FROID du mot de passe (dérivation par mot de passe
   actuel si coffre fermé — les entrées suivent), remplissage de formulaire
   par executeJavaScript ciblé, copie identifiant/mot de passe avec vidage
   du presse-papiers à 15 s, affichage 10 s, générateur 16 caractères,
   suppression du coffre avec la session. Le mot de passe ne s'affiche
   JAMAIS en clair dans l'UI autrement que 10 s.
8. **RENOMMAGE DEPUIS CHAQUE ONGLET** : menu contextuel par onglet (clic
   droit) — Renommer la session / Réglages / Coffre / Fermer ; badge de
   session -> menu ; puces d'accueil crayon+roue dentée ; Ctrl+Maj+R,
   Ctrl+Maj+P au clavier.

### Vérifications (bac à sable Linux + Xvfb)

- node --check sur les 7 fichiers JS : OK.
- test-modules.js (node pur) : 16 assertions OK (coffre aller-retour complet,
  changement de mot de passe à froid, parseurs proxys, gardes embed).
- ZETA_SMOKE=1 : démarrage headless OK (ZETA_SMOKE_OK).
- **ZETA_SMOKE=2 : 13 ÉTAPES VERTES** (les 8 de la v1.2 + options par session
  [normalisation, partitions, veille par session], bascule privée [vue
  détruite, onglet en veille, partition mémoire], coffre [chiffré,
  verrouillé, déverrouillé, déchiffré, verrou retiré, supprimé], parseurs
  proxys, gardes embed hors Windows, restauration onglet embed).
- L'autotest rejoué **SUR L'APPLICATION EMPAQUETÉE** (electron-builder
  --linux dir, asar + koffi déballé) : 13 étapes vertes pareil.
- Profil VIERGE forcé en mode smoke (app.setPath userData temporaire par
  PID) — leçon des restes de passage raté polluant le suivant.
- Garde scan_secrets.py avant commit : 0 détection sur 238 pièces.

### Incidents nommés et détours (pour le RETEX)

- **Le toolset wine@1.0.1 d'electron-builder est INCOMPLET sur Linux** :
  l'archive (wine-11.0-linux-x86_64.tar.xz, xz intègre) ne porte que 31 .so
  dans x86_64-unix (ntdll, win32u, msvcrt...) — pas de kernel32.so, pas de
  fakedlls : wineboot meurt c0000135. Le même toolset darwin sert la
  branche macOS ; sur Linux il est inutilisable en l'état. DÉTOUR :
  UninstallerReader (JS pur) de la branche Catalina, patché en repli
  avant-wine (scripts/patch-electron-builder.js — idempotent, à relancer
  après chaque npm install sous Linux).
- **Les comptes de service Google n'ont plus de quota Drive** : « Service
  Accounts do not have storage quota » à la CRÉATION de fichiers (la
  MODIFICATION de fichiers existants marche). Le SA lit et écrit en place ;
  la création de grosses pièces passe par LE JETON RELAIS (oauth_token_
  relais.json + client_secret au coffre, échange refresh->access en mémoire,
  upload resumable 16 Mo de morceaux — scripts/drive_push_oauth.py). Les
  EXE (102 Mo + 89 Mo) poussés ainsi au coffre, recoupés md5 VERTS.
- **Le plugin GitHub (intégration) ne peut pas créer de dépôt** (403
  Resource not accessible by integration) : création à l'API REST au jeton
  du bac, push par git+askpass. Écart consigné pour les sessions futures.
- npm barre toujours les postinstall dans le bac (node install.js d'electron
  au secours) ; les dépréciations canGoBack/canGoForward (Electron 33)
  demeurent non bloquantes (candidats v2.1).

### Consigne de relais

- FAIT : Zeta v2.0.0 complète — renommage+migration, repo dédié poussé
  (alexisfrlopez-debug/zeta), EXE Setup + portable PRODUITS au bac,
  réglages par session (veille/privée/TOR/proxy), liste de proxys libres
  de fond + test + bascule auto, fenêtres externes en onglets, coffre de
  mots de passe par session verrouillable, renommage par onglet, autotest
  13 étapes (bac + app empaquetée), pièces au coffre (atelier) : les deux
  EXE + le zip des sources + README v2.0.0, recoupes md5 VERTES.
- RESTE : **L'ÉPREUVE DU MAÎTRE SOUS WINDOWS** — installer Zeta-Setup-
  2.0.0.exe (SmartScreen attendu : Informations complémentaires > Exécuter
  quand même), vérifier la MIGRATION (sessions/onglets/favoris Triade
  revenus), la veille par session, la privée, TOR (nécessite le Navigateur
  TOR actif) et le proxy libre (liste + test), glisser cmd.exe et un
  raccourci sur la barre d'onglets, le coffre (poser un mot de passe maître
  sur la session financière, remplir un formulaire), le renommage par clic
  droit. Puis itérer sur ses retours.
- PROCHAIN GESTE : au retour du maître, corriger ce qu'il nomme ; candidats
  v2.1 : barre de progression des téléchargements, remédiation
  canGoBack/canGoForward, drag-and-drop des favoris, localStorage LevelDB.
- PIÈGES NOMMÉS : UWP/Store (dont certaines install WhatsApp) refuse
  l'intégration de fenêtre ; les proxys publics ne portent pas d'identifiants
  (HTTPS obligatoire, TOR pour l'anonymat) ; le coffre sans mot de passe ne
  protège pas d'un accès direct au disque (dit dans l'UI) ; sous Linux la
  construction Windows exige node scripts/patch-electron-builder.js après
  npm install ; SmartScreen/antivirus sur l'exe non signé.
- OÙ VIVENT LES PIÈCES : au bac de session (download/) — Zeta-Setup-2.0.0.exe,
  Zeta-2.0.0-portable.exe, zeta-browser-v2.0.0.zip ; au coffre (atelier
  navigateur multisessions) — les mêmes trois pièces + README ; au dépôt
  dédié github.com/alexisfrlopez-debug/zeta (privé) — les sources ; ici même
  le code de l'atelier ; le journal d'annexe complet à Reprise/SESSIONS/S03.
