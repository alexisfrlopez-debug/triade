//! L'arbre de Merkle d'un segment scellé · a sealed segment's Merkle tree.
//!
//!   feuille_i = H_dom("merkle/leaf", octets(hachage de l'entrée i))
//!   nœud     = H_dom("merkle/node", gauche ‖ droite)
//!   niveau de longueur impaire : le dernier nœud est doublé
//!   racine   = le seul nœud du dernier niveau ; segment vide : H_dom("merkle/empty", "")

use crate::primitives::domain_hash;
use std::collections::HashMap;

pub const LEAF: &str = "merkle/leaf";
pub const NODE: &str = "merkle/node";
pub const EMPTY: &str = "merkle/empty";

/// Une faute de preuve · a proof fault.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ProofError(pub String);

fn decode_hex64(s: &str) -> Result<[u8; 32], ProofError> {
    let bytes = hex::decode(s).map_err(|_| ProofError(format!("hash is not hexadecimal: {}", s)))?;
    if bytes.len() != 32 {
        return Err(ProofError(format!("hash of {} bytes, 32 expected", bytes.len())));
    }
    let mut out = [0u8; 32];
    out.copy_from_slice(&bytes);
    Ok(out)
}

/// `H_dom("merkle/leaf", octets(hachage))` · the leaf hash.
pub fn leaf_hash(entry_hash_hex: &str) -> Result<[u8; 32], ProofError> {
    Ok(domain_hash(LEAF, &decode_hex64(entry_hash_hex)?))
}

/// `H_dom("merkle/node", gauche ‖ droite)` · the node hash.
pub fn node_hash(left: &[u8; 32], right: &[u8; 32]) -> [u8; 32] {
    let mut data = Vec::with_capacity(64);
    data.extend_from_slice(left);
    data.extend_from_slice(right);
    domain_hash(NODE, &data)
}

/// La racine d'un segment vide · the root of an empty segment.
pub fn empty_root() -> [u8; 32] {
    domain_hash(EMPTY, b"")
}

/// La racine de l'arbre des hachages d'entrées, dans l'ordre du segment.
/// The root of the tree over the entries' hashes, in segment order.
pub fn root_of(entry_hashes: &[String]) -> Result<[u8; 32], ProofError> {
    if entry_hashes.is_empty() {
        return Ok(empty_root());
    }
    let mut level: Vec<[u8; 32]> = entry_hashes.iter().map(|h| leaf_hash(h)).collect::<Result<_, _>>()?;
    while level.len() > 1 {
        if level.len() % 2 == 1 {
            let last = *level.last().expect("non-empty");
            level.push(last);
        }
        level = level.chunks(2).map(|pair| node_hash(&pair[0], &pair[1])).collect();
    }
    Ok(level[0])
}

/// Un pas du chemin · one step of the path.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Step {
    pub side: Side,
    pub hash: [u8; 32],
}

/// De quel côté vit le frère · where the sibling lives.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Left,
    Right,
}

/// Le chemin de la feuille `index` à la racine · the path from leaf `index` to the root.
pub fn inclusion_proof(entry_hashes: &[String], index: usize) -> Result<Vec<Step>, ProofError> {
    if index >= entry_hashes.len() {
        return Err(ProofError(format!("index {} outside a segment of {} entries", index, entry_hashes.len())));
    }
    let mut level: Vec<[u8; 32]> = entry_hashes.iter().map(|h| leaf_hash(h)).collect::<Result<_, _>>()?;
    let mut path = Vec::new();
    let mut i = index;
    while level.len() > 1 {
        if level.len() % 2 == 1 {
            let last = *level.last().expect("non-empty");
            level.push(last);
        }
        let sib = i ^ 1;
        path.push(Step { side: if sib > i { Side::Right } else { Side::Left }, hash: level[sib] });
        level = level.chunks(2).map(|pair| node_hash(&pair[0], &pair[1])).collect();
        i /= 2;
    }
    Ok(path)
}

/// Recalcule la racine depuis la feuille et compare en temps constant.
/// Recomputes the root from the leaf and compares in constant time.
pub fn verify_proof(entry_hash_hex: &str, path: &[Step], root_hex: &str) -> bool {
    let (Ok(mut h), Ok(root)) = (leaf_hash(entry_hash_hex), decode_hex64(root_hex)) else {
        return false;
    };
    for step in path {
        h = match step.side {
            Side::Right => node_hash(&h, &step.hash),
            Side::Left => node_hash(&step.hash, &h),
        };
    }
    crate::primitives::constant_time_eq(&h, &root)
}

/// Construit un pas depuis `{"side": "R", "hash": "…"}` (la forme du journal).
/// Builds a step from `{"side": "R", "hash": "…"}` (the journal's form).
pub fn step_from_value(v: &crate::json::Value) -> Result<Step, ProofError> {
    let side = match v.get("side").and_then(|s| s.as_str()) {
        Some("R") => Side::Right,
        Some("L") => Side::Left,
        _ => return Err(ProofError("step without a valid side".into())),
    };
    let hash = v.get("hash").and_then(|h| h.as_str()).ok_or_else(|| ProofError("step without a hash".into()))?;
    Ok(Step { side, hash: decode_hex64(hash)? })
}

/// La racine de plusieurs segments, par numéro · the roots of several segments, by number.
pub fn roots_by_segment(leaves: &HashMap<i64, Vec<String>>) -> Result<HashMap<i64, [u8; 32]>, ProofError> {
    let mut out = HashMap::new();
    for (seg, hashes) in leaves {
        out.insert(*seg, root_of(hashes)?);
    }
    Ok(out)
}
