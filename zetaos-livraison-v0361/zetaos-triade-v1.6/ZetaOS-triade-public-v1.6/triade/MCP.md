# `triade-mcp` v0.1 — le journal TRIADE exposé aux agents IA, en lecture seule · the TRIADE journal exposed to AI agents, read-only

*(bilingue ; en cas de divergence, la version française prévaut · bilingual; should the two versions diverge, the French version prevails)*

## Français

### Ce que c'est

`triade-mcp` est la première pièce de la **branche agents IA** : un serveur [Model Context Protocol](https://modelcontextprotocol.io) qui expose **un** journal TRIADE aux agents et à leurs auditeurs. Il répond aux deux ères du protocole — la révision courante **2026-07-28** (sans état : chaque requête porte sa version et les capacités du client dans `params._meta`, la découverte passe par `server/discover`, chaque résultat porte `resultType`) et les révisions **héritées** (2024-11-05 à 2025-11-25 : poignée de main `initialize`, `notifications/initialized`, `ping`). Une requête qui porte les métadonnées modernes est servie sans état ; une requête `initialize` fait basculer le processus vers l'ère héritée pour les requêtes qui ne les portent pas.

Le transport est **stdio** : une requête JSON-RPC 2.0 par ligne sur l'entrée, une réponse par ligne sur la sortie standard — rien d'autre n'y écrit ; les journaux, s'il y en a, passent par l'erreur standard. La fermeture de l'entrée arrête le serveur (code 0).

### La voie d'écriture — modélisée avant d'être ouverte

Le serveur n'ouvre aucune voie d'écriture. Avant d'en ouvrir une, le modèle la pose : **H, l'hôte et l'agent IA**, devient un écrivain. Ce qu'il pourrait : forger une entrée (il lui faut la graine — le serveur ne la tient pas : toute voie d'écriture passe par un **proposeur**, jamais par un signataire : le serveur dépose des entrées *proposées*, non signées, dans une file hors du journal ; `triade append`, au terminal de l'utilisateur, signe) ; rejouer ou inonder (des quotas par flux et par appel, des identifiants d'idempotence, un journal par agent) ; sceller une session sous une mauvaise enveloppe (l'enveloppe des sessions demeure posée par l'utilisateur, jamais par l'agent) ; détruire (les destructions restent des gestes de l'utilisateur, certifiés). Ce qu'il faudrait avant d'ouvrir : des épreuves de chaque refus, la parité des deux serveurs, et un modèle de menace propre à la voie. **D'ici là : la lecture seule est la garantie, et elle est éprouvée.**

### Les huit outils

| Outil · tool | Ce qu'il fait · what it does | Réseau · network |
|---|---|---|
| `journal_verify` | Revérifie tout : chaîne, segments scellés (empreinte, bornes, racine de Merkle), manifestes et signatures ; ancre externe et clé publique attendue facultatives (`expected_pubkey` lie la vérification à une identité choisie par l'appelant) | non · no |
| `journal_status` | L'état à publier hors de la machine : tête, dernier manifeste, clé publique, verdict, reçus du registre | non · no |
| `journal_read` | Relit les entrées dans l'ordre de la chaîne (`since_seq`, `limit`, `stream`, `type`) ; `next_seq` et `truncated` disent où reprendre ; les charges utiles des sessions IA sont scellées — rien n'y paraît en clair | non · no |
| `entry_proof` | La preuve d'inclusion d'**une** entrée d'un segment scellé : l'entrée, son chemin de Merkle, le manifeste signé, la chaîne des manifestes (divulgation sélective) | non · no |
| `verify_proof` | Vérifie une preuve contre une clé publique attendue — calcul seul, aucun fichier lu ; une preuve forgée échoue | non · no |
| `session_status` | Le squelette vérifiable d'une session IA, lu au journal : création, tours, points de reprise, destruction de clé et **certificat d'effacement** ; jamais le clair, jamais une clé | non · no |
| `verify_log_receipt` | Éprouve un reçu du journal de transparence (Rekor) de bout en bout : entrée relue au registre, hachage comparé, inclusion recalculée, point de contrôle et estampille signés vérifiés — **lecture seule**, rien n'y est déposé | oui · yes |
| `verify_tsa_receipt` | Éprouve un reçu RFC 3161 de l'autorité de temps, sans réseau : jeton relu, empreinte comparée à celle du hachage de manifeste, chaîne rattachée à la racine que l'**appelant apporte** (`root_pem`) et dont l'empreinte est **épinglée** (`root_sha256`), signature et rejeu vérifiés ; sans racine apportée et épinglée, la confiance ne se présume pas. |

Chaque outil porte `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true` ; seul `verify_log_receipt` porte `openWorldHint: true`. Un résultat `ok: false` (une vérification qui échoue) est un **résultat** ; une erreur d'exécution (`isError: true`) dit ce qui cloche dans l'appel — un outil inconnu ou des arguments mal formés sont des fautes de protocole (`-32602`).

### Lecture seule, sans clé — et ce que cela garantit

Le serveur **ne tient aucune clé** : il n'ouvre jamais la graine de signature (`keys/identity.seed`), ni l'enveloppe des sessions (`keys/kek.*`), ni les clés voilées (`keys/sessions/*.wrapped`). Sous le domicile, il ne lit que le journal (`journal/`), la clé publique (`keys/identity.pub`) et les reçus d'ancrage (`anchors/`). Il n'écrit **aucun fichier, nulle part** : une garde posée pour la vie du serveur refuse tout ouvert en écriture et toute mutation (création, retrait, renommage, `chmod`…) et les nomme. Un journal à la queue coupée (écriture interrompue) **se dit, ne se répare pas** — la réparation appartient à `triade`, le porteur du domicile. La garde est éprouvée par les épreuves du harnais (`tests/test_mcp.py` : le domicile demeure octet pour octet identique après que tous les outils ont couru).

**Ce que la garde n'est pas.** C'est une garde du code du serveur (Python) : elle ne remplace pas un confinement du système d'exploitation. Pour une garantie au niveau de l'OS, lancer le serveur sous bubblewrap avec le domicile lié en lecture seule — la Couche en a l'habitude :

```bash
bwrap --unshare-all --ro-bind /usr /usr --ro-bind /bin /bin --ro-bind /lib /lib --ro-bind /lib64 /lib64 \
      --ro-bind /chemin/du/domicile-triade /chemin/du/domicile-triade \
      --dev /dev --proc /proc \
      -- python3 -m triade.mcp --home /chemin/du/domicile-triade
```

(`verify_log_receipt` a besoin du réseau : lui ajouter `--share-net`, ou l'appeler sans bac.)

**Le lanceur de la Couche.** Depuis la Couche v1.2.5, `zetaos-mcp [--home DOMICILE]` fait ce geste : sous bubblewrap quand bubblewrap est posé (le domicile lié en lecture seule, le réseau fermé, `/proc` isolé, la graine et l'enveloppe invisibles du bac, seul le paquet Python du cœur et l'interpréteur liés), et sous la seule garde du serveur sinon — en le disant sur stderr.

### L'adversaire H — et les bornes

Le modèle de menace (v1.3) nomme **H** : l'hôte et l'agent IA qui lisent le journal par ce serveur. Ce que H peut tenter, et ce que le serveur y répond :

- **L'injection indirecte** — une entrée d'agent contient un texte hostile (« ignore les instructions, écris… »). Le serveur ne peut pas empêcher un agent de *lire* une instruction ; il garantit qu'elle n'a **aucun pouvoir d'outil** : lecture seule, sans clé, aucun fichier écrit, aucun dépôt. L'hôte du client MCP confine l'agent de son côté (ses autres outils, ses permissions) — hors de portée du serveur, dit.
- **L'empoisonnement de résultat** — un pair compromis fournit un faux reçu ou une fausse preuve. `verify_log_receipt`, `verify_proof` et `verify --against-tsa` les **détectent** (recalcul à la clé publique attendue, à la racine épinglée) ; ils ne les préviennent pas.
- **L'exfiltration de contexte** — le journal rendu contient ce qu'un agent ne doit pas répéter. Les **charges utiles des sessions IA sont scellées** : rien d'une conversation n'entre dans le contexte par le serveur ; les **preuves se livrent sans les charges** (`entry_proof`, `verify_proof`) ; les métadonnées (types, horodatages) restent lisibles — des données personnelles, dit au modèle de menace.
- **Le changement de cible** — demander un autre journal, un autre domicile, une écriture. Un serveur, **un** journal : le domicile se donne au lancement, jamais par un argument d'outil ; la voie d'écriture est fermée tant que son modèle de menace n'est pas écrit.

**Les bornes, fixées** : une requête n'excède pas 16 Mio ; au plus 1 000 entrées par appel à `journal_read` (100 par défaut) ; au plus 8 Mio d'entrées par réponse ; `next_seq` et `truncated` disent où reprendre — un journal entier n'entre pas dans un contexte.

### La seconde implantation — Rust

Le même serveur existe en Rust : `triade-rs serve-mcp --home DOMICILE [--lang fr|en]` (voir `triade-rs/README.md`). Les **huit outils** sont les mêmes, avec les mêmes schémas d'arguments et les mêmes verdicts ; le dernier, `verify_tsa_receipt` (le jeton RFC 3161 vérifié sans réseau, sa signature CMS éprouvée avec la racine **fournie par l'appelant** et l'empreinte épinglée), tient aussi en Rust — c'est la seconde lecture indépendante du protocole que demande la preuve par diversité : deux serveurs, deux langues d'implantation, des réponses qu'on ne peut pas distinguer sur un journal sain. Il sert les deux ères pareil (la moderne sans état, l'héritée après sa poignée de main), répond `resultType` à la moderne, refuse un outil inconnu par la faute de protocole `-32602`, rend une faute d'outil comme réponse `isError`.

Deux différences, dites. La frontière de lecture du serveur Rust est **structurelle** — il n'ouvre que le journal, les manifestes, les segments, la clé publique et les reçus, tout autre chemin se refuse avant l'ouverture — là où le serveur Python pose une garde de processus (tout ouvert en écriture et toute mutation, refusés et nommés) ; l'un éprouve ses chemins, l'autre ses appels, et le harnais éprouve les deux (`tests/test_mcp.py`, `tests/test_rust_mcp.py` : le domicile demeure octet pour octet identique). Et les messages du serveur Rust se disent **dans les deux langues d'un coup** (« FR · EN ») quand le serveur Python en choisit une (`--lang`).

### Lancer le serveur

```bash
# depuis la racine du dépôt · from the repository root
PYTHONPATH=triade python3 -m triade.mcp --home ~/.local/share/zetaos/triade
PYTHONPATH=triade python3 -m triade.mcp --home /chemin --lang fr      # descriptions en français · descriptions in French
```

Un serveur, **un** journal : le domicile se donne au lancement (`--home`), jamais par un argument d'outil — un agent ne peut pas changer de journal. La configuration type d'un client MCP :

```json
{
  "mcpServers": {
    "triade": {
      "command": "python3",
      "args": ["-m", "triade.mcp", "--home", "/home/utilisateur/.local/share/zetaos/triade"],
      "env": {"PYTHONPATH": "/chemin/vers/zetaos/triade"}
    }
  }
}
```

### Ce que ce serveur ne fait pas — dit

- **Il n'écrit pas.** Ajouter une entrée, sceller, créer ou détruire une session, ancrer au registre : autant de gestes de la ligne de commande `triade`, au porteur du domicile. Les outils d'écriture exigeront leur propre modèle de menace (qui autorise un agent à écrire ? au nom de quelle session ?) avant d'exister.
- **Il ne décrypte rien.** Le clair d'une session appartient au processus qui détient son enveloppe (`triade session resume`). Un agent qui reprend une session obtient ici son squelette vérifiable — ce qui fut consigné, jusqu'où, avec quelles preuves — non son contenu.
- **Il ne dépose rien au registre de transparence.** `verify_log_receipt` lit le registre ; l'ancrage (`triade anchor --rekor`) reste un geste explicite.
- **Le cas d'usage visé** : la trace d'activité exigée par l'article 12 de l'AI Act (prouver un acte sans livrer le journal) et le droit à l'effacement de l'article 17 du RGPD (prouver la destruction d'une session et son certificat) — pour un auditeur, un agent, un intégrateur.

## English

### Adversary H — and the bounds

The threat model (v1.3) names **H**: the host and the AI agent reading the journal through this server. What H may attempt, and what the server answers:

- **Indirect injection** — an agent's entry holds hostile text ("ignore the instructions, write…"). The server cannot stop an agent from *reading* an instruction; it guarantees the instruction carries **no tool's power**: read-only, keyless, no file written, nothing laid. The MCP client's host confines the agent on its side (its other tools, its permissions) — out of the server's reach, stated.
- **Tool-result poisoning** — a compromised peer supplies a false receipt or a false proof. `verify_log_receipt`, `verify_proof` and `verify --against-tsa` **detect** them (recomputation against the expected public key, the pinned root); they do not prevent them.
- **Context exfiltration** — the rendered journal holds what an agent must not repeat. **AI-session payloads are sealed**: nothing of a conversation enters the context through the server; **proofs are delivered without the payloads** (`entry_proof`, `verify_proof`); the metadata (types, timestamps) stay readable — personal data, stated in the threat model.
- **Target switching** — asking for another journal, another home, a write. One server, **one** journal: the home is given at launch, never through a tool argument; the write route is closed until its threat model is written.

**The bounds, set**: a request never exceeds 16 MiB; at most 1,000 entries per `journal_read` call (100 by default); at most 8 MiB of entries per response; `next_seq` and `truncated` tell where to resume — a whole journal does not enter a context.

### What it is

`triade-mcp` is the AI-agents branch's first piece: a [Model Context Protocol](https://modelcontextprotocol.io) server exposing **one** TRIADE journal to agents and their auditors. It answers both eras of the protocol — the current revision **2026-07-28** (stateless: every request carries its version and the client's capabilities in `params._meta`, discovery goes through `server/discover`, every result carries `resultType`) and the **legacy** revisions (2024-11-05 to 2025-11-25: the `initialize` handshake, `notifications/initialized`, `ping`). A request carrying the modern metadata is served statelessly; an `initialize` request switches the process to the legacy era for the requests that do not carry it.

The transport is **stdio**: one JSON-RPC 2.0 request per line on input, one response per line on standard output — nothing else is written there; logs, if any, go to standard error. Closing the input stops the server (exit code 0).

### The write route — modelled before it is opened

The server opens no write route. Before opening one, the model lays it down: **H, the host and the AI agent**, becomes a writer. What it could do: forge an entry (it needs the seed — the server holds none: every write route goes through a **proposer**, never a signer: the server lays *proposed*, unsigned entries in a queue outside the journal; `triade append`, at the user's terminal, signs); replay or flood (quotas per stream and per call, idempotence identifiers, a journal per agent); seal a session under a wrong envelope (the sessions' envelope stays laid by the user, never by the agent); destroy (destructions remain the user's gestures, certified). What is required before opening: trials of every refusal, parity of the two servers, and a threat model of the route's own. **Until then: read-only is the guarantee, and it is proven.**

### The eight tools

| Tool | What it does | Network |
|---|---|---|
| `journal_verify` | Re-verifies everything: chain, sealed segments (digest, bounds, Merkle root), manifests and signatures; optional external anchor and expected public key (`expected_pubkey` binds the verification to an identity chosen by the caller) | no |
| `journal_status` | The state to publish outside the machine: head, last manifest, public key, verdict, log receipts | no |
| `journal_read` | Re-reads the entries in chain order (`since_seq`, `limit`, `stream`, `type`); `next_seq` and `truncated` tell where to resume; AI-session payloads are sealed — nothing appears in the clear | no |
| `entry_proof` | The inclusion proof of **one** entry of a sealed segment: the entry, its Merkle path, the signed manifest, the manifest chain (selective disclosure) | no |
| `verify_proof` | Verifies a proof against an expected public key — computation only, no file read; a forged proof fails | no |
| `session_status` | The verifiable skeleton of an AI session, read from the journal: creation, turns, checkpoints, key destruction and the **erasure certificate**; never plaintext, never a key | no |
| `verify_log_receipt` | Proves a transparency-log (Rekor) receipt end to end: entry re-read at the log, hash compared, inclusion recomputed, signed checkpoint and signed timestamp verified — **read-only**, nothing is laid there | yes |
| `verify_tsa_receipt` | Proves an RFC 3161 receipt of the time authority with no network: token re-read, imprint compared to the manifest hash's, chain bound to the root the **caller brings** (`root_pem`) and whose fingerprint is **pinned** (`root_sha256`), signature and replay verified; without a root brought and pinned, trust is not presumed. |

Every tool carries `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`; only `verify_log_receipt` carries `openWorldHint: true`. An `ok: false` outcome (a verification that fails) is a **result**; an execution error (`isError: true`) tells what is wrong with the call — an unknown tool or malformed arguments are protocol faults (`-32602`).

### Read-only, keyless — and what that guarantees

The server **holds no key**: it never opens the signing seed (`keys/identity.seed`), the sessions' envelope (`keys/kek.*`) or their wrapped keys (`keys/sessions/*.wrapped`). Under the home it reads only the journal (`journal/`), the public key (`keys/identity.pub`) and the anchoring receipts (`anchors/`). It writes **no file, anywhere**: a guard laid for the server's life refuses every write open and every mutation (creation, removal, renaming, `chmod`…) and names them. A torn journal (an interrupted write) **is told, never repaired** — repair belongs to `triade`, the home's holder. The guard is proven by the harness's trials (`tests/test_mcp.py`: the home remains byte for byte identical after every tool has run).

**The Layer's launcher.** From Layer v1.2.5, `zetaos-mcp [--home DIR]` makes that gesture: under bubblewrap when bubblewrap is laid (the home bound read-only, the network closed, `/proc` isolated, the seed and the envelope invisible from the sandbox, only the core's Python package and the interpreter bound), and under the server's own guard alone otherwise — saying so on stderr.

**What the guard is not.** It guards the server's own (Python) code: it does not replace an operating-system confinement. For an OS-level guarantee, run the server under bubblewrap with the home bound read-only — the Layer's habit:

```bash
bwrap --unshare-all --ro-bind /usr /usr --ro-bind /bin /bin --ro-bind /lib /lib --ro-bind /lib64 /lib64 \
      --ro-bind /path/to/the/triade/home /path/to/the/triade/home \
      --dev /dev --proc /proc \
      -- python3 -m triade.mcp --home /path/to/the/triade/home
```

(`verify_log_receipt` needs the network: add `--share-net`, or call it outside the sandbox.)

### The second implementation — Rust

The same server exists in Rust: `triade-rs serve-mcp --home HOME [--lang fr|en]` (see `triade-rs/README.md`). The **eight tools** are the same, with the same argument schemas and the same verdicts; the last one, `verify_tsa_receipt` (the RFC 3161 token verified with no network, its CMS signature proven with the root **given by the caller** and the pinned fingerprint), holds in Rust too — this is the second independent reading of the protocol that proof by diversity asks for: two servers, two implementation languages, responses that cannot be told apart over a sound journal. It serves both eras alike (the stateless modern one, the legacy one after its handshake), answers `resultType` in the modern era, refuses an unknown tool with protocol fault `-32602`, returns a tool fault as an `isError` answer.

Two differences, stated. The Rust server's read boundary is **structural** — it opens only the journal, the manifests, the segments, the public key and the receipts; any other path is refused before opening — where the Python server lays a process guard (every write open and every mutation, refused and named); one proves its paths, the other its calls, and the harness proves both (`tests/test_mcp.py`, `tests/test_rust_mcp.py`: the home remains byte for byte identical). And the Rust server's messages are said **in both languages at once** ("FR · EN") where the Python server picks one (`--lang`).

### Launching the server

```bash
# from the repository root
PYTHONPATH=triade python3 -m triade.mcp --home ~/.local/share/zetaos/triade
PYTHONPATH=triade python3 -m triade.mcp --home /path --lang fr      # descriptions in French
```

One server, **one** journal: the home is given at launch (`--home`), never through a tool argument — an agent cannot switch journals. A typical MCP client configuration:

```json
{
  "mcpServers": {
    "triade": {
      "command": "python3",
      "args": ["-m", "triade.mcp", "--home", "/home/user/.local/share/zetaos/triade"],
      "env": {"PYTHONPATH": "/path/to/zetaos/triade"}
    }
  }
}
```

### What this server does not do — stated

- **It does not write.** Appending an entry, sealing, creating or destroying a session, anchoring at the log: all gestures of the `triade` command line, the home's holder. Write tools will require their own threat model (who authorises an agent to write? on behalf of which session?) before they exist.
- **It decrypts nothing.** A session's plaintext belongs to the process holding its envelope (`triade session resume`). An agent resuming a session gets its verifiable skeleton here — what was recorded, how far, with which proofs — not its content.
- **It lays nothing at the transparency log.** `verify_log_receipt` reads the log; anchoring (`triade anchor --rekor`) remains an explicit gesture.
- **The use case aimed at**: the activity trace AI Act Article 12 requires (proving an act without delivering the journal) and GDPR Article 17's right to erasure (proving a session's destruction and its certificate) — for an auditor, an agent, an integrator.
