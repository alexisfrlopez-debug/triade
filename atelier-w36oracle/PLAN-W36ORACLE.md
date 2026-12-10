# PLAN-W36ORACLE — L'INDÉPENDANCE DE L'ORACLE AU NIVEAU SPÉCIFICATION (le prompt P5 de l'évaluation vague 36)

*(plan PRÉ-ENREGISTRÉ — le hash consigné à EMPREINTES-PLANS-VAGUE36.txt AVANT toute donnée ; AUCUN artefact scellé touché, AUCUNE cible re-tirée)*

## 1. LA QUESTION

L'oracle dérive de la couche I qu'il vérifie — **la circularité nommée**. La mitigation inter-familles fut RÉFUTÉE (0/128 : les constantes cryptographiques sont mémorisées publiquement, pas dérivées). Restent **les voies mathématiques déterministes** (zéro appel modèle) et **l'instance isolée même-famille**. La présente outille la première et MESURE la seconde.

## 2. LE GESTE 1 — LA DÉRIVATION DÉTERMINISTE NON-LLM DE TOUTES LES CONSTANTES

Étendre la voie arithmétique entière exacte (la racine cubique entière d'antan) **à toutes les constantes cryptographiques du corpus** :

1. **L'INVENTAIRE** : chaque constante du corpus tls13/ (les 128 tirées d'antan + les tables, les IV, les vecteurs) nommée avec sa source de vérité QUADRUPLE : la spécification (couche I) ↔ le harnais ↔ les vecteurs RFC ↔ hashlib/openssl ;
2. **LA DÉRIVATION** : chaque constante recalculée par LA VOIE ARITHMÉTIQUE (l'entier exact : les sommes, les produits modulaires, la racine cubique de Newton en arithmétique entière — zéro flottant, zéro appel modèle) ;
3. **LA CONFRONTATION QUADRUPLE** : spec ↔ harnais ↔ hashlib ↔ vecteurs RFC — **ZÉRO DIVERGENCE EXIGÉE**, chaque divergence un refus nommé (la campagne s'arrête, jamais n'habille) ;
4. **LA LIVRAISON** : le module derive_constants_w36.py (l'unique source), le tableau généré des dérivations (constante → formule → opérandes → valeur → les quatre recoups), le rapport.

## 3. LE GESTE 2 — LA CAMPAGNE DE MUTATION DE LA COUCHE I (le test métamorphique)

**L'HYPOTHÈSE À MESURER** : muter une exigence numérotée de la couche I (pré/post-condition, invariant, vecteur) doit FAIRE ÉCHOUER l'oracle régénéré. **Une spécification mutée que l'oracle accepte est une circularité mesurée, nommée par classe.**

1. **LE PRÉ-ENREGISTREMENT DES FAMILLES DE MUTATION** (avant toute donnée) :
   - M-PRE : une pré-condition affaiblie (une borne relâchée d'un cran) ;
   - M-POST : une post-condition affirmée à tort (une égalité remplacée par une inégalité faible) ;
   - M-INV : un invariant d'état rompu (un terme soustrait de la conjonction) ;
   - M-VEC : un vecteur de test altéré (un octet d'un vecteur RFC dans la spécification) ;
   - M-SIG : une exigence hors contrat (une phrase absente du périmètre signé) — le témoin NÉGATIF de la campagne (celle-là NE DOIT PAS nécessairement échouer : elle nomme la limite du mécanisme) ;
2. **LA CAMPAGNE** : pour chaque spécification mutée — l'oracle RÉGÉNÉRÉ depuis la couche I mutée (la même voie que la session : éphémère, D1), le différentiel SUR LES CAS EXÉCUTÉS (l'émulation différentielle), le verdict ATTRAPÉ/PASSÉ ;
3. **LA GRILLE** : chaque famille × chaque spécification du corpus (le nombre exact dérivé de l'inventaire, consigné avant) ; **LA GRAINE 20261209** ; les copies de laboratoire (jamais les arbres signés — les originaux INTACTS) ;
4. **LES PUBLICATIONS** : le taux de détection PAR FAMILLE, **les survivants nommés avec leur cause**, et **le gap résiduel** (les erreurs de spécification PARTAGÉES entre l'auteur et l'oracle restent la limite — jamais habillée).

## 4. L'ÉPREUVE AVANT TOUTE PUBLICATION

1. **REJOUER la campagne à graine consignée DEUX FOIS — les verdicts BIT-IDENTIQUES** ;
2. **LE CONTRÔLE NÉGATIF VÉCU** : restaurer une spécification mutée doit rendre l'oracle VERT (la campagne détecte les deux sens) ;
3. recomposer CHAQUE taux des journaux bruts (jamais retapé) ;
4. **le linter de provenance exécuté sur le rapport** ;
5. consigner en décision append-only avec les empreintes des pièces.

## 5. LA RÈGLE DES ARTEFACTS (pré-enregistrée)

AUCUN artefact scellé touché (les arbres signés intacts — les mutations vivent aux copies de laboratoire, nommées) ; AUCUNE cible re-tirée ; le résultat — quel qu'il soit, y compris un taux de détection faible — EST publié tel quel : la circularité mesurée est un résultat, jamais un échec à habiller.
