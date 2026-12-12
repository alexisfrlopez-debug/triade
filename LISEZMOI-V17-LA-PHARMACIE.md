# LISEZMOI — LA v17 : LA PHARMACIE AUTOMATIQUE (S03-Alpha, le 12/12/2026)

La pièce : `Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-pharmacie-v17.ipynb`
(29 cellules — la v16 ENTIERE, dont LA CELLULE 8 TELLE QUELLE [la couveuse
vécue au compute] ; ne changent que LE TITRE et LA CELLULE 2TER, devenue la
pharmacie ; md5 c297fa3e… consigné au dépôt git, commit dédié).

## LA QUESTION DU MAÎTRE ET LA RÉPONSE

« Fais une v17 qui automatise les cures. » — venue juste après LE RUN v16
VÉCU AU COMPUTE : quatre fils tombèrent de la même ligne LLVM à ~292 s
chacun, les cures triton (-U puis l'épingle du père) furent POSÉES ET
INSUFFISANTES, `CURE_PIN_IMAGE` resta SANS MUNITIONS (les pièces de boot ne
portent que des empreintes, AUCUNE version), et le fail-closed nomma le
geste UI au 4e lancement (10:49:17). La v16 posait les cures toutes
seules — mais AVEUGLE. **LA v17 LES CHOISIT, LES COMPTÉT ET S'EN SOUVIENT :

1. **LE DIAGNOSTICIEN (les drapeaux d'aveu)** — à chaque décès du fils,
   la ligne du mal, le code de sortie et la queue du tuyau sont lus à LA
   PHARMACOPÉE : le mal est NOMMÉ — LE MAL JIT (LLVM), LE MAL TRANSITOIRE
   (BadZipFile, réseau, timeouts), LA MÉMOIRE ÉPUISÉE (OOM), LE FILS MUET
   (tué par le chien de garde), LE MAL INCONNU (le repli générique) — et
   SA FAMILLE de cures lui répond. **Le transitoire ne verra jamais une
   pip de triton** (sa médecine est la relance nue : le fils re-télécharge
   et re-vérifie à son boot) ; le fils muet est tué puis remplacé, sans
   pip ; le JIT monte l'escalier qui est le sien (relance nue → cure
   triton → épingles du père → l'image qui guérit).
2. **LA MÉMOIRE DES CURES (journal-couveuse.json, le miroir au Drive)** —
   lue à l'ouverture de la pharmacie (au premier lancement) : **LES CURES
   ÉCHOUÉES D'UN MAL NE SE REPOSENT JAMAIS** ; la session neuve CONTINUE
   l'escalier où la morte l'a laissé : si le mal du dernier décès garde un
   barreau pip non épuisé, il est posé D'OFFICE AVANT le premier fils.
   **Même le journal v16 du maître est dérivé** — ses quatre morts relues,
   ses gestes pip ("pip install -U triton", "l'épingle du père") traduits
   en barreaux, JUGÉS ÉCHOUÉS d'office : le run que tu vis demain ne
   re-cheminera PAS les barreaux que le run d'aujourd'hui a déjà brûlés.
   Au décès : LE JUGEMENT — le mal revient → la cure ÉCHOUÉE ; le run vit
   (code 0 ou un autre mal) → GUÉRIE. **Quand la pharmacie est ÉPUISÉE
   pour un mal : FAIL-CLOSED D'OFFICE** — deux lancements suffisent à le
   dire (l'aveu du 2e), brûler les deux qui restent ne dirait rien de
   neuf.
3. **L'IMAGE QUI GUÉRIT (l'auto-épingle)** — chaque lancement consigne
   SON SOCLE : les versions VÉCUES de torch/triton/llvmlite/numba, la
   machine, le GPU (le journal v16 n'avait AUCUNE munition : ici chaque
   lancement consigne les siennes). Le socle du lancement qui PROUVA la
   guérison devient **L'IMAGE QUI GUÉRIT, posée TOUTE SEULE au dernier
   barreau — et D'OFFICE AU BOOT de la session qui suit** si le mal
   demeure. **Plus RIEN à nommer** : `CURE_PIN_IMAGE` ne sert plus qu'en
   ÉPINGLE DU MAÎTRE (si tu la nommes, ELLE GAGNE — la compatibilité
   demeure).

**L'IMAGE ELLE-MÊME ne se change toujours pas en Python** (le geste vit à
l'UI : Exécution → Modifier le type d'environnement) : la pharmacie en
ÉMULE la couche utile par pip, et le fail-closed NOMME le geste UI, jamais
muet.

## LE GESTE DU MAÎTRE (rien de nouveau)

**Tout exécuter, de la cellule 0 — comme toujours.** Le sélecteur de jeton
s'ouvre à la cellule 0. À la cellule 8, la pharmacie S'OUVRE (la mémoire
lue, le pré-posage s'il y a lieu), puis le premier fils part — l'écran
montre le tuyau du fils et les bandeaux `[couveuse] ===== LANCEMENT n/4
=====`, avec désormais **LE DIAGNOSTIC** (`[pharmacie] LE DIAGNOSTIC : « LE
MAL JIT (LLVM) » — la cure posée : …`) et **LE JUGEMENT** (`« la cure
triton » pour « LE MAL JIT » : guérie/échouée`) à chaque décès. Au terme :
le point final REPOSÉ au noyau, les cellules 9→11 prêtes — comme à la v16.

**À SURVEILLER AU DRIVE** (le miroir du jeton) : `journal-rl.json` (le run,
un pas par ligne) + `journal-couveuse.json` (les lancements avec LE MAL
NOMMÉ et SON SOCLE, les cures et leurs VERDICTS, la mémoire portée — c'est
lui qui arme les sessions suivantes).

**LA MARCHE DU JOUR** (le mal demeure déterministe sur l'image courante,
les sondes y sont vertes) : le geste qui reste est L'IMAGE MÊME à l'UI —
Exécution → Modifier le type d'environnement (ou Redémarrer l'environnement
d'exécution) — puis TOUT REPRENDRE avec LA v17 : si le run vit sur la
nouvelle image, **la v17 consigne son socle et toutes les sessions suivantes
le re-posent toutes seules**, même si Colab dérive l'image encore.

## LES RÉGLAGES (cellule 2ter, tout en tête)

- `COUVEUSE_ACTIVEE = True` — mettre `False` pour la v15 pure.
- `COUVEUSE_MAX_ESSAIS = 4` — les lancements avant le fail-closed au terme.
- `COUVEUSE_SILENCE_S = 7200` — le chien de garde.
- `CURE_PIN_IMAGE = None` — L'ÉPINGLE DU MAÎTRE : si tu la nommes (p. ex.
  `["triton==3.2.0"]`), ELLE GAGNE au barreau de l'image ; None : c'est
  L'IMAGE QUI GUÉRIT de la mémoire (posée toute seule).
- `PHARMACIE_MEMOIRE = True` — mettre `False` pour la pharmacie SANS
  mémoire (le diagnostic seul : les cures repartent du premier barreau à
  chaque session, comme à la v16).

## L'ÉPREUVE AU BAC (le harnais 6/6, au dépôt : `atelier-pharmacie-v17-s03alpha/`)

1. **LA MORT JIT VÉCUE** : abort LLVM ×2, diagnostic JIT à chaque mort,
   cure triton à l'essai 2 JUGÉE GUÉRIE, 3e lancement achevé, point reposé
   au noyau, SystemExit — VERT.
2. **LE MAL TRANSITOIRE** : mort d'un `BadZipFile` (code 1) → diagnostic
   TRANSITOIRE, **AUCUNE pip posée** (la v16 eût pip-installé triton en
   aveugle à l'essai 2), la relance nue guérit, run achevé — VERT.
3. **LA MÉMOIRE v16 LUE** : le journal vécu du maître (4 morts, cures
   triton/épingle) semé au bac → mémoire DÉRIVÉE, AUCUN barreau épuisé
   re-cheminé, **FAIL-CLOSED D'OFFICE au 2e lancement**, AUCUNE pip — VERT.
4. **L'IMAGE QUI GUÉRIT** : la mémoire porte l'image guérie → elle se pose
   TOUTE SEULE AU BOOT (`pip install triton==3.2.0 llvmlite==0.43.0
   numba==0.60.0`), le PREMIER lancement achève le run — VERT.
5. **LA COUVEUSE DÉSACTIVÉE** : `COUVEUSE_ACTIVEE = False` — la boucle au
   noyau même, AUCUN lancement — VERT.
6. **LE CHIEN DE GARDE** : le fils muet tué deux fois (code -9),
   remplacé, achevé — diagnostic FILS MUET, AUCUNE pip — VERT.

## CE QUI NE CHANGE PAS (la loi)

**26 cellules sur 29 BYTE POUR BYTE celles de la v16** — LA CELLULE 8
ENTIÈRE (la garde + la boucle RL au fils) comprise, vérifié à la
construction même : la couveuse que le maître vécut au compute est la
MÊME. AUCUN chiffre de la loi touché (PAS=240, K=4, lr=2e-5, beta=0,1,
les cliquets 256/512, la graine 20261206, le budget 384, le seuil 6000) ;
le point À CHAQUE PAS, le miroir au jeton, la reprise au pas exact (137 :
le point v7 du pas 136 vit au Drive), le retour au noyau au terme (la
cellule 6 rejouée, le point reposé, les cellules 9→11 prêtes).
