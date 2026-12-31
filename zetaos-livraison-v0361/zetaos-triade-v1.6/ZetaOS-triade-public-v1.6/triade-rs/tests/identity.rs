//! Les épreuves du module d'identité — les FONCTIONS du module, non leur re-dérivation : le vecteur gelé épingle les empreintes et la
//! vérification de déclaration ; chaque faute se nomme ; et la continuité rend, sur seize domiciles gelés écrits par la référence Python
//! (l'oracle), exactement le verdict, la piste et les fautes consignés par elle. Avant ces épreuves, aucune n'appelait `continuity`,
//! `verify_statement`, `entry_hash` ou `statement_hash` : la mutation du crate l'a nommé (29 survivants dans `identity.rs`).
//! The identity module's trials — the module's FUNCTIONS, not their re-derivation: the frozen vector pins the fingerprints and the
//! statement verification; every fault is named; and continuity returns, over sixteen frozen homes written by the Python reference
//! (the oracle), exactly the verdict, trail and faults it recorded. Before these trials, none called `continuity`, `verify_statement`,
//! `entry_hash` or `statement_hash`: the crate's mutation run named it (29 survivors in `identity.rs`).

use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use triade_rs::identity::{check_signed, continuity, entry_hash, statement_hash, verify_statement};
use triade_rs::json::{canonical_json, Value};
use triade_rs::parse_json;

fn conformity_dir(part: &str) -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("..").join("conformity").join(part)
}

fn field<'a>(v: &'a Value, key: &str) -> Option<&'a Value> {
    match v {
        Value::Obj(fields) => fields.iter().find(|(k, _)| k == key).map(|(_, x)| x),
        _ => None,
    }
}

fn text(v: &Value, key: &str) -> String {
    field(v, key).and_then(|x| x.as_str()).unwrap_or("").to_string()
}

fn without(v: &Value, key: &str) -> Value {
    match v {
        Value::Obj(fields) => Value::Obj(fields.iter().filter(|(k, _)| k != key).cloned().collect()),
        other => other.clone(),
    }
}

fn with(v: &Value, key: &str, value: Value) -> Value {
    let mut fields = without(v, key);
    if let Value::Obj(ref mut f) = fields {
        f.push((key.to_string(), value));
    }
    fields
}

fn obj(pairs: &[(&str, Value)]) -> Value {
    Value::Obj(pairs.iter().map(|(k, v)| (k.to_string(), v.clone())).collect())
}

/// Le vecteur gelé : l'entrée d'identité avec sa signature, la déclaration avec son bloc de signature (comme la référence la signe) ·
/// The frozen vector: the identity entry with its signature, the statement with its signature block (as the reference signs it).
struct Frozen {
    entry: Value,
    statement: Value,
    v: Value,
}

fn frozen() -> Frozen {
    let v = parse_json(&fs::read_to_string(conformity_dir("vectors").join("identity.json")).unwrap()).unwrap();
    let raw_entry = field(&v, "entry").cloned().unwrap_or(Value::Null);
    let entry = with(&raw_entry, "sig", Value::Str(text(&v, "entry_sig_hex")));
    let raw_statement = field(&v, "statement").cloned().unwrap_or(Value::Null);
    let signature = obj(&[
        ("algorithm", Value::Str("Ed25519".into())),
        ("domain", Value::Str("triale-rotation-v1".into())),
        ("public_key", Value::Str(text(&raw_statement, "from"))),
        ("value", Value::Str(text(&v, "statement_sig_hex"))),
    ]);
    let statement = with(&raw_statement, "signature", signature);
    Frozen { entry, statement, v }
}

#[test]
fn the_frozen_vector_pins_the_module_fingerprints() {
    let f = frozen();
    assert_eq!(entry_hash(&f.entry), text(&f.v, "entry_hash_hex"));
    assert_eq!(statement_hash(&f.statement), text(&f.v, "statement_hash_hex"));
    // l'empreinte ne dépend pas de la signature · the fingerprint does not depend on the signature
    let unsigned = without(&f.entry, "sig");
    assert_eq!(entry_hash(&unsigned), entry_hash(&f.entry));
    assert_ne!(entry_hash(&with(&unsigned, "schema", Value::Int(2))), entry_hash(&f.entry));
    assert_eq!(statement_hash(&without(&f.statement, "signature")), statement_hash(&f.statement));
}

#[test]
fn verify_statement_holds_for_the_frozen_statement() {
    let f = frozen();
    let res = verify_statement(&f.statement, Some(&text(&f.statement, "from")));
    assert_eq!(field(&res, "ok"), Some(&Value::Bool(true)), "errors: {:?}", canonical_json(field(&res, "errors").unwrap_or(&Value::Null)));
    assert_eq!(field(&res, "errors"), Some(&Value::Arr(Vec::new())));
    assert_eq!(text(&res, "hash"), text(&f.v, "statement_hash_hex"));
    assert_eq!(text(&res, "from"), text(&f.statement, "from"));
    assert_eq!(field(&res, "to").cloned(), field(&f.statement, "to").cloned());
    assert_eq!(text(&res, "issued"), text(&f.statement, "issued"));
    // sans clef attendue, la déclaration tient aussi · with no expected key, the statement holds too
    assert_eq!(field(&verify_statement(&f.statement, None), "ok"), Some(&Value::Bool(true)));
    assert_eq!(field(&verify_statement(&f.statement, Some("")), "ok"), Some(&Value::Bool(true)));
}

fn errors_of(res: &Value) -> Vec<String> {
    match field(res, "errors") {
        Some(Value::Arr(items)) => items.iter().filter_map(|x| x.as_str().map(str::to_string)).collect(),
        _ => Vec::new(),
    }
}

#[test]
fn verify_statement_names_each_fault() {
    let f = frozen();
    let from = text(&f.statement, "from");
    let other = "11".repeat(32);
    // une autre clef attendue · another expected key
    let res = verify_statement(&f.statement, Some(&other));
    assert_eq!(field(&res, "ok"), Some(&Value::Bool(false)));
    assert_eq!(errors_of(&res), vec![format!("from: not the expected key · n'est pas la clef attendue ({})", other)]);
    // la signature ne tient plus · the signature no longer holds
    let sig = field(&f.statement, "signature").cloned().unwrap_or(Value::Null);
    let value = text(&sig, "value");
    let flipped = format!("{}{}", &value[..value.len() - 1], if value.ends_with('0') { "1" } else { "0" });
    let tampered = with(&f.statement, "signature", with(&sig, "value", Value::Str(flipped)));
    assert_eq!(errors_of(&verify_statement(&tampered, Some(&from))), vec!["signature: does not hold for the key named as 'from' · ne tient pas pour la clef dite « from »".to_string()]);
    // le bloc de signature nomme une autre clef · the signature block names another key
    let renamed = with(&f.statement, "signature", with(&sig, "public_key", Value::Str(other.clone())));
    assert_eq!(errors_of(&verify_statement(&renamed, Some(&from))), vec!["signature: names another key than 'from' · nomme une autre clé que « from »".to_string()]);
    // un énoncé modifié après la signature · a statement changed after signing
    let edited = with(&f.statement, "project", Value::Str("another".into()));
    assert_eq!(errors_of(&verify_statement(&edited, Some(&from))), vec!["signature: does not hold for the key named as 'from' · ne tient pas pour la clef dite « from »".to_string()]);
    // la clef « from » illisible · the 'from' key unreadable
    let unreadable = with(&without(&f.statement, "signature"), "from", Value::Str("zz".into()));
    assert_eq!(errors_of(&verify_statement(&unreadable, None)), vec![
        "signature: malformed · mal formée (key or signature not hexadecimal)".to_string(),
        "signature: does not hold for the key named as 'from' · ne tient pas pour la clef dite « from »".to_string(),
    ]);
    // le bloc de signature n'est pas un objet · the signature block is not an object
    let no_block = with(&f.statement, "signature", Value::Str("none".into()));
    assert_eq!(errors_of(&verify_statement(&no_block, None)), vec![
        "signature: malformed · mal formée (key or signature not hexadecimal)".to_string(),
        "signature: does not hold for the key named as 'from' · ne tient pas pour la clef dite « from »".to_string(),
    ]);
    // un bloc sans signature · a block without a signature
    let no_value = with(&f.statement, "signature", without(&sig, "value"));
    assert_eq!(errors_of(&verify_statement(&no_value, None)).len(), 2);
    // n'est pas une déclaration de rotation : le type se nomme, et le corps modifié rompt la signature · not a rotation statement: the type is named, and the changed body breaks the signature
    let mistyped = with(&f.statement, "_type", Value::Str("triade-rotation-statement/v2".into()));
    let e = errors_of(&verify_statement(&mistyped, None));
    assert_eq!(e, vec![
        "type: not a rotation statement · n'est pas une déclaration de rotation".to_string(),
        "signature: does not hold for the key named as 'from' · ne tient pas pour la clef dite « from »".to_string(),
    ]);
    // un document qui n'est pas un objet · a document that is not an object
    let e = errors_of(&verify_statement(&Value::Arr(Vec::new()), None));
    assert!(e.iter().any(|x| x.starts_with("type:")) && e.iter().any(|x| x.starts_with("signature: malformed")));
}

#[test]
fn verify_statement_refuses_a_malformed_destination_key() {
    let f = frozen();
    let good = "0a".repeat(32);
    // toute destination autre que celle du vecteur change le corps signé : la faute de signature est attendue partout, seule compte la faute « to » ·
    // any destination other than the vector's changes the signed body: the signature fault is expected everywhere, only the "to" fault counts
    let to = |v: Value| errors_of(&verify_statement(&with(&f.statement, "to", v), None)).into_iter().filter(|e| e.starts_with("to:")).collect::<Vec<_>>();
    let malformed = vec!["to: malformed public key · clef publique mal formée".to_string()];
    // soixante-quatre hexadécimales minuscules : aucune faute « to » · sixty-four lowercase hex digits: no "to" fault
    assert_eq!(to(Value::Str(good.clone())), Vec::<String>::new());
    // absente ou nulle : aucune faute « to » · absent or null: no "to" fault
    assert_eq!(to(Value::Null), Vec::<String>::new());
    assert_eq!(errors_of(&verify_statement(&without(&f.statement, "to"), None)).into_iter().filter(|e| e.starts_with("to:")).collect::<Vec<_>>(), Vec::<String>::new());
    for bad in ["xyz".to_string(), "0A".repeat(32), format!("{}z", &good[..63]), good[..63].to_string(), format!("0{}", good)] {
        assert_eq!(to(Value::Str(bad.clone())), malformed, "{:?} must be refused", bad);
    }
    assert_eq!(to(Value::Int(12)), malformed);
}

#[test]
fn check_signed_holds_for_the_frozen_entry_and_names_its_faults() {
    let f = frozen();
    assert!(check_signed(&f.entry).is_empty(), "{:?}", check_signed(&f.entry));
    let malformed = "signature: malformed · mal formée (key or signature not hexadecimal)".to_string();
    let does_not_hold = "signature: does not hold for signed_by · ne tient pas pour signed_by".to_string();
    // la clef signataire est illisible, la signature est lisible · the signing key is unreadable, the signature readable
    let bad_key = with(&f.entry, "signed_by", Value::Str("zz".into()));
    assert_eq!(check_signed(&bad_key), vec![malformed.clone(), does_not_hold.clone()]);
    // la signature est illisible, la clef est lisible · the signature is unreadable, the key readable
    let bad_sig = with(&f.entry, "sig", Value::Str("nothex!".into()));
    assert_eq!(check_signed(&bad_sig), vec![malformed.clone(), does_not_hold.clone()]);
    // les deux sont lisibles, la signature ne tient pas : pas de « mal formée » · both readable, the signature does not hold: no "malformed"
    let wrong_sig = with(&f.entry, "sig", Value::Str("00".repeat(64)));
    assert_eq!(check_signed(&wrong_sig), vec![does_not_hold.clone()]);
    // une signature d'une autre longueur · a signature of another length
    assert_eq!(check_signed(&with(&f.entry, "sig", Value::Str("00".repeat(32)))), vec![does_not_hold.clone()]);
    // le schéma inconnu se nomme ; le corps changé rompt la signature, sans « mal formée » · the unknown schema is named; the changed body breaks the signature, with no "malformed"
    let faults = check_signed(&with(&f.entry, "schema", Value::Int(2)));
    assert_eq!(faults, vec!["schema: unknown · inconnu (2)".to_string(), does_not_hold.clone()]);
    assert_eq!(check_signed(&with(&f.entry, "schema", Value::Null))[0], "schema: unknown · inconnu (null)");
    // une entrée vide · an empty entry
    assert_eq!(check_signed(&Value::Obj(Vec::new())), vec!["schema: unknown · inconnu (null)".to_string(), malformed.clone(), does_not_hold.clone()]);
}

fn homes() -> Vec<PathBuf> {
    let mut dirs: Vec<PathBuf> = fs::read_dir(conformity_dir("fixtures").join("identity"))
        .expect("conformity/fixtures/identity must exist · doit exister")
        .map(|e| e.unwrap().path())
        .filter(|p| p.is_dir())
        .collect();
    dirs.sort();
    dirs
}

/// Les segments scellés redeviennent illisibles en écriture, comme sur le domicile vivant (le dépôt ne garde que le bit d'exécution) ;
/// rendus ensuite comme ils étaient. · The sealed segments become read-only again, as on the live home (the repository keeps only the
/// execution bit); restored afterwards as they were.
fn seal_again(home: &Path) -> Vec<(PathBuf, u32)> {
    let mut restored = Vec::new();
    let manifests = home.join("journal").join("manifests.jl");
    if let Ok(text) = fs::read_to_string(&manifests) {
        for line in text.lines().filter(|l| !l.trim().is_empty()) {
            if let Ok(m) = parse_json(line) {
                if let Some(seg) = field(&m, "seg").and_then(|x| x.as_int()) {
                    let path = home.join("journal").join(format!("seg-{:08}.jl", seg));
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

fn unseal(restored: Vec<(PathBuf, u32)>) {
    for (path, mode) in restored {
        if let Ok(meta) = fs::metadata(&path) {
            let mut perm = meta.permissions();
            perm.set_mode(mode);
            let _ = fs::set_permissions(&path, perm);
        }
    }
}

#[test]
fn sixteen_frozen_homes_cover_the_verdicts() {
    let dirs = homes();
    assert_eq!(dirs.len(), 16, "{:?}", dirs.iter().map(|p| p.file_name().unwrap().to_string_lossy().into_owned()).collect::<Vec<_>>());
    for name in ["none", "linked-genesis", "linked-rotation", "linked-two-segments", "revoked", "revoked-after-rotation", "linked-journal-altered"] {
        assert!(dirs.iter().any(|p| p.file_name().map(|n| n == name).unwrap_or(false)), "{} is missing · manque", name);
    }
    // aucun domicile gelé ne porte de graine · no frozen home carries a seed
    for home in &dirs {
        for entry in fs::read_dir(home.join("keys")).unwrap() {
            let name = entry.unwrap().file_name().to_string_lossy().to_string();
            assert_eq!(name, "identity.pub", "a frozen home keeps its public key only · un domicile gelé ne garde que sa clef publique ({:?})", home);
        }
    }
}

#[test]
fn continuity_agrees_with_the_reference_on_every_frozen_home() {
    let mut compared = 0;
    for home in homes() {
        let expected = parse_json(&fs::read_to_string(home.join("expected.json")).unwrap()).unwrap();
        let restored = seal_again(&home);
        let got = continuity(&home).unwrap_or_else(|e| panic!("{:?}: continuity failed · a échoué : {}", home.display(), e));
        unseal(restored);
        let name = home.file_name().unwrap().to_string_lossy();
        for key in ["verdict", "identity", "errors", "trail", "journal_verified", "public_key"] {
            assert_eq!(
                canonical_json(field(&got, key).unwrap_or(&Value::Null)),
                canonical_json(field(&expected, key).unwrap_or(&Value::Null)),
                "{}: {} differs from the reference · diffère de la référence",
                name,
                key
            );
        }
        compared += 1;
    }
    assert_eq!(compared, 16);
}
