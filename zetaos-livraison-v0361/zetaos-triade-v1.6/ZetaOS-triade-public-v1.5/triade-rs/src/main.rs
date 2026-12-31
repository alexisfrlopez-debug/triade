//! `triade-rs` — la ligne de commande du cœur Rust.
//!
//!     triade-rs verify --home DOMICILE            vérifie tout le journal (lecture seule)
//!     triade-rs proof --home DOMICILE --seq N     la preuve d'inclusion d'une entrée
//!     triade-rs verify-proof --proof FICHIER --pubkey HEX
//!     triade-rs verify-receipt --receipt FICHIER [--rekor URL]
//!                                                éprouve un reçu du registre (hors ligne seul,
//!                                                ou relu au registre avec --rekor)
//!     triade-rs anchor --home DOMICILE [--rekor URL]
//!                                                dépose le dernier manifeste signé au registre
//!                                                (le geste du porteur : graine lue, reçu écrit)
//!     triade-rs serve-mcp --home DOMICILE [--lang fr|en]
//!                                                le serveur MCP, lecture seule, sans clé
//!     triade-rs conformity --vectors DOSSIER      tient la suite gelée du format 2
//!     triade-rs bench [--rounds N]                la constante en temps, éprouvée par mesures
//!     triade-rs init|append|seal --home DOMICILE  la voie d'écriture, à l'identique de la référence
//!     triade-rs session create|turn|checkpoint|resume|destroy|list --home DOMICILE
//!     triade-rs export --home DOMICILE --out F [--encrypt]   restore --from F --to DOMICILE
//!
//! La lecture est sans clé : SAUF `anchor` (le geste du porteur : graine lue, reçu écrit) et la
//! voie d'écriture (`init`, `append`, `seal`, `session`, `export`, `restore`) — qui signe,
//! chiffre, efface et restaure comme la référence Python. La sortie standard porte le JSON ; les
//! lignes humaines passent par l'erreur standard.
//!
//! -----
//!
//! `triade-rs` — the Rust core's command line. Reading is keyless, EXCEPT `anchor` — the holder's
//! gesture, which reads the signing seed and writes the receipt — and the write path (`init`,
//! `append`, `seal`, `session`, `export`, `restore`), which signs, encrypts, erases and restores
//! as the Python reference does. Standard output carries JSON; human lines go to standard error.

use std::path::{Path, PathBuf};
use std::process::ExitCode;
use triade_rs::conformity::hex_decode32;
use triade_rs::json::{canonical_json, parse_json, Value};
use triade_rs::{bench, conformity_run, identity, journal, mcp, rekor, VERSION};

const USAGE: &str = "triade-rs <commande·command>\n  \
verify --home DIR               vérifie tout le journal · verifies the whole journal\n  \
proof --home DIR --seq N       la preuve d'inclusion d'une entrée · one entry's inclusion proof\n  \
verify-proof --proof FILE --pubkey HEX   vérifie une preuve · verifies a proof\n  \
verify-receipt --receipt FILE [--rekor URL]   éprouve un reçu du registre · proves a log receipt\n  \
anchor --home DIR [--rekor URL] [--tsa URL --tsa-root CERT] [--out FILE]   dépose le manifeste signé au registre et son empreinte chez l'autorité de temps (racine épinglée) · lays the signed manifest at the log and its imprint at the time authority (pinned root)\n  \
serve-mcp --home DIR [--lang fr|en]   le serveur MCP, lecture seule · the MCP server, read-only\n  \
conformity --vectors DIR       tient la suite gelée du format 2 · holds format 2's frozen suite\n  \
bench [--rounds N]             la constante en temps, mesurée · constant time, measured\nbench-write [--home DIR] [--rounds N]   le banc de la voie d'écriture, protocole de tools/bench-triade.py · the write path's bench, protocol of tools/bench-triade.py\n  \
identity-continuity --home DIR   le verdict de continuité d'identité, sans secret · the identity-continuity verdict, keyless\n  \
identity-verify --statement FILE [--expect-from HEX]   éprouve une déclaration de rotation, sans secret · proves a rotation statement, keyless\n  \
init|append|seal|session|export|restore --home DIR   la voie d'écriture, à l'identique de la référence · the write path, identical to the reference\n  \
--version";

struct Args {
    home: Option<PathBuf>,
    seq: Option<i64>,
    proof: Option<PathBuf>,
    pubkey: Option<String>,
    vectors: Option<PathBuf>,
    receipt: Option<PathBuf>,
    statement: Option<PathBuf>,
    expect_from: Option<String>,
    rekor: Option<String>,
    lang: Option<String>,
    rounds: Option<u32>,
    tsa: Option<String>,
    tsa_root: Vec<PathBuf>,
    out: Option<PathBuf>,
}

fn take<'a>(argv: &'a [String], i: &mut usize, flag: &str) -> Result<&'a String, String> {
    let v = argv.get(*i + 1).ok_or_else(|| format!("{} demande une valeur · {} needs a value", flag, flag))?;
    *i += 1;
    Ok(v)
}

fn parse_args(argv: &[String]) -> Result<Args, String> {
    let mut a = Args { home: None, seq: None, proof: None, pubkey: None, vectors: None, receipt: None, statement: None, expect_from: None, rekor: None, lang: None, rounds: None, tsa: None, tsa_root: Vec::new(), out: None };
    let mut i = 0;
    while i < argv.len() {
        let flag = argv[i].as_str();
        match flag {
            "--home" => a.home = Some(PathBuf::from(take(argv, &mut i, flag)?)),
            "--seq" => a.seq = Some(take(argv, &mut i, flag)?.parse().map_err(|_| "--seq demande un entier · needs an integer".to_string())?),
            "--proof" => a.proof = Some(PathBuf::from(take(argv, &mut i, flag)?)),
            "--pubkey" => a.pubkey = Some(take(argv, &mut i, flag)?.clone()),
            "--vectors" => a.vectors = Some(PathBuf::from(take(argv, &mut i, flag)?)),
            "--receipt" => a.receipt = Some(PathBuf::from(take(argv, &mut i, flag)?)),
            "--statement" => a.statement = Some(PathBuf::from(take(argv, &mut i, flag)?)),
            "--expect-from" => a.expect_from = Some(take(argv, &mut i, flag)?.clone()),
            "--tsa" => a.tsa = Some(take(argv, &mut i, flag)?.clone()),
            "--tsa-root" => a.tsa_root.push(PathBuf::from(take(argv, &mut i, flag)?)),
            "--out" => a.out = Some(PathBuf::from(take(argv, &mut i, flag)?)),
            "--rekor" => a.rekor = Some(take(argv, &mut i, flag)?.clone()),
            "--lang" => a.lang = Some(take(argv, &mut i, flag)?.clone()),
            "--rounds" => a.rounds = Some(take(argv, &mut i, flag)?.parse().map_err(|_| "--rounds demande un entier · needs an integer".to_string())?),
            other => return Err(format!("argument inconnu · unknown argument {}", other)),
        }
        i += 1;
    }
    Ok(a)
}

fn out(v: &Value) {
    println!("{}", canonical_json(v));
}

// la continuité d'identité : lecture seule, sans secret — même verdict que la référence Python ·
// identity continuity: read-only, keyless — the same verdict as the Python reference
// le banc de la voie d'écriture : le protocole publié de tools/bench-triade.py, en Rust · the write path's bench: the published protocol of tools/bench-triade.py, in Rust
fn cmd_bench_write(a: &Args) -> Result<ExitCode, String> {
    let n = a.rounds.unwrap_or(2000) as usize;
    let root = a.home.clone().unwrap_or_else(std::env::temp_dir);
    out(&triade_rs::bench_write::run(&root, n, 3)?);
    Ok(ExitCode::SUCCESS)
}

fn cmd_identity_continuity(a: &Args) -> Result<ExitCode, String> {
    let home = a.home.as_deref().ok_or("identity-continuity demande --home · identity-continuity needs --home")?;
    let v = identity::continuity(home)?;
    let unlinked = v.get("verdict").and_then(|x| x.as_str()) == Some("unlinked");
    out(&v);
    Ok(if unlinked { ExitCode::from(1) } else { ExitCode::SUCCESS })
}

fn cmd_identity_verify(a: &Args) -> Result<ExitCode, String> {
    let path = a.statement.as_deref().ok_or("identity-verify demande --statement · identity-verify needs --statement")?;
    let text = std::fs::read_to_string(path).map_err(|e| format!("{}: {}", path.display(), e))?;
    let doc = parse_json(&text).map_err(|e| format!("la déclaration n'est pas du JSON strict · the statement is not strict JSON: {}", e))?;
    let v = identity::verify_statement(&doc, a.expect_from.as_deref());
    let ok = v.get("ok") == Some(&Value::Bool(true));
    out(&v);
    Ok(if ok { ExitCode::SUCCESS } else { ExitCode::from(1) })
}

fn cmd_anchor_tsa(a: &Args, url: &str) -> Result<(), String> {
    let home = a.home.as_deref().ok_or("anchor demande --home · anchor needs --home")?;
    let m = journal::manifests_of(home)?.last().cloned().ok_or("rien de scellé — sceller avant d'ancrer · nothing sealed yet — seal before anchoring")?;
    let m_hash = m.get("hash").and_then(|v| v.as_str()).ok_or("manifeste sans hachage · manifest without a hash")?.to_string();
    if m.get("sig").is_none() {
        return Err("le manifeste n'est pas signé — un scellé non signé ne s'ancre pas · the manifest is unsigned — an unsigned seal cannot be anchored".into());
    }
    let seg = m.get("seg").and_then(|v| v.as_int()).unwrap_or(0);
    let mut roots: Vec<Vec<u8>> = Vec::new();
    for path in &a.tsa_root {
        let bytes = std::fs::read(path).map_err(|e| format!("{} : {}", path.display(), e))?;
        let der = match std::str::from_utf8(&bytes) {
            Ok(text) if text.contains("BEGIN CERTIFICATE") => triade_rs::tsp::pem_to_der(text)?,
            _ => bytes,
        };
        roots.push(der);
    }
    if roots.is_empty() {
        return Err("aucune racine épinglée : --tsa-root CERT nomme la racine de confiance de l'autorité, jamais présumée · no pinned root: --tsa-root CERT names the authority's trusted root, never presumed".into());
    }
    let (receipt, text) = triade_rs::tsp::tsa_submit(&m_hash, url, &roots, None, std::time::Duration::from_secs(30))?;
    let dir = home.join("anchors").join("tsa");
    std::fs::create_dir_all(&dir).map_err(|e| format!("{} : {}", dir.display(), e))?;
    std::fs::write(dir.join(format!("seg-{:08}.json", seg)), &text).map_err(|e| format!("{} : {}", dir.display(), e))?;
    if let Some(target) = a.out.as_deref() {
        let outside = std::fs::canonicalize(target.parent().unwrap_or(Path::new("."))).ok();
        let inside = std::fs::canonicalize(home).ok();
        if matches!((outside, inside), (Some(o), Some(i)) if o.starts_with(&i)) {
            return Err(format!("--out refusé : {} est intérieur au domicile · --out refused: {} is inside the home", target.display(), target.display()));
        }
        std::fs::write(target, &text).map_err(|e| format!("{} : {}", target.display(), e))?;
    }
    out(&receipt);
    Ok(())
}

fn cmd_verify(a: &Args) -> Result<ExitCode, String> {
    let home = a.home.as_deref().ok_or("verify demande --home · verify needs --home")?;
    // une lecture impossible est un RAPPORT, pas un silence : verify rend toujours son verdict — la voie Python
    // fait de même ; le binaire d'antan rendait la main sans JSON sur un hachage non hexadécimal
    // an impossible read is a REPORT, not a silence: verify always returns its verdict — the Python route does
    // the same; the former binary returned without JSON on a non-hexadecimal hash
    let rep = journal::verify_home(home).unwrap_or_else(|e| {
        let mut r = journal::Report::default();
        r.ok = false;
        r.errors = vec![e];
        r
    });
    eprintln!(
        "{} : {} entrées · entries, {} segments, {} scellés · sealed, tête · head {} {}",
        if rep.ok { "journal intègre · journal intact" } else { "journal altéré · journal altered" },
        rep.entries, rep.segments, rep.sealed, rep.head_seq, rep.head_hash
    );
    for e in &rep.errors {
        eprintln!("  - {}", e);
    }
    out(&rep.to_value());
    Ok(if rep.ok { ExitCode::SUCCESS } else { ExitCode::from(1) })
}

fn cmd_proof(a: &Args) -> Result<ExitCode, String> {
    let home = a.home.as_deref().ok_or("proof demande --home · proof needs --home")?;
    let seq = a.seq.ok_or("proof demande --seq · proof needs --seq")?;
    out(&journal::proof(home, seq)?);
    Ok(ExitCode::SUCCESS)
}

fn cmd_verify_proof(a: &Args) -> Result<ExitCode, String> {
    let path = a.proof.as_deref().ok_or("verify-proof demande --proof · verify-proof needs --proof")?;
    let hex_text = a.pubkey.as_deref().ok_or("verify-proof demande --pubkey · verify-proof needs --pubkey")?;
    let pk = hex_decode32(hex_text)?;
    let text = std::fs::read_to_string(path).map_err(|e| format!("{}: {}", path.display(), e))?;
    let p = parse_json(&text).map_err(|e| format!("la preuve n'est pas du JSON strict · proof is not strict JSON: {}", e))?;
    let errors = journal::verify_proof(&p, &pk);
    out(&Value::Obj(vec![
        ("ok".into(), Value::Bool(errors.is_empty())),
        ("errors".into(), Value::Arr(errors.iter().map(|e| Value::Str(e.clone())).collect())),
        ("expected_pubkey".into(), Value::Str(hex_text.to_string())),
    ]));
    Ok(if errors.is_empty() { ExitCode::SUCCESS } else { ExitCode::from(1) })
}

fn cmd_verify_receipt(a: &Args) -> Result<ExitCode, String> {
    let path = a.receipt.as_deref().ok_or("verify-receipt demande --receipt · verify-receipt needs --receipt")?;
    let text = std::fs::read_to_string(path).map_err(|e| format!("{}: {}", path.display(), e))?;
    let receipt = parse_json(&text).map_err(|e| format!("le reçu n'est pas du JSON strict · the receipt is not strict JSON: {}", e))?;
    let mh = receipt.get("manifest_hash").and_then(|v| v.as_str()).unwrap_or_default().to_string();
    // la clé épinglée vit au domicile du reçu (anchors/rekor/… → anchors/rekor.pem) · the pinned
    // key lives at the receipt's home (anchors/rekor/… → anchors/rekor.pem)
    let pin = path.parent().and_then(|p| p.parent()).map(|p| p.join("rekor.pem"));
    let pem = pin.as_deref().and_then(rekor::pinned_key);
    let res = match &a.rekor {
        Some(url) => {
            let url = if url.is_empty() { rekor::DEFAULT_REKOR.to_string() } else { url.clone() };
            rekor::rekor_verify(&receipt, &mh, &url, pem.as_deref())?
        }
        None => {
            eprintln!("épreuve hors ligne : les preuves que le reçu porte lui-même ; rien n'est relu au registre · offline proof: the proofs the receipt carries itself; nothing is re-read at the log");
            rekor::offline_verify(&receipt, &mh, pem.as_deref())?
        }
    };
    let ok = res.get("ok").and_then(|v| match v { Value::Bool(b) => Some(*b), _ => None }).unwrap_or(false);
    out(&res);
    Ok(if ok { ExitCode::SUCCESS } else { ExitCode::from(1) })
}

fn cmd_anchor(a: &Args) -> Result<ExitCode, String> {
    // le second tiers : l'empreinte du hachage de manifeste chez l'autorité de temps, racine ÉPINGLÉE, jamais présumée ·
    // the second tier: the manifest hash's imprint at the time authority, root PINNED, never presumed
    if let Some(url) = a.tsa.as_deref() {
        cmd_anchor_tsa(a, url)?;
        if a.rekor.is_none() {
            return Ok(ExitCode::SUCCESS);
        }
    }
    let home = a.home.as_deref().ok_or("anchor demande --home · anchor needs --home")?;
    let url = a.rekor.clone().unwrap_or_else(|| rekor::DEFAULT_REKOR.to_string());
    if !rekor::log_url_ok(&url) {
        return Err("rekor : une URL https:// (http:// en boucle locale seulement, pour un registre local) · rekor: an https:// URL (http:// on loopback only, for a local log)".into());
    }
    // le dernier manifeste signé part au registre : un hachage, une signature — aucun contenu
    // the last signed manifest goes to the log: a hash, a signature — no content
    let jdir = home.join("journal");
    let manifests = journal::manifests_of(home)?;
    let m = manifests.last().ok_or("rien de scellé — sceller avant d'ancrer au registre · nothing sealed yet — seal before anchoring at a log")?;
    let m_hash = m.get("hash").and_then(|v| v.as_str()).ok_or("manifeste sans hachage · manifest without a hash")?.to_string();
    if m.get("sig").is_none() {
        return Err("le manifeste n'est pas signé — un scellé non signé ne s'ancre pas · the manifest is unsigned — an unsigned seal cannot be anchored".into());
    }
    let seg = m.get("seg").and_then(|v| v.as_int()).unwrap_or(0);
    let pub_hex = journal::read_public_key(home)?.map(hex::encode).ok_or("domicile sans clé publique · home without a public key")?;
    // la graine se lit ici — le geste du porteur, le seul qui l'ouvre · the seed is read here — the holder's gesture, the only one that opens it
    let seed_path = home.join("keys").join("identity.seed");
    let seed_bytes = std::fs::read(&seed_path).map_err(|e| format!("{} : {}", seed_path.display(), e))?;
    if seed_bytes.len() != 32 {
        return Err(format!("identity.seed ne fait pas 32 octets · identity.seed is not 32 bytes"));
    }
    let mut seed = [0u8; 32];
    seed.copy_from_slice(&seed_bytes);
    let mut receipt = rekor::rekor_submit(&m_hash, &pub_hex, &seed, &url)?;
    // la clé du registre s'épingle au premier usage · the log's key is pinned at first use
    let pin = home.join("anchors").join("rekor.pem");
    let pem = match rekor::pinned_key(&pin) {
        Some(p) => p,
        None => rekor::rekor_public_key(&url)?,
    };
    if let Some(dir) = pin.parent() {
        std::fs::create_dir_all(dir).map_err(|e| format!("{} : {}", dir.display(), e))?;
        std::fs::write(&pin, format!("{}\n", pem.trim())).map_err(|e| format!("{} : {}", pin.display(), e))?;
    }
    if let Value::Obj(pairs) = &mut receipt {
        pairs.push(("manifest_hash".into(), Value::Str(m_hash)));
        pairs.push(("seg".into(), Value::Int(seg)));
    }
    let rdir = jdir.parent().unwrap_or(home).join("anchors").join("rekor");
    std::fs::create_dir_all(&rdir).map_err(|e| format!("{} : {}", rdir.display(), e))?;
    let rpath = rdir.join(format!("seg-{:08}.json", seg));
    std::fs::write(&rpath, format!("{}\n", mcp::pretty_json(&receipt))).map_err(|e| format!("{} : {}", rpath.display(), e))?;
    eprintln!("reçu posé · receipt laid : {} (indice au registre · log index {})", rpath.display(), receipt.get("logIndex").and_then(|v| v.as_int()).unwrap_or(0));
    out(&receipt);
    Ok(ExitCode::SUCCESS)
}

fn cmd_conformity(a: &Args) -> Result<ExitCode, String> {
    let dir: &Path = a.vectors.as_deref().ok_or("conformity demande --vectors · conformity needs --vectors")?;
    let verdict = conformity_run(dir)?;
    out(&verdict.to_value());
    Ok(if verdict.ok { ExitCode::SUCCESS } else { ExitCode::from(1) })
}

fn cmd_bench(a: &Args) -> Result<ExitCode, String> {
    let rounds = a.rounds.unwrap_or(2000).clamp(16, 1_000_000);
    let v = bench::bench(rounds);
    eprintln!("la constante en temps, éprouvée par mesures : {} tours, bornes au rapport {:.1} — les chiffres se lisent, une preuve ça ne se mesure pas · constant time, proven by measurements: {} rounds, ratio bound {:.1} — the figures are read, a proof this is not", rounds, bench::BOUND, rounds, bench::BOUND);
    out(&v);
    Ok(ExitCode::SUCCESS)
}

fn main() -> ExitCode {
    let argv: Vec<String> = std::env::args().skip(1).collect();
    if argv.iter().any(|a| a == "--version") {
        println!("triade-rs {} (TRIADE format 2)", VERSION);
        return ExitCode::SUCCESS;
    }
    let Some(cmd) = argv.first().cloned() else {
        eprintln!("{}", USAGE);
        return ExitCode::from(2);
    };
    // la voie d'écriture lit ses propres drapeaux (`--type`, `--json`, `--sid`…), portés de la
    // référence Python · the write path reads its own flags (`--type`, `--json`, `--sid`…), ported from the Python reference
    if matches!(cmd.as_str(), "init" | "append" | "seal" | "session" | "export" | "restore") {
        return match triade_rs::write::run_command(&cmd, &argv[1..]) {
            Ok(code) => code,
            Err(msg) => {
                eprintln!("triade-rs: {}", msg);
                ExitCode::from(1)
            }
        };
    }
    let args = match parse_args(&argv[1..]) {
        Ok(a) => a,
        Err(e) => {
            eprintln!("triade-rs: {}\n{}", e, USAGE);
            return ExitCode::from(2);
        }
    };
    let run = match cmd.as_str() {
        "verify" => cmd_verify(&args),
        "proof" => cmd_proof(&args),
        "verify-proof" => cmd_verify_proof(&args),
        "verify-receipt" => cmd_verify_receipt(&args),
        "anchor" => cmd_anchor(&args),
        "serve-mcp" => {
            let home = args.home.as_deref().unwrap_or_else(|| Path::new(""));
            let lang = args.lang.as_deref().unwrap_or("en");
            return match mcp::serve(home, lang) {
                0 => ExitCode::SUCCESS,
                c => ExitCode::from((c & 0xff) as u8),
            };
        }
        "conformity" => cmd_conformity(&args),
        "bench" => cmd_bench(&args),
        "bench-write" => cmd_bench_write(&args),
        "identity-continuity" => cmd_identity_continuity(&args),
        "identity-verify" => cmd_identity_verify(&args),
        _ => {
            eprintln!("triade-rs: commande inconnue · unknown command {}\n{}", cmd, USAGE);
            return ExitCode::from(2);
        }
    };
    match run {
        Ok(code) => code,
        Err(msg) => {
            eprintln!("triade-rs: {}", msg);
            ExitCode::from(1)
        }
    }
}
