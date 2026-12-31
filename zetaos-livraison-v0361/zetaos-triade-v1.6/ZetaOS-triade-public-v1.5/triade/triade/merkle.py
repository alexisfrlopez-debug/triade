"""TRIADE v2 — l'arbre de Merkle d'un segment scellé · a sealed segment's Merkle tree.

Un manifeste signé porte la racine d'un arbre de Merkle bâti sur les hachages
des entrées du segment. Une preuve d'inclusion (O(log n) hachages) établit
qu'une entrée donnée vit dans un segment scellé et signé, SANS livrer le
segment : c'est la divulgation sélective — un auditeur vérifie l'acte d'un
agent sans lire le reste du journal.

Construction (format v2, voir SPEC-v2.md §2) :
  feuille_i = H_dom("merkle/leaf", octets(hachage de l'entrée i))
  nœud     = H_dom("merkle/node", gauche ‖ droite)
  niveau de longueur impaire : le dernier nœud est doublé (concaténé à lui-même)
  racine   = le seul nœud du dernier niveau ; segment vide : H_dom("merkle/empty", "")

A sealed segment's manifest carries the root of a Merkle tree built over the
entries' hashes. An inclusion proof (O(log n) hashes) establishes that one
entry lives in a sealed, signed segment WITHOUT delivering the segment: this
is selective disclosure — an auditor verifies one agent's act without reading
the rest of the journal.

Construction (format v2, see SPEC-v2.md §2):
  leaf_i = H_dom("merkle/leaf", bytes(hash of entry i))
  node   = H_dom("merkle/node", left ‖ right)
  a level of odd length: the last node is doubled (concatenated to itself)
  root   = the last level's single node; empty segment: H_dom("merkle/empty", "")
"""
from __future__ import annotations

import re

from . import crypto

LEAF = "merkle/leaf"
NODE = "merkle/node"
EMPTY = "merkle/empty"


class ProofError(Exception):
    """Preuve d'inclusion invalide · invalid inclusion proof."""


def leaf_hash(entry_hash_hex: str) -> bytes:
    """La feuille d'un hachage d'entrée — 64 caractères hexadécimaux exigés, rien d'autre n'est une feuille · the leaf of an entry hash — 64 hexadecimal characters required, nothing else is a leaf."""
    if not isinstance(entry_hash_hex, str) or not re.fullmatch(r"[0-9a-f]{64}", entry_hash_hex):
        raise ValueError("leaf: an entry hash is 64 lowercase hexadecimal characters · feuille : un hachage d'entrée fait 64 caractères hexadécimaux minuscules")
    return crypto.domain_hash(LEAF, bytes.fromhex(entry_hash_hex))


def node_hash(left: bytes, right: bytes) -> bytes:
    return crypto.domain_hash(NODE, left + right)


def empty_root() -> bytes:
    return crypto.domain_hash(EMPTY, b"")


def root_of(entry_hashes: list[str]) -> bytes:
    """La racine de l'arbre des hachages d'entrées (dans l'ordre du segment)."""
    if not entry_hashes:
        return empty_root()
    level = [leaf_hash(h) for h in entry_hashes]
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [node_hash(level[i], level[i + 1]) for i in range(0, len(level), 2)]
    return level[0]


def inclusion_proof(entry_hashes: list[str], index: int) -> list[dict]:
    """Le chemin de la feuille `index` à la racine · the path from leaf `index` to the root."""
    if not 0 <= index < len(entry_hashes):
        raise ProofError("index %d outside a segment of %d entries" % (index, len(entry_hashes)))
    level = [leaf_hash(h) for h in entry_hashes]
    path: list[dict] = []
    i = index
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        sib = i ^ 1
        side = "R" if sib > i else "L"
        path.append({"side": side, "hash": level[sib].hex()})
        level = [node_hash(level[k], level[k + 1]) for k in range(0, len(level), 2)]
        i //= 2
    return path


def verify_proof(entry_hash_hex: str, path: list[dict], root_hex: str) -> bool:
    """Recalcule la racine depuis la feuille et compare · recomputes the root from the leaf."""
    try:
        h = leaf_hash(entry_hash_hex)
        for step in path:
            sib = bytes.fromhex(step["hash"])
            h = node_hash(h, sib) if step["side"] == "R" else node_hash(sib, h)
        return crypto.constant_time_eq(h.hex(), root_hex)
    except (KeyError, TypeError, ValueError):
        return False


__all__ = ["leaf_hash", "node_hash", "empty_root", "root_of", "inclusion_proof", "verify_proof", "ProofError", "LEAF", "NODE", "EMPTY"]
