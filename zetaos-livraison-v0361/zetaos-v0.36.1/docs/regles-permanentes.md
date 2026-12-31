# RÈGLES PERMANENTES — ZETAOS · PERMANENT RULES (charte du projet · project charter)

*Charte posée le 27 décembre 2026 pour le projet ZetaOS. Les articles premier et second datent de la fondation ; les articles troisième et quatrième ont été ajoutés le même jour ; le cinquième le 28 décembre 2026, à la demande de la direction du projet. La charte a été mise au registre du langage neutre lors de l'ajout de l'article troisième : le contenu des règles demeure, seule la formulation est normalisée. Toute règle nouvelle s'y AJOUTE, datée, sans jamais réécrire les articles en vigueur ; une règle ne se révoque que par décision de la direction du projet, consignée au journal.*

*Charter laid down on December 27, 2026 for the ZetaOS project. The first and second articles date from the founding; the third and fourth were added the same day; the fifth on December 28, 2026, at the project leadership's request. The charter was brought to the neutral-language register upon the addition of the third article: the substance of the rules stands, only the wording is standardised. Any new rule is ADDED to it, dated, without ever rewriting the articles in force; a rule is revoked only by decision of the project leadership, recorded in the journal.*

---

# VERSION FRANÇAISE

## ARTICLE PREMIER — LA RÈGLE DES RETOMBÉES

Tout ce qui est fait dans le projet ZetaOS — chantier, phase, outil, script, benchmark, document — doit servir à **améliorer, optimiser et mettre à jour Zeta et Triade**, les deux projets parents :

- **Zeta** (le navigateur et sa machinerie IA) : le shell, les API de session, la reprise de session, le mode plein écran, la localisation — les améliorations développées pour le système remontent au navigateur, et lui sont livrées chez lui (dépôt et dossier /Zeta) ;
- **Triade** (le protocole) : le journal append-only, les registres, la reprise — le protocole éprouvé à l'échelle d'un système d'exploitation se versionne à partir du vécu.

ZetaOS n'absorbe pas ses projets parents : il est leur **terrain d'épreuve commun**. Les retombées se consignent au journal à chaque livraison, avec la même empreinte que les livrables ; elles s'examinent à chaque porte Go/No-Go de la feuille de route (au moins une par projet parent et par phase).

## ARTICLE SECOND — TRIADE, FONCTIONNALITÉ PRINCIPALE

Le protocole Triade est une **fonctionnalité principale de ZetaOS**. La justification tient à la nature du système : ZetaOS et Zeta sont articulés autour de l'IA — la mémoire des sessions IA (conversations, contextes, états des moteurs) est donc un citoyen de première classe du système, et TRIADE en est le gardien. Le protocole n'est pas seulement la discipline interne de gouvernance : il devient une **capacité du produit, visible de l'utilisateur** — le Journal du shell, les registres d'état, la reprise de session qui survit au redémarrage.

## ARTICLE TROISIÈME — LE LANGAGE NEUTRE ET FORMEL

Tous les livrables, documents, messages et communications du projet sont rédigés dans un **langage neutre, formel et crédible**. Aucune mention n'y est faite des méthodes de travail internes, des consignes de production, des outils ou agents ayant contribué à l'élaboration, ni de quelque personne que ce soit sous une désignation non professionnelle. Les documents se présentent comme les productions du projet lui-même. La règle s'applique à toute pièce courante du projet ; les versions scellées antérieures à son adoption demeurent des archives historiques, la version courante faisant foi.

## ARTICLE QUATRIÈME — LE BILINGUISME

Tous les documents du projet sont rédigés **en français et en anglais**, les deux versions maintenues simultanément et vérifiées l'une contre l'autre à chaque publication ; en cas de divergence, la version française prévaut. L'interface de ZetaOS est disponible dans ces deux langues dès la première version publiée ; l'architecture d'internationalisation du système prépare les traductions intégrales ultérieures dans d'autres langues.

## ARTICLE CINQUIÈME — L'ARCHIVAGE AUTOMATIQUE DES VERSIONS

Le dossier Drive /ZetaOS ne garde en place que la **version courante** de chaque fichier. Dès qu'une nouvelle version d'un fichier y arrive — par la passerelle de consignation ou par tout autre dépôt —, les versions qu'elle remplace déménagent d'elles-mêmes au dossier **`archives/`** : chaque dossier y reflète le dossier d'origine, chaque pièce archivée porte l'horodatage de son archivage devant son nom, et l'`INDEX-archives.md` tient la liste (append-only). La règle connaît deux figures du remplacement : le **fichier de même nom** (l'ancien s'archive) et la **famille versionnée** — mêmes caractères, seul le suffixe `-vN(.N)` diffère (les versions inférieures s'archivent, la plus haute demeure). La comparaison se tient toujours à l'intérieur d'un même dossier : les pièces homonymes de dossiers différents (les passes de `rapports/` notamment) ne se touchent jamais. Le dossier `archives/` est la destination de la règle, jamais son champ ; le magasin `Tokens/` demeure hors du champ. La passerelle de consignation appliquera la règle à chacun de ses dépôts, et un balayage périodique l'étendra aux dépôts de toute autre main. Une pièce archivée ne se supprime ni ne se réécrit : **l'archive est le gardien des états passés, au même titre que le journal**.

## ARTICLE SIXIÈME — LA PORTABILITÉ

Posé le 29 décembre 2026, par décision de la direction du projet à la suite de l'évaluation externe du dossier de conception v1.3. ZetaOS tourne sur **toute distribution Linux** : la Couche ZetaOS (le cœur TRIADE, la session de bureau, le monde Windows confiné, la sauvegarde chiffrée côté client, le mode focus, le diagnostic de posture) s'installe au niveau de l'utilisateur, sans privilège, sans rien écrire dans l'image système. L'image système immuable (dérivée de Fedora Atomic) demeure : elle est l'**édition de référence**, jamais la condition d'usage. Toute fonctionnalité du système se conçoit d'abord pour la Couche, puis pour l'image.

## PRÉCISION DU 30 DÉCEMBRE 2026 À L'ARTICLE PREMIER — LA MESURE DES RETOMBÉES

Adoptée le 30 décembre 2026 sous l'autorité que la direction du projet délègue à l'atelier — qui peut la révoquer —, à la suite de la troisième évaluation externe ; elle s'ajoute à l'article premier sans le réécrire. Les retombées se **mesurent par leur effet chez le projet parent** — un correctif accepté et fusionné, une fonction livrée dans une sortie du parent, un défaut fermé — et non par leur nombre. Une phase sans retombée mesurable se dit et s'explique au journal ; elle ne se rachète pas par une retombée d'appointment.

## PRÉCISION DU 30 DÉCEMBRE 2026 À L'ARTICLE TROISIÈME — LA PROVENANCE

Adoptée le 30 décembre 2026 sous l'autorité que la direction du projet délègue à l'atelier — qui peut la révoquer —, à la suite de la troisième évaluation externe ; elle s'ajoute à l'article troisième sans le réécrire. L'article continue d'interdire toute désignation d'une personne et tout récit de méthode dans les livrables ; il **autorise**, dans les métadonnées techniques — en-têtes de fichiers, manifestes de construction, journaux de chaîne d'approvisionnement, fiches d'environnement du manifeste des épreuves, attestations de provenance —, la mention factuelle de la chaîne d'outils (version du compilateur, empreinte de la dépendance) nécessaire à la vérification d'une pièce.

---

## PRÉCISION DU 30 DÉCEMBRE 2026 À L'ARTICLE SECOND — LA CLEF D'IDENTITÉ

Adoptée le 30 décembre 2026 sous l'autorité que la direction du projet délègue à l'atelier — qui peut la révoquer —, à la suite de la quatrième évaluation externe ; elle s'ajoute à l'article second sans le récrire. La graine d'identité TRIADE est **partagée à seuil** (Shamir : des morceaux en des lieux distincts, deux suffisent à reconstruire, un seul ne révèle rien) et gardée **hors de tout atelier** ; sa rotation passe par une **déclaration pré-signée et ancrée** chez un tiers, qu'un tiers vérifie sans secret ; la clef secrète GPG du projet et sa phrase secrète vivent hors de l'atelier, en des lieux distincts. Un atelier ne tient jamais l'unique copie d'une clef : ce que le recyclage du premier atelier emporta ne se reproduira pas.

---

# ENGLISH VERSION

## FIRST ARTICLE — THE SPIN-OFF RULE

Everything done in the ZetaOS project — undertaking, phase, tool, script, benchmark, document — must serve to **improve, optimise and update Zeta and Triade**, the two parent projects:

- **Zeta** (the browser and its AI machinery): the shell, the session APIs, session recovery, full-screen mode, localisation — improvements developed for the system flow back to the browser, and are delivered in its home (repository and /Zeta folder);
- **Triade** (the protocol): the append-only journal, the registers, recovery — the protocol proven at the scale of an operating system is versioned from experience.

ZetaOS does not absorb its parent projects: it is their **common proving ground**. Spin-offs are recorded in the journal at every delivery, with the same fingerprint as the deliverables; they are examined at every Go/No-Go gate of the roadmap (at least one per parent project and per phase).

## SECOND ARTICLE — TRIADE AS THE MAIN FEATURE

The Triade protocol is a **main feature of ZetaOS**. The justification lies in the nature of the system: ZetaOS and Zeta are built around AI — the memory of AI sessions (conversations, contexts, engine states) is therefore a first-class citizen of the system, and TRIADE is its keeper. The protocol is not only the internal governance discipline: it becomes a **capability of the product, visible to the user** — the shell's Journal, the state registers, session recovery that survives a reboot.

## THIRD ARTICLE — NEUTRAL, FORMAL LANGUAGE

All deliverables, documents, messages and communications of the project are written in **neutral, formal, credible language**. No mention is made of internal working methods, production instructions, or the tools and agents that contributed to the elaboration, nor of any person under a non-professional designation. Documents present themselves as the project's own productions. The rule applies to every current piece of the project; sealed versions predating its adoption remain historical archives, the current version being authoritative.

## FOURTH ARTICLE — BILINGUALISM

All project documents are written **in French and in English**, both versions maintained simultaneously and checked against each other at every publication; should the versions diverge, the French version prevails. The ZetaOS interface is available in these two languages from the first published version; the system's internationalisation architecture prepares later full translations into other languages.

## FIFTH ARTICLE — AUTOMATIC VERSION ARCHIVING

The /ZetaOS Drive folder keeps only each file's **current version** in place. As soon as a new version of a file arrives there — through the consignment gateway or any other upload — the versions it supersedes move of themselves to the **`archives/`** folder: every folder there mirrors the folder of origin, every archived piece carries its archiving timestamp ahead of its name, and the `INDEX-archives.md` keeps the list (append-only). The rule knows two figures of supersession: the **same-name file** (the old one is archived) and the **versioned family** — same characters, only the `-vN(.N)` suffix differing (the lower versions are archived, the highest remains). The comparison always holds inside one and the same folder: same-named pieces in different folders (the `rapports/` runs notably) never touch one another. The `archives/` folder is the rule's destination, never its field; the `Tokens/` store stays out of the field. The consignment gateway will apply the rule to each of its uploads, and a periodic sweep will extend it to any other hand's uploads. An archived piece is neither deleted nor rewritten: **the archive is the keeper of past states, on the same title as the journal**.

## SIXTH ARTICLE — PORTABILITY

Laid down on December 29, 2026, by decision of the project leadership following the external evaluation of the v1.3 design document. ZetaOS runs on **any Linux distribution**: the ZetaOS Layer (the TRIADE core, the desktop session, the confined Windows world, the client-side encrypted backup, the focus mode, the posture diagnosis) installs at user level, without privilege, writing nothing to the system image. The immutable system image (derived from Fedora Atomic) remains: it is the **reference edition**, never the condition of use. Every feature of the system is designed for the Layer first, then for the image.

## CLARIFICATION OF DECEMBER 30, 2026 TO THE FIRST ARTICLE — MEASURING SPIN-OFFS

Adopted on December 30, 2026 under the authority the project leadership delegates to the workshop — which may revoke it —, following the third external evaluation; it is added to the first article without rewriting it. Spin-offs are **measured by their effect at the parent project** — a fix accepted and merged, a feature delivered in a parent release, a defect closed — and not by their number. A phase without a measurable spin-off says so and explains itself in the journal; it is not redeemed by a make-weight spin-off.

## CLARIFICATION OF DECEMBER 30, 2026 TO THE THIRD ARTICLE — PROVENANCE

Adopted on December 30, 2026 under the authority the project leadership delegates to the workshop — which may revoke it —, following the third external evaluation; it is added to the third article without rewriting it. The article keeps forbidding any designation of a person and any account of method in deliverables; it **allows**, in technical metadata — file headers, build manifests, supply-chain logs, the trial manifest's environment sheets, provenance attestations —, the factual mention of the toolchain (compiler version, dependency fingerprint) needed to verify a piece.

---

## CLARIFICATION OF DECEMBER 30, 2026 TO THE SECOND ARTICLE — THE IDENTITY KEY

Adopted on 30 December 2026 under the authority the project's leadership delegates to the workshop — which may revoke it —, after the fourth external evaluation; it adds to the second article without rewriting it. The TRIADE identity seed is **split at threshold** (Shamir: shares in distinct places, two suffice to rebuild, one alone reveals nothing) and kept **outside any workshop**; its rotation goes through a **pre-signed statement anchored** at a third party, which a third party verifies with no secret; the project's GPG secret key and its passphrase live outside the workshop, in distinct places. A workshop never holds the only copy of a key: what the first workshop's recycling took will not happen again.

---

## OÙ LA CHARTE VIT · WHERE THE CHARTER LIVES

- **Le dossier de conception v1.9** (sections 2.3, 2.4, 3.6, 7.1 et 9, tableau 9 des retombées mesurées par phase ; la section 2.3 dit les deux précisions adoptées le 30/12/2026 — la mesure des retombées, la provenance —, consignées ci-dessus) — la pièce qui fait foi, à `livrables/` du dossier Drive /ZetaOS et à la release GitHub `dossier-v1.9` ;
- **La présente charte** : au dossier Drive /ZetaOS (`REGLES-PERMANENTES.md`) et au dépôt `alexisfrlopez-debug/zetaos` (`docs/regles-permanentes.md`) ;
- **Le journal du projet** et **le bloc d'état** de la reprise, mis à jour à chaque geste.

*(ce que la charte ne change pas : la séparation des espaces — ZetaOS n'écrit jamais chez /Zeta ni au dossier Triade ; les retombées leur sont livrées chez eux)*

*(what the charter does not change: the separation of spaces — ZetaOS never writes in /Zeta or in the Triade folder; spin-offs are delivered to them in their homes)*
