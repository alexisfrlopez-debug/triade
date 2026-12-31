//! Les épreuves du lecteur — vingt-trois domiciles gelés, altérés de toutes les façons qu'un journal peut l'être (queue coupée, ligne
//! dédoublée, lignes voisinées, octet basculé, segment scellé devenu inscriptible ou tronqué, manifeste retouché, absent ou privé de son compte, clef
//! absente, marqueur d'un autre format, ligne illisible), verdict consigné par la référence Python (l'oracle) : comptes, bornes et
//! genres d'erreur. Avant ces épreuves, la lecture des queues coupées, l'énumération des segments et le segment scellé inscriptible
//! n'étaient sous aucun essai Rust : la mutation du crate l'a nommé (treize survivants dans `journal.rs`).
//! The reader's trials — twenty-three frozen homes, altered every way a journal can be (a cut tail, a doubled line, neighbouring lines
//! swapped, a flipped byte, a sealed segment become writable or truncated, a retouched, absent or count-less manifest, an absent key, a marker of
//! another format, an unreadable line), verdict recorded by the Python reference (the oracle): counts, bounds and error kinds. Before
//! these trials, the reading of cut tails, the enumeration of segments and the writable sealed segment were under no Rust trial: the
//! crate's mutation run named it (thirteen survivors in `journal.rs`).

use std::fs;
use std::path::{Path, PathBuf};
use triade_rs::journal::{head, verify_home, verify_home_bound, Bindings};
use triade_rs::json::{canonical_json, Value};
use triade_rs::parse_json;

mod common;
use common::{copy_home, field, kinds_of_value, seal_again, unseal};

fn fixtures() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("..").join("conformity").join("fixtures").join("reader")
}

fn homes() -> Vec<PathBuf> {
    let mut dirs: Vec<PathBuf> = fs::read_dir(fixtures()).expect("conformity/fixtures/reader must exist · doit exister").map(|e| e.unwrap().path()).filter(|p| p.is_dir()).collect();
    dirs.sort();
    dirs
}

/// Les segments scellés redeviennent illisibles en écriture, comme sur le domicile vivant (le dépôt ne garde que le bit d'exécution) ;
/// rendus ensuite comme ils étaient. Le domicile « sealed-writable » garde inscriptible le seul segment qui est son sujet : son autre
/// segment scellé se scelle comme celui de tout domicile — dans tout clone neuf, sinon, le verdict consigné ne revenait pas.
/// The sealed segments become read-only again, as on the live home (the repository keeps only the execution bit); restored afterwards
/// as they were. The "sealed-writable" home keeps writable the one segment that is its subject: its other sealed segment is sealed
/// as any home's — in every fresh clone, otherwise, the recorded verdict did not come back.
#[test]
fn twenty_three_frozen_homes_cover_the_reader() {
    let dirs = homes();
    assert_eq!(dirs.len(), 23, "{:?}", dirs.iter().map(|p| p.file_name().unwrap().to_string_lossy().into_owned()).collect::<Vec<_>>());
    for home in &dirs {
        if home.join("keys").exists() {
            for entry in fs::read_dir(home.join("keys")).unwrap() {
                assert_eq!(entry.unwrap().file_name().to_string_lossy(), "identity.pub", "a frozen home keeps its public key only · un domicile gelé ne garde que sa clef publique ({:?})", home);
            }
        }
    }
}

#[test]
fn the_reader_agrees_with_the_reference_on_every_frozen_home() {
    let mut intact = 0;
    for home in homes() {
        let name = home.file_name().unwrap().to_string_lossy().into_owned();
        let expected = parse_json(&fs::read_to_string(home.join("expected.json")).unwrap()).unwrap();
        let restored = seal_again(&home);
        let got = match verify_home(&home) {
            Ok(report) => report.to_value(),
            Err(e) => Value::Obj(vec![("ok".into(), Value::Bool(false)), ("errors".into(), Value::Arr(vec![Value::Str(e)]))]),
        };
        unseal(restored);
        assert_eq!(canonical_json(field(&got, "ok").unwrap_or(&Value::Null)), canonical_json(field(&expected, "ok").unwrap_or(&Value::Null)), "{}: ok differs · diffère", name);
        assert_eq!(kinds_of_value(field(&got, "errors").unwrap_or(&Value::Null)), kinds_of_value(field(&expected, "errors").unwrap_or(&Value::Null)), "{}: error kinds differ from the reference · diffèrent de la référence", name);
        // comptes, bornes et signature : comparés là où la référence rend un compte rendu · counts, bounds and signature: compared where the reference returns a report
        for key in ["entries", "segments", "sealed", "head_seq", "head_hash", "last_manifest_hash", "signed"] {
            let want = field(&expected, key).cloned().unwrap_or(Value::Null);
            let have = field(&got, key).cloned().unwrap_or(Value::Null);
            if !matches!(want, Value::Null) {
                assert_eq!(canonical_json(&have), canonical_json(&want), "{}: {} differs from the reference · diffère de la référence ({})", name, key, canonical_json(field(&got, "errors").unwrap_or(&Value::Null)));
            }
        }
        if field(&expected, "ok") == Some(&Value::Bool(true)) {
            intact += 1;
        }
    }
    // les six que le lecteur tient pour intacts · the six the reader holds intact
    assert_eq!(intact, 6, "intact, open-only-intact, sealed-only-intact, open-tail-without-newline, open-blank-line-between, open-extra-blank-line");
}

/// Les liaisons d'une vérification, toutes combinaisons · a verification's bindings, any combination.
fn bound(against_head: Option<(i64, String)>, against_manifest: Option<String>, expected_pubkey: Option<[u8; 32]>) -> Bindings {
    Bindings { against_head, against_manifest, expected_pubkey }
}

#[test]
fn the_bound_verification_holds_the_head_the_manifest_and_the_key() {
    use triade_rs::journal::read_public_key;
    // le domicile « intact » : vérifié sans liaison, puis lié à sa tête, à son manifeste et à sa clef — atteints, puis manqués
    // the "intact" home: verified without bindings, then bound to its head, its manifest and its key — reached, then missed
    // sur une copie du domicile : les modes y changent sans courir contre l'épreuve qui parcourt les domiciles gelés
    // over a copy of the home: its modes change there without racing the trial that walks the frozen homes
    let home = std::env::temp_dir().join(format!("triade-bound-{}-{:?}", std::process::id(), std::thread::current().id()));
    let _ = fs::remove_dir_all(&home);
    copy_home(&fixtures().join("intact"), &home);
    let restored = seal_again(&home);
    let plain = verify_home(&home).expect("intact verifies · se vérifie");
    assert!(plain.ok, "{:?}", plain.errors);
    let key = read_public_key(&home).expect("the home's public key reads · la clef publique du domicile se lit").expect("a public key · une clef publique");
    let other = [7u8; 32];

    let none = verify_home_bound(&home, &bound(None, None, None)).expect("no binding · sans liaison");
    assert!(none.ok && canonical_json(&none.to_value()) == canonical_json(&plain.to_value()), "without bindings the report is the plain one · sans liaison, le rapport est le simple");

    let reached = verify_home_bound(&home, &bound(Some((plain.head_seq, plain.head_hash.clone())), None, None)).unwrap();
    assert!(reached.ok, "the head reached holds · la tête atteinte tient");
    for against in [(plain.head_seq + 1, plain.head_hash.clone()), (plain.head_seq, "0".repeat(64))] {
        let missed = verify_home_bound(&home, &bound(Some(against), None, None)).unwrap();
        assert!(!missed.ok, "a head missed is a fault · une tête manquée est une faute");
        assert!(missed.errors.iter().any(|e| e.contains("external anchor is no longer reached")), "{:?}", missed.errors);
    }

    let last = verify_home_bound(&home, &bound(None, Some(plain.last_manifest_hash.clone()), None)).unwrap();
    assert!(last.ok, "the expected manifest, being the last one, holds · le manifeste attendu, étant le dernier, tient");
    let gone = verify_home_bound(&home, &bound(None, Some("0".repeat(64)), None)).unwrap();
    assert!(!gone.ok && gone.errors.iter().any(|e| e.contains("is no longer the last one")), "{:?}", gone.errors);

    let own = verify_home_bound(&home, &bound(None, None, Some(key))).unwrap();
    assert!(own.ok, "the seals signed by the expected key hold · les scellés signés par la clef attendue tiennent");
    let foreign = verify_home_bound(&home, &bound(None, None, Some(other))).unwrap();
    assert!(!foreign.ok && foreign.errors.iter().any(|e| e.contains("signature invalid for the expected public key")), "{:?}", foreign.errors);

    // la tête, relue · the head, read again
    let (seq, hash) = head(&home).expect("the head reads · la tête se lit");
    assert_eq!((seq, hash.as_str()), (plain.head_seq, plain.head_hash.as_str()));
    unseal(restored);
    let _ = fs::remove_dir_all(&home);
}
