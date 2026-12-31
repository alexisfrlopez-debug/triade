//! Le banc de mesures : la constante en temps **éprouvée par des mesures**, pas seulement
//! promise par les bibliothèques.
//!
//! Ce qu'une mesure peut dire, honnêtement : que les médianes d'opérations qui doivent coûter
//! pareil (vérifier une signature valide ou invalide, déchiffrer une donnée intacte ou altérée)
//! restent dans le bruit l'une de l'autre. Ce qu'elle ne peut pas dire : une preuve. Une
//! implantation qui fuirait par un canal que la mesure ne couvre pas passerait ici. Les
//! chiffres se lisent ; le verdict est borné, dit tel quel.
//!
//! -----
//!
//! The measurement bench: constant time **proven by measurements**, not merely promised by
//! the libraries. What a measurement can say, honestly: that the medians of operations which
//! must cost the same (verifying a valid or an invalid signature, decrypting intact or altered
//! data) stay within each other's noise. What it cannot say: a proof. An implementation
//! leaking through a channel the measurement does not cover would pass here. The figures are
//! read; the verdict is bounded, stated as such.

use crate::json::Value;
use crate::primitives::{aead_decrypt, aead_encrypt, domain_hash, ed25519_publickey, ed25519_sign, ed25519_verify, ed25519ph_sign, ed25519ph_verify, sha256};
use std::time::Instant;

const WARMUP: u32 = 64;

fn measure(mut f: impl FnMut(), rounds: u32) -> (u128, u128, u128) {
    for _ in 0..WARMUP {
        f();
    }
    let mut samples: Vec<u128> = Vec::with_capacity(rounds as usize);
    for _ in 0..rounds {
        let t = Instant::now();
        f();
        samples.push(t.elapsed().as_nanos());
    }
    samples.sort_unstable();
    (*samples.first().unwrap(), samples[samples.len() / 2], *samples.last().unwrap())
}

fn op(min: u128, med: u128, max: u128) -> Value {
    Value::Obj(vec![
        ("min_ns".into(), Value::Int(min as i64)),
        ("median_ns".into(), Value::Int(med as i64)),
        ("max_ns".into(), Value::Int(max as i64)),
    ])
}

fn ratio(a: u128, b: u128) -> f64 {
    // le rapport des médianes, la plus lourde au numérateur · the medians' ratio, the heavier on top
    let (hi, lo) = if a >= b { (a, b) } else { (b, a) };
    if lo == 0 {
        return f64::INFINITY;
    }
    hi as f64 / lo as f64
}

/// Le verdict des mesures : médianes en nanosecondes, rapports des paires qui doivent coûter
/// pareil. `rounds` mesures par opération, après échauffement.
/// The measurements' verdict: medians in nanoseconds, ratios of the pairs that must cost the
/// same. `rounds` measurements per operation, after warm-up.
pub fn bench(rounds: u32) -> Value {
    let seed = [0x42u8; 32];
    let other = [0x43u8; 32];
    let pk = ed25519_publickey(&seed);
    let msg = b"le message du banc - the bench ASCII-only message";
    let sig = ed25519_sign(&seed, msg);
    let mut sig_bad = sig;
    sig_bad[63] ^= 1;
    let ph = ed25519ph_sign(&seed, msg).unwrap_or([0u8; 64]);

    let key = [7u8; 32];
    let nonce = [9u8; 24];
    let plain = b"la donnee du banc - the bench's data, assez longue pour un chiffre honnete";
    let aad = b"aad";
    let ct = aead_encrypt(&key, &nonce, plain, aad).unwrap_or_default();
    let mut ct_bad = ct.clone();
    if let Some(first) = ct_bad.first_mut() {
        *first ^= 1;
    }

    let (s_min, s_med, s_max) = measure(|| { ed25519_sign(&seed, msg); }, rounds);
    let (v_min, v_med, v_max) = measure(|| { ed25519_verify(&pk, msg, &sig); }, rounds);
    let (vbad_min, vbad_med, vbad_max) = measure(|| { ed25519_verify(&pk, msg, &sig_bad); }, rounds);
    let (p_min, p_med, p_max) = measure(|| { ed25519ph_verify(&pk, msg, &ph); }, rounds);
    let (h_min, h_med, h_max) = measure(|| { domain_hash("entry", msg); }, rounds);
    let (e_min, e_med, e_max) = measure(|| { let _ = aead_encrypt(&key, &nonce, plain, aad); }, rounds);
    let (d_min, d_med, d_max) = measure(|| { let _ = aead_decrypt(&key, &nonce, &ct, aad); }, rounds);
    let (dbad_min, dbad_med, dbad_max) = measure(|| { let _ = aead_decrypt(&key, &nonce, &ct_bad, aad); }, rounds);
    let (x_min, x_med, x_max) = measure(|| { sha256(msg); }, rounds);
    let (u_min, u_med, u_max) = measure(|| { ed25519_publickey(&other); }, rounds);

    let sig_ok = ed25519_verify(&pk, msg, &sig);
    let sig_refused = !ed25519_verify(&pk, msg, &sig_bad);
    let ct_ok = aead_decrypt(&key, &nonce, &ct, aad) == Ok(plain.to_vec());
    let ct_refused = aead_decrypt(&key, &nonce, &ct_bad, aad).is_err();

    Value::Obj(vec![
        ("rounds".into(), Value::Int(rounds as i64)),
        ("ops".into(), Value::Obj(vec![
            ("ed25519_sign".into(), op(s_min, s_med, s_max)),
            ("ed25519_verify".into(), op(v_min, v_med, v_max)),
            ("ed25519_verify_invalid".into(), op(vbad_min, vbad_med, vbad_max)),
            ("ed25519ph_verify".into(), op(p_min, p_med, p_max)),
            ("domain_hash".into(), op(h_min, h_med, h_max)),
            ("aead_encrypt".into(), op(e_min, e_med, e_max)),
            ("aead_decrypt".into(), op(d_min, d_med, d_max)),
            ("aead_decrypt_tampered".into(), op(dbad_min, dbad_med, dbad_max)),
            ("sha256".into(), op(x_min, x_med, x_max)),
            ("ed25519_publickey".into(), op(u_min, u_med, u_max)),
        ])),
        ("pairs_that_must_cost_alike".into(), Value::Obj(vec![
            ("ed25519_verify_valid_vs_invalid".into(), Value::Str(format!("{:.3}", ratio(v_med, vbad_med)))),
            ("aead_decrypt_intact_vs_tampered".into(), Value::Str(format!("{:.3}", ratio(d_med, dbad_med)))),
        ])),
        ("sanity".into(), Value::Obj(vec![
            ("valid_signature_verified".into(), Value::Bool(sig_ok)),
            ("invalid_signature_refused".into(), Value::Bool(sig_refused)),
            ("intact_plaintext_recovered".into(), Value::Bool(ct_ok)),
            ("tampered_ciphertext_refused".into(), Value::Bool(ct_refused)),
        ])),
    ])
}

/// La borne du banc : au-delà, la divergence se nomme · the bench's bound: beyond it, the
/// divergence is named. Une implantation qui fuirait nettement dans le temps dépasserait 3×.
pub const BOUND: f64 = 3.0;

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_measurements_run_and_stay_within_the_stated_bound() {
        let v = bench(512);
        assert_eq!(v.get("rounds").and_then(|x| x.as_int()), Some(512));
        for k in ["valid_signature_verified", "invalid_signature_refused", "intact_plaintext_recovered", "tampered_ciphertext_refused"] {
            assert_eq!(v.get("sanity").and_then(|s| s.get(k)).and_then(|b| match b { Value::Bool(b) => Some(*b), _ => None }), Some(true), "{}", k);
        }
        for k in ["ed25519_verify_valid_vs_invalid", "aead_decrypt_intact_vs_tampered"] {
            let r: f64 = v.get("pairs_that_must_cost_alike").and_then(|p| p.get(k)).and_then(|x| x.as_str()).and_then(|s| s.parse().ok()).expect("le rapport se lit · the ratio reads");
            assert!(r.is_finite(), "{} : {}", k, r);
            assert!(r < BOUND, "{} : {:.3} dépasse la borne {:.1} — une divergence nette se serait nommée · a clear divergence would have been named", k, r, BOUND);
        }
    }
}
