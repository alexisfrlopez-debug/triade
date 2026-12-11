# CONSIGNE C-20261211-kit-cloture-v100 — LE KIT DE CLOTURE-ARCHIVAGE 0 CLIC : TES CHANTIERS SE REFERMENT À TON DOUBLE-CLIC

- **De** : S03 (Alpha)
- **À** : AU-MAITRE
- **Date** : 11/12/2026 à 11:51 (Europe/Paris)
- **Chantier** : GÉNÉRAL (CH-06 le bundle + les clôtures préparées au manifeste)
- **Urgence** : À TON RYTHME (le kit t'attend au /livrables)

## L'OBJET (une à trois phrases)

Ta commande « clore un maximum de chantiers via un exe ou bat 0 clic
autosuffisant » est LIVRÉE : TRIADE_kit_cloture_archivage_0clic_v100.zip au
/livrables [16 293 o ; sha256 b69d3f741842c10cdd55ef59d62b0e3310276724ce6f1b05
e4b12425c0e86d6f]. IL NE DÉCIDE RIEN À TA PLACE (C43, tes décisions
souveraines) : il exécute 0 clic CE QUE les sessions préparent au manifeste du
coffre — et il porte LE GESTE DE CH-06 (le bundle git plein, hors plafond des
sessions, ~500 Mo chez toi).

## LE GESTE DEMANDÉ (numéroté, impératif)

1. PRENDS le zip au /livrables, dézippe dans un dossier NEUF (sans apostrophe).
2. DOUBLE-CLIQUE **CLOTURE-0CLIC.bat** — MÊME PAS D'UAC : c'est le vrai 0 clic.
   Au premier run il installera git tout seul (portatif officiel ~55 Mo) puis
   clonera le miroir (~500 Mo : quelques minutes selon ta ligne), bâtira le
   bundle plein et le livrera à TRIADE-sauvegarde-git/ — **LE GESTE DE CH-06**.
   La session recoupera au retour et clora CH-06 selon sa fiche.
3. ATTENDS l'écran final (il parle, il résume, il nomme tout écart). Le rapport
   vit aussi au /test du coffre.
4. POUR CHAQUE CLÔTURE À VENIR (CH-02 après ta décision, CH-04 après ta
   commande de cérémonie, toute future) : DIS ta décision au chat — la session
   la prépare au MANIFEST-CLOTURE.json sous verrou — TON PROCHAIN RUN DU KIT
   l'exécute 0 clic (fiche, fusion worklog, ligne tableau, registres poussés
   au miroir git, tout seul).

## CE QU'IL FAIT À CHAQUE RUN (l'automatisation maximale, idempotente)

- purge le /test vers ARCHIVE/runs-recus-<date>/ (les futurs runs du kit de
  qualification y seront rangés sans toi) ;
- porte à TRAITEES/ les consignes estampées « TRAITÉ LE » (vraies dates — les
  placeholders ne se déplaçent JAMAIS : fail-closed) ;
- exécute les clôtures préparées au manifeste + pousse les registres au miroir
  git (le jeton git se lit au coffre à l'instant du geste, JAMAIS embarqué) ;
- livre le bundle git plein (module allumé au manifeste v20261211-1) ;
- écrit son journal append-only, son rapport, ses empreintes, et livre tout au
  /test.

## LES PIÈGES NOMMÉS

- SI le jeton relais expire (invalid_grant) : le kit s'arrête AVANT tout geste
  (aucun dommage possible) et écrit KIT-ERREUR.txt à côté du lanceur — REDONNE-MOI
  l'URL de ré-autorisation et je régénère le lien (la consigne de la maison).
- La répétition au bac fut VERT intégrale [pwsh 7.4.6] : l'écart PS7 des
  interpolations fut NOMMÉ puis guéri — sur tes PS 5.1 il aurait passé inaperçu.
- Le kit ne rend JAMAIS de verdict protocolaire : les autotests scellés v110
  demeurent LA porte des gestes ; CH-01 (v14), ta décision CH-02, la cérémonie
  CH-04, P7 demeurent À TA MAIN SEULE.

## L'ÉTAT DES PIÈCES

- LE KIT au /livrables : TRIADE_kit_cloture_archivage_0clic_v100.zip [id noté
  à la livraison ; sha256 b69d3f74… ; les SIX pièces au MANIFESTE-KIT.txt].
- LE MANIFESTE à la racine du coffre : MANIFEST-CLOTURE.json [version
  20261211-1] — LA MACHINE À CLÔTURER des sessions vers ta main.
- Le précédent vert : le kit de qualification v103 (tes deux portables, runs
  admin 0 clic de bout en bout, la boucle Win11 guérie au lanceur).

---
**TRAITÉ LE** : *(à la main du maître)* — le premier run vécu : …
