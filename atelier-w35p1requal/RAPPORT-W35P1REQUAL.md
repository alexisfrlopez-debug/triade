RAPPORT-W35P1REQUAL — LA RECOMPOSITION AUX OPÉRANDES EXACTS (le prompt P1 de
la vague 35 la suite ; le plan gelé PLAN-W35P1REQUAL.md sha256 fef8e09c…,
le commit 73f06148 AVANT toute donnée)
=====================================================================

LE GESTE : recomposer, des sorties brutes consignées et JAMAIS d'ailleurs,
les opérandes exacts de la courbe du mur, confronter les qualificatifs
publiés à ces opérandes, corriger ce qui ne se recompose pas, nommer l'écart.

1. LA TABLE, LUE DES SORTIES BRUTES (synthese-preuves-colab.json des cinq
   runtimes + le bac ; chaque ligne vérifiée contre runs/mur-*.txt) :

   budget Gio   temps au mur   exit   ulimit_v_kio    source
        11.2        645.686      251     11 744 051   colab-12.7 (le 04/12 01:38Z)
        14.0        617.980      251     14 680 064   colab-15.5 (le 05/12 10:12Z)
        22.0       1053.744      251     23 068 672   colab-23.5 (le 05/12 10:57Z)
        49.5       1062.643      251     51 904 512   colab-51   (le 05/12 14:08Z)
        82.0       1745.010      251     85 983 232   colab-83.5 (le 05/12 14:36Z, A100)

   L1a légitime (le nom corrigé — les runs 12,7/15,5 à ~5 s exit 0 sont la
   faute du nom d'antan, nommée au registre) : 22.0 → 572.393 s · 49.5 →
   668.247 s · 82.0 → 805.461 s. Le négatif-T1 : 368.689 · 480.787 · 686.736
   · 1242.333 s puis TIMEOUT 1802.212 s au budget 1 800 s.

2. L'ÉCART D'OPÉRANDE NOMMÉ : le « 14,3 Gio » publié à la v0.39.0 ne se
   recompose d'AUCUNE sortie brute. Le plafond brut du run 15,5 Go est
   ulimit -v = 14 680 064 Kio ; le quotient exact (2^20) est 14,0 Gio — comme
   · 49,5000 · 82,0000). Le worklog d'antan porta « 14 800 064 Kio = 14,3
   Gio » — deux glisses à la fois, CHACUNE NOMMÉE ET RECOMPOSÉE (correctif
   vague 36, résidu n° 5 de l'évaluation) : LE NUMÉRATEUR transcrit
   fautivement (14 680 064 → 14 800 064 : sous AUCUN diviseur exact il ne
   rend le plafond — 14 800 064 ÷ 2²⁰ = 14,11 ; 14 800 064 ÷ 1 024 000 =
   14,45, JAMAIS « 14,3 Gio ») ; LE QUOTIENT « 14,3 » ne recompose QUE du
   VRAI numérateur au diviseur glissé : 14 680 064 ÷
   1 024 000 = 14,34. La correction est
   portée à l'édition v0.40.0, la pièce (D278) consignée ; AUCUNE valeur
   mesurée n'est touchée (l'octet mesuré est le plafond Kio même, 14 680 064,
   inchangé — la partition D.11 : la valeur est immuable, la dérivation est
   corrigée).

3. LA LECTURE REQUALIFIÉE (les qualificatifs confrontés aux opérandes) :

   segment           mémoire    temps       exposant local
   11.2 → 14.0 Gio   ×1.25      ×0.957     −0.20 (DÉCROISSANT : −4.3 %)
   14.0 → 22.0 Gio   ×1.57      ×1.705      1.18 (localement super-linéaire)
   22.0 → 49.5 Gio   ×2.25      ×1.008      0.01 (QUASI CONSTANT : +0.8 %)
   49.5 → 82.0 Gio   ×1.66      ×1.642      0.98
   22.0 → 82.0 Gio   ×3.73      ×1.656      0.38
   plage 11.2→82.0   ×7.32      ×2.70       0.47 (l'ajustement aux 5 points)

   L'ajustement log-log aux cinq points : T ~ M^0.47 (R² = 0.87). L1a aux
   trois points légitimes : T ~ M^0.25 (R² = 0.97).

   LES CONSTATS : (a) « plus de mémoire tient strictement plus longtemps »
   est FAUX au point 14,0 Gio (−4,3 % contre 11,2 Gio) ; (b) la croissance
   est SOUS-LINÉAIRE à rendements décroissants (b = 0.47 ≈ la racine
   carrée), seul le segment médian 14,0 → 22,0 est localement super-linéaire
   (b = 1.18) ; (c) ×3,7 (le segment 22,0 → 82,0) n'est PAS un ordre de
   grandeur, la plage complète ×7,3 non plus ; (d) le temps-au-mur est
   QUASI CONSTANT de 22,0 à 49,5 Gio (+0,8 % pour ×2,25 de mémoire).

   LES RETIRÉS DE LA PROSE VIVANTE (l'histoire citée demeure) : «
   superlinéarité démontrée », « more memory holds strictly longer », « un
   ordre de grandeur de mémoire (×3,7) », « INATTAQUABLE », « le reproche
   "pas essayé plus grand" est CLOS », « le mur est structurel » (borné : le
   mur tient à toute taille ÉPROUVÉE, les murs virtuels posés par le
   notebook — structurel au-delà du périmètre éprouvé : NON REVENDIQUÉ,
   aucun run sans plafond ne sépare le mur de l'outil du mur du problème).

4. LA CLASSE C40 CLAIM-SCALE (le linter à 40 classes) : tout qualificatif
   d'échelle porte ses opérandes et un test de recomposition. Les bannis
   refusés hors citation ; tout opérande Gio/GiB recomposé de la table
   consignée (le module partagé atelier-w35p1requal/table_operandes.py — la
   MÊME source de vérité que le générateur des pièces) ; les grandeurs
   dérivées recomposées ; « ×10 » ne recompose jamais ; la courbe à cinq
   tailles complète au manuscrit. Les QUATRE contrôles négatifs : «
   superlinéaire » ressuscité · « ×10 » · l'opérande 14,3 ressuscité hors
   guillemets · l'exposant muté — chacun un refus nommé C40.

5. LE REGISTRE DÉRIVÉ : PREUVES-STATUTS.json requalifié aux lignes L1a, L2,
   négatif et statut (13 valeurs mesurées vérifiées inchangées, 3
   qualificatifs bannis absents, les citations de l'erreur d'antan entre
   guillemets). La décision D278 consignée au journal append-only. La faute
   d'ère du C37 (le filtre « v0.3 » qui eût rendu v0.40.0 invisible à la
   dérivation du statut MINTÉ) nommée et corrigée au linter — la série des
   éditions v0.4x désormais dérivable.

LA LOI TENUE : aucune valeur mesurée perdue, aucune fabriquée ; le statut
INCOMPLETE, la décision voie 3 et les cinq verdicts inchangés ; la
frontière demeure LE RÉSULTAT — au périmètre éprouvé, la lecture
recomposable, les opérandes en main.
