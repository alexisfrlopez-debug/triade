# PLAN-DIAGNOSTIC-ROUGES-W31 — LIRE LES ROUGES AVANT DE LES SOIGNER
(la commande du maître, 02/12/2026 : « il faudrait trouver une solution pour que les
résultats rouge soient vert » — les 4 runs W31 lancés, tierce courant, les trois autres clos)

> GELÉ AVANT TOUTE DONNÉE (la discipline d'antan, w28terrain le patron : les candidates
> nommées AVANT les données). Le présent plan ne mesure AUCUNE cible, ne touche AUCUN
> verdict publié : il LIT la cause des rouges sur pièces. La re-mesure appartient à la
> vague suivante, à son plan propre.

## 1. Les rouges nommés (l'état au 02/12 au matin, les pièces au /test)

Les 4 runs W31 (le kit TRIADE_kit_openweights_colab_w31.zip, la grille canonique 18×2
+ H7 + les jambes OPT-21) :

| famille | standard | comprimé | H7 | jambes a/b/c/d | les blocs rouges |
|---|---|---|---|---|---|
| qwen14b (clos 17:08Z) | 18/18 | 18/18 | 18/18 | 18/18 ×4 | AUCUN |
| qwen7b (clos 17:12:59Z) | 16/18 | 9/18 | 16/18 | 16/18 ×4 | loupe-03-fermer · loupe-06-md5 partout ; 9 rouges au comprimé |
| sftdpo (clos 17:37:01Z) | 16/18 | 8/18 | 17/18 | 16-17/18 | loupe-14-suivant (a) · loupe-06-md5 partout ; 10 rouges au comprimé |
| tierce (CodeLlama-7B Q4_K_M) | COURT | COURT | COURT | COURT | le run vit, les pièces à venir |
| GLM (w30famille, la référence d'antan au bac) | 17/18 | 7/18 | — | — | loupe-17-sauver (standard) ; 11 rouges au comprimé |

La classe des refus : SCHÉMA-VIOLÉ presque partout (1 HORS-FORMAT au GLM comprimé).
La jambe grammaire (b/d, response_format json_schema AU SERVING) NE SAUVE PAS les
rouges profonds (loupe-06-md5 rouge aux jambes b/c/d du sftdpo et du qwen7b) — la
forme JSON est tenue, LE CONTENU de « src » est fautif.

## 2. La pièce manquante (l'écart de journalisation, nommé)

Le harnais v1 (grille_crossfamille.une_tache) journalise le refus FINAL par SON NOM
seul (« SCHÉMA-VIOLÉ ») — le détail (r.detail) et la réponse brute du modèle sont
JETÉS : la cause des rouges est aujourd'hui DÉDUITE, pas lue. Le présent diagnostic
colmate l'écart : chaque tour journalise la réponse brute ET le refus nommé + détaillé.

## 3. Les candidates pré-enregistrées (AVANT toute donnée)

La classe « la constante revue » (15 des 18 tâches) exige la ligne NOUVELLE littérale
— la chaîne exacte, la base numérique et la casse comprises. Cinq candidates :

- **H1 ORTHOGRAPHE-BASE** : le src est une variante d'écriture de l'attendu — base
  10↔16 (« 47 » contre « 0x2f »), casse (« 0xFFFF » contre « 0xffff »), zéros de
  tête (« 0x0000ffff »), blancs — les OCTETS assemblés IDENTIQUES, la chaîne
  différente ;
- **H2 L'IDIOME CODEUR** : le src est une réécriture sémantiquement équivalente mais
  OCTETS-DIFFÉRENTS (« xor r8d, r8d » pour zéro, « test » pour « cmp » à 0) — le
  codeur normalise, la notation exige le littéral ;
- **H3 L'OFFSET** : l'offset hors plage ou la substitution ne change rien (le src
  rendu = la ligne originale) ;
- **H4 LA FORME** : la réponse n'est pas l'objet JSON (HORS-FORMAT) — attendu au
  comprimé surtout ;
- **H5 L'ELLIPSE PIÉGÉE** : le tour de réparation montre l'attendu comme
  « l'attendue «mov r8d, 47… » » — les points de suspension DANS les guillemets :
  un modèle faible copie l'ellipse dans src (le piège du harnais lui-même, pas du
  modèle).

## 4. Le pilote (le bac, le bras GLM — le même bord que w30famille)

Trois tâches rouges du bras GLM, la grille canonique inchangée, le dosage 15 s :
- loupe-17-sauver STANDARD (le rouge du standard GLM) ;
- loupe-07-cumul COMPRIMÉ (rouge comprimé GLM, la classe « l'encodage équivalent ») ;
- loupe-03-fermer COMPRIMÉ (rouge comprimé GLM ET rouge standard qwen7b — la
  constante 48→47, la candidate H1 la plus nette).

CHAQUE tour journalisé : la réponse brute, le refus nommé + détaillé, le usage.
AUCUN verdict porté — la lecture seule. La limite nommée : le bras GLM n'est PAS la
famille des rouges W31 (Qwen 7B/14B/SFT-DPO) — la cause lue au GLM éclaire la classe
du refus (le même harnais, la même grille) ; la re-mesure Qwen se vit au Colab, le
kit v2 y journalisant tout.

## 5. La suite (à la commande du maître, jamais sans lui)

Le harnais v2 (la solution) se bâtit SUR la cause lue : chaque candidate mène à son
levier (H1 → le verdict aux octets assemblés, la classe « l'encodage équivalent » du
projet ; H2/H3/H5 → le tour de réparation v2 nommant la règle exacte, l'ellipse ôtée ;
H4 → la jambe grammaire au comprimé) — les levers JAMAIS un re-jeu silencieux : la
re-mesure aux NOUVELLES règles se pré-enregistre, les verdicts anciens demeurent
publiés tels quels, les deux publiés côte à côte.

(02/12/2026, gelé avant le premier appel — le sha consigné au commit)
