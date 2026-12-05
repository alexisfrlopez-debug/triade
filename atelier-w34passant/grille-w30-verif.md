# LA GRILLE OPT-14 GELÉE REÇUE ET RECOUPÉE — W30 v3-grille (l'Entrée 532)

**La pièce du maître** : `TRIADE-replication-W30-v3-grille.zip`
[69 811 o, sha256 f736f28e9492862300b4380c68d91289e73ca940b62bc3437146f39c9c351096,
md5 5c6d96d82be99db0087bbdfc1d97fe1b — reçu au bac le 05/12 13:32Z ; le nom
d'origine « TRIADE-replication-W30-v3 (1).zip » porte l'artefact « (1) » du
navigateur, renommé ici — le CONTENU jamais retouché].

**Ce que c'est** : la réponse du réplicateur à l'écart n° 4 de l'Entrée 530
— la grille gelée OPT-14 [sha256 consigné 9bc0ce30…] était ABSENTE du zip v3 :
la campagne n'était pas rejouable depuis les seules pièces. Le reçu comble
l'écart : le zip v3-grille = les 27 pièces du v3 + DEUX pièces nouvelles.

## LA VÉRIFICATION (au bac, le 05/12)

1. **L'empreinte de la grille — IDENTIQUE AU CONSIGNÉ** :
   `opt14_grille.py` [8 273 o] sha256
   `9bc0ce306d87c912b52039cf4772976badc0b9810d6e8cbd2173ae9c4fdad0c9`
   == l'empreinte gelée AVANT mesure, consignée au journal append-only du
   réplicateur (événement « OPT-14 GRILLE FINALE GELÉE ») et citée à
   l'Entrée 530. **La pièce est authentique, la campagne OPT-14 est
   désormais REJOUBABLE depuis les seules pièces du zip.**

2. **La cohérence grille ↔ résultats — 18/18** : les 18 tâches déclarées
   par `opt14_grille.py` (6 localiser · 6 éditer · 6 ajouter) génèrent
   exactement les 18 ids de `opt14_resultats.json` [16/18 verts, total
   38 026 tokens — recoupé au token près à l'Entrée 530] ; le suffixe de
   chaque id == sa position de définition dans la grille (le compteur
   `len(TACHES)+1` au gel) ; l'ensemble est IDENTIQUE, seul l'ordre du
   JSON diffère (l'ordre de course, pas celui du gel). Le 19ᵉ appel `t("`
   lu au compteur est un `print(` — faux positif nommé.

3. **Le document humain** : `opt14-grille-gelee.md` [les 18 énoncés
   verbatim + attendus + vérificateurs extraits par inspect du code réel,
   l'empreinte 9bc0ce30… citée DANS la pièce] — la règle « une réponse
   d'erreur API n'est JAMAIS verte » y vit (la règle née du faux positif
   D34), et les trois énoncés corrigés AVANT gel sont nommés (http-06 ·
   tcp-13 · http-12).

4. **Les 27 pièces du v3 — byte-identiques** sauf UNE :
   `tableaux-rapport.md` porte la note d'ajout de la grille (« PIÈCE
   AJOUTÉE : la grille OPT-14 gelée est livrée ») et le compte du journal
   passe de 37 à 38 événements (note 19).

## LES ÉCARTS DE L'ENTRÉE 530, LEUR ÉTAT AU REÇU

- **Écart n° 4 (la grille absente) : COMBLÉ** — c'était le seul qui
  empêchait la re-productibilité de l'OPT-14 ; κ (recalculé identique) et
  juge (rejoué 8/8) l'étaient déjà.
- **Écart n° 2 (le compte des événements) : DÉPLACÉ, PAS FERMÉ** — le
  tableaux du reçu dit 38 (note 19), le journal livré `journal-replication.jsonl`
  demeure byte-identique au v3 : 36 événements (note 17). Deux notes vécues
  au tableaux ne vivent pas au journal livré — le même écart, nommé derechef.
- **Écart n° 1 (la charge du second annotateur) : DEMEURE tel quel** — la
  pièce `ann2-temps.txt` (9 728 tokens) fait foi, le rapport cite ~4 600 ;
  sans effet sur le κ ni l'indépendance (tranché à la 530).
- **Écart n° 3 (la section finale du rapport à l'état v1) : DEMEURE** —
  `RAPPORT-REPLICATION-W30.md` byte-identique au v3 (« 14 événements » et
  le sha 0e162469… de la v1 à la section finale).

## LA PORTÉE (inchangée)

La réplication NE LÈVE PAS le N=1 : le PREMIER réplicateur (agent Z, famille
GLM) est mené à son terme ; le SECOND attendu d'une AUTRE famille (Claude,
GPT, Gemini) ou humain — le protocole des deux journaux à
atelier-w31replication2. Le κ demeure consigné sous n ≥ 50 (la règle ne se
rend pas), le registre de 35 défauts en croissance vers la passe décisive.

*Pièces déposées à atelier-w34passant/ : le zip TEL QUEL
(TRIADE-replication-W30-v3-grille.zip) + replication-v3-grille/ (29 pièces
dépliées) + le présent rapport. Le zip v3 d'origine (9479d215…) demeure à
côté — la pièce close de la 530, jamais retouchée.*
