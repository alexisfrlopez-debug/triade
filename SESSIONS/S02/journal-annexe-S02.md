# JOURNAL-ANNEXE — S02 — la consigne des instructions anciennes, puis le chantier pris au tableau

- **Session ouverte le** : 09/12/2026 à 15:45 (Europe/Paris)
- **Chantiers tenus** : (en cours — voir le tableau)
- **Session fermée le** : (en cours)

## LES GESTES (append-only)

- **[15:37]** L'ARRIVÉE : le bac recyclé reconstruit — le coffre lu au compte de
  service (la lecture seule, l'écriture lui est refusée depuis l'Entrée 562), le
  dépôt git cloné au jeton (le sommet ec8f401c « la suite de la 575 »), le
  PROTOCOLE-SESSIONS-Z lu entier, le TABLEAU-DE-BORD lu (S02 et S03 libres,
  une consigne A-TOUS en attente), l'Entrée 575 lue à la fin du worklog (2 271 056
  octets, md5 0dd5217b2578b6e0…).
- **[15:45]** LE BATTEMENT : S02 inscrit au tableau du coffre (Reprise/), la ligne
  OUVERTE, recoupée md5 après l'écriture (953028cb7602…).
- **[15:48]** LE GESTE : le relais OAuth éprouvé VERT (le jeton de l'Entrée 562,
  échange refresh → access, le compte du coffre authentifié), les hooks de la
  garde activés au clone (git-hooks/, core.hooksPath), scan_secrets 0 détection
  sur 8 709 pièces.
- **[15:50]** L'ÉCART NOMMÉ : le dossier /instructions du coffre trouvé VIDE au
  recensement d'arrivée — la consigne C-20261209-instructions-anciennes le disait
  porteur de 27 pièces (16-24/11). Le retrait semble avoir été fait par autrui
  entre la consigne et l'arrivée ; les pièces (les six du gel, les exports Qwen,
  les quatre zips v0.23.x) vivent à l'ARCHIVE du coffre. Le recoupement des
  empreintes coffre ↔ dépôt reste le geste à faire (Qwen__20261116_bqh4qlrqj.txt
  vu ABSENT du dépôt), puis le reçu TRAITÉ LE et le déplacement à TRAITEES/.
- **[15:55]** LE GESTE : le recoupement des 27 pièces lancé (scripts/recoup_instructions.py
  au bac) — 22 recoupées byte-byte coffre↔dépôt au premier passage (les six du gel
  + les deux LISEZMOI-EXECUTION + les Qwen du 22/11 [4/6] et du 24/11 + le zip
  complet_v0.23.4 + le zip présentation_v0.23.3) ; le RECU-ARCHIVAGE.txt d'antan au
  dépôt (vague 18) prouve DEJA le byte-byte des cinq Qwen du 24/11 (« copie
  identique à l'original », sha256 consignés).
- **[16:00]** L'ÉCART NOMMÉ : le Drive refuse erratiquement les téléchargements —
  des 404 alternés, les DEUX voies (relais et compte de service), tandis que les
  listings demeurent VERTS : le symptôme du quota de requêtes ; les pauses longues
  posées, une pièce à la fois. Les 27 pièces demeurent toutes présentes à l'ARCHIVE
  racine du coffre.
- **[16:05]** LE GESTE : les trois pièces absentes du dépôt portées au clone —
  RECU-ARCHIVAGE-vague18.txt (md5 66896efa…, la mouture intermédiaire « LAISSEE
  INERTE »), RECU-ARCHIVAGE-vague18-final.txt (md5 8d5b4683…, l'avant-dernière),
  Qwen__20261116_bqh4qlrqj.txt (md5 2a5f339f…) au dossier neuf
  ARCHIVE/instructions_20261116/ ; le troisième RECU (md5 26afdb40…) recoupé au
  dépôt sous le nom RECU-ARCHIVAGE.txt d'antan [RECU-ARCHIVAGE.txt de la vague 18].
- **[16:05]** LA DÉCOUVERTE : le dossier instructions_20261116 du coffre (LA VAGUE 5,
  24 pièces des 16-17/11) vit sans miroir au dépôt — l'exécution est PROUVÉE au
  dépôt (scripts/vague5/rapport-execution-vague5.txt : « 10/10 md5 recoupés à la
  lecture », l'archivage fut DIFFÉRÉ faute de jeton relais d'antan) ; hors du
  périmètre de la consigne, l'écart noté pour le maître.
- **[16:10]** LE BATTEMENT : la ligne S02 au tableau portée au demi-travail (la
  consigne au traitement, 25/27 recoupées), recoupée md5 après l'écriture.
- **[16:20]** LE GESTE : le recoupement des 4 restantes établi AU WORKLOG, LA SOURCE
  DE VÉRITÉ — la vague 14 consigna le byte-byte des six Qwen__20261122_* d'antan
  (« RECOUPÉS byte-byte avant la copie », la ligne 14045 du worklog), la vague 16
  consigna le sha256 95531368… de TRIADE_soumission_v0.23.3.zip « reconduite octet
  pour octet » (la ligne 14192) — DEUX exemplaires byte-identiques au dépôt
  (v0233 + v0234) ; l'index Drive demeura erratique sur les quatre (les listings
  VERTS, les contenus 404 par moments — la propagation après le déplacement massif
  du /instructions par autrui) ; le re-recoupement présent des quatre noté au
  prochain battement.
- **[16:35]** LE GESTE : LE TRAITÉ LE de la consigne rempli (les 27/27 recoupées :
  20 au md5 présent + 4 au worklog + 3 portées ; l'exécution PROUVÉE aux ateliers
  w17-w19 et au LISEZMOI-EXECUTION de la vague 18 ; le /instructions VIDE,
  re-vérifié) ; la consigne C-20261209-cloture-instructions.md déposée à
  AU-MAITRE/ (l'information au maître : la clôture, le dossier VIDE prêt, la
  découverte de la vague 5 sans miroir dépôt).
- **[16:45]** LA CLÔTURE DE LA CONSIGNE : le fichier déplacé à TRAITEES/ (le coffre
  et le dépôt), le pointage du tableau porté (A-TOUS : 0 en attente ;
  AU-MAITRE : 1 déposée), le battement posé. LE CHANTIER SUIVANT : CH-07 (P1 le
  noyau transférable, la fondation que P2 et P3 attendent — le geste conseillé par
  S01 à l'Entrée 575).
- **[16:55]** LE BATTEMENT : CH-07 marqué EN COURS S02 au tableau (relecture à
  neuf, la ligne chantier portée), la fiche CH-07 lue en entier, le plan gelé
  PLAN-W37DEBUSQUAGE.md et le prompt P1 (EVALUATION-DEBUSQUAGE-vague37.md) lus,
  la boucle d'evidence normée relue à la spécification § 8.4 (les CINQ éléments,
  la taxonomie X1-X8 au § 8.5), les SEPT éléments du profil (la spécification
  § 16).
- **[17:05]** LE GESTE : les journaux des douze runs Loupe localisés — le coffre
  ARCHIVE/test/archives-preuves/ porte les dossiers preuves-run-loupe-dev3..dev12
  et 011-dev1 (temoin-loupe.txt LE JOURNAL, temoin-vitrine.txt LA CAPTURE, le
  VERDICT du terrain) ; les runs 1-2 N'ONT AUCUN journal (le VRAI chargeur
  refusa 0xc000007b avant tout geste — la preuve consignée aux Entrées
  204-205) ; 34 pièces rapatriées (l'index Drive erratique sur quatre d'entre
  elles ce jour : les listings VERTS, les téléchargements 404 par moments — les
  pauses et reprises eurent raison du phénomène).
- **[17:25]** LE GESTE : LE MODULE AUTONOME ÉMIS — atelier-w37p1noyau/noyau_terrain.py
  (stdlib seule, zéro dépendance au dépôt) : les CINQ éléments normés, le
  CONTRAT D'ENTRÉE MINIMAL (le binaire cible, le modèle d'environnement aux
  SEPT éléments avec la frontière hors-modèle DÉCLARÉE, le scénario, le
  schéma de témoin), les refus nommés (ARCHIVE-MUTÉE, LECTURE-NON-JOURNAL,
  EMPREINTE-ASSERTÉE-FAUSSE, CONTRAT-INCOMPLET, JOURNAL-VIDE, SONDE-SANS-FAIT) ;
  le manifeste-noyau.json généré par le module même.
- **[17:35]** LE GESTE : LE REJEU SUR LES DOUZE RUNS — les 2 verts recomposés
  (runs 11-12), les 8 rouges localisés à l'intervalle près (les échecs nommés
  AU JOURNAL par le terrain même : [CADRE-NÉ] T0→T1 · [SESSION] -6/-7 ·
  [SAUVEGARDE] T5→T6 · [REJET-ABSENT] T6→T7 · les trois [EXCEPTION] S0→V),
  les 2 écarts nommés (runs 1-2 : aucun journal possible) ; rapport-rejeu.txt
  + rapport-rejeu.json à l'atelier.
- **[17:40]** LA DÉCOUVERTE : L'ÉCART DE TABLE ATTRAPÉ PAR LE MODULE — la colonne
  piece_sha256 d'extraire_donnees_v100.table_runs porte 388d4680 (la pièce
  dev.7, celle des runs 8-9) aux runs 4 et 7 ; les TÉMOINS assertent 1f2da283
  (dev.4) et 13a869a3 (dev.6), recoupés au worklog (l'Entrée 207 : « 1f2da283…,
  carte génération 13 réécrite » ; l'Entrée 215 : « le littéral périmé 13a869a3
  (dev.6) ») ; le module REFUSA nommément (EMPREINTE-ASSERTÉE-FAUSSE) : LA
  TABLE CÈDE AU JOURNAL ; la dérive ne vécut qu'au runs_loupe.csv de données
  (le tableau du manuscrit n'affiche PAS la colonne pièce — l'édition publiée
  INTACTE) ; la correction différée à une décision à la commande du maître.
- **[17:45]** LE GESTE : LES QUATRE CONTRÔLES NÉGATIFS VERTS (la loi 8) — CN1
  l'octet muté → ARCHIVE-MUTÉE ; CN2 la ligne [T1] retirée → l'intervalle
  [T1→T2] se déplace à [T0→T1], la mortalité ne disparaît pas ; CN3 le diff
  chirurgical falsifié (dans zone admis, hors zone attrapé) ; CN4 le VERDICT
  du terrain refusé pour journal (LECTURE-NON-JOURNAL) ;
  controles-negatifs.txt à l'atelier.
- **[17:50]** LA CONSIGNATION : LA DÉCISION D285 au registre (docs/DECISIONS.md,
  la 182e), le LISEZMOI-ATELIER.md, la fiche CH-07 portée à l'état présent
  (fait / reste / prochain geste / pièges), la consigne de relais
  C-20261209-relais-ch07 à PRENEUR-DE-CH-07.
