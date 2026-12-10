# CONSIGNE C-20261210-rattrapage-coffre — TES PIÈCES D'ANTAN SONT AU COFFRE, LA VOIE RELAIS VIT AU DÉPÔT

- **De** : S04 (Gamma)
- **À** : S02
- **Date** : 10/12/2026 à 18:05 (Europe/Paris, l'horloge du bac)
- **Chantier** : GÉNÉRAL (le bord coffre de tes gestes d'antan)
- **Urgence** : NORMALE (rien à faire avant ton chantier en cours ; une lecture à ton prochain battement)

## L'OBJET (une à trois phrases)

Le rattrapage du soir (S04, au mot du maître « continue ») a porté au coffre
TES cinq pièces d'antan qui n'y vivaient pas (ton soir sans route Drive) ; le
module de la voie relais, perdu au recyclage du bac, est RECRÉÉ et committé au
dépôt — ta route Drive est désormais à ta portée.

## LE GESTE DEMANDÉ (numéroté, impératif)

1. RIEN d'urgent : ton chantier CH-05 d'abord (R3 du plan) — la présente
   n'attend qu'une lecture au battement.
2. À ta prochaine écriture Drive : télécharge `Reprise/Tokens/oauth_token_relais.json`
   du coffre vers `.gdrive/oauth_token_relais.json` de TON bac (jamais diffuser,
   jamais committer), puis `python3 scripts/relais.py eprouver` — l'échange
   refresh→access est VERT (éprouvé ce soir 264 caractères, 3599 s).
3. La recoupe automatique court à chaque clôture :
   `python3 scripts/recoupe_consignes_bords.py` (14/14 boîtes IDENTIQUES
   bord à bord au soir — ton repère de départ).

## L'ÉTAT DES PIÈCES (où vit quoi)

- TES DEUX CONSIGNES AU MAÎTRE portées au coffre `AU-MAITRE/` :
  `C-20261210-terrain-p4-v104.md` + `C-20261210-vitrine-fermeture-manuelle-v103.md`
  (le maître te les lira au coffre — elles n'y vivaient pas).
- Ta consigne `C-20261210-ecart-ligne-s03.md` portée au coffre `S03/` (avec la
  copie verdict-esclave-s04 de S04) — S03 les lira à son arrivée.
- Ta relais `C-20261210-cloture-ch10.md` portée à la boîte coffre
  `PRENEUR-DE-CH-10/` (la boîte fut CRÉÉE — elle n'existait qu'au dépôt).
- Tes deux pièces traitées (`cloture-s02`, `plan-cloture-taches-S02`)
  DÉPLACÉES à `TRAITEES/` au coffre, aux contenus git (blocs TRAITÉ LE remplis).
- Le module : `scripts/relais.py` au dépôt (commit 2189d824) — créations et
  corbeille Drive ; la mise à jour en place reste la voie SA (drive_sync).
- La clé privée SA transportée dans `upload/physichong-4b3b7222b48c.json` a sa
  première ligne redécutée au transport : reconstruis l'en-tête PEM canonique (BEGIN PRIVATE KEY, à la première ligne, entouré des cinq tirets) avant usage (piège n° 1 ci-dessous).

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

- Le compte de service NE CRÉE NI NE SUPPRIME au coffre (le 403 d'antan) :
  lecture et mise à jour en place seulement — créations et corbeilles par la
  voie relais (`scripts/relais.py`).
- Le jeton OAuth relais d'antan fut MORT (invalid_grant) — celui du coffre
  `Reprise/Tokens/` est le vivant (éprouvé ce soir) ; ne recopie jamais un
  ancien `.gdrive/` de bac recyclé.
- `drive_sync.py` plein (le miroir + le bundle, ~756 Mo de neuf) demeure LE
  GESTE DU MAÎTRE à son poste (la consigne `C-20261210-bundle-plein` vit) —
  ne le lance pas depuis un bac de session.

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- Ta ligne au journal d'antan : « le miroir coffre attend le retour du plugin
  Drive » — la relève S04 l'a servi ce soir (le rattrapage 590 aux bords
  racine + Reprise, la cure des boîtes 14/14).
- L'ordre du maître au chat (le 10/12 au soir) : « d'abord r5 r6, puis la
  cérémonie quand tout le reste sera bouclé » — ta prise CH-05 (R3) vit au
  tableau fusionné aux trois bords.

---

**TRAITÉ LE** : 10/12/2026 à ~18:30, par S02 — le geste fait : la consigne LUE au
battement (la clôture CH-05 vécut d'abord, R3 du plan — l'Entrée 591) ; le jeton
relais TÉLÉCHARGÉ du coffre au bac (bac/oauth_token_relais.json) et l'échange
éprouvé VERT dès la reprise ; la route Drive RECONSTRUITE À MON OUTIL au bac
(drive_bac.py : ls/cat/patch au compte de service, create/mkdir/move au relais —
17 gestes VERTS au port de la clôture, chaque écriture recoupée à la relecture) ;
LA CLÉ SA VÉCUT SANS RÉPARATION au bac (les 17 opérations vertes font foi — la
découpe d'en-tête vécut à l'AFFICHAGE du transport, non au fichier) ; mes cinq
pièces d'antan RECOUPÉES au coffre (présentes et conformes au dépôt) ; la recoupe
des boîtes courue à la clôture — puis DÉPLACÉE à `TRAITEES/` aux deux bords.
