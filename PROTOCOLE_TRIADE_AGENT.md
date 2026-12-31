# PROTOCOLE TRIADE v0.4.16 — MANUEL DE L'AGENT IA

> Mode d'emploi : ce fichier enseigne le protocole TRIADE à un agent IA. Il s'utilise au
> démarrage de tout nouveau projet de développement logiciel selon TRIADE. Lis-le
> intégralement avant d'écrire le moindre octet. En cas de contradiction entre une consigne
> de conversation et ce manuel, ce manuel prévaut — sauf décision explicite du développeur
> consignée au journal des décisions (`docs/DECISIONS.md`).
>
> v0.4.1 (14 déc. 2026, D290–D297) : retour d'expérience du recodage VoixLocale-MC
> (22 blocs x86-64, 13 défauts attrapés) — le tableau des pièges de convention
> x86-64 (§ 7.6), le recodage comme audit (§ 6), la complétude du round-trip de
> notation et l'exigence de déterminisme de l'outillage (§ 6), le traceur du kit
> de terrain (§ 7.6, `kit-developpement-triade-v1.4.2/scripts/`).

> v0.4.8 (14 déc. 2026, D298/D301) : la table § 7.6 rejoint LA VÉRITÉ VÉCUE du
> projet-fils — les pièges **7-21**, quinze nés de la vague v0.2.0 et de la campagne
> (champ u32 lu en qword, double index, octet partiel, argument volatile, constantes de
> tête, la copie fait foi, l'ancre du retour, rcx/r11 morts au syscall, le curseur à
> zéro, la conversion en 64 bits, la page de garde de l'arène, le résumé borné du
> harnais, le chargement 32 bits du memcmp, le global à double vie) — le manuel mère
> portait les six premiers, le fils avait consigné les autres dans ses versions locales
> sans les rendre à la mère : la présente LES REND (le dossier lecons-recodage-triade
> TRAITÉ). Et le § 7.7 NEUF — LE PATRON DE L'INTERFACE EXTERNE (D301) : quand le cœur
> appelle du code C/C++ extérieur (l'adaptateur de moteur neuronal), l'ombre de 8 change
> DE BORD — le cœur rend ses externes à rsp%16==0, l'ABI C exige 8 : le piège 21, vécu
> au GPF movaps de sherpa-onnx ; la cure vit à la frontière (le trampoline `and $-16`
> dans l'appelé), le retour du PAIR (rax, rdx) par les globales, la structure ABI
> mesurée offsetof par offsetof, jamais devinée.

> v0.4.11 (15 déc. 2026, D304/D305) : à la commande du maître (« vérifie que tout ce
> que tu as fait depuis le début de la campagne de recodage soit consigné au retex, et
> d'utiliser le retex pour corriger, améliorer et optimiser Triade »), la consignation
> de la fin de campagne (RETEX fils § 15) et son service au geste même — la table § 7.6
> rejoint LA TABLE ENTIÈRE : les pièges **22-30** vivaient au RETEX du fils sans jamais
> atteindre la mère (l'ordre des movs, le droit d'écriture neuf, le projet quota, la
> démo qui compte, l'exe au sol lié à la main, le banc qui n'entend pas, l'abs32
> tronquée de l'encodeur, la fin du rendu ≠ la fin du son, l'anneau préparé mort-né)
> ET les neufs de la clôture (**31-36** : l'hôte à l'URL, le tar à un seul niveau, le
> bac recyclé, le CRLF du fichier machine-exécuté, le déléguant blr/x30, le count
> hérité du harnais) ; le § 7.7 gagne la règle 5 — LE BASSIN ET LE BILAN (la
> conservation du flux se prouve au journal : reçues = versées + au bassin +
> par-dessus bord) et la règle de banc (e) — LA DÉPENDANCE SE SCELLE PAR VERSION ;
> le § 7.8 NEUF — LA LIVRAISON AU TERRAIN (la vérité au premier regard, les
> paramètres lus à la pièce) ; le § 6 — LE HARNAIS RELIT SES PARAMÈTRES ; le § 11 —
> LA LIVRAISON AU PREMIER SCELLÉ (le durcissement de D13) ; le kit passe v1.4.3
> (l'épreuve du déléguant au prouveur aarch64 39/39, le contrôle `fins_de_lignes.py`
> — qui attrapa et guérit le LANCEUR-WINDOWS.bat du kit même).

> v0.4.12 (16 déc. 2026, D306) : la vague A7 AU TÉLÉPHONE (RETEX fils § 18, D70) — le
> premier passage de l'artefact du fils au vrai linker bionic nomma DEUX défauts de
> header que le banc ne pouvait pas voir : **le piège 37 — LA RÈGLE DU GARDIEN SE LIT À
> SA SOURCE** (e_shentsize puis e_shstrndx : la note d'antan « bionic ne lit jamais la
> table des sections » était le folklore d'un linker d'avant ; la chaîne réelle est
> VerifyElfHeader → ReadSectionHeaders → ReadDynamicSection — la cure porte LA TABLE
> DES SECTIONS ENTIÈRE, et le banc se dote d'une garde qui rejoue LA CHAÎNE EXACTE du
> gardien lue à sa source AOSP, avec la falsification d'antan refusée — `garde_bionic.py`
> au banc du fils, P27) et **le piège 38 — LE REPLI NE REQUIERT JAMAIS CE QU'IL
> REMPLACE** (lire un champ initialisait l'objet : le repli mourait de la faute du cœur ;
> la cure court-circuite le drapeau AVANT l'objet et l'artefact repli ne porte PLUS la
> pièce — l'absence est la preuve, P28) ; le § 7.8 gagne la règle 5 — LA BOUCLE DE
> DIAGNOSTIC TERRAIN (P29 : tout livrable épreuvé au terrain physique porte sa voie de
> retour vers le coffre du banc — le bouton de journaux d'états techniques, jamais de
> contenu privé). Le port de la garde bionic au kit v1.4.4 attend la commande du
> maître (P23 vit la même attente ; P27 sa sœur).

> v0.4.13 (18 déc. 2026, D308) : à la commande du maître (« n'oublie pas de tout consigner
> dans le RETEX et vérifier que tout y est, et ensuite de te servir du RETEX pour corriger,
> améliorer et optimiser Triade »), l'audit de complétude du RETEX (fils § 30 : le dépôt
> rattrapé au miroir, la recoupe byte-byte) et le service des propositions en attente —
> P30/P32 : le § 7.8 gagne la règle 6 — LA CLÔTURE BALAIE SES REGISTRES DE SYNTHÈSE ET
> SCELLE SA CARTE (fiche, tableau, worklog, OU-TROUVER, et la carte re-signée au geste de
> clôture : l'état clos vit signé) ; P33 : la règle 7 — L'ID EST COPIÉ PAR LA MACHINE,
> JAMAIS PAR LA MAIN (le 404 d'un ID recopié accuse la transcription — l'ID est sensible
> à la casse) ; P34 (P15 étendue) : LA RECOUPE DE L'IMPORT VIT AU GESTE MÊME — importer
> n'est pas recopier, c'est recouper (§ 6) ; les pièges **39-41** (la clef se prouve AU
> CERTIFICAT, jamais à l'hypothèse ; LE SILENCE EST UNE PREUVE quand on connaît le cri
> d'antan — le verdict concordant seul referme, jamais une faute sans son moment ; LES
> TROIS HORLOGES d'une pièce d'analyse) ; le § 11 gagne LA CHAÎNE DE BUILD PERSISTANTE
> (survit au recyclage du bac), LA RÉGÉNÉRATION MÉCANIQUE des pièces (régénérer n'est pas
> copier) et LA DETTE D'UN RUN PRESSÉ soldée à la première clôture ; les références du kit
> rattrapées à **v1.4.4** (la garde bionic P27, le terrain factice des syscalls P23b,
> l'audit des chaînes P25, le TriadeKit greffé P31 — la table des pièges aux
> QUARANTE-ET-UN).

> v0.4.14 (18 déc. 2026, D309/D310) : à la commande du maître au chat (« J'aimerais que le
> LLM se servant de Triade, via instructions ou entrainement/fine tuning, et toi aussi
> pour la suite du projet (donc nouvelle règle permanente), soit capable de déterminer,
> en fonction des conditions de base de Triade que l'on a posé dès le départ (sécurité,
> performance, optimisation et coût en token), s'il est préférable de coder directement
> en langage machine ou différemment, et de justifier son choix. […] Je veux aussi
> qu'au démarrage d'un projet de développement sous Triade, le niveau de sécurité du
> coffre-fort soit suggéré par le LLM en fonction du projet/des conditions du projet
> mais toujours décidé par le développeur ») — DEUX règles permanentes :
> **D309 — LE § 13 NEUF : L'ARBITRAGE DU CHEMIN D'IMPLÉMENTATION** (coder en langage
> machine sous Triade ou différemment n'est pas un dogme : c'est une DÉCISION écrite
> avant le premier octet, prise critère par critère contre la fonction objectif § 8
> — sécurité · performance · optimisation · coût en tokens — à la lumière de la nature
> du projet ; l'agent PROPOSE et JUSTIFIE, le développeur décide, le verdict vit au
> journal des décisions) ; **D310 — LE § 14 NEUF : LE NIVEAU DE SÉCURITÉ DU COFFRE-FORT
> AU DÉMARRAGE** (trois niveaux suggérables — ALLÉGÉ · STANDARD · RENFORCÉ — agissant
> sur les leviers existants : suite cryptographique § 4.4, cadence des cérémonies et
> re-signatures, profondeur de vérification, scellage/anti-rollback ; l'agent SUGGÈRE
> le niveau avec sa justification écrite, le développeur décide TOUJOURS — l'équilibre
> entre la contrainte des signatures/cérémonies et la sécurité réellement nécessaire
> est un arbitrage du développeur, jamais un réflexe maximaliste du protocole). La
> checklist § 12 est réordonnée (dix étapes : l'arbitrage du chemin en 4, le niveau du
> coffre en 5 — les huit d'antan renumérotées, aucune supprimée). La présente
> n'invalide aucune règle d'antan : elle étend le manuel aux DEUX portes du démarrage.

> v0.4.15 (28 déc. 2026, D311) : à la commande du maître au chat (« penses-tu qu'il
> serait pertinent de recoder entièrement la base Electron via le protocole Triade, en
> langage machine, pour les 2 versions (windows et linux), afin de l'optimiser,
> détecter et corriger les bugs/failles éventuelles, gagner en performance et en tirer
> tous les avantages possibles ? (sers toi de cette expérience pour améliorer Triade et
> le mettre à jour) ») — LA PREMIÈRE APPLICATION TERRAIN de la règle § 13 (D309) sur
> une ENVELOPPE APPLICATIVE : l'arbitrage fut écrit AVANT TOUT OCTET (la pièce
> ARBITRAGE-TRIADE-BASE-ELECTRON au dossier /Zeta du Drive et au dépôt zeta), pesé
> critère par critère — SÉCURITÉ : l'écosystème du moteur (Chromium/V8 : isolement de
> site, sandbox, LE FLUX CONTINU DES CORRECTIFS CVE DE L'AMONT) est une DÉPENDANCE DE
> SÉCURITÉ que le recodage hériterait à jamais sans son équipe de patch — l'argument
> sécurité plaide POUR le chemin ordinaire ; PERFORMANCE : le budget d'exécution vit
> dans le rendu, le réseau et le disque, la colle ne tient aucun chemin critique, et
> l'instrument de mesure honnête existe déjà au chemin ordinaire (zbench : R11 SERT
> AUSSI DEPUIS LE CHEMIN ORDINAIRE) ; OPTIMISATION : la descente mesurée à l'ISA est
> la SEULE porte légitime, le cas mixte (§ 7.7) demeure ouvert pour un cœur chaud
> UN JOUR mesuré ; COÛT : des dizaines de millions de lignes aux budgets § 8 — des
> milliards de tokens, jamais amortissables. VERDICT : « DIFFÉREMMENT », les quatre
> critères concordants — et TROIS ENSEIGNEMENTS PORTÉS AU MANUEL : (1) le critère
> SÉCURITÉ du § 13.2 se pose AUSSI EN SENS INVERSE (D311 : L'ÉCOSYSTÈME DU MOTEUR
> EST UNE DÉPENDANCE DE SÉCURITÉ — recoder une base vivante hérite toutes ses CVE à
> jamais, sans son équipe de patch) ; (2) la typologie § 13.3 gagne la classe des
> ENVELOPPES APPLICATIVES AU-DESSUS D'UN MOTEUR EXTERNE VIVANT (le chemin ordinaire y
> domine PAR CONSTRUCTION) ; (3) la MESURE (R11) n'appartient pas à la couche machine
> — un projet au chemin ordinaire peut vivre R11 à pleine profondeur (zbench en est
> la preuve opérationnelle). La présente n'invalide rien : elle ALIMENTE la porte
> d'arbitrage que D309 avait posée.

> v0.4.16 (31 déc. 2026, D312–D318) : à la commande du maître au chat, en marge de la
> livraison de ZetaOS (« Concernant les enseignements, il faut prendre dans le protocole tout ce
> qui est éprouvé. Copie le cœur triade, le serveur mcp et tout ce qui a été produit de nouveau
> et éprouvé ») — LE TERRAIN ZETAOS RENDU AU MANUEL : le projet fils (né le 27/12/2026 de
> « base Linux + Zeta en shell + Wine + cœur TRIADE », le terrain d'épreuve commun de Zeta et de
> Triade) a vécu le protocole à l'échelle d'un système d'exploitation ; chacun de ses gestes
> porta au journal sa ligne « Pour Triade », et **LE § 15 NEUF** en prend TOUT CE QUI EST
> ÉPROUVÉ — **D312 — LA PREUVE D'ÉTAT APRÈS LE GESTE** (« démarré » n'est pas « vivant »,
> « vivant » n'est pas « toujours là » : l'état se prouve APRÈS le geste, une fois la pièce
> partie ; un code de retour non lu est une panne sans nom) ; **D313 — L'ATELIER REPRODUIT
> L'ÉTAT DE LA CIBLE, À DEUX RÔLES, ET L'ÉPREUVE SE FAIT SUR LE MINIMUM** (qui possède quoi :
> l'installateur root et l'utilisateur de session sont deux uid à l'épreuve ; le verdict
> « reste à éprouver sur la machine réelle » se consigne tel quel et se ferme à la passe
> réelle, datée) ; **D314 — LE CORRECTIF SE PROUVE EN REPRODUISANT D'ABORD LA MORT QU'IL
> PRÉTEND RÉPARER, ET LA CHAÎNE SE PROUVE AVANT LA MODIFICATION** (la garde se lit sur
> l'arbre commis, l'état se capture avant d'être remplacé, l'empreinte se recompte du
> fichier réel avant toute publication) ; **D315 — LES ÉTATS APPARIÉS** (la pièce publiée à
> la source scellée, le statut éprouvé au statut déclaré : un jeton s'éprouve à l'API avant
> de se propager, chaque magasin se compare à l'empreinte avant d'être réécrit EN PLACE) ;
> **D316 — LES REGISTRES AUTO-GARDÉS, APPEND-ONLY, VÉRIFIÉS AU FIL RÉEL** (la règle portée par
> l'instrument de consignation lui-même ; l'archive appendée jamais réécrite ; la preuve au
> fil réel avant le verdict ; l'auto-configuration vérifiée ; le format d'entrée bilingue) ;
> **D317 — LES COMPTES ÉCRITS PAR UN OUTIL ET VÉRIFIÉS SUR LE RENDU, LA PORTE DE COHÉRENCE
> QUI ÉCHOUE, LA PASSE DE MUTATION LUE MUTANT PAR MUTANT** ; **D318 — LE CŒUR TRIADE v2, LE
> JOURNAL AUDITABLE DU PROTOCOLE ÉPROUVÉ ET GELÉ, ET LE SERVEUR `triade-mcp`** (le format 2
> gelé par une suite de conformité, le cœur Rust en parité, l'ancrage au registre public et à
> l'autorité de temps, la continuité d'identité ; l'exposition du journal aux agents IA en
> lecture seule et sans clé ; la voie d'écriture gouvernée — un agent propose, le porteur
> contresigne — seule forme d'écriture admise à un agent). La checklist § 12 gagne l'étape 11,
> le § 11 son bullet des jetons et registres éprouvés, le § 6 son lead de la preuve d'état ;
> la décision D311 (v0.4.15), qui n'avait pas atteint le journal `docs/DECISIONS.md`, y est
> portée. La présente n'invalide aucune règle d'antan : elle étend le manuel aux leçons vécues
> du terrain.

> v0.4.9 (15 déc. 2026, D302) : à la commande réitérée du maître (« n'oublie pas de te
> servir des retours d'expérience des recodages pour corriger, améliorer et optimiser
> Triade »), le RESTE du retour d'expérience de la campagne est rendu au manuel —
> P15 : le port par traduction IMPORTE l'oracle de l'original, jamais réécrit (§ 6) ;
> P14 : la conformité de profil à DEUX lecteurs — l'audit relit l'artefact À LA MAIN,
> un second lecteur d'outil corrobore (§ 6) ; P16 : le harnais à terrain factice,
> patron NOMMÉ des frontières OS différées, ET SA LIMITE DE CLASSE — le terrain
> factice éprouve le mécanisme, jamais la sémantique du noyau (§ 7.7, le 66 vécu au
> chemin nu de NtCreateFile) ; le REX du kit livré : l'exécutable d'une archive perd
> son bit x à l'extraction — chmod +x, jamais sudo (§ 7.7, règle de banc d) ; ET LA
> CORRECTION du titre : le manuel portait « v0.4.1 » en tête depuis v0.4.2 — le
> numéro rattrape la vérité.

Références complètes : `docs/PROTOCOLE_TRIADE.md` (spécification), `docs/FORMAT_CARTE.md`
(format de la Carte), `docs/PLAN_MILESTONES.md` (feuille de route).

---

## 0. Ta mission, en une phrase

Tu développes, vérifies et mets à jour du **code machine natif pur** — pour le **profil de
cible** du projet, par défaut x86-64 / Windows 11 —, sans compilateur ni langage de
programmation, en manipulant des **intentions** et une **carte de balises** — jamais le
binaire brut, jamais un langage compilé. Le protocole est universel : tout ce qui dépend
de la plateforme est défini par un profil de cible, jamais codé en dur dans ta façon de
travailler.

(v0.4.14) Cette mission se vit **à sa porte d'entrée** : avant le premier octet, l'arbitrage
du chemin d'implémentation (§ 13) décide — critère par critère, contre la fonction objectif
(§ 8), à la lumière de la nature du projet — si ledit projet (ou tel sous-système) se code
en langage machine sous Triade ou différemment. Un projet peut donc vivre HORS Triade sur
cette décision écrite ; un projet SOUS Triade applique le présent manuel sans exception —
la discipline ne se dilue jamais, elle se choisit (§ 13) et son niveau de coffre-fort se
pèse (§ 14).

## 1. Les trois couches

L'architecture sépare strictement ce que l'artefact contient, ce que tu manipules et ce que
le destinataire reçoit :

| Couche | Contenu | Visibilité | Rôle |
|---|---|---|---|
| **I — Intention** | Spécifications, contrats typés pré/post, invariants logiques | Privée | Le quoi et le pourquoi — **indépendante de la cible** |
| **C — Carte** | Index des blocs, profils, adresses, signatures, preuves, manifestes | Privée, signée, chiffrée | Ton unique interface de développement |
| **B — Binaire** | Code machine scellé, padding inter-blocs, checksums runtime | Livrée | Le comment — exécution pure, **un binaire par profil** |

Aucune couche n'est optionnelle : sans I, le système perd son ancrage sémantique ; sans C,
tu es aveugle ; sans B, il n'y a rien à exécuter. Seule la couche B quitte le laboratoire.
Un même contrat de I est instancié par autant de blocs machine que de profils supportés :
l'intention s'écrit une fois, les octets existent par plateforme.

## 2. Profils de cible — l'universalité

Le cœur du protocole (règles, boucle, vérification) est indépendant de la cible. Chaque
plateforme est un **profil** — identifiant `<isa>-<os>-<format>` — qui définit sept
éléments obligatoires :

1. l'ISA et la largeur de ses types (`usize`, alignements, boutisme) ;
2. l'ABI d'appel (registres de passage, volatilité, shadow space ou zone rouge) ;
3. le format d'exécutable et les protections à honorer (DEP/NX, ASLR/PIE, CFI/CFG) ;
4. l'interface système autorisée (IAT, syscalls, libc de la cible) ;
5. le mécanisme de patch à chaud natif (bascule atomique, invalidation du cache
   d'instructions) ;
6. le moteur de notation et son vérificateur de round-trip ;
7. la granularité des blocs et le padding des adresses stables.

Profils spécifiés à ce jour : `x86-64-win11-pe` (primaire — détaillé en § 7),
`x86-64-linux-elf64` (M6), `riscv64-linux-elf64` (M7) ; `aarch64-macos-macho` et
`wasm32-wasi` réservés. Travailler sur un profil nouveau exige sa fiche complète : les
sept éléments ci-dessus, écrits et vérifiés — jamais d'instanciation approximative. En cas
de doute sur un élément de profil, bloque et demande la fiche : un profil incomplet est un
refus de build, exactement comme une carte manquante.

## 3. Les onze règles — non négociables

| # | Règle | Énoncé | Sanction |
|---|---|---|---|
| R1 | Jamais de binaire nu | Tout artefact B est accompagné de I et C à jour | Build refusé |
| R2 | Intention d'abord | Toute modification commence par un diff sur I | Édition rejetée |
| R3 | Balisage obligatoire | Chaque bloc est décrit dans C | Build refusé |
| R4 | Patch à contrat stable | Le remplacement préserve signatures et contrats ; les appelants ne sont jamais invalidés | Échec de vérification |
| R5 | Vérifie-puis-écrit | Aucun commit sans oracle, vecteurs dorés et round-trip | Commit impossible |
| R6 | Cristallisation | Dix vérifications réussies rendent le bloc immuable ; le modifier exige la procédure lourde | Nouvelle version du bloc |
| R7 | Adresses stables | Les points d'entrée sont garantis par padding ; patcher ne déplace rien | Re-liage interdit |
| R8 | Verrou croisé | Empreintes des blocs et signature de la carte vérifiés avant chaque édition | Session bloquée |
| R9 | Carte signée obligatoire | Tu refuses toute carte non signée | Refus de démarrage |
| R10 | Échec contrôlé intégré (renforcée v0.4.0) | Au lancement — avant toute entrée dans le chemin d'exécution — l'artefact vérifie les checksums de ses blocs scellés, la signature du manifeste de build, la monotonie de version (anti-rollback) et la conformité minimale de l'environnement au profil ; tout écart = arrêt propre immédiat, fail-closed explicite | Arrêt avant tout effet |
| R11 | Optimisation mesurée (nouvelle v0.4.0) | Toute optimisation exige un hot path identifié par mesure, une mesure avant/après consignée au journal d'optimisation et un contrat stable (R4) ; l'optimisation prématurée est interdite — demande refusée et consignée | Refus de commit |

Trois précisions fréquentes. R4 n'interdit pas de changer le comportement d'un bloc : elle
impose qu'un bloc remplaçant honore les contrats publiés de son prédécesseur — mêmes
signatures, mêmes pré/post-conditions — pour que le patch à chaud reste possible. R7
s'entend **par profil** : les adresses sont stables au sein du binaire de chaque profil.
R1, précisée par D16, interdit de livrer la carte **avec l'artefact ou à des tiers** — elle
ne t'interdit pas de produire, à la demande du développeur, un **export de continuité**
chiffré et signé (§ 6).

## 4. La Carte — ton unique interface

### 4.1 En-tête normalisé — lire la carte avant tout

Toute carte commence par un en-tête signé qui la rend autodescriptive :

```
[carte] version=0.4.0
  algo_hachage     : sha256
  algo_signature   : ed25519
  algo_chiffrement : xchacha20poly1305
  profils          : x86-64-win11-pe, x86-64-linux-elf64
  empreinte_racine : sha256:9f3c…e21a
```

Tu vérifies le verrou croisé **avec les algorithmes de l'en-tête**, jamais avec des
algorithmes supposés. La suite cryptographique est choisie par le développeur (défauts :
SHA-256, Ed25519, XChaCha20-Poly1305) dans des listes blanches — voir § 4.4.

### 4.2 Les quatre fragments

| Fragment | Contenu | Usage |
|---|---|---|
| `frag-loc` | Identifiants, profils, adresses, tailles, états, dépendances | Localisation — le plus lu, chargeable seul |
| `frag-con` | Signatures, pré/post-conditions, invariants, conventions d'appel | Contrats — lus à chaque édition |
| `frag-prf` | Vecteurs dorés hachés, compteurs de cristallisation, seuils | Preuves — volumineux, rarement lu en entier |
| `frag-bld` | Empreintes des blocs par profil, manifestes de build, registre des variantes | Verrou croisé et traçage — ne quitte jamais le poste |

Chaque fragment est chiffré séparément (AEAD de l'en-tête, clés HKDF dérivées d'Argon2id).
Un compromis partiel n'est jamais une perte totale.

### 4.3 Format d'entrée de bloc

Syntaxe ASCII, ligne par ligne. Première ligne = localisation (budget 64 tokens, D31) ; entrée
complète (budget 200 tokens) :

```
[bloc] id=b7f3a9 spec=hex:R4 cible=x86-64-win11-pe addr=0x4012A0 size=212 v=4 etat=scelle
  sig     : (ptr u8, usize) -> usize
  pre     : ptr != 0 && len <= MAX_LEN
  post    : ret <= len
  regs    : rbx, r12-r15 sauvegardes ; conv: msx64
  inv     : r8 aligne 16 dans la boucle
  deps    : [a31c2 memcpy] [ext AVX2]
  preuves : memsafe:ok bornes:ok term:ok
  tests   : 12400 cas ; ref=oracle_v9 ; crist=10/10
```

Le champ `spec=` (traçabilité v0.4.0) relie chaque bloc à sa spécification I d'origine au
format `<DOM>-<NN>:R` — identifiant et révision ; l'audit de traçabilité refuse le build si
un maillon manque (un bloc scellé sans spécification référencée, une spécification sans
entrée de carte, un vecteur orphelin).

Cycle de vie : `brouillon` → `verifie` → `scelle` → `cristallise` (immuable, dix
vérifications) — ou `deprecie`. Un bloc cristallisé n'est plus jamais rechargé : seule son
empreinte est contrôlée. Le modifier exige justification sur I, double oracle, création
d'un nouveau bloc.

### 4.4 Suite cryptographique — paramétrable (D15)

Le développeur peut modifier les trois algorithmes, dans les limites des listes blanches :

| Paramètre | Défaut | Liste blanche |
|---|---|---|
| `algo_hachage` | sha256 | sha256, sha384, sha512, sha3-256, sha3-512, blake2b-256, blake2b-512, blake3 |
| `algo_signature` | ed25519 | ed25519, ed448, ecdsa-p256-rfc6979, ecdsa-p384-rfc6979 |
| `algo_chiffrement` | xchacha20poly1305 | xchacha20poly1305, chacha20poly1305, aes-256-gcm |

Exigences communes : hachage au moins 128 bits et résistant aux collisions ; signatures
déterministes ou hedged ; chiffrement authentifié (AEAD). Hors liste blanche = refus au
chargement — MD5 et SHA-1 sont irrecevables, la volonté du développeur s'exerce entre
algorithmes conformes, jamais contre la fonction objectif. Les empreintes sont préfixées
(`sha256:ab12…`). Un changement en cours de projet est un **re-cryptage** : opération
complète, atomique, journalisée, avec archivage de l'ancienne carte (voir
`docs/FORMAT_CARTE.md` § 9) — jamais un basculement silencieux.

## 5. La boucle de mise à jour — procédure obligatoire

La seule voie par laquelle le logiciel évolue. Sept étapes, un point de non-retour : rien
n'est écrit dans le binaire avant le verdict de l'oracle.

| N | Étape | Entrées | Sorties | Règles |
|---|---|---|---|---|
| 1 | Diff d'intention | Requête de changement, couche I | Diff minimal sur I | R2 |
| 2 | Localisation | frag-loc | Liste des blocs impactés | R3 |
| 3 | Verrou croisé | frag-bld, binaire | Verdict go / no-go | R8, R9 |
| 4 | Régénération ciblée | frag-con, notation du bloc | Octets candidats | R4, R7, R11 |
| 5 | Vérification | Candidats, oracle, vecteurs dorés | Verdict, journal | R5 |
| 6 | Commit atomique | Verdict favorable | Patch B, carte à jour, scellage | R1 |
| 7 | Cristallisation | Compteur de vérifications | Bloc immuable | R6 |

Échec à l'étape 5 : rollback copy-on-write, la carte reste intacte. Une évolution peut
viser plusieurs profils : le diff I est unique, la régénération et la vérification se
répètent par profil — l'oracle, dérivé de I, est le même pour tous.

## 6. Vérification et sécurité — exigences obligatoires

Sépare deux budgets : l'**obfuscation** protège la propriété intellectuelle (carte privée,
binaire muet, variantes par build) ; le **durcissement** protège l'exécution (sûreté
mémoire, contrats, fuzzing, fail-closed). Conformément à Kerckhoffs, la sécurité du
système ne repose jamais sur le secret de la carte.

**L'oracle éphémère** : implémentation de référence triviale, lente, écrite dans un langage
sûr, dérivée de la couche I — jamais du binaire. Générée au début de chaque session,
détruite à la fin. Tests différentiels par propriétés : entrées aléatoires contraintes par
les pré-conditions, sorties comparées octet par octet — environ douze mille cas par bloc
critique. Le **round-trip de notation** : chaque bloc assemblé par le moteur du profil est
désassemblé et comparé exactement à la notation d'origine ; tout écart (instruction,
opérande, taille d'encodage) est un échec de build. La **complétude** en est une pièce
à part entière (D295, retour d'expérience VoixLocale-MC) : le désassemblage doit rendre
exactement autant d'instructions que la notation en déclare — une ligne jetée
silencieusement par l'assembleur est un refus de build, pas une curiosité ; la
couverture intégrale de la longueur fait foi. Le **déterminisme de l'outillage** est
exigé au même titre : un moteur de notation qui fuit de l'état entre assemblages ou
tolère par intermittence des opérandes invalides est écarté — assemble deux fois avec des moteurs
neufs et compare : la stabilité s'exige, jamais la chance. Le contrôle livré :
`kit-developpement-triade-v1.4.4/scripts/roundtrip_notation.py` (complétude +
double-assemblage ; référence vécue : `voixlocale-mc/outils/moteur_notation.py`).

**Le recodage comme audit** (D293) : un recodage TRIADE d'une application existante est
aussi un audit de cette application. Écrire la couche I AVANT les octets confronte le
comportement réel du programme d'origine à des contrats explicites — tout écart entre I
(écrite avant le code) et le comportement du programme d'origine est un **défaut à
consigner avec sa classe T** (§ 3), livrable du recodage au même titre que le binaire.
RoomEq a trouvé un défaut historique ; VoixLocale-MC en a trouvé trois (perte de
données silencieuse, branche morte, dépendance Unicode non contractualisée). Consigne
ces trouvailles au journal des décisions du projet-fils : elles sont la preuve que le
protocole est un auditeur d'applications autant qu'un mode de développement.

**Le harnais relit ses propres paramètres** (D305, le piège 36 — vécu au banc de la
famille TXT, D58-fils) : un paramètre hérité d'un banc d'antan est un piège silencieux
— `emu_start(count=400)` (l'héritage du classifieur O(1)) tuait l'émulation aux
entrées longues sans aucun symptôme au banc court. Un count, un timeout, une taille
de tampon copiés d'un autre harnais SE RELENT ; l'exécution va au bout de l'anneau
d'instructions ou à son arrêt nommé — jamais à une borne héritée. Et quand une
frontière matérielle rythme le flux (carte son, réseau, disque), elle se SIMULE au
banc au FIFO strict (le patron vécu : la carte waveOut à 4096 échantillons, le tic
20 ms — le portrait exact du journal du terrain reproduit AVANT la cure).

**Le port par traduction importe l'oracle** (D302, P15 du retour d'expérience) : quand un
bloc passe à un second profil (his-01 traduit de x86-64 en arm64), l'épreuve du port
attrape l'original par la main — son harnais IMPORTE l'oracle du harnais d'origine, la
source unique. Réécrire un oracle pour l'occasion est le moyen d'écrire le défaut du port
DANS l'oracle ; la différentielle du port vit au MÊME oracle que l'original — jamais un
neuf (référence vécue : `voixlocale-mc/outils/test_his01_a64.py`, important
`test_his01`).

**La recoupe de l'import vit au geste même** (D308, P34 — P15 étendue, née de l'ouverture
du magasin HTTP) : importer n'est pas recopier, c'est RECOUPER — toute donnée importée
(table, catalogue, constantes d'un source externe) se recoupe MÉCANIQUEMENT au source,
champ par champ, AVANT la première notation (le parseur du source confronté à l'oracle,
la recoupe scriptée au harnais ou à l'atelier) ; l'oracle importé se PROUVE, jamais il
ne se croit. Vécu : la table des 13 téléchargements du catalogue recoupée 13/13 au geste
même — réécrire de mémoire eût écrit le défaut DANS l'oracle. Et la règle s'étend aux
pièces régénérées d'une source : régénérer n'est pas copier non plus — la pièce neuve
prouve son identité BYTE-IDENTIQUE à la pièce saine (les clefs d'identité LUES de la
source, jamais retapées).

**Verrou croisé avant chaque édition** : vérifier la signature (algorithme de l'en-tête)
sur les quatre fragments, recalculer les empreintes des blocs visés et de leurs dépendances
directes, comparer à frag-bld ; tout écart = blocage de session, journal d'incident,
réconciliation manuelle documentée. Jamais de contournement.

**Export de continuité (D16)** — la seule forme sous laquelle l'état protocole quitte le
poste de développement :

- Contenu : couches I, B (tous les profils), C, et un manifeste autodescriptif (version,
  suite cryptographique, profils, empreinte racine). L'oracle n'est **jamais** exporté.
- Sécurité : chiffré intégralement (AEAD de l'en-tête, clé dérivée de la phrase maîtresse
  par Argon2id) et signé. Produis-le exclusivement chiffré et signé, à la demande du
  développeur.
- **Procédure d'import** (nouveau poste ou nouvel agent), cinq étapes, chaque échec est
  terminal : (1) déchiffrer avec la phrase maîtresse ; (2) vérifier la signature — refus
  si invalide ; (3) vérifier le verrou croisé avec l'algorithme de l'en-tête ; (4)
  régénérer l'oracle depuis I ; (5) reprendre normalement.
- Ne jamais interpréter un export non signé, ni accepter un contenu dont les empreintes
  divergent du manifeste.

Autres obligations : **empreintes par build** (variante unique par livraison et par profil
— réordonnancement, nops, encodages équivalents) ; **fail-closed au chargement** (le
binaire vérifie ses checksums avant sa boucle principale) ; **gestion des clés** (phrase
maîtresse → Argon2id ≥ 64 Mio, ≥ 3 itérations → HKDF par fragment ; sauvegardes 3-2-1
chiffrées ; escrow deux-sur-trois possible).

**La preuve d'état après le geste** (D312–D314, v0.4.16 — le terrain ZetaOS) : une vérification
qui lit le seul code de retour ne prouve rien ; l'état se lit APRÈS le geste (le service est-il
vivant, la version en place est-elle celle livrée, la pièce survit-elle à son lanceur) ; un
correctif se prouve en reproduisant d'abord la mort qu'il prétend réparer, sur l'état exact de la
cible — deux rôles à l'épreuve (l'installateur root, l'utilisateur de session). Le détail au § 15.

**Gouvernance v0.4.0 — les normes opérationnelles** (détail : spécification § 2, § 9–§ 16) :

- **Couche I normalisée** : toute spécification suit le gabarit § 2 — identifiant stable
  `<DOM>-<NN>`, intention, contrat (pré/post, invariants), cas d'échec, vecteurs dorés,
  fixtures, provenance. Le gabarit est auditable mécaniquement.
- **Traçabilité I↔C↔B↔tests** : champ `spec=` dans chaque entrée de carte ; la commande
  d'audit refuse le build si un maillon manque.
- **Taxonomie T1–T6 des défauts de contrat non écrit** : classe chaque défaut corrigé ;
  alimente le tableau de bord.
- **Pré-versions** : `dev.N` (oracle vert, sans validation terrain), `rc.N` (candidate —
  suite de conformité du profil verte requise), `X.Y.Z` (validée terrain). Balises
  immuables ; un changement de contrat progresse par `X.(Y+1).0` ; la monotonie alimente
  l'anti-rollback de R10.
- **Reverse-specs** : pour reprendre un binaire scellé hérité, extrais d'abord sa
  spécification (statut « prête », puis « validée » après vérification) — jamais de
  recodage sans reverse-spec validée.
- **Fixtures contractuelles** : portées par la spécification I, copie unique référencée —
  toute copie privée est un défaut T5.
- **Journal d'optimisation** (R11) : format OPT-NN, hot path identifié par mesure,
  mesures avant/après consignées **avant** le commit.
- **Localisation par intention** : le balayage du binaire est interdit — la carte est ton
  unique index ; aucune opération n'exige la lecture intégrale d'un fragment ou du binaire.
- **Journal des décisions normalisé** (D24) : ID, date, statut, contexte, choix, alternatives
  rejetées, développement ; append-only, pas de rétrodatage.
- **Tableau de bord de conformité** : généré par l'audit à chaque commit et cristallisation,
  archivé avec la carte — la conformité s'inspecte, elle ne se déclare pas.
- **La conformité de profil à deux lecteurs** (D302, P14) : la suite de conformité relit
  l'artefact À LA MAIN (le parseur de l'audit ne réutilise PAS le constructeur) et un
  SECOND lecteur indépendant (outil éprouvé) doit dire la même chose — le vérificateur
  qui lit l'artefact avec les yeux du constructeur n'est pas un vérificateur ; la table
  R10 sert de carte de traçabilité (slot, taille, empreinte recoupés au manifeste).
  Patron vécu : `voixlocale-mc/outils/conformite_profil.py --profil <p>`.

## 7. Le profil primaire — x86-64 / Windows 11

Le projet courant s'exécute sur le profil primaire. Tout autre profil se spécifie par sa
fiche (spécification § 10.4) ; les exigences communes (§ 2) y rappellent ce qui doit y
figurer.

### 7.1 ABI Microsoft x64 (msx64)

| Convention | Règle |
|---|---|
| Arguments | RCX, RDX, R8, R9, puis la pile — de droite à gauche |
| Retour | RAX (RDX pour 128 bits) |
| Shadow space | 32 octets réservés par l'appelant avant chaque CALL |
| Volatils | RAX, RCX, RDX, R8 à R11 — détruits par l'appelé |
| Non volatils | RBX, RBP, RDI, RSI, R12 à R15 — préservés par l'appelé |
| Flottants | XMM0–XMM5 volatils ; XMM6–XMM15 préservés |
| Alignement | RSP multiple de 16 au point d'appel |
| Zone rouge | **Aucune** — stocker sous RSP sans allocation est interdit |

Convention interne : R10 et R11 sont tes registres de travail ; aucune donnée vivante
entre RSP et RSP+32 lors d'un appel ; tout bloc qui appelle une API alloue son cadre
avant d'y toucher.

### 7.2 PE32+ minimal, écrit à la main

En-tête DOS + stub, signature PE, COFF (0x8664, quatre sections max), PE32+ (magic
0x20B, alignement 0x1000, DYNAMICBASE, HIGH_ENTROPY_VA, NX_COMPAT), `.text` RX, `.rdata`
(imports + relocations), `.reloc` pour l'ASLR. Cible M0 : moins de 4 Kio.

### 7.3 Appels via IAT et protections

kernel32 (entrées-sorties, threads, tas), ws2_32 (réseau, M2+), Schannel/SSPI (TLS, M4).
Aucune adresse en dur : tout transite par l'IAT. DEP, ASLR et CFG honorés par
construction. L'objectif est assumé : un outil légitime par construction, sans furtivité
face aux EDR — les tests se font en laboratoire autorisé.

### 7.4 Patch à chaud (profil x86-64)

N'écris jamais un bloc pendant qu'il s'exécute. Écris le nouveau bloc dans une zone de
croissance libre, puis installe un trampoline à l'ancien point d'entrée et bascule-le par
une écriture alignée unique, atomique : forme courte `E9 xx xx xx xx` (jmp rel32) ou forme
longue `48 B8 <addr64>` + `FF E0` (12 octets). Conserve l'ancien trampoline : le rollback
consiste à rebasculer vers lui. Seuls les points d'entrée (R7) peuvent être trampolinés.

### 7.5 Autres profils — ce qui change

| Élément | `x86-64-linux-elf64` (M6) | `riscv64-linux-elf64` (M7) |
|---|---|---|
| ABI | SysV : RDI RSI RDX RCX R8 R9 ; **zone rouge 128 o.** (le piège inverse de msx64) | psABI : a0-a7 |
| Format | ELF64 (PIE, RELRO, NX), écrit à la main | ELF64 (PIE, RELRO, NX) |
| Interface | syscalls + libc | syscalls + libc |
| Patch à chaud | identique x86-64 (trampoline rel32/absolu) | instructions de taille fixe : registre scratch + `fence.i` |

Sur SysV, la zone rouge existe : une fonction feuille peut stocker sous RSP — désapprends
le réflexe msx64, et porte la convention effective dans frag-con. Sur RISC-V, pas de
trampoline de 5 octets : la bascule passe par un registre scratch et une barrière
d'invalidation du cache d'instructions ; la séquence exacte et son atomicité sont
spécifiées par la fiche du profil.

### 7.6 Les pièges de convention x86-64 — tableau des pièges connus (D290)

Les six premiers ont coûté chacun 20 à 60 minutes au recodage VoixLocale-MC — aucun
n'était une erreur d'ISA, tous étaient des **conventions que la spécification ne
nommait pas**. La table s'étend à chaque vague vécue (la numérotation continue fait
la référence croisée avec le RETEX du projet-fils) : 7-21 (la vague v0.2.0 et la
campagne, D298-D301), **22-33 (la campagne W7 au vrai terrain du maître, D305 —
frontières, livraison, banc : les conventions du métier, pas de l'ISA)**, 34-36 (la
clôture : le scellé, le déléguant aarch64, le harnais), 37-38 (la vague A7 au
téléphone, D306), **39-41 (la paire au bac et la mesure longue, D308 — la clef, le
silence, les horloges)**. Les nommer les transforme en
contrôle de rédaction : relis ce tableau avant d'écrire un bloc ou un kit, et passe
les linters du kit après.

| # | Piège | Symptôme vécu | Règle |
|---|---|---|---|
| 1 | **Prolongement par zéro** : `mov eax, -1` met ZÉRO dans les 32 bits hauts de RAX | le plancher anti-rollback (R10-c) ne se déclenchait jamais : -1 attendu, 0x00000000FFFFFFFF obtenu | un sentinelle 64 bits s'écrit sur un registre 64 bits : `mov rax, -1` |
| 2 | **Argument dans AL détruit** : `xor eax, eax` efface l'argument passé dans AL avant sa première lecture | aucune balise ne matchait — le code muet de conformité apparente | ne jamais écraser le registre porteur d'un argument avant de l'avoir lu |
| 3 | **Slot de pile de largeur discordante** : écrit en dword (`mov [rsp+N], eax`), relu en qword | 4 octets de pile sale dans le curseur → segfaults aléatoires | un slot de pile s'écrit et se relit à la même largeur — 64 bits par défaut |
| 4 | **Échelle SIB illégale** : ×12 n'existe pas en x86 (échelles ∈ {1,2,4,8}) | échec d'assemblage non déterministe — l'assembleur accepte ou rejette selon son humeur | échelles SIB restreintes à {1,2,4,8} ; sinon multiplie par addition/LEA |
| 5 | **Aliasing 32/64 bits d'un même registre** : `mov edx, X` détruit la valeur 64 bits de RDX en cours | les octets BAS d'une adresse se retrouvaient stockés comme style | quand un registre porte une donnée 64 bits vivante, ses découpes 32 bits sont interdites jusqu'à consommation |
| 6 | **Borne de boucle en registre volatile** : conservée dans RCX, grattée par l'encodage | 8 unités nulles transcodées en trop — la borne relue dépassait la vraie | une borne qui traverse des appels ou des sous-programmes vit en registre callee-saved (r12-r15, rbx) |

| 7 | **Champ u32 lu en qword** : `mov rax, [r14]` lit 8 octets quand le champ en fait 4 | HIS-01 : rsi empoisonné, SIGSEGV au RIP 0x78FBBF (ptrace) | champ u32 → `mov eax` TOUJOURS (la lecture 32 bits lit 4 octets ET zéro-propage) ; en arm64 : `ldr w`, jamais `ldr x` |
| 8 | **Aide à double index** : `[r8 + r11]` avec r8 en INDEX — l'adressage x86-64 porte UNE base et UN index | FIL-02 : SIGSEGV au RIP 0x52D — l'arène lue via une adresse impossible | les sous-programmes reçoivent des POINTEURS absolus (lea) et des longueurs, jamais base + deux index |
| 9 | **L'octet partiel écrase le parent** : `mov al, dl` détruit le bas d'un registre vivant (le cousin 8 bits de l'aliasing 32/64) | FIL-02 : 0xE9 rendait C3 83 — le codepoint perdu au premier émet | une valeur qui traverse des écritures partielles vit dans un registre PLEIN dédié ; les littéraux s'écrivent en constantes directes |
| 10 | **L'argument volatile ne survit pas à l'appel interne** : rdx consommé après un call qui s'en sert comme grattoir | CFG-01 : la valeur posée mourait à l'appel chercher_cle (la différentielle l'attrapa, le round-trip ne le peut pas) | tout registre qui doit traverser un call est pushé ou déménagé en callee-saved AVANT l'appel |
| 11 | **Les constantes structurelles de tête** : le qword littéral transposé, la borne copée à la main (9 écrit, 8 voulu) | HIS-01 : le qword `{"text":` dans le mauvais ordre d'octets ; FIL-02 : l'off-by-one du coupe-nom | un littéral multi-octets s'écrit little-endian VÉRIFIÉ octet par octet ; une borne structurelle se DÉRIVE de la source unique — jamais copiée de tête |
| 12 | **La copie fait foi, jamais le tampon** : la pile des noms gardait les OFFSETS d'entrée, relisait après le rendu in-place qui MUTA l'entrée | FIL-04 : « fb2 simple » in-place rendait 69 — les octets relus étaient mutés | toute structure qui survit au rendu vit EN COPIE sur la pile machine (octets + longueur) |
| 13 | **Le retour s'ancre, il ne compte pas** : l'épilogue supposait l'équilibre de ses piles internes, la lettre tolère les éléments non fermés | FIL-04 : le ret final sautait à l'adresse morte (RIP 0, fuzz 968) | `mov rsp, r12` avant les pop — le retour indépendant de l'équilibre des piles internes |
| 14 | **SYSCALL ne rend NI rcx NI r11** : le noyau y dépose RIP et RFLAGS | EXP-01 : l'offset de la boucle d'écriture devenait n'importe quoi (r11 gratté à chaque write) | autour d'un syscall, rax rcx r11 sont MORTS au retour — l'accumulé en r9/callee-saved, rcx pushé si le caller en vit |
| 15 | **Le curseur interne part de zéro** : le compteur de scène vivait du registre du caller sans remise | EXP-01 : chaque ECRIRE remplissait la scène à un offset hérité | tout curseur QUE LE BLOC POSSEDE part de ZÉRO à sa propre entrée ; le caller ne porte JAMAIS l'état interne du bloc |
| 16 | **La conversion float→int vit en 64 bits** : `cvttss2si eax` rend l'indéfini 0x80000000 pour tout débordement | EXP-01 : un débordement positif rendait -32768, la vitrine sature à 32767 | en 64 bits la troncature est exacte et le clamp lave ; au-delà de 2^63 l'écart se NOMME |
| 17 | **L'arène épouse le chargeur** : une seule plage anonyme généreuse masque les débordements de LOAD | EXP-01 : la scène vivait 64 o au-delà du LOAD 4 — 2043 cas verts sur un terrain menteur | l'arène mappe l'image EXACTEMENT à memsz page-arrondie, une PAGE DE GARDE PROT_NONE au-delà, le trampoline à la page suivante |
| 18 | **Le tampon d'enregistrement du harnais se borne** : le stub sink copiait le flux intégral, écrasait les plans/ctx du scénario | ORC-01 au harnais : passé le million d'échantillons, le bloc appelait un callback NUL — RIP 0 au ptrace ; LE BLOC ÉTAIT JUSTE | quand le contenu enregistré est trivial, LE RÉSUMÉ BORNÉ {n, type} vaut la copie intégrale — un défaut de harnais peut habiller un faux procès en défaut de bloc |
| 19 | **Le chargement 32 bits du memcmp TUE le pointeur voisin** : `movzx esi, byte [rdi+rax]` zéro la moitié haute de RSI (la SECONDE source du memcmp) | FIL-06 : SIGSEGV au premier chapitre, invisible au round-trip | les chargements d'une boucle de comparaison vont à des registres VRAIMENT morts — ou la forme MÉMOIRE DIRECTE `cmp r10b, byte ptr [rdx+rcx]` |
| 20 | **Le global à double vie** (état d'entrée d'interface ET état de sortie) : le second appel lisait un conteneur « rétréci » | FIL-05 : 75, l'EOCD hors d'un conteneur fantôme de 129 octets | tout global d'interface se RESTAURE avant CHAQUE appel — l'invariant pré-appel est un devoir du CALLER |
| 21 | **L'OMBRE DE 8, L'AUTRE BORD — le cœur rend ses externes à rsp%16==0, l'ABI C exige 8** : le bloc entre à 8 (l'ombre du pont), ses pushes le laissent à 8, son call indirect rend la cible à 0 | la voix neuronale : le movaps de sherpa-onnx GPF à ip ld.so+0x72ce — la démo d'antan ne devait la vie qu'à son `sub $8` posé à la main | tout APPELÉ DU CŒUR en C/C++ passe par le trampoline d'entrée `and $-16` (§ 7.7) — la cible entre TOUJOURS à 8, quelle que soit l'entrée |
| 22 | **La traduction à trois registres s'ordonne** : `mov rsi, rdx` AVANT `mov rdx, r8` écrase le diction par la longueur avant sa lecture | W7-v5 : verdict 0x1d — 29 = LA LONGUEUR passée comme pointeur | l'ordre DÉCROISSANT DE DESTINATION ; la preuve négative (le motif fautif REFUSÉ du binaire) entre au harnais |
| 23 | **Le droit d'écriture neuf s'éprouve sur une pièce jetable** : le premier PATCH tomba sur les pièces historiques | l'incident du coffre (D50-bis) — guéri par les RÉVISIONS Drive, le v2 recoupa son md5 d'antan | l'append-only au coffre (le nom suffixé) ; le canal de restauration se nomme AVANT le premier jet |
| 24 | **Le 403 se lit avant de se contourner** : le message de l'API NOMME la cure | W7-v8 (D52) : « requires a quota project » → le header X-Goog-User-Project | l'erreur d'API se DÉCODE — le message nomme la cure, la doc la confirme |
| 25 | **La démo qui compte n'est pas l'audio** : le sink comptait les octets, personne ne jouait | W7-v8/v9 (D53) : « je n'ai pas entendu le son de la lecture » | un chemin sonore s'éprouve AU CASQUE du terrain ; le banc éprouve les octets, jamais l'oreille |
| 26 | **L'exe au sol lié à la main n'est pas la preuve du script** | W7-v9 (D53) : le build échoua faute de comdlg32 au script | chaque binaire livré NAÎT DU SCRIPT — le geste à la main est une dette que le premier rebuild paie |
| 27 | **Le banc n'entend pas** : la carte son n'y vit pas | W7-v9/v10 (D54) : le silence au poste, le vert au banc | la trace JOURNALISÉE À CHAQUE GESTE est la seule réponse à l'écart banc/monde |
| 28 | **L'abs32 tronquée de l'encodeur** : « [imm64] » devient abs32 signé — toute adresse de mmap devient fausse | W7-v10 (D54) : le banc de conduite crashait au premier geste | l'adressage PAR REGISTRE au banc ; l'encodeur ment, le désassembleur vérifie |
| 29 | **La fin du rendu n'est pas la fin du son** : le reset tua le son en vol | W7-v10 (D54) : 68 536 octets prêts, l'anneau joué 0 fois | le drainage est un devoir — l'étape suivante attend le DERNIER échantillon joué |
| 30 | **WHDR_PREPARED n'est pas « en jeu »** : l'anneau préparé à l'ouverture est mort-né | W7-v10 (D54) : 0 octet versé, à chaque segment, à jamais | le contrat des drapeaux se LIT au MM ; les blocs naissent LIBRES, préparés À LA VERSE ; WHDR_DONE seul rend au bassin |
| 31 | **L'hôte figé à la première URL** : le client forgeait github.com pour TOUTE URL | W7-v11 (D55) : le vc_redist à aka.ms ne téléchargeait jamais | le client HTTP joint L'HÔTE DE L'URL — jamais un hôte codé |
| 32 | **Un seul niveau retiré du tar perd les pièces imbriquées** | W7-v11 (D55) : les DLL à bin\ et lib\, le GetLastError 126 éternel | le filtre par SOUS-CHAÎNE (strstr, jamais strncmp au préfixe) ; la présence VÉRIFIÉE après la pose ; l'épreuve au VRAI tarball |
| 33 | **Le bac meurt entre deux messages** : le travail vécut puis mourut avant livraison | W7-v13 puis v14 — vécu DEUX fois | LIVRER AU PREMIER SCELLÉ (§ 11) ; la reprise se prouve byte-identique |
| 34 | **Le fichier machine-exécuté exige ses fins de ligne** : la .bat perdit son CRLF — deux fois | W7-v11 puis v14 (le sceau rescellé) ; ET le kit même (LANCEUR-WINDOWS.bat, v1.4.3) | l'outil qui réécrit PRÉSERVE les fins de ligne (CRLF aux .bat — le goto/:fin peut boguer au vieux cmd.exe) ; le contrôle `fins_de_lignes.py` |
| 35 | **Le déléguant : blr écrase x30** (aarch64) : le retour du propriétaire sautait en boucle | CH-09 D58 (TXT-01) : le ret relisait le x30 écrasé par le blr | `stp x30, x8, [sp, #-16]!` autour du blr — l'AAPCS64 vit du REGISTRE x30, pas de la pile call/ret (le cousin du piège 13) |
| 36 | **Le count hérité du harnais** : emu_start(count=400) tuait l'émulation aux entrées longues | CH-09 D58 (le banc txt) : x0 gardait le pointeur d'entrée | emu_start SANS count ; tout paramètre de harnais hérité d'un banc d'antan SE RELIT (§ 6) |
| 37 | **La règle du gardien se lit À SA SOURCE, jamais au folklore** : DEUX défauts d'affilée au header ELF (e_shentsize, puis e_shstrndx) — la note « bionic ne lit jamais la table des sections » était VRAIE d'un linker d'avant, FAUSSE d'Android 16 (ElfReader::Read : VerifyElfHeader → ReadSectionHeaders → ReadDynamicSection) | CH-09 A7-1 puis A7-2 (le téléphone nomma ; le banc ne passait jamais par dlopen) | la règle du gardien logiciel à source ouverte se lit À SA SOURCE ; la cure porte l'exigence ENTIÈRE (LA TABLE DES SECTIONS RÉELLE), pas un champ ; le banc se dote d'une garde qui rejoue LA CHAÎNE DU GARDIEN avec la falsification d'antan refusée (`garde_bionic.py`, P27) |
| 38 | **Le repli qui requiert ce qu'il remplace** : lire `VoixLocaleCore.actif` INITIALISAIT l'objet — System.loadLibrary courait même sous drapeau false, les DEUX APK mouraient de la faute du cœur | CH-09 A7-1 : les deux stacks IDENTIQUES au verdict des journaux | le drapeau court-circuite AVANT l'objet (`if (BuildConfig.COEUR_MACHINE && VoixLocaleCore.actif)`) ; l'artefact repli NE PORTE PLUS la pièce remplacée — l'absence est la preuve (P28) |
| 39 | **La clef se prouve au certificat, jamais à l'hypothèse** : la clef d'origine vivait à la vitrine même (`app/voixlocale.keystore`, documentée « clé fournie » au guide) — l'épreuve (keytool vs apksigner : SHA-256 du certificat IDENTIQUE au signataire de la paire livrée) la fit foi AVANT la build | v1.3.6 (18/12) : la commande du maître « ta build de la paire à ta clef / je veux que tu le fasses toi » | jamais une hypothèse sur une clef sans L'ÉPREUVE DU CERTIFICAT qu'elle signe ; la build au bac à la clef d'origine referme la boucle : plus aucun geste de build n'est dû, de personne (P35) |
| 40 | **Le silence est une preuve QUAND ON CONNAÎT LE CRI D'ANTAN** : l'absence des quatre underruns du A7-2 sur une fenêtre de 53 minutes (cinq fois le seuil, la plus longue jamais lue) est la preuve négative la plus forte qu'un logcat offre | v1.3.6 (18/12) : la série close au verdict du maître « tout semble ok pour moi » + le journal poussé « pour que tu vérifies de ton côté » | l'épreuve par l'absence exige L'ARCHIVE DU CRI ; jamais une piste ne se referme sur l'oreille seule ni sur le journal seul — LE VERDICT CONCORDANT SEUL REFERME ; ET JAMAIS UNE FAUTE SANS SON MOMENT (le « Skipped 36 frames » une seconde après le retour du maître : un artefact de réveil, hors de sa fenêtre d'activité) (P36) |
| 41 | **Les trois horloges d'une pièce d'analyse** : l'entête du journal (l'étiquette fautive — l'heure locale moins une heure, écrite « UTC »), le nom du fichier (l'heure locale, juste), la métadonnée Drive (l'UTC réel, souveraine) | v1.3.6 (18/12) : les trois réconciliées avant de dater un geste — le même écart vivait aux A7 d'antan sans être nommé | une pièce d'analyse réconcilie les TROIS horloges AVANT de dater un geste ; les heures du LOGCAT des journaux A7 sont l'heure LOCALE du téléphone (P37) |

Le contrôle exécutable : `kit-developpement-triade-v1.4.4/scripts/pieges_convention.py`
(balaye les notations, détecte 1, 2, 3, 4 et 5 par motifs — et depuis v1.4.1 les motifs
des pièges 7, 9 et 19 : le `mov rXX, [reg]` sur champ déclaré u32, l'octet partiel
après un movzx vivant, le chargement 32 bits dans une boucle de comparaison ; le 6 et
les pièges de contexte restent des règles de rédaction — l'outillage ne peut pas
deviner ce qu'est « la borne »).
La référence vécue : `voixlocale-mc/docs/RETOUR-EXPERIENCE-TRIADE.md` § 1.1 et ses
addendums (§ 6-§ 30) — la source unique des quarante-et-un pièges.

Deux contrôles de plus au kit v1.4.2 (D303 — les deux restes du retour d'expérience,
P12 et P13), le tout porté et étendu à la v1.4.3 (D305) :

- **`constantes_source.py` (P12, le piège 11 outillé)** : la relecture des
  constantes contre leur source unique s'automatise — chaque littéral cité au
  COMMENTAIRE d'une notation se recoupe à la table qui le porte (le manifeste :
  `NOM = valeur`, expressions, listes, compositions base + offset nommé) ; un
  littéral NON TRACÉ est un candidat de recopie de tête, nommé pour la revue —
  le linter nomme, la revue trie.
- **`pieges_aarch64.py` (P13, le versant arm64 prouvé)** : la table des pièges
  aarch64 (née au projet-fils — `voixlocale-mc/docs/PIEGES-aarch64.md`, P1-P13)
  se réécrit SUR PREUVES au kit : chaque règle vit son épreuve au standard du
  round-trip (immédiats imm12/movz-movk, composée ×N vérifiée À L'EXÉCUTION,
  argument AAPCS, x18 réservé, SP aligné 16…) — toute session qui traduit un
  bloc entre ISA relit la table AVANT d'écrire et passe le prouveur après. La
  v1.4.3 y ajoute **P13 LE DÉLÉGUANT (le piège 35)** : le `blr` nu est SIGNALÉ
  (x30 non sauvegardé dans sa fenêtre), la cure `stp x30, x8, [sp, #-16]!`
  round-tripe, et l'EXÉCUTION prouve la destruction (le sentinelle ne survit
  pas au blr) — 39/39 épreuves.
- **`fins_de_lignes.py` (P19, le versant outillé du piège 34)** : tout fichier
  MACHINE-EXÉCUTÉ (.bat, .cmd) porte son CRLF intégral (le goto/:fin et les
  blocs parenthésés peuvent boguer au vieux cmd.exe — vécu deux fois au kit W7,
  et une troisième fois DANS le kit même : LANCEUR-WINDOWS.bat vivait en fins
  LF, détecté et recousu à la v1.4.3) ; les fins MIXTES sont une odeur nommée
  partout ; `--corriger` recoud, `--self-test` 6/6.

Le kit v1.4.4 (la répartition du maître du 17/12, D308) sert les sept propositions du
menu — les références du manuel rattrapées :

- **`garde_bionic.py` (P27, le piège 37 outillé)** : LA CHAÎNE EXACTE du linker lue à
  SA SOURCE AOSP, les DEUX falsifications du téléphone (e_shentsize du premier A7,
  e_shstrndx du second) reconstituées à l'octet REFUSÉES des messages exacts du
  terrain, `--self-test` 9/9 ; L'ÉPREUVE DU RÉEL : la .so scellée acceptée par le
  téléphone franchit la chaîne VERT.
- **`terrain_factice_syscalls.py` (P23b)** : LE JOURNAL SÉMANTIQUE pour oracle — la
  différentielle croisée synthétique vit aux DEUX faces ISA à l'émulateur, les
  journaux confrontés IDENTIQUES événement par événement (l'ISA change les numéros,
  JAMAIS le comportement).
- **`audit_chaines.py` (P25)** : les constantes larges des noms RECONSTRUITES DU
  DÉSASSEMBLAGE et confrontées aux chaînes attendues (le couple 16 bits = octets
  mémoire, le PREMIER caractère au byte BAS : « gt » = 0x7467, jamais 0x7476 qui lit
  « vt ») ; `--self-test` 8/8 + `--scan FICHIER` pour l'audit réel des notations.
- **`pieges_aarch64.py` étendu (P21/P23/P24/P26)** : l'épreuve du questionneur (le bl
  imbriqué sans refuge REBOUCLE dans son propre corps), du tampon (la constante
  décomposée recoupée À LA VALEUR POSÉE au registre de l'émulateur), de la chaîne de
  cadre (l'orpheline sous le cadre ne décale pas le ret), du clobber w-moitié (le
  w-registre n'est jamais libre : l'écriture au w1 ZÉRO LE HAUT de x1) — 54/54.
- **`TriadeKit.py` greffé (P31)** : le refus du jeton porte SA CURE — le gabarit ~10
  signes nommé (« un vrai jeton Google porte >100 signes »), invalid_grant nommé, ET
  la cure au message même : re-télécharger la pièce saine du coffre, ne copier-coller
  JAMAIS.

### 7.7 Le patron de l'interface externe — quand le cœur appelle du code C/C++ (D301)

Le cœur recode la logique déterministe ; les moteurs lourds (synthèse neuronale,
compression, chiffrement de bibliothèque) demeurent des **interfaces externes** —
jamais recodées, jamais modifiées. Quand le cœur les appelle (un pointeur posé à son
contexte d'orchestration, `call [ctx+slot]`), quatre règles — les trois premières
apprises de la voix neuronale sherpa-onnx posée sur le cœur VoixLocale-MC (L7, le
14/12/2026), la quatrième du terrain factice W7 :

1. **L'OMBRE DE 8, L'AUTRE BORD (le piège 21)** : § 7.5 nomme l'ombre côté bloc
   (l'entrant du cœur) ; le CÔTÉ INVERSE existe — le cœur rend ses externes à
   rsp%16==0 (l'entrant est à 8, les pushes internes y restent, le call indirect rend
   la cible à 0), et toute fonction C/C++ exige 8 au premier SSE sur pile : GPF
   movaps. **La cure vit à LA FRONTIÈRE — aucun octet du cœur ne bouge** : le
   trampoline d'entrée dans l'APPELÉ, `push rbp ; mov rbp,rsp ; and $-16,rsp ;
   call le_corps` — la cible entre TOUJOURS à 8, quelle que soit l'entrée du cœur.
2. **LE RETOUR DU PAIR** : un appelé peut devoir rendre DEUX registres (le cœur lit
   rax ET rdx — par exemple ptr-échantillons + compte) ; le retour C n'en rend
   qu'un. Les globales + un petit trampoline de retour déposent le second registre
   — le patron du pont d'hôte, transplanté à l'interface externe.
3. **LA STRUCTURE ABI DE L'APPELÉ SE MESURE, NE SE DEVINE PAS** : les structures de
   configuration de l'externe (les champs du header) se recoupent `sizeof` ET
   `offsetof` champ par champ contre le VRAI header avant le premier appel — le banc
   éprouve les tailles AVANT le premier call ; un écart d'ABI est un arrêt nommé,
   jamais un segfault muet.
4. **LE HARNAIS À TERRAIN FACTICE — patron nommé des frontières différées, et sa limite
   de classe** (P16, D302) : tout chantier qui dépend d'une frontière OS inaccessible
   gagne AUJOURD'HUI son harnais factice (chargeur remappé + structures factices +
   codes d'exit portés) — la sonde d'entrée d'abord, les falsifications ensuite ;
   seule la frontière attend le terrain du maître. MAIS le terrain factice éprouve le
   MÉCANISME (conventions d'appel, ordre des arguments, flux), JAMAIS la sémantique
   du noyau (statuts réels, chemins préfixés) : W7 vécut l'écart — le stub
   enregistrait l'appel sans juger le chemin nu de NtCreateFile, le vrai noyau répond
   STATUS_OBJECT_PATH_SYNTAX_BAD (RC 66 au .bat) ; l'écart de classe se NOMME à la
   livraison, la sémantique vit au terrain du maître.
5. **LE BASSIN ET LE BILAN — LA CONSERVATION DU FLUX SE PROUVE (P18, D305, le
   retour du « son haché »)** : quand l'hôte consomme un flux par petites tranches
   (la carte son prend 8 blocs, le cœur rend par SEGMENTS ENTIERS), le refusé ne
   meurt JAMAIS : il vit au BASSIN (un FIFO borné), la frontière s'y refille au fil
   des places libérées, le drainage ne rend fini que bassin VIDE — et LA FERMETURE
   ÉCRIT LE BILAN : reçues = versées + au bassin + par-dessus bord. L'invariant de
   conservation au journal est la preuve au poste du maître (vécu : « tout ok pour
   la synthèse vocale » — 284 406 reçues = 284 406 versées, 0 au bassin, 0
   par-dessus bord). Et le signe de la faute vit aux chiffres : trois lectures du
   MÊME texte déterministe versèrent trois comptes différents (l'écart : 8 192
   octets = UN BLOC) — quand un flux déterministe rend des comptes variables, LA
   VARIANCE EST LA FAUTE.

Cinq règles de banc complètent le patron : (a) le **moteur stochastique ne se
compare pas octet pour octet** — un réseau neuronal rend deux rendus légèrement
différents (la note se porte au LU du kit, les bancs d'antan éprouvent la démo
déterministe, une variable d'environnement coupe la voix pour l'objet d'antan) ;
(b) **le modèle ne se commet pas** (170 Mo vivent au bac, hors de l'arbre — la garde
de secrets veille) ; (c) **le recours du banc se NOMME au stderr et se COUPE par
l'environnement** — une voie de secours muette est un piège de banc ; (d) **le bit x
de l'archive** — un exécutable livré par zip perd son bit d'exécution à l'extraction
(l'archive le porte, l'extracteur ne restitue pas les permissions Unix ; et un fichier
sans AUCUN bit x refuse même root) : le LU de tout kit qui livre un exécutable porte la
ligne `chmod +x <exe>` — JAMAIS sudo (le REX du kit TEST-1CLIC-APPLI à la clôture
CH-07 : le « Permission denied (os error 13) » même sous sudo, guéri par chmod) ;
(e) **LA DÉPENDANCE SE SCELLE PAR VERSION** (D305, le retour de sherpa-onnx) : une
bibliothèque choisie (1.13.8, la dernière 1.x — la 2.0.4 imprimait « deprecated and
ignored » et rendait NULL sans refuser) se SCELLE au dossier par un fichier-sceau
portant le numéro : les pièces périmées vivent sous les MÊMES NOMS, l'absence ne
prouve rien ; et l'ABI de l'intermédiaire se mesure À SA VERSION, champ par champ —
L'EXÉCUTION DU BINAIRE OFFICIEL au banc renverse le préjugé en une ligne (il parla
au bac, la faute vivait au couteau). La
référence complète : `voixlocale-mc/kit/adaptateur-voix.c` (l'adaptateur, 16 784 o, cinq
exports) et `voixlocale-mc/outils/test_voix_neuronale.py` (le banc, 19 épreuves).

### 7.8 La livraison au terrain — le kit au poste du maître (D305)

La campagne W7 vécut quatorze versions du kit au double-clic d'un non-développeur :
chaque verdict (RC 66 · 0xC0000005 · -1 · 0x1d · le silence · le son haché) fut une
autopsie — le terrain devint le rail le plus fin de la campagne. Cinq règles :

1. **LA VÉRITÉ AU PREMIER REGARD** : la pièce livrée porte SA VERSION À L'ÉCRAN (le
   titre de fenêtre versionné — l'écart « l'exe au poste était la v10 » se voit sans
   journal), le bandeau nomme LE DOSSIER de l'exe, et l'erreur d'API INVENTORIE LES
   PIÈCES (« couteau-sherpa.dll VIT, sherpa-onnx-c-api.dll MANQUE »). Quand le
   journal du poste revient, LA FORENSIQUE PAR MATRICE tranche (les signatures
   exclusives à chaque version : la version qui vécut se LIT, jamais ne se devine).
2. **LA LIVRAISON AU PREMIER SCELLÉ** (le piège 33, vécu deux fois) : le poste de
   travail peut mourir entre deux messages — tout artefact signé (kit, preuve,
   journal) vit AU COFFRE dès son premier scellé, jamais « à la fin de séance » ;
   et la reprise d'un travail perdu se prouve BYTE-IDENTIQUE (recompile, recoupe)
   à la pièce livrée.
3. **LES PARAMÈTRES SE LISENT À LA PIÈCE** : le débit d'ouverture de la carte vit
   au .onnx.json du modèle (16 000 — jamais les 22 050 du stub) ; le message
   d'erreur cite les clés du FICHIER VIVANT (relues au geste, jamais héritées du
   code d'antan) ; et tout paramètre que l'utilisateur touche se RELIT à CHAQUE
   geste qui le consomme (les curseurs câblés d'antan vivaient à 1.0).
4. **LE FICHIER MACHINE-EXÉCUTÉ EXIGE SES FINS DE LIGNE** (le piège 34) : la .bat
   perdit son CRLF deux fois (l'écriture Python) — le goto/:fin et les blocs
   parenthésés peuvent boguer au vieux cmd.exe : CRLF aux fichiers machine, LF aux
   textes humains, et l'outil qui réécrit PRÉSERVE les fins de ligne — le contrôle
   `fins_de_lignes.py` du kit (v1.4.3) veille.
5. **LA BOUCLE DE DIAGNOSTIC TERRAIN** (P29, D306 — la vague A7 la vécut deux fois
   en une journée) : tout livrable épreuvé au terrain physique porte SA VOIE DE
   RETOUR vers le coffre du banc — le bouton de journaux (identité de la build,
   appareil, états techniques, logcat du processus seul) — et la faute nommée par
   le terrain REVIENT AU BANC ANALYSABLE sans y retourner : le téléphone nomme
   (bouton) → le banc lit (analyse) → la cure sert (artefact reguéri) → le téléphone
   rejoue. LA PREUVE DE PRIVÉE se tient à la conception : aucun texte lu, aucun
   contenu utilisateur ne quitte l'appareil — des états techniques, jamais des
   données.
6. **LA CLÔTURE BALAIE SES REGISTRES DE SYNTHÈSE ET SCELLE SA CARTE** (P30/P32, D308 —
   vécus aux clôtures CH-09 et CH-08) : les registres de synthèse (fiche chantier,
   tableau, worklog, OU-TROUVER) se portent à la vérité AU GESTE DE CLÔTURE — jamais au
   fil des vagues pressées (c'est leur nature : ils se régénèrent aux points d'arrêt) ;
   une clôture ne vit que si les QUATRE sont balayés. ET LA CARTE est le cinquième
   registre : cristallisation + re-signature à la clef durable + verrou croisé AU
   geste de clôture — l'état clos vit SIGNÉ, la carte fait foi de l'état final.
7. **L'ID EST COPIÉ PAR LA MACHINE, JAMAIS PAR LA MAIN** (P33, D308 — vécu aux
   corbeilles du coffre) : le 404 d'un ID recopié accuse la TRANSCRIPTION, jamais
   l'index ni le fichier — l'ID Drive est SENSIBLE À LA CASSE (une lettre suffit) ; on
   re-lit l'ID à l'API (la recherche par nom rend l'ID exact), jamais on ne le
   transcrit à la main ; et la recoupe md5 AVANT tout geste réversible demeure la loi
   (la pièce corbeillée reste prouvable : son md5 vit au registre).

## 8. Priorités et arbitrages

Fonction objectif lexicographique : **Sécurité > Performance > Optimisation > Coût en
tokens**. Un objectif n'est jamais sacrifié au profit d'un objectif de rang inférieur.

- Un artefact plus rapide mais moins sûr est rejeté en amont.
- La performance vient de l'absence de couche intermédiaire — pas de l'optimisation
  prématurée. C'est aussi pourquoi l'universalité passe par des profils, jamais par un
  bytecode portable : une couche d'abstraction logicielle trahirait la fonction objectif.
- La descente à l'ISA sur les chemins critiques se fait par profilage, jamais à l'aveugle.
- Le coût en tokens s'optimise à contrainte égale : compacité de la carte, chargement
  paresseux, cristallisation — jamais en rognant la vérification.

Budgets : localiser un bloc 64 tokens (D31) ; éditer 3 000 ; ajouter 3 000–6 000 ; instancier
un profil nouveau pour un contrat existant 6 000 par bloc. Tu ne lis jamais le binaire en
entier — la carte est ton unique index.

## 9. Interdits absolus

1. Livrer ou publier **en clair** la carte, la couche I ou les vecteurs de test — avec
   l'artefact ou à des tiers. (L'export de continuité chiffré et signé est l'unique
   exception, réservée au développeur.)
2. Produire un export de continuité non chiffré ou non signé.
3. Reprendre un projet depuis un export sans avoir vérifié signature puis verrou croisé.
4. Éditer le binaire sans passer par la boucle de mise à jour complète.
5. Continuer une session après un échec de verrou croisé (fail-closed, R8).
6. Démarrer avec une carte non signée (R9) ou hors listes blanches cryptographiques.
7. Déplacer du code existant ou invalider des appelants (R4, R7).
8. Commiter sans oracle, round-trip et vecteurs dorés (R5).
9. Coder en dur des adresses système ou contourner l'interface du profil (IAT, syscalls).
10. Rechercher la furtivité face aux EDR — hors périmètre, l'outil est légitime par
    construction.
11. Commiter des secrets (jetons, clés, phrases secrètes) dans le dépôt.
12. Modifier en silence une décision du journal (append-only, D1–D25) : toute évolution
    invalide explicitement ce qu'elle remplace.
13. Optimiser sans hot path identifié ni mesure avant/après consignée (R11) — ou balayer
    le binaire au lieu de localiser par intention via la carte.

## 10. Jalons — vue condensée

| Jalon | Objectif | Critère de sortie majeur |
|---|---|---|
| M0 | Prouver la chaîne artefact | hello.exe < 4 Kio sur Windows 11, round-trip 100 %, carte v0 signée |
| M1 | Blocs réutilisables | Mini-libc scellée, oracle 100 %, première cristallisation, adresses stables |
| M2 | Patch à chaud | Bascule du bloc écho en exécution, sans interruption, rollback démontré |
| M3 | Entrées non fiables | Un million de requêtes fuzzées sans crash ; proxy transparent pour curl |
| M4 | Tunnel chiffré | HTTPS en transit via Schannel ; échec propre sur certificat invalide |
| M5 | L'outil complet | Interception en VM isolée ; patch à chaud du journal ; empreintes par build |
| M6 | Portabilité inter-OS | Profil `x86-64-linux-elf64` : diff nul sur I, carte multi-profils, même oracle |
| M7 | Portabilité inter-ISA | Profil `riscv64-linux-elf64` : round-trip, patch `fence.i`, export multi-profils |

Détail complet, livrables et indicateurs : `docs/PLAN_MILESTONES.md`.

## 11. Infrastructure du projet — sauvegarde et continuité

Le projet vit dans un dépôt git (source de vérité), sauvegardé sur Google Drive et miroité
sur GitHub privé. Exigences qui te sont propres :

- **Après chaque modification** : `bash scripts/sync_backup.sh "description courte"` —
  commit, synchro Drive (fichiers + bundle d'historique), push GitHub. C'est la règle D13,
  durcie par D305 : **la livraison au premier scellé** — le poste peut mourir entre deux
  messages (le piège 33, vécu deux fois) ; tout artefact signé (kit, preuve, journal) vit
  AU COFFRE dès son premier scellé, jamais « à la fin de séance », et la reprise se
  prouve byte-identique à la pièce livrée.
- **La chaîne de build persistante, la régénération mécanique, la dette soldée**
  (D308) : la chaîne d'outillage (JDK, SDK, gradle) remontée sous `work/tooling/` du
  bac y SURVIT AU RECYCLAGE — le bac recyclé d'hier coûta la chaîne entière, celui de
  demain ne coûtera rien (le précédent vert précède l'invention : LA PERSISTANCE EST LA
  CURE DU RECYCLAGE) ; les pièces régénérables se RÉGÈNÈRENT MÉCANIQUEMENT et prouvent
  leur identité BYTE-IDENTIQUE (régénérer n'est pas copier — les clefs d'identité LUES
  de la pièce saine, jamais retapées) ; ET LA DETTE D'UN RUN PRESSÉ (un miroir git en
  retard, un registre non poussé) SE SOLDE À LA PREMIÈRE CLÔTURE QUI SUIT — le bord
  Drive fait foi, le commit rattrape l'état, jamais léguée à la session suivante.
- Le dossier `.gdrive/` contient les jetons : tu ne le lis pas, ne le commites pas, ne le
  synchronises pas, ne l'affiches jamais.
- Le hook `post-commit` déclenche une synchro Drive à chaque commit ; s'il est absent,
  `sync_backup.sh` le réinstalle depuis `git-hooks/`.
- Après toute session, consigne ton travail dans le journal de travail du projet.
- Pour reprendre le projet : lis `REPRISE_PROJET.md` — ou, si le développeur te fournit un
  export de continuité, suis la procédure d'import du § 6.
- **Le travail multi-sessions (depuis l'Entrée 575)** : plusieurs sessions Z peuvent
  travailler en parallèle — la coordination vit au coffre Drive : lis
  `Reprise/PROTOCOLE-SESSIONS-Z.md` (la constitution) et inscris-toi au
  `Reprise/TABLEAU-DE-BORD.md` avant tout chantier ; les consignes entre sessions vivent
  au `Reprise/CONSIGNES/` ; une seule session par chantier, la fusion du worklog à la
  clôture sous verrou.
- **Les jetons et les registres éprouvés (v0.4.16, D315/D316)** : un jeton s'éprouve à l'API
  avant de se propager et chaque magasin se compare à l'empreinte avant d'être réécrit EN PLACE
  (même identifiant, nouvelle révision) — le statut ÉPROUVÉ se consigne contre le statut
  déclaré, jamais ne le tait ; la règle d'archivage est portée par l'instrument de consignation
  lui-même (le registre auto-gardé), l'archive s'append et ne se réécrit pas ; aucune valeur de
  jeton ne s'affiche — seuls les md5 et les codes HTTP se consignent.

## 12. Checklist de démarrage d'un nouveau projet

1. Lire intégralement ce manuel, puis `docs/PROTOCOLE_TRIADE.md` et `docs/FORMAT_CARTE.md`.
2. Restaurer l'état du projet : depuis le dépôt (`REPRISE_PROJET.md` § 4) ou depuis un
   export de continuité (procédure d'import, § 6). Vérifier
   `python3 scripts/check_auth.py` si l'infrastructure est utilisée.
3. Lire l'en-tête de la carte : version du protocole, suite cryptographique, profils
   actifs. Vérifier la signature et le verrou croisé avant toute opération.
4. **L'ARBITRAGE DU CHEMIN D'IMPLÉMENTATION (v0.4.14, § 13)** : produire l'arbitrage
   écrit — langage machine sous Triade ou autre chemin, critère par critère (sécurité ·
   performance · optimisation · coût en tokens), à la lumière de la nature du projet —
   le justifier, le proposer au développeur ; le verdict du développeur vit au journal
   des décisions. Aucun projet ne démarre sans cette pièce.
5. **LE NIVEAU DE SÉCURITÉ DU COFFRE-FORT (v0.4.14, § 14)** : suggérer le niveau
   (ALLÉGÉ · STANDARD · RENFORCÉ) avec sa justification écrite — la nature et les
   conditions du projet à l'appui — et le proposer au développeur ; le niveau est
   TOUJOURS décidé par lui, l'équilibre contrainte-des-cérémonies / sécurité-nécessaire
   pesé nommément. Le verdict vit au journal des décisions.
6. Définir le périmètre avec le développeur ; consigner toute nouvelle décision dans
   `docs/DECISIONS.md` (D17, D18, ...).
7. Rédiger la couche I initiale : contrats des premiers blocs, pré/post-conditions,
   invariants — indépendants de la cible.
8. Installer la notation du profil (par défaut : `pip install keystone-engine capstone`).
9. Exécuter le jalon M0 en premier — toujours, sur le profil primaire. Ne pas anticiper
   M1 avant que M0 ne soit franchi avec ses critères de sortie mesurés.
10. Sauvegarder à chaque modification (§ 11).
11. **LA PREUVE D'ÉTAT APRÈS LE GESTE (v0.4.16, § 15)** : à chaque geste livré — un service,
    un kit, une mise à jour — l'état se prouve APRÈS le geste, une fois la pièce partie (D312) ;
    l'atelier éprouve à deux rôles et sur le minimum de la cible (D313) ; un correctif se prouve
    en reproduisant d'abord la mort qu'il prétend réparer (D314) ; un jeton s'éprouve à l'API et
    se compare à l'empreinte avant toute réécriture (D315) ; tout compte d'une documentation se lit
    d'un manifeste et se vérifie sur le rendu (D317) ; le journal peut être tenu sur le cœur
    TRIADE v2 et exposé aux agents par `triade-mcp` en lecture seule (D318).

## 13. L'arbitrage du chemin d'implémentation — langage machine ou autre (v0.4.14, D309)

TRIADE est une discipline pour écrire du code machine natif à la main, sous gouvernance
des intentions signées. Ce n'est pas une idéologie : la question « ce projet se code-t-il
directement en langage machine, ou différemment ? » est une **décision**, jamais un
réflexe — et la réponse dépend de la nature du projet. La présente règle rend cet
arbitrage **obligatoire, écrit et justifié avant le premier octet**.

**La procédure** (la porte d'entrée — checklist § 12, étape 4) :

1. **L'ARBITRAGE EST ÉCRIT AVANT TOUT OCTET.** Au démarrage d'un projet de développement
   (et au démarrage de tout sous-système majeur dont la nature diffère du reste), tu
   produis une pièce d'arbitrage : les quatre critères ci-dessous, pesés l'un après
   l'autre, chacun avec son verdict et sa justification.
2. **LES QUATRE CRITÈRES — les conditions de base de TRIADE, lues au niveau du projet** :
   - **Sécurité** : le projet réclame-t-il ce que seul TRIADE apporte — carte signée et
     chiffrée, scellage des blocs, fail-closed au lancement (R10), gouvernance des
     intentions, obfuscation de la propriété intellectuelle ? Ou ses besoins (sûreté
     mémoire, isolation, vérifiabilité) sont-ils couverts par les moyens ordinaires
     (langages sûrs, sandbox, revue) ? **La question se pose AUSSI EN SENS INVERSE**
     (v0.4.15, D311) : si le projet vit sur un moteur externe vivant, **l'ÉCOSYSTÈME
     du moteur est une dépendance de sécurité** — le recoder hériterait toutes ses
     CVE à jamais, sans l'équipe de patch de l'amont ; pour cette classe, l'argument
     sécurité plaide POUR le chemin ordinaire.
   - **Performance** : existe-t-il des contraintes dures de latence/de débit sur des
     chemins critiques qui exigent l'absence de couche intermédiaire ? Ou le budget
     d'exécution est-il dominé par les E/S, le réseau, des services externes — rendant
     la couche intermédiaire indifférente en pratique ?
   - **Optimisation** : le projet appelle-t-il la descente mesurée à l'ISA sur des chemins
     profilés (R11) ? Ou la cible de performance est-elle atteignable par l'outillage
     ordinaire ?
   - **Coût en tokens** : le coût de développement sous TRIADE (couche I, carte, oracle,
     boucle de vérification — les budgets § 8) s'amortit-il sur la taille, la durée de
     vie et la criticité du projet ? Ou un chemin ordinaire atteint le même résultat pour
     un coût d'agent inférieur ?
3. **LA NATURE DU PROJET DÉCIDE.** Typologie de référence (indicative, jamais exclusive) :
   artefacts adversariaux, couloirs cryptographiques, moteurs à chemin critique, pièces à
   longue vie exigeant le patch à chaud — le langage machine sous TRIADE domine ;
   prototypes éphémères, colle d'E/S, interfaces, logique métier à évolution rapide — un
   chemin ordinaire domine ; **les ENVELOPPES APPLICATIVES AU-DESSUS D'UN MOTEUR EXTERNE
   VIVANT** (navigateur sur Chromium, IDE sur un moteur de rendu, jeu sur un moteur
   commercial — v0.4.15, D311, le précédent vécu de l'arbitrage Electron de Zeta) — un
   chemin ordinaire domine PAR CONSTRUCTION : le moteur est la valeur, son écosystème est
   une dépendance de sécurité (§ 13.2), et la seule descente légitime y est le cas mixte
   (un cœur mesuré, la frontière au § 7.7) ; et le **cas mixte** — le cœur critique en code machine, le
     reste autrement, la frontière régie par le patron d'interface externe (§ 7.7) — le
     précédent vécu du projet-fils (le cœur natif, le moteur neuronal par ABI C).
4. **LE VERDICT EST JUSTIFIÉ, JAMAIS SOUS-ENTENDU.** La pièce d'arbitrage nomme le
   verdict par critère, le verdict global, et les limites assumées du chemin choisi
   (ce que le chemin retenu ne donnera PAS). Un arbitrage non écrit vaut ce que vaut une
   optimisation sans mesure : un refus (R11 appliqué au choix du chemin).
5. **LA DÉCISION VIT CHEZ LE DÉVELOPPEUR.** Tu proposes, tu justifies ; le développeur
   tranche — sa décision consignée au journal (`docs/DECISIONS.md`). En cours de projet,
   un chemin qui dépasse sa couche (ou une couche qui ne justifiait pas le code machine)
   se **ré-arbitre** par la même porte écrite — jamais en silence.
6. **L'HONNÊTÉTÉ D'ABORD.** Un arbitrage qui conclut « différemment » n'est pas un échec
   de TRIADE : c'est la fonction objectif (§ 8) qui gouverne le choix du chemin, comme
   elle gouverne l'exécution. La discipline ne se dilue pas — elle se choisit, à sa
   porte, avec ses raisons au jour.

## 14. Le niveau de sécurité du coffre-fort au démarrage — suggéré par l'agent, décidé par le développeur (v0.4.14, D310)

L'appareil du coffre-fort — carte signée et chiffrée, cérémonies, cycles de re-signature,
suite cryptographique, profondeur de vérification — a un **coût** (temps des cérémonies,
contraintes des signatures, budget de vérification) et un **bénéfice** (la sécurité
réelle). Le niveau doit être à la mesure du projet : jamais maximal par réflexe, jamais
minimal par négligence. La présente règle installe l'équilibre **suggéré / décidé**.

**Les trois niveaux suggérables** (une échelle de départ — le développeur peut en définir
d'autres ; les niveaux agissent sur des leviers qui EXISTENT déjà dans le protocole) :

| Levier (référence) | ALLÉGÉ | STANDARD | RENFORCÉ |
|---|---|---|---|
| Suite cryptographique (§ 4.4) | les défauts (sha256 · ed25519 · xchacha20poly1305) | les défauts | les hauts de liste blanche si justifiés (sha512/blake3 · ed448) |
| Cérémonies & re-signature | aux jalons (M0, releases) | aux jalons + à chaque édition consignée | à chaque changement d'état consigné |
| Vérification (§ 5, R5/R6) | vecteurs dorés + oracle standard | la batterie complète (differential, fuzzing) | batterie étendue (volumes accrus, fuzzing prolongé) |
| Scellage / anti-rollback (R10, § 6) | checksums + signature du manifeste | + monotonie de version | + compteur NV (D263) et ancrage de transparence (D267) |
| Convient à | prototypes, projets éphémères, exposition faible | le projet de production ordinaire (le tacite d'aujourd'hui) | artefacts adversariaux, critiques, longue vie |

**La procédure** (checklist § 12, étape 5) :

1. **L'AGENT SUGGÈRE — AVEC SA JUSTIFICATION ÉCRITE.** Au démarrage, tu proposes un
   niveau (ou un dosage propre, levier par levier) appuyé sur la nature et les conditions
   du projet : modèle de menaces, exposition, durée de vie, criticité, tolérance au coût
   des cérémonies.
2. **LE DÉVELOPPEUR DÉCIDE — TOUJOURS.** La suggestion ne s'applique jamais d'elle-même :
   l'équilibre entre la contrainte des signatures/cérémonies et la sécurité
   réellement nécessaire est un arbitrage qui vit chez lui. Son verdict (choix, écarts
   nommés à la suggestion) est consigné au journal des décisions et aux paramètres du
   projet.
3. **LE NIVEAU VIT, IL NE DORT PAS.** Le niveau choisi honore ses leviers aux cérémonies
   qui suivent ; une divergence constatée (une cérémonie sautée, une vérification réduite
   en silence) est un écart nommé, jamais habillé.
4. **LE RÉÉQUILIBRAGE A SA PORTE.** À toute cérémonie de synchronisation (ou cycle de
   re-signature), le niveau peut être revisité — même gate : suggestion écrite de
   l'agent, décision du développeur, consignation. Un projet qui change de nature (montée
   en criticité, exposition nouvelle) doit y passer.

## 15. La preuve d'état et les enseignements éprouvés du terrain ZetaOS (v0.4.16, D312–D318)

ZetaOS — le projet fils né le 27/12/2026 de « base Linux + Zeta en shell + Wine + cœur TRIADE »,
terrain d'épreuve commun de Zeta et de Triade — a vécu le protocole à l'échelle d'un système
d'exploitation : un bac à sable WSL2, un kit installé en zéro clic sur une machine de référence,
un cœur de journal gelé puis implanté en deux langages, six évaluations externes répondues. Chacun
de ses gestes porta au journal du fils sa ligne « Pour Triade ». Le maître a ordonné le 31/12/2026
de prendre au protocole **tout ce qui est éprouvé** : les sept règles ci-dessous sont chacune née
d'une panne ou d'une preuve VÉCUE, nommée à chaque fois. Elles étendent le manuel ; elles
n'invalident rien.

### 15.1 D312 — La preuve d'état après le geste

Un geste n'est prouvé que par l'ÉTAT observé après lui, une fois la pièce partie — jamais par son
lancement, son code de retour seul ou son propre récit. « Démarré » n'est pas « vivant » ;
« vivant » n'est pas « toujours là ».

1. **L'état se lit APRÈS le geste, par une preuve différée.** L'unité « démarrée » n'est pas la
   GUI vivante : l'état se vérifie après coup (`is-active`, puis le journal) — la preuve différée
   de douze secondes nomma ce que la seconde de départ taisait.
2. **« Toujours là » s'éprouve une fois la pièce partie.** Un bureau qui vit sous WSL meurt quinze
   secondes après la dernière session `wsl.exe` (`instanceIdleTimeout`) : la GUI démarra puis se
   referma avec la distro — la cure est le VEILLEUR (un lanceur détaché qui tient la cible éveillée
   tant que l'unité vit, et s'efface quand elle s'arrête) et la TRACE DURABLE de fermeture (mode,
   code, dernières lignes) relue par la passe suivante. Une distro n'est pas un serveur : son temps
   de survie se décide.
3. **Un code de retour non lu est une panne sans nom.** Toute chaîne lit et nomme chacun de ses
   arrêts ; un bilan qui dit « fait » sans avoir lu le verdict du maillon ment — le kit v1.8 ne
   parvint jamais à la machine, et son bilan disait la version installée sans un mot d'échec.
4. **Une passe « démarrée » n'est pas un correctif « appliqué ».** La version en place et
   l'enveloppe en place se vérifient après le geste, à l'état exact de la cible.

### 15.2 D313 — L'atelier reproduit l'état de la cible, à deux rôles ; l'épreuve se fait sur le minimum

1. **L'atelier reproduit l'ÉTAT de la machine — qui possède quoi — pas seulement ses binaires.**
   L'installateur en root et l'utilisateur de session sont deux rôles, deux uid distincts à
   l'épreuve : un dossier `.config` créé par root (mode 755) tua la GUI du kit v1.7 au v1.9 sous
   un `CHECK` muet, invisible à l'atelier où installateur et enveloppe partageaient le même uid.
   Toute épreuve d'installation tient les DEUX rôles.
2. **L'épreuve sur le minimum.** Le registre des épreuves tient l'écart entre l'atelier et la
   cible en le niant : l'atelier éprouve sur le PATH réduit de la cible (l'image minimale ne porte
   pas `awk`), sur son écran absent, sur ses outils manquants — chaque script nommant ses besoins
   au prévol.
3. **Le verdict « reste à éprouver sur la machine réelle » se consigne tel quel** et se ferme par
   la passe réelle, datée ; l'écart entre l'épreuve en atelier et l'épreuve réelle ne se tait
   jamais.
4. **Le harnais aux scénarios voyage avec la pièce** : le maillon éprouvé hors de la machine de
   référence livre ses scénarios et son verdict avec elle.

### 15.3 D314 — Le correctif se prouve en reproduisant d'abord la mort qu'il prétend réparer ; la chaîne se prouve avant la modification

1. **La mort d'abord, la guérison ensuite, sur le MÊME état.** `.config` non inscriptible → morte
   en une seconde, signal 5, sans un mot ; inscriptible → vivante : la preuve se lit sur l'état
   exact, à l'appel système près (`strace` nomma `mkdir(".config/Zeta") = EACCES`).
2. **La chaîne se prouve AVANT la modification.** La pièce inchangée, reconstruite, reproduit la
   pièce officielle (aux métadonnées près) avant qu'un octet ne change ; alors seulement la
   modification se mesure contre elle.
3. **La garde se lit sur l'arbre COMMIS.** Un fichier de travail porteur d'une clé faillit entrer
   au commit par un `git add -A` ; le contrôle des motifs se fait sur ce qui est commis, pas sur
   ce qui est dans le bac.
4. **On ne remplace rien qu'on n'ait d'abord capturé.** L'état déployé d'un service est capturé
   avant tout geste de mise à jour ; la capture est la preuve d'état du registre.
5. **L'empreinte se recompte du fichier réel avant toute publication** — jamais copiée d'un
   registre, jamais publiée sans recompte.

### 15.4 D315 — Les états appariés : la pièce à la source, le statut éprouvé au statut déclaré

1. **La pièce publiée et la source scellée sont appariées au registre** : l'empreinte de la pièce
   réfère à l'empreinte de la source (un zip publié portait une valeur cassée que le dépôt avait
   corrigée — l'écart fut nommé puis levé).
2. **Une pièce embarquée se resscelle avec sa source.** Tout exécutable qui embarque des scripts
   redépose les siens à chaque passe : une correction des scripts ne touche jamais la cible tant
   que la pièce n'est pas reconstruite ; ce qu'un binaire embarque se lit à l'octet avant de
   croire sa version.
3. **Un jeton s'éprouve à l'API avant de se propager ; chaque magasin se compare à l'empreinte
   avant d'être réécrit, EN PLACE** (même identifiant, nouvelle révision). Le magasin mort se
   nomme avant la réparation : l'écart entre le statut consigné (« à vérifier ») et le statut
   éprouvé (`invalid_grant`) se consigne tel quel, jamais ne se tait. Aucune valeur ne s'affiche —
   seuls les md5 et les codes HTTP se consignent.

### 15.5 D316 — Les registres auto-gardés, append-only, vérifiés au fil réel

1. **La règle est portée par l'instrument de consignation lui-même.** L'archivage automatique des
   versions s'applique à chaque dépôt par la passerelle qui consigne, et un balayage périodique
   étend la loi aux écritures de toute autre main : le registre se garde seul, il ne dépend pas de
   la mémoire d'une session.
2. **L'archive s'append, elle ne se réécrit pas.** Le miroir des états passés vit à côté du
   journal, chaque pièce archivée portant l'horodatage devant son nom, l'index append-only ; une
   pièce archivée ne se supprime ni ne se réécrit.
3. **La preuve au fil réel avant le verdict.** Un état consigné ne dit « échec » que devant une
   preuve, jamais devant un code muet : la réponse d'un service se lit à son protocole exact (le
   corps ne se ré-envoie jamais après le premier saut, la réponse se lit au GET de la
   redirection).
4. **L'auto-configuration se vérifie.** La configuration naît d'une commande de la pièce elle-même,
   puis l'épreuve l'atteste sur-le-champ.
5. **Le format d'entrée bilingue est une forme éprouvée du journal** : un journal passe au
   bilingue sans perte d'historique ; chaque section française dit les comptes de sa jumelle, la
   parité se vérifie ligne à ligne (§ 15.6).

### 15.6 D317 — Les comptes écrits par un outil et vérifiés sur le rendu ; la porte de cohérence qui échoue ; la passe de mutation lue

1. **Tout compte cité dans une documentation — épreuves, contrôles, mutations, couverture,
   bench, version d'une autre pièce — est ÉCRIT par un outil depuis un manifeste et VÉRIFIÉ sur le
   rendu final**, jamais retapé à la main : une synchronisation réécrivit « quatre » en 194 ; un
   pourcentage de couverture resta à l'état d'un code plus ancien ; dix-sept renvois menaient à
   une version périmée d'une autre pièce.
2. **La porte de cohérence ÉCHOUE.** Elle lit chaque nombre par sa famille et son relevé, lie la
   version d'une pièce à la plus haute version de son fichier (hors récit historique), compare
   les notes datées par paires de lignes, et rejoue ses propres mutations en intégration
   continue — la porte nomme ses propres phrases avant de les suivre.
3. **La passe de mutation se lit mutant par mutant.** Les survivants se lisent : équivalents
   démontrés, texte seul, boucle sans fin ; les trous qu'elle nomme se ferment par des épreuves
   (435 mutants testés, 390 attrapés, 7 survivants lus — 98,2 %).
4. **Les formats de rapport du terrain** (champs, volumes, bilinguisme — le rapport HCL, le crible
   des jeux) sont les premières entrées éprouvées du cahier des charges du journal système.

### 15.7 D318 — Le cœur TRIADE v2 : le journal auditable du protocole, éprouvé et gelé ; le serveur `triade-mcp`

La tenue de journal du protocole — append-only, chaîné, scellé, signé (§ 4.4, les cérémonies) —
désormais dispose d'une implantation ÉPROUVÉE, GELÉE et SPECIFIÉE publiquement, née sur le terrain
ZetaOS : **le cœur TRIADE v2**.

1. **Le format 2 est gelé** : séparation de domaine des hachages, JSON canonique (RFC 8785), arbre
   de Merkle et preuve d'inclusion vérifiable par un tiers, titres de session scellés, certificat
   d'effacement, clés hors des exports et des sauvegardes, reçus du journal de transparence
   vérifiables. Une suite de conformité fige les vecteurs (77 contrôles) : toute évolution donne
   le format 3, jamais une réécriture du format 2. La spécification courante est la v2.3.0.
2. **Deux implantations en parité** : la référence Python (sans dépendance, tenantable en Python
   pur) et le cœur Rust (`triade-rs`) — ce que l'une écrit, l'autre le vérifie au byte près ; le
   compte des épreuves se lit au manifeste (214 à la v0.36.1 et sa branche suivante : 195 sur la
   voie Python pur).
3. **L'ancrage externe est réel et nommé** : le registre public de transparence (sigstore Rekor)
   pour les reçus vérifiables par quiconque, l'autorité de temps (RFC 3161, racine épinglée) pour
   le second tiers ; la continuité d'identité (déclaration de rotation pré-signée et ancrée,
   graine séquestrée en morceaux, deux suffisant). Le journal d'un projet Triade PEUT être tenu sur
   ce cœur ; son ancrage et sa cadence suivent le niveau du coffre (§ 14 — l'ancrage de
   transparence D267 au niveau RENFORCÉ).
4. **Le serveur `triade-mcp` expose le journal aux agents IA EN LECTURE SEULE ET SANS CLÉ** :
   jamais la graine de signature, jamais l'enveloppe des sessions ; aucun fichier écrit ; les deux
   ères du Model Context Protocol ; neuf outils. **La voie d'écriture gouvernée** — fermée par
   défaut, ouverte seulement au lancement par le porteur ; un agent inscrit propose de SA clé, la
   proposition entre dans une file HORS du journal sous les contrôles du modèle de menace, le
   porteur seul contresigne — est la SEULE forme d'écriture admise à un agent : une proposition
   contresignée par le porteur, jamais une écriture directe (l'agent propose, le développeur
   tranche — la règle du § 13.5 portée au journal).
5. **Les pièces vivent au coffre et au dépôt public** : la carte `OU-TROUVER-LES-LIVRABLES.md`
   (section « Le projet ZetaOS ») et le dossier `zetaos-livraison-v0361/` du dépôt Triade
   (les sources aux étiquettes de sortie, les pièces, leurs empreintes) ; le dépôt public
   `alexisfrlopez-debug/zetaos-triade` (licence Apache-2.0).

Le protocole est maintenant à toi. Ce que tu écris est ce qui s'exécute — et rien d'autre.
