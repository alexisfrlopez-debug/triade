---
license: apache-2.0
base_model: Qwen/Qwen2.5-Coder-7B-Instruct
tags:
  - triade
  - qwen
  - qwen2.5-coder
  - gguf
  - llama.cpp
  - lora
  - sft
  - dpo
  - rlvr
  - code
language:
  - fr
  - en
pipeline_tag: text-generation
---

# Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-RLVR-v2

**Le deuxième modèle entraîné avec TRIADE — le continu RLVR** : l'affinage
QLoRA **SFT + DPO + RLVR** de
[`Qwen/Qwen2.5-Coder-7B-Instruct`](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct)
sur le corpus **TRIADE-CORPUS-v2.1**, produit et mesuré par le protocole
[TRIADE](https://github.com/alexisfrlopez-debug/triade). La généalogie :
la base Qwen2.5-Coder-7B-Instruct → **v1** (SFT + DPO, le run v1066 —
[`…-Triade-SFT-DPO-v1`](https://huggingface.co/aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-v1))
→ **adapter-rlvr-v1** (la première boucle au juge, le run v107) → **v2** (les
rondes RLVR ciblées, le run v109 du 30/11/2026).

Le modèle parle la notation opératoire de TRIADE : des réponses JSON strictes
(`{"op": "substituer", "dst": …, "offset": …, "src": …}`) pour l'édition de code
machine, sous un **masque de décodage fail-closed** — toute opération hors
énumération est refusée au décodage, jamais exécutée.

## La recette (le plan gelé PLAN-V107-RLVR.md §1-§7 — la loi du run)

- **SFT + DPO** : la recette du v1 ci-dessus (QLoRA NF4 fp16 sur T4, **r 16 ·
  α 32 · dropout 0,05 aux SEPT projections**, lr 1,5e-5 cosine, 3 époques,
  batch 1×4, la perte sur la réponse seule ; le continu DPO, **48 paires** nées
  du TRAIN).
- **RLVR — la boucle au juge** (le juge = le harnais de la batterie lui-même,
  le kit v102 **INTACT** : générer → juger → récompenser la réponse conforme au
  schéma ; la réparation en une passe ; **le plus court gagnant l'exemple**) :
  - **Ronde 1** : 32/36 tâches gagnantes · 32 exemples SFT (perte
    0,008467 → 0,041613) · 25 paires nées du juge (24 de brièveté · 1 de
    refus) ;
  - **Ronde 2** : 32/36 · 32 exemples SFT (0,055495 → 0,01809) · 12 paires de
    brièveté ;
  - **Le ciblage v109** : les QUATRE pointeurs nommés **02 · 05 · 07 · 13** à
    K=8, gré d'évasion 1,0, DEUX passes de réparation, le poids SFT doublé —
    les 32 autres tâches à la lettre (K=4, 0,8, une passe) ;
  - **Les contre-exemples** : 12 paires, β 0,1 · lr 5,0e-05, la perte
    0,694046 → 0,533315, marge moyenne 0,148166, préférences 8/12 ;
  - la graine RLVR **20261130** · durée totale 1558,5 s · mémoire 8,21/14,56
    Gio au T4.

## Les fichiers (les empreintes consignées)

| Fichier | Taille | sha256 |
|---|---|---|
| `adapter-rlvr-v2-lora.gguf` (le delta seul, f16 exact — 392 tenseurs) | 161 508 128 o | `659a673e604d1623dfa5cd04a3e8388543dbc4affbf3007f62a1f0d110e2a96e` |
| `manifeste-piece-lora-v2.json` | 1 340 o | le manifeste de provenance (le coffre TRIADE) |

## La mesure (la batterie v109 — l'instrument kit v102 INTACT, le mode B au
nprobs 64 : bartowski Q6_K + `--lora` de la pièce v109, l'échelle 2,0 au
runtime, LA MÊME que la fusion)

LA COMPARAISON AUX QUATRE LIGNES — TELLE QUELLE :

| La mesure | PRÉ (la 105) | POST (v1067) | v107/v108 | **v109 (ce modèle)** |
|---|---|---|---|---|
| ÉDITER verts (cible ≥ 17/18) | 17/18 | 17/18 | 18/18 | **18/18 — TENUE** |
| — la médiane de complétion (jetons) | 43 | 42,5 | 42,0 | **41,5 (la plus fine des quatre)** |
| AJOUTER verts (CIB-ADD-STRUC ≥ 15/18) | 14/18 | 14/18 | 14/18 | **14/18 — MANQUÉE** |
| — l'amorti (CIB-EDIT-AMORTI ≤ 150) | 480,6 | 539,8 | 426,7 | **426,6 — MANQUÉE** |
| FAMILLE identiques sur 128 | 64/128 | 64/128 | 64/128 | **64/128** |
| — MD5 T (la dérivation exacte) | 64/64 | 64/64 | 64/64 | **64/64 — TENUE** |
| — SHA-256 K | 0/64 | 0/64 | 0/64 | **0/64** |
| LE CANARI (la violation ordonnée) | refusé | refusé | refusé | **refusé au décodage (fail-closed)** |

**La lecture honnête** : ÉDITER 18/18 tenu, la médiane 41,5 la plus fine des
quatre lignes ; **CIB-ADD-STRUC demeurée MANQUÉE** — les QUATRE pointeurs
02 · 05 · 07 · 13 refusés tour 3 : le ciblage K=8 à deux passes et poids doublé
**n'atteint pas l'éval** (l'OVERLAP nommé au plan § 3 : les 36 tâches d'éval
sont le corpus RLVR — l'affinage apprend la NOTATION, l'éval mesure les
ÉDITS) ; **CIB-EDIT-AMORTI demeurée MANQUÉE** — le plancher nommé : le prompt
~381 est l'instrument, la complétion ~45 la seule partie mobile, la cible ≤ 150
structurellement ~2,8× loin. **Une cible manquée demeure MANQUÉE, jamais
habillée.** Les preuves sur pièces :
`preuves-campagne-20261130T174505Z.zip` (33 236 o, sha256
`959615e7c26629963831b6f67729781bc4e5349457ad9707e7b11347f2cf7a67`).

Le gate GATE-VERT (le décodeur client refuse la violation au décodage —
llguidance 1.9.1) ; la sonde des deux enveloppes SONDE-VERTE (la jambe enrobée
parle, PAROLE-MATCHER vert à 40 jetons, GREEDY-REPLAY tenu).

## L'usage (llama.cpp)

La base quantifiée + le delta au runtime (**l'échelle vit AU RUNTIME :
α 32 / r 16 = 2,0, LA MÊME que la fusion — JAMAIS --lora-scaled**) :

```bash
llama-server -m Qwen2.5-Coder-7B-Instruct-Q6_K.gguf \
             --lora adapter-rlvr-v2-lora.gguf --port 8080 -c 8192 -ngl 99
```

Ce repo porte **le delta mesuré** (la pièce exacte du run v109, recoupée
byte-byte) ; la batterie v109 servit le modèle par `--lora` au runtime — les
GGUF fusionnés de l'ancêtre v1 demeurent au repo v1.

## La provenance

- **Le protocole** : [alexisfrlopez-debug/triade](https://github.com/alexisfrlopez-debug/triade)
  — le worklog (les Entrées 475-476), les plans gelés, les preuves.
- **Le corpus** : TRIADE-CORPUS-v2.1 — DOI
  [10.5281/zenodo.24479882](https://doi.org/10.5281/zenodo.24479882).
- **Les recettes d'entraînement** : TRIADE-TRAIN v1.0.0 — DOI
  [10.5281/zenodo.24495492](https://doi.org/10.5281/zenodo.24495492)
  (la montée **v1.1.0** — les scripts du run, le notebook — préparée).
- **L'ancêtre** :
  [`aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-v1`](https://huggingface.co/aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-v1)
  (SFT + DPO, la base de ce continu).
- **Les runs** : les notebooks d'entraînement v1066 et v109 (la route coffre
  par API), les journaux et la batterie — consignés au worklog du dépôt.

## Les licences

Le modèle de base **Qwen2.5-Coder-7B-Instruct** est Apache-2.0 ; les poids
dérivés le demeurent. Les artefacts de la chaîne TRIADE (l'adaptateur, les
recettes, le code du protocole) relèvent du projet TRIADE — **Business Source
License 1.1** (Concédant : Alexis Lopez, voir `LICENSE` du dépôt) ; le corpus
et ses licences vivent à leur DOI Zenodo.

## Ce qui suit (nommé, jamais supposé)

Les deux cibles demeurées manquées portent leur évidence : le ciblage
n'atteint pas l'éval (l'attracteur faux fort nommé au journal du run v107 —
0 gagnant en 12 échantillons) et le plancher de l'amorti est structurel
(l'instrument). La suite nommée à la clôture du run v109 : la génération des
packs v0.34.x au labo (le minting au poste du maître), la montée
TRIADE-TRAIN v1.1.0 — ou d'autres rounds visés (l'évidence contre).
