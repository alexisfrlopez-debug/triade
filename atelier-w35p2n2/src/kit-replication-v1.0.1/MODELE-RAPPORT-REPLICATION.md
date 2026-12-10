# LE MODÈLE DU RAPPORT DE RÉPLICATION — APPEND-ONLY (W30REPLICATION, l'Axe 1)

Le rapport du réplicateur : les tableaux RECOMPOSÉS du journal par
`extraire_journal.py` (zéro valeur tapée à la main), les verdicts TELS QUELS,
les cibles manquées MANQUÉES.

## L'IDENTITÉ DE LA RÉPLICATION (remplie DÈS M0', jamais après coup)

- réplicateur : ______ (indépendant du développeur original) ;
- machine : ______ (le CPU et ses versions consignés) ;
- dates : M0' le __ · M1' du __ au __ · M2' du __ au __ (jamais rétrodatées) ;
- application cible : M3-HTTP (le parseur de protocole — l'AUTRE domaine) ;
- agent LLM : famille ______ (le checkpoint EXACT si exposable, sinon l'API et
  la date — l'évaluation nomme la limite, le rapport la consigne).

## LES JALONS

- M0' (½ jour) : l'installation + la course de l'oracle de référence (les
  graines AVANT, l'empreinte APRÈS — le § tableaux les porte) ;
- M1' (2 jours) : les notations http-01..08 écrites de la couche I, scellées
  au round-trip exact, jugées module par module ;
- M2' (1-2 jours) : le juge au volume réduit, les coûts en tokens (la grille
  OPT-14, n=18, budget usage natif, ≤ 3 tours), la double annotation F/L
  (κ ≥ 0,61 sur n ≥ 50).

## LES TABLEAUX (générés — la commande exacte : `python3 extraire_journal.py
journal-replication.jsonl` — coller la sortie ici, TELLE QUELLE)

<!-- LA SORTIE DE L'EXTRACTEUR ICI -->

## LES ÉCARTS AU PROTOCOLE ORIGINAL (la règle : tout écart NOMMÉ)

Un écart à la méthode du manuscrit (une convention changée, un outil
différent, une limite rencontrée) va ICI, avec sa cause et sa conséquence —
jamais en silence : la réplication honnête vit de ses écarts nommés.

## LE VERDICT DE RÉPLICATION (la conclusion que les DONNÉES portent)

- les jalons tenus : M0' __ · M1' __/8 modules __ · M2' __ ;
- les jours vécus : __ (la cible : < 5) ;
- le κ : __ à n = __ ;
- le coût médian : __ tokens (vs 674 publié à l'éditer — l'écart : __) ;
- la portée : n=2 pour la méthode si un second réplicateur passe — la
  réplication seule ne lève PAS le N=1, elle prépare le n=2 (nommé).

Une cible manquée demeure MANQUÉE, jamais habillée.
