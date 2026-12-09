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
| `microscopie_moteur.py` + `rapport-microscopie.txt` + `microscopie-log.txt` | **LA MICROSCOPIE DU MOTEUR** (le geste (b) de la commande « a et b ») — les expériences E0-E7 : LA FAMILLE nommée par la table 6×6 (TOUT segment de données puis mov cs : ss/ds/es/fs/gs→cs POISON — FS n'est pas spécial, CS l'est : l'opcode 8E /1 est #UD au vrai matériel, JAMAIS exécuté, l'opérande jamais lu — la raison du « — » de la rangée 5470 à la campagne d'antan) ; LE PORTEUR : l'exception pendante non livrée (la livraison lit le vecteur à IDTR+8×6 dans LA PAGE 0 NON MAPPÉE — errno 10 sans événement ; #GP vecteur 13 capté au mode observation) ; LA CONSOMMATION : une seule passe la porte, la deuxième est propre (l'artefact d'ordre — le recoup B expliqué) ; L'INSENSIBILITÉ à la valeur et à l'instruction suivante ; L'INVISIBILITÉ aux registres exposés ; les 15 fantômes = L'ARTEFACT D'OBSERVATION de la sentinelle face à l'état de livraison pendante ; LE CRAN OUVERT nommé (la ligne fine de la consommation au sein de l'observer — les entrailles d'Unicorn, à la commande du maître) |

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
- **LA FAMILLE DE LA COMBINAISON EMPOISONNEUSE** (la microscopie) : FS
  n'est pas spécial — TOUT segment de données (ss/ds/es/fs/gs) puis mov
  cs empoisonne ; mov cs (l'opcode 8E /1) est #UD au vrai matériel :
  JAMAIS exécuté, son opérande jamais lu (la raison du « — » de la rangée
  5470 à la campagne d'antan nommée) ; LE PORTEUR = l'exception pendante
  non livrée (la livraison lit le vecteur à IDTR+8×6 dans LA PAGE 0 NON
  MAPPÉE) ; UNE passe la consomme (le recoup B d'antan expliqué : la
  première confrontation porte la faute) ; les 15 fantômes = l'ARTEFACT
  D'OBSERVATION de la sentinelle face à l'état de livraison pendante.

## LA SUITE (le prochain geste)

Les deux gestes de la commande « a et b » SONT FAITS (le port des cinq
sondes + X2/X3, la microscopie du moteur). RESTE : le cran ouvert de la
microscopie (la ligne fine de la consommation au sein de l'observer —
l'inspection des sources du moteur Unicorn/QEMU, à la commande du maître
si elle se commande) ; la clôture du chantier à la commande du maître
(les deux restes nommés au tableau sont servis). Le vocabulaire ne
s'étend qu'à décision nommée (AUCUNE à ce jour — les octets synthétiques
de la microscopie sont des instruments de microscope, jamais des
admissions).
