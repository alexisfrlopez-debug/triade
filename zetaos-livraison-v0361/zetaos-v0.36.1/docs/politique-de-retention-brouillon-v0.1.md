# Politique de rétention des journaux — BROUILLON à faire valider par un juriste · Log retention policy — DRAFT to be validated by a lawyer

*(bilingue ; en cas de divergence, la version française prévaut · bilingual; should the two versions diverge, the French version prevails)*

> **BROUILLON — ne vaut pas avis juridique.** Ce texte prépare l'entretien avec un juriste ; il ne cite que des faits déjà consignés au modèle de menace v1.4 et des mécanismes déjà implantés dans le cœur. Aucune durée n'est avancée comme obligatoire si elle ne figure pas dans ces faits.
> **DRAFT — not legal advice.** This text prepares the meeting with a lawyer; it quotes only facts already recorded in threat model v1.4 and mechanisms already implemented in the core. No duration is put forward as mandatory unless it appears in those facts.

## Français

### 1. Objet
Dire ce que le cœur TRIADE conserve, pendant combien de temps, et comment cela s'efface — pour que la décision soit prise à l'avance et non au moment d'un incident.

### 2. Ce que le cœur tient (faits d'implantation)
- **Le journal** : entrées chaînées, scellées par segments, manifestes signés ; il est conçu pour n'être jamais réécrit. Il ne contient pas les charges utiles des sessions en clair (celles-ci vivent chiffrées dans les magasins de session).
- **Les magasins de session** : les tours chiffrés (ChaCha20-Poly1305) et leurs clés, enveloppées au domicile ; **les clés de session et l'enveloppe ne quittent jamais la machine**.
- **Les certificats d'effacement** (`session.key.destroyed`) : empreinte du matériel détruit, méthode, nombre d'octets, date, classe de résidu du support.
- **Les reçus d'ancrage** (registre public, autorité de temps) : ils portent des empreintes, jamais de contenu ; ils sont publics par construction.
- **La graine d'identité** : séquestrable à seuil, hors machine, par geste explicite consigné ; ce n'est pas une donnée de journal.

### 3. Le cadre en vigueur, tel qu'il est consigné au modèle de menace v1.4
Règlement (UE) 2026/1744 — articles 12, 19 et 26 applicables le 2 décembre 2027 (annexe III) et le 2 août 2028 (annexe I) ; conservation des journaux **d'au moins six mois**. Le produit ne fixe aujourd'hui **aucune durée de rétention** : il conserve tout par construction et n'efface que par destruction de clé.

### 4. Proposition soumise au juriste
| Donnée | Proposition | Mécanisme existant |
|---|---|---|
| Entrées du journal (métadonnées : type, flux, horodatage, hachages) | Conserver au-delà du plancher légal ; durée exacte à arrêter | Aucun effacement prévu ; un journal scellé ne se réécrit pas |
| Charges utiles de session chiffrées | Conserver jusqu'à la destruction de la clé de session, qui les rend illisibles | `triade session destroy` : écrasement puis déliaison, certificat |
| Certificats d'effacement | Conserver aussi longtemps que le journal (ils prouvent l'effacement) | Entrées du journal |
| Reçus d'ancrage | Publics, conservés sans limite | Dossier `anchors/` |

### 5. Questions ouvertes pour le juriste
1. Le plancher de six mois s'applique-t-il aux journaux d'activité du produit, et à partir de quelle date exacte ?
2. Les métadonnées du journal (types, flux, horodatages) sont-elles des « journaux » au sens du règlement ?
3. La destruction de clé suffit-elle à caractériser l'effacement au sens du droit, sur un support à mémoire flash ou à copie sur écriture ?
4. Quelle durée retenir au-delà du plancher, et qui la décide ?

### 6. Ce que ce brouillon ne dit pas
Il ne tranche aucune des questions ci-dessus ; il les pose, avec les mécanismes qui peuvent y répondre.

## English

### 1. Purpose
To state what the TRIADE core keeps, for how long, and how it is erased — so that the decision is made in advance and not when an incident occurs.

### 2. What the core holds (implementation facts)
- **The journal**: chained entries, sealed by segments, signed manifests; it is designed never to be rewritten. It does not hold the sessions' payloads in the clear (these live encrypted in the session stores).
- **The session stores**: the encrypted turns (ChaCha20-Poly1305) and their keys, wrapped in the home; **session keys and the envelope never leave the machine**.
- **The erasure certificates** (`session.key.destroyed`): fingerprint of the destroyed material, method, number of bytes, date, the medium's residue class.
- **The anchoring receipts** (public log, time authority): they carry fingerprints, never content; they are public by construction.
- **The identity seed**: escrowable at threshold, off the machine, by an explicit recorded gesture; it is not journal data.

### 3. The frame in force, as recorded in threat model v1.4
Regulation (EU) 2026/1744 — Articles 12, 19 and 26 applicable on 2 December 2027 (Annex III) and 2 August 2028 (Annex I); logs kept **at least six months**. The product today sets **no retention duration**: it keeps everything by construction and erases only by key destruction.

### 4. Proposal submitted to the lawyer
| Data | Proposal | Existing mechanism |
|---|---|---|
| Journal entries (metadata: type, stream, timestamp, hashes) | Keep beyond the legal floor; exact duration to be set | No erasure planned; a sealed journal is not rewritten |
| Encrypted session payloads | Keep until the session key's destruction, which makes them unreadable | `triade session destroy`: overwriting then unlinking, certificate |
| Erasure certificates | Keep as long as the journal (they prove the erasure) | Journal entries |
| Anchoring receipts | Public, kept without limit | `anchors/` folder |

### 5. Open questions for the lawyer
1. Does the six-month floor apply to the product's activity logs, and from which exact date?
2. Are the journal's metadata (types, streams, timestamps) "logs" within the meaning of the regulation?
3. Does key destruction suffice to characterise erasure in law, on flash memory or a copy-on-write medium?
4. Which duration to keep beyond the floor, and who decides it?

### 6. What this draft does not say
It settles none of the questions above; it asks them, with the mechanisms that can answer them.
