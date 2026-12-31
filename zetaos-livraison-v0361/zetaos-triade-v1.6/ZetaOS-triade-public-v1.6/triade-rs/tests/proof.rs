//! Les épreuves de la preuve d'inclusion — cinq preuves gelées, écrites par la référence Python (l'oracle) sur un journal de
//! trois segments (deux scellés, le dernier ouvert) ; ses refus pour une entrée hors segment scellé ; dix-sept preuves
//! (douze retouchées de toutes les façons qu'une preuve peut l'être) et le genre de leurs fautes. La preuve que le Rust
//! produit est, en forme canonique, celle de la référence ; ses refus et ses verdicts portent les mêmes noms et les mêmes
//! genres. Avant ces épreuves, `proof` et `verify_proof` n'étaient sous aucun essai Rust (les preuves croisées passaient par
//! le binaire, sous le harnais Python — invisibles à cargo-mutants) : la passe de mutation complète l'a nommé.
//! The inclusion proof's trials — five frozen proofs, written by the Python reference (the oracle) over a journal of three
//! segments (two sealed, the last open); its refusals for an entry outside a sealed segment; seventeen proofs (twelve
//! retouched every way a proof can be) and the kind of their faults. The proof Rust produces is, in canonical form, the
//! reference's; its refusals and verdicts carry the same names and the same kinds. Before these trials, `proof` and
//! `verify_proof` were under no Rust trial (the crossed proofs went through the binary, under the Python harness — invisible
//! to cargo-mutants): the complete mutation pass named it.

use std::fs;
use std::path::{Path, PathBuf};
use triade_rs::json::{canonical_json, Value};
use triade_rs::journal::{canonical, manifests_of, proof, verify_proof};
use triade_rs::merkle::{empty_root, leaf_hash, root_of, roots_by_segment};
use triade_rs::parse_json;

mod common;
use common::{field, kinds_of};

fn fixture() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("..").join("conformity").join("fixtures").join("proof")
}

fn vectors() -> Value {
    parse_json(&fs::read_to_string(fixture().join("vectors.json")).expect("conformity/fixtures/proof/vectors.json must exist · doit exister")).unwrap()
}

fn home() -> PathBuf {
    fixture().join("home")
}

fn public_key(v: &Value, name: &str) -> [u8; 32] {
    let hex = field(v, name).and_then(|x| x.as_str()).unwrap_or_else(|| panic!("{}", name));
    let bytes = hex::decode(hex).expect("pubkey is hexadecimal · hexadécimale");
    let mut key = [0u8; 32];
    key.copy_from_slice(&bytes);
    key
}

fn sorted_keys(v: &Value, key: &str) -> Vec<(String, Value)> {
    match field(v, key) {
        Some(Value::Obj(fields)) => {
            let mut out = fields.iter().map(|(k, x)| (k.clone(), x.clone())).collect::<Vec<_>>();
            out.sort_by(|a, b| a.0.cmp(&b.0));
            out
        }
        _ => Vec::new(),
    }
}

#[test]
fn the_proof_is_the_references_in_canonical_form() {
    let v = vectors();
    let frozen = sorted_keys(&v, "proofs");
    assert_eq!(frozen.len(), 5, "five frozen proofs · cinq preuves gelées");
    for (seq, want) in &frozen {
        let got = proof(&home(), seq.parse().expect("seq is an integer · entier")).unwrap_or_else(|e| panic!("proof {} must be produced · doit se produire: {}", seq, e));
        // la forme canonique du journal (la voie de la sortie) · the journal's canonical form (the output's route)
        // la forme canonique du journal (la voie de la sortie) contre celle de l'analyseur, sur le vecteur gelé · the journal's canonical form
        // (the output's route) against the parser's own, over the frozen vector
        assert_eq!(canonical(&got), canonical_json(want), "proof {} differs from the reference · diffère de la référence", seq);
    }
}

#[test]
fn an_entry_outside_a_sealed_segment_is_refused_as_the_reference_refuses_it() {
    let v = vectors();
    let refused = sorted_keys(&v, "refused");
    assert_eq!(refused.len(), 4);
    for (seq, msg) in &refused {
        let want = msg.as_str().expect("the reference refused · la référence a refusé");
        let got = match proof(&home(), seq.parse().unwrap()) {
            Ok(_) => panic!("entry {} is outside every sealed segment and must be refused · hors de tout segment scellé, doit être refusé", seq),
            Err(e) => e,
        };
        assert!(got.contains("not in a sealed segment"), "entry {}: {} — the refusal is not named · le refus n'est pas nommé", seq, got);
        assert!(want.contains("not in a sealed segment"), "{}", want);
    }
}

#[test]
fn every_retouched_proof_is_judged_as_the_reference_judges_it() {
    let v = vectors();
    let home_key = public_key(&v, "pubkey");
    let other_key = public_key(&v, "other_pubkey");
    let cases = match field(&v, "cases") {
        Some(Value::Arr(items)) => items.clone(),
        _ => panic!("cases"),
    };
    assert_eq!(cases.len(), 17, "five valid proofs and twelve retouched ones · cinq preuves valides et douze retouchées");
    let mut valid = 0;
    for case in &cases {
        let name = field(case, "name").and_then(|x| x.as_str()).unwrap_or("?");
        let want = kinds_of(match field(case, "kinds") {
            Some(Value::Arr(items)) => items.iter().filter_map(|x| x.as_str()).collect::<Vec<_>>(),
            _ => Vec::new(),
        });
        let p = field(case, "proof").expect("proof");
        let key = if field(case, "key").and_then(|x| x.as_str()) == Some("other") { &other_key } else { &home_key };
        let got = kinds_of(verify_proof(p, key));
        assert_eq!(got, want, "{}: fault kinds differ from the reference · les genres de faute diffèrent de la référence", name);
        if want.is_empty() {
            valid += 1;
        }
    }
    assert_eq!(valid, 5, "the five valid proofs hold · les cinq preuves valides tiennent");
}

#[test]
fn a_proof_verified_by_rust_against_the_home_key_holds_for_every_sealed_entry() {
    // sans les vecteurs : la clef lue au domicile gelé, la preuve produite puis vérifiée par le Rust seul — la voie du tiers
    // without the vectors: the key read from the frozen home, the proof produced then verified by Rust alone — a third party's route
    let key = triade_rs::journal::read_public_key(&home()).expect("the frozen home keeps its public key · le domicile gelé garde sa clef publique").expect("a public key");
    for seq in [1, 2, 3, 4, 5] {
        let p = proof(&home(), seq).unwrap();
        assert!(verify_proof(&p, &key).is_empty(), "entry {} · entrée {}", seq, seq);
    }
}

#[test]
fn the_manifest_chain_is_the_homes_manifests_in_order() {
    // la chaîne de manifestes d'une preuve est celle du domicile, dans l'ordre · a proof's manifest chain is the home's, in order
    let v = vectors();
    let chain = match field(&sorted_keys(&v, "proofs")[0].1, "manifest_chain") {
        Some(Value::Arr(items)) => items.iter().filter_map(|x| x.as_str().map(str::to_string)).collect::<Vec<_>>(),
        _ => panic!("manifest_chain"),
    };
    let hashes = manifests_of(&home()).expect("the home's manifests read · les manifestes du domicile se lisent").iter()
        .map(|m| field(m, "hash").and_then(|x| x.as_str()).unwrap_or("").to_string())
        .collect::<Vec<_>>();
    assert_eq!(hashes, chain);
    assert_eq!(chain.len(), 2, "two sealed segments, two manifests · deux segments scellés, deux manifestes");
}

#[test]
fn the_empty_root_is_the_references() {
    // la racine d'un segment vide est une constante du protocole, épinglee par la référence · the root of an empty segment is a
    // protocol constant, pinned by the reference
    const EMPTY: &str = "8bfad8fdaa4575e0473c7a82e55613637e57dfcb01b385c96764354fbf42d3da";
    assert_eq!(hex::encode(empty_root()), EMPTY, "the empty root · la racine vide");
    assert_eq!(hex::encode(root_of(&[]).expect("the root of no leaf reads · la racine d'aucune feuille se lit")), EMPTY);
}

#[test]
fn the_roots_of_one_two_three_and_five_leaves_are_the_references() {
    // une feuille est sa propre racine ; un niveau impair double son dernier nœud · a leaf is its own root; an odd level doubles its last node
    let h = |b: u8| format!("{:02x}", b).repeat(32);
    let root = |leaves: &[u8]| hex::encode(root_of(&leaves.iter().map(|b| h(*b)).collect::<Vec<_>>()).expect("a root reads · une racine se lit"));
    assert_eq!(root(&[1]), hex::encode(leaf_hash(&h(1)).unwrap()), "one leaf is its own root · une feuille est sa propre racine");
    assert_eq!(root(&[1, 2]), "43f520eababc2e8da8ebbb2c03b255f558b004a0ea6765176768306869d7d8e5");
    assert_eq!(root(&[1, 2, 3]), "68f6182c66097833c52948a5886d97c40ef6cde1a56015818082766fad6ad528", "three leaves: the last doubles · trois feuilles : la dernière double");
    assert_eq!(root(&[1, 2, 3, 4, 5]), "14358f1057fbcc6f9e775d703063f33c1ac309bf84eb18a40949424213f8d175");
}

#[test]
fn the_roots_by_segment_are_each_segments_root() {
    // la racine de plusieurs segments, par numéro · the roots of several segments, by number
    let h = |b: u8| format!("{:02x}", b).repeat(32);
    let leaves = std::collections::HashMap::from([(1i64, vec![h(1), h(2), h(3)]), (2i64, vec![h(4), h(5)])]);
    let roots = roots_by_segment(&leaves).expect("the roots read · les racines se lisent");
    assert_eq!(roots.len(), 2);
    assert_eq!(hex::encode(roots[&1]), "68f6182c66097833c52948a5886d97c40ef6cde1a56015818082766fad6ad528");
    assert_eq!(hex::encode(roots[&2]), hex::encode(root_of(&[h(4), h(5)]).unwrap()));
    assert!(roots_by_segment(&std::collections::HashMap::new()).unwrap().is_empty());
}
