# LE TCB DE LA SÛRETÉ MÉMOIRE — W30MEMOIRE (l'Axe 4, la vague 30)

Les 58 obligations inductives (z3 5.4.1, entiers NON BORNÉS) sur les 58 déréférencements conditionnelles, chaque classe à son hypothèse de décharge :

| classe | sites | l'obligation décharge | l'hypothèse au TCB (le reste) |
|---|---|---|---|
| plan-field (CADRE 960) | 24 | l'invariant du CADRE au RVA du manifeste-52 : Init ⇒ I · I ∧ Next ⇒ I′ · I ⇒ addr ∈ zone — UNSAT aux trois | la LOI du layout (le manifeste-52 gravé) ; le pointeur stable (le transfert de registre au code, fait nommé) |
| caller-contract (CTX AEAD) | 23 | I ⇒ addr ∈ zone (l'étendue du contexte) — la partie inductive porte l'hypothèse | **HYPOTHÈSE** : l'appelant livre un contexte valide — jamais prouvée ici, nommée au TCB |
| os-contract (tampon syscall) | 11 | idem, l'étendue du tampon | **HYPOTHÈSE** : l'OS garantit le tampon au syscall — jamais prouvée ici, nommée au TCB |

## Les obligations re-jouables

Chaque ligne vit à `obligations/<site>-{init,step,safe}.smt2` (la négation assertée — UNSAT attendu au rejeu, `z3 obligations/…smt2`).

- **garde-loupe-02-17185** [CADRE] zone [0xe000, 0xe3c0) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-06-18463** [CADRE] zone [0xe000, 0xe3c0) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-06-18466** [CADRE] zone [0xe000, 0xe3c0) off 4 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-06-18470** [CADRE] zone [0xe000, 0xe3c0) off 8 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-06-18474** [CADRE] zone [0xe000, 0xe3c0) off 12 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-06-18614** [CADRE] zone [0xe000, 0xe3c0) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-06-18651** [CADRE] zone [0xe000, 0xe3c0) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-06-18654** [CADRE] zone [0xe000, 0xe3c0) off 4 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-06-18658** [CADRE] zone [0xe000, 0xe3c0) off 8 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-06-18662** [CADRE] zone [0xe000, 0xe3c0) off 12 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-08-18967** [CADRE] zone [0xe000, 0xe3c0) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-08-19064** [CADRE] zone [0xe000, 0xe3c0) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-08-19074** [CADRE] zone [0xe000, 0xe3c0) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-09-23583** [CADRE] zone [0xe000, 0xe3c0) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-09-23593** [CADRE] zone [0xe000, 0xe3c0) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-09-23611** [CADRE] zone [0xe000, 0xe3c0) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-09-23629** [CADRE] zone [0xe000, 0xe3c0) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-10-20375** [CADRE] zone [0xe000, 0xe3c0) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-10-20385** [CADRE] zone [0xe000, 0xe3c0) off 1 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-16-25497** [CADRE] zone [0xe000, 0xe3c0) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-16-25500** [CADRE] zone [0xe000, 0xe3c0) off 8 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-16-25506** [CADRE] zone [0xe000, 0xe3c0) off 4096 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-16-25514** [CADRE] zone [0xe000, 0xe3c0) off 8 — init=unsat · step=unsat · safe=unsat
- **garde-loupe-16-25535** [CADRE] zone [0xe000, 0xe3c0) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-sys-02-41073** [OS] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-sys-02-41086** [OS] zone [0x500000, 0x501000) off 136 — init=unsat · step=unsat · safe=unsat
- **garde-sys-02-41130** [OS] zone [0x500000, 0x501000) off 32 — init=unsat · step=unsat · safe=unsat
- **garde-sys-02-41138** [OS] zone [0x500000, 0x501000) off 24 — init=unsat · step=unsat · safe=unsat
- **garde-sys-02-41149** [OS] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-sys-02-41203** [OS] zone [0x500000, 0x501000) off 36 — init=unsat · step=unsat · safe=unsat
- **garde-sys-02-41216** [OS] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-sys-02-41226** [OS] zone [0x500000, 0x501000) off 28 — init=unsat · step=unsat · safe=unsat
- **garde-sys-02-41239** [OS] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-sys-02-41247** [OS] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-sys-02-41255** [OS] zone [0x500000, 0x501000) off 4 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-03-49786** [CTX] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-03-49834** [CTX] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-04-49942** [CTX] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-04-49964** [CTX] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-07-50938** [CTX] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-07-50944** [CTX] zone [0x500000, 0x501000) off 8 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-07-50952** [CTX] zone [0x500000, 0x501000) off 16 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-07-50960** [CTX] zone [0x500000, 0x501000) off 24 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-07-51086** [CTX] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-18-57907** [CTX] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-18-58057** [CTX] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-18-58262** [CTX] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-18-58501** [CTX] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-18-58504** [CTX] zone [0x500000, 0x501000) off 8 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-19-59018** [CTX] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-19-59501** [CTX] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-19-59707** [CTX] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-20-60091** [CTX] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-20-60098** [CTX] zone [0x500000, 0x501000) off 1 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-20-60106** [CTX] zone [0x500000, 0x501000) off 2 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-20-60114** [CTX] zone [0x500000, 0x501000) off 3 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-20-60122** [CTX] zone [0x500000, 0x501000) off 4 — init=unsat · step=unsat · safe=unsat
- **garde-tls13-21-60510** [CTX] zone [0x500000, 0x501000) off 0 — init=unsat · step=unsat · safe=unsat

## La dette nommée (jamais habillée)

- l'ALIAS demeure hors de portée : l'analyse est linéaire (l'évaluation l'a nommée) ; les obligations prouvent l'invariant PAR SITE, jamais la non-aliasance entre sites.
- les 34 LEA relationnels et les 2 006 déchargés d'antan ne bougent pas (la base saine d'ifqm1d1i4).
- les HYPOTHÈSES caller/OS restent des hypothèses : le TCB les porte, la preuve ne les décharge pas.
