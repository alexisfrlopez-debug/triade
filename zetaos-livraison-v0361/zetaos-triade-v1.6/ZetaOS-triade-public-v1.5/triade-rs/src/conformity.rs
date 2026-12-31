//! La suite de conformité du format 2, tenue par cette implantation.
//!
//! Chaque vecteur de `conformity/vectors/` est lu, calculé, comparé : aucune divergence
//! n'est tolérable, aucun refus ne manque. Les fichiers sont lus par un balayage brut (un
//! vecteur porte un substitut isolé que l'analyseur strict refuse — c'est le but) ; les
//! entrées sont ensuite analysées par l'analyseur strict lui-même.
//!
//! -----
//!
//! Format 2's conformity suite, held by this implementation. Every vector of
//! `conformity/vectors/` is read, computed, compared: no divergence is tolerable, no refusal is
//! missing. The files are read through a raw scan (one vector carries a lone surrogate that the
//! strict parser refuses — that is the point); the inputs are then parsed by the strict parser
//! itself.

use crate::json::{canonical_json, parse_json, Error as JsonError, Value};
use crate::merkle;
use crate::primitives::*;
use crate::{entry_hash, manifest_hash};
use crate::identity::{check_signed, ENTRY_DOMAIN, STATEMENT_DOMAIN};
use std::path::Path;

/// Le verdict de la suite · the suite's verdict.
#[derive(Debug, Clone, Default)]
pub struct Verdict {
    pub ok: bool,
    /// (nom · name, tenu · held, détail · detail)
    pub checks: Vec<(String, bool, String)>,
}

impl Verdict {
    pub fn to_value(&self) -> Value {
        // trois familles, dites séparément : le gel du format 2 (42) reste ce qu'il était à v2.0.0 · three families, told apart: format 2's freeze (42) stays what it was at v2.0.0
        let identity = self.checks.iter().filter(|c| c.1 && c.0.starts_with("identity.")).count() as i64;
        let adversarial = self.checks.iter().filter(|c| c.1 && c.0.starts_with("adversarial")).count() as i64;
        let total_held = self.checks.iter().filter(|c| c.1).count() as i64;
        Value::Obj(vec![
            ("ok".into(), Value::Bool(self.ok)),
            ("held".into(), Value::Int(total_held)),
            ("total".into(), Value::Int(self.checks.len() as i64)),
            ("frozen".into(), Value::Int(total_held - adversarial - identity)),
            ("adversarial".into(), Value::Int(adversarial)),
            ("identity".into(), Value::Int(identity)),
            ("failures".into(), Value::Arr(self.checks.iter().filter(|c| !c.1).map(|c| Value::Str(format!("{}: {}", c.0, c.2))).collect())),
        ])
    }

    fn push(&mut self, name: impl Into<String>, held: bool, detail: String) {
        self.checks.push((name.into(), held, detail));
    }
}

// ---------------------------------------------------------------------------------- balayage brut
fn skip_ws(s: &str, mut i: usize) -> usize {
    while matches!(s.as_bytes().get(i), Some(b' ' | b'\t' | b'\n' | b'\r')) {
        i += 1;
    }
    i
}

/// La fin (exclusive) de la valeur JSON commençant à `start` · the end (exclusive) of the JSON value starting at `start`.
fn scan_value(s: &str, start: usize) -> Option<usize> {
    let b = s.as_bytes();
    let mut i = skip_ws(s, start);
    match b.get(i)? {
        b'"' => {
            i += 1;
            loop {
                match b.get(i)? {
                    b'\\' => i += 2,
                    b'"' => return Some(i + 1),
                    _ => i += 1,
                }
            }
        }
        b'[' | b'{' => {
            let mut depth = 0usize;
            loop {
                match b.get(i)? {
                    b'"' => {
                        i = scan_value(s, i)?;
                        continue;
                    }
                    b'[' | b'{' => depth += 1,
                    b']' | b'}' => {
                        depth -= 1;
                        if depth == 0 {
                            return Some(i + 1);
                        }
                    }
                    _ => {}
                }
                i += 1;
            }
        }
        _ => {
            while let Some(&c) = b.get(i) {
                if matches!(c, b',' | b']' | b'}' | b' ' | b'\t' | b'\n' | b'\r') {
                    break;
                }
                i += 1;
            }
            Some(i)
        }
    }
}

/// Les valeurs brutes qui suivent chaque occurrence de la clé · the raw values following each occurrence of the key.
fn raw_after_key<'a>(text: &'a str, key: &str) -> Vec<&'a str> {
    let needle = format!("\"{}\":", key);
    let mut out = Vec::new();
    let mut from = 0;
    while let Some(pos) = text[from..].find(&needle) {
        let start = from + pos + needle.len();
        if let Some(end) = scan_value(text, start) {
            out.push(&text[skip_ws(text, start)..end]);
            from = end;
        } else {
            break;
        }
    }
    out
}

/// Les éléments de premier niveau d'un tableau brut · the top-level items of a raw array.
fn split_items(raw_array: &str) -> Vec<&str> {
    let inner = raw_array.trim().strip_prefix('[').and_then(|x| x.strip_suffix(']')).unwrap_or("");
    let mut out = Vec::new();
    let mut i = 0;
    loop {
        let start = skip_ws(inner, i);
        if start >= inner.len() {
            break;
        }
        let Some(end) = scan_value(inner, start) else { break };
        out.push(&inner[start..end]);
        i = end;
        let comma = skip_ws(inner, i);
        if inner[comma..].starts_with(',') {
            i = comma + 1;
        } else {
            break;
        }
    }
    out
}

fn hex32(s: &str) -> [u8; 32] {
    let b = hex::decode(s).expect("64 hex characters");
    let mut o = [0u8; 32];
    o.copy_from_slice(&b);
    o
}

fn check_eq(verdict: &mut Verdict, name: &str, got: &str, want: &str) {
    verdict.push(name, constant_time_eq(got.as_bytes(), want.as_bytes()), if got == want { String::new() } else { format!("got {}, expected {}", got, want) });
}

// ------------------------------------------------------------------------------------ les fichiers
fn run_crypto(text: &str, v: &mut Verdict) {
    let aead = raw_after_key(text, "aead").first().copied().unwrap_or("{}");
    let field = |k: &str| -> Vec<u8> {
        raw_after_key(aead, k).first().and_then(|raw| parse_json(raw).ok()).and_then(|x| x.as_str().map(str::to_string))
            .map(|s| hex::decode(s).unwrap_or_default()).unwrap_or_default()
    };
    let (key, nonce, plain, aad, want) = (field("key_hex"), field("nonce_hex"), field("plain_hex"), field("aad_hex"), field("cipher_and_tag_hex"));
    let k = <&[u8; 32]>::try_from(key.as_slice()).unwrap_or(&[0u8; 32]);
    let n = <&[u8; 12]>::try_from(nonce.as_slice()).unwrap_or(&[0u8; 12]);
    let got = chacha20poly1305_encrypt(k, n, &plain, &aad).unwrap_or_default();
    check_eq(v, "crypto.aead.encrypt", &hex::encode(&got), &hex::encode(&want));
    let back = chacha20poly1305_decrypt(k, n, &want, &aad).unwrap_or_default();
    check_eq(v, "crypto.aead.decrypt", &hex::encode(&back), &hex::encode(&plain));
    let mut altered = want.clone();
    if let Some(first) = altered.first_mut() {
        *first ^= 1;
        v.push("crypto.aead.refuses alteration", chacha20poly1305_decrypt(k, n, &altered, &aad).is_err(), String::new());
    }
    // les blocs Ed25519 et HKDF, par la structure brute · the Ed25519 and HKDF blocks, through the raw structure
    let blocks = raw_after_key(text, "msg_hex");
    let seeds = raw_after_key(text, "seed_hex");
    let pubs = raw_after_key(text, "pub_hex");
    let sigs = raw_after_key(text, "sig_hex");
    let str_of = |raw: &str| -> String { parse_json(raw).ok().and_then(|x| x.as_str().map(str::to_string)).unwrap_or_default() };
    for i in 0..blocks.len() {
        let msg = hex::decode(str_of(blocks[i])).unwrap_or_default();
        let seed = hex32(&str_of(seeds[i]));
        let pubk = hex32(&str_of(pubs[i]));
        let sig = hex::decode(str_of(sigs[i])).unwrap_or_default();
        check_eq(v, &format!("crypto.ed25519[{}].publickey", i), &hex::encode(ed25519_publickey(&seed)), &hex::encode(pubk));
        check_eq(v, &format!("crypto.ed25519[{}].sign", i), &hex::encode(ed25519_sign(&seed, &msg)), &hex::encode(&sig));
        v.push(format!("crypto.ed25519[{}].verify", i), ed25519_verify(&pubk, &msg, <&[u8; 64]>::try_from(sig.as_slice()).unwrap_or(&[0u8; 64])), String::new());
        let mut bad = sig.clone();
        if let Some(last) = bad.last_mut() {
            *last ^= 1;
            v.push(format!("crypto.ed25519[{}].refuses a forged signature", i), !ed25519_verify(&pubk, &msg, <&[u8; 64]>::try_from(bad.as_slice()).unwrap_or(&[0u8; 64])), String::new());
        }
    }
    let ikms = raw_after_key(text, "ikm_hex");
    let salts = raw_after_key(text, "salt_hex");
    let infos = raw_after_key(text, "info_hex");
    let okms = raw_after_key(text, "okm_hex");
    let lengths = raw_after_key(text, "length");
    for i in 0..ikms.len() {
        let (ikm, salt, info, want) = (str_of(ikms[i]), str_of(salts[i]), str_of(infos[i]), str_of(okms[i]));
        let len = lengths.get(i).and_then(|l| parse_json(l).ok()).and_then(|x| x.as_int()).unwrap_or(0) as usize;
        let got = hkdf_sha256(&hex::decode(ikm).unwrap_or_default(), &hex::decode(salt).unwrap_or_default(), &hex::decode(info).unwrap_or_default(), len).unwrap_or_default();
        check_eq(v, &format!("crypto.hkdf[{}]", i), &hex::encode(&got), &want);
    }
}

fn run_jcs(text: &str, v: &mut Verdict) {
    let cases = raw_after_key(text, "cases").first().copied().unwrap_or("[]");
    for (i, case) in split_items(cases).iter().enumerate() {
        let input_raw = raw_after_key(case, "input").first().copied().unwrap_or("");
        let refuse = raw_after_key(case, "refuse").first().and_then(|r| parse_json(r).ok()).and_then(|x| x.as_str().map(str::to_string));
        let name = raw_after_key(case, "name").first().and_then(|r| parse_json(r).ok()).and_then(|x| x.as_str().map(str::to_string)).unwrap_or_else(|| format!("case {}", i));
        match refuse.as_deref() {
            Some(kind) => {
                let got = parse_json(input_raw).map(|_| "accepted".to_string()).unwrap_or_else(|e| match e {
                    JsonError::Float => "float".into(),
                    JsonError::IntOutOfRange => "int".into(),
                    JsonError::LoneSurrogate => "surrogate".into(),
                    other => format!("other fault: {}", other),
                });
                check_eq(v, &format!("jcs.refusal[{}] {}", i, name), &got, kind);
            }
            None => {
                let value = match parse_json(input_raw) {
                    Ok(x) => x,
                    Err(e) => {
                        v.push(&format!("jcs[{}] {}", i, name), false, format!("refused: {}", e));
                        continue;
                    }
                };
                let want_raw = raw_after_key(case, "canonical").first().copied().unwrap_or("\"\"");
                let want = parse_json(want_raw).ok().and_then(|x| x.as_str().map(str::to_string)).unwrap_or_default();
                check_eq(v, &format!("jcs[{}] {}", i, name), &canonical_json(&value), &want);
            }
        }
    }
}

fn run_domain_hash(text: &str, v: &mut Verdict) {
    for (i, case) in split_items(raw_after_key(text, "cases").first().copied().unwrap_or("[]")).iter().enumerate() {
        let s = |k: &str| raw_after_key(case, k).first().and_then(|r| parse_json(r).ok()).and_then(|x| x.as_str().map(str::to_string));
        let tag = s("tag").unwrap_or_default();
        let data = match s("data_utf8") {
            Some(t) => t.into_bytes(),
            None => hex::decode(s("data_hex").unwrap_or_default()).unwrap_or_default(),
        };
        // le hachage lui-même, pas son hachage · the hash itself, not its hash
        check_eq(v, &format!("domain-hash[{}] {}", i, tag), &hex::encode(domain_hash(&tag, &data)), &s("sha256_hex").unwrap_or_default());
    }
}

fn run_merkle(text: &str, v: &mut Verdict) {
    for (i, case) in split_items(raw_after_key(text, "cases").first().copied().unwrap_or("[]")).iter().enumerate() {
        let leaves: Vec<String> = match raw_after_key(case, "leaves").first().and_then(|r| parse_json(r).ok()) {
            Some(Value::Arr(items)) => items.iter().filter_map(|x| x.as_str().map(str::to_string)).collect(),
            _ => Vec::new(),
        };
        let want_root = raw_after_key(case, "root").first().and_then(|r| parse_json(r).ok()).and_then(|x| x.as_str().map(str::to_string)).unwrap_or_default();
        let got_root = merkle::root_of(&leaves).map(|r| hex::encode(r)).unwrap_or_default();
        check_eq(v, &format!("merkle[{}].root", i), &got_root, &want_root);
        let proof_raw = raw_after_key(case, "proof").first().copied().unwrap_or("{}");
        let index = raw_after_key(proof_raw, "index").first().and_then(|r| parse_json(r).ok()).and_then(|x| x.as_int()).unwrap_or(0) as usize;
        let path: Vec<(String, String)> = match raw_after_key(proof_raw, "path").first().and_then(|r| parse_json(r).ok()) {
            Some(Value::Arr(items)) => items
                .iter()
                .map(|s| (s.get("side").and_then(|x| x.as_str()).unwrap_or("").to_string(), s.get("hash").and_then(|x| x.as_str()).unwrap_or("").to_string()))
                .collect(),
            _ => Vec::new(),
        };
        let got: Vec<(String, String)> = merkle::inclusion_proof(&leaves, index).map(|p| p.iter().map(|st| (match st.side { merkle::Side::Right => "R".to_string(), merkle::Side::Left => "L".to_string() }, hex::encode(st.hash))).collect()).unwrap_or_default();
        let same = got == path;
        v.push(&format!("merkle[{}].proof", i), same, if same { String::new() } else { format!("got {:?}, expected {:?}", got, path) });
        let steps: Vec<merkle::Step> = path.iter().map(|(side, hash)| merkle::Step { side: if side == "R" { merkle::Side::Right } else { merkle::Side::Left }, hash: hex32(hash) }).collect();
        v.push(&format!("merkle[{}].proof verifies", i), leaves.get(index).map(|l| merkle::verify_proof(l, &steps, &want_root)).unwrap_or(false), String::new());
        if !steps.is_empty() {
            let mut tampered = steps.clone();
            tampered[0].hash = [0u8; 32];
            v.push(&format!("merkle[{}].tampered path refused", i), !merkle::verify_proof(&leaves[index], &tampered, &want_root), String::new());
        }
    }
}

fn run_chain(text: &str, v: &mut Verdict) {
    let genesis = raw_after_key(text, "genesis_prev").first().and_then(|r| parse_json(r).ok()).and_then(|x| x.as_str().map(str::to_string)).unwrap_or_default();
    let mut prev = genesis.clone();
    let mut held_all = true;
    let mut detail = String::new();
    for (i, entry) in split_items(raw_after_key(text, "entries").first().copied().unwrap_or("[]")).iter().enumerate() {
        let Ok(obj) = parse_json(entry) else {
            held_all = false;
            detail = format!("entry {} is not strict JSON", i);
            break;
        };
        let want_prev = obj.get("prev").and_then(|x| x.as_str()).unwrap_or_default().to_string();
        let want_hash = obj.get("hash").and_then(|x| x.as_str()).unwrap_or_default().to_string();
        let body = match obj.get("body") {
            Some(b) => b.clone(),
            None => {
                held_all = false;
                detail = format!("entry {} without body", i);
                break;
            }
        };
        let got = entry_hash(&prev, &body);
        if got != want_hash || prev != want_prev {
            held_all = false;
            detail = format!("entry {}: got {} (prev {}), expected {} (prev {})", i, got, prev, want_hash, want_prev);
            break;
        }
        prev = want_hash;
    }
    v.push("chain.entries", held_all, detail);
    // le manifeste suit la même construction, domaine « manifest » · the manifest follows the same construction, "manifest" domain
    let body = parse_json(r#"{"v":2,"seg":1}"#).unwrap();
    check_eq(v, "chain.manifest domain differs from entry domain", &manifest_hash(&genesis, &body), &{
        let mut data = Vec::new();
        data.extend_from_slice(genesis.as_bytes());
        data.extend_from_slice(canonical_json(&body).as_bytes());
        hex::encode(domain_hash("manifest", &data))
    });
    let entry_dom = entry_hash(&genesis, &body);
    v.push("chain.manifest and entry domains are separated", manifest_hash(&genesis, &body) != entry_dom, String::new());
}

/// Les domaines d'identité GELÉS du format 2, épinglés octet pour octet · format 2's FROZEN identity domains, pinned byte for byte.
///
/// `triale-rotation-v1` et `triale-identity-entry-v1` portent une orthographe historique : ils sont signés dans la déclaration
/// de rotation ancrée au registre et chez l'autorité de temps. Les « corriger » casserait cette signature et diviserait les
/// implantations : cette épreuve refuse toute implantation qui les change, et prouve que la forme « corrigée » ne vérifie pas.
/// -----
/// `triale-rotation-v1` and `triale-identity-entry-v1` carry a historical spelling: they are signed in the rotation statement
/// anchored at the log and at the time authority. "Correcting" them would break that signature and split the implementations:
/// this check refuses any implementation that changes them, and proves the "corrected" form does not verify.
fn run_identity(text: &str, v: &mut Verdict) {
    let s = |k: &str| -> String { raw_after_key(text, k).first().and_then(|raw| parse_json(raw).ok()).and_then(|x| x.as_str().map(str::to_string)).unwrap_or_default() };
    // les octets du domaine, épinglés · the domain bytes, pinned
    check_eq(v, "identity.statement_domain", &hex::encode(STATEMENT_DOMAIN), &s("statement_domain_hex"));
    check_eq(v, "identity.entry_domain", &hex::encode(ENTRY_DOMAIN), &s("entry_domain_hex"));
    let type_now = raw_after_key(text, "statement_type").first().and_then(|raw| parse_json(raw).ok()).and_then(|x| x.as_str().map(str::to_string)).unwrap_or_default();
    check_eq(v, "identity.statement_type", "triale-rotation-statement/v1", &type_now);
    // la graine publique du vecteur (RFC 8032 n° 1) · the vector's public seed (RFC 8032 no. 1)
    let seed = hex32(&s("seed_hex"));
    // la déclaration de rotation : signature et empreinte reproduites sous le domaine gelé · the rotation statement: signature and hash reproduced under the frozen domain
    let statement_raw = raw_after_key(text, "statement").first().copied().unwrap_or("{}");
    let Ok(statement) = parse_json(statement_raw) else {
        v.push("identity.statement parses", false, "unparsable statement".into());
        return;
    };
    let frozen_msg = [STATEMENT_DOMAIN, canonical_json(&statement).as_bytes()].concat();
    check_eq(v, "identity.statement.sign", &hex::encode(ed25519_sign(&seed, &frozen_msg)), &s("statement_sig_hex"));
    let from = raw_after_key(statement_raw, "from").first().and_then(|raw| parse_json(raw).ok()).and_then(|x| x.as_str().map(str::to_string)).unwrap_or_default();
    let public = crate::identity::py_fromhex(&from).and_then(|p| <[u8; 32]>::try_from(p.as_slice()).ok()).unwrap_or([0u8; 32]);
    let sig = hex::decode(s("statement_sig_hex")).unwrap_or_default();
    let sig64 = <&[u8; 64]>::try_from(sig.as_slice()).unwrap_or(&[0u8; 64]);
    v.push("identity.statement.verify", ed25519_verify(&public, &frozen_msg, sig64), String::new());
    // la forme « corrigée » (triade-) NE VÉRIFIE PAS · the "corrected" form (triade-) DOES NOT VERIFY
    let corrected = [b"triade-rotation-v1\x00" as &[u8], canonical_json(&statement).as_bytes()].concat();
    v.push("identity.refuses the corrected spelling", !ed25519_verify(&public, &corrected, sig64), String::new());
    check_eq(v, "identity.statement_hash", &hex::encode(sha256(&frozen_msg)), &s("statement_hash_hex"));
    // l'entrée d'identité : vérifiée sous le domaine gelé, refusée sous la forme corrigée · the identity entry: verified under the frozen domain, refused under the corrected form
    let entry_raw = raw_after_key(text, "entry").first().copied().unwrap_or("{}");
    let Ok(entry) = parse_json(entry_raw) else {
        v.push("identity.entry parses", false, "unparsable entry".into());
        return;
    };
    let entry_sig = hex::decode(s("entry_sig_hex")).unwrap_or_default();
    let entry_sig64 = <&[u8; 64]>::try_from(entry_sig.as_slice()).unwrap_or(&[0u8; 64]);
    let entry_msg = [ENTRY_DOMAIN, canonical_json(&entry).as_bytes()].concat();
    check_eq(v, "identity.entry.sign", &hex::encode(ed25519_sign(&seed, &entry_msg)), &s("entry_sig_hex"));
    check_eq(v, "identity.entry_hash", &hex::encode(sha256(&entry_msg)), &s("entry_hash_hex"));
    let mut with_sig = entry.clone();
    if let Value::Obj(ref mut fields) = with_sig {
        fields.push(("sig".into(), Value::Str(s("entry_sig_hex"))));
    }
    v.push("identity.entry.check_signed holds", check_signed(&with_sig).is_empty(), check_signed(&with_sig).join("; "));
    let corrected_entry = [b"triade-identity-entry-v1\x00" as &[u8], canonical_json(&entry).as_bytes()].concat();
    v.push("identity.entry refuses the corrected spelling", !ed25519_verify(&public, &corrected_entry, entry_sig64), String::new());
}

/// Les vecteurs adversariaux — écrits indépendamment de la référence, hors du gel · the adversarial vectors — written independently of the reference, outside the freeze.
fn run_adversarial(dir: &Path, v: &mut Verdict) {
    let Some(path) = dir.parent().map(|p| p.join("adversarial").join("vectors.json")) else { return };
    let Ok(text) = std::fs::read_to_string(&path) else {
        v.push("adversarial vectors present", false, format!("{} unreadable", path.display()));
        return;
    };
    let s = |raw: &str, k: &str| raw_after_key(raw, k).first().and_then(|r| parse_json(r).ok()).and_then(|x| x.as_str().map(str::to_string));
    for (i, case) in split_items(raw_after_key(&text, "jcs").first().copied().unwrap_or("[]")).iter().enumerate() {
        let input_raw = raw_after_key(case, "input").first().copied().unwrap_or("");
        let name = s(case, "name").unwrap_or_else(|| format!("case {}", i));
        let label = format!("adversarial.jcs[{}] {}", i, name);
        match s(case, "refuse") {
            Some(kind) => {
                let got = parse_json(input_raw).map(|_| "accepted".to_string()).unwrap_or_else(|e| match e {
                    JsonError::Float => "float".into(),
                    JsonError::IntOutOfRange => "int".into(),
                    JsonError::LoneSurrogate => "surrogate".into(),
                    other => format!("other fault: {}", other),
                });
                check_eq(v, &label, &got, &kind);
            }
            None => match parse_json(input_raw) {
                Ok(value) => check_eq(v, &label, &canonical_json(&value), &s(case, "canonical").unwrap_or_default()),
                Err(e) => v.push(&label, false, format!("refused: {}", e)),
            },
        }
    }
    for (i, case) in split_items(raw_after_key(&text, "merkle").first().copied().unwrap_or("[]")).iter().enumerate() {
        let leaf = s(case, "leaf").unwrap_or_default();
        let root = s(case, "root").unwrap_or_default();
        let expect_verify = s(case, "expect").as_deref() == Some("verify");
        let steps: Vec<merkle::Step> = match raw_after_key(case, "path").first().and_then(|r| parse_json(r).ok()) {
            Some(Value::Arr(items)) => items.iter().map(|st| merkle::Step {
                side: if st.get("side").and_then(|x| x.as_str()) == Some("R") { merkle::Side::Right } else { merkle::Side::Left },
                // un hachage qui ne fait pas 32 octets devient zéros : la preuve ne se vérifiera pas — refusée, jamais une panne · a hash that is not 32 bytes becomes zeros: the proof will not verify — refused, never a crash
                hash: st.get("hash").and_then(|x| x.as_str()).and_then(|h| hex_decode32(h).ok()).unwrap_or([0u8; 32]),
            }).collect(),
            _ => Vec::new(),
        };
        let got = merkle::verify_proof(&leaf, &steps, &root);
        v.push(&format!("adversarial.merkle[{}] {}", i, s(case, "name").unwrap_or_default()), got == expect_verify,
               if got == expect_verify { String::new() } else { format!("verify={} but expected {}", got, if expect_verify { "verify" } else { "refuse" }) });
    }
}

/// Tient la suite sur un dossier de vecteurs · holds the suite over a vectors directory.
pub fn conformity_run(dir: &Path) -> Result<Verdict, String> {
    let read = |name: &str| -> Result<String, String> {
        std::fs::read_to_string(dir.join(name)).map_err(|e| format!("{}: {}", dir.join(name).display(), e))
    };
    let mut v = Verdict::default();
    run_crypto(&read("crypto.json")?, &mut v);
    run_jcs(&read("jcs.json")?, &mut v);
    run_domain_hash(&read("domain-hash.json")?, &mut v);
    run_merkle(&read("merkle.json")?, &mut v);
    run_chain(&read("chain.json")?, &mut v);
    run_identity(&read("identity.json")?, &mut v);
    run_adversarial(dir, &mut v);
    v.ok = v.checks.iter().all(|c| c.1);
    Ok(v)
}

/// Un condensé de 32 octets depuis l'hexadécimal · a 32-byte digest from hexadecimal.
pub fn hex_decode32(text: &str) -> Result<[u8; 32], String> {
    let bytes = hex::decode(text).map_err(|_| "expected hexadecimal".to_string())?;
    if bytes.len() != 32 {
        return Err(format!("{} bytes, 32 expected", bytes.len()));
    }
    let mut out = [0u8; 32];
    out.copy_from_slice(&bytes);
    Ok(out)
}
