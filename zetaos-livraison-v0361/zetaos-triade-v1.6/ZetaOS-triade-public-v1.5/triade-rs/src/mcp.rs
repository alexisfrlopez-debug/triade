//! Le serveur `triade-mcp` — le journal TRIADE exposé aux agents IA, **en lecture seule et sans
//! clé**, en Rust comme en Python : deux implantations, un seul protocole.
//!
//! DEUX ÈRES, UN SERVEUR · TWO ERAS, ONE SERVER
//!   - moderne (révision 2026-07-28) : sans état — chaque requête porte sa version et les
//!     capacités du client dans `params._meta`, la découverte passe par `server/discover`,
//!     chaque résultat porte `resultType` ;
//!   - héritée (2024-11-05 à 2025-11-25) : la poignée de main `initialize`, puis
//!     `notifications/initialized`, `ping`, `tools/list`, `tools/call`.
//!
//! LECTURE SEULE, SANS CLÉ · READ-ONLY, KEYLESS
//! Le serveur ne tient aucune clé : il n'ouvre jamais la graine de signature, l'enveloppe des
//! sessions ni leurs clés voilées ; sous le domicile il ne lit que le journal, la clé publique
//! et les reçus d'ancrage ([`read_allowed`] en fait la frontière, à la place de la garde du
//! processus Python) ; il n'écrit aucun fichier nulle part. Un journal à la queue coupée se
//! dit, ne se répare pas. La clé publique attendue peut être donnée par l'appelant : une
//! vérification n'est jamais liée à la seule parole du domicile.
//!
//! The server holds no key; under the home it reads only the journal, the public key and the
//! anchoring receipts ([`read_allowed`] is the boundary, in place of the Python process guard);
//! it writes no file anywhere. A torn journal is told, never repaired. An expected public key
//! may be given by the caller: a verification is never bound to the home's word alone.

use crate::journal;
use crate::json::{canonical_json, parse_json, Value};
use crate::rekor;
use crate::tsp;
use std::io::{BufRead, Write};
use std::path::{Path, PathBuf};

pub const MCP_NAME: &str = "triade-mcp";
pub const MCP_VERSION: &str = crate::VERSION;

pub const MODERN: &str = "2026-07-28";
pub const LEGACY: [&str; 4] = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"];
const META_VERSION: &str = "io.modelcontextprotocol/protocolVersion";
const META_CLIENT_CAPS: &str = "io.modelcontextprotocol/clientCapabilities";
const META_SERVER_INFO: &str = "io.modelcontextprotocol/serverInfo";

const PARSE_ERROR: i64 = -32700;
const INVALID_REQUEST: i64 = -32600;
const METHOD_NOT_FOUND: i64 = -32601;
const INVALID_PARAMS: i64 = -32602;
const UNSUPPORTED_PROTOCOL_VERSION: i64 = -32022;

const MAX_LINE: usize = 16 * 1024 * 1024;
const MAX_ENTRIES: i64 = 1000;
const MAX_OUTPUT: usize = 8 * 1024 * 1024;

// --------------------------------------------------------------------------------------- la frontière
/// Ce que le serveur lit sous le domicile — rien d'autre (la graine, l'enveloppe et les clés
/// voilées ne s'ouvrent jamais). · What the server reads under the home — nothing else (the
/// seed, the envelope and the wrapped keys never open).
pub fn read_allowed(rel: &str) -> bool {
    let parts: Vec<&str> = rel.split('/').collect();
    match parts.as_slice() {
        ["journal", "FORMAT"] | ["journal", "manifests.jl"] => true,
        ["journal", seg] => seg.starts_with("seg-") && seg.ends_with(".jl") && seg.len() == 15 && seg[4..12].chars().all(|c| c.is_ascii_digit()),
        ["keys", "identity.pub"] => true,
        ["anchors", "rekor.pem"] => true,
        ["anchors", "tsa", name] => name.ends_with(".json") && !name.starts_with('.') && name.chars().all(|c| c.is_ascii_alphanumeric() || matches!(c, '.' | '-' | '_')),
        ["anchors", "rekor", name] => name.ends_with(".json") && !name.starts_with('.') && name.chars().all(|c| c.is_ascii_alphanumeric() || matches!(c, '.' | '-' | '_')),
        _ => false,
    }
}

fn open_allowed(home: &Path, rel: &str) -> Result<String, String> {
    if !read_allowed(rel) {
        return Err(format!("le serveur ne tient aucune clé et ne lit que le journal : {} refusé · the server holds no key and reads the journal only: refusing {}", rel, rel));
    }
    std::fs::read_to_string(home.join(rel)).map_err(|e| format!("{} : {}", rel, e))
}

// ------------------------------------------------------------------------------ validations d'arguments
fn args_keys(args: &Value, allowed: &[&str]) -> Result<(), String> {
    if let Some(pairs) = args.as_obj() {
        let extra: Vec<&str> = pairs.iter().map(|(k, _)| k.as_str()).filter(|k| !allowed.contains(k)).collect();
        if !extra.is_empty() {
            let mut list = extra.to_vec();
            list.sort_unstable();
            let accepted = if allowed.is_empty() { "aucun argument accepté · no accepted argument".to_string() } else { allowed.join(", ") };
            return Err(format!("argument(s) inconnu(s) · unknown argument(s) {} — acceptés · accepted : {}", list.join(", "), accepted));
        }
    }
    Ok(())
}

fn str_field<'a>(v: &'a Value, key: &str) -> Result<&'a str, String> {
    v.get(key).and_then(|x| x.as_str()).ok_or_else(|| format!("le champ '{}' manque ou n'est pas une chaîne · field '{}' is missing or not a string", key, key))
}

fn int_field(v: &Value, key: &str) -> Result<i64, String> {
    v.get(key).and_then(|x| x.as_int()).ok_or_else(|| format!("le champ '{}' manque ou n'est pas un entier · field '{}' is missing or not an integer", key, key))
}

fn hex64(args: &Value, key: &str) -> Result<String, String> {
    let s = str_field(args, key)?;
    if s.len() != 64 || !s.chars().all(|c| c.is_ascii_digit() || (b'a'..=b'f').contains(&(c as u8))) {
        return Err(format!("{} : 64 caractères hexadécimaux minuscules attendus · {} must be 64 lowercase hex characters", key, key));
    }
    Ok(s.to_string())
}

fn pos_int(args: &Value, key: &str, min: i64) -> Result<i64, String> {
    let n = int_field(args, key)?;
    if n < min {
        return Err(format!("{} : entier ≥ {} attendu · {} must be an integer >= {}", key, min, key, min));
    }
    Ok(n)
}

fn optional_str(args: &Value, key: &str) -> Result<Option<String>, String> {
    match args.get(key) {
        None | Some(Value::Null) => Ok(None),
        Some(Value::Str(s)) if !s.is_empty() && s.len() <= 128 => Ok(Some(s.clone())),
        Some(_) => Err(format!("{} : chaîne non vide d'au plus 128 caractères attendue · {} must be a non-empty string of at most 128 characters", key, key)),
    }
}

fn sid_ok(s: &str) -> bool {
    (1..=64).contains(&s.len()) && s.chars().all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_')
}

fn decode_hex(s: &str) -> Result<Vec<u8>, String> {
    hex::decode(s).map_err(|_| "hexadécimal invalide · invalid hex".to_string())
}

// ------------------------------------------------------------------------------------------------ les outils
pub const TOOL_NAMES: [&str; 8] = [
    "journal_verify", "journal_status", "journal_read", "entry_proof", "verify_proof", "session_status", "verify_log_receipt", "verify_tsa_receipt",
];

fn tool_journal_verify(home: &Path, args: &Value) -> Result<Value, String> {
    args_keys(args, &["anchor", "expected_pubkey"])?;
    let mut bindings = journal::Bindings::default();
    if let Some(a) = args.get("anchor") {
        if a.as_obj().is_none() {
            return Err("anchor : objet {head_seq, head_hash, last_manifest_hash?} attendu · anchor must be an object {head_seq, head_hash, last_manifest_hash?}".into());
        }
        args_keys(a, &["head_seq", "head_hash", "last_manifest_hash"])?;
        let seq = pos_int(a, "head_seq", 0)?;
        let hash = hex64(a, "head_hash")?;
        bindings.against_head = Some((seq, hash));
        if let Some(mh) = a.get("last_manifest_hash") {
            if !matches!(mh, Value::Null) {
                bindings.against_manifest = Some(hex64(a, "last_manifest_hash")?);
            }
        }
    }
    let expected = match args.get("expected_pubkey") {
        None | Some(Value::Null) => None,
        Some(_) => Some(decode_hex(&hex64(args, "expected_pubkey")?)?.as_slice().try_into().map_err(|_| "expected_pubkey : 32 octets · 32 bytes".to_string())?),
    };
    bindings.expected_pubkey = expected;
    let rep = journal::verify_home_bound(home, &bindings)?;
    let pub_hex = journal::read_public_key(home)?.map(|k| hex::encode(k)).unwrap_or_default();
    let mut out = rep.to_value();
    if let Value::Obj(pairs) = &mut out {
        pairs.push(("public_key".into(), if pub_hex.is_empty() { Value::Null } else { Value::Str(pub_hex.clone()) }));
        pairs.push(("pinned_public_key".into(), match &bindings.expected_pubkey {
            Some(pk) => Value::Str(hex::encode(pk)),
            None => Value::Null,
        }));
    }
    Ok(out)
}

fn tool_journal_status(home: &Path, args: &Value) -> Result<Value, String> {
    args_keys(args, &[])?;
    let mut a = journal::anchor_value(home)?;
    if let Value::Obj(pairs) = &mut a {
        pairs.push(("format".into(), Value::Int(crate::FORMAT_VERSION)));
        let rdir = home.join("anchors").join("rekor");
        let count = std::fs::read_dir(&rdir)
            .map(|rd| rd.filter_map(|e| e.ok()).filter(|e| e.file_name().to_string_lossy().ends_with(".json")).count())
            .unwrap_or(0);
        pairs.push(("log_receipts".into(), Value::Int(count as i64)));
    }
    Ok(a)
}

fn tool_journal_read(home: &Path, args: &Value) -> Result<Value, String> {
    args_keys(args, &["since_seq", "limit", "stream", "type"])?;
    let since = match args.get("since_seq") {
        None | Some(Value::Null) => 0,
        Some(_) => pos_int(args, "since_seq", 0)?,
    };
    let limit = match args.get("limit") {
        None | Some(Value::Null) => 100,
        Some(_) => pos_int(args, "limit", 1)?.min(MAX_ENTRIES),
    };
    let stream = optional_str(args, "stream")?;
    let typ = optional_str(args, "type")?;
    let all = journal::entries(home).map_err(|e| format!("le journal ne se lit pas jusqu'au bout ({}) — une écriture coupée est soupçonnée ; le porteur la répare par 'triade' ; journal_verify la nomme · the journal could not be read to its end ({}) — a torn write is suspected; the holder repairs it with 'triade'; journal_verify names it", e, e))?;
    let mut out: Vec<Value> = Vec::new();
    let mut size = 0usize;
    let mut next_seq: Option<i64> = None;
    let mut truncated = false;
    for obj in &all {
        let seq = obj.get("seq").and_then(|v| v.as_int()).unwrap_or(0);
        if seq <= since {
            continue;
        }
        if let Some(s) = &stream {
            if obj.get("stream").and_then(|v| v.as_str()) != Some(s.as_str()) {
                continue;
            }
        }
        if let Some(t) = &typ {
            if obj.get("type").and_then(|v| v.as_str()) != Some(t.as_str()) {
                continue;
            }
        }
        size += canonical_json(obj).len();
        next_seq = Some(seq + 1);
        out.push(obj.clone());
        if out.len() as i64 >= limit || size >= MAX_OUTPUT {
            truncated = true;
            break;
        }
    }
    let (head_seq, head_hash) = journal::head(home)?;
    let count = out.len() as i64;
    Ok(Value::Obj(vec![
        ("entries".into(), Value::Arr(out)),
        ("count".into(), Value::Int(count)),
        ("next_seq".into(), match next_seq { Some(n) => Value::Int(n), None => Value::Null }),
        ("truncated".into(), Value::Bool(truncated)),
        ("head_seq".into(), Value::Int(head_seq)),
        ("head_hash".into(), Value::Str(head_hash)),
    ]))
}

fn tool_entry_proof(home: &Path, args: &Value) -> Result<Value, String> {
    args_keys(args, &["seq"])?;
    journal::proof(home, pos_int(args, "seq", 1)?)
}

fn tool_verify_proof(_home: &Path, args: &Value) -> Result<Value, String> {
    args_keys(args, &["proof", "expected_pubkey"])?;
    let proof = args.get("proof").ok_or("proof : l'objet rendu par entry_proof est attendu · proof must be the object returned by entry_proof")?;
    if proof.as_obj().is_none() {
        return Err("proof : l'objet rendu par entry_proof est attendu · proof must be the object returned by entry_proof".into());
    }
    for k in ["entry", "merkle_path", "manifest"] {
        if proof.get(k).is_none() {
            return Err(format!("proof : '{}' manque · proof is missing '{}'", k, k));
        }
    }
    let hex_pub = hex64(args, "expected_pubkey")?;
    let pk: [u8; 32] = decode_hex(&hex_pub)?.as_slice().try_into().map_err(|_| "expected_pubkey : 32 octets · 32 bytes".to_string())?;
    let errors = journal::verify_proof(proof, &pk);
    let seq = proof.get("entry").and_then(|e| e.get("seq")).and_then(|v| v.as_int()).unwrap_or(0);
    let hash = proof.get("entry").and_then(|e| e.get("hash")).and_then(|v| v.as_str()).unwrap_or_default().to_string();
    Ok(Value::Obj(vec![
        ("ok".into(), Value::Bool(errors.is_empty())),
        ("errors".into(), Value::Arr(errors.iter().map(|e| Value::Str(e.clone())).collect())),
        ("head_seq".into(), Value::Int(seq)),
        ("head_hash".into(), Value::Str(hash)),
        ("expected_pubkey".into(), Value::Str(hex_pub)),
    ]))
}

fn tool_session_status(home: &Path, args: &Value) -> Result<Value, String> {
    args_keys(args, &["sid"])?;
    let sid = str_field(args, "sid")?;
    if !sid_ok(sid) {
        return Err("sid : 1–64 caractères parmi lettres, chiffres, '-' et '_' · sid must be 1–64 characters among letters, digits, '-' and '_'".into());
    }
    let all = journal::entries(home).map_err(|e| format!("le journal ne se lit pas jusqu'au bout ({}) — une écriture coupée est soupçonnée · the journal could not be read to its end ({}) — a torn write is suspected", e, e))?;
    let mut exists = false;
    let mut first_seq: Option<i64> = None;
    let mut last_seq = 0i64;
    let mut created_at: Option<String> = None;
    let mut turns = 0i64;
    let mut checkpoints = 0i64;
    let mut last_checkpoint_seq: Option<i64> = None;
    let mut destroyed: Option<(String, i64, Value)> = None; // (ts, seq, certificat · certificate)
    let want = format!("ai:{}", sid);
    for obj in &all {
        if obj.get("stream").and_then(|v| v.as_str()) != Some(want.as_str()) {
            continue;
        }
        exists = true;
        let seq = obj.get("seq").and_then(|v| v.as_int()).unwrap_or(0);
        if first_seq.is_none() {
            first_seq = Some(seq);
        }
        last_seq = seq;
        match obj.get("type").and_then(|v| v.as_str()).unwrap_or_default() {
            "session.created" => created_at = obj.get("ts").and_then(|v| v.as_str()).map(str::to_string),
            "session.turn" => turns += 1,
            "session.checkpoint" => {
                checkpoints += 1;
                last_checkpoint_seq = Some(seq);
            }
            "session.key.destroyed" => {
                destroyed = Some((
                    obj.get("ts").and_then(|v| v.as_str()).unwrap_or_default().to_string(),
                    seq,
                    obj.get("payload").cloned().unwrap_or(Value::Null),
                ));
            }
            _ => {}
        }
    }
    let mut rec: Vec<(String, Value)> = vec![("sid".into(), Value::Str(sid.to_string())), ("exists".into(), Value::Bool(exists))];
    if let Some(s) = first_seq {
        rec.push(("first_seq".into(), Value::Int(s)));
    }
    if exists {
        rec.push(("last_seq".into(), Value::Int(last_seq)));
    }
    if let Some(t) = created_at {
        rec.push(("created_at".into(), Value::Str(t)));
        rec.push(("title_sealed".into(), Value::Bool(true)));
    }
    if turns > 0 {
        rec.push(("turns".into(), Value::Int(turns)));
    }
    if checkpoints > 0 {
        rec.push(("checkpoints".into(), Value::Int(checkpoints)));
        if let Some(s) = last_checkpoint_seq {
            rec.push(("last_checkpoint_seq".into(), Value::Int(s)));
        }
    }
    match destroyed {
        Some((ts, seq, cert)) => {
            rec.push(("key".into(), Value::Str("destroyed".into())));
            rec.push(("destroyed_at".into(), Value::Str(ts)));
            rec.push(("destroyed_seq".into(), Value::Int(seq)));
            rec.push(("erasure_certificate".into(), cert));
        }
        None => rec.push(("key".into(), if exists { Value::Str("absent".into()) } else { Value::Null })),
    }
    let (head_seq, head_hash) = journal::head(home)?;
    rec.push(("head_seq".into(), Value::Int(head_seq)));
    rec.push(("head_hash".into(), Value::Str(head_hash)));
    rec.push(("journal_verified".into(), Value::Bool(journal::verify_home(home)?.ok)));
    Ok(Value::Obj(rec))
}

fn tool_verify_log_receipt(home: &Path, args: &Value) -> Result<Value, String> {
    args_keys(args, &["seg", "rekor_url"])?;
    let rdir = home.join("anchors").join("rekor");
    let mut names: Vec<String> = std::fs::read_dir(&rdir)
        .map(|rd| {
            rd.filter_map(|e| e.ok())
                .map(|e| e.file_name().to_string_lossy().to_string())
                .filter(|n| {
                    n.len() == 17 && n.starts_with("seg-") && n.ends_with(".json") && n[4..12].chars().all(|c| c.is_ascii_digit())
                })
                .collect()
        })
        .unwrap_or_default();
    if names.is_empty() {
        return Err("aucun reçu du registre ne vit sous anchors/rekor/ de ce domicile · no transparency-log receipt lives under this home's anchors/rekor/".into());
    }
    names.sort();
    if let Some(Value::Int(seg)) = args.get("seg") {
        if *seg < 1 {
            return Err("seg : entier ≥ 1 attendu · seg must be an integer >= 1".into());
        }
        let want = format!("seg-{:08}.json", seg);
        if !names.contains(&want) {
            return Err(format!("aucun reçu pour le segment {} — reçus tenus · receipts held : {}", seg, names.join(", ")));
        }
        names = vec![want];
    }
    let url = match args.get("rekor_url") {
        None | Some(Value::Null) => rekor::DEFAULT_REKOR.to_string(),
        Some(Value::Str(u)) => u.clone(),
        Some(_) => return Err("rekor_url : chaîne attendue · rekor_url must be a string".into()),
    };
    if !rekor::log_url_ok(&url) {
        return Err("rekor_url : une URL https:// (http:// toléré en boucle locale seulement, pour un registre local) · rekor_url must be an https:// URL (http:// on loopback only, for a local log)".into());
    }
    let text = open_allowed(home, &format!("anchors/rekor/{}", names[0]))?;
    let receipt = parse_json(&text).map_err(|e| format!("le reçu n'est pas du JSON strict ({}) · the receipt is not strict JSON ({})", e, e))?;
    let pem = rekor::pinned_key(&home.join("anchors").join("rekor.pem"));
    let mh = receipt.get("manifest_hash").and_then(|v| v.as_str()).unwrap_or_default().to_string();
    let mut res = rekor::rekor_verify(&receipt, &mh, &url, pem.as_deref())?;
    if let Value::Obj(pairs) = &mut res {
        pairs.push(("seg".into(), receipt.get("seg").cloned().unwrap_or(Value::Null)));
        pairs.push(("manifest_hash".into(), Value::Str(mh)));
        pairs.push(("pinned_log_key".into(), Value::Bool(pem.is_some())));
    }
    Ok(res)
}

fn tool_verify_tsa_receipt(home: &Path, args: &Value) -> Result<Value, String> {
    args_keys(args, &["seg", "root_pem", "root_sha256"])?;
    let rdir = home.join("anchors").join("tsa");
    let mut names: Vec<String> = std::fs::read_dir(&rdir)
        .map(|rd| {
            rd.filter_map(|e| e.ok())
                .map(|e| e.file_name().to_string_lossy().to_string())
                .filter(|n| n.len() == 17 && n.starts_with("seg-") && n.ends_with(".json") && n[4..12].chars().all(|c| c.is_ascii_digit()))
                .collect()
        })
        .unwrap_or_default();
    if names.is_empty() {
        return Err("aucun reçu RFC 3161 ne vit sous anchors/tsa/ de ce domicile · no RFC 3161 receipt lives under this home's anchors/tsa/".into());
    }
    names.sort();
    match args.get("seg") {
        None | Some(Value::Null) => {}
        Some(Value::Int(seg)) if *seg >= 1 => {
            let want = format!("seg-{:08}.json", seg);
            if !names.contains(&want) {
                return Err(format!("aucun reçu pour le segment {} — reçus tenus · no receipt for segment {} — receipts held: {}", seg, seg, names.join(", ")));
            }
            names = vec![want];
        }
        Some(_) => return Err("seg : entier ≥ 1 attendu · seg must be an integer >= 1".into()),
    }
    // la racine vient de l'APPELANT, jamais du domicile : sans empreinte épinglée, la confiance ne se présume pas
    // the root comes from the CALLER, never from the home: without a pinned fingerprint, trust is not presumed
    let fp = match args.get("root_sha256") {
        None | Some(Value::Null) => None,
        Some(_) => Some(hex64(args, "root_sha256")?),
    };
    let mut roots: Vec<Vec<u8>> = Vec::new();
    match args.get("root_pem") {
        None | Some(Value::Null) => {}
        Some(Value::Str(pem)) if pem.contains("-----BEGIN CERTIFICATE-----") => roots.push(tsp::pem_to_der(pem)?),
        Some(_) => return Err("root_pem must hold a PEM certificate · root_pem doit tenir un certificat PEM".into()),
    }
    let text = open_allowed(home, &format!("anchors/tsa/{}", names[0]))?;
    let receipt = tsp::parse_receipt(&text)?;
    let kind_ok = receipt.get("kind").and_then(|v| v.as_str()) == Some("rfc3161");
    let mut raw = if kind_ok {
        let own = receipt.get("manifest_hash").and_then(|v| v.as_str()).ok_or("reçu : manifest_hash manque · receipt: manifest_hash is missing")?;
        let token_b64 = receipt.get("token_b64").and_then(|v| v.as_str()).ok_or("reçu : token_b64 manque · receipt: token_b64 is missing")?;
        let token = tsp::decode_b64(token_b64)?;
        let fingerprints: Vec<String> = fp.iter().cloned().collect();
        let pinned: Option<&[String]> = if fp.is_some() { Some(fingerprints.as_slice()) } else { None };
        tsp::verify_token(&token, &crate::primitives::sha256(own.as_bytes()), tsp::receipt_nonce(&receipt).as_deref(), &roots, pinned)?
    } else {
        tsp::Verdict::empty_pub(vec![tsp::E_KIND.into()])
    };
    if !roots.is_empty() && fp.is_none() {
        // une racine apportée sans empreinte épinglée : le certificat se vérifie, la confiance ne se présume pas ·
        // a root brought without a pinned fingerprint: the certificate verifies, trust is not presumed
        raw.ok = false;
        raw.errors.push(tsp::E_UNPINNED.into());
    }
    let tst = raw.tst.as_ref();
    let text_of = |v: Option<String>| v.map(Value::Str).unwrap_or(Value::Null);
    Ok(Value::Obj(vec![
        ("ok".into(), Value::Bool(raw.ok)),
        ("errors".into(), Value::Arr(raw.errors.iter().map(|e| Value::Str(e.clone())).collect())),
        ("unverified".into(), Value::Arr(raw.unverified.iter().map(|e| Value::Str(e.clone())).collect())),
        ("checks".into(), Value::Obj(raw.checks.iter().map(|(k, v)| (k.clone(), v.to_value())).collect())),
        ("seg".into(), receipt.get("seg").cloned().unwrap_or(Value::Null)),
        ("manifest_hash".into(), receipt.get("manifest_hash").cloned().unwrap_or(Value::Null)),
        ("url".into(), receipt.get("url").cloned().unwrap_or(Value::Null)),
        ("gen_time".into(), text_of(tst.map(|t| t.gen_time.clone()))),
        ("tsa".into(), text_of(tst.and_then(|t| t.tsa.as_ref()).map(hex::encode))),
        ("policy".into(), text_of(tst.map(|t| t.policy.clone()))),
        ("serial".into(), match tst.map(|t| t.serial.parse::<i64>()) {
            Some(Ok(n)) => Value::Int(n),
            Some(Err(_)) => Value::Str(tst.map(|t| t.serial.clone()).unwrap_or_default()),
            None => Value::Null,
        }),
        ("root_named_by_caller".into(), Value::Bool(!roots.is_empty() && fp.is_some())),
        ("signature_verified".into(), Value::Bool(raw.ok && fp.is_some())),
        ("network".into(), Value::Str("none — the token is verified here, nothing is asked of the authority".into())),
    ]))
}

// --------------------------------------------------------------------------------- la liste des outils
const SCHEMA_JOURNAL_VERIFY: &str = r#"{"type":"object","additionalProperties":false,"properties":{"anchor":{"type":"object","additionalProperties":false,"properties":{"head_seq":{"type":"integer","minimum":0},"head_hash":{"type":"string","pattern":"^[0-9a-f]{64}$"},"last_manifest_hash":{"type":"string","pattern":"^[0-9a-f]{64}$"}},"required":["head_seq","head_hash"],"description":"an external anchor published elsewhere: the journal must still reach it · une ancre externe publiée ailleurs : le journal doit l'atteindre encore"},"expected_pubkey":{"type":"string","pattern":"^[0-9a-f]{64}$","description":"the Ed25519 public key the seals MUST be signed with (64 hex) · la clé publique Ed25519 attendue des scellés (64 hex)"}}}"#;
const SCHEMA_EMPTY: &str = r#"{"type":"object","additionalProperties":false,"properties":{}}"#;
const SCHEMA_JOURNAL_READ: &str = r#"{"type":"object","additionalProperties":false,"properties":{"since_seq":{"type":"integer","minimum":0,"description":"entries after this sequence number · les entrées au-delà de ce numéro"},"limit":{"type":"integer","minimum":1,"maximum":1000,"description":"at most this many entries (default 100) · au plus tant d'entrées (100 par défaut)"},"stream":{"type":"string","description":"only this stream (e.g. system, ai:<sid>) · ce flux seul"},"type":{"type":"string","description":"only this entry type · ce type d'entrée seul"}}}"#;
const SCHEMA_ENTRY_PROOF: &str = r#"{"type":"object","additionalProperties":false,"properties":{"seq":{"type":"integer","minimum":1,"description":"the entry's sequence number · le numéro de l'entrée"}},"required":["seq"]}"#;
const SCHEMA_VERIFY_PROOF: &str = r#"{"type":"object","additionalProperties":false,"properties":{"proof":{"type":"object","description":"the object returned by entry_proof · l'objet rendu par entry_proof"},"expected_pubkey":{"type":"string","pattern":"^[0-9a-f]{64}$","description":"the Ed25519 public key the manifest MUST be signed with · la clé publique Ed25519 attendue du manifeste"}},"required":["proof","expected_pubkey"]}"#;
const SCHEMA_SESSION_STATUS: &str = r#"{"type":"object","additionalProperties":false,"properties":{"sid":{"type":"string","pattern":"^[A-Za-z0-9_-]{1,64}$","description":"the AI session's identifier · l'identifiant de la session IA"}},"required":["sid"]}"#;
const SCHEMA_VERIFY_LOG_RECEIPT: &str = r#"{"type":"object","additionalProperties":false,"properties":{"seg":{"type":"integer","minimum":1,"description":"the sealed segment whose receipt is proven (default: the latest) · le segment scellé dont le reçu est éprouvé (le dernier par défaut)"},"rekor_url":{"type":"string","description":"the transparency log's https URL (default: the public Sigstore Rekor log) · l'URL https du registre de transparence (par défaut : le registre public Rekor de Sigstore)"}}}"#;
const SCHEMA_VERIFY_TSA_RECEIPT: &str = r#"{"type":"object","additionalProperties":false,"properties":{"seg":{"type":"integer","minimum":1,"description":"the sealed segment whose receipt is proven (default: the latest) · le segment scellé dont le reçu est éprouvé (le dernier par défaut)"},"root_pem":{"type":"string","description":"the time authority's root certificate (PEM) the CALLER brings — the server presumes no root · le certificat racine de l'autorité de temps (PEM) que l'APPELANT apporte — le serveur ne présume aucune racine"},"root_sha256":{"type":"string","pattern":"^[0-9a-f]{64}$","description":"the SHA-256 fingerprint the CALLER pins for that root — the certificate brought must bear it · l'empreinte SHA-256 que l'APPELANT épingle pour cette racine — le certificat apporté doit la porter"}}}"#;

/// Les descriptions, bilingues · the descriptions, bilingual.
fn description(name: &str, lang: &str) -> &'static str {
    let fr = matches!(lang, "fr");
    match name {
        "journal_verify" if fr => "Revérifie tout le journal : chaîne des entrées, segments scellés (empreinte, bornes, racine de Merkle), manifestes et leurs signatures, ancre externe facultative. Rien n'est cru sur parole : un `expected_pubkey` lie la vérification à une identité choisie par l'appelant.",
        "journal_verify" => "Re-verifies the whole journal: the entries' chain, sealed segments (digest, bounds, Merkle root), manifests and their signatures, an optional external anchor. Nothing is believed on faith: an `expected_pubkey` binds the verification to an identity chosen by the caller.",
        "journal_status" if fr => "L'état du journal à publier hors de la machine : tête (numéro, hachage), hachage du dernier manifeste, nombre de scellés, clé publique, verdict de vérification, reçus du registre de transparence.",
        "journal_status" => "The journal's state to publish outside the machine: head (seq, hash), last manifest hash, seal count, public key, verification verdict, transparency-log receipts.",
        "journal_read" if fr => "Relit les entrées du journal dans l'ordre de la chaîne, avec `prev` et `hash` : chaque entrée se recompte. Les charges utiles des sessions IA sont scellées (chiffrées) : rien n'y paraît en clair. `next_seq` et `truncated` disent où reprendre.",
        "journal_read" => "Re-reads the journal's entries in chain order, with `prev` and `hash`: every entry can be recomputed. AI-session payloads are sealed (encrypted): nothing appears in the clear. `next_seq` and `truncated` tell where to resume.",
        "entry_proof" if fr => "La preuve d'inclusion d'UNE entrée d'un segment scellé : l'entrée, son chemin de Merkle, le manifeste signé de son segment et la chaîne des manifestes. C'est la divulgation sélective — un acte se prouve sans livrer le journal.",
        "entry_proof" => "The inclusion proof of ONE entry of a sealed segment: the entry, its Merkle path, its segment's signed manifest and the manifest chain. This is selective disclosure — an act is proven without delivering the journal.",
        "verify_proof" if fr => "Vérifie une preuve d'inclusion contre une clé publique attendue : hachage de l'entrée, chemin de Merkle jusqu'à la racine du manifeste, hachage du manifeste, signature. Calcul seul — aucun fichier, aucun journal n'est lu ; une preuve forgée échoue.",
        "verify_proof" => "Verifies an inclusion proof against an expected public key: entry hash, Merkle path up to the manifest root, manifest hash, signature. Computation only — no file, no journal is read; a forged proof fails.",
        "session_status" if fr => "Le squelette vérifiable d'une session IA, lu au journal seul : création, nombre de tours, points de reprise, destruction de clé et son certificat d'effacement (méthode, octets, support, résidu attendu), portée de relecture. Ni le clair ni une clé ne sortent jamais : le serveur n'en tient pas. C'est la preuve d'un effacement (RGPD art. 17) et la trace d'activité (AI Act art. 12).",
        "session_status" => "The verifiable skeleton of an AI session, read from the journal alone: creation, turn count, checkpoints, key destruction and its erasure certificate (method, bytes, medium, residue to expect), replay range. Neither plaintext nor a key ever leaves: the server holds none. This is the proof of an erasure (GDPR art. 17) and the activity trace (AI Act art. 12).",
        "verify_log_receipt" if fr => "Éprouve un reçu du journal de transparence de bout en bout : l'entrée est RELUE au registre, son hachage comparé au manifeste, sa preuve d'inclusion recalculée, le point de contrôle signé et l'estampille signée vérifiés à la clé du registre (épinglée si le domicile l'épingle). Lecture seule : rien n'est jamais déposé au registre par ce serveur. Ce seul outil ouvre le réseau.",
        "verify_log_receipt" => "Proves a transparency-log receipt end to end: the entry is RE-READ at the log, its hash compared to the manifest, its inclusion proof recomputed, the signed checkpoint and signed timestamp verified with the log's key (pinned if the home pins it). Read-only: this server never lays anything at the log. This tool alone opens the network.",
        "verify_tsa_receipt" if fr => "Éprouve un reçu RFC 3161 de l'autorité de temps, sans réseau : le jeton est relu, l'empreinte comparée à celle du hachage de manifeste, la chaîne rattachée à la racine que l'appelant apporte (`root_pem`) et dont l'empreinte est épinglée (`root_sha256`), la signature et le rejeu vérifiés. Sans racine apportée et épinglée, le reçu se lit et la confiance ne se présume pas. Ce seul outil ne lit ni ne touche le réseau.",
        "verify_tsa_receipt" => "Proves an RFC 3161 receipt of the time authority with no network: the token is re-read, its imprint compared to the manifest hash's, the chain bound to the root the CALLER brings (`root_pem`) and whose fingerprint is pinned (`root_sha256`), signature and replay verified. Without a root brought and pinned, the receipt is read and trust is not presumed. This tool alone neither reads nor touches the network.",
        _ if fr => "",
        _ => "",
    }
}

fn schema_of(name: &str) -> &'static str {
    match name {
        "journal_verify" => SCHEMA_JOURNAL_VERIFY,
        "journal_status" => SCHEMA_EMPTY,
        "journal_read" => SCHEMA_JOURNAL_READ,
        "entry_proof" => SCHEMA_ENTRY_PROOF,
        "verify_proof" => SCHEMA_VERIFY_PROOF,
        "session_status" => SCHEMA_SESSION_STATUS,
        "verify_log_receipt" => SCHEMA_VERIFY_LOG_RECEIPT,
        "verify_tsa_receipt" => SCHEMA_VERIFY_TSA_RECEIPT,
        _ => SCHEMA_EMPTY,
    }
}

fn open_world(name: &str) -> bool {
    name == "verify_log_receipt"
}

fn required_args(name: &str) -> Vec<String> {
    let schema = parse_json(schema_of(name)).expect("schéma figé · frozen schema");
    match schema.get("required") {
        Some(Value::Arr(items)) => items.iter().filter_map(|v| v.as_str()).map(str::to_string).collect(),
        _ => Vec::new(),
    }
}

pub fn tool_list(lang: &str) -> Value {
    Value::Arr(TOOL_NAMES
        .iter()
        .map(|n| {
            let open = open_world(n);
            Value::Obj(vec![
                ("name".into(), Value::Str(n.to_string())),
                ("description".into(), Value::Str(description(n, lang).to_string())),
                ("inputSchema".into(), parse_json(schema_of(n)).expect("schéma figé · frozen schema")),
                ("outputSchema".into(), parse_json(r#"{"type":"object"}"#).unwrap()),
                ("annotations".into(), Value::Obj(vec![
                    ("readOnlyHint".into(), Value::Bool(true)),
                    ("destructiveHint".into(), Value::Bool(false)),
                    ("idempotentHint".into(), Value::Bool(true)),
                    ("openWorldHint".into(), Value::Bool(open)),
                ])),
            ])
        })
        .collect())
}

fn instructions(lang: &str) -> &'static str {
    if lang == "fr" {
        "TRIADE — journal chaîné, scellé et signé. Ce serveur est en LECTURE SEULE et ne détient aucune clé : il ne lit que le journal d'un domicile, sa clé publique et ses reçus d'ancrage ; il n'écrit aucun fichier et ne dépose rien au registre de transparence. Les écritures (append, scellement, sessions, ancrage) appartiennent à la ligne de commande `triade`, au porteur du domicile. Pour vérifier un acte : journal_verify (tout le journal), entry_proof puis verify_proof (une entrée seule, contre une clé publique attendue), session_status (l'effacement d'une session IA), verify_log_receipt (un reçu du registre), verify_tsa_receipt (un reçu de l'autorité de temps, sans réseau). Un résultat `ok: false` ou `isError: true` se lit, ne se contourne pas."
    } else {
        "TRIADE — a chained, sealed and signed journal. This server is READ-ONLY and holds no key: it reads only one home's journal, its public key and its anchoring receipts; it writes no file and lays nothing at the transparency log. Writes (append, seal, sessions, anchoring) belong to the `triade` command line, the home's holder. To verify an act: journal_verify (the whole journal), entry_proof then verify_proof (one entry alone, against an expected public key), session_status (an AI session's erasure), verify_log_receipt (a log receipt), verify_tsa_receipt (a time-authority receipt, no network). An `ok: false` result or `isError: true` is read, never worked around."
    }
}

fn call_tool(home: &Path, name: &str, args: &Value) -> Result<Value, Value> {
    // une faute d'outil est une réponse d'exécution, jamais une faute de protocole · a tool fault is an execution answer, never a protocol fault
    let r = match name {
        "journal_verify" => tool_journal_verify(home, args),
        "journal_status" => tool_journal_status(home, args),
        "journal_read" => tool_journal_read(home, args),
        "entry_proof" => tool_entry_proof(home, args),
        "verify_proof" => tool_verify_proof(home, args),
        "session_status" => tool_session_status(home, args),
        "verify_log_receipt" => tool_verify_log_receipt(home, args),
        "verify_tsa_receipt" => tool_verify_tsa_receipt(home, args),
        _ => unreachable!("l'outil inconnu est refusé avant · the unknown tool is refused before"),
    };
    match r {
        Ok(v) => Ok(v),
        Err(msg) => Err(Value::Obj(vec![("error".into(), Value::Str(msg)), ("tool".into(), Value::Str(name.to_string()))])),
    }
}

// -------------------------------------------------------------------------------------------------- JSON-RPC
pub struct Rpc {
    pub code: i64,
    pub message: String,
    pub data: Option<Value>,
}

fn err(code: i64, message: &str) -> Rpc {
    Rpc { code, message: message.to_string(), data: None }
}

fn result(rid: &Value, mut result: Value, modern: bool) -> Value {
    if modern {
        if let Value::Obj(pairs) = &mut result {
            pairs.push(("resultType".into(), Value::Str("complete".into())));
            pairs.push(("_meta".into(), Value::Obj(vec![(META_SERVER_INFO.into(), Value::Obj(vec![("name".into(), Value::Str(MCP_NAME.into())), ("version".into(), Value::Str(MCP_VERSION.into()))]))])));
        }
    }
    Value::Obj(vec![
        ("jsonrpc".into(), Value::Str("2.0".into())),
        ("id".into(), rid.clone()),
        ("result".into(), result),
    ])
}

fn error_value(rid: Option<&Value>, code: i64, message: &str, data: Option<Value>) -> Value {
    let mut e = vec![("code".into(), Value::Int(code)), ("message".into(), Value::Str(message.to_string()))];
    if let Some(d) = data {
        e.push(("data".into(), d));
    }
    Value::Obj(vec![
        ("jsonrpc".into(), Value::Str("2.0".into())),
        ("id".into(), rid.cloned().unwrap_or(Value::Null)),
        ("error".into(), Value::Obj(e)),
    ])
}

fn valid_id(v: &Value) -> bool {
    matches!(v, Value::Str(_) | Value::Int(_))
}

/// Le serveur : un domicile, deux ères · the server: one home, two eras.
pub struct Server {
    home: PathBuf,
    lang: String,
    legacy_version: Option<String>,
}

impl Server {
    pub fn new(home: &Path, lang: &str) -> Result<Server, String> {
        let home = home.to_path_buf();
        // le domicile se vérifie dès le départ · the home is verified from the start
        journal::verify_home(&home)?;
        Ok(Server { home, lang: if lang == "fr" { "fr".into() } else { "en".into() }, legacy_version: None })
    }

    pub fn handle(&mut self, msg: &Value) -> Result<Option<Value>, Rpc> {
        if msg.as_obj().is_none() {
            return Err(err(INVALID_REQUEST, "invalid request: a JSON-RPC 2.0 object is expected, batching is not supported"));
        }
        let rid = msg.get("id").cloned();
        let Some(method) = msg.get("method").and_then(|m| m.as_str()) else {
            return Err(err(INVALID_REQUEST, "invalid request: jsonrpc must be '2.0' and method a string"));
        };
        if msg.get("jsonrpc").and_then(|v| v.as_str()) != Some("2.0") {
            return Err(err(INVALID_REQUEST, "invalid request: jsonrpc must be '2.0' and method a string"));
        }
        let rid = match rid {
            Some(Value::Null) => return Err(err(INVALID_REQUEST, "invalid request: id must not be null")),
            Some(v) if !valid_id(&v) => return Err(err(INVALID_REQUEST, "invalid request: id must be a string or an integer")),
            other => other,
        };
        let Some(rid) = rid else {
            return Ok(None); // une notification ne reçoit jamais de réponse · never answered
        };
        let params = msg.get("params").cloned().unwrap_or(Value::Obj(vec![]));
        if params.as_obj().is_none() {
            return Err(err(INVALID_PARAMS, "invalid params: params must be an object"));
        }
        // moderne si et seulement si la requête porte sa version par requête · modern if and only if the request carries its per-request version
        let modern = params.get("_meta").map(|m| m.as_obj().is_some() && m.get(META_VERSION).and_then(|v| v.as_str()).is_some()).unwrap_or(false) || method == "server/discover";
        self.dispatch(&rid, method, &params, modern)
    }

    fn dispatch(&mut self, rid: &Value, method: &str, params: &Value, modern: bool) -> Result<Option<Value>, Rpc> {
        if modern {
            self.modern_meta(params)?;
            match method {
                "server/discover" => Ok(Some(result(rid, Value::Obj(vec![
                    ("supportedVersions".into(), Value::Arr([MODERN].iter().chain(LEGACY.iter()).map(|s| Value::Str(s.to_string())).collect())),
                    ("capabilities".into(), parse_json(r#"{"tools":{"listChanged":false}}"#).unwrap()),
                    ("instructions".into(), Value::Str(instructions(&self.lang).to_string())),
                    ("ttlMs".into(), Value::Int(3_600_000)),
                    ("cacheScope".into(), Value::Str("public".into())),
                ]), true))),
                "tools/list" => Ok(Some(result(rid, Value::Obj(vec![("tools".into(), tool_list(&self.lang))]), true))),
                "tools/call" => self.call(rid, params, true),
                "ping" => Err(err(METHOD_NOT_FOUND, &format!("Method not found: {} (removed in {})", method, MODERN))),
                _ => Err(err(METHOD_NOT_FOUND, &format!("Method not found: {}", method))),
            }
        } else if method == "initialize" {
            let requested = params.get("protocolVersion").and_then(|v| v.as_str()).map(str::to_string);
            let chosen = requested.filter(|r| LEGACY.contains(&r.as_str())).unwrap_or_else(|| LEGACY[0].to_string());
            self.legacy_version = Some(chosen.clone());
            Ok(Some(Value::Obj(vec![
                ("jsonrpc".into(), Value::Str("2.0".into())),
                ("id".into(), rid.clone()),
                ("result".into(), Value::Obj(vec![
                    ("protocolVersion".into(), Value::Str(chosen)),
                    ("capabilities".into(), parse_json(r#"{"tools":{"listChanged":false}}"#).unwrap()),
                    ("serverInfo".into(), Value::Obj(vec![("name".into(), Value::Str(MCP_NAME.into())), ("version".into(), Value::Str(MCP_VERSION.into()))])),
                    ("instructions".into(), Value::Str(instructions(&self.lang).to_string())),
                ])),
            ])))
        } else if method == "ping" {
            // permis avant la poignée de main · allowed before the handshake
            Ok(Some(Value::Obj(vec![("jsonrpc".into(), Value::Str("2.0".into())), ("id".into(), rid.clone()), ("result".into(), Value::Obj(vec![]))])))
        } else if self.legacy_version.is_none() {
            Err(err(INVALID_PARAMS, &format!("invalid params: a request of protocol revision {} carries params._meta ('{}', '{}'); a legacy client sends 'initialize' first", MODERN, META_VERSION, META_CLIENT_CAPS)))
        } else if method == "tools/list" {
            Ok(Some(Value::Obj(vec![("jsonrpc".into(), Value::Str("2.0".into())), ("id".into(), rid.clone()), ("result".into(), Value::Obj(vec![("tools".into(), tool_list(&self.lang))]))])))
        } else if method == "tools/call" {
            self.call(rid, params, false)
        } else {
            Err(err(METHOD_NOT_FOUND, &format!("Method not found: {}", method)))
        }
    }

    fn modern_meta(&self, params: &Value) -> Result<(), Rpc> {
        let Some(meta) = params.get("_meta") else {
            return Err(err(INVALID_PARAMS, &format!("invalid params: params._meta must carry '{}' and '{}' (protocol revision {}); a legacy client sends 'initialize' first", META_VERSION, META_CLIENT_CAPS, MODERN)));
        };
        if meta.as_obj().is_none() || meta.get(META_VERSION).and_then(|v| v.as_str()).is_none() {
            return Err(err(INVALID_PARAMS, &format!("invalid params: params._meta must carry '{}' and '{}' (protocol revision {}); a legacy client sends 'initialize' first", META_VERSION, META_CLIENT_CAPS, MODERN)));
        }
        if meta.get(META_VERSION).and_then(|v| v.as_str()) != Some(MODERN) {
            return Err(Rpc { code: UNSUPPORTED_PROTOCOL_VERSION, message: "Unsupported protocol version".into(), data: Some(Value::Obj(vec![
                ("supported".into(), Value::Arr([MODERN].iter().chain(LEGACY.iter()).map(|s| Value::Str(s.to_string())).collect())),
                ("requested".into(), meta.get(META_VERSION).cloned().unwrap_or(Value::Null)),
            ])) });
        }
        if meta.get(META_CLIENT_CAPS).map(|c| c.as_obj().is_none()).unwrap_or(true) {
            return Err(err(INVALID_PARAMS, &format!("invalid params: params._meta must carry '{}'", META_CLIENT_CAPS)));
        }
        Ok(())
    }

    fn call(&mut self, rid: &Value, params: &Value, modern: bool) -> Result<Option<Value>, Rpc> {
        let name = params.get("name").and_then(|v| v.as_str()).ok_or_else(|| err(INVALID_PARAMS, "invalid params: tools/call needs a tool name"))?.to_string();
        if !TOOL_NAMES.contains(&name.as_str()) {
            return Err(err(INVALID_PARAMS, &format!("Unknown tool: {}", name)));
        }
        let args = params.get("arguments").cloned().unwrap_or(Value::Obj(vec![]));
        if args.as_obj().is_none() {
            return Err(err(INVALID_PARAMS, "invalid params: arguments must be an object"));
        }
        let missing: Vec<String> = required_args(&name)
            .into_iter()
            .filter(|k| args.get(k).is_none())
            .collect();
        if !missing.is_empty() {
            let content = Value::Obj(vec![
                ("error".into(), Value::Str(format!("missing required argument(s): {}", missing.join(", ")))),
                ("tool".into(), Value::Str(name.clone())),
            ]);
            return Ok(Some(result(rid, self.tool_result(&name, content, true), modern)));
        }
        let (content, is_error) = match call_tool(&self.home, &name, &args) {
            Ok(v) => (v, false),
            Err(e) => (e, true),
        };
        Ok(Some(result(rid, self.tool_result(&name, content, is_error), modern)))
    }

    fn tool_result(&self, name: &str, content: Value, is_error: bool) -> Value {
        let text = pretty_json(&content);
        let mut pairs = vec![
            ("content".to_string(), Value::Arr(vec![Value::Obj(vec![
                ("type".into(), Value::Str("text".into())),
                ("text".into(), Value::Str(text)),
            ])])),
            ("structuredContent".into(), content),
        ];
        if is_error {
            pairs.push(("isError".into(), Value::Bool(true)));
        }
        let _ = name;
        Value::Obj(pairs)
    }
}

/// La forme lisible d'une réponse (clés triées, retrait d'un espace, comme la référence Python).
/// A response's readable form (sorted keys, one-space indent, like the Python reference).
pub fn pretty_json(v: &Value) -> String {
    let mut out = String::new();
    write_pretty(v, 1, &mut out);
    out
}

fn write_pretty(v: &Value, indent: usize, out: &mut String) {
    match v {
        Value::Obj(pairs) if pairs.is_empty() => out.push_str("{}"),
        Value::Arr(items) if items.is_empty() => out.push_str("[]"),
        Value::Obj(pairs) => {
            out.push_str("{\n");
            let mut keys: Vec<&(String, Value)> = pairs.iter().collect();
            keys.sort_by(|a, b| a.0.encode_utf16().cmp(b.0.encode_utf16()));
            for (i, (k, val)) in keys.iter().enumerate() {
                out.push_str(&" ".repeat(indent));
                crate::json::escape_string(k, out);
                out.push_str(": ");
                write_pretty(val, indent + 1, out);
                if i + 1 < keys.len() {
                    out.push(',');
                }
                out.push('\n');
            }
            out.push_str(&" ".repeat(indent.saturating_sub(1)));
            out.push('}');
        }
        Value::Arr(items) => {
            out.push_str("[\n");
            for (i, item) in items.iter().enumerate() {
                out.push_str(&" ".repeat(indent));
                write_pretty(item, indent + 1, out);
                if i + 1 < items.len() {
                    out.push(',');
                }
                out.push('\n');
            }
            out.push_str(&" ".repeat(indent.saturating_sub(1)));
            out.push(']');
        }
        other => out.push_str(&canonical_json(other)),
    }
}

/// La boucle stdio : une ligne, une requête ; fin de fichier sur l'entrée → sortie propre.
/// The stdio loop: one line, one request; end of file on input → a clean exit.
pub fn serve(home: &Path, lang: &str) -> i32 {
    let mut server = match Server::new(home, lang) {
        Ok(s) => s,
        Err(e) => {
            eprintln!("triade-mcp : {}", e);
            return 1;
        }
    };
    let stdin = std::io::stdin();
    let stdout = std::io::stdout();
    let mut out = std::io::BufWriter::new(stdout.lock());
    loop {
        let mut line = String::new();
        let n = match stdin.lock().read_line(&mut line) {
            Ok(n) => n,
            Err(_) => return 0,
        };
        if n == 0 {
            return 0; // fin de fichier : le client ferme, le serveur sort · EOF: the client closes, the server exits
        }
        if line.len() > MAX_LINE {
            let _ = writeln!(out, "{}", canonical_json(&error_value(None, INVALID_REQUEST, &format!("request exceeds {} bytes", MAX_LINE), None)));
            let _ = out.flush();
            continue;
        }
        let text = line.trim();
        if text.is_empty() {
            continue; // une ligne vide n'est pas un message · an empty line is not a message
        }
        let msg = match parse_json(text) {
            Ok(m) => m,
            Err(_) => {
                let _ = writeln!(out, "{}", canonical_json(&error_value(None, PARSE_ERROR, "Parse error", None)));
                let _ = out.flush();
                continue;
            }
        };
        let rid = msg.get("id").cloned().filter(valid_id);
        match server.handle(&msg) {
            Ok(Some(resp)) => {
                let _ = writeln!(out, "{}", canonical_json(&resp));
                let _ = out.flush();
            }
            Ok(None) => {}
            Err(rpc) => {
                let _ = writeln!(out, "{}", canonical_json(&error_value(rid.as_ref(), rpc.code, &rpc.message, rpc.data)));
                let _ = out.flush();
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn obj(text: &str) -> Value {
        parse_json(text).unwrap()
    }

    #[test]
    fn the_boundary_reads_only_the_journal() {
        assert!(read_allowed("journal/FORMAT"));
        assert!(read_allowed("journal/manifests.jl"));
        assert!(read_allowed("journal/seg-00000001.jl"));
        assert!(read_allowed("keys/identity.pub"));
        assert!(read_allowed("anchors/rekor/seg-00000002.json"));
        assert!(read_allowed("anchors/rekor.pem"));
        assert!(read_allowed("anchors/tsa/seg-00000001.json"));
        assert!(!read_allowed("anchors/tsa/../identity.seed"));
        for refused in ["keys/identity.seed", "keys/kek.bin", "keys/sessions/x.wrapped", "journal/../keys/identity.seed", "anchors/rekor/../../keys/identity.seed", "journal/seg-1.jl", "other", ""] {
            assert!(!read_allowed(refused), "{} doit être refusé · must be refused", refused);
        }
    }

    #[test]
    fn the_list_names_eight_read_only_tools_and_opens_the_world_for_one_alone() {
        for lang in ["en", "fr"] {
            let tools = match tool_list(lang) { Value::Arr(t) => t, _ => panic!("une liste est attendue · a list is expected") };
            let names: Vec<&str> = tools.iter().filter_map(|t| t.get("name").and_then(|n| n.as_str())).collect();
            assert_eq!(names, TOOL_NAMES);
            assert_eq!(names.len(), 8);
            for t in &tools {
                let name = t.get("name").and_then(|n| n.as_str()).unwrap_or_default();
                let a = |k: &str| t.get("annotations").and_then(|x| x.get(k)).and_then(|v| match v { Value::Bool(b) => Some(*b), _ => None });
                assert_eq!(a("readOnlyHint"), Some(true), "{}", name);
                assert_eq!(a("destructiveHint"), Some(false), "{}", name);
                assert_eq!(a("openWorldHint"), Some(name == "verify_log_receipt"), "{}", name);
                assert!(t.get("description").and_then(|d| d.as_str()).map(|d| !d.is_empty()).unwrap_or(false));
            }
        }
    }

    #[test]
    fn the_pretty_form_matches_the_reference_style() {
        let v = obj(r#"{"b":1,"a":[1,2]}"#);
        assert_eq!(pretty_json(&v), "{\n \"a\": [\n  1,\n  2\n ],\n \"b\": 1\n}");
    }
}
