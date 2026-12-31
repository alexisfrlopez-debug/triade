# `triade-rs` — le cœur TRIADE au format 2, en Rust · the TRIADE core at format 2, in Rust

*(bilingue ; en cas de divergence, la version française prévaut · bilingual; should the two versions diverge, the French version prevails)*

## Français

### Ce que c'est

L'**implantation Rust du cœur TRIADE** — celle de la branche agents IA, décidée le 30/12/2026. Elle est **la seconde lecture indépendante de la spécification du format 2** : la preuve par diversité que demandait l'évaluation externe. Elle **tient la suite de conformité** — 42 contrôles gelés, 24 contrôles adversariaux, 11 contrôles d'identité : 77 contrôles au total, octet pour octet, aucun refus manquant — et **vérifie les journaux écrits par l'implantation Python** avec un verdict identique. Les bibliothèques cryptographiques se veulent constantes en temps (`ed25519-dalek`, `chacha20poly1305`, `sha2`, `hkdf`) : la voie Rust tient la constante en temps que la voie Python pure avoue ne pas tenir — et le banc de mesures (`bench`) **l'éprouve par des mesures, à la médiane**, en jugeant paires qui doivent coûter pareil (vérifier un scellé juste et un scellé faux ; déchiffrer un texte intact et un texte altéré), borne dite : 3,0. La mesure n'est pas une preuve ; elle est dite pour ce qu'elle est.

**Messages en français et en anglais.** Chaque message du binaire — erreurs comprises — se dit dans les deux langues, séparées par « · », la française première.

**Lecture seule, sans clé — sauf le geste du porteur et la voie d'écriture.** Les commandes de vérification (`verify`, `proof`, `verify-proof`, `serve-mcp`, `verify-receipt`, `conformity`, `bench`) ne lisent jamais la graine de signature (`keys/identity.seed`), ni l'enveloppe des sessions, ni leurs clés voilées ; elles n'écrivent aucun fichier dans le domicile. La commande `anchor` est l'exception dite : **le geste du porteur** — elle lit la graine (32 octets), soumet le dernier manifeste signé au registre de transparence, épingle la clef publique du registre (`anchors/rekor.pem`) et pose le reçu (`anchors/rekor/seg-NNNNNNNN.json`). Sans elle, rien ne s'écrit.

### Ce que la chaîne fait — et ne fait pas

| Fait · done | Ne fait pas · does not |
|---|---|
| La suite gelée : Ed25519 (RFC 8032 §7.1), ChaCha20-Poly1305 (RFC 8439 §2.8.2), HKDF-SHA-256 (RFC 5869), JSON canonique (RFC 8785) et ses trois refus, hachages à domaine séparé, arbre de Merkle et preuves, chaînage des entrées et des manifestes | **Écrire au journal** (ajouter, sceller, créer ou détruire une session) — la voie d'écriture reste Python |
| `verify` : tout le journal — chaîne, segments scellés (empreinte, bornes, racine de Merkle, mode non inscriptible), chaîne des manifestes et signatures Ed25519, marqueur de format ; un journal de format 1 se refuse, nommé | **Déchiffrer** les sessions (l'enveloppe n'est jamais lue) |
| `proof` / `verify-proof` : la preuve d'inclusion d'une entrée seule, vérifiée contre une clé publique attendue — identique à celle que produit Python | |
| `verify-receipt --receipt REÇU` : le reçu d'ancrage vérifié **hors ligne** par ses propres preuves — corps du *hashedrekord* (condensé SHA-512 du hachage de manifeste), preuve d'inclusion (RFC 6962/9162), point de contrôle du registre signé ECDSA P-256-SHA256 (`p256`, toujours), et l'horodatage signé (SET) ; `--rekor URL` refait la lecture en ligne | |
| `anchor --home DOMICILE` : le geste du porteur — soumission du dernier manifeste signé au registre de transparence (Rekor, via `https://rekor.sigstore.dev`), variante **Ed25519ph** (RFC 8032 §5.1) exigée par le registre, clé du registre épinglée, reçu posé ; une seconde soumission du même manifeste répond au conflit 409 et relit le reçu existant | |
| `serve-mcp --home DOMICILE [--lang fr\|en]` : le serveur Model Context Protocol en Rust, sur l'entrée et la sortie standard — **les deux ères** : la moderne (2026-07-28, sans état, découvert par `server/discover`) et l'héritée (poignée de main `initialize`, 2024-11-05…2025-11-25) ; les huit outils du serveur Python, verdicts identiques ; outil inconnu = faute de protocole, faute d'outil = réponse `isError` ; frontière de lecture structurelle (journal, manifestes, segments, clé publique, reçus — rien d'autre) | |
| `conformity` : tient la suite depuis le binaire (`triade-rs conformity --vectors ../conformity/vectors`) | |
| `bench --rounds N` : les mesures à la médiane — signature et vérification Ed25519 (juste et faux), préhachée, hachage à domaine, chiffrement et déchiffrement (intact et altéré), paire publique ; les rapports des paires qui doivent coûter pareil, bornés par 3,0 ; une épreuve unitaire tient la borne | |

Les comptes du harnais Python comprennent les **épreuves croisées** (`triade/tests/test_rust_core.py`, `triade/tests/test_rust_mcp.py`) : la suite tenue par Rust, un journal écrit par Python et vérifié pareil par les deux, la preuve de l'un vérifiée par l'autre, cinq altérations nommées pareil, la graine jamais lue, le serveur MCP éprouvé sur les deux ères contre un journal de référence, le domicile inchangé octet pour octet, l'ancrage éprouvé hors ligne et en ligne, le banc tenu dans sa borne. Sans le binaire sur la machine, chaque épreuve se saute, dite. **L'ancrage du journal du projet lui-même** se fait par ce binaire depuis le 29/12/2026 (17:56 UTC, au second reçu).

### Construire et éprouver

```bash
cd triade-rs
cargo build --release                # le binaire : target/release/triade-rs
cargo test                           # les épreuves unitaires du crate + la suite gelée en intégration · the crate's unit trials + the frozen suite in integration
./target/release/triade-rs conformity --vectors ../conformity/vectors   # {"ok":true,"held":42,...}
./target/release/triade-rs verify --home ~/.local/share/zetaos/triade
./target/release/triade-rs proof --home ~/.local/share/zetaos/triade --seq 7 > preuve.json
./target/release/triade-rs verify-proof --proof preuve.json --pubkey <64 hex>
./target/release/triade-rs verify-receipt --receipt ~/.local/share/zetaos/triade/anchors/rekor/seg-00000002.json
./target/release/triade-rs anchor --home ~/.local/share/zetaos/triade
./target/release/triade-rs serve-mcp --home ~/.local/share/zetaos/triade --lang fr
./target/release/triade-rs bench --rounds 512
./target/release/triade-rs init --home ~/.local/share/zetaos/triade   # la voie d'écriture · the write path: init|append|seal|session|export|restore
./target/release/triade-rs identity-continuity --home ~/.local/share/zetaos/triade
./target/release/triade-rs identity-verify --statement declaration.json --expect-from <64 hex>
./target/release/triade-rs anchor --home ~/.local/share/zetaos/triade --tsa https://freetsa.org/tsr --tsa-root freetsa-racine.pem
```

Les bibliothèques du réseau et de la clef du registre : `ureq` 3 (TLS `rustls`, les réponses d'erreur lisibles — le 409 du registre porte l'identifiant du reçu), `p256` (ECDSA P-256-SHA256, signature du point de contrôle du registre), `base64` 0.22. Aucune liaison native ; tout se construit avec la chaîne Rust seule.

### Ce que le croisement a nommé

Le croisement des deux implantations sur des journaux altérés a nommé une faute de la référence Python : un hachage d'entrée corrompu (plus 64 caractères hexadécimaux) faisait tomber son vérificateur au lieu d'être rapporté. Corrigé à la source (`triade/journal.py`) ; l'implantation Rust, elle, rapportait déjà la faute. Le croisement de la voie d'écriture en a nommé une seconde (30/12/2026) : un processus neuf qui ouvrait un domicile entièrement scellé enchaînait sur zéro, et le journal ne se vérifiait plus ; corrigé à la source, gardé par une épreuve (`triade/tests/test_sealed_resume.py`).

### Ce qui reste, dit


La voie d'écriture est **portée à l'identique** (30/12/2026) : `init`, `append`, `seal`, `session`, `export`, `restore` suivent la référence pas à pas — verrou exclusif, ligne entière puis `fsync`, queue coupée ramenée à la dernière entrée complète et dite, enchaînement sur le dernier hachage scellé, manifeste aux seize champs gelés, signature PureEd25519 sur le hachage, segment scellé en 0444, sessions sous ChaCha20-Poly1305 et enveloppe de trente-deux octets ou phrase secrète, effacement par écrasement puis déliaison avec son certificat, export sans clé et restauration rejouant les destructions. La référence Python vérifie, avec le même verdict, les journaux que Rust écrit — et réciproquement : les épreuves croisées du harnais le tiennent. `anchor --tsa URL --tsa-root CERT` dépose l'empreinte du dernier manifeste chez l'autorité de temps, racine **épinglée**, jamais présumée ; aucun verdict « non vérifiée » en Rust. `identity-continuity --home DOMICILE` et `identity-verify --statement FICHIER [--expect-from HEX]` relisent, sans secret, ce que la référence écrit : même verdict.

**Ce qui reste, dit.** Le banc de la voie d'écriture suit le protocole de `tools/bench-triade.py` (`bench-write`, piloté par `tools/bench-triade-rs.py`, résultat et fiche d'environnement dans `docs/bench-triade-rs.json`) ; la couverture du faufilage déterministe des analyseurs (JSON canonique, chemins de Merkle) est mesurée par `cargo llvm-cov` et publiée (`triade-rs/tests/derniere-couverture.json`) : sous la suite entière, 92,7 % des lignes du JSON canonique et 81,9 % de celles de l'arbre ; sous le seul essai de faufilage, 66,2 % et 42,2 % ; `--out` n'est pris que par le geste auprès de l'autorité de temps ; le modèle de menace de la voie d'écriture **MCP** est rédigé (`triade/mcp-write-route.md`) et l'outil reste fermé. La référence Python reste l'oracle ; la voie Python pure n'est pas à temps constant.

**Les bibliothèques ajoutées par le port.** `fs2` (verrou exclusif), `getrandom` (aléa du système), `scrypt` et `pbkdf2` (enveloppe par phrase secrète et son repli), et pour l'éprouvement des reçus de temps : `der`, `x509-cert`, `cms`, `rsa`, `p384` (RustCrypto). Aucune primitive écrite à la main.

## English

### What it is

The **Rust implementation of the TRIADE core** — the AI-agents branch's, decided on 30/12/2026. It is **the second independent reading of the format-2 specification**: the proof by diversity the external evaluation asked for. It **holds the conformity suite** — 42 frozen checks, 24 adversarial checks, 11 identity checks: 77 checks in all, byte for byte, no refusal missing — and **verifies the journals the Python implementation writes** with an identical verdict. The cryptographic libraries aim at constant time (`ed25519-dalek`, `chacha20poly1305`, `sha2`, `hkdf`): the Rust route holds the constant time the pure-Python route admits it does not hold — and the measurement bench (`bench`) **proves it by measurements, at the median**, judging pairs that must cost alike (verifying a sound seal and a false one; decrypting intact text and tampered text), bound stated: 3.0. Measurement is not proof; it is stated for what it is.

**Messages in French and English.** Every message of the binary — errors included — is said in both languages, separated by "·", the French first.

**Read-only, keyless — except the holder's gesture and the write path.** The verification commands (`verify`, `proof`, `verify-proof`, `serve-mcp`, `verify-receipt`, `conformity`, `bench`) never read the signing seed (`keys/identity.seed`), the sessions' envelope or their wrapped keys; they write no file in the home. The `anchor` command is the stated exception: **the holder's gesture** — it reads the seed (32 bytes), submits the last signed manifest to the transparency log, pins the log's public key (`anchors/rekor.pem`) and lays the receipt (`anchors/rekor/seg-NNNNNNNN.json`). Without it, nothing is written.

### What the chain does — and does not

| Done | Does not |
|---|---|
| The frozen suite: Ed25519 (RFC 8032 §7.1), ChaCha20-Poly1305 (RFC 8439 §2.8.2), HKDF-SHA-256 (RFC 5869), canonical JSON (RFC 8785) and its three refusals, domain-separated hashes, the Merkle tree and proofs, the chaining of entries and manifests | **Write to the journal** (append, seal, create or destroy a session) — the write route stays Python |
| `verify`: the whole journal — chain, sealed segments (digest, bounds, Merkle root, non-writable mode), manifest chain and Ed25519 signatures, format marker; a format-1 journal is refused by name | **Decrypt** the sessions (the envelope is never read) |
| `proof` / `verify-proof`: one entry's inclusion proof, verified against an expected public key — identical to Python's | |
| `verify-receipt --receipt FILE`: the anchoring receipt verified **offline** by its own proofs — the *hashedrekord* body (SHA-512 digest of the manifest hash), the inclusion proof (RFC 6962/9162), the log's checkpoint signed ECDSA P-256-SHA256 (`p256`, always), and the signed entry timestamp (SET); `--rekor URL` re-reads online | |
| `anchor --home HOME`: the holder's gesture — submission of the last signed manifest to the transparency log (Rekor, at `https://rekor.sigstore.dev`), the **Ed25519ph** variant (RFC 8032 §5.1) the log requires, the log's key pinned, the receipt laid; a second submission of the same manifest answers the 409 conflict by re-reading the existing receipt | |
| `serve-mcp --home HOME [--lang fr\|en]`: the Model Context Protocol server in Rust, over standard input and output — **both eras**: the modern one (2026-07-28, stateless, discovered through `server/discover`) and the legacy one (`initialize` handshake, 2024-11-05…2025-11-25); the Python server's eight tools, identical verdicts; unknown tool = protocol fault, tool fault = an `isError` answer; structural read boundary (journal, manifests, segments, public key, receipts — nothing else) | |
| `conformity`: holds the suite from the binary (`triade-rs conformity --vectors ../conformity/vectors`) | |
| `bench --rounds N`: measurements at the median — Ed25519 signing and verification (sound and false), prehashed, domain hashing, encryption and decryption (intact and tampered), the public-key pair; the ratios of pairs that must cost alike, bounded by 3.0; a unit trial holds the bound | |

The Python harness's counts include the **crossed trials** (`triade/tests/test_rust_core.py`, `triade/tests/test_rust_mcp.py`): the suite held by Rust, a journal written by Python and verified alike by both, one's proof verified by the other, five alterations named alike, the seed never read, the MCP server tried over both eras against a reference journal, the home unchanged byte for byte, the anchoring proven offline and online, the bench held within its bound. Without the binary on the machine, each trial skips, stated. **The project journal's own anchoring** has been done by this binary since 29/12/2026 (17:56 UTC, at the second receipt).

### Build and prove

```bash
cd triade-rs
cargo build --release                # the binary: target/release/triade-rs
cargo test                           # the crate's unit trials + the frozen suite in integration
./target/release/triade-rs conformity --vectors ../conformity/vectors   # {"ok":true,"held":42,...}
./target/release/triade-rs verify --home ~/.local/share/zetaos/triade
./target/release/triade-rs proof --home ~/.local/share/zetaos/triade --seq 7 > proof.json
./target/release/triade-rs verify-proof --proof proof.json --pubkey <64 hex>
./target/release/triade-rs verify-receipt --receipt ~/.local/share/zetaos/triade/anchors/rekor/seg-00000002.json
./target/release/triade-rs anchor --home ~/.local/share/zetaos/triade
./target/release/triade-rs serve-mcp --home ~/.local/share/zetaos/triade --lang en
./target/release/triade-rs bench --rounds 512
./target/release/triade-rs init --home ~/.local/share/zetaos/triade   # la voie d'écriture · the write path: init|append|seal|session|export|restore
./target/release/triade-rs identity-continuity --home ~/.local/share/zetaos/triade
./target/release/triade-rs identity-verify --statement declaration.json --expect-from <64 hex>
./target/release/triade-rs anchor --home ~/.local/share/zetaos/triade --tsa https://freetsa.org/tsr --tsa-root freetsa-racine.pem
```

The network and log-key libraries: `ureq` 3 (TLS via `rustls`, error bodies readable — the log's 409 carries the receipt's identifier), `p256` (ECDSA P-256-SHA256, the log checkpoint's signature), `base64` 0.22. No native linking; everything builds with the Rust chain alone.

### What the crossing named

Crossing both implementations over altered journals named a fault of the Python reference: a corrupted entry hash (no longer 64 hex characters) brought its verifier down instead of being reported. Fixed at the source (`triade/journal.py`); the Rust implementation already reported the fault. Crossing the write route named a second one (30/12/2026): a new process opening a fully sealed home chained onto zero, and the journal no longer verified; fixed at the source, kept by a trial (`triade/tests/test_sealed_resume.py`).

### What remains, stated


The write path is **ported identically** (30/12/2026): `init`, `append`, `seal`, `session`, `export`, `restore` follow the reference step by step — exclusive lock, one whole line then `fsync`, torn tail brought back to the last complete entry and told, chaining onto the last sealed hash, manifest with the sixteen frozen fields, PureEd25519 signature over the hash, sealed segment in 0444, sessions under ChaCha20-Poly1305 with a thirty-two-byte or passphrase envelope, erasure by overwriting then unlinking with its certificate, keyless export and a restore replaying the destructions. The Python reference verifies, with the same verdict, the journals Rust writes — and conversely: the harness's crossed trials hold it. `anchor --tsa URL --tsa-root CERT` lays the last manifest's imprint at the time authority, root **pinned**, never presumed; no "unverified" verdict in Rust. `identity-continuity --home HOME` and `identity-verify --statement FILE [--expect-from HEX]` re-read, without a secret, what the reference writes: same verdict.

**What remains, stated.** The write path's bench follows the protocol of `tools/bench-triade.py` (`bench-write`, driven by `tools/bench-triade-rs.py`, result and environment sheet in `docs/bench-triade-rs.json`); the coverage of the deterministic fuzzing of the parsers (canonical JSON, Merkle paths) is measured by `cargo llvm-cov` and published (`triade-rs/tests/derniere-couverture.json`): under the whole suite, 92.7% of canonical JSON's lines and 81.9% of the tree's; under the fuzzing trial alone, 66.2% and 42.2%; `--out` is taken only by the gesture at the time authority; the threat model of the **MCP** write route is written (`triade/mcp-write-route.md`) and the tool stays closed. The Python reference remains the oracle; the pure-Python route is not constant-time.

**The libraries the port added.** `fs2` (exclusive lock), `getrandom` (system randomness), `scrypt` and `pbkdf2` (passphrase envelope and its fallback), and for proving time receipts: `der`, `x509-cert`, `cms`, `rsa`, `p384` (RustCrypto). No primitive written by hand.
