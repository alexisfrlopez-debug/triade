# LE KIT DE CLÔTURE MATÉRIELLE — LES CINQ RUNS AU POSTE RÉEL (W31CLOTURE, le
# prompt 6 de l'évaluation du 01/12 : « prépare et exécute au poste réel, chaque
# run produisant sa pièce signée » — LES RUNBOOKS LIVRÉS, le geste au maître)

> LA RÈGLE (le prompt, la lettre) : « Aucun statut tapé : tout se dérive des
> pièces. INCOMPLETE demeure INCOMPLETE tant que la pièce n'existe pas. » Le
> présent dossier porte : LES CINQ RUNBOOKS (un par run, les refus nommés et le
> témoin signé par run) + LE DÉRIVATEUR (derive_statuts.py — PREUVES-STATUTS.json
> se dérive des pièces reçues, jamais frappé). L'exécution vit au poste réel du
> maître — le bac ne touche jamais le coffre (D105).

## LE RUN 1 — LE COMPTEUR NV TPM/RPMB (les quatre refus + le nominal)

La pièce d'antan : le simulateur 12/12 (atelier-w18-hetetznth, PREUVES-STATUTS
« simulateur 12/12, run matériel EN ATTENTE »). LE RUNBOOK :
1. Au poste réel : le TPM 2.0 (ou RPMB eMMC) ouvert à la session, le canal
   NV consacré à l'ancrage (l'incrément monotonique LIÉ à l'ancre RFC 3161) ;
2. LES QUATRE REFUS NOMMÉS, chacun son témoin signé :
   - ANCRE-PERDUE : la lecture sans ancre posée → REFUS, nommé ;
   - SCELAGE-NON-ENREGISTRE : l'écriture sans scellement consigné → REFUS ;
   - RETOUR-EN-ARRIERE : le compteur relu inférieur au dernier lu → REFUS ;
   - INCREMENT-NON-MONOTONE : l'incrément à blanc → REFUS ;
3. LE NOMINAL : l'ancrage (ancre + incrément) → la re-lecture conforme, le
   témoin signé (date, machine, chaîne) au journal ;
4. LA PIÈCE : run1-nv.json (le témoin signé + les quatre refus + le nominal)
   au dossier pieces-runs/ — le dérivateur le lira.

## LE RUN 2 — LA SENTINELLE WINDOWS SACL/4663 (la lecture non blanchie → PV)

1. La SACL posée sur le dossier du coffre local (l'audit 4663 armé, le
   compte dédié) ;
2. LA PREUVE : une lecture NON AUTORISÉE tentée → l'événement 4663 CONSIGNÉ
   (la pièce : l'extract du journal Sécurité, signé) ;
3. LE PV + LA DESTRUCTION LOCALE : le PV de la sentinelle vivante, la
   destruction LOCALE vérifiée — MÉDIA ET FRAGMENTS INTACTS (jamais le coffre
   touché) ;
4. LA PIÈCE : run2-sacl.json + l'extract 4663 signé.

## LE RUN 3 — LE RED-TEAM DE RESTAURATION COHÉRENTE (binaire+état)

L'ÉPREUVE (le prompt : « un couple ancien restauré doit être NOMMÉ par la
chaîne carte papier + journal Git poussé + ancre RFC 3161, le verdict
consigné comme preuve vécue ») :
1. Un couple ancien CHOISI (une édition passée : le binaire + l'état de son
   époque — jamais l'état courant) restauré au POSTE D'ESSAI (pas le coffre) ;
2. LA CHAÎNE INTERROGÉE : la CARTE PAPIER (le manifeste des empreintes de
   l'époque) nomme le couple restauré ? LE JOURNAL GIT (poussé au dépôt
   distant) porte le commit de l'époque ? L'ANCRE RFC 3161 de l'époque
   (vérifiée HORS LIGNE, openssl — le patron d'antan) couvre les pièces ?
3. LES TROIS VERDICTS NOMMÉS : CARTE-CONFORME · GIT-CONFORME · ANCRE-CONFORME
   (chaque divergence → RED-TEAM-ATTRAPÉ, le défaut nommé — c'est le but de
   l'exercice : PROUVER que la restauration cohérente EST nommée par la chaîne) ;
4. LA PIÈCE : run3-redteam.json (le couple, les trois verdicts, la preuve
   vécue consignée).

## LE RUN 4 — TAMARIN L1a/L2 + PROVERIF (la machine > 4 Gio)

Les kits d'antan : atelier-w27preuv/kit-run-reel.txt (l'empreinte consignée),
CF3-v3.spthy + CF3-v3d.spthy + CF3-v3.pv. LE RUNBOOK : la machine > 4 Gio,
tamarin-prover 1.12.0 + Maude 3.4 (les empreintes recoupées AVANT), L1a/L2
ENTIERS rejoués, ProVerif AUX SIX REQUÊTES — chaque verdict un témoin signé
(horodatage, machine, version), la pièce : run4-tamarin.json +
run4-proverif.json.

## LE RUN 5 — FENCE.I SUR SILICIUM RISC-V + LA TROISIÈME MACHINE LOUPE

1. Le fence.i au silicium RV64 (le kit d'antan w19-metal) : l'ordonnancement
   prouvé au silicium (le témoin signé, la fréquence consignée) ;
2. LA TROISIÈME MACHINE LOUPE (T0–T7+S0) : le kit pré-enregistré rejoué au
   silicium NEUF (l'empreinte CPU consignée, les 30 cas — ATT-METAL) ;
3. LA PIÈCE : run5-fencei.json + run5-machine3.json.

## LE DÉRIVATEUR (derive_statuts.py — la porte)

`python3 derive_statuts.py` : PREUVES-STATUTS.json RECOMPOSÉ des pièces
run*.json présentes à pieces-runs/ — une pièce manquante → son statut
demeure INCOMPLETE/EN ATTENTE (jamais tapé) ; le registre des attentes
(STATUTS-EN-ATTENTE.md) recomposé pareil (la classe C16 du linter y veille au
pack). La dérivation VÉCUE AU BAC à la livraison : toutes les pièces
absentes → tous les statuts EN ATTENTE, CORRECTEMENT dérivés — la porte est
aveugle à nos envies, elle ne lit que les pièces.

## LA GARDE

Aucune pièce scellée touchée ; les empreintes recoupées avant/après ; les
témoins signés par run (date, machine, empreinte) ; les refus nommés épreuvés
par kit (ANCRE-PERDUE · SCELAGE-NON-ENREGISTRE · RETOUR-EN-ARRIERE ·
INCREMENT-NON-MONOTONE au NV — le vocabulaire fermé d'antan) ; INCOMPLETE
demeure INCOMPLETE tant que la pièce n'existe pas.
