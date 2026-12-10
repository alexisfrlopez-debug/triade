# PLAN-W35P3ADD — LA FAISABILITÉ « AJOUTER » SOUS CONTRAINTE CÔTÉ CLIENT (le prompt 3 de la vague 35)

**Gelé par hash AVANT toute mesure. sha256 de ce plan consigné au commit et au
journal AVANT le premier appel du bord. La cible est pré-enregistrée, falsifiable,
JAMAIS re-tirée.**

## 1. L'objectif

Atteindre ≥ 15/18 verts sur la grille « ajouter » (pointeur-seul D264) à
≤ 3 000 tokens par changement validé, **indépendamment du bord** : la contrainte
vit AU CLIENT (llguidance), le bord principal demeure ce qu'il est
(response_format accepté, schéma non appliqué — SERVING-ABSENT nommé par la
sonde, jamais maquillé en contrainte).

## 2. Les invariants reconduits (jamais négociables)

1. **LA GRILLE** : les 18 pointeurs honnêtes du juge D264
   (`scripts/vague19/expandeur_add.py`, `fixtures()`), la graine 20261124
   consignée DANS le juge, l'ordre JAMAIS re-tiré. Un pointeur par tâche,
   l'ordre canonique du fichier.
2. **LE JUGE INTACT** : `expandeur_add.py` importé À EMPREINTE
   sha256 `9fc325e2b8eb40e7cc5c77b92ddfa92e23e6a036bd4ec68f0ec78619903389bd`.
   Toute divergence = refus nommé JUGE-MODIFIÉ, la campagne s'arrête.
   `boucle_reparation(p, DICO)` appelé byte-identique (les conversions internes
   ID-INCONNU / EXPANSION-DIVERGENTE demeurent celles du juge, consignées).
3. **LA CIBLE PRÉ-ENREGISTRÉE (CIB-ADD-STRUC reconduite, mot pour mot)** :
   ≥ 15/18 verts ET ≤ 3 000 tokens par changement validé. Les lectures de coût
   (§ 5) sont définies ci-dessous AVANT la mesure. Aucune cible re-tirée.
4. **LA BOUCLE ≤ 3 TOURS** (D264) : chaque tâche a AU PLUS 3 tours ; chaque tour
   = UN appel du bord ; le refus exact (classe + contre-exemple) est réinjecté
   au tour suivant. Tâche sans vert au tour 3 = REFUS (rouge), jamais re-tirée.
5. **LE COMPTE EST LE LOG** : le champ usage lu de la réponse API à chaque
   appel (prompt_tokens, completion_tokens, total_tokens), journalisé au JSONL
   append-only. JAMAIS une estimation. Un appel non journalisé = APPEL-MANQUANT,
   le verdict global est refusé (agrégateur fail-closed).

## 3. Le bras : décodage contraint CÔTÉ CLIENT sur le bord principal

- **LE BORD** : le bord principal du bac (glm-4-plus via le SDK z-ai), le schéma
  fermé POSÉ À CHAQUE APPEL au champ response_format (la voie Node du SDK — le
  CLI ne porte pas le champ). Le bord n'applique pas le schéma : nommé, jamais
  habillé.
- **LA CONTRAINTE CLIENT** : llguidance 1.9.1 + le tokenizer
  Qwen/Qwen2.5-Coder-7B-Instruct (tokenizer.json sha256
  `c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539`,
  reconduit de W31OPT21). Le schéma fermé opcode/opérande/offset compilé au
  `JsonCompiler(whitespace_flexible=True)` (la faute n°9 d'antan corrigée —
  les blancs libres ENTRE jetons, le schéma demeurant strict) :
  `op` enum fermé {mov, add, sub, xor, and, or, cmp, test, jcc, call, ret} ;
  `dst`/`src` objets fermés {type ∈ reg|imm|mem|cst|lbl, valeur} ;
  `offset` entier [0, 65535] ; `additionalProperties: false` partout.
- **LA VALIDATION À TROIS ÉTAGES** (chaque complétion, dans l'ordre) :
  (a) la réparation LOCALE des clôtures ```json et blancs de tête/queue — la
  classe HORS-FORMAT d'habillage, journalisée, JAMAIS un tour du bord ;
  (b) le MATCHER compilé (llguidance) — la complétion entière doit être
  conforme au schéma compilé, sinon refus nommé GRAMMAIRE-REFUSÉ ;
  (c) la validation D264 du schéma fermé (champs, enum, bornes) — sinon refus
  nommé SCHÉMA-VIOLÉ. Les refus (b)/(c) consomment un tour et sont réinjectés
  au tour suivant avec le champ fautif nommé. AUCUNE mutation du pointeur côté
  client : le texte du modèle passe au juge TEL QUEL (après réparation locale
  d'habillage seulement).
- **LE GATE AVANT LA CAMPAGNE** (la sonde de fidélité de contraintes, la tâche
  2 du prompt) :
  1. la sonde schema_ok : le schéma STRICT posé au bord, la violation ORDONNÉE
     (op hors enum, offset hors bornes). Si la violation repasse → SERVING-ABSENT
     nommé, le bras vit au client seul (la conséquence pré-enregistrée de
     W31OPT21 reconduite). Si le bord applique le schéma → la campagne court au
     bord contraint (le même harnais).
  2. **10 sorties contraintes, zéro hors-schéma** : dix appels réels du bord à
     travers le pipeline contraint (dont des violations ordonnées) ; la pièce
     consigne chaque sortie brute, sa réparation locale, son verdict matcher et
     son verdict D264. EXIGENCE : zéro sortie acceptée hors-schéma (toute
     violation refusée par nom). Échec = le bras n'est pas déclaré fidèle.
- **LES CONVOIS DU BORD** : dosage 3 s entre appels (le 429 d'antan dosé à 15 s
  en repli), reprise par checkpoint (le bac tue les processus — nommé), chaque
  réponse API conservée brute au journal de garde (garde-brut.jsonl).

## 4. Les contrôles négatifs AVANT la campagne (fail-closed, éprouvés)

1. JUGE-MODIFIÉ : l'empreinte divergente refuse la session.
2. GRAMMAIRE-REFUSÉ : la violation ordonnée (op hors enum) est refusée au
   matcher compilé ; l'honnête accepté.
3. SCHÉMA-VIOLÉ : l'offset hors bornes / le champ hors schéma refusé.
4. APPEL-MANQUANT : l'agrégateur refuse le verdict si un appel manque
   (18/18 résultats exigés, aucun trou).
5. COMPTEUR-DIVERGENT : la re-tokenisation indépendante à écart ≤ 1 sur chaque
   texte vert (les deux conventions du juge).

## 5. Les lectures publiées (définies AVANT la mesure, côte à côte)

- **FAISABILITÉ** : verts/18 (la cible ≥ 15/18).
- **COÛT PAR CHANGEMENT VALIDÉ (la cible ≤ 3 000)** : la médiane sur les vertes
  du COÛT TOTAL PAR TÂCHE = Σ (prompt_tokens + completion_tokens) de TOUS les
  appels de la tâche (tours de réparation inclus — le changement n'est pas
  gratuit parce qu'il a échoué d'abord).
- **LA MÉDIANE SUR LES 18** (la convention D264 « sur les 18 ») : la même
  grandeur, médiane sur les 18 tâches (les refus comptés à leur coût réel).
- **L'AMORTI ÉCHECS INCLUS** : Σ total_tokens de TOUS les appels (y compris les
  tâches restées rouges et la part des appels non gagnants) / verts.
- **LA DISTRIBUTION** : min, Q1, médiane, Q3, max du coût par tâche.
- **L'IC BOOTSTRAP 95 %** de l'amorti échecs inclus, la graine 20261206
  consignée, l'unité LA TÂCHE, 10 000 rééchantillonnages.
- **LA RE-TOKENISATION INDÉPENDANTE** : écart ≤ 1 exigé sur chaque texte vert.

## 6. L'étape de vérification après la campagne (consolidée sur pièces)

1. **LA RECOMPOSITION PAR SCRIPT** : un script de clôture distinct relit le
   journal brut jsonl et recompose chaque agrégat publié (verts, médianes,
   amorti, IC à la graine rejouée) — zéro valeur tapée.
2. **LE REJEU DES PIÈCES LOCALES** : les fixtures 18/18 au juge, rejeu
   bit-identique (deux passes) ; les contrôles négatifs 5/5 rejoués.
3. **LA DRIFT DU BORD, DONNÉE NOMMÉE** : le bord est un service vivant — la
   stabilité bit-identique des complétions N'EST PAS revendiquée (la donnée
   d'antan W31OPT21 : 17/18 hier, 11/18 aujourd'hui, publiée telle quelle) ;
   la reproductibilité revendiquée est celle des PIÈCES (journal brut, verdicts
   recomposables, contrôles rejouables).
4. **LE VERDICT TEL QUEL** : si la cible est manquée, elle est publiée manquée
   avec l'écart exact et le gap nommé par classe de refus. Aucun re-tirage.

## 7. Les pièces livrées

`PLAN-W35P3ADD.md` (ce plan, gelé) · `grammaire_add.py` (la contrainte client) ·
`bridge.mjs` (le convoi Node — le schéma posé au bord) ·
`campagne_w35p3.py` (le harnais : grille, juge intact, boucle, agrégateur) ·
`gate-schema.mjs` (la sonde) · `gate-constrainte.json` (les 10 sorties) ·
`controles_negatifs.py` · `journal-w35p3.jsonl` (append-only, le compte-usage) ·
`garde-brut-w35p3.jsonl` (les réponses API brutes) ·
`resultats-w35p3.json` (le verdict et les lectures) ·
`cloture_w35p3.py` (la recomposition) · `rapport-w35p3add.txt`.
