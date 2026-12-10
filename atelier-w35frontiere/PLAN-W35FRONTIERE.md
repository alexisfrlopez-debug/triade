# PLAN-W35FRONTIERE — l'édition de la frontière (la vague 35 : LA VOIE 3 du maître + le prompt 1 de la vague 35)

La commande du maître : « Voie 3 puis on commence les prompts de la vague 35 ».
La voie 3 de l'Entrée 531 — LES MURS ACCEPTÉS : « le mur EST le résultat : la courbe
publiée comme la frontière mesurée de la vérification automatique sur CF3-v3 sous
l'outillage figé ; zéro run, une rédaction ; le statut épistémique sans fard ». Le
prompt 1 de la vague 35 (instructions2.txt §10, l'Entrée 534) — LA PARTITION
VALEURS/STATUTS « devient le premier geste de l'édition suivante, portant aussi le
4e point de la courbe ». L'édition v0.39.0 porte LES DEUX.

## La base (aucune pièce d'antan touchée)

- le source v0.38.0 vivant : atelier-w34edito/sources/noyau.tex (116 875 o) et
  annexes.tex (67 220 o) — PORTÉS à v0.39.0 par atelier-w35frontiere/construire_frontiere.py
  (remplacements ancrés, REFUS si une ancre manque) ;
- la spécification : scripts/spec_v160/ (le source v0.15.18 vivant) PORTÉE à v0.15.19
  par patcher_spec_v190.py — l'annexe B étendue à la plage réelle (D75–D276),
  l'ordre des blocs §1.24/§1.25 réparé (le paragraphe D275 suit son titre), la
  section « Ce que change la v0.15.19 » (la frontière + la partition) ;
- le Livre du Coffre v1.17 : RECONDUIT byte-byte (aucune retouche).

## Les gestes

1. LA RÉSERVATION DU DOI v0.39.0 AVANT LA COMPILATION (la partition tenue À LA
   NAISSANCE) : brouillon né du record v0.38.0 (24865992) par la voie API, le DOI
   réservé noté, la ligne v0.39.0 portée à DEPOTS.jsonl — le paragraphe Data
   availability du noyau DÉRIVÉ du registre au geste de génération (plus jamais
   « not minted » figé) ;
2. LE NOYAU PORTÉ À v0.39.0 : l'entête, le titre, le running header, la date
   (6 December 2026) ; LA SECTION RESULTS §3.8 NOUVELLE « The formal-walls
   campaign (wave 33): the measured frontier of automated verification » — les
   valeurs LUES des sorties brutes consignées (atelier-w33mursformels/resultats-
   colab-20261205-1436/synthese-preuves-colab.json et runs/*.txt, JAMAIS retapées) :
   les cinq rejeux (L3 VERIFIED 31,097 s [1 122 pas] · L1c VERIFIED 17,429 s ·
   L2a VERIFIED 16,967 s · occ FALSIFIED 0,144 s [3 pas] · ProVerif RUN COMPLET
   0,013 s aux trois RESULT identiques), les trois murs à 82,0 Gio (mur-L1a exit
   251 à 805,461 s ; mur-L2 exit 251 à 1 745,01 s ; negatif-T1 TIMEOUT 1 802,212 s
   au budget 1 800 s), LA COURBE DU MUR À QUATRE TAILLES (mur-L2 : 11,2 Gio →
   645,686 s · 14,3 → 617,98 · 22,0 → 1 053,744 · 82,0 → 1 745,01), l'écart
   d'environnement nommé (Ubuntu 24.04.4, Maude 3.2 par apt au A100 — tamarin
   WARNING et procède, les verdicts IDENTIQUES aux cinq environnements) ; la
   phrase d'abstract portée à la frontière (aucune valeur d'antan touchée) ;
3. LA TABLE DES STATUTS v0.39.0 (donnees/statuts_v239.tex) : la ligne CF3 Tamarin
   à L'ÉTAT DÉRIVÉ de PREUVES-STATUTS.json (la frontière, la carte du tranché :
   L3/L1c/L2a VERIFIED + la composition consignée + q2/q3 VRAIES + q1 FAUSSE au
   témoin trivial ; L1a/L2 AU MUR à quatre tailles, le négatif INCOMPLETE au
   temps) ; la ligne Independent replication à l'état vécu du worklog (le passant
   W34 : M0' exact, le juge 2/8, le kit v1.0.1 autonome, le premier réplicateur
   mené à son terme, N=1 DEMEURE, le second d'une autre famille ou humain attendu) ;
4. LA PARTITION (le prompt 1) : le paragraphe Data availability DÉRIVÉ de
   DEPOTS.jsonl (latest MINTED v0.38.0, DOI 24865992 ; les DOI datés recomposés
   du registre ; l'édition v0.39.0 au DOI réservé) ; la plage D1–D276 (dérivée
   de docs/DECISIONS.md) ; les comptes du journal DÉRIVÉS ET DATÉS (worklog
   15 486 lignes à la génération, Entrées 305–534) ; LA NOTE D.11 aux annexes
   (la règle de précédence : VALEURS-MESURÉES jamais touchées, MÉTADONNÉES-STATUT
   dérivation obligatoire depuis DEPOTS.jsonl, PREUVES-STATUTS.json, le journal
   des décisions et CIBLES.md ; toute exception datée, pièce et raison) ;
   l'entrée changelog v0.39.0 ;
5. LA GÉNÉRATION (generer_pieces_v0390.py, le patron v0380) : les preuves et la
   présentation RÉGÉNÉRÉES portant L'ÉCART INTÉGRAL depuis v0.38.0 (la frontière
   + la partition) ; « la dernière édition MINTÉE » DÉRIVÉE de DEPOTS.jsonl ;
   STATUT_TAM DÉRIVÉ de PREUVES-STATUTS.json (jamais figé) ; LES TÊTES COMPACTES
   DU REGISTRE DES CIBLES RECOMPOSÉES DE LEURS LIGNES INTÉGRALES (CIB-HARNAIS-200
   « 229/235 » la mesure qui porte le verdict TENUE · CIB-EDIT-FAISAB et
   CIB-EDIT-AMORTI les mesures courantes aux jambes mesurées · CIB-LOC-BUDGET
   « 51 M1 HISTORIQUE-DATÉ, le périmètre courant 627 ») ; LA PRÉSENTATION :
   OPT-16 à TROIS LECTURES partout (79,5 médiane · 9/18 faisabilité · 1 896
   amorti aux échecs, CIB-EDIT-OPT16) ;
6. LA PORTE (porte_generation_v0390.py) : V1..V7 reconduites + LES TROIS CLASSES
   NOUVELLES (C37 STATUT-DÉRIVÉ : le paragraphe Data availability se re-dérive du
   registre byte-exact ; C38 TÊTE-DE-LIGNE : toute tête compacte divergente de sa
   ligne refusée ; C39 LECTURE-TRIPLE : toute médiane OPT publiée accolée de sa
   faisabilité et de son amorti) ; les mutations reconduites + les QUATRE
   nouvelles (DOI muté → C21/C37 ; tête de cible mutée → C38 ; médiane sans
   faisabilité → C39 ; plage D tronquée → C37) ;
7. L'ASSEMBLAGE (assembler_packs_v0390.py) : les trois packs (soumission ·
   présentation · complet) + le MANIFESTE-PACKS-v0.39.0.json (bytes/sha256/md5) ;
8. L'ANCRE RFC 3161 (le patron v0.35.0) : le témoin sur les SIX pièces finales,
   freetsa.org, vérifié openssl hors ligne, LES FICHIERS JETONS CONSIGNÉS AU MÊME
   GESTE que l'entrée de journal (le remède reconduit) ;
9. LE MINTING v0.39.0 (la voie API, le patron 519) : les trois packs au brouillon
   réservé, LE RECOUP 3/3 md5 AVANT LE PUBLISH, PUBLISH, la vérification anonyme,
   le doi.org résolu ;
10. LA CONSIGNATION : worklog Entrée 535 (l'édition), DEPOTS.jsonl à la ligne
    v0.39.0, REPRISE_PROJET.md et OU-TROUVER au sommet, LISEZMOI-livrables-
    v0.39.0.txt, le push GitHub main (ls-remote APRÈS le geste), la sync Drive
    par le relais.

## La loi (tenue à chaque geste)

AUCUNE valeur mesurée d'antan perdue ou modifiée ; les NOUVELLES valeurs (la
frontière) viennent EXCLUSIVEMENT des sorties brutes consignées ; AUCUNE cible
re-tirée ; INCOMPLETE demeure INCOMPLETE, jamais habillé ; les MÉTADONNÉES-STATUT
DÉRIVÉES des registres, jamais figées ; le journal append-only ; les éditions
d'antan archivées, jamais réécrites ; aucun secret affiché ni commis.

## Les périmètres nommés d'avance

- le Livre du Coffre v1.17 reconduit byte-byte (aucun changement) ;
- la traduction des documents opératoires demeure LE RÉSIDU NOMMÉ (le registre
  français) ;
- le minting v0.39.0 vécu PAR LA PRÉSENTE SESSION à la commande du maître (la
  voie 3 exécutée de bout en bout : la rédaction PUBLIÉE) ;
- les prompts 2 à 8 de la vague 35 (réplication N=2, contrainte client, AES
  entrelacé profond, kits matériels, moteur E2E, garde de release, artefacts
  transférables) : COMMENCÉS au rapport de session — l'état de chacun nommé, les
  exécutables de la session exécutés (le prompt 7 en premier : la garde
  fail-closed), les gestes au maître nommés.
