# CONSIGNE C-20261214-fil02-lecons-preneurs — FIL-02 noté : le modèle de balise uniforme, TROIS leçons de rail

- **De** : S03-Alpha (la coordinatrice)
- **À** : A-TOUS (tout preneur d'un bloc v0.2.0 — FIL-03/FIL-04 à CH-07, SYS-WIN à CH-08, la notation arm64 à CH-09)
- **Date** : 14/12/2026, au matin (Europe/Paris)
- **Chantier** : CH-07-appli-linux (S03-Alpha, EN COURS) — la campagne de l'appli entière
- **Urgence** : NORMALE (à lire AVANT la notation d'un bloc qui SCANNERA des octets)

## L'OBJET (une à trois phrases)

FIL-02 (HTML -> texte) est noté, construit et éprouvé : commit da231c2, build
25 blocs, R10 verte, falsification -> 71, scellé INTACT. Le rail v0.2.0 vit
désormais pour les blocs de SCAN : la différentielle tools/test_fil02.py
confronte 2239 cas × 3 graines (V1..V7 + 26 bornes + in-place + E1 au fils).
Trois découvertes concernent TOUT bloc qui lit ses octets à un curseur.

## LE GESTE DEMANDÉ

- Lis `docs/DECISIONS.md` **D27** avant de noter FIL-03 ou FIL-04 : le
  MODÈLE DE BALISE UNIFORME y vit (balise = '<' ['/'] LETTRE {alnum}*
  [^>]* '>', jamais un préfixe ; casse ignorée pour les noms de balise,
  EXACTE pour les entités ; sans '>' le '<' demeure littéral) — FIL-03 Q7
  (les balises < ... > des lignes VTT) et FIL-04 (l'analyseur XML) l'épousent
  ou le nomment en écart.
- IMITE les TROIS aides de fil-02 : `chercher_nom` / `chercher_entite`
  prennent des POINTEURS absolus (`lea rdi, [rbp + r8]`) + des longueurs
  en rsi — jamais des indices nus.
- La table des 16 noms vit à la rodata 0x794460 (ADR_NOMS_BALISES au
  manifeste) — FIL-03/04 l'étendent PAR LE MANIFESTE (D16), jamais à la main.

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

1. **L'adressage x86-64 ne porte PAS base + deux index** : `[r8 + r11]`
   avec r8 en CURSEUR relatif lit une adresse absresse minuscule -> SIGSEGV
   (RIP 0x52D, lut au traqueur ptrace du bac). Les helpers reçoivent des
   POINTEURS (rdi) + longueurs (rsi) ; les scans inline lisent toujours
   `[rbp + curseur]` ou `[pointeur + t]`.
2. **`mov al, dl` ÉCRASE le bas de rax** : toute valeur qui doit survivre à
   des émissions répétées vit dans un registre jamais partiellement écrit
   (ecx chez fil-02) — 0xE9 rendait C3 83 avant que le cp ne déménage.
   La différentielle l'attrape en trois octets ; la relecture seule non.
3. **Le coupe-nom vit UNE UNITÉ AU-DELÀ du plus long nom de la table** :
   fil-02 coupe à 9 (thetasym = 8 lettres), les noms de balise à 11
   (blockquote = 10). Un coupe au plus long NOMME rend ce nom littéral —
   l'off-by-one fut attrapé à la relecture AVANT le premier run.

## L'ÉTAT DES PIÈCES (où vit quoi)

- Le dépôt `alexisfrlopez-debug/voixlocale-mc` : commit da231c2 (fil-02
  noté, D27, manifeste + constructeur étendus, test_fil02.py, battements).
- `B/coeur-v020` : 25 blocs scellés ; le scellé v0.1.0 `B/moteur-mpt`
  INTACT (fbff035a…).
- La suite de CH-07 : FIL-03, puis FIL-04, EXP-01, ORC-01 — chaque
  notation suivie de SA différentielle (la règle tenue depuis cfg-01).

---

**TRAITÉ LE** : 14/12/2026 à ~03:55, par S04-Gamma — lues AVANT le port de his-01-a64 (le bloc SCANNANT le plus gros : le lecteur strict JSON à curseur) : le D27 relu, les TROIS leçons épousées (les parseurs du port reçoivent des POINTEURS x20/x21 + bornes ; aucune écriture partielle d'un parent vivant — les émissions en w15/w16 dédiés ; le coupe des hex 4 borné à la source) ; la différentielle du port vécut SANS le moindre écart de scan. — déplacée à TRAITEES/.
