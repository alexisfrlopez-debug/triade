# PLAN-W35P1REQUAL — LA REQUALIFICATION D'ÉCHELLE + LA CLASSE C40 (le prompt P1 de la vague 35, la suite)

> La commande du maître (l'Entrée 541, LA SUITE) : « le prompt P1 [la
> requalification d'échelle — la courbe du mur à cinq tailles l'attend] ».
> La source prescriptive : `instructions.txt` au /instructions du coffre
> (l'analyse v0.39.0 aux huit prompts, P1 — priorité absolue).
> GELÉ AVANT TOUTE DONNÉE (la règle reconduite) ; le commit précède le geste.

## 1. LA LOI

- **AUCUNE VALEUR MESURÉE TOUCHÉE** : les durées, les plafonds Kio, les
  verdicts, les budgets demeurent OCTET POUR OCTET — la requalification porte
  les QUALIFICATIFS d'échelle et l'OPÉRANDE DÉRIVÉ fautif (14,3 → 14,0 Gio),
  jamais une mesure.
- Le statut INCOMPLETE, la décision voie 3 et les cinq verdicts demeurent
  INCHANGÉS.
- Le verbatim historique (worklog, LISEZMOI-W33MURSFORMELS, sorties brutes)
  demeure byte-byte : la correction vit à l'édition v0.40.0, au registre
  dérivé (PREUVES-STATUTS.json) et à la décision D278.

## 2. LA RECOMPOSITION (le geste 1 du prompt)

Depuis les sorties brutes consignées (les `synthese-preuves-colab.json` des
cinq runtimes + `runs/mur-*.txt`), recomposer les opérandes exacts :

- mur-L2, la courbe À CINQ TAILLES : 11,2 Gio → 645,686 s · **14,0 Gio →
  617,98 s** · 22,0 Gio → 1 053,744 s · 49,5 Gio → 1 062,643 s · 82,0 Gio →
  1 745,01 s ;
- L1a légitime : 572,393 s à 22,0 Gio · 668,247 s à 49,5 Gio · 805,461 s à
  82,0 Gio ;
- **L'ÉCART D'OPÉRANDE NOMMÉ** : le « 14,3 Gio » publié à la v0.39.0 ne se
  recompose pas de la sortie brute — `ulimit_v_kio = 14 680 064` = **14,0 Gio
  exactement** (le quotient 2²⁰ ; les quatre autres plafonds s'y recomposent
  au millième : 11 744 051 → 11,2000 · 23 068 672 → 22,0000 · 51 904 512 →
  49,5000 · 85 983 232 → 82,0000). La glisse d'antan (le quotient au diviseur
  glissé 1 024 000 ≈ 14,34) est NOMMÉE, la correction portée à l'édition, la
  pièce consignée.

## 3. LA LECTURE REQUALIFIÉE (le geste 2 — la formulation recomposable)

Publier, opérandes en main :

- **non-monotonie au point 14,0 Gio** : 617,98 s contre 645,686 s à 11,2 Gio
  (−4,3 %) — « more memory holds strictly longer » est FAUX à ce point ;
- **quasi-constance 22,0 → 49,5 Gio** : 1 053,744 → 1 062,643 s (+0,8 %) ;
- **croissance globale SOUS-LINÉAIRE à rendements décroissants** :
  l'ajustement log-log aux cinq points donne T ~ M^b, b ≈ 0,5 (R² publié au
  calcul) ; la plage complète ×7,32 en mémoire (11,2 → 82,0) pour ×2,70 en
  temps ;
- **le segment 22,0 → 82,0** : ×3,73 la mémoire pour ×1,66 le temps (exposant
  local ≈ 0,38) — ×3,7 n'est PAS un ordre de grandeur, la plage complète ×7,3
  non plus ;
- **le périmètre nommé** : le mur tient à toute taille ÉPROUVÉE (murs
  virtuels posés par le notebook, ulimit -v = RAM − 1,5 Gio) ; « structurel
  au-delà du périmètre éprouvé » n'est PAS revendiqué — aucun run sans
  plafond ne sépare le mur de l'outil du mur du problème ; le reproche « pas
  essayé plus grand » est TRAITÉ AU PÉRIMÈTRE ÉPROUVÉ (82,0 Gio, l'ordinal
  A100 troisième), jamais « CLOS » ; « INATTAQUABLE » est BANNI.

## 4. LA CLASSE C40 CLAIM-SCALE (le geste 4)

Au linter (`scripts/vague20/linter_v4.py`, `controles_w40`) :

1. les qualificatifs d'échelle INTERDITS hors citation (« superlinéarité
   démontrée », « superlinearity is demonstrated », « holds strictly
   longer », « ordre de grandeur (×3,7) », « order of magnitude of memory
   ($\times 3.7$) », « INATTAQUABLE », « unassailable ») → refus nommé ;
2. les OPÉRANDES de la courbe publiés aux pièces (budgets Gio et durées)
   RECOMPOSÉS de la table consignée (lue des sorties brutes) — tout opérande
   muté (14,3 ressuscité, une durée mutée) → refus nommé ;
3. les GRANDEURS DÉRIVÉES publiées (×7,32 · ×2,70 · b · R² · −4,3 % ·
   +0,8 %) recomposées des opérandes à la tolérance d'arrondi publiée —
   toute divergence → refus nommé.

Contrôles négatifs (la porte) : « superlinéaire » ressuscité · « ×10 » ·
l'opérande 14,3 ressuscité · une grandeur dérivée mutée — QUATRE refus nommés
C40, en sus des mutations d'antan (31 → 35).

## 5. LES PIÈCES (le geste 3 — la correction portée aux cinq pièces)

- **noyau §3.8** (v0.40.0) : la courbe à CINQ tailles, l'opérande corrigé, la
  lecture recomposable, le périmètre nommé ;
- **annexes** (v0.40.0) : la note D.11 ÉTENDUE (la requalification : la
  classe des qualificatifs fermée, l'opérande corrigé nommé) + le changelog
  v0.40.0 ;
- **spec v0.15.20** : la section « Ce que change la v0.15.20 » (la
  requalification + C40 + D278) ; l'annexe B à D278 ;
- **preuves §3 et présentation §1** (v0.40.0) : les formulations
  requalifiées, la courbe à cinq tailles, la table des opérandes recomposés.

## 6. L'ÉDITION v0.40.0 ET LE MINTING (la commande du maître : « puis le
minting de l'édition suivante [les verdicts neufs aux registres] »)

1. LE DOI RÉSERVÉ AVANT COMPILATION (la voie API, idempotent, le brouillon
   consigné) ;
2. la génération des six pièces (tectonic ×3, reportlab ×2, le Livre v1.18
   reconduit byte-byte) ;
3. LES PORTES : la porte des valeurs v0.39.0 → v0.40.0 (diff nul aux deux
   sens, la partition : « 14.3 » l'exception nommée D278, les grandeurs
   dérivées à leur liste blanche) ; la porte de génération V1..V7 + L1..L40,
   zéro rouge ; le contrôle négatif 35/35 ;
4. L'ANCRE RFC 3161 posée sur les pièces finales (freetsa.org, vérifiée
   hors ligne, les jetons consignés au même geste que l'entrée) ;
5. LES TROIS PACKS assemblés (soumission / présentation / complet aux
   empreintes consignées) ;
6. LE MINTING par la voie API (fichiers → métadonnées → recoup 3/3 →
   PUBLISH → vérification anonyme → doi.org) ;
7. LA CHAÎNE DU RETOUR : DEPOTS.jsonl, le set v0.39.0 supersédé au lot
   ARCHIVE, le set v0.40.0 au /livrables PAR LE RELAIS, les miroirs (push
   GitHub, les registres au coffre), D278 au journal, l'Entrée au worklog,
   OU-TROUVER, REPRISE — le présent fichier mis à jour.

## 7. LA VÉRIFICATION (le geste 5 du prompt)

- la porte verte à 40 classes ; les mutations « superlinéaire » et « ×10 »
  REFUSÉES ;
- le diff nul sur les valeurs (la porte des valeurs : 0 perdue hors
  partition, 0 fabriquée hors liste blanche) ;
- les statuts re-dérivés byte-exact (C37) ; les têtes recomposées (C38) ;
  OPT-16 aux trois lectures (C39) ;
- la correction consignée au journal append-only : **D278** (le prochain ID
  libre), pièce, raison, date.
