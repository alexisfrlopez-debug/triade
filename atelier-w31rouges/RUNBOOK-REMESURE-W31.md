# LE RUNBOOK DE RE-MESURE W31 — LE HARNAIS V2 AUX QUATRE FAMILLES
(le présent runbook est AUTONOME : une session neuve le lit et conduit la
re-mesure au complet — la solution des rouges, PLAN-HARNAIS-V2.md, pièces à
l'appui : le diagnostic a LU la cause, la preuve vivante a fait 3/3 VERT au
premier tour au bras GLM, la porte des contrôles est 10/10 VERTE)

## 0 · CE QUE LA RE-MESURE MESURE (l'objectif, la loi)

La MÊME grille canonique que W31 (les 18 tâches à la graine 20261117, l'ordre
jamais re-tiré, le schéma fermé D264, la boucle ≤ 3 tours, le juge importé
INCHANGÉ) au HARNAIS V2 — les quatre levers (la plage au gabarit · le gabarit
instancié · la réparation qui nomme la cause · la journalisation complète).
La publication CÔTÉ À CÔTÉ : v1 (les pièces au /test, les verdicts d'antan
DEMEURENT) vs v2 — jamais à la place. Les cibles JAMAIS re-tirées.

L'ORDRE DES FAMILLES (la priorité du maître) : **sftdpo** (les 4 lignes) ·
qwen7b · qwen14b (la confirmation sans régression — il fut 18/18) · tierce
(quand son run v1 clos, ses rouges lus d'abord au journal v1 s'il les porte).

## 1 · LE KIT V2 (l'assemblage, au bac ou au poste)

Le kit W31 d'antan (TRIADE_kit_openweights_colab_w31.zip, sha256
4a52f1d464b866b31fd9ef03f8eed62c317e6434748fb6f8a57ccaa747fc9704, id Drive
1Vg-5ObQBs43GbciE2anxwBXenSz3QORo) + LES QUATRE PIÈCES V2 du dépôt
(atelier-w31rouges/) :

```
grille_v2.py          — la grille canonique au harnais v2 (standard ×18 ·
                        comprimé ×18 · H7 stratifié ×18, L4 la journalisation)
jambes_v2.py          — les jambes OPT-21 au harnais v2 (a · c · b · d)
PLAN-HARNAIS-V2.md    — le plan gelé (la référence, jamais séparé de la mesure)
RUNBOOK-REMESURE-W31.md — le présent fichier
```

Les deux fichiers importent la mécanique d'antan AUX FRÈRES du dépôt
(atelier-w28opt16 · atelier-w30famille · atelier-w31openweights — le kit
d'antan les porte déjà) : l'assemblage = déposer les quatre pièces au RACINE
du kit à côté des ateliers frères. LA VÉRIFICATION AVANT TOUT GESTE :
`python3 controles_negatifs_v2.py` (au bac, sans GPU) doit rendre
**LA PORTE : 10/10 — VERTE**.

## 2 · LA VOIE À LA MAIN AU COLAB (~20 min de serving + ~40 min par famille)

1. Le poste Colab au T4, le Drive monté, le serving vivant — LE MÊME bord que
   W31 (le runbook d'antan § 2 : le GGUF épinglé par famille, la pièce double
   b12894, `--cache-reuse`, la porte de parole, --lora pour sftdpo JAMAIS
   --lora-scaled) ;
2. Le kit v2 copié au /content (les ateliers frères AU MÊME NIVEAU — la
   convention d'import) ;
3. LA GRILLE :
   ```
   cd /content && CROSSFAM_ENDPOINT=http://localhost:8000/v1 \
     CROSSFAM_MODELE=<le-nom-du-gguf> \
     python3 grille_v2.py --famille <famille> --gguf <chemin-du-gguf>
   ```
   (le manifeste d'empreintes d'abord, le canary début, standard × 18,
   comprimé × 18, H7 × 18, le canary fin, l'agrégat — LES MÊMES CHAMPS que la
   v1, la comparaison directe) ;
4. LES JAMBES :
   ```
   CROSSFAM_ENDPOINT=http://localhost:8000/v1 \
     CROSSFAM_MODELE=<le-nom-du-gguf> \
     python3 jambes_v2.py --famille <famille> --gguf <chemin-du-gguf>
   ```
   (le gate aux deux sondes, a standard · c cache · b grammaire · d combinée,
   les amortis nominal ET effectif, les Fisher a/c et b/d) ;
5. LES PIÈCES AU /test du coffre :
   `journal-v2-<famille>.jsonl` (LES RÉPONSES BRUTES — la cause de chaque
   rouge LISIBLE, la pièce que la v1 jetait) + `resultats-v2-<famille>.json` +
   `resultats-jambes-v2-<famille>.json` + `gate-jambes-v2-<famille>.json` +
   le manifeste — le zip `preuves-openweights-v2-<famille>-<horodatage>.zip`
   + le rapport-poste, la convention d'antan.

## 3 · LA VOIE CLI (le pilote par tranches, si la vague T4 exige les relances)

Le pilote d'antan (atelier-brcolab-w31/pilote_bras_colab.py) reconduit À
L'IDENTIQUE — la SEULE différence : la cellule campagne (la 6bis) appelle
`grille_v2.py` au lieu de `campagne_openweights.py`, et la cellule jambes
appelle `jambes_v2.py` (les fichiers d'état au /content, la campagne détachée,
les verbes lancer · servir · campagne · poller · clore — la leçon du bac
tenue). Les notebooks VIVANTS d'antan (au /livrables) portent la cellule 6bis
à la v1 : la re-mesure à la voie CLI exige le notebook régénéré — à la
commande du maître, le labo le bâtit.

## 4 · LA VÉRIFICATION (la recomposition, la loi fail-closed)

- Le canary 3/3 début/fin, le drift consigné (la donnée du bord) ;
- les agrégats v2 recomposés PAR SCRIPT du journal (aucun chiffre tapé) ;
- la comparaison côte à côte v1/v2 : le taux par variante, l'amorti nominal et
  effectif, le Fisher de faisabilité (v1 vs v2 par famille) ;
- LOUPE-06-MD5 LU POUR LA PREMIÈRE FOIS : sa réponse brute au journal — la
  classe nommée (C1 l'offset-nombre ? H1 l'orthographe-base ? autre) — si
  H1, LE LEVIER v3 PRÉ-ENREGISTRÉ (PLAN-HARNAIS-V2.md § 7) s'ouvre À LA
  COMMANDE DU MAÎTRE, jamais sans lui ;
- la porte cibles (porte_cibles_w31rouges.py) porte les lignes CIB-EDIT-FAISAB
  et CIB-EDIT-AMORTI depuis les pièces (les jambes b/d au serving, les deux
  amortis), les chiffres recomposés, la cible inchangée.

## 5 · LA GARDE

Aucun secret affiché ni commis ; aucune cible re-tirée ; le juge D264
inchangé (sha256 consigné aux contrôles, avant et après) ; les verdicts v1
demesurent publiés tels quels ; le /test jamais touché par le bac (les pièces
lues) ; la re-mesure publiée CÔTÉ À CÔTÉ, l'échec d'un lever une donnée,
jamais un échec de la méthode.

(02/12/2026 — le runbook de la re-mesure, autonome, la solution sur pièces)
