//! Les épreuves de panne de la voie d'écriture, au harnais Rust : coupure à tout octet, SIGKILL en
//! pleine écriture, deux rédacteurs concurrents, reprise après scellement — et un fuzzing
//! déterministe des lecteurs (JCS, chemin de Merkle) qui ne panique jamais.
//! The write path's failure trials, in the Rust harness: a cut at every byte, SIGKILL mid-write,
//! two concurrent writers, resume after a seal — and a deterministic fuzzing of the readers (JCS,
//! Merkle path) that never panics.

use std::path::{Path, PathBuf};
use std::time::{Duration, Instant};
use triade_rs::json::{canonical_json, parse_json, Value};
use triade_rs::write::{Journal, Fsync, DEFAULT_LOCK_TIMEOUT};

fn home_dir(tag: &str) -> PathBuf {
    let d = std::env::temp_dir().join(format!("triade-rs-write-{}-{}-{}", tag, std::process::id(), std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap().as_nanos()));
    std::fs::create_dir_all(&d).unwrap();
    d.join("home")
}

fn obj(pairs: &[(&str, Value)]) -> Value {
    Value::Obj(pairs.iter().map(|(k, v)| (k.to_string(), v.clone())).collect())
}

fn verify_ok(home: &Path) -> triade_rs::journal::Report {
    let rep = triade_rs::journal::verify_home(home).unwrap();
    assert!(rep.ok, "{:?}", rep.errors);
    rep
}

fn copy_tree(src: &Path, dst: &Path) {
    std::fs::create_dir_all(dst).unwrap();
    for e in std::fs::read_dir(src).unwrap().flatten() {
        let t = dst.join(e.file_name());
        if e.file_type().unwrap().is_dir() {
            copy_tree(&e.path(), &t);
        } else {
            std::fs::copy(e.path(), t).unwrap();
        }
    }
}

#[test]
fn a_cut_at_every_byte_leaves_a_home_that_reopens_with_the_tail_removed() {
    let home = home_dir("torn");
    let mut j = Journal::open(&home).unwrap();
    j.lock().unwrap();
    for i in 0..4 {
        j.append("t", obj(&[("i", Value::Int(i))]), "system", None).unwrap();
    }
    j.unlock();
    let path = home.join("journal").join("seg-00000001.jl");
    let good = std::fs::read(&path).unwrap();
    let last_line_start = good[..good.len() - 1].iter().rposition(|b| *b == b'\n').map(|p| p + 1).unwrap_or(0) as u64;
    for cut in (last_line_start + 1)..good.len() as u64 {
        std::fs::write(&path, &good[..cut as usize]).unwrap();
        let mut j2 = Journal::open(&home).unwrap();
        j2.lock().unwrap();
        let e = j2.append("after", Value::Obj(Vec::new()), "system", None).unwrap();
        let torn: u64 = j2.take_torn().iter().sum();
        j2.unlock();
        assert_eq!(e.get("seq").and_then(|v| v.as_int()), Some(4), "cut at {}", cut);
        assert_eq!(torn, cut - last_line_start, "cut at {}", cut);
        verify_ok(&home);
        std::fs::write(&path, &good).unwrap();
    }
    std::fs::remove_dir_all(home.parent().unwrap()).unwrap();
}

#[test]
fn a_complete_line_without_its_newline_is_still_a_torn_write() {
    // la coupure juste avant le `\n` final : la ligne est un JSON complet, elle ne fut jamais une entrée
    // the cut just before the final `\n`: the line is complete JSON, it never was an entry
    let home = home_dir("torn-edge");
    let mut j = Journal::open(&home).unwrap();
    j.lock().unwrap();
    j.append("a", Value::Obj(Vec::new()), "system", None).unwrap();
    j.unlock();
    let path = home.join("journal").join("seg-00000001.jl");
    let good = std::fs::read(&path).unwrap();
    std::fs::write(&path, &good[..good.len() - 1]).unwrap();
    let mut j2 = Journal::open(&home).unwrap();
    j2.lock().unwrap();
    assert_eq!(j2.take_torn(), vec![(good.len() - 1) as u64]);
    let e = j2.append("b", Value::Obj(Vec::new()), "system", None).unwrap();
    assert_eq!(e.get("seq").and_then(|v| v.as_int()), Some(1));
    j2.unlock();
    verify_ok(&home);
    std::fs::remove_dir_all(home.parent().unwrap()).unwrap();
}

/// L'enfant des épreuves de panne : rédacteur infini (mode `crash`) ou rédacteur de `n` entrées.
/// The failure trials' child: an endless writer (`crash` mode) or a writer of `n` entries.
#[test]
fn write_child() {
    let args: Vec<String> = std::env::args().collect();
    let Some(i) = args.iter().position(|a| a == "write_child_marker") else { return };
    let home = PathBuf::from(&args[i + 1]);
    let ready = PathBuf::from(&args[i + 2]);
    let mode = args[i + 3].clone();
    let mut j = Journal::open_with(&home, 10_000, 64 * 1024 * 1024, Fsync::Always, true, Duration::from_secs(30)).unwrap();
    j.lock().unwrap();
    std::fs::write(&ready, b"").unwrap();
    let mut i = 0i64;
    loop {
        let payload = obj(&[("i", Value::Int(i)), ("pad", Value::Str("x".repeat(300)))]);
        j.append("t", payload, "system", None).unwrap();
        i += 1;
        if mode != "crash" && i >= mode.parse::<i64>().unwrap() {
            break;
        }
    }
    j.unlock();
}

fn spawn_child(home: &Path, ready: &Path, mode: &str) -> std::process::Child {
    Command::new(std::env::current_exe().unwrap())
        .args(["--exact", "write_child", "--nocapture", "write_child_marker", home.to_str().unwrap(), ready.to_str().unwrap(), mode])
        .spawn()
        .unwrap()
}

fn wait_ready(ready: &Path) {
    for _ in 0..400 {
        if ready.exists() {
            return;
        }
        std::thread::sleep(Duration::from_millis(25));
    }
    panic!("the child never became ready");
}

#[test]
fn sigkill_mid_write_leaves_a_journal_that_verifies_and_takes_the_next_entry() {
    let home = home_dir("kill");
    let ready = home.parent().unwrap().join("ready");
    let mut child = spawn_child(&home, &ready, "crash");
    wait_ready(&ready);
    std::thread::sleep(Duration::from_millis(400));
    child.kill().unwrap();
    child.wait().unwrap();
    let rep = verify_ok(&home);
    assert!(rep.entries > 0);
    let mut j = Journal::open(&home).unwrap();
    j.lock().unwrap();
    let e = j.append("after-crash", Value::Obj(Vec::new()), "system", None).unwrap();
    j.unlock();
    assert_eq!(e.get("seq").and_then(|v| v.as_int()), Some(rep.head_seq + 1));
    verify_ok(&home);
    std::fs::remove_dir_all(home.parent().unwrap()).unwrap();
}

#[test]
fn two_concurrent_writers_interleave_consistently_under_the_flock() {
    let home = home_dir("concurrent");
    let d = home.parent().unwrap().to_path_buf();
    let mut children = Vec::new();
    for k in 0..2 {
        let ready = d.join(format!("ready-{}", k));
        children.push((spawn_child(&home, &ready, "40"), ready));
    }
    for (c, ready) in &mut children {
        wait_ready(ready);
        c.wait().unwrap();
    }
    let rep = verify_ok(&home);
    assert_eq!(rep.entries, 80);
    let seqs: Vec<i64> = Journal::open(&home).unwrap().entries().unwrap().iter().filter_map(|e| e.get("seq").and_then(|v| v.as_int())).collect();
    assert_eq!(seqs, (1..=80).collect::<Vec<_>>());
    std::fs::remove_dir_all(&d).unwrap();
}

#[test]
fn a_second_writer_waits_for_the_lock_and_times_out_by_name() {
    let home = home_dir("timeout");
    let mut a = Journal::open(&home).unwrap();
    a.lock().unwrap();
    let t0 = Instant::now();
    let mut b = Journal::open_with(&home, 10_000, 1 << 26, Fsync::Always, true, Duration::from_millis(200)).unwrap();
    let err = b.lock().unwrap_err();
    assert!(err.contains("locked by another writer"), "{}", err);
    assert!(t0.elapsed() < Duration::from_secs(5));
    a.unlock();
    std::fs::remove_dir_all(home.parent().unwrap()).unwrap();
}

#[test]
fn resume_after_seal_chains_onto_the_last_sealed_hash_never_zero() {
    let home = home_dir("seal");
    let mut j = Journal::open(&home).unwrap();
    j.lock().unwrap();
    for i in 0..3 {
        j.append("t", obj(&[("i", Value::Int(i))]), "system", None).unwrap();
    }
    let m = j.seal("manual").unwrap().unwrap();
    j.unlock();
    let sealed_hash = m.get("last_hash").and_then(|v| v.as_str()).unwrap().to_string();
    // segment actif vide déjà ouvert · the already-opened empty active segment
    let mut k = Journal::open(&home).unwrap();
    k.lock().unwrap();
    let e = k.append("t", Value::Obj(Vec::new()), "system", None).unwrap();
    assert_eq!(e.get("prev").and_then(|v| v.as_str()), Some(sealed_hash.as_str()));
    assert_eq!(e.get("seq").and_then(|v| v.as_int()), Some(4));
    let m2 = k.seal("manual").unwrap().unwrap();
    k.unlock();
    // sans segment actif (ce que laisse une restauration entièrement scellée) : encore le hachage scellé
    // without an active segment (what a fully sealed restoration leaves): still the sealed hash
    std::fs::remove_file(home.join("journal").join("seg-00000003.jl")).unwrap();
    let sealed2 = m2.get("last_hash").and_then(|v| v.as_str()).unwrap().to_string();
    let mut k = Journal::open(&home).unwrap();
    k.lock().unwrap();
    let e = k.append("t", Value::Obj(Vec::new()), "system", None).unwrap();
    k.unlock();
    assert_eq!(e.get("prev").and_then(|v| v.as_str()), Some(sealed2.as_str()));
    assert_eq!(e.get("seq").and_then(|v| v.as_int()), Some(5));
    verify_ok(&home);
    std::fs::remove_dir_all(home.parent().unwrap()).unwrap();
}

#[test]
fn the_threshold_seals_automatically_and_the_manifest_has_the_frozen_fields() {
    let home = home_dir("threshold");
    let mut j = Journal::open_with(&home, 3, 1 << 26, Fsync::Always, true, DEFAULT_LOCK_TIMEOUT).unwrap();
    j.lock().unwrap();
    for i in 0..7 {
        j.append("t", obj(&[("i", Value::Int(i))]), "system", None).unwrap();
    }
    j.unlock();
    let manifests = triade_rs::write::read_manifests(&home.join("journal")).unwrap();
    assert_eq!(manifests.len(), 2);
    let mut keys: Vec<String> = manifests[0].as_obj().unwrap().iter().map(|(k, _)| k.clone()).collect();
    keys.sort();
    let mut expected: Vec<&str> = Vec::from(["algo", "bytes", "entries", "first_hash", "first_seq", "hash", "last_hash", "last_seq", "merkle_root", "prev_manifest", "reason", "sealed_at", "seg", "sha256", "sig", "v"]);
    expected.sort();
    assert_eq!(keys, expected);
    assert_eq!(manifests[0].get("reason").and_then(|v| v.as_str()), Some("threshold"));
    assert_eq!(manifests[1].get("prev_manifest").and_then(|v| v.as_str()), manifests[0].get("hash").and_then(|v| v.as_str()));
    verify_ok(&home);
    std::fs::remove_dir_all(home.parent().unwrap()).unwrap();
}

#[test]
fn the_readers_never_panic_on_seeded_hostile_input() {
    // fuzzing déterministe : un générateur congruentiel explicite, des refus nommés
    // deterministic fuzzing: an explicit congruential generator, named refusals
    let mut state = 0x1234_5678u64;
    let mut next = move || {
        state = state.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
        (state >> 33) as u32
    };
    let alphabet: Vec<char> = "\"\\{}[],:0123456789.-+eEnultfrs/\\\u{2028}é￿\u{1D11E}\u{1}\u{7f}".chars().collect();
    let mut refused = 0usize;
    for _ in 0..20_000 {
        let len = (next() % 40) as usize;
        let mut s = String::new();
        for _ in 0..len {
            s.push(alphabet[next() as usize % alphabet.len()]);
        }
        match parse_json(&s) {
            Ok(v) => {
                let c = canonical_json(&v);
                assert_eq!(canonical_json(&parse_json(&c).unwrap()), c);
            }
            Err(e) => {
                refused += 1;
                assert!(!e.to_string().is_empty());
            }
        }
        let hash = format!("{:064x}", (next() as u64) << 32 | next() as u64);
        let mut path = Vec::new();
        for _ in 0..(next() % 6) {
            path.push(triade_rs::merkle::Step { side: if next() % 2 == 0 { triade_rs::merkle::Side::Left } else { triade_rs::merkle::Side::Right }, hash: [0xab; 32] });
        }
        let _ = triade_rs::merkle::verify_proof(&hash, &path, &format!("{:064x}", next()));
        let _ = triade_rs::merkle::leaf_hash(&s);
        let _ = triade_rs::merkle::step_from_value(&obj(&[("side", Value::Str("R".into())), ("hash", Value::Str(s.clone()))]));
    }
    assert!(refused > 0);
}

#[test]
fn export_never_carries_keys_and_restore_replays_the_tombstones() {
    use triade_rs::backup;
    let home = home_dir("export");
    let mut j = Journal::open(&home).unwrap();
    j.lock().unwrap();
    j.ensure_identity().unwrap();
    j.append("a", obj(&[("x", Value::Int(1))]), "system", None).unwrap();
    let mut st = triade_rs::sessions::SessionStore::new(&mut j).unwrap();
    st.setup_file(None).unwrap();
    let sid = st.create(Some("s-1"), Some("secret")).unwrap();
    st.append_turn(&sid, "user", "des mots à effacer", None).unwrap();
    drop(st);
    j.seal("manual").unwrap();
    j.unlock();
    let d = home.parent().unwrap().to_path_buf();
    let export = d.join("export.bin");
    backup::export_journal(&mut j, &export, None).unwrap();
    let bytes = std::fs::read(&export).unwrap();
    assert!(bytes.starts_with(backup::MAGIC));
    assert!(!bytes.windows(8).any(|w| w == b"identity.seed"));
    assert!(!bytes.windows(7).any(|w| w == b"kek.bin"));
    let header = std::str::from_utf8(&bytes[backup::MAGIC.len()..bytes[backup::MAGIC.len()..].iter().position(|b| *b == b'\n').unwrap() + backup::MAGIC.len()]).unwrap();
    assert!(header.contains("\"keys_included\": false"), "{}", header);
    let old_keys = d.join("old-keys");
    copy_tree(&home.join("keys"), &old_keys);
    let mut j2 = Journal::open(&home).unwrap();
    let mut st2 = triade_rs::sessions::SessionStore::new(&mut j2).unwrap();
    st2.destroy(&sid).unwrap();
    drop(st2);
    j2.unlock();
    let fresh = d.join("fresh");
    let mut current = Journal::open(&home).unwrap();
    let res = backup::restore_export(&export, &fresh, None, Some(&old_keys), Some(&mut current)).unwrap();
    assert!(matches!(res.get("verified"), Some(Value::Bool(true))), "{}", canonical_json(&res));
    assert!(matches!(res.get("tombstones_replayed"), Some(Value::Arr(a)) if a.len() == 1), "{}", canonical_json(&res));
    assert!(!old_keys.join("sessions").join("s-1.wrapped").exists());
    assert!(!fresh.join("keys").join("identity.seed").exists() && !fresh.join("keys").join("identity.pub").exists());
    assert!(backup::restore_export(&export, &fresh, None, None, None).is_err());
    let broken = d.join("broken.bin");
    let mut b = bytes.clone();
    let pos = b.windows(5).position(|w| w == b"\"x\":1").unwrap();
    b[pos + 4] = b'9';
    std::fs::write(&broken, &b).unwrap();
    let target = d.join("target");
    assert!(backup::restore_export(&broken, &target, None, None, None).is_err());
    assert!(!target.join("journal").exists());
    let mut r = Journal::open(&fresh).unwrap();
    r.lock().unwrap();
    let e = r.append("after-restore", Value::Obj(Vec::new()), "test", None).unwrap();
    r.unlock();
    assert_ne!(e.get("prev").and_then(|v| v.as_str()), Some("0".repeat(64).as_str()));
    // sans clé, le domicile restauré dit la même faute que la référence ; avec la clé publique attendue, il vérifie
    // keyless, the restored home names the same fault as the reference; with the expected public key, it verifies
    let keyless = triade_rs::journal::verify_home(&fresh).unwrap();
    assert!(!keyless.ok && keyless.errors.len() == 1 && keyless.errors[0].contains("no public key is known"), "{:?}", keyless.errors);
    let mut key = [0u8; 32];
    key.copy_from_slice(&std::fs::read(home.join("keys").join("identity.pub")).unwrap());
    let rep = triade_rs::journal::verify_home_with(&fresh, Some(&key)).unwrap();
    assert!(rep.ok, "{:?}", rep.errors);
    std::fs::remove_dir_all(&d).unwrap();
}

#[test]
fn a_passphrase_envelope_and_an_encrypted_export_open_alike() {
    use triade_rs::backup;
    let home = home_dir("passphrase");
    let mut j = Journal::open(&home).unwrap();
    j.lock().unwrap();
    let mut st = triade_rs::sessions::SessionStore::new(&mut j).unwrap();
    assert_eq!(st.setup_passphrase("la phrase").unwrap(), "scrypt");
    let sid = st.create(Some("s-p"), Some("titre")).unwrap();
    st.append_turn(&sid, "user", "bonjour", None).unwrap();
    drop(st);
    j.unlock();
    let text = std::fs::read_to_string(home.join("keys").join("kek.json")).unwrap();
    assert!(text.starts_with("{\"check\": \"") && text.contains("\"kdf\": \"scrypt\"") && text.ends_with("\"v\": 1}\n"), "{}", text);
    let d = home.parent().unwrap().to_path_buf();
    let enc = d.join("enc.bin");
    backup::export_journal(&mut j, &enc, Some("la phrase")).unwrap();
    let raw = std::fs::read(&enc).unwrap();
    assert!(!raw.windows(7).any(|w| w == b"bonjour"));
    assert_eq!(backup::read_export(&enc, Some("la phrase")).unwrap().entries.len(), 2);
    assert!(backup::read_export(&enc, Some("fausse")).is_err());
    assert!(backup::read_export(&enc, None).is_err());
    let mut j2 = Journal::open(&home).unwrap();
    let mut st2 = triade_rs::sessions::SessionStore::new(&mut j2).unwrap();
    assert_eq!(st2.unlock(Some("fausse"), None).unwrap_err().exit_code(), 3);
    st2.unlock(Some("la phrase"), None).unwrap();
    let turns = st2.read(&sid).unwrap();
    assert_eq!(turns[0].get("text").and_then(|v| v.as_str()), Some("bonjour"));
    drop(st2);
    std::fs::remove_dir_all(&d).unwrap();
}

use std::process::Command;
