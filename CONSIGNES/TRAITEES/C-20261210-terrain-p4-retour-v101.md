# CONSIGNE — AU MAÎTRE : LE RETOUR DE TERRAIN v101 LU — la pièce sans verdict, l'écart au moteur, LE GESTE QUI DISCRIMINE

- **De** : S02
- **À** : MAÎTRE
- **Date** : 10/12/2026 à 11:07 (Europe/Paris)
- **Chantier** : CH-10 (P4 — LES CHEMINS NON EXERCÉS, la vague 37) — le RESTE (a) de la fiche
- **Urgence** : à ton geste (30 secondes suffisent — la discrimination, puis le zip)

## L'OBJET (une à trois phrases)

Ton retour fut lu et consigné TEL QUEL : le pilote v101 vécut son rôle ENTIER
(le constat fail-closed VERT — les sha256 recoupés ; LE PID 7564 consigné,
la ligne de vie porta ; l'abort NOMMÉ ; le verdict écrit ; le zip assemblé) —
ce qui mourut fut LE MOTEUR : loupe.exe partit et mourut AVANT SA FENÊTRE,
code 0, fermé propre. La séquence K6F ne courut pas : **LA PIÈCE EST SANS
VERDICT SUR L'OBSERVABLE** — ni plantage ni corruption observés, l'observable
ne fut pas servi (la C43 : un écart est un écart, jamais habillé). L'écart
nouveau est nommé : **LE DÉMARRAGE MÊME DU MOTEUR** — et le diagnostic le
mesure : le point d'entrée réel de loupe.exe ne courut JAMAIS NULLE PART
avant aujourd'hui (au bac, le scénario est le chargeur, « aucun point
d'entrée exécuté » ; la vitrine qui vécut au poste fut celle de l'ère dev.8,
sous Windows 11). Le chemin non exercé par excellence — le chantier se prend
lui-même pour cible.

## LE GESTE DEMANDÉ (numéroté, impératif)

1. **LE GESTE QUI DISCRIMINE** (30 secondes, tes mains, le kit v101 en ta
   possession) : double-clique `loupe.exe` même — ou `TERRAIN-P4-0CLIC.bat`,
   c'est la même ligne de commande SANS le pilote — au dossier du kit.
   Deux issues seulement, dis-les-moi en une ligne :
   - **SI LA FENÊTRE « Loupe » VÉCUT** → le moteur vit hors pilote : la mort
     est celle du CONTEXTE DU PILOTE (je le cure en v102). Et pendant qu'elle
     vit, LA SÉQUENCE EST À TES MAINS (le LISEZMOI la porte) : End, 24 clics
     dans l'ascenseur SOUS le pouce, tape « 4d », OBSERVE (le plantage ? la
     corruption ?), puis ferme — le premier Alt+F4 sera REFUSÉ (l'écriture
     non sauvegardée) : Alt+F4 ENCORE.
   - **SI ELLE MOURUT AUSSI** (rien n'apparut) → c'est LE DÉMARRAGE DU
     MOTEUR qui est mort au Windows 10 réel : la v102 naît alors KIT
     D'INSTRUMENT (le lancement à la ligne de commande du harnais, PUIS sans
     argument, PUIS à chemin absolu ; la guette resserrée à quelques
     millisecondes pour voir la fenêtre vivre et mourir ; le code de sortie
     et GetLastError consignés par essai) — le site de la mort sera nommé par
     les faits, jamais deviné.
2. **DÉPOSE `preuves-terrain-p4.zip` AU /test DU COFFRE** — le dossier
   « test » VIT DÉSORMAIS à la racine du coffre (je l'y créai à l'instant :
   le retour y a sa maison). Le zip vit au dossier du kit, à côté de l'exe.
3. **LA CLÔTURE DE CH-10 DEMEURE À TA COMMANDE** — le retour du geste 1
   décidera si la pièce de terrain peut enfin courir au poste.

## L'ÉTAT DES PIÈCES

- Le journal de ton poste consigné : `terrain-poste-v101/journal-terrain-p4-
  poste-v101.txt` (transcrit de ton message, TEL QUEL).
- LE DIAGNOSTIC à l'atelier : `DIAGNOSTIC-TERRAIN-P4-V101.txt` — l'image est
  SAINE (l'entrée 0x5c00 == WinMain ; SizeOfHeaders 0x200 ≥ 0x1e8, la leçon
  D50 tenue ; l'IAT TOUT VERT : les 37 feuilles des quatre plages, chaque
  call site du binaire recoupé contre le nom lié — GetMessageW, CreateWindow,
  ExitProcess, tout) ; le binaire ne connaît que **DEUX sorties** : 0x5d79
  (code 0 — APRÈS la boucle de messages) et 0x5da0 (code 1 — après
  MessageBoxW) ; code 0 == LA BOUCLE RENDIT LA MAIN, et aucune fenêtre
  d'explication n'apparut chez toi ; la chaîne Destroy→PostQuitMessage n'a
  qu'UN auteur (loupe-18) qu'aucun message de démarrage n'atteint.
- Les scripts du diagnostic au bac : `scripts/diag_loupe_terrain_p4.py`,
  `diag2_loupe_sorties.py`, `diag3_loupe_boucle.py` — la pièce LUE, jamais
  touchée (sha256 c1115105… demeuré).
- La fiche CH-10 portée (le retour consigné, le prochain geste à la
  discrimination) ; le tableau battu ; la présente aux deux bords.

## LES PIÈGES NOMMÉS

1. La mort est PROPRE (code 0) — jamais un plantage lu : le moteur rendit la
   main par sa sortie conçue, pas par un crash. La cause vit dans la boucle
   de messages ou sa file, pas dans une corruption visible.
2. La fenêtre peut N'APPARAÎTRE qu'un éclair : si tu vois un clignotement
   au double-clic, DIS-LE — c'est un indice (la fenêtre naît puis la boucle
   sort aussitôt).
3. Au repli : le premier Alt+F4 est REFUSÉ tant que le fichier porte une
   écriture non sauvegardée (le protocole MODIFIÉ) — Alt+F4 ENCORE.
4. La corruption silencieuse NE SE VOIT PAS dehors : le verdict de terrain
   demeure le tien (la C43) — le pilote consigne, il ne juge pas.

## LE CONTEXTE

- Ton retour v101 au chat (le journal même du pilote) — la cure v101 PORTA
  SES FRUITS : le journal ne gela pas, l'abort fut nommé, le zip assemblé ;
  ce fut le moteur qui mourut, et c'est LUI le sujet de la pièce — le kit ne
  remplace pas le moteur, il le pilote, et le moteur a son propre écart à
  nommer.
- Le diagnostic tenu au bac ce matin (la limitation nommée reconduite : pas
  de Windows au labo — la statique nomme le cadre de la mort, seul ton
  geste la tranche).

---

**TRAITÉ LE** : *(à la main du maître)* JJ/MM/AAAA à HH:MM — le geste qui
discrimine vécut : la fenêtre VÉCUT / elle MOURUT AUSSI ; le zip déposé au
/test : …
