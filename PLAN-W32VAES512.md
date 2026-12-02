# PLAN-W32VAES512 — LES MESURES VAES512 AU MÉTAL NU (le prompt C de l'évaluation
# du 02/12, la vague 32 — instructions2.txt §10 Prompt C)

> GELÉ AVANT TOUTE MESURE : sha256 consigné à EMPREINTES-PLANS-VAGUE32.txt et
> commit poussé AVANT tout geste de mesure. La cible CIB-AES-512 ≤ 1,05 × EVP
> à contexte posé JAMAIS re-tirée — DEMEURE MANQUÉE (4,24 × à la vague 30, la
> convention VM) ; la présente la mesure AU MÉTAL NU, la lecture demeurant
> celle du registre.

## 1. Le mur nommé (ce que la présente ferme)

Toutes les mesures VAES512 d'antan (v29 : 5,30× · v30 : 4,24×) vécurent au BAC
VM THROTTLÉ (l'artefact ~75× documenté, la boucle serrée throttlée, la
pré-boucle empirique). Le prompt C commande le MÉTAL NU. Le silicium disponible
au geste du labo : LE RUNNER GitHub Actions x86-64 (ubuntu-latest, bare metal,
AMD EPYC 7763 — l'empreinte w31 : `vaes` + `vpclmulqdq` aux drapeaux, 4 cœurs)
— le même silicium qui porta la re-batterie W31. Le bac VM NE MESURE JAMAIS :
aucun chiffre de la présente ne sort du bac.

## 2. Les quatre pièces mesurées (les pièces du prompt, jamais d'autres)

1. **LE SCHEDULE v2** — atelier-w30vaes512opt/couloir_sched512v2.S (sha256
   5d2c7a4f… INTACT, la source scellée vivante) + son pilote couloir_sched512v2.c ;
2. **LE SCHEDULE v1** — atelier-w29vaes512/couloir_sched512.S + pilote (le
   scellé d'ère, JAMAIS retouché) ;
3. **LE PORTAGE C** — atelier-w29vaes512/couloir_vaes512.c + pilote ;
4. **L'EVP zmm** — OpenSSL EVP AES-256-GCM au même volume, à contexte posé
   (le plafond de l'ère).

La construction au runner : `gcc -O2 -mavx512f -mavx512bw -mavx512vl -mvaes
-mvpclmulqdq -lcrypto` (la consigne W31 reconduite, la même aux quatre pièces).

## 3. LES QUATRE PORTES AVANT TOUTE MESURE (la règle du prompt, reconduite W30/W31)

Chaque pièce, À SON PROCESS FRAIS AU RUNNER MÊME (les portes re-passées au
silicium de la mesure, jamais héritées du bac) :
1. **CAVP 20/20** — les vecteurs dorés NIST (vecteurs-dores-nist.json), octet
   pour octet, le tag compris ;
2. **ROUNDTRIP** — chiffrer-déchiffrer, l'identité octet pour octet ;
3. **SESSION** — le contexte dressé, --session-vert ;
4. **MUTANT REFUSÉ** — la pièce mutée d'UN point refusée au premier vecteur.

UNE PIÈCE SANS SES QUATRE PORTES VERTES NE SE MESURE PAS.

## 4. La convention de mesure (le prompt C, la convention W30 reconduite)

- CHAQUE PIÈCE À SON PROCESS FRAIS, n=20 par passe ;
- **CINQ PASSES ENTRELACÉES** (l'ordre ROTÉ v2 → v1 → C → EVP par passe — la
  dérive d'état annulée), le séparateur rdtscp du pilote ;
- la **PRÉ-BOUCLE D'APPELS SOUTENUS** du pilote (la même aux quatre pièces) ;
- la **MÉDIANE DES CINQ PASSES NOMMÉE** et les **ÉTENDUES pièce à pièce** (la
  stabilité publiée est l'étendue observée, jamais un ± implicite) ;
- **L'ÉTAT DE FRÉQUENCE CONSIGNÉ** : le governor, les drapeaux CPU, le modèle,
  la charge du runner au journal (cpufreq, /proc/cpuinfo, la pièce empreinte) ;
- **L'AFFINITÉ** : cœur épinglé au pilote (la convention w31 reconduite).

## 5. LA VÉRIFICATION DU PROMPT (le rejeu)

- la session complète REJOUÉE UNE SECONDE FOIS (les DEUX sessions publiées
  côte à côte) — les médianes doivent tenir DANS LES ÉTENDUES publiées ;
- les ratios RECOMPOSÉS depuis les médianes publiées par script (v2/C, v2/EVP
  — zéro valeur tapée, la classe C33 du linter) ; les unités nommées (ns,
  ns/octet — la classe C34) ;
- le mutant de chaque pièce refusé au premier vecteur AVANT toute mesure ;
- la publication porte MANQUÉE si la cible n'est pas tenue au métal nu —
  JAMAIS RE-TIRÉE (CIB-AES-512 demeurera la ligne du registre).

## 6. Les livrables

atelier-w32vaes512metal/ : le présent plan, le workflow triade-w32-vaes512.yml
(le dispatch au runner), les empreintes CPU du run, les mesures-brutes (les
DEUX sessions), les portes par pièce, le rapport (les médianes, les étendues,
les ratios recomposés, l'état de fréquence), la ligne CIBLES mise à jour PAR LA
PORTE (la cible ne bouge jamais). Le tag du run : AUTOTEST-DISTANT (la
convention w31).
