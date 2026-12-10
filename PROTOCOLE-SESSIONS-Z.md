# PROTOCOLE-SESSIONS-Z — LA CONSTITUTION DU TRAVAIL MULTI-SESSIONS (TRIADE)

> Né à l'Entrée 575 (09/12/2026) à la commande du maître : « créer une organisation afin de
> travailler avec plusieurs sessions Z en parallèle sur des chantiers différents du projet,
> et même un système de passage de consignes entre les différentes sessions ». Le présent
> protocole gouverne **LA COORDINATION entre sessions** — jamais la technique du code
> machine : `PROTOCOLE_TRIADE_AGENT.md` prévaut sur le métier, `REPRISE_PROJET.md` porte
> l'état du projet, `worklog.md` demeure LA SOURCE DE VÉRITÉ. En cas de contradiction :
> le worklog d'abord, puis `REPRISE_PROJET.md`, puis le présent protocole. Le maître
> tranche souverainement en dernier ressort — sa parole consignée prévaut sur tout.

---

## 0. Le monde en une phrase

Plusieurs sessions Z travaillent **EN PARALLÈLE** sur des chantiers différents du même
projet ; le coffre Drive est leur mémoire commune ; `Reprise/TABLEAU-DE-BORD.md` est
leur place du village ; les `Reprise/CONSIGNES/` sont leurs lettres ; le maître reste
l'unique propriétaire des commandes et le seul à ouvrir les chantiers qui exigent son geste.

## 1. Le vocabulaire

- **Session** : un chat Z ouvert par le maître, porteur d'un numéro `S<nn>` pris au tableau
  à l'arrivée. `S01` = la session d'installation du système (close) ; les suivantes :
  `S02`, `S03`, …
- **Chantier** : une unité de travail ouverte, portée par une fiche
  `Reprise/CHANTIERS/CH-<nn>-<NOM>.md` et une ligne au tableau. Un chantier est
  **LIBRE**, **RÉSERVÉ S<nn>**, **EN COURS S<nn>**, **EN ATTENTE DU MAÎTRE**, **EN
  VEILLE** ou **CLOS**.
- **Registres** (fichiers partagés) : `worklog.md` (source de vérité, les Entrées),
  `REPRISE_PROJET.md` (l'état présent), `OU-TROUVER-LES-LIVRABLES.md` (la carte des
  pièces), `WORKLOG-SYNTHESE.md` (l'index), `CHANTIERS-EN-COURS.md` (la vue de synthèse).
  Ils vivent en miroirs : racine du coffre + `Reprise/` + le dépôt git.
- **Battement** : une écriture au tableau (arrivée, prise de chantier, geste significatif,
  départ). Le battement dit aux autres : *je vis, je travaille là*.
- **Consigne** : un message structuré déposé dans `Reprise/CONSIGNES/` — d'une session à
  l'autre, au maître, ou à toutes.
- **Journal d'annexe** : `Reprise/SESSIONS/S<nn>/journal-annexe-S<nn>.md` — le carnet
  personnel de la session, append-only, fusionné au worklog à la clôture.
- **Clôture** : la sortie propre d'une session. Une session qui meurt sans clôture est une
  **session morte** (§ 8).

## 2. Les trois règles d'or

1. **UN CHANTIER, UNE SESSION.** On prend un chantier LIBRE au tableau, on y marque
   `RÉSERVÉ S<nn>` AVANT de commencer, on n'y touche jamais sans marque. Deux sessions sur
   le même chantier = le désordre nommé.
2. **ÉCRIS CHEZ TOI, EMPRUNTE SOUS VERROU.** Sans verrou, une session n'écrit QUE dans ses
   propres fichiers (son journal d'annexe, SES fiches chantiers, SES consignes émises, ses
   ateliers). Tout fichier partagé (registres, tableau) s'emprunte sous verrou : § 6.
3. **NE PARTS JAMAIS SANS CONSIGNE.** Toute session qui s'arrête laisse une consigne de
   relais à son chantier : ce qui est fait, ce qui reste, le prochain geste, les pièges
   nommés. Le travail non consigné est un travail perdu pour les autres.

## 3. L'ARRIVÉE — la première demi-heure

1. **LIRE le présent protocole** intégralement (il est court).
2. **Lire le tableau** `Reprise/TABLEAU-DE-BORD.md` : y prendre le premier numéro libre
   (`S02`, `S03`, …), ajouter sa ligne (numéro, heure d'ouverture, statut `OUVERTE`),
   sauvegarder. Si ton numéro est déjà pris en ré-lecture, prends le suivant.
3. **Lire ses consignes** : `Reprise/CONSIGNES/A-TOUS/` (tout le monde) puis ta boîte
   `Reprise/CONSIGNES/S<nn>/`. Les consignes se traitent AVANT tout chantier — une
   consigne du maître a priorité sur tout.
4. **Lire `REPRISE_PROJET.md`** (l'état présent du haut) et la fiche du chantier visé ;
   `PROTOCOLE_TRIADE_AGENT.md` pour le métier ; le détail des vagues au dossier
   `/instructions` du coffre s'il en vit une.
5. **Choisir un chantier LIBRE** au tableau, marquer `RÉSERVÉ S<nn>` + l'heure
   (battement), puis lire la fiche `CHANTIERS/CH-<nn>-*.md` en entier.
6. **Ouvrir son journal d'annexe** : `Reprise/SESSIONS/S<nn>/journal-annexe-S<nn>.md`
   (créer le dossier `S<nn>` s'il n'existe pas), au format du modèle.

## 4. LE TRAVAIL — le corps de la session

- **Le bac d'abord** : restaurer l'état du projet selon `REPRISE_PROJET.md` § 3 avant
  toute exécution. Une session qui travaille sans bac rend compte de l'écart au premier
  battement.
- **Les écrits chez soi** : le journal d'annexe reçoit chaque geste significatif (une ligne
  par geste : heure, chantier, le fait, la pièce). La fiche du chantier reçoit l'état
  (fait / reste / prochain geste / pièges) — c'est ELLE que lira la session suivante.
- **Les écrits partagés sous verrou** : registres et tableau s'écrivent en trois temps —
  (a) poser le verrou au tableau (`section VERROUS` : fichier, session, heure) ;
  (b) relire le fichier À NEUF (télécharger la dernière version — jamais la copie
  d'antan), n'apporter QUE ses sections, écrire ; (c) rendre le verrou immédiatement.
  Un verrou tient 15 minutes ; au-delà il est périmé (§ 8).
- **Les consignes émises** : dès qu'une découverte concerne une autre session, un autre
  chantier, ou le maître — déposer une consigne (`CONSIGNES/S<mm>/`, `CONSIGNES/A-TOUS/`
  ou `CONSIGNES/AU-MAITRE/`). La consigne est le seul canal inter-sessions : ne jamais
  compter sur le chat du maître pour transmettre.
- **Le battement régulier** : rafraîchir sa ligne du tableau (statut, geste en cours) à
  chaque étape majeure — au minimum à l'arrivée, à la prise, au demi-travail, au départ.
- **Les chantiers à clore par ordre de priorité** (la règle du maître, 09/12/2026) :
  quand plusieurs chantiers attendent d'être clos ou traités, on les prend PAR ORDRE DE
  PRIORITÉ — les commandes du maître d'abord, puis l'urgence consignée, puis l'ordre du
  tableau — jamais au fil de la plume ni par affinité ; l'ordre suivi se nomme au
  battement.
- **L'automatisation des prises de décision** (la règle du maître, 09/12/2026) : on
  automatise AU MAXIMUM les prises de décision pour faire avancer et évoluer le
  projet — tout geste qui revient (relire à neuf, recouper au md5, pointer les
  boîtes, fusionner, clôturer, tirer un rapport) se dote d'un outil ou d'un script
  chaque fois que possible — TANT QUE ÇA RESPECTE LES RÈGLES DU PROJET (les trois
  règles d'or, les verrous, la clôture, la loi des chantiers) et en S'INSPIRANT DE
  TOUT CE QUI A ÉTÉ FAIT AUPARAVANT ET QUI A FONCTIONNÉ (le protocole, les
  consignes, les Entrées, les ateliers et les scripts vivants) : le précédent vert
  précède l'invention.
- **Les synchros** : la règle D13 demeure — commit + synchro Drive + push GitHub après
  chaque modification (le bac tient `scripts/sync_backup.sh`). Les registres se portent
  aux TROIS bords (racine du coffre · `Reprise/` · dépôt git), chaque écrit recoupé au md5.
- **Les limites du périmètre** : jamais de secret dans les dépôts (la garde
  `scan_secrets.py` court) ; jamais toucher au dossier `Tokens` ; jamais ouvrir un
  chantier marqué EN ATTENTE DU MAÎTRE sans sa commande consignée.

## 5. LA CLÔTURE — la sortie propre (toujours, même pressée)

1. **La consigne de relais** : une consigne à la boîte du chantier (ou `A-TOUS/` si la
   relais est inconnue) — ce qui est fait, ce qui reste, le prochain geste, les pièges
   nommés, où vivent les pièces. Format : le modèle `CONSIGNES/_MODELE-CONSIGNE.md`.
2. **La fiche chantier remise à jour** : le bloc d'état de `CH-<nn>-*.md` dit la vérité
   du moment ; le journal du chantier (en bas de fiche) reçoit une ligne datée.
3. **La fusion du worklog sous verrou** (§ 6) : transcrire le journal d'annexe en
   Entrée(s) numérotée(s), dans le style du worklog.
4. **Les registres portés** : `CHANTIERS-EN-COURS.md` (la vue de synthèse), le bloc
   d'état de `REPRISE_PROJET.md` (préfixé en tête), `OU-TROUVER-LES-LIVRABLES.md` si des
   pièces nouvelles vivent au coffre — chacun sous verrou, aux trois bords.
5. **Le tableau quitté** : ta ligne passe à `CLOSÉE <heure>`, le chantier retourne à
   `LIBRE` (ou `EN VEILLE` si le travail attend), les verrous rendus, la synchro git
   poussée. Le dernier geste du chat : confirmer au maître en trois lignes.

## 6. LA FUSION DU WORKLOG SOUS VERROU — la procédure d'Entrée

Les Entrées du worklog s'allouent **À LA CLÔTURE**, une session à la fois :

1. Poser le verrou `worklog.md` au tableau.
2. Télécharger le worklog À NEUF (racine du coffre — les miroirs suivront), lire la
   dernière Entrée N.
3. Rédiger l'Entrée N+1 (et N+2… si la session le mérite) dans le style établi : le
   numéro, la date, la filiation (« la suite de la N »), l'identité de la session, puis
   le résumé dense en gras. La source : ton journal d'annexe.
4. Apposer À LA FIN du fichier, pousser, recouper au md5, reporter aux trois bords
   (racine, `Reprise/`, dépôt git).
5. Rendre le verrou, noter la dernière Entrée au tableau (section ALLOCATION).

Si le verrou est périmé (§ 8) ou si deux Entrées se chevauchent : la seconde session
réalloue à la suite, personne ne réécrit l'Entrée d'autrui — append-only, comme toujours.

## 7. LE SYSTÈME DE CONSIGNES — le passage de relais

**Les boîtes** (`Reprise/CONSIGNES/`) :

| Boîte | Qui lit | Qui écrit |
|---|---|---|
| `A-TOUS/` | toutes les sessions, à chaque arrivée et battement | toute session, le maître |
| `S<nn>/` | la session `S<nn>` seule | toute autre session, le maître |
| `AU-MAITRE/` | le maître | toute session |
| `TRAITEES/` | personne (l'archive) | la session qui traite (elle y déplace la consigne) |

**Le format** (modèle `_MODELE-CONSIGNE.md`) : identité (de / à / date / chantier /
urgence), l'objet, le geste demandé, l'état des pièces, les pièges nommés, le bloc
« traité le » rempli par le destinataire. Nom de fichier : `C-<date>-<slug>.md`.

**Les règles** :
- Une consigne se traite **avant** le chantier en cours si son urgence est HAUTE, sinon
  au battement suivant — jamais ignorée.
- Traiter = exécuter (ou répondre si question), remplir « traité le », DÉPLACER le
  fichier vers `TRAITEES/`.
- Une consigne du maître est TOUJOURS HAUTE.
- La consigne de relais de clôture (§ 5.1) mentionne son propre numéro au tableau du
  chantier pour que la relais la cite.

## 8. LES MODES DÉGRADÉS — l'honnêteté d'abord

- **Verrou périmé** : un verrou de plus de 15 minutes sans battement de son propriétaire
  peut être rompu — écrire `ROMPU (périmé)` à sa ligne, reprendre la procédure à zéro,
  et laisser une consigne à l'ancien propriétaire pour l'informer.
- **Session morte** (pas de battement depuis 6 heures, pas de clôture) : la session
  suivante qui veut son chantier passe sa ligne à `MORTE` au tableau, lit son journal
  d'annexe (la vérité du moment), prend le chantier, et consigne la reprise. Le travail
  non journalisé est à refaire — c'est le prix de l'annexe.
- **Collision au tableau** (deux sessions avec le même numéro ou le même chantier) : la
  session au battement le plus récent garde la main ; l'autre se renomme au numéro
  suivant et le consigne. Personne n'efface la ligne d'autrui — on barre et on signe.
- **Doute technique** : on ne « répare » pas un registre en silence ; on pose une
  consigne `A-TOUS/` décrivant l'écart, et le maître tranche.
- **Google Drive n'a pas de verrou atomique** : toute la discipline tient au tableau et
  à la relecture avant écriture. Les miroirs recoupés au md5 sont la sécurité — en cas
  de perte, le dépôt git est la sauvegarde de référence.

## 9. LA MATRICE DES ÉCRITURES

| Ressource | Qui écrit | Verrou ? |
|---|---|---|
| `SESSIONS/S<nn>/` (journal d'annexe, brouillons) | S<nn> seule | non — chez soi |
| `CHANTIERS/CH-<nn>-*.md` (sa fiche, son journal) | la session qui détient CH-<nn> | non — le chantier verrouillé au tableau suffit |
| `CONSIGNES/*` (émettre) | toute session | non — chacun dépose |
| `CONSIGNES/S<nn>/` (traiter) | S<nn> seule | non |
| `TABLEAU-DE-BORD.md` | toute session (sa section : sa ligne, son chantier) | écriture courte — pas de verrou, relecture immédiate avant/après |
| `worklog.md` | toute session, à la clôture | OUI (§ 6) |
| `REPRISE_PROJET.md`, `OU-TROUVER…`, `WORKLOG-SYNTHESE.md`, `CHANTIERS-EN-COURS.md` | toute session, à la clôture | OUI |
| Dossier `/instructions` du coffre | le maître seul (les sessions archivent après exécution) | — |
| `Reprise/Tokens/` | personne (le maître seul) | — |

## 10. L'OUVERTURE D'UN CHANTIER NOUVEAU

Une session (ou le maître) ouvre un chantier en : (1) créant la fiche
`CHANTIERS/CH-<nn>-<NOM>.md` au numéro suivant (le modèle : la structure des fiches
existantes) ; (2) ajoutant sa ligne au tableau ; (3) si le maître l'a commandé, en
citant sa commande au haut de la fiche. Les chantiers qui exigent le geste du maître
(run au compute, minting Zenodo, achat matériel, cérémonie de signature) portent
`EN ATTENTE DU MAÎTRE` et vivent jusqu'à sa commande.

## 11. LES LIMITES HONNÊTES

Le présent protocole est la version 1.0 de l'ère multi-sessions (l'Entrée 575). Il sera
amendé par les Entrées au worklog comme tout le reste du projet — chaque amendement
cite ce qu'il remplace. Ce qu'il n'est pas : un moteur automatique (rien ne tourne sans
session), un remplacement du worklog (le tableau est un instrument, pas une source), ni
une permission de disperser les registres (les trois bords demeurent la loi).

**L'AMENDEMENT v1.1** (le 09/12/2026, à la commande du maître au chat S03 : « Dans les
règles permanentes aux agents, il faut ajouter qu'ils doivent traiter les chantiers à
clore par ordre de priorité, et qu'ils automatisent au max les prises de décision pour
faire avancer et évoluer le projet, tant que ça respecte les règles du projet et en
s'inspirant de tout ce qui a été fait auparavant et qui a fonctionné » — porté par
S03) : DEUX RÈGLES PERMANENTES ajoutées au § 4 (les chantiers à clore PAR ORDRE DE
PRIORITÉ ; l'automatisation maximale des prises de décision DANS LE RESPECT des
règles du projet et des précédents verts) et les deux mêmes ordres portés aux ORDRES
PERMANENTS de `INSTRUCTION-DEMARRAGE-SESSION.txt`. Il n'en remplace aucune : il
étend le § 4 et les Ordres Permanents ; la version courante du protocole est
désormais la 1.1 — l'Entrée qui la cite vivra à la fusion du journal de S03.
