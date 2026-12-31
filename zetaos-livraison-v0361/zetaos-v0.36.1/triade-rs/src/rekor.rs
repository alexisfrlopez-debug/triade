//! Le client du registre de transparence (Rekor) — dépôt et vérification des reçus.
//!
//! `rekor_submit` dépose le hachage signé d'un manifeste au registre : le type `hashedrekord`
//! porte le condensé (SHA-512 du hachage de manifeste), la signature Ed25519ph du porteur et
//! sa clé publique. Le registre ne reçoit **aucun contenu** du journal. `rekor_verify` ne
//! croit rien sur parole : l'entrée est relue au registre, son hachage comparé au manifeste,
//! sa preuve d'inclusion recalculée (RFC 6962), la racine rattachée au point de contrôle
//! signé — par l'enveloppe jointe à la preuve, sinon par une preuve de cohérence jusqu'au
//! point de contrôle courant —, la signature du point de contrôle et l'estampille signée
//! vérifiées à la clé publique du registre (épinglée si le domicile l'épingle).
//! `offline_verify` éprouve le reçu seul : les preuves qu'il porte lui-même, sans réseau.
//!
//! Le dépôt (`rekor_submit`) est le geste du **porteur** : il lit la graine de signature et
//! écrit le reçu — le reste du binaire demeure en lecture seule et sans clé.
//!
//! -----
//!
//! The transparency-log client (Rekor) — laying and proving receipts.
//!
//! `rekor_submit` lays a manifest's signed hash at the log: the `hashedrekord` type carries the
//! digest (SHA-512 of the manifest hash), the holder's Ed25519ph signature and their public key.
//! The log receives **no content** from the journal. `rekor_verify` believes nothing on faith:
//! the entry is re-read at the log, its hash compared to the manifest, its inclusion proof
//! recomputed (RFC 6962), the root bound to the signed checkpoint — by the envelope joined to
//! the proof, else by a consistency proof up to the current checkpoint —, the checkpoint
//! signature and the signed timestamp verified with the log's public key (pinned when the home
//! pins it). `offline_verify` proves the receipt alone: the proofs it carries itself, no network.
//!
//! Submission (`rekor_submit`) is the **holder's** gesture: it reads the signing seed and writes
//! the receipt — the rest of the binary remains read-only and keyless.

use crate::json::{canonical_json, parse_json, Value};
use crate::primitives::{constant_time_eq, ed25519ph_sign, sha256, sha512};
use base64::engine::general_purpose::{STANDARD, URL_SAFE};
use base64::Engine as _;
use std::path::Path;
use std::time::{Duration, SystemTime, UNIX_EPOCH};

pub const DEFAULT_REKOR: &str = "https://rekor.sigstore.dev";
const API: &str = "/api/v1";

// ------------------------------------------------------------------------------------------ HTTP
fn http(method: &str, url: &str, data: Option<&[u8]>) -> Result<(u16, Vec<u8>), String> {
    // un code d'état n'est pas une panne : le corps se lit (la reprise du 409 l'exige) ·
    // a status code is not a failure: the body is read (the 409 recovery needs it)
    let agent = ureq::Agent::config_builder()
        .timeout_global(Some(Duration::from_secs(60)))
        .http_status_as_error(false)
        .build()
        .new_agent();
    let call = match method {
        "POST" => agent
            .post(url)
            .header("Accept", "application/json")
            .header("Content-Type", "application/json")
            .send(data.unwrap_or_default().to_vec()),
        _ => agent.get(url).header("Accept", "application/json").call(),
    };
    let mut res = call.map_err(|e| format!("injoignable · unreachable {} : {}", url, e))?;
    let status = res.status().as_u16();
    let buf = res.body_mut().read_to_vec().map_err(|e| format!("{} : {}", url, e))?;
    Ok((status, buf))
}

/// L'identifiant d'une entrée déjà déposée, cherché dans le corps du 409 (le registre le nomme).
/// An already-laid entry's identifier, searched in the 409's body (the log names it).
fn uuid_from_conflict(text: &str) -> Option<String> {
    let mut at = 0;
    while let Some(p) = text[at..].find("UUID ") {
        let start = at + p + 5;
        let hex: String = text[start..].chars().take_while(|c| c.is_ascii_hexdigit()).collect();
        if hex.len() >= 64 {
            return Some(hex);
        }
        at = start;
    }
    None
}

// ---------------------------------------------------------------------------------- base64, hex, temps
fn b64(data: &[u8]) -> String {
    STANDARD.encode(data)
}

fn b64_decode(text: &str) -> Result<Vec<u8>, String> {
    STANDARD.decode(text).map_err(|_| "base64 invalide · invalid base64".to_string())
}

/// Un hachage du registre : hexadécimal ou base64, l'un comme l'autre (le registre public sert
/// les preuves en hexadécimal alors que son interface les décrit en base64).
/// A log hash: hexadecimal or base64, either way (the public log serves proofs in hexadecimal
/// while its interface describes them in base64).
pub fn decode_hash(value: &str) -> Result<Vec<u8>, String> {
    if value.is_empty() {
        return Ok(Vec::new());
    }
    if value.len() % 2 == 0 && value.chars().all(|c| c.is_ascii_digit() || (b'a'..=b'f').contains(&(c as u8))) {
        return hex::decode(value).map_err(|e| e.to_string());
    }
    let pad = "=".repeat((4 - value.len() % 4) % 4);
    if value.contains('-') || value.contains('_') {
        URL_SAFE.decode(value.to_string() + &pad).map_err(|e| e.to_string())
    } else {
        STANDARD.decode(value.to_string() + &pad).map_err(|e| e.to_string())
    }
}

/// L'instant présent en UTC « AAAA-MM-JJTHH:MM:SSZ » (l'algorithme civil des jours, sans dépendance).
/// The present instant in UTC "YYYY-MM-DDTHH:MM:SSZ" (the civil-from-days algorithm, dependency-free).
pub fn utc_now_iso() -> String {
    let secs = SystemTime::now().duration_since(UNIX_EPOCH).unwrap_or_default().as_secs() as i64;
    let days = secs.div_euclid(86_400);
    let secs_of_day = secs.rem_euclid(86_400);
    let z = days + 719_468;
    let era = z.div_euclid(146_097);
    let doe = z.rem_euclid(146_097);
    let yoe = (doe - doe / 1460 + doe / 36_524 - doe / 146_096) / 365;
    let y = yoe + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = doy - (153 * mp + 2) / 5 + 1;
    let m = if mp < 10 { mp + 3 } else { mp - 9 };
    let y = if m <= 2 { y + 1 } else { y };
    format!(
        "{:04}-{:02}-{:02}T{:02}:{:02}:{:02}Z",
        y, m, d,
        secs_of_day / 3600,
        (secs_of_day % 3600) / 60,
        secs_of_day % 60
    )
}

// ------------------------------------------------------------------------------ RFC 6962 (arbres)
enum Digest {
    Sha256,
    Sha384,
    Sha512,
}

impl Digest {
    fn for_root(root: &[u8]) -> Result<Digest, String> {
        match root.len() {
            32 => Ok(Digest::Sha256),
            48 => Ok(Digest::Sha384),
            64 => Ok(Digest::Sha512),
            n => Err(format!("longueur de hachage du registre non tenue · unsupported log hash length {}", n)),
        }
    }

    fn hash(&self, data: &[u8]) -> Vec<u8> {
        use sha2::Digest as _;
        match self {
            Digest::Sha256 => sha2::Sha256::digest(data).to_vec(),
            Digest::Sha384 => sha2::Sha384::digest(data).to_vec(),
            Digest::Sha512 => sha2::Sha512::digest(data).to_vec(),
        }
    }
}

fn leaf_hash(data: &[u8], dg: &Digest) -> Vec<u8> {
    let mut v = vec![0u8];
    v.extend_from_slice(data);
    dg.hash(&v)
}

fn node_hash(left: &[u8], right: &[u8], dg: &Digest) -> Vec<u8> {
    let mut v = vec![1u8];
    v.extend_from_slice(left);
    v.extend_from_slice(right);
    dg.hash(&v)
}

/// La preuve d'inclusion (RFC 6962 §2.1.1 ; RFC 9162 §2.1.3) — l'algorithme que sigstore-python
/// tient en production contre le registre : chemin interne, puis bord droit.
/// The inclusion proof (RFC 6962 §2.1.1; RFC 9162 §2.1.3) — the algorithm sigstore-python holds
/// in production against the log: inner path, then right border.
pub fn verify_inclusion(leaf_data: &[u8], index: u64, tree_size: u64, proof: &[Vec<u8>], root: &[u8]) -> bool {
    if index >= tree_size || root.is_empty() {
        return false;
    }
    let Ok(dg) = Digest::for_root(root) else { return false };
    // bit_length : la position du bit le plus haut, comme la référence Python (RFC 9162 §2.1.3) ·
    // bit_length: the highest bit's position, like the Python reference (RFC 9162 §2.1.3)
    let split = index ^ (tree_size - 1);
    let inner = if split == 0 { 0 } else { 64 - split.leading_zeros() as usize };
    let border = (index >> inner).count_ones() as usize;
    if proof.len() != inner + border {
        return false;
    }
    if proof.iter().any(|h| h.len() != root.len()) {
        return false;
    }
    let mut r = leaf_hash(leaf_data, &dg);
    for i in 0..inner {
        r = if (index >> i) & 1 == 0 {
            node_hash(&r, &proof[i], &dg)
        } else {
            node_hash(&proof[i], &r, &dg)
        };
    }
    for h in &proof[inner..] {
        r = node_hash(h, &r, &dg);
    }
    constant_time_eq(&r, root)
}

/// La preuve de cohérence (RFC 9162 §2.1.4.2, algorithme littéral).
/// The consistency proof (RFC 9162 §2.1.4.2, the literal algorithm).
pub fn verify_consistency(first: u64, second: u64, root_first: &[u8], proof: &[Vec<u8>], root_second: &[u8]) -> bool {
    if second <= first || root_second.is_empty() {
        return false;
    }
    let Ok(dg) = Digest::for_root(root_second) else { return false };
    let mut path: Vec<Vec<u8>> = proof.to_vec();
    if path.is_empty() {
        return false;
    }
    if path.iter().any(|n| n.len() != root_second.len()) {
        return false;
    }
    if first & (first - 1) == 0 {
        path.insert(0, root_first.to_vec());
    }
    let (mut fn_, mut sn) = (first - 1, second - 1);
    while fn_ % 2 == 1 {
        fn_ >>= 1;
        sn >>= 1;
    }
    let (mut fr, mut sr) = (path[0].clone(), path[0].clone());
    for c in path.iter().skip(1) {
        if sn == 0 {
            return false;
        }
        if fn_ % 2 == 1 || fn_ == sn {
            fr = node_hash(c, &fr, &dg);
            sr = node_hash(c, &sr, &dg);
            if fn_ % 2 == 0 {
                loop {
                    fn_ >>= 1;
                    sn >>= 1;
                    if fn_ % 2 == 1 || fn_ == 0 {
                        break;
                    }
                }
            }
        } else {
            sr = node_hash(&sr, c, &dg);
        }
        fn_ >>= 1;
        sn >>= 1;
    }
    sn == 0 && constant_time_eq(&fr, root_first) && constant_time_eq(&sr, root_second)
}

// --------------------------------------------------------------------------- notes signées · signed notes
/// La clé publique Ed25519 en SPKI/PEM (pour `hashedrekord`).
/// The Ed25519 public key as SPKI/PEM (for `hashedrekord`).
pub fn ed25519_public_pem(pub_bytes: &[u8; 32]) -> String {
    let mut der = Vec::with_capacity(44);
    der.extend_from_slice(&hex::decode("302a300506032b6570032100").expect("hex fixe · fixed hex"));
    der.extend_from_slice(pub_bytes);
    let b = b64(&der);
    let mut out = String::from("-----BEGIN PUBLIC KEY-----\n");
    for chunk in b.as_bytes().chunks(64) {
        out.push_str(std::str::from_utf8(chunk).unwrap_or_default());
        out.push('\n');
    }
    out.push_str("-----END PUBLIC KEY-----\n");
    out
}

fn load_p256(pem: &str) -> Result<p256::ecdsa::VerifyingKey, String> {
    use p256::pkcs8::DecodePublicKey as _;
    p256::ecdsa::VerifyingKey::from_public_key_pem(pem.trim()).map_err(|e| format!("clé du registre illisible · unreadable log key: {}", e))
}

/// Vérifie la signature d'un point de contrôle (« origine\ntaille\nracine\n\n— signataire indice+DER »).
/// La signature est ECDSA P-256-SHA256 en DER, précédée de quatre octets d'indice ; l'indice se
/// recoupe (sans être fatal, comme la référence) au SHA-256 de la clé SPKI.
/// Verifies a checkpoint's signature ("origin\nsize\nroot\n\n— signer hint+DER"). The signature is
/// ECDSA P-256-SHA256 in DER, preceded by a four-byte hint; the hint is cross-checked (not fatally,
/// like the reference) against the SHA-256 of the SPKI key.
pub fn checkpoint_verify(message: &str, pem: &str) -> bool {
    use p256::ecdsa::signature::Verifier as _;
    use p256::pkcs8::EncodePublicKey as _;
    let lines: Vec<&str> = message.split('\n').collect();
    if lines.len() < 5 {
        return false;
    }
    let Ok(key) = load_p256(pem) else { return false };
    let msg = format!("{}\n{}\n{}\n", lines[0], lines[1], lines[2]);
    let Some(sigline) = lines.iter().find(|l| l.starts_with("\u{2014} ")) else { return false };
    let token = sigline.split(' ').next_back().unwrap_or_default();
    let Ok(raw) = b64_decode(token) else { return false };
    if raw.len() < 65 {
        return false;
    }
    let (hint, der) = raw.split_at(4);
    // l'indice de clé : recoupé, jamais fatal · the key hint: cross-checked, never fatal
    if let Ok(doc) = key.to_public_key_der() {
        let spki = doc.as_bytes();
        if &sha256(spki)[..4] != hint {
            return false;
        }
    }
    let Ok(sig) = p256::ecdsa::Signature::from_der(der) else { return false };
    key.verify(msg.as_bytes(), &sig).is_ok()
}

/// L'estampille signée de l'entrée : ECDSA sur l'enveloppe canonique {body, integratedTime, logID,
/// logIndex} (RFC 8785). `None` quand la bibliothèque ECDSA manque — ici elle ne manque jamais :
/// la voie Rust vérifie toujours.
/// The entry's signed timestamp: ECDSA over the canonical envelope {body, integratedTime, logID,
/// logIndex} (RFC 8785).
fn set_verify(pem: &str, body: &[u8], set_b64: &str, integrated_time: i64, log_id: &str, log_index: i64) -> bool {
    use p256::ecdsa::signature::Verifier as _;
    let Ok(key) = load_p256(pem) else { return false };
    let Ok(sig) = b64_decode(set_b64) else { return false };
    let Ok(sig) = p256::ecdsa::Signature::from_der(&sig) else { return false };
    let envelope = Value::Obj(vec![
        ("body".into(), Value::Str(b64(body))),
        ("integratedTime".into(), Value::Int(integrated_time)),
        ("logID".into(), Value::Str(log_id.to_string())),
        ("logIndex".into(), Value::Int(log_index)),
    ]);
    key.verify(canonical_json(&envelope).as_bytes(), &sig).is_ok()
}

// ------------------------------------------------------------------------------ la clé du registre
pub fn rekor_public_key(url: &str) -> Result<String, String> {
    let (status, body) = http("GET", &format!("{}{}/log/publicKey", url, API), None)?;
    if status != 200 {
        return Err(format!("clé publique · public key : HTTP {}", status));
    }
    let text = String::from_utf8_lossy(&body).trim().to_string();
    let pem = parse_json(&text).ok().and_then(|v| v.as_str().map(str::to_string)).unwrap_or(text);
    if !pem.contains("BEGIN PUBLIC KEY") {
        return Err("clé publique : réponse inattendue · unexpected answer".into());
    }
    Ok(pem)
}

pub fn pinned_key(path: &Path) -> Option<String> {
    std::fs::read_to_string(path).ok().and_then(|s| if s.trim().is_empty() { None } else { Some(s) })
}

/// https partout ; http seulement en boucle locale (un registre local d'épreuve).
/// https everywhere; http on loopback only (a local trial log).
pub fn log_url_ok(url: &str) -> bool {
    fn host_of(rest: &str) -> &str {
        let host = rest.split(['/', '?', '#']).next().unwrap_or_default();
        // le port se détache (l'hôte d'IPv6 garde ses crochets) · the port parts (IPv6's host keeps its brackets)
        match host.rsplit_once(':') {
            Some((h, port)) if !port.is_empty() && port.chars().all(|c| c.is_ascii_digit()) => h,
            _ => host,
        }
    }
    if let Some(rest) = url.strip_prefix("https://") {
        return !host_of(rest).is_empty();
    }
    if let Some(rest) = url.strip_prefix("http://") {
        return matches!(host_of(rest), "127.0.0.1" | "localhost" | "[::1]");
    }
    false
}

// ------------------------------------------------------------------------------- le dépôt · submission
/// Dépose le hachage signé d'un manifeste au registre (le geste du porteur : la graine se lit ici).
/// `manifest_hash` : 64 hex ; `pubkey_hex` : la clé publique Ed25519 en hex ; `seed` : la graine.
/// Lays a manifest's signed hash at the log (the holder's gesture: the seed is read here).
pub fn rekor_submit(manifest_hash: &str, pubkey_hex: &str, seed: &[u8; 32], url: &str) -> Result<Value, String> {
    let hash = hex::decode(manifest_hash).map_err(|_| "hachage de manifeste : 64 hex attendus · manifest hash: 64 hex expected".to_string())?;
    let pub_bytes = hex::decode(pubkey_hex).map_err(|_| "clé publique : 64 hex attendus · public key: 64 hex expected".to_string())?;
    let pub_bytes: [u8; 32] = pub_bytes.as_slice().try_into().map_err(|_| "clé publique : 32 octets · public key: 32 bytes".to_string())?;
    let pem = ed25519_public_pem(&pub_bytes);
    // le registre exige des clés Ed25519 la variante préhachée : Ed25519ph sur SHA-512 (RFC 8032 §5.1)
    let sig = ed25519ph_sign(seed, &hash).map_err(|e| e.to_string())?;
    let payload = Value::Obj(vec![
        ("apiVersion".into(), Value::Str("0.0.1".into())),
        ("kind".into(), Value::Str("hashedrekord".into())),
        (
            "spec".into(),
            Value::Obj(vec![
                ("data".into(), Value::Obj(vec![("hash".into(), Value::Obj(vec![
                    ("algorithm".into(), Value::Str("sha512".into())),
                    ("value".into(), Value::Str(hex::encode(sha512(&hash)))),
                ]))])),
                ("signature".into(), Value::Obj(vec![
                    ("content".into(), Value::Str(b64(&sig))),
                    ("publicKey".into(), Value::Obj(vec![("content".into(), Value::Str(b64(pem.as_bytes())))])),
                ])),
            ]),
        ),
    ]);
    let body = canonical_json(&payload).into_bytes();
    let (status, text) = http("POST", &format!("{}{}/log/entries", url, API), Some(&body))?;
    if status == 409 {
        // déjà déposé (le même manifeste) : l'entrée se relit · already laid: the entry is re-read
        let text_str = String::from_utf8_lossy(&text).to_string();
        let uuid = uuid_from_conflict(&text_str)
            .ok_or_else(|| "dépôt : HTTP 409 sans l'identifiant de l'entrée · submission: HTTP 409 without the entry's identifier".to_string())?;
        return rekor_read_entry(&uuid, url);
    }
    if !(200..=201).contains(&status) {
        return Err(format!("dépôt · submission : HTTP {} : {}", status, String::from_utf8_lossy(&text[..text.len().min(200)])));
    }
    let text = String::from_utf8_lossy(&text).to_string();
    let mut entry = parse_json(&text).map_err(|e| format!("dépôt : la réponse n'est pas du JSON strict ({}) · submission: not strict JSON", e))?;
    if entry.get("body").is_none() {
        if let Some(v) = entry.as_obj().and_then(|o| o.first()).map(|(_, v)| v.clone()) {
            entry = v;
        }
    }
    if entry.get("verification").is_none() || entry.get("body").is_none() {
        return Err("dépôt : la réponse du registre ne porte pas de reçu · submission: the log's answer carries no receipt".into());
    }
    Ok(with_meta(entry, url))
}

fn rekor_read_entry(uuid: &str, url: &str) -> Result<Value, String> {
    let (status, text) = http("GET", &format!("{}{}/log/entries/{}", url, API, uuid), None)?;
    if status != 200 {
        return Err(format!("relire l'entrée · re-reading the entry : HTTP {}", status));
    }
    let parsed = parse_json(&String::from_utf8_lossy(&text)).map_err(|e| format!("relecture : JSON strict attendu ({})", e))?;
    let entry = if parsed.get("body").is_some() {
        parsed.clone()
    } else if let Some((_, v)) = parsed.as_obj().and_then(|o| o.first().cloned()) {
        v
    } else {
        return Err("relecture : entrée illisible · unreadable entry".into());
    };
    Ok(with_meta(entry, url))
}

fn with_meta(mut entry: Value, url: &str) -> Value {
    if let Value::Obj(pairs) = &mut entry {
        pairs.push(("received_at".into(), Value::Str(utc_now_iso())));
        pairs.push(("log_url".into(), Value::Str(url.to_string())));
    }
    entry
}

// --------------------------------------------------------------------------- la vérification · proving
fn str_of(v: Option<&Value>) -> String {
    v.and_then(|x| x.as_str()).unwrap_or_default().to_string()
}

fn int_of(v: Option<&Value>) -> i64 {
    v.and_then(|x| x.as_int()).unwrap_or(0)
}

struct Checks {
    hash_matches: Option<bool>,
    inclusion_proof: Option<bool>,
    checkpoint_signature: Option<bool>,
    checkpoint_binds_root: Option<bool>,
    consistency: Option<bool>,
    signed_entry_timestamp: Option<bool>,
}

impl Checks {
    fn to_value(&self, unverified: &[String]) -> Value {
        let mut pairs: Vec<(String, Value)> = Vec::new();
        for (k, v) in [
            ("hash_matches", self.hash_matches),
            ("inclusion_proof", self.inclusion_proof),
            ("checkpoint_signature", self.checkpoint_signature),
            ("checkpoint_binds_root", self.checkpoint_binds_root),
            ("consistency", self.consistency),
            ("signed_entry_timestamp", self.signed_entry_timestamp),
        ] {
            if let Some(b) = v {
                pairs.push((k.into(), Value::Bool(b)));
            }
        }
        let mut out = Value::Obj(pairs);
        if !unverified.is_empty() {
            if let Value::Obj(pairs) = &mut out {
                pairs.push(("unverified_listed".into(), Value::Arr(unverified.iter().map(|s| Value::Str(s.clone())).collect())));
            }
        }
        out
    }
}

/// Relit le reçu au registre et le vérifie de bout en bout (réseau en lecture seule).
/// Re-reads the receipt at the log and proves it end to end (read-only network).
pub fn rekor_verify(receipt: &Value, expected_manifest_hash: &str, url: &str, pem: Option<&str>) -> Result<Value, String> {
    let url = if url.is_empty() { str_of(receipt.get("log_url")) } else { url.to_string() };
    let url = if url.is_empty() { DEFAULT_REKOR.to_string() } else { url };
    let mut errors: Vec<String> = Vec::new();
    let mut unverified: Vec<String> = Vec::new();
    let ip = receipt.get("verification").and_then(|v| v.get("inclusionProof")).cloned().unwrap_or(Value::Null);
    let log_index = int_of(receipt.get("logIndex").or_else(|| ip.get("logIndex")));
    if log_index == 0 && receipt.get("logIndex").is_none() {
        return Ok(fail("reçu sans logIndex · receipt without logIndex"));
    }
    let tree_id = str_of(receipt.get("logID"));
    // 0. l'entrée est relue au registre · the entry is re-read at the log
    let mut q = format!("{}{}/log/entries?logIndex={}", url, API, log_index);
    if !tree_id.is_empty() {
        q.push_str(&format!("&logID={}", tree_id));
    }
    let (status, body) = match http("GET", &q, None) {
        Ok(x) => x,
        Err(e) => return Ok(fail(&format!("entrée illisible au registre · entry not readable at the log: {}", e))),
    };
    if status != 200 {
        return Ok(fail(&format!("entrée absente du registre (HTTP {}) · entry not found at the log (HTTP {})", status, status)));
    }
    let parsed = parse_json(&String::from_utf8_lossy(&body)).map_err(|e| format!("registre : JSON strict attendu ({})", e))?;
    let Some((uuid, entry)) = parsed.as_obj().and_then(|o| o.first()).map(|(k, v)| (k.clone(), v.clone())) else {
        return Ok(fail("entrée absente du registre · entry absent from the log"));
    };
    let body_b64 = str_of(entry.get("body"));
    let raw = b64_decode(&body_b64).map_err(|e| format!("corps de l'entrée : {}", e))?;
    let verification = entry.get("verification").cloned().unwrap_or(Value::Null);
    let ip = verification.get("inclusionProof").cloned().unwrap_or(Value::Null);
    let mut checks = Checks { hash_matches: None, inclusion_proof: None, checkpoint_signature: None, checkpoint_binds_root: None, consistency: None, signed_entry_timestamp: None };
    // 1. le corps de l'entrée porte NOTRE hachage · the entry body carries OUR hash
    let spec_hash = parse_json(&String::from_utf8_lossy(&raw)).ok()
        .and_then(|v| v.get("spec").cloned())
        .and_then(|s| s.get("data").cloned())
        .and_then(|d| d.get("hash").cloned())
        .and_then(|h| h.get("value").cloned())
        .and_then(|x| x.as_str().map(str::to_string))
        .unwrap_or_default();
    let expected_digest = if expected_manifest_hash.is_empty() {
        String::new()
    } else {
        hex::encode(sha512(&hex::decode(expected_manifest_hash).unwrap_or_default()))
    };
    checks.hash_matches = Some(spec_hash == expected_digest);
    if !checks.hash_matches.unwrap_or(false) {
        errors.push("le hachage consigné n'est pas celui du manifeste · the logged hash is not the manifest's".into());
    }
    // 2. preuve d'inclusion jusqu'à la racine du moment · inclusion proof up to the root of the moment
    let root = decode_hash(&str_of(ip.get("rootHash")))?;
    let proof: Vec<Vec<u8>> = match ip.get("hashes") {
        Some(Value::Arr(items)) => items.iter().filter_map(|h| h.as_str()).map(|h| decode_hash(h).unwrap_or_default()).collect(),
        _ => Vec::new(),
    };
    checks.inclusion_proof = Some(
        !ip.as_obj().map(|o| o.is_empty()).unwrap_or(true)
            && verify_inclusion(&raw, int_of(ip.get("logIndex")) as u64, int_of(ip.get("treeSize")) as u64, &proof, &root),
    );
    if !checks.inclusion_proof.unwrap_or(false) {
        errors.push("la preuve d'inclusion n'atteint pas la racine consignée · inclusion proof does not reach the logged root".into());
    }
    // 3. la racine se rattache à un point de contrôle signé · the root binds to a signed checkpoint
    let pem = match pem.map(str::to_string).filter(|p| !p.trim().is_empty()) {
        Some(p) => p,
        None => match rekor_public_key(&url) {
            Ok(p) => p,
            Err(e) => return Ok(fail(&format!("la clé publique du registre est illisible : {}", e))),
        },
    };
    let envelope = ip.get("checkpoint").cloned().unwrap_or(Value::Null);
    let env_text = match &envelope {
        Value::Obj(_) => str_of(envelope.get("envelope")),
        Value::Str(s) => s.clone(),
        _ => String::new(),
    };
    if !env_text.is_empty() {
        checks.checkpoint_signature = Some(checkpoint_verify(&env_text, &pem));
        let lines: Vec<&str> = env_text.split('\n').collect();
        let cp_root = lines.get(2).map(|l| decode_hash(l).unwrap_or_default()).unwrap_or_default();
        let cp_size: i64 = lines.get(1).and_then(|l| l.trim().parse().ok()).unwrap_or(-1);
        checks.checkpoint_binds_root = Some(!root.is_empty() && cp_root == root && cp_size == int_of(ip.get("treeSize")));
        if !checks.checkpoint_signature.unwrap_or(false) {
            errors.push("le point de contrôle joint n'est pas signé par la clé du registre · the joined checkpoint is not signed by the log's key".into());
        }
        if !checks.checkpoint_binds_root.unwrap_or(false) {
            errors.push("le point de contrôle joint ne lie pas la racine d'inclusion · the joined checkpoint does not bind the inclusion root".into());
        }
    } else {
        let (st, sbody) = match http("GET", &format!("{}{}/log", url, API), None) {
            Ok(x) => x,
            Err(e) => return Ok(fail(&format!("point de contrôle illisible · checkpoint unreadable: {}", e))),
        };
        if st != 200 {
            return Ok(fail(&format!("point de contrôle illisible (HTTP {}) · checkpoint unreadable", st)));
        }
        let tree = parse_json(&String::from_utf8_lossy(&sbody)).map_err(|e| format!("point de contrôle : {}", e))?;
        let shards = match tree.get("inactiveShards") {
            Some(Value::Arr(items)) => items.clone(),
            _ => Vec::new(),
        };
        let shard = if tree_id.is_empty() || str_of(tree.get("treeID")) == tree_id {
            tree.clone()
        } else {
            shards.into_iter().find(|x| str_of(x.get("treeID")) == tree_id).unwrap_or(Value::Null)
        };
        if shard.as_obj().is_none() {
            return Ok(fail(&format!("l'éclat {} n'est pas publié par le registre · shard {} not published by the log", tree_id, tree_id)));
        }
        checks.checkpoint_signature = Some(checkpoint_verify(&str_of(shard.get("signedTreeHead")), &pem));
        if !checks.checkpoint_signature.unwrap_or(false) {
            errors.push("le point de contrôle n'est pas signé par la clé du registre · the checkpoint is not signed by the log's key".into());
        }
        let root_now = decode_hash(&str_of(shard.get("rootHash")))?;
        let size_now = int_of(shard.get("treeSize"));
        if !ip.as_obj().map(|o| o.is_empty()).unwrap_or(true) && int_of(ip.get("treeSize")) == size_now {
            checks.consistency = Some(!root.is_empty() && constant_time_eq(&root, &root_now));
        } else if !ip.as_obj().map(|o| o.is_empty()).unwrap_or(true) {
            let mut pq = format!("{}{}/log/proof?firstSize={}&lastSize={}", url, API, int_of(ip.get("treeSize")), size_now);
            let tid = str_of(shard.get("treeID"));
            if !tid.is_empty() {
                pq.push_str(&format!("&treeID={}", tid));
            }
            let proof = match http("GET", &pq, None) {
                Ok((s, b)) if s == 200 => parse_json(&String::from_utf8_lossy(&b))
                    .ok()
                    .and_then(|v| v.get("hashes").cloned())
                    .map(|h| match h {
                        Value::Arr(items) => items.iter().filter_map(|x| x.as_str()).map(|s| decode_hash(s).unwrap_or_default()).collect::<Vec<_>>(),
                        _ => Vec::new(),
                    })
                    .unwrap_or_default(),
                Ok((s, _)) => return Ok(fail(&format!("preuve de cohérence illisible (HTTP {}) · consistency proof unreadable", s))),
                Err(e) => return Ok(fail(&format!("preuve de cohérence illisible · consistency proof unreadable: {}", e))),
            };
            checks.consistency = Some(verify_consistency(int_of(ip.get("treeSize")) as u64, size_now as u64, &root, &proof, &root_now));
        } else {
            checks.consistency = Some(false);
        }
        if !checks.consistency.unwrap_or(false) {
            errors.push("la racine d'inclusion ne se lie pas au point de contrôle signé · the inclusion root does not bind to the signed checkpoint".into());
        }
    }
    // 4. l'estampille signée de l'entrée · the entry's signed timestamp
    let set_ok = set_verify(&pem, &raw, &str_of(verification.get("signedEntryTimestamp")), int_of(entry.get("integratedTime")), &str_of(entry.get("logID")), int_of(entry.get("logIndex").or(Some(&Value::Int(log_index)))));
    checks.signed_entry_timestamp = Some(set_ok);
    if !set_ok {
        unverified.push("signed_entry_timestamp : l'entrée fut signée par une clé depuis remplacée (le trousseau TUF du registre serait requis) — l'inclusion et le point de contrôle tiennent · the entry was signed by a key since rotated (the log's TUF keyring is needed) — inclusion and checkpoint stand".into());
    }
    let ok = errors.is_empty() && [checks.hash_matches, checks.inclusion_proof, checks.checkpoint_binds_root, checks.consistency, checks.signed_entry_timestamp]
        .iter()
        .filter_map(|c| *c)
        .all(|b| b);
    Ok(Value::Obj(vec![
        ("ok".into(), Value::Bool(ok)),
        ("checks".into(), checks.to_value(&unverified)),
        ("errors".into(), Value::Arr(errors.iter().map(|e| Value::Str(e.clone())).collect())),
        ("unverified".into(), Value::Arr(unverified.iter().map(|s| Value::Str(s.clone())).collect())),
        ("integrated_time".into(), Value::Int(int_of(entry.get("integratedTime")))),
        ("uuid".into(), Value::Str(uuid)),
    ]))
}

fn fail(msg: &str) -> Value {
    Value::Obj(vec![
        ("ok".into(), Value::Bool(false)),
        ("checks".into(), Value::Obj(vec![])),
        ("errors".into(), Value::Arr(vec![Value::Str(msg.to_string())])),
        ("unverified".into(), Value::Arr(vec![])),
    ])
}

/// Éprouve le reçu **seul** : les preuves qu'il porte (inclusion, enveloppe de point de contrôle,
/// estampille signée), sans jamais toucher le réseau. Une entrée déjà lue se prouve donc hors ligne.
/// Proves the receipt **alone**: the proofs it carries (inclusion, checkpoint envelope, signed
/// timestamp), never touching the network. An already-read entry is thus proven offline.
pub fn offline_verify(receipt: &Value, expected_manifest_hash: &str, pem: Option<&str>) -> Result<Value, String> {
    let mut errors: Vec<String> = Vec::new();
    let mut unverified: Vec<String> = Vec::new();
    let body_b64 = str_of(receipt.get("body"));
    let raw = b64_decode(&body_b64).map_err(|e| format!("corps de l'entrée · entry body: {}", e))?;
    let verification = receipt.get("verification").cloned().unwrap_or(Value::Null);
    let ip = verification.get("inclusionProof").cloned().unwrap_or(Value::Null);
    let mut checks = Checks { hash_matches: None, inclusion_proof: None, checkpoint_signature: None, checkpoint_binds_root: None, consistency: None, signed_entry_timestamp: None };
    // 1. le corps porte le hachage attendu · the body carries the expected hash
    let spec_hash = parse_json(&String::from_utf8_lossy(&raw)).ok()
        .and_then(|v| v.get("spec").cloned())
        .and_then(|s| s.get("data").cloned())
        .and_then(|d| d.get("hash").cloned())
        .and_then(|h| h.get("value").cloned())
        .and_then(|x| x.as_str().map(str::to_string))
        .unwrap_or_default();
    let expected_digest = if expected_manifest_hash.is_empty() { String::new() } else { hex::encode(sha512(&hex::decode(expected_manifest_hash).unwrap_or_default())) };
    checks.hash_matches = Some(spec_hash == expected_digest);
    if !checks.hash_matches.unwrap_or(false) {
        errors.push("le hachage consigné n'est pas celui du manifeste · the logged hash is not the manifest's".into());
    }
    // 2. la preuve d'inclusion portée par le reçu · the inclusion proof carried by the receipt
    let root = decode_hash(&str_of(ip.get("rootHash")))?;
    let proof: Vec<Vec<u8>> = match ip.get("hashes") {
        Some(Value::Arr(items)) => items.iter().filter_map(|h| h.as_str()).map(|h| decode_hash(h).unwrap_or_default()).collect(),
        _ => Vec::new(),
    };
    checks.inclusion_proof = Some(
        !ip.as_obj().map(|o| o.is_empty()).unwrap_or(true)
            && verify_inclusion(&raw, int_of(ip.get("logIndex")) as u64, int_of(ip.get("treeSize")) as u64, &proof, &root),
    );
    if !checks.inclusion_proof.unwrap_or(false) {
        errors.push("la preuve d'inclusion n'atteint pas la racine consignée · inclusion proof does not reach the logged root".into());
    }
    // 3. le point de contrôle joint, s'il l'est · the joined checkpoint, if any
    let envelope = ip.get("checkpoint").cloned().unwrap_or(Value::Null);
    let env_text = match &envelope {
        Value::Obj(_) => str_of(envelope.get("envelope")),
        Value::Str(s) => s.clone(),
        _ => String::new(),
    };
    if !env_text.is_empty() {
        if let Some(pem) = pem.filter(|p| !p.trim().is_empty()) {
            checks.checkpoint_signature = Some(checkpoint_verify(&env_text, pem));
            let lines: Vec<&str> = env_text.split('\n').collect();
            let cp_root = lines.get(2).map(|l| decode_hash(l).unwrap_or_default()).unwrap_or_default();
            let cp_size: i64 = lines.get(1).and_then(|l| l.trim().parse().ok()).unwrap_or(-1);
            checks.checkpoint_binds_root = Some(!root.is_empty() && cp_root == root && cp_size == int_of(ip.get("treeSize")));
            if !checks.checkpoint_signature.unwrap_or(false) {
                errors.push("le point de contrôle joint n'est pas signé par la clé du registre · the joined checkpoint is not signed by the log's key".into());
            }
            if !checks.checkpoint_binds_root.unwrap_or(false) {
                errors.push("le point de contrôle joint ne lie pas la racine d'inclusion · the joined checkpoint does not bind the inclusion root".into());
            }
        } else {
            unverified.push("checkpoint_signature : aucune clé du registre épinglée, le reçu ne se prouve pas hors ligne seul · no pinned log key: the receipt cannot be proven offline alone".into());
        }
    } else {
        unverified.push("consistency : le reçu ne porte pas d'enveloppe de point de contrôle — la relire au registre la donne · the receipt carries no checkpoint envelope: re-read it at the log".into());
    }
    // 4. l'estampille signée · the signed timestamp — une clé tournée se dit, ne condamne pas · a rotated key is told, it does not condemn
    if let Some(pem) = pem.filter(|p| !p.trim().is_empty()) {
        let set_ok = set_verify(pem, &raw, &str_of(verification.get("signedEntryTimestamp")), int_of(receipt.get("integratedTime")), &str_of(receipt.get("logID")), int_of(receipt.get("logIndex")));
        checks.signed_entry_timestamp = Some(set_ok);
        if !set_ok {
            unverified.push("signed_entry_timestamp : l'entrée fut signée par une clé depuis remplacée · signed by a key since rotated".into());
        }
    } else {
        unverified.push("signed_entry_timestamp : aucune clé du registre épinglée · no pinned log key".into());
    }
    let ok = errors.is_empty() && [checks.hash_matches, checks.inclusion_proof, checks.checkpoint_binds_root, checks.checkpoint_signature]
        .iter()
        .filter_map(|c| *c)
        .all(|b| b);
    Ok(Value::Obj(vec![
        ("ok".into(), Value::Bool(ok)),
        ("checks".into(), checks.to_value(&unverified)),
        ("errors".into(), Value::Arr(errors.iter().map(|e| Value::Str(e.clone())).collect())),
        ("unverified".into(), Value::Arr(unverified.iter().map(|s| Value::Str(s.clone())).collect())),
        ("integrated_time".into(), Value::Int(int_of(receipt.get("integratedTime")))),
        ("uuid".into(), Value::Str(String::new())),
    ]))
}

#[cfg(test)]
mod tests {
    use super::*;

    /// MTH de [lo, hi) par la définition récursive de la RFC (indépendante du vérificateur).
    /// MTH of [lo, hi) by the RFC's recursive definition (independent of the verifier).
    fn mth(leaves: &[[u8; 32]], lo: usize, hi: usize) -> [u8; 32] {
        if hi - lo == 1 {
            let mut v = vec![0u8];
            v.extend_from_slice(&leaves[lo]);
            return sha256(&v);
        }
        let k = 1 << ((hi - lo - 1).ilog2());
        let mut v = vec![1u8];
        v.extend_from_slice(&mth(leaves, lo, lo + k));
        v.extend_from_slice(&mth(leaves, lo + k, hi));
        sha256(&v)
    }

    fn path(leaves: &[[u8; 32]], index: usize, size: usize, lo: usize) -> Vec<Vec<u8>> {
        if size - lo == 1 {
            return Vec::new();
        }
        let k = 1 << ((size - lo - 1).ilog2());
        if index < lo + k {
            let mut p = path(leaves, index, lo + k, lo);
            p.push(mth(leaves, lo + k, size).to_vec());
            p
        } else {
            let mut p = path(leaves, index, size, lo + k);
            p.push(mth(leaves, lo, lo + k).to_vec());
            p
        }
    }

    fn leaves(n: usize) -> Vec<[u8; 32]> {
        (0..n).map(|i| sha256(format!("feuille · leaf {}", i).as_bytes())).collect()
    }

    /// SUBPROOF selon RFC 9162 §2.1.4.1, par la définition récursive (indépendante du vérificateur).
    /// SUBPROOF per RFC 9162 §2.1.4.1, by the recursive definition (independent of the verifier).
    fn subproof(leaves: &[[u8; 32]], m: usize, n: usize, lo: usize, b: bool, out: &mut Vec<[u8; 32]>) {
        if m == n {
            if !b {
                out.push(mth(leaves, lo, lo + m));
            }
            return;
        }
        let mut k = 1usize;
        while k * 2 < n {
            k *= 2;
        }
        if m <= k {
            subproof(leaves, m, k, lo, b, out);
            out.push(mth(leaves, lo + k, lo + n));
        } else {
            subproof(leaves, m - k, n - k, lo + k, false, out);
            out.push(mth(leaves, lo, lo + k));
        }
    }

    #[test]
    fn inclusion_and_consistency_hold_against_the_rfc_construction() {
        for size in [1usize, 2, 3, 5, 9, 16] {
            let leaves = leaves(size);
            let root = mth(&leaves, 0, size);
            for index in [0usize, size / 2, size - 1] {
                assert!(verify_inclusion(&leaves[index], index as u64, size as u64, &path(&leaves, index, size, 0), &root), "inclusion {} of {}", index, size);
            }
            let mut wrong = path(&leaves, 0, size, 0);
            if let Some(first) = wrong.first_mut() {
                first[0] ^= 1;
                assert!(!verify_inclusion(&leaves[0], 0, size as u64, &wrong, &root), "forged inclusion {}", size);
            } else {
                // un arbre d'une feuille n'a pas de chemin : la racine EST la feuille ·
                // a one-leaf tree has no path: the root IS the leaf
                assert!(verify_inclusion(&leaves[0], 0, 1, &wrong, &root), "inclusion of the only leaf");
            }
        }
        let leaves = leaves(9);
        let r5 = mth(&leaves, 0, 5);
        let r9 = mth(&leaves, 0, 9);
        let mut proof: Vec<[u8; 32]> = Vec::new();
        subproof(&leaves, 5, 9, 0, true, &mut proof);
        let proof: Vec<Vec<u8>> = proof.iter().map(|h| h.to_vec()).collect();
        assert!(verify_consistency(5, 9, &r5, &proof, &r9));
        let mut forged = proof.clone();
        forged[0][0] ^= 1;
        assert!(!verify_consistency(5, 9, &r5, &forged, &r9));
    }

    #[test]
    fn hashes_read_hex_and_base64_and_the_pem_is_spki() {
        assert_eq!(decode_hash("0a0b0c").unwrap(), [0x0a, 0x0b, 0x0c]);
        assert_eq!(decode_hash(&b64(&[0x0a, 0x0b, 0x0c])).unwrap(), [0x0a, 0x0b, 0x0c]);
        let pem = ed25519_public_pem(&[7u8; 32]);
        assert!(pem.starts_with("-----BEGIN PUBLIC KEY-----\n"));
        let der = b64_decode(pem.lines().nth(1).unwrap()).unwrap();
        assert_eq!(der[der.len() - 32..], [7u8; 32]);
        assert_eq!(der[..12], [0x30, 0x2a, 0x30, 0x05, 0x06, 0x03, 0x2b, 0x65, 0x70, 0x03, 0x21, 0x00]);
    }
}
