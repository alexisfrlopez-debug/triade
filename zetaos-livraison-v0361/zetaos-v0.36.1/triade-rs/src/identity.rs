//! La continuité d'identité, lue sans secret — port à l'identique de `triade/identity.py` : même verdict, mêmes fautes nommées ·
//! Identity continuity, read without a secret — identical port of `triade/identity.py`: same verdict, same named faults
//!
//! FR — Les entrées `identity.*` sont écrites par la référence Python, l'oracle ; la voie Rust les RELIT et rend le même verdict :
//! `linked`, `unlinked`, `revoked`, `none`. La graine d'identité, la clé de scellement et l'enveloppe ne sont jamais ouvertes ici.
//! EN — The `identity.*` entries are written by the Python reference, the oracle; the Rust route RE-READS them and renders the same
//! verdict: `linked`, `unlinked`, `revoked`, `none`. The identity seed, the sealing key and the envelope are never opened here.

use crate::journal;
use crate::json::{canonical_json, Value};
use crate::primitives::{ed25519_verify, sha256};
use std::collections::BTreeSet;
use std::path::Path;

pub const STATEMENT_DOMAIN: &[u8] = b"triale-rotation-v1\x00";
pub const ENTRY_DOMAIN: &[u8] = b"triale-identity-entry-v1\x00";
pub const GENESIS: &str = "identity.genesis";
pub const AUTHORIZATION: &str = "identity.authorization";
pub const ROTATION: &str = "identity.rotation";
pub const REVOCATION: &str = "identity.revocation";
pub const SCHEMA: i64 = 1;

const MALFORMED: &str = "signature: malformed · mal formée (key or signature not hexadecimal)";

/// L'hexadécimal tel que la référence le lit (`bytes.fromhex`) : blancs ASCII ignorés, cas indifférent, longueur paire ·
/// Hexadecimal as the reference reads it (`bytes.fromhex`): ASCII whitespace ignored, case-indifferent, even length.
pub fn py_fromhex(text: &str) -> Option<Vec<u8>> {
    let mut digits: Vec<u8> = Vec::with_capacity(text.len());
    for c in text.bytes() {
        if matches!(c, b' ' | b'\t' | b'\n' | b'\r' | 0x0b | 0x0c) {
            continue;
        }
        if !c.is_ascii_hexdigit() {
            return None;
        }
        digits.push(c);
    }
    if digits.len() % 2 != 0 {
        return None;
    }
    digits.chunks(2).map(|p| u8::from_str_radix(std::str::from_utf8(p).ok()?, 16).ok()).collect()
}

fn without(v: &Value, key: &str) -> Value {
    match v {
        Value::Obj(fields) => Value::Obj(fields.iter().filter(|(k, _)| k != key).cloned().collect()),
        other => other.clone(),
    }
}

fn text(v: Option<&Value>) -> Option<String> {
    v.and_then(|x| x.as_str()).map(str::to_string)
}

/// Les fautes d'une entrée d'identité : signature, clé, schéma · an identity entry's faults: signature, key, schema.
pub fn check_signed(entry: &Value) -> Vec<String> {
    let mut errors = Vec::new();
    if entry.get("schema").and_then(|v| v.as_int()) != Some(SCHEMA) {
        errors.push(format!("schema: unknown · inconnu ({})", entry.get("schema").map(canonical_json).unwrap_or_else(|| "null".into())));
    }
    let body = without(entry, "sig");
    let msg = [ENTRY_DOMAIN, canonical_json(&body).as_bytes()].concat();
    let public = text(entry.get("signed_by")).and_then(|s| py_fromhex(&s));
    let signature = text(entry.get("sig")).and_then(|s| py_fromhex(&s));
    let mut ok = false;
    if public.is_none() || signature.is_none() {
        errors.push(MALFORMED.to_string());
    } else if let (Some(p), Some(s)) = (public, signature) {
        if let (Ok(pk), Ok(sg)) = (<[u8; 32]>::try_from(p.as_slice()), <[u8; 64]>::try_from(s.as_slice())) {
            ok = ed25519_verify(&pk, &msg, &sg);
        }
    }
    if !ok {
        errors.push("signature: does not hold for signed_by · ne tient pas pour signed_by".to_string());
    }
    errors
}

/// L'empreinte d'une entrée d'identité (sans la signature), celle qu'une rotation référence ·
/// an identity entry's fingerprint (without the signature), the one a rotation references.
pub fn entry_hash(entry: &Value) -> String {
    hex::encode(sha256(&[ENTRY_DOMAIN, canonical_json(&without(entry, "sig")).as_bytes()].concat()))
}

fn fault_list(faults: &[String]) -> Value {
    Value::Arr(faults.iter().map(|f| Value::Str(f.clone())).collect())
}

fn trail_row(seq: i64, kind: &str, key: &Option<String>, faults: &[String], extra: Vec<(String, Value)>) -> Value {
    let mut fields = vec![
        ("seq".to_string(), Value::Int(seq)),
        ("type".to_string(), Value::Str(kind.to_string())),
        ("key".to_string(), key.clone().map(Value::Str).unwrap_or(Value::Null)),
    ];
    fields.extend(extra);
    fields.push(("faults".to_string(), fault_list(faults)));
    Value::Obj(fields)
}

/// Le verdict de continuité d'identité d'un journal, lu sans secret · a journal's identity-continuity verdict, read without a secret.
///
/// FR — `linked` : chaque rotation est signée par la clé d'identité courante et précédée d'une autorisation qu'elle a signée ;
/// `unlinked` : une rotation sans autorisation préalable (ou signée par une autre clé) — nommée, jamais tue ;
/// `revoked` : la clé courante s'est révoquée ; `none` : aucune entrée d'identité (journal d'avant la règle).
/// EN — `linked`: every rotation is signed by the current identity key and preceded by an authorization it signed;
/// `unlinked`: a rotation without prior authorization (or signed by another key) — named, never silenced;
/// `revoked`: the current key revoked itself; `none`: no identity entry (a journal from before the rule).
pub fn continuity(home: &Path) -> Result<Value, String> {
    let entries = journal::entries(home)?;
    let mut current: Option<String> = None;
    let mut authorized: BTreeSet<String> = BTreeSet::new();
    let (mut errors, mut trail): (Vec<String>, Vec<Value>) = (Vec::new(), Vec::new());
    let mut verdict = "none";
    for e in &entries {
        let kind = e.get("type").and_then(|v| v.as_str()).unwrap_or("");
        if ![GENESIS, AUTHORIZATION, ROTATION, REVOCATION].contains(&kind) {
            continue;
        }
        let seq = e.get("seq").and_then(|v| v.as_int()).unwrap_or(0);
        let raw = e.get("payload").cloned().unwrap_or(Value::Null);
        let mut faults: Vec<String> = Vec::new();
        let payload = match raw {
            Value::Obj(_) => raw,
            _ => {
                faults.push("payload: not an object · n'est pas un objet".to_string());
                Value::Obj(Vec::new())
            }
        };
        faults.extend(check_signed(&payload).into_iter().filter(|f| !f.starts_with("schema")));
        let signer = text(payload.get("signed_by"));
        let other_key = format!("{}: signed by another key than the current identity · signée par une autre clef que l'identité courante", kind.trim_start_matches("identity."));
        match kind {
            GENESIS => {
                if current.is_some() {
                    faults.push("genesis: a second genesis · un second genesis".to_string());
                }
                current = signer.clone();
                trail.push(trail_row(seq, kind, &signer, &faults, Vec::new()));
                if verdict == "none" {
                    verdict = "linked";
                }
            }
            AUTHORIZATION => {
                if current.is_some() && signer != current {
                    faults.push(other_key);
                } else {
                    authorized.insert(entry_hash(&payload));
                }
                trail.push(trail_row(seq, kind, &signer, &faults, Vec::new()));
            }
            ROTATION => {
                let new_pub = text(payload.get("new_pub"));
                let authorization = payload.get("authorization").cloned().unwrap_or(Value::Null);
                if current.is_some() && signer != current {
                    faults.push(other_key);
                }
                if current.is_none() {
                    faults.push("rotation: no identity precedes it · aucune identité ne la précède".to_string());
                }
                let known = authorization.as_str().map(|a| authorized.contains(a)).unwrap_or(false);
                if !known {
                    faults.push(
                        "rotation: no prior authorization signed by the rotating key — named UNLINKED · aucune autorisation préalable signée par la clef qui tourne — dite NON LIÉE"
                            .to_string(),
                    );
                    verdict = "unlinked";
                }
                trail.push(trail_row(
                    seq,
                    kind,
                    &signer,
                    &faults,
                    vec![
                        ("new_key".to_string(), new_pub.clone().map(Value::Str).unwrap_or(Value::Null)),
                        ("authorization".to_string(), authorization),
                    ],
                ));
                current = new_pub;
                authorized.clear();
            }
            _ => {
                if current.is_some() && signer != current {
                    faults.push(other_key);
                }
                trail.push(trail_row(seq, kind, &signer, &faults, Vec::new()));
                if faults.is_empty() {
                    verdict = "revoked";
                    current = None;
                    authorized.clear();
                }
            }
        }
        errors.extend(faults.iter().map(|f| format!("seq {}: {}", seq, f)));
    }
    let report = journal::verify_home(home)?;
    let public_key = journal::read_public_key(home)?;
    Ok(Value::Obj(vec![
        ("verdict".to_string(), Value::Str(if errors.is_empty() { verdict } else { "unlinked" }.to_string())),
        ("identity".to_string(), current.map(Value::Str).unwrap_or(Value::Null)),
        ("trail".to_string(), Value::Arr(trail)),
        ("errors".to_string(), Value::Arr(errors.into_iter().map(Value::Str).collect())),
        ("journal_verified".to_string(), Value::Bool(report.ok)),
        ("public_key".to_string(), public_key.map(|k| Value::Str(hex::encode(k))).unwrap_or(Value::Null)),
    ]))
}

fn is_hex64(s: &str) -> bool {
    s.len() == 64 && s.bytes().all(|b| matches!(b, b'0'..=b'9' | b'a'..=b'f'))
}

/// L'empreinte de l'énoncé signé (sans la signature), celle qu'ancre le registre ·
/// the signed statement's fingerprint (without the signature), the one the log anchors.
pub fn statement_hash(doc: &Value) -> String {
    hex::encode(sha256(&[STATEMENT_DOMAIN, canonical_json(&without(doc, "signature")).as_bytes()].concat()))
}

/// Vérifie une déclaration de rotation sans aucun secret · verifies a rotation statement with no secret at all.
pub fn verify_statement(doc: &Value, expected_from: Option<&str>) -> Value {
    let doc = match doc {
        Value::Obj(_) => doc.clone(),
        _ => Value::Obj(Vec::new()),
    };
    let mut errors: Vec<String> = Vec::new();
    let text_of = |k: &str| text(doc.get(k));
    if text_of("_type").as_deref() != Some("triale-rotation-statement/v1") {
        errors.push("type: not a rotation statement · n'est pas une déclaration de rotation".to_string());
    }
    let sig = match doc.get("signature") {
        Some(Value::Obj(_)) => doc.get("signature").cloned().unwrap_or(Value::Null),
        _ => Value::Obj(Vec::new()),
    };
    let msg = [STATEMENT_DOMAIN, canonical_json(&without(&doc, "signature")).as_bytes()].concat();
    let from = text_of("from");
    let public = from.as_deref().and_then(py_fromhex);
    let value = text(sig.get("value")).and_then(|s| py_fromhex(&s));
    let mut ok = false;
    if public.is_none() || value.is_none() {
        errors.push(MALFORMED.to_string());
    } else if let (Some(p), Some(s)) = (public, value) {
        if let (Ok(pk), Ok(sg)) = (<[u8; 32]>::try_from(p.as_slice()), <[u8; 64]>::try_from(s.as_slice())) {
            ok = ed25519_verify(&pk, &msg, &sg);
        }
    }
    if !ok {
        errors.push("signature: does not hold for the key named as 'from' · ne tient pas pour la clef dite « from »".to_string());
    }
    if let Some(named) = text(sig.get("public_key")).filter(|s| !s.is_empty()) {
        if from.as_deref() != Some(named.as_str()) {
            errors.push("signature: names another key than 'from' · nomme une autre clé que « from »".to_string());
        }
    }
    if let Some(expected) = expected_from.filter(|e| !e.is_empty()) {
        if from.as_deref() != Some(expected) {
            errors.push(format!("from: not the expected key · n'est pas la clef attendue ({})", expected));
        }
    }
    match doc.get("to") {
        None | Some(Value::Null) => {}
        Some(Value::Str(s)) if is_hex64(s) => {}
        _ => errors.push("to: malformed public key · clef publique mal formée".to_string()),
    }
    Value::Obj(vec![
        ("ok".to_string(), Value::Bool(errors.is_empty())),
        ("errors".to_string(), Value::Arr(errors.into_iter().map(Value::Str).collect())),
        ("from".to_string(), from.map(Value::Str).unwrap_or(Value::Null)),
        ("to".to_string(), doc.get("to").cloned().unwrap_or(Value::Null)),
        ("issued".to_string(), text_of("issued").map(Value::Str).unwrap_or(Value::Null)),
        ("hash".to_string(), Value::Str(statement_hash(&doc))),
    ])
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn hexadecimal_as_the_reference_reads_it() {
        assert_eq!(py_fromhex("00ff").unwrap(), vec![0, 255]);
        assert_eq!(py_fromhex("00 FF\n").unwrap(), vec![0, 255]);
        assert!(py_fromhex("0").is_none());
        assert!(py_fromhex("zz").is_none());
    }

    #[test]
    fn an_empty_entry_carries_faults() {
        let faults = check_signed(&Value::Obj(Vec::new()));
        assert!(faults.iter().any(|f| f.starts_with("signature: malformed")));
        assert!(faults.iter().any(|f| f.contains("does not hold")));
    }
}
