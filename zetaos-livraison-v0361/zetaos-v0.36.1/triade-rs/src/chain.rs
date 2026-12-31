//! Le chaînage : le hachage d'une entrée et celui d'un manifeste.
//!
//!   entrée     : H_dom("entry", prev_ascii ‖ corps_canonique_utf8)
//!   manifeste  : H_dom("manifest", prev_manifest_ascii ‖ corps_canonique_utf8)
//!
//! Le corps d'une entrée est `{seq, ts, type, stream, payload}` sans `prev` ni `hash` ; le
//! corps d'un manifeste est le manifeste sans `hash`, `sig` ni `algo`.
//!
//! -----
//!
//! The chaining: an entry's hash and a manifest's. An entry's body is `{seq, ts, type,
//! stream, payload}` without `prev` or `hash`; a manifest's body is the manifest without
//! `hash`, `sig` or `algo`.

use crate::json::{canonical_json, Value};
use crate::primitives::domain_hash;

/// Le hachage d'une entrée, en hexadécimal · an entry's hash, in hex.
pub fn entry_hash(prev: &str, body: &Value) -> String {
    let canonical = canonical_json(body);
    let mut data = Vec::with_capacity(prev.len() + canonical.len());
    data.extend_from_slice(prev.as_bytes());
    data.extend_from_slice(canonical.as_bytes());
    hex::encode(domain_hash("entry", &data))
}

/// Le hachage d'un manifeste, en hexadécimal · a manifest's hash, in hex.
pub fn manifest_hash(prev_manifest: &str, body: &Value) -> String {
    let canonical = canonical_json(body);
    let mut data = Vec::with_capacity(prev_manifest.len() + canonical.len());
    data.extend_from_slice(prev_manifest.as_bytes());
    data.extend_from_slice(canonical.as_bytes());
    hex::encode(domain_hash("manifest", &data))
}

/// Le corps d'entrée attendu, pris d'une entrée lue · the expected entry body, taken from a read entry.
pub const ENTRY_BODY_KEYS: [&str; 6] = ["seq", "ts", "type", "stream", "prev", "payload"];

/// Extrait le corps d'entrée (les six clés, dans l'ordre du tableau) d'une entrée.
/// Extracts the entry body (the six keys) from an entry.
pub fn entry_body(entry: &Value) -> Option<Value> {
    let mut pairs = Vec::new();
    for key in ENTRY_BODY_KEYS {
        pairs.push((key.to_string(), entry.get(key)?.clone()));
    }
    Some(Value::Obj(pairs))
}

/// Extrait le corps d'un manifeste : tout sauf `hash`, `sig`, `algo`.
/// Extracts a manifest's body: everything but `hash`, `sig`, `algo`.
pub fn manifest_body(manifest: &Value) -> Option<Value> {
    Some(Value::Obj(
        manifest
            .as_obj()?
            .iter()
            .filter(|(k, _)| k != "hash" && k != "sig" && k != "algo")
            .map(|(k, v)| (k.clone(), v.clone()))
            .collect(),
    ))
}
