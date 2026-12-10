# PLAN-W35P8RL — LE KIT D'ENTRAÎNEMENT RL (le prompt 8 de la vague 35, la suite)

> La commande du maître (l'Entrée 541) : « l'entraînement RL du prompt 8 [le
> compute du maître] ». La source prescriptive : `instructions.txt` (P8 —
> terrain-evidence ; la tâche 3 : le protocole RL à récompense typée,
> `atelier-w35p8transfer/PROTOCOLE-RL.md`). GELÉ AVANT TOUTE DONNÉE.

## 1. LA LOI

- La récompense = LE VERDICT DU JUGE, jamais une similarité ; les checks
  anti-hacking FONT PARTIE de la récompense (un jeu du juge REFUSÉ).
- Aucun juge affaibli ; AUCUN SCELLÉ TRIADE TOUCHÉ ; pré-enregistrement par
  hash AVANT toute mesure.
- L'entraînement vit au compute du maître (le bac ne le porte pas — nommé,
  jamais maquillé) : le labo LIVRE LE KIT, le maître vit le run.

## 2. LE GESTE DU LABO (le kit v1 du protocole RL)

1. BÂTIR le notebook Colab `Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE.ipynb`
   sur le patron des v107-v109 (la route coffre → les pièces recoupées → le
   run déterministe) :
   - LE GYM : `atelier-gym-3x9cf4e5d/triade_gym.py` (observer un fragment de
     carte → émettre la notation → récompense typée multi-niveaux :
     syntaxe → expansion → round-trip → oracle → mutation) ;
   - LE CORPUS : les 109 triples v2 + les paires DPO v2.1 aux splits
     SCELLÉS, le canari de contamination ;
   - LE JUGE : le verdict de round-trip + l'oracle différentiel (jamais une
     similarité) ;
   - LA BOCLE RL : LoRA sur Qwen2.5-Coder-7B-Instruct (la génalogie du
     v1066), la graine consignée, l'horloge nommée ;
2. L'ÉVALUATION AVANT/APRÈS PRÉ-ENREGISTRÉE : la grille gelée des 18 tâches
   « ajouter » (graine 20261117, l'ordre JAMAIS re-tiré, le juge INTACT à
   l'empreinte consignée) ; l'AVANT = les faisabilités publiées (5/18 au
   TPL-ADD-v2 · 18/18 au pointeur-seul contraint W35P3 — les DEUX périmètres
   nommés) ; l'APRÈS = le même juge, la même graine, le verdict TEL QUEL ;
3. LES QUATRE GARDES au notebook : JUGE-INTACT (l'empreinte avant/après) ·
   CANARI (absent des splits, vérifié par recherche littérale) ·
   RE-TOKENISATION (écart ≤ 1 aux deux conventions) · N=1 NOMMÉ (les
   familles du modèle et du juge, des données de la publication) ;
4. LES SORTIES : l'adaptateur au /test AVANT l'éval (la loi du plan § 4
     d'antan), le rapport monté SEUL, le rapatriement, la lecture TELLE
     QUELLE — un résultat négatif publié TEL QUEL (la loi du projet).

## 3. LA VÉRIFICATION

- le notebook recoupé pièce à pièce contre les empreintes du dépôt (le gym,
  le juge, le corpus) ;
- aucune cible re-tirée ; les seuils pré-enregistrés consignés au kit ;
- la livraison au /livrables PAR LE RELAIS + le LISEZMOI du geste du maître.
