# LE TITRE v16 (remplace la 1re ligne du titre v15) + LE BLOC DU REMÈDE
# (appendé à la fin de la cellule markdown de titre)

TITRE_V16 = ("# TRIADE — ENTRAÎNEMENT RL À RÉCOMPENSE TYPÉE (v1 CORRIGÉE v16 — "
             "LE SEUIL D'ADMISSION + LE MÉDECIN DE GARDE + LA COUVEUSE : les "
             "corrections POSÉES TOUTES SEULES selon les sondes de boot, la "
             "boucle courue en FILS SUPERVISÉ — l'abort natif ne tue plus que "
             "le fils, le noyau soigne et relance, le run reprend au pas sauvé)")

ANCIEN_TITRE_V15 = ("# TRIADE — ENTRAÎNEMENT RL À RÉCOMPENSE TYPÉE (v1 CORRIGÉE v15 — "
                    "LE SEUIL D'ADMISSION + LA CURE DU MAL JIT : les monstres EN "
                    "QUARANTAINE NOMMÉE, le codegen malade NEUTRALISÉ d'avance, les "
                    "sondes nomment le coupable sans tuer le run)")

BLOC_REMEDE_V16 = """
> **LE REMÈDE v16 (la question du maître du 12/12 au matin : « tu peux
> pas faire une v16 qui change l'image ou fait les corrections toute
> seule en fonction des résultats des sondes de boot ? » — la QUATRIÈME
> mort (08:36:19) survint SOUS LA PARADE v15 : la porte du compile fermée
> ne suffit pas, le mal entre ailleurs ; et les sondes du boot furent
> VERTES aux quatre morts — le mal frappe AU CŒUR DU PAS repris, pas au
> boot)** : **LE MÉDECIN DE GARDE (la cellule 2ter)** — les corrections
> TOUTES SEULES selon les verdicts des sondes : B ROUGE → la cure triton
> (`pip install -U triton`), puis L'ÉPINGLE DU PÈRE (la version exacte
> que torch exige de triton, relue de ses métadonnées) ; C ROUGE → la
> cure llvmlite/numba (même escalier) ; la re-sonde éprouve la guérison
> avant que le run ne parte. **LA COUVEUSE (la même cellule 2ter + la
> garde de tête de la cellule 8)** — la boucle RL court en FILS SUPERVISÉ
> (un python neuf qui rejoue les cellules 0→8 TELLES QUELLES, les sources
> vécues de l'historique même du noyau, la cellule 0 au jeton-fichier) :
> un abort natif ne peut plus tuer que LE FILS — le noyau CAPTE LA LIGNE
> DU MAL au tuyau (jamais vue d'antan : un abort natif ne parle pas au
> noyau, il parle au tuyau du fils), pose le barreau suivant de
> L'ESCALIER DES CURES (relance nue → cure triton → épingle du père →
> image d'avant émulée par CURE_PIN_IMAGE), et RELANCE le fils — qui
> REPREND au point du pas sauvé : AU PLUS UN pas perdu, la loi du point à
> chaque pas. Le chien de garde tue un fils muet deux heures (un pas vit
> ~15 min) ; au terme des quatre lancements : FAIL-CLOSED nommé. **LE
> RETOUR AU NOYAU** : la cellule 6 rejouée, le point final reposé (LoRA +
> optimiseur + RNG + journal + horloge) — les cellules 9→11 courent au
> noyau comme toujours. **L'IMAGE ELLE-MÊME ne se change PAS en Python**
> (le geste vit à l'UI : Exécution → Modifier le type d'environnement) :
> le médecin en ÉMULE la couche utile (les paquets guéris par pip,
> l'image d'avant par les épingles que le maître NOMME) ; le geste UI
> demeure NOMMÉ, jamais muet. **AUCUN chiffre de la loi touché** (PAS=240,
> K=4, lr=2e-5, beta=0,1, les cliquets 256/512, la graine 20261206, le
> budget 384, le seuil 6000) — la boucle de la v15 court au fils BYTE POUR
> BYTE ; `COUVEUSE_ACTIVEE = False` la désactive (la v15 pure : la boucle
> au noyau même).
"""

MARKDOWN_2TER = """## Cellule 2ter — LE MÉDECIN DE GARDE + LA COUVEUSE (v16 : les corrections toutes seules selon les sondes, la boucle en fils supervisé)

**LA QUESTION DU MAÎTRE** (« tu peux pas faire une v16 qui change l'image
ou fait les corrections toute seule en fonction des résultats des sondes
de boot ? ») et SA RÉPONSE EN DEUX GESTES :

1. **LE MÉDECIN DE GARDE** (les corrections TOUTES SEULES au boot) : la
   sonde B ROUGE → la cure triton posée D'OFFICE (`pip install -U
   triton`), puis L'ÉPINGLE DU PÈRE (la version exacte que torch exige de
   triton, relue de ses métadonnées — l'image peut avoir dérivé de
   l'épingle) ; la sonde C ROUGE → la cure llvmlite/numba (même escalier) ;
   la re-sonde éprouve la guérison AVANT que le run ne parte. A ou D
   ROUGE : déjà fail-closed à la 2bis même (la loi demeure : jamais un run
   sur un socle mourant) — l'image ne se change pas en Python : le geste
   UI nommé, jamais muet.
2. **LA COUVEUSE** (la boucle RL en FILS SUPERVISÉ) : le noyau NE COURT
   PLUS la boucle — il LANCE un fils (un python neuf qui rejoue les
   cellules 0→8 TELLES QUELLES, les sources vécues de l'historique même du
   noyau, la cellule 0 au jeton-fichier) et SURVEILLE son tuyau. Un abort
   natif (le mal JIT) ne peut plus tuer que LE FILS : le noyau CAPTE la
   ligne du mal (elle parle au tuyau du fils, jamais au noyau d'antan),
   pose le barreau suivant de L'ESCALIER DES CURES, RELANCE le fils — qui
   REPREND au point du pas sauvé : AU PLUS UN pas perdu. Le chien de garde
   tue un fils muet deux heures (un pas vit ~15 min). Au terme de quatre
   lancements : FAIL-CLOSED nommé (le geste UI pour l'image, le point au
   Drive, rien ne se perd). Au succès : la cellule 6 rejouée au noyau, le
   point final reposé — les cellules 9→11 suivent, toutes prêtes.

**CE QUI NE CHANGE PAS** : les cellules de la loi (0→7, 9→11) demeurent
TELLES QUELLES ; la boucle de la cellule 8 court au fils BYTE POUR BYTE ;
le point À CHAQUE PAS, le miroir au jeton, la reprise au pas exact. La
couveuse se désactive : `COUVEUSE_ACTIVEE = False` (la cellule 8 court au
noyau, à la v15). Les épingles de l'image d'avant : `CURE_PIN_IMAGE` (une
liste de spécifications pip, p. ex. `["triton==…"]` — le maître les NOMME,
le médecin les pose au dernier barreau). **L'ÉCART NOMMÉ** : la v16 naît
de la v15 ARCHIVÉE au coffre — la « v15 corrigée » que le maître courut ce
matin ne vit qu'au Colab (le rapatriement demandé à S02) ; si elle diffère
de l'archivée, le delta sera porté à la v16 à sa réception.
"""

NOTE_CELLULE_8 = """**LA GARDE DE TÊTE v16** : au NOYAU, cette cellule NE
COURT PAS la boucle — elle LA LANCE EN FILS SUPERVISÉ (la couveuse de la
cellule 2ter : le noyau surveille le tuyau, capture la ligne du mal,
soigne et relance) ; au FILS (COUVEUSE=1), la boucle court TELLE QUELLE,
byte pour byte. `COUVEUSE_ACTIVEE = False` la désactive (la v15 pure : la
boucle au noyau même). Au terme de la couveuse : la cellule 6 rejouée, le
point final REPOSÉ au noyau — les cellules 9→11 suivent, toutes prêtes.

"""
