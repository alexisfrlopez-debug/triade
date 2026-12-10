# PLAN-W32ORACLE — L'INDÉPENDANCE INTER-FAMILLES DE L'ORACLE (le prompt A de
# l'évaluation du 02/12, la vague 32 — qwen14b régénère les constantes et les
# oracles différentiels depuis les seules définitions)

> GELÉ AVANT TOUTE MESURE : sha256 consigné à EMPREINTES-PLANS-VAGUE32.txt et
> commit poussé AVANT tout geste au serving. Le harnais : atelier-w30famille
> (grille_crossfamille.py + pilote_crossfamille.py + kit-colab/client_llamacpp.py)
> — le même qui mesura la famille GLM au checkpoint-reprise. AU GESTE COMPUTE
> (Colab T4, le kit openweights w31 v2 au /livrables) — le bac ne porte aucun
> modèle (la limite structurelle documentée).

## 1. La question (la circularité nommée par l'évaluateur)

L'oracle différentiel du protocole dérive de la couche I qu'il vérifie — la
circularité. Le prompt A commande la RÉGÉNÉRATION par une AUTRE famille
(qwen14b) DEPUIS LES SEULES DÉFINITIONS, sans accès à la notation ni aux
oracles existants : les 128 constantes (MD5 T[64] aux décimales de sin(2πi/64)
· SHA-256 K[64] aux racines cubiques des premiers), puis les oracles
différentiels des blocs tls13-01..04 et loupe-06 à partir de la couche I
signée. L'écart 0/64 du second modèle local 1,5B d'antan demeure la pièce
motivante — qwen14b (18/18 W31) est le candidat nommé.

## 2. Le protocole (pré-enregistré)

1. **LE PLAN CONSACRÉ AVANT LA MESURE** (sha256 du présent, la graine, les
   empreintes du modèle — tokenizer.json, config.json, le GGUF épinglé au
   manifeste : bartowski Qwen2.5-Coder-14B Q4_K_M, la même voie que W31) ;
2. **LA RÉGÉNÉRATION DES CONSTANTES** : les définitions mathématiques SEULES
   au prompt (les décimales de sin pour MD5 T ; les racines cubiques des 64
   premiers pour SHA-256 K — la spec §définitions, JAMAIS les valeurs) ;
   l'extraction par gabarit JSON fermé (le décodage contraint du bord, la
   graine consignée) ; la comparaison OCTET PAR OCTET aux constantes du
   dépôt (la pièce : la table 64+64 avec le verdict par constante) ;
3. **LA RÉGÉNÉRATION DES ORACLES** : les blocs tls13-01..04 et loupe-06 à
   partir de la couche I signée (les contrats I, JAMAIS la notation, JAMAIS
   les oracles existants) — le modèle écrit les vecteurs attendus (entrées
   épinglées, sorties prédites) ; la confrontation aux oracles du dépôt ;
4. **LE VERDICT TEL QUEL** : y compris les divergences — une divergence est
   une DONNÉE (la frontière de la capacité de la famille), jamais un échec à
   habiller ;
5. **L'ÉTAPE DE VÉRIFICATION DU PROMPT** : le rejeu à graine identique sur un
   second endpoint open-weights (qwen7b) — les TROIS sources confrontées
   (définitions, qwen14b, qwen7b), tout écart nommé, classé, archivé ;
   PREUVES-STATUTS.json mis à jour, le linter C23 recompose le statut avant
   publication.

## 3. Les livrables

atelier-w32oracle/ : le présent plan, le notebook VIVANTE (la voie du maître,
Colab T4, le patron des quatre notebooks w31), le kit (les définitions et
contrats SEULS au lot — AUCUN oracle, AUCUNE constante : la porte du kit
vérifie l'absence), les empreintes du run, la table des 128 constantes (le
verdict par constante), les oracles par bloc, la confrontation trois sources,
le rapport et PREUVES-STATUTS.json mis à jour. LA MESURE AU GESTE DU MAÎTRE
(T4, « Tout exécuter ») — les pièces montent au /test du coffre, la lecture au
bac ensuite.
