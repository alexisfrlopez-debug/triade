# LE PLAN GELÉ DE L'ATELIER RÉPARER v6.1 — q7f3mz8wk

> **LA LOI DU PLAN** : ce plan est GELÉ AVANT toute mesure et toute
> réparation — son empreinte sha256 consignée à EMPREINTES-AVANT.txt
> (la discipline D211 du protocole). Un écart au plan est un écart
> NOMMÉ, jamais un geste silencieux. Le but du projet est un protocole
> qui vise le standard : **les rouges se réparent au juge, jamais en
> maquillant la mesure.**

## 1 · LA QUESTION (l'état des rouges, lu du registre v2.2)

La porte P2 du kit paires à jouer v1 a rejoué les 96 membres des 48
paires DPO v2.1 au juge du gym, et le rejeu des orphelins v6 a couvert
les cibles sans paire. LA MESURE AVANT, consignée au
registre-arbitrage.json du corpus v2.2 :

- **TROIS cibles SFT v6 marquées VERT à la grammaire GBNF sont REFUSÉES
  à la chaîne d'assemblage** (keystone/capstone) :
  - `ajouter-v6-i26111702-t0` (loupe-11-defilement) —
    HORS-FORMAT : ligne inassemblable : `and r14, 0xfffffff0`
    (l'immédiat 32 bits ≥ 0x80000000 inencodable pour un `and r64` :
    l'extension de signe le rendrait faux) ;
  - `ajouter-v6-i26111702-t1` (loupe-11-defilement) —
    HORS-FORMAT : ligne inassemblable : `mov qword ptr [rbx + 0x48], r13d`
    (la taille de la destination mémoire 64 bits ne s'accorde pas au
    registre 32 bits) ;
  - `ajouter-v6-i26111704-t0` (loupe-12-aller) —
    HORS-FORMAT : ligne inassemblable : `mov r12, byte ptr [rsp + 0x38]`
    (`mov r64, m8` n'existe pas au x86-64 : `movzx` est le mnémonique).
- **SEIZE paires DPO écartées** au v2.2 (fail-closed) — chacune porte
  l'un de ces trois chosen.
- **DEUX écarts de livraison v2.1** : le MANIFESTE v2.1 porte les
  empreintes du v2.0 (`permissif-ccby.jsonl` 2 octets CRLF ;
  `sonde-contamination.json` 590 octets) tandis que la livraison porte
  1 octet LF et 585 octets — l'écart hérité TEL QUEL au v2.2.
- **LA CAUSE RACINE** : l'instrument v6 (la grammaire GBNF de
  l'atelier 0J7YWZA2H) admet des formes que keystone refuse — nommé au
  manifeste v2.2 : « la réparation à l'atelier v6.1 ».

## 2 · LE GESTE (quatre livraisons, l'ordre est la loi)

### (A) LA RÉPARATION CIBLÉE — les cibles rouges rejugées

LA MÊME BOUCLE que la campagne v6 elle-même (« assemble → refus nommé
→ réparation ciblée ») : UNIQUEMENT la cause nommée change, la ligne
fautive corrigée, toute ligne saine demeure OCTET POUR OCTET. Les
corrections canoniques (chacune répond à un refus NOMMÉ du juge —
jamais une donnée retapée) :

| Le triple fautive | La ligne fautive (le refus nommé) | La ligne réparée (le canonique) |
|---|---|---|
| `ajouter-v6-i26111702-t0` | `and r14, 0xfffffff0` (inencodable) | `and r14d, 0xfffffff0` (la forme 32 bits — LA CORRECTION QUE LA CAMPAGNE V6 ELLE-MÊME A PRODUITE à sa tentative suivante) |
| `ajouter-v6-i26111702-t0` | `mov qword ptr [rbx + 0x48], r13d` (désalignement par mémoire) | `mov qword ptr [rbx + 0x48], r13` (la correction de la campagne v6 — sa tentative verte t2) |
| `ajouter-v6-i26111702-t1` | `mov qword ptr [rbx + 0x48], r13d` | `mov qword ptr [rbx + 0x48], r13` |
| `ajouter-v6-i26111704-t0` | `mov r12, byte ptr [rsp + 0x38]` (`mov r64, m8` n'existe pas) | `movzx r12, byte ptr [rsp + 0x38]` (le mnémonique canonique du chargement étroit) |
| `ajouter-v6-i26111704-t0` | `call CST-003` (CST-003 est une CONSTANTE, pas une cible d'appel) | `call CST-001` (le SEUL ID appelable du dictionnaire du bloc — l'IAT InvalidateRect) |
| `ajouter-v6-i26111704-t0` | `call CST-002` (idem, constante) | `call CST-001` |
| `ajouter-v6-i26111704-t0` | `rep stosb` (la forme nue diverge au round-trip capstone) | `rep stosb byte ptr [rdi], al` (la forme canonique du round-trip) |

LE JUGE DÉCIDE : chaque notation réparée passe LA CHAÎNE INTÉGRALE du
gym (syntaxe → expansion → round-trip → oracle → mutation). **Fail-closed :
une réparation refusée au juge demeure refusée, consignée telle quelle —
jamais une deuxième retouche hors tableau.** LE BUDGET : une passe par
correction nommée, le tableau ci-dessus est EXHAUSTIF.

**LA RÈGLE DE CONVERGENCE** : deux réparations qui produisent les MÊMES
octets ne livrent QU'UNE cible (le doublon ne devient jamais une donnée
d'entraînement) — la généalogie des deux parents nommée au registre.

### (B) L'INSTRUMENT v6.1 — la cause racine fermée

L'instrument contraint (la grammaire rendue exécutable, 0J7YWZA2H)
réparé par TROIS RÈGLES D'ENCODABILITÉ — ce que keystone/capstone
refusent, la grammaire le refuse DÉSORMAIS à la source :

- **(e) L'IMMÉDIAT INEXTENSIBLE** — `and/or/xor/add/sub/cmp/test` à
  destination r64 avec un immédiat ≥ 0x80000000 : REFUS (l'immédiat
  32 bits s'étend par signe au x86-64 — écrire le registre 32 bits ou
  la forme signée) ;
- **(f) L'ALIGNEMENT PAR LA MÉMOIRE** — `mov` dont un opérande est une
  mémoire à taille nommée : la taille du mot-clé (qword/dword/word/
  byte) doit S'ACCORDER à la taille du registre de l'autre opérande ;
- **(g) LA FORME CANONIQUE DU ROUND-TRIP** — les instructions à
  opérandes implicites (`rep stosb/stosd/stosq`) se notent en la forme
  COMPLÈTE canonique de capstone (ex. `rep stosb byte ptr [rdi], al`) —
  la forme nue diverge au round-trip.

L'AUTOTEST : les 8 contrôles d'origine INTACTS + les quatre formes
fautives REFUSÉES + les formes corrigées ADMISES. **Le périmètre nommé** :
cette réparation ferme l'écart d'ENCODABILITÉ (la grammaire admettait
ce que keystone refuse) ; l'écart de règle INVERSE (le juge accepte
les définitions `LBL-xxx :` que la grammaire canonique refuse — la
trouvaille 0J7YWZA2H, 17/24) demeure HORS PÉRIMÈTRE, nommé, inchangé.

### (C) LE CORPUS v2.3 — les paires ré-ouvertes, le manifeste VRAI

- `train.jsonl` : les 124 lignes du v2.2 + LES CIBLES RÉPARÉES en
  triples `v6.1` (la réparation prouvée 5.0/5.0 à la chaîne, le
  registre porte la généalogie et le diff nommé) ;
- `dpo-paires.jsonl` : les 32 paires du v2.2 + LES PAIRES RÉ-OUVERTES
  (le chosen réparé, prouvé à la chaîne, aux MÊMES rejetés que les
  paires écartées d'antan — la convergence appliquée : jamais un
  doublon) ;
- `dev.jsonl`, `test.jsonl`, `permissif-ccby.jsonl`,
  `sonde-contamination.json` : INCHANGÉS, octet pour octet (les pièces
  de la livraison v2.1) ;
- **LE MANIFESTE VRAI** : les empreintes sha256 des octets RÉELLEMENT
  livrés — l'écart de livraison v2.1 (les empreintes du v2.0) FERMÉ au
  v2.3, l'historique consigné JAMAIS MAQUILLÉ (la v2.1 demeure
  immuable, l'écart y demeure lisible) ;
- la v2.1 et la v2.2 JAMAIS TOUCHÉES (l'historique des verdicts y vit).

### (D) LE REJEU — tout vert, la preuve au juge

Les paires du v2.3 (les deux membres de chacune) rejouées au juge du
gym. **LE VERDICT VERT SI ET SEULEMENT SI** : chaque chosen PROUVÉ
5.0/5.0 à la chaîne ; chaque rejected refusé ; la discrimination
pleine à CHAQUE paire (chosen > rejected) ; AUCUN retournement ; le
canari JAMAIS joué ; le juge INTACT après (les 7 empreintes
recoupées). Toute lecture défavorable consignée TELLE QUELLE.

## 3 · LES GARDES (aucune retirée)

1. **JUGE-INTACT** — les empreintes sha256 des sept pièces du juge
   consignées AVANT et recoupées APRÈS ; toute dérive = REFUS ;
2. **LE CANARI** — jamais une cible, jamais une paire ;
3. **L'ÉTANCHÉITÉ** — aucun groupe-de-contrat du TEST au TRAIN
   (recoupé au v2.3) ;
4. **LA PORTE P2** — byte-byte contre le corpus pour chaque paire
   rejouée (sha256 par membre, verdicts recoupés, le même contrat) ;
5. **FAIL-CLOSED** — sans preuve à la chaîne, pas de cible, pas de
   paire (la règle du v2.2 reconduite : la réparation AJOUTE les
   preuves, elle ne les invente jamais).

## 4 · CE QUE CE PLAN N'EST PAS

- jamais une donnée RETAPÉE : les corrections sont les formes
  canoniques nommées au tableau § 2(A), appliquées mécaniquement —
  le juge décide ;
- jamais la v2.1 ni la v2.2 modifiées : le corpus v2.3 est une pièce
  NOUVELLE, la généalogie nommée au registre ;
- jamais un contrôle retiré : la chaîne du juge vit INTÉGRALE, la
  porte P2 reconduite ;
- jamais l'écart de règle LBL-xxx maquillé : hors périmètre, nommé
  (0J7YWZA2H).

## 5 · LES PIÈCES LIVRÉES

- `instrument_v61.py` — l'instrument réparé + son autotest ;
- `reparer_rouges_v61.py` — le geste § 2(A) : répare, juge, consigne,
  construit le v2.3 ;
- `rejouer_paires_v23.py` — le geste § 2(D) : le rejeu au juge ;
- `dataset-v2.3/` — le corpus réparé (train, paires, manifeste VRAI,
  carte, registre de réparation) ;
- `journal-reparation-v61.jsonl` — le journal append-only du geste ;
- `journal-paires-jouees-v23.jsonl` + `rapport-paires-jouees-v23.txt`
  — le rejeu et son rapport ;
- `RAPPORT-REPARATION-V61.txt` — le rapport de l'atelier ;
- `EMPREINTES-AVANT.txt` / `EMPREINTES-APRES.txt` — le plan gelé et le
  juge, avant et après.
