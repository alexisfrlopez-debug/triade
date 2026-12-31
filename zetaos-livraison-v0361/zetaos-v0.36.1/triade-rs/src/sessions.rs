//! Les sessions IA — `session create|turn|checkpoint|resume|destroy|list` — portées à l'identique
//! de la référence Python (`triade/triade/sessions.py`, `triade/triade/fsinfo.py`).
//!
//! Chaque session possède sa clé de données (SDK, 32 octets aléatoires) ; seuls des textes
//! chiffrés entrent au journal (ChaCha20-Poly1305, nonce aléatoire de 12 octets par message,
//! donnée associée à domaine séparé par sorte d'enregistrement : `meta`, `turn`, `checkpoint`) ;
//! le titre est scellé dans l'entrée `meta` ; la clé voilée vit hors du journal, dans
//! `keys/sessions/<sid>.wrapped`, sous une enveloppe (KEK) — fichier de 32 octets en 0600, ou
//! dérivée d'une phrase secrète (scrypt N = 2^17, r = 8, p = 1 ; repli PBKDF2-HMAC-SHA256 à
//! 600 000 itérations). Détruire une session : écraser la clé voilée de zéros puis la retirer, et
//! consigner le **certificat d'effacement** — l'empreinte du matériel détruit, la méthode, le
//! nombre d'octets, la date, le système de fichiers du magasin et la classe de résidu lue sur la
//! machine (`none`, `low`, `copy-on-write`, `flash`, `unknown`).
//!
//! -----
//!
//! AI sessions — `session create|turn|checkpoint|resume|destroy|list` — ported identically from
//! the Python reference (`triade/triade/sessions.py`, `triade/triade/fsinfo.py`).
//!
//! Each session owns its data key (SDK, 32 random bytes); only ciphertexts enter the journal
//! (ChaCha20-Poly1305, a random 12-byte nonce per message, associated data domain-separated by
//! record kind: `meta`, `turn`, `checkpoint`); the title is sealed in the `meta` entry; the
//! wrapped key lives outside the journal, in `keys/sessions/<sid>.wrapped`, under an envelope
//! (KEK) — a 32-byte file in 0600, or derived from a passphrase (scrypt N = 2^17, r = 8, p = 1;
//! PBKDF2-HMAC-SHA256 at 600,000 iterations as the fallback). Destroying a session: overwrite
//! the wrapped key with zeros then remove it, and record the **erasure certificate** — the
//! fingerprint of the destroyed material, the method, the byte count, the date, the key store's
//! filesystem and the residue class read on the machine (`none`, `low`, `copy-on-write`, `flash`,
//! `unknown`).

use crate::json::{canonical_json, parse_json, Value};
use crate::primitives::{chacha20poly1305_decrypt, chacha20poly1305_encrypt, sha256};
use crate::write::{now, random_bytes, scrub, Args, CmdResult, Journal};
use std::collections::BTreeMap;
use std::fmt;
use std::io::Write;
use std::path::{Path, PathBuf};

#[cfg(unix)]
use std::os::unix::fs::{MetadataExt, OpenOptionsExt};

/// Le texte en clair qui éprouve l'enveloppe à phrase secrète · the plaintext that tests the passphrase envelope.
pub const CHECK_PLAINTEXT: &[u8] = b"triade-kek-check-v1";
/// scrypt : log2(N) = 17, r = 8, p = 1 · scrypt: log2(N) = 17, r = 8, p = 1.
pub const SCRYPT_LOG_N: u8 = 17;
pub const SCRYPT_R: u32 = 8;
pub const SCRYPT_P: u32 = 1;
/// PBKDF2-HMAC-SHA256 : itérations · PBKDF2-HMAC-SHA256: iterations.
pub const PBKDF2_ITER: u32 = 600_000;
/// Les rôles d'un tour · a turn's roles.
pub const ROLES: [&str; 4] = ["user", "assistant", "system", "tool"];
/// La méthode d'effacement, nommée au certificat · the erasure method, named in the certificate.
pub const ERASURE_METHOD: &str = "overwrite-then-unlink";

// ------------------------------------------------------------------------------------ les fautes · the faults

/// Une faute de session, nommée par sa sorte · a session fault, named by its kind.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum SessionError {
    /// Erreur de session · a session error.
    Session(String),
    /// La clé de la session fut détruite · the session's key was destroyed.
    KeyDestroyed(String),
    /// La phrase secrète ne déballe pas le magasin · the passphrase does not open the store.
    WrongPassphrase(String),
}

impl SessionError {
    /// Le message, bilingue · the message, bilingual.
    pub fn message(&self) -> &str {
        match self {
            SessionError::Session(m) | SessionError::KeyDestroyed(m) | SessionError::WrongPassphrase(m) => m,
        }
    }

    /// Le code de sortie de la ligne de commande, comme la référence : 3 phrase fausse, 4 clé détruite.
    /// The command line's exit code, as the reference: 3 wrong passphrase, 4 key destroyed.
    pub fn exit_code(&self) -> u8 {
        match self {
            SessionError::Session(_) => 1,
            SessionError::WrongPassphrase(_) => 3,
            SessionError::KeyDestroyed(_) => 4,
        }
    }
}

impl fmt::Display for SessionError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}", self.message())
    }
}

impl From<String> for SessionError {
    fn from(e: String) -> Self {
        SessionError::Session(e)
    }
}

fn session(msg: impl Into<String>) -> SessionError {
    SessionError::Session(msg.into())
}

// ------------------------------------------------------------------------------------ la dérivation · the derivation

/// La fonction de dérivation d'une enveloppe neuve : la voie Rust porte scrypt partout
/// (bibliothèque auditée, sans condition d'hôte) ; si la machine ne peut pas donner les 128 Mio
/// qu'il demande, le repli est honnête (PBKDF2) et **dit** par le nom rendu.
/// A fresh envelope's derivation function: the Rust route carries scrypt everywhere (an audited
/// library, no host condition); when the machine cannot give the 128 MiB it asks, the fallback is
/// honest (PBKDF2) and **told** by the returned name.
pub fn derive_new(passphrase: &str, salt: &[u8]) -> Result<([u8; 32], &'static str), String> {
    let mut out = [0u8; 32];
    match scrypt_params_and_run(passphrase, salt, &mut out) {
        Ok(()) => Ok((out, "scrypt")),
        Err(e) => {
            let mut fallback = [0u8; 32];
            pbkdf2::pbkdf2_hmac::<sha2::Sha256>(passphrase.as_bytes(), salt, PBKDF2_ITER, &mut fallback);
            crate::write::say(&format!(
                "scrypt demande 128 Mio et la machine ne les donne pas ({}) : repli honnête sur PBKDF2 · scrypt asks 128 MiB and the machine cannot give them ({}): honest fallback to PBKDF2",
                e, e
            ));
            Ok((fallback, "pbkdf2"))
        }
    }
}

fn scrypt_params_and_run(passphrase: &str, salt: &[u8], out: &mut [u8; 32]) -> Result<(), String> {
    let params = scrypt::Params::new(SCRYPT_LOG_N, SCRYPT_R, SCRYPT_P, 32).map_err(|e| format!("scrypt : paramètres refusés ({}) · scrypt: parameters refused ({})", e, e))?;
    scrypt::scrypt(passphrase.as_bytes(), salt, &params, out).map_err(|e| format!("scrypt : la dérivation échoue ({}) · scrypt: the derivation fails ({})", e, e))
}

/// Dérive une clé de 256 bits d'une phrase secrète par la fonction **enregistrée** (`scrypt` ou
/// `pbkdf2`) — à la lecture d'un magasin, la fonction qui a servi est celle qu'on rejoue.
/// Derives a 256-bit key from a passphrase by the **recorded** function (`scrypt` or `pbkdf2`) —
/// when reading a store, the function that served is the one replayed.
pub fn derive_key(passphrase: &str, salt: &[u8], kdf: &str) -> Result<[u8; 32], String> {
    let mut out = [0u8; 32];
    match kdf {
        "scrypt" => scrypt_params_and_run(passphrase, salt, &mut out)?,
        "pbkdf2" => pbkdf2::pbkdf2_hmac::<sha2::Sha256>(passphrase.as_bytes(), salt, PBKDF2_ITER, &mut out),
        other => return Err(format!("unknown kdf: {:?} · fonction de dérivation inconnue : {:?}", other, other)),
    }
    Ok(out)
}

// ------------------------------------------------------------------------------------ le système de fichiers · the filesystem

/// Les systèmes à écriture différée · copy-on-write filesystems.
pub const COW_TYPES: [&str; 5] = ["btrfs", "zfs", "overlay", "overlayfs", "bcachefs"];

fn residue_of_type(fstype: &str) -> Option<&'static str> {
    match fstype {
        "tmpfs" | "ramfs" | "devtmpfs" => Some("none"),
        "btrfs" | "zfs" | "bcachefs" | "overlay" | "overlayfs" => Some("copy-on-write"),
        _ => None,
    }
}

/// (point de montage, type) lus de `/proc/mounts` · (mount point, type) read from `/proc/mounts`.
fn mount_table() -> Vec<(String, String)> {
    let mut out = Vec::new();
    let Ok(text) = std::fs::read_to_string("/proc/mounts") else { return out };
    for line in text.lines() {
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.len() >= 4 {
            out.push((unescape_mount(parts[1]), parts[2].to_string()));
        }
    }
    out
}

/// `/proc/mounts` échappe l'espace, la tabulation, etc. en `\0xx` octal · `/proc/mounts` escapes space, tab, etc. as octal `\0xx`.
fn unescape_mount(s: &str) -> String {
    let b = s.as_bytes();
    let mut out: Vec<u8> = Vec::with_capacity(b.len());
    let mut i = 0;
    while i < b.len() {
        if b[i] == b'\\' && i + 4 <= b.len() && b[i + 1..i + 4].iter().all(|c| (b'0'..=b'7').contains(c)) {
            out.push(u8::from_str_radix(&s[i + 1..i + 4], 8).unwrap_or(0));
            i += 4;
        } else {
            out.push(b[i]);
            i += 1;
        }
    }
    String::from_utf8_lossy(&out).into_owned()
}

/// Le type du système de fichiers qui porte `path` · the filesystem type holding `path`.
pub fn filesystem_type(path: &Path) -> String {
    let target = crate::write::abspath(path);
    if std::fs::metadata(&target).is_err() {
        // le dossier n'existe pas encore : son parent fait foi · the folder does not exist yet: its parent rules
        let parent = target.parent().map(|p| p.to_path_buf()).unwrap_or_default();
        if parent.as_os_str().is_empty() || parent == target {
            return "unknown".to_string();
        }
        return filesystem_type(&parent);
    }
    let target = target.to_string_lossy().into_owned();
    let mut best: Option<(usize, String)> = None;
    for (mount, fstype) in mount_table() {
        let prefix = format!("{}/", mount.trim_end_matches('/'));
        let longer = best.as_ref().map(|(l, _)| mount.len() > *l).unwrap_or(true);
        if longer && (target == mount || target.starts_with(&prefix)) {
            best = Some((mount.len(), fstype));
        }
    }
    best.map(|(_, t)| t).unwrap_or_else(|| "unknown".to_string())
}

/// `major(dev)` : l'encodage glibc de `dev_t` · glibc's `dev_t` encoding, major.
fn dev_major(dev: u64) -> u64 {
    ((dev >> 8) & 0xfff) | ((dev >> 32) & !0xfffu64)
}

/// `minor(dev)` · glibc's `dev_t` encoding, minor.
fn dev_minor(dev: u64) -> u64 {
    (dev & 0xff) | ((dev >> 12) & !0xffu64)
}

/// `"yes"` | `"no"` | `"unknown"` : le support tourne-t-il ? · does the medium rotate?
pub fn flash_backed(path: &Path) -> &'static str {
    let Ok(meta) = std::fs::metadata(path) else { return "unknown" };
    #[cfg(unix)]
    let (maj, min) = (dev_major(meta.dev()), dev_minor(meta.dev()));
    #[cfg(not(unix))]
    let (maj, min) = (0u64, 0u64);
    let base = PathBuf::from(format!("/sys/dev/block/{}:{}", maj, min));
    // comme realpath : le chemin quand la cible manque · like realpath: the path when the target is missing
    let real = std::fs::canonicalize(&base).unwrap_or(base);
    let mut candidates = vec![real.clone()];
    if let Ok(slaves) = std::fs::read_dir(real.join("slaves")) {
        let mut names: Vec<PathBuf> = slaves.flatten().map(|e| e.path()).collect();
        names.sort();
        candidates.extend(names);
    }
    let mut rotational: Vec<String> = Vec::new();
    for c in &candidates {
        if let Ok(text) = std::fs::read_to_string(c.join("queue").join("rotational")) {
            let t = text.trim().to_string();
            if !rotational.contains(&t) {
                rotational.push(t);
            }
        }
    }
    if rotational.len() == 1 {
        return match rotational[0].as_str() {
            "0" => "no", // mémoire flash · flash memory
            "1" => "yes",
            _ => "unknown",
        };
    }
    "unknown"
}

/// Le risque de résidu de l'écrasement, lu sur la machine · the overwrite residue risk, read on the machine.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ErasureRisk {
    pub filesystem: String,
    pub flash: String,
    pub residue: &'static str,
}

/// Le risque de résidu de l'écrasement à `path` · the overwrite residue risk at `path`.
pub fn erasure_risk(path: &Path) -> ErasureRisk {
    let fstype = filesystem_type(path);
    let residue = residue_of_type(&fstype).unwrap_or_else(|| match flash_backed(path) {
        "no" => "flash",
        "yes" => "low",
        _ => "unknown",
    });
    let flash = if matches!(fstype.as_str(), "tmpfs" | "ramfs" | "devtmpfs") { "n/a".to_string() } else { flash_backed(path).to_string() };
    ErasureRisk { filesystem: fstype, flash, residue }
}

// ------------------------------------------------------------------------------------ le magasin · the store

/// La donnée associée d'un enregistrement : un enregistrement d'une sorte ne passe pas pour une
/// autre · a record's associated data: a record of one kind cannot pose as another.
pub fn aad(sid: &str, kind: &str) -> Vec<u8> {
    format!("TRIADE-v2/session/{}/{}", sid, kind).into_bytes()
}

/// Un nonce de 12 octets, aléatoire · a random 12-byte nonce.
fn nonce12() -> Result<[u8; 12], String> {
    let n = random_bytes(12)?;
    let mut out = [0u8; 12];
    out.copy_from_slice(&n);
    Ok(out)
}

/// Le magasin des sessions IA d'un journal — la seule place mutable du domicile.
/// A journal's AI session store — the home's only mutable place.
pub struct SessionStore<'a> {
    j: &'a mut Journal,
    /// `keys/sessions` · the wrapped keys' directory.
    pub keys_dir: PathBuf,
    kek: Option<[u8; 32]>,
    sdks: BTreeMap<String, [u8; 32]>,
}

impl<'a> Drop for SessionStore<'a> {
    fn drop(&mut self) {
        self.scrub_keys();
    }
}

/// Un fichier privé (0600), écrit d'un bloc et synchronisé ; `exclusive` le refuse s'il existe.
/// A private file (0600), written at once and synced; `exclusive` refuses it when it exists.
fn write_private(path: &Path, data: &[u8], exclusive: bool) -> Result<(), String> {
    let mut opts = std::fs::OpenOptions::new();
    opts.write(true);
    #[cfg(unix)]
    opts.mode(0o600);
    if exclusive {
        opts.create_new(true);
    } else {
        opts.create(true).truncate(true);
    }
    let mut fd = opts.open(path).map_err(|e| format!("{} : {}", path.display(), e))?;
    fd.write_all(data).map_err(|e| format!("{} : {}", path.display(), e))?;
    fd.sync_all().map_err(|e| format!("{} : {}", path.display(), e))?;
    Ok(())
}

fn str_field<'a>(v: &'a Value, key: &str) -> Result<&'a str, String> {
    v.get(key).and_then(|x| x.as_str()).ok_or_else(|| format!("field '{}' is missing or not a string · champ '{}' absent ou non textuel", key, key))
}

fn hex_field(v: &Value, key: &str) -> Result<Vec<u8>, String> {
    hex::decode(str_field(v, key)?).map_err(|e| format!("field '{}' is not hexadecimal ({}) · champ '{}' non hexadécimal ({})", key, e, key, e))
}

impl<'a> SessionStore<'a> {
    /// Le magasin du journal `j` : `keys/sessions` naît en 0700 · journal `j`'s store: `keys/sessions` is born 0700.
    pub fn new(j: &'a mut Journal) -> Result<SessionStore<'a>, String> {
        let keys_dir = j.home.join("keys").join("sessions");
        if !keys_dir.is_dir() {
            let mut b = std::fs::DirBuilder::new();
            b.recursive(true);
            #[cfg(unix)]
            {
                use std::os::unix::fs::DirBuilderExt;
                b.mode(0o700);
            }
            b.create(&keys_dir).map_err(|e| format!("{} : {}", keys_dir.display(), e))?;
        }
        Ok(SessionStore { j, keys_dir, kek: None, sdks: BTreeMap::new() })
    }

    /// `"file"`, `"passphrase"` ou rien · `"file"`, `"passphrase"` or nothing.
    pub fn kek_source(&self) -> Option<&'static str> {
        let kdir = &self.j.kdir;
        if kdir.join("kek.bin").exists() {
            return Some("file");
        }
        if kdir.join("kek.json").exists() {
            return Some("passphrase");
        }
        None
    }

    /// Le magasin est-il ouvert ? · Is the store unlocked?
    pub fn unlocked(&self) -> bool {
        self.kek.is_some()
    }

    fn scrub_keys(&mut self) {
        if let Some(mut k) = self.kek.take() {
            scrub(&mut k);
        }
        for (_, v) in self.sdks.iter_mut() {
            scrub(v);
        }
        self.sdks.clear();
    }

    /// Ferme le magasin en mémoire · closes the store in memory.
    pub fn lock(&mut self) {
        self.scrub_keys();
    }

    /// Pose l'enveloppe à phrase secrète (scrypt N = 2^17, repli PBKDF2 dit) ; rend le nom de la
    /// fonction retenue. Sets the passphrase envelope (scrypt N = 2^17, a told PBKDF2 fallback);
    /// returns the retained function's name.
    pub fn setup_passphrase(&mut self, passphrase: &str) -> Result<&'static str, SessionError> {
        let kdir = self.j.kdir.clone();
        if kdir.join("kek.bin").exists() {
            return Err(session("a file-based KEK already exists; remove it to use a passphrase · une enveloppe en fichier existe déjà ; la retirer pour employer une phrase secrète"));
        }
        let salt = random_bytes(16)?;
        let (kek, kdf) = derive_new(passphrase, &salt)?;
        let nonce = nonce12()?;
        let check = chacha20poly1305_encrypt(&kek, &nonce, CHECK_PLAINTEXT, b"")?;
        let record = Value::Obj(vec![
            ("v".into(), Value::Int(1)),
            ("kdf".into(), Value::Str(kdf.to_string())),
            ("salt".into(), Value::Str(hex::encode(&salt))),
            ("check_nonce".into(), Value::Str(hex::encode(&nonce))),
            ("check".into(), Value::Str(hex::encode(&check))),
        ]);
        let tmp = kdir.join("kek.json.tmp");
        write_private(&tmp, format!("{}\n", crate::write::python_json_sorted(&record)).as_bytes(), false)?;
        std::fs::rename(&tmp, kdir.join("kek.json")).map_err(|e| format!("{} : {}", kdir.join("kek.json").display(), e))?;
        crate::write::fsync_dir(&kdir);
        self.kek = Some(kek);
        Ok(kdf)
    }

    /// Pose l'enveloppe en fichier (32 octets, 0600) hors du profil · sets a file-based envelope (32 bytes, 0600).
    pub fn setup_file(&mut self, path: Option<&Path>) -> Result<PathBuf, SessionError> {
        let path = path.map(|p| p.to_path_buf()).unwrap_or_else(|| self.j.kdir.join("kek.bin"));
        if path.exists() {
            return Err(session(format!("KEK file already exists: {} · le fichier d'enveloppe existe déjà : {}", path.display(), path.display())));
        }
        let kek = random_bytes(32)?;
        let kek: [u8; 32] = kek.try_into().map_err(|_| "envelope of 32 bytes · enveloppe de 32 octets".to_string())?;
        write_private(&path, &kek, true)?;
        self.kek = Some(kek);
        Ok(path)
    }

    /// Déballe l'enveloppe en mémoire (jamais sur disque en clair) · unwraps the KEK in memory (never in the clear on disk).
    pub fn unlock(&mut self, passphrase: Option<&str>, kek_file: Option<&Path>) -> Result<(), SessionError> {
        if let Some(path) = kek_file {
            let kek = std::fs::read(path).map_err(|e| format!("{} : {}", path.display(), e))?;
            let kek: [u8; 32] = kek.try_into().map_err(|_| session("KEK file must hold exactly 32 bytes · le fichier d'enveloppe doit tenir 32 octets exactement"))?;
            self.kek = Some(kek);
            return Ok(());
        }
        let kdir = self.j.kdir.clone();
        let bin_path = kdir.join("kek.bin");
        let json_path = kdir.join("kek.json");
        if bin_path.exists() {
            let kek = read_up_to_32(&bin_path)?;
            let kek: [u8; 32] = kek.try_into().map_err(|_| session("KEK file must hold exactly 32 bytes · le fichier d'enveloppe doit tenir 32 octets exactement"))?;
            self.kek = Some(kek);
            return Ok(());
        }
        if json_path.exists() {
            let passphrase = passphrase.ok_or_else(|| session("the key store is sealed by a passphrase · le magasin est scellé par une phrase secrète"))?;
            let text = std::fs::read_to_string(&json_path).map_err(|e| format!("{} : {}", json_path.display(), e))?;
            let rec = parse_json(&text).map_err(|e| format!("{} : {}", json_path.display(), e))?;
            let kek = derive_key(passphrase, &hex_field(&rec, "salt")?, str_field(&rec, "kdf")?)?;
            let nonce: [u8; 12] = hex_field(&rec, "check_nonce")?.try_into().map_err(|_| format!("{} : le nonce de contrôle ne fait pas 12 octets · the check nonce is not 12 bytes", json_path.display()))?;
            let check = hex_field(&rec, "check")?;
            let wrong = || SessionError::WrongPassphrase("the passphrase does not open the key store · la phrase secrète ne déballe pas le magasin".to_string());
            let plain = chacha20poly1305_decrypt(&kek, &nonce, &check, b"").map_err(|_| wrong())?;
            if plain != CHECK_PLAINTEXT {
                return Err(wrong());
            }
            self.kek = Some(kek);
            return Ok(());
        }
        Err(session("no key store: call setup_passphrase() or setup_file() first · aucun magasin de clés : poser une enveloppe d'abord (init --kek, ou une phrase secrète)"))
    }

    /// Le chemin de la clé voilée — l'identifiant se valide à la porte · the wrapped key's path — the id is validated at the gate.
    fn wrapped_path(&self, sid: &str) -> Result<PathBuf, SessionError> {
        if sid.is_empty() || sid.len() > 64 || !sid.chars().all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_') {
            return Err(session(format!("invalid session id (alphanumerics, '-' and '_', <= 64 chars) · identifiant de session invalide : {}, alphanumériques, « - » et « _ », ≤ 64 caractères", sid)));
        }
        Ok(self.keys_dir.join(format!("{}.wrapped", sid)))
    }

    /// La clé de données d'une session : en cache, sinon déballée de sa clé voilée · a session's data key: cached, else unwrapped.
    fn sdk(&mut self, sid: &str) -> Result<[u8; 32], SessionError> {
        if let Some(k) = self.sdks.get(sid) {
            return Ok(*k);
        }
        let path = self.wrapped_path(sid)?;
        if !path.exists() {
            return Err(SessionError::KeyDestroyed(format!("no key for session {} (destroyed or never created) · aucune clé pour la session {} (détruite ou jamais créée)", sid, sid)));
        }
        let Some(kek) = self.kek else {
            return Err(session("the key store is locked · le magasin de clés est fermé"));
        };
        let blob = std::fs::read(&path).map_err(|e| format!("{} : {}", path.display(), e))?;
        if blob.len() != 12 + 32 + 16 {
            return Err(session(format!("wrapped key of {} is malformed · la clé voilée de {} est mal formée", sid, sid)));
        }
        let mut nonce = [0u8; 12];
        nonce.copy_from_slice(&blob[..12]);
        let sdk = chacha20poly1305_decrypt(&kek, &nonce, &blob[12..], sid.as_bytes())
            .map_err(|_| SessionError::KeyDestroyed(format!("the wrapped key of session {} does not open · la clé voilée de la session {} ne s'ouvre pas", sid, sid)))?;
        let sdk: [u8; 32] = sdk.try_into().map_err(|_| session(format!("wrapped key of {} is malformed · la clé voilée de {} est mal formée", sid, sid)))?;
        self.sdks.insert(sid.to_string(), sdk);
        Ok(sdk)
    }

    /// Scelle un enregistrement d'une sorte donnée · seals a record of a given kind.
    fn seal_record(&mut self, sid: &str, kind: &str, plaintext: &Value) -> Result<Value, SessionError> {
        let sdk = self.sdk(sid)?;
        let nonce = nonce12()?;
        let ct = chacha20poly1305_encrypt(&sdk, &nonce, canonical_json(plaintext).as_bytes(), &aad(sid, kind))?;
        Ok(Value::Obj(vec![
            ("sid".into(), Value::Str(sid.to_string())),
            ("nonce".into(), Value::Str(hex::encode(nonce))),
            ("ct".into(), Value::Str(hex::encode(ct))),
        ]))
    }

    /// Ouvre un enregistrement d'une sorte donnée · opens a record of a given kind.
    fn open_record(&mut self, rec: &Value, kind: &str) -> Result<Value, SessionError> {
        let sid = str_field(rec, "sid")?.to_string();
        let sdk = self.sdk(&sid)?;
        let nonce: [u8; 12] = hex_field(rec, "nonce")?.try_into().map_err(|_| session(format!("the nonce of session {} is not 12 bytes · le nonce de la session {} ne fait pas 12 octets", sid, sid)))?;
        let ct = hex_field(rec, "ct")?;
        let pt = chacha20poly1305_decrypt(&sdk, &nonce, &ct, &aad(&sid, kind))
            .map_err(|_| SessionError::KeyDestroyed(format!("the record of session {} does not open · l'enregistrement de la session {} ne s'ouvre pas", sid, sid)))?;
        let text = std::str::from_utf8(&pt).map_err(|_| session(format!("the record of session {} is not UTF-8 · l'enregistrement de la session {} n'est pas de l'UTF-8", sid, sid)))?;
        parse_json(text).map_err(|e| session(format!("the record of session {} is malformed ({}) · l'enregistrement de la session {} est mal formé ({})", sid, e, sid, e)))
    }

    /// Crée une session : sa clé naît au magasin, l'acte entre au journal · creates a session.
    pub fn create(&mut self, sid: Option<&str>, title: Option<&str>) -> Result<String, SessionError> {
        let generated = format!("s-{}", hex::encode(random_bytes(6)?));
        let sid = sid.unwrap_or(&generated).to_string();
        let path = self.wrapped_path(&sid)?;
        if path.exists() {
            return Err(session(format!("session {} already exists · la session {} existe déjà", sid, sid)));
        }
        if !self.unlocked() {
            self.unlock(None, None)?;
        }
        let sdk: [u8; 32] = random_bytes(32)?.try_into().map_err(|_| "SDK of 32 bytes · SDK de 32 octets".to_string())?;
        let nonce = nonce12()?;
        let kek = self.kek.ok_or_else(|| session("the key store is locked · le magasin de clés est fermé"))?;
        let sealed = chacha20poly1305_encrypt(&kek, &nonce, &sdk, sid.as_bytes())?;
        let mut wrapped = nonce.to_vec();
        wrapped.extend_from_slice(&sealed);
        let tmp = PathBuf::from(format!("{}.tmp", path.display()));
        write_private(&tmp, &wrapped, true)?;
        std::fs::rename(&tmp, &path).map_err(|e| format!("{} : {}", path.display(), e))?;
        crate::write::fsync_dir(&self.keys_dir);
        self.sdks.insert(sid.clone(), sdk);
        // le titre est un nom de fichier : il entre au journal SCELLÉ, comme les tours
        // the title is a file name: it enters the journal SEALED, like the turns
        let meta = self.seal_record(&sid, "meta", &Value::Obj(vec![
            ("title".into(), title.map(|t| Value::Str(t.to_string())).unwrap_or(Value::Null)),
            ("created_at".into(), Value::Str(now())),
        ]))?;
        let stream = format!("ai:{}", sid);
        self.j.lock().map_err(session)?;
        let r = self.j.append(
            "session.created",
            Value::Obj(vec![
                ("sid".into(), Value::Str(sid.clone())),
                ("key_fingerprint".into(), Value::Str(hex::encode(sha256(&wrapped))[..16].to_string())),
                ("meta".into(), meta),
            ]),
            &stream,
            None,
        );
        self.j.unlock();
        r?;
        Ok(sid)
    }

    /// Ajoute un tour (chiffré) ; rend le numéro de l'entrée · appends an (encrypted) turn; returns the entry's seq.
    pub fn append_turn(&mut self, sid: &str, role: &str, text: &str, meta: Option<Value>) -> Result<i64, SessionError> {
        if !ROLES.contains(&role) {
            return Err(session("role must be user, assistant, system or tool · le rôle vaut user, assistant, system ou tool"));
        }
        let rec = self.seal_record(sid, "turn", &Value::Obj(vec![
            ("role".into(), Value::Str(role.to_string())),
            ("text".into(), Value::Str(text.to_string())),
            ("meta".into(), meta.unwrap_or(Value::Obj(Vec::new()))),
            ("at".into(), Value::Str(now())),
        ]))?;
        self.append_session_entry(sid, "session.turn", rec)
    }

    /// Pose un bloc de reprise (chiffré) ; rend le numéro de l'entrée · lays an (encrypted) resume block.
    pub fn checkpoint(&mut self, sid: &str, state: Value) -> Result<i64, SessionError> {
        let rec = self.seal_record(sid, "checkpoint", &Value::Obj(vec![("state".into(), state), ("at".into(), Value::Str(now()))]))?;
        self.append_session_entry(sid, "session.checkpoint", rec)
    }

    fn append_session_entry(&mut self, sid: &str, type_: &str, rec: Value) -> Result<i64, SessionError> {
        let stream = format!("ai:{}", sid);
        self.j.lock().map_err(session)?;
        let r = self.j.append(type_, rec, &stream, None);
        self.j.unlock();
        Ok(r?.get("seq").and_then(|v| v.as_int()).unwrap_or(0))
    }

    /// Les tours déchiffrés d'une session, dans l'ordre · a session's decrypted turns, in order.
    pub fn read(&mut self, sid: &str) -> Result<Vec<Value>, SessionError> {
        let stream = format!("ai:{}", sid);
        self.j.lock().map_err(session)?;
        let entries = self.j.entries();
        self.j.unlock();
        let mut out = Vec::new();
        for obj in entries? {
            if obj.get("stream").and_then(|v| v.as_str()) == Some(&stream) && obj.get("type").and_then(|v| v.as_str()) == Some("session.turn") {
                let rec = obj.get("payload").cloned().unwrap_or(Value::Null);
                out.push(self.open_record(&rec, "turn")?);
            }
        }
        Ok(out)
    }

    /// Le titre d'une session — seulement magasin ouvert · a session's title — only with the store unlocked.
    pub fn title(&mut self, sid: &str) -> Result<Option<String>, SessionError> {
        if !self.unlocked() {
            return Ok(None);
        }
        let stream = format!("ai:{}", sid);
        self.j.lock().map_err(session)?;
        let entries = self.j.entries();
        self.j.unlock();
        for obj in entries? {
            if obj.get("stream").and_then(|v| v.as_str()) == Some(&stream) && obj.get("type").and_then(|v| v.as_str()) == Some("session.created") {
                if let Some(meta) = obj.get("payload").and_then(|p| p.get("meta")) {
                    let opened = self.open_record(meta, "meta")?;
                    return Ok(opened.get("title").and_then(|t| match t {
                        Value::Str(s) => Some(s.clone()),
                        _ => None,
                    }));
                }
                return Ok(None);
            }
        }
        Ok(None)
    }

    /// Rejoue la session depuis le journal et dit jusqu'où, à quel hachage — puis vérifie la chaîne.
    /// Replays the session from the journal, tells how far and at which hash — then verifies the chain.
    pub fn resume(&mut self, sid: &str) -> Result<Value, SessionError> {
        let stream = format!("ai:{}", sid);
        let mut turns = Vec::new();
        let mut state = Value::Null;
        let mut last_checkpoint_seq = 0i64;
        let (mut head_seq, mut head_hash) = (0i64, crate::write::ZERO.to_string());
        self.j.lock().map_err(session)?;
        let entries = self.j.entries();
        self.j.unlock();
        for obj in entries? {
            head_seq = obj.get("seq").and_then(|v| v.as_int()).unwrap_or(0);
            head_hash = obj.get("hash").and_then(|v| v.as_str()).unwrap_or(crate::write::ZERO).to_string();
            if obj.get("stream").and_then(|v| v.as_str()) != Some(&stream) {
                continue;
            }
            let type_ = obj.get("type").and_then(|v| v.as_str()).unwrap_or("");
            let payload = obj.get("payload").cloned().unwrap_or(Value::Null);
            match type_ {
                "session.turn" => turns.push(self.open_record(&payload, "turn")?),
                "session.checkpoint" => {
                    state = self.open_record(&payload, "checkpoint")?.get("state").cloned().unwrap_or(Value::Null);
                    last_checkpoint_seq = obj.get("seq").and_then(|v| v.as_int()).unwrap_or(0);
                }
                "session.key.destroyed" => {
                    let seq = obj.get("seq").and_then(|v| v.as_int()).unwrap_or(0);
                    return Err(SessionError::KeyDestroyed(format!("session {} was destroyed at seq {} · la session {} fut détruite à l'entrée {}", sid, seq, sid, seq)));
                }
                _ => {}
            }
        }
        let rep = self.j.verify().map_err(session)?;
        let verified = rep.ok && rep.head_seq == head_seq && rep.head_hash == head_hash;
        Ok(Value::Obj(vec![
            ("sid".into(), Value::Str(sid.to_string())),
            ("state".into(), state),
            ("turns".into(), Value::Arr(turns.clone())),
            ("turn_count".into(), Value::Int(turns.len() as i64)),
            ("last_checkpoint_seq".into(), Value::Int(last_checkpoint_seq)),
            ("replayed_to".into(), Value::Int(head_seq)),
            ("head_hash".into(), Value::Str(head_hash)),
            ("verified".into(), Value::Bool(verified)),
        ]))
    }

    /// Efface par destruction de clé : écrasement de zéros puis retrait, certificat au journal.
    /// Erases by key destruction: overwrite with zeros then removal, certificate to the journal.
    pub fn destroy(&mut self, sid: &str) -> Result<i64, SessionError> {
        let path = self.wrapped_path(sid)?;
        if !path.exists() {
            return Err(SessionError::KeyDestroyed(format!("no key for session {} (already destroyed or never created) · aucune clé pour la session {} (déjà détruite ou jamais créée)", sid, sid)));
        }
        let wrapped = std::fs::read(&path).map_err(|e| format!("{} : {}", path.display(), e))?;
        let fingerprint = hex::encode(sha256(&wrapped))[..16].to_string();
        let risk = erasure_risk(&self.keys_dir);
        // écrasement du matériel voilé, puis retrait · overwrite the wrapped material, then remove
        let mut fh = std::fs::OpenOptions::new().read(true).write(true).open(&path).map_err(|e| format!("{} : {}", path.display(), e))?;
        fh.write_all(&vec![0u8; wrapped.len()]).map_err(|e| format!("{} : {}", path.display(), e))?;
        fh.sync_all().map_err(|e| format!("{} : {}", path.display(), e))?;
        drop(fh);
        std::fs::remove_file(&path).map_err(|e| format!("{} : {}", path.display(), e))?;
        crate::write::fsync_dir(&self.keys_dir);
        self.sdks.remove(sid);
        // le certificat d'effacement : ce qui fut détruit, comment, et le risque de résidu lu sur le support même
        // the erasure certificate: what was destroyed, how, and the residue risk read on the very medium
        let certificate = Value::Obj(vec![
            ("sid".into(), Value::Str(sid.to_string())),
            ("key_fingerprint".into(), Value::Str(fingerprint)),
            ("method".into(), Value::Str(ERASURE_METHOD.to_string())),
            ("key_filesystem".into(), Value::Str(risk.filesystem)),
            ("residue_risk".into(), Value::Str(risk.residue.to_string())),
            ("bytes".into(), Value::Int(wrapped.len() as i64)),
            ("destroyed_at".into(), Value::Str(now())),
        ]);
        self.append_session_entry(sid, "session.key.destroyed", certificate)
    }

    /// Les métadonnées seules — jamais de clair (le titre vient si le magasin est ouvert) · metadata only — never plaintext (the title comes when the store is unlocked).
    pub fn list(&mut self) -> Result<Value, SessionError> {
        let mut out: BTreeMap<String, Vec<(String, Value)>> = BTreeMap::new();
        let mut names: Vec<String> = std::fs::read_dir(&self.keys_dir)
            .map_err(|e| format!("{} : {}", self.keys_dir.display(), e))?
            .flatten()
            .map(|e| e.file_name().to_string_lossy().into_owned())
            .collect();
        names.sort();
        for name in names {
            if let Some(sid) = name.strip_suffix(".wrapped") {
                out.insert(sid.to_string(), vec![("sid".into(), Value::Str(sid.to_string())), ("key".into(), Value::Str("present".into()))]);
            }
        }
        self.j.lock().map_err(session)?;
        let entries = self.j.entries();
        self.j.unlock();
        for obj in entries? {
            let stream = obj.get("stream").and_then(|v| v.as_str()).unwrap_or("");
            let Some(sid) = stream.strip_prefix("ai:") else { continue };
            let type_ = obj.get("type").and_then(|v| v.as_str()).unwrap_or("");
            let ts = obj.get("ts").cloned().unwrap_or(Value::Null);
            let rec = out.entry(sid.to_string()).or_insert_with(|| {
                vec![("sid".into(), Value::Str(sid.to_string())), ("key".into(), Value::Str(if type_ == "session.key.destroyed" { "destroyed" } else { "absent" }.into()))]
            });
            let bump = |rec: &mut Vec<(String, Value)>, key: &str| {
                let n = rec.iter().find(|(k, _)| k == key).and_then(|(_, v)| v.as_int()).unwrap_or(0);
                if let Some(slot) = rec.iter_mut().find(|(k, _)| k == key) {
                    slot.1 = Value::Int(n + 1);
                } else {
                    rec.push((key.to_string(), Value::Int(1)));
                }
            };
            match type_ {
                "session.created" => {
                    rec.push(("created_at".into(), ts));
                    rec.push(("title_sealed".into(), Value::Bool(true)));
                }
                "session.key.destroyed" => {
                    set(rec, "key", Value::Str("destroyed".into()));
                    rec.push(("destroyed_at".into(), ts));
                }
                "session.turn" => bump(rec, "turns"),
                "session.checkpoint" => bump(rec, "checkpoints"),
                _ => {}
            }
        }
        if self.unlocked() {
            let sids: Vec<String> = out.keys().cloned().collect();
            for sid in sids {
                let title = match self.title(&sid) {
                    Ok(t) => t.map(Value::Str).unwrap_or(Value::Null),
                    Err(SessionError::KeyDestroyed(_)) | Err(SessionError::Session(_)) => Value::Null,
                    Err(e) => return Err(e),
                };
                out.get_mut(&sid).map(|rec| rec.push(("title".into(), title)));
            }
        }
        Ok(Value::Arr(out.into_values().map(Value::Obj).collect()))
    }
}

fn read_up_to_32(path: &Path) -> Result<Vec<u8>, String> {
    use std::io::Read;
    let mut f = std::fs::File::open(path).map_err(|e| format!("{} : {}", path.display(), e))?;
    let mut buf = vec![0u8; 32];
    let mut filled = 0;
    while filled < 32 {
        let k = f.read(&mut buf[filled..]).map_err(|e| format!("{} : {}", path.display(), e))?;
        if k == 0 {
            break;
        }
        filled += k;
    }
    buf.truncate(filled);
    Ok(buf)
}

fn set(rec: &mut Vec<(String, Value)>, key: &str, v: Value) {
    if let Some(slot) = rec.iter_mut().find(|(k, _)| k == key) {
        slot.1 = v;
    } else {
        rec.push((key.to_string(), v));
    }
}

// ================================================================================== la ligne de commande · the command line

/// Ouvre le magasin : l'enveloppe en fichier, ou celle à phrase secrète (jamais en argument :
/// `--passphrase-file`, sinon une ligne sur l'entrée standard), ou un fichier d'enveloppe donné.
/// Unlocks the store: the file envelope, or the passphrase one (never an argument:
/// `--passphrase-file`, else a line on standard input), or a given envelope file.
fn unlock_store(store: &mut SessionStore, args: &Args) -> Result<(), SessionError> {
    if store.unlocked() {
        return Ok(());
    }
    if let Some(path) = args.get("--kek-file") {
        return store.unlock(None, Some(Path::new(path)));
    }
    match store.kek_source() {
        Some("passphrase") => {
            let pass = args.passphrase()?.ok_or_else(|| session("the key store is sealed by a passphrase: --passphrase-file is required · le magasin est scellé par une phrase secrète : --passphrase-file est exigé"))?;
            store.unlock(Some(&pass), None)
        }
        Some("file") => store.unlock(None, None),
        _ => Err(session("no key store: run init (or set an envelope) first · aucun magasin de clés : fonder le domicile (init --kek) d'abord")),
    }
}

/// Les sous-commandes `session …` : `create`, `turn`, `checkpoint`, `resume`, `destroy`, `list`.
/// The `session …` subcommands: `create`, `turn`, `checkpoint`, `resume`, `destroy`, `list`.
pub fn run_command(args: &Args) -> CmdResult {
    match run(args) {
        Ok((value, code)) => {
            crate::write::emit(&value);
            Ok(code)
        }
        Err(SessionCli::Usage(msg)) => Err(msg),
        Err(SessionCli::Fault(e)) => {
            crate::write::say(&format!("triade-rs: {}", e));
            Ok(std::process::ExitCode::from(e.exit_code()))
        }
    }
}

enum SessionCli {
    /// Une faute d'usage · a usage fault.
    Usage(String),
    /// Une faute de session, nommée, avec son code de sortie · a named session fault, with its exit code.
    Fault(SessionError),
}

impl From<String> for SessionCli {
    fn from(e: String) -> Self {
        SessionCli::Usage(e)
    }
}

impl From<&str> for SessionCli {
    fn from(e: &str) -> Self {
        SessionCli::Usage(e.to_string())
    }
}

impl From<crate::json::Error> for SessionCli {
    fn from(e: crate::json::Error) -> Self {
        SessionCli::Usage(e.to_string())
    }
}

impl From<SessionError> for SessionCli {
    fn from(e: SessionError) -> Self {
        SessionCli::Fault(e)
    }
}

fn run(args: &Args) -> Result<(Value, std::process::ExitCode), SessionCli> {
    let sub = args.sub.as_deref().ok_or("session demande une action : create, turn, checkpoint, resume, destroy, list · session needs an action: create, turn, checkpoint, resume, destroy, list")?;
    let home = args.home()?;
    let mut j = args.journal(&home)?;
    let mut store = SessionStore::new(&mut j)?;
    let mut code = std::process::ExitCode::SUCCESS;
    let r = match sub {
        "create" => {
            unlock_store(&mut store, args)?;
            let sid = store.create(args.get("--sid"), args.get("--title"))?;
            crate::write::say(&format!("session {} créée · session {} created", sid, sid));
            Value::Obj(vec![("sid".into(), Value::Str(sid))])
        }
        "turn" => {
            unlock_store(&mut store, args)?;
            let sid = args.need("--sid")?;
            let role = args.get_or("--role", "user");
            let text = args.need("--text")?;
            let meta = match args.get("--meta") {
                None => None,
                Some(t) => Some(parse_json(t)?),
            };
            let seq = store.append_turn(sid, role, text, meta)?;
            crate::write::say(&format!("tour de la session {} consigné à l'entrée {} · turn of session {} recorded at entry {}", sid, seq, sid, seq));
            Value::Obj(vec![("sid".into(), Value::Str(sid.to_string())), ("seq".into(), Value::Int(seq))])
        }
        "checkpoint" => {
            unlock_store(&mut store, args)?;
            let sid = args.need("--sid")?;
            let state = parse_json(args.need("--state")?)?;
            let seq = store.checkpoint(sid, state)?;
            crate::write::say(&format!("bloc de reprise de la session {} posé à l'entrée {} · resume block of session {} laid at entry {}", sid, seq, sid, seq));
            Value::Obj(vec![("sid".into(), Value::Str(sid.to_string())), ("seq".into(), Value::Int(seq))])
        }
        "resume" => {
            unlock_store(&mut store, args)?;
            let sid = args.need("--sid")?;
            let r = store.resume(sid)?;
            let to = r.get("replayed_to").and_then(|v| v.as_int()).unwrap_or(0);
            crate::write::say(&format!("session {} rejouée jusqu'à l'entrée {} · session {} replayed to entry {}", sid, to, sid, to));
            if !r.get("verified").map(|v| matches!(v, Value::Bool(true))).unwrap_or(false) {
                // le rapport se rend, le verdict se dit · the report is given, the verdict is told
                crate::write::say("le journal rejoué ne se vérifie pas · the replayed journal does not verify");
                code = std::process::ExitCode::from(1);
            }
            r
        }
        "destroy" => {
            let sid = args.need("--sid")?.to_string();
            let seq = store.destroy(&sid)?;
            crate::write::say(&format!("clé de la session {} détruite (entrée {}) · key of session {} destroyed (entry {})", sid, seq, sid, seq));
            Value::Obj(vec![("sid".into(), Value::Str(sid)), ("seq".into(), Value::Int(seq))])
        }
        "list" => {
            // les titres viennent quand le magasin s'ouvre (enveloppe en fichier) · titles come when the store opens (file envelope)
            let _ = unlock_store(&mut store, args);
            store.list()?
        }
        other => return Err(format!("action de session inconnue · unknown session action {}", other).into()),
    };
    drop(store);
    let torn = j.take_torn();
    if !torn.is_empty() {
        crate::write::say(&format!(
            "queue coupée retirée : {} octets rejetés · torn tail removed: {} bytes rejected",
            torn.iter().sum::<u64>(),
            torn.iter().sum::<u64>()
        ));
    }
    j.unlock();
    Ok((r, code))
}
