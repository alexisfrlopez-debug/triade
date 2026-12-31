//! Le banc de la voie d'écriture — le protocole publié de `tools/bench-triade.py`, à l'identique ·
//! the write path's bench — the published protocol of `tools/bench-triade.py`, identically
//!
//! FR — Un domicile neuf par passe ; N entrées d'un geste système type (environ 200 octets) écrites avec `fsync` à chaque
//! écriture (le mode par défaut), puis sans ; trois passes, la médiane retenue ; la vérification intégrale du journal, trois
//! passes, la médiane ; deux cents tours de session chiffrés de 2 Kio. La fiche d'environnement accompagne le résultat.
//! EN — A fresh home per pass; N entries of a typical system gesture (about 200 bytes) written with `fsync` on every write (the
//! default mode), then without; three passes, the median kept; the journal's full verification, three passes, the median; two
//! hundred encrypted session turns of 2 KiB. The environment sheet accompanies the result.

use crate::json::Value;
use crate::sessions::SessionStore;
use crate::write::{self, Fsync, Journal};
use std::path::{Path, PathBuf};
use std::time::{Duration, Instant};

fn payload(i: i64) -> Value {
    Value::Obj(vec![
        ("app".into(), Value::Str("zeta-browser".into())),
        ("gesture".into(), Value::Str("window.focus".into())),
        ("h".into(), Value::Int(720)),
        ("i".into(), Value::Int(i)),
        ("note".into(), Value::Str("x".repeat(120))),
        ("tab".into(), Value::Str("identity-7".into())),
        ("title_hash".into(), Value::Str("0".repeat(16))),
        ("w".into(), Value::Int(1280)),
        ("x".into(), Value::Int(1024)),
        ("y".into(), Value::Int(768)),
    ])
}

fn fresh(root: &Path, tag: &str) -> Result<PathBuf, String> {
    let nanos = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_nanos()).unwrap_or(0);
    let h = root.join(format!("triade-rs-bench-{}-{}", tag, nanos));
    std::fs::create_dir_all(&h).map_err(|e| format!("{} : {}", h.display(), e))?;
    Ok(h)
}

fn median(mut v: Vec<f64>) -> f64 {
    v.sort_by(|a, b| a.partial_cmp(b).unwrap_or(std::cmp::Ordering::Equal));
    v[v.len() / 2]
}

fn fs_of(path: &Path) -> String {
    let target = std::fs::canonicalize(path).unwrap_or_else(|_| path.to_path_buf());
    let mut best = (0usize, "unknown".to_string());
    if let Ok(text) = std::fs::read_to_string("/proc/mounts") {
        for line in text.lines() {
            let f: Vec<&str> = line.split_whitespace().collect();
            if f.len() >= 3 && target.starts_with(&PathBuf::from(f[1])) && f[1].len() >= best.0 {
                best = (f[1].len(), f[2].to_string());
            }
        }
    }
    best.1
}

/// La mesure · the measurement. `n` entrées par passe · entries per pass ; `passes` passes ; `root` le disque mesuré · the disk measured.
pub fn run(root: &Path, n: usize, passes: usize) -> Result<Value, String> {
    std::fs::create_dir_all(root).map_err(|e| format!("{} : {}", root.display(), e))?;
    let open = |h: &Path, fsync: Fsync| Journal::open_with(h, 10_000, 64 * 1024 * 1024, fsync, true, Duration::from_secs(10));
    let mut write_rates = (Vec::new(), Vec::new());
    for p in 0..passes {
        for (slot, mode) in [(0usize, Fsync::Always), (1usize, Fsync::Never)] {
            let h = fresh(root, &format!("w{}-{}", p, slot))?;
            let mut j = open(&h, mode)?;
            j.ensure_identity()?;
            j.lock()?;
            let t0 = Instant::now();
            for i in 0..n as i64 {
                j.append("system.gesture", payload(i), "system", None)?;
            }
            drop(j);
            if slot == 0 {
                write_rates.0.push(n as f64 / t0.elapsed().as_secs_f64());
            } else {
                write_rates.1.push(n as f64 / t0.elapsed().as_secs_f64());
            }
        }
    }
    let jh = fresh(root, "verify")?;
    {
        let mut j = open(&jh, Fsync::Always)?;
        j.ensure_identity()?;
        j.lock()?;
        for i in 0..n as i64 {
            j.append("system.gesture", payload(i), "system", None)?;
        }
    }
    let seg = jh.join("journal").join("seg-00000001.jl");
    let size = std::fs::metadata(&seg).map_err(|e| format!("{} : {}", seg.display(), e))?.len();
    let mut verify_rates = Vec::new();
    let mut j = open(&jh, Fsync::Always)?;
    for _ in 0..passes {
        let t0 = Instant::now();
        let report = j.verify()?;
        if !report.ok {
            return Err(format!("le journal du banc ne se vérifie pas · the bench's journal does not verify: {:?}", report.errors));
        }
        verify_rates.push(n as f64 / t0.elapsed().as_secs_f64());
    }
    let th = fresh(root, "turns")?;
    let mut j = open(&th, Fsync::Always)?;
    j.ensure_identity()?;
    j.lock()?;
    let mut st = SessionStore::new(&mut j)?;
    st.setup_file(None).map_err(|e| e.message().to_string())?;
    st.unlock(None, None).map_err(|e| e.message().to_string())?;
    let sid = st.create(Some("bench"), Some("bench")).map_err(|e| e.message().to_string())?;
    let text = "é".repeat(1024);
    let turns = 200usize;
    let mut turn_rates = Vec::new();
    for _ in 0..passes {
        let t0 = Instant::now();
        for _ in 0..turns {
            st.append_turn(&sid, "user", &text, None).map_err(|e| e.message().to_string())?;
        }
        turn_rates.push(turns as f64 / t0.elapsed().as_secs_f64());
    }
    drop(st);
    drop(j);
    let _ = write::abspath(root);
    let per_entry = size as f64 / n as f64;
    let num = |x: f64| Value::Str(format!("{}", (x * 10.0).round() / 10.0));
    Ok(Value::Obj(vec![
        ("implementation".into(), Value::Str("triade-rs".into())),
        ("protocol".into(), Value::Obj(vec![
            ("entries_per_pass".into(), Value::Int(n as i64)),
            ("passes".into(), Value::Int(passes as i64)),
            ("statistic".into(), Value::Str("median".into())),
            ("fsync".into(), Value::Str("always (default) / never".into())),
            ("payload_bytes_approx".into(), Value::Int(200)),
            ("turn_bytes".into(), Value::Int(2048)),
            ("turns".into(), Value::Int(turns as i64)),
        ])),
        ("environment".into(), Value::Obj(vec![
            ("disk_filesystem".into(), Value::Str(fs_of(root))),
            ("triade_rs".into(), Value::Str(crate::VERSION.into())),
        ])),
        ("entries_per_second_fsync".into(), num(median(write_rates.0))),
        ("entries_per_second_nofsync".into(), num(median(write_rates.1))),
        ("verify_entries_per_second".into(), num(median(verify_rates))),
        ("bytes_per_entry".into(), num(per_entry)),
        ("encrypted_turns_per_second_2kib".into(), num(median(turn_rates))),
    ]))
}
