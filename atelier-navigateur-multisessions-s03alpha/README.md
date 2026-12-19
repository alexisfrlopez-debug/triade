# Zeta v2.0.0 — l'ere Zeta (ex-Triade Browser)

Navigateur leger multi-sessions, optimise pour z.ai et Google Drive.
L'application devient **Zeta** (le nom prevu a la base), vit dans son
**propre depot git** (alexisfrlopez-debug/zeta, prive) et ses
**executables sont produits par la session elle-meme** : plus besoin de
fabriquer quoi que ce soit — double-cliquez.

## Les pieces v2.0.0 (a l'atelier meme)

- **`Zeta-Setup-2.0.0.exe`** (~98 Mo) : installateur — assistant en francais,
  dossier au choix, raccourcis bureau + menu Demarrer, donnees conservees a
  la desinstallation.
- **`Zeta-2.0.0-portable.exe`** (~85 Mo) : version autonome, aucune
  installation, se lance ou vous voulez (cle USB comprise).
- **`zeta-browser-v2.0.0.zip`** (484 Ko) : les sources completes (sans
  node_modules, avec sql.js embarque).
- Le code vit desormais aussi au depot dedie : `alexisfrlopez-debug/zeta`
  (GitHub, prive) — le git du coffre garde les registres du projet comme
  toujours, le navigateur a le sien.

**Premiere ouverture** : Zeta migre tout seul `%APPDATA%\Triade` vers
`%APPDATA%\Zeta` (sessions, connexions, favoris, onglets). Le dossier Triade
n'est pas touche — retour en arriere possible en relançant l'ancienne app.

**SmartScreen** : l'exe n'est pas signe (pas de certificat, usage personnel) —
« Windows a protege votre PC » > Informations complementaires > Executer
quand meme. Antivirus : excluez le dossier si besoin.

## Nouveautes v2.0.0

1. **Reglages PAR SESSION** (clic droit sur l'onglet ou le badge de session) :
   - **veille automatique** ON/OFF pour cette session seulement ;
   - **navigation privee** : partition en memoire, rien sur le disque ;
   - **connexion TOR ou proxy** : SOCKS du service TOR local, **proxy libre
     pris dans une liste de proxys gratuits auto-actualisee en fond de
     tache** (toutes les 6 h, multi-sources), ou regles personnalisees ;
   - **bascule automatique** : 2 echecs de chargement -> passage au prochain
     proxy repute sain.
2. **Fenetres d'applications en onglets** (Windows) : glissez un `.exe`,
   `.lnk`, `.bat`, `.cmd` sur la barre d'onglets ; ou choisissez une fenetre
   ouverte ; ou capturer au clic — `cmd`, PowerShell, Anaconda Prompt,
   WhatsApp... deviennent des onglets. Fermer l'onglet rend la fenetre a son
   independance. Limites honnetes : les applications du Store (UWP) refusent
   generalement.
3. **Coffre de mots de passe PAR SESSION**, verrouillable ou non :
   - sans mot de passe : acces direct, entrees chiffrees sur le disque
     (isolation entre sessions) ;
   - avec mot de passe maitre : coffre verrouille au demarrage, cle derivee
     scrypt + AES-256-GCM, auto-verrouillage reglable (15 min par defaut) ;
   - remplissage des formulaires en un clic, copie identifiant/mot de passe
     (presse-papiers vide apres 15 s), affichage ponctuel 10 s, generateur.
   - cas d'usage du maitre : le financier verrouille, les reseaux sociaux
     sans verrou.
4. **Renommage de la session depuis chaque onglet** : clic droit sur
   l'onglet > « Renommer la session » (plus le crayon, double-clic, badge et
   dialogue existants).
5. **L'application devient Zeta** : nom, icone (Z bleu, triade de cercles en
   heritage), `%APPDATA%\Zeta`, menu « Session » dedie, raccourcis
   Ctrl+Maj+R (renommer) et Ctrl+Maj+P (coffre).

## Utilisation express

- Ouvrez `Zeta-Setup-2.0.0.exe`, installez (ou lancez le portable).
- Vos anciennes sessions reviennent toutes seules (migration automatique).
- Ctrl+Maj+N : nouvelle session ; renommez-la (clic droit sur l'onglet).
- Clic droit sur l'onglet > **Reglages de la session** : veille, privee,
  TOR/proxy (la liste libre se rafraichit et se teste en un clic).
- Badge de session (ou clic droit) > **Coffre de mots de passe** : ajoutez
  vos identifiants, remplissez les formulaires en un clic.
- Glissez un raccourci sur la barre d'onglets : l'application devient un
  onglet (Windows).

## Rappel des acquis v1.1 / v1.2 (tout est conserve)

- Restauration au demarrage : onglets + fenetre reviennent (arriere-plan en
  veille, recharge au clic).
- Import cookies/favoris depuis Chrome, Edge, Brave, Vivaldi, Opera,
  Firefox + cookies.txt ; duplication et suppression reelle des sessions ;
  barre de favoris ; hibernation reglable (2-60 min).
- Autotest embarque : `ZETA_SMOKE=2` — 13 etapes vertes (regression session,
  favoris, cookies, options, privee, coffre, analyseurs proxys, gardes
  d'integration, restauration), eprouve au bac ET sur l'application
  empaquetee.

## Fabriquer depuis les sources (optionnel)

```powershell
cd zeta
npm install
npm start        # lancement direct
npm run dist     # fabrique Zeta-Setup-2.0.0.exe + Zeta-2.0.0-portable.exe dans dist\
```

Depuis Linux/macOS, la fabrication Windows marche aussi : apres `npm install`,
lancez `node scripts/patch-electron-builder.js` (extraction de l'uninstaller
NSIS sans wine — le toolset wine embarque d'electron-builder etant incomplet),
puis `npm run dist`.

## Structure

```
main.js        processus principal : fenetre, onglets, sessions, options par
               session, hibernation, proxys, menu, IPC, autotest 13 etapes
preload.js     pont securise (contextBridge + webUtils pour les glisser-deposer)
renderer/      interface locale : onglets, menus contextuels, coffre, reglages
importers.js   import cookies/favoris (Chromium DPAPI, Firefox, cookies.txt)
vault.js       coffre de mots de passe par session (scrypt + AES-256-GCM)
proxylist.js   liste de proxys libres multi-sources + test de latence + rotation
embed.js       fenetres externes en onglets (koffi/user32, Windows seul)
build/         icon.ico (Z bleu) + make_icon.py
```

## Securite et confidentialite

- Pages web en sandbox, sans Node ni preload ; l'interface locale seule
  parle au processus principal.
- Le coffre sans mot de passe maitre chiffre mais ne protege pas d'un acces
  direct au disque — c'est dit honnetement dans l'interface.
- Les proxys libres sont publics : ne faites pas passer d'identifiants en
  clair par eux (preferez HTTPS ; TOR pour l'anonymat, pas pour la
  confidentialite des mots de passe).
- Aucune donnee ne quitte la machine (sauf les pages web elles-memes).

## Licence

MIT - Projet Triade (l'atelier S03-Alpha).
