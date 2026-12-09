# PLAN-W36MURSTAT — LA CONSOLIDATION STATISTIQUE DE LA COURBE DU MUR (le prompt P2 de l'évaluation vague 36)

*(plan PRÉ-ENREGISTRÉ — le hash de la présente consigné à EMPREINTES-PLANS-VAGUE36.txt AVANT toute donnée neuve ; la graine 20261209 ; les cibles et les seuils ci-dessous NE SERONT JAMAIS re-tirés après mesure)*

## 1. LA QUESTION

La courbe du mur (mur-L2, cinq tailles : 11,2 · 14,0 · 22,0 · 49,5 · 82,0 Gio) est **n=1 par taille** : chaque point EST un run unique. La requalification D278 corrigea la sur-revendication d'échelle, mais l'affirmation « non monotone au point 14,0 Gio (−4,3 %) » repose sur **deux runs uniques sur des runtimes Colab différents** — −4,3 % est dans la plage plausible du bruit inter-instance, et AUCUN intervalle de confiance n'est publié sur l'exposant (l'évaluateur : « mon bootstrap donne IC95 ≈ [0,27 ; 0,88] — l'ajustement est faiblement déterminé »).

## 2. LE GESTE PRÉ-ENREGISTRÉ (les runs — au compute du maître)

1. **≥ 3 RUNS INDÉPENDANTS par taille AUX POINTS 11,2 et 14,0 Gio** (le test de la non-monotonie : ces deux points portent seuls l'affirmation) ;
2. **≥ 2 RUNS aux trois autres tailles** (22,0 · 49,5 · 82,0) si le compute le permet ;
3. **ENVIRONNEMENTS ET PLAFONDS IDENTIQUES aux runs consignés** : le notebook Campagne-MursFormels-0CLIC (le même), les ulimit -v aux plafonds Kio CONSIGNÉS (11 744 051 · 14 680 064 · 23 068 672 · 51 904 512 · 85 983 232 — les quotients 2²⁰ : 11,2 · 14,0 · 22,0 · 49,5 · 82,0 Gio exactement, la classe C40 recompose tout) ;
4. **CHRONOMÈTRE MONOTONE** (time.monotonic — jamais l'horloge murale), les sorties brutes ARCHIVÉES (synthese-preuves-colab.json + runs/mur-*.txt par run, la même convention que la vague 33) ;
5. chaque run indépendant = une SESSION NEUVE du runtime (le bruit inter-instance est la cible même : jamais deux runs dans la même session).

## 3. L'ANALYSE PRÉ-ENREGISTRÉE (le script analyseur_bootstrap_w36.py — livré avec la présente)

Par point : **médiane, min/max, variance inter-runs** — publiés tels quels.
L'ajustement log-log : **IC bootstrap 95 % SUR L'EXPOSANT b** (≥ 10 000 rééchantillonnages, la graine 20261209 consignée, le rejeu à graine identique BIT-IDENTIQUE exigé — l'épreuve du §5).
**LA RÈGLE DE REQUALIFICATION PRÉ-ENREGISTRÉE** : « non monotone au point 14,0 Gio » ne demeure publié QUE SI les intervalles par point le supportent (les IC des temps à 11,2 et 14,0 ne se recouvrent pas, ou le recouvrement est nommé) ; SINON la prose devient « la différence −4,3 % est DANS le bruit inter-instance — l'indétermination nommée », l'histoire datée citée. **Aucune valeur mesurée d'antan touchée** : les nouveaux runs S'AJOUTENT au registre (PREUVES-STATUTS.json, la clé murs_stat), la classe C40 recompose tout.

## 4. LES CIBLES DE L'ANALYSE (pré-enregistrées, jamais re-tirées)

- l'exposant b global aux cinq tailles : l'ESTIMATION PONCTUELLE + L'IC95 bootstrap publiés côte à côte (nulle exigence de valeur : la MESURE EST le résultat) ;
- la non-monotonie 11,2 → 14,0 : le verdict « au-delà du bruit » si et seulement si les IC par point le supportent ;
- la quasi-constance 22,0 → 49,5 : la même épreuve ;
- le statut INCOMPLETE de L1a/L2 DEMEURE INCHANGE (la décision voie 3, les cinq verdicts — aucun n'est promu ni rétrogradé par la statistique).

## 5. L'ÉPREUVE AVANT TOUTE PUBLICATION

1. recomposer chaque opérande des sorties brutes (le quotient 2²⁰ des plafonds Kio — la classe C40) ;
2. rejouer l'analyse À GRAINE IDENTIQUE deux fois — les verdicts BIT-IDENTIQUES exigés ;
3. exécuter C40 et ses quatre contrôles négatifs PLUS UN MUTANT D'EXPOSANT (b muté ±0,1 → refus nommé) ;
4. vérifier que le statut INCOMPLETE, la décision voie 3 et les cinq verdicts DEMEURENT inchangés ;
5. consigner le plan (la présente), les journaux et le rapport au journal append-only (l'Entrée de la vague).

## 6. LES LIMITES NOMMÉES (avant toute donnée)

- les runs demeurent COLAB (le T4/A100 selon la session) : le bruit inter-INSTANCE du runtime est partie du phénomène mesuré, jamais un artefact à éliminer ;
- la corrélation inter-points (le même notebook, le même corpus) demeure : l'IC bootstrap sur b suppose l'indépendance des résidus — LA RÉSERVE EST PUBLIÉE AVEC l'IC (jamais habillée) ;
- n ≥ 3 par taille aux deux points critiques demeure PETIT : l'IC sera LARGE — c'est le résultat honnête, jamais une raison de re-tirer.
