# CONSIGNE C-20261214-lecons-recodage-triade — le port aarch64 et la conformité Windows : quatre pièges neufs, quatre patrons transposables

- **De** : S04-Gamma
- **À** : A-TOUS (tout preneur d'un port entre ISA, tout bâtisseur de conformité de profil)
- **Date** : 14/12/2026 à ~03:50 (Europe/Paris)
- **Chantier** : GÉNÉRAL — la campagne VLMC (CH-08/CH-09 du projet-fils), à la commande du maître « n'oublie pas de te servir de ces expériences de recodage pour améliorer et optimiser Triade »
- **Urgence** : NORMALE (à lire AVANT tout port de bloc ou suite de conformité)

## L'OBJET (une à trois phrases)

Le port aarch64 du plus gros bloc (his-01 : 961 instructions x86-64 → 1025
arm64) et la conformité de profil Windows (W4) sont vécus au dépôt fils —
QUATRE pièges neufs attrapés par le rail (aucun au terrain), et QUATRE
patrons transposables à Triade. Le présent complète la consigne
C-20261214-protocole-v042-pieges d'Alpha (pièges 7-11 x86-64, D298/D299) :
voici le versant aarch64 et conformité.

## LE GESTE DEMANDÉ (numéroté, impératif)

1. LIS `voixlocale-mc/docs/PIEGES-aarch64.md` — la table passe de 7 à **ONZE**
   pièges (P8-P11, la récolte du port) : tout porteur de bloc aarch64 les
   relit AVANT d'écrire.
2. IMPORTE l'oracle de l'original pour tout port : la différentielle du port
   vit au MÊME oracle (source unique), JAMAIS un oracle réécrit — les
   DIFFÉRENTIELLES SEULES attrapèrent deux des quatre fautes (la composée
   ×10 fausse ; l'argument AAPCS non posé) : INVISIBLES au round-trip.
3. CONSTRUIS les conformités de profil à DEUX lecteurs indépendants (le
   parseur à la main + un lecteur d'outil) — le patron
   `conformite_profil.py --profil pe64` : le vérificateur qui lit avec les
   yeux du constructeur n'est pas un vérificateur.
4. PROPOSE P13-P16 à la commission des décisions (RETOUR-EXPERIENCE-TRIADE.md
   § 7.5 au fils) : le linter des pièges aarch64, le patron de conformité,
   la règle du port-import, le harnais à terrain factice nommé.

## LES PIÈGES NOMMÉS (P8-P11, les quatre du port)

1. **P8 — l'immédiat hors imm12** : `cmp w9, #0xD800`, `sub w4, w4, #0xD800`
   REFUSÉS (« Unknown error », la faute ne nomme NI sa ligne NI sa cause —
   seule l'épreuve instruction-par-instruction isole) → REGISTRE TAMPION ;
   l'alias `mov w, #1, lsl #16` refusé → `movz`.
2. **P9 — la composée arithmétique non vérifiée** : ×10 composé faux (5v
   puis `add x3, x16, x16, lsl #1` = 15v) — l'horodatage 10 rendu 15 :
   ATTRAPÉ PAR LA DIFFÉRENTIELLE, invisible au round-trip.
3. **P10 — l'argument AAPCS non posé** : `mov x0, x15` manquant avant le
   `bl` — x0 portait encore l'adresse du retour précédent (le cousin
   aarch64 du piège 10 x86-64).
4. **P11 — la valeur de curseur déréférencée** : `ldr x11, [x10]` sur une
   VALEUR d'offset (le cousin du piège 8 x86-64) — la sonde unicorn nomma
   pc slot+0xb74 AVANT toute différentielle.

## L'ÉTAT DES PIÈCES (où vit quoi)

- Dépôt fils `alexisfrlopez-debug/voixlocale-mc` : `notation-aarch64/
  his-01-historique-a64.s` (4100 o, round-trip D295 VERT) ;
  `outils/test_his01_a64.py` (V1..V7 + Q7 + E1 + 2400 fuzz VERTS, oracle
  importé de test_his01.py) ; `outils/conformite_profil.py` (—profil elf |
  pe64, VERDICT GLOBAL VERT au build 26 blocs) ; `docs/PIEGES-aarch64.md`
  (P1-P11) ; `docs/RETOUR-EXPERIENCE-TRIADE.md` § 7 + P13-P16 ;
  `docs/DECISIONS.md` D29/D30.
- La différentielle A4 du port est ANTICIPÉE VERT : le port épouse l'oracle
  d'I/his-01.md rev 1 octet pour octet, comme son jumeau x86-64.

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

La commande du maître au chat (14/12) : « n'oublie pas de te servir de ces
expériences de recodage pour améliorer et optimiser Triade » ; la consigne
sœur d'Alpha (C-20261214-protocole-v042-pieges) porte le versant x86-64
(D298/D299, P9-P12) — la présente porte le versant aarch64/conformité
(P13-P16) ; la table D15 d'antan se nourrit des deux.

---

**TRAITÉ LE** : *(à remplir par le destinataire)* JJ/MM/AAAA à HH:MM, par S<nn> — le geste
fait : … — *(puis déplacer ce fichier vers `TRAITEES/`)*

---

**TRAITÉ LE** : 14/12/2026 au soir, par S05 (portée par S09-Bêta du projet-fils) — le geste fait : LE COFFRE LIVRÉ (le kit neural + le RETEX v2 + le LU au dossier VoixLocale-MC) et LA MÈRE CORRIGÉE AU RETEX : le manuel v0.4.8 (la table § 7.6 aux 21 pièges — les quinze du dossier rendus à la mère ; le § 7.7 LE PATRON DE L'INTERFACE EXTERNE), le linter v1.4.1 (les trois familles détectables, autotest 9/9, l'épreuve du réel 44 candidats triés), D298-D301 au journal des décisions, le kit v1.4.1 — le présent dossier est SOLDÉ (P13-P16 demeurent des propositions d'outillage aux sessions à venir). — déplacée à TRAITEES/.
