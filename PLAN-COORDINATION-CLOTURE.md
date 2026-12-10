# LE PLAN DE COORDINATION DE LA CLÔTURE — TRIADE (l'ère de la fermeture des chantiers)

> Né le 10/12/2026 au soir (Europe/Paris) à la commande du maître : « Il va falloir clore
> tous les chantiers. Alors je veux que tu établisses un plan de coordination pour S02 et
> S04 et que tu leur distribues des tâches à effectuer, en ayant attribué au préalable un
> ordre de priorité aux chantiers prévus et démarrés restants. » Porté par S03 (Alpha, la
> coordinatrice). Le présent plan gouverne LA CLÔTURE DES CHANTIERS RESTANTS — il sert le
> protocole (`PROTOCOLE-SESSIONS-Z.md` demeure la constitution), le worklog (la source de
> vérité) et le maître (seul souverain). En cas de contradiction : le worklog, puis
> `REPRISE_PROJET.md`, puis le protocole — le maître tranche en dernier ressort.

---

## 1. L'ÉTAT DE DÉPART (au 10/12 au soir, à l'Entrée 588)

Sept chantiers demeurent NON CLOS. Six sont clos : CH-07 (S02), CH-08 et CH-11 (S03),
CH-09, CH-12 et CH-13 (S04). Les sept restants :

- **CH-01** LE RUN RL AU COMPUTE — EN ATTENTE DU MAÎTRE (le geste unique puis LANCER LE v14 ;
  la clôture suit le run ~42 h en ~5-6 fenêtres + l'éval APRÈS).
- **CH-02** LES SIX GESTES MATÉRIELS — EN ATTENTE DU MAÎTRE (les gestes 2-6 au silicium et
  aux machines du maître ; le geste 1 vécu INCOMPLETE 0/10, publié tel quel).
- **CH-03** LE MINTING + LA DÉCLARATION N=2 — EN VEILLE S03 (l'œuvre MINTÉE : v0.40.1
  [DOI 25039970] + l'édition N=2 v0.41.0 [DOI 25045491] + LA DIVISION DU COMPLET [le
  dépôt porte l'édition entière] ; ne restait que la clôture formelle).
- **CH-04** LE CYCLE DE RE-SIGNATURE — EN VEILLE AU CYCLE (la prochaine cérémonie à la
  commande du maître ; le kit v110 à la racine du coffre, la clé d'ère D279 ressert).
- **CH-05** L'ERRATUM DU KIT N2 — EN VEILLE (l'erratum à la révision future du kit ;
  aucune urgence protocolaire — un travail de session pur).
- **CH-06** LE BUNDLE GIT DU MIROIR — EN ATTENTE DU RELAIS COMPLET (la régénération du
  bundle plein attend le bac du maître, scripts/drive_sync.py ; la plage 502→588).
- **CH-10** P4 LES CHEMINS NON EXERCÉS — EN COURS S02 (le kit v103 attend LE GESTE DE 30
  SECONDES du maître : TERRAIN-P4-VOIE.bat, le code de sortie nomme la voie ; la clôture
  à sa commande).

## 2. L'ORDRE DE PRIORITÉ (attribué au préalable, consigné au battement — protocole § 4)

La règle du maître : les commandes du maître d'abord (sa commande de clôture couvre les
sept), puis l'urgence consignée (le geste du maître le moins coûteux d'abord), puis
l'ordre du tableau. Les rangs de clôture (R = rang, pour ne point confondre avec les P de
la vague 37) :

| Rang | Chantier | Qui clôture | Le geste du maître éventuel | La raison du rang |
|---|---|---|---|---|
| **R1** | CH-10 (démarré) | **S02** (le tient) | LE .bat v103 — **30 secondes** | Le chantier DÉMARRÉ ; le geste du maître le moins coûteux de toute la clôture ; la clôture peut atterrir aussitôt le verdict lu |
| **R2** | CH-03 | **S03** (le tient) | — aucun (l'œuvre est mintée) | La clôture purement formelle — vécue à la présente commande même |
| **R3** | CH-05 | **S02** | — aucun | Travail de session pur (l'erratum documentaire) ; fermeture rapide, aucun geste du maître |
| **R4** | CH-04 | **S04** (préparation) | LA CÉRÉMONIE (sa clé d'ère hors-ligne, le kit v110) | Préparation légère ; la cérémonie à sa commande — ou la clôture du cycle à sa décision |
| **R5** | CH-06 | **S04** (préparation) | LE BAC (drive_sync.py, le bundle plein) | Préparation légère ; le geste au maître à son poste |
| **R6** | CH-01 | le preneur après le run (**S04** tient la vigie) | LE GESTE UNIQUE + LANCER LE v14 — **à prendre TÔT** | Le geste est simple mais le run vit ~42 h : la clôture atterrit la DERNIÈRE, le geste doit partir le plus TÔT |
| **R7** | CH-02 | **S02** (le dossier de décision) | LA DÉCISION — les gestes 2-6 (silicium, cartes, machines) OU la clôture honnête sur l'état consigné | La clôture exige sa décision ; les gestes matériels ne se commandent pas à distance |

L'ordre suivi se nomme au battement : **R1 CH-10 · R2 CH-03 · R3 CH-05 · R4 CH-04 ·
R5 CH-06 · R6 CH-01 · R7 CH-02** — jamais au hasard ni par affinité (protocole § 4, v1.1).

## 3. LA DISTRIBUTION DES TÂCHES (à S02 et S04 — les consignes déposées à leurs boîtes)

**S02 — la consigne `C-20261210-plan-cloture-taches` à `CONSIGNES/S02/` :**

1. CH-10 (tenu, R1) : rester au geste du maître (le .bat v103, 30 s) ; à son verdict OU
   à sa commande de clôture (donnée : « clore tous les chantiers »), clore CH-10 selon
   § 5 — SI le verdict ne vint pas, la clôture consigne LA PIÈCE SANS VERDICT SUR
   L'OBSERVABLE (la C43 : un écart est un écart, jamais habillé).
2. CH-05 (R3) : le prendre au tableau (RÉSERVÉ S02), écrire l'erratume documentaire
   (la faute : le LISEZMOI annonce 400 cas, l'oracle en exécute 800 — le total 6 156
   tient ; le kit v1.0.1 demeure BYTE-IDENTIQUE), le porter aux bords, clore selon § 5.
3. CH-02 (R7) : assembler LE DOSSIER DE DÉCISION du maître (l'état exact des six
   gestes, leurs kits, leurs coûts — geste 2 : la carte RV64 ~100 € ; gestes 3-6 aux
   machines) — la clôture n'exécute qu'à sa décision consignée.

**S04 — la consigne `C-20261210-plan-cloture-taches` à `CONSIGNES/S04/` (à sa réouverture) :**

1. CH-04 (R4) : le prendre au tableau, régénérer la liste prescriptive à l'état courant
   (la voie de l'atelier cérémonie — le refus SOURCE-MODIFIEE est le premier du cycle
   neuf), préparer le commit ENSEMBLE + la note du geste du maître.
2. CH-06 (R5) : documenter l'état du bundle (la plage 502→588), vérifier la route
   scripts/drive_sync.py, préparer la note du geste du maître au bac.
3. CH-01 (R6) : tenir LA VIGIE — la note du geste unique + LANCER LE v14 au maître
   (le geste à prendre TÔT), le squelette de l'éval APRÈS (les quatre gardes,
   l'adapter + le rapport au /test) prêt pour le preneur.

**S03 (Alpha, la coordinatrice) — vécu à la présente commande :** CH-03 CLOS (R2) ;
le présent plan posé ; les consignes distribuées ; le chemin critique du maître
consigné (`C-20261210-plan-cloture-critique` à `AU-MAITRE/`).

## 4. LE CHEMIN CRITIQUE DU MAÎTRE (ses cinq gestes, par ordre de coût)

1. **CH-10** : double-cliquer TERRAIN-P4-VOIE.bat — 30 secondes (le code de sortie
   nomme la voie : 0x111 = WM_QUIT ; 0x1000X = GetMessageW −1/GetLastError X).
2. **CH-01** : LE GESTE UNIQUE (effacer /content/sorties-rl-v1/reprise-rl) puis
   re-télécharger le v14 du /livrables et LANCER — **à prendre tôt** : le run vit
   ~42 h en ~5-6 fenêtres ; la clôture de CH-01 atterrira la dernière, son geste doit
   partir le premier.
3. **CH-04** : la cérémonie de re-signature (sa clé d'ère — le kit v110 à la racine
   du coffre) OU la décision de clôturer le cycle sur l'état signé (l'écart nommé).
4. **CH-06** : le bac du maître (scripts/drive_sync.py) — la régénération du bundle
   plein du miroir Drive.
5. **CH-02** : la décision — les gestes matériels 2-6, ou la clôture honnête sur
   l'état consigné (le geste 1 vécu 0/10 publié tel quel, les 2-6 non exercés).

Hors plan de clôture (sa porte à lui, toujours ouverte) : **P7 la réplication humaine
externe** (la sélection des cibles et des deux codeurs indépendants — les kits à son
geste) ; les 21 consignes déjà en attente à `AU-MAITRE/`.

## 5. LA PROCÉDURE DE CLÔTURE PAR CHANTIER (le rappel du § 5 du protocole — le précédent vert)

1. La consigne de relais (fait / reste / prochain geste / pièges nommés / où vivent
   les pièces — le modèle `_MODELE-CONSIGNE.md`).
2. La fiche chantier remise à jour (le bloc d'état dit la vérité ; le journal
   appendé).
3. La fusion du worklog sous verrou (relecture à neuf de la dernière Entrée,
   numérotation à la suite — § 6).
4. Les registres portés aux TROIS BORDS (racine du coffre · `Reprise/` · dépôt git,
   recoupe md5) : `CHANTIERS-EN-COURS.md`, le bloc d'état de `REPRISE_PROJET.md`,
   `OU-TROUVER…` si des pièces nouvelles.
5. Le tableau : la ligne du chantier → CLOS, la ligne de session battue, le pointage
   des boîtes ; les verrous rendus.

## 6. LES RÈGLES DE L'ÈRE DE CLÔTURE (les garde-fous)

- **Un chantier, une session** : chaque prise se marque au tableau AVANT le travail.
- **EN ATTENTE DU MAÎTRE** : la préparation de clôture (documents, dossiers, notes)
  est commandée ; AUCUN geste technique ne se substitue au sien — jamais lancer un
  run, jamais toucher au silicium, jamais signer de sa main.
- **L'honnêteté C43** : une clôture ne déguise rien — ce qui ne fut pas vécu se
  consigne comme non vécu (le verdict absent reste « sans verdict sur l'observable »,
  le geste non exercé reste « non exercé »).
- **La clôture d'une session ≠ la clôture d'un chantier** : une session clôt ses
  chantiers selon l'ordre R1→R7, mais peut rendre son chantier en relais si son
  fenêtre meurt — la relais consigne, le suivant reprend.
- **La PERMANENTE d'amélioration** : chaque clôture cherche sa friction et la
  consigne ; l'automatisation d'abord (le présent plan EST l'outil — chaque preneur
  suit les rangs, nul besoin d'inventer localement).

## 7. LA FIN DE L'ÈRE (l'objectif du maître)

Tous les chantiers clos : CH-10 (au verdict du maître), CH-03 (vécu), CH-05, CH-04 (à
sa cérémonie ou sa décision), CH-06 (à son bac), CH-01 (au run achevé + l'éval), CH-02
(à sa décision). Restent alors au monde : le maître souverain, ses portes (P7, les
consignes AU-MAITRE), et les relais des boîtes PRENEUR-DE-CH-* pour toute réouverture.
Le worklog demeure LA SOURCE DE VÉRITÉ — la clôture s'y consigne Entrée après Entrée.

---

*Le présent plan vit à `Reprise/PLAN-COORDINATION-CLOTURE.md` (coffre) et au dépôt git
(miroir). Il se bat au tableau à chaque prise de rang. Neuf à l'Entrée 589.*
