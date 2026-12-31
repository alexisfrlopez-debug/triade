# Modèle de menace — la voie d'écriture du serveur MCP (FERMÉE)
# Threat model — the MCP server's write route (CLOSED)

**Statut · Status : fermée.** Le serveur `triade-mcp` expose le journal en lecture seule et sans clé. Aucun
outil d'écriture n'existe, dans aucune des deux implantations. La présente pièce décrit ce que l'ouverture
exigerait ; elle n'ouvre rien. L'ouverture fera l'objet d'une décision ultérieure, consignée au journal du
projet.
**Status: closed.** The `triade-mcp` server exposes the journal read-only and keyless. No write tool exists,
in either implementation. This piece describes what opening it would require; it opens nothing. The opening
will be the object of a later decision, recorded in the project's log.

## 1. Ce que la voie fermerait · What the route would carry

Un outil d'écriture permettrait à un agent d'ajouter une entrée au journal (un acte), de sceller un segment,
de créer, reprendre ou détruire une session. Chacun de ces gestes porte une signature : la graine d'identité
signe les manifestes, une clé de session chiffre ses tours. Aucun de ces gestes ne se fait aujourd'hui
hors de la ligne de commande `triade`, au porteur du domicile.

A write tool would let an agent append an entry to the journal (an act), seal a segment, create, resume or
destroy a session. Each of these gestures carries a signature: the identity seed signs the manifests, a
session key encrypts its turns. None of these gestures is made today outside the `triade` command line, by
the home's holder.

## 2. Les biens protégés · The protected assets

- **La graine d'identité** : qui la tient signe au nom du domicile. Elle ne quitte jamais le magasin de clés.
- **L'enveloppe et les clés de session** : qui les tient lit le clair des tours.
- **L'intégrité du journal** : la chaîne, les scellés, la chaîne des manifestes.
- **La disponibilité du domicile** : un journal submergé d'entrées ne se relit plus.

- **The identity seed**: whoever holds it signs in the home's name. It never leaves the key store.
- **The envelope and the session keys**: whoever holds them reads the turns in the clear.
- **The journal's integrity**: the chain, the seals, the manifest chain.
- **The home's availability**: a journal flooded with entries can no longer be read.

## 3. Les abus modélisés · The modelled abuses

| # | Abus · Abuse | Effet recherché · Sought effect |
|---|---|---|
| A1 | **Entrée forgée** · Forged entry | Faire tenir au journal un acte qui n'eut pas lieu · Have the journal hold an act that did not occur |
| A2 | **Rejeu** · Replay | Redéposer un appel légitime capté, pour le doubler · Re-lay a captured legitimate call, to double it |
| A3 | **Inondation** · Flood | Submerger le journal ou le disque d'entrées vides · Flood the journal or the disk with empty entries |
| A4 | **Enveloppe fausse** · Wrong envelope | Faire signer un manifeste d'autres entrées que celles lues · Have a manifest sign other entries than those read |
| A5 | **Destruction** · Destruction | Détruire une clé de session pour effacer une trace, ou effacer un certificat d'effacement · Destroy a session key to erase a trace, or erase an erasure certificate |
| A6 | **Agent injecté** · Prompt-injected agent | Détourner un agent légitime par un texte hostile lu dans une entrée · Divert a legitimate agent through hostile text read in an entry |

## 4. Les contrôles exigés avant toute ouverture · The controls required before any opening

- **Clés par agent** · Per-agent keys : un agent ne reçoit jamais la graine. Il tient une clé de proposition,
  propre à son identifiant, révocable seule ; la signature des manifestes demeure au porteur.
- **Séparation des pouvoirs** · Separation of powers : un agent **propose**, il ne **signe** pas. La proposition
  entre une file ; le porteur (ou un signataire distinct, sur la même machine, hors du bac de l'agent) la
  contresigne. Aucun processus ne tient à la fois la proposition et la signature.
- **Validation de schéma** · Schema validation : chaque proposition est validée contre un schéma versionné et
  canonique avant d'entrer dans la file ; une proposition malformée est refusée, nommée, jamais réparée.
- **Quotas** · Quotas : par agent, par session, par unité de temps — nombre d'entrées, octets, taille d'une
  charge utile (≤ 4 Mio, la borne du format). Un quota dépassé se refuse, se nomme, se consigne.
- **Journalisation des appels** · Logging of calls : chaque appel — accepté, refusé, quota dépassé — entre au
  journal comme un acte, avec l'identifiant de l'agent et le motif ; le refus est une trace, pas un silence.
- **Rejeu** · Replay : chaque proposition porte un aléa et un numéro de séquence ; un aléa vu est refusé.
- **Aucune clé dans le bac de l'agent** · No key in the agent's sandbox : la graine et l'enveloppe restent
  invisibles du bac, comme aujourd'hui pour la lecture.

- **Per-agent keys**: an agent never receives the seed. It holds a proposal key, specific to its identifier,
  revocable alone; the signing of manifests remains the holder's.
- **Separation of powers**: an agent **proposes**, it does not **sign**. The proposal enters a queue; the
  holder (or a distinct signer, on the same machine, outside the agent's sandbox) countersigns it. No process
  holds both the proposal and the signature.
- **Schema validation**: each proposal is validated against a versioned, canonical schema before entering the
  queue; a malformed proposal is refused, named, never repaired.
- **Quotas**: per agent, per session, per unit of time — number of entries, bytes, payload size (≤ 4 MiB, the
  format's bound). An exceeded quota is refused, named, recorded.
- **Logging of calls**: each call — accepted, refused, quota exceeded — enters the journal as an act, with the
  agent's identifier and the reason; a refusal is a trace, never a silence.
- **Replay**: each proposal carries a nonce and a sequence number; a seen nonce is refused.
- **No key in the agent's sandbox**: the seed and the envelope stay invisible from the sandbox, as today for
  reading.

## 5. Les contrôles contre chaque abus, et leur résidu · The controls against each abuse, and their residue

| # | Contrôles · Controls | Résidu · Residue |
|---|---|---|
| A1 | Séparation des pouvoirs ; validation de schéma · Separation of powers; schema validation | Un porteur distrait peut contresigner une proposition fausse · A careless holder may countersign a false proposal |
| A2 | Aléa, numéro de séquence, journalisation · Nonce, sequence number, logging | Un rejeu entre deux domiciles distincts n'est pas vu ici · A replay across two distinct homes is not seen here |
| A3 | Quotas ; journalisation des refus · Quotas; logging of refusals | Les refus eux-mêmes occupent le journal : la borne du journal croît avec l'attaque · Refusals themselves occupy the journal: the journal's bound grows with the attack |
| A4 | Le manifeste signé est calculé par le signataire, jamais par l'agent · The signed manifest is computed by the signer, never by the agent | Un signataire compromis ment — l'ancre externe seule le dit · A compromised signer lies — only the external anchor says so |
| A5 | La destruction exige le geste du porteur ; son certificat entre au journal et ne s'efface pas · Destruction requires the holder's gesture; its certificate enters the journal and is not erased | Un journal réécrit entièrement échappe à cette pièce — c'est l'objet des ancres · A wholly rewritten journal escapes this piece — that is the anchors' object |
| A6 | Le texte d'une entrée n'est jamais une capacité : aucun outil n'est accordé sur sa parole · An entry's text is never a capability: no tool is granted on its word | L'agent injecté peut encore **proposer** ; la séparation des pouvoirs borne l'effet à un refus consigné · The injected agent may still **propose**; the separation of powers bounds the effect to a recorded refusal |

## 6. La décision actuelle · The current decision

La voie d'écriture **demeure fermée**. Aucun des contrôles de la section 4 n'est implémenté dans le serveur ;
aucun outil d'écriture n'y figure ; le compte des outils reste celui de la pièce `MCP.md`. Toute ouverture
suppose : le présent modèle relu et accepté, les contrôles implémentés et éprouvés, une entrée au journal du
projet datée, et une révision de la présente pièce.

The write route **stays closed**. None of section 4's controls is implemented in the server; no write tool
appears there; the tool count remains that of the `MCP.md` piece. Any opening supposes: this model re-read and
accepted, the controls implemented and proven, a dated entry in the project's log, and a revision of this piece.
