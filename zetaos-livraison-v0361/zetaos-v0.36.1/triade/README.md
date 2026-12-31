# TRIADE v2 — le cœur · the core

Le journal d'état chaîné, scellé et signé ; les sessions IA à effacement par destruction de clé ; la reprise vérifiable ; l'export chiffré côté client ; l'ancrage chez un journal de transparence public. **Format 2** (séparation de domaine des hachages, JSON canonique RFC 8785, arbre de Merkle et preuve d'inclusion, titres de session scellés, certificat d'effacement). Python 3.8+ ; voie rapide par la bibliothèque `cryptography`, voie Python pur choisie par `--backend python` (aucune variable d'environnement ne choisit la voie ; la voie pure n'est pas constante en temps et `triade doctor` le dit). La spécification : `SPEC-v2.md`.

The chained, sealed and signed state journal; AI sessions erased by key destruction; the verifiable resume; the client-side encrypted export; anchoring at a public transparency log. **Format 2** (hash domain separation, canonical JSON RFC 8785, Merkle tree and inclusion proof, sealed session titles, erasure certificate). Python 3.8+; a fast route through the `cryptography` library, a pure-Python route chosen by `--backend python` (no environment variable chooses the route; the pure route is not constant-time and `triade doctor` says so).

```bash
python3 -m triade init                       # crée le domicile, la clé de signature, l'enveloppe · creates the home, the signing key, the envelope
python3 -m triade append system.gesture name=install --json '{"outil":"couche"}'
python3 -m triade session create s1 --title "démo"
python3 -m triade session turn s1 --role user --text "Bonjour"
python3 -m triade session checkpoint s1 --state '{"model":"m","ctx":2}'
python3 -m triade session resume s1          # état, tours, tête, verdict · state, turns, head, verdict
python3 -m triade session destroy s1         # clé détruite : contenu illisible, chaîne intacte, certificat d'effacement · key destroyed: content unreadable, chain intact, erasure certificate
python3 -m triade seal && python3 -m triade verify
python3 -m triade proof 7 --out preuve.json   # preuve d'inclusion d'une entrée · inclusion proof of one entry
python3 -m triade verify-proof preuve.json --pubkey cle.pub
python3 -m triade anchor --rekor             # soumet la tête au journal de transparence (geste explicite) · submits the head to the transparency log (explicit gesture)
python3 -m triade verify --against-log recu.json   # éprouve le reçu · verifies the receipt
python3 -m triade export --out sauvegarde.triade --encrypt   # jamais de clé dans l'export · never a key in the export
python3 -m triade doctor
```

```bash
python3 tests/run.py                         # 194 épreuves · 194 trials (--json : compte rendu structuré · structured report)
python3 tests/run.py --backend python        # 175 épreuves · 175 trials (la voie pure · the pure route)
python3 ../conformity/run.py                # la suite gelée du format 2 · format 2's frozen suite
```

**Le serveur `triade-mcp`** (branche agents IA — `MCP.md`) expose **un** journal aux agents IA et à leurs auditeurs sur stdio, dans les deux ères du Model Context Protocol (2026-07-28 sans état, et les révisions héritées à poignée de main) : vérifier, relire, prouver une entrée seule, dire l'état vérifiable d'une session et son certificat d'effacement, éprouver un reçu du registre. **Lecture seule, sans clé** : il n'ouvre jamais la graine de signature ni l'enveloppe des sessions, n'écrit aucun fichier, ne dépose rien au registre ; un journal à la queue coupée se dit, ne se répare pas.

**The `triade-mcp` server** (AI-agents branch — `MCP.md`) exposes **one** journal to AI agents and their auditors over stdio, in both eras of the Model Context Protocol (the stateless 2026-07-28, and the legacy handshake revisions): verify, re-read, prove one entry alone, tell a session's verifiable state and its erasure certificate, prove a log receipt. **Read-only, keyless**: it never opens the signing seed nor the sessions' envelope, writes no file, lays nothing at the log; a torn journal is told, never repaired.

```bash
PYTHONPATH=triade python3 -m triade.mcp --home ~/.local/share/zetaos/triade   # un serveur, un journal · one server, one journal
```

Les comptes naissent des harnais et sont consignés au manifeste (`docs/manifeste-epreuves.json`, avec sa fiche d'environnement). Le domicile par défaut : `$TRIADE_HOME`, sinon `~/.local/share/zetaos/triade`. Les messages sont en français et en anglais (`--lang`, `TRIADE_LANG`, ou la langue du système) ; aucune clé, aucune phrase secrète ne s'affiche.

The counts are born from the harnesses and recorded in the manifest (`docs/manifeste-epreuves.json`, with its environment sheet). The default home: `$TRIADE_HOME`, else `~/.local/share/zetaos/triade`. Messages come in French and English; no key, no passphrase is ever displayed.
