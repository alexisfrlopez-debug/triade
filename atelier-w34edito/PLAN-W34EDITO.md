# PLAN-W34EDITO — LE NOYAU COMPACT (le prompt D de la vague 34, l'éditorial)

Gelé avant tout geste d'édition — l'empreinte sha256 de ce plan est consignée au
registre de la session (EMPREINTES-PLANS-VAGUE34.txt) avant la première modification
du moindre source.

## Le geste

Réduire le manuscrit v0.37.0 (36 pages, la pièce consacrée, sha256
0855feba54e87414…, DOI 10.5281/zenodo.24810408) à son NOYAU IMRAD COMPACT, sans
perdre une seule valeur mesurée ni un statut — les annexes historiques portées aux
pièces. Le prompt D de la vague 34 (EVALUATION-TRIADE-vague34.md, § 10) est la
prescription ; la présente en est le plan gelé.

## La base de reconstruction

Le source LaTeX à l'état v0.34.0 (edition-v0230/main.tex, 2 587 lignes — le dernier
source vivant : le source v0.37.0 périt au recyclage du bac de la vague 33, seuls le
PDF consigné et les scripts vécurent) PORTÉ à l'état v0.37.0 par l'intégration des
deltas extraits de la pièce PDF et des pièces W32/W33 :

1. la section Results § 3.7 (the wave-32 campaigns : la baseline trois-bras, le
   métal nu, la clôture du coût, l'hypothèse d'indépendance falsifiée) ;
2. la table trois-bras ENGENDRÉE PAR SCRIPT de la pièce
   (atelier-w32troisiemebras/kit-trois-bras/table-trois-bras.json), jamais tapée ;
3. les TROIS lignes nouvelles à la table des statuts (three-arm baseline ·
   bare-metal AES-512 · oracle inter-family independence) ;
4. l'addendum daté ProVerif à la ligne CF3 Tamarin (les trois requêtes tranchées,
   L3 re-vérifié au rejeu, L1a/L2 au mur 4 Gio avec le notebook ≥ 8 Go livré) ;
5. la note post-édition D.9 (the wave-32 campaigns enter the Results) ;
6. l'entrée changelog v0.37.0.

## Le noyau (l'édition v0.38.0 — le cœur soumissible)

Abstract + Résumé · 1 Introduction · 2 Methods · 3 Results (RQ1–RQ4 + la vague 30
§ 3.6 + la vague 32 § 3.7 + la table des statuts portée) · 4 Discussion · 5 Threats
to validity · 6 Related work · 7 Conclusion · Declarations · References.

## Les pièces d'annexes (TRIADE_annexes_v0.38.0.pdf)

A (the extended results programmes) · B (the generated evidence tables) ·
C (distance to the floor — the optimisation journal) · D (the post-edition notes
D.1–D.9) · le changelog gelé. Le PDF d'annexes est livré à côté du noyau : le noyau
y renvoie, les valeurs historiques y vivent.

## La loi (aucune exception)

1. AUCUNE valeur mesurée perdue : toute valeur numérique mesurée de la v0.37.0 vit
   dans le noyau OU aux pièces d'annexes (noyau ∪ annexes ⊇ v0.37.0) ;
2. AUCUNE valeur fabriquée : toute valeur du noyau vit dans la v0.37.0
   (noyau ⊆ v0.37.0 — le sous-ensemble strict) ;
3. AUCUN statut perdu ni habillé : la table des statuts portée intégrale, les
   cibles manquées demeurant manquées, INCOMPLETE demeurant INCOMPLETE ;
4. la table trois-bras recomposée de sa pièce par script, byte-exactement ;
5. aucune mesure nouvelle, aucune cible re-visée, aucun minting (le minting est au
   maître, le patron du prompt B).

## Les vérifications (la porte de l'éditorial)

- V1 la compilation : le noyau ET les annexes compilent (tectonic) ;
- V2 LA PORTE DES VALEURS : l'extraction scriptée des valeurs numériques mesurées
  du PDF v0.37.0 confrontée au noyau ∪ annexes — le diff nul attendu dans les deux
  sens (aucune perdue · aucune fabriquée) ;
- V3 le linter L1–L36 reconduit (le linter v4 de scripts/vague20/linter_v4.py) aux
  chaînes de la v0.38.0 ;
- V4 la table trois-bras recomposée de table-trois-bras.json (l'égalité
  script-à-script) ;
- V5 le diff des statuts : la table du noyau porte les lignes et l'addendum de la
  v0.37.0 (aucune ligne perdue) ;
- V6 aucun secret : le scan reconduit sur toutes les pièces livrées.

## Les livrables

TRIADE_manuscrit_noyau_v0.38.0.pdf (le noyau compact) · TRIADE_annexes_v0.38.0.pdf
(les annexes) · les sources (noyau.tex, annexes.tex, donnees/) · les scripts de la
porte (scripts/vague34/) · le rapport (atelier-w34edito/) · la consignation
(worklog.md, REPRISE_PROJET.md, OU-TROUVER-LES-LIVRABLES.md) · le push GitHub
vérifié au bord (ls-remote après le geste) · la sync Drive (les registres).

## Les restes nommés d'avance

La traduction anglaise des documents opératoires (sur le modèle du kit : le guide
pas-à-pas FR/EN) est le second volet du prompt D : le document immédiatement
adjacent au noyau (le LISEZMOI de l'atelier, le README du dossier) est livré à la
session ; la traduction intégrale des LISEZMOI historiques est nommée comme reste
si le budget de session ne la porte pas. Le vocabulaire standardisé s'applique aux
pièces neuves de la session (le noyau, ses documents) ; les registres historiques
demeurent append-only, jamais réécrits.

## Le périmètre interdit

Aucune mesure nouvelle · aucune cible re-visée · aucun statut habillé · aucun
minting anticipé · aucun registre historique réécrit · aucun secret approché.
