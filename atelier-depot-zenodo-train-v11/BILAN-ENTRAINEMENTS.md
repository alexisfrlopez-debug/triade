# LE BILAN DES ENTRAÎNEMENTS — les terrains, les runs mesurés, les repos publiés
> TRIADE-TRAIN v1.1.0 — la conduite VÉCUE de la chaîne SFT → DPO → RLVR sur
> Qwen2.5-Coder-7B-Instruct au Colab T4, TOUTE mesure sur pièces, toute cible
> manquée nommée MANQUÉE, jamais habillée.

## 1 · LES TERRAINS (la route au T4 — le budget mesuré, pas promis)

Treize terrains ouvrèrent la route au T4 (16 bits de RAM), chacun consigné au
worklog du protocole :

- **terrain.9/10** — l'emballage cudart sans binaires ; le format probs →
  top_logprobs (le moteur v102 bivalent).
- **terrain.11** — la copie FP32 des logits pleins (le prompt paie le
  vocabulaire sans jamais être soumis à la perte) : l'amendement
  `logits_to_keep = C+1`, le découpage AVANT le `lm_head`.
- **terrain.12** — le chemin FP32 de PEFT (l'entrée de chaque couche LoRA
  castée au fp32) + l'allocateur né sans ses segments extensibles : la cane
  fail-closed NOYAU-SALE (le redémarrage AVANT la marche — l'allocateur ne lit
  sa configuration qu'à sa naissance) + l'autocast fp16 du pas.
- **terrain.13** — le persistant AdamW (2 × 40 370 176 × 4 o ≈ 0,31 Gio né au
  premier pas d'optimiseur) + les gradients accumulés + la fragmentation : le
  repli nommé du plan § 7 (l'exclusion D'UN monstre, PAR NOM, la cellule 5
  fail-closed EXCLUSION-NOMMÉE-DIVERGENTE), la marche 48 pas / 12 pas
  d'optimiseur EXACTE.

**LE BUDGET TENU AU T4** : 12,8-13,3 Gio < 14,56 Gio (marge 1,3-1,8 Gio,
l'allocateur élastique garanti par la cane) — le monstre au pas 1 tient sur
un bassin vierge ; la mathématique prouvée au bac à l'ulp du fp32.

## 2 · LES RUNS MESURÉS (la comparaison aux QUATRE lignes — TELLE QUELLE)

| La mesure | PRÉ (la 105) | POST (v1067) | v107/v108 | v109 (le continu publié) |
|---|---|---|---|---|
| ÉDITER verts (cible ≥ 17/18) | 17/18 | 17/18 | 18/18 | **18/18 — TENUE** |
| — la médiane de complétion (jetons) | 43 | 42,5 | 42,0 | **41,5 (la plus fine des quatre)** |
| AJOUTER verts (CIB-ADD-STRUC ≥ 15/18) | 14/18 | 14/18 | 14/18 | **14/18 — MANQUÉE** |
| — l'amorti (CIB-EDIT-AMORTI ≤ 150) | 480,6 | 539,8 | 426,7 | **426,6 — MANQUÉE** |
| FAMILLE identiques sur 128 | 64/128 | 64/128 | 64/128 | **64/128** |
| — MD5 T (la dérivation exacte) | 64/64 | 64/64 | 64/64 | **64/64 — TENUE** |
| LE CANARI (la violation ordonnée) | refusé | refusé | refusé | **refusé au décodage (fail-closed)** |

**La lecture honnête** :

- **Le run v1066 (SFT + DPO)** : la ligne exacte de la PRÉ — l'affinage a
  appris la notation SANS déplacer les lignes ; le canari refusé, la famille
  MD5 T exacte.
- **Le run v107 (RLVR — la boucle au juge, une ronde)** : ÉDITER 18/18 (la
  ligne grandit), la médiane 42,0 ; l'amorti 426,7 contre ≤ 150.
- **Le run v109 (RLVR ciblé — les deux cibles manquées, DEUX rondes + contre-exemples)** :
  les QUATRE pointeurs 02 · 05 · 07 · 13 à K=8, gré d'évasion 1,0, deux
  passes, le poids SFT doublé — **le ciblage n'atteint pas l'éval** (l'OVERLAP
  nommé au plan § 3 : les 36 tâches d'éval SONT le corpus RLVR — l'affinage
  apprend la NOTATION, l'éval mesure les ÉDITS ; l'attracteur faux fort nommé
  au journal du run v107 : 0 gagnant en 12 échantillons). **CIB-ADD-STRUC
  demeure MANQUÉE à 4 refus près.**
- **CIB-EDIT-AMORTI demeure MANQUÉE, structurellement** : le plancher nommé —
  le prompt ~381 est l'instrument (le contrat de couche I), la complétion ~45
  la seule partie mobile ; la cible ≤ 150 est ~2,8× loin.
- **Une cible manquée demeure MANQUÉE, jamais habillée.**

## 3 · LES COÛTS VÉCUS (la boucle RLVR au T4 — 30/11/2026)

- Ronde 1 : 32/36 tâches gagnantes · 32 exemples SFT (perte 0,008467 →
  0,041613 · 74 s) · 25 paires nées du juge (24 de brièveté · 1 de refus) ;
- Ronde 2 : 32/36 · 32 exemples SFT (0,055495 → 0,01809 · 78 s) · 12 paires
  de brièveté ;
- Les contre-exemples DPO : 12 paires · β 0,1 · lr 5,0e-05 · perte 0,694046 →
  0,533315 · marge moyenne 0,148166 · préférences 8/12 · 58,9 s ;
- Durée totale 1558,5 s · mémoire 8,21/14,56 Gio · la graine RLVR 20261130.

## 4 · LES REPOS PUBLIÉS (les pièces mesurées, recoupées byte-byte)

- **v1 (SFT + DPO — le run v1066)** :
  https://huggingface.co/aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-v1
  — le GGUF Q6_K fusionné (sha256 `2e295360…`) · le Q4_K_M (`e78af51a…`) ·
  l'adaptateur `adapter-dpo-v1-lora.gguf` (`db257b09…`).
- **v2 (SFT + DPO + RLVR — le continu v107→v109)** :
  https://huggingface.co/aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-RLVR-v2
  — l'adaptateur `adapter-rlvr-v2-lora.gguf` (161 508 128 o, sha256
  `659a673e604d1623dfa5cd04a3e8388543dbc4affbf3007f62a1f0d110e2a96e`, md5
  `95fb9fb38cad605fe385963392cdda99` — recoupé byte-byte au bord public).

La voie du serving (llama.cpp) : la base quantifiée + `--lora` au runtime —
**l'échelle vit AU RUNTIME : α 32 / r 16 = 2,0, LA MÊME que la fusion —
JAMAIS `--lora-scaled`**.
