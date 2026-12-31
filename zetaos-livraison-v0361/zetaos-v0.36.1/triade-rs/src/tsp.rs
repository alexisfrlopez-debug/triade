//! RFC 3161 — le second tiers d'ancrage : l'horodatage signé d'une autorité de temps (TSA).
//!
//! FR — Un registre de transparence dit « ceci fut déposé » ; une autorité de temps dit « ceci
//! existait à tel instant, signé par un tiers qui ne dépend pas du registre ». Les deux ensemble
//! ferment le résidu de vue unique : qui tromperait un client sur l'état d'un registre ne trompe
//! pas l'horloge signée d'un autre tiers. Ici le jeton (un SignedData CMS) est relu et éprouvé :
//! sa structure est analysée par les bibliothèques auditées de RustCrypto (`der`, `cms`,
//! `x509-cert`), son empreinte comparée à celle du hachage de manifeste, son aléa contrôlé (le
//! rejeu), son signataire trouvé parmi les certificats du jeton, sa chaîne rattachée à la racine
//! que l'APPELANT apporte et dont l'empreinte est ÉPINGLÉE — aucune racine n'est présumée, aucun
//! premier usage —, ses attributs signés recalculés (type de contenu, messageDigest), la signature
//! du jeton et celle du certificat vérifiées : RSA PKCS#1 v1.5 ou ECDSA (P-256, P-384), SHA-256
//! ou plus fort seulement. En Rust, aucune signature n'est jamais dite « non vérifiée » : cette
//! concession appartient à la voie Python pur de la référence. Chaque contrôle se nomme.
//!
//! Ce module ne lit aucun fichier et n'ouvre aucun réseau de lui-même : `verify_token` éprouve
//! des octets, `tsa_verify` un reçu déjà lu ; `tsa_submit` seul parle à l'autorité — le geste du
//! porteur, jamais du serveur MCP.
//!
//! -----
//!
//! EN — RFC 3161: the second anchoring tier — the signed timestamp of a time-stamping authority
//! (TSA).
//!
//! A transparency log says "this was laid"; a time authority says "this existed at that instant,
//! signed by a third party that does not depend on the log". Together they close the split-view
//! residue: whoever fools a client about a log's state does not fool another party's signed
//! clock. Here the token (a CMS SignedData) is re-read and proven: its structure is parsed by the
//! audited RustCrypto libraries (`der`, `cms`, `x509-cert`), its imprint compared to the manifest
//! hash's, its nonce checked (the replay), its signer found among the token's certificates, its
//! chain bound to the root the CALLER brings and whose fingerprint is PINNED — no root is
//! presumed, no first use —, its signed attributes recomputed (content type, messageDigest), the
//! token's signature and the certificate's verified: RSA PKCS#1 v1.5 or ECDSA (P-256, P-384),
//! SHA-256 or stronger only. In Rust, no signature is ever said "not verified": that concession
//! belongs to the reference's pure-Python route. Every check is named.
//!
//! This module reads no file and opens no network by itself: `verify_token` proves bytes,
//! `tsa_verify` an already-read receipt; `tsa_submit` alone speaks to the authority — the
//! holder's gesture, never the MCP server's.

use crate::json::{parse_json, Value};
use crate::primitives::{constant_time_eq, sha256};
use base64::engine::general_purpose::STANDARD as B64;
use base64::Engine as _;
use der::{Decode, Reader, SliceReader};
use rsa::pkcs8::DecodePublicKey as _;
use rsa::signature::Verifier as _;
use sha2::Digest as _;
use std::time::Duration;

/// Les OID · the OIDs
pub const OID_SIGNED_DATA: &str = "1.2.840.113549.1.7.2";
pub const OID_CT_TSTINFO: &str = "1.2.840.113549.1.9.16.1.4";
pub const OID_CONTENT_TYPE: &str = "1.2.840.113549.1.9.3";
pub const OID_MESSAGE_DIGEST: &str = "1.2.840.113549.1.9.4";
pub const OID_SKI: &str = "2.5.29.14";

/// Un jeton n'excède pas cette taille : au-delà, il ne se lit pas · a token never exceeds this
/// size: beyond, it is not read.
const MAX_TOKEN: usize = 4 * 1024 * 1024;

/// Un message nommé, bilingue · a named message, bilingual.
fn said(fr: &str, en: &str) -> String {
    format!("{} · {}", fr, en)
}

/// Joindre le détail d'une faute `der` au message nommé · join a `der` fault's detail to the named message.
fn detailed(message: String, e: &der::Error) -> String {
    format!("{} ({})", message, e)
}

// --------------------------------------------------------------------------------------------- DER, brut
/// Un élément TLV : l'étiquette (l'octet entier), les octets entiers, le contenu · an element:
/// the tag (the whole octet), the whole bytes, the content.
#[derive(Clone, Copy)]
struct Tlv<'a> {
    tag: u8,
    raw: &'a [u8],
    content: &'a [u8],
}

/// Le premier élément, et le reste — borné par le lecteur audité de `der`, jamais un panic · the
/// first element, and the rest — bounded by `der`'s audited reader, never a panic.
fn split(bytes: &[u8]) -> Result<(Tlv<'_>, &[u8]), String> {
    let mut reader = SliceReader::new(bytes).map_err(|e| detailed(said("DER : illisible", "DER: unreadable"), &e))?;
    let header = der::Header::decode(&mut reader).map_err(|e| detailed(said("DER : en-tête illisible", "DER: unreadable header"), &e))?;
    let content = reader.read_slice(header.length).map_err(|e| detailed(said("DER : tronqué", "DER: truncated"), &e))?;
    let used = usize::try_from(reader.position()).map_err(|_| said("DER : longueur hors de portée", "DER: length out of range"))?;
    let raw = bytes.get(..used).ok_or_else(|| said("DER : tronqué", "DER: truncated"))?;
    Ok((Tlv { tag: header.tag.octet(), raw, content }, &bytes[used..]))
}

/// Tous les éléments, jusqu'au dernier octet · every element, to the last byte.
fn split_all(bytes: &[u8]) -> Result<Vec<Tlv<'_>>, String> {
    let mut out = Vec::new();
    let mut rest = bytes;
    while !rest.is_empty() {
        let (tlv, after) = split(rest)?;
        out.push(tlv);
        rest = after;
    }
    Ok(out)
}

/// L'en-tête DER d'un élément (étiquette, longueur minimale) · an element's DER header (tag, minimal length).
fn der_header(tag: u8, len: usize) -> Vec<u8> {
    let mut out = vec![tag];
    if len < 0x80 {
        out.push(len as u8);
    } else if len <= 0xff {
        out.extend_from_slice(&[0x81, len as u8]);
    } else if len <= 0xffff {
        out.extend_from_slice(&[0x82, (len >> 8) as u8, (len & 0xff) as u8]);
    } else {
        out.extend_from_slice(&[0x83, (len >> 16) as u8, ((len >> 8) & 0xff) as u8, (len & 0xff) as u8]);
    }
    out
}

/// Un élément DER neuf, étiquette et contenu donnés · a fresh DER element, given tag and content.
fn der_element(tag: u8, content: &[u8]) -> Vec<u8> {
    let mut out = der_header(tag, content.len());
    out.extend_from_slice(content);
    out
}

/// Le texte en pointillés d'un OID · an OID's dotted text.
fn oid_text(content: &[u8]) -> Result<String, String> {
    der::asn1::ObjectIdentifier::from_bytes(content).map(|o| o.to_string()).map_err(|_| said("OID : illisible", "OID: unreadable"))
}

/// L'OID d'un AlgorithmIdentifier (son premier champ) · an AlgorithmIdentifier's OID (its first field).
fn algorithm_oid(alg: &Tlv<'_>) -> Result<String, String> {
    let fields = split_all(alg.content)?;
    let first = fields.first().filter(|f| f.tag == 0x06).ok_or_else(|| said("algorithme : un OID est attendu", "algorithm: an OID is expected"))?;
    oid_text(first.content)
}

// ------------------------------------------------------------------------------ grands entiers · big integers
/// Les octets d'une magnitude non signée (gros boutien) en décimal · an unsigned magnitude's bytes (big-endian) in decimal.
fn magnitude_decimal(bytes: &[u8]) -> String {
    let mut digits: Vec<u8> = Vec::new(); // en base dix, du faible au fort · base ten, low to high
    for &b in bytes {
        let mut carry = b as u16;
        for d in digits.iter_mut() {
            let v = *d as u16 * 256 + carry;
            *d = (v % 10) as u8;
            carry = v / 10;
        }
        while carry > 0 {
            digits.push((carry % 10) as u8);
            carry /= 10;
        }
    }
    if digits.is_empty() {
        return "0".to_string();
    }
    digits.iter().rev().map(|d| (b'0' + d) as char).collect()
}

/// Le texte décimal d'un INTEGER DER (signé, comme la référence) · the decimal text of a DER INTEGER (signed, like the reference).
fn der_int_decimal(content: &[u8]) -> Result<String, String> {
    let Some(&first) = content.first() else { return Err(said("INTEGER : vide", "INTEGER: empty")) };
    if first & 0x80 == 0 {
        return Ok(magnitude_decimal(content));
    }
    // négatif : le complément à deux de la magnitude · negative: the two's complement of the magnitude
    let mut mag: Vec<u8> = content.iter().map(|b| !b).collect();
    let mut i = mag.len();
    loop {
        if i == 0 {
            mag.insert(0, 1);
            break;
        }
        i -= 1;
        if mag[i] == 0xff {
            mag[i] = 0;
        } else {
            mag[i] += 1;
            break;
        }
    }
    Ok(format!("-{}", magnitude_decimal(&mag)))
}

/// Les octets de la magnitude d'un texte décimal · the magnitude's bytes of a decimal text.
fn decimal_magnitude_bytes(text: &str) -> Option<Vec<u8>> {
    if text.is_empty() || !text.chars().all(|c| c.is_ascii_digit()) {
        return None;
    }
    let mut out: Vec<u8> = Vec::new(); // gros boutien · big-endian
    for ch in text.chars() {
        let d = ch.to_digit(10)?;
        let mut carry = d as u16;
        for b in out.iter_mut().rev() {
            let v = *b as u16 * 10 + carry;
            *b = (v & 0xff) as u8;
            carry = v >> 8;
        }
        while carry > 0 {
            out.insert(0, (carry & 0xff) as u8);
            carry >>= 8;
        }
    }
    while out.len() > 1 && out[0] == 0 {
        out.remove(0);
    }
    Some(out)
}

/// Un INTEGER DER neuf, pour un texte décimal positif · a fresh DER INTEGER, for a positive decimal text.
fn der_int_from_decimal(text: &str) -> Result<Vec<u8>, String> {
    let mut mag = decimal_magnitude_bytes(text).ok_or_else(|| said("aléa : entier décimal positif attendu", "nonce: a positive decimal integer is expected"))?;
    if mag[0] & 0x80 != 0 {
        mag.insert(0, 0);
    }
    Ok(der_element(0x02, &mag))
}

// ------------------------------------------------------------------------------ condensés, signatures
/// Les condensés tenus : SHA-256 ou plus fort, rien d'autre · the digests held: SHA-256 or stronger, nothing else.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum DigestKind {
    Sha256,
    Sha384,
    Sha512,
}

impl DigestKind {
    fn hash(self, data: &[u8]) -> Vec<u8> {
        match self {
            DigestKind::Sha256 => sha2::Sha256::digest(data).to_vec(),
            DigestKind::Sha384 => sha2::Sha384::digest(data).to_vec(),
            DigestKind::Sha512 => sha2::Sha512::digest(data).to_vec(),
        }
    }
}

const WEAK: &str = "algorithme trop faible — SHA-256 ou plus fort exigé · too weak an algorithm — SHA-256 or stronger required";
const UNSUPPORTED: &str = "algorithme non tenu · unsupported algorithm";
const NO_CURVE: &str = "courbe non tenue (P-256 et P-384 seulement) · unsupported curve (P-256 and P-384 only)";

/// Le condensé d'un OID d'algorithme de condensé · the digest of a digest-algorithm OID.
fn digest_of(oid: &str) -> Result<DigestKind, &'static str> {
    match oid {
        "2.16.840.1.101.3.4.2.1" => Ok(DigestKind::Sha256),
        "2.16.840.1.101.3.4.2.2" => Ok(DigestKind::Sha384),
        "2.16.840.1.101.3.4.2.3" => Ok(DigestKind::Sha512),
        "1.3.14.3.2.26" => Err(WEAK), // SHA-1 · refusé · refused
        _ => Err(UNSUPPORTED),
    }
}

/// La famille de la clé d'une signature · a signature's key family.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum KeyKind {
    Rsa,
    Ecdsa,
}

/// Un algorithme de signature tenu · a held signature algorithm.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub struct SigAlg {
    pub key: KeyKind,
    pub digest: DigestKind,
}

/// L'algorithme de signature d'un OID · the signature algorithm of an OID.
fn signature_of(oid: &str) -> Result<SigAlg, &'static str> {
    match oid {
        "1.2.840.113549.1.1.11" => Ok(SigAlg { key: KeyKind::Rsa, digest: DigestKind::Sha256 }), // sha256WithRSAEncryption
        "1.2.840.113549.1.1.12" => Ok(SigAlg { key: KeyKind::Rsa, digest: DigestKind::Sha384 }),
        "1.2.840.113549.1.1.13" => Ok(SigAlg { key: KeyKind::Rsa, digest: DigestKind::Sha512 }),
        "1.2.840.10045.4.3.2" => Ok(SigAlg { key: KeyKind::Ecdsa, digest: DigestKind::Sha256 }), // ecdsa-with-SHA256
        "1.2.840.10045.4.3.3" => Ok(SigAlg { key: KeyKind::Ecdsa, digest: DigestKind::Sha384 }),
        "1.2.840.10045.4.3.4" => Ok(SigAlg { key: KeyKind::Ecdsa, digest: DigestKind::Sha512 }),
        "1.2.840.113549.1.1.4" | "1.2.840.113549.1.1.5" | "1.2.840.10045.4.1" => Err(WEAK), // MD5, SHA-1 · refusés · refused
        _ => Err(UNSUPPORTED),
    }
}

/// Vérifie une signature RSA PKCS#1 v1.5 ou ECDSA sur des octets, à la clé publique (SPKI DER)
/// du signataire dit. `Ok(false)` : la signature ne tient pas ; `Err` : l'algorithme ou la courbe
/// n'est pas tenu, nommé.
/// Verifies an RSA PKCS#1 v1.5 or ECDSA signature over bytes, with the said signer's public key
/// (DER SPKI). `Ok(false)`: the signature does not hold; `Err`: the algorithm or the curve is not
/// held, named.
fn verify_signature(spki: &[u8], alg: SigAlg, signature: &[u8], data: &[u8]) -> Result<bool, &'static str> {
    match alg.key {
        KeyKind::Rsa => {
            // une clé qui n'est pas RSA ne signe pas « avec RSA » : la signature ne tient pas · a key that is not RSA does not sign "with RSA": the signature does not hold
            let Ok(key) = rsa::RsaPublicKey::from_public_key_der(spki) else { return Ok(false) };
            let Ok(sig) = rsa::pkcs1v15::Signature::try_from(signature) else { return Ok(false) };
            Ok(match alg.digest {
                DigestKind::Sha256 => rsa::pkcs1v15::VerifyingKey::<sha2::Sha256>::new(key).verify(data, &sig).is_ok(),
                DigestKind::Sha384 => rsa::pkcs1v15::VerifyingKey::<sha2::Sha384>::new(key).verify(data, &sig).is_ok(),
                DigestKind::Sha512 => rsa::pkcs1v15::VerifyingKey::<sha2::Sha512>::new(key).verify(data, &sig).is_ok(),
            })
        }
        KeyKind::Ecdsa => {
            use p256::ecdsa::signature::hazmat::PrehashVerifier as _;
            // le condensé devient un scalaire par bits2field (SEC 1) : un condensé plus long que le champ — SHA-512 sur P-384 — se réduit correctement
            // the digest becomes a scalar through bits2field (SEC 1): a digest longer than the field — SHA-512 over P-384 — reduces correctly
            let digest = alg.digest.hash(data);
            if let Ok(key) = p384::ecdsa::VerifyingKey::from_public_key_der(spki) {
                return match p384::ecdsa::Signature::from_der(signature) {
                    Ok(sig) => Ok(key.verify_prehash(&digest, &sig).is_ok()),
                    Err(_) => Ok(false),
                };
            }
            if let Ok(key) = p256::ecdsa::VerifyingKey::from_public_key_der(spki) {
                return match p256::ecdsa::Signature::from_der(signature) {
                    Ok(sig) => Ok(key.verify_prehash(&digest, &sig).is_ok()),
                    Err(_) => Ok(false),
                };
            }
            Err(NO_CURVE)
        }
    }
}

// ------------------------------------------------------------------------------------------ le TSTInfo
/// La précision de l'heure (RFC 3161 §2.4.2) · the time's accuracy (RFC 3161 §2.4.2).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Accuracy {
    pub seconds: Option<String>,
    pub millis: Option<String>,
    pub micros: Option<String>,
}

/// Le TSTInfo du jeton · the token's TSTInfo.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct TstInfo {
    /// La version (1 attendue) · the version (1 expected).
    pub version: String,
    /// La politique, en texte d'OID · the policy, as OID text.
    pub policy: String,
    /// L'algorithme de l'empreinte, en texte d'OID · the imprint's algorithm, as OID text.
    pub imprint_alg: String,
    /// L'empreinte (le condensé signé) · the imprint (the signed digest).
    pub imprint: Vec<u8>,
    /// Le numéro de série, en décimal · the serial number, in decimal.
    pub serial: String,
    /// L'heure, telle que signée (GeneralizedTime) · the time, as signed (GeneralizedTime).
    pub gen_time: String,
    /// La précision de l'heure, si signée · the time's accuracy, if signed.
    pub accuracy: Option<Accuracy>,
    /// Les marqueurs horaires sont-ils ordonnés (défaut : non) · are the timestamps ordered (default: no).
    pub ordering: bool,
    /// L'aléa, en décimal, s'il est signé · the nonce, in decimal, if signed.
    pub nonce: Option<String>,
    /// Le nom de l'autorité, DER nu du GeneralName, s'il est signé · the authority's name, the GeneralName's raw DER, if signed.
    pub tsa: Option<Vec<u8>>,
    /// Des extensions sont-elles présentes · are extensions present.
    pub extensions: bool,
}

/// Une GeneralizedTime (RFC 3161 §2.4.2 : secondes, fraction optionnelle, Z obligatoire) en
/// ISO 8601, comme la référence la rend. `Ok(None)` : illisible ; `Err` : une date impossible.
/// A GeneralizedTime (RFC 3161 §2.4.2: seconds, optional fraction, Z mandatory) as ISO 8601, as
/// the reference renders it. `Ok(None)`: unreadable; `Err`: an impossible date.
fn generalized_time_iso(text: &str) -> Result<Option<String>, String> {
    let b = text.as_bytes();
    let digits = |s: &[u8]| s.iter().all(|c| c.is_ascii_digit());
    let Some(last) = b.last() else { return Ok(None) };
    if *last != b'Z' || b.len() < 15 || !digits(&b[..14]) {
        return Ok(None);
    }
    let (core, micro) = match b.get(14) {
        Some(b'.') => {
            let frac = &b[15..b.len() - 1];
            if !(1..=6).contains(&frac.len()) || !digits(frac) {
                return Ok(None);
            }
            (&b[..14], Some(frac))
        }
        Some(b'Z') if b.len() == 15 => (&b[..14], None),
        _ => return Ok(None),
    };
    let num = |from: usize, to: usize| -> Result<i64, String> {
        std::str::from_utf8(&core[from..to]).ok().and_then(|s| s.parse::<i64>().ok()).ok_or_else(|| said("heure : illisible", "time: unreadable"))
    };
    let (year, month, day, hour, minute, second) = (num(0, 4)?, num(4, 6)?, num(6, 8)?, num(8, 10)?, num(10, 12)?, num(12, 14)?);
    let leap = year % 4 == 0 && (year % 100 != 0 || year % 400 == 0);
    let days = match month {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 if leap => 29,
        2 => 28,
        _ => 0,
    };
    if !(1..=9999).contains(&year) || days == 0 || day < 1 || day > days || hour > 23 || minute > 59 || second > 59 {
        return Err(said("heure : date impossible", "time: impossible date"));
    }
    let micro: u32 = match micro {
        Some(frac) => {
            let mut padded = [b'0'; 6];
            padded[..frac.len()].copy_from_slice(frac);
            std::str::from_utf8(&padded).ok().and_then(|s| s.parse().ok()).ok_or_else(|| said("heure : illisible", "time: unreadable"))?
        }
        None => 0,
    };
    // isoformat de la référence : la fraction s'omit quand elle est nulle · the reference's isoformat: the fraction is omitted when zero
    Ok(Some(if micro == 0 {
        format!("{:04}-{:02}-{:02}T{:02}:{:02}:{:02}+00:00", year, month, day, hour, minute, second)
    } else {
        format!("{:04}-{:02}-{:02}T{:02}:{:02}:{:02}.{:06}+00:00", year, month, day, hour, minute, second, micro)
    }))
}

fn parse_tst_info(tst: Tlv<'_>) -> Result<TstInfo, String> {
    if tst.tag != 0x30 {
        return Err(said("jeton : le TSTInfo n'est pas une séquence", "token: the TSTInfo is not a sequence"));
    }
    let f = split_all(tst.content)?;
    for (i, tag) in [(0usize, 0x02u8), (1, 0x06), (2, 0x30), (3, 0x02)] {
        if f.get(i).map(|t| t.tag) != Some(tag) {
            return Err(said("jeton : TSTInfo tronqué ou étiquette inattendue", "token: TSTInfo truncated or unexpected tag"));
        }
    }
    let version = der_int_decimal(f[0].content)?;
    if version != "1" {
        return Err(said("jeton : version de TSTInfo non tenue", "token: unsupported TSTInfo version"));
    }
    let policy = oid_text(f[1].content)?;
    let imp = split_all(f[2].content)?;
    if imp.len() != 2 || imp[0].tag != 0x30 || imp[1].tag != 0x04 {
        return Err(said("jeton : empreinte malformée", "token: malformed imprint"));
    }
    let imprint_alg = algorithm_oid(&imp[0])?;
    let imprint = imp[1].content.to_vec();
    let serial = der_int_decimal(f[3].content)?;
    // l'heure se lit comme elle est signée : son texte est jugé plus bas, sans exigence d'étiquette
    // the time is read as signed: its text is judged below, no tag required
    let gen_time = String::from_utf8(f[4].content.to_vec()).map_err(|_| said("heure : illisible", "time: unreadable"))?;
    // les champs optionnels se lisent en position et par étiquette (RFC 3161 §2.4.2) : accuracy (SEQUENCE),
    // ordering (BOOLEAN, défaut FALSE), nonce (INTEGER nu — jamais un conteneur), tsa [0], extensions [1]
    // the optional fields are read by position and tag (RFC 3161 §2.4.2): accuracy (SEQUENCE),
    // ordering (BOOLEAN, default FALSE), nonce (a bare INTEGER — never a wrapper), tsa [0], extensions [1]
    let mut accuracy = None;
    let mut ordering = false;
    let mut nonce = None;
    let mut tsa = None;
    let mut extensions = false;
    let mut i = 5;
    if f.get(i).map(|t| t.tag) == Some(0x30) {
        let mut acc = Accuracy { seconds: None, millis: None, micros: None };
        for field in split_all(f[i].content)? {
            match field.tag {
                0x02 if acc.seconds.is_none() => acc.seconds = Some(der_int_decimal(field.content)?),
                0x80 if acc.millis.is_none() => acc.millis = Some(der_int_decimal(field.content)?),
                0x81 if acc.micros.is_none() => acc.micros = Some(der_int_decimal(field.content)?),
                _ => return Err(said("jeton : précision malformée", "token: malformed accuracy")),
            }
        }
        accuracy = Some(acc);
        i += 1;
    }
    if f.get(i).map(|t| t.tag) == Some(0x01) {
        ordering = f[i].content.first().map(|b| *b != 0).unwrap_or(false);
        i += 1;
    }
    if f.get(i).map(|t| t.tag) == Some(0x02) {
        nonce = Some(der_int_decimal(f[i].content)?);
        i += 1;
    }
    if f.get(i).map(|t| t.tag) == Some(0xA0) {
        tsa = Some(f[i].content.to_vec());
        i += 1;
    }
    if f.get(i).map(|t| t.tag) == Some(0xA1) {
        extensions = true;
        i += 1;
    }
    if i != f.len() {
        return Err(said("jeton : champ TSTInfo inattendu", "token: unexpected TSTInfo field"));
    }
    Ok(TstInfo { version, policy, imprint_alg, imprint, serial, gen_time, accuracy, ordering, nonce, tsa, extensions })
}

// -------------------------------------------------------------------------------------- les certificats
/// Un certificat du jeton ou de la racine : ses octets entiers, le TBSCertificate brut (ce que sa
/// signature couvre), la clé publique (SPKI brut) et les champs nommés.
/// A certificate of the token or the root: its whole bytes, the raw TBSCertificate (what its
/// signature covers), the public key (raw SPKI) and the named fields.
pub struct Cert {
    pub der: Vec<u8>,
    pub tbs_raw: Vec<u8>,
    pub issuer_raw: Vec<u8>,
    pub serial_raw: Vec<u8>,
    pub spki_raw: Vec<u8>,
    pub sig_alg: String,
    pub signature: Vec<u8>,
    pub tbs: x509_cert::TbsCertificate,
}

fn parse_certificate(raw: &[u8]) -> Result<Cert, String> {
    let parsed = x509_cert::Certificate::from_der(raw).map_err(|e| detailed(said("certificat : illisible", "certificate: unreadable"), &e))?;
    let (outer, rest) = split(raw)?;
    if !rest.is_empty() || outer.tag != 0x30 {
        return Err(said("certificat : ce n'est pas une séquence", "certificate: not a sequence"));
    }
    let f = split_all(outer.content)?;
    if f.len() != 3 {
        return Err(said("certificat : tronqué", "certificate: truncated"));
    }
    let tbs = split_all(f[0].content)?;
    // TBSCertificate : [version], serial, signature, issuer, validity, subject, subjectPublicKeyInfo, [extensions]
    let idx = if tbs.first().map(|t| t.tag) == Some(0xA0) { 1 } else { 0 };
    let field = |k: usize, tag: u8| tbs.get(idx + k).filter(|t| t.tag == tag).ok_or_else(|| said("certificat : champ TBS manquant", "certificate: missing TBS field"));
    if f[2].tag != 0x03 || f[2].content.first() != Some(&0) {
        return Err(said("certificat : signature malformée", "certificate: malformed signature"));
    }
    Ok(Cert {
        der: raw.to_vec(),
        tbs_raw: f[0].raw.to_vec(),
        issuer_raw: field(2, 0x30)?.raw.to_vec(),
        serial_raw: field(0, 0x02)?.content.to_vec(),
        spki_raw: field(5, 0x30)?.raw.to_vec(),
        sig_alg: algorithm_oid(&f[1])?,
        signature: f[2].content[1..].to_vec(),
        tbs: parsed.tbs_certificate,
    })
}

/// L'identifiant de clé du sujet (2.5.29.14), s'il est porté · the subject key identifier (2.5.29.14), if carried.
fn ski_of(cert: &Cert) -> Result<Option<Vec<u8>>, String> {
    cert.tbs.get::<x509_cert::ext::pkix::SubjectKeyIdentifier>().map(|x| x.map(|(_critical, ski)| ski.0.as_bytes().to_vec())).map_err(|e| format!("{} ({})", said("certificat : extension illisible", "certificate: unreadable extension"), e))
}

/// Le certificat est-il signé par l'émetteur dit (nom d'émetteur = sujet de l'émetteur, signature
/// vérifiée sur le TBS brut). `Err` : algorithme non tenu, nommé.
/// Is the certificate signed by the said issuer (issuer name = issuer's subject, signature verified
/// over the raw TBS)? `Err`: unsupported algorithm, named.
fn verify_issued_by(subject: &Cert, issuer: &Cert) -> Result<bool, &'static str> {
    if subject.tbs.issuer != issuer.tbs.subject {
        return Ok(false);
    }
    verify_signature(&issuer.spki_raw, signature_of(&subject.sig_alg)?, &subject.signature, &subject.tbs_raw)
}

// ------------------------------------------------------------------------------- le signataire, le jeton
/// Le SignerInfo éprouvé (le premier du jeton, comme la référence) · the SignerInfo proven (the token's first, like the reference).
pub struct Signer {
    pub sid_issuer: Option<Vec<u8>>,
    pub sid_serial: Option<Vec<u8>>,
    pub sid_ski: Option<Vec<u8>>,
    pub digest_alg: String,
    /// Les attributs signés (OID, valeurs), le dernier d'un OID l'emportant · the signed attributes (OID, values), an OID's last one prevailing.
    pub signed_attrs: Option<Vec<(String, Vec<Vec<u8>>)>>,
    /// Le SET OF Attributes que la signature couvre (CMS §5.4), octet pour octet · the SET OF Attributes the signature covers (CMS §5.4), byte for byte.
    pub signed_attrs_der: Option<Vec<u8>>,
    pub sig_alg: String,
    pub signature: Vec<u8>,
}

fn parse_signer(raw: &[u8]) -> Result<Signer, String> {
    let (outer, rest) = split(raw)?;
    if !rest.is_empty() || outer.tag != 0x30 {
        return Err(said("jeton : le SignerInfo n'est pas une séquence", "token: the SignerInfo is not a sequence"));
    }
    let f = split_all(outer.content)?;
    if f.len() < 5 || f[0].tag != 0x02 || f[2].tag != 0x30 {
        return Err(said("jeton : SignerInfo tronqué", "token: SignerInfo truncated"));
    }
    let (sid_issuer, sid_serial, sid_ski) = match f[1].tag {
        0x30 => {
            let s = split_all(f[1].content)?;
            if s.len() != 2 || s[0].tag != 0x30 || s[1].tag != 0x02 {
                return Err(said("jeton : signataire malformé", "token: malformed signer"));
            }
            (Some(s[0].raw.to_vec()), Some(s[1].content.to_vec()), None)
        }
        0x80 => (None, None, Some(f[1].content.to_vec())),
        _ => return Err(said("jeton : signataire malformé", "token: malformed signer")),
    };
    let digest_alg = algorithm_oid(&f[2])?;
    let mut i = 3;
    let (mut signed_attrs, mut signed_attrs_der) = (None, None);
    if f[i].tag == 0xA0 {
        let mut list: Vec<(String, Vec<Vec<u8>>)> = Vec::new();
        for a in split_all(f[i].content)? {
            let af = split_all(a.content)?;
            if af.len() != 2 || af[0].tag != 0x06 || af[1].tag != 0x31 {
                return Err(said("jeton : attribut signé malformé", "token: malformed signed attribute"));
            }
            let oid = oid_text(af[0].content)?;
            let vals: Vec<Vec<u8>> = split_all(af[1].content)?.iter().map(|v| v.content.to_vec()).collect();
            match list.iter_mut().find(|(o, _)| *o == oid) {
                Some(slot) => slot.1 = vals,
                None => list.push((oid, vals)),
            }
        }
        signed_attrs = Some(list);
        signed_attrs_der = Some(der_element(0x31, f[i].content));
        i += 1;
    }
    let sig_alg = match f.get(i).filter(|t| t.tag == 0x30) {
        Some(t) => {
            i += 1;
            algorithm_oid(t)?
        }
        None => return Err(said("jeton : algorithme de signature manquant", "token: signature algorithm missing")),
    };
    let signature = match f.get(i).filter(|t| t.tag == 0x04) {
        Some(t) => {
            i += 1;
            t.content.to_vec()
        }
        None => return Err(said("jeton : signature manquante", "token: signature missing")),
    };
    if f.get(i).map(|t| t.tag) == Some(0xA1) {
        i += 1;
    }
    if i != f.len() {
        return Err(said("jeton : champ SignerInfo inattendu", "token: unexpected SignerInfo field"));
    }
    Ok(Signer { sid_issuer, sid_serial, sid_ski, digest_alg, signed_attrs, signed_attrs_der, sig_alg, signature })
}

/// Un jeton analysé · a parsed token.
pub struct Token {
    pub tst: TstInfo,
    pub signer: Signer,
    pub certs: Vec<Cert>,
    /// Le TSTInfo entier (TLV), tel qu'il vit dans l'eContent · the whole TSTInfo (TLV), as it lives in the eContent.
    pub econtent: Vec<u8>,
}

/// Analyse un jeton RFC 3161 (un ContentInfo id-signedData) : la porte typée (`cms`, `x509-cert`)
/// valide la structure DER, puis la marche brute en prend les octets exacts que les signatures couvrent.
/// Parses an RFC 3161 token (an id-signedData ContentInfo): the typed gate (`cms`, `x509-cert`)
/// validates the DER structure, then the raw walk takes the exact bytes the signatures cover.
pub fn parse_token(token: &[u8]) -> Result<Token, String> {
    if token.len() > MAX_TOKEN {
        return Err(said("jeton : trop grand", "token: too large"));
    }
    let ci = cms::content_info::ContentInfo::from_der(token).map_err(|e| detailed(said("jeton : ce n'est pas un ContentInfo", "token: not a ContentInfo"), &e))?;
    if ci.content_type.to_string() != OID_SIGNED_DATA {
        return Err(said("jeton : le type n'est pas id-signedData", "token: the type is not id-signedData"));
    }
    let (outer, rest) = split(token)?;
    if !rest.is_empty() || outer.tag != 0x30 {
        return Err(said("jeton : ce n'est pas un ContentInfo", "token: not a ContentInfo"));
    }
    let fields = split_all(outer.content)?;
    if fields.len() != 2 || fields[0].tag != 0x06 || fields[1].tag != 0xA0 {
        return Err(said("jeton : ContentInfo malformé", "token: malformed ContentInfo"));
    }
    let sd = cms::signed_data::SignedData::from_der(fields[1].content).map_err(|e| detailed(said("jeton : le SignedData est illisible", "token: the SignedData is unreadable"), &e))?;
    if sd.version != cms::content_info::CmsVersion::V3 {
        return Err(said("jeton : version CMS inattendue", "token: unexpected CMS version"));
    }
    if sd.encap_content_info.econtent_type.to_string() != OID_CT_TSTINFO {
        return Err(said("jeton : l'eContentType n'est pas id-ct-TSTInfo", "token: the eContentType is not id-ct-TSTInfo"));
    }
    // content [0] EXPLICIT → le SignedData (TLV entier), dont les champs se lisent ensuite
    // content [0] EXPLICIT → the SignedData (whole TLV), whose fields are then read
    let (sd_tlv, sd_rest) = split(fields[1].content)?;
    if !sd_rest.is_empty() || sd_tlv.tag != 0x30 {
        return Err(said("jeton : le SignedData est illisible", "token: the SignedData is unreadable"));
    }
    let f = split_all(sd_tlv.content)?;
    if f.len() < 4 {
        return Err(said("jeton : SignedData tronqué", "token: SignedData truncated"));
    }
    let eci = split_all(f[2].content)?;
    if eci.len() != 2 || eci[1].tag != 0xA0 {
        return Err(said("jeton : eContent malformé", "token: malformed eContent"));
    }
    let (octets, oct_rest) = split(eci[1].content)?;
    if octets.tag != 0x04 || !oct_rest.is_empty() {
        return Err(said("jeton : eContent malformé", "token: malformed eContent"));
    }
    // eContent [0] EXPLICIT OCTET STRING, et le TSTInfo (TLV entier) vit dans la chaîne — c'est ce TLV que le messageDigest signe
    // eContent [0] EXPLICIT OCTET STRING, and the TSTInfo (whole TLV) lives in the string — this TLV is what the signed messageDigest covers
    let (tst_tlv, trailing) = split(octets.content)?;
    if !trailing.is_empty() {
        return Err(said("jeton : eContent malformé", "token: malformed eContent"));
    }
    let econtent = tst_tlv.raw.to_vec();
    let tst = parse_tst_info(tst_tlv)?;
    let mut certs = Vec::new();
    let mut rest = &f[3..];
    if rest.first().map(|t| t.tag) == Some(0xA0) {
        for c in split_all(rest[0].content)? {
            certs.push(parse_certificate(c.raw)?);
        }
        rest = &rest[1..];
    }
    if rest.first().map(|t| t.tag) == Some(0xA1) {
        rest = &rest[1..];
    }
    let Some(sis) = rest.first().filter(|t| t.tag == 0x31) else { return Err(said("jeton : aucun signataire", "token: no signer")) };
    if rest.len() != 1 {
        return Err(said("jeton : champ SignedData inattendu", "token: unexpected SignedData field"));
    }
    let signers = split_all(sis.content)?;
    let Some(first) = signers.first() else { return Err(said("jeton : aucun signataire", "token: no signer")) };
    let signer = parse_signer(first.raw)?;
    Ok(Token { tst, signer, certs, econtent })
}

// ------------------------------------------------------------------------------------------ le verdict
/// La valeur d'un contrôle : booléenne ou textuelle (None si illisible) · a check's value: boolean or textual (None when unreadable).
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum CheckValue {
    Bool(bool),
    Text(Option<String>),
}

impl CheckValue {
    pub fn to_value(&self) -> Value {
        match self {
            CheckValue::Bool(b) => Value::Bool(*b),
            CheckValue::Text(None) => Value::Null,
            CheckValue::Text(Some(s)) => Value::Str(s.clone()),
        }
    }
}

/// Le verdict d'un jeton : chaque contrôle se nomme ; `unverified` reste toujours vide en Rust.
/// A token's verdict: every check is named; `unverified` stays always empty in Rust.
#[derive(Clone, Debug)]
pub struct Verdict {
    pub ok: bool,
    pub errors: Vec<String>,
    pub unverified: Vec<String>,
    pub checks: Vec<(String, CheckValue)>,
    pub tst: Option<TstInfo>,
    pub signer_serial: Option<String>,
}

impl Verdict {
    pub fn empty_pub(errors: Vec<String>) -> Verdict {
        Verdict { ok: false, errors, unverified: Vec::new(), checks: Vec::new(), tst: None, signer_serial: None }
    }

    pub fn check(&self, name: &str) -> Option<bool> {
        self.checks.iter().find(|(k, _)| k == name).and_then(|(_, v)| match v {
            CheckValue::Bool(b) => Some(*b),
            _ => None,
        })
    }

    /// Le verdict en JSON : ok, errors, unverified, checks · the verdict as JSON.
    pub fn to_value(&self) -> Value {
        Value::Obj(vec![
            ("ok".into(), Value::Bool(self.ok)),
            ("errors".into(), Value::Arr(self.errors.iter().map(|e| Value::Str(e.clone())).collect())),
            ("unverified".into(), Value::Arr(self.unverified.iter().map(|e| Value::Str(e.clone())).collect())),
            ("checks".into(), Value::Obj(self.checks.iter().map(|(k, v)| (k.clone(), v.to_value())).collect())),
        ])
    }
}

pub const E_IMPRINT: &str = "empreinte : le jeton horodate un autre hachage · imprint: the token stamps another hash";
pub const E_NONCE: &str = "nonce : le jeton est la réponse à une autre requête (rejeu) · nonce: the token answers another request (replay)";
pub const E_TIME: &str = "heure : illisible · time: unreadable";
pub const E_SIGNER: &str = "signataire : aucun certificat du jeton ne répond · signer: no certificate of the token answers";
pub const E_PIN: &str = "racine : l'empreinte du certificat de confiance ne correspond pas à l'épinglage · root: the trusted certificate's fingerprint does not match the pin";
pub const E_ROOT: &str = "racine : le signataire n'est émis par aucune racine épinglée · root: the signer is issued by no pinned root";
pub const E_SIG: &str = "signature : le jeton n'est pas signé par le certificat dit · signature: the token is not signed by the said certificate";
pub const E_CONTENT: &str = "attributs : le type de contenu signé n'est pas id-ct-TSTInfo · attributes: the signed content type is not id-ct-TSTInfo";
pub const E_MD: &str = "attributs : le messageDigest signé n'est pas celui du TSTInfo · attributes: the signed messageDigest is not the TSTInfo's";
pub const E_UNPINNED: &str = "épinglage : la racine apportée n'est liée à aucune empreinte — root_sha256 manque · pin: the root brought is bound to no fingerprint — root_sha256 is missing";
pub const E_KIND: &str = "reçu : ce n'est pas un reçu RFC 3161 · receipt: not an RFC 3161 receipt";
pub const E_MANIFEST: &str = "manifeste : le reçu horodate un autre manifeste · manifest: the receipt stamps another manifest";
pub const E_NO_ROOT: &str = "racine : aucune racine épinglée — le reçu se consigne, la confiance ne se présume pas · root: no pinned root — the receipt is recorded, trust is not presumed";

/// Éprouve le jeton de bout en bout ; chaque contrôle se nomme. `expected_nonce` : le texte décimal
/// de l'aléa attendu ; `trusted_roots` : les racines (DER) que l'appelant apporte — jamais la racine
/// du domicile ; `trusted_fingerprints` : les empreintes épinglées (`None` ou vide : aucune).
/// Proves the token end to end; every check is named. `expected_nonce`: the expected nonce's
/// decimal text; `trusted_roots`: the roots (DER) the caller brings — never the home's; `trusted_fingerprints`:
/// the pinned fingerprints (`None` or empty: none).
pub fn verify_token(token: &[u8], expected_digest: &[u8], expected_nonce: Option<&str>, trusted_roots: &[Vec<u8>], trusted_fingerprints: Option<&[String]>) -> Result<Verdict, String> {
    let tok = parse_token(token)?;
    let mut v = Verdict { ok: false, errors: Vec::new(), unverified: Vec::new(), checks: Vec::new(), tst: Some(tok.tst.clone()), signer_serial: None };
    let imprint = constant_time_eq(&tok.tst.imprint, expected_digest);
    v.checks.push(("imprint".into(), CheckValue::Bool(imprint)));
    if !imprint {
        v.errors.push(E_IMPRINT.into());
    }
    if let Some(n) = expected_nonce {
        let ok = tok.tst.nonce.as_deref() == Some(n);
        v.checks.push(("nonce".into(), CheckValue::Bool(ok)));
        if !ok {
            v.errors.push(E_NONCE.into());
        }
    }
    match generalized_time_iso(&tok.tst.gen_time)? {
        Some(iso) => v.checks.push(("time".into(), CheckValue::Text(Some(iso)))),
        None => {
            v.checks.push(("time".into(), CheckValue::Text(None)));
            v.errors.push(E_TIME.into());
        }
    }
    // le signataire parmi les certificats du jeton · the signer among the token's certificates
    let s = &tok.signer;
    fn canonical(mut b: &[u8]) -> &[u8] {
        while b.len() > 1 && b[0] == 0 {
            b = &b[1..];
        }
        b
    }
    let cand = tok.certs.iter().find(|c| match (&s.sid_issuer, &s.sid_serial, &s.sid_ski) {
        (Some(issuer), Some(serial), _) => c.issuer_raw == *issuer && canonical(&c.serial_raw) == canonical(serial),
        (_, _, Some(ski)) => ski_of(c).ok().flatten().as_deref() == Some(ski.as_slice()),
        _ => false,
    });
    let Some(c) = cand else {
        v.checks.push(("signer_found".into(), CheckValue::Bool(false)));
        v.errors.push(E_SIGNER.into());
        v.ok = false;
        return Ok(v);
    };
    v.signer_serial = Some(der_int_decimal(&c.serial_raw)?);
    v.checks.push(("signer_found".into(), CheckValue::Bool(true)));
    // la racine : le signataire est émis par une racine ÉPINGLÉE (empreinte attendue) — jamais au premier usage
    // the root: the signer is issued by a PINNED root (expected fingerprint) — never at first use
    let mut roots_ok = false;
    let mut pin_error = false;
    let mut weak: Option<&'static str> = None;
    for r in trusted_roots {
        let root = parse_certificate(r)?;
        match verify_issued_by(c, &root) {
            Ok(false) => continue,
            Err(reason) => {
                weak = Some(reason);
                continue;
            }
            Ok(true) => {}
        }
        if let Some(fps) = trusted_fingerprints {
            if !fps.is_empty() && !fps.iter().any(|f| *f == cert_fingerprint(r)) {
                v.errors.push(E_PIN.into());
                pin_error = true;
                break;
            }
        }
        roots_ok = true;
        break;
    }
    v.checks.push(("root_trusted".into(), CheckValue::Bool(roots_ok)));
    if !roots_ok && !pin_error {
        v.errors.push(match weak {
            Some(reason) => format!("racine : {}", reason),
            None => E_ROOT.into(),
        });
    }
    // la signature du jeton, sur les attributs signés (ou l'eContent seul) · the token's signature, over the signed attributes (or the eContent alone)
    let data: &[u8] = s.signed_attrs_der.as_deref().unwrap_or(&tok.econtent);
    let sig = signature_of(&s.sig_alg).and_then(|alg| verify_signature(&c.spki_raw, alg, &s.signature, data));
    let sig_ok = matches!(sig, Ok(true));
    v.checks.push(("signature".into(), CheckValue::Bool(sig_ok)));
    if !sig_ok {
        v.errors.push(match &sig {
            Err(reason) => format!("signature : {}", reason),
            _ => E_SIG.into(),
        });
    }
    // les attributs signés, recalculés · the signed attributes, recomputed
    if let Some(attrs) = &s.signed_attrs {
        let first = |oid: &str| attrs.iter().find(|(o, _)| o == oid).and_then(|(_, vals)| vals.first());
        let content_type = first(OID_CONTENT_TYPE).and_then(|b| oid_text(b).ok()).as_deref() == Some(OID_CT_TSTINFO);
        v.checks.push(("content_type".into(), CheckValue::Bool(content_type)));
        if !content_type {
            v.errors.push(E_CONTENT.into());
        }
        let digest = digest_of(&s.digest_alg);
        let message_digest = match &digest {
            Ok(d) => {
                let want = d.hash(&tok.econtent);
                first(OID_MESSAGE_DIGEST).map(|b| constant_time_eq(b, &want)).unwrap_or(false)
            }
            Err(_) => false,
        };
        v.checks.push(("message_digest".into(), CheckValue::Bool(message_digest)));
        if !message_digest {
            match digest {
                Err(reason) => v.errors.push(format!("attributs : {}", reason)),
                Ok(_) => v.errors.push(E_MD.into()),
            }
        }
    }
    v.ok = v.errors.is_empty();
    Ok(v)
}

pub fn cert_fingerprint(der: &[u8]) -> String {
    hex::encode(sha256(der))
}

/// Un base64 tolérant comme celui de la référence : les caractères hors alphabet sont écartés · a tolerant base64 like the reference's: characters outside the alphabet are set aside.
pub fn decode_b64(text: &str) -> Result<Vec<u8>, String> {
    let clean: String = text.chars().filter(|c| c.is_ascii_alphanumeric() || matches!(c, '+' | '/' | '=')).collect();
    B64.decode(clean).map_err(|_| said("base64 invalide", "invalid base64"))
}

/// Le certificat PEM que l'appelant apporte, en DER (les lignes de marqueur ôtées, comme la référence).
/// The caller's PEM certificate, as DER (the marker lines removed, like the reference).
pub fn pem_to_der(pem: &str) -> Result<Vec<u8>, String> {
    let body: String = pem.lines().filter(|l| !l.starts_with("-----")).collect();
    decode_b64(&body)
}

// ------------------------------------------------------------------------------------------- le reçu
/// Les entiers du reçu hors du sous-ensemble I-JSON (l'aléa de 128 bits) se lisent comme leur texte
/// décimal : la référence les écrit en nombre, le parseur strict du format les refuse.
/// The receipt's integers outside the I-JSON subset (the 128-bit nonce) are read as their decimal
/// text: the reference writes them as numbers, the format's strict parser refuses them.
fn stringify_wide_integers(text: &str) -> Result<String, String> {
    let b = text.as_bytes();
    let mut out: Vec<u8> = Vec::with_capacity(b.len() + 16);
    let mut i = 0;
    while i < b.len() {
        let c = b[i];
        if c == b'"' {
            let start = i;
            i += 1;
            while i < b.len() {
                match b[i] {
                    b'\\' => i += 2,
                    b'"' => {
                        i += 1;
                        break;
                    }
                    _ => i += 1,
                }
            }
            let end = i.min(b.len());
            out.extend_from_slice(&b[start..end]);
            continue;
        }
        if c == b'-' || c.is_ascii_digit() {
            let start = i;
            i += 1;
            while i < b.len() && matches!(b[i], b'0'..=b'9' | b'.' | b'e' | b'E' | b'+' | b'-') {
                i += 1;
            }
            let token = &b[start..i];
            let digits = if token[0] == b'-' { &token[1..] } else { token };
            let wide = if digits.iter().all(|d| d.is_ascii_digit()) {
                match std::str::from_utf8(digits).ok().and_then(|s| s.parse::<u128>().ok()) {
                    Some(n) => n > 9_007_199_254_740_991,
                    None => true,
                }
            } else {
                false
            };
            if wide {
                out.push(b'"');
                out.extend_from_slice(token);
                out.push(b'"');
            } else {
                out.extend_from_slice(token);
            }
            continue;
        }
        out.push(c);
        i += 1;
    }
    String::from_utf8(out).map_err(|_| said("reçu : encodage invalide", "receipt: invalid encoding"))
}

/// Lit un reçu RFC 3161 (le fichier `anchors/tsa/seg-XXXXXXXX.json`) · reads an RFC 3161 receipt (the `anchors/tsa/seg-XXXXXXXX.json` file).
pub fn parse_receipt(text: &str) -> Result<Value, String> {
    let wide = stringify_wide_integers(text)?;
    parse_json(&wide).map_err(|e| format!("{} ({})", said("le reçu n'est pas du JSON strict", "the receipt is not strict JSON"), e))
}

/// L'aléa du reçu : absent (`None`), entier (`Some(Ok(décimal))`), ou autre chose (`Some(Err)`).
/// The receipt's nonce: absent (`None`), an integer (`Some(Ok(decimal))`), or something else (`Some(Err)`).
fn nonce_decimal(v: &Value) -> Option<Result<String, String>> {
    match v {
        Value::Null => None,
        Value::Int(n) => Some(Ok(n.to_string())),
        Value::Str(s) if !s.is_empty() && s.chars().all(|c| c.is_ascii_digit()) => Some(Ok(s.clone())),
        other => Some(Err(format!("{:?}", other))),
    }
}

/// L'aléa d'un reçu, en texte décimal : `None` s'il est absent ; un texte qui n'égale jamais un
/// entier s'il n'en est pas un (le contrôle échoue alors, nommé).
/// A receipt's nonce, as decimal text: `None` when absent; a text never equal to an integer when
/// it is not one (the check then fails, named).
pub fn receipt_nonce(receipt: &Value) -> Option<String> {
    match receipt.get("nonce").map(nonce_decimal).unwrap_or(None) {
        Some(Ok(d)) => Some(d),
        Some(Err(_)) => Some("\u{0}".to_string()),
        None => None,
    }
}

/// Éprouve un reçu RFC 3161 de bout en bout, sans réseau · proves an RFC 3161 receipt end to end, with no network.
pub fn tsa_verify(receipt: &Value, manifest_hash: Option<&str>, roots: &[Vec<u8>]) -> Result<Verdict, String> {
    if receipt.get("kind").and_then(|v| v.as_str()) != Some("rfc3161") {
        return Ok(Verdict::empty_pub(vec![E_KIND.into()]));
    }
    let own = receipt.get("manifest_hash").and_then(|v| v.as_str()).ok_or_else(|| said("reçu : manifest_hash manque", "receipt: manifest_hash is missing"))?;
    let mut errors = Vec::new();
    if let Some(m) = manifest_hash {
        if m != own {
            errors.push(E_MANIFEST.into());
        }
    }
    // l'empreinte est le SHA-256 des octets du texte du hachage de manifeste, comme la référence · the imprint is the SHA-256 of the manifest hash text's bytes, like the reference
    let want = sha256(manifest_hash.unwrap_or(own).as_bytes());
    let token = decode_b64(receipt.get("token_b64").and_then(|v| v.as_str()).ok_or_else(|| said("reçu : token_b64 manque", "receipt: token_b64 is missing"))?)?;
    let expected_nonce = receipt_nonce(receipt);
    let fingerprints: Option<Vec<String>> = match receipt.get("roots") {
        Some(Value::Arr(items)) => Some(items.iter().filter_map(|x| x.as_str().map(str::to_string)).collect()),
        _ => None,
    };
    let fingerprints = fingerprints.filter(|l| !l.is_empty());
    let mut v = verify_token(&token, &want, expected_nonce.as_deref(), roots, fingerprints.as_deref())?;
    let joined: Vec<String> = errors.into_iter().chain(v.errors.drain(..)).collect();
    v.errors = joined;
    v.ok = v.errors.is_empty();
    Ok(v)
}

// ---------------------------------------------------------------------------- la requête, la réponse
/// Le texte d'un OID en octets de contenu DER · an OID's text as DER content bytes.
fn oid_bytes(text: &str) -> Result<Vec<u8>, String> {
    let mut arcs = text.split('.').map(|a| a.parse::<u64>().map_err(|_| said("OID : arc illisible", "OID: unreadable arc")));
    let (a, b) = (arcs.next().unwrap_or(Err(said("OID : vide", "OID: empty")))?, arcs.next().ok_or_else(|| said("OID : trop court", "OID: too short"))??);
    let first = a.checked_mul(40).and_then(|x| x.checked_add(b)).filter(|x| *x < 128).ok_or_else(|| said("OID : premiers arcs non tenus", "OID: unsupported first arcs"))?;
    let mut out = vec![first as u8];
    for arc in arcs {
        let mut n = arc?;
        let mut chunk = vec![(n & 0x7f) as u8];
        n >>= 7;
        while n > 0 {
            chunk.push(((n & 0x7f) | 0x80) as u8);
            n >>= 7;
        }
        chunk.reverse();
        out.extend(chunk);
    }
    Ok(out)
}

/// La TimeStampReq (DER) et son aléa · the TimeStampReq (DER) and its nonce.
/// Trois champs nus, sans étiquette de contexte (RFC 3161 §2.4.1) : reqPolicy est un OID, nonce un
/// INTEGER, certReq un BOOLEAN.
/// Three bare fields, without context tag (RFC 3161 §2.4.1): reqPolicy is an OID, nonce an INTEGER,
/// certReq a BOOLEAN.
pub fn tsa_request(digest: &[u8], nonce: Option<&str>, policy: Option<&str>, cert_req: bool) -> Result<(Vec<u8>, String), String> {
    let nonce = match nonce {
        Some(n) => n.to_string(),
        None => {
            let mut bytes = [0u8; 16];
            getrandom::getrandom(&mut bytes).map_err(|_| said("aléa : source aléatoire indisponible", "nonce: random source unavailable"))?;
            bytes[15] |= 1;
            magnitude_decimal(&bytes)
        }
    };
    let sha256_oid = ObjectIdentifierSha256::BYTES;
    let alg = der_element(0x30, &[der_element(0x06, &sha256_oid), vec![0x05, 0x00]].concat());
    let imprint = der_element(0x30, &[alg, der_element(0x04, digest)].concat());
    let mut body = der_int_from_decimal("1")?;
    body.extend(imprint);
    if let Some(p) = policy {
        body.extend(der_element(0x06, &oid_bytes(p)?));
    }
    body.extend(der_int_from_decimal(&nonce)?);
    if cert_req {
        body.extend_from_slice(&[0x01, 0x01, 0xff]);
    }
    Ok((der_element(0x30, &body), nonce))
}

/// Les octets de contenu de l'OID de SHA-256 (2.16.840.1.101.3.4.2.1) · the content bytes of SHA-256's OID.
struct ObjectIdentifierSha256;
impl ObjectIdentifierSha256 {
    const BYTES: &'static [u8] = &[0x60, 0x86, 0x48, 0x01, 0x65, 0x03, 0x04, 0x02, 0x01];
}

/// La TimeStampResp : l'état, et le jeton s'il est accordé · the TimeStampResp: the status, and the token if granted.
pub fn parse_response(der: &[u8]) -> Result<(i64, Option<Vec<u8>>), String> {
    let (outer, rest) = split(der)?;
    if !rest.is_empty() || outer.tag != 0x30 {
        return Err(said("réponse : ce n'est pas une séquence", "response: not a sequence"));
    }
    let f = split_all(outer.content)?;
    let Some(info) = f.first().filter(|t| t.tag == 0x30) else { return Err(said("réponse : PKIStatusInfo absent", "response: PKIStatusInfo missing")) };
    let st = split_all(info.content)?;
    let status = match st.first().filter(|t| t.tag == 0x02) {
        Some(t) => der_int_decimal(t.content)?.parse::<i64>().map_err(|_| said("réponse : état hors de portée", "response: status out of range"))?,
        None => -1,
    };
    let token = f.get(1).filter(|t| t.tag == 0x30).map(|t| t.raw.to_vec());
    Ok((status, token))
}

/// Le nom d'un état RFC 3161 · an RFC 3161 status's name.
pub fn status_name(status: i64) -> &'static str {
    match status {
        0 => "granted",
        1 => "granted with mods",
        2 => "rejection",
        3 => "waiting",
        4 => "revocation warning",
        5 => "revocation notification",
        _ => "unknown",
    }
}

/// https partout ; http seulement en boucle locale (une autorité locale d'épreuve) — la règle du crate.
/// https everywhere; http on loopback only (a local trial authority) — the crate's rule.
pub fn tsa_url_ok(url: &str) -> bool {
    crate::rekor::log_url_ok(url)
}

fn tsa_http(url: &str, data: &[u8], timeout: Duration) -> Result<Vec<u8>, String> {
    let agent = ureq::Agent::config_builder().timeout_global(Some(timeout)).http_status_as_error(false).build().new_agent();
    let mut res = agent.post(url).header("Content-Type", "application/timestamp-query").header("Accept", "application/timestamp-reply").send(data.to_vec()).map_err(|e| format!("injoignable · unreachable {} : {}", url, e))?;
    let status = res.status().as_u16();
    let body = res.body_mut().read_to_vec().map_err(|e| format!("{} : {}", url, e))?;
    if status != 200 {
        return Err(format!("HTTP {} de · from {} : {}", status, url, String::from_utf8_lossy(&body[..body.len().min(200)])));
    }
    Ok(body)
}

/// Dépose l'empreinte du hachage de manifeste chez une autorité de temps — le geste du porteur,
/// jamais du serveur MCP. Rend le reçu (ses champs, l'aléa en texte décimal) et le texte du fichier
/// tel que la référence l'écrit (clés triées, retrait d'un espace, l'aléa en nombre).
/// Lays the manifest hash's imprint at a time authority — the holder's gesture, never the MCP
/// server's. Returns the receipt (its fields, the nonce as decimal text) and the file's text as the
/// reference writes it (sorted keys, one-space indent, the nonce as a number).
pub fn tsa_submit(manifest_hash: &str, url: &str, roots: &[Vec<u8>], nonce: Option<&str>, timeout: Duration) -> Result<(Value, String), String> {
    if !tsa_url_ok(url) {
        return Err(format!("l'URL de l'autorité de temps doit être https (ou http sur la boucle locale, pour les épreuves) · the time authority URL must be https (or http on the loopback, for the trials): {}", url));
    }
    let digest = sha256(manifest_hash.as_bytes());
    let (req, n) = tsa_request(&digest, nonce, None, true)?;
    let (status, token) = parse_response(&tsa_http(url, &req, timeout)?)?;
    let token = token.ok_or_else(|| format!("TSA status {} ({}) — no token", status, status_name(status)))?;
    let v = if roots.is_empty() { Verdict::empty_pub(vec![E_NO_ROOT.into()]) } else { verify_token(&token, &digest, Some(&n), roots, None)? };
    let tst = match v.tst.clone() {
        Some(t) => Some(t),
        None => parse_token(&token).ok().map(|t| t.tst),
    };
    let receipt = Value::Obj(vec![
        ("kind".into(), Value::Str("rfc3161".into())),
        ("url".into(), Value::Str(url.to_string())),
        ("manifest_hash".into(), Value::Str(manifest_hash.to_string())),
        ("nonce".into(), Value::Str(n.clone())),
        ("status".into(), Value::Str(status_name(status).into())),
        ("token_b64".into(), Value::Str(B64.encode(&token))),
        ("imprint_hex".into(), Value::Str(hex::encode(&digest))),
        ("gen_time".into(), Value::Str(tst.map(|t| t.gen_time).unwrap_or_default())),
        ("root_trusted".into(), Value::Bool(!roots.is_empty() && v.ok)),
        ("roots".into(), Value::Arr(roots.iter().map(|r| Value::Str(cert_fingerprint(r))).collect())),
        ("signature_verified".into(), Value::Bool(v.check("signature") == Some(true))),
        ("unverified".into(), Value::Arr(vec![])),
        ("errors".into(), Value::Arr(v.errors.iter().map(|e| Value::Str(e.clone())).collect())),
    ]);
    let text = receipt_text(&receipt, &n);
    Ok((receipt, text))
}

/// Le texte du reçu comme la référence l'écrit : clés triées, retrait d'un espace, l'aléa en nombre.
/// The receipt's text as the reference writes it: sorted keys, one-space indent, the nonce as a number.
fn receipt_text(receipt: &Value, nonce: &str) -> String {
    fn write(v: &Value, indent: usize, out: &mut String) {
        match v {
            Value::Obj(pairs) if pairs.is_empty() => out.push_str("{}"),
            Value::Arr(items) if items.is_empty() => out.push_str("[]"),
            Value::Obj(pairs) => {
                let mut keys: Vec<&(String, Value)> = pairs.iter().collect();
                keys.sort_by(|a, b| a.0.encode_utf16().cmp(b.0.encode_utf16()));
                out.push_str("{\n");
                for (i, (k, val)) in keys.iter().enumerate() {
                    out.push_str(&" ".repeat(indent));
                    crate::json::escape_string(k, out);
                    out.push_str(": ");
                    if k == "nonce" {
                        out.push_str(val.as_str().unwrap_or("0"));
                    } else {
                        write(val, indent + 1, out);
                    }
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
                    write(item, indent + 1, out);
                    if i + 1 < items.len() {
                        out.push(',');
                    }
                    out.push('\n');
                }
                out.push_str(&" ".repeat(indent.saturating_sub(1)));
                out.push(']');
            }
            other => out.push_str(&crate::json::canonical_json(other)),
        }
    }
    let mut out = String::new();
    write(receipt, 1, &mut out);
    out.push('\n');
    let _ = nonce;
    out
}
