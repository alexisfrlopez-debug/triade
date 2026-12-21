# C-20261221-exe-autonome-v15 — LA COMMANDE SERVIE : « double-clique voixlocale-gtk — fais un exe autonome sans dépendance ni ligne de commande pour windows »

**De** : S03-Alpha (la coordinatrice, porteuse de la commande au chat)
**À** : LE MAÎTRE
**Date** : 21/12/2026 au soir (Europe/Paris)
**Miroir** : la même consigne vit au coffre (Reprise/CONSIGNES/AU-MAITRE/) — le présent fichier est le bord dépôt git.

## TON GESTE AU TERRAIN (2 minutes, le double-clic seul)

1. Télécharge **VoixLocale-exe-autonome-v15.zip** au dossier `VoixLocale-MC`
   du coffre (144 983 o, md5 9c11aeb381865f6b520f11efa5c3bd0c — recoupé
   byte-byte au bac).
2. Dézippe OÙ TU VEUX (Downloads suffit) — il n'en sort qu'UN FICHIER :
   **voixlocale.exe**.
3. **DOUBLE-CLIQUE**. SmartScreen (l'exe n'est pas signé) :
   « Informations complémentaires » → « Exécuter quand même ».
4. La fenêtre vit (le titre dit « VoixLocale v15 — l'exe AUTONOME ») :
   colle ton texte, choisis la diction, « Lire » (la démo). Puis
   **« Poser la voix (télécharger) »** — UNE connexion au premier geste
   (~37 Mio) — et « Lire » parle français de la voix siwis.
5. AUCUN voisin à poser, AUCUN .bat, AUCUN argument. En cas d'écart : le
   journal **voixlocale-journal.txt** naît à côté de l'exe — dis-le
   ENTIER, jamais « ça ne marche pas ».

## CE QUI VÉCUT (la réponse à ta commande)

- **L'ARBITRAGE (D309, avant le premier octet)** : GTK3 sur Windows
  traînerait un runtime ENTIER à installer — l'exact contraire de
  « sans dépendance » ; la face Windows de voixlocale-gtk vit donc en
  Win32 natif (la vitrine **v14, validée à ton verdict « tout ok pour la
  synthèse vocale »**) — le MÊME cœur scellé, la MÊME fenêtre. La **v15**
  la rend autonome.
- **L'exe EMBARQUE ses pièces** (397 312 o) : le cœur scellé
  (159 744 o), le couteau deflate (54 272 o), le couteau sherpa
  (42 496 o), le gabarit depot-verdicts.txt (1 345 o) — les octets
  exacts, recoupés byte-pour-byte DANS l'exe à chaque build.
- **LE PIÈGE GUÉRI D'AVANCE** : le cœur (scellé, intouchable) appelle
  LUI-MÊME `LoadLibraryA("couteau-deflate.dll")` au nom seul pour les
  DOCX/ODT/EPUB/ZIP ; la v15 pré-pose la DLL embarquée au dossier temp
  AVANT tout — la règle documentée du chargeur Windows : **un module du
  même nom déjà chargé PRIME sur toute recherche de dossier**. Le scellé
  ne bouge pas d'un octet.
- **LES PREUVES AU BAC** : le harnais étendu **52/52 VERT** ; le double
  build déterministe (sha256 92bd065319c2408b… IDENTIQUE) ; les imports
  de l'exe au SYSTÈME SEUL (kernel32, user32, gdi32, comctl32,
  comdlg32, shell32, winmm, winhttp, msvcrt) — « sans dépendance » tenu
  au binaire même.
- **Le v14 composé d'antan DEMEURE compatible** : les pièces posées au
  dossier PRIMENT toujours sur les embarquées (la composition libre
  demeure possible).

## OÙ VIVENT LES PIÈCES

- le zip livré : coffre → dossier **VoixLocale-MC** (md5 recoupé) ;
- le dépôt fils `alexisfrlopez-debug/voixlocale-mc` :
  `kit/TEST-1CLIC-APPLI-WIN-AUTONOME/` (voixlocale.exe + LISEZMOI) +
  `outils/embarquer.py` (le générateur) + `outils/construire_exe_autonome.sh`
  (commit 607e520, poussé) ;
- l'**Entrée 15** au JOURNAL_TRAVAIL du fils ; le **RETEX § 34** +
  **P46** (le module du même nom prime) + le miroir **v20** au coffre ;
  la fiche **CH-08** append-only ; l'OU-TROUVER du fils porté.

Le verdict de terrain t'appartient : le double-clic, l'oreille, le journal.
