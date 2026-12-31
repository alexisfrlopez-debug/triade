#![allow(dead_code)]   // des aides partagées par plusieurs épreuves : chacune n'en utilise qu'une part · helpers shared by several trials: each uses but a part
//! Ce que partagent les épreuves sur les domiciles gelés : lire un champ, nommer le genre d'une erreur, trier les genres, sceller
//! et désceller les segments scellés le temps d'un verdict.
//! What the trials over the frozen homes share: read a field, name an error's kind, sort the kinds, seal and unseal the sealed
//! segments for the time of a verdict.
use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use triade_rs::json::Value;
use triade_rs::parse_json;

pub fn field<'a>(v: &'a Value, key: &str) -> Option<&'a Value> {
    match v {
        Value::Obj(fields) => fields.iter().find(|(k, _)| k == key).map(|(_, x)| x),
        _ => None,
    }
}

/// Le genre d'une erreur, par mots-clés — le classifieur du harnais différentiel (`triade/tests/test_differential.py`), porté à l'identique ·
/// an error's kind, by keywords — the differential harness' classifier (`triade/tests/test_differential.py`), ported identically.
pub fn kind(msg: &str) -> String {
    let low = msg.to_lowercase();
    let table: &[(&str, &str)] = &[
        ("malformed line", "malformed line"),
        ("malformed entry hash", "malformed entry hash"),
        ("hash mismatch", "hash mismatch"),
        ("prev_manifest mismatch", "prev_manifest mismatch"),
        ("prev mismatch", "prev_manifest mismatch"),
        ("merkle root", "Merkle root"),
        ("merkle inclusion", "Merkle root"),
        ("digest mismatch", "digest mismatch"),
        ("bounds mismatch", "bounds mismatch"),
        ("unsigned", "unsigned"),
        ("signature invalid", "signature invalid"),
        ("signature malformed", "signature invalid"),
        ("signature", "signature invalid"),
        ("writable", "writable"),
        ("unsealed", "unsealed"),
        ("torn", "torn"),
        ("seq", "seq"),
        ("format", "format"),
        ("no public key", "no public key"),
        ("aucune clé publique", "no public key"),
        ("public key", "key"),
        ("clé publique", "key"),
        ("clef", "key"),
        ("identity", "identity"),
        ("refused", "refused"),
        ("entry missing", "entry missing"),
        ("entrée sans", "entry missing"),
        ("sans '", "entry missing"),
        ("malformed", "malformed"),
        ("unexpected end", "unexpected end"),
        ("trailing", "trailing"),
        ("not found", "not found"),
        ("absent", "absent"),
    ];
    for (word, k) in table {
        if low.contains(word) {
            return k.to_string();
        }
    }
    msg.chars().take(30).collect()
}

/// Les genres d'une liste d'erreurs, triés — les doublons comptent · the kinds of an error list, sorted — duplicates count.
pub fn kinds_of<I, S>(errors: I) -> Vec<String>
where
    I: IntoIterator<Item = S>,
    S: AsRef<str>,
{
    let mut out = errors.into_iter().map(|e| kind(e.as_ref())).collect::<Vec<_>>();
    out.sort();
    out
}

/// Les genres d'une liste d'erreurs en forme de valeur JSON, triés — les doublons comptent · the kinds of an error list in JSON form, sorted — duplicates count.
pub fn kinds_of_value(errors: &Value) -> Vec<String> {
    match errors {
        Value::Arr(items) => kinds_of(items.iter().filter_map(|x| x.as_str())),
        _ => Vec::new(),
    }
}

/// Le seul segment scellé qu'un domicile garde inscriptible : c'est le sujet de ce domicile · the one sealed segment a home keeps writable: that home's subject
pub const WRITABLE_SUBJECT: (&str, &str) = ("sealed-writable", "seg-00000001.jl");

pub fn seal_again(home: &Path) -> Vec<(PathBuf, u32)> {
    let mut restored = Vec::new();
    let manifests = home.join("journal").join("manifests.jl");
    if let Ok(text) = fs::read_to_string(&manifests) {
        for line in text.lines().filter(|l| !l.trim().is_empty()) {
            if let Ok(m) = parse_json(line) {
                if let Some(seg) = field(&m, "seg").and_then(|x| x.as_int()) {
                    let path = home.join("journal").join(format!("seg-{:08}.jl", seg));
                    if home.file_name().and_then(|n| n.to_str()) == Some(WRITABLE_SUBJECT.0) && path.file_name().and_then(|n| n.to_str()) == Some(WRITABLE_SUBJECT.1) {
                        continue;
                    }
                    if let Ok(meta) = fs::metadata(&path) {
                        let mode = meta.permissions().mode();
                        restored.push((path.clone(), mode));
                        let mut perm = meta.permissions();
                        perm.set_mode(0o444);
                        fs::set_permissions(&path, perm).unwrap();
                    }
                }
            }
        }
    }
    restored
}

pub fn unseal(restored: Vec<(PathBuf, u32)>) {
    for (path, mode) in restored {
        if let Ok(meta) = fs::metadata(&path) {
            let mut perm = meta.permissions();
            perm.set_mode(mode);
            let _ = fs::set_permissions(&path, perm);
        }
    }
}

/// Une copie d'un domicile gelé, ailleurs (les modes suivent) — pour les épreuves qui changent ses modes et ne doivent pas
/// courir contre une autre épreuve sur le même dossier · a copy of a frozen home, elsewhere (modes follow) — for the trials
/// that change its modes and must not race another trial over the same folder.
pub fn copy_home(src: &Path, dst: &Path) {
    fs::create_dir_all(dst).expect("the copy's folder is created · le dossier de la copie se crée");
    for entry in fs::read_dir(src).expect("the frozen home reads · le domicile gelé se lit") {
        let path = entry.expect("an entry · une entrée").path();
        let to = dst.join(path.file_name().expect("a name · un nom"));
        if path.is_dir() {
            copy_home(&path, &to);
        } else {
            fs::copy(&path, &to).expect("a file is copied · un fichier se copie");
        }
    }
}
