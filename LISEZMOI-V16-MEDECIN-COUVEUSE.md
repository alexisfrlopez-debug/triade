# LISEZMOI — LA v16 : LE MÉDECIN DE GARDE + LA COUVEUSE (S03-Alpha, le 12/12/2026)

La pièce : `Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-medecin-couveuse-v16.ipynb`
(29 cellules — la v15 archivée + la cellule 2ter + la garde de tête de la 8 ;
md5 et empreinte consignés au dépôt git, commit dédié).

## LA QUESTION DU MAÎTRE ET LA RÉPONSE

« Tu peux pas faire une v16 qui change l'image ou fait les corrections
toute seule en fonction des résultats des sondes de boot ? »

**OUI pour les corrections** — posées TOUTES SEULES, deux fois :
1. **AU BOOT (LE MÉDECIN DE GARDE, cellule 2ter)** : sonde B rouge →
   `pip install -U triton` posé d'office, puis L'ÉPINGLE DU PÈRE (la version
   exacte que torch exige de triton, relue de ses métadonnées) ; sonde C
   rouge → cure llvmlite/numba, même escalier ; la re-sonde éprouve la
   guérison AVANT que le run ne parte. Tout est consigné à
   `journal-couveuse.json` (miroir au Drive).
2. **AU DÉCÈS DU FILS (LA COUVEUSE, cellule 2ter + garde de tête de la 8)** :
   la boucle RL court en FILS SUPERVISÉ — un python neuf qui rejoue les
   cellules 0→8 TELLES QUELLES (les sources vécues de l'historique du
   noyau, la cellule 0 au jeton-fichier). Un abort natif ne peut plus tuer
   que LE FILS : le noyau CAPTE LA LIGNE DU MAL au tuyau (jamais vue
   d'antan), pose le barreau suivant de L'ESCALIER DES CURES (1. relance
   nue → 2. cure triton → 3. épingle du père → 4. l'image d'avant si
   CURE_PIN_IMAGE est nommée), et RELANCE — le fils REPREND au point du
   pas sauvé : AU PLUS UN pas perdu, la loi du point à chaque pas. Le
   chien de garde tue un fils muet 2 h (un pas vit ~15 min). Au terme de
   4 lancements morts : FAIL-CLOSED nommé.

**NON pour l'image, ET VOICI POURQUOI** : un notebook ne peut PAS changer
l'image Colab lui-même — le geste vit à l'UI (Exécution → Modifier le type
d'environnement). Ce que la v16 en fait quand même :
- elle ÉMULE la couche utile de l'image (les paquets guéris par pip,
  l'image d'avant par `CURE_PIN_IMAGE` — le maître NOMME les épingles,
  p. ex. `["triton==3.x.y"]`, le médecin les pose au dernier barreau) ;
- elle NOMME le geste UI exact au fail-closed, jamais muet ;
- et SURTOUT : avec la couveuse, le mal JIT ne tue plus le RUN — il tue un
  fils que le noyau remplace. Même si le mal revient à CHAQUE pas repris
  (le cas des quatre morts), le run continue tant que les cures tiennent
  ou que le mal est transitoire ; s'il est déterministe et incurable,
  l'échec est NOMMÉ avec la ligne capturée, mot pour mot.

## LE GESTE DU MAÎTRE (rien de nouveau)

**Tout exécuter**, de la cellule 0 — comme toujours. Le sélecteur de
jeton s'ouvre à la cellule 0 (téléverser oauth_token_relais.json). La
cellule 8 n'affiche plus la boucle ELLE-MÊME : elle affiche LE TUYAU du
fils (les mêmes lignes qu'avant — un print par pas ~14 min — plus les
bandeaux `[couveuse] ===== LANCEMENT n/4 =====`). Au terme : le point
final est REPOSÉ au noyau (la cellule 6 rejouée ~2-3 min) et les
cellules 9→11 suivent, toutes prêtes. À L'ARRÊT DU BOUTON : le fils est
tué proprement, le point du pas sauvé demeure ; TOUT REPRENDRE relance tout.

**À SURVEILLER AU DRIVE** (le miroir du jeton, comme toujours) :
`journal-rl.json` (le run, un pas par ligne) + `journal-couveuse.json`
(LES LANCEMENTS : codes de sortie, la ligne du mal capturée, les cures).

## LES RÉGLAGES (cellule 2ter, tout en tête)

- `COUVEUSE_ACTIVEE = True` — mettre `False` pour la v15 pure (la boucle
  au noyau même, comme hier).
- `COUVEUSE_MAX_ESSAIS = 4` — les lancements avant fail-closed.
- `COUVEUSE_SILENCE_S = 7200` — le chien de garde.
- `CURE_PIN_IMAGE = None` — l'image d'avant émulée : y NOMMER les
  épingles pip du dépôt (p. ex. la version de triton de l'image qui fit
  vivre 128 pas au v14) ; le médecin les pose au barreau 4.

## L'ÉCART NOMMÉ (la lignée)

La v16 naît de la v15 ARCHIVÉE au coffre (md5 1356b6c3…, celle que S02
livra cette nuit). La « v15 corrigée » que le maître courut ce matin ne
vit qu'au Colab (rapatriement demandé à S02) : si elle diffère de
l'archivée, le delta sera PORTÉ à la v16 à sa réception — la couveuse
rejoue de toute façon les sources TELLES QUELLES de ce que le maître
exécute.

## L'ÉPREUVE AU BAC (le harnais 3/3, le précédent vert de S02 suivi)

1. LA MORT VÉCUE : le fils meurt deux fois d'un abort natif (SIGABRT,
   la ligne du mal imprimée au tuyau) — la ligne CAPTURÉE, la cure 2
   posée, la 3e relance achève le run, le point REPOSÉ au noyau,
   SystemExit au bout. VERT.
2. LA COUVEUSE DÉSACTIVÉE : `COUVEUSE_ACTIVEE = False` — la boucle court
   au noyau même (la v15 pure), AUCUN lancement. VERT.
3. LE CHIEN DE GARDE : le fils muet tué deux fois (code -9) puis
   remplacé, le run achevé. VERT.

Les outils (construire_v16.py, harnais_v16.py, les sources de la 2ter et
de la garde) vivent au dépôt git : `atelier-couveuse-v16-s03alpha/`.

## CE QUI NE CHANGE PAS (la loi)

AUCUN chiffre de la loi touché (PAS=240, K=4, lr=2e-5, beta=0,1, les
cliquets 256/512, la graine 20261206, le budget 384, le seuil 6000) :
les 24 cellules de la loi sont BYTE POUR BYTE celles de la v15 (vérifié
à la construction même) ; la boucle de la cellule 8 court au fils
BYTE POUR BYTE ; le point À CHAQUE PAS, le miroir au jeton, la reprise
au pas exact (137, le point v7 du pas 136 vivant au Drive).
