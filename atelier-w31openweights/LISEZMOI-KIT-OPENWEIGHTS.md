# LE KIT OPEN-WEIGHTS ÉTENDU — LES BRAS COLAB (W31OPENWEIGHTS, le prompt 4)

> Le kit W30FAMILLE reconduit (la voie : le GGUF au Drive ou du HuggingFace,
> llama-server, l'endpoint, la grille à CROSSFAM_ENDPOINT — LISEZMOI-KIT-COLAB.md
> d'antan) + LES TROIS EXTENSIONS du prompt 4 : LE TIRAGE STRATIFIÉ (le contraste
> H7 garanti par construction), LE CANARY DE DRIFT (trois témoins en début et
> fin), LES EMPREINTES AU MANIFESTE (checkpoint/tokenizer/config consignées
> AVANT le premier appel). Le bac ne porte pas les bras lourds (2 vCPU) — le
> geste Colab du maître, le T4 gratuit les porte (v100→v105 le prouva).

## La voie (au Colab, ~20 minutes par bras + la campagne ~40 min)

1. Monter le Drive (les GGUF : Qwen2.5-Coder-7B/14B-Instruct Q4_K_M ; la
   famille tierce : CodeLlama-7B-Instruct ou StarCoder2-7B) ;
2. Bâtir llama.cpp (la cellule unique : `clone + cmake -DGGML_CUDA=ON + make`) ;
3. Lancer le serveur : `./llama-server -m <gguf> --port 8000 -c 4096
   --cache-reuse` (**--cache-reuse : les jambes OPT-21 y vivrent**, voir plus
   bas) ;
4. Copier le présent dossier au Colab (les cinq pièces : tirage_stratifie.py ·
   campagne_openweights.py · client_llamacpp.py · le LISEZMOI · l'ordre) ;
5. La campagne :
   ```
   CROSSFAM_ENDPOINT=http://localhost:8000/v1 \
   CROSSFAM_MODELE=<le nom du GGUF> \
   python3 campagne_openweights.py --famille qwen7b --gguf <chemin-du-gguf>
   ```
   — le manifeste d'empreintes d'ABORD (le GGUF + tokenizer.json + config.json
   hachés AVANT le premier appel), le CANARY DE DÉBUT (les trois témoins : un
   par famille), la grille canonique standard × 18, comprimé × 18, LA JAMBE H7
   (standard × 18 à l'ORDRE STRATIFIÉ), le CANARY DE FIN (l'écart de drift
   consigné comme donnée du bord), l'agrégat écrit ;
6. RAPPORTER au /test du Drive : `resultats-<famille>.json` +
   `manifeste-<famille>.json` + le journal — le bac recompose (le taux, les
   médianes, les tours, l'IC bootstrap 95 %, le Fisher exact contre le bras
   GLM **17/18 · 743,4 · IC [568,4 ; 1 002,7]** — la pièce w30famille).

## Le tirage stratifié (le contraste H7, garanti par construction)

`tirage_stratifie.py` — la graine **20261201** consignée AVANT le premier
appel, le tirage JAMAIS re-défait (la pièce ordre-stratifie.json, rejouable
bit-identique). LES DEUX ORDRES : le CANONIQUE (jamais re-tiré, la comparabilité
au bras GLM) et le STRATIFIÉ (une crypto par moitié, la notation à la première
moitié — les familles réparties PAR CONSTRUCTION). H7 rend un verdict MESURÉ
(l'ordre changé, le taux égaux ou non) ou NOMME l'absence de contraste —
jamais supposé.

## Les empreintes (le manifeste, l'exigence de l'évaluation)

Le checkpoint EXPOSÉ pour les open-weights : le sha256 du GGUF +
tokenizer.json + config.json consignés AVANT le premier appel (la pièce
manifeste-<famille>.json) — à l'inverse du bord GLM (le checkpoint exact non
exposé par l'API, la limite nommée).

## LES JAMBES OPT-21 AU MÊME SERVEUR (le plan gelé PLAN-OPT21.md §5)

Le même llama-server (lancé avec --cache-reuse) porte les jambes cache de
l'OPT-21 — la campagne du prompt 3 au même serving :
- JAMBE (c) — le cache de préfixe par bloc : les tours de réparation d'une
  tâche ré-envoient le MÊME préfixe (le bloc + la consigne) — le `usage` du
  serveur porte `cached_tokens` (llama.cpp expose le discount de préfixe) :
  le COÛT MARGINAL À CACHE-HIT mesuré séparément du coût nominal ;
- JAMBE (d) — la grammaire ET le cache : la contrainte au décodage (GBNF/
  json_schema au serving) + le même protocole de cache ;
- le Fisher (a) vs (c) et (b) vs (d) au même serving — la cible amorti ≤150
  JAMAIS re-tirée ; si le serveur n'expose pas cached_tokens : la jambe
  nommée CACHED-TOKENS-ABSENTE, jamais contournée.
(au bac : le gate du jour gate-opt21.json — SERVING-ABSENT + CACHED-TOKENS-
ABSENT au bord z-ai, les bras a/b vécus à atelier-w31opt21/.)

## La frontière (jamais habillée)

Un modèle 7B instruct PEUT échouer aux tâches OPT-16 plus que le bras GLM —
le résultat sera publié TEL QUEL : l'échec d'une famille est une DONNÉE, pas
un échec de la méthode. Le canary de drift : l'écart début/fin consigné comme
donnée du bord, jamais maquillé.
