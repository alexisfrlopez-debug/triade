//! Le journal d'un domicile TRIADE, **en lecture seule** : jamais la graine de signature,
//! jamais l'enveloppe des sessions, aucun fichier écrit. La clé publique seule est lue.
//!
//! Ce que la vérification fait, comme l'implantation de référence : la chaîne des entrées
//! (`seq`, `prev`, `hash`), les segments scellés (empreinte du fichier, bornes, racine de
//! Merkle, mode non inscriptible), la chaîne des manifestes et leurs signatures Ed25519, le
//! marqueur de format. Un journal de format autre que 2 se refuse, nommé.
//!
//! -----
//!
//! A TRIADE home's journal, **read-only**: never the signing seed, never the sessions'
//! envelope, no file written. The public key alone is read. The verification does what the
//! reference implementation does: the entries' chain, the sealed segments, the manifest chain
//! and its Ed25519 signatures, the format marker. A journal of a format other than 2 is
//! refused by name.

use crate::chain::{entry_body, entry_hash, manifest_body, manifest_hash};
use crate::json::{canonical_json, parse_json, Value};
use crate::merkle;
use crate::primitives::{ed25519_verify, sha256};
use std::path::{Path, PathBuf};

/// La genèse : soixante-quatre zéros · genesis: sixty-four zeros.
pub const ZERO: &str = "0000000000000000000000000000000000000000000000000000000000000000";
const ENTRY_KEYS: [&str; 7] = ["seq", "ts", "type", "stream", "prev", "hash", "payload"];

/// Le compte rendu d'une vérification · a verification's report.
#[derive(Debug, Clone, Default)]
pub struct Report {
    pub ok: bool,
    pub entries: i64,
    pub segments: i64,
    pub sealed: i64,
    pub head_seq: i64,
    pub head_hash: String,
    pub last_manifest_hash: String,
    pub signed: bool,
    pub errors: Vec<String>,
}

impl Report {
    pub fn to_value(&self) -> Value {
        Value::Obj(vec![
            ("ok".into(), Value::Bool(self.ok)),
            ("entries".into(), Value::Int(self.entries)),
            ("segments".into(), Value::Int(self.segments)),
            ("sealed".into(), Value::Int(self.sealed)),
            ("head_seq".into(), Value::Int(self.head_seq)),
            ("head_hash".into(), Value::Str(self.head_hash.clone())),
            ("last_manifest_hash".into(), Value::Str(self.last_manifest_hash.clone())),
            ("signed".into(), Value::Bool(self.signed)),
            ("errors".into(), Value::Arr(self.errors.iter().map(|e| Value::Str(e.clone())).collect())),
        ])
    }
}

fn str_field<'a>(v: &'a Value, key: &str) -> Result<&'a str, String> {
    v.get(key).and_then(|x| x.as_str()).ok_or_else(|| format!("field '{}' is missing or not a string", key))
}

fn int_field(v: &Value, key: &str) -> Result<i64, String> {
    v.get(key).and_then(|x| x.as_int()).ok_or_else(|| format!("field '{}' is missing or not an integer", key))
}

/// La clé publique du domicile (`keys/identity.pub`, 32 octets) — la graine n'est jamais ouverte.
/// The home's public key (`keys/identity.pub`, 32 bytes) — the seed is never opened.
pub fn read_public_key(home: &Path) -> Result<Option<[u8; 32]>, String> {
    let path = home.join("keys").join("identity.pub");
    if !path.is_file() {
        return Ok(None);
    }
    let bytes = std::fs::read(&path).map_err(|e| format!("{}: {}", path.display(), e))?;
    if bytes.len() != 32 {
        return Err(format!("{}: {} bytes, 32 expected", path.display(), bytes.len()));
    }
    let mut key = [0u8; 32];
    key.copy_from_slice(&bytes);
    Ok(Some(key))
}

fn segment_numbers(jdir: &Path) -> Result<Vec<i64>, String> {
    let mut nums = Vec::new();
    for entry in std::fs::read_dir(jdir).map_err(|e| format!("{}: {}", jdir.display(), e))? {
        let name = entry.map_err(|e| e.to_string())?.file_name();
        let name = name.to_string_lossy();
        if let Some(n) = name.strip_prefix("seg-").and_then(|rest| rest.strip_suffix(".jl")) {
            if let Ok(k) = n.parse::<i64>() {
                if n.len() == 8 {
                    nums.push(k);
                }
            }
        }
    }
    nums.sort_unstable();
    Ok(nums)
}

fn segment_path(jdir: &Path, num: i64) -> PathBuf {
    jdir.join(format!("seg-{:08}.jl", num))
}

/// Les lignes complètes d'un fichier JSON-lignes · a JSON-lines file's complete lines.
fn complete_lines(data: &[u8]) -> Vec<&[u8]> {
    let mut lines = Vec::new();
    let mut start = 0;
    for (i, b) in data.iter().enumerate() {
        if *b == b'\n' {
            if i > start {
                lines.push(&data[start..i]);
            }
            start = i + 1;
        }
    }
    lines
}

/// Toutes les lignes non vides — la dernière, si elle n'a pas sa fin de ligne, est une écriture coupée.
/// Every non-empty line — the last one, without its newline, is a torn write.
fn all_lines(data: &[u8]) -> Vec<&[u8]> {
    let mut lines = complete_lines(data);
    if let Some(last) = data.last() {
        if *last != b'\n' && !data.is_empty() {
            let start = data.iter().rposition(|b| *b == b'\n').map(|p| p + 1).unwrap_or(0);
            if start < data.len() {
                lines.push(&data[start..]);
            }
        }
    }
    lines
}

fn read_manifests(jdir: &Path) -> Result<Vec<Value>, String> {
    let path = jdir.join("manifests.jl");
    if !path.is_file() {
        return Ok(Vec::new());
    }
    let data = std::fs::read(&path).map_err(|e| format!("{}: {}", path.display(), e))?;
    let mut out = Vec::new();
    for raw in complete_lines(&data) {
        let text = std::str::from_utf8(raw).map_err(|_| "manifests.jl : ligne mal formée (pas de l'UTF-8) · manifests.jl: malformed line (not UTF-8)".to_string())?;
        let v = parse_json(text).map_err(|e| format!("manifests.jl : ligne mal formée ({}) · manifests.jl: malformed line ({})", e, e))?;
        if int_field(&v, "v")? != crate::FORMAT_VERSION {
            return Err(format!(
                "manifeste du segment {} : format {} déclaré, cette lecture tient le format {} · manifest of segment {} declares format {}, this release reads format {}",
                int_field(&v, "seg").unwrap_or(0),
                int_field(&v, "v")?,
                crate::FORMAT_VERSION,
                int_field(&v, "seg").unwrap_or(0),
                int_field(&v, "v")?,
                crate::FORMAT_VERSION
            ));
        }
        out.push(v);
    }
    Ok(out)
}

fn parse_entry(raw: &[u8], seg: i64) -> Result<Value, String> {
    let text = std::str::from_utf8(raw).map_err(|_| format!("seg {} : ligne mal formée (pas de l'UTF-8) · seg {}: malformed line (not UTF-8)", seg, seg))?;
    let v = parse_json(text).map_err(|e| format!("seg {} : ligne mal formée ({}) · seg {}: malformed line ({})", seg, e, seg, e))?;
    for key in ENTRY_KEYS {
        if v.get(key).is_none() {
            return Err(format!("seg {} : entrée sans '{}' · seg {}: entry missing '{}'", seg, key, seg, key));
        }
    }
    Ok(v)
}

fn mode_is_writable(path: &Path) -> bool {
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        std::fs::metadata(path).map(|m| m.permissions().mode() & 0o222 != 0).unwrap_or(true)
    }
    #[cfg(not(unix))]
    {
        let _ = path;
        false
    }
}

/// Vérifie tout le journal d'un domicile · verifies a home's whole journal.
pub fn verify_home(home: &Path) -> Result<Report, String> {
    verify_home_with(home, None)
}

/// Vérifie tout le journal d'un domicile, les scellés signés vérifiés contre la clé publique
/// attendue quand une en est donnée — sinon contre celle du domicile (`keys/identity.pub`). C'est
/// le `expected_pubkey` de la référence : un domicile restauré sans clé vérifie quand même.
/// Verifies a home's whole journal, the signed seals checked against the expected public key when
/// one is given — else against the home's (`keys/identity.pub`). This is the reference's
/// `expected_pubkey`: a restored, keyless home still verifies.
pub fn verify_home_with(home: &Path, expected_pubkey: Option<&[u8; 32]>) -> Result<Report, String> {
    let jdir = home.join("journal");
    let marker_path = jdir.join("FORMAT");
    let marker = std::fs::read_to_string(&marker_path).map_err(|_| format!("aucun marqueur de format à {} : un journal de format 1 (TRIADE 1.0.x) ; cette lecture ne tient que le format 2 · journal without a format marker at {}: a format v1 journal (TRIADE 1.0.x); this release reads format 2 only", jdir.display(), jdir.display()))?;
    let version: i64 = marker
        .strip_prefix("TRIADE-")
        .and_then(|rest| rest.trim().parse().ok())
        .ok_or_else(|| format!("marqueur de format mal formé à {} · malformed format marker at {}", marker_path.display(), marker_path.display()))?;
    if version != crate::FORMAT_VERSION {
        return Err(format!("journal de format {} à {} : cette lecture ne tient que le format {} · journal of format {} at {}: this release reads format {} only", version, jdir.display(), crate::FORMAT_VERSION, version, jdir.display(), crate::FORMAT_VERSION));
    }
    let manifests = read_manifests(&jdir)?;
    let mut rep = Report { head_hash: ZERO.into(), last_manifest_hash: ZERO.into(), ..Default::default() };
    let mut errors: Vec<String> = Vec::new();
    let mut ok = true;
    let mut sealed_by_seg = std::collections::HashMap::new();
    for m in &manifests {
        sealed_by_seg.insert(int_field(m, "seg")?, m.clone());
    }
    rep.sealed = manifests.len() as i64;
    let segs = segment_numbers(&jdir)?;
    let mut prev = ZERO.to_string();
    let mut expected_seq = 1i64;
    let mut last_seq_seen = 0i64;
    let mut last_hash_seen = ZERO.to_string();
    for (pos, seg) in segs.iter().enumerate() {
        let path = segment_path(&jdir, *seg);
        rep.segments += 1;
        let data = std::fs::read(&path).map_err(|e| format!("{}: {}", path.display(), e))?;
        let mut objs: Vec<Value> = Vec::new();
        for raw in all_lines(&data) {
            match parse_entry(raw, *seg) {
                Ok(v) => objs.push(v),
                Err(e) => {
                    errors.push(e);
                    ok = false;
                    objs.clear();
                    break;
                }
            }
        }
        let mut count = 0i64;
        let mut first_hash: Option<String> = None;
        let mut last_hash: Option<String> = None;
        for obj in &objs {
            let seq = int_field(obj, "seq").unwrap_or(0);
            let hash = str_field(obj, "hash").unwrap_or_default().to_string();
            let obj_prev = str_field(obj, "prev").unwrap_or_default();
            if seq != expected_seq {
                errors.push(format!("seg {} : le numéro {} fut trouvé, {} attendu (entrée retirée ou réordonnée) · seq {} found, {} expected (removed or reordered entry)", seg, seq, expected_seq, seq, expected_seq));
                ok = false;
            }
            if obj_prev != prev {
                errors.push(format!("seg {} : entrée {} : désaccord de prev (entrée réécrite ou retirée) · prev mismatch (rewritten or removed entry)", seg, seq));
                ok = false;
            }
            let body = entry_body(obj).ok_or_else(|| format!("seg {} : entrée {} : pas un objet · seg {}: entry {} is not an object", seg, seq, seg, seq))?;
            if entry_hash(obj_prev, &body) != hash {
                errors.push(format!("seg {} : entrée {} : désaccord de hachage (entrée réécrite) · hash mismatch (rewritten entry)", seg, seq));
                ok = false;
            }
            if count == 0 {
                first_hash = Some(hash.clone());
            }
            last_hash = Some(hash.clone());
            count += 1;
            last_hash_seen = hash.clone();
            prev = hash;
            expected_seq = seq + 1;
            last_seq_seen = seq;
            rep.entries += 1;
        }
        if let Some(m) = sealed_by_seg.get(seg) {
            // un champ ABSENT du manifeste vaut une valeur vide : le désaccord se nomme et le rapport se rend, comme la
            // référence — un manifeste forgé ne doit pas interrompre la lecture sans verdict (l'épreuve différentielle
            // nomma l'écart : le Rust s'arrêtait à « champ absent », le Python disait racine et hachage en désaccord)
            // a field MISSING from the manifest is worth an empty value: the mismatch is named and the report is returned,
            // as the reference does — a forged manifest must not interrupt the reading without a verdict (the differential
            // trial named the gap: Rust stopped at "field missing", Python said root and hash in disagreement)
            let digest = hex::encode(sha256(&data));
            if str_field(m, "sha256").unwrap_or_default() != digest {
                errors.push(format!("seg {} : désaccord d'empreinte du fichier scellé (segment scellé réécrit) · sealed file digest mismatch (rewritten sealed segment)", seg));
                ok = false;
            }
            if first_hash.as_deref() != Some(str_field(m, "first_hash").unwrap_or_default()) || last_hash.as_deref() != Some(str_field(m, "last_hash").unwrap_or_default()) || count != int_field(m, "entries").unwrap_or(-1) {
                errors.push(format!("seg {} : désaccord des bornes du scellé · sealed bounds mismatch", seg));
                ok = false;
            }
            let hashes: Vec<String> = objs.iter().map(|o| str_field(o, "hash").unwrap_or_default().to_string()).collect();
            let root = merkle::root_of(&hashes).map_err(|e| e.0)?;
            if str_field(m, "merkle_root").unwrap_or_default() != hex::encode(root) {
                errors.push(format!("seg {} : désaccord de racine de Merkle (segment scellé réécrit ou manifeste forgé) · Merkle root mismatch (sealed segment rewritten or manifest forged)", seg));
                ok = false;
            }
            if mode_is_writable(&path) {
                errors.push(format!("seg {} : segment scellé inscriptible · sealed segment is writable", seg));
                ok = false;
            }
        } else if pos + 1 != segs.len() {
            errors.push(format!("seg {} : segment non scellé avant le dernier · unsealed segment before the last one", seg));
            ok = false;
        }
    }
    let public_key = match expected_pubkey {
        Some(k) => Some(*k),
        None => read_public_key(home)?,
    };
    let mut prev_m = ZERO.to_string();
    for m in &manifests {
        // un champ absent vaut une chaîne vide : le désaccord se nomme, le rapport se rend (parité avec la référence,
        // nommée par l'épreuve différentielle) · a missing field is worth an empty string: the mismatch is named, the report
        // is returned (parity with the reference, named by the differential trial)
        let seg = int_field(m, "seg").unwrap_or(-1);
        let m_prev = str_field(m, "prev_manifest").unwrap_or_default().to_string();
        let m_hash = str_field(m, "hash").unwrap_or_default().to_string();
        if m_prev != prev_m {
            errors.push(format!("manifeste seg {} : désaccord de manifeste précédent · manifest seg {}: prev_manifest mismatch", seg, seg));
            ok = false;
        }
        let body = manifest_body(m).ok_or_else(|| format!("manifest seg {} is not an object", seg))?;
        if manifest_hash(&m_prev, &body) != m_hash {
            errors.push(format!("manifeste seg {} : désaccord de hachage · manifest seg {}: hash mismatch", seg, seg));
            ok = false;
        }
        if let Some(sig) = m.get("sig") {
            let Some(pk) = public_key else {
                errors.push(format!("manifeste seg {} : signé mais aucune clé publique n'est connue · manifest seg {}: signed but no public key is known", seg, seg));
                ok = false;
                // comme la référence : le hachage chaîne et la signature se disent, même sans clé pour l'éprouver
                // as the reference: the hash chains and the signature is told, even without a key to prove it
                prev_m = m_hash.clone();
                rep.last_manifest_hash = prev_m.clone();
                rep.signed = true;
                continue;
            };
            let sig_hex = sig.as_str().unwrap_or_default();
            let msg = hex::decode(&m_hash).unwrap_or_default();
            let valid = hex::decode(sig_hex)
                .ok()
                .filter(|b| b.len() == 64)
                .map(|b| {
                    let mut s = [0u8; 64];
                    s.copy_from_slice(&b);
                    ed25519_verify(&pk, &msg, &s)
                })
                .unwrap_or(false);
            if !valid {
                errors.push(format!("manifeste seg {} : signature invalide · manifest seg {}: signature invalid", seg, seg));
                ok = false;
            }
        }
        prev_m = m_hash.clone();
        rep.last_manifest_hash = prev_m.clone();
        if m.get("sig").is_some() {
            rep.signed = true;
        }
    }
    rep.head_seq = last_seq_seen;
    rep.head_hash = last_hash_seen;
    if rep.head_seq == 0 && !manifests.is_empty() {
        rep.head_seq = int_field(manifests.last().unwrap(), "last_seq").unwrap_or(0);
        rep.head_hash = str_field(manifests.last().unwrap(), "last_hash").unwrap_or_default().to_string();
    }
    rep.errors = errors;
    rep.ok = ok;
    Ok(rep)
}

/// La preuve d'inclusion d'UNE entrée d'un segment scellé · the inclusion proof of ONE entry of a sealed segment.
pub fn proof(home: &Path, seq: i64) -> Result<Value, String> {
    let jdir = home.join("journal");
    let manifests = read_manifests(&jdir)?;
    let m = manifests
        .iter()
        .find(|m| int_field(m, "first_seq").map(|f| f <= seq).unwrap_or(false) && int_field(m, "last_seq").map(|l| seq <= l).unwrap_or(false))
        .ok_or_else(|| format!("l'entrée {} n'est pas dans un segment scellé — sceller d'abord · entry {} is not in a sealed segment — seal it first", seq, seq))?;
    let seg = int_field(m, "seg")?;
    let data = std::fs::read(segment_path(&jdir, seg)).map_err(|e| e.to_string())?;
    let objs: Vec<Value> = all_lines(&data).iter().map(|raw| parse_entry(raw, seg)).collect::<Result<_, _>>()?;
    let index = (seq - int_field(m, "first_seq")?) as usize;
    let entry = objs.get(index).ok_or_else(|| format!("entrée {} absente du segment {} · entry {} absent from segment {}", seq, seg, seq, seg))?.clone();
    let hashes: Vec<String> = objs.iter().map(|o| str_field(o, "hash").unwrap_or_default().to_string()).collect();
    let path = merkle::inclusion_proof(&hashes, index).map_err(|e| e.0)?;
    let path_value = Value::Arr(
        path.iter()
            .map(|step| {
                Value::Obj(vec![
                    ("side".to_string(), Value::Str(match step.side {
                        merkle::Side::Right => "R".to_string(),
                        merkle::Side::Left => "L".to_string(),
                    })),
                    ("hash".to_string(), Value::Str(hex::encode(step.hash))),
                ])
            })
            .collect(),
    );
    Ok(Value::Obj(vec![
        ("v".into(), Value::Int(crate::FORMAT_VERSION)),
        ("seg".into(), Value::Int(seg)),
        ("seq".into(), Value::Int(seq)),
        ("entry".into(), entry),
        ("merkle_path".into(), path_value),
        ("manifest".into(), m.clone()),
        ("manifest_chain".into(), Value::Arr(manifests.iter().map(|x| Value::Str(str_field(x, "hash").unwrap_or_default().to_string())).collect())),
    ]))
}

/// Vérifie une preuve contre une clé publique attendue ; la liste des fautes, vide si elle tient.
/// Verifies a proof against an expected public key; the list of faults, empty if it holds.
pub fn verify_proof(proof: &Value, expected_pubkey: &[u8; 32]) -> Vec<String> {
    let mut errors = Vec::new();
    let entry = match proof.get("entry") {
        Some(e) => e,
        None => return vec!["preuve : entrée absente · proof: entry missing".into()],
    };
    let m = match proof.get("manifest") {
        Some(m) => m,
        None => return vec!["preuve : manifeste absent · proof: manifest absent".into()],
    };
    let seq = int_field(entry, "seq").unwrap_or(0);
    let prev = str_field(entry, "prev").unwrap_or_default().to_string();
    let hash = str_field(entry, "hash").unwrap_or_default().to_string();
    if let Some(body) = entry_body(entry) {
        if entry_hash(&prev, &body) != hash {
            errors.push(format!("entrée {} : désaccord de hachage · entry {}: hash mismatch", seq, seq));
        }
    } else {
        errors.push(format!("entrée {} : mal formée · entry {}: malformed", seq, seq));
    }
    let path: Vec<merkle::Step> = match proof.get("merkle_path").and_then(|p| match p {
        Value::Arr(items) => Some(items),
        _ => None,
    }) {
        Some(items) => items.iter().map(merkle::step_from_value).collect::<Result<_, _>>().unwrap_or_default(),
        None => Vec::new(),
    };
    if !merkle::verify_proof(&hash, &path, str_field(m, "merkle_root").unwrap_or_default()) {
        errors.push(format!("entrée {} : la preuve d'inclusion de Merkle n'atteint pas la racine du manifeste · entry {}: Merkle inclusion proof does not reach the manifest root", seq, seq));
    }
    let seg = int_field(m, "seg").unwrap_or(0);
    if let Some(body) = manifest_body(m) {
        if manifest_hash(str_field(m, "prev_manifest").unwrap_or_default(), &body) != str_field(m, "hash").unwrap_or_default() {
            errors.push(format!("manifeste seg {} : désaccord de hachage · manifest seg {}: hash mismatch", seg, seg))
        }
    }
    match m.get("sig").and_then(|s| s.as_str()) {
        None => errors.push(format!("manifeste seg {} : non signé · manifest seg {}: unsigned", seg, seg)),
        Some(sig_hex) => {
            let valid = hex::decode(sig_hex)
                .ok()
                .filter(|b| b.len() == 64)
                .map(|b| {
                    let mut s = [0u8; 64];
                    s.copy_from_slice(&b);
                    ed25519_verify(expected_pubkey, hex::decode(str_field(m, "hash").unwrap_or_default()).unwrap_or_default().as_slice(), &s)
                })
                .unwrap_or(false);
            if !valid {
                errors.push(format!("manifeste seg {} : signature invalide pour la clé publique attendue · manifest seg {}: signature invalid for the expected public key", seg, seg));
            }
        }
    }
    errors
}

/// La forme canonique d'une valeur, pour la sortie · a value's canonical form, for output.
pub fn canonical(v: &Value) -> String {
    canonical_json(v)
}

// ------------------------------------------------------------------------------- la relecture · the re-reading
/// Toutes les entrées du journal, dans l'ordre de la chaîne — pour relire et pour dire l'état
/// des sessions. La queue coupée (une écriture interrompue) est une faute, nommée : elle se
/// dit, ne se répare jamais ici.
/// All the journal's entries, in chain order — for re-reading and for telling sessions' state.
/// The torn tail (an interrupted write) is a fault, named: it is told, never repaired here.
pub fn entries(home: &Path) -> Result<Vec<Value>, String> {
    let jdir = home.join("journal");
    let marker = std::fs::read_to_string(jdir.join("FORMAT"))
        .map_err(|_| format!("aucun marqueur de format à {} : un journal de format 1 (TRIADE 1.0.x) ; cette lecture ne tient que le format 2 · journal without a format marker at {}: a format v1 journal (TRIADE 1.0.x); this release reads format 2 only", jdir.display(), jdir.display()))?;
    let version: i64 = marker
        .strip_prefix("TRIADE-")
        .and_then(|rest| rest.trim().parse().ok())
        .ok_or_else(|| format!("marqueur de format mal formé à {} · malformed format marker at {}", jdir.display(), jdir.display()))?;
    if version != crate::FORMAT_VERSION {
        return Err(format!(
            "journal de format {} à {} : cette lecture ne tient que le format {} · journal of format {} at {}: this release reads format {} only",
            version, jdir.display(), crate::FORMAT_VERSION, version, jdir.display(), crate::FORMAT_VERSION
        ));
    }
    let mut out = Vec::new();
    for seg in segment_numbers(&jdir)? {
        let data = std::fs::read(segment_path(&jdir, seg)).map_err(|e| format!("{} : {}", segment_path(&jdir, seg).display(), e))?;
        for raw in all_lines(&data) {
            out.push(parse_entry(raw, seg)?);
        }
    }
    Ok(out)
}

/// La tête du journal : le dernier numéro et le dernier hachage de la chaîne.
/// The journal's head: the chain's last sequence number and last hash.
pub fn head(home: &Path) -> Result<(i64, String), String> {
    let all = entries(home)?;
    let last = all.last().ok_or("journal vide — la tête d'un journal vide ne se lit pas · empty journal: an empty journal's head cannot be read")?;
    Ok((
        last.get("seq").and_then(|v| v.as_int()).unwrap_or(0),
        last.get("hash").and_then(|v| v.as_str()).unwrap_or_default().to_string(),
    ))
}

/// L'état à publier hors de la machine : tête, dernier manifeste, scellés, clé publique, verdict.
/// The state to publish outside the machine: head, last manifest, seals, public key, verdict.
pub fn anchor_value(home: &Path) -> Result<Value, String> {
    let rep = verify_home(home)?;
    let pub_hex = read_public_key(home)?.map(hex::encode).unwrap_or_default();
    Ok(Value::Obj(vec![
        ("v".into(), Value::Int(crate::FORMAT_VERSION)),
        ("head_seq".into(), Value::Int(rep.head_seq)),
        ("head_hash".into(), Value::Str(rep.head_hash)),
        ("last_manifest_hash".into(), Value::Str(rep.last_manifest_hash)),
        ("manifests".into(), Value::Int(rep.sealed)),
        ("public_key".into(), if pub_hex.is_empty() { Value::Null } else { Value::Str(pub_hex) }),
        ("verified_ok".into(), Value::Bool(rep.ok)),
    ]))
}

/// Les liaisons d'une vérification : une ancre externe que le journal doit encore atteindre,
/// un manifeste attendu, une clé publique attendue pour les scellés.
/// A verification's bindings: an external anchor the journal must still reach, an expected
/// manifest, an expected public key for the seals.
#[derive(Default)]
pub struct Bindings {
    pub against_head: Option<(i64, String)>,
    pub against_manifest: Option<String>,
    pub expected_pubkey: Option<[u8; 32]>,
}

/// La vérification liée : tout le journal, puis les liaisons — l'ancre externe atteinte,
/// le manifeste attendu, les scellés signés par la clé attendue (jamais la seule parole du
/// domicile).
/// The bound verification: the whole journal, then the bindings — the external anchor reached,
/// the expected manifest, the seals signed by the expected key (never the home's word alone).
pub fn verify_home_bound(home: &Path, b: &Bindings) -> Result<Report, String> {
    let mut rep = verify_home(home)?;
    if let Some((seq, hash)) = &b.against_head {
        if rep.head_seq != *seq || rep.head_hash != *hash {
            rep.errors.push(format!(
                "l'ancre externe n'est plus atteinte : tête {} ({}) ; ancre {} ({}) · the external anchor is no longer reached: head {} ({}); anchor {} ({})",
                rep.head_seq, truncate64(&rep.head_hash), seq, truncate64(hash), rep.head_seq, truncate64(&rep.head_hash), seq, truncate64(hash)
            ));
            rep.ok = false;
        }
    }
    if let Some(mh) = &b.against_manifest {
        if rep.last_manifest_hash != *mh {
            rep.errors.push(format!(
                "le manifeste attendu ({}) n'est plus le dernier ({}) · the expected manifest ({}) is no longer the last one ({})",
                truncate64(mh), truncate64(&rep.last_manifest_hash), truncate64(mh), truncate64(&rep.last_manifest_hash)
            ));
            rep.ok = false;
        }
    }
    if let Some(pk) = b.expected_pubkey {
        for m in read_manifests(&home.join("journal"))? {
            if m.get("sig").is_some() {
                let seg = int_field(&m, "seg").unwrap_or(0);
                let hash = str_field(&m, "hash").unwrap_or_default();
                let msg = hex::decode(hash).unwrap_or_default();
                let valid = hex::decode(str_field(&m, "sig").unwrap_or_default()).ok().filter(|s| s.len() == 64).map(|s| {
                    let mut sig = [0u8; 64];
                    sig.copy_from_slice(&s);
                    crate::primitives::ed25519_verify(&pk, &msg, &sig)
                }).unwrap_or(false);
                if !valid {
                    rep.errors.push(format!(
                        "manifeste seg {} : signature invalide pour la clé publique attendue · manifest seg {}: signature invalid for the expected public key",
                        seg, seg
                    ));
                    rep.ok = false;
                }
            }
        }
    }
    Ok(rep)
}

fn truncate64(h: &str) -> String {
    format!("{}…", &h[..h.len().min(16)])
}

/// Les manifestes d'un domicile, dans l'ordre de leur chaîne · a home's manifests, in chain order.
pub fn manifests_of(home: &Path) -> Result<Vec<Value>, String> {
    read_manifests(&home.join("journal"))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn texts(lines: Vec<&[u8]>) -> Vec<String> {
        lines.iter().map(|l| String::from_utf8_lossy(l).into_owned()).collect()
    }

    #[test]
    fn complete_lines_keeps_what_ends_with_its_newline() {
        assert_eq!(texts(complete_lines(b"")), Vec::<String>::new());
        assert_eq!(texts(complete_lines(b"\n")), Vec::<String>::new());
        assert_eq!(texts(complete_lines(b"a\n")), vec!["a"]);
        assert_eq!(texts(complete_lines(b"a\n\nbb\n")), vec!["a", "bb"]);
        assert_eq!(texts(complete_lines(b"a\nbb")), vec!["a"]);
    }

    #[test]
    fn all_lines_returns_the_torn_tail_without_the_newline_before_it() {
        assert_eq!(texts(all_lines(b"")), Vec::<String>::new());
        assert_eq!(texts(all_lines(b"a\n")), vec!["a"]);
        assert_eq!(texts(all_lines(b"a\nbb\n")), vec!["a", "bb"]);
        assert_eq!(texts(all_lines(b"{")), vec!["{"]);
        // la queue coupée commence au premier octet après la dernière fin de ligne, jamais plus tôt
        // the torn tail starts at the first byte after the last newline, never earlier
        assert_eq!(texts(all_lines(b"a\n{")), vec!["a", "{"]);
        assert_eq!(texts(all_lines(b"\n\na\n{")), vec!["a", "{"]);
    }
}
