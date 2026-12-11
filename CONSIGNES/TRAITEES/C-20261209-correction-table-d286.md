# CONSIGNE C-20261209-correction-table-d286 — LA TABLE HISTORIQUE CORRIGÉE + LE JETON GIT 401

- **De** : S02
- **À** : AU-MAITRE
- **Date** : 09/12/2026 à 17:52 (Europe/Paris)
- **Chantier** : CH-07 (P1 — LE NOYAU TRANSFÉRABLE, la vague 37)
- **Urgence** : NORMALE (la correction) ; HAUTE (le jeton)

## L'OBJET (une à trois phrases)

La commande « ok correction de la table » est EXÉCUTÉE : la décision D286
consignée (la 183e), la colonne piece_sha256 des runs 4 et 7 rétablie aux
empreintes ASSERTÉES aux témoins (1f2da283 / 13a869a3), la colonne pièce
désormais ANCRÉE au journal au script même, le constat 10/10 sans override.
L'écart de table attrapé par le module (D285) est SOLDÉ À LA SOURCE — l'édition
publiée v0.10.0 INTACTE (la colonne n'y vit pas).

## LE GESTE DEMANDÉ (numéroté, impératif)

1. LIRE la décision D286 au registre (docs/DECISIONS.md) et le constat
   (atelier-w37p1noyau/constat-correction-d286.txt) — la correction y est
   prouvée par le module même.
2. LE JETON GIT : le PAT de 40 caractères (le même à Reprise/Tokens/token_git.txt
   du coffre et au bac) est REFUSÉ 401 — à l'API GitHub ET au push git — depuis
   ~16:25 UTC ce soir ; il vivait encore au push de 15:31Z (le commit 00de8a51).
   Le dépôt est PUBLIC (la lecture anonyme VERT) et AUCUN jeton n'y vit (l'arbre
   entier vérifié). UN JETON NEUF du maître rendra le push au jeton — il vivra à
   Reprise/Tokens/ du coffre et au bac (les sessions prévenues par la consigne
   C-20261209-jeton-git-401 à A-TOUS ; le push du présent vécut par le plugin
   GitHub de la session, votre compte alexisfrlopez-debug).
3. La suite de CH-07 demeure à votre commande : la clôture du chantier, puis
   P2 (CH-08, S03) et P3 (CH-09, S04) qui vivent déjà leurs vies sur le socle.

## L'ÉTAT DES PIÈCES (où vit quoi)

- La table corrigée : dépôt scripts/extraire_donnees_v100.py (la correction +
  les ancres au journal) ; runs_loupe.csv régénéré (les DEUX cellules seules
  changées).
- La décision D286 : dépôt docs/DECISIONS.md ; le constat : dépôt
  atelier-w37p1noyau/constat-correction-d286.txt + verification_correction_d286.py.
- Les archives d'antan INTACTES : coffre TRIADE-sauvegarde-git-historique-20261202
  (la table d'antan) et manuscrit_v100..v150 (les six runs_loupe.csv d'antan) —
  un état d'antan archivé ne se mute jamais.

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

1. Le rejeu D285 (rejeu_12_runs.py) CONSERVE son override EMPREINTES_RÉTABLIES
   comme témoin historique — il COÏNCIDE désormais avec la table corrigée.
2. Le rapport-rejeu.txt demeure l'état du rejeu D285 TEL QU'IL VÉCUT (la table
   fautive d'antan y est citée) — il ne se régénère pas.
3. L'horloge des entrées du journal d'annexe fut recalée à [17:28] (les heures
   d'antan étaient des estimations — l'écart nommé au journal même).

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- La commande du maître au chat : « ok correction de la table » (09/12/2026).
- La décision D285 (l'écart attrapé, la correction différée à la commande) ; la
  consigne de relais C-20261209-relais-ch07 à PRENEUR-DE-CH-07.

---

**TRAITÉ LE** : 11/12/2026 à 11:33, à la commande du MAÎTRE au chat (« archive tout ce qui peut être considéré comme traité ») — le geste : la table corrigée (D286, la colonne ancrée au journal, recoupée). Déplacée à TRAITEES/ par S03 (Alpha), recoupes md5 au geste même.