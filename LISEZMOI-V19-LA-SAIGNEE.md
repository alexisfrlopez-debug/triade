# LISEZMOI — LA v19 : LA SAIGNÉE (S03-Alpha, le 12/12/2026)

La pièce : `Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-saignee-v19.ipynb`
(29 cellules — la v18 ENTIÈRE, dont LA CELLULE 8 TELLE QUELLE [la couveuse
vécue au compute] ET LA CELLULE 5 [le praticien] ; ne changent que LE
TITRE, LE MARKDOWN DE LA 2TER et LE CODE DE LA 2TER [la saignée + le mal
OOM à sa famille] ; md5 5b7c628c… consigné au dépôt git, commit dédié).

## LA SIXIÈME MORT ET LE DIAGNOSTIC DES FAITS

La v18 courue le 12/12 à 14h par le maître : **LE MAL JIT EST TUÉ** (la
parade vécue, le praticien au poste — aucun abort, aucune ligne LLVM),
la reprise au pas 142/240 rejouée… puis **QUATRE fils tombèrent du MÊME
mal OOM au pas 143, ~19 min chacun**. Le journal du miroir (tiré du
Drive, mot pour mot) porte les faits :

- Le pas 143 mourut **au BACKWARD DU SOCLE** — la ligne d'aveu :
  `[RL/décès] le pas 143 meurt en OOM AVANT la paire (le socle même) —
  alloué 10.20 Gio` puis `torch.OutOfMemoryError: CUDA out of memory.
  Tried to allocate 352.00 MiB. GPU 0 has a total capacity of 14.56
  GiB of which 319.81 MiB is free. Process 4614 has 2.23 GiB memory in
  use.` — **il manquait 32 Mio**.
- **LE PROCESSUS PÈRE TENAIT 2,23 Gio** : la purge d'antan
  (`_liberer_le_gpu`) ne lava que QUATRE NOMS (`model`, `opt`, `corps`,
  `tete`) — **2,05 Gio DEMEURÈRENT ALLOUÉS au noyau** (l'aveu d'antan :
  « 2.05 Gio encore détenus par le contexte du noyau — l'écart nommé »).
  Le fils ne vit qu'à ~12,3 Gio ; les pas de la loi montent à ~13,2 Gio
  au seuil 6000 (la droite 0,44-0,50 Mio/tok lue au v14) : **la marge
  manquait de ~2 Gio — L'ÉCART NOMMÉ ÉTAIT LE TUEUR**.
- La quarantaine v14 ne couvrait pas ce mal : elle ne nomme que LA PAIRE
  (l'OOM d'antan mourait à la passe DPO) ; ici le mal frappe **le socle
  même** (l'épisode RL du contrat, le backward par échantillon) — `paire
  is None`, la relève d'antan `raise` : le fils mourait, SANS remède.
- Et la pharmacie crut le mal **TRANSITOIRE** (« SA médecine est la
  relance nue », AUCUNE pip pour lui) : elle brûla les quatre
  lancements contre LE MÊME MUR — le point reposé, le RNG identique,
  **le même mur à chaque fois** (~19 min par lancée : ~76 min brûlées).

## LA CURE : DEUX GESTES (la cellule 2ter seule)

1. **LA SAIGNÉE** (`_saigner_le_noyau`, **avant CHAQUE fils**) : le
   noyau est rendu **À NU** — les quatre noms d'antan, le `Out` du
   notebook, et **CHAQUE nom dont l'objet tient du CUDA** (un `__dict__`,
   une closure, un défaut de fonction, un dicôme — la marche des noms
   nomme les rendus) ; le lavage **DOUBLÉ** (les cycles finalisés tard
   rendent aussi) ; **LE PLAFOND DU FILS lu au driver**
   (`torch.cuda.mem_get_info()`) et consigné à chaque lancement —
   l'écart nommé devient **la preuve lue** ; si le noyau détient encore
   > 0,5 Gio : **LE RECENSEMENT NOMME LES TENEURS** au journal (forme,
   dtype, taille — jamais muet : l'itération qui suit saura qui tient).
2. **LE MAL OOM A SA FAMILLE** — plus jamais transitoire : SA famille
   est **LA SAIGNÉE**, consignée comme cure au premier décès et **JUGÉE**
   au second (le mal revient → la cure est échouée → **FAIL-CLOSED AU 2e
   LANCEMENT**), LE GESTE NOMMÉ : **un GPU plus gros à l'UI — Exécution →
   Modifier le type d'environnement → A100/L4**. Jamais quatre
   lancements brûlés pour redire ce que le premier savait.

**LA CELLULE 8 (LA BOUCLE DE LA LOI) ET LA CELLULE 5 (LE PRATICIEN)
DEMEURENT BYTE POUR BYTE LA v18** — vérifié à la construction : 26
cellules inchangées sur 29, aucun chiffre touché. La saignée vit au
NOYAU seul (l'hôpital), jamais au fils : la loi des nombres est intacte.

## LE HARNAIS 7/7 AU BAC

1. **LA MORT OOM VÉCUE** — le journal v18 **RÉEL DU MAÎTRE** (tiré du
   miroir du Drive, quatre morts d'antan lues) semé au bac ; le fils
   meurt d'OOME à chaque lancement : **DEUX lancements seuls** (codes
   `[1, 1]`), LA SAIGNÉE consignée au 1er décès, **JUGÉE ÉCHOUÉE** au
   2e, FAIL-CLOSED AU 2e avec le geste nommé (GPU PLUS GROS, A100/L4),
   la saignée échouée **PORTÉE À LA MÉMOIRE** — jamais quatre.
2. **LA SAIGNÉE À NU** — le torch factif v19 (le CUDA factif : les
   tenseurs vivent registrés, faibles) : les quatre noms + le `Out` +
   le dicôme + **LE DÉFAUT DE FONCTION** rendus ; la mémoire allouée
   tombe de 1,42 Gio à **0** ; le plafond lu au driver ; le tapis
   non-CUDA **INTACT** (les réglages, la mémoire du médecin).
3. **LE RECENSEMENT** — un teneur vivant **HORS du tapis du noyau** (au
   module factif même) : la saignée ne le rend pas, **LE RECENSEMENT LE
   NOMME** (forme, dtype, taille) — jamais muet.
4. **LE MAL TRANSITOIRE** — BadZipFile : AUCUNE pip, la relance nue
   guérit (la régression v18 tenue).
5. **LA MÉMOIRE v16 LUE** — le mal JIT d'antan : la relance nue SAUTÉE,
   fail-closed d'office au premier lancement (la régression tenue).
6. **LE CHIEN DE GARDE** — le fils muet tué deux fois (-9), remplacé,
   achevé (la régression tenue).
7. **LA COUVEUSE DÉSACTIVÉE** — `COUVEUSE_ACTIVEE = False` : la boucle
   au noyau même, AUCUN lancement (la régression tenue).

## AU MAÎTRE — LA MARCHE

**LA RELANCE PAR LA v19 DEPUIS LA CELLULE 0** (Tout exécuter — le point
v7 au pas 142 repris d'office, au plus un pas perdu). Le bandeau
`[couveuse: saignée N] LE NOYAU RENDU À NU — … → X.XX Gio alloués au
noyau ; le plafond du fils : Y.YY Gio libres / 14.56 Gio (lus au
driver)` se lit à chaque lancement : **si le plafond du fils approche
14 Gio, le pas 143 vit** (il lui manquait 32 Mio avec ~12,3 Gio) ; si
LE RECENSEMENT paraît (le noyau tenant encore > 0,5 Gio), **SES TENEURS
SONT NOMMÉS au journal** — les lire : l'itération qui suivra saura. Et
si le mal OOM revenait malgré le noyau à nu (le T4 ne suffit tout
simplement pas au pas), **LE FAIL-CLOSED TOMBERAIT AU 2e LANCEMENT,
nommant LE GESTE : un GPU plus gros à l'UI (A100 ou L4)** — le point vit
au Drive, RIEN ne se perd, et le run continuerait au GPU plus gros
depuis la cellule 0, au pas 142 repris.
