# LISEZMOI — L'ATELIER W37P6CONFORMANCE (le chantier CH-12, P6 la conformance générative)

*La vague 37 « Débusquage », le plan gelé `atelier-w37debusquage/PLAN-W37DEBUSQUAGE.md`
(empreinte `1c3fe2e4…` recoupée) ; la session S04, le 10/12/2026, à la commande du
maître « continue les chantiers prioritaires » — le seul chantier prenable au tableau
dans l'ordre des priorités.*

## LA PIÈCE DU GESTE

**L'instrument général** — `conformance_generative.py` : le moteur de conformance
générative, AGNOSTIQUE de la cible. Son contrat d'entrée (le manifeste au docstring) :
une machine à états abstraite + une implémentation concrète + une instance de test
(jamais le coffre réel, jamais un secret réel). Il fournit le reste : la campagne n
traces à graine consignée, les tirages pondérés, le pilotage EN PARALLÈLE
modèle ↔ implémentation avec confrontation pas à pas, le journal de génération (les
comptes y se lisent), le rejeu bit-identique, la réduction ddmin, la sonde
d'extension et le contrôle négatif.

**L'adaptateur CF3** — `cible_cf3.py` : le portage fidèle (octet pour octet) de la
table de correspondance du harnais `scripts/preuves_v150/pbt_raffinement_v150.py`,
le modèle INJECTÉ par chemin (v150 d'antan / v153 étendu / la copie de labo mutée),
le coffre concret `v06/coffre_cf3.py` à la phrase de test publique D192.

## LE RÉSULTAT EN CINQ LIGNES (le détail au `rapport-p6.txt`)

1. **LA REPRODUCTION** : 10 000/10 000 condensés IDENTIQUES au consigné d'antan ;
   les 660 écarts d'UNE classe reproduits ; 655/660 réduits au minimum de deux pas
   `[ouvrir_correct, falsifie_conteneur]` — les minimaux IDENTIQUES trace par trace
   au consigné.
2. **LE REJEU** : 10 000/10 000 bit-identiques ; le condensé global v150 == rejeu ==
   muté (`bc8503ec…`).
3. **LA SONDE D'EXTENSION** : le diff v150↔v153 est EXACTEMENT la classe (9 340
   identiques, 660 divergées) ; la campagne v153 : zéro écart — la frontière des
   660 fermée par l'extension, le recoup d'antan 5ey7gmjra reproduit intégral.
4. **LE CONTRÔLE NÉGATIF** : la garde d'antan restaurée en mutation sur copie de
   laboratoire (`labo/modele_v153_garde_mutee.py`, l'artefact v153 INTACT) — la
   campagne l'attrape : l'ensemble des 660 traces à écarts IDENTIQUE, les condensés
   10 000/10 000 identiques au v150 (la garde restaurée est TOUTE la différence).
5. **LA CLASSIFICATION** (le geste 5 — la distinction est le résultat) : la classe
   `falsifie_conteneur|phase=brouillon` → **sous-approximation du modèle** — les
   quatre probes vertes en même temps (`classification-p6.json`) : le modèle
   manquait un comportement RÉEL de l'implémentation ; ni défaut d'implémentation
   (P3/P4 tenaient sur chaque trace divergente), ni écart de spécification.

## LES PIÈCES

| pièce | rôle |
| --- | --- |
| `conformance_generative.py` | L'INSTRUMENT (le moteur générique — campagne, rejeu, ddmin, sonde d'extension, contrôle négatif, couverture lue des journaux) |
| `cible_cf3.py` | l'adaptateur CF3 (le contrat réalisé : le portage fidèle du v150, le modèle injecté) |
| `faire_mutation_garde.py` | le bâtisseur de la copie de labo mutée (le contrôle négatif, le diff exact gravé) |
| `labo/modele_v153_garde_mutee.py` | LA COPIE DE LABORATOIRE (jamais l'artefact v153) |
| `classification_p6.py` | le triage (la distinction est le résultat — tout recomposé des sorties brutes) |
| `rapport_p6.py` | le rapporteur (zéro chiffre tapé — tout recomposé des CSV/JSON) |
| `rapport-p6.txt` | LE RAPPORT — le maître le lit |
| `traces-v150-g20261112.csv` … `traces-v153mut-g20261112.csv` | les quatre campagnes (v150 · rejeu · v153 · muté) |
| `ecarts-v150.csv`, `ecarts-v153mut.csv` | les écarts bruts (byte-identiques entre eux — md5 recoupé) |
| `minimaux-v150.json` | les 660 minimaux (655 au pas de deux) |
| `journal-generation-v150.jsonl`, `journal-generation-v153.jsonl` | les journaux de génération (les comptes acceptés/refusés par règle s'y lisent) |
| `couverture-v150.txt`, `couverture-v153.txt` | la couverture (chaque règle, chaque chemin de refus) |
| `classification-p6.json` | le triage assemblé (les probes + la décision) |

*Les journaux du rejeu et du muté, recoupés byte-identiques au v150
(md5 `86cd758c…`), furent dédupliqués — c'est la preuve même du rejeu et du
contrôle négatif.*

## LES CORRECTIONS PORTÉES

*Le brut d'antan comptait 663 lignes d'écarts — les 3 excédentaires recoupées
DOUBLONS du rejeu 0-49 consigné (traces 13, 29, 48 re-listées) : le vrai compte
d'antan est 660 événements / 660 traces. Le présent instrument le reproduit
exactement — la correction est consignée au rapport, l'historique append-only
demeure intact.*

## LA SUITE

*P7 LE PILOTE EXTERNE — AU MAÎTRE : la sélection des cibles (corpus publics
délibérément vulnérables) et des deux codeurs indépendants ; la comparaison à
l'outil de référence EST la revendication. L'instrument P6 est prêt à recevoir
toute NOUVELLE cible branchée au contrat (cible = machine abstraite + implémentation
+ instance de test) ; la classification vivra à chaque nouvelle cible — l'analyse
se refait PAR CIBLE, jamais elle ne s'hérite.*
