# JOURNAL DES DÉCISIONS — Projet TRIADE

> Toute décision structurante est consignée ici avec ses alternatives rejetées et sa
> justification rattachée à la fonction objectif (Sécurité > Performance > Optimisation >
> Coût en tokens). Ce journal est la mémoire des arbitrages : toute révision future doit
> soit respecter ces décisions, soit expliciter précisément ce qui les invalide. Rien ne
> se change en silence.

## Décisions de la v0.2 (D1–D10, 25 octobre 2026)

| ID | Décision | Choix retenu | Alternatives rejetées |
|---|---|---|---|
| D1 | Oracle de vérification | Éphémère et obligatoire : régénéré à chaque session depuis la couche I, détruit après usage | Oracle persistant versionné ; aucun oracle (confiance aveugle) |
| D2 | Notation | keystone (assemblage) + capstone (round-trip), in-process, granularité instruction | nasm -f bin ; écriture directe des octets à la main |
| D3 | Couche I | Contrats légers : signatures typées, pré/post-conditions, invariants | Spécification formelle lourde (TLA+, Alloy) |
| D4 | Crypto de la carte | Ed25519 (signature) + XChaCha20-Poly1305 (repos) + Argon2id (dérivation) | AES-GCM ; clés dérivées par SHA-256 nu |
| D5 | Verrou croisé | SHA-256 par bloc scellé + carte signée en entier, vérifiés avant chaque édition et au chargement | Signature du seul binaire |
| D6 | Empreintes par build | Variante unique par livraison : réordonnancement, nops, encodages équivalents | Binaire identique pour tous les destinataires |
| D7 | Appels système | API Windows via IAT (kernel32, ws2_32, Schannel) | Syscalls directs avec table par build de Windows |
| D8 | Granularité des blocs | 32 à 512 instructions, un bloc = une responsabilité, padding de 16 octets ; budgets 40/200 tokens | Micro-blocs (1–8 instructions) ; méga-blocs (plusieurs milliers) |
| D9 | TLS | Schannel (SSPI) au jalon M4 | TLS 1.3 pur implémenté en blocs scellés (reporté en objectif post-M5) |
| D10 | Cible | x86-64, Windows 11, PE32+ écrit à la main, DEP/ASLR/CFG respectés | RISC-V sous QEMU ; x86-64 Linux |

### Développements

**D1 — Oracle éphémère.** Pivot du compromis entre le « 100 % code machine » exigé pour
l'artefact et la sûreté d'exécution. L'implémentation de référence — triviale, lente,
écrite dans un langage sûr — ne sort jamais du laboratoire : elle est régénérée à chaque
session puis détruite. Elle ne dégrade donc ni la performance ni la pureté de l'artefact
livré, tout en attrapant les corruptions mémoire avant le scellage. Sur le plan du coût en
tokens, elle est rentable : régénérer un oracle trivial coûte moins cher que de traquer
une corruption silencieuse dans un binaire déjà scellé.

**D2 — Notation, pas compilateur.** keystone et capstone forment le couple d'assemblage
et de désassemblage de référence : granularité instruction et contrôle octet par octet en
processus, sans fichier objet intermédiaire. Nuance capitale : cette notation n'est pas un
compilateur — aucune optimisation, aucune décision de réécriture ne s'intercale entre ce
que l'agent écrit et les octets produits. Le principe WYSIWYG est préservé intégralement,
et l'artefact demeure le couple octets + carte. nasm en mode binaire plat reste le repli
pour les encodages exotiques que keystone ne saurait pas produire.

**D5 — Verrou croisé.** Répond à la menace spécifique de l'empoisonnement de carte : un
attaquant qui falsifierait les métadonnées ferait travailler l'agent sur des informations
fausses, et pourrait lui faire introduire une porte dérobée en croyant respecter les
contrats. Contre-mesure bilatérale : la carte porte le SHA-256 de chaque bloc scellé, et
la carte entière est signée Ed25519. L'agent refuse toute carte non signée et tout binaire
dont les empreintes divergent ; le binaire, de son côté, vérifie ses propres checksums au
chargement et s'arrête proprement en cas d'écart.

**D7 — IAT plutôt que syscalls.** Les syscalls directs exigeraient une table de numéros
par build de Windows — c'est-à-dire une carte cachée supplémentaire, fragile et coûteuse à
maintenir — pour un gain relevant de la furtivité, hors du périmètre des jalons M0 à M4.
Les appels via l'IAT préservent la compatibilité entre builds et respectent l'ASLR.

## Décisions d'infrastructure (D11–D13, 25 octobre 2026)

| ID | Décision | Choix retenu | Alternatives rejetées |
|---|---|---|---|
| D11 | Architecture de sauvegarde | Git local (source de vérité) + Google Drive (miroir des fichiers + bundle d'historique dans le sous-dossier TRIADE/) + repo GitHub privé | Dépôt Drive seul ; repo GitHub seul ; copie brute du répertoire .git sur le Drive |
| D12 | Gestion des jetons | Stockés dans `triade/.gdrive/` (permissions 600, exclus du dépôt et des synchronisations, jamais affichés) ; récupérés une fois depuis le Drive | Jetons commités dans le dépôt ; jetons dans des variables d'environnement persistées |
| D13 | Sauvegarde systématique | `scripts/sync_backup.sh "message"` après chaque modification ; hook `post-commit` déclenchant la synchro Drive à chaque commit ; push GitHub automatique si remote configurée | Sauvegardes manuelles ponctuelles ; synchronisation par lot en fin de session |

### Développements

**D11 — Trois copies complémentaires.** Le dépôt git local est la source de vérité : c'est
le seul endroit où l'historique est complet et où les opérations atomiques (commit,
rollback) sont natives. Le Drive porte un double miroir : les fichiers en clair
(parcourables depuis n'importe quel navigateur) et `triade-history.bundle`, un bundle git
complet qui permet une restauration intégrale (`git clone triade-history.bundle`) y compris
après perte du poste local. GitHub ajoute un miroir distant versionné, priviligiant la
sécurité par un repo privé. La copie brute du répertoire `.git` a été écartée : fichiers
verrous non cohérents hors d'un système de fichiers local, et restauration non garantie.

**D12 — Jetons confinés.** Les jetons (OAuth Google Drive, GitHub, compte de service)
sont la seule partie du projet qui ne doit JAMAIS figurer dans le dépôt, le bundle ou le
miroir Drive du projet. Ils vivent dans `.gdrive/`, couvert par `.gitignore`, permissions
600. Le script `check_auth.py` permet de les vérifier sans jamais les afficher.
Avertissement maintenu : les jetons ont transité par un dossier Drive partagé par lien —
restreindre le partage ou supprimer les fichiers après vérification (voir
`REPRISE_PROJET.md` § 8).

**D13 — Systématique et idempotente.** La sauvegarde est déclenchée à deux niveaux : le
hook `post-commit` synchronise le Drive à chaque commit (y compris manuel), et
`sync_backup.sh` orchestre la séquence complète commit + Drive + GitHub. La synchronisation
est idempotente (comparaison des empreintes MD5 avant tout transfert) : un double appel ne
coûte rien. Cette redondance est volontaire : elle couvre le cas d'un hook absent (clone
frais), désactivé ou contourné.

## Décisions de la v0.3 (D14–D16, 25 octobre 2026)

| ID | Décision | Choix retenu | Alternatives rejetées |
|---|---|---|---|
| D14 | Universalité | Profils de cible : le cœur du protocole est indépendant de la cible ; chaque plateforme est une instanciation vérifiable de sept éléments (ISA/types, ABI, format, interface système, patch à chaud, notation, padding) ; Windows 11 x86-64 reste le profil primaire de validation | Cibles multiples codées en dur dans le protocole ; couche d'abstraction logicielle « portable » (trahit la fonction objectif Performance) ; rester mono-cible (D10 initial, amendé) |
| D15 | Suite cryptographique | Paramétrable : `algo_hachage` (défaut sha256), `algo_signature` (défaut ed25519), `algo_chiffrement` (défaut xchacha20poly1305) — modifiables par le développeur dans des listes blanches ; choix consigné dans l'en-tête signé de la carte ; empreintes au format préfixé ; changement en cours de projet = re-cryptage atomique | SHA-256 et suite figés ; liberté totale sans liste blanche (affaiblissement possible, contraire à la fonction objectif) |
| D16 | Récupération de la carte | Export de continuité : conteneur unique chiffré (AEAD + Argon2id) et signé, regroupant I, B, C et un manifeste autodescriptif ; procédure d'import en cinq étapes ; l'oracle, éphémère, n'est jamais exporté ; précise R1 — l'interdiction porte sur la livraison avec l'artefact, pas sur la propriété du développeur | Carte non exportable (enfermement de l'agent et du projet) ; export en clair ; export non signé ; export incluant l'oracle |

### Développements

**D14 — Universalité par profils.** L'universalité exigée est structurelle, pas
opportuniste. Le cœur du protocole (règles R1-R10, boucle de mise à jour, vérification) ne
mentionne aucune plateforme — la v0.2 le savait déjà, mais liait la cible au protocole par
D10. D14 amende D10 : la cible Windows 11 x86-64 reste le profil primaire de validation
(l'application pentest y court, jalons M0-M5), mais cesse d'être une limite du protocole.
Exiger sept éléments par profil rend l'extension vérifiable plutôt que déclarative : un
profil incomplet est refusé, exactement comme un build sans carte. La couche I, indépendante
de la cible, s'écrit une fois ; la carte indexe par profil ; chaque profil possède son
binaire et ses empreintes de build. Conséquence sur la feuille de route : M6 change l'OS à
ISA constante, M7 change d'ISA — l'ordre isole chaque variable, et l'oracle, dérivé de I,
valide les blocs de tous les profils sans coût supplémentaire. L'alternative d'une couche
d'abstraction logicielle (bytecode portable, machine virtuelle) est rejetée parce qu'elle
réintroduirait précisément la couche d'exécution intermédiaire que le protocole existe pour
supprimer.

**D15 — Cryptographie paramétrable sous seuil.** La demande de modifiabilité est légitime
— conformité réglementaire (FIPS 140-3, CNSA), résistance anticipée (SHA-3, BLAKE3),
performance (BLAKE3 sur les très gros blocs) — mais une liberté totale ouvrirait la porte
à un affaiblissement contraire à la fonction objectif : un développeur pressé choisissant
MD5 casserait le verrou croisé pour tous les agents qui suivraient. La liste blanche
réconcilie les deux exigences : la volonté du développeur s'exerce entre algorithmes
conformes au seuil (128 bits minimum, collision-résistants, AEAD authentifiés, signatures
déterministes ou hedged). Le choix est consigné dans l'en-tête de la carte, signé avec
elle, et les empreintes sont préfixées (`sha256:…`) : la carte reste autodescriptive pour
tout agent, présent ou futur, et une migration reste lisible par les outils antérieurs. Le
changement en cours de projet est possible par re-cryptage complet — atomique, journalisé,
avec archivage de l'ancienne carte. La dérivation Argon2id n'est pas paramétrable : ses
paramètres de coût sont des planchers, ajustables à la hausse seulement.

**D16 — Export de continuité.** L'interdiction de livraison visait l'artefact destiné aux
tiers, pas la propriété du développeur sur son état de travail. Sans mécanisme de
récupération, la règle créait un enfermement : le projet ne survivrait ni au changement
d'agent, ni au changement de poste — une dépendance inacceptable envers l'outil qui a
généré la carte. L'export de continuité rétablit l'équilibre : chiffré intégralement, il
peut être stocké n'importe où sans exposer la carte ; signé, il est vérifiable à l'import ;
autodescriptif (manifeste : version, suite cryptographique, profils, empreinte racine), il
ne requiert aucune connaissance extérieure. L'oracle est volontairement exclu : éphémère
par conception (D1), il est régénéré depuis I à l'arrivée — l'export n'embarque ainsi aucun
artefact empoisonnable persistant. La procédure d'import en cinq étapes (déchiffrement,
signature, verrou croisé, oracle, reprise) applique au transfert les mêmes garde-fous qu'à
l'édition : rien n'est interprété avant vérification, et l'échec d'une étape est terminal.

## Décision D17 — PDF formel régénéré systématiquement (25 octobre 2026)

| ID | Décision | Choix retenu | Alternatives rejetées |
|---|---|---|---|
| D17 | PDF formel du protocole | `scripts/build_pdf.sh` : empreinte SHA-256 des sources (PROTOCOLE_TRIADE.md, FORMAT_CARTE.md, DECISIONS.md, PLAN_MILESTONES.md, script générateur, couverture) comparée au stamp `.pdf_build.stamp` suivi par git ; toute divergence déclenche la reconstruction complète (validation couverture, rendu vectoriel, corps ReportLab, contrôles qualité) ; intégré à `sync_backup.sh` **avant** le commit — la sauvegarde embarque toujours un PDF synchrone des sources | Régénération manuelle à la demande (risque d'oubli, PDF périmé dans le dépôt) ; génération dans le hook post-commit (trop tard : le commit contiendrait l'ancien PDF, et un échec de build bloquerait la synchro Drive) ; comparaison par dates (mtime : faux positifs au clone et faux négatifs en cas de revert) |

**Développement.** Le PDF de spécification est un artefact dérivé : sa source de vérité
est le markdown du protocole. Laissé à une régénération manuelle, il diverge
inévitablement des sources — un agent reprendrait le projet sur une spécification
périmée, exactement le genre de dérive silencieuse que la gouvernance du projet
interdit. Le mécanisme retenu est volontairement simple et vérifiable : le stamp
contient l'empreinte des sources au moment du dernier build ; il est commité avec le
PDF, si bien qu'un clone frais ne reconstruit pas inutilement (empreintes identiques),
tandis que toute modification réelle d'une source déclenche la reconstruction au
prochain `sync_backup.sh`. La reconstruction échoue bruyamment (validateurs de
couverture, contrôle `pdf_qa`) sans bloquer la sauvegarde des sources : le markdown
est toujours sauvegardé, le PDF retardé est signalé. La même session a corrigé un
défaut latent de numérotation hérité du générateur v0.2 (pieds de page du sommaire :
séquence i, 1, 2, 2 au lieu de i, ii, 1, 2) — l'archive v0.2 a été régénérée à
l'identique (erratum, contenu inchangé) et le générateur v0.3 gèle désormais la valeur
entre les deux phases de construction.

## Décision D18 — Édition académique du protocole : article de recherche v0.4 (26 octobre 2026)

| ID | Décision | Choix retenu | Alternatives rejetées |
|---|---|---|---|
| D18 | Restructuration académique du document du protocole | Réécrire la présentation du protocole en article de recherche IMRAD (`docs/Protocole_TRIADE_v0.4_Article_Recherche.pdf`, 12 p.) : formalisation des couches I/B/C, du verrou croisé (prédicat de cohérence κ), de la fonction objectif lexicographique (ordre ≻_lex) et des règles en système de transitions ; section travaux connexes (dette technique, Design by Contract, AISE) ; étude de cas RoomEq reprise avec questions de recherche et design monocasal déclaré ; menaces sur la validité (Wohlin) dont l'écart conceptuel refactorisation source / génération binaire native ; rapport de vérification interne avant empaquetage (`docs/VERIFICATION_v0.4_Article.md`). Sources LaTeX conservées dans `scripts/article_v04/` (main.tex + 7 sections + refs.bib + cover.html Template 03 + merge_cover.py + verify_article.py) ; régénération manuelle, hors D17. Le noyau normatif du protocole est inchangé — la numérotation v0.4 désigne l'édition du document, le contenu normatif reste celui de la v0.3 | Réviser la spécification v0.3 elle-même (aucun mécanisme nouveau à spécifier : la formalisation est une présentation, pas un changement de règles) ; publier en anglais (la série documentaire du projet est francophone ; les équivalents académiques sont donnés aux premières occurrences) ; intégrer l'article au périmètre D17 (le PDF formel régénéré automatiquement reste la spécification ; l'article, comme la démonstration, se régénère manuellement) |

**Développement.** L'édition académique répond à une évaluation externe du
PDF de démonstration v0.3, qui recommandait de porter le document aux
standards d'un article de recherche de premier plan. La réécriture
restructure sans changer les faits : chaque affirmation de la démonstration
est soit reprise avec sa source (tableaux de mesures), soit explicitement
nuancée dans les menaces sur la validité — le changement de niveau de preuve
le plus important étant la distinction désormais verrouillée entre ce que
l'étude de cas établit (la couche de gouvernance du protocole appliquée à
une instanciation source de la couche B) et ce qu'elle ne prouve pas (le
cœur natif : notation, round-trip, patch à chaud, jalons M0–M7 ouverts ;
les budgets en tokens restent des cibles, pas des mesures). Deux
enseignements issus de la démonstration entrent dans le corps du texte
comme contributions : la cristallisation à pré-versions (-dev.N) et les
reverse-specs. La vérification préalable à l'empaquetage est scriptée
(`verify_article.py` : 44 contrôles — terminologie, structure IMRAD,
références croisées, flottants, anglicismes) et consignée dans
`docs/VERIFICATION_v0.4_Article.md` ; les avertissements résiduels y sont
justifiés un par un (faux positifs bicolonne, typographie française).

## Mode de gouvernance

Une nouvelle décision reçoit l'ID suivant la séquence (D18, D19, ...), la date, le choix
retenu, les alternatives rejetées et un développement si elle engage l'architecture. Une
décision ne se modifie jamais en silence : la révision remplace l'entrée par une note
d'invalidation explicite référençant la décision qui la supplante — D14 (amende D10) et
D15 (amende D5) illustrent la procédure.

## Décisions de la v0.4.0 (D19–D24, 26 octobre 2026) — format normalisé § 15.1 de la spécification

> La révision v0.4.0 est une révision de gouvernance vérifiée : elle convertit en normes les
> pratiques nées de la démonstration RoomEq, étend le modèle de menace et renforce R10, sans
> toucher à la hiérarchie de la fonction objectif ni affaiblir une seule règle. Les entrées
> ci-dessous appliquent le format normalisé défini par D24 (elles font foi pour les entrées
> futures ; les entrées D1–D18 restent au format historique, valide).

### D19 — Couche I normalisée et taxonomie des défauts ; hiérarchie verrouillée

- **Statut** : active · **Date** : 26 octobre 2026
- **Contexte** : la v0.3 décrivait la couche I comme « contrats légers » sans gabarit ; la
  démonstration RoomEq a fixé une pratique (44 spécifications avant le code) et révélé une
  classe récurrente de défauts (contrat non écrit) méritant une taxonomie. Le cahier de
  révision exige par ailleurs que la hiérarchie de la fonction objectif ne soit pas modifiée.
- **Choix retenu** : gabarit normalisé de spécification I (identifiants stables `<DOM>-<NN>`,
  intention, contrat pre/post/inv, cas d'échec nommés, vecteurs de vérification, fixtures,
  provenance, décisions) ; taxonomie T1–T6 des défauts de contrat non écrit avec détecteurs
  et verrous ; la hiérarchie Sécurité > Performance > Optimisation > Coût en tokens devient
  un **invariant de révision** — aucune révision future ne peut la modifier sans invalider
  le protocole entier.
- **Alternatives rejetées** : spécification formelle lourde (TLA+, Alloy — déjà rejetée par
  D3, la légèreté est maintenue) ; gabarit libre par projet (l'expérience montre que sans
  structure, les cas d'échec et les vecteurs ne sont pas écrits) ; modification de la
  hiérarchie (interdite par le cahier de révision, et contraire à l'identité du protocole).
- **Développement** : le gabarit est diffable par construction (une exigence par phrase
  numérotée), ce qui sert directement R2 ; la taxonomie alimente le tableau de bord
  (métrique « défauts ouverts par classe ») et la liste de contrôle de rédaction. Les
  occurrences de référence viennent de la démonstration : seuil 8 (T1+T6), SP_DEVINFO_DATA
  (T2), sanitisation dépendante de l'hôte (T3), parsing pnputil (T4+T5).

### D20 — Menace étendue et R10 renforcée

- **Statut** : active (renforce R10 sans l'amender : l'énoncé v0.3 est un cas particulier
  du nouvel énoncé) · **Date** : 26 octobre 2026
- **Contexte** : le cahier de révision exige un threat model minimal couvrant binaire
  altéré, carte corrompue, rollback non autorisé, agent défaillant, données embarquées
  modifiées et environnement non conforme — et un renforcement de R10 (checksums,
  signature, anti-rollback, fail-closed explicite).
- **Choix retenu** : six menaces ajoutées au modèle (les sept de la v0.3 sont conservées) ;
  R10 devient « échec contrôlé intégré » : checksums par bloc, signature du manifeste de
  build couvrant code et données embarquées, monotonie de version (anti-rollback),
  contrôles de conformité de l'environnement — tout avant l'entrée en exécution, arrêt
  propre immédiat, aucun chemin dégradé. La vérification est strictement locale.
- **Alternatives rejetées** : anti-rollback par contrôle en ligne (le chargement doit
  échouer proprement hors ligne — dépendance réseau interdite) ; exécution en mode dégradé
  après avertissement (violerait fail-closed et la fonction objectif Sécurité) ; extension
  du modèle aux menaces physiques (hors périmètre d'un protocole logiciel).
- **Développement** : la politique précise anti-rollback (registre des versions acceptées,
  stockage du plancher) appartient au profil — c'est le huitième livrable du profil (§ 14).
  Les données embarquées étaient déjà couvertes en pratique par la démonstration (empreintes
  md5 des bibliothèques) : la norme généralise la pratique.

### D21 — R11 optimisation mesurée et journal d'optimisation

- **Statut** : active · **Date** : 26 octobre 2026
- **Contexte** : l'ordre lexicographique place l'optimisation au troisième rang, mais la
  v0.3 n'interdisait pas explicitement l'optimisation prématurée ; la démonstration a
  éprouvé le cas (demande d'« optimisation maximale », honorée par la mesure puis refusée
  comme transformation — décision D15 du dépôt RoomEq).
- **Choix retenu** : règle R11 — toute optimisation exige un hot path identifié par mesure,
  une mesure avant/après consignée et un contrat stable ; l'optimisation prématurée est
  interdite, sa demande refusée et consignée. Instrument : journal d'optimisation au format
  OPT-NN, versionné avec la couche I.
- **Alternatives rejetées** : laisser l'interdiction implicite (l'ordre lexicographique ne
  dit pas quand mesurer) ; autoriser l'optimisation sans mesure sur les blocs cristallisés
  (un bloc cristallisé est précisément celui qu'on ne touche pas sans procédure lourde) ;
  journal facultatif (une exigence non tracée est une exigence affaiblie).
- **Développement** : R11 sanctionne le commit, pas l'intention — la demande peut être
  examinée et refusée sans coût, c'est son écriture permanente qui est gardée. L'entrée de
  référence est la mesure RoomEq : 152× le temps réel, zéro allocation par bloc —
  l'absence de problème de performance est un résultat, pas un échec de l'optimisation.

### D22 — Suite de conformité par profil et parité inter-profils

- **Statut** : active · **Date** : 26 octobre 2026
- **Contexte** : la v0.3 rend l'extension vérifiable (sept éléments par profil, D14) mais
  ne fixe ni suite de tests par profil ni définition formelle de la parité inter-profils —
  les critères M6/M7 étaient dispersés dans la feuille de route.
- **Choix retenu** : chaque profil embarque une suite de conformité vérifiant ses sept
  éléments (ISA/types, ABI, format et protections, interface système, patch à chaud,
  notation, padding) ; un profil sans suite verte n'est pas déclarable supporté. La parité
  inter-profils se définit à contrat constant : même spécification I (à la paramétrisation
  près), oracle mutualisé vert sur les deux profils, verdicts équivalents sur les vecteurs,
  différences documentées dans frag-con — elle se vérifie par exécution, jamais par
  déduction.
- **Alternatives rejetées** : couche d'abstraction pour obtenir la parité « gratuitement »
  (bytecode portable, machine virtuelle — trahirait la fonction objectif Performance,
  déjà rejetée par D14) ; déclaration de support sur inspection (une propriété non
  exécutée n'est pas une propriété) ; parité au niveau octet (les profils diffèrent par
  construction — la parité est au niveau des verdicts).
- **Développement** : la suite est exécutée à chaque cristallisation rc et finale sur le
  profil concerné ; elle devient le critère d'acceptation explicite de M6 et M7 (critères
  de sortie mis à jour dans PLAN_MILESTONES.md, conditions transverses ajoutées).

### D23 — Officialisation des pratiques nées de la démonstration

- **Statut** : active · **Date** : 26 octobre 2026
- **Contexte** : trois pratiques inventées pendant le recodage RoomEq n'existaient pas dans
  la spécification : les reverse-specs (spécifications extraites de l'installateur scellé,
  décision D11 du dépôt), les pré-versions de cristallisation (`-dev.1` pour distinguer
  « vérifié par l'oracle » de « validé terrain ») et le partage de fixtures entre
  consommateurs d'un même contrat externe (parsing pnputil).
- **Choix retenu** : officialisation intégrale — reverse-specs (gabarit § 2.2 + provenance
  + statut « prête »/« validée » ; le recodage d'un binaire scellé ne peut partir que de sa
  reverse-spec validée) ; pré-versions dev.N / rc.N / X.Y.Z avec monotonie (alimente
  l'anti-rollback de R10), immuabilité des balises et progression de contrat par X.(Y+1).0 ;
  fixtures contractuelles portées par la spécification I, toute copie privée étant un défaut
  T5.
- **Alternatives rejetées** : laisser ces pratiques au rang d'usages (un usage non normé
  diverge d'un projet à l'autre — la démonstration elle-même a dû les inventer faute de
  norme) ; exiger le recodage des binaires hérités (contraire à l'esprit : figer la
  connaissance avant de décider) ; pré-versions rc sans suite de conformité (une candidate
  non conforme à son profil n'est pas une candidate).
- **Développement** : la numérotation du protocole passe à trois segments à partir de la
  présente révision, alignée sur le schéma qu'elle définit ; la séquence RoomEq
  (v3.0.0-dev.1 → v3.0.0 → v3.0.1 → v3.0.2) devient l'occurrence de référence du
  mécanisme « échec honoré, balise immuable, patch à contrat stable ».

### D24 — Traçabilité, journal des décisions normalisé et tableau de bord

- **Statut** : active · **Date** : 26 octobre 2026
- **Contexte** : la traçabilité exigence → bloc → test était implicite ; le journal des
  décisions suivait un format de facto sans être normé ; les indicateurs de santé étaient
  dispersés entre la spécification et la feuille de route.
- **Choix retenu** : table de traçabilité I ↔ C ↔ B ↔ tests obligatoire (champ `spec=` dans
  chaque entrée de carte, audit mécanique, refus de build si maillon manquant — l'exception
  visible étant la reverse-spec « prête ») ; format normalisé du journal des décisions
  (ID, date, statut, contexte, choix, alternatives rejetées, amendements, développement ;
  append-only, pas de rétrodatage) ; tableau de bord de conformité unifié — onze métriques
  mesurables avec cibles et sources, généré par l'audit à chaque commit et cristallisation,
  archivé avec la carte. La norme de fragmentation (« aucune opération ne lit tout ») et la
  localisation par intention (interdiction du balayage) sont consolidées au passage.
- **Alternatives rejetées** : traçabilité par balises de code source (duplication de la
  connaissance — défaut T5) ; journal des décisions en prose libre (le format est la
  condition de l'audit automatique) ; tableau de bord déclaratif (une métrique sans source
  de mesure est une opinion).
- **Développement** : la commande d'audit de traçabilité et le tableau de bord sont
  spécifiés dans FORMAT_CARTE.md § 10 ; les budgets tokens (40 / 3 000 / 6 000) restent
  inchangés et passent du statut de cible à celui de métrique instrumentée dès M1. Les
  entrées D19–D24 appliquent le format normalisé et font foi pour les entrées futures.

### D25 — PDF formel v0.4.0 : chaîne LaTeX/Tectonic

- **Statut** : active (amende D17 sur la mise en œuvre, pas sur le principe) · **Date** :
  26 octobre 2026
- **Contexte** : la v0.4.0 étant une révision majeure de la spécification, le PDF formel de
  la version courante doit être régénéré depuis les nouvelles sources ; la chaîne
  ReportLab du générateur v0.3 (1 603 lignes à adapter) doit être remplacée ou portée.
  L'espace de travail dispose depuis l'édition académique (D18) d'une chaîne
  LaTeX/Tectonic éprouvée (polices Liberation, babel français, listings, fusion pypdf,
  QA complète).
- **Choix retenu** : `scripts/spec_v040/` — manuscrit LaTeX monocolonne avec sommaire
  (main.tex + 4 fichiers de sections), couverture académique Template 03 fusionnée par
  pypdf ; `build_pdf.sh` bascule sur cette chaîne et produit
  `docs/Protocole_TRIADE_v0.4.0_Specification.pdf` (archives v0.2/v0.3 conservées, non
  régénérées) ; la liste des sources du stamp couvre les 4 markdown + les 5 .tex + la
  couverture + le script de fusion.
- **Alternatives rejetées** : portage du générateur ReportLab v0.3 (coût élevé, risque de
  régression, bénéfice nul — la source de vérité reste le markdown) ; génération du PDF
  depuis le markdown par conversion automatique (perte du contrôle typographique :
  sommaire cliquable, tableaux normatifs, listings encadrés) ; abandon du PDF formel
  (contr contraire à D17 : un clone frais doit disposer d'un PDF synchrone des sources).
- **Développement** : le principe de D17 est inchangé — empreinte SHA-256 des sources
  comparée au stamp suivi par git, reconstruction intégrale avant chaque commit, échec
  signalé sans bloquer la sauvegarde des sources. Seule la chaîne de production change.

### D26 — Jalon M0 : chaîne artefact implémentée, validée sur le terrain (M0 franchi)

- **Statut** : active · **Date** : 26 octobre 2026 · **Amendée le** : 26 octobre 2026 (validation terrain)
- **Contexte** : la révision v0.4.0 étant scellée, la feuille de route désigne M0 comme
  prochaine étape — prouver la chaîne notation → octets → PE32+ → exécution sans
  compilateur sur le profil primaire `x86-64-win11-pe`, avec carte v0 signée et verrou
  croisé dès le premier octet (R1-R3, R8-R9).
- **Choix retenu** : mise en œuvre complète dans `m0/` — trois spécifications I au
  gabarit § 2.2 (hello-01/02/03, provenance écrite-avant-code), notation x86-64
  keystone à layout fixe documenté (slots de 64 octets alignés 16, padding inter-blocs
  ≥ 16, déplacements RIP calculés une fois pour toutes puis vérifiés
  **sémantiquement** — aucun post-patching, WYSIWYG intégral), éditeur PE32+ écrit à la
  main (DYNAMICBASE + HIGH_ENTROPY_VA + NX_COMPAT, BASERELOC minimal, imports kernel32
  par IAT : GetStdHandle, WriteFile, ExitProcess, 1 536 octets < 4 Kio, déterministe),
  oracle M0 à deux volets régénéré depuis I (round-trip keystone→capstone→keystone
  100 % + 31 verrous structurels : discipline msx64, appels IAT uniquement, frames
  équilibrés, ud2 défensif, cibles RIP exactes), carte v0 complète (en-tête v0.4.0,
  quatre fragments XChaCha20-Poly1305 par Argon2id 64 Mio/3 it + HKDF par fragment et
  génération, signature Ed25519, empreinte racine), verrou croisé en relecture
  indépendante (fail-closed constaté sur falsification d'octet). Balise d'artefact
  `0.1.0-dev.1` consignée au manifeste frag-bld (schéma § 9 : oracle vert, validation
  terrain en attente).
- **Alternatives rejetées** : post-patching des déplacements après assemblage (casserait
  le WYSIWYG et le round-trip — la notation doit être ce qui s'exécute) ; omettre la
  table de relocalisation (DYNAMICBASE sans BASERELOC : ASLR non honoré, contraire au
  profil) ; exécution locale sous émulation wine (pas le critère M0 — la sortie exige
  Windows 11 réel ; la validation locale multi-outils capstone/pefile/objdump suffit à
  la préparation) ; tag git `v0.1.0-dev.1` (une pré-version de développement est un
  usage interne, la balise d'artefact vit dans frag-bld) ; export de continuité dès M0
  (aucune reprise inter-agents à ce stade — première génération).
- **Développement** : résultats mesurés — round-trip 18/18 instructions (100 %),
  oracle structurel 31 verrous PASS, construction 0 erreur/0 avertissement, artefact
  1 536 octets reproductible (sha256 c89e330cd16f3fd48558ed4fdb6708fb671e6d907547d5c1ee28075ffd6507f2),
  concordance de trois validateurs indépendants (capstone, pefile, objdump),
  falsification d'un octet de `.text` détectée par le verrou croisé (exit 1).
  Gestion des clés : phrase maîtresse 128 bits générée et mise en coffre côté
  développeur, graine Ed25519 locale, sel Argon2id déterministe documenté (la
  dérivation reste reproductible depuis la seule phrase). Limites assumées : CFG
  différé à M1+ (exige LOAD_CONFIG/GFIDS conçus pour les appels IAT indirects) ;
  oracle différentiel complet reporté à M1 avec la mini-libc (premier terrain de
  cristallisation) ; perte de phrase = reconstruction de carte possible depuis I+B
  (le projet survit, pas l'historique chiffré). Le jalon M0 sera franchi après
  exécution constatée sur Windows 11 (critère de sortie) ; tout écart se corrige en
  `0.1.0+1` à contrat stable (R4).
- **Amendement — validation terrain (26 octobre 2026)** : le développeur a exécuté
  `hello.exe` sur sa machine Windows 11 (interpréteur `cmd`, copie issue du miroir
  Drive `TRIADE/m0/`) ; sortie constatée à l'identique du contrat :
  `TRIADE M0 : Hello, Windows 11 !`, retour au prompt sans incident. Empreinte de
  l'artefact revérifiée localement après restauration du dépôt : sha256
  `c89e330cd16f3fd48558ed4fdb6708fb671e6d907547d5c1ee28075ffd6507f2`, conforme au
  manifeste frag-bld. Les quatre critères de sortie de M0 sont donc acquis —
  exécution constatée sur Windows 11, round-trip à 100 %, carte signée Ed25519 et
  verrou croisé vérifié, exécutable de 1 536 octets < 4 Kio. **Le jalon M0 est
  franchi** : la chaîne notation → octets → PE32+ → exécution fonctionne de bout en
  bout sans compilateur, le paradigme tient. La balise `0.1.0-dev.1` devient
  candidate à la cristallisation M0 (tag git `v0.1.0` sur demande du développeur,
  R6) ; l'étape suivante est M1 — mini-libc scellée, première cristallisation,
  adresses stables, première mesure effective des budgets tokens. Contrôle
  optionnel laissé au choix du développeur : `echo %ERRORLEVEL%` après exécution
  (attendu : 0).

## Décisions du jalon M1 (D27–D32, 26 octobre 2026)

### D27 — Continuité des clés après réinitialisation du bac à sable : régénération et centralisation

- **Statut** : active · **Date** : 26 octobre 2026
- **Contexte** : deuxième réinitialisation du bac à sable depuis la création du dépôt ;
  les secrets locaux `m0/.keys/` (phrase maîtresse 128 bits, graine Ed25519) sont perdus
  et la carte M0 devient indéchiffrable — le verrou croisé constate l'échec en
  fail-closed, exactement comme prévu. La checklist M1 (REPRISE § 7.2, point 1) exige
  une décision explicite : restaurer depuis le coffre du développeur ou régénérer.
- **Choix retenu** : **régénérer** (option prévue par D26 : « la carte se reconstruit
  depuis I + notation ») et **centraliser** les secrets du projet dans `triade/.keys/`
  (chmod 700/600, `.gitignore`), partagés par toutes les générations de la carte — la
  carte M0 est reconstruite avec la nouvelle lignée et `hello.exe` régénéré
  **byte-identique** à l'artefact scellé (sha256 `c89e330c…507f2` vérifié, preuve que
  la valeur perdue n'était que l'enveloppe chiffrée, jamais le projet). La carte M1
  (génération 1) dérive ses clés de la même phrase par contexte HKDF distinct.
- **Alternatives rejetées** : attendre la restauration depuis le coffre du développeur
  (bloque M1, et rien ne garantit que le coffre a été alimenté avant la perte) ;
  conserver une carte M0 illisible (tableau de bord au rouge, contraire au fail-closed) ;
  dériver les clés d'une phrase mémorisable (entropie affaiblie — les 128 bits
  aléatoires sont conservés) ; modifier le sel Argon2id de M0 (la constante documentée
  reste la référence de la génération 0).
- **Développement** : la nouvelle phrase maîtresse est réaffichée une fois au
  développeur (fin de session M1) avec l'instruction de coffre immédiat — les
  réinitialisations répétées du bac à sable en font la seule protection réelle de la
  continuité chiffrée. L'export de continuité (D16) reste le mécanisme prévu pour tout
  transfert de poste ; sa génération est à la demande du développeur. Le point
  d'attention « clés » de la reprise M0 est levé : `carte_m0.py` est patché pour lire
  `triade/.keys/` (KEYS_DIR), unique modification du module M0 — l'artefact et la
  notation restent intouchés.

### D28 — Jalon M1 : plan d'adressage par zones, carte projet multi-artefacts, mini-libc

- **Statut** : active · **Date** : 26 octobre 2026
- **Contexte** : M1 exige des blocs réutilisables — c'est le premier jalon où un
  binaire (`selftest.exe`) embarque des blocs scellés par un autre (`hello.exe`), où
  la bibliothèque grandit (memset entre en dev.2) et où la carte doit indexer des
  blocs vivant dans plusieurs artefacts.
- **Choix retenu** : un **plan d'adressage par zones** documenté dans `m1/layout.py`
  (source unique partagée par le builder, l'outil d'auteur et l'oracle) — zone io
  0x1000-0x10FF (write@0x1040 et exit@0x1080 réutilisés octet-identiques de M0 ;
  0x1000 et 0x10C0 réservés), zone libc 0x1100-0x17FF (six blocs M1 + réserve pour
  libc-08+, memset y entre en dev.2 sans rien déplacer — démonstration R7 en
  conditions réelles), zone app 0x1800-0x1FFF (autotest, point d'entrée, non scellée) ;
  structures PE héritées de M0 à positions immuables (descripteurs, hint/names, INT,
  IAT@0x20B0, BASERELOC) car les déplacements RIP des blocs scellés l'exigent ; slots
  réservés remplis d'`int3` défensif (R10 à l'échelle du layout). La **carte projet
  génération 1** indexe les blocs des deux artefacts (champ `artefact=` par entrée,
  `role=` pour la localisation par intention) avec numérotation a1xxxx (M0) /
  b2xxxx (M1). Le balisage suit § 9 : `0.2.0-dev.1` (six blocs + autotest 18/18) →
  `0.2.0-dev.2` (+ memset, 21/21) → `0.2.0-rc.1` à la cristallisation.
- **Alternatives rejetées** : déplacer write/exit vers une zone io unifiée (re-liage
  forcée, interdite par R7) ; une carte par artefact (fragmente l'interface unique de
  développement et doublerait le coût de localisation) ; réserver la zone libc à sa
  seule taille initiale (toute croissance déplacerait des blocs scellés) ; IAT
  relocalisée (casserait les octets scellés de M0).
- **Développement** : la démonstration R7 s'appuie sur l'historique git — dev.1 scelle
  six blocs libc + les deux blocs io réutilisés ; dev.2 ajoute memset dans la réserve
  et étend l'autotest (libc-08:R1 → R2, 18 → 21 vecteurs) ; la preuve compare les
  octets des slots scellés entre les deux commits et contre `hello.exe`. L'outil
  d'auteur `outils/auteur.py` fait l'arithmétique d'adresses de l'auteur (étiquettes,
  symboles, déplacements RIP) et émet la notation explicite WYSIWYG — keystone assemble
  seul, le round-trip s'applique à la sortie ; l'outil n'est jamais dans la chaîne de
  build. Trois défauts ont été attrapés par la chaîne de vérification AVANT scellage :
  (1) sémantique d'arrêt de `repe cmpsb` — un désaccord sur le dernier octet laisse
  rcx=0 et ZF=0, le test `test rcx, rcx` concluait à tort à l'égalité (corrigé :
  branchement direct sur ZF) — classe T4 (contrat de l'instruction mal cerné) ;
  (2) clause Q4 de libc-04 irréalisable pour une génération en place — révision du
  contrat à R2 avant scellage (borne dure de douze octets, espace de travail non
  spécifié au-delà du NUL) — classe T2 (contrat écrit impossible) ; (3) constante de
  longueur du préfixe de verdict (22 au lieu de 21 octets) — détectée par l'émulation
  binaire complète — classe T3 (désynchronisation intention/notation). Aucun de ces
  défauts n'a survécu au scellage : l'oracle a payé son coût.

### D29 — Substrat d'émulation de l'oracle différentiel (Unicorn)

- **Statut** : active · **Date** : 26 octobre 2026
- **Contexte** : le protocole exige un oracle différentiel à volume de référence de
  douze mille cas par bloc critique (§ 8), exécuté à chaque session depuis I — mais
  les blocs ciblent Windows 11 : sans substrat d'exécution local, la boucle
  vérifie-puis-écrit (R5) exigerait la machine cible à chaque édition.
- **Choix retenu** : **Unicorn** (émulation x86-64) comme substrat de l'oracle M1 —
  exécution des blocs chargés depuis l'artefat scellé avec entrées aléatoires
  contraintes par les pré-conditions, comparaison à la référence Python dérivée de I
  (valeur de retour, mémoire de destination, curseur d'arène, registres non volatils,
  RSP, intégrité de l'image hors régions autorisées, canari de pile) ; émulation du
  binaire entier avec shim IAT (GetStdHandle/WriteFile/ExitProcess interceptés :
  sortie exacte et code de sortie vérifiés) ; falsification systématique (corruption
  d'octet de code → détection obligatoire, zéro silence). Les graines différencient
  les exécutions : dix vérifications cristallisent un bloc (R6) sans jamais répéter
  les mêmes entrées.
- **Alternatives rejetées** : attendre Windows pour chaque vérification (pas de boucle
  locale, R5 inapplicable, le développeur devient goulot d'étranglement) ; interpréteur
  x86-64 maison (surface d'erreur disproportionnée — l'oracle deviendrait moins fiable
  que le code qu'il vérifie) ; wine (dépendance extérieure non contrôlée, sémantique
  des API divergente, échec silencieux possible) ; QEMU process-level (lourd, pilotage
  complexe pour des appels de fonction isolés).
- **Développement** : l'émulation ne remplace pas la validation terrain (D26) — elle
  la précède et la prépare : l'oracle prouve la sémantique des blocs à chaque session,
  le terrain prouve l'environnement une fois par balise. Les verdicts hachés survivent
  seuls dans frag-prf (D1 : l'oracle est éphémère, régénéré, jamais archivé). La
  baseline d'intégrité de l'image est prise APRÈS résolution de l'IAT (le chargeur
  légitime réécrit l'IAT — mesurer avant produirait un faux positif, découvert et
  documenté pendant la mise au point).

### D30 — Troisième réinitialisation du bac à sable : D27 réappliquée, preuves byte-identiques

- **Statut** : active · **Date** : 26 octobre 2026
- **Contexte** : troisième réinitialisation du poste de développement depuis la création
  du dépôt ; `triade/.keys/` (phrase maîtresse, graine Ed25519 de la lignée D27) est
  perdu, les cartes M0 et M1 du dépôt redeviennent indéchiffrables — le scénario D27 à
  l'identique. La reprise s'est faite par la méthode A (clone du bundle Drive), jetons
  restaurés depuis le dossier « Tokens », remote GitHub reconfigurée.
- **Choix retenu** : réappliquer D27 telle quelle — régénérer la lignée (`triade/.keys/`)
  et reconstruire les cartes depuis I + notation. Les preuves de continuité sont
  constatées : `hello.exe` régénéré byte-identique (sha256 `c89e330c…507f2`) et
  `selftest.exe` régénéré byte-identique (sha256 `8038585b…f3c0`) — les octets scellés
  n'ont jamais dépendu des secrets perdus. Les compteurs de cristallisation repartent
  de 1 (l'ancien frag-prf est indéchiffrable), le protocole R6 exigeant dix
  vérifications de la nouvelle lignée de toute façon.
- **Alternatives rejetées** : restaurer la phrase D27 depuis le coffre du développeur
  (elle ne suffirait pas : la graine Ed25519, jamais confiée, est perdue avec le poste
  — la signature de la carte aurait dû être régénérée dans tous les cas, et l'attente
  bloque le jalon, exactement l'alternative déjà rejetée en D27) ; conserver des cartes
  illisibles dans le dépôt (tableau de bord au rouge, contraire au fail-closed).
- **Développement** : la nouvelle phrase maîtresse est réaffichée une seule fois au
  développeur en fin de session, avec l'instruction de coffre immédiat (D27). Le
  premier **export de continuité** chiffré et signé (D16) est généré dans la même
  session : c'est le mécanisme prévu pour que la perte du poste n'entraîne plus jamais
  celle de la lignée — l'export, conservé dans le coffre, restaure l'état complet sur
  n'importe quel poste conforme.

### D31 — Budget de localisation amendé à 64 tokens : la mesure M1 invalide l'estimation v0.4.0

- **Statut** : active · **Date** : 26 octobre 2026
- **Contexte** : l'instrumentation des budgets (critère de sortie M1, `m1/budgets_tokens.py`,
  tokenizer de référence tiktoken cl100k_base) mesure la ligne de localisation frag-loc
  à 56 tokens en moyenne — au-delà du budget normatif de 40 (spec § 4.3, § 12,
  FORMAT_CARTE § 4.1/§ 7). L'analyse attribue la cause aux deux niveaux : la dérive du
  format M1 (champs `artefact=`, `zone=` ajoutés par D28 sans mesure) ET, plus
  fondamentalement, l'estimation v0.4.0 elle-même — le gabarit canonique du § 4.3,
  pris à la lettre, mesure déjà 43 tokens en cl100k_base : le budget de 40 n'était
  pas atteignable, même avec une conformité parfaite au gabarit.
- **Choix retenu** : **amender le budget à 64 tokens** (spec § 12, FORMAT_CARTE § 4.1/§ 7,
  manuel agent § 4.3/§ 8, PDF formel via D17) ET **alléger le format frag-loc** au
  gabarit § 4.3 strict + `exe=` + `role=` : `zone=` est retiré (dérivable de l'en-tête
  `[zones]`), le suffixe `.exe` devient implicite. Ligne mesurée : 48–55 tokens
  (moyenne 51), marge 13 tokens sous le budget amendé. Les budgets éditer (3 000,
  mesuré 724) et ajouter (6 000, mesuré 1 091) sont inchangés — l'estimation y était
  saine.
- **Alternatives rejetées** : conserver le budget 40 en l'état (inatteignable même par
  le gabarit canonique : une norme que personne ne peut suivre est une non-norme) ;
  raccourcir la ligne sous 40 en retirant `role=` ou `cible=` (la localisation par
  intention exige le nom sémantique, le multi-profils exige le champ profil — rogner
  la sémantique pour 11 tokens inverse la hiérarchie des priorités au profit du coût
  en tokens, dernier des quatre objectifs) ; laisser la non-conformité au tableau de
  bord en attendant la validation terrain (bloque le scellage rc.1 sans apporter
  d'information nouvelle).
- **Développement** : le budget amendé reste un plafond, pas une licence : la mesure
  est consignée dans `m1/budgets.json` (composition détaillée, mesures par bloc) et le
  tableau de bord affiche désormais les trois métriques mesurées avec leurs cibles.
  Le tokenizer de référence (cl100k_base) est documenté dans l'outil et le budgets.json
  pour reproductibilité ; toute future dérive du format frag-loc sera constatée par
  la même instrumentation, désormais obligatoire à chaque scellage rc/final (§ 8.2).

### D32 — Jalon M1 franchi : validation terrain Windows 11 constatée, balise finale 0.2.0

- **Statut** : active · **Date** : 26 octobre 2026
- **Contexte** : dernier critère de fermeture M1 — le constat terrain de
  `selftest.exe` (9 216 o, sha256 8038585b…ff3c0, balise 0.2.0-rc.1, distribué par le
  miroir Drive `TRIADE/m1/`). Le développeur a exécuté l'artefact sur sa machine
  Windows 11 (cmd, `C:\Users\Alek\Downloads>selftest.exe`) : la ligne unique
  `TRIADE M1 : minilibc 21/21 OK` s'affiche à l'identique du contrat libc-08 Q2 —
  c'est le vecteur doré V2 (sortie exacte attendue, N = 21 vecteurs réussis) — puis
  retour au prompt sans incident. Erratum de documentation consigné à cette
  occasion : REPRISE_PROJET § 7.2 et m1/README § validation annonçaient « 21 lignes »
  de sortie ; le contrat Q2 exige une ligne unique « N/21 » suivie de « OK »/« KO » —
  l'artefact et le contrat font foi, les deux documents sont corrigés.
- **Choix retenu** : consigner le constat (présente décision) et sceller la
  **balise finale `0.2.0`** — nouveau mode `build_m1.py --sceller-final` : exige
  cristallisation 10/10 (R6) ET suite de conformité § 8.2 verte, vérifie que la
  balise courante est exactement `0.2.0-rc.1` (fail-closed), bascule la version du
  manifeste frag-bld vers `0.2.0`, re-scelle les quatre fragments et re-signe la
  carte (Ed25519), instrumentation des budgets re-exécutée (D31), tableau de bord
  régénéré. Balise immuable (§ 9) : tout défaut découvert après coup se corrige en
  `0.2.1` à contrat stable (R4). Les quatre critères de sortie M1 et les conditions
  transverses (§ 16) sont acquis — **jalon M1 franchi le 26 octobre 2026**.
- **Alternatives rejetées** : exiger les contrôles optionnels ERRORLEVEL/certutil
  avant le scellage (le verdict est porté par la ligne de sortie elle-même :
  l'auto-test a compté N = 21 et affiché OK ; le code 0 est la post-condition Q3,
  vérifiée par l'oracle à chaque exécution en émulation — reconfirmée à la graine 15
  post-scellage) ; reconstruire l'artefact sous balise 0.2.0 (interdit : la carte
  cristallisée refuse la reconstruction — R6/R10 ; le scellage final ne touche que
  la balise du manifeste, aucun octet du binaire) ; poser un tag git `v0.2.0` sans
  demande du développeur (précédent M0 : la balise d'artefact vit dans frag-bld, le
  tag git viendra sur demande).
- **Développement** : l'écriture du scellage final a révélé un angle mort du
  contrôle anti-rollback de `construire()` : la reconstruction était refusée pour
  une balise `-rc.N` mais autorisée pour une balise finale `X.Y.Z` — corrigé dans la
  même décision : le contrôle refuse désormais toute balise scellée (rc ou finale),
  fail-closed. Export de continuité régénéré sur la lignée 0.2.0 et poussé au
  coffre (racine Drive, D16/D30). Prochaine étape : **M2** — patch à chaud sur
  serveur TCP écho, le jalon de vérité du protocole (élément 5 de la suite de
  conformité § 8.2).

### D33 — Ouverture M2 : plan d'adressage étendu, couche I et notation posées

- **Statut** : active · **Date** : 26 octobre 2026
- **Contexte** : reprise du jalon M2 (patch à chaud, serveur TCP écho). La session
  d'ouverture a produit la couche I complète (quatorze spécifications : tcp-01 à
  tcp-12 + tcp-08:R2 en croissance + libc-09 dans la réserve prévue) et la notation
  des treize blocs embarqués plus libc-09, avec la chaîne build/oracle/carte — sans
  encore exécuter la construction (interruption de session). La présente décision
  sécurise l'état intermédiaire et consigne le plan d'adressage sur lequel la
  couche I s'appuie déjà.
- **Choix retenu** : étendre le plan D28 par une quatrième section `.text2` RX
  @ 0x4000-0x4FFF (zones net 0x4000, thr 0x4300, tramp 0x4400, echo 0x4600 avec
  croissance 0x4680, srv 0x4800) ; l'ensemble d'imports kernel32 passe de 3 à 10
  entrées et ws2_32 rejoint les imports (D7) — l'INT kernel32 déménage de 0x2090 à
  0x2110 (donnée pure, aucun octet de code ne la référence : relocation sans effet
  R7) ; l'état serveur vit en .data @ 0x3800+, la zone curseur+arène (0x3000-0x37FF)
  restant à l'identique. Carte génération 2 : 14 blocs nouveaux c30001-c30014,
  artefact #3 echo.exe, blocs M0/M1 réembarqués octet-identiques à leurs adresses
  historiques (R7). Discipline M2 : composition sur pile privée par thread (zéro
  état partagé hors section critique du journal), libc-09 livrée comme primitive
  scellée pour M3+ (aucun appelant dans echo.exe).
- **Alternatives rejetées** : étaler .text (impossible : 0x1000-0x1FFF scellé M1,
  R7 interdit tout déplacement) ; créer un domaine nouveau par bloc réseau (le
  registre figé § 2.1 étend le domaine `tcp` réservé M2 — un domaine unique garde
  la traçabilité I↔C lisible) ; committer la couche I sans décision (le journal
  d'abord : l'état intermédiaire est consigné AVANT la sauvegarde, pas après).
- **Développement** : la construction dev.1, l'oracle et le scellage restent à
  exécuter — la présente décision borne l'état : couche I et notation posées,
  construction non encore exécutée, aucun verdict émis. La session suivante
  exécute `build_m2.py --phase 1` et consigne les verdicts réels.

### D34 — Auto-hébergement de l'agent : profil Linux ouvert, échelle d'auto-hébergement

- **Statut** : active · **Date** : 26 octobre 2026
- **Contexte** : demande du développeur : l'agent utilise TRIADE pour son propre
  travail et pousse l'expérience « jusqu'à remplacer Python », « au plus bas niveau
  possible avec l'architecture matérielle », en créant sa propre méthode si
  nécessaire — l'expérience nourrissant l'évaluation du protocole. Fait terrain
  déterminant : l'environnement d'exécution de l'agent est une machine Linux
  x86-64 sur laquelle l'agent peut écrire et exécuter des ELF64 natifs (sonde
  validée : ELF minimal de 159 octets, en-têtes écrits à la main, appels système
  directs, exécution constatée sortie exacte) — l'agent est donc SON PROPRE
  TERRAIN sur ce profil, capacité qu'aucun jalon du plan actuel n'exploite avant
  M6. Le CPU expose par ailleurs SHA-NI et AVX2 (optimisation future, R11).
- **Choix retenu** : ouvrir le profil `x86-64-linux-elf64` par anticipation
  restreinte sur M6 (la demande du développeur prime sur l'ordre des jalons ; les
  critères de sortie M6 complets — diff nul sur la couche I, parité inter-profils —
  restent soumis à l'achèvement de M2-M5 : le présent périmètre est l'auto-hébergement
  de l'agent, pas le jalon M6). Méthode créée : **l'échelle d'auto-hébergement** —
  échelon 1, exécution native (les outils de l'agent tournent en code machine nu
  sur son propre terrain) ; échelon 2, vérification native (hachage et signature
  vérifiés par des blocs TRIADE) ; échelon 3, assemblage natif (un assembleur en
  notation remplace keystone pour le sous-ensemble du projet) ; échelon 4, fermeture
  de boucle (l'assembleur natif assemble ses propres blocs, byte-identique — le
  berceau Python devient vérificateur externe optionnel). Premier artefact :
  `hachoir` (m6/), hacheur SHA-256 natif conforme FIPS 180-4 — neuf blocs, domaine
  nouveau `ah` (registre figé étendu), sortie au format sha256sum (remplaçant
  direct), lignée carte propre (génération 1 auto-hôte, sel de dérivation distinct,
  clés projet partagées D27), ABI SysV + interface noyau (le piège miroir de msx64 :
  4e argument syscall en r10, rcx/r11 détruits — spécifié dans la couche I). La
  preuve d'environnement du profil Linux est produite par l'agent et vérifiable par
  le développeur par re-exécution.
- **Alternatives rejetées** : attendre M6 dans l'ordre strict (l'expérience
  d'évaluation demandée par le développeur produirait ses données après quatre
  jalons : la boucle de rétroaction du protocole serait allongée pour rien) ;
  écrire l'outillage de l'agent en scripts non balisés (viole R1-R3 : chaque octet
  produit par l'agent doit vivre dans la carte — l'auto-hébergement n'est pas une
  exception à la discipline, c'est son terrain d'épreuve le plus strict) ; utiliser
  un compilateur pour l'outillage (un compilateur est précisément ce que TRIADE
  n'utilise pas : le berceau Python reste toléré comme outil d'amorce, il sera
  rétrogradé échelon par échelon, jamais remplacé par un autre traducteur opaque).
- **Développement** : l'échelle est le protocole d'évaluation de l'expérience :
  chaque échelon franchi doit être mesuré (budgets tokens D31, temps d'exécution,
  lignes de notation) et consigné — l'expérience alimente la spécification (les
  budgets « ajouter » seront mesurés sur des blocs réellement écrits par l'agent
  pour lui-même, première mesure auto-référentielle du projet). Le plancher
  d'accès matériel de l'agent est documenté sans détour : ring 3, appels système
  bruts, ELF écrit à la main — l'anneau 0 (MSR, tables de pages, firmware) n'est
  pas accessible depuis le bac à sable et le protocole ne le prétend pas
  (« le protocole ne promet pas, il vérifie » — réciproquement, il n'imagine pas,
  il constate).
  **Échelon 1 FRANCHI le 26/10/2026 (journal 20)** : hachoir 0.7.0-dev.1 scellé
  (9 blocs, 1 149 o de code, 12 288 o d'ELF64 écrit à la main, oracle natif
  20 cas + falsification 27/27, cristallisation 10/10, carte génération 1 au
  sel distinct). Mesures : hachoir 0,0048 s vs sha256sum 0,0025 s sur 1 Mo
  (ratio 1,9, SHA-NI non implémenté — R11) ; budgets tokens 8 774 (specs) +
  5 099 (notations livrées) ; build + oracle natif 30,5 s. Premier usage
  auto-référentiel effectif : les empreintes des artefacts du projet sont
  désormais produites par hachoir (parité sha256sum octet-identique constatée
  sur hello.exe/selftest.exe/echo.exe). Leçons versées à l'évaluation : la
  discipline a attrapé sur l'outil de l'agent DEUX défauts livrables (rol/ror :
  digest faux partout ; jbe/jb : crash sur toute taille multiple de 64) que
  l'œil de l'auteur avait ratés — l'écart « intention écrite vs octets exécutés »
  ne se ferme que par l'exécution, jamais par la relecture.
  **Échelon 2, PHASE 1 le 26/10/2026 (journal 21)** : sceau 0.8.0-dev.1 scellé
  (m7, 8 blocs notés dont 3 héritages hachoir OCTET-IDENTIQUES aux mêmes
  adresses, 355 instructions, 1 411 o de code, 16 384 o d'ELF64, oracle natif
  21 cas + falsification 28/28 zéro silence, cristallisation enclenchée,
  carte génération 1 au sel lignée sceau). SHA-512 natif écrit à la main —
  le moteur de hachage d'Ed25519 — et mode diagnostic --hacher (ligne
  sha512sum exacte). Mesures : sceau 0,0031 s vs sha512sum 0,0034 s sur
  1 Mo (ratio 0,91, PLUS RAPIDE que l'outil système : les 80 rondes u64
  occupent exactement les registres 64 bits) ; budgets mesurés : specs 17
  blocs 16 081 tok, lignée phase 1 9 171 tok. Usage auto-référentiel 512
  bits : empreintes des cinq artefacts par sceau, parité exacte. Trois
  défauts corrigés (offset structurel W[i-7] lu en W[i-11] — la leçon C1
  étendue aux constantes d'adressage ; étiquette de boucle déplacée —
  les ADRESSES du savoir-faire font foi, pas sa lecture ; ombre de
  variable dans l'outil de falsification). Les specs des 12 blocs restants
  (corps f25519 radix 2^51, edwards25519 projective complète, vérificateur
  RFC 8032) sont POSÉES écrite-avant-code — dev.2+ : notations, oracle
  contre Python rétrogradé en RÉFÉRENCE, puis vérification des cartes du
  projet par code machine nu.

### D35 — Défaut champ IAT ws2_32 dans echo.exe 0.3.0-rc.1 : correctif rc.2 et démonstration graphique en un clic

- **Statut** : active · **Date** : 27 octobre 2026
- **Contexte** : demande du développeur : un `.exe` à interface graphique réalisant
  la démonstration complète M2 « en un clic », TRIADE utilisé partout où possible,
  chaque expérience servant à améliorer le protocole en continu. La revue croisée
  préalable à toute réutilisation des blocs scellés (discipline R7 : vérifier les
  octets avant de les embarquer) a exposé un défaut livrable dans `echo.exe`
  0.3.0-rc.1 : le descripteur d'import ws2_32 porte `FirstThunk = 0x22A0` alors que
  la notation scellée appelle les slots `0x2300-0x2348` — dans le binaire livré,
  ces slots contiennent des zéros. Le chargeur Windows résout les adresses à
  l'adresse pointée par `FirstThunk` : au premier appel `WSAStartup` (tcp-01),
  l'exécutable effectue `call qword ptr [0x2300]` = `call 0` et se termine sur
  violation d'accès — immédiatement APRÈS la bannière, qui s'imprime avant
  l'initialisation réseau. Le constat terrain du 26/10 était donc PARTIEL au sens
  strict : il prouvait la bannière et la porte R10 (kernel32 : descripteur FT
  0x20B0 correct), pas le service. L'oracle ne pouvait pas attraper le défaut :
  ses shims écrivaient directement aux adresses `IAT_SLOTS` (0x2300+), modélisant
  un chargeur qui écrit là où le code appelle — une hypothèse d'environnement
  fausse, invisible différentiellement puisque partagée par l'oracle et le défaut.
- **Taxonomie (T1-T6)** : défaut de type **T3** (contrat incohérent entre couches) —
  la couche I du profil déclare l'IAT ws2_32 aux slots 0x2300+ (I1 de tcp-01) mais
  le binaire livré ne satisfait pas la pré-condition de résolution du chargeur
  (FirstThunk ≠ slots appelés) ; aggravé d'un **défaut d'oracle** (modèle
  d'environnement non dérivé de I : la correspondance descripteur→slots n'était
  vérifiée par personne — la leçon D34 « l'écart ne se ferme que par l'exécution »
  s'applique aussi au modèle du chargeur).
- **Choix retenu** : (1) correctif `0.3.0-rc.2` à contrat stable (R4) —
  `FirstThunk` ws2_32 réaligné sur 0x2300, pré-IAT posée aux slots appelés
  (convention kernel32), hints ws2_32 déménagés 0x2310 → 0x2360 et version u64
  0x00030002 → 0x00030003 (monotonie R10) : le diff est intégralement en `.rdata`,
  données pures, AUCUN octet de code ne bouge (R7 préservé, tranches tcp
  octet-identiques) ; le garde-fou anti-rollback est amendé pour autoriser
  exactement rc.1 → rc.2 (toute autre reconstruction reste interdite) ; l'oracle
  gagne un verrou « chargeur réel » : chaque descripteur d'import doit avoir son
  `FirstThunk` sur les slots que la notation appelle (fail-closed sur la
  divergence oracle/terrain). (2) La démonstration demandée devient le véhicule de
  validation du correctif : `demo.exe` (jalon démo, `demo/`), exécutable
  WINDOWS_GUI PE32+ à la main embarquant les blocs scellés M0/M1/M2
  octet-identiques (io, libc, tcp-01..09, tcp-11, staging echo v2) + neuf blocs
  nouveaux `win-01..win-09` (fenêtre, boucle de messages, procédure, journal
  graphique, autotest porte R10+libc, client TCP, serveur d'acceptation,
  scénario complet) — un clic exécute : porte R10 → vecteurs libc → mécanique
  patch/rollback hors réseau → serveur écho local → client → boucle § 5 complète
  (patch EN PRODUCTION pendant le trafic, retour arrière, vérifications byte à
  byte) → arrêt propre. Sous-système WINDOWS_GUI (le journal TCP hérité échoue
  proprement sans console ; handles stdout/stdin mis en cache si une console
  existe). Imports étendus : user32 ×14, gdi32 ×1, kernel32 ×11 (+GetModuleHandleW),
  ws2_32 ×11 (+connect) — l'IAT ws2_32 de la démo porte le correctif D35 dès la
  première génération.
- **Alternatives rejetées** : garder 0x22A0 comme FirstThunk et réécrire la
  notation des six blocs tcp vers 0x22A0 (interdit : R7 — déplacer les cibles
  d'appels IAT des blocs scellés ; et le désordre table/slots serait persistant) ;
  corriger seulement la démo et laisser rc.1 en référence (rejeté : la balise de
  référence du jalon de vérité ne peut pas porter un artefact qui crash au premier
  appel réseau — la correction est précisément le mécanisme prévu par R4) ;
  rétrograder le défaut en « note » sans nouvelle pré-version (rejeté : le scellage
  final 0.3.0 exige un artefact sain ; toute balise est immuable mais la lignée
  avance — dev.1 → dev.2 → rc.1 → rc.2).
- **Développement** : le correctif et la démo sont consignés au journal de travail
  (entrées 22-23) ; la cristallisation rc.2 repart à zéro (10/10 exigés avant
  scellage, R6) ; la suite de conformité est re-exécutée au scellage. La preuve
  terrain complète (écho + patch + rollback + console) sera fournie par la
  démonstration graphique elle-même, en un clic, sur la machine du développeur.

### D36 — demo.1 fenêtre vide : divergence notation/spec WM_SIZE, correctif demo.2 et trace terrain (journal fichier)

- **Constat** (terrain Windows 11) : demo.exe 0.3.0-demo.1 s'exécute sans
  erreur mais la fenêtre paraît VIDE — ni journal ni bouton, la démonstration
  en un clic est inopérante et MUETTE : aucune trace d'exécution n'existe
  (« il faudrait que tu puisses obtenir les logs de l'exécution de demo.exe »).
- **Diagnostic** : win-04 (WM_SIZE) lisait `RECT.top` (`[rsp+0x24]`,
  toujours 0 côté client) comme LARGEUR au lieu de `RECT.right`
  (`[rsp+0x28]`) → MoveWindow(largeur = -16) sur journal et bouton →
  contrôles créés puis rendus invisibles au premier redimensionnement (WM_SIZE
  est envoyé PENDANT CreateWindowExW). La spec win-04:R1 exigeait déjà
  « (8, 8, w-16, h-56) » : la spécification était JUSTE, les octets étaient
  faux — troisième divergence de la classe « mauvais champ / mauvais slot »
  (après W[i-7] du SHA-512 m7 et l'offset .rdata M0). L'oracle durci en a
  révélé une QUATRIÈME sur le même gestionnaire : nHeight recevait `bottom`
  et bRepaint `bottom-56` (slots intervertis — la hauteur du journal
  débordait sous le bouton).
- **Pourquoi l'oracle R1 est resté vert** : (1) la coquille GUI (win-01..04)
  n'était JAMAIS exécutée — seuls win-05..win-10 l'étaient, le scénario étant
  appelé directement : l'écart « blocs de preuve testés / habillage non
  testé » était structurel ; (2) le shim MoveWindow retournait 1 sans
  examiner les arguments — un témoin muot ne prouve que l'appel, pas la
  géométrie ; (3) le shim GetClientRect écrivait le RECT dans rcx (hwnd) au
  lieu de rdx (lpRect) — défaut latent jamais déclenché faute d'exécution.
- **Correctif (demo.2, 0.3.0-demo.2, u64 0x00030102)** :
  1. win-04:R2 — lecture `RECT.right`, nHeight = h-56, bRepaint = 1 ;
     création de contrôle nulle → fail-closed tracé (retour -1 : une vitrine
     sans contrôle est un mensonge muet, R1 la tolérait, D36 la refuse) ;
  2. win-11:R1 (nouveau bloc) — journal FICHIER `demo_journal.txt` posé à
     côté de l'exécutable : init paresseuse (GetModuleFileNameA + scan
     arrière du séparateur + memcpy libc-01 scellé + CreateFileA
     FILE_APPEND_DATA | CREATE_ALWAYS), trois modes (ligne ASCII ; préfixe +
     décimal via itoa libc-04 scellé ; UTF-16 → Latin-1 avec 0x2192→'>' et
     ≥0x100→'-', CRLF idempotent), FlushFileBuffers à chaque ligne (trace
     survivant à un crash), échec → handle -1 puis re-tentative, append
     atomique multi-threads ;
  3. win-05:R2 — miroir fichier de chaque ligne d'écran (l'écran D'ABORD :
     la démonstration reste regardable même si le fichier est impossible) ;
  4. win-02:R2 — L00 « demarrage » AVANT tout appel GUI (le fichier existe
     dès la première seconde : un crash précoce laisse une trace), L01 après
     création, LKO…gle=NN à l'échec (GetLastError AVANT MessageBoxW) ;
  5. imports kernel32#2 — descripteur dédié @0x2080 (l'ancien terminateur,
     le marché s'étend en place), FT 0x2E80 (slots appelés, D35), hints dans
     les interstices libres : l'IAT kernel32 historique 0x20B0 reste INTACTE
     (R7, zéro octet scellé déplacé) ;
  6. re-planification — win-09 déménagé en .text2 @0x4C00 (ré-assemblé, spec
     R1 inchangée), table R10 à 29 entrées, R_VERSION 0x2610→0x2628, R_ANCRE
     0x2620 inchangé (l'ancre de win-06 reste stable).
- **Oracle durci (l'acquis principal)** : la coquille GUI est exécutée du
  point d'entrée à ExitProcess — RegisterClassExW VALIDÉ (cbSize, wndproc
  dans l'image, nom de classe), CreateWindowExW top-niveau dispatche
  RÉELLEMENT WM_CREATE puis WM_SIZE à la procédure (appels imbriqués :
  sauvegarde/restauration du contexte complet, pile séparée), invariant
  géométrique MoveWindow (x, y ≥ 0 et largeur, hauteur > 0, rejet sinon) +
  géométrie exacte (journal (8, 8, 764, 504), bouton (8, 516, 764, 36)),
  journal fichier exact dans l'ordre L00→L02→L01, clic unique (spawn UNE
  fois, EnableWindow FALSE, L03, second clic ignoré), échec piloté (classe
  en échec → MessageBoxW + LKO gle=87 + sortie 1), FALSIFICATION RECT :
  l'octet 0x28 réécrit en 0x24 (le défaut originel) DOIT faire échouer
  l'oracle. Verdict : 73 cas verts (49 avant), structurel 541, falsification
  28/28, carte re-scellée + verrou croisé R8 vert.
- **Enseignements protocolaires (boucle d'amélioration continue)** :
  (a) un shim sans invariant est un témoin muet — toute API simulée doit
  REJETER les arguments impossibles, pas seulement constater l'appel ;
  (b) l'oracle doit exécuter la chaîne COMPLÈTE du point d'entrée à la
  sortie, pas seulement les blocs porteurs de preuve ;
  (c) les divergences notation/spec « mauvais champ/mauvais slot » se
  détectent par les DONNÉES traversant les frontières (le RECT lu doit
  redevenir la géométrie attendue), jamais par le seul flux d'appels ;
  (d) l'outil auteur gagne les symboles LEN_* (longueurs dérivées du plan :
  zéro comptage manuel) et 16 passes de point fixe (frontière rel8 des
  sauts courts).
- **Alternatives rejetées** : attacher une console (AllocConsole) pour la
  trace — contredit la démonstration graphique et ne survit pas à un crash
  du processus ; journal dans %TEMP% — introuvable pour l'utilisateur, le
  fichier à côté de l'exe est immédiatement visible ; tracer seulement
  depuis le scénario (win-09) — les échecs PRÉCOCES (création de fenêtre)
  précèdent tout clic, le journal doit exister dès la première seconde ;
  GetModuleFileNameW + conversion — GetModuleFileNameA suffit (chemin ASCII).
- **Développement** : entrée 23 du journal de travail. Validation terrain
  attendue : fenêtre complète (journal + bouton), clic = démonstration
  intégrale, et demo_journal.txt à côté de l'exe contenant la trace
  complète (L00…« boucle § 5 complète — DÉMO OK ») — ou, en cas d'échec,
  la dernière étape franchie AVEC son code GetLastError : le terrain ne
  pourra plus jamais être muet.

### D37 — demo.2 écran vide au démarrage : miroir écran universel (win-05:R3), diagnostics MoveWindow (L4C/L4D) et extension .text2

- **Constat** (terrain Windows 11, capture 1920×1080 du 26/10/2026 20:56,
  déposée dans le dossier Drive « test » avec le journal fichier) : la
  fenêtre demo.2 maximisée affiche le bon titre, une zone client
  uniformément grise avec SEULE trace visible une scrollbar verticale
  (x≈1888-1904, flèches y≈39-63 et y≈992-1019 — le contrôle journal,
  correctement dimensionné par le correctif D36) — mais AUCUN texte et
  AUCUN bouton « TOUT DÉMARRER ». Le journal fichier, lui, est complet
  (L00/L02/L01, zéro LKO).
- **Diagnostic écran vide (défaut CONÇU, pas subi)** : les traces de
  démarrage (L00/L01/L02/L03/LKO) appelaient win-11 EN DIRECT (modes 0/1
  — fichier seul) : la spec win-02:R2 l'exigeait explicitement (« le
  fichier est le jumeau SILENCIEUX de MessageBoxW »). Combiné à l'edit
  créé avec un texte initial VIDE (chaîne "" @0x2A52), la vitrine restait
  muette tant que personne ne cliquait — et le bouton, seul élément
  visible attendu, ne s'affichait pas (voir ci-dessous). La cause
  fonctionnelle : 17 appels au miroir écran win-05 existaient bien
  (scénario ×16 + serveur ×1) mais AUCUN pour le démarrage.
- **Bouton invisible (mystère ouvert, instrumenté)** : audit octet
  intégral (styles 0x50000001 avec WS_VISIBLE, positions (8,396,716,36)
  puis (8,h-44,w-16,36), handles distincts 0x3868/0x3870, IAT MoveWindow
  réelle, chaînes "EDIT"/"BUTTON"/"TOUT DÉMARRER" NUL-terminées,
  WM_CREATE→WM_SIZE confirmé par la géométrie mesurée de la scrollbar) :
  TOUT est correct — notation, octets, oracle. Aucune explication
  statique ne tient. Décision : ne PAS deviner — INSTRUMENTER. WM_SIZE
  journalise désormais les RETOURS BOOL des deux MoveWindow (L4C/L4D,
  win-11 mode 1) : le prochain run terrain dira si MoveWindow(bouton)
  réussit (1) ou échoue (0), fenêtre maximisée OU NON.
- **Correctif (demo.3, 0.3.0-demo.3, u64 0x00030103)** :
  1. win-05:R3 — miroir UNIVERSEL, point de passage unique de toutes les
     lignes (D37) : écran d'abord PUIS fichier, deux entrées — trace
     (0x5000 : contrat 4 args de win-11, drop-in pour win-02/win-04 :
     re-ciblage pur des 8 sites) et scénario (0x5100 : shim
     `mov r8d,2 ; jmp` — les 17 appelants historiques ne bougent pas) ;
     conversion ASCII→UTF-16 sur place (BUF_MIROIR .data 128 o, itoa
     libc-04 scellé pour les valeurs, CRLF+NUL en une écriture dword+word),
     garde HWND_JOURNAL nul (avant WM_CREATE : L00 reste au fichier —
     il n'y a rien à peindre), relais fichier en QUEUE (`jmp win-11` :
     comportement fichier inchangé octet par octet) ;
  2. win-02:R3/win-04:R3 — traces via JOURNAL_TRACE ; WM_SIZE capture
     les retours MoveWindow AVANT tout appel suivant (I5, r12d/r13d
     libres : uMsg/wParam consommés à ce point) ;
  3. extension .text2 : le win-05:R3 (258 o) ne tient ni dans son slot
     .text historique (256 o — slot 0x19C0-0x1ABF désormais LIBRE) ni
     dans la zone 0x4700-0x47FF → .text2 passe à 0x1400 (VSIZE), image
     0x6000 (alignement SectionAlignment — 0x5400 nu aurait été refusé
     par le chargeur ET unicorn), fichier 0x4000 (16384 o) ; win-05 vit
     à 0x5000, hors des pages VirtualProtect du patch (0x4000-0x4FFF) ;
  4. l'entrée trace porte le prologue à l'INSTRUCTION 0 (le verrou
     pile-alignée M2 compte les pushes depuis la première instruction —
     fonction scellée non modifiable : c'est le shim qui vit en fin de
     slot, pas l'inverse).
- **Oracle durci (77 cas verts, +4)** : win-05 testé par ses DEUX
  entrées (scénario utf16 ; trace modes 0/1/valeur + garde E1) ; la
  coquille GUI vérifie désormais l'ÉCRAN au démarrage (ECRAN_DEMARRAGE :
  L02→L4C→L4D→L01 — l'ordre prouve le dispatch imbriqué WM_CREATE+WM_SIZE
  de CreateWindowExW) et après clic (L03) ; le test win-09 pose un
  HWND_JOURNAL factice (sur le terrain, le scénario tourle TOUJOURS avec
  le GUI vivant) ; falsification D37 : re-cibler la trace L01 de win-02
  vers win-11 (le défaut demo.2 exact) doit ôter L01 de l'ÉCRAN sans
  altérer le fichier — sinon l'anti-régression ne garde rien.
- **Enseignements protocolaires** : (a) une spécification peut EXIGER le
  défaut — win-02:R2 demandait un fichier silencieux : le retour terrain
  (capture) a jugé la CONCEPTION, pas seulement l'implémentation ; (b)
  l'oracle vérifiait le journal fichier de la coquille mais pas son
  ÉCRAN : toute sortie observable du terrain doit avoir son témoin ;
  (c) une falsification « post-appel » doit porter son contrôle INLINE —
  les vérifications de la coquille vivent dans executer(), pas dans
  appeler() : envelopper seul l'appel ne teste rien (la falsification
  RECT, elle, est détectée par un shim PENDANT l'exécution — deux
  mécaniques différentes) ; (d) quand le statique est épuisé et
  irréprochable, la réponse n'est pas la spéculation mais
  l'INSTRUMENTATION ciblée (L4C/L4D : 2 lignes, 60 octets).
- **Alternatives rejetées** : raser 12 octets du win-05:R3 pour le
  faire tenir en 240 (factoring des SendMessage — compte ±2 non
  démontrable à la main : la marge de confiance était nulle) ; placer
  win-05 dans le padding d'un autre bloc (violation D8 un-bloc-un-slot) ;
  attacher l'écran AVANT le fichier dans win-11 lui-même (win-11:R1
  aurait bougé — la chaîne fichier devait rester octet-identique).
- **Développement** : entrée 25 du journal de travail. Validation terrain
  attendue : la fenêtre affiche DÈS LE LANCEMENT L02, L4C, L4D puis L01
  (miroir vivant), le bouton est visible OU L4D=0 l'explique ; clic =
  démonstration intégrale à l'écran ET au fichier. La capture terrain a
  été convertie en preuve : forensique pixel (cartographie des 2 114
  pixels non-fond — scrollbar seule, zéro texte, zéro bouton) + VLM sur
  l'image brute.

### D38 — demo.3 bouton invisible malgré L4D=1 : registres volatiles relus après l'appel (win-04:R4), oracle durci sur l'ABI caller-saved

- **Constat** (terrain Windows 11, dossier Drive « test », 26/10/2026
  22:11-22:13) : le journal demo.3 (150 o) livre la séquence complète
  L00→L02→L4C=1→L4D=1→L01 — D37 VALIDÉ sur terrain réel (la fenêtre affiche
  son démarrage : 4 lignes lues par VLM, largeurs 213/113/117/162 px
  proportionnelles aux textes) et Windows déclare placer le bouton avec
  succès (L4D=1). Or la capture (957×691) montre, sous l'edit dont la
  scrollbar prouve la géométrie exacte (flèches y 58-62 / 617-621 = h-56,
  soit client 764×516 logique), une bande basse (y 631-680) UNIFORMÉMENT
  grise : le bouton n'est pas « discret », il est ABSENT du rendu. DPI
  déduit de la taille physique : écran du développeur à 125 % (780×560
  logique → ~975×700 physique, uniforme).
- **Diagnostic (le binaire trahi par l'ABI, pas par la logique)** : audit
  octet du fautif présumé — styles 0x50000001 (WS_CHILD|WS_VISIBLE),
  classe "BUTTON", libellé "TOUT DÉMARRER" UTF-16, parent rbx, id 1,
  handles 0x3868/0x3870 distincts, table d'imports vérifiée slot par slot
  (chaque appel win-04 désigne la bonne fonction : la divergence 0x2850
  était dans ma table d'attente, pas dans le binaire) — TOUT est correct,
  encore. Le coupable est dans WM_SIZE : w = RECT.right et h =
  RECT.bottom étaient chargés dans r10d/r11d, REGISTRES VOLATILES
  (caller-saved), puis RELUS après le premier `call MoveWindow` pour
  positionner le bouton. Le premier appel consomme w/h avant l'appel
  (correct : l'edit est géométriquement parfait), le second les relit
  APRÈS : détruits par l'appel — l'instruction `syscall` écrit RFLAGS
  dans r11 PAR MATÉRIEL (r11 ≈ 0x246) et r10 ne survit pas. Le bouton
  reçoit alors (8, 0x246-44=538, 0-16=-16, 36) : y=538 dans un client de
  516 → HORS FENÊTRE. Win32 accepte un enfant hors zone parent et
  retourne VRAI : L4D=1 était VRAI et le bouton invisible — les deux
  faits, contradictoires en apparence, s'expliquent ensemble. La spec
  win-04:R3 I5 avait raisonné la volatilité de rax (retours capturés en
  r12d/r13d callee-saved) mais oublié r10d/r11d : la discipline avait le
  bon réflexe à moitié appliqué.
- **Pourquoi toute la chaîne était verte** : notation (le flux sur le
  papier est correct : chargé, consommé, relu), round-trip (les octets
  sont ce que la notation dit), audit IAT (les appels sont bons), oracle
  (les shims Python posent rax et ne TOUCHENT AUCUN autre registre : les
  r10/r11 de la CPU émulée survivent à l'appel — l'ABI caller-saved
  n'était PAS modélisée). Classe de défaut nouvelle : le contrat
  d'ABI lui-même, invisible à toute vérification qui ne détruit pas les
  volatiles au retour des appels.
- **Correctif (demo.4, 0.3.0-demo.4, u64 0x00030104)** : win-04:R4 — w/h
  chargés UNE fois dans r14d/r15d (callee-saved) avant le premier appel,
  relus tels quels par les DEUX MoveWindow. r14 portait lParam d'entrée
  (seule la branche DefWindowProc — jamais atteinte depuis WM_SIZE — en
  a besoin) et r15 est libre hors WM_CREATE : zéro conflit, taille
  identique (encodages 44 8B 74/7C 24 …, 45 89 F1/F8), le slot ne bouge
  pas. Invariant I6 écrit AVANT le code : « aucun registre volatile ne
  survit à un appel IAT ».
- **Oracle durci (78 cas verts, +1) — le vrai correctif** : les shims
  CLOBBENT désormais rcx/rdx/r8/r9 (sentinelles 0xCC…) et r10=0,
  r11=0x246 (un retour kernel réaliste : RFLAGS dans r11) à CHAQUE
  retour IAT, y compris le retour simulé du dispatch imbriqué
  CreateWindowExW. Le code correct ne le remarque pas (aucun bloc ne
  relit un volatile après un appel — vérifié par le passage à 78/78),
  le défaut D38 meurt immédiatement : falsification V5 — réécrire les
  deux usages callee-saved du second MoveWindow en r10d/r11d (45 89
  F8→D8, 45 89 F1→D1 : le défaut demo.3 exact) fait ÉCHOUER l'invariant
  géométrique (largeur = -16) — le bouton invisible est impossible à
  réintroduire silencieusement. Poétique : c'est l'invariant D36 (géométrie)
  qui attrape le défaut D38 (ABI).
- **Défaut latent de même classe, DIFFÉRÉ** : libc-09-zone-alloc-ts (M2,
  c30012, indexé par la carte mais NON embarqué dans echo.exe ni demo.exe)
  sauvegarde ses arguments dans r10/r11 à travers EnterCriticalSection et
  son retour dans r10 à travers LeaveCriticalSection — deux sites. Non
  corrigé ici : la notation est scellée dans la carte M2 (R4, contrat
  stable) et le bloc n'a aucun appelant vivant ; le correctif partira
  avec la prochaine révision M2. Garde posée : scripts/scan_abi_volatile.py
  (scanner statique persisté, 220 alertes brutes dont les deux vraies
  positives — win-04 terrain-démontré, libc-09 latent — extraites par
  revue manuelle ; le scanner reste volontairement conservateur).
- **Enseignements protocolaires** : (a) un retour BOOL VRAI de l'API ne
  prouve pas le résultat VISIBLE — Win32 accepte des coordonnées hors
  zone parent : la preuve d'exécution (L4D) et la preuve de rendu
  (capture) sont deux faits distincts qu'il faut demander tous les deux ;
  (b) un émulateur à shims doit modéliser le contrat d'ABI (destruction
  des volatiles au retour), pas seulement les effets fonctionnels —
  sinon il bénit une classe entière de défauts ; (c) la volatilité est
  une propriété SILENCIEUSE en statique : la discipline « captured AVANT
  tout appel suivant » de I5 devait s'appliquer à TOUT ce qui vit à
  travers un appel, pas seulement aux valeurs de retour ; (d) la
  résolution du mystère est venue de la CONFRONTATION de trois preuves
  indépendantes (journal L4D=1, géométrie scrollbar au pixel, capture
  VLM) — jamais de l'octet seul.
- **Alternatives rejetées** : relire w/h depuis la pile RECT après le
  premier appel (les slots [rsp+0x20/0x28] SERVENT d'arguments 5/6 aux
  MoveWindow : le RECT y est détruit par le premier appel — c'est
  précisément pourquoi les valeurs vivaient en registres) ; recalculer
  via GetClientRect deux fois (deux appels de plus pour rien : les
  callee-saved règlent la question gratuitement) ; clobber aléatoire
  des volatiles au shim (non reproductible : le sentinel D38 — r10=0,
  r11=0x246 — est déterministe ET réaliste, la falsification V5 repose
  dessus).
- **Développement** : entrée 26 du journal de travail. Validation terrain
  attendue : bouton « TOUT DÉMARRER » VISIBLE sous la zone journal dès le
  lancement (éventuellement après rétablissement de la fenêtre), clic =
  démonstration intégrale (miroir 16 lignes + « boucle § 5 complète —
  DÉMO OK »), journal + capture à renvoyer. Si vert : scellage final
  0.3.0 (M2).

### D39 — demo.4 mort au premier VirtualProtect : tcp-07:R2 (protection RWX), oracle durci sur le DEP réel

- **Constat** (terrain Windows 11, dossier Drive « test », 26/10/2026
  21:53 — journal 298 o reçu 10 min après livraison) : le journal demo.4
  livre la séquence la plus avancée jamais vue sur terrain réel — L00
  (0.3.0-demo.4), L02, L4C=1, L4D=1, L01 (D37/D38 confirmés), **L03 clic :
  lancement du scenario** (LE BOUTON A ÉTÉ CLIQUÉ — D38 validé), J_ENTETE,
  J_PROTO, « porte R10 : intégrité VERTE », « libc M1 scellée : 4/4 verts »
  (porte + libc scellées M1 exécutées sur machine réelle) — puis RIEN :
  ni J_MEC_OK, ni J_SRV_OK, ni aucun chemin d'échec tracé (J_DEF_KO
  absent). Le scénario est entré dans la phase mécanique et n'en est
  jamais ressorti. L'écart de 10 lignes est EXACTEMENT à la frontière
  J_LIBC_OK → mécanique : un arrêt utilisateur aléatoire n'aurait pour ainsi
  dire jamais coupé dans un intervalle de quelques microsecondes.
- **Diagnostic (audit octet scripts/audit_demo_dep.py, sans Windows)** :
  la phase mécanique appelle tcp-07 (patch à chaud) pour la PREMIÈRE FOIS
  sur machine réelle. Le bloc passait la page 0x4000 — qui contient
  tcp-07 LUI-MÊME (slot 0x4400), l'écho (0x4600) et la croissance
  (0x4680) — en PAGE_READWRITE (constante 4, sites 0x446E application et
  0x44FA rollback) pour écrire le remplaçant, puis la restaurait en
  PAGE_EXECUTE_READ (0x20). Or demo.exe est PE32+ AMD64 avec NX_COMPAT
  explicite : en 64 bits le DEP est PERMANENT et PAGE_READWRITE est SANS
  bit execute. Au retour du premier VirtualProtect, l'instruction
  suivante (`add rsp, 8` @ 0x4551, dans la page devenue non exécutable)
  est fetchée → violation DEP/NX → exception non gérée → MORT DU
  PROCESSUS, nette et silencieuse. Le journal gèle à la dernière ligne
  flushée : J_LIBC_OK — correspondance EXACTE avec le terrain. Cinquième
  classe de défaut invisible sans exécution : **la sémantique de
  protection mémoire du système, non modélisée par l'oracle** (le shim
  VirtualProtect renvoyait 1 sans appliquer les permissions — mensonge
  par omission).
- **Pourquoi toute la chaîne était verte** : notation et round-trip (les
  octets sont exactement la spec), porte R10 (les octets scellés sont les
  octets embarqués — le code était FAUX mais fidèle à lui-même),
  cristallisation et conformité 124/124 (aucun contrôle ne raisonne la
  sémantique DEP de VirtualProtect), oracle M2/démo (le shim admettait
  TOUTE valeur de protection et n'appliquait RIEN : la page restait RWX
  en Unicorn, le fetch post-retour survivait). La spec tcp-07:R1 Q4
  exigeait elle-même PAGE_READWRITE : le défaut vivait DANS le contrat
  écrit — la révision devait corriger la SPEC d'abord (écrite-avant-code,
  y compris pour la réparation).
- **Correctif (tcp-07:R2, diff de DEUX constantes)** : les phases
  d'écriture passent en **PAGE_EXECUTE_READWRITE (0x40)** — écriture ET
  exécution, la page reste exécutable en continu — les restaurations
  restent en PAGE_EXECUTE_READ (0x20). Q4 réécrite, invariant nouveau I6 :
  « toute protection appliquée à une page contenant du code en cours
  d'exécution RETIENT le bit execute ». Signature, codes, effets et
  atomicité inchangés (R4). Cascade de scellage exécutée intégralement :
  spec R2 écrite avant code → brouillon + notation régénérés (diff
  chirurgical : 2 octets + en-têtes) → echo.exe reconstruit →
  **0.3.0-rc.3 scellée** (oracle 50 532 cas verts AVEC permissions
  réelles, cristallisation 10/10 graines 1-10, conformité 124/124
  re-exécutée VERTE, amendement anti-rollback D39 : reconstruction
  autorisée EXACTEMENT pour rc.2 → rc.3) → demo.5 construite sur
  l'héritage rc.3 (16 blocs + staging octet-identiques, R7).
- **Oracle durci (M2 50 532 cas +1 ; démo 79 cas +1) — le vrai
  correctif** : le shim VirtualProtect APPLIQUE désormais les permissions
  (mem_protect + invalidation TCG ciblée, granularité page fidèle :
  0x04 → RW sans execute, 0x20 → RX, 0x40 → RWX ; valeur inconnue ou
  refus piloté → échec SANS effet, comme le vrai Windows). Fidélité
  vérifiée expérimentalement AVANT d'écrire le durcissement
  (scripts/test_unicorn_dep.py, 5 scénarios) : fetch depuis page RW =
  faute ; écriture émulée en page RW = permise ; re-protection RWX =
  l'exécution revient. Conséquences : (a) le code défaillant R1 FAUT
  maintenant en émulation exactement là où il mourait sur terrain ;
  (b) `_ecrire_image` déverrouille l'image avant réécriture (un test
  antérieur peut laisser la page 0x4000 en RX) ; (c) falsification V7
  des deux côtés : la constante 0x40 réécrite en 0x04 (le défaut
  terrain exact) DOIT faire fauter l'émulation — la falsification démo
  appelle tcp-07 DIRECTEMENT car par le scénario, la porte R10
  détecterait l'octet corrompu AVANT la mécanique (la falsification vise
  la sémantique DEP, pas l'intégrité) ; (d) l'oracle démo vérifie
  désormais l'appariement RWX/RX des 8 VirtualProtect du scénario
  complet (mécanique + trafic).
- **Portée** : echo.exe portait le même défaut (sa commande console
  « patch » se serait écrasée pareillement) — le terrain n'avait jamais
  exécuté le patch (constat M2 partiel : bannière seule). echo-0.3.0-rc.3
  livré au coffre avec la demo.5. Le défaut était INVISIBLE à la porte
  R10 par construction : R10 garantit que les octets embarqués sont les
  octets scellés, pas que les octets scellés sont sémantiquement justes
  vis-à-vis du système — seule l'exécution fidèle peut trancher.
- **Enseignements protocolaires** : (a) un shim système qui ne fait
  qu'acquitter un appel ment par omission — chaque argument d'une API a
  une sémantique que l'oracle doit appliquer, pas seulement le code de
  retour ; (b) l'auto-référence rend les défauts de protection
  systemiques : tcp-07 protège la page qui le contient, donc TOUTE
  valeur sans bit execute est fatale — le patcheur fait partie des
  patchés ; (c) la frontière du journal (couper entre deux lignes
  d'intervalles de durée très différentes : µs pour la mécanique, ms
  pour le réseau) est elle-même une preuve — l'analyse d'un journal gelé
  doit commencer par localiser l'intervalle mort ; (d) la révision
  écrite-avant-code s'applique aussi aux RÉPARATIONS : la spec R1 était
  fausse, c'est elle qu'il fallait réviser d'abord.
- **Alternatives rejetées** : PAGE_READWRITE + exécution depuis une autre
  page (le helper .protger vit DANS la page protégée : il faudrait
  déménager tcp-07 hors page 0x4000 — révolution d'adressage pour une
  constante) ; VirtualProtect par BYTE (granularité page : impossible,
  et l'étendue 0x700 couvre déjà le minimum vital) ; laisser la page RWX
  en permanence (violation W^X permanente de l'image : la restauration
  RX après chaque écriture reste exigée par Q4/I2) ; modéliser le DEP
  par simple vérification statique des constantes (sans application
  réelle, un futur bloc utilisant une protection invalide passerait
  encore).
- **Développement** : entrée 27 du journal de travail. Validation terrain
  attendue : run demo.5 → journal complet 17 lignes jusqu'à « boucle § 5
  complète — DÉMO OK » → si vert : scellage final 0.3.0 (M2) sur
  preuve intégrale.

### D40 — demo.5 meurt encore à la frontière mécanique après correctif DEP : instrumentation par sondes (win-09:R2), 6e classe de défaut invisible

- **Constat terrain** : journal demo.5 (298 o, 10 lignes, md5 49671b8e…) —
  L00 confirme « 0.3.0-demo.5 » : c'est BIEN le binaire corrigé DEP qui a
  tourné. Démarrage complet, clic (L03), porte R10 VERTE, 4/4 libc verts —
  puis silence après J_LIBC_OK, NI J_MEC_OK NI ligne d'échec (tous les
  chemins d'échec du scénario journalisent : la mort est un crash
  silencieux, pas un arrêt propre). Même frontière que demo.4, mais le
  défaut DEP (D39) est corrigé : la mort est ailleurs, DANS la mécanique.
- **Audit exhaustif SANS DÉFAUT TROUVÉ** : (a) binaire fidèle à la
  notation (and rcx,~0xFFF encodé 64 bits sign-étendu, VirtualProtect
  apparié RWX/RX, retour vérifié, alignement pile exact) ; (b) payload v2
  (staging c30014) TOTALEMENT position-indépendant — hypothèse ASLR du
  payload morte ; (c) PE DYNAMIC_BASE+HIGH_ENTROPY_VA mais .reloc vide
  (0xC o) : chargement à la base préférée 0x140000000, comme l'oracle ;
  (d) chaînes v1/v2 cohérentes, checksum staging conforme (wrapping 64) ;
  (e) IAT 0x20D0 = VirtualProtect confirmée ; (f) oracle différentiel
  re-exécuté VERT (79 cas, permissions réellement appliquées, clobber
  actif, falsifications 28/28). Le défaut appartient à une classe que
  NI l'audit statique NI l'émulation ne peuvent voir : 6e classe
  (après géométrie D36, ABI volatiles D38, DEP D39…) — l'écart
  environnement réel/émulation ne se révèle qu'à l'exécution terrain.
- **Décision** : INSTRUMENTER (méthode D36/D37 qui a résolu le bouton
  invisible). win-09:R2 ajoute TROIS sondes de trace (entrée trace
  win-05, mode 0, ASCII) qui encadrent chaque étape jamais exécutée sur
  le terrain : sonde1 avant le premier appel écho (entrée mécanique),
  sonde2 après le retour 0 du patch pose (tcp-07 mode 0 COMPLET),
  sonde3 après le memcmp de l'écho patché (v2 confirmé). Chaque sonde
  écrit le fichier journal AVANT l'étape suivante : la dernière sonde
  visible localise l'instruction mortelle. Sondes TEMPORAIRES (retirées
  en R3 après correction).
- **Contraintes d'ingénierie résolues** : (a) budget code : 3 sondes ×
  20 o = 60 o > padding win-09 (67-16) → slot win-09 élargi 0x380→0x3C0
  dans le trou libre 0x4F80-0x4FFF (aucun bloc déplacé, D8 respecté,
  padding final 71 o) ; (b) budget .rdata : zones UTF-16 (14 o) et ASCII
  (2 o) PLEINES → sondes posées dans les interstices libres jamais lus
  par le chargeur (0x2748 INT k32#2→reloc, 0x276C reloc→INT user32,
  0x22F1 hint FFB→IAT ws2 — précédent : les hints D36 vivent déjà en
  interstices) ; (c) sondes en mode 0 avec r8d explicitement mis à zéro
  (le mode est passé tel quel à win-11 : garbage ≠ déterministe interdit).
- **Oracle durci en conséquence** : le journal nominal attendu du
  scénario passe à 14 lignes (11 + 3 sondes intercalées après J_LIBC_OK,
  écran et fichier) — l'oracle exécute les sondes et vérifie leur texte
  exact ; verrou structurel : entrée trace win-05 (0x5000) déclarée dans
  les appels autorisés de win-09 ; sondes ajoutées aux données RIP
  autorisées. Build 0.3.0-demo.6 : 79 cas verts, falsification 28/28,
  héritage R7 intact (16 blocs + staging), carte re-scellée génération 4.
- **Valeur de preuve croisées** : le LISEZMOI demande en plus du journal
  (a) une capture d'écran de la fenêtre après l'arrêt (l'écran et le
  fichier peuvent diverger d'une ligne — divergence = information : mort
  dans l'écriture journal elle-même) et (b) l'état de la fenêtre
  (disparue = mort processus ; figée = blocage). Trois lectures
  indépendantes du même événement.
- **Alternatives rejetées** : instrumenter tcp-07 (casserait l'héritage
  octet-identique R7 — le bloc est scellé M2) ; instrumenter via l'entrée
  scénario UTF-16 (zone .rdata pleine) ; deux sondes au lieu de trois
  (laissait l'écho#1/memcmp#1 sans encadrement — jamais exécutés sur
  terrain avant demo.4) ; rapatrier un crash dump Windows (outillage
  lourd côté développeur, le journal suffit à localiser l'intervalle).
- **Développement** : entrée 28 du journal de travail. Validation terrain
  attendue : journal demo.6 avec sondes → l'intervalle mort identifié →
  correctif ciblé + retrait des sondes (R3) → scellage final 0.3.0.

### D41 — terrain demo.6 parle : mort après sonde1 localisée à la POSE — .protger appelait VirtualProtect SANS zone d'accueil ABI (ret empoisonné vers 0x700) ; tcp-07:R3, 7e classe de défaut invisible

- **Constat terrain** : journal demo.6 rapatrié (dossier test Drive,
  317 o, 12 lignes, md5 0d4cd4d1…) + état de la fenêtre rapporté par
  le développeur : « fenêtre disparue (crash) » = MORT DU PROCESSUS,
  pas un blocage. L00 confirme demo.6 ; démarrage complet, clic L03,
  porte R10 VERTE, libc 4/4 verts — puis « sonde1 avant echo »
  (écriture COMPLÈTE, CRLF final présent) et plus RIEN. L'instrumentation
  D40 a fonctionné exactement comme conçue : la mort est dans
  l'intervalle écho#1 | memcmp#1 | POSE tcp-07.
- **Élimination statique** : (a) écho v1 (@0x4600) désassemblé — 11
  instructions, boucle de copie octet par octet pure (mov r10b,[rdx+r9] /
  mov [rcx+r9],r10b), aucun appel, aucune pile, bornes exactes (dest =
  pile, src = .rdata, 14 o) — NE PEUT PAS fauter ; (b) memcmp (libc-02)
  déjà EXÉCUTÉ AVEC SUCCÈS sur le terrain quelques µs plus tôt (sceau
  4/4 verts) — restait la POSE.
- **Défaut trouvé (byte-exact)** : `.protger` (tcp-07 @0x4531) appelait
  VirtualProtect par IAT avec `sub rsp, 8` — l'alignement était PARFAIT
  (rsp ≡ 0 mod 16 au call) mais les **0x20 octets de zone d'accueil ABI
  msx64 (shadow space) n'étaient PAS réservés**. Le code système Windows
  est compilé `/homeparams` : kernel32!VirtualProtect range ses 4
  arguments dans la zone d'accueil de l'appelant — rdx (0x700, la taille
  de page) atterrit EXACTEMENT sur l'adresse de retour de .protger ;
  son `ret` saute à l'adresse 0x700 → violation d'accès → processus
  mort, fenêtre disparue, journal gelé après sonde1. Correspondance
  EXACTE avec le terrain. **7e classe de défaut invisible sans
  exécution** : obligation ABI CÔTÉ APPELANT que le shim Python de
  l'oracle ne modélisait pas (il n'écrit jamais dans la zone d'accueil).
  Le correctif D39 (DEP) MASQUAIT celui-ci : la faute NX survenait au
  retour du premier VirtualProtect, AVANT le ret empoisonné.
- **Audit systémique** (scripts/audit_shadow_space.py, tracké) : les
  58 sites d'appel IAT/pointeur du binaire audités un par un — 57 sains,
  EXACTEMENT 1 défaillant (le call VirtualProtect de .protger) ; les
  appels ws2_32 jamais exécutés au terrain (serveur/client) sont
  ABI-conformes : la correction ouvre la route jusqu'au bout de la
  démonstration, pas d'un cran.
- **Correctif écrit-avant-code — tcp-07:R3** : I4/I5 précisés, **I7**
  ajouté (.protger réserve 0x28 = 0x20 accueil + 0x8 alignement ; la
  zone d'accueil ne peut jamais recouvrir l'adresse de retour ni la
  loge old-protect, déménagée à [rsp+0x20]) ; **V8** ajouté (falsification
  shadow space : 0x28→0x08 aux deux sites = le défaut terrain exact →
  l'émulation DOIT fauter au ret) ; V2 amendé. Diff limité à .protger :
  sub rsp 8→0x28, lea r9 [rsp+0x38]→[rsp+0x20], add rsp 8→0x28 —
  3 octets, AUCUN déplacement déplacé (le call [rip-0x2481] est
  inchangé), signature/codes/effets inchangés (R4).
- **Oracles durcis (M2 + démo)** : le shim VirtualProtect modélise
  désormais /homeparams — il range les 4 arguments dans la zone
  d'accueil de l'appelant AVANT tout effet : le défaut démo.6 rejoué en
  émulation FAUTE au ret (saut vers 0x700 non mappé). L'oracle M2
  passe à 50 533 cas (+1 V8), l'oracle démo à 80 cas (+1 V8).
- **Cascade M2** : layout 0.3.0-rc.4 (u64 0x00030005), amendement
  anti-rollback D41 (reconstruction autorisée EXACTEMENT rc.3→rc.4),
  cristallisation 10/10 (graines 1-10), conformité 124/124 re-exécutée
  VERTE → **0.3.0-rc.4 scellée** (echo.exe sha256:da4a6ca2…fdb2 — le
  serveur console portait le même défaut, il est corrigé).
- **demo.7** : build héritage rc.4 — round-trip 192/192, 565 verrous
  structurels, héritage R7 intact (16 blocs + staging octet-identiques
  echo rc.4), 80 cas verts, falsification 28/28, carte re-scellée.
  demo.exe 16 384 o, sha256:1917c9af…ffff (md5 89cf9e23…). **Sondes
  CONSERVÉES** (D40) : le run terrain doit maintenant montrer
  sonde1 → sonde2 → sonde3 → mécanique → … → « boucle § 5 complète —
  DÉMO OK » — la lecture du correctif est elle-même une preuve ; le
  retrait des sondes (R3 final) suivra le constat.
- **Audit final** (scripts/audit_demo7.py, tracké) : sondes 3/3
  conformes, L00 demo.7, u64 0x00030107, DEP intact (2× 0x40, 0
  résiduel), séquence .protger EXACTE (I7), diff demo.6→demo.7
  CHIRURGICAL : 7 octets (3 code + version u64 + L00 + 2 somme R10).
  audit_shadow_space.py : 58/58 sites sains, .protger D41 conforme.
- **Alternatives rejetées** : homeparams dans TOUS les shims (les 57
  autres sites sont prouvés sains — statique + terrain — le durcissement
  ciblé VP + l'audit systémique couvrent la classe sans risque de
  régression) ; ajouter une 4e sonde entre memcmp et la pose (l'élimination
  statique rendait la fenètre déjà monotonique : la pose était le seul
  suspect restant) ; reconstruire .protger avec push/pop (diff plus
  large, aucun bénéfice).
- **Développement** : entrée 29 du journal de travail. Validation
  terrain attendue : journal demo.7 complet 14 lignes jusqu'à
  « boucle § 5 complète — DÉMO OK » → scellage final 0.3.0 (M2) + retrait
  des sondes.

### D42 — terrain demo.7 parle : la mécanique est franchie (sondes 3/3, serveur écoute, client connecté) mais le processus meurt au premier échange — la section critique R_CS n'a JAMAIS été initialisée dans l'hôte démo (devoir de tcp-12 non repris) ; win-09:R3, 8e classe de défaut invisible

- **Constat terrain** : journal demo.7 rapatrié (dossier test Drive,
  435 o, 16 lignes, md5 da86c16f…) + « fenêtre disparue » = MORT DU
  PROCESSUS, comme demo.6. L00 confirme demo.7 ; démarrage complet,
  clic L03, porte R10 VERTE, libc 4/4 verts, **sonde1 → sonde2 →
  sonde3** (le correctif D41 VIT : la pose du patch, l'écho patché et
  le rollback sont franchis), « mécanique : v1>v2>v1 confirmés »
  (première terrain), « serveur : écoute » et « client : connecté »
  (premières terrain) — puis plus RIEN, dernière ligne complète
  (é CP1252 + CRLF finaux : pas de troncature), AUCUNE ligne d'échec
  E5. La mort est VIOLENTE, dans le premier échange réseau ou en
  concurrence dans le fil d'écho serveur.
- **Élimination statique** : (a) win-10-echange relu à la main —
  alignement conforme (5 pushes + sub rsp,0x40 → rsp ≡ 0 mod 16 aux
  deux appels IAT), zone d'accueil conforme (tampon de réception
  [rsp+0x20, rsp+0x40), hors de l'ombre), boucles bornées, échecs
  propres ; l'audit D41 (58/58 sites) couvrait ses appels. (b) les
  wrappers tcp-03/04/02 relus — sub rsp,0x28 (zone d'accueil +
  alignement) chaque fois. (c) tcp-06-spawn relu — les 6 arguments de
  CreateThread exacts (5e/6e aux loges [rsp+0x20]/[rsp+0x28]) ;
  spawn#1 (win-08) avait déjà VÉCU au terrain (« serveur : écoute »
  le prouve). (d) tcp-09-conn relu — prologue 5 pushes + sub rsp,0x460
  (aligné), tampon [rsp+0x30] de 1072 o ≥ 1024 requis, zone d'accueil
  libre, échecs propres. Rien à reprocher aux CODES.
- **Défaut trouvé (byte-exact)** : **la section critique R_CS
  (0x3830, .data) est zéro dans l'image et n'est initialisée par
  PERSONNE dans demo.exe**. Le grep de toute la lignée ne trouve
  qu'UN seul initialiseur : tcp-12-main (IAT 0x20D8) — or tcp-12 est
  le bloc orchestrateur console REMPLACÉ par win-01/win-04 lors de
  l'embarquement démo (« tcp-10 et tcp-12 NON embarqués », layout
  démo). La pre-condition **P5 de tcp-11** (journal console, appelé
  par tcp-09 après CHAQUE réception) exige « la section critique
  .data (R_CS) est initialisée … par tcp-12 » : l'hôte démo a repris
  le caching des handles (P4, win-09) mais PAS l'initialisation de
  la CS. Au premier échange : le client envoie, le serveur accepte,
  spawn tcp-09, recv réussit, tcp-09 appelle tcp-11 pour journaliser
  « echo 14 » → **EnterCriticalSection sur une CS vierge** : sous
  Windows 10/11, une CS initialisée a LockCount = -1 (libre) ; une CS
  zéro a LockCount = 0 (« verrouillée ») et OwningThread = 0 — le
  chemin de contention de ntdll (RtlpWaitOnCriticalSection) reçoit un
  état impossible et lève une exception non gérée : le fil d'écho
  meurt, Windows tue le PROCESSUS entier (une exception dans n'importe
  quel fil est fatale), la fenêtre disparaît, et le client — bloqué
  dans recv — n'a jamais pu écrire la moindre ligne E5.
  Correspondance EXACTE avec le terrain, timing inclus. **8e classe
  de défaut invisible sans exécution** : pré-condition d'état hérité
  non reprise par l'hôte lors du retrait d'un bloc orchestrateur
  scellé — et doublement invisible à l'oracle, dont les shims de
  section critique étaient des no-ops sans état ET qui n'exécutait
  JAMAIS tcp-09 (le recv du client « reflétait » l'état du patch en
  court-circuitant le fil serveur).
- **Correctif écrit-avant-code — win-09:R3 (couche démo, AUCUNE
  cascade M2)** : la faute est dans l'HÔTE, pas dans les blocs scellés
  (echo.exe est correct : tcp-12 y initialise la CS). I0 ajouté :
  InitializeCriticalSection(R_CS) est le PREMIER appel du scénario —
  avant GetStdHandle, avant tout journal, avant tout spawn — le
  miroir exact du devoir de tcp-12, placé au plus tôt du fil qui
  orchestre toute la démonstration. P5 ajouté au contrat. Diff :
  2 instructions (lea rcx,[rip+R_CS] + call IAT 0x20D8), 13 octets.
- **Oracle durci (démo)** : (a) shims à état — InitializeCriticalSection
  enregistre l'adresse, EnterCriticalSection sur CS non enregistrée
  LÈVE (le défaut demo.7 rejoué en émulation : V9) ; (b) tcp-09
  exécuté POUR DE VRAI pour la première fois (recv scripté par file
  d'attente, écho réel, tcp-11 réel, send observé, fermeture) ;
  (c) contrôle post-run du scénario : la CS DOIT figurer dans l'état
  des initialisations (toute régression du correctif est détectée) ;
  (d) falsification V9 : tcp-09 sur CS vierge DOIT fauter.
- **Instrumentation bilatérale conservée (D40/D41) + étendue** :
  sondes 1-3 inchangées ; win-08:R2 ajoute S1 (accept retourné) et
  S2 (fil écho lancé) côté serveur ; win-10:R2 ajoute sonde4 (émission
  complète) et sonde5 (réception complète) côté client — la dernière
  sonde visible localise toute mortalité résiduelle à l'intervalle
  près, des deux côtés de la socket. Risque accepté et consigné :
  le fil serveur journalise via win-05 en concurrence avec le fil
  scénario (tampons .data non réentrants — au pire une ligne mélangée,
  jamais un crash ; l'ordre S1/S2 autour de « client : connecté »
  n'est pas garanti au terrain, toutes combinaisons interprétables).
  Chaînes des 4 nouvelles sondes dans la zone libre M2 0x266E-0x26D8
  (chaînes tcp-10/12 non posées dans la démo, jamais lues par le
  chargeur). Journal nominal attendu au terrain : 28 lignes.
- **Alternatives rejetées** : initialiser la CS dans win-01 (entrée
  processus — correct mais touche le point d'entrée pour un état dont
  le seul consommateur vit en aval du scénario ; win-09 est l'équivalent
  structurel de tcp-12) ; initialiser la CS dans win-08 avant le
  premier spawn (fonctionnellement suffisant mais place le devoir
  d'héritage dans un fil de service plutôt que chez l'orchestrateur) ;
  réviser tcp-11 pour se passer de CS (bloc M2 scellé — R6/R7 :
  la faute est dans l'hôte) ; retirer l'appel tcp-11 de tcp-09 (idem,
  scellé) ; poser une CS pré-initialisée dans l'image .data (l'état
  initialisé exact d'une CRITICAL_SECTION dépend de la version de
  Windows — l'API est la seule voie portable).
- **Développement** : entrée 31 du journal de travail. Validation
  terrain attendue : journal demo.8 complet 28 lignes jusqu'à
  « boucle § 5 complète — DÉMO OK » → retrait de TOUTES les sondes
  (R3/R4 finales) + scellage final 0.3.0 (M2).

### D43 — terrain demo.8 : « boucle § 5 complète — DÉMO OK » (28/28 lignes, sondes vertes des deux côtés) — la boucle § 5 est DÉMONTRÉE sur machine réelle ; retrait de TOUTES les sondes (demo.9 finale de lignée) + scellage final M2 0.3.0

- **Constat terrain** : journal demo.8 rapatrié (dossier test Drive,
  706 o, 28 lignes exactement comme attendu, md5 84f5d58e…, CRLF
  final propre). L00 confirme demo.8 ; démarrage complet, clic L03,
  porte R10 VERTE, libc 4/4 verts, sondes 1→2→3, « mécanique :
  v1>v2>v1 confirmés », « serveur : écoute 127.0.0.1:25000 »,
  « client : connecté », puis **S1 accept ok / S2 fil echo lance**
  (lus APRÈS « client : connecté » : la course documentée de D42,
  résolue sans incident — aucune ligne mélangée), puis **sonde4/
  sonde5 autour de CHACUN des trois échanges** : « écho réseau :
  aller-retour exact » (identité), « patch en production :
  MAJUSCULES » (patch posé PENDANT le trafic, réponse v2 vérifiée
  par memcmp), « retour arrière : identité confirmée » (rollback,
  re-vérification), et **« boucle § 5 complète — DÉMO OK »**.
  Le correctif D42 est VALIDÉ au terrain : le premier échange —
  le point de mort de demo.7 — a vécu (la CS initialisée par
  win-09:R3 a tenu sous EnterCriticalSection réel de Windows 11).
- **La cascade terrain close (8 classes de défauts, demo.1→demo.8)**
  : (1) WM_SIZE lisait RECT.top comme largeur (D36, fenêtre vide) ;
  (2) traces fichier seul, écran muet (D37, jumeau silencieux) ;
  (3) w/h en volatiles relus après l'appel (D38, bouton invisible) ;
  (4) phase de patch sans execute (D39, DEP) ; (5) défaut latent
  sans exécution (D40, méthodologie des sondes) ; (6) zone d'accueil
  ABI absente de .protger (D41, ret empoisonné vers 0x700) ; (7)
  … (D41 : la POSE localisée par sonde) ; (8) section critique
  héritée jamais initialisée (D42). Chaque classe a été nommée,
  corrigée byte-exact, et rendue impossible à réintroduire
  (falsifications V4-V9 + audits). HUIT lectures de journal terrain
  en deux jours, zéro run supplémentaire demandé après demo.7
  (D42 trouvé par lecture des octets).
- **Retrait des sondes — specs écrites-avant-code (win-08:R3,
  win-09:R4, win-10:R3)** : l'instrumentation avait un devoir
  TEMPORAIRE (D40 : « retirées en R3 après correction ») — le
  constat vert l'acquitte. Les 7 sondes (140 o de code : lea/mov/
  xor/call ×7) sont retirées : win-08 retrouve son orchestration
  nue (accept → spawn → CloseHandle, discipline r12/r13 conservée),
  win-09 journalise EXACTEMENT ses 11 lignes de preuve (le correctif
  D42 — init R_CS en tête — RESTE : c'est un devoir d'héritage, pas
  une sonde), win-10 redevient muet (séquence R1 : boucle émission →
  boucle réception → memcmp). Les 7 chaînes de sondes (105 o) sont
  retirées des zones libres .rdata (interstices D40 + zone libre M2
  D42) qui reviennent à zéro — CHAINES_SONDES vidé dans le plan
  d'adressage, aucun symbole SONDE_* résoluble (une référence
  résiduelle fait échouer la résolution d'auteur).
- **Anti-régression du retrait (oracle durci)** : le chemin nominal
  de win-08 est MUET (toute ligne au journal = échec) ; le journal
  du scénario doit être EXACTEMENT 11 lignes (toute sonde
  réintroduite = divergence) ; les falsifications V4-V9 (RECT,
  miroir D37, volatils D38, DEP D39, zone d'accueil D41, CS vierge
  D42) restent toutes vivantes. 86 cas verts, falsification 28/28
  blocs détectés, oracle structurel 561 verrous.
- **demo.9 (0.3.0-demo.9, u64 0x00030109 — FINALE de lignée)** :
  16 384 o, md5 73c064fb…, sha256 df8f2e50…. Audit final
  (scripts/audit_demo9.py, tracké) TOUT CONFORME : 7 zones de sondes
  à zéro, L00 demo.9, correctif D42 vivant (lea → 0x3830, call →
  IAT 0x20D8, AVANT GetStdHandle), 0 appel trace depuis les trois
  blocs (win-02/04 intacts : 3+7 appels légitimes), win-10 séquence
  R1, héritage D41 intact (0x40 ×2, sub/add rsp,0x28, lea
  r9,[rsp+0x20], zéro résiduel), **diff demo.8→demo.9 CHIRURGICAL :
  1 047 o (916 code des 3 blocs révisés + 131 données : sondes
  retour zéro, L00, u64, sommes R10), 0 octet hors zones
  autorisées**. Héritage R7 intact : 16 blocs + staging
  octet-identiques aux artefacts scellés M0/M1/M2.
- **Scellage final M2 0.3.0** : la conformité 1-7 ré-exécutée VERTE
  (124/124) puis la balise basculée rc.4 → 0.3.0 dans frag-bld
  (fail-closed : la balise rc.4 devait exister EXACTEMENT une fois),
  carte re-chiffrée et re-signée Ed25519 — immuable § 9 (défaut →
  0.3.1 à contrat stable, R4). echo.exe reste l'artefact rc.4
  byte-identique (le scellage final est une opération de CARTE,
  modèle M1 0.2.0). **Le jalon M2 est clos : boucle § 5 complète
  (patch à chaud en production + rollback) démontrée sur machine
  réelle, conformité 124/124, carte signée, cristallisation 10/10,
  journal à jour.**
- **Journal terrain final attendu (formalité)** : 17 lignes (6 de
  démarrage GUI : L00/L02/L4C/L4D/L01/L03 + 11 de preuve) — le
  développeur peut relire la démonstration propre, sans
  instrumentation ; toute divergence serait un constat neuf (et le
  binaire livré est exactement celui audité ci-dessus).
- **Alternatives rejetées** : garder les sondes dans la finale
  (bruit permanent + concurrence de fils documentée comme risque —
  le retrait était promis en D40/D42) ; renuméroter la démo 0.3.0
  (la lignée démo a son propre schéma u64 0x0003_01xx, monotone —
  la confusion avec l'artefact atelier 0x3_0000 serait une
  régression de lisibilité) ; reconstruire echo.exe avec la balise
  0.3.0 dans le binaire (le scellage final est un fait de CARTE,
  l'artefact rc.4 est l'objet validé au terrain — le reconstruire
  invaliderait les empreintes scellées pour un cosmétique).
- **Développement** : entrée 32 du journal de travail. M2 clos —
  prochain jalon M3 (contrats renforcés sur entrées non fiables,
  fuzzing systématique).

### D44 — révision v0.5.0 du protocole : la validation terrain devient couche de vérification normée ; taxonomie étendue X1–X8 des défauts invisibles à l'émulation ; jalons M0–M2 constatés ; corrections

- **Statut** : active · **Date** : 27 octobre 2026
- **Contexte** : demande développeur « rédige une nouvelle version, mise à jour et
  corrigée, académique et complète du protocole Triade puis M3 ». La v0.4.0 datait
  d'avant la cascade terrain : elle décrivait M0 comme « à démarrer » et ne disait
  rien des huit classes de défauts que la campagne M2 venait de nommer — le
  protocole était en retard sur ses propres leçons.
- **Choix retenu** : révision v0.5.0 du protocole (markdown source de vérité +
  PDF formel LaTeX/Tectonic, chaîne spec_v040 → spec_v050) : (1) § 8.4 norme la
  VALIDATION TERRAIN — boucle d'évidence en cinq éléments (journal d'exécution
  écrit après vérification, lecture asymétrique, instrumentation contractualisée
  avec retrait promis, diff chirurgical audité, archive brute empreintée) ; (2)
  § 8.5 fixe la taxonomie X1–X8 des défauts invisibles à l'émulation — une classe
  par décision D35–D42 (chargeur, lecture de structure, canal de vérité, ABI
  caller-saved, protections mémoire, écart émulation/terrain, obligations ABI de
  l'appelant, état hérité), chacune gardée par une falsification permanente, la
  taxonomie restant OUVERTE (X9 sera nommée, jamais dissimulée) ; (3) § 16
  constate les jalons M0/M1/M2 FRANCHIS avec dates, balises et preuves ; (4)
  corrections : budget de localisation 40 → 64 tokens dans le tableau de bord
  (incohérence résiduelle de la v0.4.0 malgré D31), valeurs mesurées affichées
  (51/719/1 088), coquille « converts », huit défauts typographiques du PDF
  (ponctuation en début de ligne), apostrophes normalisées dans le vérifieur ;
  (5) § 17.3/17.4 tracent les huit évolutions et quatre rejets de la révision ;
  (6) le journal des décisions du protocole (§ 16 du PDF) est étendu D33 → D45.
- **Académique** : la lecture structurante est explicitée — un oracle différentiel
  valide la conformité d'un artefact à un MODÈLE d'environnement ; la validation
  terrain valide le MODÈLE lui-même ; les deux couches sont complémentaires
  (entrées à coût nul vs environnements au coût d'un run) et le protocole exige
  les deux. C'est la formalisation de la leçon des 8 classes.
- **Alternatives rejetées** : règle R12 « validation terrain obligatoire » (découle
  de R5 + critères de jalon — dilution inutile) ; fuzzing étendu à tous les blocs
  (M3 cible la surface d'entrées non fiables) ; reconstruire les artefacts 0.2.0/
  0.3.0 pour la doc (balises finales immuables) ; fusionner X dans T (remèdes
  distincts : écrire le contrat vs enrichir le modèle et falsifier).
- **Vérification** : cahier de révision étendu à dix critères — V1–V9 de la v0.4.0
  (hiérarchie intacte, règles non affaiblies, aucune couche d'abstraction, rejets
  consignés) + V10 contenu v0.5.0. Exécution finale : 68 contrôles PASS / 0 FAIL (V1-V10) après
  correction de la normalisation d'apostrophes du PDF dans le vérifieur ; QA PDF
  100 % vert (0 avertissement, contre 8 en v0.4.0).
- **Développement** : entrée 33 du journal de travail.

### D45 — ouverture du jalon M3 : harnais de fuzzing à propriétés (P1-P5) — 101 000 cas SANS CRASH sur la surface d'entrées non fiables scellée ; harnais falsifiable (auto-test : défauts injectés détectés) ; prochaine étape : blocs parseur HTTP à contrats renforcés

- **Statut** : active · **Date** : 27 octobre 2026
- **Contexte** : suite de la demande développeur « … puis M3 ». Le critère M3 —
  « un million de requêtes fuzzées sans crash ; proxy transparent pour curl ;
  contrats renforcés » — exige un HARNAIS avant les blocs M3 : on ne fuzz pas
  ce qu'on ne sait pas observer.
- **Choix retenu** : (1) le harnais (m3/fuzz.py, ~420 lignes, tracké) calibre
  la méthodologie sur la surface d'entrées non fiables DÉJÀ scellée — tcp-09
  (c30009, session serveur M2 : la boucle recv/écho/send consomme des octets
  réseau de longueur et contenu arbitraires) et win-10 (d40010, échange
  client démo : réception cumulative d'une réponse serveur non fiable) ;
  (2) cinq propriétés dérivées des contrats I existants, jamais au-delà :
  P1 survie (aucune faute d'exécution), P2 terminaison bornée, P3
  différentiel (écho == entrée pour tcp-09 ; verdict eax == modèle
  accumulation-14 + memcmp pour win-10), P4 fermeture exactement unique
  (Q2), P5 mémoire (crochet d'écriture Unicorn : pages de code de l'image
  interdites — patch désactivé — et pile sous la profondeur légitime
  interdite, I4) ; (3) architecture : lots de 50 cas par émutateur (état
  recréé), REJEU sur état vierge de tout échec avant consignation (exclusion
  des artefacts de réutilisation), graine maîtresse → scénarios
  reproductibles, six générateurs nommés (aléatoire, tronquatures,
  binaire-hostile — NUL/CRLF/format/pleine capacité —, fragmentation TCP
  1-7 octets, fins prématurées, frontières du tampon 1023/1024/1025).
- **Calibration = leçon D40 inversée** : les premières divergences étaient
  dans le MODÈLE du harnais, pas dans le bloc — recv ne sert jamais plus que
  demandé (cap 1024), et un retour 0 (y compris un item vide) = fermeture du
  pair (Q2), pas une réception nulle à continuer. Deux corrections du modèle
  de référence avant toute campagne — le differential ne prouve que si son
  modèle est fidèle au contrat ; la calibration est l'endroit où cette
  fidélité s'établit.
- **Campagne d'ouverture** : 101 000 cas (60 500 tcp-09 à ~430 cas/s +
  40 500 win-10 à ~4 150 cas/s, graines 1-3) — **ZÉRO échec confirmé** :
  P1-P5 tenues sur toute la surface scellée. Aucune faute, aucune boucle
  infinie, aucun écho divergent, aucune double fermeture, aucune écriture
  hors zone — la surface M2 (écho brut, sans parsing) est sûre PAR
  CONSTRUCTION, ce que la campagne quantifie.
- **Harnais falsifiable (miroir V4-V9)** : --auto-test injecte deux défauts
  d'un octet (tcp-09 : demande recv 1024→768 ; win-10 : longueur memcmp
  14→13) — le harnais DOIT les détecter : 122/300 et 300/300 échecs
  confirmés → PASS. Un harnais qui ne peut pas échouer ne vérifie rien ;
  celui-ci peut.
- **Chemin vers le million** : débit constaté ≈ 39 min pour 10^6 cas tcp-09
  (+ 4 min win-10) — atteignable en une session dédiée. Le million du
  critère M3 s'appliquera au PERIMÈTRE M3 (parseur HTTP + proxy) : le
  harnais est prêt à les accueillir dès leurs blocs.
- **Prochaines étapes M3** : (a) spécifications I écrites-avant-code du
  domaine http-xx (parseur de ligne de requête, en-têtes, limites —
  contrats renforcés : chaque entrée non fiable a un comportement défini,
  échec propre nommé) ; (b) blocs + notation + oracle étendu ; (c) proxy
  transparent (curl) ; (d) campagne million sur le parseur ; (e) le fuzzing
  rejoint la suite de conformité comme contrôle permanent (défauts ouverts
  par classe X au tableau de bord).
- **Alternatives rejetées** : fuzzing en aveugle sans modèle différentiel
  (ne prouve que l'absence de crash, pas la conformité au contrat) ; un
  seul émutateur pour toute la campagne (pollution d'état non exclue — le
  rejeu sur état vierge est la garantie) ; attendre les blocs M3 pour
  construire le harnais (le harnais se calibre sur du scellé connu : toute
  divergence de calibration est un bug de harnais, pas un doute sur le
  binaire).
- **Développement** : entrée 34 du journal de travail.

### D46 — couche I du jalon M3 : treize spécifications écrites-avant-code du domaine http (http-01 à http-12 + tcp-13) — contrats renforcés : chaque octet non fiable a un comportement défini, chaque échec est nommé, aucune tolérance de format n'est silencieuse

- **Statut** : active · **Date** : 27 octobre 2026
- **Contexte** : étape (a) des prochaines étapes de D45 — les blocs
  parseur exigent leurs contrats AVANT la notation (R2, écrite-avant-code ;
  le gabarit § 2.2 de la v0.5.0). Le critère M3 « contrats renforcés »
  n'est pas un slogan : c'est une propriété vérifiable du texte des
  spécifications — chaque entrée non fiable a un verdict, chaque verdict a
  un nom, chaque constante a un propriétaire unique.
- **Choix retenu** : (1) **décomposition en verbes uniques** : treize
  spécifications — huit parseurs feuilles purs (http-01 itérateur CRLF
  [propriétaire T5 du balayage de ligne], http-02 ligne de requête [la
  table des huit méthodes EST la validation], http-03 ligne d'en-tête
  [OWS rognés en bornes, jamais en recopie], http-04 recherche d'en-tête
  [l'unique comparaison insensible à la casse du domaine, obligation RFC
  7230 §3.2], http-05 décimal borné [test de borne À CHAQUE chiffre],
  http-06 fin de tête [propriétaire de MAX_TETE], http-07 autorité
  [propriétaire T5 du découpage hôte:port, crochets IPv6 exclus de la
  valeur], http-08 cible [formes absolue/origine/autorité, découpe sans
  interprétation]), une pompe (http-09 : relais unidirectionnel qui ne
  ferme JAMAIS), la session (http-10 : orchestration complète, unique
  propriétaire des fermetures et de la table des réponses), la console
  (http-11 : quit), l'orchestrateur (http-12 : porte R10 + ordre
  d'initialisation D42 en invariant), et l'extension cliente tcp-13
  (getaddrinfo + connect sur cible arbitraire — win-07 de la lignée démo
  était soudé à 127.0.0.1:25000, inutilisable ; la traduction span→chaîne
  C y est propriété unique, exigée par getaddrinfo) ;
  (2) **conventions transverses** (charte m3/I/README.md, liée par renvoi,
  jamais recopiée — T5) : spans partout (aucune terminaison NUL supposée
  sur le réseau), verdicts eax 0/nommés mappés par la table des réponses
  de http-10 (400/411/431/501/502/505 + 200 tunnel), constantes à
  propriétaire unique (MAX_TETE 8192 chez http-06 — RFC 7230 §3.1.1
  exige ≥ 8000 ; MAX_CIBLE 2048 chez http-02 — usage navigateur ;
  HOTE_MAX 255 chez tcp-13 — limite DNS), CRLF strict (LF isolé → 400 :
  la RFC 7230 §3.5 PERMET le LF nu, M3 le refuse — durcissement
  anti-contrebande), zéros de tête rejetés sur Content-Length (RFC 7230
  §5.5.1), schéma « http:// » strict minuscule (durcissement : tous les
  émetteurs réels émettent minuscules), une requête par connexion
  cliente, réponse JAMAIS parsée (relais à fermeture délimitée — ce qui
  n'est pas parsé ne peut pas être mal parsé), fermetures à propriétaire
  unique (session seule, pompes jamais), échec avant l'entrée système
  (rien d'ambigu n'atteint le résolveur) ;
  (3) **réutilisation R7** : proxy.exe embarque les octets scellés
  a10002/a10003, b20001-04, c30001-06 et c30011 (tcp-11 journal) à leurs
  RVA exacts — l'IAT existante est inchangée, deux entrées ws2_32 sont
  appendues (getaddrinfo 0x2350, freeaddrinfo 0x2358) ; tcp-07/08/09/10/
  12 et libc-05/06/07/09 ne sont pas embarqués (le patch à chaud du
  journal revient à M5) ; tcp-13 occupe le trou libre net 0x4200, la
  zone http étend .text2 depuis 0x4C00, http-12 prend le slot
  d'application 0x1800 ; (4) **surface de fuzzing** : http-01..09 +
  chaîne d'accumulation de http-10 — les V3 de chaque spécification lient
  le contrat au harnais P1-P5 de D45 ; la campagne million (étape d)
  vise CE périmètre ; les orchestrateurs relèvent de l'oracle à
  scénarios et du terrain (§ 8.4), pas du fuzz aveugle — ils n'ont pas
  d'entrée non fiable directe ;
  (5) **règles de tranchement notables** : POST/PUT sans Content-Length et
  sans Transfer-Encoding → 411 (RFC) ; Transfer-Encoding présent → 501
  (le relais en flux n'est pas dans le périmètre M3 — refus honnête) ;
  forme origine sans Host → 400 (RFC 7230 §5.4) ; CONNECT sans port → 400
  (pas de schéma, pas de base de déduction — jamais deviner) ; forme
  absolue sans chemin → chemin « / » par DÉFINITION (fixture http-08,
  pas une déduction d'exécution) ; la version du client est relayée
  telle quelle (span d'origine, jamais « normalisée ») ; la réécriture
  réutilise les SPANS et fixtures des blocs propriétaires — aucune table
  de méthode recopiée (T5).
- **Alternatives rejetées** : parseur monolithique dans la session (non
  falsifiable par propriétés, non réutilisable, le fuzz exige des feuilles
  pures) ; MAX_LIGNE séparé de MAX_TETE (deux limites pour un même
  tampon — redondance, une seule reste) ; accepter le LF nu (chaque
  tolérance de format est une surface de contrebande — l'histoire
  « request smuggling » est la preuve) ; relais réponse avec parsing
  Content-Length (M3 n'a pas besoin de cadrer ce qu'il relaie) ; keep-
  alive et pipelining côté client (une requête par connexion — curl
  reconnecte, la complexité est reportée) ; comparaison insensible à la
  casse pour schéma/méthodes (une seule insensibilité obligatoire suffit —
  celle des noms d'en-tête) ; réutiliser win-07 (démo) pour la connexion
  amont (adresse et port cuits dans ses octets — incompatible avec une
  cible arbitraire) ; reverse-spec de tcp-09 comme session proxy (sa
  boucle écho est l'anti-contrat du proxy : il faut parser, pas renvoyer).
- **Développement** : entrée 35 du journal de travail.

### D47 — étape (b) de M3 : le proxy existe — plan d'adressage arrêté sur mesure, treize notations écrites à la main, oracle à scénarios (153 036 cas verts) et proxy.exe scellé 0.4.0-dev.1 (carte génération 5, 38 blocs sur 4 artefacts) ; deux révisions de spécification nées de l'implémentation (http-06:R2 le trou du succès excessif, http-10:R2 le relais borné) et un défaut de notation vaincu par le différentiel (http-08)

- **Statut** : active · **Date** : 27 octobre 2026
- **Contexte** : étape (b) des prochaines étapes de D45 — la couche I
  écrite-avant-code (D46) devient du code machine : plan d'adressage
  arrêté, brouillons de notation à la main, auteur M3 (résolution
  d'étiquettes), oracle à scénarios, build de proxy.exe. La discipline
  R2 s'applique à nous-mêmes : quand l'implémentation révèle un trou
  DANS une spécification, la spécification est révisée AVANT que le
  verdict révisé n'existe dans un artefact — contrat stable au sens R4
  pour tout verdict déjà rendu.
- **Choix retenu** : (1) **arrêt mesuré des zones** (m3/layout.py) : la
  préfiguration D46 sous-estimait la réalité des notations — mesurées
  par auteur : http-02 424 o (préfig 256), http-04 252 (192), http-07
  307 (192), http-08 246 (256 attendus), http-10 1 746 (1 024), tcp-13
  402 — la zone http est réarrêtée aux règles D8 (multiples de 64,
  alignés 16, padding ≥ 16) : http-01..12 depuis 0x4C00, http-10
  0x5580+0x800, http-12 au slot d'application 0x1800 (entrée PE) ;
  tcp-13 occupe 0x4400-0x45BF (l'ancienne zone trampoline M2 devient
  INT3 : aucun patch à chaud à ce jalon, le trou 0x4200 reste INT3) ;
  l'IAT gagne TROIS entrées appendues — getaddrinfo, freeaddrinfo ET
  connect (la préfiguration oubliait connect, exigé par tcp-13:I1) ;
  (2) **http-06:R2 — le trou du succès excessif** : à R1, Q1 (tête
  complète) ne bornait pas la longueur — une tête AVEC terminateur
  au-delà de 8192 rendait le verdict succès, ouvrant deux défauts
  réels : (a) contournement de la réponse 431 (une tête de 12 Kio était
  parsée puis réécrite), (b) débordement du tampon de réécriture de
  http-10 (11,75 Kio utiles) pour les têtes de ~11,75 à 16 Kio —
  corruption de la pile session ; R2 borne Q1 (longueur ≤ MAX_TETE) et
  étend Q3 au terminateur au-delà de la limite ; contrat stable R4 pour
  tout verdict déjà rendu à R1 ; (3) **http-10:R2 — le relais borné** :
  le corps de requête est relayé par des boucles tcp-03/tcp-04 INLINE
  de la session (même discipline d'émission intégrale octet exact que
  http-09, mais BORNÉE Content-Length — http-09, à fermeture
  délimitée, s'arrêterait à l'EOF du client qui attend la réponse sur
  la même connexion : interblocage documenté) ; la pompe détachée du
  tunnel reçoit son argument compacté (amont<<32)|cliente — handles
  Win32 significatifs sur 32 bits, handle fermé immédiatement après
  restitution (miroir tcp-12:I4, unique entrée IAT CloseHandle de la
  session) ; ligne « connexion entrante » déléguée par http-12:Q3 ;
  assistants internes documentés en I5 (.emettre, .copier,
  .pompe_amont — pile équilibrée, miroir .protger de tcp-07) ;
  (4) **http-08 — un défaut de notation vaincu par le différentiel** :
  le raccourci « deux-points en position 0 → verdict 3 » omettait de
  vérifier le « // » qui suit — or la spécification Q2 est explicite :
  une cible sans « :// » et sans « / » initial est une forme origine
  invalide (verdict 1, ex. « :A\x18\x8b ») ; le préfixe VIDE reste
  verdict 3 (« ://x » contient « :// », seul Q4 peut le posséder) ;
  corrige par le chemin général (bornes + double barre), 246→241 o ;
  (5) **le crash EST une détection** : l'oracle convertit tout crash
  d'exécution (lecture hors bornes, INT3, opcode invalide) en échec
  oracle nommé — un bloc qui crash viole son contrat ; la falsification
  (un bit retourné dans http-06) se manifeste en crash : détectée ;
  (6) **résultat** : proxy.exe 0.4.0-dev.1 — 19 456 octets, 4 sections,
  kernel32 x10 + ws2_32 x13, DYNAMICBASE+HEVA+NX, entrée 0x1800 ;
  oracle structurel 523 verrous + différentiel 153 036 cas verts
  (graine 1, re-vérification graine 2 verte) + falsification détectée ;
  R7 : 13 blocs octet-identiques aux artefacts scellés M0/M1/M2 ;
  carte génération 5 (quatre fragments chiffrés XChaCha20-Poly1305,
  signature Ed25519, 38 blocs indexés sur 4 artefacts — hello.exe,
  selftest.exe, echo.exe, proxy.exe), verrou croisé 38 empreintes ;
  sha256 85d2aa21c1532a50…af190fb52.
- **Alternatives rejetées** : conserver http-09 pour le corps de
  requête (interblocage : le client attend la réponse sur la même
  connexion — la pompe s'arrêterait à son EOF) ; aligner le modèle de
  l'oracle sur la notation fautive http-08 (le modèle suit la
  spécification, I > B > C — jamais baisser l'oracle au niveau du bug) ;
  traiter le crash de falsification comme un défaut du harnais (un
  crash EST une violation de contrat, donc une détection) ; laisser
  http-06:R1 en place (le succès excessif = contournement 431 ET
  débordement réel de tampon) ; un coussin uniforme au lieu de l'arrêt
  mesuré (les règles D8 imposent le multiple de 64 et le padding
  minimal, pas l'à-peu-près) ; embarquer tcp-07/08/09/10/12 et
  libc-05/06/07/09 dans proxy.exe (aucun appelant à ce jalon — la
  carte les indexe sur leurs artefacts respectifs, le patch à chaud
  revient à M5).
- **Développement** : entrée 36 du journal de travail.

### D48 — lignée terrain : le superviseur — TOUS les tests en 1 clic par une GUI écrite à la main, journal téléversé automatiquement dans le dossier test du Drive ; curl.exe relais TLS (le superviseur ne contient NI TLS NI client HTTP), jetons en annexe hors dépôt, réutilisation maximale de la coquille démo éprouvée (R7 : 11 blocs octet-identiques)

- **Statut** : active · **Date** : 27 octobre 2026
- **Contexte** : exigence directe du développeur — « génère un
  fichier .exe afin d'effectuer tous tes tests en 1 clic via une GUI,
  et je veux que cet exe envoie directement les logs des tests
  automatiquement dans un dossier du drive que tu pourras examiner
  pour la suite du projet ». Le constat fondateur : la boucle terrain
  § 8.4 restait MANUELLE à chaque maillon (LISEZMOI à écrire, runs à
  conduire à la main, journaux à copier-coller dans le dossier test,
  récupération au laboratoire) — chaque run terrain coûtait au
  développeur une procédure multi-étapes, et l'étape (c) de M3
  (proxy transparent pour curl) attendait justement un run. La
  réponse est une NOUVELLE lignée, pas un jalon : `terrain/`
  (blocs f6xxxx, carte génération 5) est le HARNAIS du terrain —
  il teste les jalons, il n'est pas un jalon.
- **Choix retenu** : (1) **lignée séparée, version au-dessus** :
  superviseur.exe 0.5.0-terrain.1 (u64 0x00050101, plancher
  0x00050000 — monotonie au-dessus de proxy 0x4.0), blocs f6xxxx,
  22 blocs embarqués = 11 réutilisés R7 (io M0, libc M1, tcp-06 M2,
  coquille win-03/04/05/06 de demo.exe 0.3.0-demo.9 — la coquille
  GUI qui a SURVÉCU au terrain D36-D43, bouton « TOUT DÉMARRER »,
  miroir écran+fichier) + 11 nouveaux (sup-01/02/09/11/21/22/31/
  33/34/35/36) ; (2) **curl.exe relais TLS** : le superviseur ne
  déchiffre rien, ne signe rien, ne parse aucun HTTP client — il
  compose des lignes de commande et lit des fichiers de sortie ;
  la cryptographie vit dans schannel (composant système, comme
  ws2_32 vit le TCP) — la frontière mécanique reste au process/
  IAT (CreateProcessA + tuyaux), zéro surface cryptographique
  manuscrite ; (3) **l'annexe terrain_jetons.bin** : 4 champs
  ASCII NUL-terminés contigus (client_id, client_secret,
  refresh_token, token_uri, ≤ 480 o), lue par sup-35, posée au
  dossier test PAR LE CANAL DE LIVRAISON uniquement — jamais dans
  le dépôt (interdit 11), jamais un octet au journal (interdit
  dérivé : le journal téléversé ne doit pas fuiter ses propres
  clés) ; (4) **la voie Drive est EXACTEMENT celle de drive_sync.py**
  (D12) : rafraîchissement OAuth (POST urlencodé), session
  resumable (POST métadonnées, URL de session lue dans les en-têtes
  -D), PUT --data-binary du journal — les canaux terrain et
  laboratoire convergent, un seul comportement à faire confiance ;
  (5) **trois tests, ordre séquentiel T1→T2→T3** (le port 25000 est
  partagé par démo et proxy, l'envoi vient en dernier sur le journal
  complet) : T1 rejoue demo.exe SANS main humaine (FindWindowW,
  BM_CLICK par SendMessageTimeoutW, fin sondée par MARQUEUR de
  journal — pas de sommeil fixe : la fin est un événement, 17 lignes
  exactes vérifiées par memcmp, journal démo embarqué BRUT) ; T2
  lance proxy.exe avec tuyaux (bannière memcmp 40 o, curl http
  neverssl.com puis https example.com au travers, événements console
  du proxy vérifiés 35 o/43 o exacts, « quit » sur stdin, exit 0,
  flux embarqué BRUT — les pages reçues sont comptées, jamais
  journalisées : journal d'événements, pas d'octets, discipline M3) ;
  T3 téléverse le journal du run (nom unique
  terrain_YYYYMMDD_HHMMSS.txt — les constats s'accumulent sans
  jamais s'écraser) ; (6) **charte zéro gel / zéro fuite** : toute
  attente est un événement BORNÉ (PeekNamedPipe, WaitForSingle-
  Object, SendMessageTimeoutW, sondage de marqueur avec timeout) —
  le superviseur ne peut jamais se bloquer sans rendre son verdict ;
  tout handle fermé sur TOUT chemin y compris d'échec (vérifié par
  l'oracle : liste des CloseHandle observés) ; un test KO
  n'arrête pas les suivants (le journal embarque l'échec et
  continue) ; (7) **l'oracle à scénarios** : 807 verrous
  structurels (contrats I vérifiés par bloc), 10 080 cas verts
  (différentiel sup-22 10 000 cas contraints + comportemental :
  horloge fixée, 7 vecteurs win-11 transposés, coquelle GUI entrée
  complète + clic unique, scénario nominal COMPLET avec spawn/pipe/
  findwindow scriptés, 5 scénarios d'échec — démo absente, journal
  non conforme, curl KO, jetons absents, OAuth muet), falsification
  24/24 cibles R10 (octets 11/23) + 5 mutations ciblées (constante
  17, longueur d'étiquette, ordre T1/T2/T3, nettoyage, timeout
  d'arrêt) ; 6 classes de défaut attrapées AVANT build (constante
  terrain_, mode .curl, flux bannière 39→38, mapping .champ décalé,
  7 traces valeur en mode 0, SA consommé avant initialisation) —
  le système a fonctionné comme conçu ; (8) **résultat** :
  superviseur.exe — 20 992 octets, 4 sections, WINDOWS_GUI, entrée
  0x1400 (sup-01), kernel32 x24 (3 IAT : #1/#2 héritées + #3
  CreateProcessA/WaitForSingleObject/GetExitCodeProcess/
  DeleteFileA/PeekNamedPipe/ReadFile/WriteFile…), user32 x17
  (2 IAT : #1 héritée + #2 FindWindowW/FindWindowExW/
  SendMessageTimeoutW), gdi32 x1, DYNAMICBASE+HEVA+NX ; carte
  génération 5 (22 empreintes indexées, signature Ed25519, verrou
  croisé 22, cristallisation 10/10 sur les 22 blocs) ; sha256
  d73aa99cea0601de23f504d6c21b50d99fef20a28eec7aceb7d8617e5e873a10
  (md5 21ed1ba25909b46043eaede049cd4ac1).
- **Alternatives rejetées** : WinHTTP/WinINet dans l'exe (une
  surface TLS manuscrite est invérifiable et infinie — curl.exe est
  un composant système comme ws2_32, la dépendance OS est assumée
  par contrat) ; l'upload multipart/related (fabrication manuelle
  pénible et fragile — resumable est la voie drive_sync.py éprouvée) ;
  des threads par test (séquentiel obligatoire : le port 25000 est
  partagé, l'envoi vient en dernier) ; parser les pages reçues par
  curl (ce qui traverse n'est pas à nous — journal d'événements,
  pas d'octets) ; un exe console (l'exigence dit UNE GUI — la
  coquille démo est éprouvée terrain, on la réutilise) ; écrire le
  journal dans %TEMP% (journal À CÔTÉ de l'exe : le développeur le
  VOIT, et il survive aux nettoyages) ; recomposer le chemin du
  journal dans sup-35 (BUF_CHEMIN est la source de vérité posée par
  sup-11 — jamais deux propriétaires) ; réutiliser win-07 démo
  comme client (soudé à 127.0.0.1:25000 — déjà rejeté en tcp-13) ;
  embarquer les jetons dans le binaire (le binaire est livré et
  synchronisé — l'annexe voyage par le canal de livraison, le dépôt
  reste propre).
- **Développement** : entrée 37 du journal de travail.

### D49 — le kit embarqué : « 1 seul exe qui contient tout » (27/10/2026)

**Constat développeur** (27/10, après le run de livraison terrain.1) :
« fais moi 1 seul exe qui contient tout » + capture Defender —
« Trojan:Script/Wacatac.C!ml » niveau Grave sur le proxy.exe POSÉ dans le
dossier de test téléchargé. Deux exigences en une : la manipulation du kit
quatre-fichiers (superviseur.exe + demo.exe + proxy.exe + terrain_jetons.bin
à poser côte à côte) disparaît, et la fausse alerte antivirus reçoit une
réponse d'ingénierie, pas un contournement.

**Décision** : les trois artefacts du kit vivent EMBARQUÉS dans
superviseur.exe, section .blob lecture seule (RVA 0x8000) — demo.exe 0.3.0
(16 384 o, scellé M2, md5 73c064fb…), proxy.exe 0.4.0-dev.1 (19 456 o,
scellé M3, md5 8740e1ca…) et l'annexe de jetons D48 (248 o). Le nouveau
bloc sup-37 (entrée à mode ecx 0/1 : extraire/nettoyer, @0x6600, 984 o)
pose chaque artefact par CreateFileA CREATE_ALWAYS + boucle WriteFile
512 o DEPUIS l'embarqué (jamais de copie intégrale en mémoire —
TAMPON_CMD est trop petit, c'est le kernel qui copie), RELIT le fichier
posé octet par octet (ReadFile 512 o + memcmp scellée : la preuve vit sur
le disque), journalise lignes S04/S05 + md5 attendus (constantes du plan,
ASSERTÉES au build contre les scellés), et retire les trois fichiers après
T3 (mode 1 — le dossier ne garde que le journal). sup-09:R2 orchestre :
porte -> libc -> extraction -> T1 -> T2 -> T3 -> nettoyage -> verdict ; un
test sauté pour extraction impossible COMPTE ÉCHEC ; un T3 non applicable
(variante publique) n'est PAS compté. L'emplacement de l'annexe
(u64 longueur + 248 o, @0x10C10) est le SEUL octet mutable de l'image :
EXCLU de la table R10 (27 entrées + terminateur — la zone blob
en-tête+demo+proxy est couverte, l'intégrité du kit vit à la porte),
propriété de la VARIANTE. Deux variantes du MÊME code : publique
(dépôt — emplacement à zéro, T3 non applicable, jamais de secret committé)
et livraison (--jetons — annexe D48 intégrée, écart public/livraison
CONFINÉ à l'emplacement, asserté au build, livrée au dossier test
uniquement, terrain/livraison/ gitignoré).

**L'alerte Defender, réponse d'ingénierie** : Wacatac.C!ml est une
détection d'apprentissage (suffixe !ml) — un binaire sans éditeur, sans
ressources, sans signature, qui écoute un port et relaie des connexions :
c'est le métier légitime d'un proxy ET le portrait-robot d'un proxy
malveillant. Le fichier livré était byte-exact le scellé (md5 vérifiable,
notation auditable). Réponse : VERSIONINFO (FileDescription « TRIADE
superviseur terrain », version 0.5.0.2) + manifeste asInvoker en section
.rsrc (RVA 0x7000, RT_VERSION + RT_MANIFEST) — l'habillage légitime face
aux heuristiques ; les artefacts voyagent embarqués (plus de proxy.exe nu
posé à côté) ; l'exclusion antivirus reste un choix documenté côté
LISEZMOI (avec le md5 comme outil de confiance). Aucune signature
authenticode (pas de certificat — hors périmètre zéro-outil).

**Alternatives rejetées** : embarquer les jetons dans le binaire DU DÉPÔT
(la variante publique les exclut par construction — le dépôt reste
propre, D48 honoré) ; extraire vers %TEMP% (exécution depuis un dossier
caché = comportement de dropper, pire pour les heuristiques — on extrait
À CÔTÉ de l'exe, visible, et on nettoie) ; garder les fichiers posés
après le run (l'exigence dit UN exe — le dossier ne garde que le
journal) ; vérifier par md5 CALCULÉ au run (aucune crypto dans le
superviseur : le md5 affiché est la constante du plan prouvée au BUILD,
la preuve d'intégrité du run est la relecture octet à octet) ; étendre
sup-36 avec une écriture-depuis-pointeur (sup-36 .ecrire écrit depuis
TAMPON_COMPO <= 536 o — inutilisable pour 16 Ko, et toucher un bloc
terrain.1 eût sali le diff chirurgical) ; la double entrée fixe
.extraire/.nettoyage (aligner une étiquette interne à 0x6800 à la main :
fragile — le dispatch à mode vit à la première instruction) ; patcher
l'emplacement à la livraison (deux builds déterministes = même résultat,
zéro patch binaire, oracle vert sur les deux chemins).

**Développement** : entrée 38 du journal de travail.

### D50 — terrain.3 : le défaut d'un octet qui empêchait tout lancement — SizeOfHeaders doit couvrir la table des sections (règle du chargeur réel, apprise du terrain)

**Constat développeur (27/10 soir)** : « il ne se passe rien quand je lance
superviseur.exe » — double-clic, aucun message, aucune fenêtre, aucun
processus. terrain.2 (D49) était donc MORT AU CHARGEMENT sur la machine
cible, alors que toute la chaîne interne était verte (oracle 10 102 cas,
audit 53 contrôles, cristallisation 10/10).

**Diagnostic (autopsie PE comparative)** : décodage champ par champ de
superviseur.exe contre demo.exe (éprouvé terrain, demo.8) — un SEUL écart
délétère : `SizeOfHeaders = 0x200` alors que l'image a SIX sections, dont
les en-têtes réels (DOS 64 + PE 24 + opt 240 + 6×40) mesurent **0x238** :
la table des sections — le pied droit du header .rsrc et TOUT le header
.blob — déborde de la zone d'en-têtes déclarée. Le chargeur Windows
refuse l'image avant d'exécuter le moindre octet : « il ne se passe
rien ». Origine du défaut : `ecrire_pe32plus` écrivait `L.FILE_ALIGN`
dans le champ SizeOfHeaders — valeur qui, pour TOUS les artefacts
précédents (quatre sections ou moins, en-têtes réels 0x1E8), coïncidait
PAR HASARD avec la taille arrondie correcte. La coïncidence a vécu
jusqu'à la première image à six sections.

**Classement** : 9e classe de défaut invisible à l'émulation (taxonomie
§ 8.5) — l'oracle aveugle au chargeur réel : l'émulateur mappe les
sections PAR LE PLAN (offsets L.TEXT_FILE etc.), jamais par l'en-tête du
fichier lui-même ; pefile, de son côté, parse sans valider cette règle.
Le vert de l'oracle était sincère : le code est irréprochable, c'est
l'ENVELOPPE que le chargeur refusait.

**Décision** :
1. `SIZE_HEADERS = 0x400` dérivé au plan (asserts : couvre la table,
   aligné FILE_ALIGN, avant la première section brute) — le champ est
   écrit depuis le plan, plus jamais depuis FILE_ALIGN.
2. `valider_pe` applique la règle du chargeur RÉEL en fail-closed :
   SizeOfHeaders couvre la table des sections, aligné, égal au plan,
   et toute section brute commence après les en-têtes.
3. L'oracle apprend à refuser ce que Windows refuse : `Emulateur.__init__`
   valide l'en-tête du FICHIER (pas du plan) avant tout mappage.
   Falsifiabilité prouvée : l'oracle rejette l'ancien terrain.2 avec le
   diagnostic exact (« SizeOfHeaders 0x200 ne couvre pas la table des
   sections 0x238 ») et accepte terrain.3.
4. Audit étendu à 61 contrôles : règle chargeur, reproductibilité du
   défaut chez le prédécesseur, diff chirurgical borné octet par octet,
   et preuve qu'AUCUNE zone R10 ne couvre les IAT (mutées par le
   chargeur à la résolution — la porte reste verte après résolution).
5. Re-scellage 0.5.0-terrain.3 (u64 0x00050103, FileVersion 0.5.0.3,
   manifeste 0.5.0.3) : 23/23 blocs intacts, .rdata limité à
   L00/table R10/u64 (3 octets), .text2 à S00 (1 octet), page d'en-têtes
   au champ SizeOfHeaders LUI-MÊME (1 octet : 0x02→0x04 à l'offset
   0x95) ; oracle 10 102 cas verts + falsification 27/27 ; carte
   génération 5 re-scellée, cristallisation 10/10 (graines 22-31).
   Publique : md5 2fb19c0f…, sha256 3a080af6…. Livraison : md5
   40b2f350…, sha256 7f9a31ec…. LISEZMOI v3 : section « POURQUOI IL
   NE SE PASSAIT RIEN » (explication honnête, md5 de confiance,
   consigne de supprimer l'ancien fichier).

**Alternatives rejetées** : rebâtir en quatre sections (le kit exige
.blob/.rsrc — six sections est la bonne structure) ; patcher le binaire
livré à la main (zéro patch binaire : rebuild déterministe de la chaîne
complète) ; écrire un CheckSum non nul (le chargeur l'ignore en mode
utilisateur ; demo/proxy éprouvés à 0 — ne pas toucher) ; retirer
DYNAMIC_BASE (aucun lien : la relocation est ABSOLUTE-only, l'ASLR ne
touche pas la page d'en-tête ici) ; corriger sans re-sceller (la
discipline R10 exige version + carte à chaque image nouvelle).

**Développement** : entrée 39 du journal de travail.

## Décisions de souveraineté (D84–D87, 28 octobre 2026)

Directives développeur du 28/10 (après D83) : passage sous licence BSL, puis
renforcement de la preuve cryptographique au programme v0.6.0 sur trois axes —
attestation de non-exfiltration, interrupteur d'homme mort, filigrane
d'intention. La menace nommée par le développeur : **l'expropriation par
l'employeur** — un tiers qui s'empare du binaire, du dépôt, voire des clés du
poste, et ferait vivre le code sans son auteur. Les trois axes cryptographiques
et la barrière juridique se répondent : la licence pour les tribunaux, les
preuves pour la machine. Format normalisé § 15.1 de la spécification.

### D84 — Licence BSL 1.1 : le dépôt devient Business Source

| Champ | Valeur |
|---|---|
| Concédant | Alexis Lopez |
| Œuvre concédée | Protocole TRIADE (code + docs), secrets exclus |
| Additional Use Grant | None |
| Change Date | 2030-10-28 |
| Change License | GPL v3.0 ou ultérieure |

**Décision** : le dépôt `triade` passe sous **Business Source License 1.1**
(fichier `LICENSE` à la racine, termes officiels MariaDB verbatim — le
covenant de concédant interdit toute autre modification que les paramètres).
Jusqu'à la Change Date, seuls la copie, la modification et l'usage **hors
production** sont concédés : tout usage de production — y compris par ou pour
le compte d'un employeur ou de toute entité commerciale — exige une licence
commerciale écrite du concédant. À la Change Date (ou au quatrième anniversaire
de la première distribution publique d'une version, si antérieur), l'œuvre
converge vers GPL v3.0+. **Les secrets et matériaux de garde sont EXCLUS de
l'œuvre concédée** (`.keys/`, conteneurs TRIADE-CF1+, `PHRASE-CONTROLE-
COFFRE.txt`, `.gdrive/`, jetons) : leur valeur tient à leur secret, pas à un
droit d'usage — leur présence dans une copie ne concède rien.

**Justification (fonction objectif, Sécurité d'abord)** : la menace
d'expropriation est à la fois technique (vol des octets et des clés — cf. D76,
l'exposition a déjà eu lieu) et juridique (l'employeur revendique le travail).
GPL/MIT/Apache concéderaient d'emblée à l'employeur un usage libre — aucune
barrière. La BSL inverse la charge : l'usage en production sans licence est une
violation qui *termine automatiquement* les droits (clause des Terms), et la
convergence programmée (GPL à 4 ans) préserve la promesse d'ouverture de la
recherche : l'œuvre ne peut pas être capturée à jamais par personne, pas même
par le concédant. La Date de conversion peut varier par version (clause des
Terms) : le développeur conserve la main version par version.

**Alternatives rejetées** : GPL immédiate (usage libre concédé d'emblée —
exactement le scénario qu'il faut fermer) ; MIT/Apache-2.0 (permissifs, aucune
condition d'usage) ; tous droits réservés (aucune voie légitime pour la
communauté de recherche, pas de promesse d'ouverture — l'article v0.4 a besoin
d'un chemin de réutilisation repérable) ; CC BY-NC (prévu pour les œuvres de
l'esprit, inadapté au code exécutable, applique mal le seuil
production/non-production).

**Développement** : entrée 73 du journal de travail. Les en-têtes de fichier
source (courte notice BSL par fichier) seront ajoutés progressivement aux
prochains scellages — la licence s'applique par copie dès maintenant via
`LICENSE` + README.

### D85 — v0.6.0 axe 1 : attestation cryptographique de non-exfiltration du coffre

**Décision** : la révision v0.6.0 exigera que l'environnement d'exécution de
l'IA fournisse une **attestation matérielle** (TPM 2.0 measured boot / enclave
SGX, quote vérifiable ancrée à une racine de confiance) couvrant le code qui
manipule les données TRIADE-CF1 : ce code (i) est identifié octet par octet
par l'attestation, (ii) n'émet AUCUNE donnée dérivée du coffre vers une API
cloud — les sorties sont scellées à la racine locale. Le coffre CF2 marquera
ses conteneurs « exige-attestation » et **refusera par défaut de déverrouiller
sans quote valable** (fail-closed), avec procédure de dérogation explicite et
consignée — l'arbitrage PERTE > EXPOSITION (D81) restant la décision finale du
développeur, prise en connaissance de cause.

**Formulation honnête de la preuve** : une « preuve à divulgation nulle de
non-stockage » au sens strict n'existe pas pour une exécution arbitraire —
aucune construction ZK ne prouve une absence historique sur du code non
contraint. L'opérable, spécifié tel quel : (a) le code manipulant le coffre
est audité sans voie d'egress des dérivés du coffre ; (b) ce code exact est
attesté (identité + intégrité par la quote) ; (c) l'exécution en enclave
scellée rend la sortie illisible hors de la machine (sealing local). La
conjonction (a)∧(b)∧(c) est la preuve de confinement la plus forte
constructible ; la spécification v0.6.0 la nommera sans la survendre.

**État actuel consigné** : l'infrastructure d'exécution actuelle de l'assistant
(VM cloud sans TEE) **ne peut pas fournir cette attestation** — l'exigence est
écrite maintenant, satisfaite quand une infrastructure TEE sera disponible ;
entre-temps les mitigations en vigueur restent la garde durable D81, la
rotation des lignées (D80) et la fenêtre d'exposition consignée.

**Alternatives rejetées** : confiance dans l'honnêteté de l'agent (statu quo
pré-D81, déjà invalidé par l'incident d'exposition) ; interdire à l'IA toute
manipulation du coffre (tue la fonction : l'assistant doit relire les lignées
pour sceller — D75) ; attestation logicielle seule, journal signé par clé
logicielle (falsifiable par l'hyperviseur, ne prouve pas le confinement) ;
« ZK mathématique » de non-émission (impraticable, survendue — cf.
formulation honnête).

**Critère de sortie** : un conteneur CF2 « exige-attestation » s'ouvre avec
quote valable et REFUSE sans quote (échec nommé, pas de silence) ; la
vérification de quote rejette quotes altérées et rejouées (falsifiabilité
démontrée en laboratoire).

### D86 — v0.6.0 axe 2 : interrupteur d'homme mort du coffre (Shamir, destruction des fragments)

**Décision** : en v0.6.0, le conteneur CF2 chiffre ses entrées sous une clé
maîtresse **jamais stockée entière** : clé découpée par Shamir en N fragments
logés dans des gardes distinctes (répertoires à ACL distinctes, supports
séparés) ; le déverrouillage reconstitue la clé en RAM puis l'efface. Une
**sentinelle** surveille la couche C (cartes et artefacts) par audit d'accès
(ETW/ACL Windows) : accès en lecture par un processus hors liste blanche →
**destruction immédiate des fragments présents** (écrasement multi-passe, TRIM
si SSD) — sous le seuil de reconstitution, Shamir est informationnellement
sûr : le coffre devient indéchiffrable, pas seulement « révoqué ». Le code
volé reste inexploitable pour l'employeur : les enveloppes de carte sont mortes
avec le coffre.

**Adversaire modélisé, borne consignée** : processus tiers aux privilèges
*utilisateur* (l'agent d'audit de l'employeur, un outil concurrent) — PAS un
attaquant admin/noyau qui gèle d'abord la machine (édition froide) : une
sentinelle userland peut être tuée avant d'agir. La garantie honnête : la
sentinelle brûle les fragments *tant qu'elle vit* ; la fenêtre entre détection
et destruction est la surface résiduelle, mesurée au critère de sortie et
consignée § 13.1 étendu.

**Contrepartie arbitrée** : la destruction est irréversible PAR CONSTRUCTION —
une fausse alerte est une perte auto-infligée. Double seuil de déclenchement
(deux signaux indépendants : processus non blanchi ET lecture de contenu, pas
une simple ouverture d'attribut), liste blanche minimale (build, vérificateur,
éditeur du développeur), test de santé de la sentinelle. L'arbitrage PERTE
(fausse alerte) vs EXPROPRIATION appartient au développeur et sera consigné
avec la configuration retenue.

**Alternatives rejetées** : clé unique écrasée à la détection (une seule garde :
corrompue avant l'écrasement, rien n'est détruit — Shamir distribue la
destruction) ; cryptodestruction logique (« révocation » d'un drapeau —
inopérante si la clé a fuité avant) ; sentinelle en service noyau (hors
périmètre du protocole, esprit D7 : pas de code noyau) ; kill-switch réseau à
distance (dépendance réseau + canal de commande falsifiable — un tiers peut
déclencher la perte à distance, exactement l'inverse du but).

**Critère de sortie** : en VM de laboratoire, un scénario d'exfiltration
simulé (processus non blanchi lisant une carte) détruit les fragments et rend
le conteneur indéchiffrable (preuve par restauration de copies de fragments de
test) ; taux de fausse alerte nul sur la durée d'essai nominale consignée ;
latence détection→destruction mesurée et bornée.

### D87 — v0.6.0 axe 3 : filigrane cryptographique de l'Intention — clé Ed25519 hors-ligne, la souveraineté des mises à jour

**Décision** : chaque arbre de couche I (par artefact et par version) est
condensé (SHA-256 sur manifeste ordonné des fichiers) puis **signé par la clé
privée Ed25519 du développeur, générée et conservée hors-ligne** (machine hors
ligne ou support papier — JAMAIS dans le bac à sable de l'assistant :
discipline D30 « graine jamais confiée », étendue du sceau de carte au sceau
d'intention). Le dépôt porte la clé publique I et les signatures par version ;
la chaîne de build et le chemin de patch **refusent toute couche I dont la
signature échoue**. Corollaire : tout *diff d'intention* — mise à jour, patch,
nouvelle version — exige la clé physique du développeur. Voler le binaire
(couche B), le dépôt (B+C), et même les clés du poste (phrase de lignée, graine
de carte — scénario D76 déjà vécu) ne permet PAS de produire une mise à jour
valide : l'oracle et le verrou croisé rejettent l'update non signée. Le
développeur reste l'unique source d'évolution de l'intention.

**Hiérarchie des clés consignée (trois gardes, trois menaces)** :
(1) phrase de lignée — chiffre les enveloppes de carte, menace « vol du dépôt
au repos » ; (2) graine Ed25519 en ligne — signe les cartes, atteste les
FAITS (les octets scellés) ; (3) clé I hors-ligne — signe l'INTENTION,
atteste la VOLONTÉ (le droit de faire évoluer). La clé (3) est le seul des
trois secrets que le bac à sable ne verra jamais.

**Alternatives rejetées** : signer I avec la graine existante du dépôt (elle
vit dans le bac à sable — un vol du poste l'emporte, contre-exemple D76) ;
HMAC symétrique (la vérification exigerait le secret : chaque vérificateur
tiendrait la clé, distribution impossible) ; X.509/PGP (chaîne de confiance
tierce inutile, incohérent avec D4 : Ed25519 auto-porté) ; horodatage tiers
en dépendance dure (la date du commit signé git suffit en première intention).

**Critère de sortie** : cérémonie de génération hors-ligne documentée (script
+ mode d'emploi exécutable sans l'assistant) ; le dépôt vérifie la signature
I de tous les jalons scellés ; falsification d'un octet d'un `.md` de couche I
rejetée (falsifiabilité démontrée) ; un diff d'intention non signé refusé par
le chemin de patch (test en laboratoire).

**Développement commun D84–D87** : entrée 73 du journal de travail ; programme
inscrit à la feuille de route (`docs/PLAN_MILESTONES.md`, section v0.6.0).
La spécification PROTOCOLE_TRIADE passera à v0.6.0 quand les trois composants
seront écrits (modèle v0.5.1 : le coffre fut spécifié à l'implémentation, pas
avant). Positionnement : priorité à CF2 (D86) et au sceau I (D87) après le
scellage 0.5.0 de M4 — ils touchent les disciplines § 15.3 et FORMAT_CARTE
§ 11 et doivent s'intégrer aux cérémonies de rotation existantes ; l'attestation
TEE (D85) selon disponibilité d'infrastructure.

### D89 — M4 (b) : la convention du cadre de session TLS est AMENDÉE — zone de réception 2 × MAX_JETON, champs de géométrie +0x3A/+0x3C (tls-07 unique propriétaire) ; tls-07 notée-mesurée-prouvée

**Décision** : avant la notation de tls-07 (réception déchiffrée), la
convention du cadre arrêtée D81 est amendée sur DEUX points, exigés par la
spécification tls-07:R1 (écrite-avant-code D77, donc antérieure et
gouvernante) : (1) la **zone de réception passe de MAX_JETON à 2 × MAX_JETON
(32 768 o)** — P1/E2 de la spec : « le résidu Extra suivi des octets bruts
récents », borne E2 « longueur utile > capacité » ; TAILLE_CADRE 0x8260 →
0xC260 (http-10:R2, futur propriétaire mémoire, fournira le cadre à cette
taille) ; (2) les **deux u16 réservés « (zéro) » @+0x3A/+0x3C sont
revendiqués par tls-07** (unique propriétaire — charte m4/I § 6 : le tampon
résiduel Extra appartient à tls-07 seul) : +0x3A = longueur utile réception
(la région vivante), +0x3C = offset résidu (où elle commence). La sémantique
est arrêtée par la lecture géométrique de tls-07:Q1 « l'appelant pompe ce
clair AVANT tout nouvel appel (il sera écrasé) » : **l'écrasement est
l'œuvre de l'appel SUIVANT** — tls-07 normalise l'offset à 0 au début de
chaque appel (le lot vivant descend en tête par libc-01, copie en avant :
dest < src sûr même en recouvrement), le clair pompé depuis l'appel
précédent est de la mémoire morte. Un déplacement DANS l'appel de livraison
détruirait le span chaque fois que résidu > en-tête (le cas banal de deux
enregistrements dans un même lot) : cette lecture est la SEULE qui satisfait
les trois exigences à la fois (span dans la zone, pompage après le retour,
résidu en tête). Invariant tenu : après tout appel qui a normalisé, les
champs décrivent EXACTEMENT la région vivante physique ; au refus E2 (garde
UNIQUE sur la somme offset + lot > capacité, AVANT tout appel et tout
déplacement — elle subsume la longueur seule, une garde redondante ayant
été nommée infalsifiable par le différentiel puis supprimée), zone et
champs restent INTACTS.

**Preuve d'innocuité contre l'héritage scellé** : aucune notation existante
(tls-01..06, héritage M3) n'écrit +0x3A/+0x3C (vérifié) ; tls-04 voit la
zone agrandie comme « ≥ MAX_JETON » — ses gardes jeton (MAX_JETON) restent
exactes ; aucun octet scellé ne bouge (R7).

**Livré avec** : tls-07 notée à la main (394 o / 79 instructions, slot
préfiguré 0x6A40×0x300 conservé, padding 374 ≥ 16 — D8) ;
`m4/harnais_reception.py` : V2 SEIZE scénarios EN CHAÎNES (le rôle appelant
joué par le harnais lit la géométrie au cadre et réceptionne par-dessus —
la convention éprouvée de bout en bout ; le span d'un lot à deux
enregistrements reste OCTET PAR OCTET intact après le retour : la preuve
géométrique), V3a 4 000 appels + V3b 1 000 chaînes × 3-4 appels fuzzés
ZÉRO ÉCART, graines 20261028/20261029, V4 DIX mutations stable-en-taille
TOUTES ATTRAPÉES + témoin 16/16 — BILAN 34 PASS / 0 ÉCHEC × 2 graines.

**Reporté à tls-08** (l'orchestration, future notation) : l'état final de
tls-04 — le résidu de poignée s'il existe — devra initialiser les champs de
géométrie à l'entrée du relais (le cadre vierge les porte à zéro).

**Alternatives rejetées** : déplacer le résidu DANS l'appel de livraison
(détruit le span dès que résidu > en-tête — réfuté géométriquement) ;
garder la zone à MAX_JETON et relâcher la spec (la capacité 2 × MAX_JETON
est le contrat P1/E2 — c'est la convention qui sert la spec, jamais
l'inverse) ; copier le clair vers la zone d'émission pour le livrer
(tls-07:Q1 exige le span DANS la zone de réception, déchiffrement sur
place — aucun double tampon) ; une seconde garde E2 sur la longueur seule
(redondante face à la garde somme — infalsifiable, donc sans preuve : le
différentiel l'a nommée, elle est partie).

**Critère de sortie** : atteint — différentiel vert sur deux graines,
falsification 10/10, convention amendée dans layout.py (source unique) et
m4/I/README.md, entrée 75 du journal.

### D90 — M4 (b) : tls-08 (LA SESSION TLS CLIENTE — l'orchestrateur) notée-mesurée-prouvée ; paquet de session, VERDICT_CIBLE 7, fixtures console, drain du résidu et compensation intégrale par comptage

**Décision** : l'orchestrateur du jalon est noté (740 o / 157
instructions / 16 étiquettes, slot préfiguré 0x6D40×0x600 conservé,
padding 796 ≥ 16 — D8 : les adresses préfigurées de http-08:R2
@0x7340 et http-10:R2 @0x7480 restent exactes). TROIS conventions
nouvelles précèdent la notation (layout.py, source unique — fail-closed,
modèle D89) : (1) le **PAQUET DE SESSION** (P2 de tls-08 : « spans :
autorité cible [hôte, port], requête claire réécrite en forme origine,
socket cliente, contexte de réponse ») — écrit par http-10:R2, lu par
tls-08 aux offsets PAQUET_* (+0x00/+0x08 hôte, +0x10 port u16 ordre
hôte, +0x18/+0x20 requête, +0x28 socket cliente) ; le « contexte de
réponse » cité par la P2 vit dans le cadre http-10:R2 (table des
réponses, zones d'émission) et N'EST PAS consommé par tls-08 : la
réponse 502 suit le RETOUR du verdict — http-10:R2 mappe sur rax,
jamais sur le cadre. (2) **VERDICT_CIBLE = 7**, verdict PROPRE de
tls-08, hors domaine tls-02 (0-6) par construction : « cible
injoignable » — tcp-13 en échec (E1) OU tls-01 en refus (la cible ne
peut être ni connectée ni nommée pour la poignée). Les verdicts tls-02
(2-6) sont transportés TELS QUELS, jamais remappés. (3) DEUX fixtures
console .rdata à propriétaire unique tls-08 : « tunnel chiffre
etabli\r\n » @0x2C60 (état nommé Q1, aucun secret) et « certificat
rejete\r\n » @0x2C80 (I4 — LE critère M4).

**Trois règles propres à l'orchestrateur, dans sa notation** :
(a) le **DRAIN** — un verdict 0 de tls-07 avec résidu non vide est
rappelé SANS nouvelle réception : jamais un enregistrement déchiffrable
laissé en zone pendant que tcp-03 attendrait (le harnais D89 chaînait
déjà deux tls-07 sans réception : l'orchestrateur en fait sa boucle —
scénario dédié, mutation dédiée) ; (b) la **région vivante vide rend sa
géométrie morte** — offset repris en tête quand utile = 0 : sans cette
règle, un lot exactement consommé de 0x8000 (cas limite légal) ferait
dévier la garde chambre et tuerait une session Saine en verdict 5
(scénario frontière dédié) ; (c) la **garde chambre nulle AVANT
tcp-03** — r8 > 0 est le contrat P3 de tcp-03 : fail-closed avant
l'appel système (charte M3 § 9), verdict 5 « zone dépassée » (entrée
nommée de la table http-10:R2).

**Compensation intégrale (Q3)** : TOUT chemin (succès compris), l'ordre
EST le contrat — contexte détruit SI écrit (tls-05:1), credentials
libérés SI acquis (tls-05:2), socket serveur fermée SI ouverte (tcp-05) ;
les tests lisent le dwLower du cadre, la remise à zéro de tls-05 APRÈS
succès constaté est la garde anti-double (son I3) ; les champs de
compensation sont mis à zéro DÉFENSIVEMENT à l'entrée (précédent
tls-04/D83). L'échec d'une libération (E4) : « consigné (une
ressaisie) » se lit — verdict testé et nommé (le branchement), UNE
ressaisie de l'appel, l'ordre jamais interrompu, AUCUNE écriture au
cadre : écrire le verdict de libération écraserait le verdict de session
que http-10:R2 mappe (le rax prime). Le verdict 3 de tls-04 produit la
ligne console « certificat rejete » AVANT compensation (I4 — « cet
endroit précis » est la poignée ; un verdict 3 de tls-07 en plein relais
est un E3 réponse tronquée, sans ligne).

**Livré avec** : `m4/harnais_session.py` — l'intégration la plus large
du projet : DIX-HUIT blocs réels (hello-02 M0 ; libc-01/03/04/07 M1 ;
tcp-03/04/05/tcp-11 M2 ; tcp-13 M3 ; tls-01..07 M4 — R7, octets scellés
lus au dépôt), IAT entière en fausses adresses, entrée ABI exacte
(RSP ≡ 8 mod 16, P5 des blocs M2/M3). V2 VINGT scénarios (les sept de
la spec + treize frontières), chacun : cadre 0xD000 octet par octet,
paquet INTACT (clair de l'appelant jamais touché), contrat d'appels
complet (GAI → freeaddrinfo, ACH, ISC 11 arguments + descripteurs, QCA,
EM, DM, RECV/SEND, DSC/FCH, closesocket, ECS/WF/LCS — la ligne console
EXACTE) et COMPTES de compensation (Acquire 1 / Delete 0-1 [+1 en
échec simulé] / Free 1 [+1 idem] / tcp-05 serveur 1). V3 non applicable
(héritage M3 pour les orchestrateurs — le harnais est déterministe,
re-exécuté aux deux graines). V4 DOUZE mutations stable-en-taille
TOUTES ATTRAPÉES + témoin 20/20 — BILAN 53 PASS / 0 ÉCHEC × graines
20261028/20261029. Le différentiel a nommé TROIS défauts du HARNAIS
avant le vert (cadre-canari violant la virginité du contrat P1 — la
garde d'acquisition de tls-06 lisait le canari : le harnais doit
honorer « vierge » = zéro, pas le contredire ; tuple GAI ; verdict
attendu du scénario ACH) — aucun dans la notation : tls-08 est passée
verte sur ses mécanismes propres au premier passage complet (leçon D88
répétée).

**Reporté à http-10:R2** (future notation, points croisés notés) : le
verdict 4 (fin de contexte en poignée) et le verdict 2 (incomplet en
émission) transportés par tls-08 devront trouver leurs entrées de table
(« tunnel rompu » étendu ou entrées dédiées — l'énumération croisée de
sa Q3'/E2 devra être complétée) ; le « contexte de réponse » du paquet ;
la 502 « certificat rejete » (la ligne console est déjà produite PAR
tls-08 — ne PAS double-émettre).

**Alternatives rejetées** : remapper les verdicts tls-02 dans tls-08
(l'orchestrateur transporte, il ne traduit pas — tls-05:Q4 « tel quel »
est le précédent ; http-10:R2, propriétaire de la table, traduit) ;
écrire le verdict de session au cadre +0x30 (le rax est le contrat Q2 —
et un verdict de libération échouée écraserait la réponse) ; une boucle
de relais sans drain (un enregistrement déchiffrable dormirait en zone
pendant que tcp-03 bloquerait — le harnais D89 l'avait déjà prouvé en
chaînes) ; compenser par drapeaux internes plutôt que par les tests du
cadre (la remise à zéro de tls-05 est DÉJÀ la garde anti-double — un
second état doublerait la vérité) ; ressaisie non bornée (E4 dit UNE) ;
zéro défensif absent à l'entrée (précédent tls-04/D83 : la compensation
ne dépend pas de la bonne volonté de l'amont).

**Critère de sortie** : atteint — différentiel vert sur deux graines
(53 PASS × 2), falsification 12/12, comptage de compensation constaté
sur les vingt scénarios, conventions D90 dans layout.py (source unique),
entrée 76 du journal.

### D91 — M4 (b) : http-08:R2 (LA PREMIÈRE RÉVISION DU DOMAINE HTTP SCELLÉ) notée-mesurée-prouvée — verdict « cible TLS » rax = 4, l'héritage R1 prouvé par différentiel d'ancêtre émulé

**Décision** : la révision du parseur de cible est notée (326 o / 95
instructions / 15 étiquettes, slot préfiguré 0x7340×0x180 conservé,
padding 58 ≥ 16 — D8 : l'adresse préfigurée de http-10:R2 @0x74C0 reste
exacte ; incohérence documentation nommée et corrigée : la docstring de
layout.py disait 0x7480, valeur D77 antérieure à l'élargissement du slot
http-08:R2 à 0x180 — BLOCS_REVISIONS, le code, fait foi). La LECTURE
CONTRACTUELLE de la spec R2 (D77) est ARRÊTÉE avant la notation :
« rax = verdict "cible TLS" » se lit au pied de la lettre — rax = 4,
valeur propre de la révision, PORTÉE PAR LE RETOUR (convention D90 :
« http-10:R2 mappe sur rax, jamais sur le cadre » ; V2 de la spec :
trois familles « verdicts http/TLS/refus ») ; la zone d'accueil est
remplie AUX RÈGLES R1 (forme ABSOLUE = 1 : la STRUCTURE reste absolue,
le schéma vit dans le verdict — le port implicite 443 est déductible du
verdict, consigné dans la sortie, la décision d'appeler tls-08
appartient à http-10:R2) ; le Q3 hérité s'applique à l'identique
(« https:// » seul, « https:///chemin » → rax = 2, autorité vide, zone
intacte) ; les verdicts 1/2/3 et tout le comportement R1 hors schéma
sont INTACTS.

**Architecture de la révision (l'ordre des tests est documenté, I5)** :
« http:// » D'ABORD — le tronçon d'entrée R1 reproduit octet pour octet
(dword « http », word « :/ », byte « / » ; l'échec du word avec [4] ≠
':' va au test https ; l'échec du byte6 avec word réussi va DIRECTEMENT
à pas_absolu : [4] = ':' contredit 's', https est impossible —
l'héritage n'a pas bougé d'un octet) ; « https:// » ENSUITE, BYTE-EXACT
sur 8 octets (garde len ≥ 8 AVANT toute lecture de [rcx+7] : jamais de
lecture hors span) ; le début d'autorité est PORTÉ dans rdx dès le
match (lea rdx, [rcx+7] / [rcx+8]) — LA GÉOMÉTRIE PORTE LE SCHÈMA — et
le verdict est déduit STRUCTURELLEMENT à l'écriture : lea r11,
[rcx+8] ; cmp rdx, r11 ; mov r11d, 1 (les drapeaux du cmp survivent au
mov) ; je .ecrit_tls. LE SCHÉMA PRÉFIXE EST IMPOSSIBLE PAR
CONSTRUCTION : « http://s://x » a son début d'autorité à rcx+7, à jamais
distinct du seuil rcx+8 — I5 falsifiable structurellement. La boucle de
scan R1 (garde en tête — terminaison héritée) est PARTAGÉE par les deux
schémas ; les cinq écritures de zone sont DUPLIQUÉES (.ecrit /
.ecrit_tls) : chaque chemin de verdict explicite, aucun
registre-drapeau. La fixture « / » @0x24D0 de l'ancêtre est RÉUTILISÉE
(déplacement RIP inter-sections : la révision cite son ancêtre,
propriété unique du bloc logique http-08, R7).

**Livré avec** : `m4/harnais_cible_r2.py` — le DIFFÉRENTIEL D'ANCÊTRE,
preuve propre aux révisions : l'ancêtre R1 scellé (assemblé à 0x5380,
round-trip 241 o — le préalable) est ÉMULÉ contre la révision sur les
MÊMES entrées. V1 round-trip R2 + idempotence + ancêtre. V2a
différentiel HÉRITÉ : 20 056 cas, R1 ET R2 contre leurs modèles (le même
modèle, revision 1/2 — seul le test https disparaît en revision 1),
ÉCART ZÉRO, divergence R1/R2 EXACTEMENT le domaine https byte-exact
(715/756 cas selon graine : R1 rend 3 zone intacte, R2 rend 4 zone
remplie ou Q3 2 sur autorité vide) — tout autre écart serait une
régression de l'héritage scellé. V2b différentiel de spécification :
zones 40 o octet par octet, le padding @4..7 JAMAIS écrit (il reste à
l'appelant). V3 fuzz D45 hérité : 20 000 cas non fiables (octets ≥ 0x80,
NUL) — survie, terminaison, verdict conforme, aucune écriture hors zone.
V4 SIX mutations stable-en-taille TOUTES ATTRAPÉES (huitième octet
amnésié, casse 's'→'S', LE SCHÉMA PRÉFIXE lea [rcx+8]→[rcx+7], verdict
4→5, forme 1→5, « ? » 0x3F→0x40) + témoin VERT — BILAN 13 PASS /
0 ÉCHEC × graines 20261028/20261029. Le différentiel a nommé UN défaut
du HARNAIS avant le vert (le domaine de divergence légitime défini par
« verdict 4 attendu » au lieu du test byte-exact : « https:// » à
autorité vide rend Q3 2, divergence 3→2 légitime classée à tort
régression — corrigé) — aucun dans la notation. LEÇON CONSIGNÉE : le
domaine d'une divergence légitime se définit par le TEST qui la crée,
jamais par le verdict qu'il produit.

**Alternatives rejetées** : porter la distinction TLS dans la forme de
zone (forme 4 @0, rax = 0 — le routage devrait lire la zone, CONTRE la
convention D90 « mappe sur rax » ; et le post R2 ne reprend pas le
Q5-R1 « zone intacte sur verdict non nul », il le remplace) ; un drapeau
registre porté à travers le scan (conflit avec movzx r11d — le
registre de scan R1 ; la déduction géométrique évite tout état) ; tester
https avant http (I5 documente l'ordre inverse : la révision AJOUTE,
R1 n'a pas changé) ; tolérer la casse mixte du schéma (Q5 : aucune
tolérance nouvelle — la surface de contrebande n'augmente que des huit
octets exacts) ; une fixture « / » propre à la révision (la fixture
appartient au BLOC LOGIQUE http-08 depuis R1 — deux fixtures pour un
même chemin par défaut doubleraient la vérité).

**Critère de sortie** : atteint — différentiel vert sur deux graines
(13 PASS × 2), falsification 6/6, héritage R1 prouvé octet pour octet
hors https par émulation croisée, entrée 77 du journal.

### D92 — M4 (b) : http-10:R2 (LA RÉVISION DE ROUTAGE TLS — la session proxy) notée-mesurée-prouvée — routage https → tls-08, table des réponses étendue (502 « Certificat rejete »), cadre de session 0x13390 ; héritage R1 prouvé par différentiel d'ancêtre à 29 blocs réels

**Contexte** : la révision http-08:R2 (D91) rend un verdict « cible TLS »
(rax = 4) — quelqu'un doit le ROUTER : P6/Q2'/Q3'/Q4'/I6' de la spécification
http-10:R2 (D77) attendaient cette révision. Les points croisés D90 : les
verdicts 4/2 transportés devaient trouver leurs entrées de table, le
« contexte de réponse » du paquet ne devait PAS être consommé par tls-08, la
ligne console « certificat rejete » ne devait PAS être double-émise.

**Arrêts contractuels AVANT la notation** (corpus cité) : (1) la ligne
console « certificat rejete » appartient à tls-08 SEUL (I4, fixture @0x2C80,
README D90 « tls-08 unique propriétaire des deux ») — la session ne la
ré-émet jamais, la réponse suit le RETOUR du verdict (« http-10:R2 mappe sur
rax, jamais sur le cadre ») ; (2) l'entrée étiquetée « HTTP/1.1 502
Certificat rejete » (34 o @0x2CA0, 8e entrée, index REP_502_CERT = 7) est la
SEULE entrée nouvelle de la table Q3' — les verdicts 2/4/5/6/7 de tls-08
mappent sur la ligne 502 R1 scellée (la table TOTALE couvre l'énumération
E2 un à un) ; (3) le port implicite 443 est le DÉFAUT passé à http-07:R1
(P3 — « consigné DANS la sortie » : le port effectif vit dans la zone, le
port EXPLICITE gagne) ; (4) un corps sur cible TLS (CL > 0) est REFUSÉ 501
— le paquet D90 porte UNE requête, tls-08:Q1 émet UNE fois puis relais
serveur→cliente seul : miroir exact du Transfer-Encoding R1 (refus honnête,
jamais de tentative).

**Convention de cadre D92** (layout.py, source unique) : 0x13390 = cadre R1
(offsets inchangés) + verdict http-08:R2 @+0x7010 (u64, écrit sur TOUT
chemin après l'appel du parseur) + garde de rdi @+0x7020 (le rep stosq du
cadre TLS emprunte le NON-VOLATIL ABI : préservé puis restitué) + paquet
@+0x7100 + cadre TLS @+0x7130 ; probing Q0 hérité D63 étendu : boucle
-0x1000..-0x13000 par pas de 0x1000, touche finale [rsp-0x13390], sub rsp,
0x13390 (multiple de 16 — ABI P5 préservé, offsets R1 numériquement
exacts). Innocuité @+0x7010/@+0x7020 prouvée par balayage de la notation
scellée (R1 n'écrit que 0x7000/0x7008/0x7018 dans la région).

**Architecture de la révision** : .cible_tls est le MIROIR EXACT de
.forme_absolue (autorité de la zone http-08, jmp .resoudre) avec SEUL écart
r8d = 443 — la chaîne http-07 → contrôles TE/CL → réécriture forme origine
est PARTAGÉE avec le chemin ordinaire (seul le transport diffère) ; le
verdict consigné est lu aux DEUX dispatches (.trancher : garde corps CL
AVANT le CONNECT/tcp-13 — r12 reste 0, la socket serveur n'est JAMAIS fermée
par la session, I1 de tls-08 ; post-réécriture : le chemin TLS ne touche ni
tcp-13 ni tcp-04) ; le paquet est rempli champ à champ puis le cadre TLS
zéroé PAR rep stosq intégral (la preuve de virginité repose sur des
canaris, jamais sur une supposition de pages fraîches) ; au retour de
tls-08 : 0 → .fin, 3 → l'entrée étiquetée, tout autre verdict → la 502 R1.
Le cas « CONNECT https:// » n'existe pas (http-08:R2 route la méthode 8
vers la forme autorité AVANT tout test de schéma).

**Livré avec** : `m4/harnais_session_r2.py` — L'INTÉGRATION LA PLUS LARGE
DU PROJET : 29 blocs réels (M0→M4, R7) PLUS l'ancêtre scellé http-10:R3
@0x5580 + http-08:R1 @0x5380 émulés sur les mêmes scénarios (Emulateur D90
sous-classé, règles shims unique source). V2a DIFFÉRENTIEL D'ANCÊTRE :
traces normalisées par la base du cadre de chaque run (l'adresse appartient
à la notation, le CONTENU au contrat) — écart ZÉRO hors domaine https,
divergence EXACTEMENT la cible https byte-exact (l'ancêtre refuse 501 ;
autorité vide : 3→2 légitime D91 ; POST-corps et HTTPS:// : identique des
deux côtés). V2b VINGT-TROIS scénarios : réponse EXACTE au client, lignes
console EXACTES (la ligne certificat UNE fois), compensation PAR COMPTAGE,
PAQUET capturé au passage de tls-08 (crochet au RVA), CADRE VIERGE en
canaris→zéro, paquet INTACT au retour. V4 ONZE mutations stable-en-taille
TOUTES ATTRAPÉES + témoin — BILAN 69 PASS / 0 ÉCHEC × graines
20261028/20261029. V6bis : prologue étendu contrôlé statiquement + rejet
I6' (un seul appel IAT = CloseHandle, aucun appel SSPI direct ni tls-01..07
direct). Le différentiel a nommé UNE FAUTE ABI avant le vert (rdi emprunté
sans reçu par le rep stosq — corrigé par la garde @+0x7020 : LEÇON un
registre non volatil ne s'emprunte qu'avec reçu, la sentinelle du harnais
EST le reçu) et la trace SEND porte désormais les octets EFFECTIVEMENT
émis (contenu tronqué au rendu de send()).

**Alternatives rejetées** : étiqueter chaque verdict de tls-08 d'une ligne
propre (la spécification ne nomme QUE le certificat — « chaque entrée
NOUVELLE est nommée ICI une seule fois » ; la 502 générique est le refus
DU TUNNEL, l'étiquette est le critère) ; relayer le corps sur cible TLS par
boucles tls-06 inline (le paquet D90 porte UNE requête, tls-08:Q1 émet une
fois puis relais unidirectionnel — le refus honnête 501 est le miroir TE ;
l'alternative contredisait l'architecture propriétaire unique) ; un
registre-drapeau TLS porté à travers la chaîne (le verdict consigné au
cadre @+0x7010 est TOUJOURS initialisé — écrit sur tout chemin avant toute
lecture — et falsifiable par mutation M1) ; étendre le sub rsp SANS étendre
le probing (la leçon D63 : le cadre de 0x13390 exige sa boucle — V6bis
l'exige statiquement, M10 l'éprouve) ; zéroer le cadre par boucle volatile
(possible : le rep stosq avec garde de rdi @+0x7020 est plus court et la
restitution est prouvée par sentinelle).

**Critère de sortie** : atteint — différentiel vert sur deux graines (69
PASS × 2), falsification 11/11, héritage R1 prouvé octet pour octet hors
https par émulation croisée à 29 blocs réels, entrée 78 du journal.

### D93 — M4 (b) : L'ORACLE À SCÉNARIOS SSPI livré — les orchestrateurs passent au volume hostile : générateurs d'HRESULT (table TOTALE), modèle de routage dérivé de I, différentiel d'ancêtre à volume, compensation par comptage ; 560 cas × 4 graines sans écart

**Contexte** : le plan D77 promettait « orchestrateurs à l'oracle à
scénarios (compensation par comptage) » et layout.py annonçait oracle_m4.py
comme consommateur du plan d'adressage. Après tls-08 (D90) et les deux
révisions (D91/D92), l'oracle est la pièce qui reste avant la carte
génération 6 et proxy.exe 0.5.0-dev.1 : le juge de paix du build à venir.

**Architecture** (m4/oracle_m4.py, 838 lignes — réutilisation stricte :
Modele/Emulateur/Script/comparer_traces/compter_compensation [D90],
EmulateurSession/ScriptR2/differentiel/charger [D92], modele_cible [D91] —
jamais deux sources de vérité). QUATRE familles :

- **F1 session tls-08 à volume hostile** — le cœur générateur d'HRESULT
  PARTAGÉ F1/F2 : poignées multi-allers (CONT à jetons variables, INCOMPLET
  qui reçoit, terminaisons CERT/échec/exotique, E5 interminable), ACH fatal
  6, tailles de flux négociées aléatoires (maxmsg ≥ 1 TOUJOURS : une découpe
  à message nul mourrait), émissions fragmentées, relais à lots/drains/
  altérations/densités « max », libérations E4 — Modele (D90) contre
  l'émulation 18 blocs : rax, cadre 0xD000 octet par octet, contrat d'appels
  complet, comptes de compensation, paquet INTACT ;
- **F2 routage http-10:R2** — le MODÈLE DE ROUTAGE D93 (dérivé de I :
  P6/Q2'/Q3') : requêtes https générées (port implicite/explicite,
  chemin/query/fixture « / », fragmentation 1-3, POST/PUT CL:0) × SSPI
  hostile + les arrêts contractuels D92 ; ModeleClient capture les octets
  effectivement émis au client (le _pomper D90 repris TEL QUEL, conformité
  au parent constatée par comparer_traces en F1), _reponse_envoyee est le
  miroir de l'achèvement E8, la table Q3' (0 → flux pompé PAR tls-08, 3 →
  l'entrée étiquetée, 2/4/5/6/7 → 502 R1 scellée) ; l'émulation 29 blocs
  confrontée sur réponse exacte, lignes console, comptes (+ socket cliente
  R1), ports, résolutions, PAQUET au passage (P6), cadre VIERGE, requête
  intacte, hygiène — ET la concordance I croisée à CHAQUE scénario par
  modele_cible (D91) : l'oracle vérifie l'exhaustivité croisée des
  spécifications, pas seulement les octets ;
- **F3 différentiel d'ancêtre à volume (R7)** — requêtes mixtes générées
  (http absolu/origine/CONNECT/malformées/https [diverge]/https+corps [refus
  IDENTIQUE]) : écart ZÉRO hors domaine https, divergence EXACTEMENT https
  byte-exact ; l'héritage http non TLS n'est PAS remodélisé — l'ancêtre
  émulé est la référence scellée (même arbitrage que l'oracle M3, prolongé
  en volume) ;
- **F4 falsification** — huit mutations (4 tls-08 + 4 http-10:R2) TOUTES
  attrapées sur les sélections fixes (attendus du MODÈLE, jamais de la
  main) ; le modèle falsifié (octets maquillés) nommé par la confrontation ;
  témoin intact 6/6 + 6/6.

**Termination par construction** (le générateur ne peut pas produire de
boucle infinie) : la poignée est bornée par la garde E5 (16 allers) ; chaque
cycle .relais consomme UNE entrée recv (liste finie à terminateur ≤ 0) ;
chaque chaîne de drain fait décroître strictement le lot ; les défauts de
listes sont bornés par les MÊMES règles côté modèle et émulation.

**Les quatre fautes nommées avant le vert** (aucune dans les notations —
l'oracle corrige l'outillage AVANT de juger le code) : (a) le layout du
paquet de TEST D90 (hôte @0x100, requête @0x200) — un hôte de plus de 0x100
octets y recouvre la zone requête : la garde tls-01 (HOTE_MAX, verdict 7)
est atteinte avant, seul le préfixe est vérifié désormais (l'artefact
appartient au harnais, jamais à la notation) ; (b) la règle E5 de la spec
R1 dit « POST/PUT sans longueur → 411 » — le générateur ne connaissait que
POST : notation lue CORRECTE, modèle corrigé ; (c) des coupes de
fragmentation dupliquées produisaient un fragment VIDE — une réception à
zéro octet, une FERMETURE pour le shim, jamais un fragment : coupes
désormais distinctes ; (d) le différentiel D92 exige que l'ancêtre DÉLIVRE
son 501 — les échecs d'émission l'abandonnaient honnêtement (E8) : la
branche divergente n'en génère plus (l'abandon est couvert par F1/F2 côté
modèle, le différentiel mesure la divergence de ROUTAGE, jamais la
livraison).

**Couverture mesurée** (diagnostic dédié, générateur non dégénéré) :
verdicts F1 {0: 18, 3: 14, 5: 68, 6: 19, 7: 31}/150 — toutes les branches
nommées, succès majoritaire PARCE QUE le chemin profond est là que les
contrats vivent (relais 16, poignée ≥ 2 allers 71, compensation non triviale
109/150) ; F2 : 61 % routés / 39 % arrêts ; F3 : 20 % divergence.

**Alternatives rejetées** : remodéliser l'héritage http non TLS en Python
(scellé 0.4.0 — l'ancêtre émulé est la référence R7, jamais deux sources) ;
un harnais supplémentaire de scénarios écrits à la main (le volume généré
aux graines différenciées bat la main — l'oracle M3 l'avait établi, D47) ;
exécuter l'oracle sur le PE entier (le build viendra : l'oracle tourne sur
les octets de notation assemblés, la même fonte que le build embarquera —
executer(blobs, graine, volume) est l'interface).

**Critère de sortie** : atteint — 560 cas (250 F1 + 150 F2 + 150 F3 + 10
F4) × graines 20261028/29/30/31 SANS écart (~18 s l'exécution complète ;
volume « reduit » 30 cas), falsification 8/8 + modèle falsifié + témoin,
entrée 79 du journal. Reste (b) : carte génération 6 (lignée D80),
proxy.exe 0.5.0-dev.1.

### D94 — M4 (b) : LE BUILD livré — proxy.exe 0.5.0-dev.1 + carte génération 6 (lignée D80) : l'image M3 composée prouvée ÉGALE au scellé 0.4.0 octet par octet AVANT extension ; libc-07 embarqué ; la porte R10 gagne son entrée ; 417 verrous structurels + oracle 560 cas sur les blobs du build

**Contexte** : dernière pièce de l'étape (b) promise par D77. La chaîne
est unique et totalisante : `m4/build_m4.py` (~1 290 lignes) +
`m4/carte_m4.py` — notation (keystone) → octets → PE32+ à la main (CINQ
sections) → carte chiffrée/signée, chaque maillon prouvé avant le suivant.

**L'héritage, re-vérifié pas re-cru** : build_m3.assembler_tout() rejoué
sous import contrôlé (R5 26/26 round-trip 100 %, 524 verrous M3) ;
l'image M3 composée est confrontée au proxy.exe 0.4.0 scellé (sha
bf02769f…) **octet par octet, AVANT toute extension** — le squelette du
0.5.0-dev EST le scellé, reproductible depuis les notations seules.

**libc-07 embarqué** (b20007, memset — exigé par tls-06/tls-07) :
slot 0x13C0 dans la zone reserve-libc (int3 en M3), octets identiques à
selftest.exe (R7 direct). **La porte R10 gagne son entrée** : 27 blocs +
terminateur finissent EXACTEMENT à 0x2820 = R_VERSION (la zone était
taillée pour ça) — l'entrée appendue @0x2800, terminateur descendu à
0x2810, le http-12 scellé garde la nouvelle entrée AU LANCEMENT sans
qu'un octet du scellé bouge ; la validation recalcule les 27 sommes du
binaire final, version 0x00050001 ≥ plancher scellé.

**Deltas .rdata documentés (R7)** : 8e entrée de la table des réponses
@0x2550 (l'entrée ÉTIQUETÉE D92) ; entrée R10 libc-07 ; version ;
extension M4 @0x29A0+ (descripteurs 3 DLL — répertoire d'imports
déplacé, les 60 o M3 restent espace mort —, secur32.dll, IAT/INT/hints
×7, package, fixtures tunnel/cert/502). Tout octet divergent hors
deltas = échec.

**Arrêt D94 — offsets fichier** : la cinquième en-tête de section porte
les en-têtes à 528 o — .text quitte 0x200 : packaging fichier +0x200,
CONTIGU (0x400/0x1400/0x2400/0x2E00/0x4E00, fin 0x6E00 = 28 160 o),
RVA INTACTS (chaque artefact lu à ses offsets propres ; la
préfiguration D77 TEXT3_FILE=0x4E00 l'avait encodé). Le débordement
d'en-tête (Characteristics écrasé par le int3 de .text) fut nommé par
la validation AVANT l'écriture du fichier.

**Oracle structurel M4 (417 verrous)** — tables d'autorisation extraites
par diagnostic (scripts/diag_structure_m4.py) : IAT PAR BLOC (sept
secur32 vérifiées ; tls-08 AUCUNE — tout wrappé ; http-10:R2 CloseHandle
SEUL, I6'), appels directs (I1), données RIP (I2/I5), sauts internes,
padding D8, pile alignée, syscall interdit, stockage sous RSP interdit —
plus la CONCORDANCE des déplacements RIP DÉCLARÉS (la table d'en-tête de
notation relue contre le désassemblage : la métadonnée est falsifiable),
le prologue probing D63 armé sur 0x13390, et les tailles déclarées ==
assemblées. canon() étendu (alias jcc, qualificateurs déductibles,
complément à deux à la largeur de l'instruction, crochets, chaînes) —
la notation reste la vérité, l'octet reste le juge.

**La carte génération 6** (lignée D80 — phrase courante, MÊME graine
Ed25519 : le témoin d'intégrité ne bouge pas) : 4 fragments
XChaCha20-Poly1305, racine SHA-256, signature Ed25519 ; 48 blocs sur
5 artefacts ; [build] version=0.5.0-dev.1 empreinte=43e2e40d… ;
verrou croisé 48 empreintes ; cristallisation 3/10 en trois runs, artefact
BYTE-STABLE. Anti-rollback R6 armé (carte scellée → reconstruction
interdite).

**Alternatives rejetées** : recomposer l'héritage M3 dans build_m4 (le
code M3 est LA source — import sous régime contrôlé, jamais deux
vérités) ; étendre la table R10 au-delà de 27 entrées (déborderait
R_VERSION @0x2820 — la zone est exactement pleine, un R10 .text3
viendra avec le câblage http-12:R2, pas en contrebande) ; retirer les
ancêtres R1 de .text2 (R7 : la zone scellée ne bouge pas d'un octet).

**Critère de sortie** : atteint — proxy.exe 0.5.0-dev.1 (28 160 o, sha
43e2e40d…) : 37 blocs embarqués, R5 37/37 verifier-puis-écrire, oracle
560 cas verts, carte signée, verrou croisé 48, tableau de bord conforme.
Étape (b) CLOSE. Suite M4 : http-12:R2 (câblage du routage vers
http-10:R2 — l'orchestrateur scellé appelle encore R1), terrain (c)
(curl https:// par le proxy, certificat invalide → 502 propre),
cristallisation 10/10, scellage 0.5.0. Entrée 80 du journal.

### D95 — M4 : LE CÂBLAGE livré — http-12:R2 notée-mesurée-prouvée puis embarquée : proxy.exe 0.5.0-dev.2, la boucle lance http-10:R2 (0x74C0), l'entrée PE passe à 0x7DC0, LA PORTE R10 .text3 vient avec le câblage (entrée #28 @0x2810, marche aux BORNES, fail-closed sur entrée trouée) ; harnais 12 PASS × 2 graines (400 mutations de porte, 6/6 falsifications) ; 473 verrous structurels + oracle 560 cas ; cristallisation 3/10, byte-stable

**Contexte** : D94 avait clos l'étape (b) sur un corps sans câblage —
l'orchestrateur scellé http-12:R1 lançait encore http-10:R1 @0x5580. La
pièce exigée par le terrain (c) avant le scellage 0.5.0, promise par
l'arbitrage D94 (ii) (« un R10 .text3 viendra avec le câblage, pas en
contrebande »).

**La révision minimale** : UNE instruction fonctionnelle change —
`lea rcx, [rip - 0xa1e]` → 0x74C0 (http-10:R2, D92) au lieu de 0x5580.
Le reste est l'héritage R1 instruction pour instruction (ordre D42,
ExitProcess 0/1/2) — le différentiel d'ancêtre le PROUVE trace à trace :
12 scénarios, écart UNIQUE = la cible du spawn session. L'entrée PE
passe à 0x7DC0 (delta PE documenté) ; l'ancêtre @0x1800 reste embarqué
octet pour octet (R7 — mort au lancement, vivant à la preuve d'héritage).

**La porte R10 .text3** : la table est PLEINE (27 entrées + terminateur
@0x2810, R_VERSION @0x2820 immovable R7) — l'entrée #28 (0x6000, 0x2000,
somme .text3) REMPLACE le terminateur et la marche de http-12:R2
s'arrête à la BORNE (l'adresse de R_VERSION — jamais son contenu avant
la fin). Fail-closed RENFORCÉ : rva nul ou taille nulle = ÉCHEC (un
trou nomme une corruption — la troncature silencieuse du terminateur
M3 n'existe plus). La somme couvre TOUTE la couche .text3, bloc 0x7DC0
compris : LA PORTE SE GARDE ELLE-MÊME (miroir de http-12:R1 gardé par
la table M3). La couche M4 entière — qui n'était gardée que par la
carte + l'oracle + le verrou croisé depuis D94 — devient gardée AU
LANCEMENT.

**Le harnais** (`m4/harnais_principal_r2.py`) : V1 round-trip (R2 + 
ancêtre à 0x1800) ; V2 différentiel d'ancêtre (la divergence légitime
.text3 est NOMMÉE : R1 ne la garde pas, R2 la nomme KO — miroir du
domaine https D91) ; V3 fuzz de la porte — le modèle (spécification)
et l'émulation (octets) nomment le MÊME verdict, ZÉRO passage
silencieux ; V4 six mutations stables en taille TOUTES attrapées —
en tête LE CONTRE-CÂBLAGE (lea → 0x5580), puis les bornes décalées
±0x10 (l'entrée .text3 sautée / la version lue comme entrée), le
plancher abaissé, le code E3, le sens du test d'arrêt. **Cinq fautes
du HARNAIS nommées avant le vert** (symboles de fixtures croisés
MSG_KO/MSG_ERREUR/MSG_CONNEXION ; drapeau R_QUIT semé un octet sur un
qword ; appel tcp-01 omis du modèle en échec d'écoute ; remplissage
uniforme → collisions de somme, puis linéaire → périodicité : PRNG
seedé ; mutations sans effet tirées au fuzz) — aucune dans la notation.

**Le build dev.2** : g70011 @0x7DC0 × 0x200 (la section ne grandit
pas — 28 160 o INCHANGÉS, l'ancienne réserve int3 absorbe le câblage) ;
la section .text3 est composée D'ABORD (la porte scelle sa somme
dessus) ; AddressOfEntryPoint 0x7DC0 ; validation = marche aux bornes
28 entrées (le MÊME contrat que la notation — jamais deux sources) ;
version 0x00050002 ; oracle structurel 473 verrous (+56 : IAT
g70011, appels directs, données RIP dont les DEUX cibles de code par
lea — pointeurs de fonctions pour tcp-06) ; verifier-puis-écrire
38/38 ; carte 49 blocs, verrou croisé 49 empreintes + signature ;
cristallisation 3/10 en trois runs, sha INCHANGÉ
(b813f65e…) ; anti-rollback armé (dev.2 > dev.1 licite).

**Le critère M4 est CÂBLÉ de bout en bout** : l'entrée PE →
http-12:R2 → http-10:R2 → tls-08 → Schannel. Reste : terrain (c),
cristallisation 10/10, scellage 0.5.0.

Conséquences : layout.py (arrêt D95 : g70011, ENTREE_R2, VERSION_DEV2,
constantes R10_PORTE_TEXT3/BORNE/NB_ENTREES, zones) ; auteur.py
(_FICHIERS g70011, SYMBOLES SESSION_R2) ; build_m4.py (onzième bloc,
porte .text3, entrée PE, validation bornée, deltas, compteur 38/49) ;
harnais_principal_r2.py NOUVEAU ; spec m4/I/http-12-principal-r2.md
NOUVELLE (écrite-avant-code) ; notation + brouillon NOUVEAUX.
Aucune clé touchée (phrase D81 valable, conteneur 0323029a… inchangé).

### D96 — M4 : la MOITIÉ du reste scellée — cristallisation 10/10 (49/49 blocs, 10 runs byte-stables) + TERRAIN.17 livré : T4 (sup-38, 1 505 o) juge le tunnel M4 sur machine réelle — le kit embarque proxy.exe 0.5.0-dev.2, la 502 étiquetée attendue OCTET POUR OCTET, les fixtures croisées contre les octets de l'artefact ; la dérive de notations du dépôt (D48) nommée et réparée ; l'alignement des VA de section (leçon .rsrc 0x7800) attrapée par le build avant livraison

**Contexte** : D95 avait laissé trois pièces : terrain (c), 
cristallisation 10/10, scellage 0.5.0. Deux sont closes ici — la
troisième n'attend plus que le journal du développeur.

**Cristallisation M4** : sept runs --verifier neufs (graines 
20261101-20261107, volume complet — 560 cas d'oracle par run)
portent les 49 blocs à 10/10 ; dix runs journalisés dans frag-prf ;
sha b813f65e… INCHANGÉ à travers les dix reconstructions ; verrou
croisé re-scellé à chaque run (faits inchangés, modèle D80). La
pièce est POSÉE.

**T4 — le problème et le véhicule** : la forme absolue « GET 
https://… HTTP/1.1 » — LA porte du tunnel M4 (http-08:R2 Q4) — 
n'existe dans AUCUN client standard (curl -x envoie CONNECT et 
chiffre lui-même : le tunnel M4 ne serait pas exercé). Le superviseur
pose donc un script client powershell (terrain_m4.ps1, 438 o — une
DONNÉE du plan : fixture RX couverte par la table R10, posée par 
memcpy + sup-36, jamais un octet de code superviseur ; I5) qui écrit
la requête à la main sur 127.0.0.1:25000 (« Connection: close » : la
fin propre du relais tls-08 est un contrat du script) et recopie la
réponse. DEUX requêtes : example.com saine (page « HTTP/1.1 200 » +
événements 58 o memcmp exact) ; self-signed.badssl.com 
(SEC_E_UNTRUSTED_ROOT → LA 502 étiquetée 34 o memcmp EXACT + 
« certificat rejete » 54 o). Neuf bits de succès — le miroir exact 
des neuf de T2. sup-38 : spec écrite-avant-code, 1 505 o / 331 
instructions / slot 0x7200×0x600, sous-routines .ligne/.ligneNum/
.attendre/.ps/.flux (facteurs communs — le premier jet faisait 
1 649 o, trop gros pour le slot).

**Les croisements** : croiser_fixtures_t4() lit le .rdata du proxy 
M4 scellé (pefile RVA→offset) et asserte bannière/événements/502 ==
les octets de l'artefact — DIX verrous au build, fail-closed. La 
502 que le superviseur attend est la 502 que le scellé émet — 
jamais deux sources.

**Layout terrain.17** : .text2 0x4000 (T4 @0x7200) ; table R10 à 28 
entrées + terminateur = 464 o — LA TABLE EST PLEINE, touche l'ancre 
scellée sans la chevaucher (miroir D95) ; .rsrc 0x8000, .blob 0x9000 
(0xAF10 — le proxy M4 fait +8 704 o) ; image 0x14000 ; 75 264 o ; 
version terrain.4 (u64 0x00050104). **LEÇON (attrapée par le build 
AVANT livraison)** : le premier jet posait .rsrc à 0x7800 — NON-
alignée sur SectionAlignment (0x1000) : pefile ajustait la VA à 
0x7000 et le répertoire des ressources devenait illisible (le 
chargeur Windows exigerait la même discipline). Toute VA de section 
reste alignée sur SectionAlignment — invariant désormais consigné.

**La dérive du dépôt nommée** : les notations terrain committées 
dataient de D48 — les retouches D68 (nettoyage T3 à 4 temporaires : 
terrain_jeton.json SURVIT ; relais jeton-KO mode 1) vivaient dans 
des notations locales jamais committées. La régénération auteur.py a 
surfacé la dérive (jeton.json supprimé, S33B muet) : les retouches 
sont PORTÉES dans les sources authoritatives (brouillon sup-35, 
_SEQ_SUP_2 réordonné — les quatre temporaires contigus, jeton.json 
hors du chemin de la marche). Le dépôt redevient la vérité : 
brouillon → auteur → notation, bout en bout.

**L'oracle** : file flux_proxies (un flux console PAR proxy mode 1, 
servi au lancement — le premier jet double-popait : T2 lisait la 
voix de T4) ; CreatePipe en modulo (deux paires pour deux proxies) ; 
powershell scripté par cmdline ; journal d'or S40-S49 + la voix du 
tunnel ; verrous I5/I6/I1 (script == fixture, mode 0 sans héritage, 
ordre A→B) ; dégradés (i) 502 tronquée à 33 o ATTRAPÉE et (j) 
événements B muets nommés ; falsifications M6 (ordre T2/T4 inversé 
— refusé) et M7 (longueur du nom composé) : 7 mutations attrapées. 
BILAN : 10 111 cas verts, 28/28 R10, 1 090 verrous structurels, 
cristallisation terrain 10/10 (sha 5360ffe2… inchangé), carte 24 
empreintes. Livraison : superviseur-terrain17.exe (variante 
publique) + LISEZMOI-terrain17.txt dans download/ — md5 
e7587c46feef6f79a88e66a78c9d5729.

Conséquences : terrain/layout.py (zones, .rsrc/.blob alignés, kit 
M4, fixtures T4 + ps1, version terrain.4) ; terrain/I/sup-38-tunnel.
md NOUVELLE + sup-09-scenario.md R3 + README charte T4 ; brouillons 
+ notations sup-38 NOUVEAUX, sup-09/sup-37/sup-35 régénérés ; 
terrain/outils/auteur.py (TEST_TUNNEL, f60038) ; build_terrain.py 
(M4_DIR, croisements, R10 28, versions, CONTRATS f60038/f60009 R3) ; 
oracle_terrain.py (flux_proxies, modulo tuyaux, T4 complet) ; 
carte_terrain.py (entête terrain.4). Aucune clé touchée (phrase D81 
valable, conteneur 0323029a… inchangé).

---

## D97 — terrain.17-B : le motif loader D54 porté au dépôt (habillage

d'import restauré)

Contexte : rapport machine réelle — « il ne se passe rien » au double-clic

du superviseur-terrain17.exe. Le kit M4, T4 et le proxy 0.5.0-dev.2 étaient

sains ; le processus mourait à l'initialisation du chargeur (Windows 11

build 26300 Insider résout kernel32#3/user32#2 par le chemin FirstThunk :

les slots IAT du fichier doivent porter des pointeurs de hints valables,

les hints/INT vivant en .rdata non exécutable — leçon terrain.4/terrain.5,

D54). Le correctif D54 n'avait jamais été committé : la régénération D96

l'a perdu ; l'oracle est resté vert à juste titre (il résout les imports

lui-même — il ne juge pas le chargeur).

Décision : (i) restaurer le motif aux adresses fixes du terrain16, prouvées

sur la machine (IAT pré-remplies @0x2300/0x2360, OFT → 0x2B40/0x2B90, INT +

hints .rdata @0x2B40-0x2C79) — .rdata est hors table R10 : la porte ne

bouge pas, le test terrain.17 est inchangé (même S00/L00, même version) ;

(ii) PORTER le motif aux sources (layout.py : constantes fixes ; build_

terrain.py : descripteurs #3 → INT .rdata, hints/INT posés, IAT

pré-remplie — miroir des tables héritées D35) : une régénération future ne

pourra plus le perdre ; (iii) reconstruire par la chaîne complète et

re-sceller la carte (24 empreintes + Ed25519 + R8) — le rebuild reproduit

le correctif chirurgical octet pour octet (sha256 991dcb5e…).

Conséquences : terrain/layout.py (+R_INT_K32C_RDATA/R_INT_U32B_RDATA/

HINTS_K32C_RDATA/HINTS_U32B_RDATA) ; terrain/build_terrain.py (descripteurs

#3, pose du motif, IAT pré-remplies) ; superviseur.exe (dépôt) = balise

991dcb5e… ; download/superviseur-terrain17b.exe + LISEZMOI-terrain17b.txt

(le 17 cassé retiré, mono-génération) ; Entrée 83, worklog Task ID 24.

LEÇON consignée : un correctif non-committé est un correctif qui n'existe

pas — l'habillage d'import fait partie de la surface de test terrain.

Aucune clé touchée (phrase D81 valable, conteneur 0323029a… inchangé).

## D98 — terrain.17-C : l'ombre ABI x64 réparée et VERROUILLÉE (le superviseur ne meurt plus au premier curl — le proxy orphelin du run 17-B expliqué et soldé)

**Constat machine (run 17-B, 29/10 01:46)** : fenêtre ouverte (D54 tient),
T2 lancé, bannière reçue — puis mort silencieuse pendant l'attente curl :
journal coupé après la bannière (aucun S22), fenêtre fermée, proxy.exe
orphelin (mode 1, arrêt jamais exécuté, port 25000 occupé). La page
rapatriée (3 961 o, la VRAIE page neverssl.com) prouve le relais M4 réel :
curl a tout reçu, c'est le superviseur qui est mort en aval.

**Diagnostic (A/B bloc par bloc terrain16 ↔ 17-B)** : .curl de sup-34
portait `sub rsp, 0x28` prouvé machine (terrain16, T2 complet) — la
régénération D96 l'avait réduit à `sub rsp, 8` : l'OMBRE ABI x64 (0x20 de
maisons d'arguments sous rsp) avait disparu, la maison rdx de
WaitForSingleObject/GetExitCodeProcess recouvrait l'adresse de retour —
troisième manifestation de la dérive de dépôt (D54, D68, D98). Même faute
dans .ps de sup-38 (T4 serait mort au premier powershell). Aucune autre
violation (audit dédié : m0-m4/démo/terrain).

**Pourquoi l'oracle est resté vert** : les shims ne déversent pas dans les
maisons (l'ombre est invisible à l'émulation) ET `_prologue_aligne`
vérifie l'alignement mod 16, pas l'ombre — `sub rsp, 8` est aligné et nu.
La faille était le verrou incomplet, pas l'oracle.

**Correctif (taille-neutre, chirurgical)** : `sub/add rsp, 8` → `0x28`
dans .curl et .ps (imm8 → imm8, aucun octet en aval ne bouge) ; porté aux
BROUILLONS (source unique : brouillon → auteur → notation) ; différentiel
17-B → 17-C : 8 octets (4 code + 4 sommes R10), motif D54 intact ;
verrou neuf `_ombre_abi()` (fenêtre < 0x28 + appel IAT = ÉCHEC, appels
internes tolérés — convention prouvée machine) : oracle structurel
1 090 → 1 114. Chaîne verte : R5 100 %, croisement T4 10/10, oracle
10 111 cas + 28/28 + 7 mutations, carte génération 5 re-scellée.

**Livraison** : superviseur-terrain17c.exe (75 264 o, md5 b0f912ba…,
sha256 c381d088…) + LISEZMOI-terrain17c.txt (ÉTAPE 0 : tuer le proxy
orphelin — taskkill /IM proxy.exe /F — il tient le port 25000) ; le 17-B
retiré (mono-génération) ; superviseur.exe (dépôt) = balise c381d088… ;
Entrée 84, worklog Task ID 25. T2 juge la PRÉSENCE de page (octets=N,
N≠640 légitime : le M4 relaie la vraie page), pas son contenu.

LEÇON consignée : alignement n'est pas ombre — un cadre aligné peut être
mortel ; l'ABI de la machine cible fait partie de la surface de test
terrain, au même titre que son chargeur (D97). Aucune clé touchée (phrase
D81 valable, conteneur 0323029a… inchangé).

## D99 — terrain.17-D : le diagnostic armé (le run 17-C a PROUVÉ le critère M4 — tunnel + certificat + 502 exacte — et nommé une anomalie de relais page A ; la révision conserve les DEUX faits qui manquaient au journal : témoin de la page SUR LE DISQUE, ligne S47 du code de sortie)

**Constat machine (run 17-C, 29/10 05:59)** : le correctif D98 a tenu —
T2 VERDICT OK, T4 complet : « tunnel chiffre etabli » (première fois), «
certificat rejete » (première fois), 502 étiquetée octet pour octet (34 o)
— LE CRITÈRE M4 « HTTPS en transit ; échec propre sur certificat invalide »
EST PROUVÉ SUR MACHINE RÉELLE. Reste UNE anomalie : « S49 T4 VERDICT KO »
avec « S44 page exemple octets=13 » — la page A (~1 300 o attendues)
livrée sur SON PREMIER ENREGISTREMENT déchiffré puis fermeture propre
immédiate (aucune 502 en suffixe : le chemin n'est PAS l'échec nommé de
tls-08 ; aucune corruption de boucle : le client a reçu une FIN propre).

**Élimination (neuf bits)** : bits 1-8 prouvés posés par les lignes du
journal (chaque ligne suit son memcmp gagné) ; tout chemin propre du
relais mène à S49A — le bit manquant désigne le CONTENU exact des 13
octets (bit 3) ou le CODE DE SORTIE du proxy (bit 9 — E6 : un handle SSPI
survivant tuerait le processus en sortie). Le journal 17-C ne pouvait pas
départager : page supprimée au nettoyage, code de sortie jamais journalisé.
La cause racine bas niveau (DecryptMessageW réel vs shim — résidu Extra,
frontière d'enregistrement) ne sera nommée qu'avec les faits : discipline
D54/D68/D98, l'évidence AVANT le correctif.

**sup-38:R2 (écrite-avant-code)** : Q5' LE TÉMOIN — les LU octets lus de
la page A sauvés vers TAMPON_COMPO puis posés sous temoin_m4a.txt (sup-36
op 1), fichier SURVIVANT au nettoyage Q11 (miroir terrain_page_http.txt
côté T2 : la preuve vit sur le disque, jamais dans le journal — charte
§ 3 entière) ; LU = 0 → témoin vide ; résultat ignoré (jamais un bit).
Q9' LA LIGNE S47 — « S47 T4 exit proxy=N » journalisé après
GetExitCodeProcess sur TOUT chemin, avant le verdict : exit 0 = chemin
propre (arret → WSACleanup → ExitProcess(0)), autre code = mode de mort
nommé (E6 détachement, TerminateProcess timeout, exit 1/2).

**Le piège nommé par l'oracle AVANT la machine (fail-closed)** : (a)
l'écriture du témoin COMPOSE SON CHEMIN dans TAMPON_CMD — le tampon qui
porte la page lue — le premier jet détruisait la page avant le memcmp
FIX_200 → .temoin devient SAUVER → ÉCRIRE → RESTAURER (double memcpy,
transparent pour l'appelant) ; (b) le motif de mutation M8 devait compter
15 (nom + NUL) ET être discriminé de l'écriture FIX_PS1 par le mov
r9d,[rip+LU] qui suit (44 8b 0d vs 41 b9 immédiat).

**Géométrie (table R10 PLEINE — miroir D95/D96)** : AUCUN bloc nouveau —
.temoin/.exitline vivent DANS sup-38 (motif .ligne/.ps), slot 0x600 →
0x800 (0x7800-0x7FFF libre en .text2), l'ENTRÉE R10 T4 seule change de
taille (28 entrées conservées, la marche par terminateur inchangée) ;
code 1 645 o / 357 ins / 403 padding. Chaîne verte : R5 100 % (357/357),
croisement T4 10/10, oracle structurel 1 130 verrous, scénario 10 114 cas
+ 28/28 + 9 mutations (M8 : nom du témoin 15→14 le NUL plus porté ; M9 :
ligne S47 tronquée 18→17), carte génération 5 re-scellée (24 + Ed25519 +
R8 OK), PE 75 264 o TAILLE INCHANGÉE, cristallisation 3/10 en trois runs
byte-stables.

**Différentiel 17-C → 17-D (vérifié binairement)** : 1 652 octets en 12
plages TOUTES NOMMÉES (entrée R10 T4 + version en .rdata ; fixtures R2
appendues en zone sup 3 ; reflow du code sup-38 ; chaînes .rsrc) — kit
embarqué INTACT (demo 73c064fb…, proxy M4 33c91815…), motif loader D54
INTACT, monotonie 0x00050104 → 0x00050105. RIEN d'autre ne bouge.

**Livraison** : superviseur-terrain17d.exe (75 264 o, md5 18aa0a66…,
sha256 e82924dd…) + LISEZMOI-terrain17d.txt (ÉTAPE 0 inchangée ; DÉPOSER
dans /test du Drive : le journal ET temoin_m4a.txt ET les pages T2 si
présentes) ; le 17-C retiré (mono-génération) ; superviseur.exe (dépôt) =
balise e82924dd… ; Entrée 85, worklog Task ID 26. Lecture du verdict
quadrichotomique : S47=0 + S49 OK → anomalie passagère (scellage 0.5.0
ouvert) ; S49 KO + S47=0 + témoin tronqué → correctif relais tls-08 ;
S49 KO + S47≠0 → correctif compensation E6.

LEÇON consignée : un verdict KO sans ses faits est un échec muet — la
PREMIÈRE réaction à une anomalie terrain est de la FAIRE PARLER (préserver
l'évidence), la deuxième seule-ment de la corriger ; chaque run terrain
doit rapporter ses propres preuves (le journal seul ne suffit pas quand le
doute porte sur un contenu). Aucune clé touchée (phrase D81 valable,
conteneur 0323029a… inchangé).

### D100 — terrain.17-E : LA CHARTE PROTÉGÉE — le run 17-D a livré « S47 exit proxy=0 » (PREMIÈRE FOIS : la compensation intégrale tient sur machine réelle, E6 mort) et le TÉMOIN a parlé (page A = la 502 « Passerelle inaccessible » DU PROXY — tcp-13 en échec, réseau intermittent autour, proxy INNOCENT : neverssl ET example.com injoignables en amont pendant que CONNECT/badssl répondaient) ; le journal a révélé une FUITE I2 (40 o de page recopiés par .evt_a_ko journalisant TAMPON/LU PÉRIMÉS après un timeout qui n'a rien lu) et l'émulation a nommé le piège latent (à LU=640 : la ligne de fuite déborde du tampon journal, écrase l'état .data — LU lu comme count, memcpy sauvage 0x45004500450045 — et tuerait le superviseur en plein T4) ; correctif sup-38:R3 TAILLE-NEUTRE : les DEUX timeouts silencieux (je 74 48 → 74 56 vers .req_b/.arret, miroir sup-34 — rien lu, rien journalisé ; la divergence memcmp seule journalise les OCTETS LUS) ; verrou d'oracle (k) « proxy M4 muet » qui REJETTE le 17-D nommément et passe le 17-E (10 117 cas verts) ; différentiel 10 octets / 8 plages (kit INTACT, loader INTACT, monotonie 0x00050105 → 0x00050106) ; livraison superviseur-terrain17e.exe (75 264 o, sha256 234b99d6…, md5 739cbd42…, version 0.5.0-terrain.6) + LISEZMOI (ÉTAPE 0 BIS : vérifier le réseau avant le run) ; le 17-D à la corbeille (mono-génération)

Le run 17-D (journal terrain_20261029_071458.txt + témoin 40 o, tous
deux déposés dans /test) ferme la question laissée ouverte par D99 :

1. **S47 T4 exit proxy=0** — le code de sortie du proxy journalisé pour
   la première fois : la compensation intégrale de tls-08 (Q3 : contexte
   détruit, credentials libérés, socket serveur fermée — exactement une
   fois chacun, dans cet ordre) TIENT sur machine réelle. L'hypothèse E6
   (handle SSPI survivant tuant la sortie) est morte : exit 0 constaté.
2. **Le témoin répond à la question du 17-C** : la page A du run 17-D
   n'était pas une page tronquée mais la 502 du proxy lui-même (« cible
   injoignable », tls-08 E1) : tcp-13 n'a pas joint example.com à 07:14.
   Le proxy a réagi selon sa spécification (502 propre, service continu,
   badssl traité juste après, sortie propre) — la panne était le réseau
   de la machine (neverssl.com ET example.com injoignables en amont,
   curl http code=28 + même 502 reçue ; pendant que example.com via
   CONNECT et badssl répondaient). L'anomalie « 13 o » du 17-C (tunnel
   vécu, relais tronqué) reste ouverte — différente de celle-ci.
3. **La fuite I2** : le journal du 17-D contenait les 40 o de la page
   (charte § 3 : jamais d'octets de page dans le journal). Mécanisme :
   .evt_a_ko journalise (TAMPON, LU) ; après un timeout, le sondage
   n'a rien lu et TAMPON/LU portent ENCORE la page A. La même mécanique
   explique chaque ligne « tassée » du journal (reconstruction octet par
   octet : « tun » = la lecture fixe de 43 o coupant « tunnel », le
   « connexion entrante\r » = la lecture de 54 o mêlant résidus de A).
4. **Le piège latent, nommé avant qu'il ne tue** : à LU = 640 (une vraie
   page), la ligne de fuite compose au-delà du tampon journal, écrase
   l'état .data (LU relu comme count : memcpy sauvage) et fait planter
   le superviseur — prouvé en émulation par crochet (le dernier memcpy
   au count 0x45004500450045, les octets de page devenus longueur).

**Le correctif (sup-38:R3, écrit-avant-code)** : les deux branchements
de timeout deviennent SILENCIEUX — branchement direct (je 74 48 → 74 56,
rva 0x73F5 vers .req_b et 0x74EA vers .arret), miroir de sup-34 qui n'a
jamais journalisé sur timeout. La divergence memcmp seule journalise,
les octets LUS — preuve valide. Taille-neutre : 1 645 o / 357 ins /
403 o padding inchangés.

**Le verrou** : cas d'oracle (k) « proxy M4 muet » — le 17-D est rejeté
nommément (« la ligne de fuite déborde du tampon journal et emporte
l'état .data : memcpy sauvage »), le 17-E passe. Oracle 10 117 cas
verts (+3), falsification 28/28 + 9 mutations, R5 100 % (357/357),
structurel 1 130 verrous, croisement T4 10/10, carte génération 5
re-scellée (24 + Ed25519 + R8), cristallisation 2/2 byte-stables
(graines 20261029/20261030, sha256 234b99d6… inchangé).

**Différentiel 17-D → 17-E (verif_terrain17e.py)** : 10 octets en 8
plages nommées — les deux 74 48→74 56, la somme R10 T4 (4 o), l'u64 de
version (0x00050105 → 0x00050106), les champs .rsrc (0.5.0.6/terrain.6).
Kit INTACT (demo 73c064fb…, proxy 33c91815…), loader D54 INTACT,
géométrie R10 T4 inchangée (0x800). RIEN d'autre ne bouge.

**Livraison** : superviseur-terrain17e.exe (75 264 o, md5 739cbd42…,
sha256 234b99d6…, version 0.5.0-terrain.6 / u64 0x00050106 /
FileVersion 0.5.0.6) + LISEZMOI-terrain17e.txt dans /test du Drive
(md5 MATCH) ; le 17-D à la corbeille (mono-génération D69 ; référence
locale scripts/superviseur-terrain17d_ref.exe pour rejouer le
différentiel) ; sentinelle dépôt = 234b99d6…. PROTOCOLE : ÉTAPE 0
(taskkill) + ÉTAPE 0 BIS (curl -s -o NUL https://example.com/ —
vérifier l'amont AVANT le run) ; déposer journal + témoin + pages T2.

**Lecture du verdict (mise à jour)** : S49 OK + témoin « HTTP/1.1
200… » → page complète, scellage 0.5.0 ouvert ; S49 KO + S47=0 + témoin
502 Passerelle → réseau amont coupé (réessayer) ; S49 KO + S47=0 +
témoin « 200 » tronqué → correctif relais tls-08 (l'anomalie 13 o du
17-C). Le verdict final reste « ECHEC » tant que T1/D57 est KO —
l'honnêteté du superviseur.

LEÇON : un tampon non lu n'est pas une preuve — journaliser un état
qu'on n'a pas lu, c'est forger ; la charte § 3 protège le journal
D'ENREGISTREMENT, et à grande page la ligne de fuite était une bombe.
Limite assumée : le lecteur d'événements à longueur fixe se
désynchronise quand le flux diverge — verdicts honnêtes, diagnostics
tassés (le memcmp exact est un choix). Aucune clé touchée (phrase D81
valable, conteneur 0323029a… inchangé).

### D101 — terrain.18 / 17-F : LE PRÉVOL — les ÉTAPES 0/0 BIS du protocole deviennent AUTOMATIQUES (demande développeur du 29/10 : « peux-tu intégrer la commande taskkill et la verif curl dans le superviseur ? » — le réflexe manuel constaté depuis D98/D99/D100 : tuer le proxy orphelin, sonder l'amont) ; le bloc neuf f60039 (169 o) est ZONE-RÉSIDENT en queue de zone données sup 1 (0x4B40-0x4BFF) car la table R10 est PLEINE depuis terrain.17 (28 entrées : le code vit SOUS l'entrée de zone, la falsification passe par la somme, la porte reste juge, aucune case neuve) ; sup-09:R4 l'appelle APRÈS porte+libc, AVANT l'extraction (un proxy.exe orphelin verrouille le fichier à re-poser et tient le port 25000) ; S08 « orphelins proxy/demo : taskkill code=N » (0 tués / 128 propre / autre refus) + S09 « reseau amont : curl code=N » (0 vivant / 6/7/28 DNS-connexion-timeout : la panne du 17-D désormais prouvée DANS le journal avant tout test) ; codes BRUTS, JAMAIS au verdict (une évidence, pas un juge — miroir du témoin D99) ; chaîne verte : 10 124 cas verts (+7 : échec (l) prévol dégradé — taskkill absent + amont 28, verdict = 1, sondes jamais comptées ; mutation M10 — ligne S08 amputée rejetée par le journal d'or ; cible porte 29e par somme de zone), 1 158 verrous structurels, 29/29 falsifications + 10 mutations, carte re-scellée (25 empreintes Ed25519), PE 75 264 o TAILLE INCHANGÉE, sha256 81f7ef3f…, md5 2d2bc168…, version terrain.7 (u64 0x00050107) ; différentiel 17-E → 17-F : 579 octets en 11 plages TOUTES NOMMÉES (kit INTACT, loader D54 INTACT, 28 entrées R10 conservées) ; livraison download/superviseur-terrain17f.exe + LISEZMOI (protocol réduit à UNE étape : plus de taskkill/curl manuels) ; la 2e fenêtre du run expliquée au développeur (la coquille démo de T1, refermée par la panne connue D57) ; canal Drive /test BLOQUÉ : refresh OAuth mort (400 invalid_grant) + compte de service authentifié mais LECTEUR seul (403 création) — attend le partage Éditeur du dossier test au z-ai-811@physichong.iam.gserviceaccount.com (ou reprise OAuth interactive)

Le développeur a posé la question la plus rentable du projet : trois
générations de suite, le protocole lui demandait DEUX gestes manuels
avant chaque run (D98 : « taskkill /IM proxy.exe /F » — le proxy orphelin
tient le port 25000 ; D99/D100 : « curl -s -o NUL https://example.com/ » —
le 17-D est mort de l'amont, pas du code). Chaque geste était une leçon
devenu réflexe ; le 29/10, il a demandé l'automatisation. Le prévol
naît de ces trois leçons exactement :

1. **AVANT l'extraction, pas après** — un proxy.exe orphelin n'attend pas
   gentiment : il VERROUILLE le fichier proxy.exe que sup-37 doit re-poser
   (CreateFileA en écriture refusé sur un exe en cours) ET il tient le
   port 25000. Tuer après, c'est tuer trop tard. L'ordre
   taskkill → curl → extraction est un invariant (I5 sup-39).
2. **Codes bruts, jamais un juge** — le 17-D nous a appris à lire un code
   de sortie comme un fait (« S47 exit proxy=0 », témoin 502). Le prévol
   applique la même grammaire : S08/S09 portent N SANS interprétation
   in-code (0/128 côté taskkill ; 0/6/7/28 côté curl — la lecture vit au
   LISEZMOI, un journal d'événements rapporte, il ne commente pas). Le
   réseau coupé n'est pas un échec du superviseur : c'est un FAIT du run,
   désormais consigné AVANT que les tests ne le subissent.
3. **Sous une couverture existante** — la table R10 est PLEINE depuis
   terrain.17 (28 entrées, 464 o touchant l'ancre : « tout futur bloc
   exige une autre surface que .text2/table »). Le prévol ne force aucune
   case : il vit en queue de zone données sup 1 (0x4B40-0x4BFF, dans
   l'ancien 0xCC de remplissage), couvert par l'entrée DE ZONE — la porte
   reste juge par la somme, et l'oracle le PROUVE : la 29e cible de
   falsification (octets 11/23 du bloc) est détectée via la somme de
   zone. PE 75 264 o : TAILLE INCHANGÉE, six générations de suite.

Le verrou d'échec (l) mérite son nom : taskkill ABSENT (politique
machine) + amont COUPÉ (curl 28) → S08 sautée sans crash, S09 code=28
BRUTE au journal, verdict final = 1 (les sondes ne comptent jamais) —
c'est le miroir exact du run 17-D, joué en émulation AVANT la machine.
La mutation M10 (ligne S08 amputée d'un caractère) est rejetée par le
journal d'or : l'évidence de prévol est une preuve gardée, comme S47
avant elle.

Cosmétique soldée au passage : le tableau de bord affichait l'u64 de
terrain.4 depuis quatre générations (bug d'affichage — la carte portait
toujours la bonne version) ; corrigé vers TERRAIN7.

Aucune clé touchée (phrase D81 valable, conteneur 0323029a… inchangé).

### D102 — M4 / terrain.17-G : LE TÉMOIN A PARLÉ, L'ANOMALIE DES 13 OCTETS EST MORTE — tls-07:R2 scan PAR TYPE (le témoin du run 17-F a livré la preuve byte-level : les 13 octets `17 03 03 03 B3 | 00…01` ne sont PAS du texte tronqué, c'est l'EN-TÊTE D'ENREGISTREMENT TLS BRUT + le nonce GCM du premier record — Schannel RÉELLE, en sortie de son SEC_E_OK, RECLASSE les QUATRE tampons PAR TYPE : [0]=STREAM_HEADER (13 o en GCM : 5 en-tête + 8 nonce), [1]=DATA (LE clair, pv = zone + en-tête), [2]=STREAM_TRAILER, [3]=EXTRA ou EMPTY — msdn « Extra Buffers Returned by Schannel » : l'EXTRA peut être rendu « seul, à une position quelconque » ; l'exemple canonique msdn « Decrypting a Message » scanne i < 4 par BufferType, le PREMIER DATA gagne) ; l'ancienne tls-07 lisait le clair au tampon 0 et le résidu au tampon 1 — positions fixes : sur machine réelle le tampon 0 était le STREAM_HEADER, le client recevait l'EN-TÊTE CHIFFRÉ, jamais le clair — l'anomalie 17-C/17-F est ÉTEINTE ; POURQUOI L'ÉMULATION RESTAIT VERTE : le shim et le modèle partageaient la MÊME lecture positionnelle — d'accord entre eux, faux contre l'API réelle (msdn sourcé) ; CORRECTIF tls-07:R2 ÉCRITE-AVANT-CODE (I révisée) : le span EST le PREMIER tampon reclassé SECBUFFER_DATA, le résidu EST le SECBUFFER_EXTRA — où que la bibliothèque les pose (I6 : la POSITION n'est JAMAIS une hypothèse, seuls les TYPES parlent) ; E4 NEUF : SEC_E_OK sans aucun DATA → verdict 6 fail-closed, span INTACT (jamais un mot forgé), région consignée (0, lot) — miroir Q4 ; Q3 lit l'EXTRA PAR TYPE (l'ancienne lecture positionnelle tombait sur le DATA reclassé) ; tls-08 INTACT OCTET POUR OCTET : il pompe le span, où qu'il pointe — sa conception ; SHIMS REJOUÉS AU RECLASSEMENT RÉEL (harnais_reception + harnais_session : [0]=H, [1]=D, [2]=T, [3]=E-ou-EMPTY + dispositions optionnelles {H,D,T,E,X} par entrée de script) ; CHAÎNE VERTE : harnais tls-07 40 PASS (round-trip 116/116 — code 394→527 o dans le slot 768, TAILLE inchangée ; 20 scénarios dont l'EXTRA en [0], DATA en [3], close_notify EXTRA déplacé, E4 ; 4 000 appels + 1 000 chaînes avec permutations aléatoires ZÉRO écart ; 12 mutations dont M5/M7/M7b/M11 ciblent le scan, témoin intact 20/20), harnais session 53 PASS, oracle M4 560 cas verts + falsification, proxy.exe RECONSTRUIT 28 160 o TAILLE INCHANGÉE (le correctif vit dans le padding du slot — 7e contrainte de taille tenue), sha256 b9264e0b6aef460f86c54ec0c4d38ebe90ca58b841fec7a09257e813ff6545cf, md5 2b6481a1…, carte génération 6 re-scellée (Ed25519, R8 OK), cristallisation 2/2 byte-stable ; TERRAIN.18/17-G : kit embarquant le proxy D102 (layout MD5_PROXY_HEXA/SHA256 mis à jour, assertés au build), version terrain.8 (u64 0x00050108, .rsrc 0.5.0.8/terrain.8 — le bug cosmétique D101 corrigé d'emblée), oracle terrain 10 124 cas verts, falsification 29/29 + 10 mutations, carte lignée re-scellée (25 empreintes), PE 75 264 o TAILLE INCHANGÉE (SEPT générations), sha256 ee23cc80e1aff6ab70babf90be35716c88e8755ba8e22b88ab9e838f3f636ec5, md5 dc874126…, différentiel 17-F → 17-G : 295 octets en 10 plages TOUTES NOMMÉES (sommes R10, version u64, chaîne md5 kit S05C, champs .rsrc + manifeste, somme .rdata, octets du kit — le scan `4c 8b 9c 24 98…` visible dans le .blob ; monotonie : RIEN d'autre ne bouge) ; LIVRAISON : download/superviseur-terrain17g.exe + LISEZMOI-terrain17g.txt (la PREUVE du bon binaire : S05C md5 proxy 2b6481a1… — l'ancien affichait 33c91815…) — POUSSÉS dans /test du Drive (md5 MATCH vérifié — le canal OAuth relais RESSUSCITÉ le 29/10 : échange authorization_code après consentement développeur, refresh_token neuf déposé dans .gdrive + copie Tokens du Drive restaurée [le PATCH+multipart maison mettait le fichier en corbeille — remplacé par le chemin résumable éprouvé, scripts/oauth_echange.py]) ; le 17-F local archivé en référence (scripts/superviseur-terrain17f_ref.exe, mono-génération D69) ; le 17-F exe du /test (dépôt développeur) non mis à la corbeille (403 : fichier possédé par le développeur — ses droits priment) ; CANON OAuth : le jeton relais meurt en 7 jours (mode Testing Google Cloud — l'ancien est né le 22/10, mort le 29/10) → le partage Éditeur du dossier test au compte de service z-ai-811@physichong.iam.gserviceaccount.com reste la parade DÉFINITIVE (action développeur, une seule fois) ; LEÇON SYSTÉMIQUE CONSIGNÉE : un modèle et son émulation ne prouvent rien contre l'API réelle s'ils partagent la même erreur — la divergente doit être NOMMÉE par l'évidence (le témoin byte-level) AVANT d'être corrigée, et le correctif se CHERCHE dans la documentation de l'API cible, pas dans le code : « d'accord entre eux, faux contre le monde » est le mode de défaillance des couples modèle/shim.

### D103 — terrain.19 / 17-H : LE DOUBLON EST MORT — le superviseur cherchait la fenêtre démo par son TITRE, la reconstruction terrain.17 avait ressuscité le bug de terrain.5 (le constat développeur du 29/10 10:50 : « toujours le problème de la fenêtre qui s'ouvre en doublon après avoir lancé "tout démarrer" — règle ça en priorité sinon le test n'est pas fiable » — PRIORITÉ INVERSÉE assumée : le T1 menteur invalide la lecture de TOUT le journal) ; L'ÉVIDENCE DES RUNS 17-G (rapatriés par le compte de service, md5 MATCH) : les DEUX journaux complets (10:41:49 + 10:45:00, séquentiels) disent « S11 T1 fenetre demo ABSENTE » alors que demo_journal.txt (150 o, DÉPÔT NEUF demandé par le LISEZMOI) porte CINQ lignes vivantes dont « L01 fenetre principale creee » — la fenêtre EXISTAIT à l'écran pendant que le superviseur la déclarait absente, jamais cliquée, tuée après 10 s : la définition exacte du « doublon » perçu (une coquille jumelle orpheline qui s'ouvre, ne fait rien, et meurt) ; ET PARALLÈLEMENT : S05C md5 proxy 2b6481a1 ✓ (le kit D102 en place) + LE TÉMOIN « HTTP/1.1 502 Passerelle inaccessible » — du HTTP EN CLAIR chez le client : D102 EST PROUVÉ SUR MACHINE RÉELLE (l'anomalie des 13 octets est bien morte : le tunnel déchiffre et parle HTTP au client ; le 502 est la voix honnête du proxy — l'amont example.com était injoignable PENDANT le run, S49 KO console NON conforme, S47 exit=0 : chemin propre dégradé) ; LA RACINE (notation ligne 31-32 + binaire 17-G offset fichier 0x424f) : FindWindowW porte rcx=NULL (lpClassName) et rdx=« TRIADE_demo » (lpWindowName) — RECHERCHE PAR TITRE : or demo.exe crée CLASSE « TRIADE_demo » (@rva 0x2a92) et TITRE « TRIADE M2 — démonstration complète » : AUCUNE fenêtre ne porte le titre cherché → NULL 200 sondes durant 10 s ; le défaut est le BUG ORIGINEL de terrain.5, corrigé en terrain.6 PAR PATCH BINAIRE DIRECT (9 octets, jamais reporté à la notation/spec) — la RECONSTRUCTION terrain.17 l'a RESSUSCITÉ : S11 detectee en terrain.14 (28/10, patch vivant) puis ABSENTE sur les 7 runs 17-C→17-G (corrélation parfaite, preuve par le journal) ; L'ORACLE ÉTAIT COMPLICE (leçon D102 répliquée au niveau user32) : le shim FindWindowW lisait la chaîne en rdx et rendait TOUJOURS FAKE_HWND_DEMO — le code faux passait l'émulation, NULL à jamais sur la vraie machine : « d'accord entre eux, faux contre le monde » ; CORRECTIF sup-33:R2 ÉCRITE-AVANT-CODE : Q2 réécrite au contrat Win32 (« TRIADE_demo », NULL) — la CLASSE en rcx, NULL en rdx ; notation brouillon échangée (lea rcx, [rip+CLASSE_DEMO] / xor edx,edx — 9 octets, MÊME TAILLE : 31 C9 48 8D 15 disp → 48 8D 0D disp+2 31 D2, même cible 0x2a92, le call [rip] IAT intact) ; régénérée 940 o / 229 instructions SANS CHANGEMENT DE TAILLE (le correctif vit dans les octets existants du slot f60033) ; auteur.py BLOCS + layout BLOCS_TERRAIN « sup-33:R2 »/« terrain.19 » + I/README ; ORACLE AU CONTRAT RÉEL : le shim rend un handle SI ET SEULEMENT SI la classe cherchée (rcx) est « TRIADE_demo » — une recherche par titre rend 0 pour toujours, exactement la vraie machine ; VERROU D103 (deux variantes du scénario nominal) : exactement 3 appels par run, tous (« TRIADE_demo », « ») — la fenêtre est trouvée au 3e sondage, jamais par le titre ; FALSIFICATION M11 (la 11e) : le bug 17-G rejoué octet par octet sur le binaire construit (motif lea rcx+xor edx+call → 31 C9 + lea rdx disp-2) → S11B ABSENTE, clic jamais envoyé, T1 KO, premier appel (« », « TRIADE_demo ») — la régression ne peut plus JAMAIS repasser verte en silence (incident de correction : la première insertion de M11 avalait le total+=1 de M10 — restauré, comptes audités par exécution isolée : 40 = 29 + 11) ; CHAÎNE VERTE : oracle terrain 10 127 cas verts (+3 : deux verrous D103 + M11), falsification 29/29 cibles R10 + 11 mutations ciblées, 1 158 verrous structurels, round-trip notation 100 % (25 blocs), croisé T4 10 fixtures, carte lignée re-scellée (Ed25519, R8 OK, 25 empreintes), PE 75 264 o TAILLE INCHANGÉE (HUIT générations consécutives), sha256 f947b605486b8d8d71d1906e1dba51fca614dadb13a73df5a39ff9b0db91b6f9, md5 ab8afc77d9d50abefd4e42130f8236f1, version terrain.9 (u64 0x00050109, .rsrc 0.5.0.9/terrain.9) ; kit INTACT (demo 73c064fb… + proxy D102 2b6481a1… — vérifiés par le découpage oracle du .blob) ; DIFFÉRENTIEL 17-G → 17-H : 23 octets en 8 plages TOUTES NOMMÉES (9 o le correctif à rva 0x544f = .boucle_fen EXACTEMENT là où vivait le bug ; 1 o R_VERSION 0x50108→0x50109 ; 8 o sommes R10 ; 5×1 o champs version .rsrc+manifeste) — .blob INTACT octet par octet (45 056 o), monotonie vérifiée ; LIVRAISON : download/superviseur-terrain17h.exe + LISEZMOI-terrain17h.txt (la PREUVE comportementale du nouveau binaire : S11 « detectee » + S12 « clic TOUT DEMARRER envoye » — deux lignes IMPOSSIBLES pour 17-G ; NOUVEAU dépôt demandé : demo_journal.txt AUSSI — la donnée D57 enfin complète : le journal démo APRÈS le clic) ; 17-G archivé en référence locale (scripts/superviseur-terrain17g_ref.exe) ; ATTENTE 17-H : T1 atteindra ENFIN son point de panne D57 réel (S13 termine code=3221225477 attendu — échange réseau démo en échec, panne scellée M2 documentée, honnête) ; T2/T4 restent les juges M4 (S49 OK + témoin « HTTP/1.1 200 » → scellage 0.5.0 ; S49 KO + 502 → amont coupé, réessayer réseau vivant — D102 déjà prouvé par le témoin clair) ; LEÇON CONSIGNÉE : un correctif binaire qui ne vit pas dans la source ne survit pas à une reconstruction — terrain.6 a patché l'octet, terrain.17 a régénéré le mensonge ; la source (notation + spec + oracle) est le seul lieu de vérité, et l'oracle doit modéliser le CONTRAT de l'API (jamais le comportement du code qu'il teste).

### D104 — M4 SCELLÉ à la balise finale 0.5.0 : LE RUN 17-H A LIVRÉ LE JUGEMENT ET LE TÉMOIN ENSEMBLE (terrain_20261029_115002.txt, rapatrié du /test avec le dépôt du superviseur lui-même — md5 ab8afc77… == la livraison D103 : la preuve d'identité du run ; S05C md5 proxy 2b6481a1 ✓, le kit D102 octet pour octet) ; LE DOUBLON EST MORT SUR MACHINE RÉELLE (« S11 T1 fenetre demo detectee » + « S12 T1 clic TOUT DEMARRER envoye » — deux lignes impossibles pour 17-G — et demo_journal.txt 14 lignes : la fenêtre démo a vécu sa vie de test PILOTÉE, la réparation du constat développeur prioritaire est prouvée, le test est redevenu fiable) ; T1 KO HONNÊTE EXACTEMENT PRÉVU (D57 : « réseau : échange en échec », S13 code=3221225477 = 0xC0000005 — la panne scellée M2, l'intervalle exact EN MAIN pour la première fois : après L03, à l'échange, en sortie de scénario) ; T2 OK (HTTP 640/HTTPS 577) ; **T4 S49 VERDICT OK (console conforme) + LE TÉMOIN « HTTP/1.1 200 OK »** (example.com 640 o EN CLAIR livré au client PowerShell par le tunnel — Date 29 Oct 10:50:47 GMT, PENDANT le run ; « tunnel chiffre etabli », badssl « certificat rejete » 34 o exacts, S47 exit=0 : compensation intégrale) — S91 ECHEC ne vient QUE de T1/D57, T2/T4 les juges M4 sont VERTS ENSEMBLE pour la première fois avec le témoin 200 ; SCELLAGE 0.5.0 (modèle 0.4.0/D74 : « l'artefact n'est PAS touché, le scellage est un fait de carte ») : (1) conformité § 8.2 ÉCRITE POUR M4 — m4/conformite_profil.py, 44 contrôles, éléments 1-7 constatés depuis l'artefact scellé (COFF/PE32+, INT 10+13+7, hints séquentiels ; les SEPT appels secur32 visités par call [rip], zéro hors plages IAT, ombres ABI posées ; DEP/NX+ASLR+HEV actifs, CFG rapporté ; table HRESULTS 13 + VERDICT_FATAL 6 ; porte R10 VIVANTE — 28 entrées, somme .text3 déclarée == recalculée, R_VERSION 0x00050002 ≥ plancher ; round-trip 12 M4 + 27 héritage octet-identiques + scellé M3 présent ; 28 160 o, tls-07:R2 527 o dans slot 768) + contrôle de jalon oracle différentiel (sentinelle, miroir fuzzing M3) — TROIS LEÇONS DE CONSTAT : l'empan d'une section est SA taille réelle (un span large fait mentir le mapping), les entrées hints/names se serrent SANS padding (un hint sur adresse IMPAIRE), la mesure d'un code compte le padding DEPUIS LA QUEUE (un 0x90 isolé peut vivre dans un disp32) ; (2) CRISTALLISATION PORTÉE À 10/10 (verifier graines 20261029-37 : M3 524 + M4 482 verrous, oracle 560 cas, R8 49 empreintes à chaque passage — 49 blocs à 10/10) ; (3) _sceller/--sceller-rc/--sceller-final portés à build_m4.py + VERSION_RC1/VERSION_FINALE au layout (la balise u64 de l'artefact RESTE 0x00050002 — R7, les octets prouvés terrain ne bougent pas) ; (4) CÉRÉMONIE : 0.5.0-rc.1 (cristallisation + conformité + critères du jalon — HTTPS via Schannel et échec propre sur certificat invalide, prouvés 17-C→17-H) puis **0.5.0 FINALE** (validation terrain consignée : T4 17-H — S49 OK + témoin HTTP/1.1 200 + S05C 2b6481a1, octets inchangés), frag-bld basculé exactement une occurrence (fail-closed), fragments re-chiffrés, carte re-signée Ed25519 ; (5) POST-SCELLAGE : anti-rollback ARMÉ (« carte scellée (0.5.0) : reconstruction interdite » — testé), R8 indépendant 49 empreintes artefact 0.5.0, tableau de bord version=0.5.0, proxy.exe INTACT md5 2b6481a1… sha256 b9264e0b… 28 160 o — la chaîne terrain complète : 17-C (critère câblé) → 17-D (S47=0, témoin 502) → 17-E (fuite I2 morte) → 17-F (prévol) → 17-G (D102 prouvé en clair) → 17-H (juge et témoin verts ENSEMBLE) ; M4 CLOS (§ 16) — balise immuable § 9, défaut → 0.5.1 à contrat stable (R4) ; SUITE : v0.6.0 axes 2-3 (CF2-Shamir, sceau I) selon D86/D87, D57 avec l'intervalle exact en main (M2 scellé — 0.3.x à contrat stable si ouvert), partage Éditeur /test au compte de service toujours attendu (refresh OAuth ~05/11).

### D105 — v0.6.0 axe 3 : LE SCEAU DE L'INTENTION VIT (D87 instancié — spec écrite-avant-code, cérémonie hors-ligne autoportière, dix arbres signés, gardes de build armées, falsifiabilité 47/47 ; la clé RÉELLE attend la cérémonie du développeur, l'état « test » est VISIBLE)

**Décision** : la souveraineté cryptographique de l'intention (D87) quitte la
feuille de route et entre dans le dépôt. Dix arbres d'intention (les neuf
lignées `m0/I` … `terrain/I` PLUS `v06/I` — l'arbre de l'axe lui-même : la
spécification qui définit le sceau est la première couche I qu'il garde, un
mécanisme de garde qui s'exempte de lui-même serait une contrebande X2) sont
condensés en manifestes canoniques ordonnés et signés Ed25519 ; la chaîne de
build M4 et la chaîne terrain REFUSENT tout arbre divergé de sa signature
(fail-closed, fichier fautif NOMMÉ). Voler le binaire, le dépôt, et même les
clés du poste ne permet plus de faire ÉVOLUER l'intention : seul le
développeur, clé hors-ligne en main, le peut — quand il aura exécuté la
cérémonie.

**La spécification (v06/I/README.md, R2 écrite-avant-code, 220 lignes)** :
manifeste canonique (en-tête `TRIADE-SCEAU-I v1`, arbre/artefact/balise/
décompte, une ligne `sha256:<hex>  <chemin>` par fichier régulier, tri
lexicographique POSIX INDÉPENDANT du système, LF, UTF-8 — répertoires vides,
liens symboliques et fichiers spéciaux REFUSÉS : un arbre d'intention n'est
pas un espace arbitraire) ; l'EMPREINTE d'arbre = SHA-256 du texte du
manifeste ENTIER (l'en-tête compris — aucun champ hors signature) ; la
signature Ed25519 (RFC 8032, D4 auto-porté) couvre le message de 32 octets
— la charge utile de cérémonie est IMPRIMABLE SUR PAPIER (`a-signer.txt`,
dix lignes) ; le dépôt porte la preuve (`v06/sceau-I/` : clé publique,
manifestes, signatures par arbre, état de clé) ; codes de sortie nommés
(0 vert / 10 arbre divergé / 11 signature invalide / 12 dépôt incohérent) ;
la garde n'est PAS la défense contre la réécriture intégrale du dépôt
(trois gardes, trois menaces — D87 : cette menace appartient à la phrase de
lignée et au git signé).

**La cérémonie hors-ligne (v06/ceremonie_hors_ligne.py, 427 lignes,
AUTOPORTEUR)** : Python 3.8+ STANDARD SEUL — aucun pip, aucun réseau, aucun
dépôt ; copiable seul sur machine hors ligne (une copie vivra dans
download/). Ed25519 en Python pur (arithmétique entière, RFC 8032 § 5.1) ;
AUTOTEST fail-closed à chaque `generer`/`signer` : les vecteurs RFC 8032
§ 7.1 TEST 1-3 (clé + signature déterministe + vérification + mutation
rejetée) doivent passer AVANT toute production — une cérémonie dont la
cryptographie est cassée n'écrit rien. Trois modes : `generer` (graine
os.urandom 32 o → `cle-I-privee.txt` 0600 avec mode d'emploi de garde
papier, `cle-publique-I.txt` ; la graine ne s'affiche JAMAIS — le fichier
EST la remise), `signer` (chaque signature auto-vérifiée avant écriture),
`verifier` (audit autonome d'une remise). **Les vecteurs furent vérifiés à
la SOURCE (discipline D79)** : la mémoire du modèle se trompait sur la
graine du TEST 2 (faute détectée par dérivation graine→clé contre le témoin
`cryptography`), les vraies valeurs furent rapportées de sources RFC
concordantes (rfc-editor, datatracker, miroirs) puis AUTHENTIFIÉES contre
l'implémentation auditée `cryptography` (pk + signature déterministe
identiques) — le témoin byte-level est la SPÉCIFICATION, pas la mémoire :
la leçon D102 (« d'accord entre eux, faux contre le monde ») retournée en
méthode de preuve.

**L'outil du dépôt (v06/sceau_I.py, 470 lignes)** : `preparer` (manifestes
vivants → `a-signer.txt`, arbres divergés RAPPORTÉS — le signal
« l'intention a évolué, signature requise »), `deposer` (rotation : chaque
signature vérifiée AVANT toute écriture — ATOMICITÉ INTÉGRALE, corrigée en
cours de route : la clé de cérémonie ne s'installe qu'en phase d'écriture,
un échec laisse le dépôt INTACT, jamais une clé neuve au-dessus de
signatures mortes), `signer-test`, `verifier` (la gardienne), `etat`
(audit). Vérification côté dépôt : `cryptography` (dépendance existante).

**La phase LABORATOIRE, honnête (spec § 8, défaut X8 sinon)** : tant que le
développeur n'exécute pas la cérémonie réelle, le dépôt porte des
signatures de clé de TEST DÉRIVÉE D'UNE CONSTANTE PUBLIQUE (une clé de test
n'est un secret pour personne — sa non-sécurité est CONSIGNÉE et visible,
et l'état survit à toute réinitialisation du bac à sable) ; l'étiquette
`test` vit dans `etat-cle.txt`, répétée par chaque garde et chaque
`verifier`. La MÉCANIQUE est prouvée ; la SOUVERAINETÉ s'arme à la
cérémonie réelle (remplacement = une rotation § 5).

**La falsifiabilité (v06/test_sceau_I.py — 47 PASS / 0 ÉCHEC)** : T1
vecteurs RFC 8032 (TEST 1-3 + signature de zéros + un octet de message +
un octet de signature mutés rejetés) ; T2 interop BIDIRECTIONNELLE
pure-Python ↔ cryptography ×20 messages seedés (clés publiques identiques,
signatures déterministes IDENTIQUES, vérifications croisées des deux sens —
deux implémentations indépendantes + le témoin RFC) ; T3 déterminisme du
manifeste (double calcul, mtime changé → manifeste inchangé, tri canon) ;
F1 LA CÉRÉMONIE COMPLÈTE jouée en réplique isolée par SOUS-PROCESSUS
(generer → signer → verifier « TOUT VERT » → deposer --cle → état
« reelle » → dépôt de réplique vert : le flux air-gap exact du
développeur) ; F2 falsification D'UN OCTET par arbre 10/10 (rejet +
fichier NOMMÉ — l'évidence, pas un verdict muet) ; F3 diffs non signés
refusés par la GARDE DE BUILD (ajout → 10 « ajoute », suppression → 10
« supprime », l'ATTAQUANT RÉÉCRIT LE MANIFESTE pour suivre l'arbre muté →
la SIGNATURE le dénonce : 11, signature supprimée → 12, lien symbolique et
répertoire vide → refus structurel, garde() lève l'exception nommée, garde
verte après restauration : zéro rémanence) ; F4 remise douteuse SANS ÉCRIRE
(mauvaise signature / remise incomplète / balise divergente → refus nommé,
dépôt INTACT octet pour octet — l'atomicité est prouvée par empreinte
globale avant/après) ; T4 clé de test déterministe, clé déposée == clé de
test, état « test » JAMAIS confondu avec « reelle ». FAUTES DU HARNAIS
nommées avant le vert (dictionnaire de divergence inversé condensé↔chemin —
« fichier supprimé : \<hash\> » au lieu du nom ; collision de mots entre
l'étiquette de phase test et le test T4-c) : aucune dans le sceau.

**Les gardes de build (spec § 7, intégrées aux TROIS chemins d'entrée :
construire / verifier / sceller)** : `m4/build_m4.py` garde
`[m0, m1, m2, m3, m4]` (hello-02 M0 + libc M1 + tcp M2/M3 + http/tls
M3/M4 — les arbres que la chaîne ASSEMBLE) ; `terrain/build_terrain.py`
garde `[m0, m1, m2, demo, terrain]` (les héritages R7 + les blocs sup-* ;
le proxy M4 embarqué est un BINAIRE scellé gardé par sa propre chaîne —
carte R8 + md5 S05C du kit). PREUVE END-TO-END : un octet muté dans
`m4/I/tls-02-verdicts.md` → `build_m4.py --verifier` REFUSE EN TÊTE (exit
1, « arbre m4 REFUSE (code 10) — fichier modifie : tls-02-verdicts.md ;
diff d'intention non signe : la cle hors-ligne du developpeur est requise
(D87, spec § 7) », AVANT tout assemblage) ; restauration → vert. AUCUNE
RÉGRESSION : M4 verifier EXIT=0 (garde + 524 verrous M3 + 482 verrous M4 +
38/38 + oracle vert + cristallisation 10/10 + R8 49 empreintes, artefact
0.5.0 INTACT md5 2b6481a1… sha256 b9264e0b… 28 160 o) ; terrain verifier
EXIT=0 (garde + 1 158 verrous + 10 127 cas verts + R8 25 empreintes,
superviseur 17-H INTACT sha256 f947b605… 75 264 o — le scellage 0.5.0 et la
balise terrain.19 ne bougent pas : la garde LIT, elle ne construit pas).

**Critères de sortie D87** : (1) cérémonie hors-ligne documentée exécutable
sans l'assistant — `v06/ceremonie_hors_ligne.py` + `download/LISEZMOI-cle-I.txt`
(flux pas à pas) ✓ ; (2) le dépôt vérifie la signature I de tous les jalons
scellés — `verifier` : 10 arbres, gardes dans les deux chaînes ✓ ; (3)
falsification d'un octet rejetée — F2 10/10 + preuve end-to-end du build ✓ ;
(4) diff non signé refusé par le chemin de patch — F3 + la garde refuse le
BUILD réel (exit 1 nommé) ✓ — la souveraineté effective s'arme à la
cérémonie réelle du développeur (remplacement de la clé de test par
rotation, l'état « test » le dit tant qu'il n'est pas fait).

**Environnement consigné** : le bac à sable avait perdu ses dépendances de
build (capstone, keystone-engine, pefile, pynacl, unicorn réinstallés) —
aucun impact dépôt, les chaînes repassées vertes après réinstallation.

Aucune clé touchée : RIEN à remettre par cérémonie (phrase de contrôle D81
valable, conteneur 0323029a… inchangé, sentinelles intactes — proxy 0.4.0
dd12b649…, demo 73c064fb…, hello, selftest, echo ; le superviseur du dépôt
reste la balise terrain.17-H f947b605…, le proxy M4 la balise FINALE 0.5.0 ;
la clé de test du sceau I dérive d'une constante PUBLIQUE, la clé réelle
naîtra hors ligne et n'entrera jamais ici). SUITE : v0.6.0 axe 2 (CF2-Shamir
D86, sentinelle et fragments) ; cérémonie réelle du développeur (LISEZMOI
livré) ; D57 (intervalle exact en main, correction 0.3.x si ouverte) ;
partage Éditeur /test au compte de service (refresh OAuth ~05/11).

### D106 — v0.6.0 axe 2 : L'INTERRUPTEUR D'HOMME MORT VIT (D86 instancié — spec écrite-avant-code v06/I/CF2/README.md, coffre CF2 à clé maîtresse jamais stockée entière, Shamir sur générateur PRIMITIF, sentinelle inotify + attribution /proc à double seuil, destruction trois passes + PV, falsifiabilité 43/43 ; le coffre RÉEL attend la cérémonie de migration du développeur)

**Décision** : la seconde moitié de la souveraineté cryptographique quitte la
feuille de route et entre dans le dépôt. Le conteneur **TRIADE-CF2** chiffre
la base du coffre (même schéma JSON que CF1) sous une clé maîtresse M de 32
octets **jamais stockée entière** — découpée par Shamir en N fragments (5 par
défaut, seuil 3) logés dans des gardes distinctes ; le déverrouillage
reconstitue M en RAM puis l'efface. La **sentinelle** surveille la couche C :
lecture de contenu par un processus hors liste blanche → destruction
immédiate des fragments présents (trois passes d'écrasement, fsync par passe,
troncature, renommage, unlink, fsync du répertoire — PROCÈS-VERBAL nommé :
pid, image, ligne de commande, fichier lu). Sous le seuil, Shamir est
informationnellement sûr : le coffre devient indéchiffrable, pas seulement
« révoqué » — le code volé pendant que la machine vit perd le coffre dans le
même mouvement. La relève exige **T copies hors-ligne** (trois à seuil 3 :
deux copies laissent le coffre mort — l'autotest le prouve par restauration
partielle refusée, puis acceptée à la troisième).

**La spécification (v06/I/CF2/README.md, R2 écrite-avant-code, 13 sections)** :
GF(2^8) polynomial 0x11B, évaluation de Horner, interpolation de Lagrange en
x=0, coefficients FRAIS du CSPRNG pour CHACUN des 32 octets ; bornes
2 ≤ T ≤ N ≤ 255, T=1 refusé (une seule garde = l'alternative rejetée par
D86) ; conteneur miroir de CF1 (§ 11.2) avec contexte HKDF distinct
(`coffre=v2`) et champ **verif** 16 o qui NOMME la clé fausse avant l'AEAD ;
fragment ASCII transportable sur papier, lié au **SEL du coffre** ; gardes
répertoires distincts 0700 ; sentinelle à double seuil (processus hors liste
blanche ET lecture de contenu — un stat ou un listage n'ouvre pas de
descripteur : PAS un signal ; une lecture non attribuée est journalée, PAS
brûlée) ; liste blanche MINIMALE sur l'image résolue ET la ligne de commande
complète (jamais « tout python3 ») ; heart-beat de santé ; moteur Windows
SACL/4663 consigné (même posture que D85) ; bornes honnêtes écrites
(sentinelle tuable, fenêtre d'attribution ~10 ms, zéroïsation au mieux de
Python, CoW).

**Trois fautes nommées par les preuves elles-mêmes (la méthode D102
retournée en discipline de développement)** : (1) **le générateur de tables
GF(256)** — 0x02 n'est PAS primitif modulo 0x11B (ordre 51 : 204 éléments
sans logarithme), l'arithmétique silencieusement fausse passait les tests de
coin (les erreurs COÏNCIDAIENT) : corrigé sur le générateur primitif 0x03,
prouvé par EXHAUSTIVITÉ (65536 cas de distributivité + 255 inverses) — et la
suite croise Shamir contre un témoin INDÉPENDANT (évaluation en somme de
puissances et multiplication GF bit-à-bit, reconstitution par élimination de
Gauss : trois algorithmes, zéro table partagée) ; (2) **la liaison fragment →
empreinte d'en-tête** — le parcours CLI complet (écrire puis relire) l'a
dénoncée : le nonce est frais à CHAQUE écriture, l'en-tête change, toutes les
fragments deviendraient « d'un autre coffre » à chaque `ajouter` — et les
copies PAPIER mourraient à la première écriture : corrigé sur le SEL du
coffre (stable par construction) ; (3) **la relève à 2 copies** — l'autotest
a dénoncé l'impossibilité sous le seuil 3 : la cérémonie exige T copies
hors-ligne, la spec le consigne et la suite PROUVE la sémantique (2 copies →
mort persistante, 3ᵉ → vie).

**L'outil (v06/coffre_cf2.py)** : `init`/`migrer` (CF1 → CF2 : la base est
re-chiffrée sous M, CF1 RESTE INTACT — sa destruction est un acte explicite
après vérification), `statut`, `etat-fragments` (verdict VIVANT/MORT),
`lister`/`obtenir`/`ajouter`/`retirer` (M reconstitué en RAM à CHAQUE
opération puis effacé — jamais écrit entier), `verifier`, `restaurer`
(remise ATOMIQUE : tout valider avant d'écrire, motif D105 [11]),
`bruler --oui-je-comprends`, `autotest` (13 contrôles, répertoires
temporaires — le coffre réel n'est JAMAIS touché).

**La sentinelle (v06/sentinelle_cf2.py)** : moteur de laboratoire Linux non
privilégié — l'utilisateur du bac à sable n'a pas CAP_SYS_ADMIN
(`fanotify_init` rend EPERM : CONSIGNÉ) — inotify par ctypes (autoporté,
`IN_OPEN|IN_ACCESS` sur fichiers, `IN_ISDIR` ignoré : le listage n'est pas
une lecture de contenu) déclenche un balayage /proc IMMÉDIAT (la latence ne
dépend pas de la période), balayage périodique en secours ; attribution par
`/proc/<pid>/fd` + exe + cmdline ; anti-bruit (une ligne par pid-fichier) ;
journal partagé outil/sentinelle SANS secret. **Latence mesurée :
0,05 s de l'ouverture hostile aux gardes vides (borne consignée 2 s).**

**Falsifiabilité 43/43 (v06/test_cf2.py)** : T1 Shamir contre témoin
indépendant (KAT somme de puissances + corps bit-à-bit, 1 000 secrets × les
DIX combinaisons C(5,3), Gauss ×50, refus des bornes) ; T2 sécurité
INFORMATIONNELLE démontrée (deux M′ arbitraires rendus compatibles avec
T−1 fragments réels par un troisième forgé : la réconstitution rend M′ sans
erreur — aucune discrimination n'est possible, c'est verif qui nomme le
mensonge) ; T3 fail-closed nommé (verif, AEAD, liste blanche d'algorithmes,
troncature, magic ; un fragment fautif ÉCARTÉ sans entâcher les quatre
autres, trois fautifs → refus) ; T4 fausses alertes NULLES (lecteur blanchi
— MÊME binaire que l'attaquant, seule la ligne de commande distingue — 1,5 s
de lecture : rien ne brûle ; attributs seuls : aucun signal) ; F1
EXFILTRATION SIMULÉE (critère D86 complet : PV nommé, 5 fragments détruits,
coffre MORT refusé nommément, latence bornée, relève par T copies → vie) ;
F2 remise douteuse sans écrire (lot corrompu, indice déjà présent, fragment
d'un autre coffre — gardes INTACTES octet pour octet) ; T5 santé (heart-beat
frais en vie, MORT visible après décès) ; X8 coffres réels intacts (md5 de
`.keys/coffre_fort.bin` inchangé, aucun `.keys/coffre_cf2.bin` créé).

**Non-régression** : oracle M4 560 cas verts + build verifier EXIT=0 (38/38,
524+482 verrous, cristallisation 10/10, R8 49) ; oracle terrain 10 127 cas +
verifier EXIT=0 (1 158 verrous, R8 25) ; sceau-I 10 arbres VERTS (l'arbre
v06/I porte désormais les axes 2-3 : `v06/I/CF2/README.md` re-signé en phase
test, balise `v0.6.0-axes2-3`) + test_sceau_I 47/47 ; artefacts INTACTS
(proxy 0.5.0 `2b6481a1…`/`b9264e0b…` 28 160 o ; superviseur 17-H
`f947b605…` 75 264 o).

**Phase laboratoire / cérémonie réelle** : la mécanique est COMPLÈTE et
prouvée, le coffre réel du développeur N'A PAS MIGRÉ (aucune clé touchée,
discipline D105). L'acte qui arme l'interrupteur : `migrer` (phrase de
contrôle CF1) + TROIS copies hors-ligne + liste blanche de l'éditeur +
`sentinelle demarrer` — le flux pas à pas vit dans
`download/LISEZMOI-coffre-CF2.txt` (bornes honnêtes comprises : la fausse
alerte est une perte auto-infligée, la liste blanche est minimale, la
sentinelle est tuable — le heart-beat rend sa mort visible).

**Suite** : les axes 2-3 du programme v0.6.0 sont écrits (l'axe 1 D85 reste
une exigence consignée — l'infrastructure sans TEE ne peut pas la satisfaire
et le dit) ; la passation de PROTOCOLE_TRIADE à v0.6.0 (modèle « spécifiés à
l'implémentation », v0.5.1) est mûre — l'arbitrage (passer avec l'axe 1
consigné, ou attendre) appartient au développeur ; cérémonies réelles
clé-I et coffre-CF2 ; D57 avec l'intervalle exact en main ; partage Éditeur
/test au compte de service (refresh OAuth ~05/11).

### D108 — le kit de cérémonie déposé dans /Cérémonie du Drive (30/10) : la distribution devient un dossier vérifié, la preuve reste au dépôt

**La demande.** « Dépose les livrables dans un dossier /Cérémonie du
drive. » Les livrables du chantier cérémonies v0.6.0 (D105-D107) vivaient
dans download/ de l'espace de travail ; ils vivent désormais AUSSI à la
racine du Drive « Triade », dans un dossier dédié, vérifiable.

**Le dossier (id 1JJXohy5olmngfm_hE_AW17AfjSciISSg).** À plat : le kit
hors-ligne (`ceremonie_gui.py` autoporteur — stdlib + tkinter seules,
zéro pip — et `ceremonie_hors_ligne.py` de référence interopérable), les
TROIS LISEZMOI (GUI, cle-I, coffre-CF2, encarts MODE GRAPHIQUE inclus),
les lanceurs double-clic `.bat`/`.sh`, et `MANIFESTE.txt` (taille + md5 +
sha256 par fichier, régénéré à chaque dépôt, commandes de vérification
par plateforme). En sous-dossier `v06/` : `__init__.py` + les cinq `.py`
du dépôt — le dossier est un MINI-DÉPÔT portable : le profil DÉPÔT du GUI
(relais `RACINE_DEPOT/v06/*.py`, import `v06.coffre_cf2`) y est
opérationnel sur toute machine connectée, pile pip proposée avec accord.
La vérification des DIX arbres du sceau exige le dépôt complet — depuis
le kit seul, l'échec est nommé, par conception.

**La discipline (l'habit ne change pas la loi, même pour la distribution).**
Gardes avant dépôt : sources présentes, et `ceremonie_gui.py` /
`ceremonie_hors_ligne.py` IDENTIQUES (md5) entre `download/` et `v06/` —
un kit divergent n'est pas déposé. Vérification ALLER-RETOUR après
écriture : 14/14 md5 MATCH (affiché, pas affirmé). Idempotence prouvée
par relance : 14/14 « inchangé », aucun doublon. Aucun secret déposé :
ni clé privée, ni phrase de contrôle D81, ni coffre — les textes vérifiés
avant envoi, `MANIFESTE.txt` le consigne. L'outil
`scripts/drive_ceremonie.py` est committé et rejouable ; son échec
éventuel est NOMMÉ avec ses parades (OAuth relais refresh ~05/11, compte
de service lecteur seul).

**La position.** Le Drive est une commodité de distribution, pas une
preuve : le md5 aller-retour protège le transport, les preuves restent
les tests du dépôt (`test_ceremonie_gui.py` 36/36 + selftest 6/6 + fumée
Xvfb 14/14 ; non-régression 43/43 et 47/47). Le kit déposé inclut le
complément D107 consigné au commit da8fd4c (journal Entrée 93, différée).

**Suite** : les cérémonies réelles (clé-I + coffre-CF2) — le kit est prêt
depuis le dépôt OU depuis le Drive ; D57 ; partage Éditeur /test au compte
de service (refresh OAuth ~05/11).

## D111 — le maître de cérémonie s'attache au dépôt (l'ancrage devient NOMMABLE, la garde ne se délègue pas)

**Constat (30/10, machine réelle).** « Le GUI ne se connecte pas au
dépôt, je n'ai accès qu'à la version hors-ligne. » Le kit D108 rendait le
profil dépôt opérationnel dans DEUX positions : le dossier /Cérémonie
téléchargé ENTIÈREMENT (mini-dépôt v06/) ou le dépôt git lui-même. Un
fichier téléchargé SEUL depuis le Drive, ou posé ailleurs, tombait sur le
bouton grisé — la cause était affichée, la parade non. Aggravant : le
remote GitHub vivait à D95, dix-sept commits derrière — « le lancer depuis
le repo git » était impossible sans poussée.

**Décision.** L'ordre de résolution du dépôt devient explicite :
`--depot CHEMIN` > `TRIADE_DEPOT` > position du fichier (défaut D107,
inchangé — le GUI vivant dans `<dépôt>/v06/` reste la voie sans option).
Trois principes, non négociables :

1. **Un chemin introuvable est un échec NOMMÉ** (code 2 au point
   d'entrée, la cause sur stderr) — JAMAIS un repli silencieux sur le
   défaut : un utilisateur qui nomme un dépôt a décidé quelque chose,
   le tooling ne décide pas à sa place.
2. **La garde ne se délègue pas** : quelle que soit la voie, c'est la
   MÊME empreinte `v06/coffre_cf2.py` qui fait foi. Un dossier sans
   elle laisse le profil désactivé, l'accueil nomme la cause ET les
   trois parades. Aucune confiance en un chemin tapé.
3. **L'état est VISIBLE** : l'accueil affiche le dépôt attaché et sa
   source (« --depot », « TRIADE_DEPOT », « position du fichier ») —
   l'utilisateur voit TOUJOURS à quoi il est connecté.

**Conséquences.** `definir_racine_depot()` rebascule le global avant
toute construction ; relais CLI, import v06.coffre_cf2, sentinelle et
config par défaut suivent sans autre câblage (lecture à l'appel).
X3 (14 contrôles) attaque la résolution, la précédence, le fail-closed
et le point d'entrée en sous-processus ; la fumée D111 rejoue le
scénario EXACT de la demande (copie autonome → symptôme → correctif →
relais CLI réel vert). La poussée des dix-huit commits vers GitHub fait
partie de la livraison : une promesse documentée mais non poussée est
une promesse rompue en silence.

**Bornes.** La vérification des DIX arbres du sceau exige toujours le
dépôt COMPLET (le mini-dépôt du kit Drive nomme son échec, par
conception) ; --depot n'autorise RIEN de nouveau — il autorise le GUI
à TROUVER ce qui existait déjà, la discipline des CLI reste la loi.

## D112 — Les trois chemins se choisissent dans la fenêtre (le GUI devient auto-suffisant pour la cérémonie)

**Décision.** La demande développeur « choisir le chemin dossier du repo
local, le chemin du coffre, le chemin du fichier de clé (ou entrer la clef
à la main) » est servie par des CHAMPS, pas par des options de lancement :
le dossier du dépôt (bouton à l'accueil, re-attachement à chaud), le coffre
CF1 (champ de l'onglet CF2, câblé à --chemin/--depuis), la clé I (bascule
fichier / saisie manuelle dans l'onglet Signer). `--depot` et TRIADE_DEPOT
restent inchangés : la ligne de commande devient un RACCOURCI, plus une
obligation.

**Frontières tenues.** Chaque champ porte SA garde fail-closed : le dossier
doit contenir v06/coffre_cf2.py (refus nommé, attachement inchangé) ; le
champ coffre vide est un refus nommé, AUCUN repli silencieux vers .keys/
(le champ est la vérité — le CLI garde son défaut, le GUI ne devine plus) ;
la saisie manuelle est pré-validée AVANT tout lancement (63 hex, non-hex,
trop long = refus nommé sans écriture), masquée par défaut, effacée dès
l'acte lancé, et la graine ne paraît ni dans le journal ni dans le verdict
(discipline « jamais à l'écran » : le GUI n'affiche que si l'utilisateur
coche « afficher » pour vérifier SA frappe). La majuscule est acceptée en
saisie (hex est hex, la copie papier ne connaît pas la casse) — le fichier
reste minuscule, norme inchangée. Le re-attachement attend qu'une cérémonie
en cours rende son verdict, et le journal survit au re-bâtissage : changer
de dépôt n'efface jamais l'historique.

**Bornes.** La vérification des dix arbres du sceau exige toujours le dépôt
COMPLET (le mini-dépôt du kit nomme son échec) ; les champs n'autorisent
RIEN de nouveau — ils permettent de DÉSIGNER ce que les CLI savaient déjà
faire, la discipline des CLI reste la loi ; la phrase saisie dans la
section Coffre CF1 transite par le temporaire 0600 détruit du relais, elle
ne paraît jamais dans une ligne de commande.


## D113 — Le GUI porte sa boîte noire (l'observabilité est locale, jamais réseau)

**Décision.** Tout ce que la fenêtre affiche, chaque dialogue posé (et sa
réponse), chaque verdict et CHAQUE crash de rappel tkinter atterrit dans
v06/ceremonie-journal.log — fichier LOCAL, horodaté, AUCUN réseau. Le
rapport part par la main de l'humain (bouton « Envoyer le rapport… » :
Enregistrer sous .txt + presse-papiers + dossier ouvert), jamais par un
fil que le GUI aurait pris pour se faire débugger.

**Frontières tenues.** L'ordre de pack est la priorité d'espace : barre de
verdict et journal se packent AVANT le corps, le corps DÉFILE (une page
plus haute que la fenêtre reste intégralement atteignable). Les dialogues
passent TOUJOURS au-dessus (parent explicite — un dialogue sans parent
peut naître DERRIÈRE et faire croire le GUI mort). Un échec d'écriture de
la boîte noire (disque en lecture seule) ne gêne JAMAIS la cérémonie : le
témoin n'est pas une dépendance. Aucune donnée secrète n'y entre : phrase
par temporaire détruit, graine jamais affichée.

**Bornes.** La boîte noire est un JOURNAL, pas une preuve : ce qui prouve
reste les CLI, les tests et le sceau — le rapport sert au DIAGNOSTIC de
terrain (le développeur le glisse dans la conversation, l'assistant lit).

## D114 — Le verdict ne répète pas le flux (une ligne d'ancrage suffit)

**Décision.** Quand la sortie d'un CLI a déjà coulé ligne à ligne dans le
journal par le flux temps réel de l'exécuteur, le verdict rend UNE ligne
d'ancrage — la première, celle de la barre. Le détail vit au-dessus, dans
l'ordre du flux ; le rapport n'est plus deux fois trop lourd.

**Frontières tenues.** SANS emit (pas de flux), le texte ENTIER reste la
remise du verdict — générer/signer hors-ligne inchangés. Le verdict ne
perd AUCUNE information : il perd un DOUBLON.

**Bornes.** Purement cosmétique de journal : aucune logique de cérémonie
touchée, aucun CLI modifié.

## D115 — Le manifeste hache le contenu CANONIQUE LF (la représentation du checkout n'est pas l'intention)

**Décision.** Toute paire CRLF est normalisée en LF avant condensé : « le
même arbre produit le même manifeste sur toute machine » redevient VRAI.
La clé physique signe l'INTENTION (le canon), pas la représentation locale
du checkout (Windows autocrlf porte CRLF sur disque).

**Frontières tenues.** La preuve de la faute est CONSERVÉE : la fenêtre de
re-cérémonie nomme la divergence de représentation SEULE (fichier par
fichier), les signatures valides, et l'amendement de spécification par
hash littéral — au lieu d'échouer en silence. Cette preuve MEURT à la
re-cérémonie (le verifier re-verdit et ne l'appelle plus). La réplique de
test repart VERT canonique à l'entrée : les tests de falsifiabilité
mesurent leurs PROPRES mutations, pas l'ère du dépôt réel. T4 devient la
cohérence état-clé (l'ère lab dit « test » sur la clé de test, l'ère
réelle dit « reelle » sur une clé différente).

**Bornes.** Un octet muté HORS fin de ligne reste une divergence NOMMÉE :
la normalisation ne masque que la représentation, jamais le contenu.

## D116 — Le fil de cérémonie par preuves, le git ciblé, la fenêtre au contenu

**Décision.** Les cinq étapes du sceau I (Préparer → Générer la clé →
Signer → Déposer → Git) s'auto-détectent par PREUVES en lecture seule
(a-signer frais, paire de clés, remise vérifiée, arbres verts, git propre
ET poussé) ; l'étape satisfaite S'EFFACE, la suivante s'affiche avec son
GESTE ; ré-évaluation après chaque verdict + validation manuelle possible
(la preuve de fichier reste la vérité). Le bouton « Pousser v06/sceau-I
sur git… » fait add ciblé SEUL (jamais « add -A » : la clé privée vit hors
du dépôt), commit au message EXIGÉ, pull --rebase AVANT push. La fenêtre
prend la taille de son contenu, « ← Accueil » vit dans le bandeau.

**Frontières tenues.** Chaque étape de git refuse NOMMÉ (pas un dépôt git,
git absent code 127, rebase en cours → « git rebase --abort » nommé,
rien-à-committer = synchronisation VERTE). La validation MANUELLE survit
aux ré-évaluations auto et meurt au « Ré-évaluer ».

**Bornes.** Le fil ne PROUVE rien (lecture seule) : il ORIENTE — la
preuve reste sceau_I.py verifier. Le push du GUI ne remplace pas le
terminal : il le relaye avec les mêmes gardes.

## D117 — Le scénario se choisit AVANT TOUT (dossier local / repo git), et le clonage vit dans la fenêtre

**Décision.** La demande développeur « avant tout choisir entre 2
scenarii qui détermineront les étapes à afficher : dossier local et repo
git ; pour le cas du repo git, un bouton qui permette de cloner le repo
voulu en local » est servie par une section SCÉNARIO en tête de l'accueil :
DOSSIER LOCAL (attachement D112, fil de CINQ étapes) et REPO GIT (fil de
SIX étapes — « Cloner le dépôt » en tête, prouvé lecture seule par
rev-parse + origin). Le panneau repo git porte le bouton « Cloner en
local… » (URL + parent + nom pré-rempli) et « Attacher un clone
EXISTANT… » (garde D111 + preuve git/origin exigée).

**Frontières tenues.** Refus NOMMÉS avant tout lancement : URL vide, URL
ou destination commençant par « - » (un argument git déguisé est une
INJECTION), destination NON VIDE (rien n'y est touché), git absent (127),
échec git relayé. Le JETON éventuel de l'URL est MASQUÉ partout
(journal, verdict, boîte noire, confirmation — ssh scp-like inchangé :
l'utilisateur « git » y est public). Après le clone, la PREUVE
(rev-parse == dossier ET origin) doit passer, puis la garde D111 décide de
l'attachement ; les pages sont rebâties SUR LE FIL TKINTER (jamais depuis
le fil ouvrier) et le profil dépôt s'ouvre directement. Le scénario ne
change AUCUNE preuve du sceau : seulement la tête du fil.

**Bornes.** Le clonage utilise LE git de la machine (aucune
réimplémentation réseau) ; un dépôt privé peut exiger l'authentification
GitHub (le navigateur peut s'ouvrir) ; le nom pré-rempli n'écrase jamais
un nom retapé à la main.

## D118 — Une seule page de cérémonie, un attachement unique, un dossier de cérémonie hors du dépôt, des lanceurs dans le dépôt

**Décision.** La demande développeur est servie par QUATRE gestes :
(1) les profils « hors-ligne » et « dépôt » sont FUSIONNÉS en une page
unique — le cahier d'onglets porte « Sceau de l'Intention » en tête, les
onglets 1-3 (clé I, stdlib pure) restent disponibles SANS dépôt attaché,
les onglets du dépôt apparaissent à l'attachement ; (2) l'ex-« Attacher
un clone EXISTANT… » et l'ex-« Choisir le dossier du dépôt… » deviennent
UN SEUL bouton « Attacher le dépôt local… » — seul le SCÉNARIO décide de
la preuve (repo git → dépôt git AVEC origin, refus nommé avec la parade ;
dossier local → garde v06/coffre_cf2.py seule) ; (3) le DOSSIER DE
CÉRÉMONIE (sœur du dépôt attaché, hors du dépôt par défaut) porte la clé
privée, la clé publique, a-signer.txt et signatures-I.txt — « Préparer
a-signer.txt » COPIE la remise fraîche dans ce dossier et pré-remplit le
champ « Remise à signer » ; (4) lancer_ceremonie.sh / .bat vivent à la
RACINE du dépôt git (v06/ceremonie_gui.py d'abord, repli sur toute copie
posée à côté) — le kit du Drive les reçoit depuis le dépôt.

**Frontières tenues.** Le CLI reste LA vérité : la copie de la remise est
un TRANSPORT (le fichier du dépôt reste la référence, échecs de copie
NOMMÉS sans annuler la préparation) ; le chemin pré-rempli transite par
un attribut simple et n'est appliqué que SUR LE FIL TKINTER (jamais
depuis le fil ouvrier — tkinter n'est pas thread-safe) ; le dossier de
cérémonie vit HORS du dépôt (la clé privée n'y entre jamais, même par
défaut) ; les champs retapés à la main ne sont JAMAIS écrasés par le
changement de dossier ; la copie « fichier seul sur clef USB » garde les
onglets clé I seuls (D87 inchangé — l'air-gap ne s'installe rien) ; la
pile pip n'est plus exigée à l'entrée mais chaque action du dépôt la
re-demande.

**Bornes.** Le dossier absent n'est pas une erreur (il naîtra à la
première écriture — Générer la clé / Préparer la remise) ; le repli du
dossier par défaut sur la maison ne survit qu'au cas du dépôt à la racine
d'un disque ; les lanceurs Windows exigent py/python présents (le .bat
met en pause sur échec pour lire la cause) ; --profil hors-ligne|depot
reste accepté (compat D117) et ouvre la même page.

## D119 — Le dossier de cérémonie naît avec la clé, et le fsync de répertoire est POSIX-seul (le terrain Windows fait loi)

**Décision.** Deux correctifs du RAPPORT DE CÉRÉMONIE du terrain v1.8 :
(1) TOUT fichier de cérémonie CRÉE son dossier de sortie s'il manque —
_assurer_dossier_de_sortie précède l'écriture de la clé privée, de la
clé publique, des signatures et de la feuille CF2 (la borne D118 « le
dossier naîtra à la première écriture » devient VRAIE pour « Générer la
clé », pas seulement pour « Préparer la remise » — le terrain l'a prouvé
en Errno 2, puis en re-run réussi après « Préparer ») ; (2) le fsync de
répertoire de l'écriture atomique (conteneur CF2, fragments,
destruction) est POSIX-seul — Windows refuse os.open() sur un dossier
(PermissionError errno 13, « CF2 — migrer » mourait en écrivant
.keys/coffre_cf2.bin) : _fsync_repertoire retourne sous 'nt', et sous
POSIX un dossier impossible à ouvrir n'abandonne pas une écriture déjà
posée (os.replace est atomique sur les deux familles).

**Frontières tenues.** Rien n'est écrit avant que le dossier soit
possible (échec NOMMÉ « impossible de créer le dossier », fail-closed —
le parent-fichier en est le témoin de test) ; l'atomicité ne dépend
JAMAIS du fsync de répertoire (la durabilité du dossier reste un
mieux-disant POSIX, pas une garantie) ; la discipline « aucun coffre
réel touché par les autocontrôles » tient (T6 et le verdict à froid D119
vivent en temporaire, journal/PV/heartbeat de labo re-localisés) ; la
simulation Windows est FIDÈLE (os.open(dossier) → PermissionError 13 ET
os.name='nt'), pas une approximation ; le crash du terrain était PROPRE
(conteneur = premier écrit de migrer : aucun fragment posé, la reprise
est un re-lancement).

**Bornes.** La simulation ne remplace pas le terrain Windows réel (le
rapport v1.9 tranchera) ; le fsync de dossier est ABSENT sous Windows
(aucune émulation) ; après tout changement du GUI, le kit du Drive doit
être re-synchronisé (md5) et le clone du terrain mis à jour (git pull)
avant toute cérémonie.

## D120 — La sentinelle est EXIGÉE au déverrouillage : la porte ferme le coffre quand le témoin meurt (la demande du terrain)

**Décision.** La question du terrain : « vu qu'elle est une condition
sine qua non du dispositif de sécurité, il faut qu'elle soit
indispensable au déverrouillage du coffre non ? parce que si le
déverrouillage est tenté et qu'elle n'est pas lancée, tous nos efforts
sont inutiles » — JUSTE, et l'ère D86 portait l'angle mort : spec § 6
disait « une sentinelle morte est un avertissement nominal, pas un
décès du coffre », donc la fenêtre la plus dangereuse du dispositif (M
reconstituée en RAM, secrets exposés) était précisément la seule où la
surveillance était OPTIONNELLE — incohérent avec le fail-closed maison
et avec le nom même de D86 (un interrupteur d'homme mort qui ne fait
rien quand il est mort n'en est pas un). D120 arme la PORTE :
porte_sentinelle() (v06/coffre_cf2.py, source unique de vérité) est
appelée par TOUTE commande qui déverrouille — verifier, lister,
obtenir, ajouter, retirer (_avec_deverrouillage et cmd_verifier) — ET
par le contrôle de relecture du GUI (controle_lecture : c'est un
déverrouillage, M en RAM depuis les copies) : sans heart-beat FRAIS
(borne heartbeat_age_max, défaut 5 s ≈ 20 boucles manquées), REFUS NOMMÉ
avec parade, JOURNALISÉ, AVANT toute lecture de fragment et toute
reconstitution — l'absence de sentinelle devient un ÉVÉNEMENT, jamais un
silence. Config : exiger_sentinelle (défaut : moteur_sentinelle_disponible()
— true là où le moteur livré inotify+/proc peut vivre) et
heartbeat_age_max ; la porte juge le heart-beat, PAS la plateforme. Le
GUI hérite de la porte PAR RELAIS (il shelle le CLI) et par
controle_lecture. La cérémonie s'inverse : liste blanche → sentinelle
DÉMARRÉE → premier déverrouillage (migrer et init l'enseignent en
sortie ; restaurer / etat-fragments / statut / bruler restent HORS
porte, aucune clé lue — le diagnostic et la relève après brûlage
demeurent possibles coffre mort : la porte interdit l'OUBLI, pas la
récupération). sentinelle_cf2.py suit : demarrer REFUSE de lancer une
sentinelle là où le moteur n'existe pas (une sentinelle incapable de
surveiller ne battrait qu'un FAUX heart-beat — pas de sécurité de
façade), l'import inotify y est gardé (sante court partout), et sante
affiche l'état de la PORTE (exiger_sentinelle) en tête.

**Frontières tenues.** Le refus est NOMMÉ avec parade et JOURNALISÉ
(best-effort : un journal impossible à écrire ne noie jamais le refus) ;
le refus ne touche RIEN (gardes octet pour octet — témoin T7) ; la
disponibilité de la relève est préservée (restaurer hors porte :
brûlage → diagnostic → restauration → sentinelle → déverrouillage) ;
l'ère Windows est honnête (exiger_sentinelle=false tant que le moteur
SACL 4663/ETW n'est pas livré, exigence consignée spec § 9 : la porte
AVERTIT fort et journalise « SANS sentinelle » à CHAQUE déverrouillage
— jamais un refus qui scellerait le coffre réel derrière une
fonctionnalité non livrée) ; le texte scellé v06/I/CF2/README.md § 6/§ 8
reste INTACT (le corriger ferait diverger l'arbre v06/I de son manifeste
signé sans la clé physique — l'amendement D120 est consigné ICI et au
LISEZMOI du kit, il entrera dans l'arbre scellé à la prochaine
re-cérémonie, précédent erratum § 12) ; aucun coffre réel touché (X8).

**Bornes.** La porte est une exigence de CÉRÉMONIE, pas une barrière
cryptographique : le heart-beat est FALSIFIABLE par un adversaire aux
privilèges utilisateur (ts forgé — prouvé par le contrôle T7
« porte-heartbeat-falsifiable-borne-consignée », l'aveu est le contrôle),
qui peut aussi déverrouiller AILLEURS avec des fragments copiés (les
gardes ne sont pas sous sentinelle, elles sont sous ACL distinctes —
spec § 5) ; ce que la porte garantit : plus AUCUN déverrouillage
légitime sans témoin, l'absence de sentinelle toujours nommée et
journalisée ; la sécurité DURE reste Shamir (sous le seuil = mort
informationnelle), ACL et brûlage ; sous Windows la porte n'exige rien
tant que le moteur n'existe pas (borne d'ère, pas de conception) ; la
sentinelle demeure TUABLE avant la lecture (borne D86) — mais sa mort
est maintenant BLOQUANTE au déverrouillage, plus seulement visible.

## D121 — La serrure à triple scellement et le cycle en deux actes : CF3 remplace le démon par un piège hors machine, et borne la session (les deux demandes du terrain, servies ensemble)

**Décision.** Les deux demandes du terrain : (1) « plutôt qu'une sentinelle
externe, une serrure du coffre piégée — un système à 3 éléments : clé
utilisateur qui ne change pas, serrure du coffre métamorphe basée sur un
hash du projet, et piège de la serrure, métamorphe aussi ; pas de 2ème
moitié (piège), tentative de déverrouillage impossible ; mauvaise clé ou
problème sur une des 2 moitiés : destruction du coffre ; ça évite de faire
tourner une sentinelle en permanence alors qu'elle ne sert qu'au
déverrouillage » ; (2) « une vulnérabilité réside durant le temps où la
session est ouverte — il faudrait deux déverrouillages : un à l'ouverture
pour la modification, un à la fermeture pour la validation ». D121 les
instancie en CF3 (spec docs/I/CF3/README.md, R2 écrite-avant-code ;
prototype v06/coffre_cf3.py, suite v06/test_coffre_cf3.py) en durcissant
TROIS pièges de l'intuition d'origine, consignés : un hash de projet est
PUBLIC (il LIE, il ne protège pas — le hash n'entre que comme contexte
HKDF, l'entropie vient des trois éléments) ; le piège ne doit PAS être
dérivable de la serrure (deux aléas INDÉPENDANTS — sinon le voleur de
l'en-tête calcule le piège) ; détruire sur mauvaise clé est un DoS OFFERT
(la phrase erronée est BÉNIGNE — réessai à délai croissant — seule la
falsification PROUVÉE détruit). La serrure : K_user = Argon2id(phrase)
INVARIANT à travers les époques (la demande), S_serrure (moitié machine,
aléa frais par époque, en-tête clair), S_piège (moitié MÉDIA SÉPARÉ, aléa
frais par époque) ; KEK = HKDF des trois, info = époque ‖ H_projet (le
liant) ; champ verif dérivé de K_user ‖ V_piège (publique, portée par le
média) : le voleur de la machine seule ne peut même pas TESTER des
phrases hors ligne. La sentinelle D120 devient INSTANTANÉE : réalisée par
INVOCATION (vérifications in-process à chaque acte, ordre normatif spec
§ 5) au lieu d'un démon résident — le démon était usurpable (faux
heart-beat, borne D120), le piège ne dépend d'AUCUN état de machine
falsifiable : sine qua non réalisée sans démon (le déverrouillage est
IMPOSSIBLE, pas seulement refusé, sans la seconde moitié). Le cycle en
deux actes borne la fenêtre de session : ACTE I (phrase + piège →
brouillon chiffré sous clé de session éphémère ; les clés maîtresses
meurent ; le canonique n'est JAMAIS réécrit), SESSION (une panne
auto-nettoie : K_session morte = brouillon déchet indéchiffrable),
ACTE II (phrase RETAPÉE + média REBRANCHÉ ; clé de clôture LIÉE AU
CONTENU ; moitiés fraîches, époque + 1 ; re-lecture À FROID avant le
remplacement atomique — l'ordre des écritures est crash-cohérent, toute
panne laisse un état rejouable).

**Frontières tenues.** La course de clôture est fermée par une parade
DOUBLE trouvée en écrivant la suite de falsifiabilité : la clé de
clôture est dérivée AVEC H_final (un KEK volé ne scelle que l'état vu) ET
l'ÉTIQUETTE est vérifiée à l'ouverture (le clair déchiffré doit hacher
vers le H_projet de l'en-tête — le faux conteneur « étiquette honnête,
contenu substitué » est une falsification PROUVÉE : destruction locale) ;
la destruction ne touche QUE la machine (conteneur, staging, brouillon —
JAMAIS le média du piège, JAMAIS les fragments CF2 ni les copies
hors-ligne : coexistence spec § 12, la destruction reste survivable) ; le
tag du piège invalide est refusé SANS destruction (le média est hors
limite de confiance — corruption bénigne possible, la destruction attend
la preuve cryptographique) ; l'anti-retour-en-arrière a TROIS miroirs
(journal local — contrôle conteneur ≥ miroir ; carte papier du sachet —
checksum 8 hex recoupé à froid ; journal Git poussé — --epoque-attendue) ;
la discipline RAM est tenue (bytearray + _effacer, aucun secret dans
journal/PV/sorties) ; l'écriture atomique D119 est RÉUTILISÉE depuis
coffre_cf2 (source unique — CF3 ne la duplique pas) ; aucun conteneur ni
phrase réels touchés (répertoires temporaires, D105) ; la spec vit sous
docs/I/CF3/ (hors périmètre du sceau — aucune divergence : verifier CODE 0
après écriture) et entrera dans l'arbre scellé v06/I/CF3/ à la prochaine
re-cérémonie (précédent erratum § 12) ; la CLI ouvrir ne pose JAMAIS de
brouillon (une session CLI meurt avec son processus — le cycle complet
vit en API, prouvé par la suite, et entrera dans le GUI après preuve
terrain).

**Bornes.** Un attaquant admin qui contrôle la machine PENDANT un acte
voit la phrase, peut photographier le média branché et forger — aucun
logiciel pur ne pare ça (le rayon est borné à UNE époque : moitiés neuves
à chaque clôture) ; cérémonie sur machine propre, sessions courtes ; le
contenu de la session reste lisible par un malware présent pendant qu'on
travaille (inhérent — on a ouvert pour lire) ; un piège ENTIÈREMENT forgé
se présente comme une phrase erronée (bénin — refus nommé, jamais de
destruction : l'aveu est le contrôle) ; contre le voleur de TOUT (machine
+ média), la défense est Argon2id seule (borne consignée, même famille que
CF1) ; le miroir local est effaçable par un attaquant admin (les témoins
hors-bande — carte, Git — restent) ; le checksum affiché ne protège que
s'il est regardé (le verdict à froid re-exécuté est le filet) ; un média
du piège par coffre (le sachet est individuel — le créneau N+1 peut être
remplacé par un rejeu, les époques passées jamais) ; CF3 ne REMPLACE pas
CF2 d'un claquement : la migration du coffre réel est une CÉRÉMONIE
consignée (spec § 12 — CF2 déverrouillé une dernière fois, porte D120
honorée, base re-scellée SCHÉMA IDENTIQUE, verdict à froid, destruction
explicite du conteneur CF2, fragments CF2 = relève historique),
l'outillage migrer vivra avec la preuve terrain.


## D122 — Le kit unique de cérémonie et le trio systématique du module à tester : une GUI, une boîte noire, un bouton « Envoyer le rapport » (les deux demandes du terrain, servies ensemble)

**Décision.** (1) LE KIT UNIQUE : le dossier « Cérémonie » du Drive est LE SEUL kit de cérémonie — complet (GUI v1.9, CF2 D119/D120, CF3 entier, pupitre d'autotest, lanceurs .bat/.sh des DEUX outils, LISEZMOI, MANIFESTE d'empreintes) et mis à jour à chaque livraison qui touche le terrain ; le miroir git « TRIADE » est renommé « TRIADE-sauvegarde-git » (même id, le hook post-commit continue par drive_sync.PROJECT_FOLDER — renommé dans le même geste) : son nom DIT qu'il n'est pas un kit, la confusion meurt avec l'ambiguïté ; tout artefact livré au terrain existe AUSSI en miroir ZIP unique au téléchargement. (2) LE TRIO SYSTÉMATIQUE : tout module produit pour être TESTÉ par le terrain porte désormais (a) une INTERFACE GRAPHIQUE (le verdict en ligne de commande s'évanouit à l'écran — un terrain sans fenêtre est un terrain sans trace), (b) une BOÎTE NOIRE locale horodatée (chaque ligne, chaque dialogue, chaque crash — témoin, jamais dépendance : muette si le disque refuse), (c) un bouton « Envoyer le rapport… » : fichier .txt + presse-papiers + dossier ouvert, AUCUN réseau (le transport est la main de l'humain, discipline D113), AUCUN secret ; le rapport DOIT emporter l'ENVIRONNEMENT (OS, Python, pile pip avec versions ou ABSENTS nommés) et les EMPREINTES md5 des modules — « pas à jour » doit se LIRE dans un rapport, pas se deviner. Le maître de cérémonie porte le trio depuis D113 ; le pupitre d'autotest CF3 (v06/autotest_cf3_gui.py) le porte ; tout module à venir le portera. Première application : v06/autotest_cf3_gui.py v1.0 — relais sous-processus des vérités vivantes (jamais une réimplémentation), verdict compté DEPUIS LE FLUX et CROISÉ avec le code de sortie, posture dite avant le fait (copie plate = autotest embarqué seul, refus nommé), PYTHONIOENCODING=utf-8 imposé aux enfants (les accents des verdicts survivent au cp850 de Windows).

**Frontières tenues.** Le pupitre NE RÉIMPLÉMENTE rien (il lance coffre_cf3.py et test_coffre_cf3.py tels quels — une divergence de verdict entre le bouton et la ligne de commande est impossible par construction) ; le rapport ne contient NI secret NI chemin de coffre réel (preuve par le rapport lui-même, falsifiée par la suite X5) ; le fil ouvrier ne touche JAMAIS tkinter (file de messages, pompage côté fil tkinter — discipline D18x) ; la boîte noire vit en *.log gitignoré (jamais commise, jamais synchronisée) ; le kit ne contient JAMAIS clé, phrase, coffre réel ni jeton (les secrets vivent hors kit).

**Bornes.** Le rapport part par la main de l'humain (aucun réseau par PRINCIPE — la cérémonie ne prend pas de fil pour se faire débugger : l'assistance ne peut pas être plus assistée que la main qui glisse le fichier) ; la preuve du .bat est STRUCTURELLE sur POSIX (contenu : replis + pause — Windows ne court pas dans le laboratoire, la limite est dite) ; la boîte noire locale est effaçable par un attaquant admin (comme tout témoin local — la carte papier et Git restent les témoins hors-bande) ; les empreintes md5 disent la GÉNÉRATION des fichiers, pas leur intégrité cryptographique face à un attaquant qui réécrirait aussi le MANIFESTE (le verdict à froid depuis un clone frais GitHub reste le filet) ; le diagnostic distant dépend du rapport ENVOYÉ (un problème non rapporté reste un problème aveugle — le trio maximise la chance, il ne la garantit pas).


## D129 — Le pilier droit : le fil d'étapes et le journal vivent dans un encart à droite, visible quel que soit l'onglet affiché (la demande du terrain : la lisibilité de l'écran)

**Décision.** La demande développeur « je voudrais que dans la gui de
cérémonie, la liste des étapes soit affichée dans un encart à droite de
l'écran qui soit visible quel que soit l'onglet affiché, idem pour le
journal de cérémonie (en dessous de la liste des étapes) pour une
lisibilité de l'écran plus facile » est servie par LE PILIER DROIT : une
colonne (380 px, largeur tenue par pack_propagate(False)) packée
side="right" À LA RACINE, AVANT le corps défilant (ordre de pack =
priorité d'espace, discipline D113 — le pilier ne peut plus être évincé)
; le FIL DE CÉRÉMONIE (D116 : résumé, étape courante, détail + geste, à
venir, boutons « Ré-évaluer l'étape » / « Marquer faite (à la main) »)
vit EN HAUT du pilier, le JOURNAL DE CÉRÉMONIE (D113) DESSOUS et
remplit le reste — tous deux HORS DES PAGES et HORS DU CAHIER : le fil
QUITTE l'onglet « 1 · Sceau de l'Intention » où il vivait depuis D118
(les onglets « 2 · Générer la clé », « 3 · Signer », « 4 · Vérifier »,
CF2 et liste blanche le CACHAIENT — le terrain devait jongler entre les
onglets pour savoir où il en était), le journal quitte sa bande
pleine largeur SOUS le corps (qui repoussait la page vers le haut) ; le
pilier SURVIT aux re-attachements (bâti UNE fois à la naissance, comme
l'exécuteur et la barre de verdict — l'historique de cérémonie ne
s'efface jamais d'un changement de dépôt) ; le fil sans dépôt attaché
le DIT (« aucun dépôt attaché — les étapes 1, 4 et 5 naîtront à
l'attachement, les onglets 2-3 restent actifs » : fail-closed, jamais
un fil muet qu'on prendrait pour un fil vide) ; les libellés du fil se
replient à la LARGEUR DU PILIER (wrap 336, plus de 880) ; la fenêtre
s'ÉLARGIT du pilier (_ajuster_taille_fenetre compte la colonne en
LARGEUR — le journal ne compte plus en hauteur : il vit à côté) ; la
version GUI passe en v2.1 (v2.0 fut l'ère LISEZMOI D128).

**Frontières tenues.** AUCUNE vérité vivante ne bouge : le fil garde
ses PREUVES lecture seule (fil_ceremonie inchangé), ses numéros D128
(onglet « n · » = étape n), son scénario D117 (titre « Fil de cérémonie
· scénario : … ») ; le journal garde sa boîte noire (chaque ligne du
pilier atterrit toujours dans v06/ceremonie-journal.log — l'encart ne
change QUE l'habit) ; le corps DÉFILE toujours (D113) et le bandeau
« ← Accueil » reste hors du corps (D116) ; la molette au-dessus du
journal Text reste la sienne ; le pilier n'existe qu'à l'écran — le
rapport « Envoyer le journal… » emporte le même texte qu'avant.

**Bornes.** Le pilier mange 380 px de largeur : sur un écran étroit
(< ~1250 px) le cahier se resserre (la fenêtre s'ouvre à la taille du
contenu, clampée à l'écran — minsize 880 inchangé, un écran plus étroit
que le contenu défile toujours) ; le fil du pilier reste COMPACT (une
ligne par liste, le détail replié à 336 px — le détail intégral vit
dans les preuves et le journal) ; le pilier n'est pas un tableau de
bord figé : il ne PROUVE rien (lecture seule), il ORIENTE — la preuve
reste sceau_I.py verifier.

## D130 — Le kit ne dérive plus du miroir : /Cérémonie/v06 et /TRIADE-sauvegarde-git/v06 sont identiques PAR CONSTRUCTION et rafraîchis dans le MÊME geste à chaque commit (la demande du terrain : « ça porte à confusion »)

**Le constat.** Le kit « Cérémonie » (D122 : « un seul kit complet et à jour ») avait repris un coup de retard sur le miroir git : ceremonie_gui.py périmé d'une génération (pré-D129), trois tests absents, les arbres I/ et sceau-I/ absents — 28 fichiers contre 42 côté miroir. La cause n'était pas un oubli mais une ASYMÉTRIE : le miroir se synchronise à chaque commit (hook post-commit), le kit exigeait un dépôt manuel (maj_kit_dNNN.py, hors dépôt). Toute décision touchant v06/ sans relance rouvrait la fenêtre de dérive — D129 l'avait ouverte.

**La décision.** (1) LE v06/ DU KIT EST DÉPLOYÉ DEPUIS `git ls-files v06/` — la même source que le miroir, lue dans le même arbre de travail : identité octet pour octet par construction, I/ et sceau-I/ inclus (preuves publiques du sceau ; aucun secret — la clé privée vit hors dépôt, D118). (2) LE HOOK POST-COMMIT PORTE LE KIT : drive_sync.py --quiet PUIS maj_kit.py --quiet (scripts/maj_kit.py, canonique, SUIVI PAR GIT) — chaque rc journalisé séparément, un échec kit ne bloque jamais le miroir ni le commit ; sync_backup.sh suit à l'identique. (3) MANIFESTE.txt DU KIT PORTE LE COMMIT DE RÉFÉRENCE : un kit périmé se LIT (empreinte + commit), ne se devine pas ; la zone download/ du labo est auto-réparée sur v06/ (les copies plates ne peuvent plus vieillir). LISEZMOI-kit.txt documente l'identité (« ce que v06/ contient ici est EXACTEMENT ce que TRIADE-sauvegarde-git/v06 contient »).

**Ce que D130 ne fait PAS.** Il n'unifie pas les DEUX dossiers : le miroir reste la sauvegarde complète du dépôt (722 fichiers + bundle), le kit reste la distribution opérable (57 entrées : lanceurs, copies plates, LISEZMOI, v06/ entier) — des RÔLES différents, un CONTENU PARTAGÉ identique et un DÉCLENCHEMENT commun. Il ne fige rien : le kit porte l'état v06 TEL QUEL (fenêtre de re-cérémonie D126 incluse — verifier CODE 10 : le signal, pas la panne). Il ne touche AUCUNE clé, AUCUN coffre réel, AUCUN arbre scellé.

**Vérifiabilité.** Aller-retour md5 de toutes les entrées à chaque déploiement (maj_kit.py, échec = rc 1 NOMMÉ) ; diagnostic indépendant par cartes récursives (divergences nulles, exclusifs nuls de part et d'autre) ; le commit qui porte D130 déclenche le hook étendu — la re-vérification post-commit prouve l'AUTOMATISME. L'OAuth relais expire ~05/11 : l'échec est nommé avec ses parades, jamais silencieux.

## D131 — Un bouton d'attachement PAR PAGE : le doublon de l'accueil (« sur la page de choix de scénario, il y a 2 boutons pour attacher un repo local qui font doublon », retour du terrain 31/10) est supprimé — le bouton NAÎT du choix de scénario, et la note « Fragments hors-ligne » nomme où vivent les cinq originaux

**Le constat.** Le rapport de cérémonie du 31/10 18:18 (boîte noire v2.1) montre le geste d'attachement accompli DEUX fois à 6 minutes d'écart (18:10:16 puis 18:10:35) : l'accueil portait « Attacher le dépôt local… » en DEUX endroits — le panneau de scénario (D117) ET la section « La cérémonie » (D118) — même commande, même garde, double affichage ; le terrain l'a dénoncé. Dans le même rapport, la question des fragments (« la cérémonie m'a produit un fragments-cf2.txt et le système attend 3 fragment-*.cf2 ») : les CINQ originaux vivent sous .keys/gardes-cf2/g1…g5/fragment-N.cf2f (un fichier par garde, dossier caché), la feuille n'est que l'export PAPIER des trois d'entre eux — ni la note de l'onglet coffre ni le LISEZMOI ne nommaient ces emplacements là où la confusion naissait.

**La décision.** (1) UN RENDU PAR PAGE : l'accueil ne porte le bouton d'attachement QUE dans le PANNEAU DE SCÉNARIO — sans scénario choisi, PAS de bouton (D117 : le scénario est AVANT TOUT, le bouton naît du choix) ; la page de cérémonie ne le porte QUE dans son bandeau « Dépôt triade — NON attaché ». Le GESTE est inchangé : _sur_choisir_depot garde la garde D111 (v06/coffre_cf2.py) et la preuve D118 (repo git → rev-parse + origin). (2) LA NOTE FRAGMENTS NOMME LES ORIGINAUX : .keys\gardes-cf2\g1…g5\fragment-N.cf2f, dossier CACHÉ, un fichier par garde — et distingue la FEUILLE (l'empreinte papier des trois fragments g3-g5, à imprimer) des COPIES USB (les fichiers .cf2f eux-mêmes) que le contrôle de relecture relit ; LISEZMOI-coffre-CF2.txt reçoit le même éclaircissement (étape 3), LISEZMOI-ceremonie-GUI.txt suit (son ex-« Choisir le dossier du dépôt… » périmé est corrigé au passage). (3) VERSION v2.2 (VERSION_GUI — l'ère suit la dernière décision GUI) ; la note du MANIFESTE kit (maj_kit.py) est réécrite en même temps (v2.2, et le paragraphe sceau rendu EXACT : le sceau signe v06/I/, pas le code).

**Ce que D131 ne fait PAS.** Aucune preuve, aucune garde, aucune commande ne change : le fil D129, le cahier D128 et le scénario D117 sont intacts — seule la REDONDANCE d'affichage meurt. Le sceau I n'est PAS touché : l'arbre signé v06 couvre v06/I/ (la spécification, 3 fichiers), PAS le code — verifier reste 10 arbres VERTS après le correctif (vérifié AVANT consignation), aucune re-cérémonie n'est appelée par D131. Aucune clé, aucun coffre réel, aucun fragment n'est lu ou écrit : le correctif est d'affichage et de documentation.

**Vérifiabilité.** test_ceremonie_gui.py porte T18 (6 contrôles statiques : accueil zéro rendu et note qui renvoie au panneau ; panneau deux rendus, un par scénario ; cérémonie un rendu ; TROIS rendus au total — un doublon serait régressif ; geste intact ; note fragments) — 178 PASS / 0 ÉCHEC ; la fumée Xvfb scripts/fumee_xvfb_d131.py (8 contrôles sur fenêtre RÉELLE : zéro bouton sans scénario, un seul en dossier local vivant DANS le panneau, un seul en repo git à côté du clonage, survie au re-choix, jamais deux quel que soit le scénario) ; fumée D129 intacte (21 PASS) ; selftest 19/19. Le commit porte le hook D130 : kit + miroir Drive rafraîchis dans le même geste.

## D132 — Le GUI de migration CF2 → CF3 passe en GRILLE : chaque bouton « Parcourir… » vit sur la MÊME ligne que son champ (le retour du terrain : « l'interface n'est pas très claire, problèmes de disposition ; les boutons de recherche de fichiers ne sont pas alignés aux champs concernés »)

**Le constat.** Le terrain (31/10, en pleine cérémonie CF2 → CF3) dénonce la disposition du GUI de migration : les boutons de recherche de fichiers ne sont pas alignés aux champs concernés. La cause est MÉCANIQUE et lisible dans v06/migration_cf3_gui.py v1.0 : chaque champ était packé `fill="x"` PLEINE LARGEUR, puis son bouton « Parcourir… » était packé `side="right"` APRÈS — la cavité restante reléguait les boutons en COLONNE à droite, SOUS les champs : quatre boutons empilés, aucun sur la ligne de son champ (le second champ de phrase, sans étiquette, achevait la confusion). Le geste n'était pas en cause : seulement l'habit.

**La décision.** (1) LA GRILLE PARTOUT DANS LES ONGLETS : chaque ligne de saisie devient un bloc de DEUX lignes de grille — étiquette AU-DESSUS, champ (colonne 0, étirable) et bouton « Parcourir… » (colonne 1) sur la MÊME ligne ; l'aide `_ligne_parcourir` (le pack side="right" fautif) MEURT, absorbée par `_champ(parent, étiquette, valeur, dialogue, titre, ligne)`. (2) LA CLARTÉ QUI MANQUAIT : TOUT champ de chemin porte désormais son bouton (l'onglet VÉRIFIER gagne celui du conteneur CF3, l'onglet DÉTRUIRE ceux des DEUX conteneurs, l'onglet MIGRER celui du conteneur CF3 naissant — dialogue d'enregistrement) ; la confirmation de phrase est ÉTIQUETÉE (« Confirmation de la phrase : » — l'ancien second champ muet) ; les boutons d'acte (MIGRER / VÉRIFIER / DÉTRUIRE) prennent la PLEINE LARGEUR de l'onglet ; un séparateur isole le bloc PHRASE du bloc CHEMINS dans l'onglet MIGRER. (3) VERSION v1.1 (VERSION_GUI), docstring d'en-tête étendue (point 5 : la disposition) ; `self.carnets` est exposé (la fumée sélectionne les onglets).

**Ce que D132 ne fait PAS.** AUCUN acte, AUCUNE garde, AUCUN relais ne change : les arguments passés à coffre_cf3.py (migrer / verifier / detruire-cf2) sont les mêmes OCTET POUR OCTET, la phrase reste par STDIN jamais affichée, la boîte noire et le rapport D113/D122 sont intacts — le correctif est d'HABIT, pas de serrure. Le GUI de cérémonie (ceremonie_gui.py v2.2) et l'autotest CF3 (autotest_cf3_gui.py) ne portent PAS ce défaut (vérifié : aucun champ+bouton packés de la sorte). Le sceau I n'est PAS touché : l'arbre signé couvre v06/I/ (la SPÉCIFICATION), PAS le code — verifier rend 10 arbres VERTS APRÈS le correctif (vérifié AVANT consignation), aucune re-cérémonie n'est appelée.

**Vérifiabilité.** Selftest embarqué : contrôle n° 9 « disposition : champ et bouton “Parcourir…” sur la même ligne de grille (D132) » — preuve structurelle AST (dans `_champ`, le Entry et le Button partagent la MÊME valeur de `row`, dans des colonnes DISTINCTES ; un retour au pack side="right" ferait échouer) — 18 → 19 PASS ; test_migration_cf3_gui.py suit (L : « 19 PASS / 0 ÉCHEC ») — 28 PASS / 0 ÉCHEC ; FUMÉE Xvfb scripts/fumee_xvfb_d132.py (14 contrôles sur fenêtre RÉELLE : trois onglets en grille — pack_slaves vide —, chaque bouton ALIGNÉ à un champ à ±3 px ET à sa droite, bijection bouton→champ, comptes attendus 5/2/2, boutons d'acte pleine largeur ≥500 px, confirmation étiquetée) — 14 PASS / 0 ÉCHEC ; FALSIFIÉ DE L'AUTRE CÔTÉ (scripts/falsifie_d132_v10.py) : le code v1.0 extrait de git HEAD, la MÊME mesure — 4 boutons « Parcourir… », 4 SANS champ aligné : le défaut du terrain est VISIBLE dans l'ancien code et MORT dans le neuf. Le commit porte le hook D130 : kit + miroir Drive rafraîchis dans le même geste.

## D133 — LA PASSATION v0.6.0 : le programme de souveraineté cryptographique devient spécification ; la sentinelle est PAR INVOCATION (la serrure), un coffre neuf naît CF3 ; M5 ouvert ; le Livre du Coffre accompagne (arbitrage du développeur sur sept questions)

**Le constat.** Le plan déclarait la passation MÛRE dès l'écriture des trois composants (« l'arbitrage appartient au développeur ») ; le terrain vient de fournir la preuve qui manquait : la chaîne réelle du coffre a migré CF1 → CF2 → CF3 les 30–31 octobre 2026 (rapport de boîte noire v1.1 du 30/10 20:41 — époque 1, checksum 0cc89a96, verdict à froid VERT deux fois, CF2 laissé intact jusqu'au geste explicite). Dans la même conversation, la question du terrain — « on avait pas décidé de la supprimer, la sentinelle, en migrant en cf3 ? si on impose cf3 dès la création de projet, on n'a pas besoin de sentinelle non ? » — désigne l'endroit de la spécification où la réponse doit vivre noir sur blanc.

**La décision (arbitrage du développeur, sept questions).** (1) Version : **v0.6.0** — passation avec l'axe 1 (D85, TEE) consigné comme exigence, l'infrastructure sans racine de confiance matérielle ne pouvant la satisfaire et le disant. (2) Le coffre reçoit un document complémentaire ENTIEREMENT consacré : le **Livre du Coffre** (nature complète — spec + cérémonies + runbook ; retours terrain en encadrés ; ampleur maximale). (3) Les quatre incontournables y entrent : schéma de la chaîne, empreintes md5, table décisionnelle D75 → D133, gestes de panne. (4) Passation FORMELLE : PROTOCOLE_TRIADE.md, PLAN_MILESTONES.md, PDF formel régénéré par build_pdf.sh (passé à spec_v060), commit + push — le hook D130 porte kit et miroir. (5) Suite : **jalon M5 ouvert** (programme a/b/c : empreintes par build, interception VM, patch du journal en production). (6) Position normative de la sentinelle, consignée au § 12.5 : l'exigence D120 est réalisée **par invocation** — la sentinelle instantanée de CF3 est la serrure, aucun démon à lancer, aucun moteur de plateforme à attendre ; le démon résident CF2 (usurpable par faux heart-beat) est MORT. (7) **Un coffre neuf naît CF3** : `init` direct, époque 1, média du piège dès le premier jour — la chaîne CF1 → CF2 → CF3 est l'histoire du coffre réel, pas un rite.

**Ce que D133 ne fait PAS.** Elle ne touche AUCUNE règle du cœur (hiérarchie inchangée, aucune couche ajoutée à l'exécution), AUCUNE clé, AUCUN coffre réel, AUCUN arbre scellé : les documents vivent dans docs/ et scripts/, hors v06/I/ — le sceau signe la spécification scellée, les sources docs/ seront signées à leur propre version (modèle par-version, v06/I/README.md § 1 ; signer avant passation : REJETÉ/REPORTÉ en correspondance 19.7). Elle ne ferme pas la chaîne du coffre réel : la destruction CF2 reste un geste explicite du maître, après recoupement sur machine froide.

**Vérifiabilité.** Les deux PDF passent la chaîne qualité (pdf_qa PASS : tailles cohérentes, aucune page blanche, polices embarquées, remplissage, marges symétriques ; couvertures validées sans chevauchement ; zéro Overfull ; références croisées résolues ; aucun placeholder). La passation du markdown est ASSERTÉE remplacement par remplacement (scripts/revision_v060_md.py — 45 références renumérotées en ordre décroissant, chaque compte vérifié). Les empreintes md5 des quinze modules v06 sont mesurées au dépôt (commit c504436) et consignées aux annexes ; la divergence honnête du coffre_fort.py du clone terrain (299fd124… vs 8c79263b…) est CONSIGNÉE, à recouper au prochain git pull. sceau_I.py verifier est exécuté AVANT consignation : 10 arbres VERTS attendus (l'état D126 intact). Le commit porte le hook D130 : kit + miroir Drive portent la passation dans le même geste.


## D134 — EMPREINTES PAR BUILD ACTIVES (M5-a) : chaque build consigne LUI-MÊME l'empreinte de son artefact au tableau de bord et au journal de travail ; la comparaison inter-build devient un contrôle automatique et toute divergence un REFUS NOMMÉ — le registre des dix PDF livrés naît rattrapé, la chaîne du livre devient buildable (merge_cover.py réparé) et reproduit l'artefact OCTET POUR OCTET

**Le constat.** Le critère de sortie du chantier (a) du jalon M5 exige que « tout artefact livré porte son empreinte CONSIGNÉE par le build qui l'a produit », or le stamp existant (.pdf_build.stamp) est l'empreinte des SOURCES, pas de l'ARTEFACT : un PDF pouvait être échangé, vieillir ou diverger sans qu'aucun contrôle ne le nomme. À l'inverse, le registre rétrospectif existait déjà (ANNEXE A mesure les 15 modules à c504436) mais restait un geste manuel de passation. En ouvrant le chantier, la réparation de la chaîne du livre révèle une faute latente : scripts/livre_coffre/merge_cover.py, tel que consigné à 7c9a09c, avait PERDU son bloc de constantes (HERE/COVER/BODY/OUT) — le script n'était pas exécutable ; la fusion de la passation avait tourné sur une version de travail non consignée.

**La décision.** (1) `scripts/empreintes_build.py` (stdlib seule) devient le moteur du registre : `consigner` — appelé PAR LE BUILD juste après publication — pose sha256 + md5 + taille de l'ARTEFACT dans le TABLEAU DE BORD (docs/TABLEAU_BORD.md, GÉNÉRÉ intégralement à chaque consignation, jamais édité à la main) et une ligne dans le JOURNAL DE TRAVAIL (sous le marqueur `m5a:journal-des-builds`, la plus récente en tête ; les entrées numérotées s'insèrent toujours AVANT le marqueur). (2) `verifier` est le contrôle automatique : DICTIONNAIRE DES REFUS NOMMÉS — ARTEFACT-ABSENT (consigné disparu du disque), EMPREINTE-DIVERGENTE (l'octet sur disque ≠ dernière consignation : modifié hors build), ARTEFACT-DELIVRÉ-NON-CONSIGNÉ (un PDF sous docs/ hors registre), BUILD-NON-DÉTERMINISTE (deux consignations du même stamp de sources portent des sha256 différents), COPIE-DIVERGENTE (la copie de livraison download/ ≠ dépôt), REGISTRE-ILLISIBLE (ligne non conforme). (3) Les DEUX chaînes PDF portent l'étape : build_pdf.sh 5bis et le NOUVEAU build_livre.sh (miroir du premier : stamp .livre_build.stamp, re-capture Playwright du schéma seulement si le HTML est plus récent que le PNG, pdf_qa, publication, consignation). (4) `modules` mesure en direct les 15 md5 d'ANNEXE A contre les blobs git HEAD : le recoupement du terrain (« mon clone diverge-t-il du dépôt ? ») devient UNE COMMANDE, l'écart un verdict nommé — c'est la réponse outillée à l'étape (4) de l'Entrée 120. (5) Le registre naît RATTRAPÉ : les dix PDF livrés (huit archives gelées + spécification v0.6.0 avec son VRAI stamp + livre) entrent au tableau avant tout nouveau build ; le rattrapage du livre porte honnêtement le stamp « — » (la chaîne consignée était brisée), et le rebuild qui suit immédiatement lui donne son stamp réel.

**Ce que D134 ne fait PAS.** Elle ne touche AUCUNE clé, AUCUN coffre réel, AUCUN fragment, AUCUN arbre scellé (les scripts vivent dans scripts/, les documents dans docs/, hors v06/I/) ; elle ne modifie AUCUN module d'ANNEXE A (verifier modules : 15 VERT constatés) ; elle n'impose pas la signature des artifacts (le modèle par-version demeure, correspondance 19.7) ; elle ne bloque JAMAIS un commit sur un refus (le contrôle rend son verdict, l'agent consigne — la même discipline que le coffre : le refus nommé d'abord, la décision ensuite) ; elle ne prétend pas au build octet-déterministe des INTERMÉDIAIRES (cover.pdf/main.pdf seuls changent, par dates embarquées que la fusion rejette — l'ARTEFACT final, lui, s'est révélé reproduit octet pour octet).

**Vérifiabilité.** La falsifiabilité est un cahier de SEIZE contrôles (scripts/test_empreintes_build.py, bac à sable temporaire, dépôt réel déclaré intact par le contrôle 0) : mesure indépendante par hashlib, lignes exactes au tableau et au journal, idempotence (même octet + même stamp + même build → aucune entrée), auto-création du marqueur, état sain VERT — et CHAQUE refus prouvé vivant : octet tampéré après consignation → EMPREINTE-DIVERGENTE ; artefact supprimé → ARTEFACT-ABSENT ; PDF fantôme livré → ARTEFACT-DELIVRÉ-NON-CONSIGNÉ ; même stamp deux sha → BUILD-NON-DÉTERMINISTE ; copie de livraison altérée → COPIE-DIVERGENTE ; registre corrompu → REGISTRE-ILLISIBLE ; module divergent et module absent → MODULE-DIVERGENT. Constat de terrain du chantier : le rebuild du livre (chaîne réparée) REPRODUIT l'artefact de la passation OCTET POUR OCTET (sha256 d36bff0f… == n°10 == n°11, md5 000e54fc… — le registre en garde les deux lignes, rattrapage puis build) ; la présente décision modifie DECISIONS.md et PLAN_MILESTONES.md, sources du PDF formel : build_pdf.sh reconstruit la spécification dans le même geste et son empreinte est consignée par le build lui-même — le verdict final du verifier et les pages comptées vivent à l'Entrée 122 du journal. sceau_I.py verifier exécuté AVANT consignation : 10 arbres VERTS CODE 0 attendus.


## D135 — LE COFFRE FORT DEVIENT PROJET FILS : fondation séparée (dépôt git, dossier Drive, plan des jalons, instructions de reprise), développement DIFFÉRÉ au bouclage de TRIADE — l'analyse fondatrice du développeur cite quatre domaines (journalisme, finance, défense, héritage)

**Le constat.** Le coffre a dépassé son rôle de composant : la migration réelle CF1 → CF2 → CF3 (30-31/10, époque 1, checksum 0cc89a96, verdict VERT à froid deux fois) a démontré une mécanique qui n'a plus rien de spécifique à TRIADE. Le développeur tranche le 31/10 : « je pense qu'il faut que le coffre fort fasse l'objet d'un projet à part entière car il peut avoir d'autres applications » — et nomme les quatre : journalisme d'investigation et lanceurs d'alerte (l'archétype du *Dead Man's Switch* parfait : aucune saisie informatique seule ne déchiffre sans la complicité physique et consciente du gardien) ; finance de haute sécurité (cold storage des clés maîtresses — le piège d'époque doit être physiquement branché pour chaque transaction ou rotation) ; défense et infrastructures critiques (quorum Shamir 3/5 et présence physique, traçabilité inviolable de la carte papier) ; héritage numérique et succession (la transmission post-mortem où les héritiers assemblent physiquement les fragments). Il demande la fondation immédiate (« son propre dossier drive, repo git, plan milestone, instructions de reprise ») et le développement différé (« quand le projet Triade sera bouclé »).

**La décision.** (1) LE DÉPÔT github.com/alexisfrlopez-debug/coffre-fort (privé, miroir de la visibilité du père) naît avec QUATRE documents et RIEN d'autre : README.md (charte — vision citée intégralement, héritage mobilisable comme FAITS, frontières), docs/PLAN_MILESTONES.md (jalons M0-M6 du fils : acte fondateur, détachement, profils d'application, commutateur d'homme mort, succession post-mortem, durcissement par domaine, passation v1.0 — PROPOSITION fondatrice, l'arbitrage d'ouverture appartient au développeur), REPRISE_PROJET.md (instructions de reprise auto-suffisantes : condition d'ouverture, les dix minutes, conventions héritées non négociables), docs/JOURNAL_TRAVAIL.md (Entrée 0 : la fondation, citant l'analyse fondatrice). Commits 8f52851 puis 67757dc, poussés sur GitHub (main == origin/main). (2) LE DOSSIER DRIVE « Coffre-Fort », FRÈRE du dossier « Triade » (même parent) : miroir git + bundle + REPRISE_PROJET.md à sa racine, synchronisés par SON PROPRE scripts/drive_sync.py et SON PROPRE hook post-commit — la discipline D12/D122 du père, NATIVE au fils dès son premier commit (le hook du commit 67757dc a porté la première synchro, rc=0 ; re-run idempotent : 8 inchangés, 0 erreur). (3) LE SIGNAL D'OUVERTURE du chantier M0 est un MESSAGE DU DÉVELOPPEUR — jamais une inférence ; aucun code n'entrera au dépôt du fils avant lui. (4) La fondation est consignée des DEUX côtés : Entrée 0 du journal du fils, D135 et Entrée 123 du père.

**Ce que D135 ne fait PAS.** Aucun fichier de code TRIADE n'est forké (le dépôt du fils ne contient que des documents) ; le coffre RÉEL, les clés, les fragments, le sceau I, les arbres scellés : RIEN n'est touché ; le nom « Coffre-Fort » est un nom de travail (arbitrage M0 du fils) ; la licence du fils n'est pas choisie (arbitrage M0 ; le père est BSL 1.1) ; le père ne ralentit pas — le jalon M5 continue dans le même geste (D136 suit).

**Vérifiabilité.** Le dépôt existe et est poussé (commits 8f52851/67757dc sur origin/main) ; le dossier Drive « Coffre-Fort » existe et porte miroir + bundle + REPRISE (drive_sync du fils : bilan idempotent 8 inchangés, 0 erreur) ; l'Entrée 0 du journal du fils consigne la fondation ; le présent commit du père déclenche le hook D130 (kit + miroir). sceau_I.py verifier exécuté AVANT consignation : 10 arbres VERTS CODE 0 attendus.

## D136 — M5 (b) OUVERT : L'AUTORITÉ DE TEST LOCALE LIVRÉE ET PROUVÉE (treize contrôles, juge indépendant curl), LE KIT VM ÉTAPE 1 LIVRÉ AU TERRAIN (le critère M4 rejoué en VM isolée au réseau coupé — sans navigateur encore), ET LE FLUX NAVIGATEUR ARBITRÉ : le RELEVEMENT http→https AMONT (révisions http-08:R3 / http-10:R3 / http-12:R2 écrites-avant-code) — le MITM/CONNECT REJETÉ

**Le constat.** Le critère (b) exige « un flux navigateur intercepté de bout en bout dans la VM ». Or le constat terrain.17 (D96) tient toujours : aucun client standard ne parle la forme absolue https:// — un navigateur sur https:// parle CONNECT au mandataire puis chiffre lui-même (octets opaques pour le proxy, et le protocole scellé n'a AUCUN TLS côté serveur : InitializeSecurityContext seulement, jamais AcceptSecurityContext) ; sur http://, il parle la forme absolue http:// — le chemin M3 SCELLÉ et prouvé terrain (T2, six verts consécutifs). Par ailleurs « l'autorité de test locale » n'existait pas : les runs 17 jugeaient contre example.com et self-signed.badssl.com — de vrais serveurs, donc du RÉSEAU, donc aucune isolation possible.

**La décision.** (1) L'AUTORITÉ DE TEST LOCALE (m5/autorite/) : origine HTTPS en stdlib pure, QUATRE modes de certificat (valide signée par la racine de test / autonome auto-signée — le miroir local de badssl / autre-hôte à SAN mensonger / expirée), fixtures générées au LABORATOIRE (regenerer_fixtures.sh, OpenSSL ≥ 3.5, quatre chaînes vérifiées en sortie, empreintes consignées — les clés sont des clés de TEST jetables qui ne signent que autorite.test / autre.test), REFUS NOMMÉS (MODE-INCONNU, FIXTURE-ABSENTE au fichier coupable près, FIXTURE-ILLISIBLE, JOURNAL-INDICIBLE — D99 : le journal de preuve est exigé, PORT-INDISPONIBLE), journal SUR LE DISQUE (la poignée refusée est NOMMÉE : l'échec du tunnel visible côté autorité), ARRÊT PROPRE (--arret-apres / --arret-apres-secondes ; la poignée refusée ne compte PAS — un tunnel qui échoue n'est pas un service rendu), PAGE STABLE (aucune date embarquée : le témoin recoupe octet pour octet ; l'en-tête Date vit sa vie — il EST une preuve de run, modèle 17-H), fermeture TLS civilisée (close_notify borné — le tunnel M4 distingue la fin de contexte de la rupture). (2) LA PREUVE LABORATOIRE : test_autorite.py — TREIZE contrôles, 13 PASS / 0 ÉCHEC : chaque mode tient sa promesse devant un client TLS exigeant, chaque refus nommé est VIVANT (prouvé par le geste qui le déclenche), les arrêts propres sont constatés (après UNE requête et par délai), et CURL — le client M3 du terrain — juge en croisé : 200 + marqueur sur valide, code 60 (certificat) sur autonome. (3) LE KIT VM ÉTAPE 1 (m5/vm/) : scenario-m5b.wsb (Windows Sandbox, RÉSEAU COUPÉ, kit monté en lecture seule + dossier preuves en écriture), scenario-m5b.ps1 (hosts, racine de test au magasin, empreintes consignées, RUN A certificat VALIDE → 200 + marqueur + « tunnel chiffre etabli », RUN B certificat AUTO-SIGNÉ → la 502 « Certificat rejete » 34 octets EXACTS + « certificat rejete » au journal proxy + poignée refusée au journal autorité — LES DEUX RUNS DANS LE MÊME SCÉNARIO, « quit » au proxy → code 0, TÉMOIN SUR LE DISQUE qui SURVIT à la destruction de la VM — leçon D99), client-m5b.ps1 (l'héritier direct de terrain_m4.ps1), LISEZMOI-terrain-m5b.txt (préparation hôte en dix minutes, python EMBARQUÉ — le bac à sable n'a pas de Python et son réseau est coupé, mode dégradé NOMMÉ avec nettoyage, risques consignés : scripts écrits sans interpréteur PowerShell au laboratoire, comportement de révocation Schannel hors-ligne). (4) L'ARBITRAGE DU FLUX NAVIGATEUR : le RELEVEMENT http→https AMONT est RETENU — le navigateur parle http:// absolu au mandataire, le mandataire RE-CHIFFRE vers l'origine par le tunnel M4 TEL QUEL (interception : le clair du navigateur ; re-chiffrement : le tunnel) ; le MITM/CONNECT est REJETÉ — il exigerait un domaine TLS serveur entier pour un résultat que le relevement atteint avec l'existant prouvé. L'intention ÉCRITE-AVANT-CODE vit dans m5/I/README.md : http-08:R3 (le verdict « cible à relever », SI ET SEULEMENT SI la politique est armée — sans elle, R2 octet pour octet, le T2 scellé reste vert), http-10:R3 (le routage du relevement par LE MÊME chemin Q2' + LA LIGNE DE FLUX y naît — méthode, hôte, verdict, octets clairs, ZÉRO secret, charte § 3), http-12:R2 (la politique de démarrage `--relever-https` ; tout argument inconnu est un REFUS NOMMÉ au démarrage — la graine de « l'interface en ligne de commande » du jalon M5).

**Ce que D136 ne fait PAS.** Le proxy 0.5.0 scellé est INTACT (sha256 b9264e0b…, 28 160 o) : aucune notation n'a bougé — les révisions R3 sont de l'INTENTION, la notation suivra (m5/layout.py, oracle à scénarios, carte, conformité — le modèle D104 entier) ; le sceau I n'est pas touché (tout vit dans m5/ et docs/, hors v06/I/) ; l'étape 1 n'est PAS le critère (b) complet — le navigateur manque, et le kit ne prête pas le contraire (« ce que l'étape 1 n'est pas encore » dit le LISEZMOI) ; aucune vraie clé ne voyage (fixtures de test jetables, empreintes publiques).

**Vérifiabilité.** La suite 13 PASS / 0 ÉCHEC (constaté au dépôt, journal de l'Entrée 124) ; regenerer_fixtures.sh juge ses quatre chaînes à la sortie (valide/valide/rejetée-expirée/rejetée-auto-signée + hôtes croisés) ; les .ps1 sont en CRLF (conversion assertive, vérifiée octet par octet) ; le kit sera jugé par LE TERRAIN — le témoin-m5b.txt attendu EST la preuve, modèle terrain.17 (les refus nommés du scénario désignent eux-mêmes le coupable) ; sceau_I.py verifier exécuté AVANT consignation : 10 arbres VERTS CODE 0 attendus ; le présent commit déclenche le hook D130 (kit + miroir portent le chantier dans le même geste).

## D137 — LE NIVEAU DU COFFRE NEUF DEVIENT L'ARBITRAGE DU DÉVELOPPEUR (CF1/CF2/CF3 à la création) : la règle D133-(7) « un coffre neuf naît CF3 » est EXPLICITEMENT INVALIDÉE et remplacée — imposer CF3 par défaut serait trop contraignant selon le projet (spécification v0.6.1, § 12.5 réécrit ; Livre du Coffre v1.1)

**La demande du développeur (31/10/2026, consignée fidèlement).** « Concernant Triade, après réflexion, je pense qu'il faut laisser le choix du niveau de sécurité (cf1 - cf2 - cf3) à l'appréciation du développeur lors de la création de son projet de développement, car imposer cf3 par défaut risque d'être trop contraignant selon le projet. »

**Le constat qui l'étaye.** CF3 est la génération la plus forte ET la plus exigeante : média du piège à produire dès le premier jour, cycle en deux actes à CHAQUE session, sachet physique + carte papier à tenir. Pour un prototype, un projet jetable ou des secrets reproductibles, l'exigence dépasse la menace réelle — la fonction objectif ordonne bien Sécurité avant tout, mais le DANGER couvert doit exister : forcer la garde maximale contre une menace absente est une contrainte sans bénéfice, et une contrainte inutile finit contournée ou évitée (le risque réel : le développeur qui n'ose pas créer le coffre, ou le tient mal). La mécanique des trois naissances existait déjà dans les outils — il manquait le DROIT de l'exercer.

**La règle nouvelle (§ 12.5 v0.6.1).** Le niveau de sécurité d'un coffre neuf — CF1, CF2 ou CF3 — est choisi par le développeur lors de la création de son projet de développement. LES TROIS NAISSANCES : CF1 par `coffre_fort.py init` ; CF2 par `init` CF1 puis cérémonie `coffre_cf2.py migrer` (l'`init` direct de CF2 DEMEURE un outil de laboratoire — la spécification scellée `v06/I/CF2/README.md` § 12 fait foi, sa promotion en cérémonie réelle exigerait la clé hors-ligne : REJETÉ pour cette révision) ; CF3 par `coffre_cf3.py init` (époque 1). LE GUIDE (recommandation, pas contrainte) : CF1 — menace vol au repos seule, simplicité de relève (prototype, projet jetable, secrets reproductibles) ; CF2 — garde partagée ou devant survivre au maître (quorum) ; CF3 — secrets maîtresses sous menace d'expropriation. La chaîne de migration CF1 → CF2 → CF3 DEMEURE disponible à tout moment — les besoins grandissent, le coffre monte ; la descente de niveau n'existe pas (`bruler` reste la fin de vie). Le niveau choisi se consigne AU JOURNAL DES DÉCISIONS DU PROJET avec sa raison (un arbitrage muet serait un contrat non écrit, § 3). Obligations par niveau : CF1 — garde durable de la phrase (D81) ; CF2 — T copies hors-ligne + liste blanche ; CF3 — média du piège + discipline du sachet (§ 13).

**Rejeté.** Imposer CF1 par défaut en guise de souplesse (remplacer une imposition par une autre ne rend pas la décision au développeur) ; un niveau mutable sans cérémonie (le niveau change par MIGRATION uniquement — acte explicite, fail-closed, l'anti-retour d'époque et le verrou croisé demeurent) ; promouvoir l'`init` CF2 de laboratoire en cérémonie réelle dans cette révision (la spécification scellée fait foi ; la naissance CF2 est prouvée par `init` CF1 + `migrer` ; l'arbitrage est consigné si le besoin naît) ; toucher au code des trois outils (aucun octet — les trois actes de création existent et sont prouvés).

**La passation documentaire.** `docs/PROTOCOLE_TRIADE.md` → v0.6.1 (`scripts/revision_v061_md.py`, miroir de revision_v060_md.py — chaque remplacement ASSERTÉ : titre, bloc d'en-tête, § 1.7 mis au passé avec renvoi, § 1.8 « Ce que change la v0.6.1 » NOUVEAU, § 12.5 RÉÉCRIT [titre compris : « Le niveau du coffre neuf — un arbitrage du développeur (D137) »], § 19.8 « Correspondance v0.6.0 → v0.6.1 » NOUVEAU + rejets, journal des versions + 1 ligne, paragraphe de clôture). La chaîne PDF NAÎT spec_v060 → spec_v061 (main.tex/fancyhead/pdftitle v0.6.1 ; sec-a § 1.7 ajusté + § 1.8 ; sec-cf § 12.5 + TABLEAU des trois naissances + légende de la chaîne ; sec-d correspondence v0.6.0 → v0.6.1 + D137 au journal narratif + annexe décisionnelle D75–D137 + ligne D137 ; couverture Template 03 v0.6.1 — sous-titre ajusté pour tenir l'écart subtitle/authors, 16,8 px mesurés sous Playwright) ; `build_pdf.sh` pointé sur spec_v061 (FINAL_PDF v0.6.1). Le schéma de la chaîne est RE-CAPTURÉ (`chaine_cf.html` : la note « un coffre neuf naît CF3 » devient « le niveau d'un coffre neuf est arbitré par le développeur (D137) », Playwright @2×, PNG porté aux DEUX chaînes vivantes — spec_v061 et livre_coffre ; l'archive spec_v060 reste INTACTE). **ERRATUM consigné** : `\begin{table}tbp]` — crochet ouvrant manquant, spec_v060/sec-d.tex:377 — laissait l'octet parasite « tbp] » PAGE 31 du PDF v0.6.0 livré (nommé par pdfplumber) ; réparé dans spec_v061 (`[htbp]`) — l'archive v0.6.0 reste ce qu'elle est, la faute est morte dans la chaîne vivante. Le **Livre du Coffre passe à v1.1** : avant-propos (complément de la v0.6.1), légende du schéma, runbook « Pour un coffre neuf » → l'arbitrage et les trois naissances, table décisionnelle + D137, réponse FAQ alignée (la QUESTION reste verbatim — elle fut réellement posée ; la réponse nomme la révision), couverture v1.1, `build_livre.sh` → v1.1. PLAN_MILESTONES (phrase de naissance révisée), README (pointeurs v0.6.1/v1.1, cahier V1–V15), REPRISE_PROJET (bloc DERNIÈRES ÉVOLUTIONS). Le projet fils coffre-fort reçoit la note d'alignement (son concept de PROFIL — README § 3.2 — est le prolongement naturel de l'arbitrage ; commit propre à son dépôt).

**Frontières.** AUCUN code d'outil touché (`coffre_fort.py`, `v06/coffre_cf2.py`, `v06/coffre_cf3.py` inchangés — l'arbitrage existait en actes, le droit manquait) ; le coffre réel du développeur RESTE CF3 (aucune migration, aucune clé, aucun fragment, aucun conteneur touchés) ; sceau I vérifié AVANT consignation : 10 arbres VERTS CODE 0, cle deposee reelle (les révisions vivent dans docs/ et scripts/, hors v06/I/) ; le proxy 0.5.0 scellé INTACT (sha256 b9264e0b…) ; aucune notation touchée ; les archives v0.6.0 et Livre v1.0 restent INTACTES dans docs/.

**Vérifiabilité.** revision_v061_md.py : huit remplacements/insertions ASSERTÉS, tous passés ; sceau verifier 10/10 VERTS (constaté avant consignation) ; builds préliminaires : spécification v0.6.1 39 pages (pdf_qa PASS — 11 advisories typographiques hérités, non bloquants, classe consignée depuis D133) et Livre v1.1 26 pages (pdf_qa PASS, mêmes advisories) ; attendus au build final : verify_spec.py (spec_v061) cahier V1–V15 TOUT PASSÉ, empreintes CONSIGNÉES PAR LE BUILD (D134) au tableau de bord et au journal, reproductibilité des archives intacte.

## D138 — LA LECTURE VIRTUALISÉE EST AVEUGLE (quatrième instance consignée) : un fichier présent sur le disque hôte peut être vu VIDE depuis la VM — le verdict se rend sur les PIÈCES HOST, le rc du producteur fait foi, la vue in-VM reste un diagnostic (jamais un verdict)

**Le fait (run v6, 03/11).** Le scénario v6 a relu `page-d2b.txt` DEPUIS la VM : la pièce portait le marqueur complet sur le disque hôte (T2b rc=0, 200 OK, 279 o) et la lecture in-VM l'a vue vide — l'étiquette produite « ECHEC … rc=0 » était auto-contradictoire et a nommé S2 À TORT ; le labo a renversé sur pièces host (T2b seul PASS → S3). C'est la QUATRIÈME instance du mécanisme : v2/v3 (la ligne « en ecoute » sur le disque à +1 s, vue 0 octet), v6 (page-d2b), v6 (T2b). **Le complément d'arrêt.** La capture ExitCode est aveugle par ailleurs : AUTORITE-B a quitté PROPREMENT (« arret propre — motif=delai » dans sa pièce) alors que le rc capturé restait vide ; AUTORITE-A lancée avec `--arret-apres 1` n'a jamais arrêté (0 requête servie → le compte n'atteint pas 1 → WaitForExit(30000) → Kill), même mécanisme de capture. **La règle v7.** Le rc du PRODUCTEUR fait foi (les lectures T2a/T2b/T3 passent au rc) ; le marquage des pièces se fait au labo sur les pièces host ; la vue in-VM est un diagnostic additive (jamais une entrée d'échec).

## D139 — LE FICHIER hosts EST IGNORÉ PAR LA RÉSOLUTION DANS LA VM (hosts relu présent + flushdns, « Hôte inconnu » quand même) : le contournement IP LITTÉRALE tient et demeure ; la piste du service Dnscache (Client DNS) est nommée et instrumentée (T6 additif v7)

**Le fait (deuxième exécution).** `hosts-lu.txt` prouve le fichier posé ET relu ; `ipconfig /flushdns` exécuté ; l'appel `GetHostAddresses('autorite.test')` rend néanmoins « Hôte inconnu ». La résolution du nom dans la Sandbox ignore le fichier hosts, mécanisme inconnu à ce stade. **Le contournement (inchangé).** L'origine IP littérale `https://127.0.0.1/` + les fixtures v5 à SAN iPAddress:127.0.0.1 suppriment TOUTE résolution amont — le chemin décisif ne dépend pas de D139. **L'instrumentation (v7, T6).** `Get-Service Dnscache` + `ipconfig /all` consignés aux preuves (`dnscache.txt`, `ipconfig-vm.txt`) : si Dnscache est arrêté/défaillant dans la Sandbox, hosts n'est consulté par PERSONNE — le mécanisme sera nommé sur pièces. Diagnostics ADDITIFS : rien n'entre dans les échecs ni les réserves.

## D140 — RÉSOLU (branche S3 — la révocation hors ligne) : la poignée du proxy 0.5.0 appelle AcquireCredentialsHandleW avec pAuthData = NULL (credentials Schannel PAR DÉFAUT, contrôle de révocation inclus) ; hors ligne l'état de révocation est INCONNU → la poignée avorte sans alerte AVANT toute classification → 502 générique héritée, JAMAIS « certificat rejete » ; la correction 0.5.1 retire le contrôle (SCH_CREDENTIALS explicite, dwFlags = 0)

**La matrice qui tranche (run v6, host, producteurs fermés).** T2a (curl strict par IP 4443) : rc=60 `CERT_TRUST_REVOCATION_STATUS_UNKNOWN` — sans réseau, CertGetCertificateChain ne peut pas établir la révocation. T2b (+ `--ssl-no-revoke`) : **rc=0, 200 OK, marqueur `TRIADE-M5B-PAGE-200` complet** — la chaîne est validée dès que la révocation est retirée (hRootStore = NULL est le magasin machine, prouvé). T3 (par nom, `--resolve`) : même rc=60 → S1 (nom/hôte) ÉLIMINÉ. T5 (certificat autonome, port 4444) : rc=60 `CERT_TRUST_IS_UNTRUSTED_ROOT` → S2 ÉLIMINÉ — le juge DISCRIMINE les défauts ; l'ordre est prouvé : la confiance échoue et SE SIGNALE dès que la révocation n'est plus le bloqueur. **Le mécanisme nommé.** pAuthData = NULL (arg 5, [rsp+0x20] — erratum E1 : le `xor r9d,r9d` @0x664E est pvLogonID) → credentials par défaut → contrôle de révocation inclus → hors ligne l'abort survient à mi-poignée SANS alerte TLS (SSLEOFError vu par l'autorité) → l'erreur (0x80092013, absente de la table tls-02) tombe dans le verdict 6 générique → 502 « Passerelle inaccessible » 40 o héritée M3, sha256 4eac2836… identique v4/v5/v6. **La correction (jalon 0.5.1).** tls-05:R2 — SCH_CREDENTIALS explicite sur la pile (dwVersion = 5 [E3 : schannel.h], structure 0x48 o tout nul sauf dwVersion, dwFlags = 0 : AUCUN bit de révocation — l'équivalent --ssl-no-revoke ; trame 0x58 → 0x98 [E2 : alignement]) ; traducteur tls-02, réponse 502-cert 34 o, critères, fixtures, ports — INCHANGÉS. Pré-validation labo : harnais 22 + 53 + 69 PASS, oracle 560 cas / 0 écart, checklist guide §6 TOUT PASSÉ, build unique scellé par la cérémonie D87 (10 arbres verts, clé réelle). Le run v7 (VM isolée) EST le test de validation.

## D141 — RÈGLE PERMANENTE DE NOMMAGE ET D'ARCHIVAGE DES BUNDLES (demande du développeur, consignée fidèlement) : le numéro de version AU NOM du bundle, les anciennes versions ARCHIVÉES (jamais supprimées, jamais écrasées) à chaque livraison nouvelle — la racine de TRIADE-sauvegarde-git ne porte que la version courante

**La demande du développeur (03/11/2026, consignée fidèlement).** « règle permanente : ajoute le numéro de version au nom du bundle, et archive les anciennes versions quand une nouvelle est livrée ». **La règle.** Tout bundle d'historique git livré au coffre porte le numéro de jalon AU NOM (`triade-history-<jalon-proxy>.bundle` — ex. `triade-history-051.bundle` pour 0.5.1) ; à chaque livraison d'un bundle nouveau, les bundles antérieurs sont ARCHIVÉS dans le sous-dossier `archives-bundles` du dossier TRIADE-sauvegarde-git — jamais supprimés, jamais écrasés ; la racine ne porte que la version courante. **L'application immédiate.** `triade-history-051.bundle` (jalon 0.5.1, HEAD da68021) = courant à la racine ; `triade-history-050-f62711b.bundle` (état f62711b/D137, arbre m4 0.5.0) déposé dans `archives-bundles` — intégrité prouvée AVANT dépôt (md5 aab04f69… == coffre == copie labo). **La borne constatée (honnêteté).** L'original `triade-history.bundle` appartient au compte du développeur : le jeton relais ne peut ni le renommer ni le déplacer (HTTP 403 — lecture seule) ; il reste INTACT à la racine, son retrait éventuel est le geste du développeur ; l'archivage versionné est la copie déposée. **La portée.** Les bundles du dossier TRIADE-sauvegarde-git ; le dossier « test » demeure une file de livraison (l'historique vit dans les pièces de preuve — inchangé) ; la mécanique vit dans les scripts du labo (`archiver_bundles_anciens.py`, `miroir_maj_051.py`), hors arbres scellés — aucune clé, aucun arbre, aucun artefact touchés.


## D142 — L'INVITE DU PAREFEU N'EST PAS DÉCLENCHÉE PAR UN TRAFIC RÉSEAU : elle l'est par la MISE EN ÉCOUTE (bind) — le proxy scellé fait bind(0.0.0.0:25000) ; la boucle locale 127.0.0.1 est EXEMPTE des règles du parefeu ; le mécanisme « one-shot bloqué, jamais rejoué » est RÉEL au niveau connexion mais ne s'applique pas au M5-b (signature attendue rc=7/28, 10060/10061 — absente de toutes les pièces)

**La question de l'opérateur (03/11/2026, consignée fidèlement).** « concernant l'invite du parefeu, pourquoi elle apparait alors ? elle n'est pas déclenchée par un traffic reseau ? parce que si elle est déclenchée par un trafic ponctuel one shot et elle le bloque, il ne sera pas rejoué malgré une autorisation et ça peut mener à un echec ». **Le mécanisme nommé (sur le scellé du run).** L'invite « Le Pare-feu Windows Defender a bloqué certaines fonctionnalités de cette application » est déclenchée par la PREMIÈRE MISE EN ÉCOUTE d'un exécutable sans règle existante sur une adresse non boucle locale (notification d'écoute, `netsh advfirewall … inboundusernotification`) — par le bind, pas par un paquet. Sur le binaire EXACT du run v7 (proxy 0.5.1, sha256 fb41697ddde265ac… == temoin, extrait de m5b-kit-v7.zip) : `mov dword [rsp+0x20], 0xA8610002` (AF_INET + htons(25000)) + `mov dword [rsp+0x24], 0x00000000` (INADDR_ANY = 0.0.0.0) puis socket(2,1,6) → bind(fd, 0x10) → listen(fd, 8) — l'écoute porte sur TOUTES interfaces : dès cet appel, AVANT tout paquet, l'invite sort. PREUVE PAR L'ABSENCE : la VM n'a AUCUNE interface réseau (`ipconfig-vm.txt` — ipconfig sans une seule carte, Networking=Disable du .wsb) et l'invite apparaît quand même. Les autorités écoutent strictement 127.0.0.1 (journaux : « adresse=127.0.0.1 port=443 ») — une écoute boucle locale ne provoque pas l'invite ; SEUL le proxy (0.0.0.0) invite. **La portée du mécanisme one-shot (le risque décrit est réel — ailleurs).** Sans règle, le SYN entrant réseau est jeté silencieusement (pas de RST) ; un client one-shot timeout et n'est PAS rejoué ; autoriser après coup crée la règle mais ne rejoue rien. SIGNATURE ATTENDUE : échec au niveau CONNEXION — curl rc=7 « Failed to connect », rc=28 timeout, Winsock 10060/10061. Elle ne s'applique PAS au M5-b, pour trois faits sur pièces : (a) tout le trafic du run est 127.0.0.1→127.0.0.1 (sondes ; « requete servie — GET / depuis 127.0.0.1:49674 » ; curl « Trying 127.0.0.1:4443/4444 ») et le parefeu Windows n'applique PAS ses règles au trafic boucle locale — même « Annuler » sur l'invite ne bloque pas localhost↔localhost ; (b) les sondes post-démarrage PASS immédiatement (03:36:11 « connect 127.0.0.1:443 reussi », 03:36:12 « connect 127.0.0.1:25000 reussi », 03:36:19) — les écoutes étaient joignables sans aucune autorisation ; (c) TOUTE la matrice curl échoue au niveau TLS, pas connexion — un rc=60 PROUVE que le TCP s'est connecté et que le handshake a eu lieu (rc=60 ×3, rc=0 ×1) ; AUCUN rc=7/28/10060 dans aucune pièce. **La règle.** L'invite se consigne comme CONDITION DE RUN observée, sans effet sur le verdict (comme le WiFi public→privé) ; si un jour un échec porte la signature connexion (rc=7/28, 10060/10061), le diagnostic parefeu est NAMMÉ D'AVANCE (D142) et se rendra sur pièces ; l'éradication est COSMÉTIQUE et additive au scénario (pré-règle `netsh advfirewall firewall add rule dir=in action=allow program=C:\kit\proxy.exe`, ou `netsh advfirewall set allprofiles settings inboundusernotification disable` en tête de scénario) — le scellé D104/D87 n'est PAS retouché pour une cosmétique. **Frontières.** Aucun arbre scellé, aucun artefact, aucune clé touchés ; la preuve vit dans le désassemblage du binaire livré (capstone) et les pièces du run (`VERDICT-run-v7-parefeu-bind.txt` au labo et au coffre).


## D143 — ARCHIVAGE DE FIN DE RUN : tout ce qui n'est plus utile aux runs suivants est ARCHIVÉ dans /test, jamais jeté — la corbeille n'est pas un lieu d'archivage ; la règle est RÉTROACTIVE : la corbeille a été vérifiée et tout le contenu TRIADE jeté avant elle est restauré dans l'archive

**La demande de l'opérateur (03/11/2026, consignée fidèlement).** « archive tout ce qui n'est plus utile pour les runs suivant dans le dossier /test du drive quand un run est terminé (nouvelle règle), et vérifie la corbeille si j'ai pas jeté des trucs où l'archivage est recommandé. »

**La règle.** À la fin d'un run (verdict rendu) : (1) le dossier coffre `preuves-m5b` est DÉPLACÉ dans `/test/archives-preuves/preuves-run-<v>/` avec le verdict du run ; un `preuves-m5b` VIERGE (LISEZMOI-preuves.txt seul) est recréé pour le run suivant ; (2) les vagues consommées (kits, scénarios, LISEZMOI, guides, rapports, cérémonies et signatures consommées) sont déplacées dans `/test/archives-livraisons/vagues-m5b/` ; (3) la racine de /test ne porte plus QUE la vague courante, `corriger-wsb.bat`/`corriger-wsb.ps1` (utiles à CHAQUE run — le zip du kit ne les contient pas) et le dossier `preuves-m5b` vierge plus les deux dossiers d'archive ; (4) AVANT tout jet : une copie versionnée doit exister dans l'archive (D141 pour les bundles, D143 pour tout le reste) — la corbeille n'est jamais un lieu d'archivage ; (5) DÉDUPLICATION : un seul exemplaire par contenu (md5) est archivé ; les copies octet-identiques peuvent rester en corbeille (récupérables, valeur nulle). Un index (LISEZMOI-archives-preuves.txt, LISEZMOI-archives-livraisons.txt) documente chaque salle.

**L'application au run v7 (03/11, exécutée, recoupée).** `preuves-m5b` (29 pièces v7, id 1_uHSH3OX…) → `archives-preuves/preuves-run-v7/` + `VERDICT-run-v7-parefeu-bind.txt` (30 entrées recoupées par listing API) ; `preuves-m5b` recréé VIERGE (id 1TAIGoTW…, LISEZMOI-preuves.txt 301 o) ; vagues v6+v7 → `archives-livraisons/vagues-m5b/` (LISEZMOI-m5b-v6/v7.txt, scenario-m5b-v6/v7.ps1, m5b-kit-v6/v7.zip, GUIDE-patch-0.5.1-jalon-v7.txt, RAPPORT-chirurgie-0.5.1-labo.txt, paquet-ceremonie-v7.zip, signatures-I.txt CONSOMMÉE par le build 0.5.1) ; racine /test après coup = EXACTEMENT {LISEZMOI-m5b-v8.txt, m5b-kit-v8.zip, scenario-m5b-v8.ps1, corriger-wsb.bat, corriger-wsb.ps1, preuves-m5b, archives-preuves, archives-livraisons} (listing API recoupé, 8 entrées). Script : `cloture_d143_run_v7.py` (idempotent).

**La rétroactivité (la corbeille vérifiée, comme demandé).** Constat par l'API : 46 enfants jetés de /test ; les 5 autres dossiers du coffre (TRIADE-sauvegarde-git, Cérémonie, ARCHIVE, Tokens, archives-preuves) : ZÉRO enfant jeté. Tout le contenu TRIADE jeté avant la règle est RESTAURÉ dans l'archive (untrash PUIS renommage+déplacement) : `preuves-run-v5` (12 pièces, run 02/11 23:58Z, temoin 2 677 o, kit v5), `preuves-run-v4` (11 pièces, 02/11 19:02Z, temoin 2 569 o, kit v4), `preuves-run-v2-depot1/2/3` (les trois dépôts du run v2 du 02/11 18:33Z, kit v2, journaux 1 487/3 017/3 017 o — le témoin du run v2 n'a pas survécu) ; vagues v3–v5 (LISEZMOI-m5b-v3/4/5.txt, scenario-m5b-v3/4/5.ps1, m5b-kit-v5.zip 11 250 349 o, m5b-kit-pret-a-jouer.zip 11 247 733 o, ancien LISEZMOI-KIT-M5B.md 7 095 o) ; salle `terrain-17/` (LISEZMOI-terrain17e→h, superviseur-terrain17d→h — UN exemplaire par md5 distinct, temoin_m4a : 4 contenus DISTINCTS 640/40/13/13 o, terrain_20261029_07h→11h50 ×6, demo_journal : 2 contenus 410/150 o) ; `analyse-labo-2026-10-31-audit-triade.md` (audit S11 du corpus) COPIÉE dans `archives-livraisons/analyses-labo/` (l'original dort dans le dossier jeté `preuves-samu` — hors /test, NON touché : espace du développeur). RESTÉ EN CORBEILLE À DESSEIN : l'ancien dossier `preuves-m5b` du run v6 (id 1ByG_vBFFC… — sa copie archive `preuves-run-v6/` existe déjà, doublon refusé) ; les copies OCTET-IDENTIQUES des fichiers déjà archivés (demo_journal ×4, superviseur-terrain17e/g/h ×4, temoin_m4a 40 o ×2) ; 2 `oauth_token_relais.json` historiques (hors /test, jetons de sync — le relais VIVANT est dans Tokens/, rien n'a été imprimé). **Mécanique nommée** : l'API Drive refuse le PATCH combiné {trashed:false + parents} (HTTP 403, constaté) ; le contournement est DEUX PATCH — untrash seul, puis addParents/removeParents — mécanique consignée pour les gestes futurs. Script : `archiver_corbeille.py` (idempotent, déduplication md5).

**Frontières.** Aucun arbre scellé touché ; aucune clé ; le contenu de `preuves-samu` (hors /test) n'est ni restauré ni modifié ; les jetons ne sont jamais affichés ; la corbeille n'est PAS vidée (récupération toujours possible par le développeur) ; aucun artefact touché.

## D144 — LES SECRETS DE CARTE VIVENT AU COFFRE : toute graine générée y est déposée dans le même geste ; un re-scelage de réparation à faits inchangés est licite sur constat nommé

**Le constat qui fonde la décision (04/11, « répare la 0.5.1 », Entrée 135).** La carte m4 génération 6 du scellé 0.5.1 était ORPHELINE : scellée au jalon v7 par un labo cloné du bundle (D140) où .keys/ n'existait pas, elle l'était sous une phrase et une graine GÉNÉRÉES par carte_m0.charger_secrets et mortes avec la sandbox — la phrase de la lignée D80 (coffre) ne la déchiffrait pas, le verrou anti-rollback passait silencieusement, et le verrou croisé R8 était inexécutable. Les graines précédentes avaient toutes péri de la même façon aux recyclages du labo (e842727c M0-M2, f40f8a20 m3/terrain, ad98a059 orpheline) : une graine qui ne vit qu'en .keys/ meurt à la première restauration, car .keys/ est gitignoré et ne traverse jamais un bundle.

**La règle.** (1) TOUTE génération de secret de carte (phrase comme graine) est DÉPOSÉE AU COFFRE dans le même geste — le labo ne crée plus jamais de secret non durable ; (2) après toute restauration, la relève se fait depuis le coffre (modèle D75 : importer puis obtenir --vers-fichier .keys/<nom>) : la phrase par l'entrée lignee-D80, la graine par l'entrée graine-ed25519-cartes (octets BRUTS 32 o, jamais d'hex, jamais de fin de ligne) ; (3) un re-scelage de RÉPARATION à faits strictement inchangés (modèle D80) est licite quand une carte vivante est orpheline — le constat est nommé, l'artefact est prouvé OCTET POUR OCTET inchangé, l'oracle est re-joué (le verdict inscrit est un verdict vérifié), et l'ancienne carte reste dans l'historique git ; (4) le scellage d'une NOUVELLE génération de carte reste un geste qui appartient au développeur (D87 inchangé) — la durabilité des secrets ne déplace pas la décision, elle la rend exécutable.

**L'application (04/11, exécutée, recoupée).** scripts/reparer_carte_051.py : sept gardes fail-closed (dont témoins croisés de la phrase D80 sur m3 génération 5 ET m4 D104, et l'authenticité de l'orpheline), image re-composée == scellé fb41697d… (R7), oracle D93 re-joué (560 cas verts, graine 20261104), scellement sous D80 vérifié EN MÉMOIRE avant la seule écriture, verrou croisé 49 empreintes, post-vérifications P1-P4 dont LE REFUS de l'anti-rollback (« carte scellée (0.5.1) : reconstruction interdite ») — le verrou mort est revenu vivant. La graine neuve (pub e9cd8c549485…) est déposée au coffre : entrée TRIADE/graine-ed25519-cartes, conteneur 1906 o md5 23a2987a9817…, racine du coffre Drive recoupée par relecture, export download/.

**Frontières.** L'artefact 0.5.1 n'a pas bougé d'un octet ; l'arbre m4/I et le sceau intouchés (onze verts avant/après) ; l'orpheline conservée dans l'historique git ; le coffre ne perd aucune entrée (2 intactes + 1 ajout) ; la clé du sceau du développeur jamais sollicitée.


## D145 — AUCUNE GARDE DE SCÉNARIO NE DÉPEND D'UNE LECTURE EN LIVE D'UN FICHIER EN COURS D'ÉCRITURE DANS LA VM : les gardes sont FONCTIONNELLES (port ouvert, réponse attendue) ou POST-MORTEM — D138 étendue aux gardes ; la preuve déclarative CONSTATE, la preuve opérative GARDE

**Le constat qui fonde la décision (04/11, run e2, Entrée 138).** Le scénario e2 a introduit la PREMIÈRE garde en live d'un fichier en cours d'écriture : attendre la ligne « relever-https arme » du journal proxy sous 20 s, AVANT le navigateur (REFUS PROXY-SANS-ARMEMENT sinon). Le run a été REFUSÉ sur cette garde — alors que les pièces établissent que l'armement AVAIT eu lieu : la sonde TCP réussit à 00:13:17 (l'écoute était posée, donc bannière et armement — qui la PRÉCÈDENT au contrat http-12:R3 Q3 — étaient déjà écrits, par UNE WriteFile PAR LIGNE, tcp-11 Q1, aucun tampon applicatif), et la pièce post-mortem (128 o) porte les 7 lignes complètes du run. La lecture (PowerShell, dans la VM) d'un fichier du dossier mappé C:\preuves dont le handle d'écriture appartient à un processus VIVANT rend ZÉRO octet — le contenu n'apparaît qu'à la fermeture du handle. C'est le MÊME symptôme que les « vues vides depuis la VM » des runs v7/v8 (réserves POIGNEE-B-REFUSEE : vues vides, producteur rc=0, pièces complètes jugées au labo — D138), troisième constat : v7, v8, e2. Le scénario v8 ne lisait le journal proxy qu'APRÈS le quit (verdicts post-mortem) : la garde en live du e2 était une RÉGRESSION de conception — le fail-closed précoce a fait son travail (refuser plutôt que prouver en vain), mais sur un instrument qui ne peut pas répondre.

**La règle.** (1) Toute garde fail-closed d'un scénario de run se fonde sur un état OBSERVABLE PENDANT le run : un PORT ouvert (sonde TCP) ou une RÉPONSE reçue (test fonctionnel) — JAMAIS le contenu d'un fichier en cours d'écriture par un processus vivant, quel que soit le dossier (mappé ou local : un buffer applicatif produit le même symptôme, v7/v8). (2) Les fichiers journaux sont jugés POST-MORTEM (après la mort du producteur — modèle v8 : verdicts après le quit) ou AU LABO sur pièces (D138 : le rc du producteur fait foi, les pièces host sont jugées au laboratoire). (3) La preuve DECLARATIVE (une ligne de journal) ne GARDE rien — elle CONSTATE ; la preuve OPÉRATIVE (une réponse qui traverse la chaîne exigée) GARDE.

**L'application (la correction e3, proposée à l'Entrée 138).** La garde d'armement devient FONCTIONNELLE : le scénario envoie par TCP au mandataire la requête forme-absolue CLAIRE du navigateur (« GET http://127.0.0.1/ HTTP/1.1 » + Host) et attend la page 200 de l'autorité A — relèvement http→https + tunnel + réponse = preuve OPÉRATIVE que le proxy est ARMÉ (un binaire non armé routerait vers l'origine port 80, muette : 502) ; REFUS PROXY-PAS-ARME nommé sinon ; la page reçue copiée en pièce. La ligne « relever-https arme » devient un VERDICT post-mortem (après le quit — modèle v8).

**Frontières.** La règle ne touche AUCUN scellé (elle régit les scénarios de run, livrables du labo) ; le critère (b) de D136 reste ce qu'il est (la page servie ET la 502 « Certificat rejete » PAR LE NAVIGATEUR — la sonde fonctionnelle est une GARDE, jamais une preuve du critère navigateur) ; le phénomène intime de la vue vide (couche du dossier Sandbox ou buffer applicatif) n'est pas tranché — la règle s'applique aux DEUX mécanismes connus.


## D146 — AUCUN SCELLAGE rc/final SANS UN CONTRÔLE D'EXÉCUTION FULL-PE À LA BASE RÉELLE DE L'IMAGE : l'émulation à base 0 n'est pas un témoin de l'exécution réelle — un RVA nu y résout par accident ; le contrôle exécute une requête routée SERVIE (ou nomme le crash) avant que la carte ne se scelle

**Le constat qui fonde la décision (04/11, run e3, Entrée 141).** Le proxy scellé 0.6.0-rc.1 est MORT sur la première requête routée jamais reçue (la sonde d'armement du run e3) : la ligne de flux — code entièrement nouveau M5 — lit le couple (RVA, longueur) de la table des méthodes dans .rdata et passe le RVA NU comme pointeur à la copie ; sur Windows (image à 0x140000000) la lecture à 0x24A0 est une violation d'accès qui tue le processus. L'idiome hérité (http-02:R1 : « mov edx, dword [table] ; add rdx, r12 » avec r12 = base d'image) avait été PERDU dans la révision. OR tout le corpus avait jugé ce code VERT : l'oracle différentiel D136 (200 cas du domaine relevé, la ligne de flux octet par octet), les harnais de révision, la conformité § 8.2 — parce que TOUTE l'émulation M5 mappe l'image À BASE 0 (RVA = adresse) : le RVA nu y est une adresse mappée VALIDE, le défaut y est INVISIBLE PAR PRINCIPE. La conformité lit le PE sans l'exécuter ; les oracles exécutent les blocs à base 0. Aucun contrôle n'exécutait jamais l'image À SA BASE RÉELLE.

**La règle.** (1) Avant TOUT scellage rc ou final d'un artefact proxy, un CONTRÔLE D'EXÉCUTION À LA BASE RÉELLE doit être VERT : l'image PE entière est chargée à sa base préférée (0x140000000), l'IAT remplie par la marche des descripteurs, la ligne de commande réelle passée, et AU MOINS UNE REQUÊTE ROUTÉE EST SERVIE EN ÉMULATION (requête → réponse au client, ou refus nommé du contrat) — le crash, s'il existe, est NOMMÉ (adresse, instruction, bloc) AVANT la carte. (2) Le harnais de ce contrôle est un LIVRABLE DU JALON, rejouable par script, aux côtés des oracles — le défaut du rc.1 a été attrapé par le sien (scripts/reproduire_run_e3.py, modèle emulation_forensique D52h : base relogée, IAT marchée, fils coopératifs par CreateThread, sockets scriptées). (3) La preuve chirurgicale reste disponible à tout doute : le correctif SIMULÉ au crochet (jamais dans le binaire) qui fait renaître la chaîne isole la cause mieux qu'un diff.

**Frontières.** La règle s'applique aux GESTES DE SCELLAGE futurs (elle ne reconstruit rien a posteriori) ; elle ne remplace NI les oracles différentiels (la logique), NI la conformité § 8.2 (la structure) — elle couvre l'angle mort des deux : l'adressage RÉEL de l'image chargée ; elle n'exonère pas le run terrain (le critère (b) de D136 reste le juge du relèvement PAR LE NAVIGATEUR) ; l'émulation reste des API SHIMMÉES (winsock, secur32) — le contrôle constate l'adressage et le chemin de session, pas la vraie Schannel.


## D147 — LA LICENCE DE RECONSTRUCTION D'UN SCELLÉ FAUTIF EST EXACTEMENT LE SAUT DE PRÉ-VERSION MINIMAL (rc.1 → dev.2 → rc.2, modèle D35) ET LE CONTRÔLE D146 DEVIENT EXIGENCE MÉCANIQUE DU GESTE DE SCELLAGE : la règle vit au code du build, pas au souvenir de l'agent

**Le constat qui fonde la décision (04/11, Entrée 142 — le chemin rc.2 accompli).** Le scellé 0.6.0-rc.1 était fautif (le crash du run e3, D146) : le corriger exigeait de reconstruire l'artefact, or l'anti-rollback (R6) interdit toute reconstruction sous balise scellée — le verrou fait bien son travail, mais la règle de gestion du correctif devait être ÉCRITE avant que le cas ne se représente, pas improvisée. Le précédent existait : D35 (M3, le rc.1 de la 0.3.0 fautif IAT) avait déjà tranché le modèle — correctif à contrat stable (R4), la lignée avance d'exactement un saut de pré-version, la cristallisation repart à zéro, le scellé fautif vit à l'historique JAMAIS reconstruit.

**La règle.** (1) LICENCE EXCLUSIVE : l'amendement de l'anti-rollback autorise UNE reconstruction précise, nommée en clair au code (build_m5._anti_rollback, dict LICENSE à une entrée : {« 0.6.0-rc.1 »: « 0.6.0-dev.2 »}) — motif constaté (l'Entrée qui nomme le défaut), version cible supérieure STRICTEMENT (R10 : 0x00060001 > 0x00060000), toute autre reconstruction sous balise scellée restant REFUSÉE fail-closed. (2) LA CRISTALLISATION DU CORRECTIF REPART À ZÉRO : dix passages exigés avant le scellage du rc corrigé (R6 — un correctif n'hérite pas des preuves du code fautif). (3) LE CONTRÔLE D146 EST EXÉCUTÉ PAR LE SCELLAGE MÊME : _sceller appelle le contrôle base réelle AVANT la bascule de balise et REFUSE tout scellage non vert — la règle D146 cesse d'être une consigne de conduite, elle devient une garde du build (fail-closed : l'agent ne peut pas l'oublier). (4) Le sha du scellé fautif reste consigné au code (SHA_PROXY_060_RC1) en mémoire du refus — il n'est JAMAIS reconstruit, l'historique git le porte.

**Alternatives rejetées.** Réécrire le scellé rc.1 en place (rejeté : une balise scellée est immuable § 9 — le verrou anti-rollback est la garantie d'existence de la lignée, le réécrire c'est le détruire) ; sauter directement à rc.2 sans dev.2 (rejeté : la reconstruction produit une pré-version DEV qui doit vivre ses preuves — oracles, cristallisation — AVANT d'être candidate ; le modèle D104/D35 sépare la construction de la candidature) ; laisser le contrôle D146 au bon vouloir de l'agent (rejeté : la leçon du rc.1 est précisément qu'un contrôle absent du geste est un contrôle qui n'existe pas — D145 avait fait ce chemin pour les gardes de scénario, D146 le fait pour le scellage).

**Frontières.** La licence couvre le SAUT MINIMAL, pas une permission générale : reconstruire encore sous rc.2 exigera une NOUVELLE décision nommée (la garde l'exprime : « procedure lourde R6 ou nouvelle version X.Y.Z+1 requise ») ; elle ne touche NI les cartes des jalons clos (m0-m4 : leurs verrous restent absolus), NI l'arbre d'intention (le correctif rc.2 s'est fait À CONTRAT STABLE — m5/I inchangé, le sceau-I reste valide) ; le kit terrain suit la vague (D143) : la vague consommée est archivée, jamais jetée ; le run terrain reste le juge du critère (b) de D136 — la licence répare le binaire, elle ne valide rien.


## D148 — LES VERDICTS DE SCÉNARIO SE RENDENT POST-MORTEM ET SUR PIÈCES : le rc « producteur » d'un verdict ne doit JAMAIS être le rc d'un processus à capture aveugle, et la preuve navigateur d'une page d'erreur vit À LA RÉCEPTION (jamais au DOM headless d'une 502 nue) — D138/D145 portées aux verdicts par le run e4 ; la matrice curl S3 est l'état stationnaire de la VM (jamais une régression du proxy)

**Le constat qui fonde la décision (04/11, run e4, Entrée 143).** Le scénario e3-==-e4 a rendu « ÉCHEC NOMMÉ (5) » alors que les pièces établissent le critère (b) de D136 PRÉSENT : les CINQ refus sont des artefacts d'instrument, dont QUATRE procèdent d'une SEULE cécité — le rc d'Edge capturé VIDE (la capture ExitCode est aveugle dans cette famille de VM, constat v6/complément d'arrêt D138). Le mécanisme : le helper Verdict-Vue prévoyait une branche RÉSERVE pour les « vues vides » — « producteur rc=0 — pièce à confirmer au labo » — mais son témoin de producteur était le rc d'EDGE, vide : la réserve devint ÉCHEC (AUTORITE-A-SERVIE, POIGNEE-B-REFUSEE), le rc vide fit échouer NAVIGATEUR-A/B, et le DOM vide du run B (Edge headless n'émet NI DOM NI CAPTURE pour une navigation échouée) fit nommer DOM-B-INVALIDE. Deux des ÉCHEC étaient des RÉSERVES prévues, transformées par un témoin aveugle.

**La règle.** (1) AUCUN verdict de scénario ne se rend sur une lecture EN LIVE d'un journal dont le producteur VIT (D145 étendue des gardes AUX VERDICTS) : les journaux se jugent POST-MORTEM (après la mort du producteur — le modèle v8 des verdicts proxy, après le quit) ou AU LABO sur pièces (D138). (2) LE TÉMOIN DE PRODUCTEUR d'un verdict (le rc qui distingue RÉSERVE d'ÉCHEC) doit être le rc d'un processus à capture FIABLE dans la VM — JAMAIS un rc connu aveugle (Edge, les autorités dans cette famille : le rc du PROXY par console capture, lui, est fiable) ; à défaut de rc fiable, la branche est la RÉSERVE (la pièce tranche au labo), jamais l'ÉCHEC. (3) LA PREUVE NAVIGATEUR D'UNE PAGE D'ERREUR vit À LA RÉCEPTION : une 502 NUE (ligne de statut sans corps — TXT_502_CERT 34 o, design M5 depuis 0.5.1/D140) échoue le chargement Chromium avec ERR_HTTP_RESPONSE_CODE_FAILURE et le headless n'émet alors ni DOM ni capture — le DOM-B-502 (grep « 502 » au DOM) est STRUCTURELLEMENT INSATISFIABLE sur ce build pour notre 502 ; la réception se prouve par le RECROISEMENT de producteurs indépendants : la ligne de flux servie (s=34) + l'événement nommé au journal proxy (« certificat rejete ») + la poignée refusée au journal autorité + l'erreur réseau du navigateur lui-même (ERR_HTTP_RESPONSE_CODE_FAILURE : elle n'existe QUE si le code d'erreur HTTP fut reçu). (4) LA MATRICE CURL : la branche S3 (révocation hors ligne de CURL, CERT_TRUST_REVOCATION_STATUS_UNKNOWN strict vs --ssl-no-revoke) est L'ÉTAT STATIONNAIRE de la VM (v6, v8, e4 : pièces identiques octet pour octet) — D140 concernait les credentials DU PROXY (preuve : le tunnel du run A s'établit hors ligne), jamais curl ; le libellé « RÉGRESSION à nommer » des scénarios e2-e4 (écrit en attendant S4) est une expectation périmée, à corriger à la prochaine vague de scénario.

**Alternatives rejetées.** Faire du verdict du scénario une autorité sur le run (rejeté : c'est le renversement exact de D138 — la vue in-VM est un diagnostic, JAMAIS un verdict ; l'instrument ne peut pas se juger lui-même) ; donner un corps à la 502 pour la rendre visible au DOM (rejeté : TXT_502_CERT est un fait SCELLÉ de la lignée 0.5.1→0.6.0, 34 octets exacts — modifier une réponse du scellé pour un caprice d'instrumentation serait la pire des inversions) ; capturer le rc d'Edge par un mécanisme contourné (rejeté au labo : SANS Windows sous la main, un contournement non testé serait une foi nouvelle dans un instrument non prouvé — la règle (2) rend le problème MOOT : on ne câble plus un témoin aveugle).

**Frontières.** La règle régit les SCÉNARIOS DE RUN futurs (livrables du labo, jamais un scellé) ; elle ne rétro-écrit PAS le scénario e3-==-e4 (la vague e4 est archivée avec ses libellés — le présent verdict juge sur pièces, c'est le modèle) ; le critère (b) de D136 reste ce qu'il est (la page servie ET la 502 reçues PAR LE NAVIGATEUR — la réception triplement recoupée fait foi, le rendu de la page d'erreur reste une réserve INSTRUMENTALE nommée, démontrable seulement par un navigateur fenêtré) ; la finale 0.6.0 est posée sur la validation consignée (Entrée 143) — la règle ne la remet pas en cause, elle en documente le chemin de preuve.


## D149 — LE PLAN DES JALONS M6/M7 : les fiches de profil complètes naissent AVANT le premier octet, le corpus nominal M6 est RESTREINT et NOMMÉ, le chantier M5-(c) est REPORTÉ au M6-(d) (explicite, jamais silencieux) — et les constats labo sont DATÉS

**Le contexte qui fonde la décision (04/11, « ok, on enchaine »).** Le jalon M5 est rentré (balise 0.6.0 scellée, validation terrain consignée — Entrée 143, D148) et le worklog annonçait « les jalons M6/M7 attendent leur plan » : le présent geste écrit ce plan. Il n'est pas une page blanche : l'échelle d'auto-hébergement (D34) vit déjà sur le profil `x86-64-linux-elf64` (hachoir `m6/` échelon 1, sceau `m7/` échelon 2 phase 1 — ELF64 écrit à la main, exécuté nativement au labo) ; le jalon M6 porte la PARITÉ du patrimoine M0–M5, pas la re-création de la chaîne. Trois constats labo fondent le plan et sont DATÉS du 04/11/2026 : keystone 0.9.2 ne porte PAS l'architecture RISC-V ; capstone 5.0.7 désassemble RV64 (constaté sur octets) ; aucun binaire qemu-riscv64 dans le bac à sable.

**La règle.** (1) **Aucune instanciation de profil sans fiche complète écrite et vérifiée** (les sept éléments + le huitième livrable anti-rollback, spécification § 16, manuel § 2 : « jamais d'instanciation approximative ») — les fiches `docs/PROFIL_x86-64-linux-elf64.md` et `docs/PROFIL_riscv64-linux-elf64.md` naissent AVANT le premier octet des jalons, constats datés et re-vérifiés au chantier qui les touche. (2) **Le corpus nominal M6 est restreint et nommé** : les SEPT blocs purs libc-01..07 + libc-08 autotest + tcp-07 (moteur de patch) + tcp-11 (journal) + les DEUX contrats d'interface (révisions formelles de hello-02/hello-03) + un principal propre au jalon — le serveur écho complet de M2 (contrats tcp d'interface socket) est une extension OUVERTE à la demande du développeur, jamais une réduction silencieuse : le critère § 18-M6 (diff nul, même oracle, parité) se démontre sur le corpus nominal. (3) **La voie du diff nul est la révision de granularité des contrats** : arguments nommés dans la couche I, convention d'appel déplacée vers frag-con (spécification § 8.3-4) — invariance des octets Windows ASSERTÉE (les scellés ne bougent pas), sceau de l'Intention suivi pour les arbres I modifiés ; le diff nul se mesure PAR SCRIPT (les instances des deux profils chargent les MÊMES fichiers I). (4) **Le chantier M5-(c) (patch à chaud du journal en production) est reporté au chantier M6-(d)** : le critère sera démontré sur le profil Linux, moteur tcp-07 instancié et EMBARQUÉ (bascule pendant le trafic, rollback, zéro régression) — le report est consigné au plan, à la spec et au présent journal. (5) **Convention de dossiers** : le jalon M6 vit dans `unix/`, le jalon M7 dans `riscv/` ; les noms `m6/` et `m7/` demeurent ceux de l'échelle d'auto-hébergement D34 (emprunt de nommage consigné — le plan ne le défait pas). (6) **Balises** : M6 → 0.7.0 (rc.1 puis finale après run terrain vert), M7 → 0.8.0 ; le scellage rc/final exécute le CONTRÔLE D146 ADAPTÉ : exécution full-ELF à la base réelle (l'image PIE chargée par le noyau à base aléatoire — un pointeur nu y meurt exactement comme sur le terrain, l'émulation à base fixe reste interdite comme témoin unique). (7) **L'ordre M6 puis M7 isole les variables** (D14) : l'OS à ISA constante, puis l'ISA — le MÊME corpus sera instancié trois fois depuis la même couche I.

**Alternatives rejetées.** Instancier un profil sans fiche complète (rejeté : le manuel § 2 en fait un refus de build — « un profil incomplet est un refus de build, exactement comme une carte manquante ») ; porter le corpus réseau complet de M2 au jalon M6 (rejeté : le coût des contrats socket ne sert pas le critère § 18 — le corpus restreint le démontre, l'extension reste un chantier ouvert) ; abandonner le chantier M5-(c) (rejeté : le critère § 18-M5 l'exige — le report au profil Linux le referme avec le moteur embarqué, mieux que le superviseur Windows ne le permettait) ; exécuter M7 avant M6 (rejeté : D14 isole chaque variable — le mécanisme des profils avant l'indépendance d'ISA) ; dupliquer les contrats purs par profil au lieu de la révision de granularité (rejeté : la duplication tuerait le diff nul, la preuve que « l'intention vit dans I et pas dans les octets ») ; compter sur keystone pour le RISC-V (rejeté : le constat labo est formel — l'assembleur RV64 maison ou un moteur tiers passé à la même porte, capstone restant le juge unique du round-trip).

**Frontières.** Les fiches de profil et le programme M6/M7 sont des LIVRABLES DU PLAN (jamais des scellés — aucune balise n'est posée par la présente : la 0.7.0-dev.1 viendra du premier build M6) ; les décisions développeur attendues (terrain M6 : WSL2 recommandé ou VM Linux isolée ; terrain M7 : qemu-riscv64 avec réserve instrumentale nommée ; aval du report M5-(c)) sont NOMMÉES au plan et non bloquantes pour le démarrage de M6-(a) ; l'état des jalons de la spécification v0.6.1 est mis à jour (M0–M5 franchis, M6/M7 ouverts — le PDF se régénère par le mécanisme établi D17/D134, empreinte consignée PAR LE BUILD) ; l'écart D81 du PHRASE-CONTROLE-COFFRE.txt de la racine Drive (nommé au Task 60 : 59 o, 3 lignes, ouverture impossible) est FERMÉ au même geste (phrase seule 33 o, identique à la remise du dépôt, ouverture du coffre VERT — coffre INTÈGRE, jamais muté).


## D150 — LA TABLE ERRNOS EST MOTIVÉE PAR BLOC, ET L'ÉTAT QUI TRAVERSE DES APPELS VIT EN MÉMOIRE : le contrat d'erreurs du jalon suit la discipline I1 des numéros de syscall (une entrée = un bloc qui la déclare, la table grandit par révision) ; un état qui doit survivre à des appels vit en .bss ou en non-volatil sauvegardé — jamais en registre volatile (r8/r9 meurent dans les blocs de travail, r11 dans chaque syscall)

**Le constat qui fonde la décision (04/11, chantier M6-(a), Entrée 145).** Deux faits du build de la sonde, tous deux attrapés par les gardes AVANT tout vert :
(1) la leçon C1 a fonctionné EN DIRECT : le symbole @L_FATAL portait 36, le message réel en fait 37 (le saut de ligne final laissé hors du compte de l'auteur) — verifier_symboles a REFUSÉ le build : l'arithmétique de l'auteur est vérifiée par la machine, jamais crue ;
(2) le premier sous-programme .emit plaçait le préfixe (r8) et la longueur (r9) en registres volatils, puis appelait su-03 (le verdict) : su-02 et su-03 clobber r8/r9 comme registres de travail, et chaque syscall de su-01 détruit r11 — le préfixe et le verdict MOURAIENT au premier appel (l'exécution rendait deux lignes au lieu de quatre : la première émission du .emit écrivait à une adresse doublée, rendait EFAULT, et le flux tombait silencieusement dans l'arrêt fatal). L'oracle natif a REFUSÉ fail-closed — jamais un faux vert : c'est exactement le comportement que D146 exigeait du scellage, ici au niveau du build.

**La règle.** (1) **TOUTE entrée de la table ERRNOS (et de ses sœurs par profil) est MOTIVÉE PAR BLOC** : une entrée existe parce que le contrat d'un bloc la déclare (au M6-(a) : EBADF par su-04:E1, la sonde du descripteur) ; la table grandit par RÉVISION au chantier qui déclare de nouveaux errno attendus — jamais par caprice, jamais par avance : le miroir exact de la discipline I1 des numéros de syscall (tout numéro non motivé est un refus de build → toute entrée non motivée est un refus de build ; tout errno hors table est VERDICT_FATAL, arrêt propre nommé — le fail-closed n'est pas négociable). (2) **UN ÉTAT QUI DOIT TRAVERSER DES APPELS VIT EN MÉMOIRE (.bss) ou en non-volatil sauvegardé — JAMAIS en registre volatile** : r8/r9 (et leurs équivalents par ABI) sont les travailleurs d'UN appel, r11 (et ses équivalents) meurt dans CHAQUE syscall — la mémoire, elle, traverse tout ; le verdict de la sonde vit au tampon +32 (TAMPON_NUM), le brut traverse en r10 (registre de travail interne que ni su-01, ni su-02, ni su-03 ne touchent), les arguments du sous-programme (r8/r9) sont consommés AVANT le premier appel. (3) **La sortie d'un artefact de démonstration PORTE son verdict final en code de sortie** (la sonde : code 6 = VERDICT_FATAL constaté — la branche fatale est terminale PAR CONTRAT, la démonstration des deux branches est complète à la première exécution).

**Alternatives rejetées.** Pré-remplir la table d'errno plausibles (rejeté : une entrée non motivée est un mensonge en attente — le fail-closed exige que SEUL le déclaré soit nommé, tout le reste est fatal) ; sauvegarder l'état par push/pop de non-volatils dans le sous-programme (rejeté : plus lourd que le tampon .bss déjà exigé par le formatage hex, et la pile du _start n'a pas de cadre d'appelant — le réflexe resterait registre-centré, la règle veut le réflexe mémoire) ; compter sur l'ordre pratique des clobbers (« r8 survit à su-03 en l'occurrence ») (rejeté : la pratique d'un appel n'est pas un contrat — les specs déclarent les volatils détruits, le code y croit ; M7 en héritera, a0-a7 tous volatils en psABI LP64, AUCUNE zone rouge).

**Frontières.** La règle régit les tables de contrat d'erreurs et les plans de registres des blocs des jalons M6/M7 (héritage de méthode) ; elle ne touche NI la table HRESULTS du primaire (D79 — le profil Windows demeure), NI les octets des scellés Windows (invariance ASSERTÉE par D149), NI le hachoir m6/ (l'échelle D34 garde ses propres idiomes) ; la sonde est un DEV (balise 0.7.0-dev.1 POSÉE, jamais scellée — le scellage 0.7.0-rc.1 viendra du chantier (c) avec le contrôle D146 adapté, la garde anti-rollback n'existe pas encore : un DEV vivant se reconstruit librement).


## D151 — ABSENT ≠ ILLISIBLE (une carte présente et indéchiffrable est un REFUS, jamais une permission) ; L'INSTRUMENT DE MUTATION NOMME SON GESTE (jamais un poser nu) ; LA FALSIFICATION EST EXHAUSTIVE PAR INSTRUCTION (un résidu de registre ne guérit plus rien) ; UN BLOC HORS-CHEMIN est épuisé par SON scénario, ET L'ENTRANT CONCURRENT PORTE SES ENTRÉES LOCALES — chaque refus traversé au chantier fonde sa règle écrite au code du build

**Le constat qui fonde la décision (04/11, chantier M6-(b), Entrée 146 — le geste interrompu à 14:40, repris et conduit jusqu'au vert).** Le corpus paritaire a traversé SES REFUS un à un, chaque refus nommé (fail-closed, jamais un faux vert) fondant une correction puis la présente règle :
(1) l'incident de l'état zéro : `m1/build_m1.py` lancé SANS argument a tourné — la garde de l'ère m1 traite « carte illisible » comme « absente » (`except ErreurCarte: pass`) et échoue OUVERTE ; selftest.exe est resté OCTET-IDENTIQUE, la carte m1 régénérée a été RESTAURÉE octet-pour-octet depuis git — le constat structurel est né : TOUTES les gardes m1→m5 (l'ère D147 comprise) échouent ouvertes sur carte illisible ;
(2) le SEGFAULT MUET de l'autotest : `img.poser` écrivait une page R sans ouverture — l'oracle est mort en silence au lieu de refuser ;
(3) « libc-08 falsifié : N=19 » : la fixture SC sert les DEUX sens (v6 inférieur memcmp(SA,SC)<0, v7 supérieur memcmp(SC,SA)>0) — l'oracle croyait « +1 devient 0 », la notation constatait DEUX verdicts perdus : l'attendu est corrigé SUR PIÈCES ;
(4) le SEGFAULT DÉTERMINISTE du journal (tcp-11:R2) : `add r12, rax` placé APRÈS le `call @A_MEMCPY` — memcpy rend dst (UNE ADRESSE, Q2 de son contrat), jamais la longueur : le compteur de longueur recevait une adresse géante et le suffixe sortait du mapping ; ET le staging (journal v2) portait LE MÊME PIÈGE — le remplaçant est corrigé AVANT d'être embarqué (il aurait crashé au chantier (d) dès un appel réel avec champ) ;
(5) « tcp-11 concurrence : verdicts divergents » : la cartouche n'était pas ré-entrante — entrées, sorties, sauvegarde de pile et pages PARTAGÉES entre threads : deux appels simultanés s'écrasaient mutuellement ;
(6) « libc-06 PASSÉ SILENCIEUX » : la mutation de la première instruction était « guérie » par un RÉSIDU DE REGISTRE (lea r8 muté, le store [r8] tombait encore sur le curseur — r8 résiduel de l'appelant) ;
(7) « tcp-07 : 78 mutations TOUTES silencieuses » : tcp-07 est HORS-CHEMIN du principal (corpus-13 ne l'appelle pas — la démonstration du patch est le chantier (d)) : AUCUNE corruption d'un bloc non exécuté ne peut dévier l'artefact, c'est un FAIT DE PLAN.

**La règle.** (1) **ABSENT ≠ ILLISIBLE** : une carte (ou toute pièce d'état) PRÉSENTE et indéchiffrable est un REFUS, jamais une permission — `build_corpus.py` distingue les deux dès sa naissance ; le correctif des cinq chaînes historiques (m1→m5) est un geste SÉPARÉ nommé pour le développeur, aucune urgence (les cartes m1→m4 sont des scellés d'archives, seule m5 vit sous la phrase du jour). (2) **L'INSTRUMENT DE MUTATION NOMME SON GESTE** : ouvrir mprotect RW, écrire, RESTAURER la protection trouvée ; en mode partagé : refus nommé — jamais un poser nu (le segfault est un refus muet, la pire espèce). (3) **UNE ADRESSE RENDUE N'EST JAMAIS UNE LONGUEUR** : la longueur se capture AVANT l'appel qui détruit son support volatile (memcpy rend dst, Q2 — l'add déplacé AVANT le call) ; le staging remplaçant est vérifié par le MÊME oracle AVANT d'être embarqué. (4) **L'ENTRANT CONCURRENT PORTE SES ENTRÉES LOCALES** : entrées LOCALES à l'appel, sommet attribué PAR APPEL sous un verrou court (pas 0x800), fenêtre de sorties par appel [sommet-0x200, sommet-0x1B8] — sous la profondeur d'imbrication maximale (corpus-13 → autotest/journal → feuilles), les cadres imbriqués n'y touchent jamais. (5) **LA FALSIFICATION EST EXHAUSTIVE PAR INSTRUCTION** : un bloc est rompu dès qu'une mutation dévie — un résidu de registre ne guérit plus rien ; l'attendu d'une falsification se corrige SUR PIÈCES (le différentiel des DEUX sens de la fixture). (6) **UN BLOC HORS-CHEMIN est épuisé par SON scénario** (tcp-07 : apply/rollback/effet, intégrité staging code 3, refus code 5) et par le V7 DEP EN FILS (la constante RWX 0x7 mutée en 0x3 : la page du code devient R+W sans X, le RET du patch lui-même faute — SIGSEGV constaté en fils, le père observe, le fils meurt : le code défaillant ne tue jamais l'instrument) ; le travailleur d'un test TERMINE ses lignes (le journal émet ce qu'on lui donne — son contrat), la fenêtre de scan d'un immédiat couvre le slot entier (0x60 → 0x200 : l'immédiat vit à +0x6e).

**Alternatives rejetées.** Considérer l'illisible comme absent (rejeté : c'est exactement le trou par lequel la garde s'éteint — l'échec ouvert de l'ère m1 est le constat, la règle le ferme) ; muter l'image sans nommer le geste mprotect (rejeté : le poser nu est un segfault muet — un échec qui n'enseigne rien) ; guérir une falsification par un résidu de registre (rejeté : le silence d'une mutation est un faux vert — l'exhaustivité par instruction est la seule mesure) ; compter tcp-07 dans le chemin du corpus-13 (rejeté : la démonstration du patch est le chantier (d) ; un fait de plan se NOMME, jamais ne se force) ; la ré-entrance par pages partagées et sommet fixe (rejeté : deux appels simultanés s'écrasent mutuellement, les verdicts divergent — l'instrument ment) ; corriger le journal v2 au chantier (d) (rejeté : le remplaçant embarqué aurait crashé dès le premier appel réel avec champ — un staging se vérifie AVANT l'embarquement).

**Frontières.** La règle régit les instruments de test et les chaînes de build des jalons (garde d'état, mutation, falsification, concurrence) ; elle ne touche NI les octets des scellés Windows (invariance ASSERTÉE par D149, mesurée par `diff_nul.py` à chaque build), NI le hachoir m6/ (l'échelle D34 garde ses propres idiomes), NI la table ERRNOS (D150 demeure) ; le corpus est un DEV (balise 0.7.0-dev.2 POSÉE par geste de BUILD, jamais scellée — le scellage 0.7.0-rc.1 viendra du chantier (c) avec le contrôle D146 adapté, la garde anti-rollback n'existe pas encore : un DEV vivant se reconstruit librement, le plancher demeure 0.7.0-dev.1).


## D152 — LA BASE SE CONSTATE, ELLE NE SE DÉCRÈTE PAS (le témoin ptrace/maps à l'arrêt d'exec) ; UN TÉMOIN D'EXÉCUTION SE PROUVE FALSIFIABLE SUR LA CLASSE EXACTE DU DÉFAUT QU'IL GARDE (le mutant « RVA nu ») ; UN ALLOCATEUR PAR DÉCRÉMENT-RESTITUTION N'EST PAS UN ALLOCATEUR SOUS CONCURRENCE (le sommet est PAR FIL) ; UNE CHAÎNE DE RE-VÉRIFICATION PRÉSERVE LA BALISE SCELLÉE — le chantier M6-(c) : la conformité constatée, le D146 adapté exécuté au scellage même, les gardes vivantes

**Le constat qui fonde la décision (05/11, chantier M6-(c), Entrée 147 — la suite de conformité + le scellage 0.7.0-rc.1).** Quatre constats du geste fondent la règle :
(1) LA BASE SE CONSTATE : le contrôle D146 adapté (`unix/controle_base_reelle.py`) exécute l'image PIE par le NOYAU et lit la base de chargement dans /proc/<pid>/maps À L'ARRÊT D'EXEC garanti par PTRACE_TRACEME — 6 bases distinctes sur 6 exécutions, la MÊME base deux fois sous ADDR_NO_RANDOMIZE (personality, le mécanisme de setarch -R) : l'ASLR est un CONSTAT du noyau, jamais une croyance du contrôle (la sonde du chantier (a) émettait SA base ; le contrôle du jalon la LIT depuis le noyau — deux témoins indépendants de la même vérité) ;
(2) LA FALSIFIABILITÉ PORTE SUR LA CLASSE : le témoin d'exécution se prouve en tuant un mutant de LA CLASSE EXACTE du défaut qu'il garde — le « RVA nu » (le lea rip réécrit mov edi, <rva> : l'adresse sans la base, le geste de la ligne de flux qui tua le 0.6.0-rc.1 au run e3) meurt NOMMÉ (SIGSEGV à l'adresse nue, RIP rapporté au bloc du plan par la plage EXACTE de son slot) — en base aléatoire ET en base figée ; une mutation quelconque prouve la sensibilité, une mutation DE LA CLASSE prouve la GARDE ;
(3) L'ALLOCATEUR : à la cristallisation, refus intermittent (~1/11) « tcp-11 concurrence : verdicts divergents » — la chasse (240 essais instrumentés) a nommé la signature (rax = la longueur d'une AUTRE ligne) puis la cause : l'allocateur de sommets de la cartouche (décrément à l'entrée, restitution au retour) est un bump-LIFO que l'ordre de restitution INTERFOLÉ rompt — un fil libère, le plafond remonte sur le sommet d'un appel VIVANT, deux appels partagent la fenêtre et la pile ; D151 avait rendu la FENÊTRE par appel, le SOMMET restait à recouvrement — le sommet est désormais PAR FIL (attribué une fois, réutilisé en séquence dans son fil, JAMAIS restitué : la restitution interfolée était la faille) ; le bloc sous test était EXONÉRÉ : l'instrument mentait, pas le code ;
(4) LA BALISE : verifier() régénérait frag-bld avec la version EN DUR — après un scellage, toute re-vérification aurait REVERTI la balise scellée ; la re-vérification lit désormais la balise du manifeste et re-signe la carte SOUS elle (un scellé ne se revertit pas par la porte de la vérification).

**La règle.** (1) TOUT témoin d'exécution à la base réelle CONSTATE la base depuis le noyau (ptrace/maps à l'arrêt d'exec, ou l'émission par l'artefact lui-même) et recoupe le figeage (ADDR_NO_RANDOMIZE) — jamais une base décrétée, jamais une seule méthode. (2) TOUT témoin d'exécution chargé de garder une classe de défaut prouve sa falsifiabilité SUR CETTE CLASSE (le mutant de la classe, mort nommé) — la classe du défaut gardé est NOMMÉE au contrôle. (3) SOUS CONCURRENCE, aucune ressource n'est attribuée par décrément-restitution : l'attribution est PAR FIL (ou par pool de slots libres) — une LIFO à restitution interfolée est un recouvrement en attente ; l'instrument fautif n'invalide pas le code sous test (l'exonération se constate sur pièces), mais son refus fail-closed reste le seul mode (un faux vert de l'instrument est un faux vert du jalon). (4) UNE CHAÎNE DE RE-VÉRIFICATION ne déplace JAMAIS une balise : elle re-signe la carte sous la balise courante ; le registre des versions acceptées (plancher 0.7.0-dev.1) refuse toute balise hors lignée ; le scellage bascule la balise une fois, avec le contrôle D146 exécuté AU geste même (D146/D147 demeurent). (5) Le scellage rc/final vérifie l'artefact INTACT par sha constant — le scellage est un fait de carte, un écart d'artefact est un refus.

**Alternatives rejetées.** Décréter la base (rejeté : « 6 bases distinctes » sans témoin est une croyance — la sonde du (a) et le contrôle du (c) la constatent chacun à leur manière) ; prouver la falsifiabilité par une mutation quelconque (rejeté : la classe du défaut gardé est la seule preuve que la GARDE garde — un octet inversé prouve la sensibilité, pas la garde) ; garder l'allocateur par décrément en verrouillant toute la durée de l'appel (rejeté : tuer la concurrence réelle pour sauver l'instrument, c'est ne plus tester la concurrence — le sommet par fil préserve le VRAI parallélisme) ; blâmer le bloc journal sur le refus intermittent (rejeté : la signature l'exonérait — l'instrument se prouve fautif sur pièces AVANT que le code ne soit touché) ; permettre à la re-vérification de régénérer la balise dev (rejeté : la porte de la vérification deviendrait la porte de déscellement — silencieuse qui plus est).

**Frontières.** La règle régit les témoins d'exécution, les instruments concurrents et les chaînes de re-vérification des jalons ; elle ne touche NI les octets des scellés (l'artefact corpus est INTACT à travers le scellage — sha dd14195c…, un fait de carte), NI la porte R10 du corpus (la table d'intégrité et ses qwords de garde demeurent — D146/D147/D151 inchangées), NI le déroulé (d) (le --sceller-final attend le run terrain vert, l'exigence porte « validation terrain consignée »). Le scellé 0.7.0-rc.1 est POSÉ : immuable § 9, défaut → X.Y.Z+1 à contrat stable (R4), anti-rollback vivant (re-scellage et reconstruction refusés sur pièces).


## D153 — LE FLUX MESURÉ N'EST À PERSONNE (la narration de l'instrument ne vit JAMAIS sur le canal capturé — elle est différée à la sortie de la fenêtre) ; UN LIVRABLE TERRAIN NE SE DÉPOSE QUE S'IL EST VERT À L'EXTRACTION VIERGE (l'épreuve par extraction + run complet au labo, partie du montage — jamais une confiance en la construction) ; L'INSTRUMENT DU TERRAIN EST CELUI DU LABORATOIRE, RECOUPÉ OCTET POUR OCTET (le gabarit relocalisable à fixup unique, assemblé à adresse factice HAUTE)

**Le constat qui fonde la décision (05/11, chantier M6-(d), Entrée 148 — la démonstration M5-(c) + le kit terrain Linux).** Trois constats du geste fondent la règle : (1) LA PREMIÈRE ÉPREUVE DU KIT A ÉCHOUÉ NOMMÉ — le scénario terrain imprimait sa narration sur fd 1, le canal même que la capture détourne vers le tube : 102 octets de narration se sont retrouvés DANS le flux mesuré (T2a : « 14 992 o émis != 14 890 attendus »), et un fragment de narration littéral dans le trafic de l'ouvrier (T2b) ; le défaut était DANS L'INSTRUMENT (le scénario), pas dans l'artefact — et l'assertion octet-pour-octet l'a nommé au premier passage (un instrument tolérant l'aurait tu : le vert muet est l'espèce refusée). Le jumeau de laboratoire (demo_patch.py) était vert parce qu'il COLLECTIONNE ses constats et ne les imprime qu'à la fin — la différence entre les deux instruments ÉTAIT la leçon ; (2) C'EST L'ÉPREUVE PAR EXTRACTION VIERGE qui a attrapé le défaut — pas la construction, pas la compilation, pas l'inspection : le kit tel que le développeur l'exécuterait (dossier neuf, `python3 scenario-m6d.py`), rejoué au labo AVANT tout dépôt ; (3) LA CARTOUCHE EMBARQUÉE : le terrain n'assemble rien (aucune dépendance instrumentale au terrain — keystone/capstone restent au labo), mais un gabarit assemblé À BASE 0 aurait produit la forme imm32 TRONQUÉE du `mov r11, .retour` (inutilisable pour toute vraie adresse mmap) : le gabarit est assemblé à une ADRESSE FACTICE HAUTE (0x100000000000 — la forme imm64 est FORCÉE), recoupé contre l'instrument VIVANT de l'oracle octet pour octet, et relogé au terrain par UN fixup imm64 unique posé AVANT le mprotect RX.

**La règle.** (1) TOUT instrument qui mesure un flux par détournement de canal (capture fd 1, tube, socket) interdit à SA PROPRE narration de vivre sur le canal mesuré : la narration est différée à la sortie de la fenêtre de capture (ou vit sur un autre canal) — le flux capturé n'appartient qu'au producteur mesuré, et l'assertion octet-pour-octet demeure le juge (tout écart se nomme, jamais ne se tolère). (2) TOUT livrable terrain (kit, scénario, conteneur) n'est DÉPOSÉ au coffre que s'il est VERT À L'EXTRACTION VIERGE + RUN COMPLET au laboratoire — l'épreuve est une ÉTAPE DU MONTAGE (l'assembleur la conduit et refuse le dépôt sur échec), jamais une vérification optionnelle d'après-coup ; l'idempotence du montage garantit que le kit reconstruit est le kit éprouvé. (3) L'INSTRUMENT EMBARQUÉ au terrain est RECOUPÉ contre l'instrument du laboratoire OCTET POUR OCTET (la même source, assemblée au labo, vérifiée contre l'instrument en vie — puis relogée au terrain par le fixup minimal NOMMÉ) : le terrain exécute l'instrument du labo, jamais une réécriture ; le gabarit est assemblé à une adresse qui FORCE l'encodage complet (imm64), jamais à la base 0. (4) L'EMPREINTE du kit déposé est recoupée au coffre (md5 affiché par le passeur, vérifié avant le dépôt) — le kit au coffre EST le kit éprouvé, un écart est un refus.

**Alternatives rejetées.** Déposer le kit sur la confiance de la construction (rejeté : la première épreuve a échoué NOMMÉ — la preuve vivante que la construction ne suffit pas) ; tolérer les écarts mineurs du flux capturé (rejeté : « 102 octets de plus » est une narration dans le flux mesuré — l'instrument qui s'écoute n'entend plus le mesuré) ; embarquer keystone au terrain pour assembler la cartouche sur place (rejeté : le terrain n'installe RIEN — la cartouche pré-assemblée + fixup unique recoupée octet pour octet est le MÊME instrument sans dépendance) ; assembler le gabarit à base 0 (rejeté : keystone y émet la forme imm32 — tronquée pour toute vraie adresse mmap, le défaut serait latent jusqu'au crash du run développeur) ; faire vérifier l'épreuve par le développeur (rejeté : le terrain n'est jamais le premier témoin d'un livrable — le labo prouve, le terrain recoupe).

**Frontières.** La règle régit les instruments de mesure par capture de canal, le montage et le dépôt des livrables terrain ; elle ne touche NI l'artefact scellé (INTACT — sha dd14195c…, le patch est un fait de session), NI la suite de conformité (qui exécute la démonstration sur SON propre canal — la collecte différée y vit déjà), NI le déroulé du run développeur (le scénario déposé est le scénario éprouvé — le terrain recoupe, le labo a prouvé). Le kit m6d est DÉPOSÉ au coffre /test (md5 67b85983…) : la vague courante, le run VERT sur pièces posera la finale 0.7.0 (le jalon M6 franchi — l'exigence « validation terrain consignée » demeure, D149/D152 inchangées).


## D154 — LE TERRAIN D'UN KIT FAIT PARTIE DE SON CONTRAT (hors terrain : mort nommée AVANT tout geste — jamais un faux vert d'environnement, jamais une « portabilité » qui tuerait la preuve) ; LE VERDICT DU LABO SUR UN RUN TERRAIN SE REND SUR PIÈCES CROISÉES (témoin ↔ journal ↔ verdict recoupés ENTRE EUX, l'arithmétique RECOMPTÉE, les constats vérifiés CONTRE LA SOURCE, le noyau CONSTATÉ distinct, l'artefact RECALCULÉ au geste même) ; L'INSTRUMENT DE RECOUP EST LUI-MÊME SOUPÇONNABLE (un ÉCHEC NOMMÉ du recoup s'instruit comme défaut d'instrument AVANT d'être un défaut de pièces — corrigé sur pièces, rejoué, les pièces immuables)

**Le constat qui fonde la décision (05/11, run M6-(d) + scellage final 0.7.0, Entrée 149).** Quatre constats du geste fondent la règle : (1) LE PREMIER GESTE DU DÉVELOPPEUR A MORT NOMMÉE HORS TERRAIN — le kit lancé sous Windows natif (`c:\m6-kit> python scenario-m6d.py`) est mort à l'ouverture de `libc.so.6`, AVANT T0, avant toute pièce, avant tout geste sur l'artefact : le fail-closed du kit tient MÊME HORS DE SON TERRAIN (un environnement faux ne produit ni faux vert ni preuves partielles), et la correction est LE TERRAIN NOMMÉ (WSL2, la recommandation D149 suivie), jamais une « portabilité » du scénario — sous Windows il n'y a ni ELF, ni mprotect, ni refus EACCES à constater : la preuve du (d) EST le noyau Linux qui parle ; (2) LE RUN VERT SUR UN NOYAU AUTRE — 6.18.54.1-microsoft-standard-WSL2 (la machine du développeur) contre 5.10.134… (le labo), l'ASLR complet constaté (randomize_va_space=2), le scellé relu dd14195c… avant tout geste : la vigilance D146 satisfaite PAR LE TÉMOIN, pas par la parole ; (3) LE RECOUP SUR PIÈCES CROISÉES — vingt-deux contrôles : les pièces recoupées entre elles (le témoin embarqué au journal == le fichier témoin ; les 16 constats du verdict == les 16 PASS du journal LIGNE POUR LIGNE ; la date du verdict == la date du témoin), l'arithmétique RECOMPTÉE (800 + 400 == 1 200 ; 778 + 560 == 1 338 ; indices 0..1337 exacts ; octets émis == attendus), les noms des constats vérifiés CONTRE LA SOURCE du scénario (le juge est le code), le sha du scellé RECALCULÉ au geste même depuis l'artefact du dépôt ; (4) LE PREMIER RECOUP A ÉCHOUÉ NOMMÉ — « C4 : divergence au rang 0 » : le défaut était DANS L'INSTRUMENT DU RECOUP (la comparaison des préfixes avait ses arguments inversés : l'attendu testé startswith du constat lu, au lieu du constat lu startswith de l'attendu) — la lignée D151/D152 (« l'instrument mentait, pas le code ») s'étend au RECOUP lui-même : l'instrument est corrigé sur pièces et REJOUÉ, les pièces n'ont pas bougé d'un octet ; le second passage : VERT 22/22.

**La règle.** (1) UN KIT TERRAIN DÉCLARE SON TERRAIN (le LISEZMOI le nomme, l'exigence fait partie du contrat du kit) : hors terrain, la mort est NOMMÉE avant tout geste — le kit ne se « porte » JAMAIS à un environnement qui ne porte pas sa preuve ; une demande de portage d'un kit hors de son terrain est une demande à instruire (un refus nommé, un kit sibling), jamais une correction du kit prouvé. (2) LE VERDICT DU LABO SUR UN RUN TERRAIN SE REND SUR PIÈCES CROISÉES, JAMAIS SUR CONSOLE : présence et md5 des pièces contre le coffre ; cohérence croisée témoin ↔ journal ↔ verdict ; RECOMPTE arithmétique de chaque compteur ; noms des constats contre la SOURCE du scénario ; noyau du témoin CONSTATÉ distinct de celui du labo ; empreinte de l'artefact RECALCULÉE au geste même. Le scellage final n'est exécuté qu'après ce recoup VERT : la porte est de PROCESSUS (le code exige déjà D146 + cristallisation + conformité — D147/D152 ; ce que seul le terrain produit, seul le recoup l'établit). (3) L'INSTRUMENT DE RECOUP EST LUI-MÊME FAILLIBLE ET DOIT L'AVOUER : un ÉCHEC NOMMÉ du recoup s'instruit comme défaut d'INSTRUMENT avant d'être un défaut de pièces (la correction se fait dans l'instrument, le rejeu le prouve, les pièces demeurent immuables — md5 contrôlés de part et d'autre) ; le recoup ÉCRIT son verdict à côté des pièces (VERDICT-recoup-*.txt — la pièce née du juge). (4) La balise finale est SCELLÉE sur le recoup vert, au terme de la MÊME chaîne que le rc — jamais sur la seule parole du run : le terrain juge, le labo recoupe, le code scelle.

**Alternatives rejetées.** Sceller sur le copier-coller console du développeur (rejeté : D145/D148 — le verdict est post-mortem SUR PIÈCES, la console n'est pas une pièce) ; rendre le scénario portable Windows (rejeté : le kit déclare son terrain — la preuve du (d) est le noyau Linux qui refuse EACCES, un shim la tuerait) ; exiger le même noyau que le labo (rejeté : l'exigence est l'AUTRE noyau — D146, la leçon du rc.1 : un vert sur le noyau du labo ne prouve pas le terrain) ; tolérer un écart de compte dans les pièces (rejeté : chaque compte se RECOMPTE — un vert approximatif est un faux vert) ; réécrire ou « nettoyer » les pièces pour les faire passer le recoup (rejeté : les pièces sont immuables, md5 contrôlés ; c'est l'instrument qui se corrige et se rejoue) ; instruire l'échec du recoup comme un échec du run sans rejeu (rejeté : l'instrument mentait, pas les pièces — le rejeu l'établit sur pièces).

**Frontières.** La règle régit les kits terrain (leur terrain déclaré), les runs développeur (leurs pièces) et le recoup labo (son instrument et son verdict) ; elle ne touche NI l'artefact scellé (INTACT — sha dd14195c…, le scellage est un fait de carte), NI le scénario déposé au coffre (le scénario éprouvé demeure, le terrain le rejoue tel quel), NI la chaîne de scellage (D147/D152 demeurent : le code exige D146 + cristallisation + conformité AVANT la bascule — la présente ajoute la porte de processus : le recoup vert PRÉCÈDE l'appel à --sceller-final), NI le PDF formel (byte-identique — l'état des jalons vit aux sources de travail, addendum Task 62). La finale 0.7.0 est SCELLÉE sur le run m6d recoupé VERT (Entrée 149) : LE JALON M6 FRANCHI, le jalon M7 ouvert (D149).

## D155 — LE MOTEUR DE NOTATION D'UN PROFIL NEUF PASSE LA MÊME PORTE QUE LE PRIMAIRE, ET LA PREUVE EST LA DIRECTION INVERSE (l'assembleur maison — ou tiers — n'est admis que si le rendu INTÉGRAL du juge ré-assemble en ses octets : le corpus de textes ne suffit JAMAIS, c'est l'espace d'ENCODAGE légal qui fait la preuve) ; LE JUGE DÉBORDE L'AUTEUR (le désassembleur rend plus de pseudos que l'auteur n'a d'habitudes — chaque écart attrapé par la porte est une leçon consignée, jamais un avertissement) ; UN EXÉCUTEUR ÉMULÉ SE PREUVE PAR SES PARAMÈTRES, JAMAIS PAR UN ASLR ÉMULÉ (la base d'une image PIE invitée sous qemu-user est CONSTANTE — un constat d'instrument NOMMÉ ; l'indifférence à la base se DÉMONTRE par des bases forcées du CHARGEUR, la preuve ne doit dépendre d'aucun aléa de l'instrument)

**Le constat qui fonde la décision (05/11/2026, chantier M7-(a), Entrée 150).** Trois constats du geste fondent la règle : (1) **LA DIRECTION INVERSE EST LA PREUVE** — la porte round-trip du jalon a été construite en deux directions : AVANT (783 textes du corpus du profil : assemble → désassemble → ré-assemble) et INVERSE (1037 encodages légaux de l'espace RV64IMA+Zifencei : champs f7/f3 exhaustifs, shamt exhaustifs, décalages de bord, les 225 couples de fence — le rendu du juge ré-assemble en ses octets) ; les QUATRE défauts de l'assembleur maison (le pseudo `negw` manquant, le funct7 de SEPT bits des décalages W, la forme deux-opérandes mémoire de `jalr`, la frontière « unknown » des champs fence vides) ont TOUS été attrapés par la direction inverse — aucun par la direction avant : un corpus de textes écrit par l'auteur ne prouve que ce que l'auteur a prévu ; (2) **LE JUGE DÉBORDE L'AUTEUR** — capstone rend `mv` pour addi imm=0, `sext.w` pour addiw imm=0, `beqz` pour beq rs2=x0, `jal` à UN opérande (ra implicite), `negw` pour subw x0 — la graphie canonique de la notation est CELLE DU JUGE (le modèle du jalon unix, généralisé : l'identité exigée est sur les OCTETS, jamais sur la graphie) ; (3) **L'ÉPREUVE DES BASES FORCÉES A MORT NOMMÉE À SA PREMIÈRE FORME** — sous qemu-riscv64 10.0.13, la base par défaut de l'image PIE invitée est CONSTANTE (0x555555556000 au labo, constatée sur 6 exécutions : qemu-user ne randomise PAS l'image invitée), et `-B` (guest_base) seul est SANS effet sur l'adresse d'image ET_DYN : deux configurations -B distinctes rendaient la MÊME base — l'instrument a été INSTRUIT SUR PIÈCES avant d'être contourné (le levier du chargeur est `-R`, la fenêtre de réservation VA) ; trois configurations forcées VERTES (0x2aaac000 / 0xaaaac000 / 0x55556000) démontrent l'indifférence à la base PAR LES PARAMÈTRES DU CHARGEUR.

**La règle.** (1) TOUT moteur de notation d'un profil neuf (maison ou tiers) passe LA MÊME PORTE que keystone au primaire : le round-trip à 100 % avec le juge du profil (capstone), EXIGÉ EN DEUX DIRECTIONS — le corpus de textes du profil ET l'espace d'encodage lébal parcouru systématiquement (champs d'encodage exhaustifs par famille, immédiats et décalages de bord) ; toute entrée de l'espace légal que le juge décode doit ré-assembler en ses octets — la direction inverse EST la preuve, la direction avant n'est qu'un échauffement. (2) La graphie canonique de la notation est TOUJOURS celle du juge (l'auteur peut écrire addi, la notation porte mv — l'identité WYSIWYG est sur les octets) ; chaque écart attrapé par la porte est CONSIGNÉ comme leçon (jamais un avertissement silencieux, jamais une tolérance locale). (3) Un exécuteur émulé (qemu-user) est un INSTRUMENT dont les comportements se CONSTATENT et se NOMMENT — jamais des hypothèses : la randomisation (ou non) de la base invitée, l'effet (ou non) des options, se vérifient SUR PIÈCES avant d'entrer dans une épreuve ; quand l'aléa fait défaut, la propriété (l'indifférence à la base) se démontre par les PARAMÈTRES DU CHARGEUR (bases forcées), jamais en feignant l'aléa — une preuve ne doit dépendre d'AUCUN aléa de l'instrument. (4) L'échec nommé d'une épreuve s'instruit comme DÉFAUT D'INSTRUMENT avant d'être un défaut d'artefact (la lignée D151/D152/D154) : l'épreuve est corrigée sur pièces et rejouée, l'artefact n'a pas bougé d'un octet.

**Alternatives rejetées.** Admettre l'assembleur sur la seule direction avant (rejeté : les quatre défauts du chantier étaient invisibles de cette direction — un corpus écrit par l'auteur ne prouve que les prévisions de l'auteur) ; tolérer localement les pseudos non rendus par l'assembleur (rejeté : le juge est juge unique — un rendu inassemblable est un échec de build, jamais un avertissement) ; compter sur l'ASLR émulé de qemu pour la preuve PIE (rejeté : la base invitée est CONSTANTE sous qemu 10 — un vert à base constante ne prouve RIEN de l'aléa, et n'a pas à : la propriété à prouver est l'INDIFFÉRENCE à la base, pas la variété) ; dater l'option -B comme levier sans l'éprouver (rejeté : l'épreuve a mort nommée — l'option est sans effet sur l'image ET_DYN, instruit sur pièces) ; rendre la preuve dépendante du tirage aléatoire du jour (rejeté : les bases forcées du chargeur déterminent l'épreuve — la preuve est rejouable à l'identique).

**Frontières.** La règle régit les moteurs de notation des profils neufs (leur porte d'admission), la graphie canonique des notations (le juge tranche) et les épreuves d'exécution sous émulateur (leurs constats d'instrument et leurs bases forcées) ; elle ne touche NI le juge du primaire (keystone/capstone x86-64 — le round-trip R5 demeure), NI la chaîne de scellage (D147/D152 : le scellage 0.8.0-rc.1 exigera le contrôle D146 adapté à l'exécuteur du jalon — l'image PIE exécutée sous qemu à des bases constatées et forcées), NI la réserve instrumentale D149 (elle demeure NOMMÉE dans chaque verdict : l'ISA est exécutée par TCG, le noyau et les syscalls sont réels, jamais déguisés en exécution native). L'assembleur maison as_rv64 (riscv/outils/as_rv64.py) est admis par la porte du chantier : 783 + 1037 à 100 % (Entrée 150).

## D156 — LA FENÊTRE D'UNE ZONE SE POSE À SA PORTÉE (l'ancre .bss vit AU CENTRE de la zone, jamais à sa base : la portée imm12 est une CONTRAINTE DE PLACE du plan — un accès hors plage est un REFUS NOMMÉ de l'assembleur, jamais un adressage absolu de repli) ; UN REGISTRE EST DÉDIÉ PAR RÔLE, JAMAIS RECYCLÉ (la fenêtre s3 de tcp-07 n'est pas l'ardoise de tcp-11 : l'oracle structurel attrape le recyclage au premier passage) ; L'AMO ADRESSE [rs1] SANS DÉPLACEMENT (le champ imm12 n'existe pas dans le format AMO — une demande de déplacement est un REFUS NOMMÉ, jamais un octet silencieux : le déplacement vit dans la formation addi, déclarée) ; LA PORTE S'ÉTEND AVEC L'INSTRUMENT (l'extension A du profil entre à la porte du jalon au geste qui l'exige : la couverture se démontre, elle ne se décrète pas)

**Le constat qui fonde la décision (05/11/2026, chantier M7-(b), Entrée 152 — le corpus paritaire RV64, la TROISIÈME instanciation de la même couche I).** Quatre leçons du geste, toutes attrapées par les gardes au PREMIER passage (aucune corrigée à la main : l'instrument a tranché, la notation a suivi) : (1) **LA LEÇON imm12** — le verrou du journal (0x3800) vu de l'ancre .bss posée à la BASE de la zone (0x3000) vit à +0x800 = 2048 : HORS imm12 DE UN — le premier `amoswap.d t2, t0, 0x800(s2)` a rendu le REFUS NOMMÉ d'as_rv64 (« hors plage imm12 [-2048, 2047] — l'accès lointain passe par une ancre ») ; la fenêtre s'est posée AU CENTRE de la zone (s2 = base + 0x3400) : le curseur à -0x400, l'arène à -0x3C0, le verrou à +0x400 — tout dans ±2047 ; (2) **LE PIÈGE AMO** — l'ISA AMO adresse [rs1] SANS déplacement (funct5 occupe les bits 31:27, il n'y a PAS de champ imm12 dans ce format) : le premier jet de l'extension assemblait `amoswap.d rd, rs2, 0x400(s2)` en IGNORANT silencieusement le déplacement demandé (l'espèce la plus grave : un octet qui n'est pas celui demandé, sans le dire) — le refus a été posé (AMO sans déplacement ; le déplacement vit dans la formation `addi t2, s2, 0x400`, déclarée et vérifiée) ; (3) **LE RECYCLAGE DE REGISTRE** — s3 portait la fenêtre d'entrée de tcp-07 ET l'arithmétique de longueur de tcp-11 (`addi s3, s3, 4`) : l'oracle structurel a refusé la formation non déclarée (`s3+4 hors données déclarées`) — les rôles ont été dédiés (s1/s2 les fenêtres GLOBALES du corpus, s3 la fenêtre PRIVÉE de tcp-07, s0/s4-s7 les ardoises de travail sauvegardées, t1 le registre du projet, jamais touché) ; (4) **LA PORTE A GRANDI AVEC L'INSTRUMENT** — l'extension A du profil (amoswap.w/d, aq/rl nuls — le verrou tournant du corpus) est entrée dans as_rv64 ET dans la porte du jalon (AVANT 783 → 791 textes, INVERSE 1037 → 1045 encodages) : le claim « la porte couvre l'espace d'encodage légal du profil » est resté VRAI par le geste, pas par décret — les autres AMO (amoadd…) et aq/rl armés vivent hors instrument, la frontière est nommée.

**La règle.** (1) TOUTE fenêtre d'ancrage (paire auipc+addi) est une DÉCLARATION DE PLAN dont la PLACE est contrainte par la portée imm12 : le plan choisit le centre qui couvre la zone (tout déplacement dans ±2047), et la contrainte est PORTEE PAR LE PLAN (documentée au layout, mesurée par l'oracle) — un accès hors plage est un refus nommé de l'assembleur, JAMAIS contourné par un adressage absolu de repli (qui tuerait l'indifférence à la base, la propriété du profil). (2) Les registres sont DÉDIÉS PAR RÔLE dans la lignée : les fenêtres (s1/s2 globales, s3 privée à tcp-07) ne sont jamais des ardoises de travail — les ardoises vivent dans les autres non volatils (s0, s4-s11), sauvegardées dans le cadre ; le recyclage est attrapé par l'oracle structurel (la formation non déclarée), pas par la relecture. (3) Toute EXTENSION de l'instrument (une instruction, un format, une ISA-extension) entre AVEC sa couverture : la porte du jalon est étendue au MÊME geste (les deux directions), et le domaine exclu est NOMMÉ (frontière, jamais un silence) ; une extension qui ne passe pas la porte n'entre pas. (4) Un format d'encodage dont un champ N'EXISTE PAS (AMO sans imm12) REFUSE la demande du champ — jamais un octet silencieux : la valeur appartient à une formation déclarée ailleurs.

**Alternatives rejetées.** Poser l'ancre .bss à la base de la zone et étendre par des calculs absolus (rejeté : l'adressage absolu tuerait la position-indépendance — la fenêtre est le mécanisme du profil) ; tolérer le déplacement AMO en l'ignorant (rejeté : le premier jet l'a fait — c'est un octet qui n'est pas celui demandé, l'espèce la plus grave) ; recycler s3 entre la fenêtre et l'ardoise (rejeté : l'oracle l'a attrapé — les rôles dédiés se vérifient, ils ne se souviennent pas) ; étendre l'assembleur sans étendre la porte (rejeté : la couverture se démontre — 791 + 1045 aux DEUX directions, le claim sinon serait un décret) ; passer les autres AMO sous silence (rejeté : la frontière est nommée — amoswap seul, aq/rl nuls, le corpus n'en porte aucun autre).

**Frontières.** La règle régit les plans d'adressage des lignées RV64 (la place des fenêtres), la dédicace des registres (frag-con la porte), les extensions de l'instrument (la porte grandit avec le domaine) et les formats d'encodage à champs absents (le refus nommé) ; elle ne touche NI le mécanisme des paires (D155/C1 : le site et le LO relativement à SON auipc — inchangés), NI la garde anti-table-x86 (D149 : asm-generic, la parité est sémantique), NI le scellage (le contrôle D146 adapté à l'exécuteur viendra du chantier (c)). Le corpus paritaire RV64 (riscv/corpus, balise 0.8.0-dev.2, sha256 b34a7147…) est né sous ces règles : 12 blocs du patrimoine + corpus-13, la TROISIÈME instanciation de la même couche I (les MÊMES fichiers canoniques unix/I/ — chargés, jamais copiés), l'oracle qemu vert (rituel 6/6 les DEUX lignes octet pour octet, code 0 — la parité § 8.3 PAR EXÉCUTION ; bases forcées VERTES ; falsification 12/12 zéro silence), 1535 verrous structurels, la carte génération 1 au SIXIÈME sel.

## D157 — LE PORT D'UN BLOC EST ÉPROUVÉ PAR SON CHEMIN D'EXÉCUTION RÉEL, JAMAIS PAR SA SEULE LECTURE (l'équivalent RV64 du `mov rdx, rdi` de l'instance x86-64 — le marshalling des arguments du syscall — a été OUBLIÉ au port : tcp-07 passait à mprotect un a2 de débris, la page perdait son bit X et l'exécution FAUTAIT à l'instruction suivante ; le bloc se lisait parfaitement, il se traduisait en un crash — SEUL LE CHEMIN RÉEL le nomme) ; LA PREUVE D'UN CRASH SE MÈNE AU JOURNAL DE L'EXÉCUTEUR (QEMU_STRACE a nommé `PROT_READ|PROT_WRITE|PROT_SEM` : le prot reçu était 0xB, des débris — le strace de l'instrument est une PIÈCE, pas un diagnostic de confort) ; UN SOUS-PROGRAMME QUI APPELLE SAUVE ra (jal écrase le lien — la leçon sr-04 réapprendue : .dire appelait écrire puis rendait vers sa propre boucle) ; CE QUI TRAVERSE UN APPEL VIT EN NON VOLATIL — LA RÈGLE D150 SE RÉAPPREND À CHAQUE GESTE (l'attendu du trafic dans t0, mort au premier appel ; le t0 des refus, recalé deux fois)

**Le constat qui fonde la décision (05/11/2026, chantier M7-(c), Entrée 153 — la démonstration du patch fence.i).** QUATRE défauts d'instrument et d'artefact, tous nommés par les gardes ou par le journal de l'exécuteur, aucun par la relecture : (1) **LE PORT OUBLIÉ** — tcp-07:R4 (riscv) portait `.protger` qui reçoit la protection dans a0, la garde dans t2, assemble l'adresse et la longueur — et ne passe JAMAIS a2 au syscall : mprotect recevait un a2 de débris (0xB = READ|WRITE|SEM observé) ; la page 0x1000 perdait son bit EXÉCUTABLE, le fetch suivant faute (ACCERR) et l'invité mourait en SIGSEGV — LE BLOC SE LISAIT PARFAITEMENT (le structurel, le round-trip, 1537 verrous — tout vert), le crash ne vivait qu'au CHEMIN RÉEL : la démonstration (le demo du patch, 1200 usages) l'a nommé au premier apply ; le strace de l'exécuteur a donné la pièce (`PROT_SEM` — un prot qui n'existe dans AUCUN plan) ; la correction est UNE ligne (`mv a2, t2` — l'équivalent exact du `mov rdx, rdi` de l'instance x86-64), le corpus a été REBUILDÉ (sha ec343b4e… — l'ancien b34a7147… consigné à son époque demeure le record de ce qui fut) ; (2) **LA LEÇON D150 RÉAPPRISE DEUX FOIS** — l'attendu du trafic vivait dans t0 (un VOLATIL) : le premier appel au journal le détruisait, le verdict échouait (l'attendu est passé en s10, non volatil) ; puis le t0 des refus (comparé APRÈS l'appel qui le clobberait) — recalé avant chaque bne : LA RÈGLE EST LA MÊME, L'ESPÈCE CHANGE À CHAQUE GESTE — la garde est le contrat écrit AVANT (D150), la conformité est le re-calage ; (3) **.dire ET ra** — le sous-programme local .dire (l'impression) appelait écrire via jal puis `ret` : ra avait été écrasé par l'appel interne, le ret remontait vers sa propre boucle (bltz/ret en spin — le trace in_asm a nommé la boucle à deux instructions) : le sous-programme qui APPELLE sauve ra (la leçon sr-04, réapprendue au port — le cadre -16/+16 apparié) ; (4) **LES REPRODUCERS IMPROVISÉS SONT UN MARÉCAGE** — trois images roulées à la main pour « isoler le mprotect » ont crashé pour leurs propres défauts (paires mal calculées, prot hors plage) et ont failli faire nommer une réserve d'instrument qui N'EXISTAIT PAS : le mprotect invité fonctionne PARFAITEMENT sous qemu (RWX puis RX, D39 tenu) — l'isolement d'un défaut se mène SUR L'IMAGE DE LA FAMILLE (le builder), jamais sur une image roulée à la main.

**La règle.** (1) UN BLOC PORTÉ N'EST CONFORME QUE CHEMIN RÉEL EXÉCUTÉ : tout port d'un bloc d'une ISA à l'autre exige que le bloc soit EXERCÉ en exécution par au moins un scénario qui traverse son chemin complet (la lecture structurelle, le round-trip et les verrous ne prouvent QUE la graphie — le marshalling des arguments ne vit QUE dans l'exécution) ; un bloc jamais exécuté au labo est un bloc NON ÉPROUVÉ, sa conformité est une lecture, pas une preuve. (2) LE JOURNAL DE L'EXÉCUTEUR EST UNE PIÈCE : QEMU_STRACE (et le trace in_asm) s'archivent comme témoin quand un défaut se présente — le strace nomme les arguments RÉELS des syscalls (PROT_SEM n'est dans aucun plan : la pièce désigne le marshalling, pas le service). (3) TOUT sous-programme local qui effectue un appel interne sauve ra AVANT l'appel et le restaure avant son ret (jal écrase le lien — la leçon sr-04 est une règle de la FAMILLE, pas de la sonde seule). (4) LA RÈGLE D150 (jamais un volatile qui traverse) SE VÉRIFIE À CHAQUE GESTE PAR ÉCRITURE PRÉALABLE : le registre porteur d'un attendu est nommé DANS LE CONTRAT DU BLOC (s10 ici), jamais laissé au choix du geste — et tout comparateur post-appel est recalé entre l'appel et la comparaison.

**Alternatives rejetées.** Déclarer tcp-07 conforme sur la lecture structurelle (rejeté : le marshalling a0→a2 ne vit dans AUCUNE lecture — 1537 verrous verts sur un bloc qui crashait au premier appel : l'espèce exacte du faux vert) ; nommer une réserve d'instrument sur qemu (rejeté : les reproducers crashaient pour leurs propres défauts — le mprotect invité marche, la réserve aurait été un mensonge d'instrument) ; tolérer le spin de .dire comme un défaut cosmétique (rejeté : le spin est un HANG — l'espèce la plus dure, un vert muet éternel) ; recalé t0 « une fois pour toutes » au début du bloc (rejeté : recalé AVANT CHAQUE comparaison — le clobber est répété, la défense aussi).

**Frontières.** La règle régit les PORTS de blocs entre ISA (le marshalling des arguments de service), les sous-programmes locaux (le cadre ra), les registres porteurs d'attendus (D150) et la discipline d'isolement des défauts (jamais d'image roulée à la main — la famille du builder) ; elle ne touche NI la réserve instrumentale D149 (nommée dans chaque verdict — TCG, noyau et syscalls réels), NI la frontière code 5 (le service refuse — STRUCTURALE sous qemu : l'hôte accorde RWX sur mapping privé, la branche fail-closed vit dans le bloc), NI le périmètre mono-fil (fiche § 5 : portée de fence.i = le cœur courant). La correction de tcp-07 (une ligne) et le rebuild du corpus (sha ec343b4e…) sont consignés à l'Entrée 153 ; le scellage 0.8.0-rc.1 a exigé le chemin réel VERT AVANT la balise (le verrou multi-profils, le D146 par trace, la conformité 7/7 — la suite EXÉCUTANT la démonstration).

## D158 — L'EXPORT DE CONTINUITÉ PORTE SA GÉOMÉTRIE ET SES PARAMÈTRES PUBLICS (l'import aux cinq étapes est AUTO-PORTANT : la table id/offset/taille/empreinte par artefact et la dérivation de chaque carte — sel Argon2id, contexte HKDF, génération — vivent AU MANIFESTE chiffré+signé ; l'import ne doit au dépôt QUE la clé publique, recoupement et non dépendance) ; UNE CARTE D'ÈRE PASSÉE NE SE TRANSPORTE PAS (les cartes des ères antérieures de la phrase gardent des signatures valides mais des fragments indéchiffrables — l'état scellé COURANT d'un profil vit dans sa DERNIÈRE carte de l'ère courante) ; L'INSTRUMENT D'UN TERRAIN VIT DANS SON KIT (quand le prérequis du run est un instrument absent des machines, le kit l'embarque — binaire statique, version ET md5 consignés au témoin : un instrument remplacé en silence est un refus nommé) ; QEMU-USER EXIGE LE BIT EXÉCUTABLE DE L'IMAGE INVITÉE (« Exec format error » sans lui — le scénario terrain le RÉTABLIT, geste nommé : le chmod ne touche aucun octet de contenu) ; LES LIGNÉES HOMONYMES SE CHARGENT PAR CHEMIN ABSOLU (unix/ et riscv/ portent layout.py et carte_corpus.py homonymes — sys.path écrase, le premier import gagne et le second rend le premier ENCORE : tout multi-lignée charge par importlib à chemins absolus)

**Le constat qui fonde la décision (05/11/2026, chantier M7-(d), Entrée 154 — l'export multi-profils + le kit terrain).** CINQ espèces nommées par le geste, chacune attrapée aux épreuves et jamais par la relecture : (1) **L'IMPORT QUI DÉPEND DU DÉPÔT N'EST PAS UN IMPORT** — la première forme du vérificateur reprenait le modèle M1 (lire la géométrie depuis build_m1, les dérivations depuis les modules du dépôt) : sur un poste nu, l'import échoue faute de dépôt, l'anti-enfermement (§ 17.3) meurt ; la table de géométrie et les paramètres PUBLICS de dérivation (le sel Argon2id et le contexte HKDF sont publics par conception — la phrase reste le seul secret) portés au manifeste chiffré+signé rendent l'import AUTO-PORTANT, et la preuve d'équivalence se joue au geste même : la dérivation portée déchiffre les MÊMES clairs que les modules du dépôt ; la clé publique demeure EXTERNE au conteneur (recoupée au dépôt quand il existe — un conteneur auto-signé seul porte la réserve nommée). (2) **LES CARTES D'ÈRES PASSÉES** — le premier geste a voulu transporter m0/carte et m1/carte (le modèle M1) : leurs signatures Ed25519 sont valides mais leurs fragments sont indéchiffrables avec la phrase COURANTE (les réinitialisations D27/D30 — la 4e au M3) ; constat sur pièces : HUIT cartes de l'ère courante (m3/m4/m5/terrain + les quatre M6/M7), toutes à UNE clé D27 ; l'export transporte l'état scellé COURANT de chaque profil (win : m5/carte, les 52 blocs de la pile dans proxy.exe 0.6.0 — la lignée vit dans l'artefact courant), les cartes d'ère passée demeurent l'histoire du dépôt. (3) **L'INSTRUMENT EMBARQUÉ** — le terrain M7 exige qemu-riscv64, absent des machines : la promesse « aucun outil nouveau » du m6d ne pouvait pas se tenir ; le kit embarque le binaire STATIQUE (aucun paquet, aucun réseau, aucun root), sa version et son md5 consignés au TÉMOIN du run ; si l'environnement fournit le sien ($QEMU_RISCV64, PATH), il est identifié de même — mais l'instrument du KIT ne se remplace pas en silence (md5 asserté). (4) **LE BIT EXÉCUTABLE DE L'IMAGE INVITÉE** — l'épreuve d'extraction vierge a échoué au premier rituel : qemu-user 10.0.13 REFUSE l'image sans bit X (« Exec format error », 83 o de refus) alors que l'extraction zip du bac NE RESTAURE PAS les permissions (le zipfile de ce Python n'applique pas le chmod des external_attr — le kit m6d connaissait déjà l'espèce pour le natif) : le scénario RÉTABLIT le bit des artefacts et de l'instrument, gestes NOMMÉS au journal, et les empreintes de fin de run re-prouvent que le chmod n'a touché aucun octet de contenu. (5) **L'HOMONYMIE DES LIGNÉES** — le constat des frag-bld a rendu QUATRE FOIS le module unix pour quatre étiquettes riscv/unix : sys.path portait riscv/ PUIS unix/, le second `import carte_corpus` rend le PREMIER module encore (sys.modules garde la main) — depuis, tout multi-lignée charge ses modules par importlib à chemins ABSOLUS sous des noms distincts.

**La règle.** (1) TOUT export de continuité porte au manifeste : la table de géométrie (id, offset fichier, taille, empreinte) de CHAQUE artefact à blocs, les paramètres publics de dérivation de CHAQUE carte transportée, les versions par profil — l'import s'exécute sur un poste nu avec la phrase seule (la clé publique recoupée par un canal externe) ; la preuve d'équivalence dérivation-portée ↔ modules-du-dépôt se joue À CHAQUE export. (2) L'export transporte EXCLUSIVEMENT des cartes de l'ère courante de la phrase — l'état scellé courant d'un profil est sa dernière carte vérifiable de bout en bout ; transporter une carte d'ère passée serait une pièce non vérifiable (sa signature passe, son fragment ne s'ouvre pas : la moitié d'une preuve n'est pas une preuve). (3) Le kit d'un terrain dont le prérequis est un instrument absent EMBARQUE l'instrument (statique de préférence) et le consigne au témoin (version + md5) ; l'instrument de l'environnement reste admis, identifié de même ; l'instrument du kit ne se remplace pas en silence. (4) Un scénario terrain qui exécute des fichiers par un instrument RÉTABIT leurs bits exécutables si perdus (geste nommé au journal) et re-prouve les empreintes après le run — le chmod n'est jamais une modification de contenu. (5) Le code qui touche DEUX lignées du dépôt charge leurs modules homonymes par chemins absolus sous des noms distincts — un import par sys.path entre lignées est une faute d'instrument (le module rendu n'est pas celui que l'étiquette nomme).

**Alternatives rejetées.** Transporter les cartes m0/m1 pour fidélité au modèle M1 (rejeté : leurs fragments ne s'ouvrent pas avec la phrase courante — l'export doit être VÉRIFIABLE de bout en bout, pas historique) ; exiger du développeur l'installation de qemu par sa distribution (rejeté : un prérequis d'installation est une source de divergence d'instrument ET un droit root pour rien — le statique embarqué élimine les deux) ; laisser le scénario échouer sur le bit X perdu avec un message (rejeté : le bit se perd PARTOUT où l'extraction ne restore pas les permissions — le rétablissement nommé est le geste honnête, l'échec serait un faux obstacle) ; une seconde clé de conteneur par profil (rejeté : UNE phrase, UN sel export dédié, HKDF par contexte — la dérivation est déjà hiérarchique, la multiplier serait du bruit) ; l'oracle exporté avec le conteneur (rejeté : D1 — éphémère, régénéré depuis I à l'arrivée, jamais un artefact empoisonnable persistant).

**Frontières.** La règle régit les EXPORTS de continuité (le manifeste auto-descent), les KITS terrain (l'instrument embarqué et consigné), les scénarios qui exécutent des fichiers (le bit rétabli, geste nommé) et le code multi-lignées du dépôt (les imports par chemin absolu) ; elle ne touche NI la réserve instrumentale D149 (TCG, noyau et syscalls réels — nommée dans chaque verdict), NI la règle 3-2-1 (le conteneur chiffré se stocke n'importe où, le coffre Drive en reçoit une copie), NI le scellage final (la 0.8.0 attend le run terrain du développeur, le recoup sur pièces et --sceller-final — modèle m6d). Les cinq espèces sont consignées à l'Entrée 154 avec leurs pièces (l'épreuve d'extraction vierge, le traceback de l'homonymie, le refus « Exec format error »).

## D159 — LA REPRISE D'UN POSTE SE MÈNE AUX MIROIRS, JAMAIS À LA MÉMOIRE (quand le poste de laboratoire est restauré à un état antérieur — perte de l'arbre de travail non commité — l'état VRAI du projet vit dans les miroirs externes consignés : le dépôt GitHub porté à la pointe par la passation D141, le coffre Drive pour les kits et les pièces ; la reprise est un FETCH + un RESET à la POINTE CONSIGNÉE, jamais une reconstruction de mémoire ; les instruments gitignorés se réinstallent par leurs PROCÉDURES du dépôt, l'identité constatée par empreinte ; ce qui n'a jamais été consigné est perdu par principe)

**Le constat qui fonde la décision (05/11/2026, le geste final M7-(d), Entrée 155 — le run terrain recoupé, la finale 0.8.0 scellée).** En ouverture du geste (le message du développeur « les preuves sont dans le dossier drive /test »), le poste de laboratoire s'est révélé RESTAURÉ à un instantané antérieur : l'arbre local portait l'état M6-(c) (passation 402508f), le worklog s'arrêtait à la Task 65, le JOURNAL à l'Entrée 147, DECISIONS à D152 — TOUT le jalon M7 (quatre chantiers, Entrées 150-154, D155-D158, Tasks 68-72) était ABSENT du disque, et avec lui les scripts de sonde du run écrits après la dernière passation. La doctrine « sur pièces, jamais sur mémoire » appliquée AU POSTE LUI-MÊME : (1) l'état réel établi par `ls-remote` — GitHub pointait sur `cc56930`, EXACTEMENT la pointe consignée par la dernière passation D141 (le bundle déposé au miroir portait cette même pointe, ASSERTÉE avant dépôt) ; (2) l'arbre ré-établi par `fetch` + `reset --hard` à cette pointe — les seuls écarts locaux étaient des BITS DE MODE (644→755, artefacts de la restauration), zéro changement de contenu ; (3) l'instrument qemu-riscv64 réinstallé par SA PROCÉDURE du dépôt (`riscv/outils/installer_qemu.sh`, le paquet statique Debian 10.0.13) et recoupé par empreinte : md5 `bae5a36f…` IDENTIQUE à l'instrument EMBARQUÉ du kit — le même instrument au laboratoire et au terrain, la réserve D149 inchangée ; (4) les dépendances Python réinstallées (pynacl, keystone-engine, capstone — le bac livré nu) ; (5) les preuves du run lues AU COFFRE (le trio complet, md5 contrôlés par pièce AVANT toute interprétation) — le coffre est la source, jamais la copie locale. RIEN du jalon ne s'est perdu : la cadence « une passation par geste de jalon » (leçon D141 : aucune dette n'accumule) avait poussé chaque geste vers les miroirs AU FIL DU JALON — c'est précisément le pari de D141, tenu au moment où il fallait le tenir.

**La règle.** (1) TOUT écart entre l'état local et l'état attendu se tranche par les PIÈCES EXTERNES : `ls-remote` d'abord, le log local n'est JAMAIS une preuve d'état courant ; un instantané restauré se constate (worklog, JOURNAL, DECISIONS, `git log` recoupés ENTRE EUX) avant tout geste. (2) La reprise d'un poste restauré est un FETCH + un RESET à la POINTE CONSIGNÉE (la passation nomme la pointe du geste ; le bundle du miroir la porte ASSERTÉE) — une divergence entre la pointe consignée et la pointe distante se traite et se NOMME avant tout geste : un reset « au jugé » vers une pointe non consignée serait une rétro-écriture. (3) Les instruments gitignorés ont des PROCÉDURES dans le dépôt (l'installation est une pièce — le constat fiche § 10) : la réinstallation passe par elles et l'empreinte est CONSTATÉE après (un instrument divergent de son consigné est un refus nommé — la règle D158-(3) au labo même). (4) Ce qui n'a jamais été commité ni déposé est PERDU PAR PRINCIPE : le travail d'un geste en cours se consigne au fur et à mesure (triple consignation), jamais en fin de session seulement — les scripts de sonde du run sont morts avec l'instantané et ont été RE-ÉCRITS, aucune pièce ne dépendait d'eux.

**Alternatives rejetées.** Reconstruire le jalon de mémoire (rejeté : la mémoire n'est pas une pièce — l'exactitude mot pour mot des consignations et des empreintes ne se re-crée pas, elle se FETCH ; une reconstruction serait une rétro-écriture déguisée) ; compter sur le bac à sable comme stockage durable (rejeté : constaté au geste même — il se restaure à un instantané antérieur sans avertissement, seuls les MIROIRS consignés font foi) ; dupliquer les bundles dans /test pour « doubler » la sauvegarde (rejeté : le miroir dédié TRIADE-sauvegarde-git/ est la place des bundles, /test est le coffre des pièces — D143 ; la redondance utile est GitHub + miroir, déjà tenue) ; recopier les pièces du coffre vers le dépôt (rejeté : les pièces vivent au coffre et dans download/ non committé, md5 contrôlés à CHAQUE lecture — D99 : zéro mélange).

**Frontières.** La règle régit la REPRISE de poste et l'établissement de l'état avant un geste ; elle ne touche NI la passation D141 (la cadence demeure « une passation par geste de jalon » — la finale 0.8.0 scellée reçoit la sienne, série 080), NI les scellés (aucune carte ni artefact n'a bougé — le jalon entier a été re-constaté vert APRÈS reprise : le verrou multi-profils, le contrôle D146, la conformité 7/7 exécutés AU geste de scellage même), NI le coffre (lecture seule pour le recoup — la clôture D143 est un déplacement nommé, jamais un jet), NI la réserve instrumentale D149 (le réinstallé est l'IDENTIQUE par empreinte). L'événement est consigné à l'Entrée 155 avec ses pièces (ls-remote, le reset, les md5).

## D160 — L'ÈRE D'APRÈS M7 S'OUVRE PAR LA FONDATION, PAS PAR LA PIÈCE LA PLUS SPECTACULAIRE (l'ordre des familles est syscalls directs → TLS 1.3 pur → profils additionnels : le premier est la FONDATION I/O du second — une pile TLS pure qui émettrait encore par l'IAT userland garderait la surface de hook qu'elle prétend éliminer ; chaque addition s'appuie sur des résultats mesurés, la règle du plan) ; LE JALON M8 NAÎT SUR LE PROFIL WIN (le domaine `sys` créé au registre figé, la lignée m8/, la charte des syscalls directs à HUIT règles, la balise 0.9.0 au premier build — geste de BUILD jamais scellage) ; LE SSN EST UNE DONNÉE, JAMAIS UN OCTET DE CODE ; LE MOTIF DU STUB EST VÉRIFIÉ AVANT TOUTE EXTRACTION (un stub divergent = refus nommé — la contre-mesure du hook est un chantier futur, jamais une contrebande) ; LA COUCHE I ÉCRITE-AVANT-CODE PRÉCÈDE TOUT OCTET (modèle D77) ; L'EXPORT DE CONTINUITÉ 0.8.0 REFERME L'ÈRE M6/M7 AVANT L'OUVERTURE (l'état protocole qui quitte le poste porte la carte 0.8.0)

**Le contexte qui fonde la décision (05/11, « continue »).** Le jalon M7 est franchi (Entrée 155 : le run terrain vert sur pièces, le recoup labo 29/29, la finale 0.8.0 scellée — le programme M6/M7 accompli) et le worklog annonçait « les chantiers d'après M7 attendent la décision du développeur ». La demande « continue » du 05/11 EST cette décision : l'ère s'ouvre. Le plan nommait trois familles « volontairement hors périmètre courant afin que chaque addition s'appuie sur des résultats mesurés » (spec, fin) : le bloc optionnel de syscalls directs, TLS 1.3 pur en blocs scellés, les profils additionnels (`aarch64-macos-macho`, `wasm32-wasi`). La présente décision LÈVE la clause NOMMÉMENT pour la PREMIÈRE famille ; les deux autres demeurent hors périmètre jusqu'à leur ouverture (une décision propre chacun — jamais un ouvre-tout). Deux gestes accompagnent l'ouverture : L'EXPORT DE CONTINUITÉ 0.8.0 (le geste dédié annoncé à l'Entrée 155 — le conteneur régénéré porte la carte 0.8.0 scellée, l'import à sec et les rituels VERTS sur les octets transportés, la copie poussée au coffre racine : l'ère qui s'ouche laisse le poste PROPRE) et LA COUCHE I DU DOMAINE sys ÉCRITE-AVANT-CODE (m8/I/ : le README à la charte, les TROIS spécifications sys-01/sys-02/sys-03, génération 8, blocs g9xxxx — le contrat précède l'octet, R2).

**La règle.** (1) **L'ordre des familles est la fondation d'abord** : syscalls directs (le jalon M8, la lignée m8/, le domaine `sys` sur le profil win) AVANT TLS 1.3 pur AVANT les profils additionnels — chaque famille s'appuie sur les résultats MESURÉS de la précédente ; ouvrir par la pièce la plus spectaculaire construirait la cryptographie pure sur la surface d'appel qu'elle prétend éliminer. (2) **Le jalon M8 est le domaine sys** : l'émetteur (sys-01 — le trombone ABI : rcx→r10, syscall, ret, AUCUN prologue de pile car le noyau lit [rsp+0x28] de l'APPELANT), le résolveur (sys-02 — l'EAT de ntdll LUE directement : les trois tables, la marche BORNÉE par NumberOfNames, la comparaison par libc-04 l'héritage scellé, JAMAIS un appel — le bloc qui lit n'émet pas), l'usage réel (sys-03 — la twin de hello-02 par NtWriteFile : neuf arguments, la ligne CITÉE du fixture M0, zéro IAT — la preuve STRUCTURELLE). La charte à HUIT règles (m8/I/README.md) lie les trois spécifications. (3) **Le SSN est une DONNÉE, jamais un octet de code** : aucun numéro de service gravé — les numéros varient par build de Windows, une constante gravée serait un mensonge par build, faux en silence sur tout terrain d'un autre build ; le numéro vient du résolveur au geste même, lu de ntdll SUR LA MACHINE qui exécute ; le labo prouve sur FIXTURES ntdll synthétiques (le modèle différentiel M4/M5), le terrain mesure le VRAI (le kit du chantier (d), modèle m6d/m7d — le run du développeur, les preuves au coffre, le recoup sur pièces). (4) **Le motif du stub est vérifié avant toute extraction** : les quatre octets 4C 8B D1 B8 (mov r10, rcx ; mov eax, imm32 — la graphie des stubs Windows 10/11 x64) confrontés AVANT de lire l'imm32 à +4 ; toute divergence = refus nommé (hook ou ère inconnue), JAMAIS une heuristique de secours — la contre-mesure du hooking est un CHANTIER FUTUR NOMMÉ, jamais une contrebande. (5) **La couche I précède tout octet** (D77) : le plan d'adressage naît AVEC la couche (m8/layout.py — la section .text5 préfigurée 0xA000-0xBFFF, les constantes MOTIF_STUB/PE/EAT en source unique, la table des SEPT verdicts, les versions 0.9.0-dev.1/0.9.0 ; l'héritage m5 CHARGÉ PAR CHEMIN ABSOLU — la leçon D158 appliquée dès la naissance). (6) **Le registre figé s'étend** : le domaine `sys` est créé, réservé M8 — un identifiant n'est jamais réutilisé. (7) Les chantiers du jalon : (a) la couche I (LA PRÉSENTE — accomplie) ; (b) les blocs notés-mesurés-prouvés au harnais (la notation à la main via auteur.py, le round-trip, le différentiel sur FIXTURES ntdll, la falsification) ; (c) le build 0.9.0-dev.1 (la composition .text5 sur le corps 0.6.0 INTACT, la carte génération 8, l'oracle structurel — la règle AUCUN IAT PAR BLOC sys) ; (d) le terrain (le kit au coffre /test, le run du développeur sur SA machine, le recoup sur pièces — la finale 0.9.0 attend le vert).

**Alternatives rejetées.** Ouvrir par TLS 1.3 pur (rejeté : la pièce la plus spectaculaire d'abord construirait la cryptographie sur l'IAT userland — la surface de hook demeurerait SOUS la nouvelle œuvre ; la fondation d'abord, chaque addition sur résultats mesurés) ; ouvrir par les profils additionnels (rejeté : l'universalité étendue avant la souveraineté complète inverserait la logique du programme — les nouveaux profils hériteraient de l'IAT) ; graver les SSN par build de Windows (rejeté : un mensonge par build — la table serait fausse en silence sur tout terrain d'un autre build ; le domaine ne connaît pas le terrain, il le LIT) ; l'heuristique de secours devant un stub croché (rejeté : le contourner en silence serait la contrebande exacte que la règle 4 interdit — la contre-mesure du hooking sera son PROPRE chantier, nommé, prouvé) ; un émetteur à prologue (rejeté : le noyau lit la pile [rsp+0x28] AU MOMENT du syscall — un mot poussé décalerait TOUS les arguments de pile ; le trombone n'a pas de cadre, l'invariant I3 de sys-01) ; ouvrir les TROIS familles d'un coup (rejeté : « chaque addition s'appuie sur des résultats mesurés » — la clause du plan n'est pas décorative, elle est l'ordre de preuve).

**Frontières.** La présente décision n'est NI un scellage NI un build : AUCUNE balise ne bouge (win 0.6.0, linux 0.7.0, riscv 0.8.0 — INTACTES ; la 0.9.0-dev.1 viendra du premier build M8 au chantier (c)) ; le corps hérité 0.6.0 ne bouge pas d'un octet (R7 — .text5 est une section NOUVELLE, modèle .text3/.text4) ; la clause spec « hors périmètre courant » est levée NOMMÉMENT pour la seule famille syscalls directs (TLS 1.3 pur et profils additionnels attendent leur décision propre) ; la PEB-walk (trouver ntdll sans IAT) et la contre-mesure du hooking sont des CHANTIERS FUTURS NOMMÉS (en l'état : la base est fournie par l'appelant, le stub divergent est un refus) ; l'export de continuité demeure un geste PAR ère (le conteneur 0.8.0 est celui de l'ère M6/M7 close — le prochain naîtra de l'ère 0.9.0). Les pièces de l'ouverture : m8/I/ (README + charte + trois spécifications), m8/layout.py, le registre figé étendu (m0/I/README.md), le conteneur TRIADE-continuite-multiprofils-0.8.0-20261105T044932Z.bin au coffre.

## D161 — LES SLOTS DU DOMAINE `sys` ARRÊTÉS SUR LES LONGUEURS RÉELLES DES NOTATIONS (la mesure auteur décide — D47/D79 rejoués : la préfiguration 0xA000/0xA400/0xB000 n'était pas un droit) ; LES FIXTURES .rdata DU DOMAINE ARRÊTÉS DANS LA ZONE VIERGE DU SCELLÉ 0.6.0 (le nom @0x2EC0, la ligne de hello-02 @0x2ED0, la borne @0x2F00 — le corps ne bouge d'AUCUN octet R7) ; LES TROIS ERRATA DE LA COUCHE I CORRIGÉS NOMMÉMENT AVANT LA NOTATION (memcmp est libc-02 jamais libc-04 ; « NtWriteFile » mesure 11 octets jamais 10 ; le padding de slot de la lignée est NOP 0x90 jamais int3) ; LA SÉPARATION VERDICTS/SSN EST STRUCTURELLE (les verdicts de vrais négatifs 64 bits signe-étendus, les SSN zéro-étendus — jamais de collision)

**Le contexte qui fonde la décision (05/11, chantier M8-(b)).** La couche I du domaine `sys` était née écrite-avant-code (D160, Entrée 156) : la charte à huit règles, les trois spécifications, le plan d'adressage PRÉFIGURÉ — « les RVA et tailles définitifs seront ARRÊTÉS au chantier (b) sur les longueurs réelles des notations (modèle D47/D79 : la mesure auteur décide, la préfiguration n'est pas un droit) ». Le chantier (b) a produit les notations (à la main, auteur.py, keystone assemble — rien d'autre), les a MESURÉES, et la mesure décide : sys-01 SIX octets, sys-02 293, sys-03 164. La préfiguration s'incline.

**La règle.** (1) **Les slots arrêtés** : sys-01 @ **0xA000** slot **0x40** (padding 58), sys-02 @ **0xA040** slot **0x140** (padding 27), sys-03 @ **0xA180** slot **0xC0** (padding 28) — tassés depuis 0xA000 (D8 : multiples de 64, alignés 16, padding >= 16), la réserve contiguë **0xA240-0xBFFF** (7 488 o) porte la croissance du domaine (sys-04 et suivants ; TLS 1.3 pur attend sa décision propre, D160). (2) **Les fixtures .rdata du domaine arrêtés dans la zone VIERGE 0x2EB0-0x2FFF du scellé 0.6.0** (vérifiée sur pièces au geste : 336 octets NULS dans proxy.exe après la borne de marche M5 R_BORNE_M5) : le span-nom « NtWriteFile » @ **0x2EC0** (11 octets, AUCUN NUL — P1 de sys-02 est un SPAN, jamais une terminaison supposée), la LIGNE de hello-02 @ **0x2ED0** (34 o dont NUL, byte-exact le MESSAGE de m0/build_m0.py — la twin ÉMET ces octets, jamais une seconde copie : I4 de sys-03), la borne @ **0x2F00** (fail-closed, miroir D95 — le prochain fixture pose là, jamais au-delà sans arrêt nommé). Le corps scellé ne bouge d'AUCUN octet (R7) : la zone VIERGE reçoit les nouveaux. (3) **Les trois errata de la couche I, corrigés nommément AVANT la notation** : memcmp est **libc-02** (b20002 — le registre figé m1/I/README.md fait foi), la couche I citait libc-04 (itoa) ; « NtWriteFile » mesure **11 octets** (N-t-W-r-i-t-e-F-i-l-e — la mesure sur pièces fait foi), la couche I disait 10 ; le padding de slot de toute la lignée win est **NOP 0x90** (build_m0.py : `octets + b"\x90" * pad` — int3 est la convention des zones RÉSERVÉES inter-blocs), la couche I disait int3. Aucun octet n'avait encore été écrit sur les citations fausses : la correction précède l'octet, chaque erratum consigné DANS le fichier de la couche I qu'il corrige. (4) **La séparation verdicts/SSN est structurelle** : les verdicts du domaine sont de VRAIS négatifs 64 bits (`mov rax, -N` signe-étendu), les SSN des imm32 zéro-étendus (`mov eax, [rdx+4]`) — un SSN à bit 31 posé reste POSITIF en 64 bits, jamais confondu avec un verdict ; le test en est fait au harnais (le cas pathologique 0x80000001). (5) **La preuve au harnais sur FIXTURES ntdll synthétiques** (le modèle différentiel M4/M5) : le labo ne possède aucun vrai ntdll, n'en prétend aucun et NE DEVINE JAMAIS le SSN du terrain — les fixtures forgées (PE32+ minimales mais bien formées : l'hostilité vit dans les noms, les stubs, les bornes, jamais dans des pointeurs fous) font la preuve ; le VRAI ntdll se lira au terrain (chantier (d), modèle m6d/m7d). Le bilan du premier passage complet : **61 contrôles · 61 VERTS** (round-trip + concordance au plan ; le trombone au noyau simulé ; le résolveur et ses SIX verdicts nommés ; LA TWIN au différentiel — la MÊME ligne par les DEUX chemins octet pour octet ; le fuzzing à trois graines ; les QUINZE mutations de falsification attrapées, les témoins intacts verts).

**Alternatives rejetées.** Garder la préfiguration 0xA000/0xA400/0xB000 (rejeté : D47/D79 — la préfiguration n'est pas un droit, la mesure décide ; le tassement laisse 7 488 o contigus à la croissance) ; poser les fixtures dans une section nouvelle (rejeté : la zone vierge 0x2EB0-0x2FFF du .rdata EXISTANT suffit — aucune section de plus, aucun octet du scellé déplacé) ; recopier la ligne de hello-02 dans le bloc (rejeté : I4 — une seconde copie serait une divergence d'observable en sursis ; la twin CITE par déplacement) ; un NUL après le span-nom (rejeté : P1 de sys-02 est un SPAN — poser une terminaison supposerait ce que le contrat interdit de supposer) ; corriger les errata SILENCIEUSEMENT (rejeté : la doctrine — sur pièces, jamais sur mémoire ; chaque coquille est NOMMÉE dans le fichier qu'elle corrompait, la lignée peut relire le geste) ; graver les SSN des fixtures dans le modèle (rejeté : le modèle dérive de la couche I et du plan, JAMAIS des octets de la notation — deux sources de vérité seraient une de trop).

**Frontières.** La présente décision est un ARRÊT D'ADRESSAGE, NI un build NI un scellage : AUCUNE balise ne bouge (win 0.6.0 / linux 0.7.0 / riscv 0.8.0 — INTACTES ; la 0.9.0-dev.1 viendra du premier build M8 au chantier (c), geste de BUILD) ; le corps scellé 0.6.0 ne bouge pas d'un octet (R7) ; les octets des fixtures .rdata seront POSÉS au build (c) dans la zone vierge (les adresses sont arrêtées, la pose attend le bâtisseur) ; le labo ne connaît pas le SSN du terrain (les fixtures synthétiques, la frontière du README) ; TLS 1.3 pur et les profils additionnels HORS PÉRIMÈTRE (une décision propre chacun) ; la PEB-walk et la contre-mesure du hooking CHANTIERS FUTURS NOMMÉS. Les pièces de l'arrêt : m8/notation/ (les TROIS notations explicites + brouillons), m8/outils/auteur.py, m8/harnais_sys.py, m8/layout.py (arrêté), m8/I/ (les errata consignés), les empreintes au harnais (19e24b48… graine 20261105, re-jouée 424242/777).

## D162 — LA CÉRÉMONIE DU SCEAU I DE L'ÈRE M8 EST EXIGÉE AVANT TOUT BUILD (le garde-sceau D87 NOMME la dette : le registre figé m0 fut étendu au M8-(a) SANS re-signature — un diff d'intention non signé ; la clé hors-ligne du développeur est requise, le labo ne signe JAMAIS à sa place) ; LA TABLE DU SCEAU ÉTENDUE À L'ARBRE m8 (le domaine sys — sceau_I.py n'est pas signé lui-même : aucune cascade) ; LES OFFSETS FICHIER DE L'ÈRE ARRÊTÉS (.text5 raw 0x8E00, taille 0xAE00 — les sept en-têtes tiennent dans la marge 0x400, le décalage de packaging D94 n'est pas rejoué) ; LE BUILD 0.9.0-dev.1 ÉCRIT, SES COMPOSANTS VÉRIFIÉS SUR PIÈCES DÉTACHÉES, AUCUN ARTEFACT AVANT LA CÉRÉMONIE

**Le contexte qui fonde la décision (05/11, chantier M8-(c)).** Le chantier (b) avait livré les trois notations prouvées (Entrée 157, D161). Le chantier (c) — le build — commence par LE GARDE (le modèle build_m5 : « les chaînes de build appellent garde() et refusent un arbre divergé », D87). Au premier appel, le garde REFUSE : l'arbre m0 a divergé (fichier modifié : README.md — code 10, « diff d'intention non signé »). La mesure sur pièces : le M8-(a) (D160 règle 6 : « le registre figé s'étend — le domaine sys est créé, réservé M8 ») a muté m0/I/README.md sans cérémonie de re-signature ; les spécifications hello-01/02/03 sont INTACTES (seul le registre diverge du manifeste signé à la cérémonie 0.6.0 du 04/11) ; l'arbre m8 — la couche I du domaine, avec ses errata D161 — n'a jamais été signé (l'arbre m5 lui-même ne le fut qu'à la cérémonie de SON scellage). La dette est née au M8-(a), elle est échue au premier geste du build : le sceau fait exactement son travail.

**La règle.** (1) **La cérémonie de l'ère M8 est le préalable de tout build** : la remise du développeur (SA clé Ed25519 hors-ligne, D87 — le même geste que la remise de 11 lignes du 04/11) porte AU MINIMUM **m0** (le registre figé étendu — les specs hello intactes, seul le README à re-signer) et **m8** (le domaine sys). La charge est PRÉPARÉE (`sceau_I.py preparer` → v06/sceau-I/a-signer.txt, 12 arbres, les empreintes vivantes) ; le dépôt suit la remise (`sceau_I.py deposer signatures-I.txt --cle cle-publique-I.txt` — l'atomicité de cérémonie : clé, signatures et manifestes basculent ensemble ou pas du tout). (2) **Le labo ne signe jamais à la place du développeur** : la clé de TEST (lab, D105) DÉCLASSERAIT l'état « réelle » du dépôt — une régression de preuve, refusée ; aucune clé inventée ; le refus nommé du garde est la seule réponse honnête tant que la remise n'est pas déposée. (3) **La table du sceau s'étend à l'arbre m8** (`m8 : proxy.exe (domaine sys, syscalls directs), sys.1`) : sceau_I.py n'est PAS couvert par l'arbre v06 (CF2/CF3/README seulement) — l'extension de la table ne diverge AUCUN arbre signé, aucune cascade. (4) **Les offsets fichier de l'ère sont arrêtés** (m8/layout.py, la source unique — modèle D94) : .text5 raw **0x8E00** (la 7e section vit après .text4, les SIX premières raw inchangées), taille de fichier **0xAE00** ; les SEPT en-têtes (608 o) TIENNENT dans la marge SizeOfHeaders 0x400 — le décalage de packaging D94 n'est PAS rejoué, aucun octet hérité ne bouge. (5) **Le build est écrit et vérifié par pièces détachées, aucun artefact avant la cérémonie** : le garde ARMÉ en tête de construire/verifier (le refus CONSTATÉ au geste, avec la notice de cérémonie) ; l'héritage re-vérifié de bout en bout (M3 524 + M4 492 + M5 312 verrous, l'image M5 composée == le scellé 0.6.0 OCTET PAR OCTET, sha c1e46fb0… — la carte génération 7 scellée prouve ces octets) ; l'oracle structurel M8 (54 verrous — LA RÈGLE AUCUN IAT PAR BLOC sys, le site syscall unique, le motif AVANT l'imm32, l'ordre résoudre-puis-émettre) ; la composition (.text5 + les fixtures dans la zone vierge + la version 0x00090001 : geste de BUILD jamais scellage) ; la validation PE (7 sections, imports inchangés, portes R10+M5) ; la preuve R7 (41 blocs hérités octet-identiques, les trouées du domaine vierges des deux côtés) ; **l'exe composé 44 544 o, sha256 1492b0bc0792e1ab…, re-constaté identique (le déterminisme)** ; les TROIS oracles appelés depuis le build (M4/M5 héritage + le harnais M8 : 61 contrôles sur les blobs du build) ; la carte génération 8 prête (m8/carte_m8.py — les primitives testées à blanc dans un répertoire temporaire : JAMAIS de carte avant son build ; la clé publique e9cd8c549485… : LE TÉMOIN NE BOUGE PAS, la graine durable D144). AUCUN fichier m8/proxy.exe, AUCUNE carte déposée : l'artefact naîtra de construire() quand le garde passera.

**Alternatives rejetées.** Contourner le garde (rejeté : le fail-closed est la doctrine — un garde contournable ne serait pas un garde ; le refus nommé EST le résultat du chantier) ; signer avec la clé de test du lab (rejeté : déclasser l'état « réelle » du dépôt serait une régression de preuve — la clé de test est « la preuve visible de l'état laboratoire », l'état PRÉSENT est réel depuis la cérémonie 0.6.0) ; retirer m0 de la liste gardée (rejeté : m0 EST l'héritage — hello-02 est dans le build ; sauter l'arbre fautif serait la contrebande exacte que D87 existe pour attraper) ; bâti l'artefact sans le garde « pour tester » (rejeté : un proxy.exe né hors garde serait un artefact illégitime ; les composants se testent par pièces détachées, l'assemblage complet attend la cérémonie) ; re-signer TOUT (rejeté : seuls les arbres mutés/nouveaux exigent la remise — m1-m7, demo, terrain, v06 sont intacts, leurs signatures en place restent valides ; la remise minimale est de 2 lignes).

**Frontières.** La présente décision N'EST NI un build NI un scellage : AUCUNE balise ne bouge (win 0.6.0 / linux 0.7.0 / riscv 0.8.0 — INTACTES ; la 0.9.0-dev.1 viendra du build après la cérémonie, geste de BUILD ; la 0.9.0 attend le terrain vert du chantier (d)) ; le scellé 0.6.0 (c1e46fb0…) est l'ANCRE R7 de l'ère — il ne bouge pas ; l'état de clé du sceau demeure « réelle » ; l'exe composé 1492b0bc… est une PIÈCE DE VÉRIFICATION (le déterminisme constaté), pas un artefact livré — l'artefact naîtra du build complet ; la carte génération 8 n'existe pas encore (ses primitives sont prêtes, le témoin ne bouge pas). Les pièces de l'arrêt : m8/build_m8.py, m8/carte_m8.py, m8/harnais_sys.py (executer), m8/layout.py (offsets arrêtés), v06/sceau_I.py (table étendue), v06/sceau-I/a-signer.txt (la charge du développeur), les empreintes constatées (héritage c1e46fb0…, composé 1492b0bc…, oracle M8 54 verrous, harnais 61/61).

## D163 — LA CONTINUITÉ DE CLÉ D'UNE RE-CÉRÉMONIE SE PROUVE PAR LE DÉTERMINISME Ed25519 (re-signer un arbre inchangé avec la même clé redonne EXACTEMENT la signature déposée : la comparaison bit à bit des signatures des arbres inchangés EST la preuve de la réutilisation de la clé, sans jamais accéder à la clé privée — une divergence nomme une clé neuve : l'ARRÊT) ; LA CÉRÉMONIE DE L'ÈRE M8 PASSÉE, LA DETTE D162 SOLDÉE, LE GARDE VERT 12/12, L'ARTEFACT 0.9.0-dev.1 NÉ DU BUILD IDENTIQUE À SA PIÈCE DE VÉRIFICATION (le déterminisme d'un poste à l'autre : 1492b0bc… == 1492b0bc…) ; L'ACCÈS AU COFFRE NE DÉPEND JAMAIS D'UN JETON UNIQUE MORTEL (le relais compte de service, consigné le 29/10, porte les gestes de lecture — le jeton OAuth du relais est mort DEUX fois : 29/10, 05/11)

**Le contexte qui fonde la décision (05/11, la cérémonie de l'ère reçue).** Le développeur a exécuté la cérémonie hors-ligne (LISEZMOI-ceremonie-ere-M8.txt : la re-signature des 12 arbres, la règle d'or « JAMAIS generer ») et déposé signatures-I.txt dans le coffre /test. Le labo a recueilli la remise sur pièces : rapatriement md5 contrôlé, ancre de clé tenue (173fae9c…), puis LE RECOUP PROPRE À L'ÈRE : les DIX arbres inchangés portent les MÊMES signatures que celles déposées à la cérémonie 0.6.0 du 04/11 — la preuve que la clé du 04/11 a été réutilisée est NÉE DE LA COMPARAISON, pas d'une déclaration. Le dépôt canonique a suivi (l'atomicité : tout vérifié avant écriture), le garde est passé au vert 12/12 (m0 re-signé pour le registre étendu, m8 l'arbre neuf), et le build exécuté a donné l'artefact 0.9.0-dev.1 IDENTIQUE à la pièce de vérification du Task 76 — le même sha 1492b0bc… sur un AUTRE poste, après un AUTRE recyclage du disque : le déterminisme n'est pas une espérance, il est constaté.

**Les règles.** (1) **La preuve de continuité d'une clé de cérémonie est le déterminisme Ed25519** : la signature d'un message fixe par une clé fixe est reproductible bit à bit (RFC 8032) ; une remise de re-cérémonie qui re-signerait les arbres inchangés avec LA MÊME clé rend les MÊMES signatures — le recoup les compare aux déposées : IDENTIQUES = la clé est la même (prouvé), DIVERGENTES = une clé neuve a signé (l'ARRÊT : la continuité de l'état « réelle » serait rompue, la remise est refusée). Le labo fait cette preuve SANS jamais voir la clé privée : la moitié publique déposée + le déterminisme suffisent. (2) **La remise d'une re-cérémonie couvre TOUS les arbres** (spec § 5 : une rotation couvre tout) mais SEULS les arbres mutés/nouveaux changent de signature — les empreintes des autres ne bougent pas, et leurs signatures re-déposées sont les anciennes : c'est le VECTEUR de la preuve (1). (3) **L'artefact d'un build est prouvé AVANT de naître quand le build est déterministe** : la pièce de vérification par pièces détachées (Task 76) avait annoncé 1492b0bc… AVANT la cérémonie ; le build d'après-cérémonie sur un autre poste a donné le même sha — l'égalité constatée est la preuve que NI le garde ni la cérémonie ni le poste n'influencent les octets. (4) **L'accès au coffre Drive ne dépend jamais d'un jeton unique mortel** : le jeton OAuth du relais (refresh token d'une application en mode test) est mort DEUX fois (29/10, 05/11) — chaque ré-émission sur un poste révoque la précédente ; le RELAIS COMPTE DE SERVICE (clé posée à .gdrive/, JWT RS256, mécanisme relais_service_account.py) est la voie de reprise CONSIGNÉE, étendue au sondage LECTURE SEULE du coffre entier (scripts/sonder_coffre_sa.py : racine, /Cérémonie, miroir, /test) et au rapatriement des pièces (scripts/rapatrier_ceremonie_m8.py) ; le jeton OAuth peut être re-lancé par le développeur quand il le veut — les gestes ne l'attendent plus.

**Alternatives rejetées.** Faire confiance à la remise sans le recoup de l'ère (rejeté : « sur pièces, jamais sur mémoire » — la règle d'or du LISEZMOI dit « JAMAIS generer », la preuve que le développeur l'a suivie est la comparaison, pas la confiance) ; déposer la remise sans le recoup préalable (rejeté : le dépôt vérifie cryptographiquement, mais le recoup NOMME l'écart d'ère AVANT toute écriture — un dépôt refusé par sceau_I.py n'aurait pas dit SI la clé était la bonne) ; attendre le retour du jeton OAuth pour rapatrier (rejeté : le relais compte de service existe PRÉCISÉMENT pour ça, constaté le 29/10 — le geste ne se bloque pas sur un jeton mortel) ; re-signer au labo pour « débloquer » le build (rejeté : D87/D162 — le labo ne signe jamais, la clé de test déclasserait l'état « réelle »).

**Frontières.** La présente décision est la clôture de la dette D162 : la cérémonie de l'ère est PASSÉE (12/12 verts, état « reelle » intact), l'artefact 0.9.0-dev.1 est NÉ (44 544 o, sha256 1492b0bc0792e1ab…, la carte génération 8 vivante, le témoin e9cd8c549485… ne bouge pas) — c'est un GESTE DE BUILD, JAMAIS un scellage : la finale 0.9.0 attend le run terrain vert du chantier (d), aucune balise ne bouge (win 0.6.0 / linux 0.7.0 / riscv 0.8.0 INTACTES) ; le scellé 0.6.0 INTACT (l'ancre R7 : 44 blocs octet-identiques au nouveau-né) ; le SSN du terrain demeure INCONNU du labo. Les pièces de l'arrêt : download/ceremonie-ere-m8/signatures-I.txt (la remise rapatriée, md5 ab22512a6864…), v06/sceau-I/signatures/ (12/12, m0 re-signé + m8 neuf), v06/sceau-I/cle-publique-I.txt (173fae9c… l'ancre tenue), m8/proxy.exe (1492b0bc…), m8/carte/ (la génération 8), scripts/sonder_coffre_sa.py, scripts/rapatrier_ceremonie_m8.py (le recoup de l'ère).

## D164 — LA REPRISE CONFRONTE LES TROIS MIROIRS ET S'ALIGNE SUR LA POINTE GITHUB (le bundle Drive peut être UN GESTE EN RETARD : la passation D141 est la DERNIÈRE étape d'un geste — une session qui meurt entre le push et la passation laisse GitHub en avance ; la reprise FETCH GitHub D'ABORD, s'aligne sur la pointe consignée, PUIS rejoue la passation) ; LE RAPATRIEMENT DE LA ZONE download/ PRÉCÈDE maj_kit.py — LE PIÈGE DU MANIFESTE AMPUTÉ S'EST RE-DÉCLENCHÉ (consigné 132/159, rejoué 05/11 : le manifeste régénéré couvrait 56 entrées d'un kit réel de 62 — les 6 LISEZMOI ignorés ; désamorcé PAR LE RAPATRIEMENT CANONIQUE 6/6 md5 MATCH puis rejeu 62/62) ; LE JETON RELAIS MIS À JOUR PAR LE DÉVELOPPEUR REDEVIENT LE CANAL D'ÉCRITURE (le coffre répond 200 : miroir rc=0, kit 62/62, bundle déposé — le compte de service demeure la voie de repli consignée D163)

**Le contexte qui fonde la décision (05/11, la reprise « on reprend ce projet »).** Le développeur annonce la reprise : signatures au /test, jeton relais mis à jour au /Tokens. La reprise depuis le bundle Drive (080-b7b6e01, la pointe consignée par la passation du Task 77) a suivi la méthode A — puis le recoup GitHub a nommé la divergence : **origin à 9193019, UN COMMIT EN AVANCE du bundle**. Le geste absent du bundle était le Task 78 d'une session précédente (la cérémonie installée + le build 0.9.0-dev.1 né, poussé à GitHub) : la session était morte ENTRE le push et la passation — la passation est la DERNIÈRE étape d'un geste, le bundle ne portait donc PAS la pointe. Le travail parallèle refait au labo (cérémonie vérifiée-déposée, garde repassé, build exécuté) a produit un commit DOUBLON du geste consigné : l'écart a été nommé par le recoup ls-remote AVANT toute consignation (aucune entrée de journal doublée), l'alignement s'est fait par reset à la pointe consignée (D159 rejouée : ce qui est consigné revient), et le doublon a été écarté — ses pièces substantielles étaient les MÊMES par déterminisme (l'artefact régénéré au geste de reprise : sha256 1492b0bc… == la pièce de D163 ; les signatures du sceau : identiques — la remise du développeur ne peut donner QUE ces octets). Dans le même geste, maj_kit.py joué depuis un labo amputé a régénéré un MANIFESTE de 56 entrées pour un kit réel de 62 fichiers — le piège des Entrées 132/159, exactement comme documenté ; le rapatriement canonique (6/6 LISEZMOI, md5 contrôlés contre les MÉTADONNÉES Drive après écriture) puis le rejeu ont rendu le manifeste complet (62/62 vérifiés aller-retour).

**Les règles.** (1) **La reprise confronte les TROIS miroirs AVANT de travailler** : le dépôt local (s'il survit), GitHub (ls-remote/fetch — LA POINTE), le bundle Drive (la passation — potentiellement UN GESTE EN RETARD). L'alignement se fait TOUJOURS sur la pointe GitHub consignée ; si GitHub est en avance du bundle, la passation est REJOUÉE au geste de reprise (le bundle rattrape la pointe). (2) **Un geste n'est terminé que par sa passation** : le push GitHub seul ne suffit pas — D141 exige le bundle à la pointe ; une reprise qui constate l'avance GitHub sans rejouer la passation laisse la dette d'infrastructure ouverte. (3) **Le rapatriement de la zone download/ précède maj_kit.py** (la règle des Entrées 132/159, à présent DOCTRINE : le script canonique rapatrier_lisezmoi_ceremonie.py — contrôle md5 par fichier APRÈS écriture — est joué chaque fois que le labo a été recyclé, AVANT tout rejeu du déploiement du kit ; un manifeste amputé est une attestation mensongère, même avec 56/56 verts sur ses 56 entrées). (4) **Le jeton relais du développeur redevient le canal d'écriture quand il répond** : la mise à jour au /Tokens est le geste du développeur qui ROUVRE le canal OAuth (check_auth.py : échange 200, listing 200) ; les gestes d'écriture (miroir, kit, bundle) reprennent par lui ; le relais compte de service (D163) demeure la voie de repli pour la lecture — jamais les deux ne sont requis ensemble, l'un des deux suffit.

**Alternatives rejetées.** Reprendre depuis le bundle sans recouper GitHub (rejeté : c'est le geste de cette session qui le prouve — le bundle était EN RETARD d'un geste ; travailler depuis un état périmé produit des doublons parallèles) ; merger le commit parallèle avec la pointe (rejeté : le journal append-only n'accepte pas deux Entrées 160 — l'alignement à la pointe consignée est la seule voie propre, le parallèle n'apporte RIEN que le déterminisme n'ait déjà prouvé) ; rejouer maj_kit.py sans rapatriement après un recyclage (rejeté : le manifeste amputé est le piège documenté DEUX fois — la troisième fois il est doctrine) ; attendre le canal OAuth pour le recoup de lecture (rejeté : D163 — le compte de service porte la lecture, le geste ne se bloque pas).

**Frontières.** La présente décision est une décision d'INFRASTRUCTURE DE REPRISE : aucune balise ne bouge (win 0.6.0 / linux 0.7.0 / riscv 0.8.0 INTACTES), l'artefact 0.9.0-dev.1 est INTACT (1492b0bc… — régénéré identique au geste de reprise, la preuve de déterminisme s'accumule), le garde demeure VERT 12/12 (état « reelle »), la passation rejouée porte la série 080 à la pointe 9193019 (l'ancien b7b6e01 archivé versionné — 25 archives, rien supprimé). Les pièces de l'arrêt : le recoup ls-remote (9193019 vs 7079df1), le bundle triade-history-080-9193019.bundle (md5 a8cd69f8…, déposé et relu MATCH), le manifeste complet du kit (62/62), scripts/rapatrier_lisezmoi_ceremonie.py (le rejeu canonique, labo), scripts/passe_bundle_m8c_execution.py (la passation rejouée, dépôt).

## D165 — LA FINALE D'UNE ÈRE SE SCELLE SUR LE RECOUP TERRAIN EXIGÉ COMME PIÈCE (le scellage REFUSE en l'absence du verdict du recoup vert : la porte est de PROCESSUS, jamais de console — D138/D145/D148/D154 étendues au geste final) ; LE SCELLAGE EST UN FAIT DE CARTE, L'ARTEFACT NE BOUGE JAMAIS (la balise vit dans frag-bld, l'entête la porte, proxy.exe demeure byte-identique 1492b0bc…) ; LE SSN DU TERRAIN DEMEURE INCONNU DU LABO (RE-LU de l'imm32 du stub consigné, rendu par les DEUX lecteurs, PROUVÉ par le geste de la twin — le numéro n'est jamais cru, jamais su) ; L'INSTRUMENT DU RECOUP S'INSTRUIT AVANT LES PIÈCES (DEUX défauts nommés par le fail-closed en un geste, corrigés et rejoués, les pièces immuables — D154 re-vivante)

**Le contexte qui fonde la décision (05/11, le geste final M8-(d)).** Le développeur a rejoué le run sur le kit corrigé et déposé les pièces au coffre /test/preuves-m8d/. Le labo a rapatrié (md5 contrôlés), recoupé (30 contrôles : pièces, témoin, journal, verdict, fichiers du geste re-contrôlés octet par octet, chaîne du scellé) — VERT 30/30. Deux défauts d'INSTRUMENT ont été nommés par le fail-closed pendant le geste (un « $ » sans re.M ; une tranche de sortie amputant la première attestation du verdict écrit — attrapée par LE SCELLAGE lui-même, qui exige les six attestations de pièces) : corrigés, rejoués, les pièces n'ont pas bougé d'un octet. Puis la cristallisation (10 passes, 55 blocs à 10/10) et le scellage : la balise 0.9.0-dev.1 → 0.9.0 basculée DANS LA CARTE (frag-bld, occurrence unique vérifiée en mémoire avant l'unique écriture), l'entête porte la balise, la signature re-signée à la graine durable, le tableau suit — et proxy.exe INTACT.

**Les règles.** (1) **La finale d'une ère exige le verdict du recoup terrain COMME PIÈCE** : --sceller-final refuse nommément si VERDICT-recoup-m8d.txt est absent, non « VERT 30/30 », ou sans les six attestations de pièces — la validation terrain n'est jamais une parole, toujours une pièce croisée. (2) **Le scellage est un fait de carte** : l'artefact ne bouge jamais (sha constaté avant et après), la balise vit dans frag-bld, l'entête de carte la porte (construire_entete paramétré — la cohérence entête/frag-bld est vérifiée à chaque re-signature), le tableau de bord est CONSCIENT de la balise (la ligne preversions nomme le geste qui a scellé). (3) **Le SSN du terrain demeure une donnée du témoin, jamais du labo** : le labo ne le devine pas, il RE-LIT l'imm32 du stub consigné, constate la parité des DEUX lecteurs et la distinctivité du second nom, et tient la preuve du geste (la twin == le fixture octet par octet — un SSN faux n'aurait pas écrit la ligne). (4) **L'anti-rollback est vivant après le scellage** : la reconstruction REFUSÉE nommément, la re-vérification demeure licite sous la balise scellée (cristallisation continue, verrou croisé re-constaté).

**Alternatives rejetées.** Sceller sur la console du développeur (rejeté : D138/D145/D148 — sur pièces, jamais sur console) ; sceller sans la 10/10 (rejeté : R6 — la cristallisation est exigée au scellage, dix passes la constituent) ; re-générer l'artefact « en 0.9.0 » (rejeté : le scellage est un fait de carte — l'octet ne bouge pas, un artefact régénéré serait un AUTRE artefact) ; traiter le SSN 8 comme une connaissance du labo (rejeté : c'est une donnée du témoin de la machine du développeur — le labo ne la connaît pas, il la recoupe) ; laisser le verdict amputé passer (rejeté : le scellage a REFUSÉ — le fail-closed a fait son travail, l'instrument corrigé et rejoué).

**Frontières.** Les balises win 0.6.0 / linux 0.7.0 / riscv 0.8.0 INTACTES ; l'artefact 0.9.0 == l'artefact 0.9.0-dev.1 (1492b0bc…, 44 544 o — le même octet, une autre balise de CARTE) ; le scellé 0.6.0 demeure l'ancre R7 ; l'état de clé du sceau « réelle » intact ; les pièces au coffre /test/preuves-m8d/ jusqu'à la clôture D143. Les pièces de l'arrêt : download/preuves-run-m8d/ (les six pièces + VERDICT-recoup-m8d.txt), m8/carte/ (la balise 0.9.0, entête + frag-bld + signature), m8/build_m8.py (--sceller-final), scripts/rapatrier_preuves_m8d.py, scripts/recouper_run_m8d.py.

## D166 — LA SECONDE FAMILLE DE L'ÈRE EST OUVERTE : TLS 1.3 PUR EN BLOCS SCELLÉS (le jalon M9, le domaine `tls13`, l'ère 1.0.0) ; la demande du développeur « on ouvre la suite » EST la décision d'ouverture (le modèle D149/D160 : l'ordre des familles est LA FONDATION D'ABORD) ; L'ÈRE M8 REFERMÉE PROPRE PAR L'EXPORT DE CONTINUITÉ 0.9.0 (le conteneur régénéré porte la carte 0.9.0 scellée — win 0.9.0 / linux 0.7.0 / riscv 0.8.0, import à sec + rituels VERTS, la copie au coffre racine md5 MATCH par relecture) ; LA DETTE DE CÉRÉMONIE NOMMÉE À LA NAISSANCE (le garde constate m0 CODE 10 + tls13 CODE 12 au geste même — la remise du développeur précède tout build, D162 rejouée volontairement)

**Le contexte qui fonde la décision (05/11, au lendemain de la finale 0.9.0).** Le jalon M8 est franchi (D165 : le run terrain VERT, le recoup 30/30, la finale scellée — fait de carte, l'artefact 1492b0bc… INTACT), la passation D141 et la clôture D143 sont passées, le programme d'après M7 (D160) compte sa première famille ACCOMPLIE. La demande du développeur « on ouvre la suite » est la décision d'ouverture de la seconde famille — TLS 1.3 pur, « la grande œuvre de la souveraineté complète » — et l'ordre de D160 la fondait déjà sur des résultats MESURÉS : le domaine `sys` est la fondation I/O (l'IAT-free que M8 a nommé : « une pile TLS pure qui émettrait encore par l'IAT userland garderait la surface de hook qu'elle prétend éliminer »), SHA-256 existe en contrats scellés (ah-04..07, M6), l'arithmétique f25519 est prouvée (av-05..11, M7) — la couche I hérite par CITATION, jamais par copie aveugle.

**Les règles.** (1) **L'ère M8 se referme PROPRE avant l'ouverture** (le modèle Entrée 156 rejoué) : l'export de continuité multiprofils est RÉGÉNÉRÉ à la carte 0.9.0 scellée — l'instrument étendu au scellé win COURANT (m8/proxy.exe 0.9.0 + la carte génération 8, les couches I m0..m5 + m8), le conteneur TRIADE-continuite-multiprofils-0.9.0-20261105T115943Z.bin (779 272 o, md5 3de022b7…) porte les TROIS profils à leur état scellé (win 0.9.0 / linux 0.7.0 / riscv 0.8.0), l'import à sec CINQ étapes VERT, la preuve d'exécution VERT (les rituels rejoués sur les octets TRANSPORTÉS — le scellé win au poste Windows, frontière nommée), la copie au coffre racine relu MATCH ; les anciens conteneurs 0.8.0 DEMEURENT (rien ne se jette). (2) **Le domaine s'appelle `tls13`** — l'identifiant `tls` est PRIS par M4 (la poignée Schannel) et « un identifiant n'est jamais réutilisé » ; les blocs tls13-01..28, les identifiants machine h10xxxx (la famille `h` est libre : la carte génération 8 porte a/b/c/e/g). (3) **La suite est ARRÊTÉE : TLS_AES_128_GCM_SHA256 + x25519** — la suite que la RFC 8446 exige de toute implémentation, le groupe RFC 7748 ; le ClientHello propose CETTE suite seule, un ServerHello divergent est le verdict -5 NOMMÉ (le domaine ne propose jamais ce qu'il ne prouve pas). (4) **Le rôle est CLIENT** (l'initiateur) ; le miroir serveur est un chantier futur nommé. (5) **La décision de confiance est une COMPARAISON, jamais une croyance** : le certificat confronté à l'empreinte ÉPINGLÉE de l'appelant ; l'analyse X.509 complète est un CHANTIER FUTUR NOMMÉ — le jalon ne fait pas confiance en silence, il compare et nomme la frontière. (6) **Le transport vit au domaine `sys`** (le socle socket sys-04+, chantier (d) du jalon) : au harnais un SIMULATEUR (fixtures), au terrain les syscalls directs — JAMAIS l'IAT ws2_32 (la surface de hook que M8 a nommée). (7) **La couche I est écrite-avant-code** (R2) : la charte à HUIT règles (la suite constante, les vecteurs officiels AVANT usage, le temps constant NOMMÉ par bloc, le transcript source de vérité, l'échec propre et nommé, le bloc ne détient rien, aucun import aucun syscall, le padding NOP), le tableau des 28 blocs en SIX familles (sha, hkdf, x25519, aead, enregistrement, poignée + principal) — la famille `sha` LIVRÉE à l'ouverture (les 4 miroirs win des contrats ah-04..07, le contexte en ARGUMENT : TLS exige des hachages multiples simultanés), les familles restantes se posent AVANT toute notation ; le plan d'adressage PRÉFIGURÉ (tls13/layout.py : la 8e section .text6, les versions 1.0.0-dev.1/1.0.0, la table des SEPT verdicts, les H0 FIPS) — **la préfiguration n'est pas un droit** (D161 : les slots s'arrêtent à la notation sur les longueurs réelles). (8) **La dette de cérémonie est nommée à la naissance** : le registre figé m0 s'étend au domaine tls13 (un diff d'intention) et l'arbre tls13/I est neuf — le garde CONSTATE au geste m0 CODE 10 + tls13 CODE 12, la charge a-signer.txt est PRÉPARÉE (13 arbres, remise minimale m0 + tls13) ; AUCUN build avant la remise du développeur (sa clé hors-ligne, D87/D162 — le refus nommé est le résultat, pas la panne).

**Alternatives rejetées.** Ouvrir la troisième famille (les profils additionnels) d'abord (rejeté : D160 — la fondation d'abord, TLS s'appuie sur le domaine sys MESURÉ ; les profils répéteraient M6/M7 sur résultats mesurés) ; ouvrir la PEB-walk / la contre-mesure du hooking d'abord (rejeté : ce sont les chantiers futurs NOMMÉS du domaine sys — le durcissement, pas la fondation que TLS attend) ; le transport par l'IAT ws2_32 (rejeté : la couche I du M8 l'a nommé — la surface de hook demeurerait) ; la vérification X.509 complète AU jalon M9 (rejeté : un jalon à lui seul — l'épinglage honnête NOMMÉ vaut mieux qu'une analyse à moitié prouvée) ; le rôle serveur en miroir (rejeté : le client prouve le critère — l'observable de la session établie) ; réutiliser l'identifiant `tls` (rejeté : M4 le détient, jamais réutilisé) ; sceller une balise à l'ouverture (rejeté : la 1.0.0-dev.1 naîtra du premier BUILD du jalon, geste de BUILD — jamais un scellage, D162/D165).

**Frontières.** AUCUNE balise ne bouge (win 0.9.0 / linux 0.7.0 / riscv 0.8.0 INTACTES) ; l'artefact m8/proxy.exe INTACT (1492b0bc…, 44 544 o — FAIT DE CARTE) ; le garde REFUSE tout build M9 jusqu'à la cérémonie de l'ère (m0 CODE 10, tls13 CODE 12 — constatés) ; les 24 spécifications restantes précèdent toute notation (R2) ; l'anti-rollback du scellé 0.9.0 demeure armé. Les pièces de l'arrêt : tls13/I/ (README la charte + tls13-01..04 la famille sha), tls13/layout.py (la préfiguration), m0/I/README.md (le registre figé étendu), v06/sceau_I.py (la table à 13 arbres), v06/sceau-I/a-signer.txt (la charge du développeur), riscv/export_continuite.py (l'instrument étendu au scellé 0.9.0), riscv/export/TRIADE-continuite-multiprofils-0.9.0-20261105T115943Z.bin (md5 3de022b7…, au coffre racine relu MATCH).

## D167 — LE CHANTIER M9-(a) SE CLÔT SUR LES 28 SPÉCIFICATIONS AVANT TOUT OCTET DE NOTATION (R2 : la couche I complète — les 24 du geste en SIX familles, l'instrument 117 VERTS) ; LES CONSTANTES DU PLAN SONT DÉRIVÉES PAR ARITHMÉTIQUE, JAMAIS COPIÉES D'UNE SPEC (l'erratum av-10 : quatorze chiffres hexadécimaux pour un membre de 51 bits — l'écriture fautive, la notation prouvée demeurée juste) ; LE MIROIR NOMME SES DIVERGENCES ET SES AMÉLIORATIONS SUR L'HÉRITAGE f25519 (le gel SANS branche de données — l'amélioration sur av-10 exigée par la charte § 3 ; l'échelle EN PILE — la divergence sur av-11 exigée par la charte § 6, la réentrance par construction) ; L'ARRÊT AES-NI ET L'ABSENCE DE LA BRIQUE D'INVERSION (le S-box matériel temps constant, jamais la table indexée par la clé ; le GCM re-chiffre les compteurs — la découpe le nomme au lieu de le cacher)

**Le contexte qui fonde la décision (05/11 au soir).** La couche I du M9 était ouverte à la famille `sha` (Entrée 165, D166) ; le travail restant était nommé : « les 24 spécifications restantes (hkdf, x25519, aead, enregistrement, poignée, principal — R2) ». Le geste les pose TOUTES, la charte à HUIT règles instanciée bloc par bloc, et clôt le chantier (a) sur une preuve d'instrument (117 contrôles VERTS après trois défauts nommés par le fail-closed — l'instrument s'instruit avant les pièces, D165 rejouée). Un erratum d'HÉRITAGE est consigné au passage : la spec av-10 (M7) porte une écriture hexadécimale impossible pour le membre 0 de p — la preuve par la largeur (quatorze chiffres = 55 bits ≠ 51) et par l'oracle (le vecteur « p → 0 » ne passe qu'avec la valeur juste) ; le miroir ne réécrit pas la spec scellée du M7, il RE-DÉRIVE sa propre constante et cite.

**Les règles.** (1) **La couche I se clôt sur la preuve, pas sur l'annonce** : le chantier (a) est RÉALISÉ parce que l'instrument constate 28/28 specs présentes et bien formées, la table des identifiants h100001..h100028 (DÉCIMAUX, le miroir des g9xxxx du M8), les constantes du plan re-dérivées, les constructions re-jouées (le ClientHello 114 o, le ServerHello minimal 90 o, la session 17 520 o recomptée) et les verdicts cités vivant dans la table des SEPT. (2) **Une constante du plan est DÉRIVÉE par arithmétique ou elle n'est pas** : l'erratum av-10 devient la règle — le miroir ne copie jamais l'hexadécimal d'une spec, il re-dérive (le juge est le code) ; l'instrument RE-DÉRIVE au geste même (les membres de p, p − 2, la valeur magique HRR par SHA-256 re-calculé, R). (3) **Le miroir NOMME chaque divergence et chaque amélioration sur l'héritage** : la passe propagation+gel FUSIONNÉE en une frontière d'appel (av-06+av-10 → tls13-12) ; le gel SANS branche de données (l'amélioration sur av-10 : la sélection par masque sar — les intermédiaires de l'échelle sont des secrets, charte § 3) ; l'échelle EN PILE (la divergence sur av-11 : le M7 tenait ses zones en .bss, la charte § 6 l'interdit — le bloc est réentrant par construction) ; l'arrêt AES-NI (AESKEYGENASSIST/AESENC/AESENCLAST : le S-box matériel, jamais la table logicielle indexée par la clé) ; AUCUNE brique d'inversion AES (le GCM re-chiffre les compteurs : la découpe le NOMME) ; GHASH sans table par donnée (PCLMULQDQ chantier futur nommé — la marche binaire est la transcription exacte de la norme). (4) **Les bornes sont nommées, jamais tacites** : la charge 2^14 (RFC 8446 § 5.1), le réassemblage de poignée 2^14 (le certificat du monde réel y tient — la borne du jalon), la boucle HKDF 8160 (l'octet compteur), l'alerne autre que close_notify → l'état MORT (le couple niveau/description CONSIGNÉ au tampon — l'information n'est jamais muette). (5) **La machine d'états tient la poignée ENTIÈRE par la rotule** : OUVRIR fait CH → SH → {EE, Cert, CV, Fin} → Finished client en UNE boucle bloquante sur les rappels du socle tls13-28 (le transport est un ARGUMENT pointé — NI import NI syscall, la liste des compositions est FERMÉE) ; le hash du transcript est COPIÉ puis la copie finalisée (l'original vit — RFC 8446 § 7.1 exige le hash courant à chaque étage).

**Alternatives rejetées.** Poser les familles au fil des chantiers suivants (rejeté : R2 exige la spec AVANT la notation — la couche I entière précède, le chantier (b) n'ouvrira pas sur une spec à écrire) ; copier les constantes des specs M6/M7 (rejeté : l'erratum av-10 le prouve — une écriture fautive copiée serait une constante fausse) ; garder le gel à branches du M7 (rejeté : la charte § 3 du M9 nomme les secrets — l'amélioration est exigée, elle est nommée) ; l'échelle en .bss comme av-11 (rejeté : charte § 6 — la pile suffit, la réentrance est gratuite) ; une brique AES de déchiffrement par symétrie apparente (rejeté : le GCM n'en a JAMAIS besoin — le CTR re-chiffre ; une brique inutile serait une surface inutile) ; la table de Shoup pour GHASH (rejeté : indexée par donnée — charte § 3) ; la vérification CertificateVerify au jalon (rejeté : chantier futur nommé avec l'analyse X.509 — l'épinglage tranche la confiance, le domaine le NOMME) ; un huitième verdict « alerne » (rejeté : la table des SEPT est scellée par la charte — l'alerne fatale passe par l'état MORT et le -3, le couple consigné ; on n'étend pas une table scellée en silence).

**Frontières.** AUCUNE balise ne bouge (win 0.9.0 / linux 0.7.0 / riscv 0.8.0 INTACTES) ; AUCUN octet de notation tls13 n'existe (R2 tenue) ; AUCUN build avant la remise du développeur (le garde m0 CODE 10 + tls13 CODE 12 — la dette de cérémonie demeure, c'est son travail) ; la spec av-10 du M7 DEMEURE TELLE QUELLE (l'erratum vit dans la couche M9, la pièce scellée ne se réécrit pas) ; m8/proxy.exe INTACT (1492b0bc…). Les pièces de l'arrêt : tls13/I/tls13-05..28, tls13/layout.py, tls13/I/README.md (la clôture + l'erratum), scripts/verifier_specs_m9a.py (117 VERTS).

## D168 — LA CHARGE DE CÉRÉMONIE SE PRÉPARE AU GESTE DE LA CÉRÉMONIE (la charge de l'ouverture était PÉRIMÉE par le geste des 24 specs : une empreinte sur treize avait bougé — tls13 0ef882d6… → 9ff91874… ; preparer rejoué, UNE ligne, les douze autres octet-identiques — une remise signée sur la charge périmée aurait laissé tls13 CODE 10 APRÈS installation : la cérémonie aurait échoué son objet) ; LE KIT DE L'ÈRE M9 DÉPOSÉ AU /Cérémonie (modèle Entrée 159 : le LISEZMOI pas à pas + la remise FRAÎCHE + les outils — la main du développeur SERVIE, md5 contrôlés par relecture) ; L'ERRATUM DE LA LIGNE SUITE DE L'ENTRÉE 166 (le garde exige la remise pour LE BUILD — construire(), chantier (e) — jamais pour la notation : le miroir M8, Entrées 157/158 ; la correction consignée en tête du geste suivant, le journal n'étant jamais réécrit)

**Le contexte qui fonde la décision (05/11 au soir, le geste du kit).** Le SUITE du Task 84 nommait le kit de cérémonie au /Cérémonie (modèle Entrée 159). Au geste de le servir, la confrontation a nommé une PÉREMPTION : la charge a-signer.txt préparée à l'OUVERTURE du M9 portait l'empreinte de l'arbre tls13 ALORS naissant (README + 4 specs sha) — le geste des 24 spécifications avait fait bouger l'arbre, la charge ne correspondait plus. Le garde constatait au geste même : m0 DIVERGE (le registre étendu), tls13 DEPOT INCOHERENT (jamais signé) — la dette de cérémonie exactement telle que D166 l'avait nommée à la naissance.

**Les règles.** (1) **La charge se prépare AU GESTE DE LA CÉRÉMONIE** : l'ouverture ANNONCE (sa charge est un constat provisoire de l'état), la cérémonie EXIGE la charge DE L'ARBRE COURANT — préparée dans le geste qui sert la main du développeur. La preuve par le geste : tls13 0ef882d6… (l'ouverture) ≠ 9ff91874… (l'arbre complet des 28 specs) ; une remise signée sur la charge périmée aurait installé un manifeste divergent de l'arbre — tls13 serait DEMEURÉ CODE 10, le geste du développeur gaspillé. (2) **Le kit sert la main** : le LISEZMOI porte les DEUX empreintes qui exigent la signature (m0 4ebe6a2c…, tls13 9ff91874…), les onze autres inchangées (le déterminisme Ed25519 les rendra identiques — la preuve D163), LA RÈGLE D'OR (« JAMAIS generer » : la clé du 04/11 réutilisée, l'état « reelle » ne se régresse pas), les pas à pas console ET graphique, l'atomicité du dépôt, et le contrat D87 (la clé privée ne traverse jamais le bac à sable — le labo ne signera jamais à la place du développeur). (3) **Le dépôt se recoupe** : le LISEZMOI téléversé md5 par relecture ; la remise du kit == celle du dépôt (la synchro D130 porte la charge régénérée dans le geste du commit — le kit ne peut pas prendre un coup de retard). (4) **L'erratum se consigne, il ne réécrit pas** : la ligne SUITE de l'Entrée 166 disait le chantier (b) « APRÈS la remise (le garde le requiert) » — le garde exige la remise pour LE BUILD (construire(), le chantier (e)), pas pour la notation (le miroir M8 : Entrée 157 précéda Entrée 158) ; la correction vit EN TÊTE du geste suivant, le journal append-only ne se réécrit jamais.

**Alternatives rejetées.** Déposer le kit avec la charge de l'ouverture (rejeté : périmée — la cérémonie aurait échoué son objet APRÈS le geste du développeur : le pire des gaspillages) ; régénérer la charge à CHAQUE geste (rejeté : la charge n'a d'objet qu'au geste de la cérémonie — la régénérer au chantier (a) l'aurait périmée au chantier (b) : la règle est le geste qui sert la main, pas un rythme) ; corriger l'Entrée 166 en place (rejeté : append-only — l'erratum en tête du geste suivant, jamais la réécriture) ; laisser la ligne SUITE imprécise (rejeté : le prochain chantier s'ouvrirait sur une fausse dépendance — la notation n'attend pas la remise, le build oui) ; signer au labo pour épargner le développeur (rejeté : D87 — la clé de TEST déclasserait l'état « reelle », une régression de preuve).

**Frontières.** AUCUNE balise ne bouge (win 0.9.0 / linux 0.7.0 / riscv 0.8.0 INTACTES) ; AUCUN build avant la remise (le garde m0 CODE 10 + tls13 CODE 12 — la dette EST le verrou, il fait son travail) ; AUCUN octet de notation (R2) ; la charge périmée de l'ouverture DEMEURE dans l'histoire (le diff du geste la cite — rien ne se jette). Les pièces de l'arrêt : v06/sceau-I/a-signer.txt (13 arbres, tls13 9ff91874…), LISEZMOI-ceremonie-ere-M9.txt (au /Cérémonie, md5 recoupé), scripts/deposer_lisezmoi_ere_m9.py, l'état du sceau au geste (check_auth.py : m0 DIVERGE + tls13 DEPOT INCOHERENT + 11 verts).
## D169 — LA SPÉCIFICATION v0.7.0 : LA CONSOLIDATION DU PROGRAMME D'APRÈS M7 (le jalon M8 — le domaine `sys`, les syscalls directs — franchi, finale 0.9.0 scellée sur run terrain vert recoupé 30/30 ; le jalon M9 — le domaine `tls13`, TLS 1.3 pur — ouvert, sa couche I complète, SA CÉRÉMONIE D'ÈRE PASSÉE le 05/11 [13 arbres, garde 13/13, la dette D166 soldée] ; le sceau de l'Intention portant TREIZE arbres et ses cérémonies d'ère entrant au protocole) ; LA CLAUSE « HORS PÉRIMÈTRE COURANT » EST LEVÉE NOMMÉMENT POUR LES DEUX PREMIÈRES FAMILLES (D160), les profils additionnels demeurant hors périmètre

**Le contexte qui fonde la décision (05/11 au soir, la demande du développeur).** « Je voudrais que tu produises la dernière version complète du document pdf Protocole TRIADE. » La demande arrive au moment nommé : la cérémonie de l'ère M9 vient d'être installée (le garde 13/13) et la spécification vivante est EN RETARD SUR LE PROGRAMME sur quatre points nommés — le § 12.4 dit « Dix arbres » alors que le sceau en porte treize ; le § 18 titre « jalons M0 à M7 » alors que M7 est franchi (0.8.0, Entrée 155) et que M8/M9 n'y figurent pas ; la clôture du § 21 tient les syscalls directs et TLS 1.3 pur « hors périmètre courant » alors que D160/D166 les ont ouverts et que M8 est FRANCHI ; l'état des jalons de l'en-tête s'arrête à M6. Le versionnement suit les RÉVISIONS, jamais les franchissements (addendum Task 62) — mais un PROGRAMME entré en exécution EST une révision en attente de sa passation : la v0.7.0 est la passation du programme d'après M7 dans la spécification, le miroir exact de ce que D133 fit pour la souveraineté cryptographique.

**Les règles.** (1) **Le programme d'après M7 entre en spécification** : la clause « hors périmètre courant » de la clôture v0.6.1 est LEVÉE NOMMÉMENT pour les deux premières familles (syscalls directs — accompli ; TLS 1.3 pur — en cours), les profils additionnels demeurent hors périmètre (chacun répétera M6/M7 sur résultats mesurés). (2) **Le sceau est consigné à son état réel** : TREIZE arbres (m0–m8, tls13, demo, terrain, v06) et les cérémonies d'ère entrent au protocole (§ 12.4, § 13.5) — la dette se nomme à la naissance (D166 règle 8), la charge se prépare au geste qui sert la main (D168), la continuité de clé se prouve par le déterminisme Ed25519 (D163). (3) **L'état des jalons est constaté** : M0–M8 franchis (balises 0.2.0 à 0.9.0), M9 ouvert — la cérémonie de son ère passée sur pièces. (4) **Aucune règle du cœur n'est modifiée, aucune couche n'est ajoutée à l'exécution, la hiérarchie est inchangée** — la révision consolide, elle ne légifère pas.

**Alternatives rejetées.** Régénérer la seule v0.6.1 sur les sources courantes (rejeté : le document aurait continué de dire « dix arbres » et de tenir M8/M9 hors spécification — la demande porte sur la DERNIÈRE version COMPLÈTE, pas sur la plus récente impression de l'ancienne) ; attendre la finale 1.0.0 pour réviser (rejeté : la consolidation suit le PROGRAMME, pas la finale — la cérémonie d'ère passée est le moment nommé, le précédent D133 fut la passation du programme accompli) ; signer les sources `docs/` sous le sceau courant (rejeté : le modèle par-version demeure, `v06/I/README.md` § 1) ; ouvrir les profils additionnels dans la même révision (rejeté : hors périmètre, sur résultats mesurés) ; réviser à chaque franchissement (rejeté : le versionnement suit les RÉVISIONS — la présente est la passation d'un programme, pas un constat de plus).

**Frontières.** Les balises INTACTES (win 0.9.0 / linux 0.7.0 / riscv 0.8.0 — la révision documente, elle ne scelle rien) ; l'archive v0.6.1 DEMEURE (docs/Protocole_TRIADE_v0.6.1_Specification.pdf, dernier build consigné sha256 4aac10f1…, 984 555 o — rien ne se jette) ; le *Livre du Coffre* v1.1 INCHANGÉ (la révision ne touche pas le coffre) ; la chaîne spec_v061 devient spec_v070 par RENOMMAGE git (le modèle des révisions précédentes — l'ancienne chaîne reste dans l'histoire). Les pièces : docs/PROTOCOLE_TRIADE.md (v0.7.0), scripts/revision_v070_md.py + scripts/revision_v070_tex.py (les remplacements ASSERTÉS), scripts/spec_v070/ (la chaîne), scripts/spec_v070/verify_spec.py (le cahier V1–V16), docs/Protocole_TRIADE_v0.7.0_Specification.pdf (l'artefact, empreinte consignée PAR LE BUILD).
## D170 — LE JALON M9 FRANCHI : LA FINALE 1.0.0 SCELLÉE SUR LE RECOUP TERRAIN EXIGÉ COMME PIÈCE (le miroir D165 porté à l'ère M9 : le scellage REFUSE en l'absence du verdict du recoup vert — la porte est de PROCESSUS, jamais de console) ; LE SCELLAGE EST UN FAIT DE CARTE, L'ARTEFACT NE BOUGE JAMAIS (la balise 1.0.0 vit dans frag-bld, l'entête la porte, proxy.exe demeure byte-identique 446279f3… — LE MÊME binaire que LE SEPTIÈME RUN a couru) ; LA SESSION RÉELLE EST LE CRITÈRE DE LA RANGÉE (f) (la ligne applicative chiffrée ÉCHANGÉE avec un serveur réel, le témoin « HTTP/1.1 200 OK » DÉCHIFFRÉ PAR LA MACHINE, l'épinglage -6 NOMMÉ contre le vrai serveur, la fermeture propre — D166 tenue)

**Le contexte qui fonde la décision (07/11, au geste de la grande œuvre).** LE SEPTIÈME run M9-(f) — le premier du contrat réparé (l'erratum n° 10 : AfdFlags = 0, TdiFlags = TDI_RECEIVE_NORMAL 0x20) — est VERT sur pièces : LA SESSION RÉELLE ÉTABLIE (la poignée ENTIÈRE par LE CLIENT TLS 1.3 DE L'ARTEFACT, la mort -7 des runs 5/6 FRANCHIE, la ligne applicative déchiffrée par la machine, la garde contre le vrai serveur, la fermeture propre). Le recoup labo 34/34 sur pièces croisées (l'échelle rejouée sur la clé du run, la ligne reçue lue en clair, les cinq émissions recadrées sans reste). La condition nommée d'avance par la passation 110 (« ET SI LE VERT TIENT : LA FINALE 1.0.0, LE JALON M9 — LA GRANDE ŒUVRE ») est REMPLIE.

**Les règles.** (1) **La finale se scelle sur pièces, jamais sur console** : le --sceller-final EXIGE le verdict du recoup terrain VERT (34/34 + les six attestations) — D138/D145/D148/D154 étendues au geste final, le miroir de D165 à l'ère M9. (2) **Le scellage est un fait de carte** : la balise 1.0.0 vit dans frag-bld (occurrence unique, bascule vérifiée EN MÉMOIRE), l'entête la porte, la racine re-dérivée, la signature Ed25519 re-signée (graine durable D144) — proxy.exe INTACT, le binaire que le terrain a couru EST le binaire final. (3) **L'anti-rollback ARME l'ère refermée** : la carte scellée (1.0.0) interdit la reconstruction (R6) — constaté au geste même ; la re-vérification sous la balise scellée demeure licite (R5/R7). (4) **La clôture D143 accompagne le scellage** : le run archivé AVEC son jugement (preuves-run-m9f-7/), le réceptacle ré-armé, le kit du jalon demeuré au coffre. (5) **Aucune règle du cœur n'est modifiée** — la décision constate un franchissement, elle ne légifère pas.

**Alternatives rejetées.** Sceller sans le recoup (rejeté : la porte est de processus — D165) ; rebâtir l'artefact à la balise 1.0.0 (rejeté : le fait de carte — l'artefact que le terrain a établi ne bouge jamais, un rebuild serait UN AUTRE binaire) ; poser la version PE 0x01000000 dans l'image (rejeté : la version PE @0x2820 demeure 0x01000004 — le geste de BUILD est passé, le scellage n'est pas un build) ; archiver le kit avec le run (rejeté : le kit RÉPARÉ demeure au /test, la pièce du jalon) ; ouvrir aussitôt l'ère suivante (rejeté : l'ouverture d'une famille est la décision du développeur — D160, le modèle D149).

**Frontières.** Le scellé 0.9.0 INTACT (l'ancre R7) ; les balises sœurs INTACTES (linux 0.7.0 / riscv 0.8.0) ; la clé privée jamais traversée (D87) ; les pièces de cérémonie demeurées (la TROISIÈME remise 0978c117… + l'ancre 188a7d42…). Les pièces : les SIX du run + le verdict du recoup aux archives-preuves/preuves-run-m9f-7/, la carte scellée tls13/carte/ (la balise 1.0.0), le verdict du recoup download/preuves-run-m9f-7/VERDICT-recoup-labo-m9f-7.txt (34/34).
## D171 — LE TEST GRANDEUR NATURE OUVERT : L'APPLICATION « LOUPE » ARBITRÉE (l'éditeur hexadécimal natif au panneau d'empreintes — coder une appli ENTIÈREMENT avec Triade, la demande du développeur) ; LE PROJET COFFRE-FORT DÉGELÉ EN PARALLÈLE (D135 amendée par le même message) ; LE DOMAINE `loupe` FONDÉ (la charte + le tableau des 18 blocs, la couche I écrite-avant-code — la dette de cérémonie nommée à la naissance)

**Le contexte qui fonde la décision (07/11).** Le message du développeur : « on peut commencer le test grandeur nature : coder une appli entièrement avec Triade. ça n'empêchera pas de continuer le projet Coffre Fort en parallèle ». L'ère 1.0.0 est refermée propre (D170 : la finale scellée sur le recoup terrain exigé comme pièce ; la passation D141 passée ; les trois miroirs alignés — la cohérence re-vérifiée à la pointe au geste d'ouverture de session, R4 17/17). Le programme D160 est accompli (les deux premières familles : M8 0.9.0, M9 1.0.0). Le TGN est la suite NATURELLE : le protocole a prouvé chaque capacité, il reste à prouver la MÉTHODE ENTIÈRE sur une application réelle neuve — le modèle RoomEq (v0.3, 44 spécifications) s'arrêtait au RECODAGE d'une application existante ; le TGN exige la CRÉATION. Le même message DÉGÈLE le projet fils Coffre-Fort (D135 : le développement en était différé au bouclage de TRIADE).

**Les règles.** (1) **L'application est codée ENTIÈREMENT par la méthode** : couche I écrite-avant-code (R2), notations à la main (keystone, l'outil du labo — jamais un compilateur), plan d'adressage arrêté avant la notation (D161), carte scellée, oracle à scénarios + harnais différentiel, kit terrain, recoup sur pièces — AUCUN octet d'application ne naît hors contrat. (2) **Le choix de l'application (délégué par le message qui ne la nommait pas) est ARBITRÉ** : « Loupe », l'éditeur hexadécimal au panneau d'empreintes — l'outil du quotidien du projet (toutes ses pièces vivent par leurs md5/sha-256), l'épreuve complète (GUI + fichiers + hachage + libc + recherche + édition : cinq familles en un artefact utile dès le premier run), le périmètre tenable (18 blocs, un jalon, un kit). Le choix est CONTREDISIBLE au message suivant : la couche I seule vit, rien n'est scellé. (3) **Le TGN vit dans SON domaine** (loupe/) avec SA lignée de balises (`loupe 0.1.0-dev.1` au premier build) : le proxy 1.0.0, la carte tls13 et les arbres scellés DEMEURENT INTACTS (l'anti-rollback armé). (4) **La dette de cérémonie est NOMMÉE À LA NAISSANCE** (le modèle D166) : le 14e arbre (loupe) et l'extension du registre figé (m0/I/README.md § 2.1) attendent la cérémonie d'ère du TGN — le geste hors-ligne du développeur, la re-signature de m0 au registre étendu (le modèle de l'ère M8) ; le garde demeure à 13 arbres VERTS jusqu'alors. (5) **COFFRE-FORT DÉGELÉ** : le message amende D135 — le fils vit EN PARALLÈLE, chacun son rythme, aucun ne bloque l'autre ; la frontière fondatrice demeure (aucun code forké, aucune dépendance vivante — toute dépendance serait un défaut à consigner). (6) **Les frontières du geste** : AUCUNE clé, AUCUN coffre réel, AUCUN fragment, AUCUN arbre signé touchés ; le sceau I vérifié AVANT consignation (13 arbres VERTS, cle deposee reelle).

**Alternatives rejetées.** Un navigateur web (rejeté : périmètre déraisonnable pour un premier TGN — un moteur de rendu est un projet par lui-même) ; un client Drive (rejeté : utile mais protocolairement lourd — OAuth 2.0 et JSON résolus à la main, différé à un TGN ultérieur) ; recoder une application existante (rejeté : c'est le modèle RoomEq DÉJÀ démontré — le TGN exige la création, la méthode doit prouver le NEUF) ; attendre le bouclage de Coffre-Fort pour ouvrir le TGN (rejeté : le message ouvre les DEUX en parallèle) ; éditer le registre figé m0/I au geste d'ouverture (rejeté : m0 est un arbre SIGNÉ — l'extension vit à la cérémonie d'ère, la dette est nommée, modèle D166/D168) ; demander à la machine de choisir l'application sans consigner l'arbitrage (rejeté : un arbitrage muet serait un contrat non écrit — D137 le tient pour les niveaux du coffre, le TGN le tient pour ses choix).
## D172 — LE CHANTIER M10-(a) RÉALISÉ : LES DIX-HUIT SPÉCIFICATIONS POSÉES (la couche I complète du TGN « Loupe » — R2 tenue : chaque bloc porté par sa spécification AVANT tout octet de notation, le gabarit § 2.2 aux SEPT blocs, chaque exigence reliée à son vecteur) ; LE PLAN D'ADRESSAGE loupe/layout.py ARRÊTÉ AVANT LA NOTATION (D161 rejoué : la table des SEPT verdicts, le cadre de session, le format de ligne, les tables MD5, les bornes, les zones, l'IAT — la préfiguration n'est pas un droit) ; L'HÉRITAGE DÉCLARÉ PAR LA CARTE EST L'HÉRITAGE UTILISÉ (tls13-01..04 + libc-01/02/07 + win-03 — libc-03 RETIRÉ) ; LA TABLE DES IDENTIFIANTS i11xxxx (la lignée g9 → h10 → i11)

**Le contexte qui fonde la décision (07/11).** La suite annoncée à l'Entrée 194 était M10-(a) ; le message du développeur la commande (« continue sur M10-(a) »). Le TGN exige la CRÉATION (D171) : la couche I complète est la première épreuve — 18 spécifications au gabarit intégral, AUCUN octet de notation, la cérémonie d'ère précède tout build. Le modèle M9-(a) (les 28 posées, les constantes re-dérivées, l'instrument 117 VERTS) est rejoué au domaine neuf.

**Les règles.** (1) **LE GABARIT INTÉGRAL, pas la forme compacte** : les SEPT blocs du § 2.2 (Intention, Contrat pre/post/inv, Échecs, Vecteurs, Fixtures, Provenance, Décisions) — les Échecs et Vecteurs EXPLICITES rendent la couverture CONTRÔLABLE MÉCANIQUEMENT : l'instrument vérifie que CHAQUE exigence Qn et CHAQUE échec En relie au moins un vecteur (une exigence invérifiable est une exigence mal formulée — la règle du protocole, tenue par le code). (2) **LE PLAN D'ADRESSAGE ARRÊTÉ AVANT LA NOTATION** (D161, la leçon de M8-(b)) : les constantes immuables seules — la table des SEPT verdicts (0 et −1..−7, dont **−1 LA FIN NOMMÉE** de la recherche : l'échec qui n'en est pas un, la fin d'une question) ; le CADRE de session (960 o, la disposition source unique que les dix-sept autres blocs citent) ; la LIGNE (77 o exacts, le format recomposé par le vérificateur) ; les 64 constantes MD5_T DÉRIVÉES PAR ARITHMÉTIQUE au geste même (floor(2^32·|sin(i+1)|), T[0] et T[63] recoupés à RFC 1321 — le juge est le code) ; les bornes du périmètre 0.1.0 (2 Gio, 24 lignes, 64 Kio, 32 o de motif, 256 écritures) ; les zones .data (cadre, écran, saisie, motif, journal, empreintes, métriques, la fenêtre de lecture partagée) ; l'IAT (34 feuilles NOMMÉES). (3) **LES RÈGLES EXÉCUTABLES** : vue_max (la dernière fenêtre VOIT le dernier octet) et recadre (la ligne active à la 12e) vivent en FONCTIONS au plan — le vérificateur les re-joue contre la référence : la règle de spécification n'est plus une phrase, c'est un code. (4) **L'HÉRITAGE DÉCLARÉ EST L'HÉRITAGE UTILISÉ** : tls13-01..04 (la famille sha scellée 1.0.0 — R7, embarqués byte-identiques au build), libc-01/02/07 (la minilibc) et win-03 (la boucle de la démo) — CHAQUE entrée est citée par ses specs ; **libc-03 RETIRÉ au geste** : aucune spécification ne le cite, le déclarer serait une contrebande de périmètre (un défaut nommé, pas une ombrageuse richesse). (5) **LES ARBITRAGES ARCHITECTURAUX nommés à leur spec** : la table unifiée des verdicts (tout refus monte à la barre — l'écran NOMME) ; LA BARRE-SAISIE (aucun contrôle enfant : l'écran appartient à Loupe) ; LE JOURNAL DES ÉCRITURES par décalage (le disque intact jusqu'à la sauvegarde, la réversibilité d'avant) ; LE DOUBLE-GESTE de sortie (la garde refus_quitter tenue par le RÉSEAU loupe-16/17/18 — ré-armée à chaque écriture, levée à chaque sauvegarde : la perte d'octets est une VOLONTÉ deux fois nommée) ; loupe-09 LA VITRINE ENTIÈRE (WinMain + la fenêtre + LA PROCÉDURE + les trois zones déclarées — la disposition tenue deux fois : des zones et des messages) ; le PANNEAU D'EMPREINTES TOUJOURS celui du DISQUE (l'astérisque nomme la divergence, jamais un condensé d'avant). (6) **LES FRONTIÈRES DU GESTE** : AUCUN octet de notation, AUCUN arbre signé touché (le garde 13 arbres VERTS vérifié AVANT consignation), le proxy 1.0.0 et la carte tls13 INTACTS.

**Alternatives rejetées.** La forme compacte tls13 pour les specs (rejetée : le TGN est l'épreuve de la MÉTHODE ENTIÈRE — le gabarit intégral rend la couverture contrôlable par le code, la forme compacte serait un repli de rigueur au moment précis où la méthode se prouve) ; déclarer libc-03 strlen dans l'héritage (rejeté : l'héritage déclaré serait un mensonge de périmètre — chaque entrée déclarée doit être citée) ; un contrôle enfant EDIT pour la saisie d'aller et de recherche (rejeté : l'écran appartient à Loupe — la barre devient le champ, aucune dépendance au contrôle système, le modèle démo reste un MODÈLE pas un héritage) ; la sauvegarde automatique à la fermeture (rejeté : la sauvegarde comme la perte sont des volontés — le double-geste les nomme, jamais une décision prise à la place de l'utilisateur) ; le panneau calculé sur la session (le journal appliqué) plutôt que le disque (rejeté : le panneau doit être RECOUPABLE — par l'outil du labo, par Get-FileHash chez le développeur — la vérité du disque, la divergence nommée par l'astérisque) ; le recalage silencieux de l'aller-à hors bornes (rejeté : LE REFUS NOMMÉ du README fondateur — jamais un saut deviné) ; la recherche par tables (Boyer-Moore) (rejeté : l'algorithme pur à la borne du quotidien — memcmp hérité, la complexité honnête tenue dans la tête, l'optimisation prématurée interdite par R11).
## D173 — LE CHANTIER M10-(b) RÉALISÉ : LE NOYAU LOUPE-01..07 NOTÉ-MESURÉ-PROUVÉ (fichier + empreintes, la notation aux slots ARRÊTÉS sur les longueurs réelles — D161 rejoué) ; LES HÉRITAGES VIVENT À LEURS ADRESSES SCELLÉES (la découverte du geste : le déplacement RIP de tls13-02 est codé pour 0xC080 — une relocalisation ré-écrite serait une contrebande de R7 ET un déplacement faux) ; LE MINI-OS VIRTUEL DU HARNAIS (les six shims kernel32 aux ABI msx64, le système de fichiers virtuel aux témoins réels, les échecs paramétrables, le journal des gle)

**Le contexte qui fonde la décision (08/11).** La suite annoncée à l'Entrée 195 était M10-(b) : le noyau (ouvrir/lire/fermer + les empreintes, le harnais différentiel sur vecteurs officiels + fichiers réels, l'héritage sha constaté byte-identique — R7). Le développeur commande la suite (« ok pour la suite », puis « continue »). Le modèle M9-(b) est rejoué au domaine neuf — AUCUN build : la cérémonie d'ère précède (D168 : la remise est exigée pour le chantier construire(), jamais pour la notation), la dette D166/D171 demeure, le garde reste à 13 arbres VERTS.

**Les règles.** (1) **LA MESURE AVANT L'ARRÊT** (D161, rejoué avec un outil NEUF : le mode --mesurer de loupe/outils/auteur.py — la première passe du chantier rend les longueurs SANS écrire, le plan s'arrête aux minimums, la préfiguration s'incline) : 47/388/296/122/312/879/102 o -> slots 0x40/0x1C0/0x140/0xC0/0x180/0x380/0x80, tassés @0x4040-0x49C0, multiples de 64, padding >= 16. (2) **LES HÉRITAGES VIVENT À LEURS ADRESSES SCELLÉES** — LA DÉCOUVERTE DU GESTE : le premier jet posait les octets hérités à des slots neufs (0x1140…) ; l'émulation a CRASHÉ dans tls13-02 sur « lea rbp, [rip - 0x91a4] » : le déplacement est CODÉ POUR L'ADRESSE SCELLÉE (0xC080, visant K[64] @0x2F00) — déplacer les octets casserait le déplacement, les re-réécrire serait une contrebande de R7. L'image neuve RÉSERVE donc les plages : .text 0x1000-0x1FFF la minilibc aux adresses M1 (libc-01 @0x1100, libc-02 @0x1180 RÉSERVÉE pour le chantier navigation, libc-07 @0x13C0), .rdata 0x2000-0x2FFF (les tables MD5 @0x2100/0x2200, l'IAT @0x2400-0x2510, K[64] @0x2F00 LA TABLE DU SCELLÉ — le plan loupe RENVOIE à tls13/layout.py, jamais re-déclarée), .text2 0x4000-0xBFFF les blocs du domaine (0x4000 la réserve d'entrée pour WinMain/loupe-09), 0xC000-0xC3C0 la famille sha aux adresses M9, .data @0xE000 les zones (CUMUL @0x10000, fin 0x20000). La règle pour les chantiers suivants : tout héritage se pose à SON adresse scellée d'origine (win-03 et son IAT démo @0x2810+ au chantier rendu). (3) **LE MINI-OS VIRTUEL** — LA PIÈCE NEUVE DU GESTE : le noyau touche le monde par SIX feuilles kernel32 (CreateFileW, GetFileSizeEx, SetFilePointerEx, ReadFile, CloseHandle, GetLastError — la liste fermée des specs) ; le harnais dote l'émulation de shims à l'ABI msx64 : le système de fichiers virtuel aux témoins réels (proxy.exe scellé INCLUS — la pièce de l'ère jugée par sa propre application), les échecs PARAMÉTRABLES (le Nième ReadFile en échec : E4 de loupe-02/05/06), le journal des gle (I4 : le code consigné, jamais un code brut à la barre), le COMPTEUR DU MORT (les 28 feuilles IAT hors noyau pointent vers une adresse dont l'appel est DÉNONCÉ — la liste fermée tenue sur pièces). (4) **LE VERDICT VIT DANS EAX** (la leçon du premier passage : « mov eax, -N » zéro-étend rax — le harnais lit le verdict 32 bits SIGNÉ, la table des SEPT verdicts vit en eax, charte § 9 ; les poignées 64 bits ne transitent jamais par rax, le cadre les porte). (5) **L'ORDRE DES REGISTRES AU RÉSEAU DES APPELS** (la leçon du premier crash de loupe-01 : loupe-04 détruit rcx pour son memset — le chemin est sauvé AVANT l'appel et RECHARGÉ avant CreateFileW ; l'ABI se rejoue à CHAQUE frontière, jamais une confiance héritée). (6) **LA BORNE 2 Gio DANS LES OCTETS** : « mov eax, 0x80000000 » (le zéro-étendu : le bord exact 0x80000000 est ACCEPTÉ, le refus est strictement au-delà) + cmp/jbe — le refus de 2 Gio + 1 est PROUVÉ AU COMPORTEMENT avec la poignée REFERMÉE comptée ; l'intégrale 2 Gio vivra au terrain (le kit M10-(d) : le natif la calcule en secondes, l'émulation en heures — la découpe honnête nommée). (7) **LES RÉVISIONS NOMMÉES DE LA COUCHE I** : loupe-01 r2 (l'erratum fixtures : la taille 44 544 était celle du scellé 0.9.0 de l'ère close, la pièce 1.0.0 mesure 65 024 o — l'empreinte 446279f3… était la bonne) ; loupe-01 r3 (LE VIDE : le fichier de taille zéro est un fichier réel du quotidien que l'éditeur DOIT ouvrir — la fenêtre n'existe pas pour lui [loupe-02 P3 : tout décalage >= taille 0], le remplissage 0, LE PANNEAU DU VIDE EXISTE : d41d8cd9… + e3b0c442…) ; loupe-06 porte libc-07 en dépendance (les zéros du bourre PAR LA CARTE — l'héritage déclaré est l'héritage utilisé).

**Le harnais (loupe/harnais_noyau.py — 59 contrôles · 59 VERTS × 3 graines [20261108, 424242, 777777]).** V0 les pièces (les scellés relus, l'erratum r2 CONSTATÉ sur pièces, les slots/les zones/l'IAT recomptés) ; V1 le round-trip R5 (keystone == capstone sur les SEPT notations, les longueurs == les mesures de l'arrêt), les déplacements RIP aux symboles du plan, les appels directs à la liste fermée (le réseau des specs), les feuilles IAT par bloc, LES CONSTANTES MD5 RE-DÉRIVÉES PAR ARITHMÉTIQUE (les 64 T par sinus, les S, les abscisses), **L'HÉRITAGE R7 CONSTATÉ BYTE-IDENTIQUE — LA DOUBLE PREUVE** (les octets émulés == les EXTRAITS DES SCELLÉS [selftest.exe pour la minilibc, proxy.exe 1.0.0 pour la famille sha] ET les notations d'origine ré-assemblées == les extraits), aucun syscall ; V2 LES SEPT VECTEURS OFFICIELS RFC 1321 AU FICHIER (chaque attendu RECROISÉ à hashlib — l'instrument se contrôle avant de juger), la gamme vide, 1 000 gammes aléatoires, le témoin 3×64 Kio + 1 ENTIER par fenêtres glissantes ; V3 LE DIFFÉRENTIEL SHA : **LA PIÈCE DE L'ÈRE JUGÉE PAR SA PROPRE APPLICATION** (loupe-05(0, 65024) sur le fichier virtuel alimenté par les octets RÉELS du proxy scellé == hashlib == 446279f3…00d93d), les vecteurs FIPS au fichier, 200 gammes sha ; V4 le noyau fichier (le cadre vierge 960 o recomposé octet par octet depuis un état sale, la session née entière CHAMP À CHAMP, le panneau né, LE FICHIER VIDE [révision 3 en preuve], 1 060 fenêtres bornées, LE RECOUVREMENT du journal [l'édition survit au défilement], la fermeture idempotence-comptée, l'hygiène des zones, les zones des chantiers suivants INTACTES) ; V5 LES ONZE REJETS NOMMÉS (absent -2/verrouillé -7/accès -6 au journal des gle, la borne 2 Gio + 1 -3 LA POIGNÉE REFERMÉE COMPTÉE, la session double -5 L'ANCIEN INTACT, le chemin 260 -5, les quatre de loupe-02, les trois × deux de gammes, le -6 du shim partout avec la sortie INTACTE et le remplissage 0, le refus PROPAGÉ par loupe-01 LA SESSION CLOSE) ; V6 LA FALSIFICATION (T[1] muté d'un ulp : 7/7 vecteurs dorés échouent — ATTRAPÉS PAR LES VECTEURS OFFICIELS avec rax = 0 exigé [jamais un vert par accident de refus], la table restaurée re-passe, l'anti-muet 16 octets, le tampon de vue INTACT pendant le calcul [l'exclusion de famille], le journal INTACT, le panneau TOUJOURS celui du disque).

**Alternatives rejetées.** Relocaliser les octets hérités aux slots neufs avec re-calcul des déplacements RIP (rejetée : R7 exige le byte-identique, un octet ré-écrit — même « équivalent » — est une contrebande ; et la preuve d'équivalence serait un second harnais) ; copier les tables K/H0 au domaine loupe (rejetée : la source unique vit à tls13/layout.py, le plan loupe RENVOIE — jamais une seconde déclaration) ; refuser le fichier vide à l'ouverture (rejetée : le vide est un fichier réel du quotidien — l'éditeur du projet ouvre des fichiers vides, le panneau du vide est défini par RFC 1321 et FIPS 180-4, la session née entière SANS la fenêtre est l'arbitrage honnête, consigné en révision 3 nommée) ; l'intégrale 2 Gio au harnais (rejetée : ~33 M blocs émulés, des heures de labo pour un cas que le terrain rendra en secondes — le refus au comportement + la borne dans les octets + le cas nommé pour le kit M10-(d), la découpe honnête) ; lire le verdict en rax 64 bits (rejetée : le verdict VIT dans eax, la table des SEPT verdicts est 32 bits — le harnais lit ce que le bloc rend, la convention de la charte § 9).

**Les frontières du geste.** AUCUN arbre signé touché (le garde sceau I vérifié AVANT consignation : 13 arbres VERTS) ; le proxy 1.0.0 et la carte tls13 1.0.0 INTACTS (l'anti-rollback armé — les scellés sont LUS, jamais écrits) ; AUCUNE clé, AUCUN coffre réel, AUCUN fragment touchés ; la dette de cérémonie D166/D171 DEMEURE (le 14e arbre et l'extension du registre figé attendent la cérémonie d'ère — AVANT tout build, M10-(d)). Livrables : loupe/notation/brouillons/loupe-01..07.asm (les sept brouillons), loupe/notation/loupe-01..07.asm (les notations explicites), loupe/outils/auteur.py (l'outil d'auteur au mode --mesurer), loupe/layout.py (l'adressage ARRÊTÉ : les slots, les zones, l'IAT, les adresses scellées), loupe/harnais_noyau.py (l'instrument au mini-OS virtuel), loupe/I/loupe-01-ouvrir.md (révisions 2 et 3 nommées), loupe/I/README.md (le chantier (b) COMPLET + la règle des adresses scellées), le présent script.
## D174 — LE CHANTIER M10-(c) RÉALISÉ : LES FAMILLES RENDU + NAVIGATION LOUPE-08..14 NOTÉ-MESURÉ-PROUVÉES (le critère du plan TENU : l'oracle à scénarios VERT — l'écran attendu octet par octet pour des états donnés — et la falsification attrapée) ; LE MINI-GUI VIRTUEL DU HARNAIS (la file de messages scriptée, le Dispatch qui appelle LA PROCÉDURE au pointeur enregistré, le DC qui enregistre chaque goutte, les échecs paramétrables, ExitProcess qui termine) ; LES HÉRITAGES libc-02 ET win-03 AUX ADRESSES SCELLÉES (la règle du geste (b) exécutée : l'IAT démo @0x2818+ réservée aux déplacements scellés de la boucle)

**Le contexte qui fonde la décision (08/11, au soir).** La suite annoncée à l'Entrée 196 était M10-(c) : le rendu + la navigation (l'oracle à scénarios). Le développeur commande la suite (« ok continue »). Le modèle M10-(b) est rejoué au domaine neuf — AUCUN build : la cérémonie d'ère précède (D168 : la remise est exigée pour construire(), jamais pour la notation), la dette D166/D171 demeure, le garde reste à 13 arbres VERTS.

**Les règles.** (1) **L'ORDRE DU TASSEMENT, UNE RAISON D'ARCHITECTURE** : 08 (la feuille pure) · 10 (le peintre) · 11 · 12 · 13 (la feuille pure) · 14 (qui compose 12 et 13) · **LOUPE-09 DERNIER** — le bloc d'entrée (WinMain + LA PROCÉDURE) : sa table de routage S'ÉTENDRA au chantier (d) (les blocs 15-18 n'existent pas : leurs messages demeurent chez DefWindowProcW à (c), révision nommée à venir) ; placé DERNIER, l'extension ne bougera QUE son propre slot — les notations (c) de 08/10/11/12/13/14 demeurent INTACTES, la famille édition suivra à sa suite. Les appelés précèdent l'appelant. (2) **LA RÉSERVE D'ENTRÉE S'INCLINE (D161)** : la préfiguration 64 o @0x4000 ne tient pas l'écran mesuré (874 o) — WinMain vivra à SON slot (loupe-09, le dernier) et l'AddressOfEntryPoint du futur build visera LOUPE09_VA TEL QUEL (aucune fiction de trampoline : l'entrée est UNE adresse, celle du bloc). (3) **LES HÉRITAGES AUX ADRESSES SCELLÉES — LA RÈGLE DU GESTE (b) EXÉCUTÉE** : libc-02 memcmp POSE @0x1180 (loupe-13 teste chaque candidat par le scellé M1 — JAMAIS une boucle réécrite) et win-03 LA BOUCLE POSE @0x15C0 (loupe-09 l'appelle PAR LA CARTE : les octets de demo.exe 0.3.0, dont les TROIS déplacements RIP codés visent les slots IAT user32 DE L'IMAGE DÉMO — l'image loupe RÉSERVE les TROIS qwords @0x2818/0x2820/0x2828 : la double entrée n'est pas une redondance, c'est le PRIX du déplacement scellé ; la DOUBLE PREUVE : les extraits des scellés == les octets émulés ET les notations d'origine [m1/libc-02-memcmp, demo/win-03-boucle] ré-assemblées == les extraits). (4) **LE MINI-GUI VIRTUEL — LA PIÈCE NEUVE DU GESTE** : les 15 feuilles user32 + 6 gdi32 de l'IAT du geste servies par des shims à l'ABI msx64 — la file de messages SCRIPTÉE (GetMessageW dépile, la file vide rend WM_QUIT), **le Dispatch qui APPELLE LA PROCÉDURE au pointeur enregistré par RegisterClassExW** (la pile reçoit une adresse magique, rip vise la procédure, la réponse y revient — la mécanique EXACTE d'USER32 réduite au laboratoire, une seule emu_start plate), le DC qui ENREGISTRE chaque TextOutW avec ses coordonnées et ses couleurs (l'expansion latin-1 lue MOT À MOT), la police mesurée une fois (16/8), le client rect, l'ascenseur (GetScrollInfo nTrackPos / SetScrollInfo), les échecs paramétrables (BeginPaint nul, RegisterClassExW nul, la police muette), ExitProcess qui TERMINE l'émulation (le code consigné) ; les 5 feuilles du chantier (d) + GetModuleHandleW demeurent AU MORT (le compteur dénonce). (5) **L'ORACLE À SCÉNARIOS — LE CRITÈRE DU PLAN** : le modèle PYTHON INDÉPENDANT recompose l'écran attendu (la ligne 77 o du format du plan, l'entête, la grille bornée G = min(24, ceil(remplissage/16), lignes_affichables − 3), la barre-état, le panneau) depuis les TÉMOINS et l'état — JAMAIS depuis les octets du bloc — et la comparaison est OCTET PAR OCTET sur les 2320 o de la zone ECRAN ; les scénarios : la vitrine SANS session (l'usage, « - », l'ascenseur INTACT — le repli de loupe-11), le témoin ouvert PAR LA LIGNE DE COMMANDE (la session née AVANT la vitrine, le panneau == hashlib), la cellule active INVERSÉE à l'abscisse exacte (x = MARGE_X + (10 + 3·col + médian)·char_w), la marque sale (MODIFIÉ + l'astérisque), LE ROUTAGE CONSTATÉ (chaque message chez son bloc, les appels comptés un à un, DefWindowProcW pour le reste), le refus à l'ouverture (« fichier introuvable » à la barre, la vitrine VIDE VRAIE), E1/E2 (MessageBoxW PUIS ExitProcess(1), la boucle JAMAIS lancée). (6) **LE PLANCHER QUI NE RECULE JAMAIS — LA CORRECTION DU PREMIER JET** : le premier jet de loupe-14 repartait à départ zéro à chaque fenêtre — le recouvrement RE-TROUVAIT l'occurrence courante à l'infini (F3 immobile) ; le témoin à frontières (les occurrences n'existent QU'à cheval sur chaque frontière de 64 Kio) l'a attrapé AU PREMIER PASSAGE : le plancher de recherche ne recule jamais (une fenêtre manquée y avance le premier départ non examiné ; départ_rel = plancher − bord, borné à 0 — la règle de la spec lue dans toute sa portée). (7) **LES LECTURES DU GESTE (la notation confronte la spec, chaque lecture consignée)** : LA BARRE-ÉTAT AUX QUATRE MODES (0 RIEN · 1 ALLER · 2 CHERCHER · 3 MESSAGE = aucune saisie + le refus nommé au tampon — le « mode = 0 » des E1/E2/E3 de loupe-12/14 se lit LA SAISIE FERMÉE : la barre nomme, la saisie n'écoute plus ; l'acquittement par toute frappe ramène 0) ; LA BARRE ANCRÉE AU BAS (le panneau d'empreintes TOUJOURS visible — la grille cède la place : lignes_affichables − 3, l'entête + les deux lignes du panneau réservées ; la spec nommait la formule MARGE_Y + ligne·ligne_h pour chaque ligne de l'ECRAN : la grille la tient, la barre s'ancre au bas — l'oracle la juge) ; LE TIRET ASCII ET LE POINT MÉDIAN 0xB7 (l'expansion latin-1 EXACTE de loupe-10 I4 n'élève que 0x00-0xFF : l'ém-dash U+2014 de la spec ne vit qu'aux chaînes UTF-16 pilotées AUX API — le titre — jamais à la barre) ; LES CODES DE CONTRÔLE 0x06/0x07 PAR WM_CHAR (Ctrl+F ouvre CHERCHER, Ctrl+G ouvre ALLER : aucune feuille GetKeyState au plan, l'état du clavier ne se sonde pas, le caractère ctrl EST le message) ; LE CADRE RBP DE LOUPE-10 (les six sous-routines locales partagent le cadre du bloc — chaque local à son déplacement RBP STABLE à travers les appels internes, le 5e argument des TextOutW vivant à [rsp+0x20] dans la zone LIBRE du bas : aucun local n'y vit, jamais un clobber) ; LE hInstance DE L'ABI DE WINMAIN (rcx de l'entrée — D33 tenu par l'ABI ; GetModuleHandleW attend son geste, le mort le garde) ; loupe-10 porte GetLastError (E1/E2 : le code consigné — la spec l'exige, l'IAT du plan l'accepte, retiré de l'attribution InvalidateRect : le peintre ne s'invalide pas lui-même, I3 de loupe-09). (8) **LA FALSIFICATION — ctl_flush_tb** : le cache de traduction d'unicorn ne révoque pas toujours un bloc déjà traduit après une écriture mémoire (la mutation du geste fut d'abord muette PAR LE CACHE après 1 500 exécutions) : chaque mutation et restauration VIDE LE CACHE (uc.ctl_flush_tb, la voie officielle) — jamais une falsification muette par l'outil ; la falsification exigée DANS LES DEUX SENS (le muté diverge, le restauré re-passe).

**Le harnais (loupe/harnais_rendu.py — 53 contrôles · 53 VERTS × 3 graines [20261108, 424242, 777777]).** V0 les pièces (demo.exe relu md5+sha256 — l'ancre R7 de win-03 ; les SEPT specs relues ; les slots (c) recomptés : 08@0x49C0 → 10@0x4B00 → 11@0x5180 → 12@0x5400 → 13@0x5740 → 14@0x5800 → 09@0x5C00, fin 0x5F80 ; les adresses .rdata du rendu [l'entête, les tables HEX/HEXL, les 19 libellés, l'UTF-16], l'IAT démo) ; V1 le round-trip R5 × 7 + les déplacements RIP aux symboles du plan (121 déplacements) + les appels directs à la liste fermée (le réseau des specs) + les feuilles IAT par bloc + L'HÉRITAGE R7 CONSTATÉ (la double preuve) + LA PROCÉDURE relue depuis l'étiquette de sa notation + aucun syscall ; V2 loupe-08 (le doré proxy + la ligne finale incomplète + les 16 longueurs + 1 500 lignes différentielles == le modèle + les TROIS rejets la sortie INTACTE) ; V3 loupe-13 (le corpus de l'école + 1 500 cas == bytes.find, alphabets plein et pauvre + les marques de proxy + les TROIS rejets) ; V4 loupe-14 (LA CHAÎNE au fichier entier == bytes.find + LE RECOUVREMENT PAR CONSTRUCTION [le témoin à frontières, TROUVÉES aux trois] + 12 motifs différentiels sur 70 000 o + les rejets nommés : impairs/ZZ/vide → -5 « paires hexa attendues », sans session → -4, le ReadFile en échec → -6 relayé la position intacte) ; V5 les bornes (vue_max/clamp rejoués sur 10 000 tailles == la règle du plan) + les scénarios (le pas de TROIS lignes vérifié, LA POIGNÉE AU BOUT : la dernière fenêtre voit le dernier octet, l'ascenseur synchrone max == vue_max/16 ; le petit fichier : RIEN relu, les compteurs ; WM_SIZE recalculé ; le saut exact : le curseur à 0x1000, la vue recalée à la 12e ligne, L'ÉCRAN ATTENDU OCTET PAR OCTET ; le 9e chiffre ignoré, VK_SUPPR retire, VK_ECHAP annule TOUT ; les refus NOMMÉS à la barre : -5 « saisie mal formée », -3 « hors bornes », -4 « aucun fichier ouvert ») ; V6 L'ORACLE À SCÉNARIOS (les scénarios de la règle 5 — chaque écran == le modèle octet par octet) ; V7 LA FALSIFICATION (les quatre mutations + l'anti-muet aux 332 positions + LE RECOUVREMENT MUTÉ : l'occurrence à cheval MANQUÉE puis TROUVÉE — la preuve du recouvrement exigée DANS LES DEUX SENS).

**Alternatives rejetées.** Réserver l'IAT démo entière @0x2800-0x2868 (rejetée : seuls les TROIS slots visés par les déplacements scellés sont requis — la réserve minimale, le reste demeure au plan) ; un trampoline d'entrée @0x4000 (rejetée : l'entrée est UNE adresse, celle du bloc — D33 l'image PI, D161 la mesure décide ; des octets hors notation seraient une contrebande) ; GetKeyState pour les combinaisons (rejetée : les codes de contrôle vivent par WM_CHAR — aucune feuille supplémentaire, l'état du clavier ne se sonde pas) ; loupe-16 noté à (c) pour la table complète (rejetée : la découpe du plan est la loi — l'édition vit à (d), la table s'y étendra, la révision est nommée) ; garder le recouvrement à départ zéro (rejetée : le témoin à frontières démontre la re-trouvaille à l'infini — le plancher qui ne recule jamais est la règle, la correction est consignée) ; l'expansion UTF-16 complète à la barre (rejetée : I4 de loupe-10 EXIGE l'expansion latin-1 exacte 0x00-0xFF — le tiret ASCII et le point médian 0xB7, jamais U+2014 à la barre).

**Les frontières du geste.** AUCUN arbre signé touché (le garde sceau I vérifié AVANT consignation : 13 arbres VERTS, cle deposee reelle) ; le proxy 1.0.0 et la carte tls13 1.0.0 INTACTS (l'anti-rollback armé — les scellés sont LUS, jamais écrits) ; AUCUNE clé, AUCUN coffre réel, AUCUN fragment touchés ; la dette de cérémonie D166/D171 DEMEURE (le 14e arbre et l'extension du registre figé attendent la cérémonie d'ère — AVANT tout build, M10-(e)). Livrables : loupe/notation/brouillons/loupe-08..14.asm (les sept brouillons), loupe/notation/loupe-08..14.asm (les notations explicites), loupe/layout.py (l'adressage ARRÊTÉ : les slots (c), les pièces .rdata du rendu, les libellés, l'IAT démo, les modes de la saisie), loupe/outils/auteur.py (les sept blocs + les symboles du rendu), loupe/harnais_rendu.py (l'oracle à scénarios au mini-GUI virtuel), loupe/I/README.md (le chantier (c) COMPLET + les lectures du geste), le présent script.
## D175 — LE CHANTIER M10-(d), PREMIÈRE MOITIÉ, RÉALISÉ : LA FAMILLE ÉDITION LOUPE-15..18 + LA TABLE DE ROUTAGE DE LOUPE-09 ÉTENDUE (r2) NOTÉES-MESURÉES-PROUVÉES (le disque saisissable et la mort du harnais ; le réseau de la garde 16↔17↔18 par tous les chemins ; l'écriture à l'octet prouvée différentielle) ; LE KIT TERRAIN ATTEND LA CÉRÉMONIE D'ÈRE (la dette D166/D171 nommée : le 14e arbre avant tout build)

**Le contexte qui fonde la décision (08/11, au soir).** La suite annoncée à l'Entrée 197 était M10-(d) : l'édition + le kit terrain. Le développeur commande la suite (« continue M10… »). LA DÉCOUPE DU PLAN EST LA LOI : la notation de l'édition est un geste de LABO (la cérémonie d'ère précède le BUILD, jamais la notation — le miroir M8/M9, Entrées 157/158 : la remise est exigée pour construire()) ; le kit terrain, lui, exige le build — LA CÉRÉMONIE D'ÈRE LE PRÉCÈDE DONC : le chantier se coupe en deux moitiés, la première réalisée ici (la famille notée-mesurée-prouvée), la seconde (le build loupe.exe + le kit livré au /test, modèle m9f) attend le geste hors-ligne du développeur. AUCUN build : la dette D166/D171 demeure, le garde reste à 13 arbres VERTS.

**Les règles.** (1) **LA TABLE DE ROUTAGE ÉTENDUE — LA RÉVISION NOMMÉE TENUE** : la promesse du geste (c) (« la table de routage s'étendra au chantier (d) sans cascade sur les autres notations ») est EXÉCUTÉE — loupe-09 croît de 874 → 1135 o (slot 0x380 → 0x480) : WM_DESTROY 0x0002 et WM_CLOSE 0x0010 → loupe-18, les HUIT flèches (VK_PRIOR/NEXT/END/HOME/LEFT/UP/RIGHT/DOWN, 0x21..0x28 d'un seul encadrement) HORS SAISIE (mode = 0) → loupe-15, Ctrl+S 0x13 PAR WM_CHAR (LE CODE DE CONTRÔLE — la voie du geste (c) pour 0x06/0x07 : aucune feuille GetKeyState au plan, l'état du clavier ne se sonde pas) → loupe-17, VK_SUPPR et les SEIZE chiffres hexa (les minuscules portées aux majuscules) → loupe-16 ; les notations (c) de 08/10/11/12/13/14 demeurent INTACTES (aucun octet bougé — la promesse tenue sur pièces), la famille édition suit À LA SUITE du slot croissant. (2) **L'ATTENTE CONSOMMÉE PAR L'ENGAGEMENT** : « le premier chiffre attend, le second ENGAGE » (la spec de loupe-16) se lit dans toute sa portée : l'engagement CONSOMME l'attente (succès OU refus — jamais un nibble zombie en attente), le premier chiffre SAUVÉ À r10d AVANT la consommation (la leçon du premier jet : la zone effacée avant la lecture, l'octet se serait composé du second chiffre seul — le journal portait 0x0D pour « 4d », l'écran attendu l'a attrapé AU PREMIER PASSAGE) ; VK_SUPPR à l'attente efface actif ET valeur (l'état NET). (3) **LA VUE SUIT L'AVANCE — L'INVARIANT DU DOMAINE** : « le curseur ne sort JAMAIS de l'écran » (le README du domaine) tient AUSSI à la saisie : le pas de loupe-16 (Q4 : le curseur AVANCE) porte LE RENVOI de loupe-15 Q3 (la même règle : les lignes visibles de la vitrine — METRIQUES.lignes − 3, capées 24, LA LECTURE STRICTE de la spec [jamais perdu hors écran, y compris la vitrine rétrécie ; à la vitrine 0.1.0 la fenêtre == le remplissage 384 : le miroir exact du commit de loupe-12] — le recadrage du plan, loupe-02 LA PREMIÈRE le refus relayé la vue inchangée) ; la relecture SEULEMENT au recadrage (le harnais compte les lectures : la vue ne bouge QUE POUR SUIVRE). (4) **L'ÉCRITURE À L'OCTET — L'UNITÉ EST L'OCTET** : loupe-17 écrit CHAQUE entrée du journal DANS SON ORDRE DE SAISIE par SetFilePointerEx + WriteFile d'UN SEUL octet (jamais une plage ; le pointeur d'écrits NUL : la poignée est synchrone) ; l'échec est FAIL-CLOSED (le journal DEMEURE, la marque demeure, les octets déjà écrits le restent — l'échec ne perd RIEN, le geste se reprend : le second Ctrl+S REPREND ET FINIT, prouvé) ; LE TÉMOIN « N o écrits · 0xAABBCCDD..0xEEFFGGHH » composé AVANT LA VIDANGE (le journal est la source du témoin : dec + chaine + hex8, LES SOUS-ROUTINES LOCALES AU CADRE RBP — le modèle loupe-10). (5) **LE RÉSEAU DE LA GARDE 16↔17↔18** : la perte d'octets non sauvés exige DEUX gestes — loupe-16 RÉ-ARME la garde à CHAQUE écriture (refus_quitter = 0 : après une nouvelle écriture, le premier Alt+F4 re-vient avertir), loupe-17 la LÈVE à chaque sauvegarde réussie, loupe-18 la POSE au premier refus (la phrase à la barre « MODIFIÉ - Alt+F4 encore pour quitter sans sauver, Ctrl+S pour sauver », MessageBeep : le refus s'entend, verdict -5) et ne tranche qu'au second (DestroyWindow) ; WM_DESTROY (envoyé par DestroyWindow) ferme la session par loupe-03 (le journal ABANDONNÉ DÉLIBÉRÉMENT — les octets non sauvés sont une VOLONTÉ), PostQuitMessage(0) rend la boucle héritée win-03, WinMain retourne, ExitProcess(0) — la sortie ne sauvegarde JAMAIS elle-même. (6) **LE DISQUE SAISISSABLE ET LA MORT — LES PIÈCES NEUVVES DU HARNAIS** : l'OS virtuel gagne un WriteFile à l'ABI msx64 (l'écriture à la position de la poignée dans le fichier virtuel SAISISSABLE — FichierEditable : le contenu matérialisé à la première écriture, TOUJOURS des bytes au lecteur [unicorn refuse les bytearray — la leçon du premier passage], l'échec armé au Nième appel, le journal des écritures) ; le GUI virtuel gagne ses trois feuilles de sortie : DestroyWindow (qui ENVOIE WM_DESTROY à la procédure PAR LA MÊME MÉCANIQUE que le Dispatch — la pile reçoit l'adresse magique, rip vise la procédure : la mort de la fenêtre est la mécanique EXACTE d'USER32 réduite au laboratoire), PostQuitMessage (la file quittée — GetMessageW rend 0, la boucle héritée rend), MessageBeep (le coup enregistré) ; les QUATRE feuilles du (d) VIVENT à l'IAT, GetModuleHandleW SEUL demeure au mort (le hInstance de l'ABI de WinMain, D174). (7) **LES REJETS NOMMÉS DE L'ÉDITION** : sans session -4 « aucun fichier ouvert » (16/17) ; LA CELLULE FANTÔME -3 « hors bornes » (le curseur forgé hors [vue, vue+remplissage) : un état forgé, le curseur visible étant l'invariant — RIEN au journal, le refus PRÉCÈDE ; le fichier VIDE y vit : aucune cellule n'existe) ; LE JOURNAL PLEIN -3 « journal plein - Ctrl+S » (256 DISTINCTS : RIEN perdu, l'octet refusé n'entre pas) ; le non-hexa IGNORÉ proprement (les seize chiffres seuls écoutent) ; « rien à sauver » (le journal vide : l'état nommé, PAS un échec, AUCUN WriteFile compté).

**Le harnais (loupe/harnais_edition.py — 45 contrôles · 45 VERTS × 3 graines [20261108, 424242, 777777]).** V0 les pièces (les TROIS scellés relus — proxy.exe 1.0.0, selftest.exe M1, demo.exe 0.3.0 : les ancres R7 ; les QUATRE specs du geste ; les slots (d) recomptés : 09 r2 @0x5C00 [0x480] → 15 @0x6080 [0x1C0] → 16 @0x6240 [0x2C0] → 17 @0x6500 [0x240] → 18 @0x6740 [0xC0], fin 0x6800 ; les 5 libellés du (d) @0x2520-0x259E ; LA TABLE ÉTENDUE déclarée dès la spec R1 du geste (a)) ; V1 le round-trip R5 × 5 + les appels directs à la liste fermée (les sous-routines locales exceptées) + LA ROUTE CONSTATÉE (VK_BAS → 15 le curseur bouge ; la touche hors table ET les flèches EN MODE SAISIE → DefWindowProcW comptées le curseur INTACT ; '4' → 16 le nibble en attente ; 'z' → le défaut ; Ctrl+S → 17 « rien à sauver » AUCUN WriteFile ; WM_CLOSE → 18 : DestroyWindow → WM_DESTROY ENVOYÉ → loupe-03 + PostQuitMessage — LA MORT COMPLÈTE, la poignée rendue) ; V2 loupe-15 (le différentiel 10 000 touches == le modèle à CHAQUE pas : le curseur ET la vue, la relecture EXACTEMENT quand la vue bouge ; LES BORDS des arrêts NOMMÉS rax = 0 quand même la vue INTACTE ; VK_DEBUT/VK_FIN à la ligne finale incomplète — la fin RÉELLE ; LA VUE SUIT à l'écran attendu octet par octet ; LA VITRINE RÉTRÉCIE la lecture stricte ; le repli sans session ; LE VIDE aucune cellule) ; V3 loupe-16 (le différentiel 10 000 frappes : le journal PAR DÉCALAGE, le remplacement, la borne 256 refusée NOMMÉMENT, l'attente consommée, le tampon, la marque, la garde, le pas, la vue — le modèle indépendant ; le scénario « 4d » L'ÉCRAN ATTENDU ; LES REJETS ; VK_SUPPR à l'attente ; LA GARDE RÉ-ARMÉE après la sauvegarde) ; V4 loupe-17 (le différentiel 1 000 scénarios : le disque APRÈS == le modèle SEULEMENT les N octets, la taille CONSTANTE, EXACTEMENT N WriteFile ; LE TÉMOIN à la barre + le panneau RE-NÉ == hashlib + l'astérisque parti — l'écran attendu ; « rien à sauver » AUCUN appel compté ; L'ÉCHEC FAIL-CLOSED : le 2e WriteFile refuse, le premier ACQUIS, le journal DEMEURE, le second Ctrl+S REPREND ET FINIT ; sans session -4) ; V5 loupe-18 (la sortie directe ; LE DOUBLE-GESTE : le refus -5, LA PHRASE, LE BEEP, la fenêtre DEMEURE, le second tranche ; LE RÉSEAU par tous les chemins ; WM_DESTROY le disque INTACT — l'abandon) ; V6 L'ORACLE À SCÉNARIOS (LA BOUCLE COMPLÈTE par la ligne de commande : ouvrir, éditer, sauver, peindre, Alt+F4 — LA MORT COMPLÈTE le disque SAUVÉ == le modèle, ExitProcess(0) ; LE CHEMIN DE L'ABANDON : le refus, le beep, le second geste, LE FICHIER INTACT ; LA RÉ-OUVERTURE : la persistance, les empreintes recoupées hashlib ; LE TÉMOIN peint à la barre) ; V7 LA FALSIFICATION (la vue qui suit MUTÉE : le curseur sort de l'écran — restauré la vue suit ; LA GARDE DE 16 non ré-armée : la perte d'un seul geste — restaurée le refus revient ; LA GARDE DE 17 non levée : l'avertissement pour rien — restaurée le quitte-après-sauvegarde ; L'OCTET DE TROP : l'écriture mutée à 2 o — restaurée UN octet exactement ; l'anti-muet du témoin).

**Alternatives rejetées.** Couper le (d) en deux chantiers du plan (rejetée : la rangée demeure UNE — la découpe se consigne DANS la rangée, la notation réalisée, le kit attend la cérémonie : le plan est la loi, la cérémonie est la porte de processus) ; loupe-16 appelant loupe-15 pour la vue (rejetée : la règle est RÉ-ÉCRITE locale — le domaine ne connaît pas de 19e bloc, le renvoi est nommé) ; garder le nibble après l'engagement (rejetée : « le second chiffre engage » — l'attente CONSOMMÉE, succès ou refus ; le premier jet laissait la zone vivante : la comparaison du harnais l'a attrapé) ; composer le témoin APRÈS la vidange (rejetée : le journal est la SOURCE du témoin — vidé d'abord, le témoin mentirait) ; l'écriture par plage (rejetée : l'unité est l'octet, I4 de loupe-17 — un hexadécimal éditeur ne crée pas d'octets ; le mutant à 2 o le prouve) ; GetKeyState pour Ctrl+S (rejetée : 0x13 par WM_CHAR, la voie des codes — aucune feuille de plus).

**Les frontières du geste.** AUCUN arbre signé touché (le garde sceau I vérifié AVANT consignation : 13 arbres VERTS, cle deposee reelle) ; le proxy 1.0.0 et la carte tls13 INTACTS ; AUCUNE clé, AUCUN coffre réel, AUCUN fragment touchés ; la dette de cérémonie D166/D171 DEMEURE (le 14e arbre et l'extension du registre figé attendent la cérémonie d'ère — AVANT tout build, la seconde moitié du (d)). Livrables : loupe/notation/brouillons/loupe-15..18.asm (les quatre brouillons) + loupe-09-ecran.asm (la table étendue), loupe/notation/loupe-15..18.asm + loupe-09-ecran.asm (les notations explicites), loupe/layout.py (l'adressage ARRÊTÉ : les slots (d), les 5 libellés @0x2520+, les constantes du journal, Ctrl_S/WM_DESTRUCTION), loupe/outils/auteur.py (les 18 blocs — la couche du domaine ENTIÈRE), loupe/harnais_edition.py (l'oracle au disque saisissable et à la mort), le présent script.
## D176 — LA SPÉCIFICATION v0.8.0 : LA CONSOLIDATION DU PROGRAMME D'APRÈS M9 (le jalon M9 — TLS 1.3 pur en blocs scellés, le domaine `tls13` — FRANCHI : les 28 blocs notés-mesurés-prouvés, le septième run terrain vert recoupé 34/34 sur pièces croisées, LA SESSION RÉELLE — la ligne applicative chiffrée ÉCHANGÉE avec un serveur réel —, la finale `1.0.0` SCELLÉE sur recoup exigé comme pièce [D170]) ; LE TEST GRANDEUR NATURE OUVERT (le jalon M10, D171 : « Loupe », l'éditeur hexadécimal au panneau d'empreintes — la couche I de 18 spécifications [D172] et les QUATRE chantiers de notation accomplis [D173/D174/D175 : les 18 blocs NOTÉS-MESURÉS-PROUVÉS]) ; LA DETTE DU QUATORZIÈME ARBRE NOMMÉE (la cérémonie d'ère du TGN précède tout build — le garde demeure à 13/13 jusque-là) ; le projet fils COFFRE-FORT dégelé en parallèle (D171, D135 amendée)

**Le contexte qui fonde la décision (08/11, la demande du développeur).** La demande du développeur porte la mise à jour du document PDF Protocole TRIADE après les gestes du TGN. Le constat du geste : la spécification vivante v0.7.0 est EN RETARD SUR LE PROGRAMME sur quatre points nommés — le § 18 titre « jalons M0 à M9 » et tient M9 « ouvert » alors que M9 est FRANCHI (finale 1.0.0 scellée le 07/11, Entrée 193/D170 : la session réelle la ligne applicative chiffrée, le témoin « HTTP/1.1 200 OK » déchiffré par la machine, l'épinglage -6 nommé, proxy.exe byte-identique 446279f3…) ; le TGN ouvert au D171 (l'application « Loupe », le domaine `loupe`) et ses QUATRE chantiers de notation accomplis (D172–D175) ne vivent nulle part au document ; le § 13.5 s'arrête aux cérémonies des ères M8/M9 alors que l'ère du TGN porte sa dette nommée (le 14e arbre, D166/D171) ; le projet fils COFFRE-FORT demeure « développement différé » alors que D171 l'a dégelé. Le versionnement suit les RÉVISIONS, jamais les franchissements (addendum Task 62) — mais un programme entré en exécution EST une révision en attente de sa passation : la v0.8.0 est la passation du programme d'après M9 dans la spécification, le miroir exact de ce que D169 fit pour le programme d'après M7.

**Les règles.** (1) **Le programme d'après M9 entre en spécification** : l'état des jalons est CONSTATÉ — M0–M9 FRANCHIS (balises 0.2.0 à 0.9.0 et 1.0.0), M10 OUVERT (le TGN, D171) : la couche I complète (18 spécifications en cinq familles, D172) et les quatre chantiers de notation accomplis (D173 le noyau fichier + empreintes, D174 le rendu + la navigation, D175 l'édition + la table de routage de loupe-09 étendue en révision nommée) — les 18 blocs NOTÉS-MESURÉS-PROUVÉS (59 + 53 + 45 contrôles verts aux trois graines sur les trois harnais). (2) **Le sceau est consigné à son état réel** : TREIZE arbres signés + LA DETTE DU QUATORZIÈME nommée — l'ère du TGN suit la discipline des ères (D166 règle 8 : la dette à la naissance ; D168 : la charge au geste ; D163 : la continuité par le déterminisme Ed25519) ; le § 13.5 étendu consigne la cérémonie À VENIR (la remise FRAÎCHE des quatorze arbres au /Cérémonie, le geste hors-ligne du développeur à la clé du 04/11, les pièces au coffre /test, le garde à QUATORZE arbres VERTS après installation — puis le build de Loupe peut naître). (3) **Le TGN entre au § 18** : la rangée M10 avec ses critères de sortie mesurables (coder une application réelle NEUVE entièrement avec TRIADE, de l'intention à l'octet livré ; l'oracle à scénarios vert ; la balise `loupe 0.1.0` scellée sur run terrain recoupé) et le paragraphe du programme (l'épreuve de la MÉTHODE ENTIÈRE — le modèle RoomEq s'arrêtait au recodage, le TGN exige la CRÉATION). (4) **Aucune règle du cœur n'est modifiée, aucune couche n'est ajoutée à l'exécution, la hiérarchie est inchangée** — la révision consolide, elle ne légifère pas.

**Alternatives rejetées.** Attendre la clôture de M10 pour réviser (rejeté : la consolidation suit le PROGRAMME, pas la finale — M9 franchi ET le TGN ouvert sont DEUX moteurs d'une même passation, le précédent D169 fut la passation d'un programme en cours) ; mettre l'application « Loupe » sous le sceau AVANT la cérémonie (rejeté : le garde suit le calendrier de la cérémonie, jamais l'inverse — le 14e arbre exige la clé hors-ligne du développeur, le laboratoire ne signe jamais à sa place) ; ajouter un profil de cible pour le TGN (rejeté : le profil primaire `x86-64-win11-pe` est l'épreuve ; l'universalité est déjà prouvée M6/M7) ; sceller la 0.1.0 de Loupe au build (rejeté : la balise de développement naît au build — geste de BUILD jamais scellage, miroir M6/M7/M8 ; la 0.1.0 se scellera sur le run terrain vert recoupé) ; signer les sources `docs/` sous le sceau courant (rejeté : le modèle par-version demeure, `v06/I/README.md` § 1).

**Frontières.** Les balises INTACTES (win 0.9.0 / linux 0.7.0 / riscv 0.8.0 / tls13 1.0.0 — la révision documente, elle ne scelle rien) ; l'archive v0.7.0 DEMEURE (docs/Protocole_TRIADE_v0.7.0_Specification.pdf, dernier build consigné sha256 dd36eb41…, 999 631 o — rien ne se jette) ; le *Livre du Coffre* v1.1 INCHANGÉ (la révision ne touche pas le coffre) ; la chaîne spec_v070 devient spec_v080 par COPIE (l'archive spec_v070 DEMEURE au dépôt — le modèle des révisions : l'ancienne chaîne reste dans l'histoire). Les pièces : docs/PROTOCOLE_TRIADE.md (v0.8.0, révisé PAR SCRIPT revision_v080_md.py), scripts/revision_v080_tex.py (les 23 remplacements LaTeX ASSERTÉS), scripts/spec_v080/ (la chaîne), scripts/spec_v080/verify_spec.py (le cahier V1–V16), docs/Protocole_TRIADE_v0.8.0_Specification.pdf (l'artefact, 45 pages, sha256 95226c2b24dd…, empreinte consignée PAR LE BUILD n°26
## D177 — LA CÉRÉMONIE D'ÈRE DU TGN ARMÉE : le registre figé de m0 ÉTENDU au domaine `loupe` (M10) et l'arbre `loupe` ENTRÉ à la table canonique du sceau I (le quatorzième — `loupe.1`, l'arbre complet des 19 fichiers : le README + les 18 spécifications) ; la remise FRAÎCHE des QUATORZE arbres RÉGÉNÉRÉE AU GESTE (D168 rejouée : DEUX empreintes nouvelles [m0 667fb5ae… le registre étendu ; loupe 59e4871a… l'arbre neuf], les douze autres inchangées) et SERVIE au dossier /Cérémonie du Drive avec le LISEZMOI pas à pas ; la dette D166/D171 ÉCHUE AU BUILD — le geste hors-ligne du développeur (la clé du 04/11, « JAMAIS generer ») demeure LE seul chemin vers le build de Loupe

**Le contexte qui fonde la décision (08/11 au soir, la demande du développeur).** « go pour la cérémonie » : le message arme la cérémonie d'ère que le programme annonçait (la ligne SUITE de l'Entrée 199). Les quatre chantiers de notation sont accomplis (D172–D175 : les 18 blocs NOTÉS-MESURÉS-PROUVÉS), la couche I est FINALE, la spécification v0.8.0 livrée — la dette de cérémonie D166/D171 est ÉCHUE AU BUILD : aucun octet de build ne naîtra avant la remise du développeur installée (le garde suit le calendrier de la cérémonie, jamais l'inverse — § 13.5).

**Les règles.** (1) **L'extension du registre figé vit AU GESTE de la cérémonie** (D168 : la charge se prépare au geste — l'ouverture ANNONCE, la cérémonie EXIGE) : m0/I/README.md § 2.1 porte désormais `loupe` (M10), m0 est DIVERGÉ nommément (CODE 10, fichier modifié : README.md) — l'extension promise par la couche I de Loupe à sa naissance (D171, règle 8). (2) **Le quatorzième arbre entre à la table canonique** : `loupe` (loupe.exe, l'éditeur hexadécimal au panneau d'empreintes), balise `loupe.1`, à sa place d'ère après `tls13.1` — l'arbre est NEUF (CODE 12 : manifeste déposé absent), sa première signature naîtra de cette cérémonie ; la spec v06/I DEMEURE figée à l'ère 0.6.0 (la table vivante est celle de l'outil, le sceau ne se re-spécifie pas à chaque ère). (3) **La remise est COMPLÈTE et FRAÎCHE** : quatorze lignes (une rotation couvre TOUS les arbres — spec § 5), régénérée au geste (D168) ; les douze arbres inchangés seront re-signés à l'identique par le déterminisme Ed25519 (la preuve D163, rejouée à chaque cérémonie). (4) **AUCUN build ne précède la remise installée** : le garde à QUATORZE arbres VERTS est la condition du build de Loupe — le kit terrain (M10-(d) seconde moitié) suit le build, le run (M10-(e)) suit le kit, la balise `loupe 0.1.0` se scellera sur le run terrain vert recoupé.

**Alternatives rejetées.** Signer à la clé de test pour débloquer le build (rejeté : déclasserait l'état « reelle » — une régression de preuve, D87 : le labo ne signe jamais à la place du développeur) ; attendre la clôture de M10 pour tout signer d'un coup (rejeté : la dette est ÉCHUE AU BUILD — chaque étape a sa cérémonie au moment où le garde l'exige, le miroir des ères M8/M9) ; étendre le registre sans re-signer m0 (rejeté : un diff d'intention non signé — le garde le nommerait CODE 10 indéfiniment, le build naîtrait sur une dette cachée) ; poser le domaine `loupe` sous un arbre existant (rejeté : un identifiant n'est jamais réutilisé, chaque ère son arbre — § 2.1) ; mettre à jour la table normative v06/I (rejeté : la spec du sceau est figée à son ère, la table vivante vit dans l'outil — la preuve D75/D105 : ce qui est signé ne se ré-écrit pas, ce qui vit se met à jour).

**Frontières.** Les balises INTACTES (win 0.9.0 / linux 0.7.0 / riscv 0.8.0 / tls13 1.0.0 — la cérémonie ne scelle rien) ; les 18 spécifications et les notations INTACTES (R2 — la cérémonie signe les écrits, elle ne les touche pas) ; le proxy 1.0.0 et la carte tls13 INTACTS ; l'outil hors-ligne INCHANGÉ (agnostique de la table des arbres) ; la clé privée JAMAIS au bac à sable (D87). Les pièces : m0/I/README.md (le registre étendu), v06/sceau_I.py (la table à quatorze), v06/sceau-I/a-signer.txt (la remise, 14 arbres), download/LISEZMOI-ceremonie-ere-TGN.txt (le pas à pas, déposé au /Cérémonie du Drive), scripts/maj_kit.py (RACINE_KIT + NOTE_D130 réorientées), scripts/consigner_ceremonie_tgn.py, scripts/deposer_lisezmoi_ere_tgn.py (le recoup indépendant).

## D178 — LE JALON M10 FRANCHI : LA FINALE `loupe 0.1.0` SCELLÉE SUR LE RECOUP TERRAIN EXIGÉ COMME PIÈCE (le miroir D165/D170 porté à l'ère du TGN : le scellage REFUSE en l'absence du verdict du recoup vert — la porte est de PROCESSUS, jamais de console ; LA PIÈCE VIT AU DÉPÔT — le verdict du onzième run à download/preuves-run-loupe-dev12/, recoupé par md5 : la cérémonie est re-expérimentable d'un clone frais) ; LA DETTE DE LA CARTE SOLDÉE PAR LA RÉGÉNÉRATION DES NOTATIONS (l'Entrée 218 : les retouches documentées dev.6/7/8 REVENUES à la chaîne PAR LES BROUILLONS — l'auteur rejoué, 18/18 notations == la pièce OCTET POUR OCTET [l'écart de l'audit 587 → 0], l'écart nommé de win-03 porté au build [+6 octets, la double preuve sur l'extrait brut], les DEUX ERRATA de l'auditeur dev.5 guéris [l'instruction à l'étiquette sautée ; le reset-à-8 faux au sous-programme interne — LE MODÈLE MATÉRIEL : entrée ABI ≡ 8, cadres sauvés/restaurés, appel externe net zéro], les harnais portés à l'ère dev.8 [GetModuleHandleW vivant, 61/61 · 53/53 · 45/45 rejoués à chaque passe] — R2/R5 restaurés au sens plein : les notations décrivent LA PIÈCE, les harnais gardent LES OCTETS QUI VIVENT) ; [R10-PÉRIMÉE] LA DETTE NOMMÉE DE LA PORTE (la table de la pièce porte 17 sommes de l'ère dev.5 — les retouches des Entrées 210/214 changèrent les octets des blocs SANS rafraîchir la table ; la recomposition DÉTERMINISTE la reproduit véridiquement, l'écart confiné aux 17 champs, LA PIÈCE INTACTE — réparable à 0.1.1+ à contrat stable, R4) ; LE SCELLAGE EST UN FAIT DE CARTE, L'ARTEFACT NE BOUGE JAMAIS (la balise vit dans frag-bld, l'entête la porte, loupe.exe demeure byte-identique 054de960… — LE MÊME binaire que LE ONZIÈME RUN a couru ; la cristallisation 26 × 10/10 exigée au geste ; la re-signature à la graine durable D144 : LE TÉMOIN e9cd8c5494852695… NE BOUGE PAS ; l'anti-rollback ARMÉ — la reconstruction REFUSÉE, constaté au geste même) ; DEUX SESSIONS PARALLÈLES, UNE POINTE (le message du développeur ouvrit deux sessions sur le même chantier ; la première poussa sa clôture technique, la seconde — dont l'architecture alternative [les retouches en stages documentés, les notations demeurant à l'ère de notation] fut vécue jusqu'au MÊME constat puis DISCARDÉE — s'aligna sur la pointe D164 et accomplit la suite interrompue : les pièces au dépôt, la porte réparée, les consignations, la passation ; LA RÈGLE : la pointe GitHub est la canonique, le geste parallèle se nomme et se rend, jamais ne se pousse par force)

**Le contexte qui fonde la décision (11/11, le message du développeur « continue jalon M10 »).** L'Entrée 217 avait DÉBLOQUÉ la balise (le onzième run recoupé 39/39) et nommé la suite : LE CHANTIER DU SCELLEMENT — la dette de la carte (l'Entrée 211 : la carte en génération 13/dev.5, la pièce en dev.8) puis la cérémonie (le modèle D104/M9-Entrée 193). Deux sessions l'exécutèrent en parallèle ; la clôture est le fait des deux, la pointe celui de la première, la présente décision consigne L'ÉTAT FINAL.

**Les règles.** (1) **LA DETTE SE SOLDE À LA SOURCE** : les notations RE-GÉNÉRÉES des brouillons portés aux retouches (l'outil auteur.py — le pipeline conçu D172), la pièce renée de ses notations (587 → 0), l'héritage win-03 repointé au build (+6 octets documentés), les errata de l'auditeur guéris par LE MODÈLE MATÉRIEL — la chaîne vit à l'époque dev.8, les harnais gardent la pièce. (2) **LA CRISTALLISATION EST DE PROCESSUS** : dix passes de re-vérification complète (la composition == la pièce, les TROIS harnais, le verrou croisé, la re-signature) portent les 26 compteurs à 10/10 — exigés au scellage. (3) **LE SCELLAGE TRANCHE SES PORTES AVANT L'UNIQUE ÉCRITURE** : le garde sceau I (14 arbres, clé « reelle ») ; LE VERDICT DU RECOUP SUR PIÈCES (les marqueurs tranchés — la pièce AU DÉPÔT depuis l'Entrée 219) ; la cristallisation 10/10 ; le verrou croisé + la balise encore dev.8 + l'artefact INTACT ; PUIS la bascule version=0.1.0-dev.8 → 0.1.0 dans frag-bld (occurrence unique, EN MÉMOIRE, l'ancienne absente après), les fragments re-chiffrés, l'entête portant LA BALISE, la signature Ed25519 re-signée (LE TÉMOIN NE BOUGE PAS), le tableau de bord suivant, l'anti-rollback ARMÉ. (4) **LA POINTE EST LA CANONIQUE** (D164 étendu aux sessions parallèles) : le premier push gagne, le second s'aligne, nomme son geste et COMPLÈTE — jamais de force-push, jamais de double consignation du même numéro (l'Entrée 218 est celle de la pointe ; la clôture complémentaire vit à l'Entrée 219). (5) **[R10-PÉRIMÉE] EST UNE DETTE NOMMÉE, PAS UNE RÉPARATION SILENCIEUSE** : la pièce VÉCUE (onze runs) prime ; la table se rafraîchira à 0.1.1+ le jour où le développeur commandera la version — R4 (le contrat stable), R10 (la monotonie), jamais un hot-fix d'un scellé.

**Alternatives rejetées.** Porter les retouches en STAGES du build hors notations (l'architecture de la session parallèle — vécue jusqu'au même constat puis discardée : les notations demeurant à l'ère dev.5, l'écart pièce↔notations vivait de la documentation des stages ; la régénération l'ÉLIMINE — la source unique rétablie, R2/R5 au sens plein) ; rafraîchir la table R10 au scellage (rejetée : LA PIÈCE ne bouge jamais au scellage — fait de carte ; la dette se nomme et se paie à la version suivante, R4) ; forcer le push de l'état parallèle (rejetée : D164 — la pointe est la canonique, le geste parallèle se nomme et se rend) ; sceller sans le verdict au dépôt (rejetée : la porte de processus exige la PIÈCE — un chemin de bac à sable mort ne se re-vit jamais, l'Entrée 219 l'a réparée).

**Frontières.** Les balises sœurs INTACTES (win 0.9.0 / linux 0.7.0 / riscv 0.8.0 / tls13 1.0.0) ; AUCUN arbre signé touché ; la clé privée jamais traversée (D87) ; loupe.exe INTACT (054de960… — LE MÊME binaire que le onzième run). Les pièces : loupe/ (les notations regénérées, les harnais portés, le build aux portes, la carte balise 0.1.0 génération 16), download/preuves-run-loupe-dev12/ (le verdict + les DEUX témoins), scripts/passe_bundle_finale_loupe_010.py, scripts/consigner_entree_219.py.


## D179 — LA VERSION 0.1.1 COMMANDÉE : LA DETTE [R10-PÉRIMÉE] SOLDÉE À LA NAISSANCE (la commande du développeur « b et c » — l'option (c) de l'Entrée 219 : la table des 17 sommes rafraîchie à la version 0.1.1+, à contrat stable) ; LA PIÈCE NAÎT DE LA RECOMPOSITION MÊME (le build calcule la table à la vérité des blocs DEPUIS TOUJOURS — la 0.1.1 la VIT : chaque somme == son bloc relu, PAR CONSTRUCTION ; le qword version porté 0x00010008 → 0x00010101, l'ère 0.1.1-dev.1 ; 0 OCTET AILLEURS — LE CODE BYTE-IDENTIQUE au vécu des ONZE RUNS [R4 : le contrat stable ; R7 : les adresses intactes] ; la pièce 0.1.0 [054de960…] SCELLÉE demeure au git et au coffre [loupe-kit-12]) ; LA CARTE GÉNÉRATION 17 (la 16 demeure celle de la balise 0.1.0 scellée ; LA LECTURE DE LA BALISE DEVIENT GÉNÉRATION-INDÉPENDANTE — l'en-tête signé, jamais le fragment chiffré : un passage d'ère n'aveugle JAMAIS l'anti-rollback) ; L'ANTI-ROLLBACK OUVERT À LA MONOTONIE R10 (la version STRICTEMENT SUPÉRIEURE ouvre la nouvelle ère — (0,1,1,−1,1) > (0,1,0,0,0) ; une pré-version de la balise scellée demeure REFUSÉE : (0,1,0,−1,N) < (0,1,0,0,0), jamais de retour en arrière) ; LE PORT D'ÈRE CONFINÉ AUX CHAMPS NOMMÉS (la pièce déployée ASSERTÉE == LA SCELLÉE 0.1.0 [054de960…] ; tout écart HORS des champs de sommes + le qword version = ÉCHEC NOMMÉ — R4/R7 gardés au geste même) ; LE KIT 0.1.1-dev.1 DÉPOSÉ au coffre /test (loupe-kit-13 aux QUATRE pièces, la vague versionnée vagues-m10, le réceptacle ARMÉ) — LE DOUZIÈME RUN ATTENDU : LE MÊME CRITÈRE que le onzième (le scénario ENTIER T0 → S0 → LA LIAISON ET la vitrine vivante), LA BALISE `loupe 0.1.1` SE SCELLERA sur le vert recoupé (le miroir D165/D170 : la porte est de processus) ; la cristallisation R6 poursuivie au scellage (les passes exigées à la porte — D178 règle 2, la carte à 2/10 au geste de la consignation)

**Le contexte qui fonde la décision (11/11, le message du développeur « b et c »).** L'Entrée 219 avait posé le programme d'après M10 au développeur en trois options ; la commande arrive le jour même : (b) la consolidation v0.9.0 de la spécification ET (c) le soldage de la dette [R10-PÉRIMÉE] à 0.1.1+. D178 l'avait nommé d'avance : « la table se rafraîchira à 0.1.1 le jour où le développeur commandera la version — R4, R10, jamais un hot-fix d'un scellé ».

**Les règles.** (1) **LA DETTE SE SOLDE À LA NAISSANCE** : la nouvelle pièce EST la recomposition (la table véridique par construction, le qword porté) — jamais un patch de la scellée. (2) **LE PORT D'ÈRE PORTE SES GARDES** : la déployée ASSERTÉE scellée 0.1.0, l'écart confiné aux champs nommés (17 sommes + le qword), 0 octet ailleurs — R4/R7 constatés au geste. (3) **LA MONOTONIE EST LA PORTE** : l'anti-rollback R6 s'ouvre à la version strictement supérieure (R10) et à elle seule. (4) **LA BALISE SE SCELLE SUR LE VÉCU** : le kit va au terrain, le scellage de la 0.1.1 attend le verdict du recoup vert DU DOUZIÈME RUN (D165/D170 — la pièce qui se scelle est la pièce qui a couru).

**Alternatives rejetées.** Sceller la 0.1.1 au labo sans run (rejetée : le miroir D165/D170 — le scellage REFUSE en l'absence du verdict du recoup vert ; la 0.1.0 fut scellée sur le onzième run, la 0.1.1 se scellera sur le douzième) ; patcher la table de la pièce scellée en place (rejetée : jamais un hot-fix d'un scellé — D178) ; rouvrir le jalon M10 pour la 0.1.1 (rejetée : M10 est clos sur sa balise ; la 0.1.1 est une version de maintenance à contrat stable, R4) ; hériter les compteurs de cristallisation de la carte 16 (rejetée : la carte 17 est une carte neuve d'une ère neuve — les passes re-vérifient, R6 au sens plein).

**Frontières.** La balise `loupe 0.1.0` SCELLÉE DEMEURE (l'anti-rollback vivant) ; les balises sœurs INTACTES (win 0.9.0 / linux 0.7.0 / riscv 0.8.0 / tls13 1.0.0) ; loupe.exe 0.1.1-dev.1 (c1115105…, 127 488 o) — le code byte-identique au vécu des onze runs ; les secrets au seul .keys/ (D12) ; la clé privée jamais traversée (D87). Les pièces : loupe/ (l'ère 0.1.1-dev.1, la carte génération 17), le kit 0.1.1-dev.1 au coffre /test (loupe-kit-13), scripts/porte_ere_011.py, scripts/genere_kit_011_dev1.py, scripts/depot_entree_221.py.

## D180 — LA CONSOLIDATION v0.9.0 : LE PROGRAMME D'APRÈS M10 ENTRE EN SPÉCIFICATION (le modèle D169/D176 — v0.7.0 après M8, v0.8.0 après M9, v0.9.0 après M10 — servie sur la commande du développeur, l'option (b) de l'Entrée 219) ; LE JALON M10 FRANCHI consigné au document (la rangée M10 du § 18 PORTÉE FRANCHIE : ONZE RUNS TERRAIN, ONZE DÉFAUTS NOMMÉS, ONZE RETOUCHES DOCUMENTÉES — LA VITRINE VIVANTE chez son utilisateur, LE ONZIÈME RUN recoupé 39/39, LA BALISE `loupe 0.1.0` SCELLÉE PAR FAIT DE CARTE — LA MÉTHODE TRIADE ENTIÈRE PROUVÉE PAR LA CRÉATION : de l'intention à l'octet vécu) ; LA VERSION 0.1.1-dev.1 COMMANDÉE au document (le § 1.10 réécrit, la correspondance v0.8.4 → v0.9.0 NOUVELLE, l'annexe décisionnelle étendue D177–D180, le journal des versions, la clôture) ; LA CHAÎNE spec_v090 NÉE DE spec_v084 PAR COPIE (l'archive v084 DEMEURE — dd36eb…, e92689ab… aux archives consignées) ; le md PROTOCOLE_TRIADE.md en v0.9.0 ; AUCUNE règle modifiée, AUCUNE couche d'exécution ajoutée, hiérarchie inchangée — le protocole CONSIGNE, il ne légifère pas

**Le contexte qui fonde la décision (11/11).** La consolidation suit le franchissement : M10 franchi le 11/11 (D178), la version 0.1.1 commandée le jour même (D179) — la v0.9.0 consigne L'ÉTAT et OUVRÉ le programme d'après M10 au document.

**Les rejets nommés (v0.9.0).** Rafraîchir la table R10 au scellage de la 0.1.0 (rejeté : la pièce ne bouge jamais au scellage — fait de carte ; la dette se paie à la version suivante, D178) ; sceller la 0.1.1 au build sans le run (rejeté : le miroir D165/D170 exige la pièce) ; rouvrir M10 pour la 0.1.1 (rejeté : version de maintenance à contrat stable, R4) ; modifier les notations D172–D175 (rejeté : le code byte-identique au vécu, les notations décrivent LA PIÈCE — R2/R5).

**Frontières.** Les archives v0.2 → v0.8.4 DEMEURENT ; le Livre du Coffre v1.1 INCHANGÉ ; aucune balise ne bouge ; la dette [R10-PÉRIMÉE] SOLDÉE (D179) ; l'artefact PDF : docs/Protocole_TRIADE_v0.9.0_Specification.pdf (51 pages, sha256 465331b2…, consigné n°39 au registre D134 — pdf_qa WARN, la classe connue des tirets cadratins consignée depuis D133, l'overflow p.32 le faux positif des filets du tableau des jalons).
## D181 — LA BALISE `loupe 0.1.1` SCELLÉE SUR LE DOUZIÈME RUN VERT RECOUPÉ : LA VERSION DE LA DETTE [R10-PÉRIMÉE] SOLDÉE (le miroir D165/D170/D178 porté à l'ère 0.1.1 : le scellage REFUSE en l'absence du verdict du recoup vert — la porte est de PROCESSUS, jamais de console ; LA PIÈCE VIT AU DÉPÔT — le verdict du douzième run à download/preuves-run-loupe-011-dev1/, recoupé par md5 : la cérémonie est re-expérimentable d'un clone frais) ; LE RUN DU SCELLEMENT DE LA DETTE (T0→T7 TOUT VERT POUR LA CINQUIÈME FOIS, LA CASCADE 205 VÉCUE ENTIÈRE POUR LA DEUXIÈME, LA VITRINE VIVANTE LA TROISIÈME FOIS [0 ET 0 — LA PREMIÈRE DE LA PIÈCE 0.1.1, aucun WER], le recoup 39/39 — LE VERT TIENT ENTIER) ; LA DOCTRINE [SONDE-EXE] TENUE ET LE RÉSIDU DU PORT NOMMÉ [T0-PÉRIMÉ] (le bandeau « génération 16, à régénérer au labo » du scénario porté — texte d'ère dev.12, AUCUNE porte touchée : les gates exactes, les pièces du run immuables D154) ; LE SCELLAGE EST UN FAIT DE CARTE, L'ARTEFACT NE BOUGE JAMAIS (la cristallisation 26 × 10/10 exigée au geste — les huit passes depuis les compteurs 2/10 de D179, la recomposition == la pièce à chaque passe : PLUS AUCUN écart ; la bascule version=0.1.1-dev.1 → 0.1.1 dans frag-bld, occurrence unique vérifiée en mémoire ; l'entête balise version=0.1.1 génération 17 ; la re-signature à la graine durable D144 : LE TÉMOIN NE BOUGE PAS ; loupe.exe INTACT c1115105… — LE MÊME binaire que LE DOUZIÈME RUN a couru) ; L'ANTI-ROLLBACK ARMÉ (la reconstruction REFUSÉE, constaté au geste même ; la 0.1.0 scellée DEMEURE — la monotonie R10 ouvre l'ère suivante, jamais elle ne referme l'ancienne : (0,1,1,−1,1) < (0,1,1,0,0) refuse toute pré-version de la 0.1.1)

**Le contexte qui fonde la décision (11/11).** La version 0.1.1 fut commandée le 11/11 (D179 : la dette [R10-PÉRIMÉE] soldée à la naissance), le douzième run couru sur le champ, les preuves déposées au coffre — la boucle COMMANDÉ → NÉE → VÉCUE → RECOUPÉE → SCELLÉE bouclée en un jour : la version de maintenance à contrat stable (R4/R10), l'ère ouverte et refermée le même jour.

**Les règles.** (1) **La finale se scelle sur pièces, jamais sur console** : le --sceller-final EXIGE le verdict du recoup terrain VERT (39/39 + les cinq portes assertées : le vert, le recoup, la condition, l'empreinte, la vitrine) — D138/D145/D148/D154 étendues au geste final, le miroir de D165/D170/D178 à l'ère 0.1.1. (2) **Le scellage est un fait de carte** : la balise 0.1.1 vit dans frag-bld (occurrence unique, bascule vérifiée en mémoire), l'entête la porte, loupe.exe INTACT — le binaire que le terrain a couru EST le binaire final. (3) **L'anti-rollback arme l'ère refermée** : la carte scellée (0.1.1) interdit la reconstruction (R6) — constaté au geste même ; la re-vérification sous la balise scellée demeure licite (R5/R7). (4) **La clôture accompagne le scellage** : le run archivé AVEC son jugement (preuves-run-loupe-011-dev1/ au coffre ET au dépôt), le dossier du run corbeillé après recoup pièce à pièce (D99), le réceptacle ré-armé à l'ère scellée, le kit du scellement demeuré au coffre (loupe-kit-13). (5) **Aucune règle du cœur n'est modifiée** — la décision constate un scellage, elle ne légifère pas.

**Frontières.** La balise `loupe 0.1.0` SCELLÉE DEMEURE (054de960…) ; les balises sœurs INTACTES ; les notations D172–D175 INTACTES (R2) ; les secrets au seul .keys/ (D12) ; la clé privée jamais traversée (D87). Les pièces : loupe/ (l'ère 0.1.1 scellée, la carte génération 17 — l'entête version=0.1.1), le kit 0.1.1-dev.1 au coffre /test (loupe-kit-13, la vague du scellement), download/preuves-run-loupe-011-dev1/ (VERDICT e553ac8c… + les deux témoins), scripts/rapatrier_run_011_dev1.py, scripts/recouper_run12_011.py, scripts/depot_entree_222.py.


## D182 — L'ÉDITION ACADÉMIQUE v0.10.0 : LE MANUSCRIT IMRAD EN ANGLAIS (résumé français inclus) NÉ DU DÉPÔT — quatre questions de recherche, les données réelles du journal EXTRAITES PAR SCRIPT (le manuscrit n'affirme rien qui ne soit vérifié), LA FORMULATION CORRIGÉE dans les termes standards de l'ingénierie, l'auteur humain unique (l'agent IA en méthodes et remerciements, JAMAIS co-auteur), les déclarations Ethics/dual-use, Data Availability, Limitations EXPLICITES ; les livrables `TRIADE_soumission_v0.10.0.zip` (cinq fichiers au plus, readme inclus, le manuscrit en pdf — prêt pour un comité de révision) et `TRIADE_complet_v0.10.0.zip` (l'intégralité : sources, bibliographie, données, script d'extraction, extraits de journal, empreintes) ; AUCUNE règle modifiée, AUCUNE couche d'exécution ajoutée, hiérarchie inchangée — l'édition CONSIGNE, elle ne légifère pas (le modèle D180)

**Le contexte qui fonde la décision (11/11).** La commande du développeur : trois fichiers d'instructions au dossier `/instructions` du coffre — le premier ordonne l'édition académique publiable à partir du dépôt (spécification v0.9.0, DECISIONS.md, journaux, archives-preuves). Le projet est entré en manuscrit : M10 franchi, la balise `loupe 0.1.1` scellée (D181), l'ère de consolidation ouverte — le moment où les données vécues deviennent un rapport évaluable par des tiers.

**Les règles.** (1) **Quatre questions de recherche structurent le manuscrit** : le taux de défauts échappés (onze classes nommées sur douze runs terrain — chaque défaut passé TOUS les contrôles labo avant d'être nommé au terrain), le coût en tokens par changement validé (51 / 719 / 1 088 mesurés M1, D31/D34, cibles 64/3 000/6 000), les classes de défauts invisibles à l'émulation (CINQ familles : chargeur/image, ABI/SSE, sémantique du chargeur de bibliothèque, conventions de codes d'erreur, hypothèses du harnais), la sûreté du patch à chaud (zéro régression post-patch, monotonie signée, anti-rollback armé). (2) **Chaque donnée est GÉNÉRÉE, jamais tapée** : `scripts/extraire_donnees_v100.py` extrait et VÉRIFIE (le script refuse si une ancre manque au journal) — jalons, budgets, volumes d'oracle, les douze runs, les empreintes ; le manuscrit `\input` les tableaux générés. (3) **La formulation corrigée** : « le compilateur disparaît » devient « aucune chaîne de traduction optimisante ni opaque ; assemblage WYSIWYG vérifié par round-trip » ; « code volé inexploitable » devient « l'évolution du code volé est bloquée, son exécution ne l'est pas » ; les majuscules emphatiques et le vocabulaire sacralisant cèdent aux termes standards (key ceremony, signed manifest, sealed build) ; l'invariant D19 est requalifié POLITIQUE DE PROJET EXPLICITE (la hiérarchie demeure la règle du projet — le manuscrit le dit dans les termes de l'ingénierie). (4) **L'auteur humain unique** : Alexis Lopez (concédant BSL, D84) ; l'agent IA (Z.ai GLM) est décrit en section Methods (modèle, rôle, disponibilité des transcripts = le journal + le worklog) et en Acknowledgments — JAMAIS co-auteur. (5) **Les déclarations exigées** : Ethics/dual-use (aucun mécanisme de furtivité, la transparence vis-à-vis du système est totale — § 1.2 de la spécification), Data Availability (le dépôt + un DOI Zenodo à créer au dépôt — l'édition ne MENT pas : le DOI n'existe pas encore, le manuscrit le dit), Limitations (N=1, la circularité de l'oracle, l'absence de baseline, la sécurité mémoire non prouvée, le temps constant non analysé) ; toute affirmation sans donnée jointe est marquée « hypothesis » ou « future work ». (6) **La bibliographie est vérifiable** : chaque entrée porte un DOI ou une référence institutionnelle — Meyer 1992 (10.1109/35.165509), Avizienis 1985 (10.1109/TSE.1985.231893), Claessen & Hughes 2000 (10.1145/351240.351266), DO-178C (RTCA 2011), Lamb & Zacchiroli 2022 (10.1109/MS.2021.3073045), in-toto (USENIX Sec 19), SLSA (slsa.dev), TUF (10.1145/1866307.1866315), Sigstore (10.1145/3548606.3560596), RFC 4033, Shamir 1979 (10.1145/359168.359176), Hicks & Nettles 2002 (10.1145/512529.512553), kpatch, Liu et al. 2024 (10.1162/tacl_a_00638), RepoCoder (10.18653/v1/2023.emnlp-main.151), SWE-bench (10.48550/arXiv.2310.06770), RFC 8446/8448. **La revendication de nouveauté est l'intégration du pipeline, l'épistémologie oracle/terrain et la gouvernance de l'intention signée — PAS les primitives.**

**Alternatives rejetées.** Anonymiser le manuscrit pour un double-aveugle — rejeté : la single-auteur et l'agent décrit en méthodes sont des exigences de la commande. Traduire la spécification v0.9.0 — rejeté : le manuscrit est une PIÈCE NOUVELLE (IMRAD, les données), pas une traduction ; la spécification demeure la source normative. Inclure l'agent comme co-auteur — rejeté : la politique d'auteur est explicite (l'auteur humain assume le contenu). Étendre les données au-delà du journal — rejeté : toute affirmation sans donnée extraite est marquée hypothesis/future work.

**Frontières.** La chaîne `scripts/manuscrit_v100/` (main.tex, refs.bib, donnees/ GÉNÉRÉES) ; le manuscrit docs/TRIADE_manuscrit_v0.10.0.pdf ; la chaîne spec_v100 née de spec_v090 (la v0.9.0 DEMEURE : sources et PDF archivés) ; le md PROTOCOLE_TRIADE.md en v0.10.0 (§ 1.11, § 19.12, journal des versions) ; le PDF formel docs/Protocole_TRIADE_v0.10.0_Specification.pdf. Aucun artefact scellé ne bouge ; aucun arbre signé ne bouge ; les données du manuscrit sont celles du journal, extraites et vérifiées.

## D183 — LA PROPOSITION DE SÉQUESTRE CHIFFRÉ DE LA PHRASE DE CONTRÔLE (l'alternative à la garde durable D81 — documentée, NON appliquée au coffre réel : l'arbitrage PERTE > EXPOSITION demeure LA décision active, aucune clé touchée, aucun conteneur réécrit, le geste appartient au développeur)

**Le contexte qui fonde la décision (11/11).** La tension de D81 est consignée depuis le 28/10 : la phrase de contrôle du coffre-fort vit EN CLAIR au dépôt et au coffre Drive (le fichier EST la remise) — la survie du coffre contre la confidentialité au repos. La commande d'édition exige l'alternative documentée : le séquestre chiffré, avec l'analyse comparative chiffrée des risques perte/exposition. La présente décision NE CHANGE RIEN au coffre réel : elle consigne la proposition et son analyse, pour le geste du développeur s'il l'arbitre.

**La proposition.** Deux variantes : (a) **le chiffrement vers clé hors-ligne** — la phrase chiffrée (XChaCha20-Poly1305, la suite du coffre) vers une clé Ed25519-adjacente tenue hors-ligne (le modèle de la graine durable D144 : jamais dans le bac à sable, jamais au nuage) ; le fichier chiffré remplacerait PHRASE-CONTROLE-COFFRE.txt au dépôt, la phrase en clair RETIRÉE ; (b) **le partage Shamir à seuil** — la phrase répartie en parts (le modèle CF2 D120 : 5 parts à seuil 3), les parts réparties sur des médias séparés (dépôt, coffre Drive, USB, papier, tiers de confiance) ; en dessous du seuil, une part ne révèle RIEN.

**L'analyse comparative chiffrée (annualisée, ordres de grandeur explicites — des hypothèses de modélisation, pas des mesures).** État actuel (D81) : la phrase en clair vit à QUATRE emplacements (le dépôt git, GitHub, le miroir Drive, la racine du coffre Drive). Risque de PERTE : il faut perdre les QUATRE simultanément — de l'ordre de 10⁻⁶/an (quatre stockages, trois systèmes indépendants). Risque d'EXPOSITION : UN seul emplacement compromis suffit ; avec p ≈ 1 %/an de compromission par emplacement (compte cloud, partage par lien mal configuré — l'incident D76/D78 l'a vécu : ~64 minutes de fenêtre d'exposition réelle), l'exposition ≈ 1 − (1−p)⁴ ≈ 3,9 %/an. Variante (a) clé hors-ligne : la perte espérée devient CELLE DE LA CLÉ UNIQUE (média unique hors-ligne, de l'ordre de 1 à 5 %/an sans duplication) ; l'exposition tombe à la compromission cryptographique (négligeable, < 10⁻⁹/an). Variante (b) Shamir 5/3 : la perte exige ≥ 3 parts perdues sur 5 réparties (≈ 10⁻⁴/an si deux parts au moins vivent hors nuage) ; l'exposition exige ≥ 3 parts compromises (≈ 10⁻⁵/an, chaque part étant inerte sous le seuil). Avec C_perte ≈ 10 × C_exposition (la perte du coffre est IRRÉVERSIBLE — toutes les phrases maîtresses perdues à jamais, l'exposition étant remédiable par rotation, D80 l'a prouvé) : la perte espérée annuelle est ≈ 4,0 × 10⁻²·C_exposition sous D81, contre ≈ 1,0 × 10⁻³·C_exposition sous la variante (b) — **un facteur ~40 en faveur du séquestre Shamir** ; la variante (a) est ÉCARTÉE par l'analyse elle-même (le point de défaillance unique de la clé hors-ligne inverse l'arbitrage : la perte espérée monte à ~2 × 10⁻²·C_perte).

**Pourquoi D81 demeure néanmoins la décision active.** (1) Le geste n'appartient qu'au développeur : la cérémonie exige SA clé hors-ligne (le modèle D87 — jamais générée par le labo, « JAMAIS generer »). (2) Le coffre réel est CF3 : la serrure piégée et l'époque croisées conteneur/piège (D121) protègent déjà contre l'evil maid — l'exposition de la phrase ne donne pas l'écriture, seulement la lecture. (3) L'incident fondateur de D81 (la phrase D80 JAMAIS remise, un décès d'infra de plus et le coffre indéchiffrable) reste l'événement de référence : la proposition ne se substitue à la garde durable QUE si la cérémonie des parts est VÉCUE de bout en bout (parts réellement créées, réellement réparties, reconstitution PROUVÉE à froid) — sinon elle ajoute un risque de perte. (4) Les mitigations en vigueur (partage par lien restreint, corbeille vidée, rotation au moindre doute) demeurent.

**Alternatives rejetées.** La variante (a) clé hors-ligne unique — rejetée par l'analyse : point de défaillance unique, la perte espérée dépasse celle de D81. Conserver le md5 de la phrase au dépôt comme « preuve de contrôle » — hors sujet (une empreinte ne déchiffre rien). Une part Shamir unique AU nuage — rejeté : sous le seuil une part est inerte, mais toutes les parts au même nuage = le nuage EST le coffre.

**Frontières.** RIEN n'est appliqué : PHRASE-CONTROLE-COFFRE.txt demeure (la garde D81), le conteneur du coffre-fort INTACT, aucune clé générée, aucun secret manipulé. L'analyse vit dans la présente décision ; le manuscrit v0.10.0 la cite comme proposition (D183) dans sa section discussion. Le geste, s'il vient : une cérémonie documentée (création des parts, répartition, PREUVE de reconstitution à froid, puis retrait de la phrase en clair) — jamais un hot-fix silencieux.

## D184 — LES EMPREINTES DE GOUVERNANCE MIGRENT DE MD5 À SHA-256 (l'annexe A de la spécification — les modules du coffre — recalculée au contenu canonique LF, la même méthode, l'empreinte longue) ; MD5 DEMEURE UNIQUEMENT UNE FONCTIONNALITÉ D'AFFICHAGE DE LOUPE (le panneau d'empreintes, loupe-06 — RFC 1321 notée à la spécification) ; AUCUN octet de la pièce ne change, et les empreintes md5 des preuves historiques DEMEURENT — les preuves ne se réécrivent jamais

**Le contexte qui fonde la décision (11/11).** La gouvernance du projet a longtemps consigné ses empreintes en md5 (32 hex) — l'héritage des kits terrain (le recoup md5 par relecture, D99/D143) et du panneau d'empreintes de Loupe. La commande d'édition exige le passage des empreintes de GOUVERNANCE à sha-256 : la longueur de 64 hex porte la marge de sécurité requise pour des empreintes qui font autorité (la résistance aux collisions de md5 est brisée depuis 2004 — les empreintes de gouvernance n'ont pas à dépendre d'un algorithme à collisions choisies), SANS toucher à la pièce ni aux preuves.

**Les règles.** (1) **Le périmètre est la documentation de gouvernance vivante** : l'annexe A de la spécification (les 15 modules du coffre : coffre_fort.py racine + coffre_cf2/coffre_cf3/sceau_I/cérémonies/sentinelle/tests) passe à sha-256, calculée AU CONTENU CANONIQUE LF du dépôt — la même méthode que D133, l'empreinte longue. (2) **md5 demeure une fonctionnalité de Loupe** : le panneau d'empreintes (loupe-05 sha-256, loupe-06 md5, loupe-07 le cumul) est une FONCTIONNALITÉ DE L'APPLICATION — l'éditeur hexadécimal affiche les deux, comme tout éditeur du métier ; la spécification loupe-06 note la RFC 1321 ; la pièce scellée ne bouge PAS (R4/R6/R7 : loupe.exe INTACT c1115105…, 054de960… pour la 0.1.0). (3) **Les preuves historiques demeurent en md5** : les empreintes consignées au journal (les recoups des douze runs, les archives-preuves, les manifests de kit) restent CE QU'ELLES SONT — réécrire des preuves serait la faute la plus grave du protocole (l'append-only est la promesse) ; le présent et le futur consignent en sha-256. (4) **La migration est documentée** : § 1.11, § 19.12, l'annexe A de la v0.10.0, la présente décision ; les kits terrain à venir consigneront leurs manifestes en sha-256 (la vague du prochain run — jamais un kit déjà livré). (5) **Le registre D134 demeure** : les empreintes par build (loupe.exe, proxy.exe, les PDF) sont DÉJÀ consignées en sha256 depuis M5 — la présente décision aligne l'annexe de gouvernance sur la pratique du registre.

**Alternatives rejetées.** Réécrire les preuves historiques en sha-256 — rejeté : les preuves sont immuables, l'append-only est la promesse fondatrice. Supprimer le panneau md5 de Loupe — rejeté : c'est une fonctionnalité d'affichage de l'application scellée, la pièce ne bouge jamais. Migrer les manifests des kits DÉJÀ livrés — rejeté : les kits livrés sont des preuves (le recoup md5 par relecture les garde) ; seuls les kits à venir consignent en sha-256.

**Frontières.** Aucun artefact scellé ne bouge (loupe.exe, proxy.exe, les balises) ; aucun arbre signé ne bouge ; les 15 empreintes sha-256 vivent à l'annexe A de la spécification v0.10.0 (docs/Protocole_TRIADE_v0.10.0_Specification.pdf) ; le registre D134 inchangé (déjà sha256) ; les preuves historiques md5 inchangées.


## D185 — LES PREUVES RENFORCÉES : LES SIX INSTRUMENTS DE LABORATOIRE (le deuxième fichier d'instruction exécuté — « renforcer le niveau de preuve sans modifier aucun artefact scellé » : AUCUN octet d'artefact, d'arbre signé ou de notation ne bouge ; les instruments vivent au laboratoire, les graines sont consignées, tout est reproductible) ; CE QUI RESTE NON PROUVÉ est MARQUÉ EXPLICITEMENT — la méthode exige que la limite soit un chiffre, jamais un silence

**Le contexte qui fonde la décision (11/11).** La commande du développeur (le deuxième fichier au dossier /instructions) : renforcer le niveau de preuve de l'édition académique. Le laboratoire exécute les six chantiers de la commande avec les instruments EXISTANTS comme tueurs et juges — jamais un instrument nouveau ne remplace un ancien, il s'AJOUTE.

**Les règles.** (1) **LE MUTATION TESTING** (scripts/mutation_v110.py, graine 20261111, 16 mutants/bloc) : des mutants d'un octet des blocs scellés — INSTRUCTIONS, OPÉRANDES, OFFSETS — dans des COPIES DE LABORATOIRE (la mutation vit en mémoire d'émulation par mem_write + ctl_remove_cache, le miroir reposer_bloc du harnais M8 ; la pièce scellée JAMAIS écrite), tués par LES INSTRUMENTS EXISTANTS dans l'ordre du coût : K1 le round-trip (capstone→keystone, R5), K2 l'oracle structurel (le plan : mnémoniques, cibles d'appel, feuilles IAT, déplacements RIP), K3 le différentiel sémantique aux vecteurs officiels (les 19 blocs de calcul pur tls13 + loupe-06 via la mini-OS du noyau). RÉSULTAT : 832 mutants, 694 tués (83,4 %) — loupe 79,9 %, tls13 88,6 %, sys 69,8 % ; les familles cryptographiques (sha, hkdf, f25519/x25519, aes/gcm, md5) à 100 % ; les 138 survivants CONCENTRÉS dans les blocs d'orchestration/UI (le sémantique n'y est pas câblé au mutant isolé — leur preuve demeure le harnais complet en composition) : LA LIMITE EST MESURÉE ET NOMMÉE, c'est le résultat. (2) **LE FUZZAGE GUIDÉ PAR COUVERTURE** (fuzzage_v110.py, graines 20261111/20261112) : loupe-01 (le chemin non fiable — l'OS virtuel étendu à 16 témoins, les canaris autour du tampon, le corpus guidé par la couverture) : 72/119 instructions couvertes (60,5 %), zéro crash, zéro violation de canaris, corpus 18 ; http-10 (le parseur, la pièce 0.4.0 scellée par le fuzzer du million D72 repris, le crochet mémoire P5) : 358 instructions couvertes, zéro crash, zéro faute nommée, corpus 17. (3) **LA SÛRETÉ MÉMOIRE STATIQUE BORNÉE** (surete_memoire_v110.py) : l'extension de l'audit msx64 (l'Entrée 207) en interprétation abstraite des 52 blocs : 2 098 accès classés — 1 181 accès pile VÉRIFIÉS contre la borne du cadre (le plus grand sub rsp unique d'un chemin + les pushes + le home space + les arguments pile : ZÉRO hors-cadre, la classe du stack-smash est ABSENTE des notations), 263 médiés-contrat (bornes au PRE de la spec I, citées), 191 constants [rip], 463 non résolus NOMMÉS (volatils recomputés, indexations composées). LES LIMITES CONSIGNÉES : analyse linéaire, corps de boucle une fois, aucun alias, bornes d'arguments croisées au contrat — une vérification BORNÉE, pas une preuve. (4) **LE TEMPS CONSTANT** (temps_constant_v110.py, N=60/classe, seuil |t|>5) : le dudect D'ÉMULATION (le t de Welch sur les comptages d'instructions du harnais, la métrique structurelle) : TOUTES les familles crypto CONSTANTES (t=0 : traces indépendantes du secret ; x25519 : 1 238 959 instructions pour TOUTE clé privée — l'échelle à 255 marches constante par construction) ; md5 (loupe-06) constant au contenu. LA LIMITE EXPLICITE : le temps d'horloge du terrain (caches, prédiction de branchement) N'EST PAS MESURÉ — la propriété démontrée est structurelle, le temps réel reste NON PROUVÉ et marqué tel. (5) **LES BENCHMARKS COMPARATIFS** (benchmarks_v110.py, bench_v110_c/bench.c) : la référence C à CONTRAT ÉQUIVALENT (sha256 vérifié contre hashlib AVANT toute mesure — l'instrument se contrôle avant de juger), compilée gcc 14.2 -O2 et -Os (LA RÉFÉRENCE CLANG EST ABSENTE DU LABORATOIRE : l'écart est nommé, gcc tient la place), mesurée DANS LA MÊME ÉMULATION que les blocs (les conditions identiques par construction) : sha256(1024 o) — les blocs notés à la main 4 524 instructions/op pour 765 octets, la référence gcc -O2 69 132 instructions/op pour 5 436 octets, gcc -Os 77 505 pour 3 072 : un facteur 15,3 en instructions (17,1 contre -Os) ; le débit d'émulation comparable (27-31 ops/s — dominé par l'émulateur, le chiffre absolu appartient à l'outil, jamais au terrain). MD5 ET AES : la référence C écrite à la main FAUTAIT (l'auto-vérification hashlib/FIPS 197 l'a attrapée : le rotate md5, les coefficients MixColumns, l'expansion de clé aes — TROIS fautes consécutives attrapées, le banc a REFUSÉ de mesurer) : les comparaisons sont ÉCARTÉES de l'édition — JAMAIS UN CHIFFRE FAUX ; la référence md5/aes sera posée depuis une implémentation auditée à l'édition suivante. (6) **L'INDÉPENDANCE DE L'ORACLE** (independance_v110.py, graine neuve 20261113) : l'oracle re-généré par des voies DISTINCTES de celles du geste — les tables MD5 T[64] re-dérivées par l'arithmétique DÉCIMALE (série de Taylor en Decimal, distincte de la voie entière), K[64] SHA-256 par les racines cubiques décimales, les vecteurs RFC 1321 confrontés TRIPLEMENT (spec I par citation ↔ harnais par table ↔ hashlib le modèle du système), les différentiels sha256/md5 rejoués à 200 messages os.urandom (le générateur du SYSTÈME, distinct du module random du geste) : ZÉRO DIVERGENCE sur toutes les confrontations. LA LIMITE : le « modèle distinct » est un modèle de CALCUL distinct, pas un agent codeur distinct — la re-génération par un second agent demeure la réplication à venir.

**Les artefacts.** scripts/preuves_v110/ (les CSV/JSON/rapports des six instruments), scripts/mutation_v110.py, fuzzage_v110.py, surete_memoire_v110.py, temps_constant_v110.py, benchmarks_v110.py, independance_v110.py, extraire_donnees_v110.py, bench_v110_c/, manuscrit_v110/, spec_v110/, docs/TRIADE_manuscrit_v0.11.0.pdf, docs/Protocole_TRIADE_v0.11.0_Specification.pdf.

**Alternatives rejetées.** Réécrire les tueurs (des instruments nouveaux pour tuer les mutants) — rejeté : la commande exige les instruments EXISTANTS comme juges ; l'ajout est l'exception (les crochets de couverture). Mesurer le temps réel des blocs — rejeté : le terrain de mesure (la machine du développeur) n'est pas au laboratoire ; un chiffre d'émulation maquillé en temps réel serait la faute. Publier les comparaisons md5/aes sur la référence fautive corrigée à la hâte — rejeté : la correction sous pression est la source même de la faute attrapée ; l'attente d'une référence auditée est la décision.

**Frontières.** Aucun artefact scellé ne bouge (loupe.exe c1115105…, proxy.exe 446279f3…, les balises INTACTES) ; aucun arbre signé ne bouge (le garde 14/14 le constate) ; aucune notation ne bouge (R2) ; les six instruments au LABORATOIRE ; les graines consignées dans les scripts (reproductible d'un clone frais) ; les CORRECTIONS des vérificateurs figés (verifier_specs_m9a : l'ère dev.4 ; verifier_specs_m9d : sys-05 R2/sys-06 R3 — les instruments portés à l'ère courante pour que l'obligation de rejeu soit honorable, l'arbre I inchangé).

## D186 — LA SPÉCIFICATION CSPRNG COMBLÉE AU LABORATOIRE (le brouillon tls13-29-source-csprng : la couche I manquante de la source d'aléa — le générateur EST le CSPRNG de l'OS hôte via le kit [Python os.urandom : ProcessPrng/BCryptGenRandom, le CTR_DRBG du noyau], le reseed est LA POLITIQUE DU NOYAU jamais contournée, l'échec est FAIL-CLOSED [le kit s'arrête AVANT toute session], le KIT96 EST LA SEULE INTERFACE [aléa 32 || clé privée 32 || empreinte 32], la clé privée ÉPHÉMÈRE PAR SESSION jamais au dépôt) ; L'ENTRÉE À L'ARBRE SIGNÉ ATTEND LA CÉRÉMONIE D'ÈRE DU DÉVELOPPEUR (le quinzième arbre, le modèle D177 : la clé hors-ligne, « JAMAIS generer ») ; LES VECTEURS RFC 8446 AU CORPUS DE FIXTURES PARTAGÉES (les constantes normatives natives — les sentinelles DOWNGRD § 4.1.3, la valeur magique HRR, les types d'enregistrement § 5.1, la suite 0x1301 § 6, le groupe 0x001D § 4.2.7 — avec leur paragraphe d'origine ; le plan RECOISÉ : SUITE/GROUPE/HRR conformes)

**Le contexte qui fonde la décision (11/11).** La commande nommait la spécification I manquante de la source CSPRNG (le chantier 4 : « rédiger la spécification I manquante de la source CSPRNG — générateur, reseeding, échec fail-closed ») et les vecteurs RFC 8446 au corpus de fixtures. L'architecture de l'aléa du domaine tls13 : la pièce NE GÉNÈRE JAMAIS (charte § 6 : aucun état détenu) — le KIT du terrain fournit (le KIT96 du scénario-m9f : os.urandom deux fois par session, l'aléa du ClientHello et la clé privée x25519). La spécification nomme CE contrat de provision, la frontière de confiance kit/pièce.

**Les règles.** (1) Le brouillon vit à tls13/notation/brouillons/tls13-29-source-csprng.md — le gabarit de couche I au complet (Intention, Contrat pre/post/inv, Vecteurs [RFC 8448, RFC 7748 § 6.1, le KIT96 du septième run], Provenance [RFC 8446 § 4.1.2 « MUST be generated with a CSPRNG », la documentation de l'hôte], Décisions) ; il est BROUILLON tant que la cérémonie d'ère n'a pas signé le quinzième arbre — la référence de laboratoire d'ici là, le code du kit et de la pièce INTACTS. (2) Le générateur est PARAMÉTRABLE PAR LE DÉVELOPPEUR (D15) : remplacer os.urandom est un changement de KIT, pas de pièce. (3) L'aléa n'est JAMAIS une entrée de décision (la pièce ne branche sur aucun octet de l'aléa — le temps constant structurel, I3). (4) Le corpus RFC 8446 (tls13/fixtures/rfc8446.py) : chaque constante CITÉE avec son paragraphe, la sentinelle DOWNGRD NOUVELLE AU CORPUS (donnée pour l'avenir : la détection de rétrogradation n'est pas un bloc du domaine, la suite est unique — le vecteur AVANT usage, jamais l'inverse, la charte § 3). (5) Le recroisement du plan : SUITE == 0x1301, GROUPE == 0x001D, HRR_MAGIQUE == SHA-256("HelloRetryRequest") — CONFORMES (le fixture recroise tls13/layout.py, tout écart nommerait une dérive).

**Alternatives rejetées.** Entrer la spécification à l'arbre signé au geste du labo — rejeté : la clé privée Ed25519 ne traverse JAMAIS le bac à sable (D87), la cérémonie d'ère appartient au développeur (D177). Dériver un DRBG maison dans la pièce — rejeté : la pièce ne détient aucun état (charte § 6) et l'OS hôte PORTE un CSPRNG audité ; réécrire l'entropie serait le prématuré condamné par R11.

**Frontières.** Aucun octet de code ne bouge (le brouillon est un DOCUMENT) ; l'arbre tls13/I/ INTACT (14 arbres signés au garde) ; le corpus de fixtures est un OUTIL de laboratoire (jamais dans la pièce) ; la cérémonie d'ère future portera le quinzième arbre (tls13-29 en son sein) — le geste du développeur.


## D187 — LE MODÈLE FORMEL DE CF3 : LES QUATRE PROPRIÉTÉS PROUVÉES DANS LE MODÈLE (l'explorateur d'états explicites : la sémantique opérationnelle de la chaîne du coffre scellé — dérivation KEK [les TROIS éléments entrent, HKDF à contexte d'époque], cycle en deux actes [brouillon chiffré sous clé de session, clés maîtresses mortes, canonique jamais réécrit], anti-retour d'époque [époques croisées conteneur/piège + le miroir de l'époque la plus haute vue], sentinelle instantanée [l'invocation : sans le piège l'ouverture est IMPOSSIBLE, pas seulement refusée], destruction sur falsification PROUVÉE [piège intact + phrase vérifiée + empreinte/AEAD échoue] — en machine à états finie abstraite, les primitives SYMBOLIQUES, l'espace ÉNUMÉRÉ EXHAUSTIVEMENT : 154 états, 1 152 transitions, profondeur 6, époques ≤ 3, l'adversaire à seuil ≤ 2 éléments AVEC le rejeu d'époques passées) ; LES HYPOTHÈSES D'ADVERSAIRE EXPLICITES A1-A5 (A1 le modèle symbolique : HKDF/AEAD/SHA parfaits, Argon2id la phrase inconnue sans le secret ; A2 le seuul : au plus DEUX des trois éléments, tous les sous-ensembles explorés ; A3 le média : falsifiable (le tag) mais jamais ENRICHI (les moitiés futures naissent hors machine) ; A4 les anciens couples : le rejeu complet modélisé ; A5 le HORS MODÈLE : canaux auxiliaires, failles d'implémentation, le vol des TROIS, le quantique — NOMMÉ, jamais confondu avec le prouvé) ; LES MANIFESTES DE KIT À SHA-256 (maj_kit.py : le manifeste du kit de cérémonie consigne sha256, la suite de D184 ; les kits LIVRÉS demeurent — leurs manifestes md5 sont des PREUVES ; md5 à l'idempotence Drive et à l'affichage Loupe)

**Le contexte qui fonde la décision (11/11).** Le troisième fichier d'instruction : « modéliser CF3 dans un vérificateur de protocoles (Tamarin ou ProVerif)… rapporter chaque propriété prouvée, réfutée ou hors modèle, avec les hypothèses d'adversaire explicites ». Tamarin et ProVerif sont ABSENTS du laboratoire (aucun Haskell/OCaml, aucune installation possible) : le choix du vérificateur est NOMMÉ — l'explorateur d'états explicites (model checking borné), la sémantique opérationnelle de v06/coffre_cf3.py transcrite en machine à états, LE SCRIPT EST LE MODÈLE (python3 scripts/modele_formel_v120.py : reproductible d'un clone frais, aucune boîte noire).

**Les règles.** (1) **P1 LE SECRET SOUS SEUIL** : l'adversaire à ≤ 2 éléments n'atteint JAMAIS l'état « secret appris » — 0 contre-exemple sur les 154 états ; la clé : derive_kek lie les TROIS éléments (la possession de la machine seule ne permet même pas d'ESSAYER des phrases — le champ verif exige V_piège, publique mais portée par le média). (2) **P2 LE REFUS DU ROLL-BACK** : aucune transition ne décrémente l'époque (la monotonie structurelle, RE-CONSTATÉE mécaniquement transition par transition) ; le rejeu d'un couple d'époque passée est REFUSÉ NOMMÉ (« RETOUR EN ARRIÈRE », l'époque du couple < le miroir). (3) **P3 L'ABSENCE DE DESTRUCTION SUR PHRASE ERRONÉE** : la phrase erronée mène à PhraseErronee (réessai à délai croissant), AUCUN état atteignable ne combine l'essai erroné et la destruction — 0 contre-exemple ; la destruction exige la falsification PROUVÉE (piège intact + phrase vérifiée + échec cryptographique). (4) **P4 LE RAYON BORNÉ À UNE ÉPOQUE** : la destruction touche l'état LOCAL (le conteneur, le brouillon, le PV), JAMAIS le média du piège (le TÉMOIN, jamais le coupable), JAMAIS les fragments CF2 (la coexistence § 12 : la destruction reste survivable) — 0 violation. (5) **LE RAPPORT PAR PROPRIÉTÉ** : PROUVÉE DANS LE MODÈLE signifie exactement cela — sous A1-A4, dans les bornes déclarées (époques ≤ 3, profondeur 6) ; ce qui sort est HORS MODÈLE et le dit.

**Alternatives rejetées.** Attendre un environnement Tamarin — rejeté : la commande exige l'exécution à cette édition ; l'explorateur nommé fait le travail dans les bornes, le portage Tamarin demeure la voie future (le modèle est documenté, la transcription directe). Modéliser l'implémentation (Python, la RAM, le GC) — rejeté : A5 le nomme HORS MODÈLE ; le modèle vérifie le PROTOCOLE, pas sa réalisation — la falsifiabilité des autotests (92 contrôles) couvre l'écart.

**Frontières.** Aucun artefact scellé ne bouge ; aucun arbre signé ne bouge ; le coffre RÉEL intact (l'autotest vit aux répertoires temporaires, discipline D105 — l'empreinte du conteneur réel CONSTATÉE IDENTIQUE avant/après) ; les manifestes FUTURS à sha256, les kits livrés demeurés.

## D188 — LE MODÈLE DE MENACE EN DEUX PLANS : le plan IP (la propriété intellectuelle — rétro-ingénierie [temps acheté, érodé par les LLM de décompilation], expropriation [l'ÉVOLUTION du code volé bloquée : l'intention signée, l'héritage scellé, les clés hors-ligne, l'homme mort Shamir — son EXÉCUTION ne l'est pas], redistribution [empreintes par build, le canary trap] — la CONFIDENTIALITÉ d'abord, les pertes REMÉDIABLES [rotation, variantes]) ET le plan SÛRETÉ D'EXÉCUTION (l'empoisonnement/corruption de carte [signature, verrou croisé, AEAD], l'evil maid sur conteneur ou média [époques croisées, tags, le champ verif indérivable], le rollback conteneur+piège [les TROIS témoins d'époque], le binaire altéré [checksums par bloc, manifeste signé au chargement], l'environnement non conforme [contrôles de profil, fail-closed], l'agent défaillant [R2/R5, l'oracle issu de I, les budgets] — l'INTÉGRITÉ et la DISPONIBILITÉ d'abord, les pertes IRRÉMÉDIABLES) ; L'ORDRE INTRA-SÉCURITÉ EXPLICITE (la POLITIQUE DE PROJET qui manquait à la hiérarchie D19 : quand les deux plans se rencontrent, le plan sûreté GAGNE — un coffre cassé ne protège rien) ; LA TENSION D81 ↔ D183 CONSIGNÉE AVEC L'ANALYSE CHIFFRÉE (l'espérance de perte annuelle ≈ 4,0 × 10⁻²·C_exposition sous D81 contre ≈ 1,0 × 10⁻³ sous le séquestre Shamir 5/3 — un facteur ≈ 40 ; D81 DEMEURE la décision active, la cérémonie du séquestre appartient au développeur)

**Le contexte qui fonde la décision (11/11).** Le troisième fichier : « restructurer le modèle de menace en deux plans séparés et expliciter l'ordre intra-Sécurité (confidentialité vs disponibilité) qui manque à la hiérarchie D19 ; consigner la tension D81 et la contre-proposition de D182 [D183 après le coulissement de numérotation] avec analyse comparative chiffrée des risques perte/exposition ».

**Les règles.** (1) Les DEUX PLANS sont SÉPARÉS : chaque menace du tableau § 15.1 vit dans SON plan, la contre-mesure et le résiduel y restent ; la distinction fondatrice du protocole (« séparer l'obfuscation qui protège la propriété intellectuelle du durcissement qui protège l'exécution ») devient la STRUCTURE du tableau. (2) L'ORDRE INTRA-SÉCURITÉ : dans le plan IP, la confidentialité domine (les pertes remédiables : la rotation D80 l'a prouvé) ; dans le plan sûreté, l'intégrité et la disponibilité dominent (la perte du coffre est IRRÉVERSIBLE — l'incident fondateur de D81) ; ENTRE les plans, le plan sûreté gagne — c'est une POLITIQUE DE PROJET EXPLICITE (D19 requalifiée par D182 : la hiérarchie quadripartite demeure la règle, l'ordre interne de la sécurité est désormais ÉCRIT). (3) La TENSION D81 ↔ D183 : les deux décisions VIVENT l'une contre l'autre dans le tableau (la garde en clair contre le séquestre chiffré), l'analyse chiffrée de D183 citée — le facteur ≈ 40 en faveur du séquestre, les quatre raisons pour lesquelles D81 demeure néanmoins (le geste du développeur, la protection CF3 existante, l'incident fondateur, les mitigations en vigueur). (4) La restructuration vit À LA SPÉCIFICATION (le § 15 de la v0.12.0, la chaîne spec_v120) et AU MANUSCRIT (§ 4.6) — le tableau du CŒUR assaini, la hiérarchie D19 INTACTE.

**Alternatives rejetées.** Fusionner les plans en un tableau unique annoté — rejeté : la commande exige la SÉPARATION (l'amalgame est précisément le défaut nommé). Modifier la hiérarchie D19 — rejeté : l'ordre intra-sécurité est une politique explicite AJOUTÉE, jamais une règle changée en silence.

**Frontières.** La spécification v0.12.0 porte le tableau restructuré ; le manuscrit § 4.6 le présente ; AUCUNE règle du cœur modifiée ; AUCUN coffre touché (D81 demeure, D183 demeure une proposition).

## D189 — LA CRISTALLISATION ÉVALUÉE ET LE PROTOCOLE DE RÉPLICATION PROPOSÉ : le seuil de 10 rebuilds consécutifs identiques JUSTIFIÉ par le test séquentiel (le SPRT de Wald sur la probabilité de divergence q par rebuild : H0 q ≤ 1 % contre H1 q ≥ 50 % — CINQ rebuilds identiques atteignent déjà α = 5 %, le seuil historique DIX atteint α = 1,08 × 10⁻³, 46× plus strict que le canonique) — LE SEUIL DEMEURE 10 (la politique de projet, jamais changée en silence : l'analyse est la JUSTIFICATION consignée, la voie documentée d'un relâchement futur SI le développeur l'arbitre) ; LE PROTOCOLE DE RÉPLICATION (les trois axes indépendants : R1 un second développeur mène un jalon complet depuis le dépôt public ; R2 une seconde application réelle neuve en un autre domaine ; R3 le port d'un bloc vers un profil non primaire — avec la GRILLE DE CODAGE T/X à CINQ classes terrain [T1 chargeur/image, T2 ABI/matériel, T3 sémantique du chargeur, T4 conventions système, T5 environnement] et TROIS classes laboratoire [X1 logique, X2 structure, X3 harnais], la DOUBLE ANNOTATION par deux codeurs indépendants, le KAPPA DE COHEN [κ ≥ 0,61 l'acceptation : substantiel], les critères d'acceptation PRÉ-ENREGISTRÉS [le jalon franchi, les défauts codés, les classes T du réplicant ⊆ celles du premier développeur — une classe NOUVELLE est un RÉSULTAT, jamais un échec]) — PROPOSÉ, JAMAIS EXÉCUTÉ (N = 1 demeure la limite déclarée du manuscrit, l'arbitrage et les ressources appartiennent au développeur)

**Le contexte qui fonde la décision (11/11).** Le troisième fichier : « évaluer la cristallisation : proposer un modèle statistique justifiant le seuil de 10 vérifications — ou le remplacer par un critère de confiance séquentiel — et un protocole de réplication… avec grille de codage T/X à double annotation et kappa de Cohen ».

**Les règles.** (1) LE MODÈLE : chaque rebuild est une épreuve de Bernoulli (divergence q) ; le SPRT accepte « déterministe » quand Λₙ = ((1−q₀)/(1−q₁))ⁿ ≥ 1/α — les bornes du projet (q₀ = 1 %, q₁ = 50 %, α = 5 %) donnent n = 5 ; le seuil 10 atteint α = 1,08 × 10⁻³ (≈ 3,3σ). (2) LE SEUIL DEMEURE : la règle R6 est la POLITIQUE de projet — l'analyse la justifie (46× plus strict que nécessaire) et documente la voie d'un relâchement (5 rebuilds au même α que le canonique) — JAMAIS changée en silence. (3) LE PROTOCOLE : le document scripts/preuves_v120/protocole_replication.md (les trois axes avec leurs mesures, la grille T/X — l'EXTENSION naturelle des classes constatées aux douze runs Loupe [les T1-T5 sont exactement les cinq familles du RQ3], la double annotation, le κ de Cohen avec l'interprétation de Landis & Koch, les quatre critères d'acceptation pré-enregistrés, le coût estimé). (4) La grille T/X relie le protocole À L'EXPÉRIENCE VÉCUE : les classes T1-T5 du manuscrit § 4.5/RQ3 SONT la grille — la réplication codera les défauts dans la taxonomie que la méthode a déjà produite.

**Alternatives rejetées.** Remplacer le seuil 10 par le SPRT à 5 — rejeté : changer une règle du cœur exige l'arbitrage du développeur (l'analyse est consignée, la décision lui appartient). Exécuter la réplication à cette édition — rejeté : un second développeur n'est pas au laboratoire ; exécuter le protocole soi-même serait la nier (N = 1 demeure la limite HONNÊTE, le protocole est la voie de sa levée).

**Frontières.** Le protocole est un DOCUMENT PROPOSÉ ; aucune réplication exécutée ; le seuil 10 inchangé ; le manuscrit v0.12.0 déclare la limite et la voie.


## D190 — LES CORRECTIONS DE L'ÉDITION v0.13.0 : LA LISTE EXHAUSTIVE D'INCOHÉRENCES VÉRIFIÉE UNE À UNE (le rapport de conformité joint aux livrables : chaque item de la commande tranché par le code sur pièces) ; LES STATISTIQUES REFORMULÉES (la règle de comptage opérationnelle des défauts échappés DÉFINIE en méthodes — les runs 6/7 à deux défauts comptés UNE fois chacun, le résidu [T0-PÉRIMÉ] du run 12 divulgué NON compté : une bannière de texte, aucune porte touchée ; l'IC95 % EXACT de 11/12 par Clopper-Pearson [0,615 ; 0,998] AVEC la réserve de non-indépendance des itérations séquentielles ; la cristallisation aux CARACTÉRISTIQUES OPÉRATIONNELLES P(sceller|q) = (1-q)^n — 3,1 %/0,098 % à q = 50 %, 95,1 %/90,4 % à q = 1 %, les quantiles unilatéraux exacts 1,87σ/3,10σ — les « α = 3,29e-2 / 1,08e-3 » de D189 étaient des RAPPORTS DE VRAISEMBLANCE (0,5/0,99)^n MAL ÉTIQUETÉS, les conversions sqrt(-2 ln p) retirées) ; LA NEUTRALITÉ DOCUMENTAIRE ARBITRÉE (l'anti-debug léger par mesure de temps DOCUMENTÉ HONNÊTEMENT dans les DEUX documents — la dissuasion, jamais la résistance ; le terrain M7 REQUALIFIÉ : qemu-riscv64 TCG au noyau réel, la réserve instrumentale D149 nommée, la sémantique matérielle I-cache de fence.i NON PROUVÉE sur silicium, jamais revendiquée ; RQ3 RECADRÉE : la quantification des GARANTIES SILENCIEUSES DU COMPILATEUR)

**Le contexte qui fonde la décision (11/11).** Le quatrième fichier d'instruction (Qwen_text_20261111_f3q3x9i7n.txt) : « produis l'édition v0.13.0 en appliquant les corrections suivantes, sans toucher aucun artefact scellé… et en consignant chaque changement au journal append-only ». Le laboratoire exécute la liste UNE À UNE — le rapport de conformité (preuves_v130/rapport_conformite_v130.txt) tranche chaque item sur pièces.

**Les règles.** (1) LES INCOHÉRENCES : les quatorze arbres signés (cohérence avec le garde 14/14) ; la référence au manuscrit accompagnant v0.13.0 ; le compte de lignes du journal UNIFIÉ en valeur exacte EXTRAITE (les macros de extraire_donnees_v130.py, régénérées à chaque passe — jamais un arrondi, jamais une divergence abstract/intro) ; « Fig. 5 » devient « Table 5 » ; la Data Availability aux archives v0.13.0 ; la note TOTAL/brouillons du tableau des budgets (8 774 + 5 099 = 13 873) ; le paragraphe de consolidation du spec ALIGNÉ sur D181 (DOUZE runs, la balise loupe 0.1.1 scellée) ; le tableau de menaces (« l'évolution du code volé est bloquée, son exécution ne l'est pas ») ; les renvois recalés (§ 3.5 les preuves renforcées, § 4.1 le modèle formel) ; l'en-tête de couverture « VERSION 0.9.0 » porté v0.13.0 (la dette d'identité de la chaîne, héritée de spec_v090). (2) LES STATISTIQUES : ce qui précède au titre — la règle de comptage DÉFINIE (l'unité du taux est le RUN ; kit et pièce comptés l'un et l'autre, le livrable est l'ensemble ; la [D54-QUATRIÈME] du run 7 est la quatrième manifestation de la classe de dérive de dépôt née à l'ère M4, pas une classe neuve). (3) LA NEUTRALITÉ : l'anti-debug documenté dans les deux documents (la spécification porte le mécanisme et son résiduel « assumé », le manuscrit ne dit plus « no anti-analysis » mais nomme le mécanisme et sa portée) ; le M7 dit l'émulation (le run terrain : la machine RÉELLE du développeur, WSL2, noyau et syscalls réels, l'ISA exécutée par l'instrument EMBARQUÉ qemu-riscv64 10.0.13 — la preuve du MÉCANISME vaut dans CE régime, le silicium demeure non éprouvé).

**Alternatives rejetées.** Retirer l'anti-debug de la spécification — rejeté : le mécanisme existe dans l'œuvre documentée, le retirer du document le falsifierait ; l'arbitrage D190 le documente honnêtement dans les DEUX. Corriger D189/D178 en place — rejeté : le journal est APPEND-ONLY, les décisions demeurent comme consignées, les corrections vivent en décisions nouvelles. Compter le résidu [T0-PÉRIMÉ] comme un onzième+ défaut fonctionnel — rejeté : aucune porte touchée, aucun contrat violé ; le divulguer sans le compter est la règle qui dit ce que le taux MESURE.

**Frontières.** AUCUN artefact scellé touché (loupe.exe c1115105…, proxy.exe 446279f3… INTACTS, le garde 14/14) ; aucune règle du cœur modifiée ; aucune couche d'exécution ajoutée ; les corrections vivent aux documents (manuscrit, spécification, md) et aux décisions nouvelles.

## D191 — LE BENCHMARK AUDITÉ : LE FACTEUR « 15,3× » DE v0.11.0 RETIRÉ COMME ARTEFACT DE PÉRIMÈTRE (l'instrument lisait le compteur de la FINALISATION SEULE au retour du pipeline — Emulation.appeler() REMET le compteur à zéro à chaque appel — comparé à l'OPÉRATION COMPLÈTE de la référence : 4 524 instructions « pour sha256(1024 o) » = 4,16 instructions/ronde sur 17 blocs × 64 rondes, SOUS tout minimum scalaire plausible [une ronde SHA-256 exige au minimum 2 additions, 2 sélections Ch/Maj et 2 chaînes sigma] ; le débit du même rapport — 31,0 ops/s pour la référence contre 27,4 pour les blocs « 15× plus efficaces » — trahissait déjà l'artefact : à émulateur constant, 15× moins d'instructions aurait donné 15× plus d'ops/s) ; LES CHIFFRES CORRIGÉS SUR PIÈCES (l'opération COMPLÈTE des blocs : init 12 + absorb 71 447 [16 invocations de tls13-02] + finaliser 4 524 [1 invocation] = 75 983 instructions, le condensé CONFRONTÉ à hashlib AVANT le comptage, les 17 invocations de compression CONFIRMÉES mécaniquement par le mécanisme du harnais, deux passes identiques ; contre gcc -O2 69 132 et -Os 77 505 au MÊME émulateur sur la MÊME entrée : la notation WYSIWYG est COMPÉTITIVE — −9 % en instructions contre -O2, +2 % contre -Os [elle DEVANCE -Os], 1,45× plus compacte que -O2 [1 021 contre 1 482 octets, tables comprises], MOINS compacte que -Os [548] ; SECOND ARTEFACT nommé : le « 5 436 o » de v0.11.0 était l'IMAGE ENTIÈRE de la référence [trois fonctions, toutes tables], pas la fonction) ; LA PARITÉ D'EXTENSIONS ISA : AUCUN des deux camps hors le baseline x86-64 (pas d'AVX, pas de SHA-NI ; gcc -O2 emploie 101 mouvements SSE2 du BASELINE pour ses tampons, la notation est GPR pure — l'écart rapporté SANS ajustement, la parité stricte GPR-à-GPR jamais revendiquée)

**Le contexte qui fonde la décision (11/11).** La commande exigeait l'audit du comptage (« 4,16 instr/ronde, sous le minimum scalaire plausible ; vérifier la parité d'extensions ISA ; si la parité n'est pas établie, retirer le facteur 15,3 de l'abstract et de la conclusion et consigner la dette »). L'audit (scripts/audit_benchmark_v130.py, rejouable) a établi le mécanisme de l'artefact, rejoué la mesure à périmètre correct et rapporté les chiffres corrigés TELS QUELS.

**Les règles.** (1) Le facteur 15,3× RETIRÉ du manuscrit (le § 3.5 réécrit avec le mécanisme de l'artefact ET les chiffres corrigés ; la conclusion porte la parité audité ; les QUATRE mentions résiduelles de « 15.3 » sont toutes en contexte de retrait). (2) Le manuscrit n'affirme que ce qui est re-mesuré : compétitive, jamais spectaculaire — « le prix de l'auditabilité directe est quasi nul, le gain spectaculaire n'existe pas ». (3) Les tailles AU BON PÉRIMÈTRE (le code de la FONCTION + la table K, jamais l'image entière). (4) La leçon consignée aux menaces à la validité : « l'audit de notre propre benchmark, qui a attrapé un artefact de périmètre gonflant une revendication quinze fois, est lui-même une preuve de cette classe de menace ».

**Alternatives rejetées.** Conserver le 15,3× avec une réserve — rejeté : un chiffre faux avec une réserve demeure un chiffre faux (la doctrine md5/aes de v0.11.0 : mieux aucun chiffre qu'un chiffre faux). Ajuster l'écart pour neutraliser les mouvements SSE2 — rejeté : la parité stricte n'est pas mesurée, l'affirmer serait la même faute une seconde fois. Publier les chiffres corrigés sans le mécanisme de l'artefact — rejeté : la correction se PUBLIE avec son pourquoi (la méthode appliquée à sa propre revendication).

**Frontières.** Aucun artefact scellé touché (les blocs tls13-01..04 INTACTS, la pièce inchangée) ; les sorties brutes de v0.11.0 DEMEURENT (les preuves ne se réécrivent jamais — l'erreur documentée, pas effacée) ; l'audit vit à preuves_v130/ avec ses sorties brutes.

## D192 — LA CONSÉQUENCE DE D81 AU MODÈLE DE MENACE ET LE KIT DE LA CÉRÉMONIE D183 PRÉPARÉ SANS L'APPLIQUER (le compte honnête : la phrase de contrôle au dépôt [D81, la décision active] + S_serrure en EN-TÊTE CLAIR du conteneur [moitié MACHINE de la dérivation de clé, par conception] = DEUX des trois éléments TRIVIALEMENT DISPONIBLES à quiconque lit le dépôt ; sous l'adversaire à seuil du modèle formel deux éléments ne donnent rien, mais le TROISIÈME — le média piègé — est le SEUL rempart de confidentialité restant, et les garanties d'intégrité [témoins d'époque, destruction sur falsification prouvée] portent la charge protectrice) ; LA FRONTIÈRE D105/D81 DU CLONE DU LABORATOIRE (les tests du labo tournent sur des CLONES TEMPORAIRES à phrases de TEST visiblement marquées — le conteneur réel n'est JAMAIS ouvert par un test, l'état « test » visible de D105 appliqué au coffre) ; LE KIT DE LA CÉRÉMONIE D183 (scripts/kit_ceremonie_d183/ : l'OUTIL au partage CF2 D120 TEL QUEL — decouper/reconstituer de v06/coffre_cf2.py, GF(2^8), JAMAIS une réécriture, la doctrine D185 —, étendu au partage BLOC PAR BLOC pour la phrase de longueur libre [part = en-tête public {longueur, indice x} + tranches de 32 o] ; l'AUTOTEST VERT exécuté au labo sur une PHRASE DE TEST PUBLIQUE : les C(5,3) = 10 combinaisons reconstituent EXACTEMENT, les C(5,2) = 10 paires sous le seuil rendent un déchet, une part seule ne porte rien ; le LISEZMOI pas à pas [la répétition générale, le découpage, la répartition des médias — au moins DEUX hors nuage —, la PREUVE DE RECONSTITUTION À FROID AVANT TOUT RETRAIT, la liste de contrôle du retrait en gestes humains, l'exercice périodique] ; le manifeste aux empreintes sha256 — le coffre réel INTACT, le geste appartient au développeur [D87 : la clé nulle phrase réelle ne traverse le bac à sable]) ; L'ÉTAT DE L'ART ÉTENDU (huit références VÉRIFIÉES DOI/arXiv — LLM Compiler [Cummins 2024, arXiv 2407.02524, prépublication 7 auteurs], CompCert [Leroy, CACM 2009, DOI 10.1145/1538788.1538814], Kitsune [OOPSLA 2012, DOI 10.1145/2384616.2384635 — le piège du DOI GPUVerify 10.1145/2384616.2384625 évité, le 5e auteur Denchev rétabli], POLUS [ICSE 2007, DOI 10.1109/ICSE.2007.65 — le DSU userspace multi-threads], SWE-agent [NeurIPS 2024, arXiv 2405.15793], Jakobi [ECAL 1995, DOI 10.1007/3-540-59496-5_337 — le reality gap], Peng [ICRA 2018, DOI 10.1109/ICRA.2018.8460528 — la randomisation dynamique], Bacic [CDC 2005, DOI 10.1109/CDC.2005.1582653 — le hardware-in-the-loop] ; la revendication « first quantified account » SCOPÉE : le niveau notation scellée sous gouvernance à intention signée [SWE-agent quantifie au niveau source, CompCert quantifie le traducteur] ; RQ3 RECADRÉE : la quantification des GARANTIES SILENCIEUSES DU COMPILATEUR — ce que le compilateur fournit gratuitement [une image chargeable, des séquences d'appel conformes à l'ABI, des codes d'erreur conventionnels, des hypothèses d'exécution outillées] et que la notation à la main doit re-dériver, leçon nommée par leçon)

**Le contexte qui fonde la décision (11/11).** La commande : « Ajouter au modèle de menace la conséquence de D81… Préparer le kit de la cérémonie D183 (séquestre chiffré) SANS l'appliquer au coffre réel (le geste appartient au développeur) ; clarifier la frontière D105/D81 pour le clone du laboratoire » et l'état de l'art étendu. Le laboratoire exécute intégralement, l'instrument de partage étant CELUI du coffre.

**Alternatives rejetées.** Appliquer le séquestre au coffre réel — rejeté : D87/D183, le geste appartient au développeur, et D183 exige la cérémonie VÉCUE de bout en bout. Générer les parts maintenant et les garder au labo — rejeté : des parts créées sans répartition réelle AJOUTENT du risque (la raison 3 de D183). Citer les nouvelles références sans vérification DOI — rejeté : la doctrine bibliographique de D182 (chaque identifiant vérifié, jamais un DOI de mémoire). Réécrire un partage Shamir dédié — rejeté : l'instrument CF2 D120 existe et est prouvé (la doctrine D185).

**Frontières.** Le coffre réel INTACT (aucune phrase lue, aucun conteneur ouvert, D81 DEMEURE la décision active) ; aucun arbre signé touché (le garde 14/14) ; le kit est un OUTIL de laboratoire en attente ; les huit références vérifiées aux sources primaires (arXiv/Crossref/proceedings).


## D193 — LE PRÉ-ENREGISTREMENT DU BRAS DE RÉFÉRENCE COMPILATEUR (la commande v0.14.0, point 1 : « rédiger et consigner un plan de comparaison avec hypothèses et critères d'acceptation AVANT toute mesure ») ; LE PLAN VIT À scripts/preuves_v140/PLAN_PREENREGISTRE_v140.md — sha256 7b14da525e0194f385a9350d6a5bd1eb5bfd5181a8f0661fb875ffe2b58f91b0 — CONSIGNÉ AVANT LE PREMIER OCTET DE MESURE (le critère CA5 : toute divergence de cette empreinte après le début des mesures est une fraude nommée)

**Le contexte qui fonde la décision (11/11).** Le cinquième fichier d'instruction (Qwen_text_20261111_ic09ydeli.txt) exige la comparaison contrôlée contre un bras de référence compilateur, le pré-enregistrement D'ABORD. Le plan pré-enregistré : SIX blocs couvrant les CINQ familles (loupe-01 ouvrir, loupe-02 lire, loupe-05 sha256, loupe-08 ligne, loupe-13 recherche, loupe-16 saisie — les mêmes contrats de couche I), la référence C consommant les MÊMES shims du mini-OS par table de pointeurs, les MÊMES vecteurs (le vide, abc, les NIST 448/896, le pseudo-aléatoire à la graine 20261113), la MÊME campagne de mutation (16 mutants/bloc, graine 20261111, les mêmes tueurs — K2 adapté à la séquence d'appels OS pour le camp C, le round-trip exclu par nature).

**Les hypothèses pré-enregistrées.** H1 la référence est saine (auto-vérification contre les vecteurs officiels AVANT toute mesure — un échec = aucun chiffre) ; H2 la notation est plus compacte que -O2 (re-testé, INVALIDABLE notamment contre -Os) ; H3 les instructions par opération sont du même ordre de grandeur (pas de facteur spectaculaire dans aucun sens) ; H4 le taux de mort par mutation est du même ordre sous les mêmes tueurs.

**Les critères d'acceptation.** CA1 l'auto-vérification d'abord ; CA2 le même harnais, les mêmes shims, les mêmes vecteurs, la même graine ; CA3 les résultats TELS QUELS, y compris défavorables au protocole ; CA4 toute adaptation d'instrument NOMMÉE ; CA5 l'empreinte du plan invariante après le début des mesures.

**Alternatives rejetées.** Mesurer d'abord et consigner le plan ensuite — rejeté : c'est précisément la fraude que le pré-enregistrement interdit. Étendre la comparaison aux 18 blocs — rejeté : six blocs couvrant les cinq familles sont l'échantillon représentatif que la commande exige (« au moins 6 blocs couvrant les cinq familles »), le coût marginal des douze autres n'apporte pas d'information de famille nouvelle. Comparer au niveau source (le C against le pseudo-code) — rejeté : la comparaison est au niveau des OCTETS vécus (instructions exécutées, tailles, mutations), la seule qui parle du contrat à l'octet.

**Frontières.** Aucun artefact scellé touché ; les kits terrain préparés et marqués « EN ATTENTE » (jamais un résultat fabriqué) ; les tokens mesurés À PART (la re-mesure RQ2, jamais confondus avec ce bras).


## D194 — LE BRAS DE RÉFÉRENCE COMPILATEUR MESURÉ, LA RE-MESURE RQ2, L'INDÉPENDANCE PAR INSTANCE ISOLÉE (v0.14.0 EN COURS : les mesures exécutées et consignées sur pièces ; les documents d'édition — manuscrit, spécification, zips — demeurent À ÉDITER, l'état est nommé, jamais un achèvement simulé) ; LE PLAN PRÉ-ENREGISTRÉ INTACT (sha256 7b14da525e0194f3… — le CA5 : l'empreinte confrontée au geste de vérification de la continuation AVANT toute édition des résultats)

**Le bras de référence (le point 1, exécuté).** LA RÉFÉRENCE C (scripts/bras_c_v140/bras_c.c) : SIX blocs de Loupe réimplémentés EN C DEPUIS LES MÊMES CONTRATS (01 ouvrir, 02 lire, 05 sha256, 08 ligne, 13 recherche, 16 saisie — les cinq familles couvertes), les primitives OS prises par table de pointeurs ms_abi AUX MÊMES SHIMS du mini-OS (CA2), compilée gcc 14.2 -O2/-Os (clang ABSENT du labo — l'écart nommé), AUTO-VÉRIFIÉE contre les vecteurs dorés AVANT toute mesure (CA1 : les deux niveaux VERTS — au passage DEUX fautes de table K attrapées par l'autotest avant toute mesure : K[24] 0x983e5152, K[47] 0x106aa070 — la méthode appliquée à elle-même). LA CAMPAGNE (comparer_v140.py, rejouable) : les vecteurs des contrats aux DEUX camps — ZÉRO DIVERGENCE (les camps s'accordent sur tous les vecteurs : la notation scellée et la référence compilée ont LE MÊME COMPORTEMENT observable aux contrats) ; les instructions par opération complète au même crochet (convention D191) : loupe-02 PARITÉ (A 48 / C 47), loupe-05 PARITÉ (A 9089 / C 9146 — la notation tient l'algorithme sha À TRAVAIL ÉGAL contre le compilateur), loupe-08/13/16 la notation PLUS CHERE en instructions (641/477, 193/69, 39/16 — la boucle serrée paie), loupe-01 la cascade saine 102 176 / 75 560 (l'ADAPTATION du panneau nommée : le camp C calcule la moitié sha seulement — aucun md5 C audité n'existe, le banc v0.11.0 l'écarta comme fautif) ; les TAILLES au bon périmètre : MIXTES (la notation plus compacte sur 05 [384+765 hérités contre 1707 — le partage PAR LA CARTE], 16 [704 contre 413] ; le C plus compact sur 01, 13) ; LA MUTATION (16 mutants/bloc, graine 20261111, le même tirage) : camp A 3-13/16 tués (K2-décodage + K3 — les survivants NOMMÉS, cohérents avec la classe orchestration de D185), camp C 16/16 sur les blocs OS (le K2-adapté aux comptes d'appels OS tue TOUT — le code compilé est plus fragile à la mutation d'octet sur les séquences d'appels), 11-14/16 sur les purs — H4 TENUE : la notation est testable au même degré, le compilé n'est pas plus testable.

**La re-mesure RQ2 (le point 2, exécutée).** Les budgets de BOUT EN BOUT sur le matériel RÉEL de l'ère Loupe, au tokenizer cl100k_base (celui de M1), les DISTRIBUTIONS (n=10/opération) : localiser médiane 580 [q1 496 .. q3 706] ; éditer 2 143 [1 085 .. 3 463] ; ajouter 3 510 [3 128 .. 4 091] ; LA BASELINE NAIVE : 300 304 tokens (37 538 lignes de désassemblage de loupe.exe) — la carte indexée épargne DEUX ordres de grandeur. LE RAISONNEMENT estimé par le rapport génération/contenu des retouches réelles de l'ère (×1,08 — l'estimation NOMMÉE, jamais une mesure). LA LECTURE HONNÊTE, DÉFAVORABLE AU PROTOCOLE (CA3) : les opérations de l'ère Loupe coûtent PLUS que M1 (51/719/1 088 — les valeurs M1 demeurent HISTORIQUES, jamais remplacées) : les notations sont plus longues, les contrats plus denses — le coût a grandi avec la exigence, il demeure un ordre de grandeur sous la baseline naive.

**L'indépendance (le point 3, exécutée avec l'écart nommé).** L'infrastructure d'agents du labo n'expose PAS d'autre famille — le sous-agent a tourné sur le MÊME modèle (glm-5.3) : L'INDISPONIBILITÉ EST CONSIGNÉE (la commande : « si disponible, sinon consigner ») ; l'indépendance obtenue est celle de l'INSTANCE (un contexte neuf, la dérivation depuis les définitions mathématiques — jamais la mémoire) — PLUS FAIBLE que l'inter-familles, dite telle quelle ; LA CONFRONTATION : les tables T[64] MD5 et K[64] SHA-256 de l'agent == le plan == les définitions — ZÉRO DIVERGENCE sur les 128 constantes ; LA VOIE ALTERNATIVE SUPPLÉMENTAIRE exécutée au geste : la racine cubique ENTIÈRE (recherche binaire exacte sur p·2^96, aucun flottant) — elle confirme les 64 constantes indépendamment de l'agent ET du plan.

**Les survivants (le point 4, PARTIELLEMENT exécuté — la suite nommée).** La campagne du bras a re-jeué 96 mutants des SIX blocs avec un harnais de COMPOSITION par mutant (suite_a : la chaîne 01→02→05→08→13→16 — la session née entière, les fenêtres, les gammes, les lignes, les recherches, la saisie) : les nouveaux taux par bloc consignés au CSV (A 3-13/16 tués par la composition — les survivants restants nommés au rapport). LA SUITE nommée : le re-jeu des 832 mutants complets avec le composition-harnais étendu aux 18 blocs et le câblage des killers sémantiques par mutant isolé pour l'orchestration/UI restante — À LA CONTINUATION.

**Ce qui demeure À ÉDITER (l'état, jamais un silence) : le manuscrit v0.14.0 (la sous-section Results de la comparaison contrôlée, RQ2 reformulée sur la mesure finale, les limites/menaces, l'abstract/conclusion), la chaîne spec_v140, le md, les kits terrain « EN ATTENTE », les deux zips, l'archivage de l'instruction ic09ydeli, le commit. Les preuves vivent à scripts/preuves_v140/ (bras_c.csv, remesure_rq2.csv, independance_agent.csv, le rapport du plan) — tout est rejouable, l'empreinte du plan pré-enregistré verrouillée à D193.**

**Alternatives rejetées.** Éditer les documents d'édition à la hâte pour « terminer » la version dans la session — rejeté : un document bâclé est une faute pire qu'un état nommé (la leçon des C fautifs du banc : mieux aucun chiffre qu'un chiffre faux, mieux un état honnête qu'une version simulée). Mesurer RQ2 en comptant les caractères — rejeté : le tokenizer de M1 est disponible, la mesure est exacte au contenu près, l'estimation du raisonnement est nommée comme estimation.

**Frontières.** Aucun artefact scellé touché ; l'empreinte du plan pré-enregistré INTACTE (7b14da525e0194f3…) ; les kits terrain NON fabriqués de résultats (aucun run terrain inventé) ; l'instruction ic09ydeli DEMEURE à /instructions (l'exécution n'est pas terminée, l'archivage attend l'achèvement).


## D195 — LE PROGRAMME EMPIRIQUE v0.14.0 MENÉ À TERME (la clôture de l'état D194 : les documents d'édition livrés, l'instruction ACHEVÉE) ; LES RÉSULTATS SUR PIÈCES (le bras de référence : ZÉRO DIVERGENCE aux vecteurs, sha-256 PARITAIRE à travail égal 9 089/9 146, les purs plus chers, H4 TENUE — la notation testable au même degré que le compilé ; la re-mesure RQ2 : localiser 580 [496..706], éditer 2 143 [1 085..3 463], ajouter 3 510 [3 128..4 091], la baseline naive 300 304, les valeurs M1 HISTORIQUES, la lecture DÉFAVORABLE AU PROTOCOLE consignée telle quelle ; l'indépendance par instance isolée : 128 constantes ZÉRO DIVERGENCE, l'écart de famille nommé ; LE RE-JEU DES 832 MUTANTS aux composition-killers : 776/832 = 93,3 % — tls13 et sys à 100 %, les 56 survivants loupe NOMMÉS [les chemins hors scénario : branches d'erreur, offsets hors portée, octets neutres]) ; LE MANUSCRIT v0.14.0 (17 pages : la § 3.6 la comparaison contrôlée, RQ2 reformulée aux distributions, la mutation re-jeuée, l'indépendance, la conclusion alignée — la table des preuves étendue à 29 lignes GÉNÉRÉES) ; LA SPÉCIFICATION v0.14.0 (62 pages, la chaîne spec_v140, le § 1.15, le § 19.16, l'annexe D195, le PDF consigné n°53) ; LE MD v0.14.0 (le préambule, le § 1.15, le § 19.16, le journal des versions) ; LE KIT TERRAIN du bras C préparé EN ATTENTE (jamais un résultat fabriqué)

**Le contexte.** L'état D194 nommait les documents d'édition à faire : la session suivante les a livrés. Le re-jeu des survivants (partiel à D194 : 96 mutants) est MENÉ À TERME : les 832 mutants aux MÊMES tirages (le module v0.11.0 importé, sa boucle répliquée), les tueurs de COMPOSITION par mutant (la boucle winmain complète — l'ouverture, la cascade, la peinture, la saisie, le défilement, le curseur, la sauvegarde, la fermeture, le DISQUE et l'ÉCRAN confrontés à la base saine ; la composition de la poignée + l'enregistrement protégé pour l'orchestration tls13 ; le harnais autonome pour sys), les tueurs historiques K1/K2 INTACTS.

**Les règles.** (1) Les résultats rapportés TELS QUELS (CA3) : la lecture RQ2 défavorable au protocole (les opérations Loupe coûtent 4-11× leur M1) est consignée comme mesurée. (2) Les deux ères coexistent : les valeurs M1 HISTORIQUES, jamais remplacées. (3) Le raisonnement de l'agent : ESTIMATION nommée (×1,08), jamais confondue avec la mesure. (4) Le pré-enregistrement INTACT (l'empreinte D193 confrontée — CA5 tenu).

**Alternatives rejetées.** Voir D194 (l'édition à la hâte ; les caractères au lieu du tokenizer). De plus : câbler des killers sémantiques « au mutant isolé » pour chaque bloc d'orchestration restant — la voie du HARNAIS DE COMPOSITION PAR MUTANT (celle que la commande offre en alternative) fut prise : elle attrape 80 des 138 survivants historiques ; les 56 restants sont les chemins que AUCUN scénario n'exerce — leur nommage EST le résultat.

**Frontières.** Aucun artefact scellé touché (loupe.exe c1115105…, proxy.exe 446279f3… INTACTS, le garde 14/14) ; l'instruction ic09ydeli ARCHIVÉE après l'exécution complète ; le kit terrain EN ATTENTE (les runs terrain au développeur) ; la v0.15.0 (ysddxpk0o) attend son tour à /instructions.


## D196 — LA v0.15.0 OUVERTE : LES FAITS AU GESTE (Tamarin ET ProVerif ABSENTS du laboratoire — constat re-vérifié, la déviation consignée : LA VOIE DE L'INVARIANT INDUCTIF dans l'explorateur, couvrant un nombre NON BORNÉ d'époques, est la route des preuves P1-P4 — À LA CONTINUATION, jamais simulée) ; LES TROIS KITS DE MESURE MATÉRIELLE préparés EN ATTENTE (scripts/kits_mesure_v150/ : le dudect temps réel [RDTSC/QPC, l'affinité cœur, le turbo, N≥60, |t|>5 — les cibles crypto par pièce scellée], le patch à chaud RISC-V sur silicium [fence.i — CE QUE L'ÉMULATION NE POUVAIT PAS PRÉUVER], le terrain tiers Loupe [une seconde machine Windows, le scénario intégral T0→T7+S0]) ; LA RÉPLICATION : la grille T/X D189 INCHANGÉE, le second annotateur À RECRUTER (le statut consigné), l'axe second domaine EN ATTENTE d'une vraie commande (jamais un exercice démonstratif) ; LES PREUVES P1-P4 NON BORNÉES, LES TESTS DE RAFFINEMENT modèle↔implémentation, LES BORNES ÉTENDUES de l'explorateur : LA SUITE NOMMÉE à la continuation — l'état est au journal, l'achèvement ne se simule jamais

**Le contexte.** Le sixième fichier (Qwen_text_20261111_ysddxpk0o.txt) : le modèle formel non borné, les kits de mesure matérielle, la réplication, les statuts systématiques. La session a livré la v0.14.0 MENÉE À TERME (l'Entrée 228) puis ouvert la v0.15.0 par les faits exécutables : le constat des vérificateurs (absents — la déviation honnête, la route alternative consignée), les trois kits préparés, l'état de la réplication.

**Frontières.** Aucun artefact scellé touché ; le garde 14/14 VERT au geste ; aucun résultat matériel fabriqué (les kits EN ATTENTE) ; les preuves non bornées NON prétendues — la suite nommée.

## D197 — LE CROISEMENT D'ATTRIBUTION DES INSTRUCTIONS n°5/n°6 RECOUPÉ : LA RÈGLE DU CONTENU CITÉ (le fait : le fichier « ysddxpk0o » — déposé 11/11 13:21:28 UTC, md5 c33b2c70…, 3 391 o — porte le programme v0.14.0 ; le fichier « ic09ydeli » — même dépôt, md5 0970bbea…, 3 091 o — porte le programme v0.15.0 ; les Entrées 227–229, Tasks 135–136 et D195–D196 d'hier attribuaient chaque programme au fichier de l'autre ; les métadonnées Drive prouvent que NI l'un NI l'autre fichier n'a changé depuis le dépôt : l'erreur vit dans les consignations, les travaux eux-mêmes INTÈGRES et dans l'ordre des versions) ; LA CORRECTION AUX GESTES (ysddxpk0o archivé /instructions → /ARCHIVE — son programme est exécuté ; ic09ydeli rappelé /ARCHIVE → /instructions — son programme est EN COURS, l'archive d'hier était prématurée ; empreintes md5 recoupées avant et après chaque déplacement, aucune suppression, scripts/deplacer_instruction_v150.py) ; LA RÈGLE DU CONTENU CITÉ (à l'ouverture de TOUTE instruction nouvelle : lecture intégrale du fichier téléchargé, empreinte confrontée au listing, et le contenu — la commande et les points ordonnés — CITÉ dans l'entrée qui ouvre l'exécution ; l'identifiant du fichier n'est jamais pris pour son contenu) ; LA RÈGLE DU DÉVELOPPEUR REÇUE LE 12/11 : À CHAQUE LIVRAISON D'UNE NOUVELLE VERSION D'UN DOCUMENT EXISTANT, LES ANCIENNES VERSIONS SONT ARCHIVÉES (racine → /ARCHIVE, déplacement vérifié, jamais de suppression — la racine du coffre ne porte que les versions COURANTES ; le renforcement systématique du nettoyage D76 ; première application : la livraison v0.15.0 archivera les 15 livrables v0.10.0–v0.14.0)

**Le contexte.** La reprise du 12/11 a reçu /instructions avec un seul fichier — son contenu ne correspondait pas au programme attribué hier. Le recoup (métadonnées, empreintes, diff) a rétabli les faits avant tout geste : la discipline « vérifier avant d'agir » a cette fois attrapé une inversion d'étiquettes qui, non corrigée, aurait fait archiver une seconde fois le mauvais fichier et laisser l'instruction active hors de /instructions.

**Frontières.** Aucun artefact scellé touché ; aucun contenu de fichier modifié (déplacements uniquement, empreintes recoupées) ; les consignations d'hier NE SONT PAS RÉÉCRITES (append-only : la correction vit dans l'Entrée 230 et la présente décision, les entrées fausses demeurent lisibles avec leur renvoi).

## D198 — LES PREUVES NON BORNÉES ET LE RAFFINEMENT LIVRÉS (l'exécution de l'instruction ic09ydeli — la v0.15.0) : L'INVARIANT INDUCTIF (le plafond d'époque RETIRÉ — un artefact d'exploration, jamais du design ; l'invariant I1-I4 initialisé et préservé par chacune des 13 règles sur l'ensemble FINI des formes d'état [288 formes, les deux classes d'époque], l'uniformité de la classe ≥ 2 TÉMOIGNÉE MÉCANIQUEMENT par translations δ ∈ {7, 50, 1000} aux verdicts identiques — la preuve structurale : les règles ne comparent l'époque qu'à 1 et n'en prennent que le successeur ; la monotonie INCONDITIONNELLE [4 096 formes, zéro décroissance], le rejeu-état-inchangé) — P1-P4 PROUVÉES NON BORNÉES, toute époque, toute profondeur, sous A1-A4 (A5 hors modèle nommé) ; LA FIDÉLITÉ DU PORTAGE (D187 reproduit EXACTEMENT : 154 états / 1 152 transitions au plafond historique) ET LES BORNES ÉTENDUES (époques ≤ 5 profondeur 8 : 228/1 902 ; époques ≤ 7 profondeur 12 : 372/3 342 — zéro état atteignable hors I : la preuve bornée CONFIRME la preuve non bornée au lieu d'y suppléer) ; LE RAFFINEMENT MODÈLE↔IMPLÉMENTATION (34 pas rejoués contre coffre_cf3.py sur coffre de TEST à phrase publique D192 : le cycle honnête CINQ époques vécues aux deux niveaux, la phrase erronée ×15, les deux falsifications [destruction locale au PV unique, le média intact ; refus nommé, rien détruit], le rejeu en trois variantes [miroir, époques croisées, témoin hors-bande], le piège absent IMPOSSIBLE, l'autre coffre, l'adversaire sous le seuil 32 moitiés forgées zéro passage — ZÉRO ÉCART, les chemins d'échec inclus, trois gestes hors modèle consignés comme tels) ; LES TROIS KITS DE MESURE MATÉRIELLE PRÉPARÉS EN ATTENTE (le dudect temps réel : la pièce scellée recoupée, L'IMAGE MÉMOIRE ÉTENDUE — la leçon vécue du RIP-relatif de la table K, le bloc isolé faute —, le condensé FIPS « abc » EXACT par appel natif, le mesureur C double backend à l'AUTOTEST POSIX des quatre cibles [le mécanisme seul, jamais un statut terrain] ; le fence.i sur silicium [le scénario M7, la cible changée] ; le terrain tiers Loupe [T0→T7+S0 intégral]) — AUCUN CHIFFRE MATÉRIEL N'EXISTE, AUCUN N'EST FABRIQUÉ ; LA RÉPLICATION OUTILLÉE (la grille T/X finalisée aux définitions opérationnelles et exemples vécus, le calculateur κ AUTOTESTÉ sur trois cas synthétiques au κ calculable à la main, les critères pré-enregistrés D189 INCHANGÉS, les statuts consignés : l'annotateur à recruter, le second domaine en attente d'une vraie commande) ; LES STATUTS SYSTÉMATIQUES (prouvé non borné / prouvé borné / en attente de run matériel — la table GÉNÉRÉE depuis les pièces, jamais gravée) ; LA DETTE DOCUMENTAIRE GUÉRIE (la table des preuves du manuscrit n'était jamais rendue depuis la v0.13.0 — le float trop grand rejeté silencieusement : la table devient LONGTABLE, les 34 lignes rendues) ; L'ÉTAPE DE VÉRIFICATION 18/18 VERT (le garde 14/14, les pièces intactes, le clone frais, les comptes confrontés, les tableaux régénérés identiques, chaque statut relu de sa pièce, le PDF contrôlé)

**Le contexte.** La reprise du 12/11 a recoupé le croisement d'attribution (Entrée 230/D197), rappelé l'instruction active ic09ydeli sous son vrai nom, puis exécuté son programme : la voie de l'invariant inductif (la déviation Tamarin/ProVerif constatée re-vérifiée au geste), le raffinement exigé, les kits, la réplication, les statuts, les documents, les livrables — et la première application de la règle d'archivage des versions (les quinze livrables v0.10.0–v0.14.0 vers /ARCHIVE).

**Frontières.** Aucun artefact scellé touché (le garde 14/14 au geste, loupe.exe/proxy.exe INTACTS) ; le coffre réel jamais ouvert par un test (D192) ; aucun résultat matériel fabriqué (les kits EN ATTENTE, l'autotest POSIX étiqueté) ; la preuve non bornée reste la preuve d'un MODÈLE symbolique sous A1-A4 — le raffinement relie le modèle à l'implémentation, il ne transforme pas le symbolique en réel.


## D199 — LA BRANCHE CANONIQUE DU MIROIR ASSERTÉE : refs/heads/main (la réparation de l'instrument de re-vérification verif_bundle_miroir.py — la branche jalon bundle051/v0.5.1-jalon-v7, artefact de l'époque v0.5.1 figée à 9888d06 depuis son scellage, comparée à la pointe locale rendait un ÉCHEC FAUX alors que le miroir portait la pointe : le faux négatif constaté aux pièces ce jour [les têtes du bundle : refs/heads/main == d582bfb == HEAD], la cause lue au code, la réparation minimale vécue) ; LA RÈGLE DE L'INSTRUMENT QUI VIEILLIT (un instrument de vérification figé sur une référence d'époque rend des verdicts faux SANS le dire : chaque instrument de re-vérification porte sa référence VIVANTE — la branche canonique du dépôt, jamais une balise de cérémonie passée ; le défaut du nom porté au bundle courant triade-history.bundle ; le verdict faux du 12/11 a nommé la dette, la réparation la solde au geste)

**Le contexte.** La session de reprise du 12/11 exécute la routine D13 (les trois miroirs relus au point de reprise) ; l'instrument du miroir rend « ÉCHEC » sur un miroir correct. La discipline « vérifier avant d'agir » s'applique À L'OUTIL LUI-MÊME : le verdict confronté aux pièces brutes (list-heads du bundle), la divergence localisée à la référence de comparaison — pas au miroir.

**Frontières.** Lecture seule sur le coffre ; AUCUNE pièce historique modifiée (AUTOTEST.txt de D192 restauré intact après la re-exécution de l'autotest, le diff vide) ; aucun artefact scellé touché ; le garde 14/14 VERT au geste ; les consignations antérieures NON réécrites (append-only).


## D200 — LE STATUT NE CHANGE PAS SANS ARTEFACT, L'ARTEFACT EXISTE : l'invariant inductif I1–I4 (l'argument Python auto-vérifié de la v0.15.0, D198) DÉSORMAIS DÉCHARGÉ PAR PREUVE INDÉPENDANTE — le portage TLA+ (CF3.tla, 13 règles, époque Int non bornée), TLC la fidélité (les comptes D187 154 états reproduits EXACTEMENT sous plafond+profondeur+vue ; les espaces 216/360 CONCORDANTS avec l'explorateur Python), Apalache/SMT le déchargement (Init ⟹ Inv, Inv ∧ Next ⟹ Inv′, zéro contre-exemple sur entiers non bornés), les contrôles négatifs (l'invariant affaibli ATTRAPÉ : la non-vacuité prouvée, la leçon de l'instrument — un NoErreur ne vaut que si l'outil attrape), l'audit mécanique (l'époque lue par {e > 1, e + 1} SEULEMENT — l'uniformité structurelle de la classe ≥ 2 est un FAIT DE CODE audit mécaniquement) ; LE RAFFINEMENT PAR SCÉNARIOS REMPLACÉ par la campagne property-based (10 000 traces à graine consignée, chemins d'échec inclus, 660 écarts d'UNE classe — l'écart de couverture « falsification en session » consigné, réduit à la séquence minimale, P1–P4 non menacées ; le rejeu BIT-IDENTIQUE) ; LA RÈGLE CONSACRÉE : une affirmation de preuve porte ses artefacts rejouables (ici : le clone frais 13/13) — le statut « prouvé non borné » garde sa lettre et gagne sa preuve indépendante

**Le contexte.** L'instruction 6zqo2h60n (la vague 3) commande l'encodage TLA+, le déchargement Apalache, l'audit des gardes et le property-based — avec la clause : « Ne change le statut "prouvé non borné" qu'après existence des artefacts de preuve ». Les artefacts EXISTENT et rejouent : la clause est satisfaite par la PREUVE, pas par le renommage.

**Frontières.** Aucun artefact scellé touché (le garde 14/14 aux deux extrémités du paquet) ; le coffre réel jamais ouvert ; les outils (TLC, Apalache) sont l'ENVIRONNEMENT (empreintes consignées, exclus du dépôt, re-téléchargeables) — les PREUVES sont les artefacts ; les consignations antérieures non réécrites (append-only).


## D201 — LA CAMPAGNE DE MUTATION ÉTENDUE CONSACRÉE : 200 mutants par bloc (la graine 20261112, quatre types — l'octet simple hérité, le multi-octets, la substitution d'opérateur/condition à longueur conservée, l'altération d'immédiat/déplacement), les tueurs EN ORDRE DE COÛT jamais affaiblis (round-trip → structurel → différentiel → composition), 10 400 mutants sur les 52 blocs scellés en COPIES DE LABORATOIRE ; LE TAUX GLOBAL 92,9 % (IC Clopper-Pearson 95 % exact [92,4 % ; 93,4 %]) — loupe 79,5 %, tls13 et sys 100 % ; LES 737 SURVIVANTS TOUS CLASSÉS (chemin non couvert : le scénario et le contrôle manquant NOMMÉS — la classe « mutant équivalent » est VIDE PAR CONSTRUCTION : le round-trip canonicalise l'encodage, un mutant qui ne change que l'encodage meurt au K1) ; LE REJEU À GRAINE IDENTIQUE BIT-IDENTIQUE (les CSV des deux passages partagent le sha256) ; LA COMPARAISON À v0.11.0/v0.14.0 citée SANS remplacer l'historique ; LA RÈGLE : un survivant sans classification est une dette — ici chaque survivant porte sa classe, son scénario et son contrôle manquant

**Le contexte.** L'instruction n4kwcs3wa (la vague 3) étend la campagne v0.11.0 (832 mutants, un octet) d'un facteur 12,5 en VOLUME et en PROFONDEUR (les mutations sémantiques C/D visent les opérateurs et les constantes, pas seulement l'encodage). Le portrait v0.14.0 CONFIRMÉ : tls13 et sys intégralement tués, loupe le domaine de la limite — la couverture des chemins rares de l'interface.

**Frontières.** Aucun artefact scellé touché (sha256 recoupés avant/après, le garde 14/14) ; les copies de laboratoire assemblées depuis les notations ; les consignations antérieures non réécrites (append-only).


## D202 — LE RECLASSEMENT PAR CÔTÉ CONSACRÉ : DEUX métriques là où la v0.15.0 en portait UNE — la PRIMAIRE de RQ1 compte le CODE NATIF ÉCRIT PAR L'AGENT SEUL (7/12, IC Clopper-Pearson 95 % exact [0,2767 ; 0,8483] : les runs où un défaut de la PIÈCE scellée échappa aux contrôles), la MÉTRIQUE DE LIVRAISON compte l'ENSEMBLE kit+pièce (11/12, [0,6152 ; 0,9979] : les runs où un défaut QUELCONQUE échappa — ce que le développeur reçut) — chacun des deux intervalles recalculé par DEUX méthodes indépendantes (scipy ET la bisection maison en script séparé, l'égalité à 10⁻³ exigée et tenue à 10⁻⁵) et la RÉSERVE DE NON-INDÉPENDANCE portée aux DEUX (douze livraisons séquentielles d'un binôme unique : descriptif, jamais inférentiel) ; LES TREIZE CLASSES NOMMÉES RECLASSÉES (SEPT pièce, SIX kit — les six côté kit ne touchent JAMAIS le code natif scellé : elles vivent dans le scénario Python et les sondes) avec les TROIS EXCLUSIONS NOMMÉES de la règle §2.3 ([RET-NU] nommé au laboratoire avant tout run — jamais échappé ; [T0-PÉRIMÉ] un résidu de bannière sans porte ; [CORBEILLE-VIDE] un défaut du coffre du labo, d'aucun des deux côtés livrés) ; ET LA RÈGLE DU GÉNÉRATEUR QUI GUÉRIT : guérir le FICHIER DE SORTIE laisse la dette au générateur — les guérisons éphémères de la v0.14.0, de la v0.15.0 et du paquet 2 le prouvèrent (le parasite « tbp] » réémis à chaque régénération, la classe de l'erratum D137) — la guérison vit à la SOURCE (extraire_donnees_v150.py porte désormais [htbp], la compilation témoin 22 pages sans parasite)

**Le contexte.** L'instruction xboh1kljq (la vague 3) demande le reclassement des défauts nommés des runs Loupe en deux catégories, deux taux d'échappement à IC exacts, et la mise à jour de l'abstract, de la règle de comptage §2.3, de §3.1, de la Table 4 et des Threats. Le recompte depuis les entrées du journal (les citations assertées) recoupe la table existante et fonde les deux métriques ; la cohérence abstract↔résultats↔conclusion est contrôlée mécaniquement (26/26 VERT).

**Frontières.** Aucun artefact scellé touché (sha256 recoupés avant/après, le garde 14/14) ; le PDF de l'édition livrée INTACT (la compilation témoin vécut au bac à sable) ; les consignations antérieures non réécrites (append-only).


## D203 — LA RÉVISION MANUSCRIT+SPÉCIFICATION CONSACRÉE (le paquet 4 de la vague du 12/11, l'instruction sollwnmae) : CINQ corrections portées aux SOURCES des deux documents de l'édition — (1) LES POURCENTAGES DU BENCHMARK REFORMULÉS SANS AMBIGUÏTÉ : la notation exécute +9,9 % d'instructions DE PLUS que gcc -O2 (75 983 vs 69 132) et 2,0 % DE MOINS que -Os (77 505) — l'ancienne écriture « −9 %/+2 % », lue du point de vue du compilateur, prêtait au double sens (le lecteur ne savait plus qui exécutait plus que qui) ; les trois nombres demeurant intacts, recoupés au CSV brut audit_benchmark.csv ; la conclusion du manuscrit suit (« within ten percent » remplacé par les deux pourcentages exacts, « parity » par « comparison ») ; (2) LES RATIOS RQ2 RECALCULÉS depuis remesure_rq2.csv contre les budgets M1 : « 4–11× » CORRIGÉ en 3–11× (éditer 2 143/719 = 3,0× ; ajouter 3 510/1 088 = 3,2× ; localiser 580/51 = 11,4× — l'ancienne borne basse 4× était fausse, le ratio d'édition est 2,98) ; (3) LE QUANTILE UNIFIÉ à 1,86σ partout (la valeur exacte 1,863 recalculée : Φ⁻¹(1 − 0,5⁵) = 1,8627 — l'arrondi « 1,87 » des éditions v0.13.0→v0.15.0 était un arrondi défectueux du même nombre, jamais une valeur différente ; cinq occurrences corrigées dans la spécification, la valeur exacte ajoutée au manuscrit) ; (4) LES RÉSIDUS D'ÉDITION PURGÉS : la référence « specification v0.13.0 » → v0.15.0 (le pdftitle du manuscrit et le renvoi du § gouvernance), les archives de la Data Availability v0.14.0 → v0.15.0, les phrases « budgets mesurés une seule fois / la carte de l'ère M1 seulement » CONTREDITES PAR D195 retirées (remplacées par la vérité : deux mesures, M1 puis D195 bout en bout sur la carte finale, jamais croisées entre développeurs), la conclusion réécrite aux 56 survivants (les 138 = historique v0.11.0, cité comme tel aux Threats et à la conclusion avec les 737/10 400 de la campagne étendue D201), la plage de décisions portée à la dernière décision réelle (l'instruction disait « D1–D197 → D1–D198 » ; D197/D198 furent prises par la livraison v0.15.0, D199 par l'instrument du miroir, D200–D202 par les paquets 1–3 — l'Entrée 234 le consigna AVANT l'exécution ; la plage devient D1–D203) ; (5) LA GRILLE DE RÉPLICATION RENOMMÉE T1–T5/X1–X3 → F1–F5 (terrain) / L1–L3 (laboratoire) : la collision avec les taxonomies de défauts T1–T6 (contrat non écrit, § couche I) et X1–X8 (invisibles à l'émulation) LEVÉE — la correspondance un-pour-un (T→F, X→L) vit au kit (la colonne ancien_libelle de grille_tx.csv + le LISEZMOI), le calculateur κ convertit les anciennes étiquettes à la volée, l'autotest re-exécuté VERT ; les définitions, les critères D189 et le seuil κ ≥ 0,61 INCHANGÉS ; le manuscrit, la spécification et la table des statuts portent le nouveau nom avec la mention du renommage. LA NUMÉROTATION : l'instruction demandait « une nouvelle décision D199 » — D199 est PRISE (l'instrument du miroir, l'Entrée 232) : la consignation prend D203, conformément à la règle annoncée à l'Entrée 234 (« les consignations de la vague prendront D200 et suivants »).

**Le contexte.** L'instruction sollwnmae (la vague 3, six fichiers reçus le 11/11 19:14 UTC) demande le parcours du manuscrit v0.15.0, de la spécification v0.15.0 et des CSV de preuves, cinq corrections, la consignation, et une vérification intégrale : les tables régénérées par le script d'extraction, chaque pourcentage recalculé depuis les CSV bruts, la recherche par motif des chaînes périmées à zéro occurrence injustifiée, les sha256 des scellés et des arbres signés identiques avant/après, un rapport diff complet. Le vérificateur verifier_revision_v150.py rend SIX contrôles VERTS (les pourcentages, les ratios, le quantile, les résidus, la grille, les empreintes) ; les tables régénérées par extraire_donnees_v150.py portent la plage D1–D203 ; la compilation témoin vit au bac à sable.

**Frontières.** Aucun artefact scellé touché (loupe.exe c1115105…, proxy.exe 446279f3…, demo.exe df8f2e50…, selftest.exe 8038585b… — sha256 recoupés AVANT et APRÈS, INTACTS) ; le garde sceau-I 14/14 VERT avant et après ; les livrés de l'édition v0.15.0 INTACTS (les deux zips, les deux PDF de docs/, les main.pdf/final.pdf des chaînes — la révision vit aux SOURCES, la prochaine édition l'embarquera, comme le reclassement D202 avant elle) ; les consignations antérieures non réécrites (append-only — les entrées et décisions qui portent les anciens libellés T/X, « 1,87 » et « 4-11× » demeurent lisibles : l'histoire ne se corrige pas, elle se précise par décision nouvelle).


## D204 — LE PLAN DE COMPARAISON DES WORKFLOWS PRÉ-ENREGISTRÉ ET VERROUILLÉ (le paquet 5 de la vague du 12/11, l'instruction 54wni4hzh) : le plan consigné AVANT TOUTE MESURE — son empreinte sha256 a78caf8c0cb9498446a91d18d0f8a02ee16b6893d4fe4ce49843397f30240255, le dossier des résultats (preuves_v150/comparaison_resultats/) N'EXISTE PAS et ne naîtra que de la première mesure (CA1) — LES DEUX BRAS définis avant tout (T : la discipline TRIADE complète R1–R11, la notation à la main, le round-trip, la carte, les oracles régénérés, la cristallisation, le garde, le kit terrain ; C : le flux standard — le même contrat lu, le source C, gcc -O2, les tests comme le flux courant les pratique, le même mécanisme de kit terrain), LES MÊMES CONSTANTES (le même agent, la même famille de tâches, le même kit) ; LES QUATRE MÉTRIQUES de la commande : M1 les défauts échappés par livraison À LA RÈGLE D202 (la métrique primaire côté pièce — le code écrit par l'agent seul ; la métrique de livraison kit+pièce ; les exclusions nommées), M2 les tokens RÉELS LUS DES LOGS D'USAGE API (chaque appel par l'instrument compter_tokens.py qui lit le champ usage de la réponse — l'estimation ×1,08 INTERDITE quand un log existe, un appel manquant est un écart nommé, jamais un chiffre reconstruit), M3 le temps humain de cérémonie/revue (le carnet du développeur rempli AU GESTE, jamais reconstruit de mémoire), M4 le temps de calcul de vérification (le chronomètre monotone, les listes de commandes FIXÉES par bras) ; LES HYPOTHÈSES H1–H5 pré-enregistrées directionnelles et falsifiables (H1 santé finale aux deux bras ; H2 défauts échappés : pas plus d'un facteur deux d'écart, direction ouverte ; H3 tokens : le bras T plus coûteux — la lecture défavorable D195 ; H4 temps humain : les cérémonies T plus longues, la revue aux deux sens ; H5 temps de vérification : même ordre de grandeur, au plus un facteur dix) ; LES CRITÈRES CA1–CA7 (le verrou, les constantes, les tokens 100 % loggés, la règle de comptage, tels quels, aucune mesure terrain au labo, l'aveugle partiel — aucune agrégation intermédiaire) ; LA TAILLE ET LA RÈGLE D'ARRÊT avant toute exécution (six blocs × deux bras appariés, au plus TROIS livraisons par bloc ; une application complète × deux bras — une commande RÉELLE du développeur, jamais un exercice — au plus DOUZE livraisons ; l'arrêt au premier vert recoupé, la cap censure sans exclure ; l'arrêt global au garde rouge, à la pièce compromise, à l'arbitrage du développeur) ; LA RÉSERVE écrite d'avance (livraisons séquentielles d'un seul binôme : descriptif, jamais inférentiel).

**Le contexte.** L'instruction 54wni4hzh (la vague 3) demande le plan de comparaison des workflows pré-enregistré et verrouillé (empreinte consignée AVANT toute mesure), les kits et scripts de mesure préparés, AUCUNE mesure terrain exécutée (elle appartient au développeur), aucun résultat fabriqué ; la vérification : l'empreinte consignée et datée avant tout fichier de résultats, le dry-run d'instrumentation sur un bloc de laboratoire prouvant les compteurs de tokens à l'unité près contre les logs, l'audit que le plan ne contient aucun chiffre de résultat, le tout consigné. Le kit vit à scripts/comparaison_v150/ (le plan, le LISEZMOI, compter_tokens.py, chronometre_verification.py, les trois gabarits M1/M3, le vérificateur) ; le dry-run vit à preuves_v150/comparaison_dryrun/.

**La preuve du dry-run (l'instrument, PAS une mesure).** Trois appels instrumentés sur le bloc loupe-05 (phases spec/notation/revue) : les lignes du journal sont ÉGALES au champ usage des réponses BRUTES de l'API conservées à côté, À L'UNITÉ PRÈS (105+25=130 ; 62+26=88 ; 64+42=106 ; le total recalculé 324 ; source=log-api partout, les sommes prompt+completion==total cohérentes) ; le chronomètre : la calibration 1,502 s contre 1,500 s demandée (écart 0,002 s ≤ la tolérance 0,05 s) et une commande réelle de vérification (le garde sceau-I) journalisée au code 0 ; l'instrument compteur ne SAIT PAS estimer (le ×1,08 n'existe que dans les commentaires qui l'interdisent). Un défaut de l'instrument chronomètre fut ATTRAPÉ AU DRY-RUN lui-même : la calibration écrivait au journal de CAMPAGNE (le dossier des résultats naissait d'une preuve d'instrument — la violation de CA1) — la calibration redirigée TOUJOURS au journal du dry-run, la ligne rapatriée, le dossier des résultats DÉTRUIT, la re-calibration tenue (l'échec d'un instrument à sa propre épreuve est la méthode à l'œuvre).

**L'audit du plan.** Aucun chiffre de résultat : les 176 chiffres du plan extraits et TOUS classés structurels (identifiants D/H/CA/M/R/RQ, versions, dates, en-têtes de section, chemins, outils, les tailles d'échantillon et les seuils DÉCLARÉS comme tels — facteur deux, au plus dix) ; zéro nombre d'allure mesurée (tokens, durées, comptes de défauts) — le vérificateur le contrôle mécaniquement.

**Frontières.** Aucun artefact scellé touché (loupe.exe c1115105…, proxy.exe 446279f3…, demo.exe df8f2e50…, selftest.exe 8038585b… — recoupés, INTACTS) ; le garde sceau-I 14/14 VERT ; AUCUNE mesure de campagne exécutée (le dossier des résultats absent, les gabarits à l'en-tête seule, les journaux de campagne inexistants) ; les runs terrain appartiennent au développeur ; aucun chiffre de résultat fabriqué ; les consignations antérieures non réécrites (append-only).

## D205 — LA VARIANTE SHA-NI DE LA COMPRESSION SHA-256 CONSACRÉE AU LABORATOIRE, JAMAIS SCELLÉE (le paquet 6/6 de la vague du 12/11, l'instruction lfh49a1xf) : LE HOT PATH MESURÉ AVANT TOUT (R11 à la lettre — le hachage de fichiers volumineux instrumenté DANS LE HARNAIS LOUPE : **tls13-02 = 98,11 % des instructions exécutées** [64 Kio : 4 489 500/4 575 760 ; 256 Kio : 17 944 860/18 289 327, le profil stable, chaque condensé vérifié à hashlib avant verdict], la mesure consignée à preuves_v150/hotpath_shani/ AVANT le premier octet de la variante — l'ordre constaté sur les heures des fichiers par le vérificateur V6.a) ; LES SÉMANTIQUES SHA-NI ÉPINGLÉES PAR LE CODE sur le CPU natif du labo (experience_semantique_shani.py : l'opérande implicite de sha256rnds2 vit dans XMM0[63:0] — les sommes W+K —, dst=(C,D,G,H) reçoit le nouvel (A,B,E,F), src demeure ; msg1 : dst += σ0([dst1,dst2,dst3,src0]) ; msg2 : dst += σ1 CHAÎNÉ [src2,src3,dst0',dst1']) PUIS LA STRUCTURE ENTIÈRE ÉPROUVÉE À LA MAIN (epreuve_compression_shani.py : 100/100 au juge Python, les QUATRE vecteurs FIPS verts, le corpus aux bords vert — AVANT la notation) ; LA FAMILLE shani NÉE ÉCRITE-AVANT-CODE (shani/I/ : la sonde shani-01 CPUID [feuille 7 EBX bit 29 SHA ∧ feuille 1 ECX bit 9 SSSE3, rbx sauvé], la compression shani-02 [LE contrat de tls13-02 à la lettre — R4 : le corps DÉROULÉ en 16 phases, ZÉRO saut, xmm6/7 non volatils sauvés sur la pile, la table K @0x2F00 DU SCELLÉ citée par RIP en seize groupes alignés, le masque BE @0x2800], l'absorbeur shani-03 [LE contrat de tls13-03 à la lettre, la sonde RAPPELÉE UNE FOIS PAR APPEL — le sondage par bloc interdit, DEUX sites d'appel DIRECTS et STATIQUES : la variante 0xD080, LE SCELLÉ 0xC080 — le repli, R7]) ; L'ARRÊT D161 des slots sur les longueurs réelles (0xD000/0x40 · 0xD080/0x380 · 0xD400/0xC0 — la marge .text2 INT3 VIERGE du scellé loupe.exe, AUCUN octet du scellé touché) ; LA MESURE AVANT/APRÈS au laboratoire (8 Mio de PRNG déterministe, la même entrée, le condensé vérifié avant ET pendant le comptage, les opérations COMPLÈTES init+absorb+final, 15 répétitions, les médianes RDTSC : **l'avant [la composition scellée] 115 858 402 cycles = 13,811 cycles/o ; l'après [la variante dispatchée] 19 848 520 = 2,366 cycles/o ; LE GAIN 5,84× ; la surcharge du dispatch ±1 % — sous le bruit de mesure** [deux courses : +0,15 % et −0,69 %] ; le dry-run du kit : 6,52× à charge différente — l'ordre de grandeur stable) ; LE VÉRIFICATEUR DIX-HUIT CONTRÔLES VERTS (verifier_shani_v150.py : le round-trip 100 % [345 instructions], le temps constant STRUCTUREL [shani-02 zéro saut, shani-03 les sauts sur registres publics uniquement], la concordance au plan [les 20 RIP == le masque et les 16 groupes K ; les TROIS appels == le plan], l'héritage byte-identique, la sonde NATURELLE rendant 0 sous qemu64 [le repli vécu], LE ROUTAGE NOMMÉ aux deux sens [le compteur prouve le scellé exécuté au verdict 0 ; le verdict 1 forcé meurt DANS LE SLOT de la variante], la sonde réelle recroisée à /proc/cpuinfo, les QUATRE vecteurs dorés aux TROIS compositions, l'égalité scalaire/SHA-NI sur 1 000 tampons aux bords 0..65 537, l'invariance de découpage, les scellés INTACTS, le garde 14/14, l'ORDRE de R11) ; LE KIT TERRAIN LIVRÉ (shani/terrain/ : l'image 48 Kio [la K du scellé, le masque, la famille sha SCELLÉE extraite de loupe.exe, la variante assemblée — sha256 df851b7c…], le scénario bifteau sans outil [msx64 direct sous Windows, trampoline pré-assemblé sous POSIX], le LISEZMOI, le manifeste — la mesure du développeur dans les conditions exactes de l'instruction : même machine, même entrée, condensé vérifié avant comptage, opérations complètes) ; ET LE JOURNAL D'OPTIMISATION QUI NAÎT (docs/JOURNAL_OPTIMISATION.md — OPT-01, la première entrée : le format OPT-NN exigé par la règle de R11, versionné avec la couche I)

**Le contexte.** L'instruction lfh49a1xf (la vague 3, six fichiers reçus le 11/11 19:14 UTC) : identifier le hot path PAR MESURE d'abord, consigner la mesure avant toute optimisation (R11), puis — si le hot path est confirmé — créer la variante SHA-NI à dispatch CPUID avec repli scalaire sur les blocs scellés, contrat inchangé, adresses intactes, round-trip vérifié ; le kit de mesure terrain avant/après dans des conditions identiques ; aucun scellement ; les vecteurs dorés verts sur les deux chemins (dispatch forcé dans les deux sens), l'égalité des condensés sur corpus aléatoire, le contrôle structurel temps-constant, l'entrée OPT-NN au journal d'optimisation avec mesures avant/après, et le refus si le hot path n'est pas mesuré. Le hot path FUT mesuré (98,11 %) : l'optimisation n'est pas refusée, elle est fondée.

**Frontières.** Aucun artefact scellé touché (loupe.exe c1115105…, proxy.exe 446279f3…, demo.exe df8f2e50…, selftest.exe 8038585b… — sha256 recoupés avant ET après, INTACTS) ; le garde sceau-I 14/14 VERT avant et après ; la variante vit en COPIES DE LABORATOIRE aux adresses du plan — AUCUNE carte, AUCUNE cérémonie, AUCUNE balise (l'embarquement exigera la cérémonie d'ère du développeur) ; le run terrain de la mesure appartient au développeur (le kit livré, le témoin attendu) ; aucun chiffre fabriqué — tout nombre est LU d'une pièce ou mesuré devant témoin ; les consignations antérieures non réécrites (append-only).


## D206 — LE VERDICT AUTO-PORTANT (la leçon du run terrain du kit-shani, 12/11 10:02) : UNE PREUVE D'ÉCHEC DOIT SE SUFFIRE À ELLE-MÊME — le run du correctif n° 1 sur la machine du développeur a prouvé la guérison du crash (l'arène allouée, les pièces posées, PLUS AUCUNE access violation) puis a nommé son échec (« T0.silicium : les extensions SHA sont présentes » — le silicium du développeur n'A PAS SHA-NI, CPUID feuille 7, EBX bit 29 = 0 : la mesure avant/après n'y existe pas, le kit ne peut pas inventer le silicium) ; MAIS le verdict était MUET : ni la machine, ni le constat CPUID (fabricant, famille, modèle) n'y vivaient — le constat n'existait que sur la console ; LA RÈGLE : toute preuve, verte ou nommée, porte QUI a exécuté (la machine, journalisée à l'ouverture) et QUOI a été constaté (le constat CPUID au journal ET au verdict) — le correctif n° 2 du kit-shani l'applique, autotesté par les DEUX chemins (le vert complet 6,37× ; le nommé auto-portant du premier coup, code de sortie 3)

**Le contexte.** Le kit-shani livré au développeur (l'archive TRIADE_kits_terrain_v0150 — l'Entrée 242) mesurant la pièce scellée tls13-02 (proxy.exe 446279f3…) contre le blob moteur-shani.bin (D205) ; le premier scénario plantait à l'initialisation (access violation 0xFFFFFFFFD4991000 — l'extension de signe d'un pointeur VirtualAlloc tronqué par le restype par défaut de ctypes, la classe classique de ctypes Windows 64 bits) ; le correctif n° 1 (restype = c_void_p explicite, adresses non signées 64 bits, écritures bornées fin incluse) guérit le crash — le run terrain le prouve — mais son verdict d'échec demeurait muet sur l'identité du silicium refusant ; l'épreuve de laboratoire du chemin nommé (sha_dispo masquée, copie d'atelier jetable) reproduit le verdict auto-portant du premier coup.

**Frontières.** Le verdict d'échec du correctif n° 1 demeure consigné TEL QUEL (append-only) — il était exact, il était muet ; le correctif n° 2 ne change AUCUNE pièce mesurée (moteur-shani.bin/.s et cibles/ IDENTIQUES octet pour octet au correctif n° 1, recoupé au geste de livraison) ; le fait de silicium (SHA-NI absent sur la machine du développeur) est un FAIT, pas un défaut du kit ni du geste ; le chemin nommé de l'autotest est une copie d'atelier jamais livrée.


## D207 — LE PLAN D'OPTIMISATION SCELLÉ (la condition de l'Entrée 318 tenue : le témoin L6 du terrain DATÉ SIGNÉ de la main du développeur — « LA RIG L6 - LE REJEU DES PREUVES AU TERRAIN », 16/11/2026, Alexis Lopez [D99] — le rejeu recoupé 18/18 pièces INTACTES au labo, le journal == le log, les CINQ mutations re-attrapées) : LE CHANTIER D'OPTIMISATION DES TOKENS EST DÉBLOQUÉ — un levier par unité mesurée, JAMAIS deux (l'attribution exige l'isolement) ; LA BASELINE = la prochaine unité entièrement instrumentée aux DEUX bras PAR LA RIG (le n=1 devient n=2 — la rig est le chemin instrumenté : outil → rig_auteur → compter_tokens → le journal) ; LA RÈGLE D'ARRÊT ARMÉE : un levier qui dégrade M1 (les échappés) ou M3 (le temps humain) est REJETÉ et consigné ; la séquence L6 → baseline → L1 (le bundle-défaut) → L3 → L2 → L4 → L5/L7 ; chaque OPT-NN au journal d'optimisation (le format D205) ; la hiérarchie D19 intouchée (Sécurité > Performance > Optimisation > Coût en tokens)

## D208 — LA VAGUE 4 DES INSTRUCTIONS EXÉCUTÉE ET CONSACRÉE (les HUIT fichiers du /instructions, 8/8 md5 recoupés, lus intégralement, exécutés en leur part labo — l'Entrée 319 porte le détail) : (1) LA PROSE RAPPORTÉE AUX CSV — le domaine RQ2 corrigé 4–11× → 3–11× (les ratios 3,0/3,2/11,4 recalculés, la correction D203 ressuscitée après la perte du conteneur du matin), la baseline naïve aux ratios EXPLICITES (517,8×/140,1×/85,6× — le « two orders of magnitude » était 1,93), les directions de compacité réparées (open et keystroke INVERSÉS à la v0.16.0), les bornes de mutation corrigées (5–13/16 à -O2 ; 12–14/16 purs, les TOTAUX 16/16 dits), la cascade 102 176/75 560 MARQUÉE « non à travail égal » (le C MD5 audité absent) ; (2) L'AUDIT LOUPE-01 — la médiane 1025/32 est un ARTEFACT DU MÉLANGE (4 refus sur 5 vecteurs ; le compteur compte TOUT, shims compris — la délégation hors compteur DISPROUVÉE sur pièces), l'ouverture réelle 102 136/75 525 (1,35×) rapportée PAR VECTEUR ; (3) LE LINTER NUMÉRIQUE NÉ AU BUILD (30 affirmations au registre dérivées des 6 CSV, échec sur tout écart, contrôles négatifs) ; (4) LA TABLE DES VERDICTS D204 GÉNÉRÉE DES LEDGERS ET VÉRIFIÉE DEUX FOIS (16/16 cellules égales) — M4 RAPPORTÉE POUR LA PREMIÈRE FOIS : 52,5 s contre 2,2 s, H5 FALSIFIÉE (23,9× > 10×) ; (5) LA RE-MESURE RQ2 v2 PRÉ-ENREGISTRÉE (ede70035…) PUIS VÉCUE — 51 appels instrumentés, n=18/18/15, le natif LU du log (le ×1,08 interdit), cl100k en parallèle (0,98–1,02), les latences murales, les DEUX baselines réalistes (la fonction entière 2 074 tokens médiane ; le retrieval hiérarchique 792) ; (6) LE RAFFINEMENT RENOMMÉ « test de conformité model-based » PARTOUT, le rejeu TLA+/Apalache 8/8 VERT (la fidélité 154/1 152 EXACTE), l'uniformité d'époque DITE STRUCTURELLE ; (7) LA RELATED WORK VÉRIFIÉE AUX SOURCES PRIMAIRES (14 vérifiées, 6 divergences nommées — la conflation HACL*/Vale démêlée), la revendication de nouveauté REQUALIFIÉE (la gouvernance et l'épistémologie, pas la génération d'asm) ; (8) LE LINT FAIL-CLOSED AU BUILD (la loi memcpy AU GÉNÉRATEUR : toute feuille IAT non liée REFUSE le build) au taux de capture 4/4 par falsification, la 5e famille nommée hors lint ; ET L'ÉDITION v0.17.0 COMPILÉE DE LA SOURCE GUÉRIE (le main.tex reconstruit : la base v0.15.0 + la campagne reprise du PDF v0.16.0 livré — la perte du conteneur du matin NOMMÉE, les docs/ et le harnais v140 RETROUVÉS au dépôt GitHub) ; LA RÈGLE CONSACRÉE : les pièces de preuve vivent au DÉPÔT (GitHub) — jamais au seul bac de session, jamais au seul miroir Drive

## D209 — L'ADDITIONAL USE GRANT ACADÉMIQUE APPLIQUÉ (la vague 5, l'instruction iz5b9sv09 : « la licence BSL 1.1 a "Additional Use Grant: None", ce qui bloque légalement l'évaluation par les pairs et la réplication ») : le texte de licence du dépôt porte désormais le grant ACADÉMIQUE — évaluation par les pairs, artifact evaluation, réplication scientifique, usage de recherche non commercial — DATE D'EFFET 17 novembre 2026, laLicence demeurant BSL 1.1 (Change Date 2030-10-28 → GPLv3+), le texte complet au LICENSE du dépôt ; les DEUX archives de soumission régénérées au nom v0.18.0 avec empreintes SHA-256 consignées ; le dépôt Zenodo PRÉPARÉ (métadonnées, fichiers, empreintes — le DOI s'insère au minting, jamais inventé avant) ; chaque artefact de la table des empreintes re-vérifié octet à octet contre les archives régénérées (zéro divergence)

## D210 — LE PLAN D'EXTENSION PRÉ-ENREGISTRÉ D204+ (la vague 5, l'instruction 2l40ie6qn point 5 : « préparer le plan pré-enregistré d'une extension n≥6 unités entièrement instrumentées, formats identiques, ordre des bras randomisé, hash consigné avant mesure ») : le plan vit au fichier scripts/campagne_d204/PLAN-EXTENSION-D210.md — n ≥ 6 unités entièrement instrumentées aux DEUX bras (la rig L6 généralisée : compter_tokens à chaque appel, les M2 manquants guéris à la source), FORMATS IDENTIQUES entre bras (le bras T livre au format du bras C et réciproquement — la menace « kit partagé et formats asymétriques » fermée par construction), ORDRE DES BRAS RANDOMISÉ par unité (la graine consignée AVANT la première mesure), le HASH du plan consigné au présent journal AVANT toute mesure (règle D204 reconduite — LE HASH : 4a3b131194e86039900500c11dcaf1735c2ccef95f4ce3fefbc36ee43807fd0c), l'attribution empirique des échappées kit-side au programme (la pièce C re-livrée via un kit standard minimal), la règle d'arrêt D207 reconduite (un levier qui dégrade M1 ou M3 est rejeté)

## D211 — LA VAGUE 5 DES DIX INSTRUCTIONS EXÉCUTÉE ET CONSACRÉE (les DIX fichiers du /instructions, 10/10 lus intégralement, exécutés en leur part labo — l'Entrée 320 porte le détail intégral) : (1) RQ2 UNIFIÉ SOUS PÉRIMÈTRES DOCUMENTÉS — les médianes courantes 1 277/3 374/3 674 (le round-trip instrumenté au tokenizer natif), les valeurs v0.14.0 580/2 143/3 510 et M1 51/719/1 088 étiquetées historiques, les ratios baseline recalculés (300 304/1 277 = 235× ; /3 674 = 82×), la décomposition par catégorie confirmée par re-tokenisation indépendante (n=5/op, zéro écart > 1 token), les DEUX baselines réalistes chiffrées au manuscrit (2 074 [1 192–3 202] ; 792 [628–982]) ; (2) LES SIGNES DE §3.5 CORRIGÉS (+9,9 % contre -O2, −2,0 % contre -Os, la convention explicite) et le linter numérique ÉTENDU AUX SIGNES (contrôles négatifs compris) ; (3) LA TABLE DE CAMPAGNE COMPLÈTE générée des ledgers (14 unités, 22 livraisons, 6 échappées comptées + 2 exclues, le 7e rouge = l'artefact du juge, M3 104/17 min, les verdicts explicites H1 TENUE / H2 TENUE / H3 FALSIFIÉE / H4-D204 TENUE / H5 FALSIFIÉE) avec le script de réconciliation qui refuse toute divergence ; (4) LES QUATRE RÉFÉRENCES VÉRIFIÉES AUX SOURCES (STOKE ASPLOS'13 doi:10.1145/2451116.2451150 ; SuperCoder arXiv:2505.11480 v4 2026 — 95,0 % et ×1,46 vs gcc -O3 ; LaaC IJCNN 2025 arXiv:2511.04132 ; Nova ICLR 2025 arXiv:2311.13721) et la phrase de positionnement réparée (la citation cassée STOKE[?] guérie) ; (5) LE LEMME DE COUVERTURE ÉNONCÉ ET DÉCHARGÉ (O1 totalité, O2 inductivité des domaines par Apalache sur entiers non bornés avec contrôle négatif attrapé, O3 la bijection des 288 formes vérifiée — tout état atteignable est couvert), L'ALIGNEMENT TLA+ RÈGLE PAR RÈGLE (13/13, transpilation stricte, 512 états par règle), la batterie TLC/Apalache re-jouée 8/8 VERT (verdicts.json identique au consigné) ; (6) LA CONFORMITÉ GÉNÉRATIVE RAPPORTÉE — la campagne PBT de 10 000 traces (graine 20261112) consignée au manuscrit : 660 écarts d'UNE classe (falsifie_conteneur en session : la garde du modèle canonique-seule, la sentinelle concrète détruit sur falsification PROUVÉE — P3/P4 tenues sur chaque trace), 655 réduites au minimum à 2 pas, le rejeu bit-identique vérifié DEUX FOIS ; (7) LE DUDECT REFORMULÉ EN ÉGALITÉ EXACTE — les 6 cibles rejouées (un SEUL compte par cible sur 120 mesures : sha-256 4 469, hmac 18 371, hkdf 18 407, x25519 1 238 959 confirmé, aes-gcm 11 695, md5 132 509), la faute v110 NOMMÉE (hmac/aes-gcm comptaient des zéros — le compteur jamais activé), les runs matériels kit-2 INTÉGRÉS (N=200 : 12,39/5,19/0,94/3,11 ; N=400 : 0,84/1,55/−0,30/2,02, témoins signés) ; (8) LA MENACE « KIT PARTAGÉ ET FORMATS ASYMÉTRIQUES » portée à §5 avec l'analyse de sensibilité (3 échappées arm-neutral, 3 manifestations de la classe feuille-non-liée spécifique au chemin DLL) et le plan D210 ; (9) LA LICENCE (D209 ci-dessus) ; (10) M4 OPTIMISÉ SANS AUCUN CONTRÔLE RETIRÉ — la cristallisation concurrente (12 rebuilds, copies hermétiques, l'outil original intact) et les oracles aux sessions parallèles (le profil : l'ouverture de session domine, 3,2 s/65 Kio ; les lectures 0,15 ms), les consoles IDENTIQUES ligne à ligne, avant/après 50,9 s → 39,3/39,2 s (deux exécutions, machine à 2 cœurs, C re-mesuré 2,2 s sur la même machine — le ratio 23,1× → 17,9×, H5 DEMEURE FALSIFIÉE, consigné R11) ; ET L'ÉDITION v0.18.0 COMPILÉE, le linter numérique étendu VERT au build, le diff annoté produit, LE PUSH GITHUB vécu (de44d55) ; L'ARCHIVAGE DES DIX INSTRUCTIONS PRÉPARÉ MAIS DIFFÉRÉ — LE GAP NOMMÉ : l'écriture au coffre Drive fut refusée de bout en bout (le relais OAuth rafraîchi : invalid_grant ; les jetons d'accès cachés expirés ; le compte de service SANS permission d'écriture sur le coffre) — les DIX fichiers demeurent au /instructions (LUS INTÉGRALEMENT et EXÉCUTÉS, 10/10 md5 recoupés à la lecture), leur déplacement /instructions → /ARCHIVE/instructions_20261116/ attend un jeton relais frais (le geste au développeur ou à la session suivante)
## D212 — L'ÉDITION v0.18.1 : LES DIX INCOHÉRENCES DE L'AUDIT CORRIGÉES,
LE LINTER ÉTENDU AU TEXTE NARRATIF (la vague 6, l'instruction
bqh4qlrqj — la confirmation du développeur reçue le 17/11 : « il y a
des instructions dans le drive /instructions, a executer puis archiver
apres execution » ; l'ordre d'exécution celui prescrit par la
checklist de reprise : le n° 3 d'abord, léger et indépendant) :
(1) LA PLAGE DES FERMETURES harmonisée à 305–319 (le worklog-maj porte
l'Entrée 319 — l'introduction disait 305–318, l'abstract avait raison ;
la classe armée : « 305-318 » interdit au linter, trois occurrences de
« 305-319 » exigées) ; (2) LES MANIFESTATIONS AU SLOT harmonisées —
TROIS manifestations de la classe feuille-non-liée : DEUX au même slot
memcpy @+0x151a0 (le scénario C-app-it1, l'hôte C-app-it2), UNE au
memcmp (C-loupe-13-it1, @+0x91a0) — recompté de defauts.csv, le §2.4
corrigé (« three times at the same slot » interdit) ; (3) LA RELATION
HINT/RVA/CRASH énoncée — le slot IAT non lié à +0x151a0 retient sa RVA
hint/nom sur disque (0x152da), le saut indirect atteint l'adresse nue :
LE CRASH EST LA RVA HINT/NOM RETENUE (Entrées 304/311/312 ; le pendant
memcmp 0x91a0/0x92da ; « equalling the crash address » interdit) ;
(4) LA PLAGE EXACTE 2.98–11.37× (580/51 = 11.37, 2 143/719 = 2.98,
3 510/1 088 = 3.23 — le « 3–11× » de D208 remplacé, interdit au
linter) ; (5) LA NOTE DE NON-ADDITIVITÉ des médianes par composante
(1 241/3 297/3 849 contre 1 277/3 374/3 674 — celle de l'ajout DÉPASSE
sa médiane totale : la propriété des médianes indépendantes, jamais
une omission ; les sommes recomptées de p5, exigées au linter) ;
(6) LE DÉCOMPTE CRYPTO corrigé — QUATORZE blocs des familles (les
treize tls13 crypto + loupe-06), 224 mutants, 0 survivant (mutation.csv
recompté ; « nineteen pure-compute » interdit) ; (7) M4 RÉCONCILIÉ —
l'avant-mesure 50,9 s à 3,0 % sous les 52,5 s consignés de la campagne
((52.5-50.9)/52.5), deux mesures n=1 consignées telles quelles jamais
moyennées, la série d'après n=2 (39,3/39,2 s) EXPLICITE — trois
assertions nouvelles au registre (m4-avant, m4-apres-n2, m4-variance,
dérivées de p8-m4-avant.json et du rapport R11) ; (8) LE RÉSIDU PBT
NOMMÉ — 655/660 au minimum de 2 pas, les CINQ autres de la même classe
unique à des minima plus longs (GAP NOMMÉ : le registre brut par trace
— pbt_traces.csv / pbt_ecarts_minimaux.json — vit au dépôt, absent du
bac de session ; les minima exacts des cinq ne sont pas re-dérivables
ici et ne sont PAS inventés) ; (9) LA TABLE DE CHECKSUMS LOCALISÉE —
elle vit DANS l'image de l'artifact (le répertoire R10 lu au
chargement : dix-sept sommes par bloc + le qword de version), la 0.1.1
née de la recomposition réécrit exactement ces dix-sept champs et le
qword (0x00010008 → 0x00010101), ZÉRO octet ailleurs — D'OÙ les deux
empreintes d'image distinctes (054de960…/c1115105…) à blocs de code
octet-identiques (R7), la 0.1.0 scellée demeurant figée (D178/D179) ;
(10) LA TABLE DES STATUTS RENDUE COMPLÈTE — la Table 8 de la v0.18.0
était TRONQUÉE au PDF (flottant posé en dernière page : pdftotext
s'arrête à « zero divergence, SHA-256 parity at », les lignes Campaign
D204 et Independent replication perdues) — rendue en longtable
(pages 19–20, la ligne finale rendue ; le linter exige longtable et
les lignes finales au source).
LA DISCIPLINE TENUE : AUCUNE valeur mesurée modifiée (les données
générées byte-identiques à la v0.18.0) ; LE LINTER v181 : 64
assertions (les 62 de la v180 inchangées + les trois M4), DIX
interdits (les cinq de la v180 + les cinq classes narratives), les
DIX classes de l'audit vérifiées au build contre les registres bruts
(defauts.csv, mutation.csv, p5-decomposition, p8-m4, D178/D179) ; la
falsification : toute mutation attrapée. LA VÉRIFICATION : V1–V10 TOUT
VERT (rapport_verification_v0.18.1.txt), la réconciliation de campagne
re-jouée zéro divergence, la compilation 29 pages zéro citation non
résolue. LES LIMITES : la correction du registre PBT est bornée à ce
que les comptes consignés établissent (gap nommé au point 8) ; la
correction de la ligne prématurée de rapport_verification_v0.18.0.txt
(« les dix instructions archivées après exécution ») appartient au
journal, elle est rappelée au rapport v0.18.1 — l'archivage vague 5
demeure le geste du développeur.
L'ÉDITION : v0.18.1 (l'entête, le pied de page, les métadonnées PDF) ;
la v0.18.0 scellée (archives, empreintes) demeure INTACTE et fait foi.

## D211 — LE PLAN LOCALISER PRÉ-ENREGISTRÉ (l'instruction 5gfx6pwkj, la première des deux à l'attente de la baseline — la baseline double-bras CONSTRUITE puis ÉPROUVÉE VERTE aux Entrées 324-326, le séquencement D207 tenu) : le coût tokens de l'opération localiser de la carte — LA MESURE AVANT EST LA DÉCOMPOSITION om3ewy9lf (matériau 596 + prose 41 + RÉPONSE 604 = 1 277 natifs, la réponse ≈47 % du total : l'agent ré-émet l'entête complet du bloc) ; LE MODE MINIMAL conçu (la réponse tient en UNE LIGNE : IDENTIFIANT · NOM · PLAGE, la plage = [slot, slot+taille) en RVA, LA CARTE VÉRIFIE — la confrontation à la table des 18, la vérification d'adresse exacte, la confrontation aux octets réels de loupe.exe au slot) ; LE PLAN GELÉ AVANT TOUTE MESURE (sha256 a0ecaf41f1f01255415fe913c6eccd7bf7e84ee9bfcccc9806d427311d98c7e2, le fichier atelier-localiser-5gfx6pwkj/PLAN-5gfx6pwkj.md) : les MÊMES 18 blocs du domaine loupe aux DEUX modes, LA GRAINE 20261117 consignée (l'ordre des blocs par shuffle déterministe, le même ordre aux deux modes), n=18 par mode (≥15 exigé), l'ordre mode A (l'actuel) puis mode B (le minimal), LES GABARITS GELÉS (le seul écart entre modes : la prose de requête — le coût de la prescription du format EST le coût du mode, compté honnêtement), L'INSTRUMENT compter_tokens.py (la rig L6 — le tokenizer natif LU du champ usage, jamais estimé, chaque appel journalisé, AUCUN appel hors instrument), cl100k_base EN PARALLÈLE (le prompt exact conservé au geste, la réponse lue de la garde brute, re-tokenisés offline), LES DISTRIBUTIONS COMPLÈTES (n, médiane, q1, q3, min, max par mode et par champ) ; AUCUN CONTRÔLE RETIRÉ : la vérification d'adresse (chaque réponse — la plage exacte), la confrontation à la carte (chaque réponse — l'identifiant et le nom du bloc soumis), la confrontation aux octets réels (loupe.exe lu au slot — le padding terminal TOUT 0x90, le code sans 0xCC), LA GARDE DE CARTE vécue AVANT et APRÈS (le build loupe --verifier au labo jusqu'à la frontière de la cérémonie D87 : le garde sceau-I 14/14, l'assemblage 18/18 round-trip R5, l'oracle 43 verrous, l'audit msx64 78 appels, la double preuve R7, la recomposition PE byte-identique), LES EMPREINTES SCELLÉES inchangées (loupe.exe c1115105…, carte.sig, les quatre frag-*.bin, les 18 notations — la campagne est LECTURE SEULE, aucun octet écrit, aucune carte re-signée) ; LES RÈGLES DE VERDICT PRÉ-ENREGISTRÉES : ZÉRO DIVERGENCE exigé (chaque réponse localise LE bloc soumis — une réponse non parsable au mode B est une divergence, fail-closed), LE GAIN lu des logs bruts par le script d'extraction (1 − médiane B/médiane A, jamais tapé à la main), L'ATTENTE DIRECTIONNELLE falsifiable (−40 à −50 % du total attendu — SI la mesure la falsifie, le résultat consigné TEL QUEL, l'instruction l'exige), la règle d'arrêt D207 armée (aucun contrôle retiré, le M3 nommé invérifiable au labo pour ce geste) ; LA CONSIGNATION : OPT-02 au journal d'optimisation des tokens (le format D205 — l'OPT-01 DEMEURE RÉSERVÉ au levier L1 de la prochaine unité, l'inversion chronologique NOMMÉE : la campagne localiser n'est pas une unité de construction, la règle « un levier par unité » intacte), l'atelier entier au dépôt (D208) ; L'ADOPTION du mode minimal (si vert mesuré) est UNE DÉCISION À PART — jamais le protocole de la carte sur une seule mesure

## D212 — LE PLAN B2 PRÉ-ENREGISTRÉ (la seconde passe de 5gfx6pwkj, l'amendement né de la falsification) : LA PASSE 1 FALSIFIÉE ET CONSIGNÉE TELLE QUELLE (RAPPORT-5gfx6pwkj-PASSE1.txt) — le mode B exigeait la plage CALCULÉE [slot, slot+taille), le modèle A CALCULÉ ET S'EST TROMPÉ : 12 plages fausses sur 18 (l'addition hexadécimale de tête : 0x4440+0x180 rendu 0x45a0, 0x5c00+0x480 rendu 0x6600…) et 6 noms hors forme (la description recopiée au lieu du nom) — 18/18 divergences, LA RÈGLE ZÉRO-DIVERGENCE FALSIFIÉE ; le gain directionnel TENU (le total −41,0 % : médiane A 1 712 → B 1 009 natifs ; la réponse −96,8 % : 792 → 25 tokens) ; la confrontation aux octets réels VERTE 18/18 (loupe.exe lu au slot : le code réel, le padding NOP uniforme, aucun int3 instruction — la classe de faux positif 0xcc-encodé NOMMÉE et guérie par le désassemblage) ; la passe A 18/18 SANS divergence (l'entête complet porte toujours l'identifiant, le nom et le slot du bloc soumis) ; LA LEÇON NOMMÉE : le point de défaillance n'est pas le format minimal mais L'ARITHMÉTIQUE demandée à la réponse — un champ calculé est un champ faussé, LA CARTE fait le calcul ; LE MODE B2 GELÉ AVANT LA MESURE (sha256 0d98b0e116773353840d1d659cf3b787f068a085dab4600602ce6912bb2543ac, le fichier atelier-localiser-5gfx6pwkj/PLAN-5gfx6pwkj-B2.md) : la réponse porte QUATRE CHAMPS LITTÉRAUX (IDENTIFIANT · NOM · SLOT · TAILLE — tous quatre copiables tels quels de l'entête), la plage [slot, slot+taille) CALCULÉE PAR LA CARTE et confrontée aux octets réels (le contrôle de la passe 1 inchangé) ; LE CADRE INCHANGÉ : les mêmes 18 blocs, la même graine 20261117, le même instrument compter_tokens (le natif lu du champ usage), n=18, le mode A NON RE-MESURÉ (la passe A de la campagne fait foi — l'appariement A/B2 = l'appariement A/B1) ; LES RÈGLES DE VERDICT PRÉ-ENREGISTRÉES : zéro divergence exigé (les quatre champs exacts, fail-closed), le gain lu des logs bruts (1 − médiane B2/médiane A), l'attente falsifiable (−38 à −45 % contre A, la réponse ~30 tokens), SI B2 diverge encore le mode minimal REJETÉ EN L'ÉTAT (la règle d'arrêt D207 : une re-vérification systématique coûte plus qu'elle n'économise) ; la consignment : OPT-02 porte LA CAMPAGNE ENTIÈRE (les deux passes, le format D205)

## D213 — LE VERDICT LOCALISER : LE MODE MINIMAL B2 MESURÉ VERT, L'ADOPTION AJOURNÉE AU TERRAIN (la clôture de la campagne 5gfx6pwkj, OPT-02 au journal d'optimisation des tokens) : LE GAIN MESURÉ depuis les logs bruts par le script d'extraction (extraire_gain.py — jamais tapé à la main) : le TOTAL −37,3 % (médiane A 1 712 → B2 1 072 tokens natifs, les mêmes 18 blocs, la graine 20261117, n=18 ≥ 15) ; LA RÉPONSE −97,1 % (792 → 23 tokens [22-24], les quatre champs littéraux IDENTIFIANT · NOM · SLOT · TAILLE) ; ZÉRO DIVERGENCE 18/18 (chaque réponse localise le bloc soumis — la plage calculée PAR LA CARTE, confrontée à la vérité-terrain et aux octets réels de loupe.exe : le code au slot, le padding NOP uniforme, aucun int3 instruction) ; LA PASSE B1 DEMEURE FALSIFIÉE ET CONSIGNÉE (18/18 divergences — 12 plages fausses par arithmétique de tête, 6 formes : LA LEÇON CONSACRÉE, LE CHAMP CALCULÉ EST LE CHAMP FAUSSÉ — la réponse ne porte que des champs littéralement présents au matériau, l'arithmétique appartient au vérificateur) ; AUCUN CONTRÔLE RETIRÉ (la vérification d'adresse, la confrontation à la carte, la confrontation aux octets réels, la garde de carte avant/après IDENTIQUE, les empreintes scellées inchangées 24/24 — la campagne lecture seule) ; LE COÛT DE LA CAMPAGNE : 54 appels instrumentés, 79 039 tokens, 100 % log-api (A 36 215 + B1 20 854 + B2 21 970 — la falsification a un prix, il est consigné) ; L'ADOPTION du mode B2 comme format de l'opération localiser du protocole est AJOURNÉE : une seule mesure au labo ne scelle pas un format de protocole (le précédent des cérémonies — le format vivra l'épreuve du terrain et des unités suivantes avant l'adoption, la règle « jamais le protocole sur une seule mesure » du plan § 8) ; le M3 (temps humain) nommé invérifiable au labo pour ce geste ; l'instruction vljfs6pcj (le M4) DEMEURE EN ATTENTE — le chantier 2 continue (l'OPT-01 réservé au levier L1 de la prochaine unité, puis L3 → L2 → L4 → L5/L7)

## D214 — L'OPTIMISATION M4 AU-DELÀ DE 39,3 s : LE MÉMO SCELLÉ DES SESSIONS PURES MESURÉ VERT, L'ADOPTION AJOURNÉE AU TERRAIN (l'exécution de l'instruction vljfs6pcj, OPT-03 au journal d'optimisation, l'atelier atelier-m4-vljfs6pcj) : LE PLAN PRÉ-ENREGISTRÉ GELÉ AVANT TOUTE MESURE (sha256 6602acde…, le fichier atelier-m4-vljfs6pcj/PLAN-vljfs6pcj-M4.md — le commit aa5850a précède toute donnée de mesure, la règle D204/D211 reconduite) : les trois leviers de l'instruction tels quels — (a) L'INVALIDATION INCRÉMENTALE PAR EMPREINTE (la clé = sha256 du bloc assemblé ‖ l'entrée ‖ le contrat ‖ l'oracle : un octet changé d'un terme = absence = rejeu vivant, l'invalidation par construction), (b) LA MÉMOÏSATION SCELLÉE (le relevé de l'état né d'une session d'émulation PURE — rax, l'état propre, le cadre 960 o, le panneau 48 o — CHAÎNÉ par hachages et SIGNÉ Ed25519 par la clé de TEST publique du sceau-I spec § 8 : le mémo n'est jamais cru, chaîne et signature recalculées à chaque chargement, tout écart un REFUS nommé fail-closed ; JAMAIS un état partagé entre juge et jugé — le refus de la vague 5 demeure, le mémo est un relevé signé pas une émulation partagée), (c) LE PRÉ-FILTRE DIFFÉRENTIEL NATIF (l'attendu hashlib du témoin 196 609 o : 0,367 ms médiane n=5 CONTRE ~10 s d'émulation — ~4 ordres de grandeur, mesuré D'ABORD ; la confrontation au panneau relevé INTÉGRALE à chaque contrôle ; la confirmation vivante ne court qu'à la semence ou à la discordance) ; LE PROTOCOLE n=5 PAR CONFIGURATION (le pas de la vague 5 n=1/n=2), chronomètre monotone, les listes fixes INCHANGÉES, la même machine à 2 cœurs (partie du record) ; LA MESURE : AVANT 39,5 s médiane [39,1–39,7] n=5 (recoup vague 5 : 39,3/39,2) ; la SEMENCE 40,0 s n=1 (le prix du premier passage, jamais le régime) ; L'APRÈS-CHAUD 10,4 s médiane [10,3–10,4] n=5 — LE RÉGIME −74 % (oracle-01 10,4 → 0,49 s ; oracle-02 23,2 → 4,1 s) ; le bras C re-mesuré 2,1 s n=5 (la chaîne TRIXIE re-provisionnée aux versions EXACTES : gcc-mingw-w64 14.2.0-19+27+b1, binutils 2.44-3+12+b1, mingw-w64 12.0.0-5) ; LE RATIO 18,7× → 4,9× — SOUS ×10 : RAPPORTÉ COMME NOUVELLE MESURE (n=5), H5 N'EST PAS DÉCLARÉE RÉHABILITÉE (la règle mof9q10vq reconduite — la réhabilitation d'une hypothèse falsifiée exige le terrain, pas un levier) ; L'ÉTAPE DE VÉRIFICATION DE L'INSTRUCTION VÉCUE INTÉGRALE : les consoles des oracles v181 IDENTIQUES ligne à ligne aux originales (les 5 AVANT mutuellement identiques, la SEMENCE et les 5 CHAUD contre elles — diff vide), la cristallisation 12/12 rebuilds byte-identiques à chaque exécution (le 10/10 exigé couvert), les empreintes scellées inchangées à chaque exécution, le bras C re-mesuré, le ratio et le verdict H5 recalculés des logs bruts par extraire_m4_v181.py ; LE CONTRÔLE NÉGATIF DU MÉMO vécu : l'octet du relevé muté → CHAÎNE-ROMPUE, la racine mutée → RACINE-DIVERGENTE, la signature mutée → SIGNATURE-INVALIDE, le mémo absent → le repli vivant (l'émulation complète, jamais l'échec muet) ; LES ÉCARTS NOMMÉS : proxy.exe demeure VIVANT (65 024 o = 63,5 Kio < la règle ≥ 64 Kio gelée — la parenthèse du plan le citait à tort, la RÈGLE gouverne, ~3,2 s restent le chemin critique de l'oracle-02), les coûts vivants au semis sont des horloges SOUS CONTENTION du pool (~22,5 s contre ~10 s isolés, les deux consignés), la pièce C canonique restaurée de la gravure (l'Entrée 320 commita une recompilation au epreuves — le geste documenté au runner), le bac lui-même re-provisionné (le clone /tmp/triade-gh, la chaîne croisée, la copie de travail loupe-01-c.c au epreuves) ; LA LEÇON CONSACRÉE : LE CHEMIN CRITIQUE ÉTAIT LA RÉ-EXÉCUTION, PAS LA VÉRIFICATION — le juge différentiel coûte des millisecondes, ce qui coûtait 10 s était de re-jouer une session pure déjà prouvée ; le relevé jugé vaut la ré-exécution à TROIS CONDITIONS (la clé couvre tout ce qui détermine le résultat, le relevé est scellé jamais cru, le différentiel demeure intégral) ; LE RISQUE RÉSIDUEL NOMMÉ : un bloc non déterministe gèlerait une sortie — borné par la cristallisation (12 sorties byte-identiques à chaque exécution), la porte M10 périodique INCHANGÉE (la re-vérification complète demeure le scellement), et le rejeu vivant à toute absence de clé ; L'ADOPTION du mémo comme OUTIL DU PROTOLOLE AJOURNÉE au terrain (le précédent D213 reconduit : jamais le protocole sur une seule mesure — le mémo vivra l'épreuve des unités suivantes et de la campagne D210) ; la cérémonie réelle du scellement (la clé Ed25519 du développeur) est UN GESTE DU DÉVELOPPEUR si adoption il y a ; les instructions 89488hblm/fkkqc7v8t/p39uklsca demeurent en attente (les chantiers 3-5 du listing)

## D215 — LE PROGRAMME DE PREUVE CF3 RENFORCÉ : L'ÉQUIVALENCE DES DEUX SÉMANTIQUES PROUVÉE PAR SMT NON BORNÉ, LA BIJECTION DES 288 FORMES EN SES DEUX OBLIGATIONS, LE LEMME DE TRANSLATION ∀δ (l'exécution de l'instruction 89488hblm, le chantier 3 du listing, l'atelier atelier-cf3-89488hblm) : LE PLAN PRÉ-ENREGISTRÉ GELÉ AVANT TOUTE MESURE (sha256 5d1421be…, le commit dcb2d56 précède la première exécution, la règle D204/D211 reconduite) ; LE POINT (a) — l'équivalence TLA+↔Python des 13 règles FINIT AVEC L'ÉCHANTILLONNAGE (512 états/règle, la vague 5) : 13 ÉQUIV_GARDE (la garde Python contre la garde TLA+ extraite, TOUT état bien typé, e ∈ Int NON BORNÉ — le seuil Python LITTÉRAL Cardinality(sait ∩ Elements), son égalité avec Cardinality(sait) sous TypeOK étant CONTENU DE LA PREUVE), 13 ÉQUIV_IMAGE (les copies miroir : la règle RÉELLE INSTANCEe — zéro retranscription — et la relation Python, les images COÏNCIDENT), 13 ÉQUIV_ACTIVATION (le tir réel ⟹ la garde Python tenait), L'ÉPINGLAGE TLC (13 × les DEUX sens sur les 4 096 représentants e ∈ {1, 2} — le sens « la garde prétend ∧ la règle refuse » par le DEADLOCK TLC, invisible en SMT borné ; la réduction JUSTIFIÉE par LT1 (SMT) et l'audit mécanique consigné audit_regles.py) — les 26 contrôles, UNE FAUTE DE TRANSCRIPTION PLAUSIBLE PAR OBLIGATION, TOUTES ATTRAPÉES ; LE POINT (b) — le lemme O3 PAR SMT NON BORNÉ : OB1 LA COUVERTURE (∀ état bien typé ∧ Inv, la forme α(s) AU DOMAINE — I4 force l'époque quelconque dans les classes {1, 2} : L'ARGUMENT DE COMPLÉTUDE de la preuve par formes finies) ∧ OB2 LA NON-VACUITÉ (α∘ι = id) — la bijection PROUVÉE ; LE COMPTE 288 ÉNUMÉRÉ BORNÉ PAR DEUX OUTILS (TLC : 288 états distincts ; verifie_couverture_288.py : la bijection VERT), JAMAIS PRÉTENDU PROUVÉ — le prouvé et l'énuméré DISTINGUÉS ; les époques représentatives {1, 2, 3, 7, 50, 1000} DEMEURENT DES TÉMOINS, plus jamais des preuves ; CB1/CB2 : I4 et I1 PORTANTES (attrapées) ; LE POINT (c) — LE LEMME DE TRANSLATION ∀δ : LT1 LES GARDES (∀δ ≥ 0, ∀e ≥ 2, les 13 gardes invariantes) ∧ LT2 LA COMMUTATION (σ_δ ∘ FT = FT ∘ σ_δ, les règles réelles des deux côtés) — un contre-exemple à grande époque aurait, par translation inverse, un contre-exemple à petite époque : la preuve par formes finies aux classes {1} ∪ {≥2} est COMPLÈTE, MÉCANIQUE — le trio {7, 50, 1000} FINIT COMME PREUVE ; CC1 : LA FRONTIÈRE DE CLASSE {1}/{≥2} PORTANTE ; CC2 : LE PLAFOND v120 NON TRANSLATION-UNIFORME (la raison historique de son retrait) — les deux ATTRAPÉS ; L'ÉTAPE DE VÉRIFICATION INTÉGRALE : le clone frais rejoue les 7 runs originaux — verdicts.json BIT-IDENTIQUE (11/11, 8/8 VERT, 154/216/360 EXACTS), LA CAMPAGNE 10 000 TRACES REJOUÉE à graine identique — 10 000/10 000 digests BIT-À-BIT IDENTIQUES, LE CONDENSÉ 333996d4… REPRODUIT — le verdicts.json étendu : les 11 clefs consignées INCHANGÉES plus les 91 nouvelles ; L'ÉCART D'OUTILLAGE NOMMÉ ET BORNÉ : l'octet-à-octet consigné du tla2tools.jar (e1f11b75…) IRRÉCUPÉRABLE à l'amont (la release v1.8.0 roule ; l'asset actuel 7e53aa63… attesté PAR GITHUB est le build 2026.11.15.002146 rev bc1b506 — LA VERSION ET RÉVISION EXACTES des journaux consignés) — le recoup FONCTIONNEL tranche : la batterie reproduite bit-à-bit ; LES TROIS AMENDEMENTS/CORRECTIFS D'ENCODAGE (le XOR refusé par la discipline d'affectation d'Apalache — les copies miroir ; l'énumérabilité TLC ; la précédence des configs sur le CLI — 73 configs par-run ; les tuples non annotés ; l'affectation d'Init de delta) : AUCUNE OBLIGATION, AUCUNE MUTATION, AUCUN CONTRÔLE TOUCHÉ — chaque écart committé AVANT ses runs ; la pièce C et le modèle Python et le coffre INTACTS (l'écart de couverture PBT — 660 traces, la falsification en session — demeure L'ÉCART CONSIGNÉ, un chantier futur au commandement du développeur) ; les instructions fkkqc7v8t/p39uklsca demeurent (les chantiers 4-5)

## D216 — LE TEMPS CONSTANT STRUCTUREL NON BORNÉ : L'AUDIT DE FLUX D'INFORMATION AU BUILD, ET LA CAUSE RACINE DU RENVERSEMENT DUDECT NOMMÉE PAR LA FORENSIE ET FERMÉE PAR LE PROTOCOLE (l'exécution de l'instruction fkkqc7v8t, le chantier 4 du listing, l'atelier atelier-temps-constant-fkkqc7v8t) : LE PLAN PRÉ-ENREGISTRÉ GELÉ AVANT TOUTE MESURE (sha256 58edd2c1…, le commit fd8cb1a précède la première exécution, la règle D204/D211 reconduite) ; LE MOTEUR (audit_temps_constant.py, la racine du dépôt) — l'interpréteur abstrait de taaint sur les NOTATIONS au round-trip R5, flux sensible, fixpoint par fonction, INTERPROCÉDURAL mémoïsé par signature canonique (les feuilles f25519, .comprimer, libc-01/07), LES MODÈLES IAT NOMMÉS (ReadFile LA SOURCE du secret — le protocole mesuré de loupe-06), le modèle mémoire à RACINES par octet (SP PAR FONCTION, les identités de pointeur à travers la mémoire, le cadre dynamique de hkdf-expand à la voie symbolique, la fenêtre rep 64 o — le compte de tous les rep des blocs, vérifié), LES DEUX CLASSES DE VIOLATION (BRANCHE : jcc/jmp-indirect/COMPTE rep taaints ; ADRESSE : base-ou-index taaint) ; LA DÉCHARGE SMT NON BORNÉE par tranchage arrière (∀ secrets libres : l'obligation invariante ? — SAT le TÉMOIN contre-exemple, UNSAT DÉCHARGÉE, tout échec fail-closed ; les symboles différés LIFO, les feuilles frontière au taaint constaté, cmp/test à la sémantique exacte, le CF des décalages au bit sorti) ; LES OBLIGATIONS O1-O6 aux protocoles MESURÉS fidèles : ONZE VERTS (∀ valeurs du secret, AUCUN branchement, AUCUNE adresse secret-dépendants — sha-256 01-04, hmac, hkdf 06-08 la famille complétée, x25519 13-14 + les feuilles 09-12, gcm-sceller 15-18, md5 loupe-06+libc+comprimer) ; DEUX ÉCARTS NOMMÉS consignés tels quels : O4 — LA DÉCOUVERTE, la branche défensive d'emprunt de tls13-10 (jb .emprunt : la retenue PEUT dépendre des données, Z3 membres libres SAT ; sous L'INVARIANT NOMMÉ (a, b < p, la forme réduite que propager-geler entretient) la PREUVE DÉDIÉE 320 bits aux constantes 2p exactes : UNSAT, jamais prise ; l'invariant NON PROUVÉ par l'audit — la constante-temporalité de x25519 est CONDITIONNELLE, la formulation honnête) ; O5b — le verdict d'étiquette de tls13-19 (le bit public PAR CONTRAT d'API, l'écart attendu au plan) ; LES 7/7 MUTANTS ATTRAPÉS (M1-M6 les violations aux témoins, M7 le CONTRÔLE POSITIF de décharge DÉCHARGÉ — la machine à muter remappant cibles et déplacements RIP, les notations scellées jamais touchées) ; L'INTÉGRATION AUX BUILDS m9 ET loupe à côté de audit_msx64 (les QUATRE portes, tout écart NOUVEAU refuse le build) — VÉCUE : les builds courent l'audit VERT jusqu'à la cérémonie de carte (D144, le coffre), proxy.exe recomposé OCTET-IDENTIQUE au scellé 446279f3… (R7) ; LA FORENSIE du renversement N=200→N=400 sur les deux journaux BRUTS (le recoup EXACT des t consignés ; l'arithmétique du pouvoir : |t| ∝ √n rend le renversement INCOMPATIBLE avec un effet constant) : tls13-13 L'ARTEFACT PUR (l'ANCOVA cycles ~ classe + rang : +5,19 → −1,29 n.s., la pente −55,8 cyc/mesure — la dérive temporelle collée à l'ORDRE BLOQUÉ du v150), tls13-02 LE MIXTE (les dérivées intra-bloc ±0,67, la frontière −728 cyc, l'ANCOVA +12,39→+8,48, l'ASYMÉTRIE D'ÉTAT rand_s par itération aléatoire, le chrono __rdtsc non sérialisé), les robustes consignés (Mann-Whitney/KS/Yuen/bootstrap BCa) ; LE REJEU CONTRÔLÉ dudect_v160 (les deux backends du v150, warm-up W=200 des DEUX classes, l'ORDRE RANDOMISÉ au PRNG à graine consignée, lfence-rdtsc-lfence, R=5 runs par N, l'affinité) : le bras CONTRÔLÉ 0/20 franchissements (pire |t|=1,82), le bras TÉMOIN v150 2/20 (|t|=7,77 et 5,20 sur tls13-02 — LA MÊME cible que l'excursion du terrain, les signes RENVERSÉS entre runs) — LA CLASSE D'ARTEFACT REPRODUITE AU LABORATOIRE : le renversement était l'œuvre du PROTOCOLE sur machine hors régime, PAS un canal du code ; LA FORMULATION HONNÊTE (l'instruction l'exige) : JAMAIS « constant time proven » au-delà des runs signés — le prouvé est STRUCTUREL (∀ secrets, deux écarts nommés à conditions écrites), le temps réel du terrain demeure CE QUE LES RUNS SIGNÉS CONSIGNENT (le N=200 et le N=400 TOUS DEUX des faits, réconciliés : le premier mesurait le protocole, le second la pièce) ; L'ÉTAPE DE VÉRIFICATION INTÉGRALE : les mutants 7/7, l'égalité des traces REJOUÉE sur clone frais (graine 20261111, les SIX cibles à compte unique, x25519 1 238 959 confirmé), les scelles INTACTS après le build (1492b0bc…/446279f3…/c1115105…/8038585b…), les builds verts à la frontière de la cérémonie ; LES GAPS NOMMÉS : le verdict GCM (par contrat), l'invariant f25519 non prouvé ici, la chaîne mingw absente du bac (l'exécutable terrain du v160 se compile chez le développeur — gcc -O2, le kit source à l'atelier), /sys cpufreq non exposé (le contrôle EFFECTIF au terrain, powercfg), les bornes du modèle (fenêtre rep 64 o, sur-approximation des seaux — des VALEURS jamais des obligations, tranchage borné au bloc — fail-closed) ; le v160 TERRAIN attend le geste du développeur (compiler, courir, signer — le témoin au coffre) ; l'instruction p39uklsca demeure (le chantier 5, le plan d'extension D210)
## D217 — L'OUVERTURE DE LA CAMPAGNE D210 : LA GRAINE CONSIGNÉE AVANT TOUTE MESURE ET LA SÉQUENCE DES BRAS TIRÉE PUBLIQUEMENT (le commandement du développeur « push git puis chantier 5 » — le 17/11/2026 au soir ; l'instruction p39uklsca, le chantier 5 du listing, la dernière de la séquence prescrite) : l'atelier posé (projet/atelier-d210-p39uklsca/ — la rig L6 INTACTE recoupée à la gravure, le contrat loupe-02-lire verbatim de la couche I), LA GRAINE 20261117 (la date du commandement) consignée à GRAINE-D210.txt AVANT le premier appel, LE GÉNÉRATEUR python3 random.Random(20261117) — UN tirage par unité parmi («T», «C »), publiquement rejouable ; LA SÉQUENCE TIRÉE : loupe-02 le bras T d'abord, loupe-08 le bras T d'abord, loupe-13 le bras T d'abord, loupe-16 le bras T d'abord (le tirage honnête — quatre fois le même bord arrive une fois sur huit, il est consigné tel quel, jamais re-tiré) ; LES UNITÉS D210 : les quatre tâches contrôlées non encore instrumentées (loupe-02 LIRE, loupe-08 LIGNE, loupe-13 RECHERCHE, loupe-16 SAISIE — l'ordre du tableau du LISEZMOI-KITS-UNITES-D204) ; loupe-01 (n=1) et loupe-05 (n=2, la baseline Entrée 324) demeurent les paires instrumentées d'avant-plan ; LE PROTOCOLE PAR UNITÉ : la construction AUX DEUX BRAS PAR LA RIG (chaque appel compté, le journal la donnée unique, CA3), LES FORMATS IDENTIQUES (chaque pièce livrée aux DEUX formats — l'EXE au slot scellé ET la DLL liée par le chargeur, la classe feuille-non-liée re-testée sur les deux chemins), l'ordre des bras celui de la séquence consignée ; le hash du plan 4a3b131194e86039900500c11dcaf1735c2ccef95f4c e3fefbc36ee43807fd0c consigné à D210 AVANT la présente ouverture (la règle D204/D211 : hash d'abord, mesure ensuite)

## D218 — L'ÉDITION DE COHÉRENCE INTER-PIÈCES : LE LINTER INTER-PIÈCES NÉ AU BUILD, LES ONZE CORRECTIONS DE L'INSTRUCTION 376f15f18 CHACUNE SOURCÉE, LE PACK RÉGÉNÉRÉ REFUSÉ SI UN SEUL CONTRÔLE EST ROUGE (la vague 7 des instructions, la première exécutée — le mandat : « un linter INTER-PIÈCES qui refuse le build sur toute divergence d'une valeur partagée (tailles d'artefacts, ratios, versions, nombre d'arbres signés, statut des outils formels, visibilité du dépôt) ») : LES ÉDITIONS — le manuscrit v0.19.1 (édition de cohérence née de la v0.19.0, la clôture D210 portée inchangée), la spécification v0.15.1 (édition de cohérence, AUCUNE règle modifiée), le Livre du Coffre v1.2, les preuves & calculs v0.19.1, la présentation du 20/11 ; LES ONZE CORRECTIONS AUX SOURCES, chacune réconciliée sur pièces : (1) la référence courante à la spec v0.13.0 → v0.15.1 (les mentions HISTORIQUES v0.13.0 demeurent), (2) les énoncés « real-hardware timing unmeasured / dudect waiting » du manuscrit alignés sur §3.7 et les runs dudect SIGNÉS du 13/11 (Tables 6/8 ; les kits fence.i et third-machine demeurent EN ATTENTE, jamais confondus), (3) les tailles passeur.exe/passeur-c.dll RÉ-HACHÉES aux artefacts réels aux archives du coffre (unite-13-app/unite-14-app, D204) : 61 952 o / 4a7229e7418e8276… et 102 390 o / fe4ddfc9842fb29b… — la table du manuscrit portait 57 856/97 937, LES TAILLES DE LA LIVRAISON V1 DÉFAILLANTE (lanceur défaillant, hash b155f707…) appariées par erreur aux hash v2+ : la faute nommée, la pièce verbatim p10 disait juste, le manuscrit corrigé aux octets réels, (4) le ratio 2,98–11,37× ré-attribué à l'ère Loupe contre M1 (580/51, 2 143/719, 3 510/1 088) aux preuves §5 et à la présentation §3 (le manuscrit disait juste), (5) la présentation §2 remise aux définitions de la spec §12 Table 11 et du Livre ch. 3 : CF2 la clé répartie (Shamir cinq gardes seuil 3, sentinelle à double seuil, PORTE D120), CF3 la serrure piégée (la clé utilisateur invariable, les moitiés serrure/piège fraîches à chaque époque, le piège sur média séparé HORS machine, le cycle en deux actes), le coffre-fort (les phrases maîtresses, D75) DISTINGUÉ de l'export de continuité D16 (I,C,B, l'oracle régénéré depuis I à l'arrivée), (6) « sans compilateur ni langage de programmation » remplacé par la formulation D182/D190 (aucune chaîne de traduction optimisante ni opaque ; le round-trip rend la notation WYSIWYG), (7) la base d'arrondi M4 canonisée sur la valeur consignée 23,1× → 17,9× (39,3/2,2, la première exécution ; la pièce R11 verbatim calcule 17,8× sur la seconde 39,2/2,2 — l'écart nommé à côté, la pièce demeurant verbatim), (8) la table tokens restructurée (les itérations correctives = prompts + complétions, l'appel correctif entier, jamais un sous-ensemble de la seule écriture), (9) la spec : §16 le douzième run VÉCU ET SCELLÉ (D181, l'Entrée 222), §1.1 D19 requalifiée POLITIQUE DE PROJET (D182 — l'invalidation annoncée demeure, la nature juridique changée), Table 11 §12.4 QUATORZE arbres signés (D177), le titre de l'annexe décisionnelle D75–D198 (la table allait déjà à D198), les budgets §4 annotés HISTORIQUES (v0.3/D31) contre les mesures v0.17–v0.18 (D195), (10) le Livre v1.2 : l'en-tête courant (v1.0 — la scorie nommée), le sommaire des décisions D75–D137 (la table portait déjà la ligne D137), QUATORZE arbres au ch. 4 (« neuf » — l'état v0.6.x), la table d'empreintes portée à sha-256 (alignée D184/D187, les valeurs de l'annexe A de la spec re-mesurées au dépôt), la référence à la spec courante v0.15.1, (11) la présentation porte la table « état des éditions » (l'état VRAI au 20/11 : le manuscrit v0.19.1 né de la v0.19.0/Entrée 358, la clôture D210) et la visibilité du dépôt « GitHub privé — À TRANCHER AVANT SOUMISSION (D81) » ; LE LINTER INTER-PIÈCES (linter_interpieces.py, fail-closed) : les valeurs partagées confrontées aux CINQ pièces à chaque build — tailles d'artefacts, ratios (RQ2 l'ère Loupe contre M1 ; M4 17,9× la canon), versions (v0.19.1/v0.15.1/v1.2 croisées), quatorze arbres, statut des outils formels (Apalache/TLC), visibilité du dépôt — les motifs interdits refusés (« sans compilateur ni langage de programmation », « 3–11× », l'attribution bras-à-bras de la plage RQ2, « 57,856 »/« 97,937 », « real-hardware timing remains unmeasured », « 305–318 ») ; LA FALSIFICATION PROUVÉE : une valeur partagée mutée → ATTRAPÉE, un motif interdit réintroduit → REFUSÉ ; LA DISCIPLINE TENUE : AUCUNE valeur mesurée modifiée (la réconciliation des tailles passeur est une mesure re-faite sur les octets réels, l'unique changement chiffré, sourcé aux archives), AUCUNE règle de la spécification modifiée, les artefacts scellés et les arbres signés OCTET-IDENTIQUES avant/après (vérifiés au geste), les éditions scellées v0.19.0/v0.15.0/v1.1 INTACTES et faisant foi ; les quatre autres instructions de la vague 7 (jx4l5vy5c, 5ey7gmjra, cq01qv1za, 1c4sokpii) DEMEURENT au /instructions, analysées et séquencées (RAPPORT-ANALYSES-VAGUE7), l'instruction 376f15f18 ARCHIVÉE après exécution

## D219 — LA TRANSITION D81 → D183 PRÉPARÉE : LE KIT DE SÉQUESTRE RAFRAÎCHI AVEC LA FALSIFICATION PROUVÉE, LE SCAN DE SECRETS DE L'HISTORIQUE COMPLET AU DRY-RUN VERT, LA CHECKLIST DE ROTATION, LA MATRICE DE VISIBILITÉ DU DÉPÔT ET L'EXTENSION TRANSPARENCE PUBLIQUE DOCUMENTÉE — LE STATUT « PRÉPARÉE, GESTE AU DÉVELOPPEUR » (l'exécution de l'instruction jx4l5vy5c, la vague 7, la deuxième — la session dédiée séquencée par le RAPPORT-ANALYSES-VAGUE7) : LA PREMIÈRE EXIGENCE TENUE AVANT TOUT — SANS JAMAIS TOUCHER AU COFFRE RÉEL NI AUX PHRASES RÉELLES (D105) : aucun conteneur ouvert, aucune clé manipulée, la phrase réelle jamais lue (la preuve : passeur.exe 61 952 o / sha256 4a7229e7418e8276… et passeur-c.dll 102 390 o / fe4ddfc9842fb29b… re-téléchargés en double passe byte-byte aux archives du coffre, INTACTS ; les scells locaux c1115105…/446279f3…/1492b0bc… inchangés ; le sceau de l'Intention couru au dépôt : 14 arbres VERTS, cle deposee reelle) ; LE KIT RAFRAÎCHI (scripts/kit_ceremonie_d183/) : l'outil sequestre_d183.py ÉTENDU — le partage CF2 D120 TEL QUEL (v06/coffre_cf2.py, jamais une réécriture, doctrine D185) — du mode --verifier (né au geste : la preuve de reconstitution FAIL-CLOSED qui CONFRONTE le sha256 du rendu à l'empreinte de contrôle du manifeste, ÉGALITÉ exigée, tout écart un REFUS nommé, code 1) et de LA FALSIFICATION À L'AUTOTEST : une part forgée (octet muté) REFUSÉE par la porte de l'empreinte de contrôle aux DEUX combinaisons éprouvées, la même porte rendant VERT la combinaison honnête — l'AUTOTEST.txt rafraîchi du 19/11 porte les 10/10 combinaisons EXACTES, les 10/10 paires sous le seuil DÉCHET, la falsification 2/2 REFUSÉE, l'honnête VERT : VERDICT VERT ; le LISEZMOI porté à l'état D219 (le mode --verifier au pas à pas, les pièces du kit, les frontières D105/D87) ; les epreuves-d219/ (la cérémonie de TEST sur phrase publique marquée 51 o : --verifier VERT à l'honnête, REFUS à la forgée, consoles et empreintes gravées) ; L'ANALYSE CHIFFRÉE PERT/EXPOSITION REPRISE (D183, inchangée) : sous D81 l'espérance de perte annuelle ≈ 4,0 × 10⁻²·C_exposition (l'EXPOSITION domine : un seul des quatre emplacements compromise suffit, ≈ 3,9 %/an) contre ≈ 1,0 × 10⁻³ sous le séquestre 5/3 — UN FACTEUR ≈ 40 en faveur de la transition, la variante (a) clé hors-ligne ÉCARTÉE par l'analyse même (le point de défaillance unique inverse l'arbitrage : ≈ 2 × 10⁻²·C_perte) ; LE STATUT CONSÉQUENT : « PRÉPARÉE, GESTE AU DÉVELOPPEUR » — la cérémonie appartient au maître (D87 : la phrase réelle ne traverse jamais le bac à sable), D81 DEMEURE LA DÉCISION ACTIVE jusqu'à ce que la cérémonie soit VÉCUE de bout en bout (répétition, découpage, répartition, preuve à froide ×2, retrait — la raison 3 de D183 : sinon la proposition AJOUTE un risque de perte) ; LA PROCÉDURE DE SCAN DE SECRETS SUR L'HISTORIQUE GIT COMPLET : gitleaks ET trufflehog ABSENTS DU BAC (l'écart d'outillage nommé à D207) — L'ÉQUIVALENT PYTHON NOMMÉ livré (scan_secrets.py, jamais une simulation : chaque blob de l'historique réellement lu en un seul flux git cat-file --batch, 472 commits et 5 847 blobs du vrai dépôt scannés en 35 s, six règles nommées, le contenu d'un secret JAMAIS affiché, les fichiers-jetons JAMAIS lus — D105) ; LE DRY-RUN sur le dépôt de test à secrets plantés (epreuves-d219/planter_depot_test.py, déterministe, six secrets factices assemblés par concaténation dont DEUX SUPPRIMÉS de la tête, trois fichiers propres) : 6/6 ATTENDUS ATTRAPÉS, ZÉRO FAUX NÉGATIF, zéro faux positif sur les fichiers propres (l'entropie de Shannon ≥ 3,8 bits/caractère fait son office) ; LE SCAN DU VRAI DÉPÔT ET SON TRIAGE (PROCEDURE-SCAN-SECRETS.txt) : DIX constats — 1× la phrase de contrôle (LA SITUATION CONNUE D81, le sujet même de la transition), 5× les clés de l'autorité de test locale M5 (m5/autorite/fixtures/*.key, D136 — NÉES FIXTURES, aucune rotation requise, le constat demeurant au rapport), 4× les jetons de fixture de l'oracle terrain (ya29. factices 254 o de D70, QUATRE blobs d'historique de l'ère D48-D70 — la TÊTE EST PROPRE : la fixture courante est tronquée par concaténation, l'arbre terrain SIGNÉ jamais touché, D143/R7) — ET L'ABSENCE QUI FAIT FOI : AUCUN jeton git, AUCUN fichier OAuth du relais, AUCUN secret de client Google, AUCUNE assignation secrète réelle dans 5 847 blobs (la discipline des jetons D12/D27 a tenu sur toute l'histoire) ; LA CHECKLIST DE ROTATION de toute phrase exposée (CHECKLIST-ROTATION.txt : le constat d'abord, la rotation AVANT le retrait, le fichier-remise aussitôt, la preuve à froid de la nouvelle phrase, la consignation append-only, le re-scan — la règle de jugement du Livre : exposition PROUVÉE → la session qui suit ; exposition POSSIBLE → le calendrier) ; LA MATRICE DE VISIBILITÉ DU DÉPÔT (MATRICE-VISIBILITE-DEPOT.txt) : PRIVÉ tant que D183 n'est pas appliqué (l'état courant) ; PRIVÉ après la cérémonie tant que la rotation de la phrase commise n'est pas VÉRIFIÉE (l'historique git la garde à vie — rendre public avant la rotation publierait le secret) ; PUBLIC + ZENODO seulement après le retrait vécu, les rotations vérifiées, le re-scan trié et la décision explicite du développeur — l'ordre STRICT, aucune montée implicite, le retour en arrière prévu ; L'EXTENSION TRANSPARENCE PUBLIQUE DOCUMENTÉE NON APPLIQUÉE (EXTENSION-TRANSPARENCE-PUBLIQUE.txt) : l'ancrage du témoin d'époque CF3 à un journal de transparence public — Rekor/Sigstore (le méristérèse vérifiable par Merkle, l'inclusion prouvable a posteriori) ou RFC 3161 (l'horodatage cryptographique d'un tiers) — le format du témoin à l'empreinte près (date, checksum, empreinte du piège, empreinte du conteneur — RIEN de secret ne quitte la machine), la vérification machine (rekor-cli verify : le checksum absent du témoin public EST le mensonge, nommé par un tiers que l'attaquant ne tient pas), LE DELTA HONNÊTE AUX DEUX BORDS : l'anti-retour-en-arrière gagne un témoin NON LOCAL et la preuve d'antériorité devient tiers-vérifiable, MAIS l'ancrage ne prouve pas la clôture (seulement l'existence), ajoute une émission réseau de métadonnées à la cérémonie et une dépendance de vérification au tiers — la carte papier DEMEURE (gratuite, hors-ligne) mais démotée d'unique témoin à témoin de repli ; POURQUOI NON APPLIQUÉE : le geste émet vers un service externe (l'arbitrage au développeur, D87), le runbook du Livre est scellé aux éditions courantes (y adjoindre un geste exige une édition documentée, D180), aucune urgence ; LES SOURCES PORTÉES AU STATUT EXACT : la spécification v0.15.2 (édition documentaire, AUCUNE règle modifiée — la ligne D81 du modèle de menace au statut « la transition préparée D219, la cérémonie au développeur », l'entrée au journal des versions), le manuscrit v0.19.2 (§4.1 la ligne D81 au même statut exact), le Livre du Coffre v1.3 (le runbook gagne la section CÉRÉMONIE DE SÉQUESTRE D183 — aucun geste de cérémonie changé, la section décrit le kit préparé), les preuves & calculs v0.19.2 et la présentation du 20/11 portant l'état ; LE LINTER INTER-PIÈCES ÉTENDU aux statuts D81/D183 (la visibilité du dépôt PRIVÉ, la transition « préparée, geste au développeur », la matrice nommée) avec ses contrôles négatifs (le statut muté → ATTRAPÉ, la visibilité publique prématurée → REFUSÉE) ; LE PACK TRIADE_presentation_v0.19.2_20261120.zip régénéré, REFUSÉ si un seul contrôle est rouge ; les instructions 5ey7gmjra/cq01qv1za/1c4sokpii demeurent séquencées (l'ordre du RAPPORT-ANALYSES-VAGUE7), l'instruction jx4l5vy5c archivée après exécution à /ARCHIVE/instructions_20261119/ (la règle du développeur)
## D220 — LE PASSAGE PUBLIC DU DÉPÔT GITHUB VÉCU À LA DÉCISION EXPLICITE DU MAÎTRE : LA MATRICE DE VISIBILITÉ HONORÉE JUSQU'À LA DERNIÈRE MARCHE, LA LIGNE 4 ATTEINTE (l'annonce du maître « on enchaine sur le passage public », la session qui suit l'Entrée 368 — la règle 1 tenue : AUCUN passage implicite, la décision EXPLICITE consignée en la présente append-only) : L'ORDRE STRICT VÉRIFIÉ AVANT LE GESTE (la règle 2 : la cérémonie D183 vécue de bout en bout le 19/11 11:17 locale [l'Entrée 365], la phrase retirée du dépôt ET de la racine, les parts réparties, la reconstitution prouvée à froid DEUX fois ; la rotation vécue et l'ancienne refusée §3c ; le re-scan trié de l'Entrée 368 : la tête propre, DIX constats triés, aucun jeton réel commis) — le pré-vol sur pièces [console-avant-le-geste : la tête f97e1f1 « Entrée 368 », 475 commits, l'index == la tête == l'arbre ; ls-tree -r HEAD aux MOTIFS EXACTS du scan de référence : 0 PHRASE-CONTROLE-COFFRE*, 0 fichier-jeton (le LISEZMOI readme seul légitime, jamais la phrase ; scripts/relais_service_account.py un OUTIL Python légitime, jamais un identifiant JSON) ; le dépôt lu au jeton : privé True/visibility private ; la page anonyme : 404 — le dépôt invisible sans compte, l'état AVANT prouvé aux deux bords] ; LE GESTE VÉCU : PATCH /repos/alexisfrlopez-debug/triade {"private": false, "visibility": "public"} au jeton du coffre (jamais affiché, D12/D27) — la réponse de l'API fait foi : privé False, visibilité public, à 2026-11-19T14:05:30Z [15:05:30 à l'heure locale du maître], console-passage-public gravée ; LA VÉRIFICATION AUX TROIS BORDS ANONYMES [console-verification-public] : la page HTML https://github.com/alexisfrlopez-debug/triade répond 200 sans compte (436 922 octets lus, le badge « Public » porté, le nom du dépôt porté — le 404 transitoire du premier essai nommé : le cache CDN de la page, dissipé à la seconde passe, jamais un état du dépôt) ; LE PROTOCOLE GIT SANS JETON : git ls-remote anonyme lit la tête f97e1f1330b9… (l'Entrée 368) et les DEUX branches (main + bundle051/v0.5.1-jalon-v7) — LA PREUVE DU « QUICONQUE CLONE » ; l'API anonyme au quota partagé 60/h (403 rate limit — l'écart nommé, les deux autres bords font foi ; l'API au jeton a dit private: False) ; L'HONNÊTETÉ DU TOUS-REFS (l'ajout de la présente, jamais un acquis) : le recompte anonyme révèle la branche bundle051/v0.5.1-jalon-v7 [299 commits] dont UN ORPHELIN hors de l'histoire de main — 9888d06 « --quiet » (le 9/11 08:14, sept fichiers : les PDF de la spec v0.8.3, les tampons de build, une ligne de journal, trois lignes de tableau de bord) ; le scan de référence RE-JOUÉ TEL QUEL (D185) à --all refs [476 commits énumérés, TOUT objet du dépôt] : DIX constats — LA LISTE IDENTIQUE au triage D219/Entrée 368 (1× la phrase 33 o à l'historique SEULE — blob 943884735dcbd3b0…, née f652234 [D81], morte e433d3e, INOPÉRANTE par la rotation ; 5× les fixtures d'autorité m5 NÉES FACTICES ; 4× les ya29. factices de l'oracle), L'ORPHELIN N'INTRODUIT RIEN — l'exposition publique est EXACTEMENT celle arbitrée, le dossier du relecteur est le triage écrit (règle 4 : il répond AVANT la question) ; L'EXPOSITION RÉSIDUELLE DITE TELLE QUEL (jamais conseillée en silence) : la phrase D81 demeure à l'historique À VIE, lisible par quiconque clone — elle est INOPÉRANTE (la rotation vécue : le coffre refuse l'ancienne, la case §3c du maître), le contenu du coffre reste indéchiffrable sans la phrase ACTIVE ; LE RETOUR EN ARRIÈRE existe (règle 5 : public → privé — un doute sur une fuite future referme le dépôt et rouvre la rotation, jamais en silence, tout se consigne) ; LE ZENODO — LA MÊME PORTE, LA MÊME LIGNE (règle 3) : le DOI 10.5281/zenodo.24367344 VIT DÉJÀ (l'Entrée 366 : le record vérifié public, les octets re-téléchargés == les scellés) ; le dépôt public et le DOI se rejoignent à présent : la relecture externe que le paquet de soumission appelle mène au dépôt — les deux moitiés de la ligne 4 sont EN PLACE ; LA CONSÉQUENCE DE LA LIGNE 4 (la colonne de la matrice le prescrivait : « la fenêtre d'exposition redevient un fait à traiter au calendrier — LE SCAN PÉRIODIQUE ENTRE AU RUNBOOK ») : le re-jeu périodique du scan de secrets (scan_secrets.py, la CHECKLIST-ROTATION §7 pour cadence et règle de jugement) entre au runbook du Livre du Coffre À LA PROCHAINE ÉDITION DOCUMENTÉE (D180 : le runbook est scellé aux éditions courantes, y adjoindre un geste exige une édition documentée — la présente CONSIGNE l'exigence, elle ne l'exécute pas en silence ; le commandement au maître) ; LES SOURCES AU STATUT EXACT : les éditions scellées v0.19.2 (le manuscrit, la spécification v0.15.2, le Livre v1.3, les preuves & calculs, la présentation du 20/11) demeurent VRAIES À LEUR DATE — leur ligne de visibilité « GitHub PRIVÉ — à trancher avant soumission (D81) » devient HISTORIQUE au présent geste (elle disait l'état de son jour, jamais un mensonge) ; la prochaine édition documentée portera « PUBLIC — le passage vécu le 19/11/2026 (D220) » ; le linter inter-pièces garde ses motifs (D218/D219 : l'interdit « GitHub public » visait la visibilité PRÉMATURÉE — avant D183 et la rotation, l'ordre de la matrice ; son extension au statut public appartient à la même édition documentée, au commandement du maître) ; LA LIVRAISON : RAPPORT-PASSAGE-PUBLIC-D220-369-20261119.txt + les QUATRE consoles [avant-le-geste 2 256 o sha256 fc4ff1b861fd0ba3… ; passage-public 1 037 o sha256 254a44845caef7be… ; verification-public 1 696 o sha256 5947720d9438a4ba… ; scan-tous-refs 2 537 o sha256 c7359ab2094a7607…] posées au /test du coffre, recoupées par re-téléchargement byte-byte ; les pièces au dépôt à scripts/vague7/passage-public-d220-369/ ; la présente décision append-only ; l'Entrée 369 au journal + la Task 229 au worklog ; la carte OU-TROUVER portée au dépôt ET à la racine du coffre (la leçon D189 : la même carte partout) ; le commit + le push GitHub + le miroir Drive rafraîchi (D13) ; LES INSTRUCTIONS RESTANTES de la vague 7 demeurent séquencées (③ 5ey7gmjra l'écart CF3 et le temps constant, ④ cq01qv1za le coût de la boucle sous R11, ⑤ 1c4sokpii le plan au terme — le RAPPORT-ANALYSES-VAGUE7 fait foi)

## D221 — L'ÉCART DE SESSION FERMÉ : LE MODÈLE CF3 ÉTENDU À LA LETTRE DE LA SENTINELLE, LA CAMPAGNE À ZÉRO DIVERGENCE, L'INSTRUMENT TEMPS CONSTANT AU HASH DES TRACES COMPLÈTES, LE KIT MATÉRIEL PRÉ-ENREGISTRÉ (l'instruction 5ey7gmjra exécutée — la vague 7, la troisième ; la session qui suit l'Entrée 369 : le dépôt public D220, la matrice honorée) : L'EXTENSION (le point 1) — CF3Etendu.tla né : la règle 4 FalsifieConteneur offre la falsification PROUVÉE aux DEUX phases (la garde devient trap_ok SEUL, l'effet inchangé : destruction LOCALE + PV, le média et les fragments INTACTS — EXACTEMENT la sentinelle concrète de v06/coffre_cf3.py) ; le pendant Python modele_invariant_v153.py ; LE RÉSULTAT HISTORIQUE DES 660 DIVERGENCES DEMEURE CONSIGNÉ append-only (la découverte de la campagne v0.15.0 qui motiva l'extension, jamais réécrite) ; les modules de preuve étendus par transformation documentée (CF3PythonEtendu, CF3EquivEtendu, CF3TranslationEtendu, les contrôles — le diff intégral à DIFF-MODULES-ETENDUS.txt, chaque substitution nommée) ; LA CAMPAGNE (le même point) — 10 000 traces à la graine consignée 20261112 : ZÉRO écart ; le rejeu bit-identique DEUX fois (10 000/10 000 à chaque passe, la triple égalité recoupée sur les CSV) ; les nouvelles graines 20261119/20261120 : 10 000 traces chacune, ZÉRO écart (30 000 au total, chaque chemin d'échec couvert, le ddmin prêt — aucun écart résiduel) ; LE RECOUP À LA GÉNÉALOGIE : contre le registre v0.18.0 — 9 340 condensats IDENTIQUES, 660 DIVERGÉS : EXACTEMENT la classe des écarts consignés (l'égalité des ensembles vérifiée), les types de fin identiques — l'extension change précisément la découverte, rien d'autre ; LA DÉCHARGE SYMBOLIQUE (le point 2) — la batterie 5ey7gmjra 96/96 VERT : TLC la chaîne scellée reproduite (154 états distincts / 896 générés, le journal aux lignes de fond identiques) ET la chaîne étendue (154 états — l'espace atteignable INVARIANT sous l'extension, seules les transitions tirées croissent 896 → 926 : la falsification en session offerte) ; Apalache Init⇒I et I∧Next⇒I′ NoError (entiers non bornés) ; l'alignement TLA+↔Python 13/13 règles (garde, image, activation — la garde étendue des deux côtés) ; le lemme de translation LT1/LT2 re-prouvé sur l'étendu ; OB1/OB2 + le compte 288 ; LES 31 CONTRÔLES NÉGATIFS ATTRAPÉS — dont L'EXTENSION ANNULÉE (la garde v0.15.0 restaurée comme mutation : l'écart renaîtrait — attrapée à l'obligation GARDE, au contrôle d'épinglage TLC ET à l'image) et LE DÉBORDEMENT SUR LE MÉDIA (I3 violé — l'inductivité MORD) ; l'épinglage TLC 13 règles × les deux sens ; L'INSTRUMENT (le point 3) — egalite_traces_hash_v190.py : chaque run hache sa trace COMPLÈTE (chaque instruction : adresse + taille ; chaque accès de données : type + adresse + taille ; les VALEURS jamais hachées), les 6 cibles à N=60/classe (la graine consignée 20261119, le CLONE PUBLIC du dépôt — la preuve du « quiconque clone ») : UNE SEULE EMPREINTE par cible sur les 120 mesures — le compte unique de la v0.18.0 demeure SUBSUMÉ (x25519 1 238 959 confirmé dedans) ; LE KIT MATÉRIEL (le point 4) — KIT-MESURE-MATERIELLE-V190 : le protocole P1-P8 pré-enregistré AVANT toute donnée (n≥10 exécutions par N ∈ {60, 200, 400}, ≥2 machines, la fréquence fixée et l'état EFFECTIF consigné, l'affinité cœur, l'investigation des pics tls13-02/tls13-13 à N=200 aux causes candidates NOMMÉES D'AVANCE — le bruit d'une exécution unique, le cœur partagé, le vrai écart : les données tranchent, aucune élue d'avance ; le critère au seuil médian ; l'agrégation fail-closed), le mesureur scellé dudect_v150.c [8c90ef82…] porté INTACT — EN ATTENTE du geste développeur (D99), AUCUN chiffre matériel fabriqué ; LA TABLE DES STATUTS PORTÉE aux quatre lignes commandées (écart de session → fermé ; preuves non bornées couvrant désormais la falsification en session ; égalité de traces → hash-vérifiée ; wall-clock → le protocole pré-enregistré en attente) ; LES ÉDITIONS nées : la spécification v0.15.3 [L'ALIGNEMENT DU MODÈLE SUR LA RÈGLE — aucune règle modifiée : la règle disait « seule la falsification prouvée détruit », le modèle sous-approximait, il est porté à la lettre ; la lettre de la sentinelle explicite aux deux phases, la section nouveautés] ; le manuscrit v0.19.3 [l'écart fermé, la table des statuts, l'égalité hash-vérifiée, le kit pré-enregistré — aucune valeur mesurée modifiée] ; le Livre v1.3 INCHANGÉ (aucun geste de cérémonie ne bouge — le runbook scellé D180 : l'entrée du scan périodique consignée par D220 attend l'édition documentée commandée) ; les preuves v0.19.3 et la présentation du 20/11 v0.19.3 ; LE LINTER v193 : 87/87 assertions VERTES + les NOUVELLES de l'instruction + l'exception NOMMÉE (le Livre inchangé porte la référence v0.15.2 vraie à sa date) + l'autocontrôle 9/9 mutations ATTRAPÉES ; LE PACK TRIADE_presentation_v0.19.3_20261120.zip [2 194 351 o, sha256 0355c5af…] — chaque pièce relue, les empreintes re-vérifiées, refusé si un contrôle est rouge : aucun ne l'est ; L'OUTILLAGE re-provisionné aux digests EXACTS (Apalache 0.63.0 a756e96a… ; tla2tools.jar 7e53aa63… — l'asset du 15/11 qui fit les journaux 89488hblm) ; LES INSTRUCTIONS RESTANTES de la vague 7 (cq01qv1za le coût de la boucle sous R11, 1c4sokpii le plan au terme — l'indépendance inter-familles) demeurent séquencées ; l'instruction 5ey7gmjra archivée après exécution à /ARCHIVE/instructions_20261119/ (la règle du développeur)


## D222 — LE POINTEUR SEUL, LA PILE MÉMO V2 + DOUBLE MOTEUR, H5 TENUE PAR
L'INSTRUCTION (le 19/11/2026, l'instruction cq01qv1za — la vague 7, la
quatrième ; le plan pré-enregistré sha256 cb5d1943…, le commit fed8c6d
précédant la première donnée)

**Choisi** : (1) le format de réponse de l'opération localiser devient le
POINTEUR SEUL — l'identifiant d'entrée + l'empreinte sha256 de la notation
(deux champs littéraux), l'expansion côté client à quatre refus nommés
(POINTEUR-INCONNU, EMPREINTE-DIVERGENTE, EXPANSION-DIVERGENTE,
HORS-FORMAT) — mesuré OPT-04 : −35,7 % au total, −93,3 % à la réponse,
zéro divergence 18/18 ; la spécification v0.15.4 porte la règle
ADDITIVE (aucune règle existante modifiée). (2) La pile mémo v2 + double
moteur adoptée au chemin de vérification : la clé v2 sur-ensemble (bloc,
entrée, contrat, config émulateur, graine, oracle), le compteur de runs
au cœur signé, l'audit 1 run sur 10 (re-exécution vivante, preuve
d'identité champ à champ), QEMU-user au volume / Unicorn à l'échantillon
consigné (divergence 0 sur 2 041 opérations ; le moteur n'est jamais le
juge). (3) H5 DEVIENT TENUE — le ratio de régime 3,0× sous le seuil ×10
(l'énoncé explicite de l'instruction) : la règle mof9q10vq (« la
réhabilitation exige le terrain ») est AMENDÉE PAR LE MAÎTRE — la
falsification D204 demeure consignée comme mesurée et datée, la table
des statuts porte le statut TEL QUE mesuré et sourcé, le terrain à
venir confirmera. **Alternatives rejetées** : B2 comme format adopté
(quatre champs à recopier contre deux — le pointeur achète l'expansion
côté client ; B2 demeure MESURÉ VERT à OPT-02, non adopté) ; la
migration des entrées v1 au mémo v2 (l'ancien demeure, PÉRIMÉ POUR LE
V2, jamais détruit — D143) ; l'émulation partagée juge/jugé (le refus de
la vague 5 reconduit). **Développement** : la réconciliation D214
(39,5/39,3/39,2) nommée sur pièces — la variance inter-bac, les
distributions consignées côte à côte ; les 24 consoles identiques aux
originales, les cinq contrôles négatifs attrapés, le linter v194 16/16.

## D223 — L'ÉTAT VÉCU DE LA GOUVERNANCE ACTÉ : D183 ACTIVE, D81 AMENDÉE, LE DÉPÔT PUBLIC, LA ROTATION VÉRIFIÉE (l'instruction ansz8lvdf, la vague 8 ; la cérémonie vécue le 19/11 à 11:17, l'Entrée 365 ; le scan d'historique trié, l'Entrée 368 ; le dépôt public D220 ; le séquestre Shamir 5/3 LA GARDE ACTIVE — la phrase de contrôle TOURNÉE et l'ancienne REFUSÉE)

**Choisi** : acter append-only l'état vécu de la garde du coffre-fort, tel que les pièces le prouvent : (1) LA CÉRÉMONIE D183 VÉCUE DE BOUT EN BOUT le 19 novembre 2026 — le découpage Shamir cinq parts seuil trois, la répartition sur cinq médias dont deux hors nuage, LA RECONSTITUTION À FROID PROUVÉE DEUX FOIS (le mode --verifier fail-closed), la phrase de contrôle commise TOURNÉE et l'ancienne REFUSÉE à la ré-ouverture ; (2) D81 DEMEURE au journal mais AMENDÉE : la phrase de contrôle n'est PLUS au dépôt ni au coffre Drive — la ligne du modèle de menace porte le séquestre chiffré comme LA GARDE ACTIVE ; (3) LE DÉPÔT PUBLIC (D220) : github.com/alexisfrlopez-debug/triade, le concept DOI 10.5281/zenodo.24367343 résolvant sur la version courante ; (4) LA ROTATION VÉRIFIÉE : le re-scan de l'historique git complet re-essayé et trié (dix constats, aucune fuite réelle au-delà de l'arbitrage assumé, aucun jeton réel commis). **Alternatives rejetées** : réécrire D81 (le journal est append-only, l'amendement se consigne, jamais ne s'efface) ; porter le coffre réel à une autre époque (aucune migration, aucune clé touchée — l'état vécu est acté, pas rejoué) ; rouvrir la cérémonie (la preuve à froid ×2 fait foi, la re-cérémonie est un risque sans bénéfice). **Développement** : la spécification v0.15.5 porte la ligne D81 du modèle de menace (§15) à l'état vécu (aucune règle R1–R11 modifiée) ; le Livre du Coffre v1.4 porte §7.5 au statut VÉCU et la matrice de visibilité à public + Zenodo ; le manuscrit v0.19.6 porte les statuts à l'état vécu ; le linter inter-pièces v196 confronte le statut D81/D183/D220 aux CINQ pièces.

## D224 — LA VAGUE 9 EXÉCUTÉE : LES SIX CHANTIERS À LEURS PIÈCES (les instructions h0mq0s2m6, uagz3fby7, bkobf06nu, 0205wxg5q, bk79jvzbm ; les plans gelés AVANT toute mesure — le commit a4a41be précède la première donnée, les empreintes sha256 consignées : PLAN-UAGZ3FBY7 39b600bc…, PLAN-BKOBF06NU 82275294…, PLAN-0205WXG5Q e45add92…, PLAN-BK79JVZBM f09a0b81…, PLAN-H0MQ0S2M6 7b49bd4f…) : (1) LA SÛRETÉ MÉMOIRE AU PLANCHER — l'analyse v110 reproduite d'abord À L'IDENTIQUE (2 098 accès, 463 non-résolus), l'extension par INFÉRENCE D'INVARIANTS DE BOUCLE (deux familles : montantes init-0→inc→cmp-B→jb, descendantes mov-C→dec→jnz), ANALYSE D'INTERVALLES (constantes, copies, inc/dec/add/sub, les lea composés [x+x·s+k], les masques and 2^n, les champs bornés du cadre), ANALYSE D'ALIAS (les chaînes plan/argument/pile — les spills [rsp±K] suivis au dépôt et au rechargement, l'INTERPROCÉDURAL au domaine scellé : les appels intra-domaine ne détruisent que les volatils RÉELLEMENT écrits par le bloc visé), le model checking borné z3 (les certificats UNSAT des intervalles, les certificats SAT de démonstration des nommés) : 2 006/2 098 DÉCHARGÉS par preuve (95,6 %), 92 NOMMÉS avec cause, mécanisme ET la preuve SAT qu'aucune borne statique n'existe sans l'invariant externe ; HORS-CADRE 0 ; (2) LA MUTATION — la console v0.14.0 REPRODUITE À L'IDENTIQUE d'abord (776/832, la graine 20261111, le point de reprise à verdicts — les tirages REJOUÉS, jamais un nouveau), la console courante 811/832 ensuite, LES DEUX NOUVEAUX SCÉNARIOS K5 vécus (K5a la saisie à la dernière cellule puis le défilement ; K5b la saisie au bord puis le recadrage ; K5c le saut de curseur) : les trois « tuables » de la vague 8 RÉSISTENT — LA PREUVE PAR SWEEP (la classe nommée entière : 3 cellules du bord × 10 défilements = 30 scénarios, ZÉRO ÉCART) : re-classés ÉQUIVALENTS-PROUVÉS-PAR-SWEEP (l'hypothèse de la vague 8 corrigée par la preuve — la cause racine : le clamp de bornes ABSORBE la mutation [shl eax,4 → shl eax,0xb7 : la position multipliée par 2^23, le clamp rapporte À LA MÊME position finale]) ; le score brut 811/832 (97,5 %) ET l'ajusté 811/817 = 99,3 % (les 15 équivalents exclus : 12 + 3) côte à côte, JAMAIS fusionnés ; AUCUN tueur affaibli ; (3) LE TEMPS CONSTANT — la preuve STATIQUE de non-interférence sur la notation liftée (la taint du secret — LES DONNÉES pointées, jamais le pointeur — propagée par la notation, les branches AUX DRAPEAUX suivis, les adresses calculées confrontées) : les DIX familles crypto PROUVÉES (0 branche taintée, 0 adresse taintée), le contrôle négatif (le bloc fautif branchant sur l'octet de clé) ATTRAPÉ ; (4) LA PREUVE CF3 MÉCANISÉE en z3 — L'ASSISTANT INDÉPENDANT de l'explorateur maison et d'Apalache : le portage règle à règle de CF3.tla (13 règles, l'époque non bornée), l'invariant I1-I4 À LA LETTRE, 14/14 obligations VERTES (la base Init⟹I + le pas par règle, UNSAT de la négation), les certificats SMT2 archivés rejouables, le contrôle négatif (le seuil affaibli à 2) ATTRAPÉ avec le contre-exemple au modèle ; (5) L'ANCRAGE DE TRANSPARENCE — le témoin d'époque ancré au journal de transparence (la chaîne des 3 époques D75/D80/D183 recalculée de la genèse, h_i = sha256(h_{i-1}‖époque‖témoin)), la vérification machine VERT, la réécriture REFUSÉE nommément ANCRAGE-DIVERGENT (le contrôle négatif vécu), le delta au modèle de menace aux deux bords (ce que l'ancrage ajoute : la détection de réécriture et d'omission ; ce qu'il n'ajoute pas : la preuve de publication — le dépôt public la porte) ; (6) LE FUZZING DE COUVERTURE — la feuille pure loupe-13 à 100 % (le corpus saturant + le guidage, la graine 20261120), les blocs de composition mesurés au niveau bloc (58,0/68,7/19,9 % — le gap NOMMÉ : l'état d'app, la voie APP la suivante), ZÉRO crash, ZÉRO violation de canari. **Alternatives rejetées** : la preuve complète des 92 nommés par le modèle de l'OS (hors du labo — jamais deviné) ; la re-qualification muette des 3 tuables (le sweep est la preuve, pas l'affirmation) ; le fuzzing APP au présent (le périmètre nommé AVANT la mesure : la voie suivante, jamais l'angle mort).

## D225 — LE CERTIFICAT DE CRISTALLISATION, LE DOUBLE MOTEUR À L'OUVERTURE, LE RÉGIME ORACLE NATIF (l'instruction bkobf06nu — OPT-07 au journal d'optimisation) : (1) LA VÉRIFICATION INCRÉMENTALE — le graphe de dépendances LU DES NOTATIONS ASSEMBLÉES (les arêtes d'appel : chaque call 0x<adresse> visant le slot d'un autre bloc — jamais déclaré à la main ; loupe-09 → 13 dépendances, loupe-05 → la famille sha, la racine loupe-01 → 5), la vérification FONCTION DU DIFF : un changement au bloc loupe-08 re-vérifie 3 blocs (lui + ses dépendants transitifs loupe-09/10 — 0,05 s) contre 18 la complète (0,31 s), les 15 INCHANGÉS portent leur CERTIFICAT DE CRISTALLISATION (l'empreinte du bloc assemblé ‖ du contrat ‖ de la configuration ‖ de l'identifiant d'oracle, chaînés depuis la genèse TRIADE-CERT-CRIST, la racine SIGNÉE Ed25519 par la clé de test publique — le modèle D214/D222 : le certificat JAMAIS cru, chaîne et signature recalculées à chaque chargement) ; LES TROIS FALSIFICATIONS (le bloc, le contrat, la configuration changés) chacune REFUSÉE nommément CERTIFICAT-DIVERGENT — le rejeu complet forcé ; (2) LE DOUBLE MOTEUR AU CHEMIN CHAUD DE L'OUVERTURE — le volume sous le VRAI qemu-x86_64 1:10.0 (l'extrait sans root, l'empreinte consignée) : le programme d'ouverture (le témoin 196 609 o AU FICHIER ENTIER — le condensé du chemin chaud), 6 relevés en 0,03 s contre l'échantillon Unicorn 20,0 s — DIVERGENCE=0 octet pour octet ; LE COMPTEUR PAR BLOC au hook d'instruction du harnais (la cascade interne comprise : loupe-05 les 196 609 o absorbés), l'écart NOMMÉ : le qemu-user de Debian est bâti SANS CONFIG_PLUGIN (« unknown option 'plugin' » — le compteur plugin/bloc exigera le qemu à plugins du plan) ; LA CLÉ DE MÉMO ÉTENDUE à tout ce qui détermine le résultat (le bloc ‖ l'entrée ‖ LE CONDENSÉ DU FICHIER ENTIER ‖ le contrat ‖ la config ‖ la graine ‖ l'oracle) ; (3) LE RÉGIME ORACLE NATIF — LE TROISIÈME RÉGIME DE PREUVE PRÉPARÉ (le runner.ps1, les scénarios consignés, la signature Ed25519 du témoin — la clé publique au dépôt, la privée au secret du CI, la confrontation au labo fail-closed TEMOIN-DIVERGENT), CE QU'IL ATTRAPE (l'écart émulation/native : l'ABI réelle, l'IAT du vrai chargeur, les feuilles kernel32 réelles) et CE QU'IL N'ATTRAPE PAS (le terrain du développeur, la sûreté à volume au harnais, la mesure de régime à l'horloge contendue — JAMAIS confondu avec le terrain, les résultats NOMMÉS « natif » partout), le contrôle négatif VÉCU (le shim muté REFUSÉ À LA PREMIÈRE LIGNE — EMPREINTE-DIVERGENTE), le delta au modèle de menace aux deux bords consigné ; (4) LA MESURE M4 à la liste fixe inchangée (n=5 par configuration, l'horloge monotone, cette machine) : AVANT médiane 39,2 s [39,2–39,7] · FROID 6,9 s · CHAUD médiane 7,0 s (le run à 29,6 s : L'AUDIT 1/10 VÉCU — le compteur chaîné déclenchant la re-exécution vivante) · le bras C 2,0 s (les contrôles binaires PE exigent Windows — l'écart nommé) — LE RATIO DE RÉGIME 3,5× (le seuil ×10 TENU). **Alternatives rejetées** : le qemu à plugins compilé au labo (la dépendance hors plan — l'écart nommé plutôt que contourné) ; le compteur au lanceur (les appels internes invisibles — le harnais les voit TOUS) ; le natif sans signature (le témoin muet n'est pas une preuve).

## D226 — LES DEUX COULOIRS DE PERFORMANCE (l'instruction 0205wxg5q — OPT-08 au journal d'optimisation) : LE COULOIR A (la parité baseline) — LE CONSTAT SUR PIÈCES : le gcc -O2 des blocs contrôlés N'EMPLOIE PAS SSE2 (le décompte des instructions SIMD dans les .text : 0 — les boucles d'octets GPR du compilateur), la parité se joue au GPR : loupe-13 le scellé 1,07× gcc-O2 (la bibliothèque tenue ÉGALE — les DEUX bras au memcmp SCELLÉ libc-02, le call du bras C repointé au scellé, le même moteur Unicorn, les mêmes vecteurs à la graine 20261120, n=15) ; LA VARIANTE SSE2 BASELINE ÉCRITE EN NOTATION (loupe-13-sse2 à la marge vierge 0xCC00 — AUCUN octet du scellé touché, le modèle OPT-01) : le scan 16 octets à la fois (movdqu + pcmpeqb + pmovmskb — LE BASELINE du x86-64, AUCUNE extension au-delà : la garantie constructeur, AUCUN dispatch requis), le premier octet diffusé SANS pshufb (movd + punpckldq + punpcklqdq — SSSE3 hors baseline, l'interdit), chaque candidat confirmé AU memcmp SCELLÉ (le contrat Q4) : LE ROUND-TRIP 100 %, ZÉRO DIVERGENCE aux 24 vecteurs (les 15 de la mesure + LES 9 BORDS nommés), LA MESURE : 3 928 instructions/op contre 115 292 gcc-O2 — LE RATIO 0,03× (L'OBJECTIF « coût inférieur ou égal à gcc-O2 » TENU avec 31,2× de marge sur le GPR scellé) ; LE COULOIR B (les chemins chauds) — LE CONSTAT : LA DESCENTE AES-NI EST DÉJÀ LE SCELLÉ (I3 de tls13-15 : « AES-NI est exigé par le profil win de l'ère » — le scellé chiffre en 26 instructions/bloc, aesenc vécu) ; LA VARIANTE à dispatch CPUID + repli MESURÉE PLUS LENTE (45 contre 26 — le prix du sondage par bloc : LA LEÇON, le dispatch du modèle OPT-01 ne se justifie pas quand L'ÈRE L'EXIGE) ; la variante demeure LA PIÈCE (le FIPS 197 appendice B VERT au modèle Haswell, l'égalité 64/64 au scellé octet pour octet, le repli vécu au modèle par défaut) ; GHASH PCLMULQDQ : LA FRONTIÈRE NOMMÉE I5 (le chantier suivant — mesuré, pas supposé) ; SHA-NI : OPT-01 5,84× consacré ; x25519 : la pertinence TRANCHÉE PAR LA MESURE (O(1)/session — le « selon pertinence » honoré). LA DETTE DE CÉRÉMONIE nommée à la naissance : les variantes vivent en COPIES DE LABORATOIRE aux adresses de marge — l'embarquement exigera la cérémonie d'ère (le sceau-I, la clé hors-ligne — JAMAIS scellé sans le geste du maître). **Alternatives rejetées** : pshufb à la diffusion (SSSE3 — hors baseline, l'interdit du couloir A) ; le dispatch par bloc quand l'ère l'exige (la leçon mesurée) ; la descente x25519 MULX/ADX (la pertinence non fondée par la mesure).

## D227 — LE COÛT EN TOKENS AU-DELÀ D'OPT-05 : LE COMPILATEUR D'ORACLE, LA BIBLIOTHÈQUE DE GABARITS, LA CARTE COMPACTE, LES RATIOS AU PLANCHER (l'instruction uagz3fby7 — OPT-09 au journal d'optimisation ; la campagne aux QUATRE cellules n=18, la graine 20261117, l'ordre identique, le tokenizer natif LU du champ usage) : (1) ÉDITER-H2 REPRODUIT : 18/18 verts, médiane 2 452 [q1 1 740, q3 3 527], réponse 40 — la référence de la vague 8 tenue ; (2) L'AJOUT PAR HUNKS REFUSÉ POUR LA TROISIÈME FOIS : ajouter-H3 (la grammaire v2 + L'EXEMPLE COMPLET de réponse d'ajout — la leçon de la vague 8 appliquée une seconde fois) : 0/18, TOUS HORS-FORMAT (le re-dump du contexte, les labels à deux-points « +.mode_aller: » — le format REFUSÉ DÉFINITIVEMENT en l'état : la voie de l'ajout demeure LA NOTATION COMPLÈTE) ; (3) COMPOSER-G (la cellule NOUVELLE — l'unité composée par héritage scellé : le prompt porte LE CONTRAT + L'INDEX des appelés scellés avec leurs adresses du plan — la bibliothèque de gabarits) : 3/18 verts (les round-trip divergents dominent — le modèle écrit des labels et des directives), médiane 4 846 contre ajouter-A2 5 079 : LE GAIN ~4,5 % — H4 FALSIFIÉE en sa direction (l'héritage déclaré n'achète PAS la réponse : le domaine composait DÉJÀ par appels — la bibliothèque formalise la pratique, le gain est dans l'ORACLE et la VÉRIFICATION, pas dans l'émission) ; (4) LOCALISER-P REPRODUIT : 18/18 CONFORMES, médiane 1 103, réponse 52 — le pointeur seul (OPT-04 adopté D222) TENU à l'identique de la re-mesure RQ2 ; (5) LE COMPILATEUR D'ORACLE DÉTERMINISTE : le gabarit structuré (la forme machine des specs I — loupe-02/13/16) → le code d'oracle GÉNÉRÉ PAR SCRIPT, zéro token LLM, l'empreinte consignée par session, DÉRIVÉ DE I jamais de B : 968 tokens SUPPRIMÉS aux 3 unités (323/unité — la mesure : la longueur cl100k du code généré) ; (6) LES RATIOS AU PLANCHER (la méthode NOMMÉE : éditer — la paire de lignes du diff réel ; localiser — le pointeur littéral ; ajouter/composer — le corps du bloc, le plancher HAUT) : éditer-H2 136,2× (le matériau relu domine), localiser-P 38,0×, ajouter-H3 4,1×, composer-G 2,9× — la convention de périmètre : les trois champs (matériau, prose, réponse) consignés séparément, jamais fusionnés. **Alternatives rejetées** : l'ajout par hunks une quatrième grammaire (trois refus consignés — la voie demeurée : la notation complète) ; le plancher bas du diff pour l'ajout (toute réponse DOIT porter le corps — le plancher HAUT honnête).

## D228 — LE TABLEAU DE BORD DES QUATRE AXES ET LA COHÉRENCE DU PACK v0.20.0 (l'instruction h0mq0s2m6) : LE TABLEAU DE BORD GÉNÉRÉ depuis les pièces brutes (chaque valeur SOURCÉE : les CSV des ateliers, les journaux — jamais tapée à la main, chaque ratio RECALCULÉ, le linter le re-vérifie au build), L'ORDRE LEXICOGRAPHIQUE EXPLICITE (Sécurité > Performance > Optimisation > Coût en tokens — AUCUNE compensation entre les rangs, la fonction objectif du protocole § 8 PORTÉE au tableau), POUR CHAQUE AXE : la valeur mesurée courante, le PLANCHER IRRÉDUCTIBLE et SA MÉTHODE (la sûreté : les 2 098 tous déchargés ou nommés ; la mutation : 100 % des non-équivalents ; la performance : le bras C à travail égal ; l'optimisation : le hot path mesuré — le journal OPT-NN ; les tokens : la longueur du diff réel), le RATIO d'overhead, la CIBLE et LE STATUT de chaque résidu nommé ; LA SECTION « DISTANCE AU PLANCHER » portée au manuscrit (les ratios par axe, la convention de périmètre obligatoire avant toute comparaison) ; LES MACROS RÉGÉNÉRÉES des journaux vivants (les comptes exacts, la plage de décisions, le DOI concept, les canons) partagées par les CINQ pièces ; L'ALIGNEMENT À L'ÉTAT VÉCU : la spécification v0.15.6 et le Livre du Coffre v1.5 (les références de version périmées corrigées, l'annexe B à la plage réelle, la table des preuves au CF3 mécanisé et à la non-interférence statique, la section nouveautés aux gains de la vague — AUCUNE règle modifiée) ; L'ABSTRACT réécrit en un seul paragraphe à l'état courant v0.20.0 ; LE LINTER INTER-PIÈCES v200 ÉTENDU (les en-têtes, les DOI, les comptes, les ratios, les probabilités — le contrôle négatif vécu : la divergence volontaire REFUSÉE puis retirée) ; LE PACK TRIADE_presentation_v0.20.0.zip : exactement 5 documents PDF régénérés et cohérents, les empreintes sha-256 des cinq pièces consignées dans la présentation et le document de preuves. **Alternatives rejetées** : le tableau tapé à la main (le script fait foi — la source unique des pièces brutes) ; la fusion des scores (le brut ET l'ajusté côte à côte, jamais fusionnés) ; la compensation entre les axes (l'ordre lexicographique l'interdit).

## D229 — LA VAGUE 10 EXÉCUTÉE : LES SIX INSTRUCTIONS À LEURS PIÈCES (1e2vq7rtw, 3a91o5whb, 8z4hj76w4, ifqm1d1i4, mqf258e4l, rgttyp8bj ; les plans gelés AVANT toute mesure — le commit 951e79b précède la première donnée, les empreintes sha256 consignées à EMPREINTES-PLANS-VAGUE10.txt : PLAN-3A91O5WHB b94110c1…, PLAN-8Z4HJ76W4 68d48800…, PLAN-IFQM1D1I4 658255cd…, PLAN-MQF258E4L 7e7e5571…, PLAN-1E2VQ7RTW 39b88813…, PLAN-RGTTYP8BJ c6c5e768…) : la re-mesure SSE2 à la FAUTE NOMMÉE (D230), le troisième bras C+G (D231), les gardes à 100 % déchargé-ou-gardé et la non-interférence étendue (D232), la fenêtre de relecture de l'édition (D233), la réconciliation abstract/corps/tableaux et le registre neutre portés à l'édition v0.21.0 (D234). **Alternatives rejetées** : l'exécution sans plans gelés (la règle R11 — jamais) ; la fabrication des pièces de terrain absentes (M3, les témoins signés, la seconde machine — LES GAPS NOMMÉS, jamais simulés).

## D230 — LA FAUTE SSE2 NOMMÉE ET LA RE-MESURE AUX BASELINES ÉQUITABLES (l'instruction 8z4hj76w4) : LA FAUTE — la variante SSE2 de la vague 9 diffuser le motif de QUATRE octets (movd+punpckldq+punpcklqdq : deux shuffles) au lieu du PREMIER octet (la chaîne complète de QUATRE shuffles) : 406/564 occurrences plantées MANQUÉES (la différentielle plantée differenciel_plante.py) — la confrontation vague 9 (24 vecteurs aux motifs aléatoires ABSENTS des tampons) ne pouvait PAS la voir : l'épreuve n'exerçait AUCUNE occurrence, l'écart de l'épreuve nommé ; LA CORRECTION v2 (208 o à la marge 0xCC00, round-trip 100 %, ZÉRO divergence aux 88 vecteurs — 24 convention + 64 plantées aux alignements 0-63, le contrôle négatif du déplacement muté ATTRAPÉ) ; LES INSTRUCTIONS (Unicorn, la bibliothèque tenue égale) : v2 4 087/op · le scellé GPR 124 772 · gcc-O2 115 422 · gcc-O3 116 551 · gcc-O3-msse2 116 430 — LE CONSTAT DU COMPILATEUR : AUCUN SIMD émis sur la source naturelle à aucun niveau -O (la boucle autour du memcmp opaque invectorisable : la baseline vectorisée du compilateur N'EXISTE PAS pour cette source) ; LE COULOIR B : LE CPUID HISSÉ hors de la boucle par bloc (45 → 34,4 instructions/bloc, la parité exacte avec le scellé en flot à carriage égal — le sondage payé une fois par flot) ; LE TEMPS RÉEL sur matériel (RDTSCP, cœur 1 fixé, 3 200 MHz, constant_tsc, n=20) : la v2 833 cycles [IQR 15] aux 4096/16 ABSENTS contre gcc-O2 16 040 · gcc-O3 16 046 · le scellé GPR 18 227 · l'idiome memchr+memcmp 561 · memmem 933 — LA VARIANTE SSE2 vit DANS LA CLASSE des primitives SIMD de la libc (1,6× au-dessus de l'idiome memchr, 1,1× au-dessous de memmem) : le récit 0,03× portait le compte d'instructions, le temps réel le relativise NOMMÉ ; LA LIMITE : UNE SEULE MACHINE au bac (≥2 machines, témoins signés — attendent le geste du maître, jamais simulés). **Alternatives rejetées** : garder la v1 fautive en mesurant autour (la faute se nomme et se corrige — jamais contournée) ; la baseline vectorielle simulée sous émulation (le memchr scellé n'existe pas — la borne nommée, jamais comblée en silence).

## D231 — LE TROISIÈME BRAS C+G : L'EFFET NOTATION ISOLÉ DE LA GOUVERNANCE SEULE (l'instruction 3a91o5whb, le plan pré-enregistré sha256 b94110c1… AVANT toute mesure) : le C gcc-O2 RECEVANT la gouvernance TRIADE complète (les intentions signées Ed25519, la cristallisation chaînée depuis la genèse, l'oracle dérivé de I, le kit au gabarit), les SIX unités D210 en ordre stratifié par famille ; LA MESURE M4 aux TROIS bras sur LA MÊME machine (n=5 par bras, la liste fixe, l'horloge monotone) : T 39,24 s [39,05-39,28] · C 1,95 s · C+G 2,16 s — L'EFFET GOUVERNANCE C+G−C = 215 ms (1,11×) ; L'EFFET NOTATION ISOLÉ T−C+G = 37,07 s PAR SESSION (18,1×) : le bras C+G porte LA MÊME GOUVERNANCE que T, l'écart restant EST LA NOTATION — les preuves qu'elle exige (les DOUZE rebuilds concurrents, les round-trips d'octets, la recomposition du plan) jamais demandées au bras compilé ; LOUPE-05 LA SIXIÈME UNITÉ CLOSE SUR SON ROUGE À LA CAP : trois échappées comptées et nommées (la composition externe, la table K fautive ATTRAPÉE par le juge hashlib 0/3 FIPS, la régression puis la réponse tronquée à la limite de complétion) — le précédent de campagne (la quatrième unité close sur son rouge) reconduit ; LE SCRIPT DE RÉCONCILIATION : chaque total recalculé des JSON bruts, ZÉRO écart (le bras T : l'écart admis ~50 ms de la comptabilité des empreintes ATTRIBUÉ) ; LE CONTRÔLE NÉGATIF : la faute de rig injectée (+500 ms DANS UNE COPIE) ATTRAPÉE et attribuée au premier nom ; M2 (l'appel de génération au gabarit contrat+mécanisme, n=6) : médiane 2 619 [2 141-3 480] natifs ; M3 NON MESURÉ EN LABO (le terrain au geste du maître — jamais un chiffre inventé). **Alternatives rejetées** : la fabrication du M3 de terrain (jamais) ; le bras C+G sans gouvernance réelle (l'identité du bras EST la gouvernance — sinon c'est le bras C).

## D232 — LES 92 ACCÈS À 100 % DÉCHARGÉ-OU-GARDÉ + LA NON-INTERFÉRENCE ÉTENDUE ET LA SOUNDNESS DU LIFTER (l'instruction ifqm1d1i4) : LA RE-CLASSIFICATION INTÉGRALE — 2 098 accès = STATIQUE-SOUND 2 040 (pile/médiés/constants/plan-fixe/plan-garde/contrat-boucle + 34 LEA relationnels — les calculs d'adresse sans déréférence, la relation usages→sites dressée) + GARDÉS 58 (la garde runtime dérivée de l'invariant externe NOMMÉ par accès : le champ du plan / le contrat de l'appelant / l'OS) — 100 % DÉCHARGÉ-OU-GARDÉ, chaque accès étiqueté au gardes_v210.csv, HORS-CADRE 0 ; LA PREUVE : 58/58 certificats UNSAT (z3 : la garde ∧ l'invariant ⇒ l'adresse ∈ zone) ; LA FALSIFICATION : 58/58 gardes — l'invariant VIOLÉ (l'adresse effective aux deux bords de la zone, la face index au-delà) ATTRAPÉ par le chemin de refus, l'adresse honnête ADMISE ; LA NON-INTERFÉRENCE ÉTENDUE à x25519 (tls13-13 le scalaire, tls13-14 la clé privée) et md5 (loupe-06 — le secret = LE CONTENU du fichier : la fenêtre au plan, le contenu tainté par le couplage libc-01, le tampon de bloc 64 o marqué, les compteurs publics demeurés publics) : 13 BLOCS PROUVÉS, SEPT familles nommées (sha256 01-03, hmac 05, hkdf 06-07, x25519 13-14, aes 15-16, gcm 18-19, md5 loupe-06), les blocs non couverts NOMMÉS (04, 08, 17) ; LA SOUNDNESS DU LIFTER : le round-trip IR↔notation 13/13 ZÉRO divergence, le contrôle négatif (l'octet muté par ENCODAGE ALTERNATIF xor 31C0→33C0 — la sémantique identique, l'octet différent) ATTRAPÉ à la première divergence ; LA REQUALIFICATION : « PROUVÉE » devient « PROUVÉE SOUS L'HYPOTHÈSE DE SOUNDNESS DU LIFTER » — l'hypothèse nommée en clair, vérifiée par le round-trip, jamais confondue avec une preuve sans hypothèse ; LE HASH DE TRACE TEMPS-CONSTANT RECONDUIT (l'audit structurel non borné : 11 protocoles VERT, 2 écarts nommés — identique au record). **Alternatives rejetées** : la garde muette (chaque garde porte sa preuve ET sa falsification) ; la couverture annoncée sans décompte (EN BLOCS et EN FAMILLES, les trous nommés).

## D233 — LA FENÊTRE DE RELECTURE DE L'OPÉRATION ÉDITER (l'instruction mqf258e4l — OPT-10 au journal d'optimisation, le plan gelé sha256 7e7e5571…) : LE MODE F2 — ±12 lignes de notation autour de la cible (VERBATIM, les ancres du format hunk demeurent des lignes exactes), la consigne verbatim, LE FORMAT, L'EMPREINTE sha256 de la notation complète posée au prompt (LA GARDE : le client recoupe l'empreinte du cache AVANT l'application — CONTEXTE-DIVERGENT sinon), le reste de la notation en cache de session ; LA MESURE (n=18, la graine 20261117, le CLI z-ai, le champ usage lu, 36 appels journalisés) : AVANT éditer-H2 médiane 2 452 [1 839-3 470] == LE RECORD de la vague 9 reproduit, réponse 40, 17/18 verts + UN REFUS NOMMÉ CONTEXTE-DIVERGENT (le modèle a varié, le client a refusé — fail-closed vécu, jamais re-tirée) ; APRÈS éditer-F2 18/18 VERTS, médiane 1 146 [1 135-1 175], réponse 40 ; LA DÉCOMPOSITION cl100k : le matériau relu 1 684 → 239 (LA FENÊTRE porte le gain ×7,0) ; la prose 866 — LA PROSE DOMINE DÉSORMAIS (le prochain levier nommé : la grammaire du format, pas la notation) ; LA RE-TOKENISATION INDÉPENDANTE : écart max 0 aux 36 échanges (±1 exigé) ; LE RATIO AU PLANCHER : 136,2× → 63,6× natif ; L'HYPOTHÈSE H-F1 PARTIELLEMENT FALSIFIÉE (l'ordre de grandeur du total ne vit pas : 2,1×, pas 10× — la prose demeure) ; LES QUATRE REFUS DU POINTEUR re-roulés : 5/5 VERT (HORS-FORMAT, POINTEUR-INCONNU, EMPREINTE-DIVERGENTE, EXPANSION-DIVERGENTE — l'exigence de l'instruction tenue) ; le round-trip 100 % aux 36 confrontations. **Alternatives rejetées** : le re-tirage du REFUS nommé (le refus est l'issue honnête — jamais re-tirée) ; la fenêtre sans garde d'empreinte (l'expansion fail-closed exigée).

## D234 — LA RÉCONCILIATION DU SCORE, DU RATIO ET DE L'AXE + LE REGISTRE NEUTRE : L'ÉDITION v0.21.0 (les instructions 1e2vq7rtw et rgttyp8bj) : L'ABSTRACT ALIGNÉ à l'état courant — 811/817 = 99,3 % (les 15 équivalents prouvés, les 6 survivants non équivalents) à côté du brut 811/832 = 97,5 % (jamais fusionnés) ; LE RATIO M4 RECALCULÉ des médianes non arrondies (6,912/2,056 = 3,362 → 3,4×) PARTOUT où le courant est cité (les valeurs historiques datées demeurées datées) ; L'AXE TOKEN « AJOUTER » RAPPORTÉ au coût opérationnel (la notation complète, le canon D222 : 3 674) — le format refusé 6 874 demeuré NÉ AU BORD (les trois refus datés, jamais rapportés comme coût) ; LE LINTER v210 ÉTENDU À LA COHÉRENCE INTERNE (abstract ↔ corps ↔ tableaux du MÊME document — le score, le ratio, les canons tokens aux trois bords, le contrôle négatif vécu) ; LE REGISTRE NEUTRE — le lexique ritualiste remplacé (le lot d'instructions pour la vague, la décision explicite du développeur pour le geste, les critères satisfaits pour TENU, le rapport de coûts pour la marge), les majuscules d'emphase retirées de la prose (les pièces verbatim demeurées octet pour octet), CHAQUE TERME MAISON DÉFINI UNE FOIS puis employé sobrement, LA TRANSPARENCE INTACTE (les falsifications, retraits, échecs et GAPS demeurés) ; AUCUNE valeur numérique modifiée hors la réconciliation documentée ; AUCUNE revendication renforcée ; les empreintes des scellés inchangées (14/14). **Alternatives rejetées** : la réconciliation silencieuse (chaque valeur changée est nommée et sourcée) ; le registre promotionnel (la sobriété scientifique exigée par l'instruction).

## D235 — LES COULOIRS SIMD À LA MARGE : L'HYBRIDE MEMCHR+MEMCMP, L'AVX2 À DISPATCH ET REPLI, LE SHA-NI AU CORPS NATIF (l'instruction fnvan0zes, le plan pré-enregistré sha256 ebbfce71865d2ae8… AVANT toute mesure) : LA BATTERIE ÉLARGIE 559 vecteurs (la queue de tampon au dernier bloc de 16 CHAQUE ALIGNEMENT, les chevauchants aux périodes 1-4, les longueurs 1-33 octets aux bornes du vecteur et du masque, les franchissements de page, les multi-occurrences, 512 property-based à la graine 20261120) — L'HYBRIDE 559/559 ZÉRO DIVERGENCE (Unicorn ET natif), LE REPLI SSE2 DE L'AVX2 559/559 AU DISPATCH PATCHÉ (jamais un chemin mort), LE SHA-NI 256/256 CONTRE LE SCELLÉ GPR (le refus de contrat lm=33 attendu -5 vécu et admis au bord) ; LE CONTRÔLE NÉGATIF vécu aux deux faces (le motif muté suivi au juge, la notation mutée divergente au premier vecteur) ; LE GESTE : l'hybride 704 cycles [52] (LE GAIN 25,9× sur le scellé 18 226 — DANS LA CLASSE des primitives SIMD libc, 1,25× au-dessus de l'idiome memchr 561), le SHA-NI corps 128,5 cycles/bloc [6] (LE GAIN 6,5× sur le scellé 832/bloc), l'AVX2 dominé par le sondage au bac virtualisé (cpuid(7) ≈ 2 660 cycles la sortie d'hyperviseur, mesurée à part — LE HISSAGE PAR SESSION exigé à l'embarquement, la leçon OPT-01 reconduite) ; LE REX OMISSIF des instructions SHA à l'encodage manuel NOMMÉ (xmm9 lu silencieusement xmm1 — le stade-par-stade contre la référence C vérifiée 256/256 AVANT la notation) ; LES SCELLÉS 14/14 avant et après, la marge vierge, les cellules existantes re-mesurées non régressées ; LES BORNES : UNE SEULE MACHINE, le cpuid virtualisé, Unicorn sans AVX/SHA-NI (les comptes statiques exacts : 146 instructions le chemin AVX2, 57 le repli — jamais une cellule simulée). **Alternatives rejetées** : le dispatch patché sans le repli intégré (un chemin mort n'est jamais livré) ; la cellule Unicorn simulée pour AVX2/SHA-NI (la borne nommée, jamais comblée en silence) ; l'alignement du harnais à -O2 (le codegen du harnais pendait — le rig à -O1, l'écart consigné).

## D236 — LA PURGE DES INSTRUCTIONS DE REMISE D81 : LE SÉQUESTRE 5/3 EST LA GARDE ACTIVE (l'instruction ou6wn6wlv, le plan pré-enregistré sha256 69e0d154a3e986df… AVANT toute modification) : LE SÉQUESTRE D183 VÉCU (D223) ET LE DÉPÔT PUBLIC (D220) rendent les instructions opératoires de remise D81 (« commit, push » de PHRASE-CONTROLE-COFFRE.txt) une FAILLE ACTIVE — leur exécution pousserait la phrase au dépôt public ; LE LIVRE v1.6 (15 remplacements ancrés : §1.4 règle 2 le séquestre + la reconstitution à froid + LE REFUS NOMMÉ ; §2 le récit D81 borné « De D81 au 19 novembre 2026 » au passé ; §6 les trois tables — l'inventaire au seuil-est-la-survie, la frontière AUCUNE PHRASE au dépôt, les rotations par la cérémonie sous séquestre ; §7 la lecture locale jamais commitée ; §8.2 étape 3 la cérémonie de changement ; §8.3 la check-list au manifeste des parts ; §9.2 le remède divergente à la reconstitution à froid ; §11 l'annotation amendée) ET LA SPEC v0.15.7 (11 remplacements ancrés : l'évolution de discipline amendée D223, tab:gardehi, tab:ceremonies, §14.3 la clause ET la restauration post-panne, les annotations des tables versionnées, la correspondance v0.15.7 — aucune règle du protocole modifiée) ; LE GREP EXHAUSTIF : UNE occurrence par pièce, chacune HISTORIQUE-DATÉE (le récit borné au Livre, la colonne v0.5.2 à la spec), ZÉRO prescriptive ; LA SIMULATION DU RUNBOOK §8 au clone de test à phrase publique D105 : les huit étapes mécaniques SANS écriture de dépôt, LE GESTE PIÈGE REFUSÉ AU PREMIER NOM par la garde pre-commit D223, le scan intégral des 513 commits ZÉRO fuite — AUCUN CHEMIN NE COMMIT DE PHRASE ; les scellés 14/14 avant et après (la purge est éditoriale). **Alternatives rejetées** : la réécriture de l'histoire D81 (append-only — les mentions datées demeurent, seules les instructions ACTIVES sont purgées) ; la garde muette (le refus de la réécriture au dépôt porte son nom).

## D237 — LA BOUCLE PORTEUSE AES-NI À 7,09 CYCLES/BLOC, LE CACHE DE ROUND-TRIP 680×, LA CRISTALLISATION INCRÉMENTALE AU GRAPHE RÉEL (l'instruction ahult8jgd, le plan pré-enregistré sha256 6d3e94b2692d79c7… AVANT toute mesure) : LA CIBLE ≤12 CYCLES/BLOC ENVELOPPE COMPRISE ATTEINTE À 7,09 [IQR 0,09] (aux 64 blocs ; 5,10 aux 256) PAR LA V4 INLINE — la restructure au mode d'adressage [base + index*8], le corps aesenc posé dans la boucle : LE GAIN 7,1× sur le flux v2 (50,56), la boucle porteuse rejoint LA CLASSE du scellé appelé par le compilateur (7,62) — LA FORME DU PORTEUR N'EST PLUS LA LIMITE ; LES V3 NOMMÉES (la table 53,11, le déroulé 53,17 : la précalcule seule NE BRISE PAS la chaîne de dépendance — le levier est le mode d'adressage indépendant par bloc, l'écart nommé) ; LA PARITÉ INTÉGRALE (le calendrier FIPS 197 par le scellé, la différentielle 256/256 octet pour octet aux neuf formes, le contrôle négatif ATTRAPÉ, la borne fail-closed) ; LE CACHE DE ROUND-TRIP : la clé sha256(notation || moteur || profil), le hit sans ré-exécution — 680,6× à l'ouverture, le contrôle négatif double, la sensibilité aux trois constituants ; LA CRISTALLISATION INCRÉMENTALE : la fermeture transitive du diff (−54 % au diff réel), L'AUDIT 1/10 UN FILET PROBABILISTE NOMMÉ (le cristal empoisonné démontré : 9,5 % par tirage — jamais une preuve, la semence full-card demeure la garantie) ; LA DÉCOMPOSITION DES 37 s : les oracles 81 % du total, la réconciliation à 7 ms — le recoupement avec le bras C+G+ (oracles égaux : 0,51 s) tranche le coût du régime. **Alternatives rejetées** : la table d'adresses seule (mesurée — ne brise pas la dépendance) ; le cache sans re-vérification fail-closed (tout écart de clé = la reprise complète) ; l'incrément sans audit maintenu (la garantie statistique demeure).

## D238 — LE QUATRIÈME BRAS C+G+ : L'EFFET NOTATION PROPRE CONFIRMÉ, LA VENTILATION TROIS-EFFETS (l'instruction 3lmyfb2xa, le plan pré-enregistré sha256 c2a484e720ba44e8… AVANT toute mesure) : LE BRAS C+G+ CONSTRUIT (le C gcc-O2 recevant la gouvernance ET le régime de vérification complet du bras T — les rebuilds ×10 confrontés en octets DOCUMENTÉS comme l'équivalent compilé du round-trip, jamais confondus ; les volumes oracle ÉGAUX comptés par unité ; la recomposition du plan) ; LA MESURE aux QUATRE bras (n=5, l'ordre alterné T→C+G+→C+G→C, l'horloge monotone) : T 39,39 · C+G+ 18,68 · C+G 2,18 · C 1,97 — (T−C+G+) = 20,72 s = 55,7 % de (T−C+G) : **> 30 %, H-CGP2 CONFIRMÉE** — l'effet notation propre EST RÉEL à la valeur mesurée, la requalification « effet régime de vérification » REJETÉE ; LA VENTILATION TROIS-EFFETS publiée (notation propre 20,72 s / régime de vérification 16,50 s / gouvernance 0,213 s — somme exacte à T−C) ; LA DÉCOMPOSITION du bras C+G+ (rebuilds 84,9 %, oracles 2,7 %) RECROISÉE au bras T (oracles 33,48 s vs 0,51 s aux volumes égaux : la différence vit dans la nature des épreuves — les re-exécutions vivantes de la notation) ; la réconciliation 20/20 aux tolérances nommées ; le contrôle négatif double ATTRAPÉ et ATTRIBUÉ (0 faux positif) ; les scellés 14/14. **Alternatives rejetées** : la requalification automatique (la règle ≤30 % tranche — la mesure décide, pas le récit) ; le bras C+G+ aux volumes réduits (l'égalité des volumes EST l'identité du bras).

## D239 — LA SOUNDNESS DU LIFTER VALIDÉE AU DOMAINE, H SECRET COUVERT, LA NON-INTERFÉRENCE AUX SEIZE BLOCS (l'instruction hrbdfy6i4, le plan pré-enregistré sha256 70616ffff0d77513… AVANT toute mesure) : LA MÉTHODE EXACTE (les écritures au diff, LES LECTURES À LA SENTINELLE DIFFÉRENTIELLE — le premier passage artefactuel sur rflags consigné et remplacé) ; LE CORPUS : 942 encodages distincts des blocs confrontés — ZÉRO DIVERGENCE (la soundness tenue sur le domaine), 14 sur-déclarations bénignes ; LE CORPUS MUTANT : 7 769 mutants confrontés, 155 divergences TOUTES HORS VOCABULAIRE (test mem×reg, enter, I/O, setcc mem, bt, pushfq — la répartition publiée) : LA GARDE — le lifter déclare sa soundness AU DOMAINE VALIDÉ et REFUSE toute classe non modélisée (fail-closed) ; LE CONTRÔLE NÉGATIF (le lifter muté) ATTRAPÉ aux deux directions ; LE STATUT DE H : LA VOIE FORTE — tls13-17 couvert avec H (= E_K(0)) tainté à P3, LE TAINT NE TACHE NI BRANCHE NI ADRESSE (la déclaration « public » eût exigé la même preuve — la couverture directe la rend inutile) ; LA COUVERTURE ÉTENDUE : tls13-04 (LE MODÈLE AFFINÉ — l'état H[0..7] secret, la longueur publique : la branche du bourrage lit la LONGUEUR, nommée) et tls13-08 (P1 le secret) ; LA RE-DÉCHARGE : 16/16 BLOCS PROUVÉS, le contrôle négatif ATTRAPÉ, le round-trip 16/16, LA COUVERTURE EN BLOCS ET FAMILLES (sept familles) AVEC LES TROUS NOMMÉS (13 blocs tls13 jamais couverts, jamais annoncés). **Alternatives rejetées** : le modèle au contexte entier pour tls13-04 (trop grossier — il tache la métadonnée publique) ; la déclaration « H public » (la voie faible — la couverture directe tient sans justification à porter) ; les 155 divergences mutantes tuées (chacune nommée — elles dessinent la frontière du domaine).

## D240 — LES SIX KITS PRÉ-ENREGISTRÉS DES LIGNES « AWAITING » : HASHÉS AVANT TOUTE MESURE, AUCUN RÉSULTAT PRODUIT (l'instruction l4nnwqlld, le plan pré-enregistré sha256 bf7126ff9a986ba0… AVANT toute livraison) : LES SIX KITS LIVRÉS — (1) FENCE.I SUR CARTE RV64 PHYSIQUE (le scénario M7 retargeté, la sonde à deux bras [fence.i / sans — l'observation], les critères C1-C5 mesurés, la grille de témoin signé) ; (2) LOUPE TROISIÈME MACHINE (T0→T7+S0 intégral, l'empreinte CPU et la fréquence exigées au témoin) ; (3) DUDECT n≥10 par N∈{60,200,400} sur ≥2 machines (les quatre cibles, L'INVESTIGATION DES PICS À N=200 PRÉ-ENREGISTRÉE — trois causes testables à leur test discriminant, la règle de jugement Welch gelée, L'AGRÉGATEUR FAIL-CLOSED : tout run manquant = REFUS, jamais d'agrégat partiel) ; (4) LA CAMPAGNE H7 À RANDOMISATION STRATIFIÉE (le plan de puissance dérivé des campagnes D204/D210 : 14 strates fail-closed, α=0,05 puissance 0,8, la graine 20261120, le contraste garanti dans chaque strate) ; (5) LE SECOND ANNOTATEUR (la grille F/L, les huit exemples étalonnés, LE CALCULATEUR κ AUTOTESTÉ — le cas exact +0,64 à n=50 par construction, la règle κ≥0,61 ET n≥50, l'arbitrage) ; (6) LE MODÈLE CF3 EN TAMARIN (CF3.spthy : les quatre actions, trois lemmas + deux témoins, LA RÈGLE DE RESTRICTION nommée — l'attaquant Dolev-Yao au seuil des parts) ; LES TRENTE EMPREINTES sha256 consignées à EMPREINTES-KITS.txt AVANT la remise ; LES AUTOTESTS 57/57 VERTS (l'agrégateur refusant le run manquant, le κ exact, la randomisation déterministe et contrastée) ; TAMARIN NON INSTALLÉ AU BAC — LE GAP NOMMÉ (la vérification au geste du maître au poste réel) ; LA TABLE DES STATUTS INCHANGÉE (aucun témoignage recoupé, aucun résultat produit — la règle de l'instruction tenue). **Alternatives rejetées** : la production d'un résultat sans le geste du maître (jamais) ; l'agrégat partiel (fail-closed) ; la randomisation simple (le contraste d'ordre exige la stratification).

## D241 — LA PROSE SAISIE AUX TROIS OPÉRATIONS : LE GABARIT VERSIONNÉ (−39,1 %), LE LOCALISER HIÉRARCHIQUE (−40,5 %), L'AJOUT PAR SQUELETTE (−28,5 %, le gap nommé) (l'instruction o5apue194, le plan pré-enregistré sha256 ea388f511982a808… AVANT toute mesure) : LE GABARIT TPL-EDIT-v1 (le corps vit une fois, l'ID + l'empreinte sha256 + les paramètres littéraux, l'expansion côté client fail-closed — GABARIT-DIVERGENT le refus nommé) : éditer 1 106 → 674 natif (n=18, la graine 20261117, 17/18 verts + UN REFUS CONTEXTE-DIVERGENT jamais re-tiré — la variation au modèle, le MÊME bloc aux deux phases) ; LE LOCALISER-H (l'index grossier aux empreintes courtes puis l'entrée fine — le pointeur exact 18/18) : 1 053 → 627 ; L'AJOUTER-S (le squelette dérivé de I — le cadre ABI, l'agent ne remplit que la logique) : 3 074 → 2 200, la faisabilité 0 → 3 verts SUR 18 — LE GAP NOMMÉ : quinze refus HORS-FORMAT honnêtes (les étiquettes inconnues, les constantes du domaine), le prochain levier le gabarit DU DOMAINE ; LA RE-TOKENISATION à écart max 0 (≤1 exigé) aux 108 échanges ; LE CLIENT 16 VERT aux refus re-roulés ; aucun contrôle retiré (la fenêtre ±12 et l'empreinte sha256 demeurent). **Alternatives rejetées** : le re-tirage des refus (l'issue honnête) ; le gabarit sans empreinte gravée (la garde fail-closed exigée) ; l'annonce de l'ajouter comme résolu (la moitié du chemin — le gap demeure nommé).

## D242 — LE DURCISSEMENT DU COFFRE SUR COPIES DE LABORATOIRE : LA SENTINELLE À L'EMPREINTE LIÉE À LA CLÉ AVANT L'AEAD, V_piège À L'ÉPOQUE, LA CÉRÉMONIE D'AGILITÉ, LE CHANGEMENT SOUS SÉQUESTRE, LA GARDE RAM, L'ANCRAGE, LE FIDO2, LE MODÈLE (l'instruction vr9n3s3l7, le plan pré-enregistré sha256 72f057f5f5108597… AVANT toute modification — aucun coffre réel, aucune phrase réelle, D105 partout) : (a) LA SENTINELLE 5/5 vecteurs — l'empreinte LIÉE À LA CLÉ (HMAC sous K_emp) vérifiée AVANT l'AEAD : la corruption REFUSÉE SANS destruction (le chiffretexte conservé), la falsification à empreinte naïve valide RÉFUTÉE par la liaison à la clé → destruction locale + PV (le piège et les parts intacts), la borne sans-clé consignée ; (b) V_piège = dérivation liée à S_piège ET à l'époque — l'anti-rollback au piège prouvé (l'époque retirée refusée nommément, le piège forgé demeurant BÉNIN) ; (c) LA CÉRÉMONIE DE RE-PARAMÉTRAGE ARGON2 (p_idx versionné, la liste blanche, K_user recalculé — la seule cérémonie qui brise son invariance, nommée) + LE PLANCHER (les phrases faibles refusées, la forte admise à 184 bits) ; (d) LE CHANGEMENT DE PHRASE SOUS SÉQUESTRE (trois parts à froid, la neuve au plancher, l'ancienne inopérante, cinq parts neuves, la garde D223) ; (e) LA GARDE RAM (la spec I + le démonstrateur : mlock, explicit_bzero vérifié octet par octet, PR_SET_DUMPABLE 0 ; les miroirs Windows au terrain) ; (f) L'ANCRAGE DES TÉMOINS (la structure signée, la vérification locale ; la requête réseau AU GESTE du maître) ; (g) LE FIDO2 SIMULÉ (la graine jamais exportée, l'ECDH, la dérivation conforme — le token physique au geste, les vecteurs à l'API exacte : l'écart nommé) ; LE MODÈLE FORMEL : la machine à états de la sentinelle en z3 — QUATRE invariants PROUVÉS (UNSAT), le contrôle négatif nommant la garde. **Alternatives rejetées** : la destruction sur corruption (l'incident se conserve pour l'analyse — jamais) ; l'empreinte naïve sha256 (la liaison à la clé exigée) ; le cof­fre réel approché (D105 partout).

## D243 — L'ÉDITION v0.22.0 NÉE : LES CORRECTIONS SUR PIÈCES (a)-(f) PORTÉES, LE LINTER v220 ÉTENDU À TOUT TOKEN NUMÉRIQUE, LE PACK (la clôture de la vague 11, l'instruction zho5vilpy — le plan gelé sha256 3130c21f31a3fde5… AVANT toute correction) : (a) LA DÉCOMPOSITION MÉMOIRE CORRIGÉE aux preuves — la ligne v0.21.0 « pile 1247 · médiés 0 · … · nommés 92 » sommait à 1750, PAS 2098 : le recompte du CSV brut porte MÉDIÉS 348, la somme 2098 EXACTEMENT — L'ERRATUM NOMMÉ (la valeur « 0 » publiée à la v0.21.0 une erreur, le verbatim historique demeuré octet pour octet, la correction vivant au texte des preuves v0.22.0) ; (b) LES RATIOS PROSE §7 RECALCULÉS À UNE DÉCIMALE (833/561 = 1,5× — publié « 1.6× » ; 16 040/833 = 19,3× — publié « two orders below ») ; (c) LE PLANCHER ÉDITER AU MÊME TOKENIZER : la paire de lignes du diff réel re-tokenisée au champ usage du CLI (médiane 27,5 natif), le ratio natif/natif 674/27,5 = 24,5× — la ligne cl100k historique (63,6×, la convention v0.21.0) DEMEURÉE DATÉE au bord ; (d) LES HEADERS ET VERSIONS PORTÉS (v0.22.0 au running header et au pdftitle, la spec courante v0.15.7, le Livre v1.6, l'état Data availability au DOI 24397623 et aux archives v0.22.0, la plage de l'annexe B à D1-D243, quatorze arbres partout où l'état courant, LA SECTION DE LA ONZIÈME VAGUE à l'historique d'édition) ; (e) LA CONCLUSION RQ2 ALIGNÉE SUR LES FORMATS ADOPTÉS (le pointeur seul D222 à 1 053 raffiné 627, la fenêtre OPT-10 au gabarit versionné 674, le squelette 2 200 — les périmètres antérieurs étiquetés histoire) ; (f) LES VERBATIM INTÉGRAUX (la coupure À LA LIGNE près — la limite de 2 600 caractères qui tronquait « N'ÉMET AUCUN » corrigée, la balise meta charset à la couverture des preuves — le mojibake « â€ » éteint, LA CAUSE du « couloir B : code 1 » NOMMÉE : le sous-processus cpuid_hisse.py mort à l'import pefile au bac de régénération, la mesure re-exécutée et reproduite) ; LE LINTER v220 : L'EXTENSION À TOUT TOKEN NUMÉRIQUE de la prose des cinq pièces (1 686+1 553+557+1 047+183 tokens extraits, chacun confronté aux QUATRE classes — les canons bruts relus des CSV/JSONL/rapports, les arithmétiques dérivées recalculées par code, les historiques datés par édition, la classe structurelle), FAIL-CLOSED, L'AMBIGUÏTÉ FR/EN TRANCHÉE PAR LA LANGUE DE LA PIÈCE (la virgule millier au manuscrit anglais, décimale aux pièces françaises), les comptes des journaux vivants RECALCULÉS des fichiers mêmes, les DOI à la classe structurelle — 52 VERT 0 ROUGE, LE CONTRÔLE NÉGATIF DOUBLE VÉCU (la somme mutée 2 098 → 2 198 au manuscrit ET le compte médiés muté 348 → 338 aux preuves, refusés au premier nom) ; LA DIVERGENCE DU PREMIER PASSAGE ATTRAPÉE PAR LE LINTER (la macro \cgEffetNotationMs portait 37 100, la valeur publiée v0.21.0 est 37 073 — la pièce corrigée, jamais le linter) ; LE PACK TRIADE_presentation_v0.22.0.zip [12 fichiers] relu pièce à pièce au dézippage + LES DEUX ARCHIVES de dépôt (la soumission, le complet aux sources + ateliers + pack). **Alternatives rejetées** : la réécriture du verbatim historique (la ligne fautive v0.21.0 demeurée, l'erratum nommé à côté) ; la correction du linter pour admettre une divergence (jamais — la pièce corrigée) ; la lecture « au hasard » de la virgule FR/EN (la langue de la pièce tranche, chaque token UNE lecture).

## D244 — LA RECOMPOSABILITÉ DES RATIOS PUBLIÉS : LES CANONS NON ARRONDIS EXIGÉS, LE CENSUS 559 SOMMÉ PAR CODE, LE LINTER AUX DEUX CLASSES NOUVELLES (l'instruction 6kbfrpn7k, le plan pré-enregistré sha256 80cc613063d07702… AVANT toute mesure) : L'AUDIT DES SEIZE RATIOS des cinq pièces v0.22.0 — chacun recalculé depuis les valeurs imprimées (le geste du lecteur) et depuis les canons non arrondis lus des JSON/rapports bruts, la tolérance NOMMÉE (0,05 absolu — la demi-unité de la dernière décimale publiée ; 0,5 à l'entier) — PORTE TROIS ROUGES : (1) LE CACHE DE ROUND-TRIP (les imprimés « 283,7 ms → 0,4 ms » laissent le lecteur à ×709,25 contre le publié ×680,6 — le registre historique arrondi à la dixième de milliseconde, le canon non arrondi perdu : LA RE-MESURE AU PROTOCOLE EXACT à la précision µs, atelier-porteuse-ahult8jgd/reprise-6kbfrpn7k/ — le canon 285,725 → 0,418 ms, LE GAIN ×683,6 RECOMPOSÉ DES CANONS IMPRIMÉS EUX-MÊMES, le rapport historique demeuré octet pour octet) ; (2) L'AJOUTER (les imprimés 3 074 → 2 200 laissent le lecteur à −28,43 % contre le publié −28,5 % — les médianes non arrondies du JSONL brut PUBLIÉES : 3 073,5 → 2 199,5, le ratio −28,4 % recompose exactement) ; (3) LE RÉGIME T/C+G (les imprimés 39,24/2,16 laissent le lecteur à 18,2 contre le publié 18,1× — le canon C+G à TROIS DÉCIMALES publié : 2,163 s, 39,24/2,163 = 18,1 recompose) ; LES TREIZE AUTRES RATIOS VERTS. LE CENSUS 559 : la ligne v0.22.0 « 64 + 3 + 4 + 13 + 3 + 8 + 512 » sommait à 607 — le générateur re-exécuté PAR CODE porte 16 queue-16 + 3 queue-fin + 4 chevauchants + 13 longueurs + 3 pages + 8 multi + 512 property-based = 559 EXACTEMENT (l'erratrum nommé, la ligne qui recompose portée au §7 et au rapport-corridors). L'ÉTIQUETTE DES MÉDIANES PAR POSTE : « la somme des médianes n'est pas la médiane des sommes ; réconciliation par run au registre » — Σ posts C+G+ 18,672 vs 18,678, T 39,405 vs 39,393 (les médianes par run des m4-*.json : T 39,3930 · C+G+ 18,6780 · C+G 2,1810 · C 1,9680) — la réconciliation 20/20 par run DEMEURE la preuve d'exactitude. LE LINTER v230 (engendré de v220 par remplacements ancrés, le créateur committé — la leçon D97) : LA CLASSE RATIOS (douze ratios confrontés au recalcul depuis les imprimés, tolérance nommée) ET LA CLASSE ÉTIQUETTES (les adoptés = les canons courants 1 053/674/2 200 ; chaque nombre historique daté de son périmètre), LES DEUX CONTRÔLES NÉGATIFS plantés (le ratio muté −28,4 → −28,5 REFUSÉ ; l'étiquette « adopté » sur le nombre historique 1~103 REFUSÉE). LE RÉSUMÉ FRANÇAIS ALIGNÉ SUR L'ABSTRACT aux corrections de l'édition. **Alternatives rejetées** : dériver le canon du ratio (l'envers exact de la recomposabilité — le canon re-lu ou re-mesuré, jamais déduit) ; publier le gain arrondi sans le canon (la divergence resterait invisible au lecteur) ; la correction des rapports historiques (le verbatim demeure, l'erratum vit au texte des preuves).

## D245 — L'ERRATUM DE LA PURGE D81 : « ZÉRO PRESCRIPTIVE » EXACTE AU PÉRIMÈTRE DU GREP, INEXACTE AU PÉRIMÈTRE SÉMANTIQUE — LA CAUSE NOMMÉE, LA PURGE AUJOURD'HUI EXACTE (l'instruction 0uug27teo, le plan pré-enregistré sha256 38627e24a8e5adb9… AVANT toute modification) : LA REVENDICATION de ou6wn6wlv (D236) était exacte AU PÉRIMÈTRE DU GREP (le motif « PHRASE-CONTROLE », le nom de fichier) et INEXACTE AU PÉRIMÈTRE SÉMANTIQUE : SEPT résidus prescriptifs de la garde D81 vivaient encore au Livre v1.6 (l'annexe C dernière FAQ « posez la phrase courante dans le fichier-remise, commit, push » ; §7.3 étape 1 « le fichier AVANT tout » ; §9.2 « vérifiez le fichier-remise » ; Tableau 1 colonne CF1 ; le glossaire « relève ») et à la spec v0.15.7 (Tableau 13 colonne CF1 « le fichier est la remise » ; Tableau 16 « Dépôt git » ; §14.3 la contrepartie « la phrase vit sur le Drive partagé par lien ») ; LA CAUSE RACINE NOMMÉE : le motif du linter dérivait du NOM DE FICHIER, pas de l'INTENTION de la garde (écrire la phrase au dépôt). LA PURGE : 13 remplacements ancrés vécus (REFUS si une ancre manque) — chaque résidu remplacé par LA GARDE ACTIVE D223 (le séquestre 5/3, la reconstitution à froid de TROIS parts, la phrase en AUCUN dépôt, le refus nommé de la réécriture), PUIS 4 annotations des contextes historiques datés (les récits de terrain du 31/10, la chronologie, la FAQ — « la garde d'époque, amendée D223 », DEMEURÉS INTACTS) ; LES CORRECTIONS AU PASSAGE : la couverture du Livre « Version 1.3 » → v1.6 (et TROIS traces périmées de la v1.4 jamais régénérée : la spec courante v0.15.5 → v0.15.7, la révision D218 → D236, le pied de couverture), l'avant-propos « v1.3 / v0.15.2 » → v1.6 / v0.15.7, LA PHRASE TRONQUÉE du §2.3 refermée (la parenthèse jamais refermée), le titre PDF du merge v1.4 → v1.6, l'ordre chronologique du Tableau 13 rétabli (la garde d'époque D81, l'amende D223 datée du 19 novembre 2026 — les époques en ordre). LES DEUX PDF RECONSTRUITS (tectonic, la couverture weasyprint) : Livre final.pdf 4bf227a8e6f5b447… [29 p.] · spec main.pdf 3fd1aba1519e31cf… — empreintes consignées. LA VÉRIFICATION : (1) le grep sémantique élargi aux deux pièces régénérées : ZÉRO occurrence prescriptive, chaque occurrence restante classée HISTORIQUE-DATÉE à la table nommée (12 occurrences classées) ; (2) simuler_runbook.py REJOUÉ au clone à phrase publique D105 : 8 étapes sans écriture, LE GESTE PIÈGE REFUSÉ AU PREMIER NOM, le scan intégral des blobs — 0 objet portant la phrase-marqueur sur 528 commits ; (3) le fichier-phrase PHRASE-CONTROLE-COFFRE.txt ABSENT de HEAD (supprimé à e433d3e, la rotation D223 — l'historique daté demeure, inopérant) ; (4) le linter v230 : le contrôle D81 ÉTENDU au motif sémantique (fichier-remise · remise D81 · le fichier AVANT tout · PHRASE-CONTROLE, à proximité d'un verbe d'écriture de dépôt ou d'un impératif prescriptif), la whitelist aux marqueurs D'ÉPOQUE (le « D223 » nu n'admet rien), LE CONTRÔLE NÉGATIF VÉCU : la phrase prescriptive synthétique réintroduite à la copie REFUSÉE au premier nom ; (5) le diff des PDF : les zones ancrées seules (la couverture régénérée porte les versions courantes). **Alternatives rejetées** : la réécriture des récits historiques (la transparence intacte — l'annotation, jamais l'effacement) ; le motif sémantique sans whitelist (les dix occurrences historiques datées eussent été rouges) ; le « D223 » nu comme whitelist (la garde nommée n'est pas une date — le marqueur d'époque exigé).

## D246 — LA MACHINERY DE CONFORMITÉ GÉNÉRATIVE : 30 000 TRACES ZÉRO DIVERGENCE AUX TROIS GRAINES, LE MODÈLE z3 ÉTENDU AUX SIX INVARIANTS, LA GRILLE DE RÉCEPTION FAIL-CLOSED (l'instruction alhmpl35u, le plan pré-enregistré sha256 7644a7874815f924… AVANT toute exécution) : LA CONCEPTION (nommée) : chaque trace construit un conteneur honnête par le CONSTRUCTEUR INTACT de la sentinelle durcie (coffre_labo.py de vr9n3s3l7, jamais modifié), applique le scénario, exécute LA SENTINELLE INTACTE — le verdict classé aux noms du protocole confronté à la règle abstraite ; K_user dérivé UNE fois par la VRAIE Argon2id du labo (l'objet du test est la sentinelle, pas la dérivation) ; la campagne AU TMPFS (le fsync n'y mesure pas la sentinelle). LES HUIT CHEMINS D'ÉCHEC couverts : la corruption sans destruction, la falsification à empreinte naïve valide → destruction+PV, le nonce altéré après empreinte verte, le piège périmé d'époque, le retour en arrière, la phrase erronée bénigne, la phrase faible au plancher, l'honnête ; LE RÉSULTAT : 1 250 traces par règle par graine (les comptes lus des journaux), ZÉRO DIVERGENCE, la réduction ddmin jamais requise (la procédure vit au code), LE REPLAY BIT-IDENTIQUE deux fois (le digest des verdicts ET l'état final du générateur — la machine classe-déterministe, l'état prouve les tirages distincts : dd3f106f65-4b84cbb58b / -dc9f2cba20 / -2a13cd581d). L'ÉCART DU PREMIER PASSAGE NOMMÉ : 225-236 « divergences » toutes de la DONNÉE DE TEST fautive (« 123456789abc » ADMISE à 62 bits par l'estimateur honnête — le plancher qui admet n'est pas une divergence) ; LA PIÈCE (la donnée de test) CORRIGÉE, jamais l'implémentation ni le modèle. LE MODÈLE z3 ÉTENDU : la machine aux DEUX PORTES NEUVES (PLANCHER ≥ 60 bits, ÉPOQUE l'anti-rollback) et aux états terminaux ABSORBANTS ; LES SIX INVARIANTS PROUVÉS (UNSAT) — I1 la corruption → refus sans destruction, I2 OUVERT exige les deux vérifications aux gardes réelles, I3 le plancher sous 60, I4 la falsification → PV, I5 (NEUF) l'époque périmée jamais à l'empreinte, I6 (NEUF) l'ordre des quatre portes ; LE CONTRÔLE NÉGATIF : la machine nue SAT (la preuve vit aux axiomes) ; l'écart du premier jet (la profondeur de chemin des requêtes I1/I2) corrigé PAR ÉCRIT. LA GRILLE DE RÉCEPTION (le chantier 2) : les six lignes exigeuses (dudect n≥10 × N{60,200,400} × ≥2 machines signées CPU+fréquence ; fence.i RV64 la chaîne exacte ; Loupe T0→T7+S0 la troisième machine ; H7 le tirage signé à l'ouverture ; la double annotation κ≥0,61 n≥50 ; Tamarin au poste réel) ; L'AGRÉGATEUR FAIL-CLOSED (tout manque = exit 2, la liste nommée) aux QUATRE AUTOTESTS VERTS (la complète admise, l'incomplète refusée au premier nom, la pièce nue refusée, l'empreinte CPU absente refusée) ; AUCUN RÉSULTAT PRODUIT, la table des statuts INCHANGÉE. **Alternatives rejetées** : le compte d'Argon2 par trace (le coût n'est pas l'objet — la sentinelle exercée, la dérivation une fois) ; l'agrégat partiel (fail-closed, jamais) ; la fabrication d'un témoignage (la table ne bouge QUE sur pièces recoupées) ; la correction de l'implémentation sur la donnée fautive (la pièce corrigée : « 123456789abc » est ADMISE à 62 bits, le plancher honnête).

## D247 — LE DOUBLE MOTEUR GÉNÉRALISÉ AUX TROIS POSTES ORACLE (divergence ZÉRO, le gain 357× au natif), LE BUDGET DE RISQUE FORMALISÉ (le pondéré ferme l'évasion au budget égal), LA MENACE DU CACHE AU MAGASIN SIGNÉ (l'instruction 14n3k8gd7, le plan pré-enregistré sha256 7dfcffe0628dc71a… AVANT toute mesure) : (1) L'ÉCHANTILLON CONSIGNÉ aux 2 041 opérations (les quatre fichiers du différentiel V1, la graine 20261114 — loupe-01 OUVRIR, loupe-02 LIRE 2 032, loupe-03 FERMER, l'état) ; LE LANCEUR compilé frais (gcc -O2 -static, sha256 b05a35ce5c2bbbde…), l'image bâtie PAR LE VRAI HARNAIS : Unicorn 13,43 s · QEMU-user 11.1.3 (l'extrait sans root) 1,10 s · natif 0,04 s — LA DIVERGENCE ZÉRO aux deux confrontations ; LE SHIM MUTÉ (la base des poignées 0x1000 → 0x1008) ATTRAPÉ À LA PREMIÈRE LIGNE (le relevé poignee 4104 contre 4096) ; LA MESURE n=5 à l'horloge monotone : 13,61 s → 0,0381 s, LE GAIN 357× (le volume au natif, l'audit demeure Unicorn — le moteur jamais le juge) ; LES CONSOLES LIGNE-IDENTIQUES run à run — ET LA CAUSE DE L'ÉCART v0.22.0 NOMMÉE SUR PIÈCES : la comparaison de la vague 11 indexait consoles_origin["etape"] (LA CLÉ LITTÉRALE) au lieu de consoles_origin[m["etape"]] — la KeyError avalée rendait identite_originale=None : l'écart TRAÇAIT AU BUG DE COMPARAISON, la comparaison corrigée porte 0 étape en écart aux originales ; (2) LE BUDGET DE RISQUE : P(détection) uniforme 11,8 % contre pondéré 27,5 % (le poids au fan-in, aux diffs récents, aux porteurs de gardes), le temps espéré 8,5 → 3,6 sessions, LA BORNE full-card déterministe (la semence prend toujours) ; LE PONDÉRÉ À BUDGET ÉGAL (k=2) capture tls13-17 À LA MÊME graine 20261120 où l'uniforme l'évadait — l'évasion de la vague 11 fermée, la capture à la graine cherchée 4 reproduite, le balayage 200 graines 9,5 % → 32,0 % ; l'audit DEMEURE un filet probabiliste, jamais une preuve ; (3) LE MAGASIN SIGNÉ : les entrées signées sous la clé de carte (HMAC au corps canonique à l'époque du moteur — la clé de TEST au labo, la vraie à la carte chiffrée), liées à l'époque, l'invalidation nommée ; LES DEUX CONTRÔLES NÉGATIFS DU MAGASIN refusés au premier nom (le rejeu inter-époque avec re-vérification complète exécutée ; l'entrée forgée non signée). **Alternatives rejetées** : le moteur juge (jamais — hashlib demeure le modèle indépendant) ; la comparaison des consoles par la clé littérale (le bug de la vague 11 nommé, corrigé par écrit) ; le tirage pondéré à budget accru (le budget ÉGAL exigé — la dépense ne bouge pas) ; le cache croyant l'entrée ancienne (le verdict d'une autre époque ne se souvient pas).

## D248 — TPL-ADD-v2 : LE DICTIONNAIRE DE DOMAINE VERSIONNÉ, LES QUATRE REFUS NOMMÉS, LA CIBLE PRÉ-ENREGISTRÉE MANQUÉE ET LE GAP NOMMÉ PAR CLASSE (l'instruction pgodgk35l, le plan pré-enregistré sha256 cf3fb88e8eebed2a… AVANT toute mesure) : LE CLIENT v2 (le squelette v1 TEL QUEL — le cadre ABI dérivé de la couche I — PLUS le dictionnaire DICT-DOMAINE-v1 : les étiquettes admissibles LBL-xxx de la notation réelle, les constantes admissibles CST-xxx — les appels IAT aux slots du plan, les appels directs, les bornes nommées, les immédiats distinctifs du corps ; l'empreinte sha256 gravée au matériau et RECOUPÉE au canonique du bloc) ; L'AGENT ÉMET DES IDs, LE CLIENT EXPANDE (les LBL au NOM CANONIQUE — la résolution locale demeure : le vice de la passe 1 (l'expansion aux adresses fixes) NOMMÉ et corrigé, l'étiquette interne dépend de la disposition du corps réécrit ; les CST-IAT au déplacement RIP calculé au point fixe des tailles) ; LES QUATRE REFUS vécus aux contrôles négatifs (ID-INCONNU, DICT-DIVERGENT au dictionnaire muté d'un octet, EXPANSION-DIVERGENTE, HORS-FORMAT), AUCUN contrôle retiré (le round-trip canonique, le juge du cadre, l'empreinte de la notation) ; LA MESURE aux 18 mêmes tâches (la graine 20261117, l'ordre jamais re-tiré, le champ usage lu, cl100k parallèle) : 5/18 VERTS (trois refus v1 convertis — loupe-03, loupe-18, loupe-05 ; loupe-02 et loupe-04 tenus ; loupe-13 perdu), la médiane native 3 718 ; LA CIBLE (≥ 15/18 ET ≤ 1 500) MANQUÉE aux deux faces — LE GAP NOMMÉ PAR CLASSE : 7 HORS-FORMAT (les formes invalides du modèle : cmp mémoire-à-mémoire, movzx r64/r64, le désalignement de taille, les symboles en clair), 3 ID-INCONNU (les IDs hallucinés au-delà du dictionnaire du bloc), 3 EXPANSION-DIVERGENTE (l'IAT en opérande, le call-à-étiquette) ; LE GAP A DÉPLACÉ : de la connaissance du domaine (fermé par le dictionnaire) à la validité de l'écriture machine — le prochain levier nommé (le validateur de formes au matériau) ; le coût du lexique nommé (la médiane 2 199 → 3 718). **Alternatives rejetées** : le ré-tirage de la mesure (la cible pré-enregistrée falsifiable — l'issue consignée telle quelle) ; l'expansion LBL aux adresses fixes (le vice nommé — le saut au milieu de son propre code) ; l'annonce de l'ajouter comme résolu (5/18 n'est pas 15/18 — le gap demeure nommé, la classe de refus par classe de refus).

## D249 — LE V5-ENTRELACÉ k ∈ {4, 8} AUX CALENDRIERS INDÉPENDANTS, L'AVX2 APRÈS HISSAGE AU VERDICT SOUS R10, LA CIBLE PRÉ-ENREGISTRÉE ≤ 3 c/bloc MANQUÉE AU PLANCHER MESURÉ DE L'UNITÉ AES (l'instruction x705m50vl, le plan pré-enregistré sha256 c24a729de4305df6… AVANT toute mesure) : (1) LES DEUX NOTATIONS D'ENTRELACEMENT — un registre de base PAR FLOT (rbx · rdi · rsi · rbp · r12-r15), les corps aesenc des k blocs ENTRELACÉS par tour (la lecture rk du flot j précède immédiatement son aesenc), le contrat du flux v2 dérivé (le tableau des k pointeurs de calendriers, le bloc i au calendrier i mod k, la borne N ≤ 256 fail-closed rax = -2) ; LES DEUX ÉCARTS AU PLAN NOMMÉS (ent8 0xE400 → 0xE800 : le corps k=8 de 1 536 o ne tient pas la fenêtre 0x200, ET ent4 de 804 o déborde lui-même 0xE400 — la cause mesurée aux octets assemblés, le plan demeuré gelé) ; LA FAUTE DE LA PASSE MORTE NOMMÉE : le corps ent8 déposé chargeait TOUTES les clés de la seule base rbx (huit calendriers déclarés, un vécu) — le corps réécrit aux HUIT bases, le mappage différentiel aux clés différentes le juge ; (2) LA MESURE (n = 20, médiane non arrondie, IQR, cycles bruts) : ent4@64 6,453 [0,125] · ent4@256 5,313 [0,070] · ent8@64 5,953 [0,125] · ent8@256 4,844 [0,039] c/bloc enveloppe comprise, contre v4-inline AU RIG MÊME 5,719 [0,031] / 4,762 [0,008] (les publiées 7,09/5,10 datées d'un autre jour) ; LA CIBLE ≤ 3 MANQUÉE aux deux tailles — LE GAP NOMMÉ PAR MESURE : LA SONDE PLANCHER-AESENC (huit chaînes indépendantes sur registres seuls) rend 0,459 c/aesenc — l'unité débite 2,18 aesenc/cycle, LE PLANCHER ARITHMÉTIQUE 4,59 c/bloc enveloppe libre, la cible ≤ 3 exigeait ≥ 3,33 aesenc/cycle ; ent8@256 à 1,055× le plancher (l'unité saturée), l'écart résiduel = la pression des lectures (+48 % d'instructions aux comptes Unicorn) ; LA LECTURE HONNÊTE : l'indépendance d'adressage étendue au calendrier n'est PAS le goulot — v4i (les lectures rk partagées) demeure devant : le gap a déplacé de l'organisation des lectures au débit de l'unité de silicium ; (3) LE COULOIR DE RECHERCHE AVX2 HISSÉ — le sondage cpuid HISSE UNE FOIS PAR SESSION à l'appelant (la condition nommée de fnvan0zes), le verdict RÉSOLU AU CHARGEMENT SOUS R10, le repli SSE2 intégré jamais un chemin mort, LE PORTEUR r11 de la fenêtre (le repli16 atteint depuis la file AVX2 où rcx est consommé — la faute du premier passage vécue au vecteur 57 n=17, la leçon des registres porteurs reconduite) ; LA MESURE : le couloir hissé 470 c [26] contre 5 840 [148] au dispatch par appel — LE GAIN 12,4×, le sondage ne se paie plus par appel ; le repli forcé 1 540 [10] (3,3× le chemin AVX2, 11,8× devant le scellé GPR) ; LES NON-RÉGRESSIONS tenues (5 840 [148] contre la publiée 5 846 [138] ; le scellé loupe-13 18 228 [18] contre 18 226 [4]) ; LA BATTERIE 559 RE-ROULÉE sur le couloir hissé : le chemin AVX2 réel ET le repli ZÉRO DIVERGENCE au natif, le repli ZÉRO DIVERGENCE sous Unicorn (la borne Unicorn-sans-AVX reconduite, le chemin ymm jamais simulé) ; LA PARITÉ TOUT VERT (le calendrier FIPS 197 §5.2 par le scellé aux huit clés du banc 8/8 ; le vecteur FIPS C.1 aux quatre corps ; la différentielle 64/64 et 256/256 octet pour octet aux calendriers égaux ET LE MAPPAGE aux huit clés différentes — le juge le scellé appelé à la bonne clé par bloc ; les queues aux huit tailles ; la borne fail-closed vécue ; le mutant ATTRAPÉ au premier vecteur ; le round-trip 100 % aux neuf corps ; les scellés 14/14 avant et après chaque partie, les quatre pièces aux ancres R7). **Alternatives rejetées** : l'ajustement du chiffre à la cible (jamais — l'écart publié par mesure, la cible falsifiable pré-enregistrée) ; le re-tirage de la mesure (l'issue consignée telle quelle, la règle des vagues 8-11) ; l'abandon du repli SSE2 au couloir hissé (jamais un chemin mort — la machine sans AVX2 le vit) ; la correction silencieuse du corps ent8 de la passe morte (le vice nommé, le corps réécrit, le mappage le juge).

## D250 — LA RELEASE v0.22.1 : LA CORRECTIVE DE L'ÉDITION v0.22.0 (la clôture de la vague 12, la commande du maître « il faudra ensuite mettre à jour les miroirs et zenodo ») : LA SÉMANTIQUE — l'édition v0.22.0 DEMEURE (la balise immuable : le manuscrit, les preuves et la présentation inchangés, les cinq empreintes du pack recoupées octet pour octet), la release porte LES CORRECTIONS DE CHAÎNES (le Livre v1.6 et la spec v0.15.7 purgés au périmètre sémantique D81 et RECONSTRUITS — 4bf227a8… et 3fd1aba1…, les PDF compris), LES SIX ATELIERS de la douzième vague au complet RÉGÉNÉRÉ (10 168 799 o, 495 entrées, sha256 2f1fabff… — les sources de l'édition demeurées, les chaînes corrigées, les quinze ateliers des vagues 11-12, le linter v220 ET v230, le pack inchangé) et LES ERRATA consignés (le census 559, les canons non arrondis du cache 285,725 → 0,418 ms / de l'ajouter 3 073,5 → 2 199,5 / du régime 2,163 s — la génération v0.23.0 les portera aux pièces selon l'ordre nommé de 6kbfrpn7k, le geste suivant) ; LA PUBLICATION au concept 10.5281/zenodo.24367343 : la nouvelle version au record v0.22.0, LES TROIS FICHIERS (la soumission et la présentation DEMEURÉES byte-byte, le complet régénéré), les métadonnées à la description de la douzième vague, PUBLIÉ au geste du maître ; les miroirs tenus dans le même geste (le push GitHub vérifié anonymement, le coffre racine au complet v0.22.1 + le rapport, les SIX rapports d'atelier au /test, le worklog et l'OU-TROUVER à l'Entrée 382 au miroir, le bundle régénéré, le /instructions DEMEURÉ VIDE — les six instructions archivées au dépôt ET au coffre). **Alternatives rejetées** : la génération immédiate de l'édition v0.23.0 (le geste suivant nommé par l'instruction, jamais anticipé — les errata demeurent consignés) ; la republication des trois fichiers v0.22.0 inchangés sous une nouvelle version (le complet régénéré est la pièce qui porte l'état — la version sans changement de pièce est un bruit) ; la modification des pièces v0.22.0 livrées (la balise immuable — la doctrine des errata) ; l'étiquette « v0.23.0 » pour la release (aucune édition v0.23.0 n'existe — la corrective v0.22.1 nomme exactement ce qu'elle est).

## D251 — L'ÉDITION v0.23.0 NÉE : LES ÉCARTS (a)-(f) PORTÉS AUX PIÈCES, LA VOIX « PRÉSENT ÉDITION » UNIQUE, LE CHANGELOG GELÉ, LES ABSTRACTS AUX MÊMES CANONS (la clôture de la vague 13, l'instruction ylrzmlbn8 — le plan gelé sha256 a21e29107bd40ffa… AVANT toute correction) : (a) LA PARTITION EXACTE DE LA BATTERIE 559 aux cinq pièces (16 queue-16 + 3 queue-fin + 4 chevauchants + 13 longueurs + 3 pages + 8 multi + 512 property-based = 559 exactement — la coquille « 64+3 » qui sommait à 607 ; la liste nominale des longueurs publiée une fois, l'erratum append-only au texte des preuves, le rapport fnvan0zes demeuré verbatim) ; (b) LES LONGUEURS « 1–33 » ET « 13 longueurs » EXACTES ENSEMBLE (la partition les porte) ; (c) LES OPÉRANDES NON ARRONDIS de chaque ratio (le « −28,5 % » corrigé en −28,4 % partout — les macros d'opérandes : 3 073,5 → 2 199,5 · 1 053 → 627 · 1 106 → 674 ; le cache 285,725 ms → 0,418 ms = ×683,6 ; le régime 39,24/2,163 = 18,1×) ; (d) LES ABSTRACTS EN ET FR DEPUIS LES MÊMES MACROS (le résumé FR ne titre plus les valeurs d'époque 1 103/1 277/3 374/3 674 — les mêmes canons que l'EN ; la campagne générative alignée 30 000 traces zéro divergence ; l'abstract EN demeuré à l'état v0.22.0 par la passe morte ALIGNÉ aux mêmes macros à la reprise : la médiane de localiser titrée 627 — l'EN titrait 1 053 —, les opérandes aux macros anglaises, la faisabilité 3/18 puis 6/18 — l'EN disait « 0 to 3 greens » —, la table canonique nommée aux deux langues) ; (e) LA TABLE CANONIQUE DES BUDGETS ADOPTÉS (chaque valeur à ID de décision, périmètre et statut : localiser 627 hiérarchique D222 · éditer 674 TPL-EDIT-v1 OPT-14 — la vague 13 mesure 712 par changement validé à 18/18 · ajouter 2 200 squelette OPT-14 avec la faisabilité 3/18 → 5/18 → 6/18 aux trois passes et le coût 3 844 par changement validé ; les périmètres antérieurs M1 51/719/1 088, contenu seul 580/2 143/3 510, notation entière 3 374 historiques datés) ET LE DASHBOARD DE LA SPEC (Tableau 19) ALIGNÉ (les budgets M1 historiques datés, les adoptés au rang courant) ; (f) « SETTLED » SCOPÉ (la dérivation outillée inter-familles zéro divergence 128 constantes ; la récitation pure 0/64 le gap de capacité nommé, jamais une question réglée) ; LE REFACTORING : le corps à l'état courant unique, la voix « présent édition », le changelog gelé des vagues v0.14.0 → v0.23.0 (chaque vague une ligne datée) ; LA REPRISE de la session morte aux gestes ancrés (patcher_v230_reprise.py) : les en-têtes pdftitle/running-header périmés v0.22.0 portés à v0.23.0, LA COQUILLE « 599 » corrigée (la batterie est 559 — le faux chiffre passait inaperçu au linter par couverture fortuite d'un canon brut), LA CLAUSE DUPLIQUÉE du résumé FR fusionnée (le recouvrement (c-FR)/(d) de la passe morte), les plages d'Entrées portées à 305–383, la disponibilité des données à v0.22.1 au jour de la rédaction (le DOI 24420007 aux macros, les dépôts antérieurs datés, les archives aux noms v0.23.0) ; L'ANNEXE B DE LA SPEC RÉALIGNÉE sur le journal (la passe morte h66o54pjd avait posé les rangées D229–D250 aux contenus décalés — D229 portait le texte de D227, D230 celui de D233, D232 celui de D235, D242 celui de D248, les dates D232-D235 au 21 nov. au lieu du 20 — chaque rangée réécrite à SA décision, la rangée D251 ajoutée, le titre à D75–D251) ; LE CANON DU CACHE RECOMPOSÉ PORTÉ AU CORPS (la correction (c) achevée : la ligne v0.22.0 « 283.7 → 0.4 ms, ×680.6 » laissait le lecteur à ×709 — le canon publié 285.725 → 0.418 ms = ×683.6, le marqueur du linter au canon) ET LA FAISABILITÉ DE L'AJOUT AU CORPS AUX TROIS PASSES (3 → 5 → 6, la boucle de réparation convertissant AUCUN refus, le gap DÉPLACÉ nommé par classe : neuf expansion-divergente, deux hors-format, une inconnue d'ID) ; LA VÉRIFICATION : le linter v230 aux cinq pièces TOUT VERT — 71 VERT 0 ROUGE (les comptes des journaux vivants recalculés des fichiers mêmes, la règle structurelle des numéros d'Entrée étendue, la règle des ISBN bibliographiques à la classe structurelle, LE CORRECTIF D'ALIGNEMENT des contextes de tokenisation — chaque étage tranche SA chaîne propre, les tranches antérieures dérivaient aux positions du texte substitué, la fausse admission de l'ISBN au « O3 » d'un gcc -O3 étranger nommée —, le manifeste aux cinq empreintes recalculées, les empreintes gravées croisées), les contrôles négatifs vécus (la somme mutée, le compte médiés muté, le ratio muté — chacun refusé au premier nom), les abstracts EN/FR comparés champ à champ par script (17 champs, zéro écart de valeur), la garde du sceau 14/14 avant et après ; LE PACK assemblé aux empreintes consignées. **Alternatives rejetées** : la réécriture du verbatim historique (l'erratum vit au texte des preuves, à côté) ; le chiffre retapé à la main (la macro sourcée ou rien) ; la conservation des en-têtes périmés de la passe morte (l'édition se nomme v0.23.0 partout où l'état courant) ; le linter corrigé pour admettre la divergence (jamais — la pièce corrigée).

## D252 — LA GARDE ACTIVE EST LE SÉQUESTRE 5/3, LA REMISE D81 EST HISTORIQUE PARTOUT (l'atelier W17R1D81 de la vague 17, le 24/11/2026 ; le plan gelé SHA256 au commit 8853bcf, la vérification AVANT le geste) : CE QUI EST CONSTATÉ, CE QUI EST CORRIGÉ, CE QUI RESTE AU MAÎTRE

**Le constat sur pièces.** Les pièces de doctrine (`docs/PROTOCOLE_TRIADE.md` § 1.6 et § 15.1, § 17.3, la correspondance § 19.6, `docs/FORMAT_CARTE.md`) portent la règle COURANTE et DATENT correctement l'histoire de D81 (« du 4 au 19 novembre 2026 », amendée par D223, « une phrase commise en git y demeure à vie, la rotation reste le remède ») : la purge D236 a tenu. **UNE pièce active y échappait :** `LISEZMOI-PHRASE-CONTROLE.txt`, 103 lignes à la racine du dépôt PUBLIC (D220), qui prescrivait encore, sans aucune datation, « elle est sauvegardée ici (git + push GitHub + miroir Drive + racine Drive) AVANT TOUTE AUTRE ACTION », « à la rotation suivante, le fichier est REMPLACÉ » et, au paragraphe D110, « commit AVANT TOUT → push git + racine Drive ». Un agent ou un lecteur suivant ce fichier publiait la phrase de contrôle : c'est exactement la faille nommée par D236, demeurée ouverte dans un fichier de racine. Le fichier `PHRASE-CONTROLE-COFFRE.txt` lui-même n'est PAS au dépôt (`e433d3e` l'a supprimé ; l'historique, lui, le conserve — une phrase commise y demeure à vie).

**La correction, append-only.** (1) `LISEZMOI-PHRASE-CONTROLE.txt` reçoit un AMENDEMENT DATÉ en tête (24/11/2026) qui abroge nommément les trois étapes et donne la règle active ; le corps du 28/10/2026 est conservé **verbatim, octet pour octet** en dessous (vérifié par comparaison binaire : 1 973 octets ajoutés, zéro octet du corps modifié). (2) `REPRISE_PROJET.md` porte désormais la règle en § 7 (« LA PHRASE DE CONTRÔLE : SÉQUESTRE 5/3, JAMAIS DE PHRASE EN CLAIR ») et sa table des emplacements date la garde D81 au lieu de la présenter comme durable. (3) Le contrôle devient mécanique : `scripts/vague17/linter_v234.py` refuse toute consigne ACTIVE de remise D81 (commit, push, dépôt, remplacement, sauvegarde d'une phrase) sans marqueur historique, et admet la mention datée ; son contrôle négatif est vécu 2/2 (la fixture active REFUSÉE, la fixture datée ADMISE). Sur le dépôt : 13 mentions historiques admises, 0 consigne active refusée.

**Les limites nommées.** Le linter est heuristique (fenêtre de contexte et marqueurs explicites : HISTORIQUE, DATÉE, plage de dates, « non appliquée », « documentée ») : il attrape la consigne rédigée, pas une reformulation inédite — la revue humaine demeure la garde de dernier rang. Le verbatim de `worklog.md`, des ateliers et de `download/` n'est pas balayé (il est historique par nature et ne doit pas l'être). Aucun geste de cérémonie n'a été tenté : la clé physique et les parts appartiennent au maître, et aucun mécanisme n'est activé sur le coffre réel. Le compte de référence des arbres scellés reste celui du manifeste vivant (14 manifestes, 14 arbres VERTS avant et après le geste), jamais un compte recopié.

**Alternatives rejetées.** La réécriture du corps du `LISEZMOI` (viole l'append-only et efface la trace de la doctrine d'époque) ; la suppression pure et simple du fichier (elle priverait la lecture historique du contexte D81 et ne laisserait aucun refus nommé) ; un linter qui REFUSE toute occurrence du sujet « phrase de contrôle » (il rendrait la doctrine elle-même incitée au silence) ; l'attente d'un geste du maître (la faille est documentaire, elle se ferme sans clé).

## D253 — LA PUBLICATION D'UNE BASCULE EST ATOMIQUE JUSQU'À 8 OCTETS NATURELS, PAS AU-DELÀ ; LA QUIESCENCE N'EST PAS NÉGOCIABLE (l'atelier W17R2PAT de la vague 17, le 24/11/2026 ; le plan gelé SHA256 au commit 8853bcf) : LA PROMESSE « TRAMPOLINE DE 12 À 16 OCTETS, ÉCRITURE ALIGNÉE UNIQUE ATOMIQUE » EST RÉDUITE À CE QUE L'ARCHITECTURE GARANTIT

**Le constat sur pièces.** La spécification (§ 7.1) annonçait un trampoline de 12 à 16 octets « basculé par une écriture alignée unique, atomique pour le processeur » ; la fiche du profil x86-64 le reprenait (« écriture alignée unique atomique », « aucune barrière requise ») et le tableau comparatif des trois profils portait « écriture alignée atomique » pour Windows, Linux ET RISC-V. **Ces trois énoncés sont faux au sens de l'architecture** : une écriture simple n'est atomique que si elle est naturelle et d'au plus HUIT octets (Intel SDM vol. 3 § 8.1.1) ; aucun magasin simple de 12 ni de 16 octets n'est atomique, y compris aligné sur 16 ; les magasins SSE/AVX de 16 octets ne sont pas architecturalement atomiques ; seule une opération verrouillée `LOCK CMPXCHG16B` publie 16 octets atomiquement, et elle est conditionnée à CPUID.CMPXCHG16B.

**La correction portée.** § 7.1 : la phrase est remplacée par la publication d'un mot de HUIT octets au plus, ou d'un unique `LOCK CMPXCHG16B`. § 7.1.1 (nouveau) : les quatre propriétés distinctes (alignement, atomicité, cohérence des instructions, état des threads) ; la matrice par profil ; la primitive retenue pour chaque profil ; les six états de la transaction (`0 préparé` → `6 reprise`, plus `R rollback`) dont aucun état partiel n'est exécutable ; les cas de refus nommés ; et la séparation des preuves (banc, émulation, métal). Fiche x86-64 : la bascule est reformulée (`E9 rel32` + trois `NOP` = un mot de 8 octets aligné, la forme absolue de 12 octets n'étant publiée que par `LOCK CMPXCHG16B`), et la réserve du code CROSS-MODIFIANT est nommée — pour un autre cœur exécutant la zone, le SDM exige une synchronisation explicite (drapeau/sémaphore, IPI), que TRIADE fournit par le rendez-vous de quiescence, JAMAIS par l'atomicité seule. Tableau des profils : publication d'un mot de 8 octets pour x86-64, magasin de 4 octets + `fence.i` + synchronisation des harts pour RISC-V, quiescence partout.

**Le refus qui compte.** Un thread dont RIP tombe dans la plage remplacée peut décoder un mélange des deux flux : **l'atomicité du magasin ne le protège pas**. La publication est donc conditionnée à un rendez-vous (suspension et lecture de RIP par `GetThreadContext` sous Windows ; arrêt par signal et lecture de `ucontext` ou `ptrace` sous Linux), avec refus si un thread est immobilisé dans la plage et ne peut être avancé hors d'elle. C'est cette condition, et non la taille du magasin, qui décide de la sûreté réelle de la bascule.

**Le kit falsifiable.** `atelier-w17-patch-a-chaud/kit_bascule.py` : autotest **10/10** (sept cas plus trois invariants d'états), dont le refus du mot non aligné, le refus du trampoline de 12 octets au magasin simple, le refus du même sans CPUID.CMPXCHG16B, le refus du magasin SSE, le refus avec RIP dans la plage, et le rollback obligatoire de l'état publié-mais-non-vérifié. **Le métal n'est pas simulé** : la bascule concurrente réelle (plusieurs threads, mises à jour concurrentes, rollback, interruption à chaque étape) reste EN ATTENTE DE RUN MATÉRIEL (≥ 2 machines) — et l'émulation ne valide PAS la cohérence du cache d'instructions, propriété qui n'existe pas dans un émulateur.

**Alternatives rejetées.** Conserver la promesse de 12-16 octets en invoquant l'alignement (confusion alignement/atomicité, exactement le défaut corrigé) ; retenir le magasin SSE de 16 octets (non garanti) ; passer la page en RWX pour simplifier (viole W^X) ; arrêter tout le processus pour patcher (contredit l'objectif fondateur « sans interruption de service ») ; annoncer la bascule concurrente comme prouvée au vu du kit (le kit prouve les états et les refus, pas le silicium).

## D254 — LA GARANTIE DE R10 VAUT CE QUE VAUT SON ANCRE : L'INTÉGRITÉ, L'AUTHENTICITÉ ET LA FRÂCHEUR SONT TROIS PROPRIÉTÉS ; LE ROLLBACK COHÉRENT ÉCHAPPE À TOUTE ANCRE LOCALE (l'atelier W17R3R10 de la vague 17, le 24/11/2026 ; le plan gelé SHA256 au commit 8853bcf)

**Le constat sur pièces.** R10 (spec § 6, renforcée par D20) exige qu'au lancement l'artefact vérifie ses checksums, la signature de son manifeste, sa version contre le plancher accepté et la conformité de l'environnement ; les deux fiches de profil déclinaient la règle en trois lignes (« porte R10 identique au profil M6 ») sans jamais nommer l'**ancre d'authenticité réelle** ni ses **limites**. Le modèle de menace (§ 15.1) annonçait « Détecté — refus » pour le rollback et le binaire altéré sans dire devant quel adversaire la détection tient. Deux erreurs de raisonnement vivaient donc dans la doctrine : (1) traiter intégrité, authenticité et fraîcheur comme une seule propriété ; (2) présenter une vérification locale comme une garantie universelle, alors qu'un administrateur local remplaçant ensemble binaire, clé publique et état la rend aveugle.

**Ce que la v0.24.0 écrit désormais (spec § 8.6, FORMAT_CARTE § 12, fiches de profil § 8).** (a) LES TROIS PROPRIÉTÉS SÉPARÉES — intégrité (octets scellés), authenticité (signataire autorisé sous la clé épinglée), fraîcheur (version non ancienne, non révoquée) ; aucune ne se déduit des autres. (b) L'ANCRE PAR PROFIL ET SON PROPRIÉTAIRE : Authenticode vérifié par l'OS sous `x86-64-win11-pe` ; IMA appraisal ou signature de paquet sous `x86-64-linux-elf64` ; chaîne de boot signée sous `riscv64-linux-elf64` ; partout, la clé publique vit HORS de l'artefact qu'elle authentifie et n'est jamais distribuée avec lui. (c) LA LIMITE ÉCRITE : si l'ancre est modifiable avec l'artefact, R10 reste un contrôle d'intégrité — il détecte la corruption et la falsification opportuniste, pas l'administrateur local. (d) LE ROLLBACK ANALYSÉ EN QUATRE SCÉNARIOS : binaire ancien seul (refusé par le plancher), couple binaire + état restauré ensemble (invisible à toute ancre locale — seuls les témoins hors machine du coffre le voient), administrateur abaissant le plancher (mêmes témoins), panne hors ligne (atomicité de l'état, cycle en deux actes). (e) LES TROIS PROPRIÉTÉS DISTINCTES DU COFFRE : le plancher R10 protège l'artefact, l'époque CF3 protège la clé, les témoins d'époque (journal local, carte papier, journal Git, ancre de transparence D242) protègent la fraîcheur de l'état — aucune ne remplace l'autre. (f) ROTATION, RÉVOCATION, PERTE DE CLÉ : distribution hors bande avec identifiant (`kid`) et plancher d'époque ; clé absente ou révoquée = refus nommé, JAMAIS une récupération. (g) L'ABSENCE RÉSEAU COMME ÉTAT NORMAL : `--reseau` refusé à l'entrée, aucun appel au chargement, la révocation voyage avec la version suivante.

**Les preuves.** `atelier-w17-r10-confiance/controles_fail_closed.py` — **11/11 contrôles rendus** : nominal OUVERT, carte absente, signature d'une autre clé, corps muté après signature, manifeste divergent signé sur une carte mutée, version sous le plancher, état restauré (époque 9 < 12), état absent non déclaré, première ouverture déclarée admise, clé d'ancre absente, tentative réseau comptée et refusée. Le banc modélise la LOGIQUE de la porte (onze portes et leurs noms), jamais l'ancre d'exploitation : Authenticode, IMA, secure boot et la sentinelle SACL/4663 restent **EN ATTENTE du poste réel**, et le métal nu (≥ 2 machines) n'est pas simulé.

**Les limites nommées.** Le banc ne prouve pas la conformité d'environnement (R10 d), qui exige le matériel ; il ne prouve pas la résistance à un adversaire administrateur ; il ne prouve pas qu'un état restauré cohérent serait vu (il ne l'est pas, et la doctrine le dit désormais). Le modèle formel CF3 n'est PAS étendu : `tamarin-prover`, `proverif` et `maude` sont absents du bac — les lemmes existants conservent leur statut (« prouvés sous hypothèses »), et aucune preuve nouvelle n'est revendiquée. `z3` a été installé pour la re-vérification ultérieure, mais aucun lemme n'a été rejoué dans cet atelier.

**Alternatives rejetées.** Écrire que R10 « garantit » la fraîcheur sans nommer l'ancre (la vérification locale présentée comme garantie universelle — le risque R1 du plan) ; activer IMA, Authenticode ou un TEE pour « prouver » la matrice au bac (interdit sans geste explicite du maître, et le laboratoire ne simule pas une cérémonie) ; traiter le plancher R10 et l'époque CF3 comme une seule propriété (l'erreur de raisonnement que le plan nomme H1) ; étendre les lemmes à la main sans outil (un verdict fabriqué) ; déclarer la porte prouvée au vu du banc seul (le banc prouve les refus, pas le silicium).

## D255 — LA PROVENANCE EST UN CONTRÔLE, PAS UNE DÉCLARATION : ONZE LIGNES RECOMPOSÉES DEPUIS LEURS SOURCES, QUATRE REFUS VIVANTS, ET LE ROUGE 3,23 DU MANUSCRIT CORRIGÉ À LA SOURCE (l'atelier W17R4PER de la vague 17, le 24/11/2026 ; le plan gelé SHA256 au commit 8853bcf)

**Le constat sur pièces.** Les nombres du dossier vivaient dans des rapports, des tableaux et de la prose : aucun ne portait, en un lieu unique, sa source canonique, son empreinte, son n, son unité, sa distribution et son statut. Deux défauts en découlaient : (1) les campagnes TPL-ADD v2, v3 étaient citées par leur RAPPORT, pas par le JSONL rejoué — et le fichier v3 porte DEUX modes de 18 tâches (`ajouter-v3` 6/18, `editer-v3` 18/18 à 712,5), dont la somme 24/36 n'a aucun sens ; (2) deux conventions de médiane coexistaient sans être nommées — la médiane des 18 tâches (refus compris, celle que le manuscrit publie : 3 718 pour v2) et celle des seules tâches vertes (2 959 pour v2) — un lecteur ne pouvait pas savoir laquelle il lisait.

**Ce qui est livré.** (a) `scripts/vague17/provenance_tableaux.py` — le registre de ONZE lignes, chacune portant sa source (chemin + sha256), son n, son unité, ses deux conventions de médiane nommées, et son statut ; les quatre grandeurs (a) contrainte d'artefact, (b) performance d'exécution, (c) coût d'édition/validation, (d) sûreté et couverture sont ÉTIQUETÉES et jamais additionnées ni comparées. (b) `replication-v17/provenance-v17.json` — le registre committé ; `--verifier` le recompose depuis les sources et rend CONFORME (11/11). (c) LES TROIS CLASSES DE PROVENANCE AU LINTER (`linter_v234.py --provenance`) : RATIOS (tout ratio publié se recalcule depuis ses opérandes non arrondis, à la précision affichée — D244), COMPTES (le n annoncé égale le compte lu du fichier livré), STATUTS (le vocabulaire mesuré/émulé/documenté/en attente est fermé). (d) `replication-v17/README-AUDIT.md` — le paquet public expurgé, les commandes de réplication, ce qui est EXCLU (couche I, carte C, secrets, données personnelles) et la procédure d'audit tiers. (e) `replication-v17/CONSTAT-MANUSCRIT.txt` — le test du lecteur sur les nombres du manuscrit.

**Les preuves.** `--controle-negatif` : 4/4 (valeur, ratio, compte, statut mutés, chacun REFUSÉ au premier nom) ; `linter_v234.py --provenance` : 11/11 lignes VERTES ; `--provenance-negatif` : 4/4 ; le linter D81 : 2/2 et le balayage des consignes actives inchangé. **LE ROUGE RÉEL TROUVÉ PAR LE TEST** : le manuscrit v0.23.3 imprime « 3.23× on the wave-13 corridor (63.39/19.66) » — or 63,39/19,66 = 3,2243, qui s'arrondit à **3,22**, pas 3,23 (3,2243 < 3,225). Les deux autres ratios testés recomposent (806,35/63,39 = 12,7× ; 806,35/19,66 = 41,0×). La valeur est corrigée DANS LA SOURCE `edition-v0230/main.tex` (`$3.23\times$` → `$3.22\times$`, commentaire d'erratum daté D255) ; le PDF v0.23.3 PUBLIÉ n'est pas touché — la balise est immuable, l'erratum passera à l'édition suivante.

**Les limites nommées.** Le registre ne prouve aucune mesure au métal nu (statut mesuré = VM ou émulation) ; `resultats_opt05.jsonl` porte des verdicts en texte libre et n'entre pas au registre faute de champ structuré — l'absence est nommée, jamais comblée ; cinq nombres du manuscrit (5,5 % de part intrinsèque, −89,4 % de mémoïsation, 24,163 → 2,555 s) n'impriment pas leurs opérandes à côté et restent NON COUVERTS par le test du lecteur — ils vivent aux ateliers cités, et la limite est écrite au constat.

**Alternatives rejetées.** Retaper les valeurs dans le registre (l'envers de la provenance — la valeur se LIT de la source) ; un registre sans empreinte (une source modifiée passerait en silence) ; corriger le PDF publié v0.23.3 (violerait l'immuabilité de la balise) ; ignorer le rouge du manuscrit parce qu'il est « à une décimale » (c'est exactement la classe RATIOS que le plan exige de refuser) ; additionner ou comparer les quatre grandeurs (une propriété d'architecture n'est pas une vitesse).

## D256 — LA GOUVERNANCE COMPRESSÉE PAR DÉFAUT : UN FORMAT CANONIQUE SIGNÉ, 108 OCTETS CONTRE 154 (l'amélioration 1, le 24/11/2026)

**Le constat.** Le surcoût mesuré de la gouvernance est 34 663 tokens par changement contre des budgets de 627/674/2 200 ; la forme compressée mesurait déjà 732 tokens (−97,9 %) — atelier `couloirs-scelles-io3uh37cj`.

**Le geste.** Le format canonique de l'intention signée est fixé : version (1 o), opcode (1 o), empreinte du contrat (8 o), longueur (1 o), corps, puis 64 octets de signature Ed25519 sur les octets canoniques. Sur l'intention d'épreuve, 108 octets contre 154 pour l'équivalent JSON signé.

**Les preuves.** `scripts/vague17/gouvernance_compressee.py` : aller-retour, signature vérifiée, corps muté REFUSÉ, autre clé REFUSÉE, opcode inconnu REFUSÉ — 5/5.

**Les limites.** Le format n'est pas encore porté à la spécification publiée ; le gain de tokens au niveau du changement (732) est un chiffre d'époque, pas une re-mesure de cette vague.

**Alternatives rejetées.** Un format binaire opaque non signé sur les octets canoniques (une représentation réécrite ruinerait la vérification) ; un format JSON compressé (l'en-tête reste payé à chaque intention).

## D257 — UN SEUL JUGE : LA GRAMMAIRE EST LA RÈGLE PUBLIÉE ; L'ÉCART SE MESURE (l'amélioration 2, le 24/11/2026)

**Le constat mesuré, sur pièces.** Sur le corpus v2.1, le juge déclare **21** complétions vertes ; la grammaire canonique TPL-ADD n'en accepte que **3** — 18 refus : 13 étiquettes `LBL-xxx` interdites par le contrat, 3 mémoires nues sans taille, 1 mnémonique hors domaine, 1 autre étiquette. Une campagne « contrainte » qui ignore cet écart mesure un changement de règle, pas un gain de modèle.

**Le geste.** Toute campagne publie les DEUX verdicts (juge et grammaire) et l'écart. `scripts/vague17/juge_grammaire.py` rejoue la grammaire importée de l'instrument de la vague 16 (jamais recopiée) sur les vertes du corpus et rend `ÉCART NOMMÉ` tant qu'il subsiste.

**Les limites.** Le choix de corriger le corpus ou la grammaire est éditorial et n'est PAS tranché ici ; le script mesure, il ne corrige pas.

## D258 — LE TRAMPOLINE DE HUIT OCTETS VÉRIFIÉ AU BUILD (l'amélioration 3, le 24/11/2026)

**Le geste.** La forme courte (E9 rel32 + NOP, alignée 8) est la norme ; la forme absolue de 12 octets n'est admise qu'avec `LOCK CMPXCHG16B` (CPUID) et un emplacement aligné 16 ; tout autre cas est refusé, nommé.

**Les preuves.** `scripts/vague17/verifier_trampoline.py` — 7/7, dont le mot non aligné, le remplissage non-NOP, la forme absolue sans CMPXCHG16B et les 16 octets quelconques.

**Les limites.** C'est une règle de build sur les octets ; la publication concurrente réelle reste EN ATTENTE du métal nu (D253).

## D259 — LE TÉMOIN HORS MACHINE COMME PORTE DE RELEASE (l'amélioration 4, le 24/11/2026)

**Le constat.** D254 : la restauration cohérente d'un couple binaire + état échappe à toute ancre locale.

**Le geste.** Avant toute release, un témoin consigné (carte papier, journal Git poussé, ancre de transparence) doit attester même édition, même empreinte, époque ≥ l'état, date non future. `scripts/vague17/temoin_fraicheur.py` vérifie (6/6 refus nommés) ; la porte d'édition le branche en V6 et le déclare **EN ATTENTE** tant qu'aucun témoin n'est consigné.

**Les limites.** Aucun témoin n'est encore consigné : V6 ne peut pas être verte aujourd'hui, et la porte le DIT au lieu de la simuler.

## D260 — LA PERFORMANCE EN DISTANCE AU PLANCHER, LES TABLEAUX ENGENDRÉS (l'amélioration 5, le 24/11/2026)

**Le geste.** Toute performance se publie en distance au plancher mesuré de l'unité, à côté des cycles : 4,844 c/bloc ÷ 4,59 c/bloc = **1,055×** le plancher AES (0,459 c/aesenc). Et les tableaux se engendrent du registre de provenance (12 lignes), à diff nul : `provenance_tableaux.py --tableaux` écrit `replication-v17/TABLEAU-DESCENDANT.md`, `--tableaux-verifier` refuse toute divergence.

**Les preuves.** Registre 12/12 VERT, 4/4 refus mutants, tableau descendant identique au registre ; porte d'édition V7 verte.

**Les limites.** La distance au plancher n'est mesurée que sur les données d'époque (VM) ; les tableaux du manuscrit publié ne sont pas encore engendrés depuis le registre — c'est un geste d'édition.

## D266 — L'ARCHIVAGE SE PROUVE, IL NE SE SUPPOSE PAS : LA SUPPRESSION N'EST PLUS UNE CONDITION DE FIN DE VAGUE (le 24/11/2026, la demande du maître « fais en sorte que je n'aie plus à cliquer »)

**Le constat.** La plateforme n'autorise un agent à supprimer un fichier que si l'agent l'a créé ou si le propriétaire l'autorise fichier par fichier (le périmètre `drive.file`). Une vague de cinq instructions produisait donc cinq cartes d'autorisation — une friction qui ne contrôlait rien : la sûreté vient de la PREUVE d'archivage, pas du geste de suppression.

**Le geste.** L'archivage devient vérifiable et suffisant : (1) copie de chaque instruction dans `ARCHIVE/instructions_vague<N>_<AAAAMMJJ>/` ; (2) vérification sha256 de la copie contre l'original ; (3) reçu `RECU-ARCHIVAGE.txt` nommant chaque fichier, son empreinte et son état (SUPPRIMEE ou LAISSEE INERTE (copie prouvée)) ; (4) une instruction dont la copie est prouvée ne prescrit plus rien, qu'elle soit encore physiquement là ou non — la garde du prescriptif la classe en lecture seule.

**Les preuves.** `scripts/vague18/verifier_archivage.py` : 5/5 (copies identiques → ARCHIVAGE-PROUVE ; empreinte divergente → REFUS ; copie absente → REFUS ; original laissé → INERTE nommé ; reçu écrit). Appliqué à la vague 18 : cinq copies identiques, trois supprimées, deux laissées inertes, reçu au dossier ARCHIVE du dépôt et du coffre.

**Les limites.** Un fichier laissé inerte demeure physiquement dans le dossier d'instructions ; le propriétaire peut le supprimer d'un seul geste dans son Drive (sélection multiple), sans carte ni clic par fichier. La preuve d'archivage ne protège pas d'une divergence FUTURE : si l'original est modifié après la copie, l'empreinte du reçu ne le couvre plus — le reçu porte l'empreinte du moment.

**Alternatives rejetées.** Continuer à demander une carte par fichier (la friction sans gain de sûreté) ; supprimer sans preuve (une perte irréversible déguisée en rangement) ; élire le dossier d'instructions comme « prescriptif » (il prescrirait encore après archivage).

## LES ENTRÉES RÉTABLIES DE LA VAGUE 18 (D261–D265) PUIS D267 (le 24/11/2026, la vague 19, atelier W19DEC)

> Le journal sautait de D260 à D266 : les cinq décisions de la vague 18, annoncées au
> changelog et portées par leurs ateliers, n'y avaient pas été consignées. Elles sont
> rétablies ici, dans l'ordre de leur création, avec leurs preuves et leurs limites —
> append-only, sans réécrire les entrées existantes. D267 est la décision nouvelle de la
> présente vague.

## D261 — LES CINQ ALÉAS RÉSIDUELS DU RENDEZ-VOUS DE QUIESCENCE (la vague 18, 24/11/2026 ; l'atelier BHQG73GZH)

**Le constat.** Un rendez-vous de quiescence qui n'énumère pas ses cas de course est une
affirmation, pas un mécanisme : cinq aléas peuvent rouvrir la fenêtre que la publication
atomique est censée fermer.

**Le geste.** Cinq aléas, chacun un refus nommé et un invariant d'état : (1) création d'un
thread pendant le rendez-vous → `THREAD-CREE-PENDANT-RENDEZ-VOUS` ; (2) retour de pile
pointant dans la plage remplacée → `RETOUR-PILE-DANS-PLAGE` ; (3) zone de croissance hors de
la portée ±2 GiB du rel32 → `HORS-PORTEE-REL32` ; (4) slot de 16 octets non réservé au build
→ `SLOT-NON-RESERVE` ; (5) verrou du patcheur détenu (deadlock `SuspendThread`) →
`LOCK-DETENU`.

**Les preuves.** `atelier-w17-patch-a-chaud/kit_bascule.py` : 16/16 = 7 cas de transaction
+ 1 rendez-vous nominal + 5 aléas + 3 invariants (recompté par
`scripts/vague19/recompte_banc.py`, écart zéro). Spec § spec 7.6.

**Les limites.** Le banc est un modèle ; aucun run au métal nu n'est revendiqué.

## D262 — LA LISTE BLANCHE FERMÉE DU PRESCRIPTIF (la vague 18, 24/11/2026 ; l'atelier JEEWKX9G8)

**Le constat.** Un document qui contient « commit » ou « remplacer » n'est pas pour autant
une procédure active : classer par mots-clés confond l'histoire et la consigne.

**Le geste.** `SOURCES-PRESCRIPTIVES.txt` énumère 64 sources autorisées, chemin + sha256.
La classification se fait **par le chemin**, jamais par le vocabulaire ; toute autre source
est refusée `SOURCE-NON-PRESCRIPTIVE`. La garde tourne au pre-commit AVANT la garde de
secrets ; les chemins `instructions/` sont classés en lecture seule (D266).

**Les preuves.** `scripts/vague18/garde_prescriptif.py`, scan 0 hors liste, fixtures 4/4.

**Les limites.** La liste est un état daté : sa modification est un commit visible, non une
propriété cryptographique. Spec § spec 7.8.

## D263 — LE COMPTEUR NV COMME ANCRE DE FRÂCHEUR PAR PROFIL (la vague 18, 24/11/2026 ; l'atelier HETETZNTH)

**Le constat.** Ni l'horloge du poste ni un horodatage de fichier ne résistent à un
administrateur qui remet l'ensemble ; la fraîcheur de l'état a besoin d'un compteur que
l'on ne peut pas faire reculer sans le dire.

**Le geste.** Compteur NV monotone (TPM 2.0 lorsque le profil en dispose, RPMB sinon) comme
plancher de fraîcheur par profil, comparé au plancher scellé du manifeste signé. Refus
fail-closed nommés : `ANCRE-PERDUE`, `SCELAGE-NON-ENREGISTRE`, `RETOUR-EN-ARRIERE`,
`INCREMENT-NON-MONOTONE`. L'agrégateur refuse le partiel.

**Les preuves.** `scripts/vague18/kit_tpm_r10.py`, simulateur 12/12. **Run matériel EN
ATTENTE** — aucun chiffre réel n'est publié.

**Les limites.** L'effacement du TPM ou le remplacement du média remet le compteur à zéro
(cérémonie de ré-enregistrement exigée) ; un TPM virtualisé ne prouve rien du silicium ; le
compteur prouve un plancher, pas l'identité de la version fraîche — le couple binaire + état
reste couvert par les témoins hors machine (D254, D267). Spec § spec 7.9.

## D264 — L'EXPANSION SOUS SCHÉMA STRUCTURÉ ET LA RÉPARATION BORNÉE (la vague 18, 24/11/2026 ; l'atelier LSV9ITVNG)

**Le constat.** La notation libre laissait au modèle la responsabilité de l'écriture ; la
campagne v5 (5/18) montrait que la variance d'écriture dominait le coût et les refus.

**Le geste.** Schéma fermé opcode / opérande / offset, rendu canonique unique, réduction
ddmin du contre-exemple, boucle de réparation bornée à trois tours, chaque conversion
consignée par classe de refus.

**Les preuves.** `scripts/vague18/expansion_structuree.py`, instrument 9/9 ; pré-enregistrement
(cible ≥ 15/18) consigné AVANT mesure. **Campagne servie EN ATTENTE.**

**Les limites.** Le rendu canonique supprime la variance d'écriture, pas celle du modèle.
Spec § spec 7.10.

## D265 — LE LINTER D'ÉDITION v2 PORTÉ À LA GÉNÉRATION (la vague 18, 24/11/2026 ; l'atelier CMAH20ZA5)

**Le geste.** Cinq classes falsifiables (phrases sémantiques, plages de décisions,
revendications de version, gallicismes anglais, numéraux de la prose) portées à la
génération v0.25.0 ; zéro résidu sur les cinq pièces, 5/5 contrôles négatifs, test du
lecteur 7/7 ; les pièces v0.24.0 intactes.

**Les limites.** L'extraction intégrale de l'ancien linter (1 991 tokens) n'est pas rejouée —
elle est remplacée par les cinq classes et le test du lecteur, et le rapport le dit. La
vague 19 porte ce linter dans la porte et l'étend de six classes (D268 ci-dessous).

## D267 — L'ANCRAGE DE TRANSPARENCE DES TÉMOINS D'ÉPOQUE, À SON STATUT APPLIQUÉ (la vague 19, 24/11/2026 ; atelier W19DEC)

**Le constat.** D254 nomme le trou : la restauration cohérente d'un couple binaire + état
échappe à toute ancre locale. D259 a fait du témoin hors machine une porte de release, mais
un témoin local (carte papier, journal Git poussé) reste une pièce privée : sa date est celle
que son détenteur veut bien montrer.

**Le geste.** Le témoin d'époque (édition, empreinte de l'artefact, empreinte de l'état,
date) peut être ancré hors de la machine — entrée de journal de transparence (Rekor) ou
horodatage qualifié (RFC 3161). **Statut appliqué : la règle est adoptée et outillée, le
déploiement n'est pas fait** — aucun témoin ancré n'existe à cette édition, et la porte le
déclare EN ATTENTE. Refus nommés : `ANCRE-INDISPONIBLE` (ancrage configuré, service
injoignable → release refusée), `TEMOIN-SANS-ANCHE` (jamais promu), `ANCRE-INCOHERENTE`
(empreinte ancrée ≠ témoin).

**Le delta au modèle de menace, aux deux bords.** *En ligne* (geste de release seulement) :
preuve indépendante d'existence et de temps, donc visibilité de la restauration cohérente ;
en contrepartie fuite de métadonnées (empreintes, cadence), dépendance à un tiers
(disponibilité, collusion de l'opérateur) et déplacement d'une part de confiance hors de la
machine. *Hors ligne* (chargement) : rien ne change — R10 ne fait aucun appel réseau,
l'absence de réseau est l'état normal, et un poste isolé conserve ses trois témoins locaux
sans preuve de temps indépendante. L'ancrage est une propriété de **release**, jamais une
condition de démarrage.

**Les limites.** Aucun ancrage n'est déployé : la ligne M9 de la matrice R10 reste EN
ATTENTE. Spec § spec 7.11.

## D268 — LA PORTE DE GÉNÉRATION PORTE LE LINTER : ONZE CLASSES, SIX RÉSIDUS SOLDÉS (la vague 19, 24/11/2026 ; atelier W19LINT)

**Le constat.** La porte d'édition v0.25.0 ne portait pas le linter : six résidus
inter-pièces ont passé la génération (étiquettes v0.24.0 au tableau §10 de la présentation,
§15.1 non qualifiée, D262–D264 annoncés-absents, « +1 » du banc 16/16, ordre du changelog,
numérotation mixte des Preuves §2).

**Le geste.** `scripts/vague19/porte_generation_v260.py` exécute le linter porté (cinq
classes) et six classes fail-closed ajoutées : VERSION-TABLE (présentation §10 == manifeste),
DECISION-RANGE (IDs ⊆ [D1, D267]), CHANGELOG-ORDER (dates croissantes), NUMEROTATION
(convention unique « spec § x.y »), BENCH-COUNT (compte recomposé depuis les cas du kit),
SEMANTIC-THREAT (chaque « détecté — refus » qualifié par classe d'adversaire et bord,
confronté à D254/D267). Les six résidus sont soldés à la source ; les cinq pièces sont
régénérées en v0.26.0 / spec v0.15.11 / Livre v1.10.

**Les preuves.** Porte : zéro rouge, onze classes vertes ; quatre contrôles négatifs refusés
nommément (libellé de version, ID hors plage, ligne de menace non qualifiée, compte de banc).
Rapport `atelier-w19-lint.rapport.txt`.

**Les limites.** La porte lit le texte extrait par `pdftotext` : un verdict dépend de la
version de l'extracteur (défaut nommé depuis l'Entrée 397) ; les 1 991 tokens de l'ancienne
extraction ne sont pas rejoués.

## D269 — LA PORTE LIT LA PROSE : QUINZE CLASSES, QUATRE RÉSIDUS SOLDÉS (la vague 20, 24/11/2026 ; atelier W20LINT)

**Le constat.** L'évaluation indépendante de v0.26.0 a trouvé un vrai trou de couverture : la
C6 ne confrontait que la table §10 de la présentation au manifeste, et le Livre annonçait
« l'édition courante v0.15.10 » et « révision v1.9 » dans sa prose. Trois autres résidus :
la présentation citait une « vague 16 » sans entrée au changelog, le −35,7 % ne se
recomposait pas depuis ses opérandes entiers, et le test du lecteur annonçait 7/7 en listant
neuf cas.

**Le geste.** Le linter passe à **quinze classes** : C12 VERSION-PROSE (toute « édition
courante vX » / « révision vX » / « spécification vX » confrontée au manifeste, le Livre
parlant de l'édition de la spécification), C13 WAVE-CONTINUITY (toute « vague N » de la
présentation a son entrée datée), C14 ABSTRACT-LENGTH (≤ 250 mots, premier bloc imprimé),
C15 READER-TEST-COUNT (le compte se recompose des cas énumérés). Les quatre résidus sont
soldés à la source ; cinq pièces régénérées (v0.27.0 / spec v0.15.12 / Livre v1.11).

**Les preuves.** Porte V1..V7 + L1..L15 : zéro rouge ; **8/8 mutations** refusées nommément
(dont une par nouvelle classe).

**Les limites.** La porte lit le texte extrait par `pdftotext` : un verdict dépend de
l'extracteur (défaut nommé). La C14 mesure le premier bloc imprimé, convention nommée — le
résumé complet du manuscrit reste long par choix éditorial, et la classe ne juge pas la
prose hors de ce bloc.

## D270 — L'ANCRAGE DE TRANSPARENCE EST APPLIQUÉ ; LE COFFRE DURCI SUR COPIES (la vague 20, 24/11/2026 ; atelier W20SEC)

**Le geste.** (1) Le témoin d'époque de v0.27.0 (édition, sha256 des cinq pièces, empreinte
d'état, date) est **ancré par horodatage RFC 3161** auprès d'une autorité publique ; le jeton
est vérifié HORS LIGNE (`openssl ts -verify` : OK) et son empreinte confrontée au témoin ;
la porte V6 ne passe que sur un reçu vérifié. Refus éprouvés : `ANCRE-INDISPONIBLE` (TSA
injoignable), `TEMOIN-SANS-ANCHE` (jeton absent), `ANCRE-INCOHERENTE` (témoin muté).
(2) Le coffre est durci **sur copies** : gate d'entropie ≥ 80 bits (6 mots = 77,5 refusés,
7 = 90,5 admis), Argon2id 256 MiB / t=4 / p=1, rotation rendant l'ancienne phrase
inopérante, falsification refusée nommément (6/6). (3) Les preuves symboliques (Tamarin,
ProVerif) sont **refusées nommément** : binaires absents du bac, la commande du poste réel
est imprimée, aucun verdict n'est fabriqué.

**Les limites.** L'ancrage dépend d'un tiers (disponibilité, politique de l'opérateur) et
publie des empreintes — c'est le delta écrit à D267 ; le chargement R10 reste sans réseau.
Le média FIDO2 hmac-secret est décrit, non exécuté (aucun authentificateur dans le bac).

## D271 — L'AUDIT TIRÉ PAR LE CONTENU, LE REGISTRE DES STATUTS, LE RÉ-ANCRAGE (la vague 21, 24/11/2026 ; atelier W21IMPR)

**Le constat, tiré des résultats de la vague 20.** (1) L'audit chaîné 1-sur-10 tirait des
INDICES fixes (0, 10, 20…) : ajouter un bloc en tête déplaçait tout l'échantillon sans que
personne ne le sache. (2) Le témoin d'époque ancré à D270 ne couvrait plus les pièces dès la
première régénération — la porte l'a refusé, ce qui prouve que la garde fonctionne, mais le
ré-ancrage dépendait d'un geste manuel. (3) Les statuts EN ATTENTE vivaient dispersés dans
cinq pièces, sans registre unique ni recomposition.

**Le geste.** (1) Le tirage devient CONTENT-ADDRESSÉ : un bloc entre dans l'échantillon si
les 32 premiers bits de son sha256 sont congrus à 0 modulo 10 ; six blocs tirés, 6/6 verts,
et quiconque lit les empreintes recompose l'échantillon. (2) La génération RÉ-ANCRE le
témoin à chaque passe (`generer_pieces_v270.py` appelle l'ancrage), et la porte V6 continue
de refuser tout témoin qui ne recouvre pas les pièces. (3) `STATUTS-EN-ATTENTE.md` devient le
registre unique (dix entrées, vocabulaire fermé, décision et geste par entrée) et la classe
**C16** recompose le compte annoncé dans la présentation depuis le registre.

**Les preuves.** Audit 6/6 par contenu ; V6 vert sur un témoin ré-ancré automatiquement ;
C16 : dix entrées == dix annoncées, dix refus de vocabulaire éprouvés hors vocabulaire.

**Les limites.** Le registre est un fichier du dépôt : sa modification est un commit visible,
non une propriété cryptographique. Le tirage par contenu ne garantit pas la couverture de
chaque famille de blocs — il garantit seulement la reproductibilité de l'échantillon.

## D272 — LA CIBLE RELATIVE, LES CONTEXTES D'EXÉCUTION, LE COMPTE DES FAULT, LA PÉREMPTION (la vague 22, 24/11/2026 ; atelier W22AUDT)

**Le constat, tiré de l'audit de la vague 21.** (1) La cible absolue de la recherche
(≤ 561 cycles) est déjà tenue par glibc : elle ne discrimine plus aucune implémentation.
(2) 239 des 320 vecteurs d'oracle fautaient faute de contexte, et aucune pièce ne publiait ce
compte. (3) Le registre des statuts pouvait grossir sans que rien ne signale une entrée
immobile.

**Le geste.** (1) La cible devient RELATIVE (≤ 0,90 × memchr) ; le balayage écrit est mesuré
à 1,88× memchr et le couloir est REFUSÉ NOM MÉ (COULOIR-DOMINE) — memchr est la référence.
(2) Un contexte standard (IAT bouchonnée, deux ABI, pile gardée, calendrier réel) porte les
vecteurs exécutés de 81 à 95 sur 235 (delta +14), 27 blocs restant sans exécution ; la classe
C17 recompose les trois comptes annoncés. (3) Chaque entrée du registre porte « inchangée
depuis N vagues » et C16 refuse au-delà de deux vagues sans justification.

**Les preuves.** Porte L1..L17, zéro rouge ; dix mutations refusées (dont C16 et C17).

**Les limites.** Le contexte générique ne remplace pas un harnais par bloc : les 27 blocs qui
fautent demandent leurs globals et leur IAT nommée — c'est porté au registre. La cible
relative dépend du memchr de la plateforme : elle mesure un écart, pas une vitesse absolue.

## D273 — LA BORNE DÉRIVÉE DU JOURNAL, LES HARNAIS PAR BLOC, LES CIBLES RELATIVES (la vague 23, 24/11/2026 ; atelier W23PROP)

**Le constat, tiré de l'audit de la vague 22.** (1) La borne de DECISION-RANGE était une
constante : le commit de la vague 22 est passé rouge (D272 > D271) parce que la constante
n'avait pas suivi le journal — une classe censée garder la dérive en produisait une. (2) La
cible ≥ 200 vecteurs exécutés supposait qu'un contexte générique suffirait. (3) Deux cibles
absolues (0,6 c/octet, 3 000 tokens) ne discriminaient plus.

**Le geste.** (1) La borne se LIT dans `docs/DECISIONS.md` (plus grand D consigné) ; la classe
suit le journal sans qu'on la touche. (2) Un harnais générique par bloc est synthétisé depuis
la spécification I (IAT citée, page de données large, cadre d'arguments, deux ABI, voisinage
amorcé) : **95/235 vecteurs** exécutés — inchangé — et les **27 blocs** fautifs sont nommés
avec leur cause (`READ_UNMAPPED`, `FETCH_UNMAPPED`) ; la cible ≥ 200 est MANQUÉE et le dit : la couverture réelle demande un
harnais par bloc construit sur sa carte d'adresses. (3) AES-GCM passe à une cible relative
(≤ 1,05 × OpenSSL EVP ; EVP mesuré 0,685 c/octet au bac, côté TRIADE ABSENT-MESURE) et
l'ajouter à un rapport ≤ 3,0 sur le budget d'édition adopté (mesuré **3,264 → manquée**) ; la
cible « ≤ 1,0 × le bras C » n'est pas calculable et n'est pas inventée.

**Les preuves.** Porte L1..L17, zéro rouge sur l'édition v0.28.0 ; la borne dérivée vaut 273
et accepte D273 ; dix mutations refusées.

**Les limites.** Le harnais générique ne couvre pas la moitié des blocs : la couverture réelle
demande un travail par bloc. La cible relative d'ajouter repose sur le budget adopté, pas sur
une mesure du bras C qui n'existe pas au dépôt.

## D274 — LE STATUT SE DÉRIVE, LE COMPTE SE RECOMPOSE, LE TITRE S'ALIGNE (la vague 24, 24/11/2026 ; atelier W24AUDT)

**Le constat.** L'évaluation de v0.28.0 a trouvé une contradiction franche : trois pièces
annonçaient l'ancrage « NON DÉPLOYÉ » alors qu'il était déployé depuis la vague 20, et le
linter ne pouvait pas la voir — le statut était de la prose. Elle a trouvé aussi trois trous
démontrables : le compte de classes annoncé n'était pas recomposé, la vague du titre n'était
pas confrontée à l'édition, et deux formes typographiques (capitales espacées, « est la vX »)
échappaient à C12.

**Le geste.** (1) Le statut d'ancrage se DÉRIVE du journal append-only
(`scripts/vague24/statut_ancrage.py`) : déployé si une entrée vérifiée recouvre les pièces de
l'édition courante, en attente sinon ; trois pièces le portent, la classe **C20** refuse tout
écart dans les deux sens. (2) **C18** recompose le compte de classes depuis le source du linter
(vingt à cette édition) ; **C19** confronte la vague du titre à celle de l'édition ; une
**normalisation typographique** (NFKC, capitales espacées, variantes) sert C12 et C19.
(3) Les six résidus sont soldés à la source (sous-titre, en-tête et avant-propos du Livre,
§ 2.1 du manuscrit, ratio 63,39/19,66, partition 320 = 235 + 85).

**Les preuves.** Porte L1..L20, zéro rouge ; treize mutations refusées nommément (dont une par
nouvelle classe) ; statut dérivé DÉPLOYÉ (jeton RFC 3161 vérifié, journal append-only).

**Les limites.** Le statut dérivé vaut ce que vaut l'autorité d'horodatage ; le compte de classes
compte les classes DÉCLARÉES dans le source — une classe écrite mais jamais exécutée serait
comptée (défaut nommé, non couvert).

## D275 — LA PROSE DE STATUT SE DÉRIVE : DÉPÔTS, PREUVES, TITRE D'ANNEXE (la vague 25, 24/11/2026 ; atelier W25DERV)

**Le constat (l'évaluation de v0.29.0).** Quatre résidus, tous de la même classe : un statut
tapé. (a) le paragraphe Data availability annonçait le DOI de version courante de v0.29.0 alors
que ce DOI est celui de v0.23.2 et que v0.29.0 n'est pas mintée — trois états incompatibles dans
un paragraphe ; (b) Tamarin/ProVerif « absents du laboratoire » alors qu'ils sont installés depuis
la vague 14 et que L3 est vérifié ; (c) le § 2.1 disait encore la spécification v0.15.8
« accompagnée » ; (d) le ratio par multiplication des preuves portait ses opérandes à l'envers
(19,66/63,39). Deux de ces quatre étaient des correctifs que j'avais ANNONCÉS en v0.29.0 sans les
vérifier : les chaînes de remplacement ne correspondaient pas et rien n'a signalé l'échec.

**Le geste.** (1) `DEPOTS.jsonl` — douze dépôts, un DOI par ligne, unicité vérifiée ; le
paragraphe Data availability est DÉRIVÉ du registre : dernier dépôt publié v0.26.0
(10.5281/zenodo.24499428), l'édition courante explicitement non mintée, aucun DOI de version
courante cité. (2) `PREUVES-STATUTS.json` — six familles de preuve (Tamarin, ProVerif, NV, métal,
dudect, ancrage), verdict et cause par ligne ; la limite Tamarin du manuscrit et le § 9 de la
présentation se dérivent du registre. (3) § 2.1 : v0.15.14 accompagnée, v0.15.8 référence datée.
(4) Ratio par multiplication remis dans l'ordre canonique. (5) Le titre de l'annexe B se
recompose du contenu réel de la table (`scripts/vague25/deriver_prose.py`).

**La leçon de méthode, consignée.** Un correctif n'est fait que s'il est VÉRIFIÉ par relecture du
fichier écrit : le script de dérivation porte cinq assertions de contrôle et échoue bruyamment
sinon. La vague 24 avait corrigé deux fois la même chaîne sans la relire.

**Les limites.** Les registres disent ce qu'on y met : DEPOTS.jsonl a été reconstitué depuis le
journal de publication, pas depuis Zenodo (aucun réseau) — un DOI faux y resterait faux et C21
le refuserait seulement s'il était dupliqué ou incohérent avec son voisin.

## D276 — LE REGISTRE DES CIBLES, LE SUJET NOMMÉ, LA CLASSE C25 (la vague 26, 24/11/2026 ; atelier W26CIBL)

**Le constat (l'évaluation de v0.30.0).** Trois cibles « ajouter » coexistaient sans table
canonique (budget 4 500 de la cinquième campagne, manquée de 104 ; faisabilité ≥ 15/18, 5/18 ;
D264 structurée, jamais servie) et la cible AES-GCM 1,05× ne nommait pas son sujet : le couloir
VAES, non écrit, ou le couloir entrelacé, mesuré à 1,26×. Un lecteur ne pouvait pas savoir si
1,26× était un échec contre 1,05×.

**Le geste.** `CIBLES.md` — onze cibles, une ligne chacune (sujet exact, périmètre, cible,
mesuré, verdict, décision, campagne), les verdicts PORTÉS tels que publiés, aucune cible
re-tirée. Le sujet de CIB-AES-105 est nommé (couloir VAES) ; le couloir entrelacé est enregistré
HORS SUJET avec ses mesures (0,7271 c/B, 2 978,2 cycles, 1,26 × EVP) et sans cible relative
propre. Les trois cibles « ajouter » sont dites à trois étages. Les preuves publient le registre
(section 4 bis) ; la classe **C25** refuse une mesure effacée, un verdict retourné (« manquée »
suivie de « tenue ») ou un couloir entrelacé dit « manqué » contre 1,05×.

**Les preuves.** Porte L1..L25 ; deux contrôles négatifs nouveaux (mesure effacée, verdict
retourné).

**Les limites.** C25 vérifie quatre ancrages publiés et l'unicité du registre, pas la véracité
des mesures elles-mêmes : un chiffre faux porté au registre passerait toutes les classes.

## D277 — LA VAGUE 35 AUX PROMPTS 3-6 ET 8 : LA FAISABILITÉ « AJOUTER » SOUS CONTRAINTE CLIENT TENUE, LE COULOIR PIPE-MCA MESURÉ AU MÉTAL, LA DÉCOMPOSITION PAR SOUS-ENSEMBLES LIVRÉE, L'E2E COMPOSÉ TENU, LES ARTEFACTS TRANSFÉRABLES EXTRAITS (la commande du maître « go pour 3-6 et 8 », le 06/12/2026 ; les cinq plans gelés par hash AVANT toute mesure — d5a45876… · c6333320… · 45bb83c2… · 542a369d…) : (P3) LA CAMPAGNE D264 au bras client-seul [llguidance 1.9.1 + le tokenizer Qwen à l'empreinte consignée, le schéma fermé opcode/opérande/offset, la boucle ≤ 3 tours, le juge expandeur_add.py INTACT] : le gate SERVING-ABSENT re-frappé, la fidélité 10 sorties zéro hors-schéma, **18/18 verts à 656 tokens médians — CIB-ADD-STRUC TENUE** (l'amorti échecs inclus 651,28, IC95 [645,6 ; 656,1], la re-tokenisation écart 0, les contrôles 7/7, la clôture recomposée) ; (P4) LA TRANSFORMATION PIPE-MCA [le FRAPPE4 scindé, le pipeline AES-then-GHASH explicite, llvm-mca 1057→868 cycles −17,9 %] éprouvée aux SIX portes au silicium du runner [dont LA PARITÉ FIPS 197 256/256 NOUVELLE] : le gain d'entrelacement −11,1 %/−11,3 % au métal (la pièce la plus rapide du dépôt à 4 Kio), **CIB-AES-512-INTER ≤ 1,5× EVP MANQUÉE à 4,29×/4,12×** — le mur vaesenc STRUCTUREL confirmé au geste, l'écart exact publié ; (P5) le rejeu L3 VERIFIED 1 122 pas à la sixième environment + LA DÉCOMPOSITION PAR PAIRES (dix modèles CF3-v3e, la garde PhraseVivante corrigée à la faute nommée, le lemme-paire au mur du bac exit 251, la composition consignée, la consigne-maître gravée) ; (P6) LA COMPOSITION memo v2 + cache de verdict + cristallisation R6 : **CIB-E2E-COMPOSE ≤ 20 × C TENUE à 14,90 × C** (la froide 87,5 × C publiée côte à côte, l'identité byte-identique aux 9 mesures, les contrôles 3/3, l'entrée OPT-22) ; (P8) le framework terrain-evidence [journal de preuves · grille F/L · garde dérivée], le linter de provenance autonome [la démonstration externe 6 VERT 0 ROUGE, les contrôles 4/4], le protocole RL à récompense typée — aucun scellé touché. **Alternatives rejetées** : le re-tirage d'une cible manquée (jamais — CIB-AES-512-INTER publiée manquée avec l'écart) ; l'habillage du pointeur-seul en écriture libre (les deux périmètres nommés, le TPL-ADD-v2 5/18 demeure) ; la table C.3 reproduite de mémoire (jamais une valeur inventée — la confrontation des deux implémentations) ; le mutant au macro mort (la faute nommée, la cible vivante) ; la décomposition déclarée preuve (INCOMPLETE demeure INCOMPLETE — la voie livrée au maître, pas un verdict).
## D278 — LA REQUALIFICATION D'ÉCHELLE : LA COURBE DU MUR À CINQ TAILLES AUX OPÉRANDES EXACTS, LES QUALIFICATIFS BORNÉS À LEURS OPÉRANDES, LA CLASSE C40 CLAIM-SCALE (le prompt P1 de la vague 35 la suite, la commande du maître « on enchaine sur la suite », le 06/12/2026 ; le plan gelé PLAN-W35P1REQUAL.md sha256 fef8e09c… AVANT toute donnée) : (1) LA RECOMPOSITION DEPUIS LES SORTIES BRUTES [les cinq synthèse-preuves-colab.json + le bac : la courbe mur-L2 À CINQ TAILLES 11,2 Gio → 645,686 s · 14,0 → 617,98 · 22,0 → 1 053,744 · 49,5 → 1 062,643 · 82,0 → 1 745,01 s ; L1a légitime 572,393 · 668,247 · 805,461 s ; le négatif 368,689 · 480,787 · 686,736 · 1 242,333 s puis TIMEOUT 1 802,212] ; (2) L'ÉCART D'OPÉRANDE NOMMÉ [le « 14,3 Gio » publié à la v0.39.0 ne se recompose d'AUCUNE sortie brute : ulimit -v = 14 680 064 Kio = 14,0 Gio EXACTEMENT (le quotient 2²⁰, comme les quatre autres plafonds 11,2000 · 22,0000 · 49,5000 · 82,0000) — la glisse de transcription d'antan (le worklog porta « 14 800 064 Kio = 14,3 Gio »), corrigée à la v0.40.0, AUCUNE valeur mesurée touchée (l'octet mesuré est le plafond Kio même)] ; (3) LA LECTURE REQUALIFIÉE [le temps-au-mur CROISSANT GLOBALEMENT ×2,70 sur la plage ×7,32 — NON MONOTONE au point 14,0 Gio (−4,3 % : « plus de mémoire tient strictement plus longtemps » est FAUX à ce point), QUASI CONSTANT de 22,0 à 49,5 Gio (+0,8 %), la croissance SOUS-LINÉAIRE à rendements décroissants (l'ajustement log-log aux cinq points T ~ M^0,47, R² = 0,87 ; L1a aux trois points T ~ M^0,25, R² = 0,97) ; le segment 22,0 → 82,0 ×3,73 la mémoire pour ×1,66 le temps (exposant local 0,38) — ×3,7 N'EST PAS un ordre de grandeur, la plage complète ×7,3 non plus ; « superlinéarité démontrée », « strictly longer », « un ordre de grandeur (×3,7) », « INATTAQUABLE » et « CLOS » RETIRÉS de la prose vivante (l'histoire citée demeure) ; le mur tient à toute taille ÉPROUVÉE, les murs virtuels posés par le notebook — structurel au-delà du périmètre éprouvé NON REVENDIQUÉ (aucun run sans plafond ne sépare le mur de l'outil du mur du problème)] ; (4) LA CLASSE C40 CLAIM-SCALE AU LINTER [40 classes : tout qualificatif d'échelle porte ses opérandes et un test de recomposition — les bannis refusés hors citation, tout opérande Gio/GiB recomposé de la table consignée (le module partagé atelier-w35p1requal/table_operandes.py, la MÊME source de vérité que le générateur), les grandeurs dérivées recomposées, « ×10 » jamais, la courbe à cinq tailles complète au manuscrit] ; (5) LE REGISTRE DÉRIVÉ [PREUVES-STATUTS.json : les lignes L1a/L2/négatif/statut requalifiées, les 13 valeurs mesurées vérifiées inchangées, les 3 qualificatifs bannis absents]. **Alternatives rejetées** : toucher une valeur mesurée (jamais — la partition D.11 : les valeurs immuables, la dérivation corrigée) ; garder l'opérande fautif 14,3 « pour ne pas déranger » (la recomposition est la loi — l'écart nommé, jamais habillé) ; déclarer le mur « structurel » sans bornage (l'extrapolation n'est pas une mesure) ; bannir « order of magnitude » partout (le H5 d'antan « within one order of magnitude » est une AUTRE claim, pré-enregistrée, hors du périmètre de la courbe — les bannis sont nommés un à un).

## D279 — LA CÉRÉMONIE D'ÈRE ED25519 VÉCUE : la liste prescriptive SOURCES-PRESCRIPTIVES.txt signée à la clé d'ère Ed25519 TENUE HORS LIGNE par le maître, la signature vérifiée à LA COMMANDE EXACTE DE LA GARDE avant tout commit, le mode non-régression PREND FIN (SOURCES-PRESCRIPTIVES.etat.json retiré au même commit — la dette nommée à la naissance [l'Entrée 539, CEREMONIE-ERE-ED25519.md, l'atelier-w35p7garde] soldée, la dérive de l'état 542 close) ; seuls .sig et .pub.pem ont quitté la machine du maître, la clé privée demeure hors ligne (D87/D183 : le laboratoire ne signe jamais)

**Le geste du maître (le 06/12/2026, au kit v100).** Selon le kit TRIADE_kit_ceremonie_ere_ed25519_v100 (la commande « fais un kit pour la cérémonie avec un batch 1clic et le fichier à signer dedans » — le kit au coffre /archive/test), le maître signa hors-ligne LA LISTE COURANTE du dépôt : SOURCES-PRESCRIPTIVES.txt, 9 616 o, sha256 30322dffe8d6b42ed4f4edb30d67150a6b3d467f69dae26940d2ecfec864da97 (l'état 549, commit c3a7aca…). Seuls DEUX fichiers revinrent de la machine hors ligne : SOURCES-PRESCRIPTIVES.sig (64 o, PureEdDSA message brut, sha256 ec7783945ba9b88959ad7b209b0379d253975ceff2054a3b343faed4e1b8dafc) et SOURCES-PRESCRIPTIVES.pub.pem (sha256 ac6be798f0526670d4ecfc5db9b1dac713af79c3f23248c0213842ff0aa2e2ee) — la clé privée JAMAIS (elle naît et vit hors ligne, sauvegarde papier autorisée).

**La vérification du labo (sur pièces, AVANT tout commit).** CONSTATER : le kit recoupé pièce à pièce au MANIFESTE-KIT.txt — 14 pièces VERTES byte-byte ; l'empreinte de la liste == l'attendue 30322dff…, la copie du kit == la liste de la racine du dépôt octet pour octet. VÉRIFIER : LA COMMANDE EXACTE DE LA GARDE (openssl pkeyutl -verify -in SOURCES-PRESCRIPTIVES.txt -sigfile SOURCES-PRESCRIPTIVES.sig -pubin -inkey SOURCES-PRESCRIPTIVES.pub.pem -rawin) — « Signature Verified Successfully », re-vérifié au dépôt même après le commit de disposition. CONSIGNER : le PV-CEREMONIE-ED25519.txt composé par le moteur + le zip preuves-ceremonie-ed25519-20261206T104705Z.zip (sha256 2ceec3c0…) DÉPOSÉS au coffre /archive/test (la route du maître — LISEZMOI-DEPOT-TEST.txt § 3 : la liste + la signature + la clé publique + le PV + le manifeste) ; les pièces dépliées au dépôt à atelier-w35p7garde/preuves-ceremonie/, la vérification du labo à atelier-w35p7garde/preuves-labo/RAPPORT-VERIFICATION-20261206.txt.

**La disposition au dépôt (constatée au geste).** Le commit porte la signature + la clé publique ENSEMBLE (jamais la clé privée) et RETIRE SOURCES-PRESCRIPTIVES.etat.json au même commit. La garde AVANT : [REFUS] LISTE-NON-SIGNEE (l'état consigné dc2fed27… ≠ courant 30322dff…) + [REFUS] SOURCE-NON-PRESCRIPTIVE (REPRISE_PROJET.md). La garde APRÈS : « [VERT] la liste prescriptive : signature Ed25519 VIVANTE » — LA DETTE EST MORTE. Demeure le refus SOURCE-NON-PRESCRIPTIVE, PRÉEXISTANT depuis la 542 : la liste signée gèle les empreintes prescrites à l'état 542 (REPRISE_PROJET.md d6fafd2d…) tandis que le fichier avança aux Entrées 543-549 (c8e205c9…) — la régénération de la liste + sa re-signature à la clé du maître accompagneront l'Entrée au REPRISE (la présente diffère l'Entrée 550 au REPRISE à ce geste : la liste signée ne bouge plus sans la clé ; l'entrée vit au worklog et au présent registre).

**La conséquence gravée (règle 4 de la spécification d'ère).** Toute mise à jour future de la liste exige la clé : le maître signe la nouvelle liste hors-ligne, le commit porte liste + signature ensemble. La cérémonie d'ère du 05/12 (VAES512, l'Entrée 541) demeure VÉCUE ET CLOSE ; la présente — celle « qui demeure à la suite du maître » à l'Entrée 549 — est VÉCUE.

**La garde tenue (D87/D183).** Le laboratoire ne signe jamais : AUCUNE clé privée n'entra au kit, au bac, au coffre ni au dépôt ; l'épreuve ad hoc du kit vécut à la clé de laboratoire jetable (détruite au terme, l'Entrée 539).

## D280 — LA RE-SIGNATURE DE LA LISTE PRESCRIPTIVE VÉCUE (le retour du maître « fichier signé dans /archive/test du drive », le 06-07/12/2026) : la liste prescriptive RÉGÉNÉRÉE aux empreintes de l'état 552 (sha256 4322ffca16cd67eb9eb6b896aacfd59419b6279daaeb1f4883881dc296122c36 — 110 sources, seule REPRISE recalée, de d6fafd2d… [l'état 542 gelé] à d2b0db6c… [l'état 552]) signée à LA MÊME clé d'ère Ed25519 tenue hors ligne que la cérémonie de la 550 (clé publique sha256 ac6be798…, l'entrée D279) — la signature (64 o, sha256 86c8df20…) vérifiée à LA COMMANDE EXACTE DE LA GARDE (openssl pkeyutl -rawin : « Signature Verified Successfully ») ; l'écart SOURCE-NON-PRESCRIPTIVE nommé depuis la 542 est SOLDÉ pour sa plage (la liste signée gelait l'état 542, les fichiers avancèrent aux 543-552) ; le retour MINIMAL : les DEUX pièces seules déposées directement au coffre /archive/test (.pub.pem 19:28:10Z puis .sig 19:44:16Z, l'horloge du Drive — jamais un zip du maître cette fois, la consigne « seuls .sig et .pub.pem reviennent » tenue à la lettre), le PV et le zip de preuves composés au retour par LE MOTEUR PUBLIC du kit v110 (PV-RESIGNATURE-ED25519.txt + preuves-resignature-ed25519-20261206T195859Z.zip, déposé au /archive/test).

**Le recoup de lignée (la garde de lignée du kit v110).** La clé publique rapportée : sha256 ac6be798… == LA CLÉ D'ÈRE consignée D279 == la clé publique au dépôt byte-byte — LA CLÉ D'ÈRE DE LA 550 RESSERT, exactement la prescription ; une clé neuve eût été refusée nommément (le code 7 du moteur, prouvé au bac à la livraison du kit).

**La disposition au dépôt (règle 4, constatée au geste).** Le commit porte LA LISTE RÉGÉNÉRÉE + LA SIGNATURE ENSEMBLE : SOURCES-PRESCRIPTIVES.txt 30322dff… → 4322ffca…, SOURCES-PRESCRIPTIVES.sig ec778394… → 86c8df20…, la clé publique INCHANGÉE byte-byte (la lignée). La garde release : « [VERT] la liste prescriptive : signature Ed25519 VIVANTE ». Le recoup avant commit : « [REFUS] SOURCE-NON-PRESCRIPTIVE — REPRISE_PROJET.md » — LE NOUVEAU CYCLE NOMMÉ : la liste signée gèle l'état 552, le fichier avança aux blocs 554-555 (les registres vivent) ; l'écart 554-555 est le premier du cycle neuf, soldé par la prochaine re-signature à la clé du maître (la conséquence gravée à D279 reconduite : toute mise à jour future de la liste exige la clé).

**La conséquence gravée (la règle 4 reconduite).** La boucle de re-signature est DÉSORMAIS un cycle vécu et outillé : la liste régénérée à l'état N (l'atelier + le kit), la signature à la clé d'ère hors ligne du maître (jamais une neuve), le commit porte liste + signature ENSEMBLE, l'écart accumulé meurt à chaque cérémonie.

**La garde tenue (D87/D183).** Le laboratoire ne signe jamais : seuls .sig et .pub.pem quittèrent la machine du maître, la clé privée demeure hors ligne ; aucune clé privée n'entra au kit, au bac, au coffre ni au dépôt ; les pièces du maître jamais retouchées (dépliées, recoupées, jamais réécrites). Les pièces au dépôt : atelier-ceremonie-resignature-v110/preuves-resignature-20261206/ [les deux pièces du maître + la liste signée + le manifeste + le PV + le zip + le rapport du labo RAPPORT-VERIFICATION-RESIGNATURE-20261207.txt].

## D281 — LES SIX RÉSIDUS ÉDITORIAUX DE L'ÉVALUATION VAGUE 36 CORRIGÉS À L'ÉDITION v0.40.1 (le prompt P1 de l'évaluation du 09/12/2026 — l'analyse indépendante du maître, EVALUATION-TRIADE-vague36.md ; AUCUNE valeur mesurée touchée, AUCUNE cible re-tirée — la partition D.11 tenue : les valeurs immuables, les dérivations corrigées) : (1) LE CHANGELOG GELÉ RÉORDONNÉ [v0.39.0 PRÉCÈDE v0.40.0 à date égale (tous deux datés du 6 déc. — l'ordre secondaire : la version sémantique ; l'entrée corrective v0.40.1 du 9 déc. clôt la liste, la date croît strictement] ; (2) LA NOTE (v0.31.0) REPLACÉE à son rang de version [avant la note (v0.33.0) — la numérotation LaTeX suit : D.7 = v0.31.0 désormais, D.10 = v0.37.0 ; les notes citées D.11 (v0.39.0) et D.12 (v0.40.0) CONSERVENT leurs numéros — aucune référence externe cassée] ; (3) LE STATUT DU §7.10 DE LA SPÉCIFICATION DÉRIVÉ des registres [la prose d'antan « la campagne servie est EN ATTENTE d'un serving à structured output » périmait depuis les vagues 31-35 : la campagne A COURU (W35P3ADD, D277) — CIB-ADD-STRUC TENUE 18/18 à 656 tokens médians sous contrainte CÔTÉ CLIENT (llguidance, le masque SERVING-ABSENT nommé au gate — le serving à structured output demeure absent au bord, JAMAIS habillé) ; la spécification avance à v0.15.21, le statut se dérive de CIBLES.md] ; (4) LA LIGNE INTÉGRALE CIB-AES-512 PORTE LA MESURE MÉTAL DE LA VAGUE 32 [4,92 × (495,7/100,7) / 4,90 × (490,8/100,2) — recalculés d'analyse-metal.json, JAMAIS retapés ; la tête compacte se RECOMPOSE de la ligne (mesuré 4,92 désormais) ; le verdict DEMEURE MANQUÉE, la cible ≤ 1,05× JAMAIS re-tirée ; les DEUX siliciums nommés : l'EVP au métal 100,7/100,2 ns ≠ le plafond d'ère du bac 143,4/143,6 ns] ; (5) LA FORENSIQUE DE L'ERRATUM D278 RECOMPOSANTE [la phrase d'antan « la division au diviseur glissé 1 024 000 eût donné 14,34 » ne se recomposait pas d'elle-même — 14 800 064 ÷ 1 024 000 = 14,45, PAS 14,34 ; la correction nomme les DEUX glisses séparément : le NUMÉRATEUR transcrit fautivement (14 680 064 → 14 800 064 : 14 800 064 ÷ 2²⁰ = 14,11 ; ÷ 1 024 000 = 14,45 — sous AUCUN diviseur il ne rend « 14,3 Gio ») et le QUOTIENT (« 14,3 » ne recompose QUE du VRAI numérateur au diviseur glissé : 14 680 064 ÷ 1 024 000 = 14,34) ; corrigé au rapport d'atelier (lu verbatim par le preuves), au module partagé recomposer_operandes.py et à recomposition.json régénéré] ; (6) « LE QUOTIENT DES RÉGIMES 13,6× » RECOMPOSÉ AUX OPÉRANDES NON ARRONDIS [1 056,04 ÷ 77,49 = 13,63 — les opérandes non arrondis des registres (atelier-w28harnais/volumes-resultat.json) ; les arrondis imprimés 1 056 ÷ 77 = 13,71 : l'écart d'arrondi NOMMÉ, porté aux annexes et au preuves v0.40.1]. **Alternatives rejetées** : corriger les valeurs mesurées pour « arrondir » la forensique (jamais — l'octet mesuré 14 680 064 est immuable, c'est la prose qui dérive) ; re-tirer la cible AES au motif de la mesure métal (jamais — la ligne GAGNE la mesure, le verdict demeure) ; renuméroter les notes à la main (LaTeX renumérote — la machine dérive, la main ne retouche pas) ; toucher au noyau v0.40.0 (les six résidus vivent aux annexes, à la spécification, au registre et au preuves — le noyau RECONDUIT byte-byte, l'édition corrective v0.40.1 le porte tel quel).

## D282 — LES CLASSES C41 CHANGELOG-ÉGAL-DATE ET C42 REGISTRE-COUVERTURE AU LINTER D'ÉDITION (42 classes — le prompt P1 de l'évaluation vague 36 : « la classe d'erreurs que le linter est censé fermer » outillée pour ne plus réapparaître) : C41 [LES LISTES GELÉES ORDONNÉES : le changelog lu À LA PIÈCE (pdftotext des annexes — plus jamais la source d'un atelier périmé : la faille nommée, la chaîne de lecture de C8 datait de l'assemblage v0.38.0 et lisait atelier-w34edito, l'édition v0.40.0 vivait à l'atelier-w35p1requal — l'inversion v0.40.0/v0.39.0 passa la porte pour cette cause MÉCANIQUE, la correction porte la lecture à la pièce même) ; les dates croissantes ; À DATE ÉGALE la version sémantique strictement croissante ; les notes d'édition ordonnées par version, leur numérotation D.n strictement croissante] ; C42 [LE REGISTRE COUVRE LE MANUSCRIT : toute mesure publiée au noyau pour une cible nommée vit à LA LIGNE de la cible au registre — les fenêtres des mentions CIB-* portent leurs ratios, chaque ratio doit vivre à la ligne OU se recomposer du quotient de deux opérandes de la ligne (la règle des gains : 4,93 = 501,8/101,7) ; les PAIRES D'ANCRAGE des campagnes dont la cellule de table pdftotext éloigne le label (CIB-AES-512 ↔ 4,92/4,90/495,7/490,8/100,7/100,2) vérifiées à la pièce ET exigées à la ligne]. **Les contrôles négatifs** : l'inversion des entrées à date égale → C41 refuse ; la note replacée hors rang → C41 refuse ; la mesure métal retirée de la ligne CIB-AES-512 → C42 refuse (« la mesure 4,92 publiée au noyau absente de la ligne intégrale ») ; un ratio de fenêtre absent de la ligne → C42 refuse. **Alternatives rejetées** : étendre C8 à la pièce (C8 lit la SOURCE pour ses ancres LaTeX — C41 lit la PIÈCE, les deux surfaces couvertes, la faille de chaîne fermée des deux côtés) ; un C42 « tout ratio du manuscrit au registre » (les ratios CITÉS de la littérature — SuperCoder 1,46× — et les grandeurs dérivées de la courbe du mur ne sont pas des mesures de campagne : la fenêtre de la cible nommée est le périmètre honnête) ; la liste blanche codée dure des paires (les paires d'ancrage portent leur VÉRIFICATION — chaque composant exigé à la ligne ET constaté au noyau, jamais une confiance aveugle).

## D283 — LES CINQ PLANS PRÉ-ENREGISTRÉS DE LA VAGUE 36 ET LES DEUX KITS AU MAÎTRE (les prompts P2–P7 de l'évaluation — la discipline d'antan reconduite : le hash AVANT toute donnée, les cibles jamais re-tirées, aucun chiffre produit au labo) : (P2) PLAN-W36MURSTAT.md [fd74126c… — la consolidation statistique de la courbe du mur : ≥3 runs indépendants par taille aux points 11,2 et 14,0 Gio (le test de la non-monotonie), ≥2 aux trois autres si le compute le permet, les plafonds ulimit aux quotients 2²⁰ consignés, chronomètre monotone, sorties brutes archivées ; l'IC bootstrap 95 % sur l'exposant à ≥10 000 rééchantillonnages, la graine 20261209, le rejeu bit-identique exigé ; LA RÈGLE DE REQUALIFICATION PRÉ-ENREGISTRÉE : « non monotone au-delà du bruit » ne demeure publié QUE SI les intervalles par point le supportent, sinon l'indétermination est nommée ; le statut INCOMPLETE et la décision voie 3 INCHANGÉS] — L'ANALYSEUR LIVRÉ ET ÉPROUVÉ AU TÉMOIN [analyseur_bootstrap_w36.py 8951afd3… : la série d'antan n=1 par taille — b = 0,472, R² = 0,873, IC95 [0,273 ; 0,879], la CORROBORATION de l'estimation indépendante de l'évaluateur (≈ [0,27 ; 0,88]), le rejeu à graine identique BIT-IDENTIQUE — l'outil vit, aucun run neuf produit au labo] ; (P3) PLAN-W36ROOFLINE.md [3579d593… — le plancher structurel vaesenc zmm du Zen 5 aux paramètres du modèle Znver5 à llvm-mca 19.1.7 (l'outil d'antan, la prédiction 1057→868 cycles de la vague 35), la distance au plancher de chaque pièce mesurée en tableau généré aux opérandes non arrondis, la variante ctr8-zmm (clés hoistées hors boucle, 8 groupes entrelacés, GHASH Karatsuba) puis ctr16 si les 32 registres le permettent, le screening llvm-mca AVANT toute mesure, les portes au silicium d'abord ; CIB-AES-512-INTER ≤ 1,5× EVP INCHANGÉE JAMAIS RE-TIRÉE — si le plancher publié la rend structurellement inatteignable, l'amendement motivé est PROPOSÉ en décision append-only SANS être appliqué] ; (P4) PLAN-W36HERITAGE.md [66d792e7… — l'ajout par héritage sous contrainte client : le diff structuré D264 étendu à la composition par pointeurs vers blocs scellés (R7 : identifiant + empreinte, le client expande et vérifie, seuls les octets de colle émis), llguidance côté client, le masque SERVING-ABSENT nommé au gate, la boucle ≤ 3 tours, le juge D264 INTACT à l'empreinte vérifiée avant/après, la grille des 18 tâches à la graine 20261117 l'ordre jamais re-tiré ; les cibles pré-enregistrées : faisabilité ≥ 15/18, l'amorti échecs inclus ≤ 150 tokens, le compte v3 avec la lecture refacturée côte à côte, le ratio au plancher 24,5× publié ; LA RELATION AU RUN RL NOMMÉ : la campagne est indépendante du run v14 (un autre modèle de coût), les deux verdicts publiés côte à côte, aucun ne conditionne l'autre] ; (P5) PLAN-W36ORACLE.md [934c3943… — la dérivation déterministe non-LLM de TOUTES les constantes cryptographiques du corpus (la voie arithmétique entière exacte, la confrontation quadruple spec↔harnais↔hashlib↔vecteurs RFC, zéro divergence exigée, chaque divergence un refus nommé qui ARRÊTE la campagne) + la campagne de mutation de la couche I aux cinq familles pré-enregistrées (M-PRE la pré-condition affaiblie · M-POST la post-condition fausse · M-INV l'invariant rompu · M-VEC le vecteur altéré · M-SIG l'exigence hors contrat — le témoin négatif qui nomme la limite), la graine 20261209, les copies de laboratoire (les arbres signés INTACTS), le taux de détection par famille, les survivants nommés avec leur cause, le gap résiduel publié ; le rejeu deux fois bit-identique, le contrôle négatif vécu : restaurer une spécification mutée doit rendre l'oracle vert] ; (P6) PLAN-W36L1A.md [9f693a37… — la frontière formelle à deux voies : la voie A la clôture compositionnelle de L1a (le but décomposé en obligations source pré-prouvées réutilisant L1c/L2a, les heuristiques Tamarin ordonnées et consignées ; au mur : la mécanisation Coq/Isabelle sur la sémantique opérationnelle existante aux 13 règles, obligations Init/préservation, une obligation affaiblie doit être attrapée) ; la voie B TOUJOURS LIVRÉE : le benchmark public formal-walls (les dix modèles CF3-v3e byte-identiques aux scellés, la courbe à cinq tailles aux opérandes recomposés, L'IC BOOTSTRAP SUR L'EXPOSANT publié avec la frontière, le rejeu aux six environnements, le runbook) — L1a/L2 INCOMPLETE DEMEURE INCOMPLETE tant qu'aucune preuve n'est déchargée]. **LES KITS AU MAÎTRE** : le kit formal-walls assemblé au bac (assembler_formalwalls_w36.py — le manifeste à l'empreinte de chaque modèle, les consignes de rejeu) ; le kit dudect VÉRIFIÉ (le prompt P7 : l'autotest du mécanisme, l'agrégateur fail-closed refusant tout run manquant — le contrôle négatif VÉCU au bac, l'empreinte du mesureur vérifiée, la table des statuts « awaiting » INCHANGÉE jusqu'au recoupement des témoins signés ; n ≥ 10 par N ∈ {60, 200, 400} sur ≥ 2 machines, l'affinité de cœur fixée, l'empreinte CPU et l'état de fréquence consignés, l'investigation des pics tls13-02/tls13-13 à N=200 aux causes candidates nommées AVANT toute donnée). **Alternatives rejetées** : produire un chiffre au labo (jamais — les gestes P2/P3/P4/P7 sont des gestes MATÉRIELS ou au compute du maître, aucun chiffre n'existe avant le run) ; re-tirer une cible au motif d'un plancher structurel (jamais — l'amendement est PROPOSÉ, la cible demeure jusqu'à la décision du maître) ; exécuter la campagne de mutation sans pré-enregistrer les familles (jamais — les familles nommées d'avance, sinon le taux de détection serait une sélection a posteriori) ; livrer le benchmark sans les IC (jamais — la frontière nue est une sur-revendication d'exactitude : l'incertitude fait partie du résultat).

## D284 — LA VAGUE 37 « DÉBUSQUAGE » : LE PIVOT VERS L'INSTRUMENT DE DÉCOUVERTE DE FAILLES PRÉ-ENREGISTRÉ, LA CLASSE C43 CLAIM-SECURITY AU LINTER (43 classes) — les huit prompts P1–P8 de la seconde discussion Qwen du maître (le 09/12/2026, consignée verbatim à EVALUATION-DEBUSQUAGE-vague37.md, les empreintes à EMPREINTES-PLANS-VAGUE37.txt) : **LE RÉSULTAT VISÉ** [faire de TRIADE un instrument de découverte de failles environnementales et de canaux auxiliaires, DÉCOUPLÉ de sa gouvernance, applicable à du code tiers, validé au-delà de N=1 — la méthodologie (la boucle d'évidence Oracle/Terrain, la taxonomie X1–X8, les survivants nommés) comme machine à débusquer les failles que les autres outils ne voient pas] ; **LE CRITÈRE DE FALSIFICATION CONSIGNED AVANT TOUTE DONNÉE** [si P7 (le pilote externe) ne trouve AUCUNE faille qu'un fuzzer ou un analyseur statique de référence manque sur les mêmes cibles, LE PIVOT EST UN ÉCHEC ET SE PUBLIE COMME TEL — le statut NON-ÉTABLI, jamais « promesse », jamais « en attente de plus de données » : la seule ligne qui sépare une avancée scientifique d'un rebranding] ; **LES HUIT PROMPTS PRÉ-ENREGISTRÉS** [P1 LE NOYAU TRANSFÉRABLE (la boucle d'évidence extraite en module autonome, le contrat d'entrée minimal, le rejeu sur les douze runs Loupe archivés, CE QUE LE DÉCOUPLAGE PERD nommé) · P2 LE DIFFÉRENTIEL DE MODÈLE (la taxonomie X1–X8 GÉNÉRATIVE : la table élément du profil × modélisé × non-modélisé × sonde × classe ; la sonde qui aurait attrapé chaque X avant le terrain) · P3 L'ENTRÉE ARBITRAIRE (le lifter : 942 encodages, 7 769 mutants, 155 hors vocabulaire ; le garde classe-non-modélisée → refus nommé ; soundness sur les classes modélisées seulement) · P4 LA CARTE DES CHEMINS NON EXERCÉS (la mutation, les tueurs en ordre de coût, LA REQUALIFICATION SÉCURITÉ : le chemin non exercé est-il atteignable par entrée non fiable — réponse nommée, jamais devinée) · P5 LES CANAUX AUXILIAIRES (l'adjudication temps constant réutilisable : structurel + matériel + TOST/Holm, le témoin positif inéliminable, JAMAIS « temps constant prouvé ») · P6 LA CONFORMANCE GÉNÉRATIVE (les 660 écarts généralisés : machine à états + implémentation + instance, le ddmin, la classification — LA DISTINCTION EST LE RÉSULTAT) · P7 LE PILOTE EXTERNE (la validation sur du code NON-TRIADE : corpus publics délibérément vulnérables ou code autorisé, la double annotation à deux codeurs indépendants, le seuil κ, LA COMPARAISON à l'outil de référence — les failles ratées sont le résultat, pas la honte) · P8 LA PORTE DE REVENDICATION — EXÉCUTÉ À LA PRÉSENTE] ; **LA CLASSE C43 CLAIM-SECURITY AU LINTER** [les qualificatifs de sécurité BANNIS hors citation (« temps constant prouvé », « aucune vulnérabilité », « sécurisé », « inattaquable », « 0 faille », « audit complet » sans périmètre) ; l'« audit complet » PORTE SON PÉRIMÈTRE (le complément qui nomme l'objet audité) ; tout compte de crashes PORTE sa mesure de couverture (un crash d'émulation n'est pas une mort terrain) — les QUARANTE-DEUX classes d'antan INCHANGÉES, la porte à L1..L43, les contrôles négatifs 42/42 (le qualificatif banni injecté → C43 REFUSE ; l'audit dépériphéré → C43 REFUSE ; le compte de crashes nu → C43 REFUSE) ; la classe attrapa TROIS résidus de la présente même pendant son intégration (le mot français au changelog anglais, l'audit complet de ma propre prose, le « covered » manquant au regex) — la porte fit son office] ; **LA LOI DES CIBLES** [corpus publics délibérément vulnérables, artefacts du projet, ou code sous autorisation écrite consignée — toute autre cible : le refus nommé CIBLE-NON-AUTORISÉE]. **Alternatives rejetées** : déclarer le pivot « prometteur » sans le critère de falsification (jamais — la ligne du NON-ÉTABLI est consignée d'avance) ; exécuter P1–P7 sans pré-enregistrement (jamais — le plan gelé à EMPREINTES-PLANS-VAGUE37.txt AVANT toute donnée) ; étendre la gouvernance au code tiers (non — le transférable est la BOUCLE, pas la gouvernance : ce que le découplage perd est NOMMÉ au plan P1) ; banaliser « sécurisé » au linter sans l'exemption de citation (l'histoire citée demeure — les qualificatifs d'antan vivent aux guillemets, jamais à la prose vive).

## D285 — LE NOYAU TRANSFÉRABLE ÉMIS ET REJOUÉ SUR LES DOUZE RUNS LOUPE (P1 de la vague 37, le plan gelé à l'Entrée 574 ; la session S02, le chantier CH-07) : la boucle d'evidence (la spécification § 8.4, née D43) extraite en MODULE AUTONOME à l'atelier-w37p1noyau/ — noyau_terrain.py (stdlib Python seule, AUCUNE dépendance au dépôt, à la carte, au scellement ni à l'intention signée) portant LES CINQ ÉLÉMENTS NORMÉS [le journal d'exécution — une ligne présente vaut preuve, LA DERNIÈRE LIGNE VISIBLE LOCALISE TOUTE MORTALITÉ À L'INTERVALLE PRÈS · la lecture asymétrique — le module ne consomme QUE le journal au schéma de témoin, tout autre document REFUSÉ nommément (LECTURE-NON-JOURNAL) · l'instrumentation contractualisée — les sondes dans LEUR fenêtre, des FAITS (positions, retours vérifiés, empreintes mesurées), jamais un succès non prouvé (SONDE-SANS-FAIT) · le diff chirurgical — AUCUN octet hors des zones déclarées ne bouge · l'archive brute — la preuve est le document, son sha256 recoupé (ARCHIVE-MUTÉE au moindre octet)] + LE CONTRAT D'ENTRÉE MINIMAL [le binaire cible (nom + empreinte ASSERTÉE au témoin) · le modèle d'environnement aux SEPT ÉLÉMENTS du profil (ISA et types · ABI d'appel · format d'exécutable et protections · interface système autorisée · patch à chaud · moteur de notation · granularité des blocs) AVEC LA FRONTIÈRE HORS-MODÈLE DÉCLARÉE à la déclaration même · le scénario (les étapes attendues, chacune son libellé de preuve) · le schéma de témoin (l'entête, la ligne d'empreinte, la ligne d'échec nommé, la ligne de verdict, la fenêtre des sondes)] + CE QUE LE DÉCOUPLAGE PERD NOMMÉ [l'intégrité scellée : l'empreinte de la pièce est ASSERTÉE au journal par le terrain, plus garantie par une chaîne de scellement hors-ligne ; la traçabilité de carte : les adresses scellées, la génération de carte et la lignée signée ne voyagent pas — LE TRANSFÉRABLE EST LA BOUCLE, PAS LA GOUVERNANCE] ; LE REJEU SUR LES DOUZE RUNS LOUPE ARCHIVÉS [les 34 pièces rapatriées du coffre (ARCHIVE/test/archives-preuves/ + la copie au nettoyage-20261208) : les journaux temoin-loupe.txt, les captures temoin-vitrine.txt et les VERDICT du terrain des runs 3-12, chaque empreinte consignée au rapport ; LES RUNS 1-2 : AUCUN JOURNAL POSSIBLE (le VRAI chargeur refusa 0xc000007b avant tout geste — la preuve : le refus consigné aux Entrées 204-205) : L'ÉCART NOMMÉ, jamais reconstruit (la loi 3) ; LES RUNS 3-10 : les échecs NOMMÉS AU JOURNAL par le terrain même, la mortalité localisée à l'intervalle près — [T0→T1] le [CADRE-NÉ] · [T1→T2] les [SESSION] -6 (0xfffffffa) puis -7 (0xfffffff9) · [T5→T6] la [SAUVEGARDE] · [T6→T7] le [REJET-ABSENT] (0xfffffffe lu sans signe) · [S0→V] les trois [EXCEPTION] de l'ère vitrine (AttributeError SetLastError · PermissionError 13 · ArgumentError int too long) ; LES RUNS 11-12 : VERTS RECOMPOSÉS (T0-T7 + S0 + le verdict final vert, les sondes dans leur fenêtre) — les classes [SONDE-EXE] et [T0-PÉRIMÉ] furent nommées PAR LE LABO après coup : consignées à la table, pas journalisées ; ZÉRO VALEUR RETAPÉE : la table historique (extraire_donnees_v100, l'édition v0.10.0) lue PAR IMPORT pour la référence croisée] ; **L'ÉCART DE TABLE ATTRAPÉ PAR LE MODULE MÊME** [la colonne piece_sha256 porte 388d4680 (la pièce dev.7, celle des runs 8-9) aux runs 4 et 7 — les TÉMOINS assertent 1f2da283 (dev.4, run 4) et 13a869a3 (dev.6, run 7), recoupés au worklog (l'Entrée 207 : « 1f2da283…, carte génération 13 réécrite » ; l'Entrée 215 : « le littéral périmé 13a869a3 (dev.6) ») ; la dérive ne vécut qu'au runs_loupe.csv de données — le tableau tab:runs du manuscrit n'affiche PAS la colonne pièce, l'édition publiée est INTACTE ; le module REFUSA nommément (EMPREINTE-ASSERTÉE-FAUSSE) : LA TABLE CÈDE AU JOURNAL ; la correction à extraire_donnees_v100.py se prendra par décision séparée à la commande du maître, JAMAIS en silence] ; **LES QUATRE CONTRÔLES NÉGATIFS VERTS (la loi 8 : tout garde neuf falsifié avant d'être déclaré tenant)** [CN1 UN JOURNAL À UN OCTET MUTÉ → le refus nommé ARCHIVE-MUTÉE (la preuve est le document, pas son résumé) ; CN2 UNE LIGNE [T1] RETIRÉE au journal du run 4 → l'intervalle de mortalité SE DÉPLACE [T1→T2] → [T0→T1], le run demeure MORT : la mortalité ne disparaît pas ; CN3 LE DIFF CHIRURGICAL FALSIFIÉ : l'octet muté DANS la zone déclarée admis, le même octet HORS zone ATTRAPÉ ; CN4 LA LECTURE ASYMETRIQUE FALSIFIÉE : le VERDICT du terrain (un diagnostic) REFUSÉ pour journal — LECTURE-NON-JOURNAL] ; **LA LIMITE NOMMÉE (la classe C43 au vocabulaire)** [le module REPRODUIT une campagne connue par lecture de journaux archivés : il ne découvre rien encore ; il ne prouve rien au-delà de ce que les journaux prouvent ; les classes de CAUSE (la table consignée) rattrapent les symptômes journalisés — P2 (la taxonomie générative) et P3 (l'entrée arbitraire) attendent ce socle]. **Alternatives rejetées** : corriger la table historique en silence (jamais — l'écart est nommé au rapport, la correction par décision au maître) ; recomposer les classes des runs 1-2 depuis la prose (jamais — un run sans journal est un écart nommé, la loi 3) ; exiger le scellement au module (non — le découplage PERD l'intégrité scellée : la confiance en la pièce se traite à la gouvernance de celui qui branche) ; lire les VERDICT du terrain comme des journaux (jamais — la lecture asymétrique ne consomme QUE le document au schéma de témoin, CN4 l'a éprouvée) ; banir les journaux NFD au motif de l'Unicode (non — les motifs se normalisent NFD comme les lignes : la comparaison ne dépend jamais de la forme Unicode).

## D286 — LA TABLE HISTORIQUE extraire_donnees_v100 CORRIGÉE : LA COLONNE PIÈCE DES RUNS 4 ET 7 RÉTABLIE AUX EMPREINTES ASSERTÉES (la commande du maître « ok correction de la table », le 09/12/2026 ; la session S02, le chantier CH-07) : L'ÉCART ATTRAPÉ PAR LE MODULE AU REJEU D285 (la colonne piece_sha256 portait 388d4680 — la pièce dev.7, celle des runs 8-9 — aux runs 4 et 7) SOLDÉ À LA SOURCE, PAR DÉCISION, JAMAIS EN SILENCE [run 4 : **1f2da283** — le témoin asserte « sha256 1f2da2833b47265e… — L'EMPREINTE ASSERTÉE (la carte génération 13 prouve CES octets) », le journal à l'Entrée 207 : « loupe.exe 0.1.0-dev.4 NÉ : 127 488 o, sha256 1f2da2833b47265e…, la carte génération 13 réécrite » ; run 7 : **13a869a3** — le témoin asserte « sha256 13a869a3b31b41d6… — L'EMPREINTE ASSERTÉE (la carte génération 14 prouve CES octets) », le journal au build dev.6 (l'Entrée 209) : « loupe.exe 0.1.0-dev.6 : 127 488 o, sha256 13a869a3b31b41d6…29cb5f9 »] ; **LA COLONNE PIÈCE DÉSORMAIS ANCRÉE AU JOURNAL** [c'est de l'absence d'ancre que l'écart vécut : la colonne n'était vérifiée nulle part — les DEUX empreintes rétablies portent leurs ancres SPÉCIFIQUES au script (les 16 caractères et leur contexte, à la pièce même) ET le préfixe de pièce de CHACUN des douze runs est désormais exigé présent au journal : un écart de colonne ne peut plus re-vivre en silence] ; **LA RÉGÉNÉRATION PAR LE SCRIPT MÊME** [runs_loupe.csv régénéré : les DEUX cellules seules changées, TOUT autre octet des cinq CSV, de tables_generees.tex et de extraits_journal.txt IDENTIQUE — le tableau tab:runs du manuscrit n'affiche PAS la colonne pièce, l'édition publiée v0.10.0 INTACTE (D285 le nommait déjà)] ; **LA LOI 4 TENUE — LE CONSTAT 10/10** [verification_correction_d286.py à l'atelier-w37p1noyau/ : les DIX journaux archivés des runs 3-12 rejoués avec le contrat empreinte pris À LA TABLE SEULE — AUCUN override, AUCUNE EMPREINTES_RÉTABLIES — 10/10 rejeux PASSÉS SANS REFUS, 10/10 verdicts CONCORDANT au rapport de rejeu d'antan (D285) : mêmes verts, mêmes mortalités à l'intervalle près, mêmes échecs nommés, mêmes empreintes d'archive ; le constat à constat-correction-d286.txt] ; **LES ARCHIVES DU COFFRE INTACTES** [les copies d'antan — extraire_donnees_v100.py et DECISIONS.md au dossier TRIADE-sauvegarde-git-historique-20261202, les six runs_loupe.csv des manuscrit_v100..v150 — DEMEURENT INTACTES : un état d'antan archivé ne se mute jamais ; la table vivante vit au dépôt seul]. **Alternatives rejetées** : muter les copies archivées du coffre (jamais — l'archive est la preuve d'un état passé, pas un document vivant) ; porter les 16 caractères du témoin à la table (non — la colonne porte les préfixes de huit d'origine, le format demeure, le module compare par préfixe) ; régénérer l'édition v0.10.0 (jamais — l'édition scellée est intacte : la colonne n'y vit pas) ; corriger en silence (jamais — D285 l'avait promis : la correction par décision, à la commande du maître) ; étendre l'ancrage aux autres colonnes sans écart constaté (non — l'écart constaté est soldé à son périmètre ; la porte d'ancrage demeure ouverte à la décision suivante si un écart y vit un jour).

## D287 — LA TAXONOMIE X1–X8 RENDUE GÉNÉRATIVE : LA TABLE DIFFÉRENTIELLE, LES CINQ SONDES, LA BATTERIE FALSIFIÉE (P2 de la vague 37, le plan gelé à l'Entrée 574 ; la session S03, le chantier CH-08) : **LA TABLE** [atelier-w37p2sondes/table-differentielle.md — les SEPT éléments du profil (la spécification § 16) × ce que le harnais modélise × ce qu'il ne modélise pas × LA SONDE × la classe historique : l'ISA (l'angle du signe, la frontière T) · l'ABI msx64 (l'alignement SSE, la zone d'accueil, les volatils au retour — le run 4 entier, D38, D41) · le format et les protections (LE CHARGEUR même : BASERELOC, la marche OFT au pas DWORD, les séparateurs NULL, la résolution des slots ; DEP/NX ; l'enveloppe — les runs 1, 2, 7, 9, 11, D39) · l'interface système (l'ÉTAT de l'OS : le verrou de partage, le PEB — les runs 5, 6, la frontière du scénario différentiel) · le patch à chaud (hors domaine vécu) · la notation et le round-trip (la concordance devenue sonde vivante) · la granularité et l'état des zones (l'ORDRE de l'orchestration, l'initialiseur retiré — D42)] ; **LES CINQ SONDES ÉMISES** [(1) audit_msx64_v2.py — LA SONDE D'ABI GUÉRIE : LES DEUX ERRATA DE L'AUDITEUR dev.5 (guéris à l'Entrée 218 selon son message, JAMAIS COMMIS au dépôt — la découverte porteuse : le fichier loupe/audit_msx64.py demeure à la version de la 207, ses 13 constats sur la notation scellée sont les faux positifs des errata) EXÉCUTÉS à l'atelier [les appels internes suivis — le sous-programme entré à rsp-8, sa voie jusqu'à son ret ; les sauts suivis ; rbp suivi (lea rsp, [rbp]) ; LES ENTRÉES MULTIPLES — le callback lea-pris, la WndProc à 0x5dcb entrée par l'OS à ≡ 8, jamais par retombée du corps qui précède à travers le NOP de padding ; ExitProcess SANS RETOUR] + la CONCORDANCE notation↔pièce REJOUÉE (la preuve 218 devenue sonde : 18/18 blocs TENUS, les adresses ancrées capstone à la pièce scellée, les feuilles IAT résolues au LAYOUT dev.8 @0x3100 en quatre plages — l'auditeur 207 visait les plages d'antan @0x2400) ; les TROIS AXES [ALIGNEMENT rsp≡0 à chaque appel externe · LA ZONE D'ACCUEIL X7 : DURE à l'allocation zéro (l'appelé /homeparams écrit sur l'adresse de retour, le ret saute — D41), NOMMÉE sous 0x28 (la feuille ne déverse pas toujours : la pièce scellée porte UNE note à .peindre/TextOutW, allocation 8 — le périmètre, pas un défaut) · LES ARGUMENTS PILE : args 5+ exigeant une écriture à [rsp+0x20]+] ; SUR LA PIÈCE SCELLÉE : 596 appels audités, 0 DÉFAUT ; (2) sonde_chargeur.py — X1/D35 : les descripteurs d'import lus AUX OCTETS (le re-parse pefile SE TAIT quand un séparateur est rempli — la sonde voit ce que le CHARGEUR voit) : C1 BASERELOC si DYNAMICBASE · C2 LA MARCHE DWORD de l'OFT contre les feuilles appelées (l'invariant terrain D54/dev.8 : n DWORDs consécutifs puis le zéro) · C3 les séparateurs NULL entre plages FT · C4 chaque slot appelé dans une plage RÉSOLUE ; (3) sonde_protections.py — X5/D39 + l'enveloppe du run 2 : P1 W^X · P2 le fetch dans l'EXEC · P3 l'écriture dans le WRITE · P4 l'enveloppe aux tailles virtuelles déclarées ; (4) sonde_volatils.py — X4/D38 : LA RÈGLE DURE (la lecture d'un volatile DÉTRUIT PAR SPÉCIFICATION — la famille syscall écrit r11=RFLAGS et rcx par l'ABI même : le m2 d'antan) + L'INVENTAIRE DU PÉRIMÈTRE (41 lectures à travers les feuilles bénignes — la pièce scellée lit r11 à travers SetScrollInfo ET VIT : la survie dépend de la feuille, LE PÉRIMÈTRE NOMMÉ, jamais un défaut) ; (5) sonde_etat.py — X8/D42 : le graphe des quatre zones du domaine (CADRE 0xE000 · JOURNAL 0xE4A0 · ÉCRAN 0xF4C0 · MÉTRIQUES 0xFDF0 — loupe/layout.py la source déclarée importée, jamais recopiée) : E1 chaque lecture a son écrivain au domaine scellé, les lectures-modifications suivies (add/sub [zone+N]), le memset au site d'appel ; 39 lectures / 28 écritures au graphe] ; **LA BATTERIE FALSIFIÉE (la loi 8) — DOUZE RÉINTRODUCTIONS, DOUZE ATTRACTIONS, LES RÉFÉRENCES SCELLÉES DEMEURÉES VERTES** [chaque défaut historique réintroduit sur COPIE DE LABORATOIRE DOUBLE : le binaire patché aux rustines keystone MÊME LONGUEUR (les adresses intactes — les NOP canoniques 0F 1F /0, jamais les suites de 0x90 : la concordance compte les instructions) + la notation mutée aux mêmes lignes ; L'ARTEFACT SCELLÉ INTACT (le sceau-I 14 arbres VERT avant et après, loupe.exe 5fc07b78… inchangé au git) ; ABI : F1 le garde « sub rsp, 8 » de .peindre ôté → ALIGNEMENT 0x514b ATTRAPÉ (LE DÉFAUT D'ALIGNEMENT DU RUN 4 exigé par le plan) · F2 le cadre loupe-11 0x40→0x38 → cinq ALIGNEMENT ATTRAPÉS (LE SECOND DÉFAUT DU RUN 4) · F3 l'argument 5 de CreateFileW au home space [rsp+0x10] → ARGUMENT-PILE-NON-ÉCRIT ATTRAPÉ (loupe-01 R4) · F4 l'appel à l'allocation zéro → ZONE-D'ACCUEIL-ABSENTE ATTRAPÉ (X7) ; CHARGEUR : FC1 la table BASERELOC vidée · FC2 l'OFT étirée au pas QWORD (la marche s'arrête à 1/10) · FC3 le séparateur rempli (FT-CHEVAUCHÉES — la marche déborde, la classe du run 7 MOT POUR MOT) · FC4 l'appel pointé au slot mort 0x2400 (le X1 de D35) — 4/4 ; PROTECTIONS : FP1 le bit EXEC posé sur .data (W^X-VIOLÉ) · FP4 le lea du CADRE pointé à 0x21000 hors enveloppe (le run 2) — 2/2 ; VOLATILS : FX4 le syscall semé au bloc feuille, r11 relu → PAR-SPÉCIFICATION ATTRAPÉ (+ rcx par propagation : la règle juste) ; ÉTAT : FX8 les deux initialiseurs de CADRE+552 ôtés → LECTURE-SANS-ÉCRIVAIN ATTRAPÉ (les quatre lecteurs nommés)] ; **LES ÉCARTS SANS SONDE NOMMÉS (la frontière de recherche, jamais un oubli)** [X2 la lecture de structure — la sonde exige l'image d'initialisation .data du BUILD confrontée aux champs déclarés : la pièce vit au build_loupe.py, le geste P3 (l'entrée arbitraire) l'apporte à toute cible ; X3 le canal de vérité — la règle vit au manifeste-noyau (les deux canaux au schéma de témoin), l'instrument générique accompagne l'adaptateur P3 ; X6 l'écart latent — LA COMPOSITION P1+P4 (la trace couvre l'exercé, P4 nomme le non-exercé) : la dépendance est structurelle ; les limites des sondes émises : l'écriture dynamique [rsp+r13+N], les tampons indirects au fil des registres, les fusions de voies chez l'inventaire, l'ordre d'orchestration (l'existence prouvée, l'ordre au scénario)] ; **LA LIMITE NOMMÉE (C43)** [une sonde couvre une classe nommée, jamais l'espace des classes — la taxonomie demeure OUVERTE, X9 se nommera à sa décision]. **Alternatives rejetées** : porter la guérison de l'auditeur à l'arbre loupe scellé (jamais — la correction à la source est un geste de scellé À LA COMMANDE DU MAÎTRE, la leçon de D285) ; la zone d'accueil DURE sous 0x28 (non — la pièce scellée vit avec allocation 8 à .peindre : la feuille ne déverse pas toujours, le périmètre NOMMÉ) ; l'inventaire X4 comme défauts (non — le terrain prouva les feuilles bénignes : la surface d'exposition se PUBLIE, elle ne se compte pas en échecs) ; compter les feuilles par le re-parse pefile (jamais — un séparateur rempli le fait taire : la sonde lit les octets comme le chargeur).
## D288 — L'ADJUDICATION TEMPS CONSTANT RÉUTILISABLE : LE CANAL STRUCTUREL, LE TÉMOIN POSITIF INÉLIMINABLE, TOST ET HOLM (P5 de la vague 37, le plan gelé à l'Entrée 574 ; la session S03, le chantier CH-11) : **LA RÈGLE GELÉE D'ABORD** [atelier-w37p5canaux/REGLE-JUGEMENT-P5.txt — L'EXTENSION de la règle W36 du kit dudect (l4nnwqlld) : la statistique de Welch, le seuil |t| > 5, la médiane par cellule et le fail-closed y demeurent MOT POUR MOT ; s'y AJOUTENT le témoin positif inéliminable, TOST, Holm, le canal structurel et la RÉUTILISABILITÉ par manifeste ; l'unique amendement pris AVANT toute donnée : le schéma de trace DON <nom> <valeur> — la falsification S2 attrapa la valeur logée dans le NOM, l'amendement consigné à la règle même] ; **LE CANAL STRUCTUREL** [canal_structurel.py — LE HASH DE TRACE COMPLÈTE, VALEURS JAMAIS HACHÉES : chaque ligne du journal de faits contribue SON TYPE (le schéma gelé à QUATRE types : POS une position d'exécution et RET un retour vérifié STRUCTURELLES ; MES une empreinte mesurée et DON un événement de donnée PORTEUSES) ; les structurelles contribuent leur CONTENU ENTIER, les porteuses leur nom seul — LA VALEUR NE FRANCHIT MÊME PAS LA FRONTIÈRE DE LECTURE (un condensé qui avalerait une valeur serait lui-même un canal de fuite) ; la campagne à deux classes (fixe/ et aleatoire/, n ≥ 1 trace chacune) ; LES VERDICTS : ÉCART-INTRACLASSE (deux traces d'une même classe divergent — le harnais non déterministe, la campagne REFUSÉE : on n'adjudique pas une structure instable) · À DIVERGENCE STRUCTURELLE (la première ligne divergente NOMMÉE — la localisation chirurgicale) · SANS DIVERGENCE STRUCTURELLE sur ces traces, ce scénario — AVEC L'ANGLE MORT NOMMÉ AU VERDICT MÊME : une fuite DE DONNÉES SEULES (même structure, valeurs différentes) est INVISIBLE à ce canal, c'est la juridiction du canal matériel ; les deux verdicts se lisent ENSEMBLE, jamais l'un pour l'autre] ; **L'ADJUDICATEUR MATÉRIEL RÉUTILISABLE** [adjudicateur_canaux.py — LES CIBLES QUELCONQUES déclarées au manifeste-campagne.json (la fin des quatre tls13 codées en dur du W36) ; LE JOURNAL MULTI-CIBLES DU MESUREUR SCELLÉ ADMIS TEL QUEL (dudect_v150 écrit toutes ses cibles dans un seul csv : l'adjudicateur FILTRE les lignes de SA cible et exige N fixes + N aléatoires pour elle — les journaux mono-cible du W36 demeurent admis, les deux conventions cohabitent ; LA COMPATIBILITÉ ÉPROUVÉE sur la pièce réelle du dépôt — le run POSIX du bac, l'Entrée 261 : les QUATRE cibles lues 200/200, cycles entiers, la forme seule, AUCUN chiffre de mesure) ; LA LOI DE STUDENT EN STDLIB PURE (la bêta incomplète régularisée, la fraction continue de Lentz — CINQ valeurs de référence recoupées à 1e-9 contre scipy, UNE FOIS, au bac : l'instrument ne dépend de rien)] ; **LE TÉMOIN POSITIF INÉLIMINABLE** [le manifeste déclare EXACTEMENT UN témoin — une cible délibérément NON constante ; TOUTES ses cellules (machine × N) doivent être À DIVERGENCE (|médiane t| > 5) ; UNE SEULE cellule sans divergence = TÉMOIN-MUET = LA CAMPAGNE ENTIÈRE REFUSÉE, aucun verdict sur aucune cible (l'instrument serait sourd là : tout « sans divergence » serait sans valeur) ; aucun témoin déclaré = TÉMOIN-ABSENT = REFUS à la validation ; le témoin ne compte PAS dans la famille Holm : un contrôle n'est pas une mesure] ; **TOST — L'ÉQUIVALENCE BORNÉE** [la marge Δ = 1,0 % du MÉDIAN DES CYCLES DU RUN (relative, portable aux machines) ; par run t_plus = (d̂+Δ)/SE contre H0 : d ≤ −Δ et t_moins = (d̂−Δ)/SE contre H0 : d ≥ +Δ, les p unilatéraux à ν degrés de liberté Welch–Satterthwaite ; la cellule BORNÉE si les MÉDIANES des p_plus ET des p_moins < α_TOST = 0,005 ; LA DÉMONSTRATION H5 : la divergence SOUS LA MARGE — un décalage de +5 cycles sur un médian de ~100 000 (Δ ≈ 1000) : la règle de médiane TIRE (t ≈ +7,3 > 5) ET TOST BORNE — les deux lignes se publient CÔTE À CÔTE, jamais fusionnées : la règle de médiane dit CE QUI EST VU, TOST dit CE QUE ÇA NE PEUT PAS ÊTRE] ; **HOLM — LA GARDE DE MULTIPLICITÉ** [la famille = les cellules des cibles NON témoins ; par cellule p = la MÉDIANE des p bilatéraux des n runs (le critère médian, reconduit) ; Holm step-down à α_HOLM = 0,01, la couche RENDUE — LA DÉCISION PAR CIBLE DEMEURE LA RÈGLE DE MÉDIANE : une divergence que Holm ne confirme pas se publie AVEC LES DEUX LIGNES, jamais fusionnées ; falsifié au vecteur calculé à la main [0,001 · 0,004 · 0,03] → ajustés [0,003 · 0,008 · 0,03]] ; **LA BATTERIE FALSIFIÉE — 22 CONTRÔLES VERT (16 + 6, la loi 8 : chaque garde neuve falsifiée avant d'être déclarée tenante)** [l'adjudicateur : la loi de Student aux cinq références · Holm à la main · l'arbre complet au csv multi-cibles (les lignes d'autrui IGNORÉES) · les couches (la divergente +2Δ ATTRAPÉE et NON bornée, la propre SANS divergence et BORNÉE, le témoin 6/6) · les décisions par cible · la famille Holm EXCLUT le témoin (12 cellules, pas 18) · le run manquant REFUS (la règle de fer W36 rejouée) · l'agrégat partiel IMPOSSIBLE · le témoin muet : LA CAMPAGNE ENTIÈRE REFUSÉE, la cellule nommée · le témoin absent au manifeste REFUS · la divergence sous la marge : les deux lignes côte à côte · le témoin machine muet REFUS ; le canal structurel : la branche sur le secret ATTRAPÉE à la sixième ligne nommée · la fuite de données seules SANS DIVERGENCE (l'angle mort nommé) · le type hors schéma REFUS (le schéma est FERMÉ) · la ligne manquante LOCALISÉE · la classe absente REFUS · l'écart intra-classe REFUS la ligne localisée] ; **LES CAUSES CANDIDATES PRÉ-ENREGISTRÉES** [CAUSES-CANDIDATES.txt — H1 la fausse cache du compilateur · H2 l'alias de ligne · H3 le partage de port (les trois de l'investigation N200 reconduites) · H4 la DVFS/migration (l'Entrée 416) · H5 l'IRQ ; S1 la branche sur le secret · S2 l'adresse indexée au secret (LE CAS ÉCOLE : SANS divergence structurelle + À DIVERGENCE matérielle — chaque canal seul le RATE, la complémentarité des deux canaux) · S3 la boucle à compter sur le secret · S4 l'appel conditionnel ; chaque cause porte SA signature discriminante ; une cause ne s'établit que par sa signature vue, le reste est CAUSE-INCONNUE (la frontière de recherche)] ; **LA LIMITE NOMMÉE (C43)** [AUCUNE mesure réelle prise ici : les batteries vivent sur fixtures synthétiques, la compatibilité sur la forme du journal réel — la table des statuts W36 demeure « EN ATTENTE » jusqu'aux témoins signés du maître ; JAMAIS « temps constant prouvé » : les seules lignes permises sont « sans divergence au seuil sur ces échantillons, ces machines » · « bornée à la marge Δ » · « à divergence au seuil » ; la marge Δ = 1 % est un CHOIX GELÉ, pas une vérité (une fuite inférieure à 1 % du médian des cycles est sous la marge, consignée comme telle) ; les canaux de cache, de puissance et de rayonnement demeurent hors périmètre]. **Alternatives rejetées** : hacher les lignes de valeurs au motif de la complétude (jamais — un condensé qui avale une valeur est lui-même un canal de fuite : la valeur ne franchit même pas la frontière de lecture) ; fusionner les couches en un verdict unique (jamais — la règle de médiane dit ce qui est vu, TOST ce que ça ne peut pas être, Holm ce qui survit à la multiplicité : trois lignes honnêtes valent mieux qu'une fusion) ; laisser le témoin à la discrétion du campagneur (jamais — l'instrument sourd rendrait des « sans divergence » sans valeur : le témoin est INÉLIMINABLE, la campagne entière refusée s'il ne tire pas) ; recalculer les t du run réel du dépôt pour « montrer » (non — aucun chiffre de mesure au laboratoire : la compatibilité s'éprouve à la forme, la mesure appartient au poste du maître) ; un Δ absolu en cycles (non — une marge relative voyage aux machines différentes, le terrain du maître) ; la p-value par run dans la famille Holm (non — le critère médian de la maison reconduit : un pic minoritaire n'est pas un verdict, ni au t ni au p).

## D289 — LA RE-SIGNATURE DE LA LISTE PRESCRIPTIVE VÉCUE, LA SECONDE DU CYCLE (le 11/12/2026 au soir — la cérémonie à la commande du maître « ch04 » ; la session S04, le chantier CH-04) : la liste prescriptive RÉGÉNÉRÉE aux empreintes de l'état 594 (sha256 32c76413d70b949598989d5ba085dc3bf4a527c6c9a7817e63a5169f9ecd15b4 — 111 sources, REPRISE recalée bc5166b7… → 39085d3a… ET UNE SOURCE AJOUTÉE : PLAN-COORDINATION-CLOTURE.md [la 589 — l'écart INATTENDU nommé au régénérateur, jamais habité]) signée à LA MÊME clé d'ère Ed25519 tenue hors ligne que la cérémonie de la 550 (clé publique sha256 ac6be798f0526670d4ecfc5db9b1dac713af79c3f23248c0213842ff0aa2e2ee, l'entrée D279 — LA LIGNÉE RESSERT de cérémonie en cérémonie, la seconde re-signature à la même clé) — la signature (sha256 8957e41b8cff27cb26758bc64ba7927b848de21eb459907666b5c1c59ce6d314, 64 o, PureEdDSA) VÉRIFIÉE à la commande exacte de la garde (« Signature Verified Successfully » au moteur du kit v110, le recoup de lignée VERT) ; LE RETOUR MINIMAL : seuls .sig et .pub.pem quittèrent la machine du maître (déposés au /Test du coffre à 18:47Z — l'écart de lieu contre le /archive/test d'antan NOMMÉ : la zone de dépôt du coffre vivant vit au /Test ; jamais un zip du maître), la clé privée demeure hors ligne (D87/D183 : le laboratoire ne signe jamais — aucune clé privée n'entra au kit, au bac, au coffre ni au dépôt) ; LE COMMIT LISTE + SIGNATURE ENSEMBLE (la règle 4 — le commit d7b19d78) [SOURCES-PRESCRIPTIVES.txt f68578dc… (l'état 588 d'antan) → 32c76413… (l'état 594 signé) ; .sig 86c8df20… (la 555) → 8957e41b… (la présente) ; .pub.pem ac6be798… INCHANGÉE byte-byte — la lignée] ; LE PV ET LE ZIP DE PREUVES composés au retour par LE MOTEUR PUBLIC du kit [PV-RESIGNATURE-ED25519.txt 21561b4d… + preuves-resignature-ed25519-20261211T185851Z.zip 9 177 o — déposés au /Test du coffre, dépliés à atelier-ceremonie-resignature-v110/preuves-resignature-20261211/ (le rapport du labo dedans)] ; L'ÉCART SOURCE-MODIFIEE DEPUIS LA 555 SOLDÉ (la liste signée gelait l'état 552, le fichier avança aux blocs 554-594) — ET LE PIÈGE NOMMÉ À LA FICHE VÉCU AUSSIÔT : la mise au frais porta son bloc d'état APRÈS la régénération (REPRISE 8110e47d… réelle contre 39085d3a… gelée) — l'écart PREMIER DU CYCLE NEUF, nommé, jamais habité, la prochaine cérémonie le soldera (D280 : la boucle est un cycle outillé — liste régénérée + signature à la clé d'ère + commit ENSEMBLE) ; l'outrepasse prescriptive nommée au commit même (la pratique d'antan reconduite — l'état permanent depuis l'Entrée 575), la garde secrets À LA MAIN : 0 détection sur les pièces du geste.

## D290 — LA TABLE DES PIÈGES DE CONVENTION x86-64 AU MANUEL AGENT (le retour d'expérience du recodage VoixLocale-MC, 14/12/2026 — proposition P1 ; la commande du maître « je veux que tu implémentes dans Triade les propositions d'amélioration que tu as consignées dans RETOUR-EXPERIENCE-TRIADE.md ») : le manuel agent passe v0.4.1 — un § 7.6 nomme les six pièges de REGISTRE vécus (le prolongement par zéro du « mov eax, -1 », l'argument AL détruit par « xor eax, eax », le slot de pile écrit dword relu qword, l'échelle SIB hors {1,2,4,8}, l'aliasing 32/64 rdx/edx, la borne de boucle en registre volatile — chacun 20 à 60 minutes de chasse à la session S01), avec symptôme et règle — les nommer transforme la chasse en contrôle de rédaction ; le contrôle exécutable `scripts/retex-vlmc/pieges_convention.py` (autotest 6/6, linter à motifs sur corpus, candidats à trier — la règle 6, borne de boucle, reste une règle de revue). Alternatives rejetées : laisser les pièges implicites (le coût mesuré les refute) ; un garde de build sur l'aliasing (exigerait une analyse de vivacité que la session n'a pas mesurée nécessaire).

## D291 — LA DISPOSITION MÉMOIRE CONTRACTUELLE UNIQUE, NEUVIÈME LIVRABLE DE LA FICHE DE PROFIL (proposition P2 du même retour d'expérience, 14/12/2026) : la spécification passe v0.16.0 — la fiche de profil porte désormais un tableau de disposition mémoire (bases des zones, tailles d'entrées, PAS des structures, bornes des segments), source unique dont toute écriture et toute lecture dérivent, écart = refus de build à l'audit de traçabilité ; la cause racine mesurée : trois défauts de structure de la session (entrées de 12 octets au pas de 8, identifiant tronqué, zone hors bornes du segment RW) vivaient de géométries dupliquées dans plusieurs têtes (manifeste, notation, constructeur) ; la référence vécue : voixlocale-mc/outils/manifeste.py (D16 du projet-fils). Alternatives rejetées : laisser la géométrie implicite par profil (le même défaut trois fois) ; exiger un langage de description séparé (une source de plus, pas une de moins).

## D292 — LA COUVERTURE DE SPÉCIFICATION MÉCANIQUE (proposition P3, 14/12/2026) : la règle de rédaction v0.15 « chaque pre/post/invariant relie au moins un vecteur » devient un contrôle v0.16 — la liaison exigence ↔ vecteur s'écrit DANS la spécification (« verrouille Qn », « rejette En »), l'audit la lit, et le build est refusé sur exigence non reliée comme sur vecteur orphelin ; la motivation mesurée : le défaut 10 de la session — un fractionnement > 300 points de code manquait À LA FOIS à l'oracle et au binaire, 15 000 cas différentiels verts, la différentielle valide la conformité au modèle, jamais la complétude du modèle ; le contrôle exécutable : scripts/retex-vlmc/couverture_spec.py (autotest 2/2 ; contre le corpus v1.3 de VoixLocale-MC il nomme les manquements — la dette des corpus rédigés sous v0.15, à solder à la prochaine révision de contrat). Alternatives rejetées : générer les vecteurs DEPUIS l'oracle (le juge serait l'accusé) ; un couverture-mètre sans refus de build (une métrique sans sanction est un vœu).

## D293 — LE RECODAGE COMME AUDIT (proposition P4, 14/12/2026) : le manuel agent v0.4.1 pose la règle — tout écart entre la couche I écrite-avant-code et le comportement du programme d'origine est un défaut à consigner avec sa classe T, livrable du recodage au même titre que le binaire ; la preuve par l'exemple : RoomEq a trouvé un défaut historique, VoixLocale-MC trois autres (sentenceRanges perdant ses phrases bornées — T6 + perte de données ; branche de repli ISO-8859-15 morte — T1 ; normalisation NFD des identifiants de balise non contractualisée — T4/T5), chacun consigné au journal du projet-fils. Alternatives rejetées : consigner ces trouvailles hors taxonomie (elles alimentent le tableau de bord par classe) ; les taire (le recodage serait un audit avorté).

## D294 — LA SURFACE DE LA PORTE R10 SPÉCIFIÉE (proposition P5, 14/12/2026) : la spécification v0.16.0 § 8.6 ajoute trois exigences apprises du recodage — (a) la porte est du code : minuscule, paginée seule, son intégrité propre vérifiée PREMIÈRE (la porte hache des octets hors de sa page, son empreinte se vérifie par elle-même avant toute autre vérification) ; (b) toute entrée de table descripteur est validée en bornes AVANT déréférencement (l'exigence implicite a coûté un crash : une table corrompue faisait déréférencer des offsets insensés) ; (c) les variantes assumées de R10-b — empreinte de manifeste embarquée contre vérification de signature complète — se déclarent dans la fiche du profil avec leur justification (l'écart Ed25519 ~2 000 instructions se nomme, il ne se tait pas). Alternatives rejetées : laisser la surface implicite (le crash mesuré) ; exiger la signature complète partout (le coût machine mesuré la rend indû pour l'entrée de gamme — l'écart déclaré est l'honnêteté).

## D295 — LA COMPLÉTUDE ET LE DÉTERMINISME DU ROUND-TRIP DE NOTATION (proposition P6, 14/12/2026) : le manuel agent v0.4.1 précise le round-trip — (1) complétude par comptage : le désassemblage rend exactement autant d'instructions que la notation en déclare, une ligne jetée silencieusement par l'assembleur est un refus de build (le défaut ent-01 : un « call $+5 » avalé) ; (2) complétude de couverture : la longueur est couverte exactement ; (3) déterminisme de l'outillage : chaque assemblage se fait deux fois avec des moteurs neufs, octets identiques — la stabilité s'exige, jamais la chance (Keystone vu fuyant et tolérant par intermittence) ; le contrôle exécutable : scripts/retex-vlmc/roundtrip_notation.py (autotest 3/3 sans moteurs, SKIP honnête exit 77 si keystone/capstone absents, jamais un vert de complaisance). Alternatives rejetées : croire l'assembleur sur parole (le défaut vécu dément) ; un simple essai unique (l'indéterminisme vu serait invisible).

## D296 — LE TRACEUR DU KIT DE TERRAIN DU PROFIL (proposition P7, 14/12/2026) : la spécification v0.16.0 § 13.6 exige que le kit de terrain de chaque profil embarque un traceur — sous Linux ptrace, sous Windows l'équivalent natif — points d'arrêt par offset, dump des registres généralistes, lectures de mémoire configurables (registre + décalage), pas-à-pas avec re-pose du piège ; la motivation mesurée : deux défauts de la session (slot de pile sale, aliasing 32/64) n'ont pas cédé à l'analyse statique et ont cédé en 30 secondes chacun au traceur de 120 lignes écrit en session ; le livrable : scripts/retex-vlmc/traceur_profil.c (compilé et éprouvé sur cible réelle, zéro dépendance) ; la garde : pour tracer à travers la porte R10, la variante « porte neutre » se compile hors de l'artefact de production — jamais une faiblesse du livrable pour faciliter le traçage. Alternatives rejetées : dépendre de gdb (absent des bacs vécus) ; déboguer à l'aveugle (le temps mesuré le refute).

## D297 — LE COMPTEUR DE CRISTALLISATION INSTRUMENTÉ (proposition P8, 14/12/2026) : la spécification v0.16.0 § 9 — le compteur de vérifications de R6 n'est plus une discipline de session, il est un instrument PERSISTÉ dans frag-prf : tour vert = incrément, tour rouge = rien, plafond au seuil (10), cristallisation accordée par fait de carte, jamais par déclaration ; le contrôle exécutable : scripts/retex-vlmc/compteur_cristallisation.py (autotest 5/5 — tour rouge muet, plafonnement, immuabilisation refusée sous le seuil) ; la référence vécue : carte.py cristalliser du projet VoixLocale-MC, compteurs persistés dans frag-prf. Alternatives rejetées : la discipline déclarative (la cristallisation se prouve, elle ne se déclare pas) ; compter les tours rouges comme partiels (dix vérifications RÉUSSIES, l'échec ne cristallise rien).

## D298 — LA TABLE DES PIÈGES RENDUE À LA MÈRE : 7-21 (le dossier lecons-recodage-triade traité, 14/12/2026) : le manuel agent v0.4.1 portait les SIX pièges du § 7.6 — les projets-fils en avaient consigné QUINZE autres dans leurs protocoles locaux (v0.4.2 à v0.4.7 : champ u32 lu en qword, double index, octet partiel, argument volatile, constantes de tête [7-11, D298-fils] ; la copie fait foi, l'ancre du retour [12-13, D33] ; rcx/r11 morts au syscall, le curseur à zéro, la conversion en 64 bits [14-16, D35] ; la page de garde de l'arène, le résumé borné du harnais [17-18, D37/D39] ; le chargement 32 bits du memcmp, le global à double vie [19-20, D40]) — la divergence était UN DÉFAUT DE COORDINATION : la mère ignorait la moitié de la vérité vécue. La présente LES REND à la table unique (le manuel passe v0.4.8) : chaque piège avec son symptôme vécu et sa règle ; la référence : voixlocale-mc/docs/RETOUR-EXPERIENCE-TRIADE.md § 1.1 + addendums § 6-7-8. Alternatives rejetées : pointer le manuel vers le protocole local du fils (la source de vérité d'un manuel ne vit pas chez un locataire) ; renuméroter depuis la mère (append-only : l'ordre vécu des fils fait foi, la table unique le porte).

## D299 — LE LINTER ÉTENDU AUX MOTIFS DÉTECTABLES DES PIÈGES 7, 9, 19 (v1.4.1 du kit, 14/12/2026) : pieges_convention.py détectait 1-5 ; trois familles de plus se détectent par motifs — le `mov rXX, [reg]` sur un champ u32 déclaré (piège 7 : la lecture qword d'un champ 32 bits), l'octet partiel après un movzx vivant (piège 9), le chargement 32 bits dans une boucle de comparaison (piège 19 : la moitié haute du registre voisin zéroée) ; l'autotest étendu 9/9 (6 d'antan + 3 neufs). Les pièges de contexte (6, 10, 17-18, 20-21) restent des règles de rédaction — l'outillage ne peut pas deviner ce qu'est « la borne » ni « le champ déclaré » sans le manifeste : DÉLIBÉRÉ, la complétude-machine se paierait d'un faux générateur de vérités. Alternatives rejetées : un analyseur de vivacité complet (le coût d'entretien d'un compilateur pour un linter) ; ne rien étendre (trois familles détectables laissées à la seule revue — la revue fatigue).

## D300 — LE LIVRET DU COFFRE NEURAL : LA LIVRAISON AU COFFRE DE L'ARTEFACT D'ESSAI (14/12/2026) : le kit TEST-1CLIC-APPLI neural (sept pièces, l'adaptateur sherpa-onnx la 7e — 42 106 o zippé, md5 703590df… recoupé au retour), le RETEX v2 (les 21 pièges, 40 538 o, fdafcc04…) et le LU-KIT-NEURAL posés au dossier VoixLocale-MC du coffre : la commande du maître « livre au coffre » exécutée par LA VOIE RELAIS d'antan (OAuth du jeton du bac → Drive v3 → montage multipart → recoupe md5 de chaque pièce). Le modèle neuronal NE VOYAGE PAS dans le coffre (170 Mo : le LU dit au maître comment poser ses pièces — sherpa/ + modele/ à côté de l'exe, ou les variables VOIXLOCALE_SHERPA/VOIXLOCALE_MODELE). Alternatives rejetées : zipper le modèle avec le kit (le coffre n'est pas un dépôt de modèles, la limite d'upload le refuse de toute façon) ; livrer sans recoupe (une livraison non recoupée est une déclaration).

## D301 — LE PATRON DE L'INTERFACE EXTERNE AU MANUEL § 7.7 (le 21e piège, 14/12/2026) : quand le cœur appelle du code C/C++ extérieur (l'adaptateur du moteur neuronal — sherpa-onnx posé sur le cœur VoixLocale-MC à L7), TROIS règles au manuel : (1) L'OMBRE DE 8 L'AUTRE BORD — le cœur rend ses externes à rsp%16==0, l'ABI C exige 8 : le piège 21 (vécu : le movaps de sherpa GPF à ip ld.so+0x72ce, l'autopsie au core NT_PRSTATUS ; la démo d'antan ne devait la vie qu'à son sub $8 posé à la main) ; LA CURE À LA FRONTIÈRE : le trampoline d'entrée `and $-16` DANS L'APPELÉ — aucun octet du cœur ne bouge ; (2) LE RETOUR DU PAIR (rax ET rdx lus par le cœur) par les globales + le trampoline de retour ; (3) LA STRUCTURE ABI SE MESURE (sizeof + offsetof champ par champ contre le vrai header, les tailles éprouvées au banc AVANT le premier call — l'écart d'ABI est un arrêt nommé, jamais un segfault muet). Les règles de banc : le moteur stochastique ne se compare pas octet pour octet (la note au LU, la coupe par environnement pour l'objet d'antan) ; le modèle ne se commet pas ; le recours du banc se nomme au stderr et se coupe. La référence : voixlocale-mc/kit/adaptateur-voix.c + outils/test_voix_neuronale.py (19/19). Alternatives rejetées : exiger l'alignement côté cœur (le cœur est scellé — R4/R7 : la frontière est le SEUL lieu d'un correctif d'interface) ; documenter l'ombre dans le seul § 7.5 (le côté appelé est un autre métier que le côté entrant — il mérite son paragraphe et son exemple).

## D302 — LE RESTE DU RETEX RENDU AU MANUEL : P14, P15, P16 + LE REX DU KIT, ET LA CORRECTION DU TITRE (v0.4.9, 15/12/2026 — la commande du maître réitérée au chat S03 « n'oublie pas de te servir des retours d'expérience des recodages pour corriger, améliorer et optimiser Triade ») : l'audit des écarts RETEX→manuel (fait à l'arrivée : P1-P13 et les pièges 7-21 vivaient déjà rendus — D290-D301) nomma QUATRE restes, servies au présent geste : (1) P15 — LE PORT PAR TRADUCTION IMPORTE L'ORACLE DE L'ORIGINAL (§ 6) : son harnais importe l'oracle du harnais d'origine, la source unique ; réécrire un oracle pour l'occasion est le moyen d'écrire le défaut du port DANS l'oracle (référence vécue : test_his01_a64.py important test_his01 — les quatre fautes du port attrapées par le rail, la moitié par la différentielle seule, INVISIBLES au round-trip) ; (2) P14 — LA CONFORMITÉ DE PROFIL À DEUX LECTEURS (§ 6, gouvernance) : l'audit relit l'artefact À LA MAIN (le parseur ne réutilise PAS le constructeur), un second lecteur d'outil corrobore, la table R10 sert de carte de traçabilité — le vérificateur qui lit l'artefact avec les yeux du constructeur n'est pas un vérificateur (patron vécu : conformite_profil.py --profil pe64, W4) ; (3) P16 — LE HARNAIS À TERRAIN FACTICE PATRON NOMMÉ (§ 7.7, règle 4) ET SA LIMITE DE CLASSE : le terrain factice éprouve le MÉCANISME (conventions, ordre des arguments, flux), JAMAIS la sémantique du noyau — W7 vécut l'écart (D47-fils) : le stub enregistrait l'appel de NtCreateFile sans juger son chemin nu, le vrai noyau répond STATUS_OBJECT_PATH_SYNTAX_BAD (RC 66 au .bat) ; l'écart de classe se NOMME à la livraison, la sémantique vit au terrain du maître ; (4) LE REX DU KIT TEST-1CLIC-APPLI (§ 7.7, règle de banc d) : l'exécutable d'une archive perd son bit x à l'extraction (le zip le porte — zipinfo rwxrwxr-x — l'extracteur ne restitue pas les permissions Unix ; un fichier sans AUCUN bit x refuse même root) : le LU de tout kit porte « chmod +x <exe> », JAMAIS sudo (vécu à la clôture CH-07 : Permission denied os error 13 même sous sudo, guéri par chmod) ; (5) LA CORRECTION DU TITRE : le manuel portait « v0.4.1 » en première ligne depuis v0.4.2 (quatre versions de retard) — le numéro rattrape la vérité (v0.4.9). RESTENT NOMMÉS : P12 (la relecture des constantes contre leur source, au constructeur — la prochaine extension du kit ; la règle de rédaction vit déjà au piège 11) ; P13 (le scanner imm12 + la composée ×N au linter mère — le prouveur du fils la vit déjà, eprouve_pieges_aarch64.py 35/35). Alternatives rejetées : laisser P14/P15/P16 au seul RETEX du fils (la leçon qui ne vit pas au manuel se réapprend à ses frais) ; écrire le terrain factice en patron SANS nommer sa limite de classe (le 66 vécu dément — un patron incomplet ment par omission) ; recréer le titre à neuf (append-only : le numéro suit la vérité, jamais l'inverse).

## D303 — LES DEUX RESTES DU RETEX SERVIS : P12 ET P13 ENTRANT AU KIT (v1.4.2, 15/12/2026 — la commande du maître « n'oublie pas de te servir des retours d'expérience des recodages pour corriger, améliorer et optimiser Triade », servie au rattrapage RETEX près [§ 9-§ 12 rendus au fils, commit 72093c8] puis au présent geste) : (1) P12 — LA RELECTURE DES CONSTANTES CONTRE LEUR SOURCE UNIQUE S'OUTILLE : `constantes_source.py` charge la table du manifeste (`NOM = valeur`, expressions arithmétiques simples, listes de valeurs — jamais d'exécution du manifeste : on PARSE), recoupe chaque littéral hexadécimal CITÉ AU COMMENTAIRE des notations (direct, liste, ou COMPOSITION base + offset nommé — `[r15 + 0x750008]` = ADR_GLOBALS + G_ARGV, la convention du manifeste lui-même) ; un non-tracé est un CANDIDAT DE RECOPIE DE TÊTE nommé pour la revue (le piège 11 : le qword `{"text":` mal ordonné, l'off-by-one du coupe-nom — attrapés d'antan à la relecture GUIDÉE, jamais au round-trip) ; autotest 7/7 ; l'épreuve du réel : 90 littéraux ≥ 0x1000 en commentaires sur le corpus VoixLocale-MC, 74 tracés, 16 candidats nommés (les bornes Unicode qui vivent à la spec, les sentinelles, la zone PILE_BALISES — chacun se tranche à la revue ou s'ajoute à la table) ; le code (littéraux hors commentaires) se joint par `--code`, le seuil se règle — la géométrie interne de structure demeure à la disposition contractuelle D291 ; (2) P13 — LE PRUVEUR AARCH64 CONSOLIDÉ DU FILS À LA MÈRE : `pieges_aarch64.py` (né au projet-fils comme eprouve_pieges_aarch64.py, jalon A2 de CH-09 — la table des pièges arm64 SE RÉÉCRIT SUR PREUVES, chacun son épreuve au standard D295 : échelles {1,2,4,8,16}, NZCV un seul jeu, LDP/STP pré/post-indexé, alias canoniques de Capstone, immédiats imm12 shiftable + movz/movk par tranches, x18 réservé, SP aligné 16, l'IMMÉDIAT HORS imm12 [cmp/sub #>4095 REFUSÉS — le piège vécu du port : l'erreur ne nomme NI sa ligne NI sa cause], la COMPOSÉE ARITHMÉTIQUE vérifiée À L'EXÉCUTION sur unicorn [« ×10 » composé faux = 3× — la valeur s'éprouve, jamais l'œil], l'argument AAPCS posé avant le bl, la valeur déréférencée distinguée de l'adresse) — rejoué TOUT VERT 35/35 au bac de consolidation ; les dépendances (keystone/capstone/unicorn) se nomment, jamais muettes. LE KIT passe v1.4.2 (sept contrôles ; le README porté : titre rattrapé [il portait v1.4.0], la ligne Outils, la section Nouveautés, les prérequis des contrôles) ; le zip TRIADE_kit_developpement_v1.4.2.zip à la racine (266 840 o, md5 a39e104b…) ; le manuel agent passe v0.4.10 (les trois chemins du kit portés, les deux contrôles nommés au § 7.6). LE RETEX P1-P16 VIT ENTIER : les seize propositions du retour d'expérience VoixLocale-MC ont chacune leur règle, leur manuel ou leur contrôle. Alternatives rejetées : vérifier les constantes au CONSTRUCTEUR SEUL (le contrôle du kit sert tout projet-fils, pas le seul constructeur du dépôt mère — et le commentaire est le lieu où le piège vécut) ; tracer les littéraux de CODE par défaut (l'arithmétique interne y vit légitimement — le libellé du piège 11 dit « cité en commentaire », le code se joint à l'épreuve par --code) ; portage du prouveur aarch64 SANS unicorn (la composée se vérifie à l'exécution, jamais à l'œil — une dépendance absente se nomme, jamais un vert de complaisance).

## D304 — LA CONSIGNATION DE LA FIN DE CAMPAGNE AU RETEX : LES PIÈGES 31-36 ET LES PROPOSITIONS P17-P20 (15/12/2026 au soir, S04-Gamma, à la commande du maître « vérifie que tout ce que tu as fait depuis le début de la campagne de recodage soit consignée au retex, et d'utiliser le retex pour corriger, améliorer et optimiser Triade ») : L'AUDIT — le RETEX du fils refermait la campagne au kit v10 (§ 13.9) et l'audit du coordinateur au § 14 (15/12 au matin) ; la campagne vécut ENCORE et ses leçons vivaient aux journaux d'annexe S04 et aux commits SANS vivre au RETEX (la faute nommée par la règle du § 12.5 du RETEX, vécue par son auteur) : W7-v11/v11-bis/v12 (D55-D57 — LE PIÈGE 31 l'hôte figé à la première URL [dl_g_https forgeait github.com pour TOUTE URL, le vc_redist à aka.ms ne téléchargeait jamais] ; LE PIÈGE 32 le tar à un seul niveau [les DLL perdues à bin\ et lib\, le 126 éternel — le filtre strstr, la présence VÉRIFIÉE, l'épreuve au VRAI tarball 28,7 Mio, md5 recoupés] ; LES CURSEURS CÂBLÉS [ID_LIRE ne lisait jamais, 0x3F800000 en dur] ; LA VÉRITÉ AU PREMIER REGARD [titre versionné, bandeau au dossier, LE 126 INVENTORIE LE DOSSIER] ; LA FORENSIQUE PAR MATRICE [18 signatures × 5 versions : le journal du maître vécut sur la v10] ; LE GABARIT N'EST PAS LE JETON [l'invalid_grant « Bad Request » = refresh tronqué ; les clés du FICHIER VIVANT — formResponse=, jamais url=]) ; v13 (LE RENOMMAGE SILENCIEusement SAUTÉ [la racine strippée — les pièces À CÔTÉ, voixlocale-modele jamais né, code 1 MOTEUR-ABSENT, la ligne d'assertion manquante vaut verdict] ; LA DÉPRÉCIATION SILENCIEUSE DE LA DÉPENDANCE [sherpa-onnx 2.0.4 ignore vits-data-dir et rend NULL — l'épinglage 1.13.8 + LE SCEAU DE VERSION : les DLL périmées vivent sous les mêmes noms] ; LE COUTEAU FAUSSAIT [stack-use-after-scope, GenerateWithConfig à CINQ arguments en 1.13.8, l'ABI Kitten/GenerationConfig, la trinité piper 0.667/0.8/1.0 — LE BINAIRE OFFICIEL PARLA AU BAC, RTF 0,071] ; LE DÉBIT SE LIT À LA SOURCE [le .onnx.json dit 16000, jamais les 22050 du stub]) ; v14 (LA CAUSE NOMMÉE AUX CHIFFRES [trois lectures du MÊME texte : 106 496/114 688/106 496 octets — la variance d'un flux déterministe NOMME la faute, 8 192 o = UN BLOC] ; LA CURE — LE BASSIN D'ATTENTE [FIFO 16 M éch., LE BILAN reçues = versées + au bassin + par-dessus bord] ; L'ÉPREUVE À LA CARTE SIMULÉE FIFO [l'antan 30-80 % de morts, la v14 151 408 = 151 408 au memcmp] ; LE SCELLÉ RECTIFIÉ [le CRLF de la .bat — LE PIÈGE 34] ; LE PIÈGE 33 VÉCU UNE SECONDE FOIS [le bac recyclé, LE COFFRE AVAIT TOUT, la reprise byte-identique] ; la note U+0303 [les nasales dénasalisées — cosmétique, à la commande du maître] ; LE VERDICT VÉCUT [« tout ok pour la synthèse vocale » — 284 406 = 284 406, 0 au bassin, 0 par-dessus bord]) ET CH-09 D58 (LE DÉLÉGUANT blr/x30, LE COUNT HÉRITÉ du harnais, le dword du jumeau 0x00BFBFEF épousé — le jumeau fait foi, la table CP1252 au manifeste, LA LEÇON DE COORDINATION — le tableau fils se relit avant toute prise au mot d'une relais mère). LE GESTE : l'addendum § 15 au RETEX du fils (append-only, § 1-§ 14 intacts — la table des pièges 31-36, les propositions P17-P20, l'état au soir ; commits 70c1c78 et la rectification immédiate) ; la table aarch64 du fils porte P13 LE DÉLÉGUANT (la règle 12, la provenance) ; LE MIROIR v5 au coffre suit au geste même (RETOUR-EXPERIENCE-TRIADE-v5-addendums.md au dossier VoixLocale-MC — la voie append-only, v4 demeure). Alternatives rejetées : attendre la fusion de worklog pour consigner (la règle du § 12.5 dit AU GESTE MÊME — le rattrapage d'S03-Alpha le vécut, le présent le tient) ; réécrire les § 13 d'antan (append-only : la table 31-36 vit à son § 15, la numérotation continue fait la référence croisée).

## D305 — LE MANUEL PASSE v0.4.11 : LA MÈRE PORTE LA TABLE ENTIÈRE (les pièges 22-36, P17), LE BASSIN ET LE BILAN (P18), LA LIVRAISON AU PREMIER SCELLÉ (P19) — ET LE KIT v1.4.3 (P20, le déléguant prouvé + les fins de ligne) : (1) L'ÉCART NOMMÉ D'ABORD : le manuel portait la table § 7.6 aux 21 pièges — or le RETEX vivait déjà aux 30 : les pièges 22-30 (vécus W7-v5→v10 : l'ordre des movs, le droit d'écriture neuf au patrimoine, le projet quota du 403, la démo qui compte n'est pas l'audio, l'exe au sol lié à la main, le banc qui n'entend pas, l'abs32 tronquée de l'encodeur, la fin du rendu n'est pas la fin du son, l'anneau préparé mort-né) ont été rendus au § 13 du RETEX fils SANS être portés à la mère — le manuel v0.4.11 porte LA TABLE AUX 36 (22-30 rattrapées + 31-34 de la fin de campagne + 35 le déléguant + 36 le count hérité ; l'intro nomme les vagues, la référence suit au § 15 du RETEX) ; (2) LE § 7.7 gagne LA RÈGLE 5 — LE BASSIN ET LE BILAN (P18 : la conservation du flux se prouve au journal — reçues = versées + au bassin + par-dessus bord ; la variance d'un flux déterministe NOMME la faute ; la frontière se simule au FIFO strict) ET LA RÈGLE DE BANC (e) — LA DÉPENDANCE SE SCELLE PAR VERSION (le fichier-sceau porte le numéro : les pièces périmées vivent sous les MÊMES NOMS ; l'ABI se mesure À SA VERSION ; l'exécution du binaire officiel renverse le préjugé) ; (3) LE § 7.8 NEUF — LA LIVRAISON AU TERRAIN (la vérité au premier regard : titre versionné, inventaire du 126, forensique par matrice ; la livraison au premier scellé ; les paramètres se lisent à la pièce : le .onnx.json, les clés du fichier vivant, les curseurs relus à chaque geste ; les fins de ligne machine) ; (4) LE § 6 gagne LE HARNAIS RELIT SES PARAMÈTRES (le piège 36 : emu_start SANS count — un paramètre hérité d'un banc d'antan est un piège silencieux) ; LE § 11 DURCIT D13 (la livraison au premier scellé : le bac meurt entre deux messages, l'artefact vit au coffre dès le premier sceau, la reprise se prouve byte-identique) ; (5) LE KIT v1.4.3 : `pieges_aarch64.py` gagne P13 L'ÉPREUVE DU DÉLÉGUANT (le blr nu SIGNALÉ, la cure stp x30 round-tripe, l'EXÉCUTION prouve la destruction du sentinelle — rejoué TOUT VERT 39/39 au bac : la baseline 35/35 d'abord, puis les quatre épreuves neuves) et LE CONTRÔLE NEUF `fins_de_lignes.py` (P19/P34 : la .bat porte son CRLF intégral, les fins mixtes sont une odeur, --corriger recoud, --self-test 6/6) — **ET L'ÉPREUVE DU RÉEL ATTRAPA LA MÈRE MÊME** : ceremonies/gui/LANCEUR-WINDOWS.bat vivait en fins LF au kit — DÉTECTÉ et RECOUSU par le contrôle neuf à sa première passe (le piège 34 vivait une troisième fois, DANS le kit) ; le README porte les nouveautés v1.4.3 (HUIT contrôles) ; le zip TRIADE_kit_developpement_v1.4.3.zip à la racine (268 691 o, md5 e30213fa9eff958a8b5ace6002fe2bd3). LE RETEX P1-P20 VIT ENTIER : les vingt propositions ont chacune leur règle, leur manuel ou leur contrôle. Alternatives rejetées : porter les 22-30 sous une table séparée « pièges de terrain » (la numérotation continue fait la référence croisée RETEX↔manuel — une seule table, des vagues nommées) ; livrer le kit sans l'épreuve du réel (le contrôle qui attrape son propre kit à sa première passe est la meilleure preuve de sa nécessité — le précédent du linter v1.4.1 [44 candidats nommés au réel] reconduit) ; attendre la prochaine session kit (la commande du maître est le geste même — le précédent D303).

## D306 — LE MANUEL PASSE v0.4.12 : LA VAGUE A7 AU TÉLÉPHONE — LA RÈGLE DU GARDIEN LUE À SA SOURCE (piège 37, P27), LE REPLI NE REQUIERT JAMAIS CE QU'IL REMPLACE (piège 38, P28), LA BOUCLE DE DIAGNOSTIC TERRAIN (§ 7.8 règle 5, P29)

**[D306, 16/12/2026 au soir l'horloge du bac, S04-Gamma — à la commande du
maître « logs envoyés pour analyse et correction. n'oublie pas de tout
consigner au retex pour corriger, améliorer et optimiser Triade », au
verdict A7-2 des journaux du bouton]** LE PREMIER PASSAGE DE L'ARTEFACT
DU FILS AU VRAI LINKER BIONIC vécut DEUX épreuves d'affilée au même
endroit (le header ELF de la .so) et le banc ne pouvait voir NI l'une NI
l'autre : ses lecteurs (la main, readelf, le terrain factice) ne passent
JAMAIS par ElfReader::Read. **LE PIÈGE 37 — LA RÈGLE DU GARDIEN SE LIT
À SA SOURCE, JAMAIS AU FOLKLORE** : e_shentsize 0x0 au premier A7
(D69), e_shstrndx == 0 au second (D70) — la note d'antan « bionic
n'exige que la taille canonique — il ne lit jamais la table des
sections » était la règle VÉRITÉ d'un linker d'avant, FAUSSE du bionic
d'Android 16 (la chaîne ElfReader::Read : VerifyElfHeader →
ReadSectionHeaders → ReadDynamicSection — e_shnum == 0 refusé, la
SHT_DYNAMIC confrontée au PT_DYNAMIC, son sh_link exigé SHT_STRTAB
valide). LA CURE PORTE L'EXIGENCE ENTIÈRE — LA TABLE DES SECTIONS
RÉELLE appendue hors de tout segment (AUCUN octet des 30 blocs scellés
ne bouge, fnv_table intacte) — et LE BANC SE DOTE DE LA GARDE (P27) :
`voixlocale-mc/outils/garde_bionic.py` rejoue LA CHAÎNE EXACTE du
gardien aux huit épreuves, AVEC LA FALSIFICATION D'ANTAN : les deux .so
refusées par le téléphone reconstituées à l'octet, la garde DOIT les
refuser des messages exacts du terrain (8/8 VERT — la faute d'antan ne
repassera plus la porte du banc). LE PORT DE LA GARDE AU KIT v1.4.4
attend la commande du maître (P23 vit la même attente ; P27 sa sœur).
**LE PIÈGE 38 — LE REPLI NE REQUIERT JAMAIS CE QU'IL REMPLACE** (P28) :
lire `VoixLocaleCore.actif` INITIALISAIT l'objet — System.loadLibrary
courait même sous drapeau false, les DEUX APK mouraient de la faute du
cœur (les stacks identiques au verdict A7-1) ; la cure court-circuite le
drapeau AVANT l'objet et l'APK repli NE PORTE PLUS la .so — L'ABSENCE EST
LA PREUVE, et le second A7 la vécut : le repli LIT au téléphone
(l'AudioTrack vivant au journal), sans la pièce. **LE § 7.8 GAGNE LA
RÈGLE 5 — LA BOUCLE DE DIAGNOSTIC TERRAIN** (P29) : tout livrable
épreuvé au terrain physique porte SA VOIE DE RETOUR vers le coffre du
banc (le bouton de journaux — identité de la build, appareil, états
techniques, logcat du processus seul, JAMAIS de contenu privé) ; la
vague A7 vécut LE CYCLE EN ENTIER DEUX FOIS LE MÊME JOUR : le téléphone
nomme → le banc lit → la cure sert → le téléphone rejoue. **L'ÉTAT DES
PROPOSITIONS** : P27 SERVIE au banc du fils (le port kit à la commande
du maître), P28 SERVIE à la vitrine (v1.3.3-v1.3.4), P29 SERVIE à la
vitrine (v1.3.2) — P1-P29 VIVENT ENTIÈRES. LE RETEX DU FILS PORTE LE §
18 au geste même (le miroir v8 au coffre suit). Alternatives rejetées :
corriger UN champ de plus sans lire la source (le whack-a-mole eût
vécu un troisième cran : e_shnum) ; embarquer le diagnostic dans le
chat du maître (le bouton rend la faute ANALYSABLE au banc sans y
retourner — la privacy by design aux états techniques, jamais aux
contenus).
## D307 — LA RE-SIGNATURE DE LA LISTE PRESCRIPTIVE VÉCUE, LA TROISIÈME DU CYCLE (le 17/12/2026 au petit matin — le retour du maître au chat « cérémonie CH4 faite (voir pj) vérifie si tout ok » ; la session S04, le chantier CH-04) : la liste prescriptive RÉGÉNÉRÉE aux empreintes de l'état 599 (sha256 fb68744b1b0abe65364adaf12cf058167af71829fc5ef7366c867a5d28aedbb1 — 111 sources, TROIS RECALÉES : REPRISE_PROJET.md 39085d3a… → d13eabc3…, docs/AMELIORATIONS.md f303f0ec… → 40f1ce58…, docs/PROTOCOLE_TRIADE.md eaee1a73… → 0199d2a3… [les vagues RETEX-VLMC D290–D297 et kit v1.4.2 D303 — l'écart INATTENDU nommé au régénérateur exit 5, jamais habité] ; AUCUNE AJOUTÉE — 111 sources aux deux ères) signée à LA MÊME clé d'ère Ed25519 tenue hors ligne que la cérémonie de la 550 (clé publique sha256 ac6be798f0526670d4ecfc5db9b1dac713af79c3f23248c0213842ff0aa2e2ee, l'entrée D279 — LA LIGNÉE RESSERT de cérémonie en cérémonie, la TROISIÈME re-signature à la même clé) — la signature (sha256 3776737b7b4dac4742f56d3de7f6fc021da22044d05f816cb032f446688314eb, 64 o, PureEdDSA) VÉRIFIÉE à la commande exacte de la garde (« Signature Verified Successfully » au moteur du kit v110, le recoup de lignée VERT, le constater préalable 14/14 pièces recoupées byte-byte) ; LE RETOUR MINIMAL : seuls .sig et .pub.pem quittèrent la machine du maître (rapportés AU CHAT à 04:57Z — l'écart de lieu contre le /archive/test que nommait la consigne NOMMÉ : la session les y déposa au retour ; jamais un zip du maître), la clé privée demeure hors ligne (D87/D183 : le laboratoire ne signe jamais — aucune clé privée n'entra au kit, au bac, au coffre ni au dépôt) ; LE COMMIT LISTE + SIGNATURE ENSEMBLE (la règle 4 — le commit ef86ab44) [SOURCES-PRESCRIPTIVES.txt 32c76413… (l'état 594 d'antan) → fb68744b… (l'état 599 signé) ; .sig 8957e41b… (la 594) → 3776737b… (la présente) ; .pub.pem ac6be798… INCHANGÉE byte-byte — la lignée] ; LE PV ET LE ZIP DE PREUVES composés au retour par LE MOTEUR PUBLIC du kit [PV-RESIGNATURE-ED25519.txt 1b4a40ba… + preuves-resignature-ed25519-20261217T050925Z.zip 9 319 o — déposés au /archive/test du coffre, dépliés à atelier-ceremonie-resignature-v110/preuves-resignature-20261217/ (le rapport du labo dedans)] ; L'ÉCART TROIS-SOURCES DEPUIS LA 594 SOLDÉ NET — NUL OUTREPASSE au geste même (les sources prescriptives vivaient exactement l'état 599, poussées au commit 2acd3786 avant la régénération) — ET LE PIÈGE NOMMÉ VIT AUSSIÔT APRÈS : les registres du retour (la présente D307, l'Entrée 600, la fiche CH-04, le bloc d'état 600 à REPRISE_PROJET) referont naître l'écart aussitôt portés — c'est la nature du cycle (D280 : la boucle est un cycle outillé — liste régénérée + signature à la clé d'ère + commit ENSEMBLE), la prochaine cérémonie le soldera ; L'ÉCART DE TEXTE NOMMÉ (jamais habité) : le bloc prêt-à-coller du PV porte la phrase de l'ère 594 (« REPRISE recalée + UNE AJOUTÉE ») — le moteur public ne fut pas recalé sur cette seule phrase du gabarit, la présente entrée porte le VRAI récit, le PV demeure tel quel composé par le moteur (le labo ne réécrit jamais une pièce) ; la garde secrets À LA MAIN : 0 détection sur les pièces du geste.

## D308 — LE RETEX SERVANT TRIADE : L'AUDIT DE COMPLÉTUDE AU GESTE DU MAÎTRE, L'ÉCART DU DÉPÔT SOLDÉ, LA MÈRE PASSE v0.4.13 AUX PROPOSITIONS P30-P38 (le 18/12/2026, S04-Gamma — à la commande du maître « n'oublie pas de tout consigner dans le RETEX et vérifier que tout y est, et ensuite de te servir du RETEX pour corriger, améliorer et optimiser Triade »)

**Choisi** : (1) L'AUDIT DE COMPLÉTUDE VÉCU SUR PIÈCES — le miroir coffre v15 (§ 1-§ 29, né à la clôture de la série v1.3.6), le dépôt fils (commit e127cd2 : § 27), les journaux d'annexe v28/v29/v30, les commits des deux dépôts confrontés : LE VERDICT l'essentiel vit (chaque geste rendu au RETEX au geste même), UN SEUL ÉCART — le dépôt fils traînait au § 27 pendant que le miroir vivait au § 29 (les § 28 la paire bâtie au bac + § 29 la mesure longue close au verdict concordant, consignés au coffre mais jamais poussés : l'inverse exact de la règle du miroir, la cause nommée au § 29 même — la dette du run pressé) — L'ÉCART SOLDÉ au geste : les § 28/§ 29 poussés au dépôt fils (commit 04debbf), LA RECOUPE BYTE-BYTE VÉCUE (le dépôt d'antan + les deux sections == le miroir v15 OCTET POUR OCTET, md5 1e53752d… aux deux bords), le § 30 (l'audit + le service) appendé au même commit — le dépôt ET le miroir vivent désormais au même §. (2) LE MANUEL MÈRE PASSE v0.4.13 — les propositions du RETEX en attente servies AU GESTE MÊME : P30/P32 (§ 7.8 règle 6 : LA CLÔTURE BALAIE SES REGISTRES DE SYNTHÈSE ET SCELLE SA CARTE — fiche, tableau, worklog, OU-TROUVER + la carte re-signée, vécus aux clôtures CH-09/CH-08) ; P33 (§ 7.8 règle 7 : L'ID EST COPIÉ PAR LA MACHINE, JAMAIS PAR LA MAIN — le 404 d'un ID recopié accuse la transcription, l'ID est sensible à la casse, vécu aux corbeilles) ; P34 (§ 6 : LA RECOUPE DE L'IMPORT VIT AU GESTE MÊME — P15 étendue : importer n'est pas recopier, c'est recouper, la table 13/13 recoupée au script au magasin HTTP) ; les leçons neuves des § 28/§ 29 posées P35-P38 : le piège 39 (LA CLEF SE PROUVE AU CERTIFICAT — l'épreuve keytool vs apksigner SHA-256 identique au signataire AVANT la build), le piège 40 (LE SILENCE EST UNE PREUVE quand on connaît le cri d'antan — l'épreuve par l'absence exige l'archive du cri, LE VERDICT CONCORDANT SEUL REFERME, jamais une faute sans son moment), le piège 41 (LES TROIS HORLOGES d'une pièce d'analyse — l'entête fautive, le nom juste, la métadonnée souveraine), et le § 11 (LA CHAÎNE DE BUILD PERSISTANTE sous work/tooling/ survit au recyclage, LA RÉGÉNÉRATION MÉCANIQUE des pièces — régénérer n'est pas copier, LA DETTE D'UN RUN PRESSÉ se solde à la première clôture qui suit). (3) LES RÉFÉRENCES DU KIT RATTRAPÉES à v1.4.4 (la garde bionic P27, le terrain factice des syscalls P23b, l'audit des chaînes P25, le prouveur étendu P21/P23/P24/P26, le TriadeKit greffé P31 — le manuel citait v1.4.3). LA TABLE DES PIÈGES vit aux QUARANTE-ET-UN ; les propositions P1-P38 vivent ENTIÈRES.

**Alternatives rejetées** : corriger le dépôt fils sans recoupe byte-byte (une livraison non recoupée est une déclaration) ; servir les propositions P30-P38 à la prochaine vague du kit (la commande du maître est le geste même — le précédent D302/D303/D305/D306) ; renuméroter les pièges (append-only : la numérotation continue fait la référence croisée) ; toucher aux scellés (aucun octet d'artefact, d'arbre signé ni de carte ne bouge — la révision est documentaire).

**Frontières** : AUCUN artefact scellé touché (aucune carte, aucun arbre, aucune balise) ; le RETEX du fils append-only (§ 1-§ 27 intacts, la recoupe le prouve) ; la présente décision et le manuel v0.4.13 au dépôt mère ; le miroir RETEX v16 au coffre VoixLocale-MC suit au geste même ; la question du run v1.3.6 (la promotion du rameau, la retraite de la clef, le journal cœur) demeure à la commande du maître (la consigne C-20261218-verdict-mesure-longue-v136-close vit au AU-MAITRE).

## D309 — L'ARBITRAGE DU CHEMIN D'IMPLÉMENTATION : LANGAGE MACHINE OU AUTRE, DÉCIDÉ CONTRE LA FONCTION OBJECTIF (le 18/12/2026, S02-Bêta — à la commande du maître au chat : « J'aimerais que le LLM se servant de Triade, via instructions ou entrainement/fine tuning, et toi aussi pour la suite du projet (donc nouvelle règle permanente), soit capable de déterminer, en fonction des conditions de base de Triade que l'on a posé dès le départ (sécurité, performance, optimisation et coût en token), s'il est préférable de coder directement en langage machine ou différemment, et de justifier son choix. Cela dépendra évidemment de la nature du projet »)

**Choisi** : LE MANUEL PASSE v0.4.14 — LE § 13 NEUF : L'ARBITRAGE DU CHEMIN D'IMPLÉMENTATION. Coder un projet (ou un sous-système) en langage machine sous Triade, ou différemment, devient une DÉCISION ÉCRITE ET JUSTIFIÉE AVANT LE PREMIER OCTET — jamais un réflexe, jamais un dogme. La pièce d'arbitrage pèse les QUATRE CONDITIONS DE BASE posées dès le départ, lues au niveau du projet : (1) SÉCURITÉ — le projet réclame-t-il ce que seul Triade apporte (carte signée/chiffrée, scellage, fail-closed R10, gouvernance des intentions) ou ses besoins sont-ils couverts par les moyens ordinaires ; (2) PERFORMANCE — des contraintes dures de chemins critiques exigeant l'absence de couche intermédiaire, ou un budget dominé par les E/S ; (3) OPTIMISATION — la descente mesurée à l'ISA (R11) est-elle requise, ou la cible atteignable autrement ; (4) COÛT EN TOKENS — l'amortissement du développement sous Triade (couche I, carte, oracle, boucle § 8) contre la taille, la durée de vie et la criticité. La typologie de référence (adversarial/critique/longue vie → machine ; prototype/colle/interfaces → ordinaire ; le CAS MIXTE cœur natif + ABI externe § 7.7 — le précédent vécu du projet-fils) est INDICATIVE, jamais exclusive. Le verdict est JUSTIFIÉ, jamais sous-entendu (un arbitrage non écrit vaut une optimisation sans mesure — R11 appliqué au choix du chemin) ; LA DÉCISION VIT CHEZ LE DÉVELOPPEUR (l'agent propose et justifie, le développeur tranche, le verdict consigné au journal) ; le ré-arbitrage en cours de projet passe par la même porte écrite, jamais en silence ; un verdict « différemment » est un succès de la fonction objectif, pas une trahison du protocole. La checklist § 12 gagne l'étape 4 (la porte d'arbitrage — les huit d'antan renumérotées, aucune supprimée) et le § 0 nomme la porte d'entrée. LA RÈGLE EST AUSSI PERMANENTE POUR LES SESSIONS Z (INSTRUCTION-DEMARRAGE-SESSION.txt, ordre ajouté) : tout projet de développement ouvert au coffre reçoit son arbitrage écrit. LA VOIE FINE-TUNING : la présente règle vit aux instructions (manuel + kit) ; son entrée au corpus d'entraînement (concept corpus, la voie des contrats arbitrés) est CANDIDATE à la commande du maître — la discipline du corpus (dérivation mécanique, rejeu, arbitrage) ne s'improvise pas.

**Alternatives rejetées** : laisser l'arbitrage implicite (la commande du maître dit « capable de déterminer […] et de justifier son choix » — l'implicite n'est pas une justification) ; décider à la place du développeur (la commande dit « toujours décidé par le développeur » — au D310 comme ici, l'agent suggère) ; une grille à scores chiffrés (les quatre critères se pèsent en mots contre la fonction objectif lexicographique — un score fabriquerait une précision que rien ne mesure) ; restreindre la règle au seul manuel mère (la commande vise « le LLM se servant de Triade, via instructions ou entrainement/fine tuning » — les instructions portent la règle AUJOURD'HUI, le corpus la portera à sa commande).

## D310 — LE NIVEAU DE SÉCURITÉ DU COFFRE-FORT AU DÉMARRAGE : SUGGÉRÉ PAR L'AGENT, DÉCIDÉ PAR LE DÉVELOPPEUR — L'ÉQUILIBRE CONTRAINTE/SÉCURITÉ POSÉ EN RÈGLE (le 18/12/2026, S02-Bêta — à la commande du maître au chat : « Je veux aussi qu'au démarrage d'un projet de développement sous Triade, le niveau de sécurité du coffre-fort soit suggéré par le LLM en fonction du projet/des conditions du projet mais toujours décidé par le développeur afin d'équilibrer la balance entre contrainte dûe aux signatures/cérémonies et niveau de sécurité réellement nécessaire au projet »)

**Choisi** : LE MANUEL PASSE v0.4.14 — LE § 14 NEUF : LE NIVEAU DE SÉCURITÉ DU COFFRE-FORT AU DÉMARRAGE. Trois niveaux SUGGÉRABLES — ALLÉGÉ · STANDARD · RENFORCÉ — agissant sur des LEVIERS QUI EXISTENT DÉJÀ (jamais de paramètre inventé) : la suite cryptographique (§ 4.4, listes blanches D15), la cadence des cérémonies et re-signatures, la profondeur de vérification (§ 5, R5/R6), le scellage/anti-rollback (R10, compteur NV D263, ancrage de transparence D267). LA PROCÉDURE : (1) l'agent SUGGÈRE un niveau (ou un dosage levier par levier) avec SA JUSTIFICATION ÉCRITE — nature du projet, modèle de menaces, exposition, durée de vie, criticité, tolérance au coût des cérémonies ; (2) LE DÉVELOPPEUR DÉCIDE TOUJOURS — la suggestion ne s'applique jamais d'elle-même, l'équilibre « contrainte des signatures/cérémonies contre sécurité réellement nécessaire » est son arbitrage, le verdict (choix, écarts nommés) consigné au journal ; (3) le niveau VIT — une cérémonie sautée ou une vérification réduite en silence est un écart nommé, jamais habillé ; (4) le RÉÉQUILIBRAGE a sa porte — à toute cérémonie de synchronisation, suggestion écrite, décision du développeur, consignation ; un projet qui change de nature y passe. La checklist § 12 gagne l'étape 5 ; LE KIT PORTE LA RÈGLE À L'INFRASTRUCTURE (v1.4.5 : AGENTS.md checklist de démarrage, SECURITE.md § la table des niveaux, GUIDE_CEREMONIES.md C0 Fondation — l'étape de choix du niveau, config.example.json le champ niveau_coffre) — les projets conduits au kit de développement vivent la même porte. LA RÈGLE EST AUSSI PERMANENTE POUR LES SESSIONS Z (INSTRUCTION-DEMARRAGE-SESSION.txt).

**Alternatives rejetées** : quatre niveaux et plus (trois suffisent à la suggestion — le développeur peut toujours définir son dosage propre, la table le dit) ; des niveaux agissant sur des paramètres nouveaux (les leviers existent : § 4.4, cérémonies, vérification, R10/D263/D267 — aucune invention) ; appliquer la suggestion d'office (la commande dit « toujours décidé par le développeur » — la règle l'écrit en gras) ; choisir le niveau par défaut STANDARD dans le manuel (le tacite d'antan devient le niveau DÉFINI par décision — jamais la suggestion imposée).
---

## D311 — LA PREMIÈRE APPLICATION TERRAIN DE LA RÈGLE § 13 : L'ARBITRAGE DE LA BASE ELECTRON DE ZETA, VERDICT « DIFFÉREMMENT », TROIS ENSEIGNEMENTS AU MANUEL (le 28/12/2026, la session de l'ère Zeta au bac z.ai — portée rétroactivement au présent journal le 31/12/2026 par S03-Alpha depuis l'Entrée 617 du worklog et le manuel v0.4.15, la décision ayant vécu sans son entrée ici)

**Choisi** : LE MANUEL PASSE v0.4.15 — l'arbitrage écrit AVANT TOUT OCTET (la pièce ARBITRAGE-TRIADE-BASE-ELECTRON au dossier /Zeta du Drive et au dépôt zeta), pesé critère par critère : SÉCURITÉ (l'écosystème du moteur vivant — Chromium/V8, le flux continu des correctifs CVE de l'amont — est une DÉPENDANCE DE SÉCURITÉ que le recodage hériterait à jamais sans son équipe de patch), PERFORMANCE (le budget vit dans le rendu, le réseau et le disque ; la colle ne tient aucun chemin critique ; zbench prouve que R11 sert depuis le chemin ordinaire), OPTIMISATION (R11 demeure la seule porte de descente, le cas mixte § 7.7 reste ouvert pour un cœur UN JOUR mesuré), COÛT EN TOKENS (des dizaines de millions de lignes aux budgets § 8 — des milliards de tokens, jamais amortissables). VERDICT « DIFFÉREMMENT », les quatre critères concordants. TROIS ENSEIGNEMENTS : (1) le critère SÉCURITÉ du § 13.2 se pose AUSSI EN SENS INVERSE — l'écosystème du moteur est une dépendance de sécurité ; (2) la typologie § 13.3 gagne la classe des ENVELOPPES APPLICATIVES AU-DESSUS D'UN MOTEUR EXTERNE VIVANT (le chemin ordinaire y domine PAR CONSTRUCTION) ; (3) LA MESURE (R11) N'APPARTIENT PAS À LA COUCHE MACHINE.

**Alternatives rejetées** : recoder la base en langage machine (hériter toutes les CVE à jamais, sans l'équipe de patch de l'amont ; un coût en tokens jamais amortissable) ; tenir l'arbitrage pour un échec de Triade (§ 13.6 : la fonction objectif gouverne le choix du chemin comme l'exécution) ; laisser la décision au chat sans pièce écrite (§ 13.1 : la pièce avant tout octet).

## D312 — LA PREUVE D'ÉTAT APRÈS LE GESTE : « DÉMARRÉ » N'EST PAS « VIVANT », « VIVANT » N'EST PAS « TOUJOURS LÀ » (le 31/12/2026, S03-Alpha — à la commande du maître au chat « il faut prendre dans le protocole tout ce qui est éprouvé » ; le terrain ZetaOS, les kits v1.6 à v1.11 de la phase 0)

**Choisi** : LE MANUEL PASSE v0.4.16 — LE § 15.1. Un geste n'est prouvé que par l'état observé APRÈS lui, une fois la pièce partie : l'état se lit par une preuve différée (`is-active` puis le journal — l'unité « démarrée » n'est pas la GUI vivante) ; la survie s'éprouve après le départ du lanceur (WSL éteint une distro quinze secondes après la dernière session : la cure est le VEILLEUR et la trace durable de fermeture) ; tout code de retour se lit et se nomme (le kit v1.8 ne parvint jamais à la machine et son bilan taisait l'échec) ; une passe « démarrée » n'est pas un correctif « appliqué » — la version en place et l'enveloppe en place se vérifient après le geste. La checklist § 12 gagne l'étape 11 ; le § 6 gagne son lead de la preuve d'état.

**Alternatives rejetées** : tenir le lancement ou le code de retour d'un lanceur pour la preuve (le veilleur et la preuve différée les ont démentis) ; vivre sans trace de fermeture (la passe suivante n'aurait rien à relire) ; laisser le bilan d'une chaîne dire « fait » sans lire chaque maillon (c'est la panne sans nom).

## D313 — L'ATELIER REPRODUIT L'ÉTAT DE LA CIBLE, À DEUX RÔLES ; L'ÉPREUVE SE FAIT SUR LE MINIMUM ; LE VERDICT « RESTE À ÉPROUVER » SE CONSIGNE ET SE FERME À LA PASSE RÉELLE (le 31/12/2026, S03-Alpha — même commande ; le terrain ZetaOS, les kits v1.5 à v1.10)

**Choisi** : LE MANUEL PASSE v0.4.16 — LE § 15.2. L'atelier reproduit l'ÉTAT de la machine (qui possède quoi) : l'installateur root et l'utilisateur de session sont deux rôles, deux uid à l'épreuve (le `.config` appartenant à root tua la GUI sous un `CHECK` muet, invisible à l'atelier où les deux rôles partageaient un uid) ; l'épreuve se fait sur le minimum de la cible (le PATH réduit — l'image minimale ne porte pas `awk` ; l'écran absent) ; le verdict « reste à éprouver sur la machine réelle » se consigne tel quel et se ferme par la passe réelle, datée ; le harnais aux scénarios voyage avec la pièce.

**Alternatives rejetées** : éprouver sous un seul uid (la mort par propriété de dossier est invisible dans ce bac) ; éprouver sur le PATH de l'atelier (le `awk` manquant ne se voit que sur la cible) ; taire l'écart atelier/cible (le registre des épreuves le tient en le niant — il le nomme au contraire).

## D314 — LE CORRECTIF SE PROUVE EN REPRODUISANT D'ABORD LA MORT QU'IL PRÉTEND RÉPARER ; LA CHAÎNE SE PROUVE AVANT LA MODIFICATION ; LA GARDE SE LIT SUR L'ARBRE COMMIS ; ON NE REMPLACE RIEN QU'ON N'AIT CAPTURÉ ; L'EMPREINTE SE RECOMPTE DU FICHIER RÉEL (le 31/12/2026, S03-Alpha — même commande ; le terrain ZetaOS, le kit v1.10, la pièce autonome v1.4, la passerelle v1.1, les releases)

**Choisi** : LE MANUEL PASSE v0.4.16 — LE § 15.3. (1) La mort d'abord, la guérison ensuite, sur le MÊME état (`.config` non inscriptible → morte en une seconde, signal 5 ; inscriptible → vivante ; `strace` nommant `mkdir(".config/Zeta") = EACCES`). (2) La chaîne se prouve AVANT la modification : la pièce inchangée reconstruite reproduit l'officielle (aux métadonnées près) avant qu'un octet ne change. (3) La garde se lit sur l'arbre COMMIS (un fichier porteur de clé faillit entrer au commit par un `git add -A`). (4) On ne remplace rien qu'on n'ait d'abord capturé (le service déployé capturé avant la mise à jour). (5) L'empreinte se recompte du fichier réel avant toute publication, jamais copiée d'un registre.

**Alternatives rejetées** : prouver un correctif par son seul succès (la mort non reproduite d'abord ne prouve pas que la cause était là) ; lire la garde dans le bac (l'arbre commis est seul ce qui part) ; publier une empreinte recopiée (le recompte seul fait foi).

## D315 — LES ÉTATS APPARIÉS : LA PIÈCE PUBLIÉE À LA SOURCE SCELLÉE, LA PIÈCE EMBARQUÉE RESSCELLÉE AVEC SA SOURCE, LE STATUT ÉPROUVÉ AU STATUT DÉCLARÉ ; LE JETON ÉPROUVÉ À L'API AVANT PROPAGATION, LE MAGASIN COMPARÉ À L'EMPREINTE AVANT RÉÉCRITURE EN PLACE (le 31/12/2026, S03-Alpha — même commande ; le terrain ZetaOS, les kits v1.2/v1.3, les jetons du 28/12)

**Choisi** : LE MANUEL PASSE v0.4.16 — LE § 15.4 et le bullet du § 11. La pièce publiée et la source scellée s'apparient au registre (l'empreinte de l'une réfère à l'autre — le zip v1.2 publié portait la valeur cassée que le dépôt avait corrigée) ; une pièce embarquée se resscelle avec sa source (l'autonome v1.2 embarquait les scripts du kit v1.2 à l'octet : le correctif du kit v1.3 ne toucha jamais la distro) ; un jeton s'éprouve à l'API avant de se propager, chaque magasin se compare à l'empreinte avant d'être réécrit EN PLACE, le magasin mort se nomme avant la réparation (le relais de Triade était mort — `invalid_grant` — quand le registre disait « à vérifier ») ; aucune valeur ne s'affiche.

**Alternatives rejetées** : croire la version d'une pièce embarquée sans lire ses octets ; réécrire un magasin sans l'avoir comparé (la réécriture d'octets identiques n'apporte rien, celle d'octets vivants peut tuer) ; taire le statut éprouvé quand il contredit le statut déclaré.

## D316 — LES REGISTRES AUTO-GARDÉS, APPEND-ONLY, VÉRIFIÉS AU FIL RÉEL ; L'AUTO-CONFIGURATION VÉRIFIÉE ; LE FORMAT D'ENTRÉE BILINGUE (le 31/12/2026, S03-Alpha — même commande ; le terrain ZetaOS, la passerelle v1.1, la consignation au fil réel, le journal bilingue)

**Choisi** : LE MANUEL PASSE v0.4.16 — LE § 15.5. La règle d'archivage est portée par l'instrument de consignation lui-même (l'archivage à chaque dépôt, le balayage périodique de toute autre main — le registre auto-gardé) ; l'archive s'append et ne se réécrit pas (l'horodatage devant le nom, l'index append-only) ; la preuve au fil réel avant le verdict (un état consigné ne dit « échec » que devant une preuve, jamais devant un code muet ; la réponse d'un service se lit à son protocole exact) ; l'auto-configuration se vérifie sur-le-champ ; le format d'entrée bilingue est une forme éprouvée du journal (le passage au bilingue sans perte d'historique, la parité vérifiée).

**Alternatives rejetées** : confier l'archivage à la mémoire des sessions (la règle portée par l'instrument ne dépend d'aucune session) ; réécrire l'archive (l'état passé se conserve, il ne se corrige pas) ; juger sur un code muet.

## D317 — LES COMPTES ÉCRITS PAR UN OUTIL DEPUIS UN MANIFESTE ET VÉRIFIÉS SUR LE RENDU ; LA PORTE DE COHÉRENCE QUI ÉCHOUE ET REJOUE SES PROPRES MUTATIONS ; LA PASSE DE MUTATION LUE MUTANT PAR MUTANT ; LES FORMATS DE RAPPORT DU TERRAIN AU CAHIER DES CHARGES DU JOURNAL SYSTÈME (le 31/12/2026, S03-Alpha — même commande ; le terrain ZetaOS, les réponses aux troisième, cinquième et sixième évaluations)

**Choisi** : LE MANUEL PASSE v0.4.16 — LE § 15.6. Tout compte cité dans une documentation est écrit par un outil depuis un manifeste et vérifié sur le rendu final (la synchronisation qui réécrivit « quatre » en 194 ; le pourcentage périmé ; les dix-sept renvois à une version périmée) ; la porte de cohérence ÉCHOUE — chaque nombre lu par sa famille et son relevé, la version d'une pièce liée à la plus haute version de son fichier hors récit, la parité des langues ligne à ligne, les mutations de la porte rejouées en intégration continue ; la passe de mutation se lit mutant par mutant (435 mutants, 390 attrapés, 7 survivants lus, 98,2 %) ; les formats de rapport HCL et crible sont les premières entrées éprouvées du cahier des charges du journal système.

**Alternatives rejetées** : retaper un compte à la main (la synchronisation seule écrit) ; une porte qui valide toujours (une porte qui n'échoue jamais ne prouve rien) ; une passe de mutation comptée sans être lue (les survivants se lisent ou la passe ne dit rien).

## D318 — LE CŒUR TRIADE v2 : LE JOURNAL AUDITABLE DU PROTOCOLE ÉPROUVÉ ET GELÉ, IMPLANTÉ EN PYTHON ET EN RUST, ANCRÉ AU REGISTRE PUBLIC ET À L'AUTORITÉ DE TEMPS ; LE SERVEUR `triade-mcp` EN LECTURE SEULE ET SANS CLÉ ; LA VOIE D'ÉCRITURE GOUVERNÉE SEULE FORME D'ÉCRITURE ADMISE À UN AGENT (le 31/12/2026, S03-Alpha — à la commande du maître au chat « Copie le cœur triade, le serveur mcp et tout ce qui a été produit de nouveau et éprouvé » ; le terrain ZetaOS, le cœur v1.0.0 → v2.0.0, la spécification v2.3.0, les sorties v0.27.0 → v0.36.1, le paquet public v1.6)

**Choisi** : LE MANUEL PASSE v0.4.16 — LE § 15.7. Le format 2 du cœur (séparation de domaine des hachages, JSON canonique RFC 8785, arbre de Merkle et preuve d'inclusion, titres de session scellés, certificat d'effacement, clés hors des exports et des sauvegardes, reçus de transparence vérifiables) est GELÉ par la suite de conformité (77 contrôles ; toute évolution donne le format 3) ; deux implantations en parité au byte (la référence Python sans dépendance, le cœur Rust `triade-rs` — 214 épreuves au manifeste, 195 sur la voie Python pur) ; l'ancrage réel et nommé (sigstore Rekor pour les reçus, RFC 3161 FreeTSA la racine épinglée, la continuité d'identité par déclaration de rotation ancrée et graine séquestrée) ; le journal d'un projet Triade PEUT être tenu sur ce cœur, son ancrage suivant le niveau du coffre (§ 14). Le serveur `triade-mcp` expose le journal aux agents IA EN LECTURE SEULE ET SANS CLÉ (jamais la graine de signature, jamais l'enveloppe des sessions ; aucun fichier écrit) ; la voie d'écriture gouvernée (fermée par défaut, un agent propose de sa clé, le porteur seul contresigne) est la SEULE forme d'écriture admise à un agent. Les pièces copiées au coffre et au dépôt Triade (dossier `zetaos-livraison-v0361/` — les sources aux étiquettes v0.36.1 et v1.6, les douze pièces, les empreintes ; la garde `scan_secrets` verte avant la pose) ; le dépôt public `alexisfrlopez-debug/zetaos-triade` (Apache-2.0) fait référence.

**Alternatives rejetées** : laisser le protocole sans implantation de référence de son journal (la spécification v2.3.0 et la suite gelée existent, éprouvées — les ignorer serait tenir pour rien ce qui est prouvé) ; une écriture directe des agents au journal (la proposition contresignée par le porteur est la seule voie ; l'agent propose, le développeur tranche) ; copier les pièces scellées de la phase 0 (elles portent jeton et clé : jamais au dépôt, jamais copiées).
