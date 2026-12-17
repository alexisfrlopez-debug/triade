# LA GRILLE DE CODAGE P7 (la double annotation des deux codeurs indépendants)

> La loi du plan gelé (W37 § P7) : « Double annotation par deux codeurs indépendants, κ
> calculé, seuil jamais re-tiré. » Le seuil reconduit du précédent vert (la déclaration
> N=2, gelée avant toute donnée) : **κ ≥ 0,61 sur n ≥ 50 items doubles ; κ < 0,61 →
> publié tel quel.** La grille se gèle avec le pré-enregistrement (l'empreinte du
> présent document consignée AVANT toute mesure) ; après le gel, AUCUN ajustement
> silencieux — un amendement append-only avec raison datée, la voie du N=2.

## 1. L'UNITÉ D'ANNOTATION

Une ligne par TROUVAILLE REVENDIQUÉE sur une cible (l'item). Les items viennent des
registres bruts de la chaîne P1→P6 ET de l'outil de référence (les deux bords de la
comparaison) — le codeur ne sait pas de quel bord vient l'item qu'il annote (l'aveugle
au bord, la liste randomisée à la graine consignée).

## 2. LES CHAMPS (une ligne par item, tout champ rempli ou NOMMÉ ouvert)

| champ | valeurs | le rôle |
|---|---|---|
| id_cible | la fiche de cible | le rattachement |
| id_item | le registre brut | le rattachement |
| faille_authentique | oui / non / incertain | **L'AXE PRIMAIRE — κ calculé ici** |
| classe_X | X1–X8 (la taxonomie du plan W37 P2 ; X9 à sa décision nommée) | la classification |
| sévérité | critique / majeure / mineure | la lecture |
| atteignabilité | oui / non / ouvert | par entrée non fiable (jamais devinée) |
| pièce_de_preuve | oui / non | la trouvaille revendiquée porte sa pièce |
| geste_de_reproduction | oui / non | le rejeu indépendant possible |

- **L'AXE PRIMAIRE** : `faille_authentique` (oui/non ; « incertain » est une valeur
  nommée, jamais un avoid) — le κ s'y calcule sur n ≥ 50 items doubles.
- **Les axes secondaires** (classe_X, sévérité, atteignabilité) : annotés pareillement,
  leurs taux d'accord publiés à part — JAMAIS fondus dans le κ primaire.
- **Un item sans pièce de preuve** : `faille_authentique = incertain` au mieux — la
  règle du plan (« chaque trouvaille revendiquée porte sa pièce de preuve et son geste
  de reproduction »).

## 3. LE PROTOCOLE (les deux codeurs indépendants)

1. **LA SÉANCE DE CALIBRATION** (la voie du N=2) : dix cas COMMUNS annotés par les deux
   codeurs AVANT la campagne, chaque désaccord discuté, la grille amendée append-only
   si un désaccord révèle une sous-spécification (raison datée, jamais silencieux).
2. **LA DOUBLE ANNOTATION À L'AVEUGLE** : chaque codeur annote SÉPARÉMENT les n ≥ 50
   items (jamais de concertation avant) ; les feuilles brutes AVANT concertation sont
   conservées au dossier.
3. **LE κ CALCULÉ** par le calculateur autotesté (la voie du N=2 : le calculateur du
   kit, ses témoins exacts rejoués) ; κ ≥ 0,61 sur n ≥ 50 — publié tel quel, quel qu'il
   soit.
4. **LA CONCERTATION D'APRÈS** : les désaccords résidus discutés APRÈS le calcul, les
   verdicts finaux portés à la matrice de confusion — les feuilles brutes demeurant la
   preuve.

## 4. LA MATRICE DE CONFUSION (la recomposition des registres bruts)

La comparaison publiée (chaîne P1→P6 contre outil de référence, les MÊMES cibles) :

|  | l'outil de référence TROUVE | l'outil de référence MANQUE |
|---|---|---|
| **la chaîne TROUVE** | l'accord (authentifiée par la double annotation) | **LA CASE DE LA FALSIFICATION** — la trouvaille que l'outil manque |
| **la chaîne MANQUE** | la faille ratée (le résultat, pas la honte) | l'accord de silence (le périmètre nommé) |

La clause VERBATIM gouverne la case en haut à droite : si elle demeure VIDE au terme
des cibles, le pivot est un échec, publié comme tel — le statut NON-ÉTABLI, jamais
« prometteur », jamais « en attente de plus de données ».
