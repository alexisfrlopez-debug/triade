# LE PROTOCOLE DE RÉPLICATION N=2 — DEUX RÉPLICATEURS INDÉPENDANTS (W31, le
# prompt 7 : « exécute le protocole de réplication avec deux réplicateurs
# indépendants à partir du kit autonome » — le présent dossier orchestre, le
# geste au maître : recruter les deux réplicateurs, leur remettre le kit)

> LE KIT : atelier-w30replication/kit-replication/ (AUTONOME, 1,6 Mo — le
> guide M0'–M2', l'application cible M3-HTTP, le juge, l'extracteur, le
> calculateur κ autotesté, le modèle de rapport). LE PRÉSENT PROTOCOLE AJOUTE
> les exigences du prompt 7 : les DEUX réplicateurs en parallèle, les journaux
> append-only DÈS M0', l'empreinte-oracle attendue, la double annotation κ
> sur n ≥ 50, la mesure du coût tokens contre les budgets publiés.

## 1. Les deux réplicateurs (l'indépendance, la règle)

- DEUX réplicateurs distincts (jamais le développeur, jamais le même agent) ;
  chacun reçoit SA COPIE du kit — les deux journaux vivent séparément ;
- CHAQUE réplicateur ouvre son journal append-only DÈS M0' (le modèle :
  JOURNAL-REPLICATEUR.modele.md — chaque entrée horodatée, les écarts au
  protocole NOMMÉS au fil de l'eau, jamais corrigés après coup) ;
- L'EMPREINTE-ORACLE : l'oracle de la copie froide doit rendre
  **c82fa518152c9e59** à la graine 20261201 — chaque réplicateur consigne le
  résultat DÈS M0' ; un écart → nommé au journal, la réplication continue
  (l'écart est une donnée, jamais un arrêt) ;
- LE QUOTA ≤ 5 jours développeur chacun (l'exigence du kit d'antan).

## 2. La double annotation (κ de Cohen, la règle pré-enregistrée inchangée)

- Les deux codeurs annotent SÉPARÉMENT la grille F/L (kit-annotateur-fl :
  F1–F5 · L1–L3) sur n ≥ 50 items DOUBLES — jamais la concertation avant ;
- LE κ CALCULÉ sur les annotations brutes des deux (le calculateur autotesté
  du kit : les quatre accords ±1,0000/±0,4000/±0,6400 à n=50 et la garde de
  taille n=10 refusée) ;
- LA RÈGLE D'ACCEPTATION PRÉ-ENREGISTRÉE : **κ ≥ 0,61** — inchangée depuis
  l'atelier-preregistre l4nnwqlld, jamais re-tirée ; κ < 0,61 → publié tel
  quel, l'annotation re-vue, jamais habillée.

## 3. La mesure du coût tokens de la réplication

- Chaque réplicateur mesure son coût tokens (le budget usage natif à la
  grille du kit) aux TROIS périmètres nommés : LOCALISER · ÉDITER · AJOUTER ;
- LA COMPARAISON AUX BUDGETS PUBLIÉS : 627 (localiser, hiérarchique D222) ·
  674 (éditer, TPL-EDIT-v1 OPT-14) · 2 200 (ajouter, squelette OPT-14) —
  l'ère de la table canonique (CIBLES.md) ; tout écart nommé avec son
  périmètre (jamais un mélange d'ères).

## 4. Le rapport de chaque réplicateur

Le MODELE-RAPPORT-REPLICATION.md du kit, PLUS : l'empreinte-oracle rendue, le
journal append-only entier (M0' → M2'), les écarts au protocole NOMMÉS, la
feuille des annotations brutes (les deux codeurs, AVANT concertation), le κ
calculé (n=), les coûts tokens aux trois périmètres, la durée vécue en jours.

## 5. La recomposition au bac (l'extracteur, zéro valeur tapée)

`extraire_journal.py` du kit relit chaque journal : les tableaux (coûts,
jalons, durées) recomposés SEULS des journaux bruts ; le κ recomposé depuis
les annotations brutes ; les empreintes recoupées byte-byte ; la ligne
ATT-REPL du registre des attentes passe à son verdict mesuré — **N=1 ne se
lève qu'au N=2 vécu, jamais au kit livré**.

## La garde

Aucun secret du coffre dans le kit (l'autonomie d'antan) ; les deux journaux
append-only jamais rétrodatés ; la règle κ ≥ 0,61 inchangée ; les écarts
publiés comme écarts ; ATT-REPL demeure EN ATTENTE tant que les DEUX journaux
complets ne vivent pas.
