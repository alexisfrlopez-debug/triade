//! Les primitives du format 2 : hachages à domaine séparé, HKDF-SHA-256, XChaCha20-Poly1305,
//! Ed25519 (pure et préhachée). Les bibliothèques sont celles qui se veulent constantes en
//! temps (`ed25519-dalek`, `chacha20poly1305`, `sha2`, `hkdf`) — la voie Rust du cœur tient la
//! constante en temps que la voie Python pure avoue ne pas tenir.
//!
//! -----
//!
//! Format 2's primitives: domain-separated hashes, HKDF-SHA-256, XChaCha20-Poly1305, Ed25519
//! (pure and prehashed). The libraries are those that aim at constant time (`ed25519-dalek`,
//! `chacha20poly1305`, `sha2`, `hkdf`) — the core's Rust route holds the constant time the
//! pure-Python route admits it does not hold.

use chacha20poly1305::aead::{Aead, KeyInit, Payload};
use chacha20poly1305::{ChaCha20Poly1305, Key, Nonce, XChaCha20Poly1305, XNonce};
use ed25519_dalek::{Signature, Signer, SigningKey, VerifyingKey};
use hkdf::Hkdf;
use sha2::{Digest, Sha256, Sha512};


/// Le préfixe de domaine : `TRIADE-v2/` · the domain prefix.
pub const DOMAIN_PREFIX: &[u8] = b"TRIADE-v2/";

/// `H_dom(tag, données) = SHA-256("TRIADE-v2/" ‖ tag ‖ 0x00 ‖ données)`.
pub fn domain_hash(tag: &str, data: &[u8]) -> [u8; 32] {
    let mut h = Sha256::new();
    h.update(DOMAIN_PREFIX);
    h.update(tag.as_bytes());
    h.update([0u8]);
    h.update(data);
    h.finalize().into()
}

/// SHA-256 · SHA-256.
pub fn sha256(data: &[u8]) -> [u8; 32] {
    Sha256::digest(data).into()
}

/// SHA-512 · SHA-512.
pub fn sha512(data: &[u8]) -> [u8; 64] {
    Sha512::digest(data).into()
}

/// HKDF-SHA-256 (RFC 5869) · HKDF-SHA-256 (RFC 5869).
pub fn hkdf_sha256(ikm: &[u8], salt: &[u8], info: &[u8], length: usize) -> Result<Vec<u8>, String> {
    let hk = Hkdf::<Sha256>::new(Some(salt), ikm);
    let mut okm = vec![0u8; length];
    hk.expand(info, &mut okm).map_err(|_| "HKDF: the requested length exceeds 255·32 bytes".to_string())?;
    Ok(okm)
}

/// Comparaison constante en temps · constant-time comparison.
pub fn constant_time_eq(a: &[u8], b: &[u8]) -> bool {
    if a.len() != b.len() {
        return false;
    }
    let mut diff = 0u8;
    for (x, y) in a.iter().zip(b.iter()) {
        diff |= x ^ y;
    }
    diff == 0
}

// ------------------------------------------------------------------------------------------ AEAD
fn xchacha(key: &[u8; 32]) -> XChaCha20Poly1305 {
    XChaCha20Poly1305::new(Key::from_slice(key))
}

/// Chiffrement authentifié XChaCha20-Poly1305 (nonce de 24 octets) : chiffre ‖ étiquette (16).
/// Authenticated encryption XChaCha20-Poly1305 (24-byte nonce): cipher ‖ tag (16).
pub fn aead_encrypt(key: &[u8; 32], nonce: &[u8; 24], plaintext: &[u8], aad: &[u8]) -> Result<Vec<u8>, String> {
    xchacha(key)
        .encrypt(XNonce::from_slice(nonce), Payload { msg: plaintext, aad })
        .map_err(|_| "encryption failed".to_string())
}

/// Déchiffrement authentifié XChaCha20-Poly1305 ; toute altération est refusée.
/// Authenticated decryption XChaCha20-Poly1305; any alteration is refused.
pub fn aead_decrypt(key: &[u8; 32], nonce: &[u8; 24], ciphertext_and_tag: &[u8], aad: &[u8]) -> Result<Vec<u8>, String> {
    xchacha(key)
        .decrypt(XNonce::from_slice(nonce), Payload { msg: ciphertext_and_tag, aad })
        .map_err(|_| "decryption failed (altered data, wrong key or wrong associated data)".to_string())
}

/// ChaCha20-Poly1305 (RFC 8439, nonce de 12 octets) — pour le vecteur officiel.
/// ChaCha20-Poly1305 (RFC 8439, 12-byte nonce) — for the official vector.
pub fn chacha20poly1305_encrypt(key: &[u8; 32], nonce: &[u8; 12], plaintext: &[u8], aad: &[u8]) -> Result<Vec<u8>, String> {
    ChaCha20Poly1305::new(Key::from_slice(key))
        .encrypt(Nonce::from_slice(nonce), Payload { msg: plaintext, aad })
        .map_err(|_| "encryption failed".to_string())
}

/// Déchiffrement ChaCha20-Poly1305 (RFC 8439) · ChaCha20-Poly1305 decryption (RFC 8439).
pub fn chacha20poly1305_decrypt(key: &[u8; 32], nonce: &[u8; 12], ciphertext_and_tag: &[u8], aad: &[u8]) -> Result<Vec<u8>, String> {
    ChaCha20Poly1305::new(Key::from_slice(key))
        .decrypt(Nonce::from_slice(nonce), Payload { msg: ciphertext_and_tag, aad })
        .map_err(|_| "decryption failed".to_string())
}

// -------------------------------------------------------------------------------------- Ed25519
/// La clé publique d'une graine Ed25519 (32 octets) · the public key of an Ed25519 seed.
pub fn ed25519_publickey(seed: &[u8; 32]) -> [u8; 32] {
    SigningKey::from_bytes(seed).verifying_key().to_bytes()
}

/// Signature Pure Ed25519 (RFC 8032 §5.1) · a Pure Ed25519 signature (RFC 8032 §5.1).
pub fn ed25519_sign(seed: &[u8; 32], msg: &[u8]) -> [u8; 64] {
    SigningKey::from_bytes(seed).sign(msg).to_bytes()
}

/// Vérification Pure Ed25519, stricte (S canonique, clé de grand ordre) — un vérificateur plus
/// strict n'accepte jamais ce que le texte de la RFC refuse.
/// Pure Ed25519 verification, strict (canonical S, large-order key) — a stricter verifier never
/// accepts what the RFC's text refuses.
pub fn ed25519_verify(public: &[u8; 32], msg: &[u8], signature: &[u8; 64]) -> bool {
    match (VerifyingKey::from_bytes(public), Signature::from_slice(signature)) {
        (Ok(vk), Ok(sig)) => vk.verify_strict(msg, &sig).is_ok(),
        _ => false,
    }
}

/// Signature Ed25519ph (RFC 8032 §5.1, préhachée sur SHA-512) — la variante qu'exigent les
/// registres de transparence des clés Ed25519.
/// An Ed25519ph signature (RFC 8032 §5.1, prehashed over SHA-512) — the variant transparency
/// logs require of Ed25519 keys.
pub fn ed25519ph_sign(seed: &[u8; 32], msg: &[u8]) -> Result<[u8; 64], String> {
    let digest = Sha512::default().chain_update(msg);
    SigningKey::from_bytes(seed)
        .sign_prehashed(digest, None)
        .map(|s| s.to_bytes())
        .map_err(|_| "Ed25519ph signing failed".to_string())
}

/// Vérification Ed25519ph (RFC 8032 §5.1) · Ed25519ph verification (RFC 8032 §5.1).
pub fn ed25519ph_verify(public: &[u8; 32], msg: &[u8], signature: &[u8; 64]) -> bool {
    let digest = Sha512::default().chain_update(msg);
    match (VerifyingKey::from_bytes(public), Signature::from_slice(signature)) {
        (Ok(vk), Ok(sig)) => vk.verify_prehashed_strict(digest, None, &sig).is_ok(),
        _ => false,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const SEED: [u8; 32] = [0x9d; 32];

    #[test]
    fn ed25519_pure_and_prehashed_are_distinct_variants() {
        let pk = ed25519_publickey(&SEED);
        let pure = ed25519_sign(&SEED, b"message");
        let ph = ed25519ph_sign(&SEED, b"message").unwrap();
        assert!(ed25519_verify(&pk, b"message", &pure));
        assert!(ed25519ph_verify(&pk, b"message", &ph));
        // une variante ne passe pas pour l'autre · one variant does not pass for the other
        assert!(!ed25519_verify(&pk, b"message", &ph));
        assert!(!ed25519ph_verify(&pk, b"message", &pure));
        assert!(!ed25519_verify(&pk, b"other", &pure));
    }

    #[test]
    fn xchacha_round_trip_and_refusal() {
        let key = [7u8; 32];
        let nonce = [9u8; 24];
        let ct = aead_encrypt(&key, &nonce, b"secret", b"aad").unwrap();
        assert_eq!(ct.len(), 6 + 16);
        assert_eq!(aead_decrypt(&key, &nonce, &ct, b"aad").unwrap(), b"secret");
        assert!(aead_decrypt(&key, &nonce, &ct, b"other aad").is_err());
        let mut altered = ct.clone();
        altered[0] ^= 1;
        assert!(aead_decrypt(&key, &nonce, &altered, b"aad").is_err());
    }

    #[test]
    fn sha512_follows_the_published_vector() {
        // FIPS 180-2 : SHA-512("abc") · the published vector
        assert_eq!(
            sha512(b"abc").iter().map(|b| format!("{:02x}", b)).collect::<String>(),
            "ddaf35a193617abacc417349ae20413112e6fa4e89a97ea20a9eeee64b55d39a2192992a274fc1a836ba3c23a3feebbd454d4423643ce80e2a9ac94fa54ca49f"
        );
    }
}
