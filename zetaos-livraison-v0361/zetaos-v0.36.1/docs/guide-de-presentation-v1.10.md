# ZetaOS — Guide de présentation · Presentation Guide — v1.10

*Le 30 décembre 2026 — le guide de présentation du projet ZetaOS, édition bilingue : ce qu'est ZetaOS, ce qui est prouvé, ce qui est promis, et comment l'essayer. Il remplace la présentation portée par le dossier de conception v1.3 ; le dossier de conception v1.10 est la pièce de référence. La v1.10 consigne la réponse à la quatrième évaluation externe : le vérificateur de cohérence renversé (tout entier et tout nombre en lettres lu, comparé entre le français et l'anglais, sommaire de la compilation vérifié page par page) ; les clefs mises en séquestre à seuil et la rotation d'identité pré-signée ; l'autorité de temps nommée dans la spécification ; l'argument réglementaire daté ; les drapeaux `--allow-x11` et `--backend` soumis au magasin des exceptions ; le second tiers exposé au serveur `triade-mcp`. La v1.9 consigna la réponse à la troisième évaluation externe : les comptes de toutes les pièces écrits par un outil depuis le manifeste et vérifiés aussi sur la compilation rendue ; l'adversaire H (l'hôte et l'agent du serveur `triade-mcp`) modélisé ; le magasin des exceptions à deux étages (système détenu par root, utilisateur confirmé à un terminal) ; le second tiers d'ancrage RFC 3161 ; des vecteurs adversariaux écrits indépendamment de la référence ; les deux précisions de la charte adoptées ; la branche joueurs en maintenance. La v1.8 consigna l'ouverture de la phase 1 (le serveur `triade-mcp` v0.1, l'implantation Rust tenant la suite gelée) ; la v1.6 consigna la réponse à la seconde évaluation externe (format 2 du cœur TRIADE, isolation de l'affichage, vérification par un journal de transparence, clés hors des sauvegardes, chiffres nés d'un manifeste, licence explicite) ; la v1.7 consigne les trois décisions de la direction du 30/12/2026 : deux branches (agents IA, joueurs), la suite de conformité extraite et le format 2 gelé (Rust pour les agents, Python pour les joueurs), la première ancre déposée au registre public. En cas de divergence, la version française prévaut.*

*December 30, 2026 — the presentation guide of the ZetaOS project, bilingual edition: what ZetaOS is, what is proven, what is promised, and how to try it. It replaces the presentation carried by the v1.3 design document; the v1.10 design document is the reference piece. v1.10 records the answer to the fourth external evaluation: the coherence checker reversed (every integer and every number in words read, compared between French and English, the compilation's contents checked page by page); the keys placed in threshold escrow and the identity rotation pre-signed; the time authority named in the specification; the regulatory argument dated; the `--allow-x11` and `--backend` flags subject to the exception store; the second tier exposed to the `triade-mcp` server. v1.9 recorded the answer to the third external evaluation: the counts of every piece written by a tool from the manifest and checked on the rendered compilation too; adversary H (the `triade-mcp` server's host and agent) modelled; the two-tier exception store (a system store held by root, a user tier confirmed at a terminal); the RFC 3161 second anchoring tier; adversarial vectors written independently of the reference; the charter's two clarifications adopted; the gamers branch in maintenance. v1.8 recorded the opening of phase 1 (the `triade-mcp` v0.1 server, the Rust implementation holding the frozen suite); v1.6 records the answer to the second external evaluation: the TRIADE core's format 2, display isolation, verification through a transparency log, keys kept out of backups, figures born from a manifest, an explicit licence. Should the two versions diverge, the French version prevails.*

---

# PARTIE I — VERSION FRANÇAISE

## 1. ZetaOS en une page

ZetaOS est un système hybride : **Linux, le navigateur Zeta comme bureau, les programmes Windows traduits par Proton et Wine, l'intelligence artificielle locale en service de base — et TRIADE, la fonctionnalité principale : un journal d'état chaîné, scellé et signé, jusque dans la mémoire des sessions IA.** La thèse du projet n'est pas de construire un système d'exploitation de plus : chaque brique existe et est libre ; l'inédit est leur combinaison, et le produit réutilisable de cette combinaison est le cœur TRIADE.

<!--stats-->
| **Deux formes · two branches** | **194 + 103 épreuves** | **P0 faite** |
|:---:|:---:|:---:|
| la Couche, sur n'importe quel Linux ; l'Image, immuable et chiffrée ; deux branches sur un cœur · the Layer, on any Linux; the Image, immutable and encrypted; two branches on one core | le cœur TRIADE et la Couche passent leurs épreuves sur Debian 13 · the TRIADE core and the Layer pass their trials on Debian 13 | la phase 0 — TRIADE prouvé avant l'image — est terminée · phase 0 — TRIADE proven before the image — is done |

**Ce que la v1.4 a changé.** Une évaluation externe du dossier v1.3 a relevé des incohérences, des angles morts de sécurité, un cœur TRIADE promis mais non spécifié et des chiffres sans source. Chaque point a reçu une réponse de fond, vérifiée et éprouvée : le modèle de menace est écrit ; les programmes Windows ne tournent plus sous le compte de l'utilisateur ; le shell suit une branche d'Electron supportée et se met à jour indépendamment de l'image ; la question NVIDIA est tranchée ; les chiffres sont sourcés, leurs biais discutés ; et TRIADE est spécifié, implémenté, éprouvé.

**Ce que la v1.8 ajouta — la phase 1 s'ouvre.** Le serveur `triade-mcp` v0.1 est écrit : le journal exposé aux agents IA **en lecture seule et sans clé** (jamais la graine de signature, jamais l'enveloppe des sessions ; aucun fichier écrit ; les deux ères du Model Context Protocol ; huit outils — `journal_verify`, `journal_status`, `journal_read`, `entry_proof`, `verify_proof`, `session_status`, `verify_log_receipt`, `verify_tsa_receipt`). L'implantation Rust du cœur, `triade-rs` (0.1 à sa naissance, 0.2.1 aujourd'hui), **tient la suite de conformité** — 42 contrôles gelés, 24 contrôles adversariaux, 11 contrôles d'identité : 77 contrôles au total, octet pour octet — et vérifie pareil les journaux écrits par l'implantation Python : la preuve par diversité demandée par l'évaluation est faite.

**Ce que la v1.7 décide.** La direction du projet statua le 30/12/2026 : **deux branches sur un cœur** — la branche agents IA (le serveur `triade-mcp` expose le journal aux agents : traçabilité AI Act art. 12, effacement RGPD art. 17) et la branche joueurs (l'Image, la Couche) ; **la suite de conformité du format 2 est extraite et le format gelé** (`conformity/`) : l'implantation **Rust** servira la branche agents, le **Python** éprouvé reste à la branche joueurs, **Go** n'entrera que par adoption conditionnelle ; **la première ancre du projet est déposée au registre public de transparence** (le reçu et la clé publique au dépôt, `docs/ancres-projet/`) et chaque sortie s'y ancrera ; le critère de No-Go de la branche agents est préenregistré (dossier v1.7, chapitre 10).
**Ce que la v1.6 ajoute.** Une seconde évaluation externe a relevé des comptes d'épreuves qui divergeaient entre documents, un affichage non isolé sous X11, des commutateurs qu'un programme du compte pouvait forcer, des serveurs d'IA écoutant sur la boucle sans authentification, un ancrage qui ne reposait que sur la parole du projet, des clés qui pouvaient suivre une sauvegarde et l'absence de licence. Chaque point a reçu une réponse, éprouvée : les comptes naissent d'un manifeste (`docs/manifeste-epreuves.json`) et un vérificateur refuse toute divergence entre pièces ; le bac des applications confinées ne reçoit que le socket Wayland ; plus aucune variable d'environnement ne choisit un mode de sécurité — les exceptions exigent un fichier posé à la main et un drapeau explicite, consignés ; les serveurs d'IA écoutent sur un socket Unix derrière un jeton, jamais en TCP ; le cœur éprouve les reçus d'un journal de transparence public (Rekor) ; les clés ne partent ni en export ni en sauvegarde, et un certificat d'effacement dit le résidu attendu ; le dépôt est sous licence Apache-2.0 ; le format 2 du cœur (séparation de domaine, JSON canonique RFC 8785, arbre de Merkle) est spécifié (`triade/SPEC-v2.md`) ; le critère de No-Go des dix entretiens est préenregistré.

## 2. Le cœur TRIADE : ce qui est prouvé

![Figure 1 — Les deux formes de ZetaOS et la chaîne TRIADE (figure bilingue)](assets/diag_formes.png)

Un journal *append-only* — où l'on n'écrit qu'à la suite — n'est pas inviolable par nature : qui possède le fichier peut le réécrire. TRIADE v2 répond par trois couches, et dit la limite de chacune.

| Couche | Ce qu'elle garantit | Sa limite, dite |
|---|---|---|
| **Chaînage** | Réécriture, réordonnancement, retrait ou insertion d'une entrée : détectés à la vérification | Une fin plus tôt est un état légitime — seul un ancrage externe détecte une troncature de la queue |
| **Scellement signé** (Ed25519, un manifeste par segment) | La réécriture d'un segment entier est détectée | À condition de conserver la clé publique hors de la machine |
| **Ancrage externe** | Une réécriture ou une troncature intégrale est détectée en comparant la tête courante à l'ancre publiée — l'ancre s'écrit hors de l'arbre de la Couche, jamais auprès des clés | À condition de publier l'ancre hors de la machine |
| **Vérification par un tiers** | La soumission de la tête à un journal de transparence public (Rekor) donne un reçu — inclusion, point de contrôle signé, horodatage signé — que `triade verify --against-log` éprouve sans demander quoi que ce soit au projet | Le journal public apprend le hachage de la tête, non son contenu ; la soumission est un geste explicite |

**Les sessions d'IA.** Seuls des textes chiffrés entrent au journal ; chaque session possède sa propre clé, conservée hors du journal. **Effacer une session, c'est détruire sa clé** : les entrées restent — la chaîne demeure intacte — et leur contenu devient illisible pour toujours. Le droit à l'effacement et le journal qui ne réécrit rien ne se contredisent plus. Le titre d'une session est scellé lui aussi ; un **certificat d'effacement** consigne la méthode, le nombre d'octets et le résidu attendu selon le système de fichiers ; et **les clés de session ne quittent jamais la machine** : ni l'export chiffré, ni la sauvegarde distante ne les portent, une restauration rejoue les destructions du journal courant. Une session se **reprend** après un redémarrage ou une coupure : le système la rejoue depuis le journal et dit jusqu'où, à quel hachage, et si la chaîne est intègre. La clef d'identité, elle, est séquestrée hors machine (trois morceaux, deux suffisent) et sa rotation réglée par une déclaration pré-signée et ancrée.

**Les épreuves (194).** Les primitives sont confrontées aux vecteurs officiels des RFC 8032, 8439 et 5869 ; une écriture coupée à n'importe quel octet est rejetée proprement ; un processus tué par SIGKILL en pleine écriture laisse un journal intègre ; deux rédacteurs concurrents ne perdent aucune entrée ; une réécriture, un réordonnancement, un retrait, une troncature et une réécriture intégrale sous une autre clé sont détectés ; la destruction d'une clé rend le contenu illisible sans casser la chaîne. Le budget est mesuré par un protocole publié (`tools/bench-triade.py`, fiche d'environnement dans `docs/bench-triade.json`) : sur le banc du 29/12/2026, environ 8 600 entrées par seconde avec `fsync`, 22 000 entrées vérifiées par seconde, 519 octets par entrée. Les comptes naissent des harnais et sont consignés au manifeste (`docs/manifeste-epreuves.json`) ; 175 épreuves tiennent aussi sur la voie Python pur (`--backend python`), dix-neuf sont sautées et dites ; la **suite de conformité** (`conformity/`) fige les vecteurs du format 2 — gelés le 30/12/2026, juge de paix entre les implantations.

## 3. La Couche : ZetaOS sur n'importe quel Linux

![Figure 2 — Zeta 2.31.0 officiel en mode kiosk dans la session ZetaOS, sur Debian 13 (capture du 29/12/2026, prise avec Zeta 2.31.0 ; la Couche installe désormais Zeta 2.33.0)](assets/zetaos-couche-debian.png)

La Couche s'installe dans le domicile de l'utilisateur, **sans droit administrateur**, sur toute distribution — Debian, Ubuntu, Fedora, Arch, openSUSE, Alpine, NixOS… — avec systemd ou sans, sous X11 ou Wayland. Elle pose le cœur TRIADE, la session de bureau ZetaOS (choisible au gestionnaire de connexion, ou en plein écran dans le bureau courant), le confinement du monde Windows, le mode focus et un diagnostic de posture. Le navigateur vient de la sortie publiée de son dépôt, vérifié à son empreinte.

**La preuve du 29 décembre 2026** : sur une Debian 13 — ni Fedora, ni WSL, ni image immuable, sans session systemd — l'installation se fait en une commande, la session vit avec le Zeta officiel en mode kiosk, et 103 épreuves de la Couche passent (3 sautées, dites : carte son absente du banc, refus sans confinement non tenté faute de pouvoir priver le banc de bubblewrap) : session vivante puis programme qui meurt (code et preuve consignés), politique de confinement, affichage isolé du bac (ni X11, ni D-Bus, ni AT-SPI), ancre hors de l'arbre, altération détectée, clés exclues de la sauvegarde, diagnostic en français et en anglais.

```bash
# la Couche sans le navigateur · the Layer without the browser
./installer.sh --prefix ~/.local --without-zeta
# puis, au gestionnaire de connexion : « ZetaOS » · then, at the display manager: "ZetaOS"
# ou dans le bureau courant · or inside the current desktop
~/.local/bin/zetaos-session --windowed
```

## 4. La sécurité, dite sans rien taire

| Adversaire | Ce qu'il peut tenter | La réponse de ZetaOS |
|---|---|---|
| **Un programme sous le compte de l'utilisateur** | Lire le profil du shell, les clés, les jetons, `~/.ssh` | Confinement **obligatoire** du monde Windows (bubblewrap ou utilisateur dédié) : le profil, le domicile TRIADE et les jetons n'apparaissent dans son espace ; l'affichage est isolé (Wayland seul au bac) ; sans confinement, refus nommé — l'exception exige un fichier posé à la main et un drapeau explicite, consignés, jamais une variable d'environnement |
| **Un attaquant distant** | Atteindre le shell, les services IA locaux, le terminal | Bac à sable Chromium ; services d'IA sur socket Unix et jeton, jamais en TCP ; correctifs du shell sous 7 jours |
| **Un attaquant physique ou maître de la machine** | Lire le disque, réécrire le journal | Chiffrement du disque par défaut (Image), déverrouillage TPM assorti d'un code personnel ; chaînage, scellement signé, ancrage externe ; SELinux appliqué |

Le diagnostic de la Couche (`zetaos-doctor`) dit, sur toute machine, où elle en est : disque chiffré ou non, SELinux ou AppArmor, pilote ntsync, confinement disponible, journal vérifié et signé, branche d'Electron du shell et son statut de support, plancher d'Electron calculé par la date, présence de jetons dans le profil, état réel du bac à sable et défaut d'isolation de l'affichage, résidu d'effacement attendu, lieu et âge de l'ancre, reçus du journal de transparence, clés dans une sauvegarde, âge de la synchronisation, serveurs d'IA et leur mode d'écoute. Un défaut se nomme, ne se tait pas — et vaut un code de sortie non nul.

**Le shell sur une branche supportée — la montée est faite.** La v1.3 figeait Electron 33, une branche hors support depuis avril 2025. Zeta v2.33.0 vit désormais sur Electron 45.8.2, la branche courante, éprouvée par le banc complet du dépôt Zeta (et l'épreuve réelle y a nommé une faute latente que la branche ancienne tolérait en silence) ; le shell se livre séparément de l'image et se corrige sous sept jours.

## 5. Compatibilité et performance : la carte honnête

ZetaOS ne promet ni « 100 % » ni « compatibilité totale ». Sur les bases communautaires (ProtonDB, AppDB), environ neuf jeux Windows rapportés sur dix tournent au moins au niveau Argent — un chiffre qui décrit des rapports de bénévoles, avec son biais de sélection, et que les mesures du projet recoupent à chaque phase. Les anti-cheat noyau restent un mur quand l'éditeur ne les ouvre pas. Les pilotes sont toujours Linux ; NVIDIA est couvert par images (Turing et plus récents par le pilote ouvert, Maxwell à Volta par le pilote propriétaire ; Kepler et avant restent sur Nouveau, avec ses limites).

La performance vise la **parité** avec Windows pour le jeu, mesurée par un protocole publié (double amorçage, cinq jeux, trois passages, médiane). Le surcoût de Wine ne se décrète plus : il se mesure. Le mode focus jeu passe par gamescope, le compositeur du Steam Deck : le shell reste en mémoire, hors du chemin d'affichage — le dossier ne dit plus que le suspendre rend sa mémoire.

## 6. La feuille de route

| Phase | État | Objectif |
|---|---|---|
| **P0 — cœur TRIADE et Couche** | **Faite (29/12/2026)** | TRIADE v2 sur n'importe quel Linux ; la Couche (session, confinement, diagnostic) ; Zeta officiel vivant dans la session |
| **P1 — shell et intégration** | **engagée le 30/12/2026** : `triade-mcp` v0.1 (lecture seule) et `triade-rs` 0.2.1 (la suite gelée tenue, la voie d'écriture portée) | Shell sur branche Electron supportée, livré en couche rapide ; applications natives depuis le shell ; notifications, multi-écran, verrouillage ; services IA branchés sur TRIADE ; dix entretiens utilisateurs, au critère de No-Go préenregistré (dossier v1.10, chapitre 10) ; la branche agents naît : serveur `triade-mcp` minimal et implantation Rust contre la suite de conformité |
| **P2 — image** | À venir | Image dérivée de Bazzite, trois variantes GPU, disque chiffré par défaut, SELinux ; dix jeux de référence |
| **P3 — durcissement, bêta privée** | À venir | Installeur, matrice de machines, 10 à 20 testeurs |
| **P4 — bêta publique** | À venir | Documentation, site, ZetaDB fédérant ProtonDB et l'AppDB |

La phase 0 est inversée par rapport au dossier précédent : la preuve décisionnelle n'est plus une image qui démarre — qu'un week-end suffit à obtenir — mais un cœur TRIADE qui tient ses promesses.

## 7. Les règles permanentes et la gouvernance

Six règles lient ZetaOS à ses deux projets parents, le navigateur Zeta et le protocole Triade : tout chantier leur livre des retombées, mesurées par leur effet chez eux ; TRIADE est la fonctionnalité principale ; le langage est neutre et formel ; tout livrable est bilingue (français, anglais) ; les versions s'archivent automatiquement ; la Couche s'installe au niveau de l'utilisateur sur toute distribution — l'image immuable est l'édition de référence, jamais la condition d'usage. Deux précisions sont **adoptées le 30/12/2026** (la mesure des retombées par leur effet plutôt que leur nombre ; la provenance des pièces comme donnée de confiance) — le dossier de conception v1.10, section 2.3, les expose ; **la branche joueurs passe en maintenance** jusqu'au premier utilisateur externe ; les trois questions que la v1.6 soumettait (le positionnement, les implantations, l'ancrage) sont **décidées le 30/12/2026** : deux branches, Rust et Python (Go conditionnel), la première ancre au registre public ; le critère de No-Go des dix entretiens demeure préenregistré, celui de la branche agents l'est dès maintenant.

## 8. Où tout vit, comment essayer

- **Le code** : dépôt `alexisfrlopez-debug/zetaos` — `triade/` (le cœur v2.1.0, sa spécification `SPEC-v2.md`, ses 194 épreuves — 175 tenables en Python pur), `conformity/` (la suite gelée du format 2), `triade-rs/` (le cœur en Rust — la suite tenue, 77 contrôles), `triade/MCP.md` (le serveur `triade-mcp`), `couche/` (la Couche v1.3.0, ses 103 épreuves réussies — dont les épreuves réelles sous bubblewrap et rclone —, le lanceur `zetaos-mcp` sous bac et le magasin des exceptions à deux étages), `docs/` (dossier de conception v1.10, modèle de menace v1.4, manifeste des épreuves, charte, ce guide), `docs/ancres-projet/` (la clé publique, les reçus des ancres au registre public et à l'autorité de temps), `tools/verif-coherence-docs.py` (l'outil qui écrit les comptes et vérifie les pièces et la compilation), `LICENSE` (Apache-2.0).
- **La documentation** : dossier Drive /ZetaOS — reprise du projet, journal, livrables versionnés, registre des jetons.
- **Essayer** : `python3 tests/run.py` dans `triade/` (`--backend python` pour la voie pure), `python3 conformity/run.py` (la suite gelée), `couche/tests/run-tests.sh` pour la Couche, puis `couche/installer.sh`.

---

# PART II — ENGLISH VERSION

## 1. ZetaOS on one page

ZetaOS is a hybrid system: **Linux, the Zeta browser as the desktop, Windows programs translated through Proton and Wine, local artificial intelligence as a base service — and TRIADE, the main feature: a chained, sealed and signed state journal, down to the memory of AI sessions.** The project's thesis is not to build one more operating system: every brick exists and is free; what is new is their combination, and the reusable product of that combination is the TRIADE core.

<!--stats-->
| **Two forms · two branches** | **194 + 103 trials** | **P0 done** |
|:---:|:---:|:---:|
| the Layer, on any Linux; the Image, immutable and encrypted · la Couche, sur n'importe quel Linux ; l'Image, immuable et chiffrée | the TRIADE core and the Layer pass their trials on Debian 13 · le cœur TRIADE et la Couche passent leurs épreuves sur Debian 13 | phase 0 — TRIADE proven before the image — is complete · la phase 0 — TRIADE prouvé avant l'image — est terminée |

**What v1.4 changed.** An external evaluation of the v1.3 document raised inconsistencies, security blind spots, a TRIADE core promised but not specified, and figures without a source. Every point received a substantive answer, verified and proven: the threat model is written; Windows programs no longer run under the user's account; the shell follows a supported Electron branch and updates independently of the image; the NVIDIA question is settled; figures are sourced, their biases discussed; and TRIADE is specified, implemented, proven.

**What v1.8 added — phase 1 opens.** The `triade-mcp` v0.1 server is written: the journal exposed to AI agents **read-only and keyless** (never the signing seed, never the sessions' envelope; no file written; both eras of the Model Context Protocol; eight tools — `journal_verify`, `journal_status`, `journal_read`, `entry_proof`, `verify_proof`, `session_status`, `verify_log_receipt`, `verify_tsa_receipt`). The core's Rust implementation, `triade-rs` (0.1 at its birth, 0.2.1 today), **holds the conformity suite** — 42 frozen checks, 24 adversarial checks, 11 identity checks: 77 checks in all, byte for byte — and verifies alike the journals the Python implementation writes: the proof by diversity the evaluation asked for is done.

**What v1.7 decides.** The project leadership ruled on 30/12/2026: **two branches on one core** — the AI-agents branch (the `triade-mcp` server exposes the journal to agents: AI Act art. 12 traceability, GDPR art. 17 erasure) and the gamers branch (the Image, the Layer); **the format-2 conformity suite is extracted and the format frozen** (`conformity/`): the **Rust** implementation will serve the agents branch, the proven **Python** stays with the gamers branch, **Go** will enter only by conditional adoption; **the project's first anchor is laid at the public transparency log** (the receipt and the public key in the repository, `docs/ancres-projet/`) and every release will anchor there; the agents branch's No-Go criterion is pre-registered (design document v1.7, chapter 10).
**What v1.6 adds.** A second external evaluation raised trial counts diverging between documents, a display not isolated under X11, switches a program of the account could force, AI servers listening on the loopback without authentication, an anchoring resting on the project's word alone, keys that could follow a backup and the absence of a licence. Every point received an answer, proven: the counts are born from a manifest (`docs/manifeste-epreuves.json`) and a checker rejects any divergence between pieces; the sandbox of confined applications receives only the Wayland socket; no environment variable chooses a security mode any more — exceptions require a file laid by hand and an explicit flag, both recorded; AI servers listen on a Unix socket behind a token, never over TCP; the core verifies the receipts of a public transparency log (Rekor); the keys leave neither in exports nor in backups, and an erasure certificate states the residue to expect; the repository is under the Apache-2.0 licence; the core's format 2 (domain separation, canonical JSON RFC 8785, Merkle tree) is specified (`triade/SPEC-v2.md`); the No-Go criterion of the ten interviews is pre-registered.

## 2. The TRIADE core: what is proven

![Figure 1 — ZetaOS's two forms and the TRIADE chain (bilingual figure)](assets/diag_formes.png)

An *append-only* journal — written only at the end — is not tamper-proof by nature: whoever holds the file can rewrite it. TRIADE v2 answers with three layers, and states the limit of each.

| Layer | What it guarantees | Its limit, stated |
|---|---|---|
| **Chaining** | Rewriting, reordering, removing or inserting an entry: detected at verification | An earlier end is a legitimate state — only an external anchor detects a truncated tail |
| **Signed sealing** (Ed25519, a manifest per segment) | The rewriting of a whole segment is detected | Provided the public key is kept outside the machine |
| **External anchoring** | A whole rewrite or truncation is detected by comparing the current head to the published anchor — the anchor is written outside the Layer's tree, never beside the keys | Provided the anchor is published outside the machine |
| **Third-party verification** | Submitting the head to a public transparency log (Rekor) yields a receipt — inclusion, signed checkpoint, signed timestamp — which `triade verify --against-log` verifies without asking anything of the project | The public log learns the head's hash, not its content; the submission is an explicit gesture |

**AI sessions.** Only ciphertexts enter the journal; each session owns its key, kept outside the journal. **Erasing a session means destroying its key**: the entries stay — the chain stays intact — and their content is unreadable forever. The right to erasure and a journal that rewrites nothing no longer contradict each other. A session's title is sealed too; an **erasure certificate** records the method, the number of bytes and the residue to expect given the filesystem; and **session keys never leave the machine**: neither the encrypted export nor the remote backup carries them, a restoration replays the current journal's destructions. A session **resumes** after a reboot or a cut: the system replays it from the journal and tells how far, at which hash, and whether the chain is intact. The identity key is escrowed off-machine (three shares, two suffice) and its rotation ruled by a pre-signed, anchored statement.

**The trials (194).** The primitives are checked against the official RFC 8032, 8439 and 5869 vectors; a write cut at any byte is cleanly rejected; a process killed by SIGKILL mid-write leaves an intact journal; two concurrent writers lose no entry; a rewrite, a reordering, a removal, a truncation and a whole rewrite under another key are detected; destroying a key makes the content unreadable without breaking the chain. The budget is measured by a published protocol (`tools/bench-triade.py`, environment sheet in `docs/bench-triade.json`): on the bench of 29/12/2026, about 8,600 entries per second with `fsync`, 22,000 entries verified per second, 519 bytes per entry. The counts are born from the harnesses and recorded in the manifest (`docs/manifeste-epreuves.json`); 175 trials also hold on the pure-Python route (`--backend python`), nineteen are skipped and stated; the **conformity suite** (`conformity/`) freezes format 2's vectors — frozen on 30/12/2026, the arbiter between implementations.

## 3. The Layer: ZetaOS on any Linux

![Figure 2 — The official Zeta 2.31.0 in kiosk mode inside the ZetaOS session, on Debian 13 (capture of 29/12/2026, taken with Zeta 2.31.0; the Layer now installs Zeta 2.33.0)](assets/zetaos-couche-debian.png)

The Layer installs in the user's home, **without administrator rights**, on every distribution — Debian, Ubuntu, Fedora, Arch, openSUSE, Alpine, NixOS… — with or without systemd, under X11 or Wayland. It lays the TRIADE core, the ZetaOS desktop session (selectable at the display manager, or full screen inside the current desktop), the Windows world's confinement, the focus mode and a posture diagnosis. The browser comes from its repository's published release, verified at its fingerprint.

**The proof of December 29, 2026**: on a Debian 13 — neither Fedora, nor WSL, nor an immutable image, with no systemd session — the installation takes one command, the session lives with the official Zeta in kiosk mode, and 103 Layer trials pass (3 skips stated: no sound card on the bench, the refusal without confinement not tried for want of depriving the bench of bubblewrap): a session alive then a program dying (code and evidence recorded), confinement policy, isolated display in the sandbox (neither X11, nor D-Bus, nor AT-SPI), anchor outside the tree, alteration detected, keys excluded from the backup, diagnosis in French and English.

```bash
# the Layer without the browser · la Couche sans le navigateur
./installer.sh --prefix ~/.local --without-zeta
# then, at the display manager: "ZetaOS" · puis, au gestionnaire de connexion : « ZetaOS »
# or inside the current desktop · ou dans le bureau courant
~/.local/bin/zetaos-session --windowed
```

## 4. Security, told without hiding anything

| Adversary | What they may attempt | ZetaOS's answer |
|---|---|---|
| **A program under the user's account** | Read the shell profile, the keys, the tokens, `~/.ssh` | **Mandatory** confinement of the Windows world (bubblewrap or a dedicated user): the profile, the TRIADE home and the tokens appear nowhere in its space; the display is isolated (Wayland alone in the sandbox); without confinement, a named refusal — the exception requires a file laid by hand and an explicit flag, both recorded, never an environment variable |
| **A remote attacker** | Reach the shell, the local AI services, the terminal | Chromium sandbox; **AI servers on a Unix socket, reachable on presentation of a token, never over TCP**; shell patches within 7 days |
| **A physical attacker or the machine's owner** | Read the disk, rewrite the journal | Disk encryption by default (Image), TPM unlocking paired with a PIN; chaining, signed sealing, external anchoring; SELinux enforcing |

The Layer's diagnosis (`zetaos-doctor`) tells, on any machine, where it stands: disk encrypted or not, SELinux or AppArmor, the ntsync driver, available confinement, journal verified and signed, the shell's Electron branch and its support status, the Electron floor computed by date, tokens present in the profile, the sandbox's real state and any display isolation defect, the erasure residue to expect, the anchor's location and age, transparency log receipts, keys in a backup, the synchronisation age, AI servers and their listening mode. A defect is named, not silenced — and yields a non-zero exit code.

**The shell on a supported branch — the move is done.** v1.3 froze Electron 33, a branch unsupported since April 2025. Zeta v2.33.0 now lives on Electron 45.8.2, the current branch, proven by the Zeta repository's full bench (and the real trial there named a latent fault the old branch silently tolerated); the shell ships separately from the image and is patched within seven days.

## 5. Compatibility and performance: the honest map

ZetaOS promises neither "100 %" nor "total compatibility". On community databases (ProtonDB, AppDB), about nine reported Windows games in ten run at least at Silver — a figure describing volunteers' reports, with its selection bias, which the project's measurements cross-check at every phase. Kernel anti-cheats remain a wall when the publisher does not open them. Drivers are always Linux; NVIDIA is covered by images (Turing and newer through the open driver, Maxwell to Volta through the proprietary one; Kepler and earlier stay on Nouveau, with its limits).

Performance targets **parity** with Windows for gaming, measured by a published protocol (dual boot, five games, three runs, median). Wine's overhead is no longer decreed: it is measured. The game focus mode goes through gamescope, the Steam Deck's compositor: the shell stays in memory, off the display path — the document no longer says suspending it returns its memory.

## 6. The roadmap

| Phase | State | Goal |
|---|---|---|
| **P0 — TRIADE core and Layer** | **Done (29/12/2026)** | TRIADE v2 on any Linux; the Layer (session, confinement, diagnosis); official Zeta alive in the session |
| **P1 — shell and integration** | **begun on 30/12/2026**: `triade-mcp` v0.1 (read-only) and `triade-rs` 0.2.1 (the frozen suite held, the write path ported) | Shell on a supported Electron branch, shipped as a fast layer; native applications from the shell; notifications, multi-monitor, locking; AI services connected to TRIADE; ten user interviews, under the pre-registered No-Go criterion (design document v1.10, chapter 10); the agents branch is born: the minimal `triade-mcp` server and the Rust implementation against the conformity suite |
| **P2 — image** | Upcoming | Bazzite-derived image, three GPU variants, disk encrypted by default, SELinux; ten reference games |
| **P3 — hardening, private beta** | Upcoming | Installer, machine matrix, 10 to 20 testers |
| **P4 — public beta** | Upcoming | Documentation, site, ZetaDB federating ProtonDB and AppDB |

Phase 0 is reversed from the previous document: the decisive proof is no longer an image that boots — a weekend's work — but a TRIADE core that keeps its promises.

## 7. The permanent rules and governance

Six rules bind ZetaOS to its two parent projects, the Zeta browser and the Triade protocol: every undertaking delivers spin-offs to them, measured by their effect there; TRIADE is the main feature; language is neutral and formal; every deliverable is bilingual (French, English); versions are archived automatically; the Layer installs at user level on every distribution — the immutable image is the reference edition, never the condition of use. Two clarifications are **adopted on 30/12/2026** (spin-offs measured by their effect rather than counted; pieces' provenance as trust data) — the v1.10 design document, section 2.3, sets them out; the three questions v1.6 submitted (the positioning, the implementations, the anchoring) are **decided on 30/12/2026**: two branches, Rust and Python (conditional Go), the first anchor at the public log; the No-Go criterion of the ten interviews remains pre-registered, the agents branch's is pre-registered right now.

## 8. Where everything lives, how to try it

- **The code**: repository `alexisfrlopez-debug/zetaos` — `triade/` (the core v2.1.0, its `SPEC-v2.md`, its 194 trials — 175 holdable in pure Python), `conformity/` (format 2's frozen suite), `triade-rs/` (the core in Rust — the suite held, 77 checks), `triade/MCP.md` (the `triade-mcp` server), `couche/` (the Layer v1.3.0, its 103 passing trials — including the real trials under bubblewrap and rclone —, the sandboxed `zetaos-mcp` launcher and the two-tier exception store), `docs/` (design document v1.10, threat model v1.4, trial manifest, charter, this guide), `docs/ancres-projet/` (the public key, the anchors' receipts at the public log and at the time authority), `tools/verif-coherence-docs.py` (the tool that writes the counts and checks the pieces and the compilation), `LICENSE` (Apache-2.0).
- **The documentation**: /ZetaOS Drive folder — project resumption file, journal, versioned deliverables, token registry.
- **Try it**: `python3 tests/run.py` in `triade/` (`--backend python` for the pure route), `couche/tests/run-tests.sh` for the Layer, then `couche/installer.sh`.
