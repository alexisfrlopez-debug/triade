LE LISEZMOI DU KIT DÉVELOPPEUR v1.4.0 — LES OUTILS DE LA VAGUE 30 (l'Axe 1-6 de
l'évaluation, la vague du 01/12/2026)
================================================================================

LE KIT DÉVELOPPEUR v1.3.0 demeure LA BASE (les cérémonies, le manuel, les
templates, l'hygiène — inchangés byte-byte). LA v1.4.0 Y AJOUTE LES OUTILS
NEUFS DE LA VAGUE 30 — « jamais une version creuse » : chaque pièce est une
œuvre vécue de la vague, son rapport vit au dépôt (atelier-w30*).

scripts/w30-ateliers/ — LES SIX AXES :

  batterie_tc.c + lanceur-batterie.sh + stats_tc.py
      L'AXE 5 — la batterie temps constant MULTI-MACHINES : la suite crypto
      EVP aux deux classes de secret, l'ordre imposé N=60→200→400, n=10,
      échantillons entrelacés, le CHRONO PORTÉ PAR SILICIUM (x86-64 rdtscp ·
      aarch64 cntvct_el0 · l'horloge ns ailleurs), le témoin fautif ATTRAPÉ,
      les stats Welch/bootstrap/KS ; CI-runnable (le workflow du dépôt).
  trace_notation.py
      L'AXE 5 (bras notation) — les traces d'instructions BIT-IDENTIQUES
      entre classes de secrets (le hash complet par run) : SHA · X25519 ·
      AES-GCM · HKDF, 4/4 VERT au bac.
  PRE-ENREGISTREMENT-N200.txt
      les hypothèses H1/H2/H3 des pics N=200 GRAVÉES AVANT toute donnée.
  w30memoire.py + TCB-W30MEMOIRE.md
      L'AXE 4 — les 58 obligations de sûreté mémoire à la couche INDUCTIVE
      NON BORNÉE (z3, Init ⇒ I · I ∧ Next ⇒ I′ · I ⇒ addr ∈ zone) : 174/174
      UNSAT, 232/232 mutants attrapés ; le TCB publié (les hypothèses
      caller/OS nommées, jamais habillées).
  grille_crossfamille.py + client_llamacpp.py + LISEZMOI-KIT-COLAB.md
      L'AXE 2 — la campagne CROSS-FAMILLE : la grille des 18 tâches OPT-16 à
      la mécanique d'antan, le paramètre famille (le bras GLM au CLI z-ai ·
      les bras open-weights au Colab par llama-server, le budget usage natif) ;
      l'indépendance de l'oracle reconduite (w29famille, 128/128 zéro écart).
  couloir_sched512v2.S + couloir_sched512v2.c
      L'AXE 6 — le schedule AES-256-GCM VAES512 OPTIMISÉ : la frontière asm/C
      SUPPRIMÉE (la repli inlinée), la persistance zmm, la porte CAVP 20/20,
      la mesure entrelacée (−16,7 ns · l'écart notation-vs-C 1,16×).

LE KIT DE RÉPLICATION (l'AXE 1) vit à SON atelier propre
(atelier-w30replication/kit-replication/) — il est LE CONTENU du futur pack de
participation v1.3.0, pas du kit développeur : la séparation des publics
(l'évaluateur-réplicateur au pack participation, l'outilleur au kit développeur).

LES DÉPÔTS : l'édition courante du protocole au concept 10.5281/zenodo.24367343 ;
le kit développeur au concept 10.5281/zenodo.24457514 (le record v1.3.0 =
24499840) — la v1.4.0 au minting à la commande du maître, JAMAIS avant.

LA COMPILATION LOCALE (les pièces sont autonomes) :
  gcc -O2 -o batterie_tc batterie_tc.c -lcrypto    (l'Axe 5, le bras réel)
  python3 stats_tc.py mesures.csv <machine>         (l'analyse)
  python3 w30memoire.py                             (l'Axe 4, z3-solver requis)
  gcc -mavx512f -mavx512bw -mavx512dq -mvaes -mvpclmulqdq -maes -O2 \
      couloir_sched512v2.c couloir_sched512v2.S ... (l'Axe 6, la porte CAVP)
