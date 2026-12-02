# PLAN-W32SCHED — LE SCHEDULE NOTATION ASSISTÉ PAR ANALYSE STATIQUE (le prompt E
# de l'évaluation du 02/12, la vague 32 — llvm-mca au bac, les variantes au métal nu)

> GELÉ AVANT TOUTE DONNÉE : sha256 consigné à EMPREINTES-PLANS-VAGUE32.txt et
> commit poussé AVANT tout geste. La cible pré-enregistrée du prompt : **la
> notation/C ≤ 1,05 × AU MÊME JOUR, MÊME MACHINE (le métal nu du runner)** —
> une ligne NOUVELLE au registre CIBLES (CIB-SCHED-NC105), jamais confondue
> avec CIB-AES-512 (≤ 1,05 × EVP, demeurée manquée à 4,24 × en VM).

## 1. L'analyse statique AU BAC (aucun chiffre de performance n'en sort)

- **L'OUTIL** : llvm-mca (llvm-19-tools au bac par apt-get download +
  dpkg-deb -x — la voie maude/mingw d'antan) ;
- **LES DEUX PIÈCES ANALYSÉES** : le schedule v2 (couloir_sched512v2.S →
  couloir_sched512v2.o, gcc -O2 -mavx512f -mavx512bw -mavx512vl -mvaes
  -mvpclmulqdq -c) et le portage C (couloir_vaes512.c → .o) — llvm-mca aux
  fenêtres de la BOUCLE CHAUDE (le pli de huit frappes, la repli inlinée) ;
- **CE QUE L'ANALYSE NOMME** : les PORTS saturés (p5/p0110/p23 les vecteurs,
  p6 les GPR — le tableau de ressources), les CHAÎNES DE DÉPENDANCE (le
  chemin critique vaesenc → vaesenclast, la repli acc⊗H³²), les STALLS (les
  cycles sans émission, les goulots) — le rapport CITE les lignes de la
  source, chaque affirmation de l'analyse se lit au listing llvm-mca.

## 2. Les variantes (la matrice W31 MINTÉE, les portes déjà vertes)

Les variantes déjà générées et gated à W31 (atelier-w31vaes512mat/, les quatre
portes 4/4 VERTES par variante — la pièce portes-variantes.json) :
- **ctr4-kar8-unroll1** (l'axe A : quatre chaînes CTR en vol — la profondeur
  d'entrelacement DU PROMPT) ;
- **ctr2-kar8-unroll2 / ctr2-kar8-unroll4** (l'axe C : le corps de pli
  déroulé ×2/×4) ;
- **ctr2-kar8-unroll1** (LE v2 RECONDUIT — la référence de la matrice) ;
- les axes B (kar2/kar4) REFUSÉS par leur propre porte (les puissances vb
  position-dépendantes — la dérivée correcte nommée à W31, jamais mesurée) ;
LA MESURE AU MÉTAL NU de ces variantes vit AU PLAN W32VAES512 (la même
convention, le même runner, les mêmes portes re-passées au silicium) — la
présente en est le CADRE D'ANALYSE : llvm-mca PRÉDIT le classement, la mesure
du métal CONFRONTE la prédiction (la falsifiabilité de l'analyse statique).

## 3. Les variantes nouvelles (si l'analyse en prescrit)

Toute variante NOUVELLE que llvm-mca prescrit (un levier hors matrice — le
placement vpclmulqdq, la persistance registre) :
1. générée par generateur_variantes.py (la transformation Nommée, la sha256
   de la consigne GRAVÉE AVANT la première porte) ;
2. LES QUATRE PORTES (CAVP 20/20 · roundtrip · session · mutant refusé) —
   une pièce fautive ne se mesure JAMAIS ;
3. mesurée à la même convention, la même session que la référence.

## 4. LA RÈGLE DU SCEAU

La notation scellée (couloir-vaes512.asm a2c3a393…) N'EST JAMAIS MODIFIÉE sans
cérémonie — les variantes sont des CANDIDATS mesurés ; l'adoption d'un
candidat dans la couche B scellée vit à la CÉRÉMONIE DU MAÎTRE (la clé
hors-ligne, D87/D183), jamais au laboratoire.

## 5. Les livrables

atelier-w32sched/ : le présent plan, le listing llvm-mca (v2 + C), le rapport
d'analyse (les ports, les chaînes, les stalls, la prédiction du classement),
la confrontation prédiction ↔ mesure au métal (les médianes du W32VAES512),
le verdict sur la cible CIB-SCHED-NC105 (notation/C au métal) — MANQUÉE ou
TENUE, publiée telle quelle, jamais re-tirée.
