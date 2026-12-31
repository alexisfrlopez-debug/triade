//! L'export chiffré côté client (la sauvegarde indépendante) et la restauration — `export`,
//! `restore` — portés à l'identique de la référence Python (`triade/triade/backup.py`).
//!
//! Le paquet exporté rassemble les entrées, les manifestes et l'ancre ; chiffré, il ne quitte la
//! machine qu'en ciphertext (ChaCha20-Poly1305, clé dérivée de la phrase secrète par scrypt
//! N = 2^17, l'en-tête comme donnée associée). Un export ne porte **jamais** le magasin de clés
//! (`keys_included: false` dans son en-tête) : une session effacée reste illisible dans toute
//! copie restaurée. La restauration vérifie les chaînes de l'export **avant tout écrit**, refuse
//! un domicile non vide, écrit le marqueur, les segments (scellés en 0444) et les manifestes —
//! jamais une clé —, rejoue contre tout magasin de clés restauré d'ailleurs les certificats de
//! destruction du journal **courant**, qui fait foi, puis vérifie le journal restauré contre
//! l'ancre de l'export (la clé publique attendue vient de l'ancre).
//!
//! -----
//!
//! The client-side encrypted export (the independent backup) and the restoration — `export`,
//! `restore` — ported identically from the Python reference (`triade/triade/backup.py`).
//!
//! The exported bundle gathers the entries, the manifests and the anchor; encrypted, it leaves
//! the machine only as ciphertext (ChaCha20-Poly1305, key derived from the passphrase by scrypt
//! N = 2^17, the header as associated data). An export **never** carries the key store
//! (`keys_included: false` in its header): an erased session stays unreadable in every restored
//! copy. The restoration verifies the export's chains **before any write**, refuses a non-empty
//! home, writes the marker, the segments (sealed ones 0444) and the manifests — never a key —,
//! replays against any key store restored from elsewhere the destruction certificates of the
//! **current** journal, which rules, then verifies the restored journal against the export's
//! anchor (the expected public key comes from the anchor).

use crate::chain::{entry_body, entry_hash, manifest_body, manifest_hash};
use crate::json::{canonical_json, parse_json, Value};
use crate::primitives::{chacha20poly1305_decrypt, chacha20poly1305_encrypt, sha256};
use crate::write::{python_json_sorted, random_bytes, Args, CmdResult, Journal, ZERO};
use std::collections::BTreeMap;
use std::io::Write;
use std::path::{Path, PathBuf};

#[cfg(unix)]
use std::os::unix::fs::{OpenOptionsExt, PermissionsExt};

/// La magie d'un export · an export's magic.
pub const MAGIC: &[u8] = b"TRIADE-EXPORT-1\n";
/// La ligne qui sépare les entrées des manifestes · the line separating entries from manifests.
pub const MANIFESTS_LINE: &str = "#manifests";

/// Un export lu (et déchiffré) · a read (and decrypted) export.
pub struct Export {
    pub entries: Vec<Value>,
    pub manifests: Vec<Value>,
    pub anchor: Value,
}

fn field_int(v: &Value, k: &str) -> Result<i64, String> {
    v.get(k).and_then(|x| x.as_int()).ok_or_else(|| format!("field '{}' is missing or not an integer · champ '{}' absent ou non entier", k, k))
}

fn field_str<'a>(v: &'a Value, k: &str) -> Result<&'a str, String> {
    v.get(k).and_then(|x| x.as_str()).ok_or_else(|| format!("field '{}' is missing or not a string · champ '{}' absent ou non textuel", k, k))
}

/// Écrit un fichier privé (0600) par fichier temporaire puis remplacement · writes a private file (0600) through a temporary file then replacement.
fn write_private_replacing(path: &Path, data: &[u8]) -> Result<(), String> {
    let tmp = PathBuf::from(format!("{}.tmp", path.display()));
    let mut opts = std::fs::OpenOptions::new();
    opts.write(true).create(true).truncate(true);
    #[cfg(unix)]
    opts.mode(0o600);
    let mut fd = opts.open(&tmp).map_err(|e| format!("{} : {}", tmp.display(), e))?;
    fd.write_all(data).map_err(|e| format!("{} : {}", tmp.display(), e))?;
    fd.sync_all().map_err(|e| format!("{} : {}", tmp.display(), e))?;
    drop(fd);
    std::fs::rename(&tmp, path).map_err(|e| format!("{} : {}", path.display(), e))?;
    crate::write::fsync_dir(path.parent().unwrap_or(Path::new(".")));
    Ok(())
}

// ------------------------------------------------------------------------------------ l'export · the export

/// Exporte le journal : en-tête (comptes, ancre, `keys_included: false`), entrées et manifestes —
/// chiffrés quand une phrase secrète est donnée. Le verrou est tenu le temps de la lecture.
/// Exports the journal: header (counts, anchor, `keys_included: false`), entries and manifests —
/// encrypted when a passphrase is given. The lock is held for the reading.
pub fn export_journal(j: &mut Journal, out_path: &Path, passphrase: Option<&str>) -> Result<Value, String> {
    j.lock()?;
    let read = (|| -> Result<(Vec<String>, Vec<String>, Value), String> {
        let entries: Vec<String> = j.entries()?.iter().map(canonical_json).collect();
        let manifests: Vec<String> = j.manifests()?.iter().map(canonical_json).collect();
        let anchor = j.anchor()?;
        Ok((entries, manifests, anchor))
    })();
    j.unlock();
    let (entries, manifests, anchor) = read?;

    let mut bundle = String::new();
    for e in &entries {
        bundle.push_str(e);
        bundle.push('\n');
    }
    bundle.push_str(MANIFESTS_LINE);
    bundle.push('\n');
    for m in &manifests {
        bundle.push_str(m);
        bundle.push('\n');
    }
    let mut header = Value::Obj(vec![
        ("v".into(), Value::Int(1)),
        ("entries".into(), Value::Int(entries.len() as i64)),
        ("manifests".into(), Value::Int(manifests.len() as i64)),
        ("anchor".into(), anchor.clone()),
        ("encrypted".into(), Value::Bool(passphrase.is_some())),
        ("keys_included".into(), Value::Bool(false)),
    ]);
    let (hline, body): (Vec<u8>, Vec<u8>) = match passphrase {
        Some(pass) => {
            let salt = random_bytes(16)?;
            let nonce = random_bytes(12)?;
            let (kek, kdf) = crate::sessions::derive_new(pass, &salt)?;
            if let Value::Obj(pairs) = &mut header {
                pairs.push(("kdf".into(), Value::Str(kdf.to_string())));
                pairs.push(("salt".into(), Value::Str(hex::encode(&salt))));
                pairs.push(("nonce".into(), Value::Str(hex::encode(&nonce))));
            }
            let hline = format!("{}\n", python_json_sorted(&header)).into_bytes();
            let payload = chacha20poly1305_encrypt(&kek, &nonce.try_into().map_err(|_| "nonce of 12 bytes · nonce de 12 octets")?, bundle.as_bytes(), &hline)?;
            (hline, payload)
        }
        None => (format!("{}\n", python_json_sorted(&header)).into_bytes(), bundle.into_bytes()),
    };
    let mut data = MAGIC.to_vec();
    data.extend_from_slice(&hline);
    data.extend_from_slice(&body);
    write_private_replacing(out_path, &data)?;
    Ok(Value::Obj(vec![
        ("path".into(), Value::Str(out_path.display().to_string())),
        ("bytes".into(), Value::Int(data.len() as i64)),
        ("entries".into(), Value::Int(entries.len() as i64)),
        ("encrypted".into(), Value::Bool(passphrase.is_some())),
        ("sha256".into(), Value::Str(hex::encode(sha256(&data)))),
        ("anchor".into(), anchor),
    ]))
}

// ------------------------------------------------------------------------------------ la lecture · the reading

/// Lit un export (et le déchiffre) · reads an export (and decrypts it).
pub fn read_export(path: &Path, passphrase: Option<&str>) -> Result<Export, String> {
    let data = std::fs::read(path).map_err(|e| format!("{} : {}", path.display(), e))?;
    if !data.starts_with(MAGIC) {
        return Err("not a TRIADE export · pas un export TRIADE".to_string());
    }
    let nl = data[MAGIC.len()..].iter().position(|b| *b == b'\n').map(|p| p + MAGIC.len()).ok_or("not a TRIADE export (no header line) · pas un export TRIADE (sans ligne d'en-tête)")?;
    let header_text = std::str::from_utf8(&data[MAGIC.len()..nl]).map_err(|_| "the export header is not UTF-8 · l'en-tête de l'export n'est pas de l'UTF-8".to_string())?;
    let header = parse_json(header_text).map_err(|e| format!("the export header is malformed ({}) · l'en-tête de l'export est mal formé ({})", e, e))?;
    let mut body: Vec<u8> = data[nl + 1..].to_vec();
    if matches!(header.get("encrypted"), Some(Value::Bool(true))) {
        let passphrase = passphrase.ok_or("the export is encrypted: a passphrase is required · l'export est chiffré : une phrase secrète est exigée")?;
        let salt = hex::decode(field_str(&header, "salt")?).map_err(|_| "the export salt is not hexadecimal · le sel de l'export n'est pas hexadécimal")?;
        let nonce: [u8; 12] = hex::decode(field_str(&header, "nonce")?)
            .map_err(|_| "the export nonce is not hexadecimal · le nonce de l'export n'est pas hexadécimal")?
            .try_into()
            .map_err(|_| "the export nonce is not 12 bytes · le nonce de l'export ne fait pas 12 octets")?;
        let kek = crate::sessions::derive_key(passphrase, &salt, field_str(&header, "kdf")?)?;
        body = chacha20poly1305_decrypt(&kek, &nonce, &body, &data[MAGIC.len()..=nl]).map_err(|_| "the export does not open: wrong passphrase or altered file · l'export ne s'ouvre pas : phrase secrète fausse ou fichier altéré".to_string())?;
    }
    let text = std::str::from_utf8(&body).map_err(|_| "the export body is not UTF-8 · le corps de l'export n'est pas de l'UTF-8".to_string())?;
    let mut entries = Vec::new();
    let mut manifests = Vec::new();
    let mut in_manifests = false;
    // les lignes se coupent au seul `\n` (un U+2028 dans une chaîne n'est pas une fin de ligne)
    // lines split on `\n` alone (a U+2028 inside a string is not a line end)
    for line in text.split('\n') {
        if line == MANIFESTS_LINE {
            in_manifests = true;
            continue;
        }
        if line.is_empty() {
            continue;
        }
        let v = parse_json(line).map_err(|e| format!("the export holds a malformed line ({}) · l'export tient une ligne mal formée ({})", e, e))?;
        if in_manifests {
            manifests.push(v);
        } else {
            entries.push(v);
        }
    }
    if entries.len() as i64 != field_int(&header, "entries")? || manifests.len() as i64 != field_int(&header, "manifests")? {
        return Err("export counts do not match its header · les comptes de l'export ne correspondent pas à son en-tête".to_string());
    }
    let anchor = header.get("anchor").cloned().ok_or("the export header carries no anchor · l'en-tête de l'export ne porte aucune ancre")?;
    Ok(Export { entries, manifests, anchor })
}

/// Les sessions détruites, lues des entrées : `{sid: certificat}` · the destroyed sessions, read from the entries.
pub fn destroyed_sessions(entries: &[Value]) -> Vec<(String, Value)> {
    let mut order: Vec<String> = Vec::new();
    let mut out: BTreeMap<String, Value> = BTreeMap::new();
    for e in entries {
        if e.get("type").and_then(|v| v.as_str()) != Some("session.key.destroyed") {
            continue;
        }
        let payload = e.get("payload").cloned().unwrap_or(Value::Null);
        let mut sid = payload.get("sid").and_then(|v| v.as_str()).map(|s| s.to_string()).filter(|s| !s.is_empty());
        if sid.is_none() {
            if let Some(rest) = e.get("stream").and_then(|v| v.as_str()).and_then(|s| s.strip_prefix("ai:")) {
                sid = Some(rest.to_string());
            }
        }
        if let Some(sid) = sid {
            if !out.contains_key(&sid) {
                order.push(sid.clone());
            }
            out.insert(sid, e.clone());
        }
    }
    order.into_iter().map(|s| (s.clone(), out.remove(&s).unwrap_or(Value::Null))).collect()
}

/// Retire du magasin `keys_dir` toute clé d'une session détruite au journal : une clé revenue
/// d'une copie antérieure à l'effacement ne survit pas. Rend les sessions retirées.
/// Removes from `keys_dir` every key of a session destroyed in the journal: a key come back from
/// a copy older than the erasure does not survive. Returns the removed sessions.
pub fn apply_tombstones(entries: &[Value], keys_dir: &Path) -> Result<Vec<Value>, String> {
    let mut removed = Vec::new();
    let sessions_dir = keys_dir.join("sessions");
    for (sid, cert) in destroyed_sessions(entries) {
        if sid.is_empty() || sid.len() > 64 || !sid.chars().all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_') {
            continue;
        }
        let path = sessions_dir.join(format!("{}.wrapped", sid));
        if !path.exists() {
            continue;
        }
        let wrapped = std::fs::read(&path).map_err(|e| format!("{} : {}", path.display(), e))?;
        let mut fh = std::fs::OpenOptions::new().read(true).write(true).open(&path).map_err(|e| format!("{} : {}", path.display(), e))?;
        fh.write_all(&vec![0u8; wrapped.len()]).map_err(|e| format!("{} : {}", path.display(), e))?;
        fh.sync_all().map_err(|e| format!("{} : {}", path.display(), e))?;
        drop(fh);
        std::fs::remove_file(&path).map_err(|e| format!("{} : {}", path.display(), e))?;
        removed.push(Value::Obj(vec![
            ("sid".into(), Value::Str(sid)),
            ("destroyed_at_seq".into(), Value::Int(cert.get("seq").and_then(|v| v.as_int()).unwrap_or(0))),
        ]));
    }
    if !removed.is_empty() {
        crate::write::fsync_dir(&sessions_dir);
    }
    Ok(removed)
}

// ------------------------------------------------------------------------------------ la restauration · the restoration

/// La vérification d'un journal restauré, liée à l'ancre de l'export comme la référence : la tête
/// atteinte (l'entrée de ce numéro porte ce hachage), le manifeste attendu présent à la chaîne,
/// les scellés signés par la clé publique attendue (celle de l'ancre quand le domicile n'en porte pas).
/// A restored journal's verification, bound to the export's anchor as the reference: the head
/// reached (the entry of that number carries that hash), the expected manifest present in the
/// chain, the seals signed by the expected public key (the anchor's when the home holds none).
pub fn verify_restored(home: &Path, anchor: &Value) -> Result<crate::journal::Report, String> {
    let expected = match anchor.get("public_key").and_then(|v| v.as_str()) {
        Some(hex) if !hex.is_empty() => {
            let bytes = hex::decode(hex).map_err(|_| "the anchor's public key is not hexadecimal · la clé publique de l'ancre n'est pas hexadécimale")?;
            let key: [u8; 32] = bytes.try_into().map_err(|_| "the anchor's public key is not 32 bytes · la clé publique de l'ancre ne fait pas 32 octets")?;
            Some(key)
        }
        _ => None,
    };
    let mut rep = crate::journal::verify_home_with(home, expected.as_ref())?;
    let aseq = field_int(anchor, "head_seq")?;
    let ahash = field_str(anchor, "head_hash")?;
    if aseq > rep.head_seq {
        rep.errors.push(format!("anchor: entry {} missing (journal truncated: last seq {}) · ancre : entrée {} absente (journal tronqué : dernier numéro {})", aseq, rep.head_seq, aseq, rep.head_seq));
        rep.ok = false;
    } else {
        let mut found: Option<String> = None;
        for seg in crate::write::segment_numbers(&home.join("journal"))? {
            let path = crate::write::segment_path(&home.join("journal"), seg);
            for obj in crate::write::read_entries(&path)? {
                if obj.get("seq").and_then(|v| v.as_int()) == Some(aseq) {
                    found = obj.get("hash").and_then(|v| v.as_str()).map(|s| s.to_string());
                }
            }
        }
        if found.as_deref() != Some(ahash) {
            rep.errors.push(format!("anchor: entry {} differs from the external anchor · ancre : l'entrée {} diffère de l'ancre externe", aseq, aseq));
            rep.ok = false;
        }
    }
    let last_manifest = anchor.get("last_manifest_hash").and_then(|v| v.as_str()).unwrap_or(ZERO);
    if last_manifest != ZERO {
        let manifests = crate::write::read_manifests(&home.join("journal"))?;
        if !manifests.iter().any(|m| m.get("hash").and_then(|v| v.as_str()) == Some(last_manifest)) {
            rep.errors.push(format!("anchor: manifest {}… absent from the chain · ancre : manifeste {}… absent de la chaîne", &last_manifest[..last_manifest.len().min(12)], &last_manifest[..last_manifest.len().min(12)]));
            rep.ok = false;
        }
    }
    Ok(rep)
}

/// Restaure un export dans un domicile NEUF · restores an export into a FRESH home.
///
/// Le journal et les manifestes seuls sont écrits — jamais de clés. Si `keys_dir` désigne un
/// magasin de clés restauré d'ailleurs, les certificats de destruction y sont rejoués : ceux du
/// journal COURANT (`tombstones_from`), qui fait foi, sinon ceux de l'export lui-même.
/// Only the journal and the manifests are written — never any key. If `keys_dir` names a key
/// store restored from elsewhere, destruction certificates are replayed there: those of the
/// CURRENT journal (`tombstones_from`), which rules, else those of the export itself.
#[allow(clippy::too_many_arguments)]
pub fn restore_export(path: &Path, dest_home: &Path, passphrase: Option<&str>, keys_dir: Option<&Path>, tombstones_from: Option<&mut Journal>) -> Result<Value, String> {
    let ex = read_export(path, passphrase)?;
    let jdir = dest_home.join("journal");
    if jdir.is_dir() && std::fs::read_dir(&jdir).map(|mut d| d.next().is_some()).unwrap_or(false) {
        return Err(format!(
            "refusing to restore over a non-empty journal at {} — restore into a fresh home · refus de restaurer au-dessus d'un journal non vide à {} — restaurer dans un domicile neuf",
            jdir.display(),
            jdir.display()
        ));
    }
    // les chaînes de l'export se vérifient AVANT tout écrit · the export's chains verify BEFORE any write
    let mut prev = ZERO.to_string();
    for e in &ex.entries {
        let seq = field_int(e, "seq")?;
        let body = entry_body(e).ok_or_else(|| format!("export entry {} is not an object · l'entrée {} de l'export n'est pas un objet", seq, seq))?;
        let e_prev = field_str(e, "prev")?.to_string();
        if e_prev != prev || entry_hash(&e_prev, &body) != field_str(e, "hash")? {
            return Err(format!("export chain broken at entry {} — nothing written · chaîne de l'export brisée à l'entrée {} — rien n'est écrit", seq, seq));
        }
        prev = field_str(e, "hash")?.to_string();
    }
    let mut prev_m = ZERO.to_string();
    for m in &ex.manifests {
        let body = manifest_body(m).ok_or_else(|| "an export manifest is not an object · un manifeste de l'export n'est pas un objet".to_string())?;
        let m_prev = field_str(m, "prev_manifest")?.to_string();
        if m_prev != prev_m || manifest_hash(&m_prev, &body) != field_str(m, "hash")? {
            return Err(format!("export manifest chain broken at segment {} — nothing written · chaîne des manifestes de l'export brisée au segment {} — rien n'est écrit", field_int(m, "seg")?, field_int(m, "seg")?));
        }
        prev_m = field_str(m, "hash")?.to_string();
    }
    let mut b = std::fs::DirBuilder::new();
    b.recursive(true);
    #[cfg(unix)]
    {
        use std::os::unix::fs::DirBuilderExt;
        b.mode(0o700);
    }
    b.create(&jdir).map_err(|e| format!("{} : {}", jdir.display(), e))?;
    #[cfg(unix)]
    {
        std::fs::set_permissions(&jdir, PermissionsExt::from_mode(0o700)).map_err(|e| format!("{} : {}", jdir.display(), e))?;
    }
    let format_path = jdir.join("FORMAT");
    write_file(&format_path, crate::write::FORMAT_MARKER.as_bytes(), 0o644)?;
    #[cfg(unix)]
    std::fs::set_permissions(&format_path, PermissionsExt::from_mode(0o600)).map_err(|e| format!("{} : {}", format_path.display(), e))?;
    // un fichier par segment : les scellés selon leurs manifestes, l'actif en dernier
    // one file per segment: the sealed ones per their manifests, the active one last
    let mut by_seg: BTreeMap<i64, Vec<Value>> = BTreeMap::new();
    let ranges: Vec<(i64, i64)> = ex.manifests.iter().map(|m| (field_int(m, "first_seq").unwrap_or(0), field_int(m, "last_seq").unwrap_or(0))).collect();
    for m in &ex.manifests {
        let first = field_int(m, "first_seq")? - 1;
        let last = field_int(m, "last_seq")?;
        let lo = first.clamp(0, ex.entries.len() as i64) as usize;
        let hi = last.clamp(lo as i64, ex.entries.len() as i64) as usize;
        by_seg.insert(field_int(m, "seg")?, ex.entries[lo..hi].to_vec());
    }
    let rest: Vec<Value> = ex.entries.iter().filter(|e| {
        let seq = e.get("seq").and_then(|v| v.as_int()).unwrap_or(0);
        !ranges.iter().any(|(f, l)| *f <= seq && seq <= *l)
    }).cloned().collect();
    if !rest.is_empty() {
        let seg = by_seg.keys().next_back().map(|k| k + 1).unwrap_or(1);
        by_seg.insert(seg, rest);
    }
    let sealed: Vec<i64> = ex.manifests.iter().map(|m| field_int(m, "seg").unwrap_or(0)).collect();
    for (seg, entries) in &by_seg {
        let spath = crate::write::segment_path(&jdir, *seg);
        let mut text = String::new();
        for e in entries {
            text.push_str(&canonical_json(e));
            text.push('\n');
        }
        write_file(&spath, text.as_bytes(), 0o644)?;
        if sealed.contains(seg) {
            #[cfg(unix)]
            std::fs::set_permissions(&spath, PermissionsExt::from_mode(0o444)).map_err(|e| format!("{} : {}", spath.display(), e))?;
        }
    }
    if !ex.manifests.is_empty() {
        let mpath = jdir.join("manifests.jl");
        let mut text = String::new();
        for m in &ex.manifests {
            text.push_str(&canonical_json(m));
            text.push('\n');
        }
        append_file(&mpath, text.as_bytes())?;
    }
    let mut removed = Vec::new();
    if let Some(keys_dir) = keys_dir {
        let entries: Vec<Value> = match tombstones_from {
            Some(current) => {
                current.lock()?;
                let r = current.entries();
                current.unlock();
                r?
            }
            None => ex.entries.clone(),
        };
        removed = apply_tombstones(&entries, keys_dir)?;
    }
    let mut j = Journal::open(dest_home)?;
    let torn = j.take_torn();
    let _ = torn;
    let a = &ex.anchor;
    let rep = verify_restored(dest_home, a)?;
    drop(j);
    Ok(Value::Obj(vec![
        ("home".into(), Value::Str(dest_home.display().to_string())),
        ("entries".into(), Value::Int(ex.entries.len() as i64)),
        ("manifests".into(), Value::Int(ex.manifests.len() as i64)),
        ("verified".into(), Value::Bool(rep.ok)),
        ("errors".into(), Value::Arr(rep.errors.iter().map(|e| Value::Str(e.clone())).collect())),
        ("tombstones_replayed".into(), Value::Arr(removed)),
    ]))
}

/// Un fichier écrit d'un bloc et synchronisé · a file written at once and synced.
fn write_file(path: &Path, data: &[u8], mode: u32) -> Result<(), String> {
    let mut opts = std::fs::OpenOptions::new();
    opts.write(true).create(true).truncate(true);
    #[cfg(unix)]
    opts.mode(mode);
    let _ = mode;
    let mut fd = opts.open(path).map_err(|e| format!("{} : {}", path.display(), e))?;
    fd.write_all(data).map_err(|e| format!("{} : {}", path.display(), e))?;
    fd.sync_all().map_err(|e| format!("{} : {}", path.display(), e))?;
    Ok(())
}

/// Un fichier complété d'un bloc et synchronisé · a file appended at once and synced.
fn append_file(path: &Path, data: &[u8]) -> Result<(), String> {
    let mut opts = std::fs::OpenOptions::new();
    opts.append(true).create(true);
    #[cfg(unix)]
    opts.mode(0o644);
    let mut fd = opts.open(path).map_err(|e| format!("{} : {}", path.display(), e))?;
    fd.write_all(data).map_err(|e| format!("{} : {}", path.display(), e))?;
    fd.sync_all().map_err(|e| format!("{} : {}", path.display(), e))?;
    Ok(())
}

// ================================================================================== la ligne de commande · the command line

/// Les sous-commandes `export` et `restore` · the `export` and `restore` subcommands.
pub fn run_command(cmd: &str, args: &Args) -> CmdResult {
    match cmd {
        "export" => cmd_export(args),
        "restore" => cmd_restore(args),
        other => Err(format!("commande inconnue · unknown command {}", other)),
    }
}

fn cmd_export(args: &Args) -> CmdResult {
    let home = args.home()?;
    let out = args.path("--out")?;
    let passphrase = if args.has("--encrypt") { args.passphrase()?.filter(|p| !p.is_empty()) } else { None };
    if args.has("--encrypt") && passphrase.is_none() {
        return Err("--encrypt demande une phrase secrète : --passphrase-file (ou une phrase sur l'entrée standard) · --encrypt needs a passphrase: --passphrase-file (or a passphrase on standard input)".to_string());
    }
    let mut j = args.journal(&home)?;
    let res = export_journal(&mut j, &out, passphrase.as_deref())?;
    let torn = j.take_torn();
    if !torn.is_empty() {
        crate::write::say(&format!("queue coupée retirée : {} octets rejetés · torn tail removed: {} bytes rejected", torn.iter().sum::<u64>(), torn.iter().sum::<u64>()));
    }
    let entries = res.get("entries").and_then(|v| v.as_int()).unwrap_or(0);
    let encrypted = if passphrase.is_some() { " (chiffré · encrypted)" } else { "" };
    crate::write::say(&format!("export posé · export laid : {} ({} entrées · entries){}", out.display(), entries, encrypted));
    crate::write::emit(&res);
    Ok(std::process::ExitCode::SUCCESS)
}

fn cmd_restore(args: &Args) -> CmdResult {
    let from = args.path("--from")?;
    let to = args.path("--to")?;
    let passphrase = args.passphrase()?.filter(|p| !p.is_empty());
    let keys_dir = args.get("--keys").map(PathBuf::from);
    let mut current = match (keys_dir.is_some(), args.get("--home")) {
        (true, Some(home)) if Path::new(home).join("journal").is_dir() => Some(args.journal(Path::new(home))?),
        _ => None,
    };
    let res = restore_export(&from, &to, passphrase.as_deref(), keys_dir.as_deref(), current.as_mut())?;
    let verified = matches!(res.get("verified"), Some(Value::Bool(true)));
    let entries = res.get("entries").and_then(|v| v.as_int()).unwrap_or(0);
    let replayed = res.get("tombstones_replayed").map(|v| if let Value::Arr(a) = v { a.len() } else { 0 }).unwrap_or(0);
    crate::write::say(&format!(
        "restauré · restored : {} entrées · entries vers · to {} ({} destruction(s) rejouée(s) · tombstones replayed)",
        entries,
        to.display(),
        replayed
    ));
    if !verified {
        for e in res.get("errors").into_iter().filter_map(|v| if let Value::Arr(a) = v { Some(a) } else { None }).flatten() {
            if let Value::Str(s) = e {
                crate::write::say(s);
            }
        }
    }
    crate::write::emit(&res);
    Ok(if verified { std::process::ExitCode::SUCCESS } else { std::process::ExitCode::from(1) })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn destroyed_sessions_read_the_certificate_or_the_stream() {
        let a = parse_json(r#"{"seq":3,"type":"session.key.destroyed","stream":"ai:s-1","payload":{"sid":"s-1"}}"#).unwrap();
        let b = parse_json(r#"{"seq":5,"type":"session.key.destroyed","stream":"ai:s-2","payload":{}}"#).unwrap();
        let c = parse_json(r#"{"seq":6,"type":"session.turn","stream":"ai:s-1","payload":{}}"#).unwrap();
        let out = destroyed_sessions(&[a, b, c]);
        assert_eq!(out.iter().map(|(s, _)| s.as_str()).collect::<Vec<_>>(), vec!["s-1", "s-2"]);
        assert_eq!(out[1].1.get("seq").and_then(|v| v.as_int()), Some(5));
    }
}
