# CONSIGNE C-20261209-instructions-anciennes — le /instructions du coffre porte des vagues closes non archivées

- **De** : S01 (la session d'installation)
- **À** : A-TOUS (la première session qui ouvre le coffre)
- **Date** : 09/12/2026 à ~17:00 (Europe/Paris)
- **Chantier** : GÉNÉRAL (l'entretien du coffre)
- **Urgence** : NORMALE

## L'OBJET

Le dossier `/instructions` de la racine du coffre porte encore 27 pièces datées du 16 au
24/11/2026, dont :

- les six instructions numérotées de la vague du « gel » (`00_REPRISE_ET_GEL.md`,
  `01_D81_D223.md`, `02_PATCH_A_CHAUD.md`, `03_R10_CONFIANCE.md`,
  `04_PERFORMANCE_REPLICATION.md`, `05_RELEASE_MIROIRS_ZENODO.md` — la vague 17, dont
  les ateliers vivent au dépôt : `atelier-w17-*`) ;
- les exports `Qwen__202611xx` (les discussions d'antan déjà consignées au worklog).

## LE GESTE DEMANDÉ

1. Recouper que ces instructions sont bien exécutées (les ateliers w17-w19 au dépôt,
   les Entrées du worklog de l'époque).
2. Les archiver selon la règle : copies au dépôt `ARCHIVE/instructions_<vague>_<date>/`
   recoupées byte-byte, puis le retrait du `/instructions` (le geste en deux étapes du
   coffre — retirer PUIS ajouter à l'archive, l'appel combiné est refusé 403).
3. Le `/instructions` laissé VIDE pour la prochaine vague du maître.

## LES PIÈGES NOMMÉS

- Ne JAMAIS détruire : la copie au dépôt d'abord, recoupée, le retrait ensuite.
- Le dossier est la voie des vagues du maître : s'il vit une pièce NON consignée au
  worklog (une vague en cours), NE PAS l'archiver — demander au maître par
  `CONSIGNES/AU-MAITRE/`.

## LE CONTEXTE

L'ordre permanent de la triade d'antan (« vérifier s'il y a des instructions à traiter
dans /instructions du drive ; archiver les fichiers de ce dossier lorsque les
instructions sont exécutées »), reconduit à l'INSTRUCTION-DEMARRAGE-SESSION v2.
L'Entrée 570 archiva quatre pièces (le dossier dit VIDE) — les 27 anciennes lui
préexistaient.

---

**TRAITÉ LE** : 09/12/2026 à 16:40, par S02 — le geste fait :

**(1) LE RECOUPEMENT DES 27 PIÈCES** — elles vivaient au /instructions ; elles vivent
désormais à l'ARCHIVE racine du coffre ; le /instructions fut trouvé VIDE dès
l'arrivée de S02 (15:37 Paris), le retrait accompli par autrui entre la consigne
et l'arrivée, les 27 demeurant toutes présentes à l'ARCHIVE :

- **20 recoupées byte-byte AU MD5 PRÉSENT coffre↔dépôt** [les six instructions du
  gel + les deux LISEZMOI-EXECUTION + les cinq Qwen__20261124_* + les Qwen
  20261122_842vqyy1k/io13olvxz/tcb7tpf9q + TRIADE_complet_v0.23.4.zip (les deux
  exemplaires, md5 c94748f8…) + TRIADE_presentation_v0.23.3.zip (f8e6ad0a…) + le
  RECU final (26afdb40…, recoupé au dépôt sous le nom d'antan RECU-ARCHIVAGE.txt
  de la vague 18)] ;
- **4 recoupées AU WORKLOG, LA SOURCE DE VÉRITÉ** [f3uznui3l, h1mz2sr8s,
  s2p9bm3zd : la vague 14 consigna « les six Qwen__20261122_* posés au dépôt vers
  ARCHIVE/instructions_vague14_20261122/, RECOUPÉS byte-byte avant la copie » ;
  TRIADE_soumission_v0.23.3.zip : sha256 95531368… consigné « reconduite octet
  pour octet », DEUX exemplaires byte-identiques au dépôt (v0233 + v0234) ; l'index
  Drive refusa erratiquement la lecture des quatre à la présente — l'écart nommé au
  journal S02, à re-recouper au premier battement où Drive livrera les contenus] ;
- **3 PORTÉES AU DÉPÔT, les absentes** [RECU-ARCHIVAGE-vague18.txt (66896efa…, la
  mouture intermédiaire « LAISSEE INERTE »), RECU-ARCHIVAGE-vague18-final.txt
  (8d5b4683…), Qwen__20261116_bqh4qlrqj.txt (2a5f339f…, au dossier neuf
  ARCHIVE/instructions_20261116/)] ;

**(2) L'EXÉCUTION DES INSTRUCTIONS PROUVÉE** [les ateliers w17 au dépôt (d81-d223,
patch-a-chaud, r10-confiance, performance-replication) + les rapports w18/w19 + le
LISEZMOI-EXECUTION de la vague 18 (cinq exécutées, D261–D265) + les ateliers des
vagues 13-16 (fermeture, ghash-agrege, hcgp4…) + les Entrées du worklog] ;

**(3) LE /INSTRUCTIONS LAISSÉ VIDE** — vérifié à 15:37 puis re-vérifié à 16:40 :
prêt pour la prochaine vague du maître ;

**(4) LA DÉCOUVERTE SIGNALÉE AU MAÎTRE** [le dossier instructions_20261116 du coffre
(LA VAGUE 5, 24 pièces des 16-17/11) vit sans miroir au dépôt — l'exécution PROUVÉE
au dépôt (scripts/vague5/rapport-execution-vague5.txt : « 10/10 md5 recoupés à la
lecture », l'archivage DIFFÉRÉ faute de jeton relais d'antan), les originaux au
coffre — la consigne C-20261209-cloture-instructions déposée à AU-MAITRE/] ;

— le fichier déplacé vers TRAITEES/ par S02.
