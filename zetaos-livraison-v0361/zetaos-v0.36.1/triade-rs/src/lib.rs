//! Le cœur TRIADE au format 2, en Rust — l'implantation de la branche agents.
//!
//! Ce que cette implantation **lit** et **vérifie** : le JSON canonique (RFC 8785) au
//! sous-ensemble I-JSON du format, les hachages à domaine séparé, l'arbre de Merkle et ses
//! preuves, le chaînage des entrées et des manifestes, les signatures Ed25519 (pure et
//! préhachée), le chiffrement XChaCha20-Poly1305, la dérivation HKDF-SHA-256 — et le journal
//! lui-même : la voie de lecture n'ouvre jamais la graine de signature ni l'enveloppe des
//! sessions et n'écrit aucun fichier.
//!
//! Ce qu'elle **écrit** à l'identique de la référence Python (`write`, `sessions`, `backup`) : le
//! journal chaîné, scellé et signé (`init`, `append`, `seal`), les sessions IA chiffrées et leur
//! effacement par destruction de clé, l'export chiffré côté client et la restauration qui rejoue
//! les destructions — pour que chaque implantation vérifie les journaux de l'autre d'un verdict
//! identique.
//!
//! Le juge de paix entre implantations est la suite gelée (`conformity/vectors/`) : les
//! épreuves d'intégration de ce crate la lisent et exigent l'égalité octet pour octet.
//!
//! -----
//!
//! The TRIADE core at format 2, in Rust — the agents branch's implementation.
//!
//! What this implementation **reads** and **verifies**: canonical JSON (RFC 8785) over the
//! format's I-JSON subset, domain-separated hashes, the Merkle tree and its proofs, the
//! chaining of entries and manifests, Ed25519 signatures (pure and prehashed), XChaCha20-
//! Poly1305 encryption, HKDF-SHA-256 derivation — and the journal itself: the read route never
//! opens the signing seed nor the sessions' envelope, and writes no file.
//!
//! What it **writes** identically to the Python reference (`write`, `sessions`, `backup`): the
//! chained, sealed and signed journal (`init`, `append`, `seal`), the encrypted AI sessions and
//! their erasure by key destruction, the client-side encrypted export and the restoration that
//! replays destructions — so each implementation verifies the other's journals with an identical
//! verdict.
//!
//! The arbiter between implementations is the frozen suite (`conformity/vectors/`): this
//! crate's integration trials read it and demand byte-for-byte equality.

pub mod backup;
pub mod bench;
pub mod bench_write;
pub mod chain;
pub mod conformity;
pub mod identity;
pub mod journal;
pub mod json;
pub mod mcp;
pub mod merkle;
pub mod primitives;
pub mod rekor;
pub mod tsp;
pub mod sessions;
pub mod write;

pub use chain::{entry_hash, manifest_hash};
pub use conformity::{conformity_run, Verdict};
pub use json::{canonical_json, parse_json, Error as JsonError, Value};
pub use primitives::{
    aead_decrypt, aead_encrypt, chacha20poly1305_decrypt, chacha20poly1305_encrypt, constant_time_eq, domain_hash,
    ed25519_publickey, ed25519_sign, ed25519_verify, ed25519ph_sign, ed25519ph_verify, hkdf_sha256, sha256, sha512,
};
pub use write::{Journal, Fsync};

/// La version du cœur · the core's version.
pub const VERSION: &str = "0.2.1";
/// La version du format lu · the format version read.
pub const FORMAT_VERSION: i64 = 2;
