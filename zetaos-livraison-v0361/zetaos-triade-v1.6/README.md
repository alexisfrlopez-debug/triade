# ZetaOS — TRIADE v2, the reusable core · le cœur réutilisable

**EN —** TRIADE is ZetaOS's auditable-journal core: an append-only, chained, sealed and Ed25519-signed journal, with domain-separated hashes, Merkle inclusion proofs a third party verifies without holding the journal or any key, canonical JSON (an RFC 8785 subset), identity continuity, and two-tier anchoring (Rekor, an RFC 3161 time authority). This repository publishes the reusable core: the specification, the conformity suite, the Python reference and its read-only MCP server, the Rust core, and the public anchors folder (public keys and receipts only — no secret ever enters).

- **Current version:** [`ZetaOS-triade-public-v1.6/`](ZetaOS-triade-public-v1.6/) — start with [`QUICKSTART.md`](ZetaOS-triade-public-v1.6/QUICKSTART.md): a first proof verified by a third party in five minutes, then a one-byte alteration named by the verifier, then the MCP server.
- **Release:** [v1.6](https://github.com/alexisfrlopez-debug/zetaos-triade/releases/tag/v1.6) — the same bundle as one ZIP, with its `SHA256SUMS.txt`.
- **Specification:** [`triade/SPEC-v2.md`](ZetaOS-triade-public-v1.6/triade/SPEC-v2.md) · **Conformity suite:** [`conformity/`](ZetaOS-triade-public-v1.6/conformity/) — 77 checks (42 frozen, 24 adversarial, 11 identity), held by both implementations.
- **Licence:** Apache-2.0 — [`LICENSE`](LICENSE).

**FR —** TRIADE est le cœur de journal auditable de ZetaOS : un journal *append-only*, chaîné, scellé et signé Ed25519, avec hachages à domaine séparé, preuves d'inclusion de Merkle qu'un tiers vérifie sans journal ni clé, JSON canonique (un sous-ensemble de RFC 8785), continuité d'identité et ancrage à deux tiers (Rekor, une autorité de temps RFC 3161). Ce dépôt publie le cœur réutilisable : la spécification, la suite de conformité, la référence Python et son serveur MCP en lecture seule, le cœur Rust, et le dossier public des ancres (clefs publiques et reçus seuls — aucun secret n'y entre).

- **Version courante :** [`ZetaOS-triade-public-v1.6/`](ZetaOS-triade-public-v1.6/) — commencer par [`QUICKSTART.md`](ZetaOS-triade-public-v1.6/QUICKSTART.md) : une première preuve vérifiée par un tiers en cinq minutes, puis l'altération d'un octet, nommée par le vérificateur, puis le serveur MCP.
- **Sortie :** [v1.6](https://github.com/alexisfrlopez-debug/zetaos-triade/releases/tag/v1.6) — le même paquet en un seul ZIP, avec son `SHA256SUMS.txt`.
- **Spécification :** [`triade/SPEC-v2.md`](ZetaOS-triade-public-v1.6/triade/SPEC-v2.md) · **Suite de conformité :** [`conformity/`](ZetaOS-triade-public-v1.6/conformity/) — 77 contrôles (42 gelés, 24 adversariaux, 11 d'identité), tenus par les deux implantations.
- **Licence :** Apache-2.0 — [`LICENSE`](LICENSE).
