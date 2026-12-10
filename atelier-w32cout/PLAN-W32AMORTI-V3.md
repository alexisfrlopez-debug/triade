# PLAN-W32AMORTI-V3 — LE CORRECTIF DE LA CIBLE AMORTI MANQUÉE, LU SUR PIÈCES
(la commande du maître, 03/12/2026 : « Cible amorti ≤150 MANQUÉE — il faut
corriger ce problème » — gelé AVANT toute mesure v3 ; le diagnostic et la
projection qui précèdent sont les pièces qui fondent chaque levier, citées
une à une)

## 0. Ce que le présent plan ne fait JAMAIS (la loi reconduite)

- **AUCUNE cible re-tirée** : CIB-EDIT-AMORTI ≤ 150 (tokens par changement
  validé) ET CIB-EDIT-FAISAB ≥ 15/18 demeurent MOT POUR MOT — le v3 ne bouge
  pas la cible, il la COURS ;
- **AUCUN verdict clos modifié** : les runs W32 clos du 03/12 (qwen14b 501,8 ·
  qwen7b 496,9 · sftdpo 491,6 — MANQUÉE tels quels) demeurent publiés tels
  quels ; la mesure v3 publie CÔTÉ À CÔTÉ, jamais à la place ;
- **la grille JAMAIS re-tirée** : taches-edition.json, les 18 notations, la
  graine 20261117, l'ordre canonique — INCHANGÉS (les sha256 consignés aux
  contrôles) ;
- **le juge D264 INTACT** : valider/expander IMPORTÉS de campagne_opt16.py,
  jamais recopiés ni touchés ; les quatre refus fail-closed demeurent ;
- aucun chiffre tapé : tout amorti RECALCULÉ des journaux bruts par script
  (l'étape de vérification du prompt D, la voie déjà éprouvée).

## 1. La cause lue sur pièces (le diagnostic du 03/12, DIAGNOSTIC-AMORTI-T7.json)

Le nominal 501,8 de la clôture se décompose AU TOKENIZER (la même voie que le
juge), chaque jeton logé :

| faute nommée | la cause sur pièces | le poids |
|---|---|---|
| **F3 LE PRÉFIXE REFACTURÉ** | le levier (1) « préfixe PERSISTANT » dit le préfixe STABLE servi aux 18 tâches ; l'agrégat `agrege()` le REFACTURE à chaque tâche — 212×18 = 3 816 jetons | **42,2 % du nominal** |
| **F1 L'EMPREINTE MUE** | 64 hex (57 jetons médians) portés à CHAQUE tâche pour une empreinte que le modèle ne rend JAMAIS — le juge `valider()` la recouche côté harnais (EMPREINTE-DIVERGENTE) | 1 027 jetons, 11,4 % |
| **F4 LA CONSIGNE PROLIXE** | 131 jetons médians de prose portant ~15 jetons de charge utile (la paire ancienne→nouvelle, la classe, N) | ~2 360 jetons |
| **F2 LA LIGNE VERBEUSE** | 23 jetons pour dire « N=47 » | ~414 jetons |

La conclusion de la lignée (v105 480,6 → v108 426,7 → v109 426,6 : « le
prompt ~381 l'instrument, la cible ~2,8× loin, STRUCTURELLEMENT ») se précise :
**l'amortissement promis par le levier (1) n'a jamais été réalisé dans le
compte** — le préfixe persistant, à 42 % du nominal, est refacturé au lieu
d'être amorti ; et la charge utile de la tâche nage dans ~210 jetons de
protocole par tâche (empreinte + prose + ligne verbeuse).

## 2. Les quatre leviers v3 (chacun fondé sur la pièce citée)

| levier | le changement | la pièce qui le fonde |
|---|---|---|
| **V1 L'AMORTISSEMENT RÉALISÉ AU COMPTE** | l'amorti nominal SE COMPTE : le préfixe persistant UNE FOIS + la marginale de chaque changement (user + completion) — `amorti = (P + Σ(prompt_i − P + completion_i)) / verts`, P lu du serving (la sonde préfixe : l'appel au système seul ; recoupé au cached_tokens médian des tours 1) ; le compte REFACTURÉ (préfixe à chaque appel, la lecture d'antan) et l'effectif (cached_tokens déduits) restent publiés CÔTÉ À CÔTÉ, jamais cachés | F3 : le préfixe 212×18 = 3 816 jetons refacturés — l'amortissement était promis, pas compté |
| **V2 LA CHARGE UTILE AU LIEU DE LA PROSE** | le message user porte LA CHARGE UTILE seule : `bloc · N lignes · classe` + `« ancienne » → « nouvelle »` (~43 jetons médians contre ~240) ; l'empreinte 64hex ÉLIMINÉE du bord (la validation EMPREINTE-DIVERGENTE RECONDUITE côté harnais, byte-byte) ; la sémantique PORTÉE ENTIÈRE : la paire, la classe, N, le bloc — le juge lit les mêmes objets | F1 + F4 + F2 : 57 jetons d'empreinte jamais rendue, 131 jetons de prose pour ~15 de charge |
| **V3 LE GABARIT L1 RECONDUIT** | la borne AU gabarit : « offset » : `<index 0..N-1>` et l'en-tête nomme « N est le NOMBRE de lignes, PAS un index » — la voie PLAN-HARNAIS-V2 L1, prouvée 3/3 au pilotage | le lever L1 du 02/12 : l'offset-nombre tué au champ |
| **V4 LES LEVIERS CLOS RECONDUITS** | le masque client llguidance 1.9.1 (whitespace_flexible — la faute n°9 éteinte), json_schema AU BORD (gate fail-closed), LES CHECKPOINTS T6 (le dépôt au coffre à chaque loupe jugée, la reprise à l'acquis), le journal des réponses BRUTES + le refus nommé (L4) | W32CORRECTIONS-T5/T6 vécus au champ |

## 3. Le compte v3 (les trois lignes, JAMAIS une seule lecture)

```
P                    = le préfixe persistant, lu du serving
                       (la sonde préfixe ; recoupé au cached_tokens médian)
marginal_i           = prompt_tokens_i − P + completion_tokens_i
                       (la part FRAÎCHE de la tâche i : l'usager + le bord)
amorti NOMINAL       = (P + Σ marginal_i) / verts          ← LA CIBLE ≤ 150
amorti REFACTURÉ     = Σ(prompt_i + completion_i) / verts  ← la lecture d'antan (501,8)
amorti EFFECTIF      = Σ(prompt_i + completion_i − cached_i) / verts
                                                       ← la convention cached_tokens
```

La lecture d'antan (501,8) et la convention effectif (290,3) demeurent
PUBLIÉES côte à côte — le compte v3 ajoute la ligne de la cible : ce que
coûte RÉELLEMENT un changement quand le contexte persistant est payé une
fois et servi aux 18 — c'est l'amortissement que le levier (1) promettait.

## 4. La projection (la pièce DIAGNOSTIC-AMORTI-T7.json, gelée AVANT la mesure)

Préfixe v3 ≈ 168 jetons amortis une fois · charge utile ≈ 43 jetons ·
completion médiane 52 (la pièce close) → **amorti ≈ 104 ≤ 150** ; le
refacturé ≈ 263 publié côte à côte. La projection est une ATTENTE, pas une
mesure : la mesure appartient au run.

## 5. Le protocole (la voie T6 reconduite, UNE FAMILLE PAR RUN)

Le harnais `jambe_f.py` au kit v4 : le gate (sonde schema + sonde cache
persistant + LA SONDE PRÉFIXE), la grille canonique INTÉGRALE (l'ordre
jamais re-tiré), la boucle ≤ 3 tours, la grammaire au matcher compilé, les
checkpoints à chaque loupe jugée, tous les prints au flush. Aux trois
familles open-weights au geste T4 du maître (qwen14b · qwen7b · sftdpo) ;
l'essai au bac au 1,5B CPU (la mécanique + la mesure d'essai, la frontière
connue du 1,5B publiée telle quelle — l'essai n'est pas la mesure conforme).

**L'ÉTAPE DE VÉRIFICATION (le prompt D, la lettre)** : le rejeu à graine
identique au second serving (la stabilité à ± 1 tâche) ; l'amorti RECALCULÉ
des journaux bruts PAR SCRIPT (zéro valeur tapée) ; le linter C30/C32/C33
(n=, ratios, gains) avant publication ; **MANQUÉE publiée si la cible
n'est pas tenue, jamais re-tirée**.

(03/12/2026, gelé avant la mesure v3 — le diagnostic DIAGNOSTIC-AMORTI-T7.json
et les pièces closes du /test sont les pièces fondatrices, au présent atelier)
