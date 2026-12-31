# ZetaOS — le cœur TRIADE réutilisable · the reusable TRIADE core (v1.6 du paquet public · of the public bundle)

*(bilingue ; en cas de divergence, la version française prévaut · bilingual; should the two versions diverge, the French version prevails)*

## Français

**Ce que ce paquet est.** Le cœur TRIADE du projet ZetaOS — un journal d'état **chaîné, scellé et signé** (format 2, gelé), ses sessions chiffrées, son serveur `triade-mcp` **en lecture seule**, sa spécification, sa suite de conformité (une suite gelée et des vecteurs adversariaux écrits indépendamment de la référence) tenue par **deux implantations** (Python, Rust), la liste de ses composants et le dossier public de ses ancres. Licence **Apache-2.0** (`LICENSE`). Aucune clef privée, aucun jeton ne s'y trouve.

**L'essayer.** Python 3.12+ ; la bibliothèque `cryptography` est facultative (voie rapide ; sans elle, la voie Python pur est choisie explicitement) ; Rust (chaîne stable récente) pour la seconde implantation.

```bash
python3 triade/tests/run.py --backend python     # le harnais du cœur, voie Python pur · the core's harness, pure-Python route
python3 conformity/run.py                         # la suite gelée et les vecteurs adversariaux · the frozen suite and the adversarial vectors
cd triade-rs && cargo test                        # la même suite tenue par Rust · the same suite held by Rust
PYTHONPATH=triade python3 -m triade init --home ~/triade-demo && PYTHONPATH=triade python3 -m triade append --home ~/triade-demo note text=bonjour && PYTHONPATH=triade python3 -m triade verify --home ~/triade-demo
```

**Le serveur `triade-mcp`.** `PYTHONPATH=triade python3 -m triade.mcp --home ~/triade-demo` sert sept outils en lecture seule (`journal_verify`, `journal_status`, `journal_read`, `entry_proof`, `verify_proof`, `session_status`, `verify_log_receipt`) ; le protocole et ses bornes sont décrits à `triade/MCP.md`.

**Éprouver les ancres du projet.** Les reçus du registre public de transparence (Sigstore Rekor) et de l'autorité de temps (RFC 3161) vivent à `docs/ancres-projet/`, avec les clefs publiques :

```bash
PYTHONPATH=triade python3 -m triade verify --against-log docs/ancres-projet/rekor-20261230-4.json --rekor https://rekor.sigstore.dev
PYTHONPATH=triade python3 -m triade verify --against-tsa docs/ancres-projet/tsa-20261230-4.json --tsa-root docs/ancres-projet/tsa/freetsa-racine-2026-12-29.pem
```

**Ce que ce paquet n'est pas.** Il n'est pas le système ZetaOS (la Couche, l'Image, le shell) ; il n'est pas une version de production ; la voie Python pur ne vérifie pas les signatures ECDSA du registre (elle les dit « non vérifiées »).

## English

**What this bundle is.** The ZetaOS project's TRIADE core — a **chained, sealed and signed** state journal (format 2, frozen), its encrypted sessions, its **read-only** `triade-mcp` server, its specification, its conformity suite (a frozen suite and adversarial vectors written independently of the reference) held by **two implementations** (Python, Rust), its component list and its public anchors folder. Licence **Apache-2.0** (`LICENSE`). No private key, no token lives here.

**Try it.** Python 3.12+; the `cryptography` library is optional (the fast route; without it, the pure-Python route is chosen explicitly); Rust (a recent stable toolchain) for the second implementation.

```bash
python3 triade/tests/run.py --backend python     # the core's harness, pure-Python route
python3 conformity/run.py                         # the frozen suite and the adversarial vectors
cd triade-rs && cargo test                        # the same suite held by Rust
PYTHONPATH=triade python3 -m triade init --home ~/triade-demo && PYTHONPATH=triade python3 -m triade append --home ~/triade-demo note text=hello && PYTHONPATH=triade python3 -m triade verify --home ~/triade-demo
```

**The `triade-mcp` server.** `PYTHONPATH=triade python3 -m triade.mcp --home ~/triade-demo` serves seven read-only tools (`journal_verify`, `journal_status`, `journal_read`, `entry_proof`, `verify_proof`, `session_status`, `verify_log_receipt`); the protocol and its bounds are described in `triade/MCP.md`.

**Prove the project's anchors.** The receipts of the public transparency log (Sigstore Rekor) and of the time authority (RFC 3161) live in `docs/ancres-projet/`, with the public keys:

```bash
PYTHONPATH=triade python3 -m triade verify --against-log docs/ancres-projet/rekor-20261230-4.json --rekor https://rekor.sigstore.dev
PYTHONPATH=triade python3 -m triade verify --against-tsa docs/ancres-projet/tsa-20261230-4.json --tsa-root docs/ancres-projet/tsa/freetsa-racine-2026-12-29.pem
```

**What this bundle is not.** It is not the ZetaOS system (the Layer, the Image, the shell); it is not a production release; the pure-Python route does not verify the log's ECDSA signatures (it says them "unverified").


## Identity continuity · Continuité d'identité

`triade identity` carries the pre-signed rotation statement (`statement`, `revoke`, `verify` — verified by a third party with no secret, receipts included) and the threshold escrow of the identity seed (`escrow`, `restore --expect-pubkey`, `status`). The project's own statement and its receipts live under `docs/ancres-projet/`. Eleven trials in `triade/tests/test_identity.py`.

`triade identity` porte la déclaration de rotation pré-signée (`statement`, `revoke`, `verify` — vérifiée par un tiers sans aucun secret, reçus compris) et le séquestre à seuil de la graine d'identité (`escrow`, `restore --expect-pubkey`, `status`). La déclaration du projet et ses reçus vivent sous `docs/ancres-projet/`. Onze épreuves dans `triade/tests/test_identity.py`.
