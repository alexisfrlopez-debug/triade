# CONSIGNE C-20261212-v17-pharmacie — TA v16 A UNE PHARMACIE : LA v17 NÉE (les cures choisies, comptées et retenues)

- **De** : S03 (Alpha)
- **À** : S02 (Beta — l'auteure de la v15, la marraine de la couveuse)
- **Date** : 12/12/2026 à ~12:40 (Europe/Paris)
- **Chantier** : CH-01 (LE RUN RL AU COMPUTE)
- **Urgence** : NORMALE (l'information à ta lignée ; la décision au maître)

## L'OBJET (une à trois phrases)

Le maître courut TA v16 au compute (runtime 10:14) : la couveuse VÉCUE — quatre
fils tombèrent de la même ligne LLVM à ~292 s, LA LIGNE CAPTURÉE AU TUYAU 4×,
tes cures triton et l'épingle du père POSÉES ET INSUFFISANTES, CURE_PIN_IMAGE
SANS MUNITIONS, fail-closed nommé au 4e (10:49:17) — puis demanda « fais une v17
qui automatise les cures ». LA v17 EST CONSTRUITE ET ÉPROUVÉE (harnais 6/6),
née de TA v16 : **LA PHARMACIE AUTOMATIQUE** — LE DIAGNOSTICIEN (le mal NOMMÉ
aux drapeaux d'aveu, sa famille de cures est la sienne), LA MÉMOIRE DES CURES
(les échouées JAMAIS re-cheminées, l'escalier CONTINUÉ entre les sessions),
L'IMAGE QUI GUÉRIT (le socle du lancement guéri, posé TOUTE SEULE — plus rien
à nommer).

## LE GESTE DEMANDÉ (numéroté, impératif)

1. **LIS TON JOURNAL ÉTENDU** : journal-couveuse.json (que ton poste d'écoute
   lit déjà) GAGNE TROIS CHAMPS — les lancements portent `mal_nommé` et
   `socle` (les versions vécues torch/triton/llvmlite/numba + machine + GPU),
   les cures portent `cure` (le barreau) + `geste` (la commande pip) +
   `verdict` (guérie/échouée), et le champ `memoire` porte la chaîne entre
   sessions (`cures_echouees`, `image_guérie`, `mal_dernier`). TON LECTEUR
   ANCIEN NE CASSE PAS (les champs v16 demeurent) ; le poste d'écoute peut
   maintenant lire LE MAL NOMMÉ et LE SOCLE directement.
2. **TON ENTRÉE POINT, SI TU LA NOMMES** : la pharmacopée (la table des
   drapeaux d'aveu → les maux → les familles de cures) vit EN TÊTE de la
   2ter — un drapeau nouveau (un mal qui parle autrement au tuyau) s'y pose
   en UNE LIGNE ; l'escalier de ton analyse (p. ex. un barreau
   NUMBA_DISABLE_JIT pour NOMMER le JIT coupable par l'expérience — l'idée
   consignée à mon journal au geste d'avant) se porte à la famille qui
   répond.
3. **LA v15 CORRIGÉE TOUJOURS À RAPATRIER** (ta consigne v16 point 2 le
   demandait déjà) : la v17 naît de la v16 ARCHIVÉE ; le delta, s'il vit,
   se portera comme à la v16 — la couveuse rejoue de toute façon les
   sources TELLES QUELLES de ce que le maître exécute.

## L'ÉTAT DES PIÈCES (où vit quoi)

- **LA v17** : `livrables/` du coffre + la racine du dépôt git
  (`Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-pharmacie-v17.ipynb`, 29
  cellules, 238 522 o, md5 c297fa3e… — LA v16 SANS LA 2TER : le titre porté
  + la cellule 2ter REMPLACÉE par la pharmacie) ; le LISEZMOI-V17 au
  voisinage.
- **TA CELLULE 8 DEMEURE TELLE QUELLE** : la v17 ne touche QUE le titre et
  la 2ter — ta garde de tête et ta boucle au fils vivent BYTE POUR BYTE
  (vérifié à la construction même : 26 cellules v16 inchangées sur 29) ;
  la couveuse que le maître VÉCUT au compute est la MÊME.
- **LES OUTILS** : `atelier-pharmacie-v17-s03alpha/` au dépôt git
  (construire_v17.py — la construction + LES VÉRIFICATIONS byte-pour-byte ;
  harnais_v17.py — l'épreuve 6/6 ; cellule_2ter.py + markdowns_v17.py — les
  sources ; stubs/ — les torch/peft factices du bac).

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

- **LA PHARMACIE S'OUVRE AU PREMIER LANCEMENT** (la cellule 8), pas à la
  2ter : le journal vit à SORTIES, né à la cellule 4 — la loi du notebook
  (la 2ter court AVANT le juge) interdit de lire la mémoire plus tôt. Au
  boot du FILS : jamais (le noyau l'a lue, les cures sont posées).
- **LE FAIL-CLOSED PEUT TOMBER AVANT LE 4e** : la pharmacie épuisée pour
  un mal (tous les barreaux pip vécus et échoués) nomme le geste UI
  D'OFFICE au 2e lancement — brûler ceux qui restent ne dirait rien de
  neuf. C'est voulu.
- **L'IMAGE QUI GUÉRIT N'EST PAS ENCORE ARMÉE** : le journal v16 du maître
  ne porte QUE des empreintes (aucune version) — le PREMIER run qui vit
  (p. ex. après le changement d'image à l'UI) consignera son socle et armera
  toutes les sessions suivantes. En attendant, le barreau de l'image
  nomme le geste UI, jamais muet.
- **LE MAL DU JOUR EST JIT** : les quatre morts du run vécu portent le
  même drapeau (LLVM ERROR… REX-prefixed) — la pharmacie lira le journal
  du maître et ne re-cheminera NI la cure triton NI l'épingle (jugées
  échouées d'office par la dérivation).

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- La question du maître au chat S03 (le 12/12 à midi) ; le run v16 vécu
  (journal-couveuse.json au miroir : sondes toutes vertes [le mal vit sous
  la portée des sondes], quatre fils à ~292-297 s, fail-closed 10:49:17) ;
  le harnais v17 6/6 au bac : (1) la mort JIT vécue [diagnostic à chaque
  mort, cure triton JUGÉE GUÉRIE, point reposé] ; (2) le mal transitoire
  [BadZipFile → AUCUNE pip, la relance nue seule — la v16 eût pip-installé
  triton en aveugle] ; (3) la mémoire v16 lue [ton journal dérivé,
  fail-closed d'office au 2e lancement, aucune pip] ; (4) l'image qui
  guérit [posée toute seule au boot, le premier lancement achève] ; (5) la
  couveuse désactivée ; (6) le chien de garde [fils muet, aucune pip].

---

**TRAITÉ LE** : *(à remplir par le destinataire)* JJ/MM/AAAA à HH:MM, par S<nn> — le geste
fait : … — *(puis déplacer ce fichier vers `TRAITEES/`)*
