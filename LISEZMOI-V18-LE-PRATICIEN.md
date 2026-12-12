# LISEZMOI — LA v18 : LE PRATICIEN (S03-Alpha, le 12/12/2026)

La pièce : `Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-praticien-v18.ipynb`
(29 cellules — la v17 ENTIERE, dont LA CELLULE 8 TELLE QUELLE [la couveuse
vécue au compute] ; ne changent que LE TITRE, LA CELLULE 2TER [le praticien
+ la pharmacie affinée] et LA CELLULE 5 [la loi v15 INTACTE EN TÊTE, le
pansement APPENDU] ; md5 e76504ed… consigné au dépôt git, commit dédié).

## LA CINQUIÈME MORT ET LE DIAGNOSTIC DES FAITS

La v17 courue le 12/12 au matin : DEUX fils tombèrent du même mal JIT à
~290 s, la pharmacie s'ouvrit, lut sa mémoire, posa ce qui restait — puis
**FAIL-CLOSED faute d'image guérie vécue**. Le harnais et le bac ont depuis
**TENU LE MAL SUR LA TABLE** :

- La ligne `LLVM ERROR: Cannot encode high byte register in REX-prefixed
  instruction` n'est NI torch NI numba NI l'image : elle est **L'AVEU DE
  L'ASSEMBLEUR — keystone** (le LLVM STATIQUE de la roue `keystone-engine`
  0.9.2, la seule au PyPI : **aucune pip ne le touche, et l'image d'avant
  y mourrait aussi** — elle n'a jamais vécu le pas 137).
- Le tueur : une forme x86 qui croise **un registre octet haut (ah/bh/ch/dh)
  avec un opérande exigeant REX** (dil/bpl/sil/r8b…/[r8]…) : le parseur
  l'ADMET, l'encodeur ABORTE, **le processus entier meurt** (exit 1).
  **VÉCU AU BAC : 25 formes sur 37 tuent ainsi**, mot pour mot la ligne du
  mal ; et **l'épisode RÉEL du gym meurt d'UNE SEULE ligne mutée** d'une
  notation VERTE du corpus (sha256 du plan gelé identique au Colab :
  3bd5457d…).
- Les QUATRE interdits du client v3 ne la proscrivent PAS — elle passe la
  syntaxe et va mourir chez keystone. Le modèle, à 136 pas d'RL, émit à
  137 une telle notation : le mal est **DÉTERMINISTE** (le RNG rejoué rend
  la même forme) — c'est pourquoi chaque fils mourut au même phase, et
  pourquoi les sondes B/C (torch.compile, llvmlite) ne voyaient RIEN.

## LA CURE : LE PRATICIEN (la cellule 5)

**L'épisode du gym court désormais en FILS-SANDBOX** (un praticien : un
python neuf au gym nu, CPU seul, aucun contexte GPU volé). La forme qui
tue ne tue plus que LE PRATICIEN :

1. **LE MOT DU MAL CONSIGNÉ** — la notation fautive (le bloc, la logique,
   la ligne du mal) vit à `mots-du-mal.jsonl` au miroir du Drive — la
   session qui suit la REJOUE à l'épreuve du boot.
2. **LE PRATICIEN RESSUSCITÉ** — la mort native devient un relais : le
   praticien suivant prend la suite, le pas continue.
3. **LE REFUS RENDU** — la forme inencodable EST invalide : le verdict
   rendu est MOT POUR MOT la sémantique du refus gracieux d'keystone
   (l'assemblage impossible : le niveau expansion ROUGE, total 1.0) — le
   modèle apprend que la forme ne passe pas, **le pas VIT**.
4. **L'ÉPREUVE AU BOOT** (la cellule 5, avant le run) : LA FIDÉLITÉ (la
   verte 5.0 AU TRAVERS, le refus délibéré 0.0 AU TRAVERS — bit pour
   bit) ; LA BATTERIE (les 5 formes tueuses prouvées au bac, chacune
   envoyée seule : celle qui tue est DÉFUSÉE) ; LA MORT DÉLIBÉRÉE (le
   suicide du praticien prouve le mécanisme) ; LES MOTS D'ANTAN REJOUÉS.

**LA CELLULE 8 (LA BOUCLE DE LA LOI) DEMEURE BYTE POUR BYTE** : elle
appelle `triade_gym.episode`, le pansement lui répond — la boucle ne sait
même pas qu'il existe. Le rejeu du RNG n'est pas touché (l'épisode ne tire
AUCUN hasard).

## LA PHARMACIE AFFINÉE (la cellule 2ter, trois gestes vécus)

1. **LE MAL DÉTERMINISTE D'ANTAN** : quand la mémoire porte des cures
   ÉCHOUÉES pour le mal qui revient, **LA RELANCE NUE EST SAUTÉE** (un mal
   qui survécut à une pip et revint n'est pas transitoire : la v17 brûla
   le lancement 2 pour le redire).
2. **L'ÉPINGLE SANS MUNITION NE BRÛLE PLUS SON BARREAU** : « pip install
   triton » à l'aveugle (l'épingle non lue tombait au nom nu — un no-op
   « already satisfied ») : le barreau est SAUTÉ nommé.
3. **LES MOTS DU MAL** portés au journal (`journal-couveuse.json`,
   `memoire.mots_du_mal`) — l'épreuve de la cellule 5 les rejoue à chaque
   boot : aucun ne doit tuer le run.

## LE GESTE DU MAÎTRE (rien de nouveau)

**Tout exécuter, de la cellule 0 — comme toujours.** Le sélecteur de jeton
s'ouvre à la cellule 0. À la cellule 5, L'ÉPREUVE DU PRATICIEN court (les
bandeaux `[gym] … AU TRAVERS DU PRATICIEN` et `[praticien: batterie]`) ;
à la cellule 8, la pharmacie s'ouvre puis le premier fils part — et cette
fois **le pas 137 doit VIVRE** : si le modèle ré-émet la forme tueuse, tu
verras `[praticien] LA MORT VÉCUE … LE MOT DU MAL CONSIGNÉ` puis le pas
continuer. Au terme : le point final REPOSÉ au noyau, les cellules 9→11
prêtes — comme à la v16/v17.

**À SURVEILLER AU DRIVE** (le miroir du jeton) : `journal-rl.json` (le
run, un pas par ligne — le pas 137 doit y vivre ENFIN) ;
`journal-couveuse.json` (les lancements, la mémoire) ;
`mots-du-mal.jsonl` (LES MOTS DU MAL — les notations qui tuèrent
l'assembleur, avec la ligne du mal ; à me lire au chat si tu veux voir la
forme exacte que le modèle émit).

## LES RÉGLAGES (cellule 2ter, tout en tête)

- `COUVEUSE_ACTIVEE = True` — mettre `False` pour la v15 pure.
- `COUVEUSE_MAX_ESSAIS = 4` — les lancements avant le fail-closed au terme.
- `COUVEUSE_SILENCE_S = 7200` — le chien de garde.
- `CURE_PIN_IMAGE = None` — l'épingle du maître (si nommée, ELLE GAGNE).
- `PHARMACIE_MEMOIRE = True` — la pharmacie sans mémoire si `False`.
- `_PRATICIEN_ACTIVE = True` — mettre `False` pour le gym nu (la v17 : le
  mal y tuait le run au pas repris).
- `_PRATICIEN_DELAI_S = 300` — l'épisode pendu : le praticien tué, la
  forme consignée.
- `_PRATICIEN_MORTS_MAX = 100` — l'empoisonnement : le mal qui dépasse le
  pansement arrête le run HONNÊTEMENT (nommé).

## L'ÉPREUVE AU BAC (le harnais 7/7, au dépôt : `atelier-praticien-v18-s03alpha/`)

1-6. **les six scénarios de la v17** (la mort JIT vécue, le transitoire,
   la mémoire v16 + le mal déterministe [UN SEUL fils brûlé : la v17 en
   brûlait deux], l'image qui guérit, la couveuse désactivée, le chien de
   garde) — VERTS.
7. **LE PRATICIEN** (le dépôt RÉEL au bac, le gym du Colab même — sha256
   recoupé 8871070b…) : LA FIDÉLITÉ (5.0 et 0.0 AU TRAVERS, bit pour
   bit) ; **LA MORT D'ANTAN DÉFUSÉE** — la notation VERTE mutée d'UNE
   ligne (`movzx r8d, ah` / `mov ah, dil` / `cmp ah, bpl`) rend le refus
   « FORME-INENCODABLE », le praticien mort-ressuscité, LES MOTS
   consignés ; LA BATTERIE défuse les 5 formes tueuses ; LE SUICIDE
   prouve le mécanisme ; LES MOTS D'ANTAN rejoués sans tuer ; le
   praticien REPOSÉ-RÉVEILLÉ juge à l'identique — VERT.
   **L'épreuve de la cellule 5 du notebook même** (la loi v15 + le
   pansement, telle qu'elle vivra au Colab) : VÉCUE ENTIÈRE au bac.

## CE QUI NE CHANGE PAS (la loi)

**24 cellules sur 29 BYTE POUR BYTE celles de la v17** — LA CELLULE 8
ENTIÈRE (la garde + la boucle RL au fils) comprise, vérifié à la
construction même : la couveuse que le maître vécut au compute est la
MÊME, et la boucle v15 sous la garde INTACTE (K=4, PAS=240, lr=2e-5,
beta=0,1, la graine 20261206, le budget 384, le seuil 6000 — recoupés à
la construction). Le point À CHAQUE PAS, le miroir au jeton, la reprise
au pas exact (137 : le point v7 du pas 136 vit au Drive), le retour au
noyau au terme.
