//! La suite gelée du format 2, tenue par l'implantation Rust — octet pour octet.
//! Format 2's frozen suite, held by the Rust implementation — byte for byte.

use std::path::PathBuf;

fn vectors() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("..").join("conformity").join("vectors")
}

#[test]
fn the_frozen_suite_is_held_byte_for_byte() {
    let dir = vectors();
    assert!(dir.join("crypto.json").is_file(), "the frozen suite lives at {}", dir.display());
    let verdict = triade_rs::conformity_run(&dir).expect("the suite reads");
    let failed: Vec<String> = verdict.checks.iter().filter(|c| !c.1).map(|c| format!("{}: {}", c.0, c.2)).collect();
    assert!(verdict.ok, "divergences · divergences:\n{}", failed.join("\n"));
    assert!(verdict.checks.len() >= 30, "every vector is judged: {} checks", verdict.checks.len());
}

#[test]
fn a_tampered_vector_would_fail() {
    // une copie du dossier des vecteurs, un octet changé : la suite doit le nommer
    // a copy of the vectors folder, one byte changed: the suite must name it
    let src = vectors();
    let dir = std::env::temp_dir().join(format!("triade-rs-tampered-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    for name in ["crypto.json", "jcs.json", "domain-hash.json", "merkle.json", "chain.json", "identity.json"] {
        std::fs::copy(src.join(name), dir.join(name)).unwrap();
    }
    let text = std::fs::read_to_string(dir.join("chain.json")).unwrap();
    let tampered = text.replacen("c5d87cefdb129086", "0000000000000000", 1);
    assert_ne!(text, tampered);
    std::fs::write(dir.join("chain.json"), tampered).unwrap();
    let verdict = triade_rs::conformity_run(&dir).unwrap();
    std::fs::remove_dir_all(&dir).unwrap();
    assert!(!verdict.ok);
    assert!(verdict.checks.iter().any(|c| c.0 == "chain.entries" && !c.1));
}

#[test]
fn the_corrected_identity_spelling_is_refused() {
    // « corriger » triale- en triade- dans les vecteurs : la suite doit le nommer — ces octets sont signés et ancrés
    // "correcting" triale- to triade- in the vectors: the suite must name it — these bytes are signed and anchored
    let src = vectors();
    let dir = std::env::temp_dir().join(format!("triade-rs-identity-corrected-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    for name in ["crypto.json", "jcs.json", "domain-hash.json", "merkle.json", "chain.json", "identity.json"] {
        std::fs::copy(src.join(name), dir.join(name)).unwrap();
    }
    let text = std::fs::read_to_string(dir.join("identity.json")).unwrap();
    // 747269616c652d = "triale-" ; 7472696164652d = "triade-"
    let corrected = text.replace("747269616c652d", "7472696164652d");
    assert_ne!(text, corrected);
    std::fs::write(dir.join("identity.json"), corrected).unwrap();
    let verdict = triade_rs::conformity_run(&dir).unwrap();
    std::fs::remove_dir_all(&dir).unwrap();
    assert!(!verdict.ok);
    let named: Vec<&str> = verdict.checks.iter().filter(|c| !c.1).map(|c| c.0.as_str()).collect();
    assert!(named.contains(&"identity.statement_domain"), "the statement domain must be named: {:?}", named);
    assert!(named.contains(&"identity.entry_domain"), "the entry domain must be named: {:?}", named);
}

#[test]
fn the_frozen_identity_domains_are_pinned_in_the_suite() {
    // les octets signés dans la déclaration de rotation ancrée (indice 4638315781) · the bytes signed in the anchored rotation statement (index 4638315781)
    assert_eq!(triade_rs::identity::STATEMENT_DOMAIN, b"triale-rotation-v1\x00");
    assert_eq!(triade_rs::identity::ENTRY_DOMAIN, b"triale-identity-entry-v1\x00");
    let verdict = triade_rs::conformity_run(&vectors()).unwrap();
    let held: Vec<&str> = verdict.checks.iter().filter(|c| c.1 && c.0.starts_with("identity.")).map(|c| c.0.as_str()).collect();
    for name in ["identity.statement_domain", "identity.entry_domain", "identity.statement.sign", "identity.statement.verify",
                 "identity.refuses the corrected spelling", "identity.entry.sign", "identity.entry.check_signed holds",
                 "identity.entry refuses the corrected spelling"] {
        assert!(held.contains(&name), "{} must be held and named: {:?}", name, held);
    }
}
