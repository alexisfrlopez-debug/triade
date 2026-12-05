LE RAPPORT DE VÉRIFICATION — LE LIVRABLE v3 DU PASSANT (W30, l'Entrée 530)
=============================================================================
la session vérificatrice (le bac, le 05/12/2026) — chaque chiffre recoupé
sur les pièces du zip, chaque écart nommé : la règle du projet.

L'IDENTITÉ DE LA PIÈCE
- le zip : TRIADE-replication-W30-v3.zip (62 360 o) reçu au coffre à la
  racine, horodaté 12:27:04Z — la main du maître ;
- sha256 9479d2151273e20b61d72aa6c841b125531eda08cd0afd7b459a0e3a4e399fe4
  · md5 1c4a0b47e4f7fec22fb56790fb4934bc (== la métadonnée du bord Drive) ;
- déplié TEL QUEL à replication-v3/ (27 fichiers : le rapport · le journal ·
  8 notations scellées + 8 brouillons · les 6 pièces d'annotation ·
  opt14_resultats.json · les tableaux · proxy-replique.exe) — jamais habillé.

LES RECOUPS SUR PIÈCES (tout conforme au rapport du passant)
1. LE JOURNAL : 36 événements — installation 1 · notation 16 · note 17 ·
   oracle 2, la dernière note « CORRECTION de lecture » à 15:39:29 ;
2. LES DEUX COURSES DE L'ORACLE DE RÉFÉRENCE au journal : graine 20261201,
   volume reduit, 6 156 cas verts, empreinte c82fa518152c9e59 — IDENTIQUE
   au bac de génération, à la séance 1 (01:56:27) ET à la séance 2
   (14:03:03, la reprise du kit v1.0.1) ;
3. LE κ DE COHEN RECALCULÉ DEPUIS LES SEULES PIÈCES (ann1.csv × ann2.csv,
   le calculateur du kit au patron) : n = 35 · po = 0,4286 · pe = 0,1665 ·
   κ = +0,3144 — IDENTIQUE au consigné ; l'accord brut 15/35, les 20
   litiges D01-D33 nommés ; LA GARDE TENUE : n = 35 < 50, le calculateur
   refuse le verdict, le κ est consigné, la passe décisive attend la
   taille — la règle ne se rend pas ;
4. L'ARBITRAGE (arbitrage.txt, les deux CSV intacts) : l'arbitre suit ann1
   sur 8 litiges, ann2 sur 9, 3 sans verdict (D26, D30, D33 — erreurs API
   consignées telles quelles) ; la distribution L1 ×7 · L2 ×8 · F1 ×1 ·
   L3 ×1 · ? ×3 — la frontière L1/L2 réellement ambiguë, l'amendement de
   grille motivé mais suspendu à n ≥ 50 : conforme à la correction de
   lecture append-only du rapport ;
5. OPT-14 (opt14_resultats.json, la grille gelée sha256 9bc0ce30… consignée
   au journal AVANT la mesure, la première passe invalidée nommée puis la
   campagne rejouée avec la spec en contexte) : 18 tâches, 16/18 VERTS,
   total 38 026 tokens ; localiser médiane 1 558 (6/6 verts, ×2,5 le publié
   627) · éditer 2 486 (les SIX de la classe, les deux échecs réels de
   l'agent MESURÉS au 3e tour compris — 1 309, 1 371, 1 480, 3 491, 5 002,
   5 061 : l'échec coûte, la lecture honnête ; ×3,7 le publié 674) ·
   ajouter 1 443 (6/6 verts, ×0,66 le publié 2 200 — SOUS le budget) ·
   toutes classes 1 532 (les 18) — les quatre médianes et les trois rapports
   du rapport du passant RECOUPÉS au token près ;
6. LE JUGE DÉVELOPPEUR REJOUÉ AU BAC (juge-passer-w30-v3.txt, l'oracle du
   kit v1.0.1 — identique v1.0.0, aucun code touché) : le TÉMOIN M0' sur
   l'image de RÉFÉRENCE (graine 20261201, volume reduit : 6 156 cas,
   empreinte c82fa518152c9e59 VERT, 0,9 s) puis les HUIT suites sur
   L'IMAGE DU PASSANT au VOLUME COMPLET graine 1 — les volumes nommés par
   le passant (20 000/20 000/20 000/15 000/20 000/20 000/15 000/15 000) :
   **8/8 VERTS en 18,4 s** — le verdict du passant recoupé au bac ;
7. LE BUILD DE VÉRIFICATION (la pièce maîtresse) : les HUIT notations du
   passant substituées aux feuilles du kit (les cinq intégrateurs livrés
   intacts), le build officiel reconduit (build_m3.py --graine 20261201
   --volume reduit) : R5 100 % sur les 13 blocs [les huit du passant :
   e50001 62 o/21 instr · e50002 380 o/115 · e50003 175 o/64 · e50004
   271 o/86 · e50005 152 o/47 · e50006 127 o/40 · e50007 332 o/101 ·
   e50008 304 o/84] · 545 verrous structurels PASS · oracle différentiel
   6 156 cas verts, falsification détectée · R7 réutilisation 13 blocs
   octet-identiques · R8 verrou croisé 38 empreintes — et le proxy.exe
   scellé :
   sha256 668c3b4478f4187f5e15987b9a5a848e1f5810bb1f70f5fccde0c182c51fc243
   **BYTE-IDENTIQUE au proxy-replique.exe du zip** : le build
   est déterministe, l'image du passant est EXACTEMENT celle que ses
   notations produisent — l'image bâtie jugée à son tour : 8/8 VERTS ;
8. L'ORACLE DE RÉFÉRENCE SUR L'IMAGE DU PASSANT : 6 156 cas verts,
   empreinte c82fa518152c9e59 IDENTIQUE au bac de génération — le point
   nommé au rapport du passant recoupé.

LES QUATRE ÉCARTS NOMMÉS (la règle : tout écart nommé, jamais habillé)
1. LA CHARGE DU SECOND ANNOTATEUR : la pièce ann2-temps.txt dit « 9 728
   tokens de contexte » (2 lots + relances) quand le rapport cite « ~4 600
   tokens » — LA PIÈCE FAIT FOI : 9 728 tokens, l'écart d'un facteur ~2
   nommé ici ; sans effet ni sur le κ (recalculé identique) ni sur
   l'indépendance (jamais ann1 ni les motivations) ;
2. LE COMPTE DES TABLEAUX : tableaux-rapport.md (la sortie de
   l'extracteur) compte « 37 événements — note 18 » et porte la note
   « FIN DE SÉANCE 3 — LIVRABLE v3 » quand le journal livré compte 36
   (note 17) et s'arrête à « CORRECTION de lecture » — la note de clôture
   vécut au journal au moment de l'extraction mais manque au journal
   livré ; le RAPPORT, lui, dit 36 : cohérent au livré ;
3. LA SECTION FINALE DU RAPPORT (« LES FICHIERS DE LA SESSION ») demeure à
   l'état v1 : « le journal append-only (14 événements) » et « proxy-
   replique.exe (sha256:0e162469944a992e…) » — l'empreinte de la v1 ; le
   corps du rapport dit 36 événements et 668c3b44… (recoupé sur la pièce :
   le vrai sha256 est 668c3b44…) : le résidu de rédaction nommé ;
4. LA GRILLE GELÉE OPT-14 (sha256 9bc0ce30…) N'EST PAS AU ZIP : les
   résultats (opt14_resultats.json) sont là, mais la grille elle-même (les
   18 énoncés gelés avant mesure) manque — la campagne OPT-14 n'est pas
   REJOUABLE depuis les seules pièces du zip, contrairement au κ (recalculé
   ci-dessus) et au juge (rejoué ci-dessus) ; la pièce à demander au
   réplicateur si la re-productibilité complète est voulue.

LE VERDICT DE LA VÉRIFICATION
- LE LIVRABLE v3 EST CONFORME : les jalons M0'-M2' du passant recoupés sur
  pièces, l'un après l'autre — le κ identique au recalcul, l'OPT-14 au
  token près, le juge 8/8 rejoué, le build byte-identique ;
- LA CIBLE MANQUÉE DEMEURE MANQUÉE (jamais habillée) : le κ sous n ≥ 50 —
  consigné tel quel, le registre de 35 défauts vécus en croissance vers la
  passe décisive ; l'écart OPT-14 au manuscrit EST la donnée demandée par
  le guide (le terrain M3-HTTP coûte plus cher à localiser/éditer que
  Loupe, moins à ajouter) ;
- LA PORTÉE (le passant le dit lui-même) : cette réplication NE LÈVE PAS
  le N=1 — le premier réplicateur (agent Z, famille GLM) a mené M0'-M2' à
  son terme en 3 séances (la cible : < 5) ; le N=2 exige le second
  réplicateur d'une AUTRE famille (Claude, GPT, Gemini) ou humain — le
  protocole des deux journaux à atelier-w31replication2.

LES PIÈCES DE L'ATELIER (l'atelier-w34passant à l'état 530)
- TRIADE-replication-W30-v3.zip — le livrable du passant TEL QUEL ;
- replication-v3/ — les 27 pièces dépliées ;
- juge-passer-w30-v3.txt — le juge développeur rejoué (8/8 VERTS, 18,4 s) ;
- verification-w30-v3.md — le présent rapport ;
- le présent LISEZMOI porté à l'état v3.
