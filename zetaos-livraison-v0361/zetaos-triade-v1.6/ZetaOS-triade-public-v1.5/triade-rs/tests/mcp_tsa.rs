//! RFC 3161 en Rust : l'analyseur du jeton, le verdict, le huitième outil — éprouvés contre le jeton
//! réel d'une autorité publique, gelé au dossier des vecteurs de la référence.
//!
//! RFC 3161 in Rust: the token parser, the verdict, the eighth tool — proven against a public
//! authority's real token, frozen in the reference's vectors folder.

use std::path::PathBuf;
use triade_rs::json::{canonical_json, Value};
use triade_rs::tsp::{self, cert_fingerprint, decode_b64, parse_receipt, parse_response, parse_token, pem_to_der, tsa_request, verify_token};

const PIN: &str = "a6379e7cecc05faa3cbf076013d745e327bbbaa38c0b9af22469d4701d18aabc";
const EXPECTED_REQUEST: &str = "30510201013031300d060960864801650304020105000420000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f06042a0304010210695b6bdaa97ae44f82c7ab694f88d4090101ff";

fn vectors() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("..").join("triade").join("tests").join("vectors")
}

struct Frozen {
    token: Vec<u8>,
    root: Vec<u8>,
    receipt: Value,
}

fn frozen() -> Frozen {
    let dir = vectors();
    let receipt = parse_receipt(&std::fs::read_to_string(dir.join("tsa-recu-reel-20261230.json")).expect("the frozen receipt reads")).expect("the frozen receipt is read");
    let token = decode_b64(receipt.get("token_b64").and_then(|v| v.as_str()).expect("token_b64")).expect("the token decodes");
    let root = pem_to_der(&std::fs::read_to_string(dir.join("freetsa-racine-2026-12-29.pem")).expect("the root reads")).expect("the root decodes");
    Frozen { token, root, receipt }
}

fn proven(f: &Frozen, token: &[u8], fingerprints: Option<&[String]>) -> tsp::Verdict {
    let digest = triade_rs::primitives::sha256(f.receipt.get("manifest_hash").and_then(|v| v.as_str()).unwrap().as_bytes());
    let nonce = tsp::receipt_nonce(&f.receipt).expect("the receipt carries a nonce");
    verify_token(token, &digest, Some(&nonce), std::slice::from_ref(&f.root), fingerprints).expect("the token is proven")
}

fn flip(token: &[u8], at: usize) -> Vec<u8> {
    let mut forged = token.to_vec();
    forged[at] ^= 1;
    forged
}

#[test]
fn the_frozen_token_parses_with_every_named_field() {
    let f = frozen();
    let t = parse_token(&f.token).expect("the real token parses");
    assert_eq!(t.tst.version, "1");
    assert_eq!(t.tst.policy, "1.2.3.4.1");
    assert_eq!(t.tst.imprint_alg, "2.16.840.1.101.3.4.2.1");
    assert_eq!(hex::encode(&t.tst.imprint), f.receipt.get("imprint_hex").and_then(|v| v.as_str()).unwrap());
    assert_eq!(t.tst.serial, "188569125");
    assert_eq!(t.tst.gen_time, "20261229211221.802Z");
    assert!(t.tst.accuracy.is_some());
    assert!(!t.tst.ordering);
    assert_eq!(t.tst.nonce.as_deref(), tsp::receipt_nonce(&f.receipt).as_deref());
    assert!(t.tst.tsa.is_some());
    assert!(!t.tst.extensions);
    assert_eq!(t.certs.len(), 2);
    assert_eq!(t.signer.sig_alg, "1.2.840.10045.4.3.4");
    assert_eq!(t.signer.digest_alg, "2.16.840.1.101.3.4.2.3");
    assert_eq!(t.signer.signed_attrs.as_ref().map(|a| a.len()), Some(4));
    assert_eq!(cert_fingerprint(&f.root), PIN);
    assert_eq!(cert_fingerprint(&t.certs.iter().find(|c| c.der == f.root).expect("the root is in the token").der), PIN);
}

#[test]
fn the_real_receipt_verifies_against_the_root_the_caller_pins() {
    let f = frozen();
    let v = proven(&f, &f.token, Some(&[PIN.to_string()]));
    assert!(v.ok, "{:?}", v.errors);
    assert!(v.unverified.is_empty());
    for name in ["imprint", "nonce", "signer_found", "root_trusted", "signature", "content_type", "message_digest"] {
        assert_eq!(v.check(name), Some(true), "{}", name);
    }
    assert_eq!(v.checks.iter().find(|(k, _)| k == "time").map(|(_, v)| v.to_value()), Some(Value::Str("2026-12-29T21:12:21.802000+00:00".into())));
    assert_eq!(v.signer_serial.as_deref(), Some("14044904342208178637"));
}

#[test]
fn a_wrong_fingerprint_a_missing_root_and_a_forged_token_never_presume_trust() {
    let f = frozen();
    let v = proven(&f, &f.token, Some(&["00".repeat(32)]));
    assert!(!v.ok);
    assert_eq!(v.errors, [tsp::E_PIN]);
    assert_eq!((v.check("root_trusted"), v.check("signature")), (Some(false), Some(true)));
    // sans racine apportée : rien n'est épinglé · with no root brought: nothing is pinned
    let digest = triade_rs::primitives::sha256(f.receipt.get("manifest_hash").and_then(|v| v.as_str()).unwrap().as_bytes());
    let nonce = tsp::receipt_nonce(&f.receipt).unwrap();
    let v = verify_token(&f.token, &digest, Some(&nonce), &[], None).unwrap();
    assert!(!v.ok);
    assert_eq!(v.errors, [tsp::E_ROOT]);
    // une racine apportée sans empreinte, au niveau du jeton : la chaîne se rattache, l'épinglage manque —
    // c'est l'outil qui le nomme (l'épreuve de parité Python le tient)
    // a root brought without a fingerprint, at the token level: the chain binds, the pin is missing —
    // the tool names it (the Python parity trial holds it)
    let v = proven(&f, &f.token, None);
    assert_eq!((v.ok, v.check("root_trusted")), (true, Some(true)));
    // un bit de l'empreinte : deux contrôles indépendants le nomment — la signature couvre les attributs, pas l'empreinte
    // one bit of the imprint: two independent controls name it — the signature covers the attributes, not the imprint
    let imprint = parse_token(&f.token).unwrap().tst.imprint;
    let at = f.token.windows(32).position(|w| w == imprint.as_slice()).expect("the imprint is in the token");
    let v = proven(&f, &flip(&f.token, at), Some(&[PIN.to_string()]));
    assert!(!v.ok);
    assert_eq!(v.errors, [tsp::E_IMPRINT, tsp::E_MD]);
    assert_eq!(v.check("signature"), Some(true));
    // un bit de la signature · one bit of the signature
    let v = proven(&f, &flip(&f.token, f.token.len() - 1), Some(&[PIN.to_string()]));
    assert!(!v.ok);
    assert_eq!(v.errors, [tsp::E_SIG]);
    assert_eq!(v.check("signature"), Some(false));
    // un reçu d'une autre sorte · a receipt of another kind
    let v = tsp::tsa_verify(&Value::Obj(vec![("kind".into(), Value::Str("rekor".into()))]), None, &[]).unwrap();
    assert_eq!((v.ok, v.errors.clone()), (false, vec![tsp::E_KIND.to_string()]));
}

#[test]
fn the_request_and_the_response_follow_the_reference_bytes() {
    let digest: Vec<u8> = (0u8..32).collect();
    let (req, nonce) = tsa_request(&digest, Some("140043626113561388583531840933919773705"), Some("1.2.3.4.1"), true).expect("the request builds");
    assert_eq!(hex::encode(&req), EXPECTED_REQUEST);
    assert_eq!(nonce, "140043626113561388583531840933919773705");
    let (_, random) = tsa_request(&digest, None, None, false).expect("a nonce is drawn");
    assert_eq!(random.parse::<u128>().unwrap() & 1, 1);
    let resp = std::fs::read(vectors().join("tsp-autorite-reelle-20261229.tsr")).expect("the frozen response reads");
    let (status, token) = parse_response(&resp).expect("the real response parses");
    assert_eq!((status, tsp::status_name(status)), (0, "granted"));
    // la réponse gelée répond à une autre requête que le reçu : son jeton se prouve à sa propre empreinte et à son propre aléa
    // the frozen response answers another request than the receipt: its token is proven against its own imprint and its own nonce
    let f = frozen();
    let token = token.expect("a token is granted");
    let t = parse_token(&token).expect("the response's token parses");
    let nonce = t.tst.nonce.clone().expect("the response's token carries a nonce");
    let v = verify_token(&token, &t.tst.imprint, Some(&nonce), std::slice::from_ref(&f.root), Some(&[PIN.to_string()])).expect("the token is proven");
    assert!(v.ok, "{:?}", v.errors);
    assert_eq!(v.check("signature"), Some(true));
    assert!(matches!(parse_response(&[0x30, 0x00]), Err(_)));
    let (status, token) = parse_response(&[0x30, 0x02, 0x30, 0x00]).expect("an empty status info parses");
    assert_eq!((status, token), (-1, None));
}

#[test]
fn mutations_never_panic_and_never_pass() {
    let f = frozen();
    let mut parsed = 0;
    for at in (0..f.token.len()).step_by(8) {
        if parse_token(&flip(&f.token, at)).is_ok() {
            parsed += 1;
        }
    }
    assert!(parsed < 583, "some mutations must fail to parse: {} parsed", parsed);
    for at in (0..f.token.len()).step_by(97) {
        let forged = flip(&f.token, at);
        if let Ok(v) = verify_token(&forged, &triade_rs::primitives::sha256(b"x"), None, &[], None) {
            // sans racine apportée, rien ne passe · with no root brought, nothing passes
            assert!(!v.ok);
        }
    }
    let v = verify_token(&f.token, &[0u8; 32], Some("1"), &[], Some(&[])).unwrap();
    assert_eq!(v.errors, [tsp::E_IMPRINT, tsp::E_NONCE, tsp::E_ROOT]);
}

#[test]
fn the_eighth_tool_is_listed_and_the_boundary_reads_tsa_receipts_only() {
    let tools = match triade_rs::mcp::tool_list("en") { Value::Arr(t) => t, _ => panic!("a list") };
    assert_eq!(tools.len(), 8);
    assert_eq!(triade_rs::mcp::TOOL_NAMES.len(), 8);
    let tsa = tools.iter().find(|t| t.get("name").and_then(|n| n.as_str()) == Some("verify_tsa_receipt")).expect("listed");
    assert_eq!(canonical_json(tsa.get("inputSchema").expect("schema")), r#"{"additionalProperties":false,"properties":{"root_pem":{"description":"the time authority's root certificate (PEM) the CALLER brings — the server presumes no root · le certificat racine de l'autorité de temps (PEM) que l'APPELANT apporte — le serveur ne présume aucune racine","type":"string"},"root_sha256":{"description":"the SHA-256 fingerprint the CALLER pins for that root — the certificate brought must bear it · l'empreinte SHA-256 que l'APPELANT épingle pour cette racine — le certificat apporté doit la porter","pattern":"^[0-9a-f]{64}$","type":"string"},"seg":{"description":"the sealed segment whose receipt is proven (default: the latest) · le segment scellé dont le reçu est éprouvé (le dernier par défaut)","minimum":1,"type":"integer"}},"type":"object"}"#);
    assert_eq!(tsa.get("annotations").and_then(|a| a.get("openWorldHint")), Some(&Value::Bool(false)));
    for allowed in ["anchors/tsa/seg-00000001.json", "anchors/tsa/seg-99999999.json"] {
        assert!(triade_rs::mcp::read_allowed(allowed), "{}", allowed);
    }
    for refused in ["keys/identity.seed", "keys/kek.bin", "keys/sessions/a.wrapped", "anchors/tsa/../../keys/identity.seed", "anchors/tsa", "anchors/tsa/rekor.pem"] {
        assert!(!triade_rs::mcp::read_allowed(refused), "{}", refused);
    }
    let receipt = parse_receipt(r#"{"nonce": 140043626113561388583531840933919773705, "seg": 1}"#).unwrap();
    assert_eq!(tsp::receipt_nonce(&receipt).as_deref(), Some("140043626113561388583531840933919773705"));
    assert_eq!(receipt.get("seg"), Some(&Value::Int(1)));
    assert!(parse_receipt("{").is_err());
}
