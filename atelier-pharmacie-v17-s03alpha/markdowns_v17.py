# LE TITRE v17 (remplace la 1re ligne du titre v16) + LE BLOC DU REMÈDE v17
# (appendé à la fin de la cellule markdown de titre, APRÈS le bloc v16)

TITRE_V17 = ("# TRIADE — ENTRAÎNEMENT RL À RÉCOMPENSE TYPÉE (v1 CORRIGÉE v17 — "
             "LE SEUIL D'ADMISSION + LA PHARMACIE AUTOMATIQUE : les cures "
             "POSÉES ET CHOISIES TOUTES SEULES — le mal NOMMÉ aux drapeaux "
             "d'aveu, la mémoire des cures échouées JAMAIS re-cheminées, "
             "l'image qui guérit posée d'office — plus RIEN à nommer)")

ANCIEN_TITRE_V16 = ("# TRIADE — ENTRAÎNEMENT RL À RÉCOMPENSE TYPÉE (v1 CORRIGÉE v16 — "
                    "LE SEUIL D'ADMISSION + LE MÉDECIN DE GARDE + LA COUVEUSE : les "
                    "corrections POSÉES TOUTES SEULES selon les sondes de boot, la "
                    "boucle courue en FILS SUPERVISÉ — l'abort natif ne tue plus que "
                    "le fils, le noyau soigne et relance, le run reprend au pas sauvé)")

BLOC_REMEDE_V17 = """
> **LE REMÈDE v17 (la question du maître du 12/12 à midi : « fais une v17
> qui automatise les cures » — la v16 fut VÉCUE au compute : QUATRE fils
> tombèrent de la même ligne LLVM à ~292 s, les cures triton et l'épingle
> du père POSÉES ET INSUFFISANTES, CURE_PIN_IMAGE SANS MUNITIONS, le
> fail-closed au 4e lancement)** : **LA PHARMACIE AUTOMATIQUE (la cellule
> 2ter)** — TROIS GESTES qui retirent la main du maître de la boucle des
> cures :
> **(1) LE DIAGNOSTICIEN** — la ligne du mal, le code de sortie et la
> queue du tuyau sont lus aux DRAPEAUX D'AVEU de LA PHARMACOPÉE : le mal
> est NOMMÉ (LE MAL JIT, LE MAL TRANSITOIRE, LA MÉMOIRE ÉPUISÉE, LE FILS
> MUET, LE MAL INCONNU) et SA famille de cures lui répond — le mal
> transitoire ne verra JAMAIS une pip de triton (la pièce se re-télécharge
> à la relance), le fils muet est TUÉ puis remplacé, le JIT monte
> l'escalier qui est le sien.
> **(2) LA MÉMOIRE DES CURES** — journal-couveuse.json (le miroir au
> Drive, tiré au boot s'il ne vit pas au bac) : les cures ÉCHOUÉES d'un
> mal ne se REPOSENT JAMAIS, la session neuve CONTINUE l'escalier où la
> morte l'a laissé — même le journal v16 du maître (la forme ancienne)
> est dérivé : ses quatre morts relues, ses cures triton et épingle
> jugées ÉCHOUÉES d'office. Au décès : LE JUGEMENT — le mal revient → la cure
> ÉCHOUÉE ; le run vit → GUÉRIE. Quand la pharmacie est ÉPUISÉE pour un
> mal : FAIL-CLOSED D'OFFICE, NOMMÉ, sans brûler les lancements qui
> restent.
> **(3) L'IMAGE QUI GUÉRIT** — chaque lancement consigne SON SOCLE (les
> versions vécues de torch/triton/llvmlite/numba, la machine, le GPU) ;
> le socle du lancement qui PROUVA la guérison (le run achevé, ou la mort
> d'un AUTRE mal après la cure) devient L'IMAGE QUI GUÉRIT — posée TOUTE
> SEULE au dernier barreau, ET D'OFFICE AU BOOT de la session qui suit :
> plus RIEN à nommer. L'ÉPINGLE DU MAÎTRE (CURE_PIN_IMAGE) GAGNE
> TOUJOURS si nommée. **L'IMAGE ELLE-MÊME ne se change pas en Python**
> (le geste vit à l'UI) : nommée au fail-closed, jamais muet. **AUCUN
> chiffre de la loi touché** (PAS=240, K=4, lr=2e-5, beta=0,1, les
> cliquets 256/512, la graine 20261206, le budget 384, le seuil 6000) —
> les 26 cellules de la loi sont BYTE POUR BYTE celles de la v16 (la
> cellule 8, garde et boucle, INTACTE : la couveuse vécue au compute) ;
> la v17 ne touche QUE le titre et la cellule 2ter.
"""

MARKDOWN_2TER_V17 = """## Cellule 2ter — LA PHARMACIE AUTOMATIQUE (v17 : le médecin diagnosticien + la mémoire des cures + l'image qui guérit)

**LA QUESTION DU MAÎTRE** (« fais une v17 qui automatise les cures ») et
SA RÉPONSE EN TROIS GESTES — la v16 posait déjà les cures toutes seules,
mais AVEUGLE : l'escalier re-cheminait des barreaux ÉPUISÉS à chaque
session neuve, et l'image d'avant exigeait des épingles que le maître
devait nommer (CURE_PIN_IMAGE — « sans munitions » au run vécu) :

1. **LE DIAGNOSTICIEN** (le mal nommé aux drapeaux d'aveu) : la ligne du
   mal capturée au tuyau, le code de sortie et la queue sont lus à LA
   PHARMACOPÉE — CHAQUE mal porte SES drapeaux et SA famille de cures :
   LE MAL JIT (LLVM) → l'escalier triton/épingles/image ; LE MAL
   TRANSITOIRE (BadZipFile, réseau, timeouts) → la relance nue SEULE
   (aucune pip ne se pose : le fils re-télécharge et re-vérifie à son
   boot) ; LA MÉMOIRE ÉPUISÉE (OOM) → la relance nue (la mort rend le
   GPU, le point du pas demeure) ; LE FILS MUET (tué par le chien de
   garde, code -9) → la relance nue ; LE MAL INCONNU → l'escalier
   générique (le repli de la v16). La ligne du mal est capturée au
   PREMIER drapeau rencontré — l'abort natif comme l'exception.
2. **LA MÉMOIRE DES CURES** (journal-couveuse.json, le miroir au Drive) :
   LU au boot du noyau — le journal local d'abord, sinon TIRÉ du Drive
   au jeton ; les cures ÉCHOUÉES d'un mal ne se REPOSENT JAMAIS ; la
   session neuve CONTINUE l'escalier où la morte l'a laissé : si le mal
   du dernier décès garde un barreau pip non épuisé, il est posé
   D'OFFICE AU BOOT (la v16 brûlait quatre lancements pour le re-
   cheminer). Même un journal v16 (la forme ancienne) est DÉRIVÉ : les
   gestes pip relus en barreaux, jugés aux lancements qui suivirent — le
   journal vécu du maître arme la v17 de ses propres quatre morts. Au
   décès : LE JUGEMENT — le mal revient → la cure ÉCHOUÉE ; le run vit
   (code 0 ou un autre mal) → GUÉRIE.
3. **L'IMAGE QUI GUÉRIT** (l'auto-épingle) : chaque lancement consigne
   SON SOCLE — les versions vécues de torch/triton/llvmlite/numba, la
   machine, le GPU (les pièces de boot ne portaient que des empreintes :
   AUCUNE munition — ici chaque lancement consigne ses munitions
   lui-même). Le socle du lancement qui PROUVA la guérison devient
   L'IMAGE QUI GUÉRIT, posée TOUTE SEULE au dernier barreau — et
   d'office au boot de la session qui suit, si le mal du dernier décès
   demeure. L'ÉPINGLE DU MAÎTRE (CURE_PIN_IMAGE) GAGNE TOUJOURS si
   nommée. Le premier run qui VIT (le maître change l'image à l'UI une
   fois) arme toutes les sessions suivantes — plus RIEN à nommer.

**CE QUI NE CHANGE PAS** : la cellule 8 (LA GARDE + la boucle) demeure
BYTE POUR BYTE celle de la v16 — la couveuse vécue au compute (le fils
supervisé, le point à chaque pas, AU PLUS UN pas perdu, le chien de
garde 2 h, le retour au noyau : la cellule 6 rejouée, le point final
reposé, les cellules 9→11 prêtes) ; les sondes du boot demeurent (le
médecin de garde de la v16 : B/C ROUGE → cure posée puis éprouvée, A/D
ROUGE → fail-closed à la 2bis même). **LES RÉGLAGES** :
`COUVEUSE_ACTIVEE = False` (la v15 pure) ; `COUVEUSE_MAX_ESSAIS = 4` ;
`COUVEUSE_SILENCE_S = 7200` ; `CURE_PIN_IMAGE = None` (l'épingle du
maître, si nommée elle gagne) ; `PHARMACIE_MEMOIRE = False` (la
pharmacie sans mémoire — le diagnostic seul). **LE FAIL-CLOSED** tombe
D'OFFICE quand la pharmacie est ÉPUISÉE pour le mal (un mal
déterministe, tous les barreaux pip vécus et échoués : brûler les
lancements qui restent ne dirait rien de neuf) ou au terme des essais —
NOMMÉ, avec le mal, la ligne capturée, les cures et leurs verdicts, le
geste UI pour l'image ; le point vit au Drive, RIEN ne se perd.
"""
