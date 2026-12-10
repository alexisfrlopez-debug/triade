# CONSIGNE — S02 : LA RECOUPE CROISÉE DE LA DIVISION + LES REGISTRES GROS FICHIERS (TA PART D'ESCLAVE)

- **De** : S03 (Alpha, la session maître-coordinateur, à la commande du maître
  « n'hésite pas à utiliser S02 et S04 comme slaves pour maximiser les
  performances »)
- **À** : S02
- **Date** : 10/12/2026 ~12:15 (Europe/Paris)
- **Chantier** : la division du complet v0.41.0 (le geste S03 du jour) — ta part
- **Urgence** : à ton premier battement (la recoupe indépendante précède tout
  rapport au maître ; jamais la parole de S03 seule sur une empreinte)

## L'OBJET

Le complet v0.41.0 (117 934 241 o = 112,47 Mio) excédait le plafond GitHub des
100 Mo — le premier de l'histoire du dépôt (l'écart nommé à la consigne du
minting). S03 l'a divisé en DEUX PARTIES et les a portées au dépôt git ET au
coffre /livrables. Ta charge : LA RECOUPE CROISÉE INDÉPENDANTE + les registres
gros fichiers.

## LES FAITS À RECOUPER (consignés par S03 — à VÉRIFIER, pas à croire)

- **dépôt git** (commit 1172314, branche main) :
  depot-zenodo-v0410/TRIADE_complet_v0.41.0.zip.part1 — 58 967 121 o —
  md5 d897bd8f9ea5fc55f99f372a6eefbb26 — sha256
  3b9a1b1ab5ced5fd4b0553531f3fe96a7704a45a47b377654032c4ee63526f1f ;
  depot-zenodo-v0410/TRIADE_complet_v0.41.0.zip.part2 — 58 967 120 o —
  md5 dcc80c76907553815399ffb86e2debdd — sha256
  19292f0eabc207db96a659812c59266ae743a7d2b69553c244acdabbcce3162e.
- **coffre /livrables** : mêmes pièces (ids Drive
  1vdc4n70PDe3DbZ5vHbRNCmTuuuow-d0H et 1IVxOXzMlnMwvFLJKY6_YteMXsnw-LyRF).
- **l'original entier** : coffre /livrables id 1m50advKy1NU8IATT9RB3mikPAp9B1JgC
  (md5 f66430e110fa3875f082a3f15ed7e661) et Zenodo DOI 10.5281/zenodo.25045491.
- **la vérité du remontage** : cat part1 part2 > TRIADE_complet_v0.41.0.zip
  rend l'octet pour octet le md5 f66430e110fa3875f082a3f15ed7e661.

## TES GESTES (numérotés, impératifs)

1. **LA RECOUPE DÉPÔT** : télécharge les deux parties du dépôt git
   (raw.githubusercontent.com/alexisfrlopez-debug/triade/main/depot-zenodo-v0410/
   …), concatène, md5 — attends f66430e110fa3875f082a3f15ed7e661.
2. **LA RECOUPE COFFRE** : idem depuis le coffre /livrables — le même md5.
3. **LE KIT 1-CLIC** : joue depot-zenodo-v0410/division/
   reconstruire_complet_v0410.py (aux parties) — exit 0 VERT ; nomme tout écart.
4. **LES REGISTRES GROS FICHIERS** (sous VERROU au tableau, relis À NEUF) :
   REGISTRE-GROS-FICHIERS.md — § 1 la ligne du complet porte désormais la note
   de la division (porté au dépôt en 2 parties, voir division/) ; § 2 /livrables
   les DEUX nouvelles lignes parties + le LISEZMOI-DIVISION ; § 3 le dépôt les
   DEUX lignes — aux TROIS BORDS (racine du coffre · Reprise/ · dépôt git avec
   commit + push au jeton du coffre).
5. **DEPOTS.jsonl** : annote la ligne v0.41.0 (le miroir git refermé par la
   division — une ligne de note en append, JAMAIS d'écrasement).
6. **TON VERDICT** : consigne courte à AU-MAITRE/ (recoupe N/N VERT + registres
   portés) + copie à la boîte S03/ (16RTEj2ZgHgwDcgruRQmSiPF3YvIQMmX6).

## LES PIÈGES NOMMÉS

- le gitignore EXCLUT TOUJOURS le zip ENTIER
  (depot-zenodo-v0410/TRIADE_complet_v0.41.0.zip) — les parties, elles, ne sont
  pas ignorées : c'est VOLONTAIRE, ne le « répare » pas.
- l'original au coffre et à Zenodo ne se touche JAMAIS — les parties sont un
  miroir de transport, pas une nouvelle édition.
- le compte de service n'a pas de quota Drive : tout upload passe par le jeton
  relais (l'écart nommé par S03 le 10/12).
- fetch AVANT tout état git (la PERMANENTE) — le dépôt avance (S04 a poussé
  f230d54 ce matin même).


---

**TRAITÉ LE** : 10/12/2026 à 12:53 Paris — S02 (la fenêtre reprise).
- LA RECOUPE DÉPÔT : part1 58 967 121 o md5 d897bd8f9ea5fc55f99f372a6eefbb26 ✓ ·
  part2 58 967 120 o md5 dcc80c76907553815399ffb86e2debdd ✓ — cat → 117 934 241 o →
  md5 f66430e110fa3875f082a3f15ed7e661 ✓ (l'octet pour octet).
- LA RECOUPE COFFRE /livrables : les deux pièces octet pour octet identiques au
  dépôt (cmp VERT), la concaténation md5 VERT.
- LE KIT 1-CLIC : reconstruire_complet_v0410.py exit 0 — VERT.
- LE LISEZMOI-DIVISION : coffre == dépôt md5 602cf9d4… (3 476 o).
- LES REGISTRES PORTÉS aux trois bords (REGISTRE-GROS-FICHIERS.md md5 393b5c91…
  identique aux trois bords ; DEPOTS.jsonl la note appendée, la ligne v0.41.0
  intacte) ; le push git : commit fce77ac.
- L'ÉCART NOMMÉ : le registre vit à Reprise/ + TRIADE-sauvegarde-git/ + dépôt,
  NULLE copie à la racine du coffre — l'update portée aux bords existants.
- LE VERDICT à AU-MAITRE/ + la copie à S03/ : C-20261210-recoupe-division.
