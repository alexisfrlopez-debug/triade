//! La voie d'écriture du cœur Rust — `init`, `append`, `seal` — portée à l'identique de la
//! référence Python (`triade/triade/journal.py`), pour que chaque implantation vérifie les
//! journaux de l'autre d'un verdict identique.
//!
//! Ce que l'écriture fait, comme la référence : un `flock` exclusif sur `journal/.lock` autour de
//! chaque geste ; le marqueur de format `TRIADE-2\n` ; la graine d'identité (32 octets aléatoires,
//! 0600) et sa clé publique ; une ligne entière en un seul `write` puis `fsync` (`always` par
//! défaut, `segment`, `never`) ; une queue coupée ramenée à la dernière entrée complète, le nombre
//! d'octets rejetés dit ; `seq` strictement croissant depuis 1 sans trou ; l'horodatage RFC 3339
//! UTC à la microseconde ; le manifeste chaîné et signé (Pure Ed25519 sur les 32 octets de son
//! hachage), le segment scellé en 0444, `manifests.jl` une ligne par manifeste.
//!
//! Après un scellement, l'entrée suivante enchaîne sur le dernier hachage **scellé** — jamais sur
//! zéro, dans tous les cas : segment actif vide déjà ouvert, ou aucun segment actif (le domicile
//! que laisse une restauration entièrement scellée). Ici la voie Rust corrige ce que la référence
//! laisse faire (un segment neuf ouvert sans segment actif enchaîne là-bas sur zéro : défaut nommé
//! au rapport de chantier) ; elle écrit ce que la référence vérifie.
//!
//! -----
//!
//! The Rust core's write path — `init`, `append`, `seal` — ported identically from the Python
//! reference (`triade/triade/journal.py`), so each implementation verifies the other's journals
//! with an identical verdict.
//!
//! What the write does, as the reference: an exclusive `flock` on `journal/.lock` around every
//! gesture; the format marker `TRIADE-2\n`; the identity seed (32 random bytes, 0600) and its
//! public key; a whole line in one `write` then `fsync` (`always` by default, `segment`, `never`);
//! a torn tail brought back to the last complete entry, the rejected byte count told; `seq`
//! strictly increasing from 1 without a gap; an RFC 3339 UTC timestamp to the microsecond; the
//! chained, signed manifest (Pure Ed25519 over the 32 bytes of its hash), the sealed segment in
//! 0444, `manifests.jl` one line per manifest.
//!
//! After a seal, the next entry chains onto the last **sealed** hash — never onto zero, in every
//! case: an already-opened empty active segment, or no active segment at all (what a fully sealed
//! restoration leaves). Here the Rust route corrects what the reference lets through (a fresh
//! segment opened without an active one chains there onto zero: a defect named in the work
//! report); it writes what the reference verifies.

use crate::json::{canonical_json, parse_json, Value};
use crate::merkle;
use crate::primitives::{ed25519_publickey, ed25519_sign, sha256};
use fs2::FileExt;
use std::fs::{File, OpenOptions};
use std::io::{ErrorKind, Read, Seek, Write};
use std::path::{Component, Path, PathBuf};
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

#[cfg(unix)]
use std::os::unix::fs::{OpenOptionsExt, PermissionsExt};

/// La genèse : soixante-quatre zéros · genesis: sixty-four zeros.
pub const ZERO: &str = crate::journal::ZERO;
/// La version du format écrit · the format version written.
pub const FORMAT_VERSION: i64 = 2;
/// Le marqueur du format 2 · format 2's marker.
pub const FORMAT_MARKER: &str = "TRIADE-2\n";
/// La charge utile maximale d'une entrée · an entry's maximal payload.
pub const MAX_PAYLOAD_BYTES: usize = 4 * 1024 * 1024;
/// La longueur maximale d'un type ou d'un canal, en caractères · the maximal length of a type or a stream, in characters.
pub const MAX_NAME_CHARS: usize = 128;
/// Scellement automatique : entrées par segment · automatic sealing: entries per segment.
pub const DEFAULT_MAX_ENTRIES: usize = 10_000;
/// Scellement automatique : octets par segment · automatic sealing: bytes per segment.
pub const DEFAULT_MAX_BYTES: u64 = 64 * 1024 * 1024;
/// Le délai d'attente du verrou d'écriture · the write lock's waiting delay.
pub const DEFAULT_LOCK_TIMEOUT: Duration = Duration::from_secs(10);

// ------------------------------------------------------------------------------------ utilitaires · helpers

/// Le chemin absolu, comme `os.path.abspath` (relatif au répertoire courant, `..` résolus à la lettre).
/// The absolute path, like `os.path.abspath` (relative to the current directory, `..` resolved lexically).
pub fn abspath(path: &Path) -> PathBuf {
    let mut full = if path.is_absolute() { path.to_path_buf() } else { std::env::current_dir().map(|c| c.join(path)).unwrap_or_else(|_| path.to_path_buf()) };
    let mut out = PathBuf::new();
    for c in full.components() {
        match c {
            Component::CurDir => {}
            Component::ParentDir => {
                if !out.pop() {
                    out.push("..");
                }
            }
            other => out.push(other.as_os_str()),
        }
    }
    full = out;
    if full.as_os_str().is_empty() {
        full.push(".");
    }
    full
}

/// Des octets aléatoires du système (`getrandom`) — jamais un générateur maison.
/// Random bytes from the system (`getrandom`) — never a home-made generator.
pub fn random_bytes(n: usize) -> Result<Vec<u8>, String> {
    let mut buf = vec![0u8; n];
    getrandom::getrandom(&mut buf).map_err(|e| format!("le système ne donne pas d'aléa · the system gives no randomness: {}", e))?;
    Ok(buf)
}

/// Le calendrier civil d'un nombre de jours depuis l'époque UNIX (algorithme de Howard Hinnant).
/// The civil calendar of a count of days since the UNIX epoch (Howard Hinnant's algorithm).
fn civil_from_days(z: i64) -> (i64, u32, u32) {
    let z = z + 719_468;
    let era = if z >= 0 { z } else { z - 146_096 } / 146_097;
    let doe = (z - era * 146_097) as u64;
    let yoe = (doe - doe / 1460 + doe / 36524 - doe / 146_096) / 365;
    let y = yoe as i64 + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = (doy - (153 * mp + 2) / 5 + 1) as u32;
    let m = if mp < 10 { mp + 3 } else { mp - 9 } as u32;
    (if m <= 2 { y + 1 } else { y }, m, d)
}

/// L'instant présent, RFC 3339 UTC à la microseconde, comme `strftime("%Y-%m-%dT%H:%M:%S.%f") + "Z"`.
/// The present instant, RFC 3339 UTC to the microsecond, like `strftime("%Y-%m-%dT%H:%M:%S.%f") + "Z"`.
pub fn now() -> String {
    let d = SystemTime::now().duration_since(UNIX_EPOCH).unwrap_or_default();
    format_rfc3339(d.as_secs() as i64, d.subsec_micros())
}

fn format_rfc3339(secs: i64, micros: u32) -> String {
    let days = secs.div_euclid(86_400);
    let rem = secs.rem_euclid(86_400);
    let (y, m, d) = civil_from_days(days);
    format!("{:04}-{:02}-{:02}T{:02}:{:02}:{:02}.{:06}Z", y, m, d, rem / 3600, (rem % 3600) / 60, rem % 60, micros)
}

/// Écrase un tampon en mémoire (meilleur effort) · scrubs a buffer in memory (best effort).
pub fn scrub(buf: &mut [u8]) {
    for b in buf.iter_mut() {
        unsafe { std::ptr::write_volatile(b, 0) };
    }
}

#[cfg(unix)]
fn with_mode(opts: &mut OpenOptions, mode: u32) -> &mut OpenOptions {
    opts.mode(mode)
}

#[cfg(not(unix))]
fn with_mode(opts: &mut OpenOptions, _mode: u32) -> &mut OpenOptions {
    opts
}

/// Un dossier en 0700, créé s'il manque · a 0700 directory, created when missing.
fn dir_0700(path: &Path) -> Result<(), String> {
    if path.is_dir() {
        return Ok(());
    }
    let mut b = std::fs::DirBuilder::new();
    b.recursive(true);
    #[cfg(unix)]
    {
        use std::os::unix::fs::DirBuilderExt;
        b.mode(0o700);
    }
    b.create(path).map_err(|e| format!("{} : {}", path.display(), e))?;
    #[cfg(unix)]
    {
        std::fs::set_permissions(path, PermissionsExt::from_mode(0o700)).map_err(|e| format!("{} : {}", path.display(), e))?;
    }
    Ok(())
}

/// Synchronise un dossier (meilleur effort) · syncs a directory (best effort).
pub fn fsync_dir(path: &Path) {
    if let Ok(fd) = File::open(path) {
        let _ = fd.sync_all();
    }
}

#[cfg(unix)]
fn chmod(path: &Path, mode: u32) -> Result<(), String> {
    std::fs::set_permissions(path, PermissionsExt::from_mode(mode)).map_err(|e| format!("{} : {}", path.display(), e))
}

#[cfg(not(unix))]
fn chmod(_path: &Path, _mode: u32) -> Result<(), String> {
    Ok(())
}

/// Lit au plus `n` octets — comme `fh.read(n)` · reads at most `n` bytes — like `fh.read(n)`.
fn read_up_to(path: &Path, n: usize) -> Result<Vec<u8>, String> {
    let mut f = File::open(path).map_err(|e| format!("{} : {}", path.display(), e))?;
    let mut buf = vec![0u8; n];
    let mut filled = 0;
    while filled < n {
        let k = f.read(&mut buf[filled..]).map_err(|e| format!("{} : {}", path.display(), e))?;
        if k == 0 {
            break;
        }
        filled += k;
    }
    buf.truncate(filled);
    Ok(buf)
}

/// La sérialisation JSON de Python (`json.dumps(obj, sort_keys=True)` : clés triées, séparateurs
/// `", "` et `": "`, non-ASCII en `\uXXXX`) — la forme des en-têtes que la référence relit.
/// Python's JSON serialisation (`json.dumps(obj, sort_keys=True)`): sorted keys, `", "` and `": "`
/// separators, non-ASCII as `\uXXXX` — the form of the headers the reference re-reads.
pub fn python_json_sorted(v: &Value) -> String {
    fn esc(s: &str, out: &mut String) {
        out.push('"');
        for c in s.chars() {
            match c {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                '\u{0008}' => out.push_str("\\b"),
                '\u{000C}' => out.push_str("\\f"),
                c if (c as u32) < 0x20 || (c as u32) > 0x7e => {
                    let mut units = [0u16; 2];
                    for u in c.encode_utf16(&mut units) {
                        out.push_str(&format!("\\u{:04x}", u));
                    }
                }
                c => out.push(c),
            }
        }
        out.push('"');
    }
    fn walk(v: &Value, out: &mut String) {
        match v {
            Value::Null => out.push_str("null"),
            Value::Bool(true) => out.push_str("true"),
            Value::Bool(false) => out.push_str("false"),
            Value::Int(n) => out.push_str(&n.to_string()),
            Value::Str(s) => esc(s, out),
            Value::Arr(items) => {
                out.push('[');
                for (i, item) in items.iter().enumerate() {
                    if i > 0 {
                        out.push_str(", ");
                    }
                    walk(item, out);
                }
                out.push(']');
            }
            Value::Obj(pairs) => {
                let mut keys: Vec<&(String, Value)> = pairs.iter().collect();
                keys.sort_by(|a, b| a.0.cmp(&b.0));
                out.push('{');
                for (i, (k, val)) in keys.iter().enumerate() {
                    if i > 0 {
                        out.push_str(", ");
                    }
                    esc(k, out);
                    out.push_str(": ");
                    walk(val, out);
                }
                out.push('}');
            }
        }
    }
    let mut out = String::new();
    walk(v, &mut out);
    out
}

// ------------------------------------------------------------------------------------ le mode fsync · the fsync mode

/// Quand la ligne écrite atteint le disque · when the written line reaches the disk.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Fsync {
    /// À chaque entrée (par défaut) · at every entry (the default).
    Always,
    /// Au scellement du segment · at the segment's sealing.
    Segment,
    /// Jamais (journaux à faible enjeu) · never (low-stakes journals).
    Never,
}

impl Fsync {
    /// Lit le mode d'un argument · reads the mode from an argument.
    pub fn parse(s: &str) -> Result<Fsync, String> {
        match s {
            "always" => Ok(Fsync::Always),
            "segment" => Ok(Fsync::Segment),
            "never" => Ok(Fsync::Never),
            _ => Err("fsync must be 'always', 'segment' or 'never' · fsync vaut 'always', 'segment' ou 'never'".to_string()),
        }
    }
}

// ------------------------------------------------------------------------------------ la lecture · the reading

/// Les numéros des segments présents · the numbers of the segments present.
pub fn segment_numbers(jdir: &Path) -> Result<Vec<i64>, String> {
    let mut nums = Vec::new();
    for entry in std::fs::read_dir(jdir).map_err(|e| format!("{} : {}", jdir.display(), e))? {
        let name = entry.map_err(|e| e.to_string())?.file_name();
        let Some(name) = name.to_str() else { continue };
        if name.starts_with("seg-") && name.ends_with(".jl") {
            if let Some(n) = name.get(4..12).and_then(|d| d.parse::<i64>().ok()) {
                nums.push(n);
            }
        }
    }
    nums.sort_unstable();
    Ok(nums)
}

/// Le chemin du segment `num` · the path of segment `num`.
pub fn segment_path(jdir: &Path, num: i64) -> PathBuf {
    jdir.join(format!("seg-{:08}.jl", num))
}

/// Les lignes complètes (terminées par `\n`) d'un fichier JSON-lignes · a JSON-lines file's complete lines (ended by `\n`).
pub fn complete_lines(data: &[u8]) -> Vec<&[u8]> {
    let mut lines = Vec::new();
    let mut start = 0;
    for (i, b) in data.iter().enumerate() {
        if *b == b'\n' {
            if i > start {
                lines.push(&data[start..i]);
            }
            start = i + 1;
        }
    }
    lines
}

/// Les manifestes de `manifests.jl`, dans l'ordre de leur chaîne — une dernière ligne sans sa fin
/// de ligne est une écriture coupée : le lecteur s'arrête avant elle.
/// The manifests of `manifests.jl`, in chain order — a last line without its newline is a torn
/// write: the reader stops before it.
pub fn read_manifests(jdir: &Path) -> Result<Vec<Value>, String> {
    let path = jdir.join("manifests.jl");
    let data = match std::fs::read(&path) {
        Ok(d) => d,
        Err(e) if e.kind() == ErrorKind::NotFound => return Ok(Vec::new()),
        Err(e) => return Err(format!("{} : {}", path.display(), e)),
    };
    let mut out = Vec::new();
    let mut pos = 0;
    for raw in complete_lines(&data) {
        let text = std::str::from_utf8(raw).map_err(|_| "manifests.jl : ligne mal formée (pas de l'UTF-8) · manifests.jl: malformed line (not UTF-8)".to_string())?;
        let v = parse_json(text).map_err(|e| format!("manifests.jl : ligne mal formée ({}) · manifests.jl: malformed line ({})", e, e))?;
        let _ = pos;
        pos += 1;
        if v.get("v").and_then(|x| x.as_int()) != Some(FORMAT_VERSION) {
            return Err(format!(
                "manifeste du segment {} : format {} déclaré, cette lecture tient le format {} · manifest of segment {} declares format {}, this release reads format {}",
                v.get("seg").and_then(|x| x.as_int()).unwrap_or(0),
                v.get("v").and_then(|x| x.as_int()).unwrap_or(0),
                FORMAT_VERSION,
                v.get("seg").and_then(|x| x.as_int()).unwrap_or(0),
                v.get("v").and_then(|x| x.as_int()).unwrap_or(0),
                FORMAT_VERSION
            ));
        }
        out.push(v);
    }
    Ok(out)
}

const ENTRY_KEYS: [&str; 7] = ["seq", "ts", "type", "stream", "prev", "hash", "payload"];

/// Les entrées d'un segment, validées à la porte comme la référence (`_read_entries`) : un objet
/// par ligne, les sept clés, `seq` entier positif, les champs de leur type.
/// A segment's entries, validated at the gate as the reference does (`_read_entries`): an object
/// per line, the seven keys, `seq` a positive integer, the fields of their type.
pub fn read_entries(path: &Path) -> Result<Vec<Value>, String> {
    let seg = path.file_name().and_then(|n| n.to_str()).unwrap_or("?");
    let data = std::fs::read(path).map_err(|e| format!("{} : {}", path.display(), e))?;
    let mut out = Vec::new();
    for raw in data.split(|b| *b == b'\n') {
        if raw.is_empty() {
            continue;
        }
        let text = std::str::from_utf8(raw).map_err(|_| format!("{} : ligne mal formée (pas de l'UTF-8) · {}: malformed line (not UTF-8)", seg, seg))?;
        let obj = parse_json(text).map_err(|e| format!("{} : ligne mal formée ({}) · {}: malformed line ({})", seg, e, seg, e))?;
        let Value::Obj(_) = obj else {
            return Err(format!("{} : la ligne n'est pas un objet JSON · {}: line is not a JSON object", seg, seg));
        };
        for key in ENTRY_KEYS {
            if obj.get(key).is_none() {
                return Err(format!("{} : entrée sans '{}' · {}: entry missing '{}'", seg, key, seg, key));
            }
        }
        match obj.get("seq") {
            Some(Value::Int(n)) if *n >= 1 => {}
            _ => return Err(format!("{} : « seq » n'est pas un entier positif · {}: 'seq' is not a positive integer", seg, seg)),
        }
        if !["ts", "type", "stream", "prev", "hash"].iter().all(|k| matches!(obj.get(k), Some(Value::Str(_)))) || !matches!(obj.get("payload"), Some(Value::Obj(_))) {
            return Err(format!("{} : champs d'entrée d'un autre type que celui du format · {}: entry fields of wrong types", seg, seg));
        }
        out.push(obj);
    }
    Ok(out)
}

/// Toutes les entrées du journal, dans l'ordre de la chaîne · all the journal's entries, in chain order.
pub fn iter_entries(jdir: &Path) -> Result<Vec<Value>, String> {
    let mut out = Vec::new();
    for seg in segment_numbers(jdir)? {
        out.extend(read_entries(&segment_path(jdir, seg))?);
    }
    Ok(out)
}

/// Une queue coupée : la dernière ligne sans sa fin de ligne est une écriture interrompue — elle
/// n'a jamais été une entrée. Le fichier est ramené à la dernière entrée complète ; le nombre
/// d'octets rejetés est rendu.
/// A torn tail: a last line without its newline is an interrupted write — it never was an entry.
/// The file is brought back to the last complete entry; the rejected byte count is returned.
pub fn recover_torn_tail(path: &Path) -> Result<u64, String> {
    let size = std::fs::metadata(path).map_err(|e| format!("{} : {}", path.display(), e))?.len();
    if size == 0 {
        return Ok(0);
    }
    let mut f = File::open(path).map_err(|e| format!("{} : {}", path.display(), e))?;
    let mut last = [0u8; 1];
    let _ = f.seek(std::io::SeekFrom::End(-1));
    f.read_exact(&mut last).map_err(|e| format!("{} : {}", path.display(), e))?;
    if last[0] == b'\n' {
        return Ok(0);
    }
    let mut data = Vec::with_capacity(size as usize);
    let _ = f.seek(std::io::SeekFrom::Start(0));
    f.read_to_end(&mut data).map_err(|e| format!("{} : {}", path.display(), e))?;
    let keep = data.iter().rposition(|b| *b == b'\n').map(|p| p as u64 + 1).unwrap_or(0);
    let w = OpenOptions::new().read(true).write(true).open(path).map_err(|e| format!("{} : {}", path.display(), e))?;
    w.set_len(keep).map_err(|e| format!("{} : {}", path.display(), e))?;
    w.sync_all().map_err(|e| format!("{} : {}", path.display(), e))?;
    Ok(size - keep)
}

// ------------------------------------------------------------------------------------ le journal · the journal

/// Le journal append-only d'un domicile TRIADE, **en écriture** comme la référence : le verrou,
/// l'ajout, le scellement. La graine de signature s'ouvre ici — le geste du porteur.
/// A TRIADE home's append-only journal, **in writing** as the reference: the lock, the append,
/// the sealing. The signing seed opens here — the holder's gesture.
pub struct Journal {
    /// Le domicile, en chemin absolu · the home, as an absolute path.
    pub home: PathBuf,
    /// `journal/` · the journal directory.
    pub jdir: PathBuf,
    /// `keys/` · the keys directory.
    pub kdir: PathBuf,
    max_entries: usize,
    max_bytes: u64,
    fsync: Fsync,
    sign: bool,
    lock_timeout: Duration,
    lock_fd: Option<File>,
    keys_loaded: bool,
    seed: Option<[u8; 32]>,
    pubkey: Option<[u8; 32]>,
    manifests: Option<Vec<Value>>,
    active: Option<i64>,
    active_count: usize,
    active_bytes: u64,
    base_seq: i64,
    last_hash: String,
    torn: Vec<u64>,
}

impl Drop for Journal {
    fn drop(&mut self) {
        // le verrou se rend à la fermeture du descripteur · the lock is given back when the descriptor closes
        self.lock_fd = None;
        if let Some(mut s) = self.seed.take() {
            scrub(&mut s);
        }
    }
}

impl Journal {
    /// Ouvre (ou fonde) le journal d'un domicile, aux réglages par défaut de la référence.
    /// Opens (or founds) a home's journal, with the reference's default settings.
    pub fn open(home: &Path) -> Result<Journal, String> {
        Journal::open_with(home, DEFAULT_MAX_ENTRIES, DEFAULT_MAX_BYTES, Fsync::Always, true, DEFAULT_LOCK_TIMEOUT)
    }

    /// Ouvre le journal : le domicile naît en 0700 (ses parents aussi, quand c'est ici qu'ils
    /// naissent), `journal/` et `keys/` en 0700, le marqueur de format s'il manque. Un journal
    /// sans marqueur mais avec des segments est de format 1 : refusé, nommé.
    /// Opens the journal: the home is born 0700 (its parents too, when here is where they are
    /// born), `journal/` and `keys/` 0700, the format marker when missing. A journal without a
    /// marker but with segments is format 1: refused by name.
    pub fn open_with(home: &Path, max_entries: usize, max_bytes: u64, fsync: Fsync, sign: bool, lock_timeout: Duration) -> Result<Journal, String> {
        let home = abspath(home);
        if home.exists() && !home.is_dir() {
            return Err(format!("le domicile n'est pas un dossier · the home is not a directory : {}", home.display()));
        }
        dir_0700(&home)?;
        let jdir = home.join("journal");
        let kdir = home.join("keys");
        dir_0700(&jdir)?;
        dir_0700(&kdir)?;
        let format_path = jdir.join("FORMAT");
        if !format_path.exists() {
            if !segment_numbers(&jdir)?.is_empty() || jdir.join("manifests.jl").exists() {
                return Err(format!(
                    "journal without a format marker at {}: a format v1 journal (TRIADE 1.0.x). This release reads format {} only — a v1 journal stays verifiable by TRIADE 1.0.x; re-initialise a v2 home and export what must be kept · journal sans marqueur de format à {} : un journal de format 1 (TRIADE 1.0.x) ; cette lecture tient le format {} seul",
                    jdir.display(),
                    FORMAT_VERSION,
                    jdir.display(),
                    FORMAT_VERSION
                ));
            }
            let mut fd = with_mode(&mut OpenOptions::new(), 0o600).write(true).create_new(true).open(&format_path).map_err(|e| format!("{} : {}", format_path.display(), e))?;
            fd.write_all(FORMAT_MARKER.as_bytes()).map_err(|e| format!("{} : {}", format_path.display(), e))?;
            fd.sync_all().map_err(|e| format!("{} : {}", format_path.display(), e))?;
            fsync_dir(&jdir);
        }
        Ok(Journal {
            home,
            jdir,
            kdir,
            max_entries,
            max_bytes,
            fsync,
            sign,
            lock_timeout,
            lock_fd: None,
            keys_loaded: false,
            seed: None,
            pubkey: None,
            manifests: None,
            active: None,
            active_count: 0,
            active_bytes: 0,
            base_seq: 0,
            last_hash: ZERO.to_string(),
            torn: Vec::new(),
        })
    }

    /// Le format lu au marqueur · the format read at the marker.
    pub fn format_version(&self) -> Result<i64, String> {
        let marker = std::fs::read_to_string(self.jdir.join("FORMAT")).map_err(|e| format!("{} : {}", self.jdir.join("FORMAT").display(), e))?;
        let rest = marker.strip_prefix("TRIADE-").ok_or_else(|| format!("marqueur de format mal formé · malformed format marker at {}", self.jdir.join("FORMAT").display()))?;
        rest.trim().parse::<i64>().map_err(|_| format!("marqueur de format mal formé · malformed format marker at {}", self.jdir.join("FORMAT").display()))
    }

    /// Le dossier des clés de session · the session keys directory.
    pub fn keys_dir(&self) -> PathBuf {
        self.kdir.join("sessions")
    }

    // ------------------------------------------------------------------------------ clés · keys
    fn load_keys(&mut self) -> Result<(), String> {
        if self.keys_loaded {
            return Ok(());
        }
        let seed_path = self.kdir.join("identity.seed");
        let pub_path = self.kdir.join("identity.pub");
        let (seed, pubkey) = if seed_path.exists() {
            let bytes = read_up_to(&seed_path, 32)?;
            if bytes.len() != 32 {
                return Err("identity.seed ne fait pas 32 octets · identity.seed is not 32 bytes".to_string());
            }
            let mut s = [0u8; 32];
            s.copy_from_slice(&bytes);
            (Some(s), Some(ed25519_publickey(&s)))
        } else if pub_path.exists() {
            let bytes = read_up_to(&pub_path, 32)?;
            (None, if bytes.len() == 32 { let mut p = [0u8; 32]; p.copy_from_slice(&bytes); Some(p) } else { None })
        } else {
            (None, None)
        };
        self.seed = seed;
        self.pubkey = pubkey;
        self.keys_loaded = true;
        Ok(())
    }

    /// Crée la paire de signature si elle manque · creates the signing pair when missing.
    pub fn ensure_identity(&mut self) -> Result<Option<[u8; 32]>, String> {
        self.load_keys()?;
        if self.pubkey.is_some() {
            return Ok(self.pubkey);
        }
        let seed_bytes = random_bytes(32)?;
        let mut seed = [0u8; 32];
        seed.copy_from_slice(&seed_bytes);
        let pub_bytes = ed25519_publickey(&seed);
        write_private(&self.kdir.join("identity.seed"), &seed)?;
        write_public(&self.kdir.join("identity.pub"), &pub_bytes)?;
        self.seed = Some(seed);
        self.pubkey = Some(pub_bytes);
        self.keys_loaded = true;
        Ok(self.pubkey)
    }

    /// La clé publique du domicile (la graine ne sort jamais) · the home's public key (the seed never leaves).
    pub fn public_key(&mut self) -> Result<Option<[u8; 32]>, String> {
        self.load_keys()?;
        Ok(self.pubkey)
    }

    /// Le domicile tient-il sa graine de signature ? · Does the home hold its signing seed?
    pub fn has_private_key(&mut self) -> Result<bool, String> {
        self.load_keys()?;
        Ok(self.seed.is_some())
    }

    /// La graine de signature, pour signer — le geste du porteur · the signing seed, to sign — the holder's gesture.
    fn signing_seed(&mut self) -> Result<Option<[u8; 32]>, String> {
        self.load_keys()?;
        Ok(self.seed)
    }

    // ------------------------------------------------------------------------------ verrou · lock
    /// Le verrou d'écriture inter-processus (`flock` exclusif sur `journal/.lock`), attendu au plus
    /// `lock_timeout` ; sous le verrou, l'état du segment actif et des scellés se relit, et une
    /// queue coupée se retire (le nombre d'octets rejetés s'accumule dans [`Journal::take_torn`]).
    /// The inter-process write lock (exclusive `flock` on `journal/.lock`), waited at most
    /// `lock_timeout`; under the lock, the active segment's and the seals' state is re-read, and a
    /// torn tail is removed (the rejected byte counts accumulate in [`Journal::take_torn`]).
    pub fn lock(&mut self) -> Result<(), String> {
        if self.lock_fd.is_some() {
            return Ok(());
        }
        let mut opts = OpenOptions::new();
        with_mode(&mut opts, 0o600);
        let fd = opts.read(true).write(true).create(true).truncate(false).open(self.jdir.join(".lock")).map_err(|e| format!("{} : {}", self.jdir.join(".lock").display(), e))?;
        let deadline = Instant::now() + self.lock_timeout;
        loop {
            match fd.try_lock_exclusive() {
                Ok(()) => break,
                Err(e) if e.kind() == ErrorKind::WouldBlock => {
                    if Instant::now() > deadline {
                        return Err(format!("journal is locked by another writer (timeout {:.0}s) · le journal est verrouillé par un autre rédacteur (délai {:.0} s)", self.lock_timeout.as_secs_f64(), self.lock_timeout.as_secs_f64()));
                    }
                    std::thread::sleep(Duration::from_millis(20));
                }
                Err(e) => return Err(format!("{} : {}", self.jdir.join(".lock").display(), e)),
            }
        }
        self.lock_fd = Some(fd);
        // un domicile illisible rend le verrou avant de refuser · an unreadable home gives the lock back before refusing
        if let Err(e) = self.refresh() {
            self.unlock();
            return Err(e);
        }
        Ok(())
    }

    /// Rend le verrou · gives the lock back.
    pub fn unlock(&mut self) {
        if let Some(fd) = self.lock_fd.take() {
            let _ = FileExt::unlock(&fd);
        }
        self.manifests = None;
        self.active = None;
    }

    /// Le verrou est-il tenu ? · Is the lock held?
    pub fn is_locked(&self) -> bool {
        self.lock_fd.is_some()
    }

    /// Les comptes d'octets rejetés des queues coupées retirées depuis la dernière lecture.
    /// The rejected byte counts of the torn tails removed since the last reading.
    pub fn take_torn(&mut self) -> Vec<u64> {
        std::mem::take(&mut self.torn)
    }

    /// Sous le verrou : état du segment actif et des scellés · under the lock: active segment and seals state.
    fn refresh(&mut self) -> Result<(), String> {
        self.manifests = Some(read_manifests(&self.jdir)?);
        self.base_seq = self.manifests.as_ref().and_then(|m| m.last()).and_then(|m| m.get("last_seq")).and_then(|v| v.as_int()).unwrap_or(0);
        let segs = segment_numbers(&self.jdir)?;
        let sealed: Vec<i64> = self.manifests.as_ref().unwrap().iter().filter_map(|m| m.get("seg").and_then(|v| v.as_int())).collect();
        let sealed_head = self.manifests.as_ref().and_then(|m| m.last()).and_then(|m| m.get("last_hash")).and_then(|v| v.as_str()).unwrap_or(ZERO).to_string();
        if segs.is_empty() || sealed.contains(segs.last().unwrap()) {
            let new = segs.last().map(|s| s + 1).unwrap_or(1);
            let path = segment_path(&self.jdir, new);
            let _fd = with_mode(&mut OpenOptions::new(), 0o600).write(true).create_new(true).open(&path).map_err(|e| format!("{} : {}", path.display(), e))?;
            drop(_fd);
            fsync_dir(&self.jdir);
            self.active = Some(new);
            self.active_count = 0;
            self.active_bytes = 0;
            // un segment actif VIDE enchaîne sur le dernier hachage scellé — jamais sur zéro
            // an EMPTY active segment chains onto the last sealed hash — never onto zero
            self.last_hash = sealed_head;
        } else {
            let active = *segs.last().unwrap();
            self.active = Some(active);
            let path = segment_path(&self.jdir, active);
            let torn = recover_torn_tail(&path)?;
            if torn > 0 {
                self.torn.push(torn);
            }
            self.active_count = 0;
            let mut last = sealed_head;
            for obj in read_entries(&path)? {
                self.active_count += 1;
                last = obj.get("hash").and_then(|v| v.as_str()).unwrap_or(ZERO).to_string();
            }
            self.last_hash = last;
            self.active_bytes = std::fs::metadata(&path).map(|m| m.len()).unwrap_or(0);
        }
        Ok(())
    }

    /// Les manifestes, dans l'ordre de leur chaîne · the manifests, in chain order.
    pub fn manifests(&mut self) -> Result<&[Value], String> {
        if self.manifests.is_none() {
            self.manifests = Some(read_manifests(&self.jdir)?);
        }
        Ok(self.manifests.as_deref().unwrap_or(&[]))
    }

    /// Toutes les entrées du journal, dans l'ordre de la chaîne — sous le verrou quand il est tenu.
    /// All the journal's entries, in chain order — under the lock when it is held.
    pub fn entries(&self) -> Result<Vec<Value>, String> {
        iter_entries(&self.jdir)
    }

    /// La vérification intégrale, par la voie de lecture du cœur (sans clé, le verdict public).
    /// The whole verification, by the core's read route (keyless, the public verdict).
    pub fn verify(&self) -> Result<crate::journal::Report, String> {
        crate::journal::verify_home(&self.home)
    }

    /// L'état à publier hors de la machine · the state to publish outside the machine.
    pub fn anchor(&mut self) -> Result<Value, String> {
        let rep = self.verify()?;
        let pub_hex = self.public_key()?.map(hex::encode);
        Ok(Value::Obj(vec![
            ("v".into(), Value::Int(FORMAT_VERSION)),
            ("head_seq".into(), Value::Int(rep.head_seq)),
            ("head_hash".into(), Value::Str(rep.head_hash)),
            ("last_manifest_hash".into(), Value::Str(rep.last_manifest_hash)),
            ("manifests".into(), Value::Int(rep.sealed)),
            ("public_key".into(), pub_hex.map(Value::Str).unwrap_or(Value::Null)),
            ("verified_ok".into(), Value::Bool(rep.ok)),
        ]))
    }

    // ------------------------------------------------------------------------------ écriture · writing
    /// Ajoute une entrée ; la rend telle qu'écrite. Les refus sont nommés : type ou canal vide ou
    /// de plus de 128 caractères, charge utile qui n'est pas un objet ou qui dépasse 4 Mio.
    /// Appends one entry; returns it as written. Refusals are named: an empty type or stream or
    /// one over 128 characters, a payload that is not an object or exceeds 4 MiB.
    pub fn append(&mut self, type_: &str, payload: Value, stream: &str, ts: Option<String>) -> Result<Value, String> {
        if !self.is_locked() {
            self.lock()?;
        }
        if type_.is_empty() || type_.chars().count() > MAX_NAME_CHARS {
            return Err("type must be a non-empty string (<= 128 chars) · le type est une chaîne non vide (≤ 128 caractères)".to_string());
        }
        if stream.is_empty() || stream.chars().count() > MAX_NAME_CHARS {
            return Err("stream must be a non-empty string (<= 128 chars) · le canal est une chaîne non vide (≤ 128 caractères)".to_string());
        }
        if !matches!(payload, Value::Obj(_)) {
            return Err("payload must be an object · la charge utile est un objet".to_string());
        }
        if canonical_json(&payload).len() > MAX_PAYLOAD_BYTES {
            return Err(format!("payload exceeds {} bytes · la charge utile dépasse {} octets", MAX_PAYLOAD_BYTES, MAX_PAYLOAD_BYTES));
        }
        let seq = self.base_seq + self.active_count as i64 + 1;
        let prev = self.last_hash.clone();
        let ts = ts.unwrap_or_else(now);
        let body = Value::Obj(vec![
            ("seq".into(), Value::Int(seq)),
            ("ts".into(), Value::Str(ts.clone())),
            ("type".into(), Value::Str(type_.to_string())),
            ("stream".into(), Value::Str(stream.to_string())),
            ("prev".into(), Value::Str(prev.clone())),
            ("payload".into(), payload.clone()),
        ]);
        let h = crate::chain::entry_hash(&prev, &body);
        let line = {
            let mut with_hash = match &body {
                Value::Obj(pairs) => pairs.clone(),
                _ => unreachable!(),
            };
            with_hash.push(("hash".into(), Value::Str(h.clone())));
            let bytes = canonical_json(&Value::Obj(with_hash)).into_bytes();
            let mut line = bytes;
            line.push(b'\n');
            line
        };
        let path = segment_path(&self.jdir, self.active.unwrap_or(1));
        let mut fd = OpenOptions::new().append(true).open(&path).map_err(|e| format!("{} : {}", path.display(), e))?;
        // la ligne entière en UN seul write, comme la référence · the whole line in ONE write, as the reference
        let written = fd.write(&line).map_err(|e| format!("{} : {}", path.display(), e))?;
        if written != line.len() {
            return Err(format!("short write on {} · écriture partielle sur {}", path.display(), path.display()));
        }
        if self.fsync == Fsync::Always {
            fd.sync_all().map_err(|e| format!("{} : {}", path.display(), e))?;
        }
        drop(fd);
        self.active_count += 1;
        self.active_bytes += line.len() as u64;
        self.last_hash = h.clone();
        if self.active_count >= self.max_entries || self.active_bytes >= self.max_bytes {
            self.seal("threshold")?;
        }
        let entry = Value::Obj(vec![
            ("seq".into(), Value::Int(seq)),
            ("ts".into(), Value::Str(ts)),
            ("type".into(), Value::Str(type_.to_string())),
            ("stream".into(), Value::Str(stream.to_string())),
            ("prev".into(), Value::Str(prev)),
            ("hash".into(), Value::Str(h)),
            ("payload".into(), payload),
        ]);
        Ok(entry)
    }

    /// Scelle le segment actif : manifeste chaîné, signé, racine de Merkle, fichier en 0444. Rien
    /// à sceller (segment vide) : `None`, comme la référence.
    /// Seals the active segment: chained, signed manifest, Merkle root, file in 0444. Nothing to
    /// seal (empty segment): `None`, as the reference.
    pub fn seal(&mut self, reason: &str) -> Result<Option<Value>, String> {
        if !self.is_locked() {
            self.lock()?;
        }
        if self.active.is_none() || self.active_count == 0 {
            return Ok(None);
        }
        let seg = self.active.unwrap();
        let path = segment_path(&self.jdir, seg);
        let objs = read_entries(&path)?;
        let first = objs.first().cloned().unwrap_or(Value::Null);
        let last = objs.last().cloned().unwrap_or(Value::Null);
        let field = |v: &Value, k: &str| v.get(k).cloned().unwrap_or(Value::Null);
        let data = std::fs::read(&path).map_err(|e| format!("{} : {}", path.display(), e))?;
        let digest = hex::encode(sha256(&data));
        let prev_manifest = self.manifests.as_ref().and_then(|m| m.last()).and_then(|m| m.get("hash")).and_then(|v| v.as_str()).unwrap_or(ZERO).to_string();
        let hashes: Vec<String> = objs.iter().map(|o| o.get("hash").and_then(|v| v.as_str()).unwrap_or_default().to_string()).collect();
        let root = merkle::root_of(&hashes).map_err(|e| e.0)?;
        let mut manifest = Value::Obj(vec![
            ("v".into(), Value::Int(FORMAT_VERSION)),
            ("seg".into(), Value::Int(seg)),
            ("first_seq".into(), field(&first, "seq")),
            ("last_seq".into(), field(&last, "seq")),
            ("first_hash".into(), field(&first, "hash")),
            ("last_hash".into(), field(&last, "hash")),
            ("entries".into(), Value::Int(objs.len() as i64)),
            ("bytes".into(), Value::Int(data.len() as i64)),
            ("sha256".into(), Value::Str(digest)),
            ("sealed_at".into(), Value::Str(now())),
            ("reason".into(), Value::Str(reason.to_string())),
            ("prev_manifest".into(), Value::Str(prev_manifest.clone())),
            ("merkle_root".into(), Value::Str(hex::encode(root))),
        ]);
        let hash = crate::chain::manifest_hash(&prev_manifest, &manifest);
        if let Value::Obj(pairs) = &mut manifest {
            pairs.push(("hash".into(), Value::Str(hash.clone())));
        }
        let mut seed = self.signing_seed()?;
        if self.sign && seed.is_none() {
            self.ensure_identity()?;
            seed = self.signing_seed()?;
        }
        if let Some(seed) = seed {
            let msg = hex::decode(&hash).map_err(|e| e.to_string())?;
            let sig = ed25519_sign(&seed, &msg);
            if let Value::Obj(pairs) = &mut manifest {
                pairs.push(("sig".into(), Value::Str(hex::encode(sig))));
                pairs.push(("algo".into(), Value::Str("ed25519".into())));
            }
        }
        let line = canonical_json(&manifest);
        let mpath = self.jdir.join("manifests.jl");
        let mut fd = with_mode(&mut OpenOptions::new(), 0o644).append(true).create(true).open(&mpath).map_err(|e| format!("{} : {}", mpath.display(), e))?;
        fd.write_all(format!("{}\n", line).as_bytes()).map_err(|e| format!("{} : {}", mpath.display(), e))?;
        fd.sync_all().map_err(|e| format!("{} : {}", mpath.display(), e))?;
        drop(fd);
        chmod(&path, 0o444)?;
        fsync_dir(&self.jdir);
        let last_seq = last.get("seq").and_then(|v| v.as_int()).unwrap_or(0);
        self.manifests.get_or_insert_with(Vec::new).push(manifest.clone());
        self.base_seq = last_seq;
        self.active = None;
        self.refresh()?;
        Ok(Some(manifest))
    }
}

/// Un fichier privé : 32 octets, 0600, synchronisé · a private file: 32 bytes, 0600, synced.
fn write_private(path: &Path, data: &[u8; 32]) -> Result<(), String> {
    let mut fd = with_mode(&mut OpenOptions::new(), 0o600).write(true).create(true).truncate(true).open(path).map_err(|e| format!("{} : {}", path.display(), e))?;
    fd.write_all(data).map_err(|e| format!("{} : {}", path.display(), e))?;
    fd.sync_all().map_err(|e| format!("{} : {}", path.display(), e))?;
    chmod(path, 0o600)
}

/// La clé publique : par fichier temporaire puis remplacement (0644, partagée) · the public key: through a temporary file then replacement (0644, shared).
fn write_public(path: &Path, data: &[u8; 32]) -> Result<(), String> {
    let tmp = PathBuf::from(format!("{}.tmp", path.display()));
    let mut fd = with_mode(&mut OpenOptions::new(), 0o644).write(true).create(true).truncate(true).open(&tmp).map_err(|e| format!("{} : {}", tmp.display(), e))?;
    fd.write_all(data).map_err(|e| format!("{} : {}", tmp.display(), e))?;
    fd.sync_all().map_err(|e| format!("{} : {}", tmp.display(), e))?;
    drop(fd);
    std::fs::rename(&tmp, path).map_err(|e| format!("{} : {}", path.display(), e))?;
    fsync_dir(path.parent().unwrap_or(Path::new(".")));
    Ok(())
}

// ================================================================================== la ligne de commande · the command line
// Les sous-commandes de la voie d'écriture : `init`, `append`, `seal` — et, par leurs modules,
// `session`, `export`, `restore`. Les drapeaux se lisent tous de la même façon ; la sortie standard
// porte le JSON, les lignes humaines passent par l'erreur standard.
// The write path's subcommands: `init`, `append`, `seal` — and, through their modules, `session`,
// `export`, `restore`. Every flag reads the same way; standard output carries JSON, human lines
// go to standard error.

/// Des arguments nommés, lus sans ambiguïté · named arguments, read without ambiguity.
#[derive(Debug, Default)]
pub struct Args {
    values: Vec<(String, String)>,
    flags: Vec<String>,
    /// Le mot positionnel qui suit la commande (`create`, `turn`…) · the positional word after the command (`create`, `turn`…).
    pub sub: Option<String>,
}

const BOOLEAN_FLAGS: [&str; 2] = ["--encrypt", "--no-sign"];

impl Args {
    /// Lit les arguments d'une sous-commande · reads a subcommand's arguments.
    pub fn parse(argv: &[String]) -> Result<Args, String> {
        let mut a = Args::default();
        let mut i = 0;
        while i < argv.len() {
            let tok = argv[i].as_str();
            if let Some(name) = tok.strip_prefix("--") {
                let name = format!("--{}", name);
                if BOOLEAN_FLAGS.contains(&name.as_str()) {
                    a.flags.push(name);
                } else {
                    let v = argv.get(i + 1).ok_or_else(|| format!("{} demande une valeur · {} needs a value", name, name))?;
                    a.values.push((name, v.clone()));
                    i += 1;
                }
            } else if tok.starts_with('-') && tok.len() > 1 {
                return Err(format!("argument inconnu · unknown argument {}", tok));
            } else {
                if a.sub.is_some() {
                    return Err(format!("argument inattendu · unexpected argument {}", tok));
                }
                a.sub = Some(tok.to_string());
            }
            i += 1;
        }
        Ok(a)
    }

    /// La valeur d'un drapeau · a flag's value.
    pub fn get(&self, flag: &str) -> Option<&str> {
        self.values.iter().rev().find(|(k, _)| k == flag).map(|(_, v)| v.as_str())
    }

    /// La valeur exigée d'un drapeau · a flag's required value.
    pub fn need(&self, flag: &str) -> Result<&str, String> {
        self.get(flag).ok_or_else(|| format!("{} est exigé · {} is required", flag, flag))
    }

    /// La valeur d'un drapeau, ou son défaut · a flag's value, or its default.
    pub fn get_or<'a>(&'a self, flag: &str, default: &'a str) -> &'a str {
        self.get(flag).unwrap_or(default)
    }

    /// Un drapeau booléen est-il posé ? · Is a boolean flag set?
    pub fn has(&self, flag: &str) -> bool {
        self.flags.iter().any(|f| f == flag)
    }

    /// Un chemin d'un drapeau · a flag's path.
    pub fn path(&self, flag: &str) -> Result<PathBuf, String> {
        Ok(PathBuf::from(self.need(flag)?))
    }

    /// Un entier d'un drapeau, ou son défaut · a flag's integer, or its default.
    pub fn int_or(&self, flag: &str, default: i64) -> Result<i64, String> {
        match self.get(flag) {
            None => Ok(default),
            Some(v) => v.parse::<i64>().map_err(|_| format!("{} demande un entier · {} needs an integer", flag, flag)),
        }
    }

    /// Le domicile (`--home`) · the home (`--home`).
    pub fn home(&self) -> Result<PathBuf, String> {
        self.path("--home")
    }

    /// La phrase secrète : jamais en argument — d'un fichier (`--passphrase-file`), sinon d'une
    /// ligne sur l'entrée standard quand elle n'est pas un terminal.
    /// The passphrase: never an argument — from a file (`--passphrase-file`), else one line on
    /// standard input when it is not a terminal.
    pub fn passphrase(&self) -> Result<Option<String>, String> {
        if let Some(p) = self.get("--passphrase-file") {
            let text = std::fs::read_to_string(p).map_err(|e| format!("{} : {}", p, e))?;
            let trimmed = text.strip_suffix('\n').unwrap_or(&text);
            let trimmed = trimmed.strip_suffix('\r').unwrap_or(trimmed);
            return Ok(Some(trimmed.to_string()));
        }
        #[cfg(unix)]
        {
            use std::io::IsTerminal;
            if !std::io::stdin().is_terminal() {
                let mut line = String::new();
                std::io::stdin().read_line(&mut line).map_err(|e| e.to_string())?;
                if line.is_empty() {
                    return Ok(None);
                }
                let trimmed = line.strip_suffix('\n').unwrap_or(&line);
                let trimmed = trimmed.strip_suffix('\r').unwrap_or(trimmed);
                return Ok(Some(trimmed.to_string()));
            }
        }
        Ok(None)
    }

    /// Le journal ouvert aux réglages des drapeaux (`--fsync`, `--max-entries`, `--max-bytes`).
    /// The journal opened with the flags' settings (`--fsync`, `--max-entries`, `--max-bytes`).
    pub fn journal(&self, home: &Path) -> Result<Journal, String> {
        let fsync = Fsync::parse(self.get_or("--fsync", "always"))?;
        let max_entries = self.int_or("--max-entries", DEFAULT_MAX_ENTRIES as i64)?;
        let max_bytes = self.int_or("--max-bytes", DEFAULT_MAX_BYTES as i64)?;
        if max_entries < 1 || max_bytes < 1 {
            return Err("--max-entries et --max-bytes sont des entiers positifs · --max-entries and --max-bytes are positive integers".to_string());
        }
        Journal::open_with(home, max_entries as usize, max_bytes as u64, fsync, true, DEFAULT_LOCK_TIMEOUT)
    }
}

/// Une ligne humaine, bilingue, sur l'erreur standard · a human line, bilingual, on standard error.
pub fn say(line: &str) {
    eprintln!("{}", line);
}

/// Le JSON canonique sur la sortie standard · canonical JSON on standard output.
pub fn emit(v: &Value) {
    println!("{}", canonical_json(v));
}

/// Une entrée réussie (0) ; une erreur nommée (1) · a successful entry (0); a named error (1).
pub type CmdResult = Result<std::process::ExitCode, String>;

/// Ouvre le journal, prend le verrou (une queue coupée s'y retire et se dit), puis relâche.
/// Opens the journal, takes the lock (a torn tail is removed there and told), then releases.
fn with_journal<R>(args: &Args, home: &Path, f: impl FnOnce(&mut Journal) -> Result<R, String>) -> Result<(R, Vec<u64>), String> {
    let mut j = args.journal(home)?;
    j.lock()?;
    let r = f(&mut j)?;
    let torn = j.take_torn();
    j.unlock();
    Ok((r, torn))
}

fn torn_line(torn: &[u64]) {
    if !torn.is_empty() {
        say(&format!(
            "queue coupée retirée : {} octets rejetés — ramenés à la dernière entrée complète · torn tail removed: {} bytes rejected — brought back to the last complete entry",
            torn.iter().sum::<u64>(),
            torn.iter().sum::<u64>()
        ));
    }
}

fn cmd_init(args: &Args) -> CmdResult {
    let home = args.home()?;
    let jdir = home.join("journal");
    if jdir.is_dir() && std::fs::read_dir(&jdir).map(|mut d| d.next().is_some()).unwrap_or(false) {
        return Err(format!("un journal existe déjà à {} — rien n'est refondu · a journal already exists at {} — nothing is refounded", home.display(), home.display()));
    }
    let mut j = args.journal(&home)?;
    j.lock()?;
    if !args.has("--no-sign") {
        j.ensure_identity()?;
    }
    let pub_hex = j.public_key()?.map(hex::encode);
    let mut store = crate::sessions::SessionStore::new(&mut j)?;
    let kek = args.get_or("--kek", "file");
    let kdf = match kek {
        "file" => {
            store.setup_file(None).map_err(|e| e.message().to_string())?;
            "n/a"
        }
        "passphrase" => {
            let pass = args.passphrase()?.ok_or("--kek passphrase demande --passphrase-file (ou une phrase sur l'entrée standard) · --kek passphrase needs --passphrase-file (or a passphrase on standard input)")?;
            store.setup_passphrase(&pass).map_err(|e| e.message().to_string())?
        }
        other => return Err(format!("--kek vaut 'file' ou 'passphrase', non '{}' · --kek is 'file' or 'passphrase', not '{}'", other, other)),
    };
    drop(store);
    j.unlock();
    say(&format!("journal fondé · journal founded : {}", home.display()));
    if let Some(p) = &pub_hex {
        say(&format!("signé par la clé publique · signed by public key {}", p));
    } else {
        say("journal non signé (sans clé de signature) · unsigned journal (no signing key)");
    }
    say(&format!("enveloppe des clés de session : {} ({}) · session key envelope: {} ({})", kek, kdf, kek, kdf));
    emit(&Value::Obj(vec![
        ("home".into(), Value::Str(home.display().to_string())),
        ("public_key".into(), pub_hex.map(Value::Str).unwrap_or(Value::Null)),
        ("kek".into(), Value::Str(kek.to_string())),
        ("kdf".into(), Value::Str(kdf.to_string())),
    ]));
    Ok(std::process::ExitCode::SUCCESS)
}

fn cmd_append(args: &Args) -> CmdResult {
    let home = args.home()?;
    let type_ = args.need("--type")?.to_string();
    let stream = args.get_or("--stream", "system").to_string();
    let payload = match args.get("--json") {
        None => Value::Obj(Vec::new()),
        Some(text) => match parse_json(text).map_err(|e| e.to_string())? {
            v @ Value::Obj(_) => v,
            _ => return Err("--json doit tenir un objet · --json must hold an object".to_string()),
        },
    };
    let (entry, torn) = with_journal(args, &home, |j| j.append(&type_, payload, &stream, None))?;
    torn_line(&torn);
    let seq = entry.get("seq").and_then(|v| v.as_int()).unwrap_or(0);
    say(&format!("entrée {} ajoutée ({}) · entry {} appended ({})", seq, type_, seq, type_));
    let mut out = match entry {
        Value::Obj(pairs) => pairs,
        _ => unreachable!(),
    };
    out.push(("torn_bytes".into(), Value::Int(torn.iter().sum::<u64>() as i64)));
    emit(&Value::Obj(out));
    Ok(std::process::ExitCode::SUCCESS)
}

fn cmd_seal(args: &Args) -> CmdResult {
    let home = args.home()?;
    let reason = args.get_or("--reason", "manual").to_string();
    let (m, torn) = with_journal(args, &home, |j| j.seal(&reason))?;
    torn_line(&torn);
    match m {
        None => {
            say("rien à sceller : le segment actif est vide · nothing to seal: the active segment is empty");
            Ok(std::process::ExitCode::SUCCESS)
        }
        Some(m) => {
            let seg = m.get("seg").and_then(|v| v.as_int()).unwrap_or(0);
            let entries = m.get("entries").and_then(|v| v.as_int()).unwrap_or(0);
            let algo = m.get("algo").and_then(|v| v.as_str()).unwrap_or("-");
            say(&format!(
                "segment {} scellé ({} entrées, {}) · segment {} sealed ({} entries, {})",
                seg, entries, algo, seg, entries, algo
            ));
            emit(&m);
            Ok(std::process::ExitCode::SUCCESS)
        }
    }
}

/// Le point d'entrée des sous-commandes de la voie d'écriture · the write path's subcommands entry point.
pub fn run_command(cmd: &str, argv: &[String]) -> CmdResult {
    let args = Args::parse(argv)?;
    match cmd {
        "init" => cmd_init(&args),
        "append" => cmd_append(&args),
        "seal" => cmd_seal(&args),
        "session" => crate::sessions::run_command(&args),
        "export" | "restore" => crate::backup::run_command(cmd, &args),
        other => Err(format!("commande inconnue · unknown command {}", other)),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn timestamps_match_the_reference_shape() {
        assert_eq!(format_rfc3339(0, 0), "1970-01-01T00:00:00.000000Z");
        assert_eq!(format_rfc3339(1_767_225_600, 123_456), "2026-01-01T00:00:00.123456Z");
        // le jour bissextile · the leap day
        assert_eq!(format_rfc3339(1_709_164_800, 999_999), "2024-02-29T00:00:00.999999Z");
        assert_eq!(format_rfc3339(951_782_400, 0), "2000-02-29T00:00:00.000000Z");
        let n = now();
        assert_eq!(n.len(), 27, "{}", n);
        assert!(n.ends_with('Z') && n.as_bytes()[10] == b'T', "{}", n);
    }

    #[test]
    fn python_json_sorted_matches_json_dumps() {
        let v = parse_json(r#"{"b":[1,2],"a":"é\"x\n","c":null,"d":true}"#).unwrap();
        assert_eq!(python_json_sorted(&v), r#"{"a": "\u00e9\"x\n", "b": [1, 2], "c": null, "d": true}"#);
    }
}
