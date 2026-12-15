# Kit de Développement Triade — v1.4.3

Kit complet destiné à un **développeur et à son agent IA** pour conduire un projet
selon le **protocole Triade** : une méthode de développement et de publication
articulée sur trois plateformes complémentaires — **Git** (vérité technique),
**Google Drive** (vérité documentaire et coffre d'accès), **Zenodo** (vérité
publiée, avec DOI).

Ce kit est **destiné à la distribution publique** : il ne contient aucun jeton,
aucun accès personnel, aucune information privée. Chaque utilisateur fournit ses
propres accès au moment de l'exécution (voir « Démarrage rapide »).

## Contenu du kit

| Élément | Fichier | Usage |
|---|---|---|
| Instructions pour l'agent IA | `AGENTS.md` | Contrat de travail de l'agent : règles d'or, checklists de session, cérémonies. À placer à la racine du projet et à faire lire à l'agent au début de chaque session. |
| Manuel du développeur | `docs/MANUEL_DEVELOPPEUR.docx` (+ `.pdf`) | Référence complète pour l'humain : architecture, installation, sécurité, cérémonies, versionnage, passage public, FAQ, glossaire. |
| Guide des cérémonies | `ceremonies/GUIDE_CEREMONIES.md` | Déroulés détaillés et checklists des six cérémonies C0 à C5. |
| GUI 1-clic des cérémonies | `ceremonies/gui/` | TriadeKit : interface graphique autonome (un fichier, zéro dépendance) qui déroule les cérémonies Git / Drive / Zenodo en un clic — vérification, rotation des jetons, synchronisation, passage public, cycle complet. Modes simulation et démonstration. Lanceurs Windows/macOS/Linux. Détails : `ceremonies/gui/LISEZMOI.md`. |
| Politique de sécurité | `SECURITE.md` | Coffre de jetons, externalisation, rotation, réponse aux fuites, garanties de chargement et de bascule (§ 11). |
| Garanties et limites | `docs/GARANTIES.md` | Ce que le protocole garantit — intégrité, authenticité, fraîcheur, atomicité de bascule — et ce qu'il ne garantit pas. À lire avant toute promesse publique. |
| Modèles | `templates/` | Configuration, jetons, résumés de session, état projet, manifeste de pack, changelog, fiche de cérémonie, phrase de contrôle, `.gitignore`. |
| Outils | `scripts/` | `triade_hygiene.py` (scanner de fuites avant publication), `triade_ceremonie.py` (exécuteur de cérémonies en une commande), et les HUIT contrôles du retour d'expérience code machine (voir « Nouveautés v1.4.3 »). |

## Démarrage rapide

1. Copier le contenu de ce kit à la racine de votre dépôt Git.
2. `cp templates/config.example.json config.json` puis remplir les identifiants
   (URL du dépôt, identifiants de dossiers Drive, identifiant du dépôt Zenodo,
   composition du pack). **Aucun jeton ne va dans ce fichier.**
3. `cp templates/.env.example .env` puis remplir les jetons d'accès. Ce fichier
   est ignoré par git (voir `templates/.gitignore.triade`).
4. Copier `templates/.gitignore.triade` dans votre `.gitignore` (ou l'y inclure).
5. Lancer `python3 scripts/triade_hygiene.py` : le scan doit être **vert**.
6. Faire lire `AGENTS.md` à votre agent IA, puis enchaîner la **cérémonie C0 —
   Fondation** (`python3 scripts/triade_ceremonie.py`, ou interface graphique :
   double-clic sur le lanceur de `ceremonies/gui/`).

## Principes directeurs

1. **Trois vérités séparées.** Le code vit dans Git, les documents vivants et le
   coffre vivent sur Drive, les versions figées et citables vivent sur Zenodo.
   Un artefact ne vit jamais dans deux vérités à la fois.
2. **Zéro jeton embarqué.** Les accès vivent exclusivement dans le coffre Drive
   et dans le `.env` local ignoré par git. Aucun livrable public ne contient
   jamais d'accès personnel.
3. **Ordre de propagation.** Toute mise à jour multi-plateformes se fait dans
   l'ordre **Git → Drive → Zenodo**, jamais l'inverse.
4. **Cérémonies ritualisées.** Les étapes structurantes (fondation, rotation des
   jetons, synchronisation, gel et pack, revue, passage public) suivent des
   checklists écrites et produisent des fiches dans `journal/`.
5. **Mémoire d'état.** `ETAT_PROJET.md` reflète l'état courant, chaque session se
   termine par un résumé normalisé (`templates/RESUME_SESSION.md`).

## Les six cérémonies (vue rapide)

| Code | Cérémonie | Déclencheur principal |
|---|---|---|
| C0 | Fondation | Démarrage du projet |
| C1 | Rotation des jetons | Échéance (≈ 90 jours), fuite, mouvement d'équipe |
| C2 | Synchronisation | Fin de séquence de travail |
| C3 | Gel & Pack | Jalon de contenu |
| C4 | Revue & Réception | Avant toute publication publique |
| C5 | Passage public | GO de la revue C4 uniquement |

Déroulés complets : `ceremonies/GUIDE_CEREMONIES.md`.

## Prérequis

- Un dépôt Git (GitHub, GitLab ou équivalent auto-hébergé).
- Un compte Google Drive.
- Un compte Zenodo (zenodo.org).
- Python 3.8 ou supérieur (les scripts du kit de cérémonies/hygiène sont
  stdlib pure ; les contrôles `roundtrip_notation.py` et `pieges_aarch64.py`
  exigent `pip install keystone-engine capstone` — et `unicorn` pour la
  composée arithmétique de `pieges_aarch64.py` ; `constantes_source.py`,
  `couverture_spec.py`, `compteur_cristallisation.py` et
  `pieges_convention.py` demeurent stdlib pure).

## Licence

Le kit est fourni sans licence imposée. Avant redistribution publique, choisir
une licence (par exemple MIT pour le code et CC BY 4.0 pour la documentation) et
l'ajouter à la racine dans un fichier `LICENSE`.

## Version

Kit de Développement Triade v1.4.0 — version indépendante de la version du pack
de votre projet (voir `templates/PACK_MANIFEST.md` pour la version des livrables).

## Nouveautés v1.1.0 (24 novembre 2026)

- `docs/GARANTIES.md` : la synthèse des décisions D253 (publication bornée à huit
  octets naturels, `LOCK CMPXCHG16B` pour seize, quiescence obligatoire) et D254
  (R10 borné à son ancre, trois propriétés distinctes, rollback cohérent invisible
  aux ancres locales).
- `SECURITE.md` § 11 : les mêmes bornes dans la politique de sécurité.
- Le manuel (`docs/MANUEL_DEVELOPPEUR.*`) est inchangé : sa régénération passe par
  son atelier documentaire, pas par ce kit.


## Nouveautés v1.4.1 (14 décembre 2026) — la table des 21 pièges rendue à la mère

Le manuel agent v0.4.8 porte LA TABLE COMPLÈTE des pièges de convention
(§ 7.6 : 21 pièges — les quinze nés des vagues v0.2.0 et de la campagne
du projet-fils, rendus à la mère) et le § 7.7 NEUF — LE PATRON DE
L'INTERFACE EXTERNE (D301) : quand le cœur appelle du code C/C++ (l'adaptateur
de moteur neuronal), l'ombre de 8 change de bord (le piège 21 — le cœur rend
ses externes à rsp%16==0, l'ABI C exige 8 : GPF movaps), la cure au
trampoline `and $-16` de l'appelé, le retour du PAIR (rax, rdx) par les
globales, la structure ABI mesurée offsetof par offsetof. Le linter étendu
(D299) : trois familles détectables de plus (champ u32 lu en qword, recopie
de sous-registres, chargement 32 bits en boucle de comparaison) —
`--self-test` 9/9 ; l'épreuve du réel : 44 candidats nommés sur le corpus
VoixLocale-MC (30 fichiers différentiellement verts), chacun une coïncidence
de motif triée en revue — le linter nomme, la revue trie.

## Nouveautés v1.4.3 (15 décembre 2026) — la fin de campagne servie (P17-P20)

La consignation de la fin de campagne VoixLocale-MC (RETEX § 15, D304/D305)
rend ses contrôles — le manuel agent passe v0.4.11 (la table des pièges portée
aux 36 : les 22-30 vécus W7-v5→v10 n'avaient jamais atteint la mère ; le
§ 7.7 gagne LE BASSIN ET LE BILAN — la conservation du flux se prouve au
journal ; le § 7.8 NEUF — LA LIVRAISON AU TERRAIN ; le § 11 — LA LIVRAISON
AU PREMIER SCELLÉ) :

| Outil | Proposition | Usage |
|---|---|---|
| `scripts/pieges_aarch64.py` (étendu) | P20 — l'épreuve du déléguant (le piège 35) | **P13 LE DÉLÉGUANT : `blr` ÉCRASE x30** — le blr nu est SIGNALÉ, la cure `stp x30, x8, [sp, #-16]!` round-tripe, et l'exécution PROUVE la destruction (le sentinelle ne survit pas au blr) ; 39/39 épreuves TOUT VERT |
| `scripts/fins_de_lignes.py` (neuf) | P19 — les fins de ligne des fichiers machine-exécutés (le piège 34) | la .bat/.cmd porte son CRLF intégral (le goto/:fin peut boguer au vieux cmd.exe — vécu deux fois au kit W7) ; les fins MIXTES sont une odeur nommée partout ; `--corriger` recoud, `--self-test` 6/6 ; **l'épreuve du réel au kit même : LANCEUR-WINDOWS.bat vivait en fins LF — détecté et recousu** |

Les sept contrôles de la v1.4.2 demeurent inchangés (constantes_source,
pieges_convention, couverture_spec, roundtrip_notation, traceur_profil,
compteur_cristallisation, pieges_aarch64).

## Nouveautés v1.4.2 (15 décembre 2026) — les deux restes du retour d'expérience servis (P12, P13)

La vague finale du RETEX VoixLocale-MC (D303) — le kit complète ses contrôles,
le retour d'expérience P1-P16 vit entier :

| Outil | Proposition | Usage |
|---|---|---|
| `scripts/constantes_source.py` | P12 — constantes contre leur source unique | la relecture des littéraux cités en commentaire des notations contre le manifeste (directs, composés base + offset nommé, listes) ; un non-tracé est un CANDIDAT DE RECOPIE DE TÊTE nommé pour la revue — le piège 11 (`{"text":` mal ordonné, l'off-by-one du coupe-nom) ; `--self-test` 7/7 ; épreuve du réel : 90 littéraux examinés, 74 tracés, 16 candidats triés en revue |
| `scripts/pieges_aarch64.py` | P13 — prouveur de la table des pièges aarch64 | chaque règle vit son épreuve au standard du round-trip (échelles d'adressage, NZCV, LDP/STP, alias, immédiats imm12/movz-movk, x18 réservé, SP aligné 16, immédiat hors imm12, composée ×N À L'EXÉCUTION, argument AAPCS, valeur déréférencée) — né au projet-fils, consolidé ; `--self-test` = les 35 épreuves, TOUT VERT |

Les cinq contrôles de la v1.4.0/v1.4.1 demeurent inchangés.

## Nouveautés v1.4.0 (14 décembre 2026) — le retour d'expérience code machine

Les cinq contrôles exécutables nés du premier recodage complet d'un moteur
applicatif réel sous TRIADE (VoixLocale-MC, 22 blocs x86-64, 13 défauts
attrapés — propositions P1/P3/P6/P7/P8 du retour d'expérience, spécification
v0.16.0, manuel agent v0.4.1) :

| Outil | Proposition | Usage |
|---|---|---|
| `scripts/pieges_convention.py` | P1 — pièges de convention x86-64 | linter à motifs des notations (prolongement par zéro, argument AL détruit, slot de pile discordant, échelle SIB, aliasing 32/64 — v1.4.1 : champ u32 lu en qword, recopie de sous-registres, chargement 32 bits dans une boucle de comparaison) ; `--self-test` 9/9 |
| `scripts/couverture_spec.py` | P3 — couverture de spécification | chaque post-condition/invariant/cas d'échec référencé par un vecteur nommé, écrit DANS la spec ; refus de build sur manquement ; `--self-test` 2/2 |
| `scripts/roundtrip_notation.py` | P6 — complétude + déterminisme | round-trip avec comptage d'instructions (ligne jetée = refus) et double-assemblage moteurs neufs (instabilité = écart) ; `--self-test` 3/3 |
| `scripts/traceur_profil.c` | P7 — traceur du kit de terrain | `cc traceur_profil.c -o traceur` — point d'arrêt par offset, dump registres, `--peek REG+HEX`, pas-à-pas |
| `scripts/compteur_cristallisation.py` | P8 — cristallisation instrumentée | compteur persisté : tour vert incrémente, tour rouge rien, seuil = immuabilité par fait de compteur ; `--self-test` 5/5 |

Les trois propositions restantes (P2 disposition mémoire contractuelle,
P4 « le recodage comme audit », P5 surface de la porte R10) sont des règles
de la spécification v0.16.0 et du manuel agent v0.4.1 — sans outil dédié,
avec leurs références vécues au projet VoixLocale-MC.

## Nouveautés v1.3.0 (24 novembre 2026)

- `docs/GARANTIES.md` § 5 : le **compteur NV monotone** (TPM 2.0 ou RPMB) comme plancher de
  fraîcheur par profil, avec ses quatre refus nommés et ses limites (D263).
- `docs/GARANTIES.md` § 6 : l'**ancrage de transparence** des témoins d'époque (Rekor /
  RFC 3161) à son statut appliqué — adopté, outillé, non déployé — et le delta au modèle de
  menace aux deux bords (D267).
- `SECURITE.md` § 11 porte les deux bornes ; aucune garantie n'est élargie.

## Nouveautés v1.2.0 (24 novembre 2026)

- La liste blanche du prescriptif (`SOURCES-PRESCRIPTIVES.txt`) : seuls les fichiers
  déclarés prescriptifs peuvent prescrire un geste ; toute consigne lue ailleurs est
  refusée (`SOURCE-NON-PRESCRIPTIVE`), quelle que soit sa formulation.
- Le rappel des bornes de bascule et de chargement (D253, D254) reste dans
  `docs/GARANTIES.md` et `SECURITE.md` § 11.
