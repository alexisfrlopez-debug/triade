# LE PROTOCOLE RL « STABILITÉ D'ÉCRITURE MACHINE » (terrain-evidence, v1.0.0-draft)

> Extrait de TRIADE (la vague 35, le prompt 8, tâche 3). La récompense =
> LE VERDICT DU JUGE, jamais une similarité. Pré-enregistrement par hash
> AVANT toute mesure. Aucun juge affaibli. Aucun scellé TRIADE touché.

## 1. L'ENVIRONNEMENT (les pièces existantes, référencées)

- LE GYM : atelier-gym-3x9cf4e5d/triade_gym.py — observer un fragment de
  carte → émettre la notation → RÉCOMPENSE TYPÉE MULTI-NIVEAUX (syntaxe →
  expansion → round-trip → oracle → mutation), les checks anti-hacking
  FONT PARTIE de la récompense (un jeu du juge REFUSÉ).
- LE CORPUS : atelier-corpus-2i7iy3xmg (les 109 triples v2) + les paires
  DPO v2.1 (170 + 48), les splits SCELLÉS, le canari de contamination.
- LE JUGE : le verdict de round-trip + l'oracle différentiel (jamais une
  similarité de texte — anti-récitation par construction).

## 2. L'ENTRAÎNEMENT (le geste compute — le Colab/le poste du maître)

Le notebook d'antdan : atelier-entrainement-colab-v107 (le SFT+DPO), la
voie v1071/v109 — le run d'entraînement vit au compute du maître (le bac
4 Gio ne l'porte pas — nommé, jamais maquillé). Le modèle entraîné : la
sortie du geste, publiée au HuggingFace du projet (les empreintes
consignées au registre).

## 3. L'ÉVALUATION AVANT/APRÈS (pré-enregistrée, FALSIFIABLE)

- LA GRILLE GELÉE : les 18 tâches « ajouter » (la graine 20261117, l'ordre
  JAMAIS re-tiré — le juge d'antdan INTACT à l'empreinte consignée) ;
- L'AVANT : les faisabilités publiées d'antdan (5/18 au TPL-ADD-v2 ;
  18/18 au pointeur-seul contraint W35P3 — les DEUX périmètres nommés,
  jamais confondus) ;
- L'APRÈS : le modèle entraîné passé à LA MÊME grille, le même juge, la
  même graine — le verdict TEL QUEL, vert ou rouge ;
- LA PUBLICATION : les résultats négatifs publiés TELS QUELS (la loi du
  projet — une cible manquée est une donnée, jamais une honte).

## 4. LES GARDES DE L'ÉVALUATION

1. JUGE-INTACT : l'empreinte du juge vérifiée avant/après (JUGE-MODIFIÉ =
   refus) ;
2. CANARI : le canari de contamination ABSENT des splits d'entraînement
   (vérifié par recherche littérale avant l'évaluation) ;
3. RE-TOKENISATION : écart ≤ 1 aux deux conventions ;
4. N=1 NOMMÉ : la famille du modèle entraîné et la famille du juge
   demeurent des données de la publication (jamais généralisées).

## 5. LA CONFRONTATION (le related work, SPEC § 7)

Les oracles « zero-degree-of-freedom » (Regehr 2026), l'incohérence sans
oracle (2026), « scenarios without LLM-oracle » (2026) : la circularité
attaquée au niveau SOURCE ; le présent protocole l'attaque au niveau
OCTET — le juge du round-trip n'est JAMAIS le générateur (l'assembleur
indépendant + l'oracle différentiel), la récompense n'est JAMAIS une
similarité (anti-récitation). Le reste du positionnement : SPEC.md § 7.
