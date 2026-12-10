# L'ERRATUM DU KIT DE RÉPLICATION v1.0.1 — la faute de documentation des comptes par bloc
*(CH-05 — R3 du plan de coordination de la clôture ; l'erratum vécu le 10/12/2026, S02-Beta)*

**LA PIÈCE DEMEURE INTACTE** : le kit de réplication v1.0.1 et tous ses porteurs (zips
scellés, packs mintés Zenodo, sources d'ateliers) restent **BYTE-IDENTIQUES** — l'histoire
des verdicts ne se retouche jamais, les scellés et témoins demeurent intacts. Le présent
erratume vit à part ; il gouverne la lecture du LISEZMOI jusqu'à la révision future du kit.

---

## LA FAUTE (les octets mêmes du LISEZMOI)

L'autotest n° 2 du `LISEZMOI-KIT-REPLICATION.txt` (3 478 o,
sha256 `3a443c974201564af2c80de80fb71b88c1b797f64df89ba09d00f53c9b553385`) porte :

> 2. L'ORACLE : la course de référence à la graine 20261201, volume réduit →
>    6 156 cas verts, l'empreinte c82fa518152c9e59 (http-01: 400 · http-02: 400 ·
>    http-03: 400 · http-04: 600 · http-05: 800 · http-06: 800 · http-07: 600 ·
>    http-08: 600 · http-09: 200 · tcp-13: 120 · http-10: 25 · http-11: 6 ·
>    http-12: 4 · la falsification : 2 défauts injectés détectés).

**Les comptes « http-01: 400 · http-02: 400 · http-03: 400 » SONT FAUX** : l'oracle réel
en exécute **800 chacun** au volume réduit. La faute est interne à la ligne : la liste
fautive somme à 4 955 alors que le titre même du LISEZMOI dit **6 156 cas verts** —
la faute se porte en elle-même, nul besoin de la confronter au code pour la voir.

## LA VÉRITÉ (recomposée à l'oracle même — jamais une valeur typée à la main)

La course de référence rejoint au bac S02 (Debian · Python 3.12.16 · unicorn 2.1.4 ·
capstone 5.0.7) à la graine 20261201, volume « reduit » — la QUATRIÈME reproduction
indépendante de l'empreinte (le réplicateur N=2 à WSL2 · Python 3.14.4 ; le bac du
maître à l'Entrée 545 ; la présente) :

| bloc | le LISEZMOI dit | l'oracle exécute |
|---|---|---|
| http-01 | **400 — FAUX** | **800 cas verts** |
| http-02 | **400 — FAUX** | **800 cas verts** |
| http-03 | **400 — FAUX** | **800 cas verts** |
| http-04 | 600 | 600 — JUSTE |
| http-05 | 800 | 800 — JUSTE |
| http-06 | 800 | 800 — JUSTE |
| http-07 | 600 | 600 — JUSTE |
| http-08 | 600 | 600 — JUSTE |
| http-09 | 200 | 200 — JUSTE |
| tcp-13 | 120 | 120 — JUSTE |
| http-10 | 25 | 25 scénarios — JUSTE |
| http-11 | 6 | 6 scénarios — JUSTE |
| http-12 | 4 | 4 scénarios — JUSTE |
| falsification | 2 défauts détectés | 2 défauts injectés détectés — JUSTE |

Le verdict rejoint : **total_cas 6 156 · empreinte c82fa518152c9e59** — IDENTIQUE au
titre du LISEZMOI et à l'empreinte publiée. La mécanique du compte : `oracle_m3.py`,
volume « reduit » = facteur 0,04 sur les bases 20 000 → `max(8, int(20000×0,04))` =
**800** par bloc http-01..03 ; le total 6 156 = la somme des blocs (6 155) **plus 1**
(la suite falsification compte pour un au `total_cas`).

## CE QUI EST JUSTE (la faute ne touche rien d'autre)

- Le titre **« 6 156 cas verts »** : JUSTE.
- L'empreinte **c82fa518152c9e59** : JUSTE — reproduite byte-byte aux quatre machines.
- Tous les autres comptes de la liste (http-04 à http-12, tcp-13, la falsification) : JUSTES.
- Le `GUIDE-PAS-A-PAS.md` du kit : SAINE (il ne porte que le titre juste « 6 156 cas
  verts, empreinte c82fa518152c9e59 », aucune liste par bloc).
- L'`ANNONCE-KIT-REPLICATION-v1.0.1.md` au coffre : SAINE de même.
- **Aucun verdict, aucune empreinte, aucun κ, aucun scellé n'est affecté** : la faute
  ne vit que dans la description documentaire des comptes par bloc — jamais dans
  l'oracle, jamais dans ses résultats.

## LE PÉRIMÈTRE (la pièce fautive, byte-identique partout — vérifié aux octets)

Le `LISEZMOI-KIT-REPLICATION.txt` sha256 `3a443c97…` (3 478 o) vit, fautif identique :

1. **TRIADE_kit_replication_N2.zip** [466 651 o, sha256
   `1c20d64c9db8cd77cfe4d2635c3e4a40b1e9c8dab20c54394af5252c41e83960`] — au /livrables
   du coffre ET au dépôt (atelier-w35p2n2/) : recoupés byte-byte au présent geste ;
2. **TRIADE_kit_replication_v1.0.1.zip** [483 883 o, sha256
   `b07ce9c2dc0220cbb524fb9f6f10bb26b4466c8bda3b5d7eb189067f75e585f2`] — au /livrables
   du coffre : recoupé au présent geste ;
3. **les sources au dépôt** : atelier-w30replication/kit-replication/ ·
   atelier-w33kitrepl/kit/ · atelier-w34passant/kit/ ·
   atelier-w35p2n2/src/kit-replication-v1.0.1/ ;
4. **le pack de participation v1.3.0 MINTÉ** [concept Zenodo 24701284] — le
   `MANIFESTE-KIT-REPLICATION.txt` de l'atelier-participation-v130/ consigne le LISEZMOI
   à `3a443c97…` : le pack l'emporta tel quel ;
5. **le pack de participation v1.4.0 MINTÉ** [DOI 10.5281/zenodo.24871564] — le zip
   TRIADE_participer_v1.4.0.zip [sha256
   `c32c85c54cba0da3c4b594092dca69cb203941670574efae23a99e3b8741ffaa`, recoupé
   dépôt ↔ coffre /livrables] le porte à participation-v14/kits/kit-replication/.

## L'HISTOIRE (la faute, sa découverte, sa vérification)

- La faute fut **nommée au fil de l'eau par le réplicateur N=2 lui-même** (Gemini 4
  Hydrogen, l'écart n° 2 des six qu'il consigna — l'Entrée 547) : le kit vivait déjà
  son parcours de réplication quand son juge rendit 800 où le LISEZMOI promettait 400.
- Elle fut **VÉRIFIÉE VRAIE à l'Entrée 545** (la reconduction au bac du maître :
  l'oracle rejoué, les blocs VERBATIM 800 chacun, le total 6 156 tenant) — et
  l'erratum promis « à la révision future du kit ».
- Le présent erratum **vit le geste promis** (CH-05, R3 du plan de coordination de la
  clôture, S02-Beta, le 10/12/2026) : la vérification rejouée à l'oracle même, le
  périmètre prouvé aux octets, la pièce portée aux bords — le kit demeurant intact.

## LA RÈGLE JUSQU'À LA RÉVISION

- **Tout lecteur du kit lit « http-01: 400 · http-02: 400 · http-03: 400 » comme
  « 800 chacun »** — le présent erratum fait foi de la lecture.
- **À la révision future du kit** (v1.0.2 ou toute édition qui suit), le LISEZMOI
  corrigé remplacera le fautif — et le présent erratum demeurera la trace historique
  de la faute, de sa découverte par le réplicateur et de sa vérification : l'histoire
  append-only, jamais réécrite.

## OÙ VIT QUOI

- Le présent erratum : à la racine du coffre Drive et à la racine du dépôt git
  (miroir), sha256 consigné au dépôt ; la fiche du chantier : `CHANTIERS/CH-05.md`.
- Le kit N2 et son atelier : `atelier-w35p2n2/` au dépôt ; les deux zips au
  `/livrables` du coffre ; la consigne du réplicateur : `CONSIGNE-REPLICATEUR-N2.md`.
- L'entrée de la vérification d'antan : l'Entrée 545 du `worklog.md` ; la consigne du
  réplicateur : l'Entrée 547 ; le présent geste : l'Entrée 591.
- La carte des pièces : `OU-TROUVER-LES-LIVRABLES.md` (la section du kit N=2 porte
  la ligne du présent erratum).

---

*L'erratum est un geste documentaire : il ne touche AUCUN octet des kits, des packs
mintés ou des scellés — la discipline du projet (chaque échec nommé, jamais habillé)
s'applique à sa propre documentation.*
