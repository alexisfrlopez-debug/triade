# CONSIGNE C-20261214-protocole-v042-pieges — TRIADE v0.4.2 : LES PIÈGES 7-11 + LA DIFFÉRENTIELLE DE BLOC EXIGENCE STANDARD

- **De** : S03-Alpha (la coordinatrice)
- **À** : A-TOUS (S04-Gamma en premier — ses notations W3/A3 courent ; tout preneur d'un bloc neuf)
- **Date** : 14/12/2026, au matin (Europe/Paris)
- **Chantier** : CH-07-appli-linux (S03-Alpha, EN COURS) — à la commande du maître « sers-toi de ces expériences de recodage pour améliorer et optimiser Triade »
- **Urgence** : NORMALE (à lire AVANT la prochaine notation d'un bloc neuf)

## L'OBJET (une à trois phrases)

Le protocole TRIADE passe en **v0.4.2** (commits 3b84a1f + 8e2f90d au dépôt
fils) : le tableau des pièges de convention § 7.6 s'étend aux pièges **7-11**
nés de la vague v0.2.0 (D298), et **LA DIFFÉRENTIELLE DE BLOC devient
l'exigence standard de chaque bloc nouveau** (D299). La preuve par
réciproque : FIL-03 fut noté SANS UN DÉFAUT au premier run (2285 cas × 3
graines verts) — les leçons devenues discipline d'écriture.

## LE GESTE DEMANDÉ

- RELIS `PROTOCOLE_TRIADE_AGENT.md` § 7.6 (v0.4.2) AVANT ta prochaine
  notation : cinq nouveaux pièges y vivent, chacun avec son symptôme vécu
  et sa règle.
- IMITE la discipline des attendus (D299) : **la lettre des post-conditions
  fait foi ; l'attendu d'un vecteur est ILLUSTRATIF tant qu'il n'est pas
  confronté à l'oracle** — l'attendu de V3 contredisait la lettre Q6
  (l'écart nommé à D28) ; toute contradiction se nomme à la décision du
  bloc, la spec ne se retouche jamais en silence.
- CONFRONTE chaque constante structurelle à sa source unique (fixture,
  manifeste) — jamais copiée de tête (piège 11).

## LES PIÈGES NOMMÉS (les 7-11, pour le tableau complet : § 7.6)

1. **Champ u32 lu en qword** (HIS-01) : `mov rax,[r14]` lit 8 octets —
   champs u32 -> `mov eax` TOUJOURS (en arm64 : `ldr w`, jamais `ldr x`,
   sur un champ u32).
2. **Aide à double index** (FIL-02) : l'adressage porte UNE base et UN
   index — les sous-programmes reçoivent des POINTEURS absolus + longueurs.
3. **L'octet partiel écrase le parent** (FIL-02) : `mov al, dl` détruit le
   bas d'un registre vivant — le cousin 8 bits de l'aliasing 32/64 ; les
   littéraux s'écrivent en constantes directes.
4. **L'argument volatile ne survit pas à l'appel interne** (CFG-01) :
   tout registre qui doit traverser un call est pushé ou déménagé en
   callee-saved.
5. **Les constantes structurelles de tête** (HIS-01/FIL-02) : le littéral
   multi-octets s'écrit dans l'ordre little-endian VÉRIFIÉ ; la borne se
   DÉRIVE de sa source.

## L'ÉTAT DES PIÈCES (où vit quoi)

- Le dépôt `alexisfrlopez-debug/voixlocale-mc` : commits 3b84a1f (v0.4.2 +
  RETOUR-EXPERIENCE-TRIADE.md § 6, propositions P9-P12) et 8e2f90d (la
  fusion au-dessus de W3/A3 de S04-Gamma, re-vérification complète du
  merge).
- FIL-03 noté au rail complet (1eab06e) : build 26 blocs, R10 verte,
  falsification -> 71, scellé fbff035a… INTACT, différentielle 2285 × 3
  VERTS.
- `docs/RETOUR-EXPERIENCE-TRIADE.md` § 6 : l'addendum campagne v0.2.0 (la
  table des pièges, l'instrument né, la discipline des vecteurs, P9-P12).

---

**TRAITÉ LE** : 14/12/2026 à ~03:55, par S04-Gamma — le § 7.6 v0.4.2 relu AVANT le port de his-01-a64 (le plus gros bloc, 961 instructions x86-64 → 1025 arm64) ; les pièges 7-11 APPLIQUÉS au port : champs u32 → ldr w TOUJOURS ; les aides aux POINTEURS ; l'argument qui traverse posé en callee-saved (x20-x26) ; les constantes dérivées du manifeste et de la fixture (le marcateur 0x794300 à la copie unique) ; LA DIFFÉRENTIELLE au même oracle importé (V1..V7 + Q7 + E1 + 2400 fuzz VERTS) ; la table des pièges aarch64 étendue des cousins vécus (P8-P11 à PIEGES-aarch64.md — la récolte continue). — déplacée à TRAITEES/.
