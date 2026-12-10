# PLAN DE LA VAGUE 30 — LES SIX AXES DE L'ÉVALUATION (W30AXES)

La commande du maître (01/12/2026) : « On commence la vague suivante, je veux réaliser les
6 axes. l'axe 6 a été re-uploadé dans /instructions. Aide toi de toute l'évaluation afin
de corriger tous les problèmes, le prochain kit de participation sera évalué aussi. Mets à
jour tous les autres kits zenodo qui en ont besoin. Pour les tests sur d'autres
architectures, cherche des solutions CLI afin que tu puisses les lancer à partir de ta
sandbox. »

LE PLAN EST GELÉ AVANT TOUT GESTE : sha256 consigné à EMPREINTES-PLANS-VAGUE30.txt,
commit AVANT toute mesure (la discipline D193/D204/D210 reconduite — pré-enregistrement,
le registre des cibles PRÉCÈDE la prose).

## La doctrine de la vague

Les six axes de l'évaluation (instructions.txt du 30/11 19:29 UTC + l'Axe 6 corrigé du
30/11 20:05 UTC, rapatriés du /instructions du Drive) deviennent SIX ATELIERS, chacun
avec sa cible pré-enregistrée, sa porte (contrôles négatifs), son rapport append-only.
Les cibles déjà vivantes au registre (CIBLES.md) NE SONT PAS re-tirées : les axes
travaillent leurs sujets, les verdicts du registre demeurent. Les nouvelles cibles
portent leur propre périmètre, nommé.

## Les six ateliers et leurs cibles pré-enregistrées

### W30AXE1 — atelier-w30replication : LE KIT DE RÉPLICATION AUTONOME
(priorité critique de l'évaluation ; il devient LE CONTENU de la participation v1.3.0)
1. LE GUIDE PAS-À-PAS (développeur externe : prérequis, temps estimé, jalons M0-M2).
2. L'APPLICATION CIBLE ≠ LOUPE : le parseur HTTP M3 (les modules http-01-ligne …
   http-12-principal, douze unités à oracle) — la réplication mesure UN AUTRE terrain
   que Loupe, l'éditeur demeure la pièce du manuscrit.
3. LES SCRIPTS D'EXTRACTION byte-byte (les mêmes formes que le dépôt : journal
   append-only lu programmatiquement, zéro valeur tapée à la main).
4. LE CALCULATEUR κ DE COHEN AUTOTESTÉ : C6 = {parfait κ=1,0 ; modéré κ≈0,6 ;
   désaccord κ<0} — chaque cas synthétique à la valeur attendue, refus nommé sinon.
5. LE PROTOCOLE DE DOUBLE ANNOTATION avec exemples codés (grille F/L, seuil κ≥0,61).
CIBLE W30-KITREP : le kit complet livré, κ autotesté 3/3 cas synthétiques, le guide
portant les jalons M0-M2 reproductibles (la mesure de réplication vivra aux terrains
d'antan ; le kit est la pièce livrable).

### W30AXE2 — atelier-w30famille : LA CAMPAGNE CROSS-FAMILLE
Trois familles minimum : GLM/Z.ai (la famille vivante, le bras bac) · Qwen2.5-Coder (le
bras Colab du maître, le GGUF au coffre) · open-weights (CodeLlama/StarCoder2, le bras
Colab ou runner). LE HARNAIS : la grille des 18 tâches OPT-16 à la graine 20261117,
l'ordre jamais re-tiré, la boucle ≤ 3 tours, budget usage natif.
CIBLES W30-CROSSFAM : (i) le harnais paramétré par famille, empreintes consignées
(tokenizer.json, config.json) ; (ii) le bras GLM mesuré au bac (n=18, médiane, IC
bootstrap 95 %) ; (iii) l'indépendance de l'oracle aux familles : les 128 constantes
MD5/SHA-256, ZÉRO divergence (reconduit de w29famille, re-vérifié) ; (iv) le kit
Colab du maître pour les bras lourds. Les verdicts de famille seront PUBLIÉS tels
quels — un bras 7B open-weights au bac 2-cœurs est un PILOTE nommé, pas la campagne.

### W30AXE3 — atelier-w30cout : LE COÛT AMORTI ET SES TROIS LEVIERS
La décomposition du 426,6 (prompt matériel ~381 structurel · prescription ~45 · réponse
variable · tours amortis) reconduite de decomposition-opt16.json, puis les TROIS
LEVIERS mesurés au pilote : (1) compression du prompt matériel (récupération
hiérarchique, pointeur-seul) ; (2) grammaire compilée côté client (le décodage
contraint au bord demeure serving-absent — la sonde du 26/11 ; le levier vit au
client : contrainte de sortie validée AVANT l'envoi, refus nommé) ; (3) cache de
contexte persistant (mémorisation des fragments de carte entre éditions).
CIBLE W30-DECOMP : la décomposition v2 mesurée (chaque levier au pilote bac, budget
usage natif, contrôles négatifs — mutations attrapées, refus nommés) ; l'IC bootstrap
95 % sur l'amorti. CIB-EDIT-AMORTI (≤150) DEMEURE EN ATTENTE au registre — jamais
re-tirée, jamais habillée : la vague mesure les leviers, le verdict vivra aux
campagnes contraintes.

### W30AXE4 — atelier-w30memoire : LES OBLIGATIONS DE PREUVE NON BORNÉES
Les 58 déréférencements conditionnelles (24 plan-field CADRE 960 · 23 caller-contract
AEAD · 11 OS system-call buffer) formalisées en obligations TLA+-shapées (Init ⇒ I ·
I ∧ Next ⇒ I'), déchargées à z3 5.4.1 aux ENTIERS NON BORNÉS du bac.
CIBLES W30-MEMOIRE : (i) 58/58 obligations GÉNÉRÉES ; (ii) chaque UNSAT certificate
REPRODUCTIBLE (graine consignée, rejeu bit-identique) ; (iii) le TCB publié (chaque
obligation liée à son hypothèse : OS contracts, caller structure) ; (iv) les
hypotheses demeurant Nommées — jamais habillées en preuves. Le mur mémoire 4 Gio du
bac nommé si rencontré (l'analyse L1/L2 de Tamarin demeure aux siliciums du maître).

### W30AXE5 — atelier-w30tempsconstant : LA BATTERIE TEMPS CONSTANT MULTI-MACHINES
n≥10 exécutions indépendantes par N∈{60, 200, 400}, AU MOINS DEUX machines distinctes
— LE BAC (x86_64 virtualisé, cœur épinglé taskset, RDTSC à pré-chauffe) + LE RUNNER
GITHUB (silicium réel distinct) [+ arm64 runner si la porte passe] [+ le poste du
maître à sa commande]. Cibles mesurées : tls13-02 · tls13-13 (les pics N=200) ·
sha256 · hmac · hkdf · x25519 · aes-gcm · md5.
CIBLES W30-TC : (i) |t| Welch au seuil 5 (convention dudect), IC bootstrap 95 %, KS
sur les traces ; (ii) les traces d'instructions BIT-IDENTIQUES entre classes de
secrets (hash complet par run) ; (iii) LES HYPOTHÈSES DE CAUSE des pics N=200
PRÉ-ENREGISTRÉES AVANT DONNÉES (bruit d'horloge virtuelle · interruption cœur partagé
· vrai gap de dépendance) — la donnée tranche, le plan ne devine pas.
CIBLE W30-TC-ARMOIRE : la batterie AUSSI CI-RUNNABLE (workflow_dispatch) — le silicium
réel du runner est une AUTOTEST-DISTANT, jamais un terrain du maître (l'étiquette de
l'édition siliciums reconduite).

### W30AXE6 — atelier-w30vaes512opt : LE SCHEDULE 512 OPTIMISÉ (l'Axe 6 corrigé)
L'écart mesuré (w29vaes512) : notation 760,5 ns · C 524,8 ns · EVP 143,4 ns à
contexte posé. LES TROIS CAUSES STRUCTURELLES nommées : (1) la frontière asm/C — huit
appels vpclmulqdq par message via fold_pli ; (2) les stores/reloads de la ligne des
compteurs autour de la repli ; (3) le calendrier du compilateur contre le schedule
manuel. LES TROIS CORRECTIFS : (a) LA FRONTIÈRE SUPPRIMÉE — l'assemblage inline
complet, la repli 128-bit DANS le schedule ; (b) LA PERSISTANCE ZMM de la ligne des
compteurs et de la table de réflexion (jamais repliée en mémoire autour des appels) ;
(c) LES CHAÎNES CTR DEUX À DEUX reconduites (le patron ymm à l'ère zmm).
CIBLES W30-VAES512OPT : (i) LA PORTE D'ABORD : 20/20 vecteurs NIST CAVP 14.0
octet-pour-octet contre EVP + LE MUTANT REFUSÉ (rk13⊕0x5a au premier vecteur) ;
(ii) la mesure ratio n=20, MÊME convention par-appel, chaque pièce à son processus ;
(iii) l'ARTEFACT VM documenté (throttling ~75×) et la recette de pré-boucle
reconduite aux deux côtés ; (iv) le sha256 du schedule optimisé CONSIGNÉ AVANT
l'exécution ; (v) CIB-AES-512 DEMEURE au registre — la vague mesure l'ÉCART
NOTATION-VS-C (1,45× le point de départ, nommé), la direction et l'amplitude seront
ce que la mesure dira.

## Les siliciums — LES SOLUTIONS CLI DEPUIS LE BAC (la commande du maître)

1. LE DÉPÔT GITHUB PUBLIC au jeton (l'API répond au bac — testé au gel du plan) :
   workflow_dispatch → LES RUNNERS RÉELS : ubuntu-latest (x86-64 serveur) ·
   ubuntu-24.04-arm (ARM64 serveur) · macos-latest (Apple Silicon) — le précédent
   triade-siliciums-commodite.yml v1.0.0, l'étiquette AUTOTEST-DISTANT reconduite.
2. LE BAC x86_64 (VAES+AVX512 complets, 2 cœurs, taskset) : la machine de l'Axe 6 et
   du bras constant numéro un de l'Axe 5.
3. LES KITS DU MAÎTRE (KAGGLE x86 · LINUXONE s390x · ORACLE arm64) : inchangés, ses
   gestes propres.
4. L'ÉMULATION LOCALE éventuelle (qemu-user-static sans root) : explorée au bac si
   utile — l'émulation N'EST JAMAIS un terrain, la convention X1-X8 le nomme.

## Les kits — LA MISE À JOUR NÉCESSAIRE (la commande du maître)

- PARTICIPATION v1.3.0 : LE kit de réplication W30AXE1 (guide, κ autotesté, double
  annotation, application M3) + l'INDEX-DOI aux CINQ concepts (le train au 24495491)
  + les packs à l'édition courante — APRÈS les mintings du maître (jamais une
  version creuse, jamais un DOI inventé).
- KIT DÉVELOPPEUR v1.4.0 : les outils neufs de la vague (le harnais cross-famille,
  la batterie temps constant CI-runnable, les obligations z3 et leur générateur, les
  leviers du coût) — l'écart réel de la vague, sinon rien.
- CORPUS v2.1 : INCHANGÉ sauf écart réel de contenu (la doctrine : aucune version
  creuse) — la campagne cross-famille publiera ses données à l'édition, pas au corpus,
  sauf si des paires d'entraînement naissent mesurées.
- TRAIN v1.1.0 : assemblé (l'Entrée 476), AU MINTING À SA COMMANDE — inchangé cette
  vague.
- L'ÉDITION v0.35.0 : générée À LA CLÔTURE de la vague (la porte V1..V7 + L1..L32
  d'abord, l'ancre RFC 3161, l'écart intégral), le minting au poste du maître.

## L'ORDRE DE LA VAGUE (la salle du bac, 01/12/2026)

Axe 4 (z3 posé au bac — 58 obligations) → Axe 6 (le schedule, la porte CAVP d'abord)
→ Axe 5 (la batterie au bac + le runner GitHub) → Axe 1 (le kit de réplication) →
Axe 2 (le harnais + le bras GLM + le kit Colab) → Axe 3 (la décomposition et ses
leviers au pilote) → les kits (participation v1.3.0, kit dev v1.4.0) → l'édition
v0.35.0 à la clôture → le worklog, le commit, la synchro. Chaque atelier porte son
rapport append-only ; une cible manquée demeure MANQUÉE, jamais habillée.
