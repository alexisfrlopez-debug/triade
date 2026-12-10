# LISEZMOI — L'ATELIER W37P3LIFTER (P3, la vague 37 « Débusquage », le chantier CH-09)

> Né le 09/12/2026 (la session S04) au prompt P3 pré-enregistré à l'Entrée
> 574 (PLAN-W37DEBUSQUAGE.md, gelé à EMPREINTES-PLANS-VAGUE37.txt) — le
> lifter validé vers l'entrée arbitraire. Le protocole :
> ../PROTOCOLE-SESSIONS-Z.md ; la fiche : ../CHANTIERS/CH-09.md ; le lifter
> validé : ../atelier-lifter-hrbdfy6i4/ (INTACT, en lecture) ; l'héritage
> P2 : ../atelier-w37p2sondes/ (S03, la relais-ch08) ; le socle :
> ../atelier-w37p1noyau/ (S02, la D285).

## LES PIÈCES

| Pièce | Rôle |
|---|---|
| `PLAN-W37P3LIFTER.md` | **LE PLAN GELÉ** (sha256 consigné au rapport AVANT toute mesure) |
| `adaptateur.py` | **L'ADAPTATEUR D'ENTRÉE ARBITRAIRE** — charger_octets/charger_bloc, la garde fail-closed AU CHARGEMENT (CLASSE-NON-MODÉLISÉE, DÉCODAGE-IMPOSSIBLE), le registre des refus, la porte d'extension à décision nommée (INUTILISÉE) |
| `registre_refus.jsonl` | **LE REGISTRE DES REFUS** (une ligne par refus, dans l'ordre — 2686 lignes à la mesure du rejeu) |
| `rejeu_p3.py` + `rapport-p3.txt` | **LE GESTE P3** (VERT tous critères : le domaine, les 942, les 7769, les 46 blocs, CN1/CN2) ; la passe 1 ROUGE archivée (`rapport-p3-passe1.txt`, la règle de l'artefact en découlé) |
| `bissect_*.py` + `bissect-log.txt` | **LA BISSECTION** de la fuite d'état de l'oracle (la découverte) |
| `decompo_*.py` + `decompo-etat.json` + `decompo-log.txt` | **LA DÉCOMPOSITION** de la combinaison empoisonneuse ({2933 mov fs ; 5470 mov cs} 1-minimale, l'ordre FS puis CS déterminant, le porteur = l'état interne du moteur) |
| `rapport-decompo.txt` | **LE RAPPORT DE LA DÉCOMPOSITION** (les trois phases, les 88 évaluations) |
| `port_sondes.py` | **LE PORT DES CINQ SONDES** (le geste (a) de la commande « a et b ») — LE CONTRAT DE CIBLE (zones, .data initial, champs, canaux, feuilles, plages IAT) + les cinq sondes portées (abi au modèle matériel de la 218 · chargeur C4 · protections P1-P4 · volatils la règle dure + l'inventaire · état E1/E2) + LES INSTRUMENTS X2 (la lecture de structure) et X3 (le canal de vérité) — la table ARGS_PILE et le schéma de témoin du noyau P1 IMPORTÉS |
| `contrats_corpus.py` | **LES 27 CONTRATS** du passage arbitraire — les loupe au contrat du domaine COMPLET (loupe/layout.py importé, l'IAT relogée, les champs du CADRE, LE .DATA INITIAL LU À LA PIÈCE, les deux canaux) ; les tls13 au contrat RÉDUIT (les constantes FIPS, les feuilles inter-blocs, AUCUN canal — l'absence nommée) |
| `falsifications_port.py` | **LA BATTERIE DE LA LOI 8** — douze défauts historiques réintroduits sur copies de laboratoire (le modèle muté, les adresses intactes, jamais l'artefact) : **12/12 ATTRAPÉS** |
| `rejeu_port.py` + `rapport-sondes-portees.txt` + `port-bilan.json` | **LE REJEU DU PORT** — les 27 cibles courues aux sept instruments : 45 défauts nommés et interprétés (loupe-15 la dépendance d'orchestration ; les 22 tls13 au refus CANAL-ABSENT), 190 périmètres nommés, 65 expositions à l'inventaire, les 1354 accès non résolus comptés à part — LE VERDICT VERT |
| `microscopie_moteur.py` + `rapport-microscopie.txt` + `microscopie-log.txt` | **LA MICROSCOPIE DU MOTEUR** (le geste (b) de la commande « a et b ») — les expériences E0-E7 : LA FAMILLE nommée par la table 6×6 (TOUT segment de données puis mov cs : ss/ds/es/fs/gs→cs POISON — FS n'est pas spécial, CS l'est : l'opcode 8E /1 est #UD au vrai matériel, JAMAIS exécuté, l'opérande jamais lu — la raison du « — » de la rangée 5470 à la campagne d'antan) ; LA CONSOMMATION : une seule passe la porte, la deuxième est propre (l'artefact d'ordre — le recoup B expliqué) ; L'INSENSIBILITÉ à la valeur et à l'instruction suivante ; L'INVISIBILITÉ aux registres exposés — **LES ÉTIQUETTES D'ERRNO ET LE PORTEUR CORRIGÉS PAR LE CRAN OUVERT (voir la pièce suivante : 10=INSN_INVALID pas READ_UNMAPPED, 21=EXCEPTION pas FETCH_UNALIGNED ; le porteur est LE SPECTRE AU CACHE TB + LE COMPTEUR DE DOUBLE FAUTE, pas une exception pendante)** |
| `cran_ouvert*.py`, `cran_micro.py`, `cran_sondes.py`, `cran_gdtr.py` + `rapport-cran-ouvert.txt` + `cran-trace*.jsonl` + `cran-ouvert-log.txt` | **LE CRAN OUVERT TU** (la commande du maître « cran ouvert puis clôture », le geste 1) — la ligne fine de la consommation au sein de l'observer, aux entrailles d'Unicorn 2.1.4 (le sdist lu) : **LE TRIPLE MÉCANISME** — I. LE SPECTRE : le bloc traduit de l'opcode refusé (8E /1 coupé À LA MODRM, translate.c:6000-6008) ne couvre que [CODE, CODE+2), son crochet CODE porte LA TAILLE BRUTE 0xF1F1F1F1 jamais rapiécée (translate.c:9170-9190 — L'EMPREINTE TBBRUT), il survit à sa passe (l'invalidation de fin ne tue que l'octet until−1 — LA MATRICE S3 : K=1,2 MORT ; K≥3 SURVIVANT) et uc_mem_write n'invalide RIEN : la passe suivante EXÉCUTE LE SPECTRE à la place de l'instruction neuve — la « faute au suivant » d'antan était LE SPECTRE ; II. LE COMPTEUR DE DOUBLE FAUTE : env->old_exception (excp_helper.c:44-80) — JAMAIS effacé entre les emu_start (cpus.c ne remet à zéro que le CPUState) — deux #GP l'arment (13 → #DF 8 → TOUTE exception devient triple faute DISSOUS EN EXCP_HLT : arrêt propre, errno AUCUNE, LA PASSE À VIDE) — la sonde des vecteurs [13],[8],[] en est la preuve directe ; III. LA SENTINELLE PIÉGÉE PAR LA VACUITÉ : la première passe de la première observation exécute le spectre À VIDE (le compteur armé par les ~48 passes de l'observer du mov fs) — LA BASE GELÉE (avant==après) contre les sentinelles réelles : _depend déclare TOUT ce que la vraie instruction écrit — LES 16 GPR + rflags observés, MOINS rax/rdx les déclarés de la cible = **LES 15 FANTÔMES EXACTS** ; LE COUPLE EXPLIQUÉ (E3 entière) : s1 = tout segment de données (ses #GP ARMENT le compteur), s2 = mov cs (son opcode refusé EST le spectre) — le #UD n'arme pas (6 ∉ [10..13]) ; LA CONSOMMATION = LA GÉOMÉTRIE (l'until de la passe consommatrice tue le spectre à l'octet CODE+1) ; LES CORRECTIONS PORTÉES : la table d'errno d'antan était fausse (10=INSN_INVALID, 21=EXCEPTION — la table vraie imprimée du module), la « livraison qui lit le vecteur » était UNE LÉGENDE (aucune livraison sans crochet INTR — cpu-exec.c:416-423), la fuite d'antan « les sélecteurs non restaurés » était LA MAUVAISE CAUSE (les sélecteurs ne bougent jamais — le mov fs est nécessaire parce que ses #GP ARMENT le compteur) ; la soundness de l'adaptateur INTACTE (le vocabulaire jamais étendu, le rejeu VERT d'antan demeuré) — la découverte NOMME LA LIMITE DE L'INSTRUMENT, pas un défaut de preuve |

## LA MÉTHODE (les LOIS COMMUNES tenues)

1. **Zéro valeur retapée** : le lifter validé IMPORTÉ en lecture ; les
   layouts IMPORTÉS (loupe et tls13, en isolation de module — chacun pour
   son domaine) ; le .data initial LU À LA PIÈCE (loupe.exe, la section
   .data — la poignée INVALID_HANDLE_VALUE y vit, l'initialiseur du
   build) ; la table ARGS_PILE et le schéma de témoin IMPORTÉS de l'atelier
   P2 et du noyau P1.
2. **La falsification sur copie, jamais l'artefact** : la copie de
   laboratoire du P3 est LE MODÈLE LEVÉ muté (l'instruction insérée ou la
   forme rip déviée, les adresses intactes — la méthode des rustines MÊME
   LONGUEUR de S03, portée au niveau du levé) ; le corpus, la pièce et le
   lifter demeurent INTACTS.
3. **Le périmètre nommé** (C43) : C1-C3 exigent le PE (l'entrée du P3 est
   l'octet) ; X2 sans .data déclaré ; l'inventaire X4 n'est pas un défaut ;
   les accès non résolus (1354 — les tampons par pointeur, les index
   runtime) COMPTÉS À PART — le port ne prétend jamais couvrir ce qu'il ne
   résout pas.
4. **Un défaut réintroduit et non attrapé est un échec nommé** — il n'y en
   eut AUCUN : douze réintroductions, douze attractions.

## LES DÉCOUVERTES (consignées à la fiche et au journal)

- **LA FUITE D'ÉTAT DE L'ORACLE** (le geste P3) : _poser ne restaure pas
  les sélecteurs de segment — la passe 1 ROUGE publiée, la règle de
  l'artefact née (l'isolé propre → compté à part) ; la combinaison
  empoisonneuse DÉCOMPOSÉE : {2933 mov fs, [rbx] ; 5470 mov cs,
  [rcx-0x5b2]} 1-minimale, l'ordre FS puis CS déterminant, le porteur =
  l'état interne du moteur, invisible aux registres exposés.
- **LA DÉPENDANCE D'ORCHESTRATION NOMMÉE MÉCANIQUEMENT** (le port) :
  loupe-15 lit MÉTRIQUES+0x8 (ligne_h) que SEUL loupe-10 écrit — à la
  cible isolée, l'état hérité du néant (X8) : le port le nomme à l'adresse
  près ; la dépendance se déclare au contrat, elle ne se devine pas.
- **LES 22 TLS13 AU REFUS CANAL-ABSENT** (le port) : le témoin de la
  campagne tls13 vit au harnais, pas à la cible — l'instrument X3 refuse
  leur branchement au noyau P1 tant que les deux canaux ne sont pas
  déclarés : le résultat générateur exigé par la table P2.
- **LA FAMILLE DE LA COMBINAISON EMPOISONNEUSE** (la microscopie, corrigée
  par le cran) : FS n'est pas spécial — TOUT segment de données
  (ss/ds/es/fs/gs) puis mov cs empoisonne ; mov cs (l'opcode 8E /1) est #UD
  au vrai matériel : JAMAIS exécuté, son opérande jamais lu ; LE PORTEUR
  (NOMMÉ AU CRAN OUVERT) : LE SPECTRE AU CACHE TB + LE COMPTEUR DE DOUBLE
  FAUTE (env->old_exception) — PAS une exception pendante (cpu->
  exception_index est effacé à CHAQUE emu_start) ; UNE passe la consomme
  (LA GÉOMÉTRIE de l'until) ; les 15 fantômes = LA BASE GELÉE À VIDE
  confrontée aux sentinelles réelles par _depend.
- **LE TRIPLE MÉCANISME DU CRAN OUVERT** (le geste 1 de la commande « cran
  ouvert puis clôture ») : LE SPECTRE (le TB coupé de l'opcode refusé,
  empreinte TBBRUT, vivant au cache que ni la fin de passe ni uc_mem_write
  ne tuent hors la géométrie until−1) ; LE COMPTEUR (env->old_exception,
  jamais effacé, deux #GP l'arment, toute exception devient triple faute
  dissoute en arrêt propre — LA PASSE À VIDE) ; LA VACUITÉ PIÉGÉE (la base
  gelée contre les sentinelles réelles → les 15 fantômes EXACTS) — la
  réponse à la ligne fine : un_pas faute UNE fois (le compteur non armé,
  le spectre meurt à la géométrie), l'observer arme le compteur (les #GP
  du segment de données) et le spectre y passe À VIDE — la vacuité est ce
  que la sentinelle interprète en lectures.

## LA SUITE (le prochain geste)

Les deux gestes de la commande « a et b » et LE CRAN OUVERT (la commande
« cran ouvert puis clôture ») SONT FAITS. LA CLÔTURE du chantier vécue à
la même commande (la session S04 close). Les portes ouvertes pour une
session future : la cure au niveau de l'oracle (un tb_flush ou
l'invalidation des octets écrits par uc_mem_write à chaque _poser ; la
remise à zéro d'old_exception — non exposé par l'API, le geste vit au
moteur) ; l'arbre P7 (le pilote externe, la loi du chantier) ;
l'extension du vocabulaire À DÉCISION NOMMÉE (AUCUNE à ce jour — les
octets synthétiques du cran et de la microscopie sont des instruments de
microscope, jamais des admissions). La soundness déclarée de
l'adaptateur demeure INTACTE : la découverte nomme la limite de
l'instrument de mesure (la sentinelle différentielle sur un oracle à
état caché porteur), pas un défaut de preuve.
