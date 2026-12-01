# PLAN-OPT21 — LES LEVIERS COMBINÉS POUR L'AMORTI ≤150 (OPT-21, le prompt 3 de
# l'évaluation du 01/12, la vague 31)

> GELÉ AVANT TOUTE MESURE : le sha256 de la présente version consigné à
> EMPREINTES-PLANS-VAGUE31.txt et le commit poussé AVANT le premier appel de
> campagne. La cible JAMAIS re-tirée ; tout résultat négatif publié tel quel.

## 1. La cible pré-enregistrée

**AMORTI PAR CHANGEMENT VALIDÉ ≤ 150 tokens natifs** (la somme des tours et
tentatives ÷ vertes, budget `usage` natif du bord) — la cible CIB-EDIT-AMORTI
du registre CIBLES.md, inchangée depuis sa pose (OPT-16/D264) : l'amorti
courant hors contrainte 1 895,67 (17 061 ÷ 9 vertes à w28) · 743,4 à la
campagne crossfamille du 01/12 (17/18 verts au même bord). La présente
campagne OPT-21 est LA campagne contrainte qui la juge.

## 2. La grille (inchangée, jamais re-tirée)

Les 18 tâches d'édition de taches-edition.json, la graine 20261117, l'ordre
canonique JAMAIS re-tiré, la boucle de réparation ≤ 3 tours, le schéma fermé
D264 étendu à l'édition (`{"op":"substituer","dst":…,"offset":…,"src":…}`),
les quatre refus fail-closed (POINTEUR-INCONNU · EMPREINTE-DIVERGENTE ·
SCHÉMA-VIOLÉ · HORS-FORMAT), l'expandeur d264 le juge inchangé.

## 3. Le gate de sélection d'endpoint (la sonde existante, re-vécue au jour)

**Le serving doit APPLIQUER le schéma** — la sonde du 26/11 (w27decco/w29decco)
frappée de neuf sur le bord du jour : la violation ordonnée servie par le
endpoint est-elle refusée AU DÉCODAGE ? Si le bord accepte response_format et
n'applique pas le schéma → **SERVING-ABSENT refusé nommément** et le bras
grammaire vit AU CLIENT SEUL. La sonde est rejouée AVANT la campagne, sa pièce
consignée (gate-opt21.json). Deuxième jambe du gate : le champ cached_tokens
du `usage` du bord — absent → le bras cache NE PEUT PAS mesurer son coût
marginal à cache-hit sur ce bord → nommé, la jambe vit au kit Colab.

## 4. Les quatre bras

| bras | levier | au bac GLM (le bord z-ai) | au kit Colab (llama.cpp) |
|---|---|---|---|
| (a) standard | le prompt d'antan OPT-16 | **mesuré** (frais, la même session) | — |
| (b) grammaire compilée côté client | llguidance 1.9.1 + tokenizer Qwen2.5-Coder-7B (la voie w29decco), validation de CHAQUE complétion au matcher compilé, réparation LOCALE (clôtures ```json, blancs de tête/queue — la classe HORS-FORMAT), JAMAIS un tour du bord | **mesuré au client seul** (SERVING-ABSENT attendu — le gate dira) | le serving applique le schéma (GBNF) → la vraie contrainte au décodage |
| (c) cache de préfixe persistant par bloc | KV-cache llama.cpp / cached_tokens du bord | **CACHED-TOKENS-ABSENT nommé** (le `usage` du bord ne porte pas le champ — la jambe 2 du gate) : le coût marginal à cache-hit est inmesurable sur ce bord | **le protocole gelé §5** : la mesure au llama-server |
| (d) b+c combinés | la grammaire ET le cache | idem (c) | idem (c)+(b) |

**L'ARBITRAGE PUBLIÉ CÔTÉ À CÔTÉ** (la leçon de la vague 30, jamais un gain
de tokens acheté par une perte de faisabilité silencieuse) : le taux aux 18
tâches, l'amorti/verte, l'IC bootstrap 95 %, le Fisher exact contre le
standard — la politique S > Perf > Opt > Coût tranche le verdict de production.

## 5. Le protocole des jambes Colab (gelé pour le kit, prompt 4)

Le kit Colab (bras open-weights) portera les jambes (c)/(d) d'OPT-21 : le
llama-server au GGUF du modèle, la grille à CROSSFAM_ENDPOINT, le champ
`cached_tokens` du `usage` llama.cpp LUI-MÊME (il expose le discount de
préfixe) — la mesure séparée du coût marginal à cache-hit (le prompt + la
notation du bloc déjà servis) et du coût nominal (le tour neuf) ; le cache
persistant PAR BLOC (un préfixe de session par bloc de notation, la grille
réutilisant le préfixe du même bloc aux tours de réparation). Le Fisher
(a) vs (c) et (b) vs (d) au même serving — cible ≤150 inchangée.

## 6. La mesure (bac, bras a et b)

- le budget `usage` natif par appel JOURNALISÉ (journal-opt21.jsonl,
  append-only, l'extracteur recompose — zéro valeur tapée) ;
- l'amorti/verte + IC bootstrap 95 % — l'unité de rééchantillonnage LA TÂCHE
  (n=18, le rééchantillonnage des tâches, pas des appels), la graine
  20261201 nommée ;
- le Fisher exact sur la faisabilité (verts vs non-verts) contre le standard ;
- le taux aux 18 tâches, la médiane prompt/complétion ;
- bras (a) mesuré FRAIS à la même session (la voie reine pour le Fisher du
  même jour, même bord, même graine) — si le quota du bord interrompt la
  campagne, la pièce w30famille du 01/12 (17/18, amorti 743,4, le même bord,
  la même graine) est citée, l'interruption NOMMÉE, jamais habillée ;
- bras (b) : UN appel du bord par tâche ; la validation au matcher compilé ;
  la réparation locale des clôtures et blancs ; toute violation plus profonde
  → ROUGE nommé, JAMAIS un tour du bord supplémentaire.

## 7. Les contrôles négatifs du client (épreuvés avant la campagne)

- la complétion VIOLANTE (l'op hors enum) → REFUSÉE au matcher compilé ;
- l'offset hors bornes → REFUSÉ au matcher (la borne 65535 du juge) ;
- la clé hors schéma → REFUSÉE (additionalProperties false) ;
- la complétion honnête (deux objets témoins) → ACCEPTÉE (le gate ne refuse
  pas tout) ;
- la réparation locale des clôtures ```json → la chaîne repairée ACCEPTÉE ;
- le rejeu des verdicts bit-identique à graine consignée.

## 8. La publication

Rapport atelier-w31opt21/rapport-w31opt21.txt : les quatre bras côte à côte
(les jambes Colab nommées EN ATTENTE du kit), le verdict recomposé depuis
journal-opt21.jsonl par l'extracteur, la cible ≤150 JAMAIS re-tirée —
MANQUÉE si manquée, TENUE si tenue, l'arbitrage politique publié.

(01/12/2026, gelé avant le premier appel — sha256 consigné, commit poussé)
