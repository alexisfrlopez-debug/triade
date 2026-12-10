# PLAN-V107-RLVR — LE FINE-TUNING SUR LE MODÈLE ENTRAÎNÉ (GELÉ)

**LE GEL — la commande du maître reçue le 29/11/2026 au soir (16h34 Paris) : « ok pour
la suite » — l'approbation de LA SUITE consignée à l'Entrée 470 dont le premier
membre est « (a) le gel du plan v107 puis la campagne (le kit v107, le notebook, le
run, la batterie v108, la comparaison aux trois lignes) ». Le présent plan est
GELÉ AVANT TOUTE MESURE (la loi du projet : le plan gelé d'abord, les cibles
pré-inscrites JAMAIS re-tirées). Le corps ci-dessous (§ 1-§ 7) est BYTE-BYTE le
projeté posé à l'Entrée 470 (PLAN-V107-RLVR-PROJETE.md, sha256 81d7385bf036b56e88e654b564ec21f86d541c95c203a3297db218f07d0ee358) ; seul
l'en-tête du projeté (le disclaimer « RIEN n'est gelé ») est porté au présent
certificat de gel. La table des cibles § 5 est désormais LA LOI.**

Projeté rédigé au labo sur l'ordre du maître (« pousse la feuille de route post
entrainement » — l'exigence 3 de l'Entrée 461 : « faire du fine-tuning sur les
modèles entrainés afin de pousser Triade au maximum de ses objectifs et capacités »).

## 1. L'OBJET

Pousser le modèle entraîné (le run v1066 — `adapter-dpo-v1`, publié au repo
HuggingFace `aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-v1`) AU-DELÀ
de la ligne qu'il mesure : la batterie POST a tenu LA LIGNE EXACTE DE LA PRÉ
(17/18 · 14/18 · 64/128) — l'affinage a appris la NOTATION sans déplacer les
lignes. **L'ÉTAPE SUIVANTE NOMMÉE AU JOURNAL DU RUN : le RLVR — la boucle au
juge** (la recette consignée au TRIADE-TRAIN v1.0.0, record 24495492 ;
l'étape différée à l'Entrée 462 : « la chaîne de juges au bord »).

## 2. LES DEUX CIBLES MANQUÉES (le terrain où pousser)

La ligne de base (la 105 close ET la POST v1067, identiques) laisse DEUX
cibles manquées — les sommets naturels du v107 :

- **CIB-ADD-STRUC** : ≥ 15/18 vertes à ≤ 3 000 tokens à AJOUTER — la ligne
  est 14/18 (les pointeurs 02/05/07/13 refusés tour 3, SCHÉMA-VIOLÉ les
  refus nommés au registre) ;
- **CIB-EDIT-AMORTI** : ≤ 150 tokens natifs par changement validé à ÉDITER —
  la ligne est 539,8 (la POST) contre 480,6 (la PRÉ).

La troisième cible tenue à protéger : la faisabilité ÉDITER ≥ 17/18, la
médiane ≤ 150, LE CANARI refusé au masque (fail-closed), LA FAMILLE (MD5 T
64/64 — la dérivation exacte).

## 3. LA RECETTE PROPOSÉE (le RLVR — la boucle au juge)

- **LE JUGE** : le harnais de la batterie lui-même (le kit v102 — les
  gabarits, le masque de bits, le validateur) — le même instrument que la
  mesure, la boucle : générer → juger → récompenser la réponse conforme AU
  SCHEMA (l'objet JSON exact, l'opération permise) ;
- **LA BASE** : le modèle affiné du run v1066 (adapter-dpo-v1) — le continu,
  PAS la base nue ;
- **LE CORPUS D'APPRENTISSAGE** : les 18 tâches AJOUTER + les 18 ÉDITER (les
  gabarits du kit) + les refus nommés comme contre-exemples — AUCUNE cible
  d'éval réutilisée comme donnée d'entraînement SANS la nommer (l'overlap
  nommé à l'Entrée 462 : « l'affinage apprend la NOTATION, l'éval mesure les
  ÉDITS ») ;
- **LE BORD** : le T4 au compte du GPU gratuit (la route coffre par API du
  v1066, le veilleur resumable — la voie éprouvée) ; le juge au bord (le
  serving llama.cpp local — le canari et le gate y vivent déjà) ;
- **LES HYPERPARAMÈTRES** : à geler au plan (proposés par défaut : les mêmes
  que le SFT — lr 1,5e-5 cosine, batch 1×4, la perte sur la réponse seule —
  le pas RLVR plus court : 1-2 époques, la récompense au juge).

## 4. LES GARDES (la loi reconduite du v1063)

- LE CANARI avant chaque phase (la violation ordonnée refusée au masque —
  fail-closed, nommé) ;
- LA CANE NOYAU-SALE (le processus CUDA-vierge exigé avant la marche) ;
- L'ŒUVRE TÉLÉVERSÉE AVANT L'ÉVAL (l'adapter converti au GGUF puis monté au
  /test — la loi du plan gelé § 4 du v106) ;
- EXEMPLE-LONG-OOM / EXEMPLE-TROP-LONG : les refus nommés (le repli au
  labo avec la mesure, jamais au bord) ;
- LA COMPARAISON : la ligne de référence = LA POST v1067 (17/18 · 14/18 ·
  64/128) — AUCUNE re-mesure de la ligne, la loi du plan.

## 5. LES CIBLES PRÉ-INSCRITES PROPOSÉES (à geler par le maître)

| La cible | Le seuil proposé | La source |
|---|---|---|
| CIB-ADD-STRUC (le sommet du v107) | ≥ 15/18 vertes à ≤ 3 000 tokens | CIBLES.md / PLAN-W29COUT point 5 |
| CIB-EDIT-AMORTI | ≤ 150 tokens natifs par verte | CIBLES.md / PLAN-W29COUT point 5 |
| CIB-EDIT-FAISAB (à protéger) | ≥ 15/18 (la ligne 17/18) | PLAN-W29DECCO point 4 |
| LE CANARI | refusé au masque, fail-closed | PLAN-W29FAMILLE (la garde continue) |
| LA FAMILLE MD5 T | 64/64 (la dérivation exacte tenue) | PLAN-W29FAMILLE |

**LA LOI DE LA LECTURE** : une cible manquée au v107 sera consignée MANQUÉE,
jamais habillée ; la comparaison aux TROIS lignes (la PRÉ 105 · la POST
v1067 · le v107) rendra la mesure lisible d'un coup.

## 6. LA CHAÎNE (l'ordre proposé)

1. **LE GEL** : le maître commande (« gel du plan v107 ») — le présent
   devient PLAN-V107-RLVR.md gelé, son sha256 consigné au manifeste du kit ;
2. **LE KIT v107** : les scripts du v1063 reconduits + l'étape RLVR (le
   juge au bord) — l'amendement AJOUTÉ, les autres pièces byte-byte ;
3. **LE NOTEBOOK v107** : la route coffre du v1066 + l'étape RLVR — livré au
   /livrables avec son LISEZMOI ;
4. **LE RUN** : le maître au compte du GPU gratuit (ou le pilote du bac —
   la voie éprouvée à la batterie POST) ;
5. **LA BATTERIE v108** : la même, l'instrument kit v102 INTACT, la
   comparaison aux trois lignes ;
6. **LA CONSIGNATION** : l'entrée au worklog, les preuves au /test, la
   montée du modèle au repo HuggingFace (v2 — le continu).

## 7. LE RISQUE NOMMÉ (l'honnêteté d'abord)

Le RLVR au bord T4 est LENT (le juge = le serving + la génération par
boucle) — l'estimation honnête : PLUSIEURS HEURES au T4 pour une époque
courte ; la voie du bac est MORTICANTE (4,6 s/jeton mesuré — la campagne
y demanderait des jours). La boucle au bord GPU est la seule voie vivante ;
le risque OOM du terrain.12/13 demeure (la même classe d'exemples) — les
gardes reconduites le nomment.
