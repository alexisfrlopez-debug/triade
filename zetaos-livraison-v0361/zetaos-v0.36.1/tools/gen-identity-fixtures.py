"""Écrit les domiciles d'identité gelés — par la référence Python, l'oracle — et le verdict attendu de chacun.
Writes the frozen identity homes — by the Python reference, the oracle — and each one's expected verdict.

Usage (racine du dépôt · repository root) : python3 -I tools/gen-identity-fixtures.py <dossier de sortie · output folder>

Aucune clef privée n'entre dans un domicile gelé : la graine est retirée, seule `keys/identity.pub` demeure.
No private key enters a frozen home: the seed is removed, only `keys/identity.pub` remains.
La clef d'identité de chaque domicile est une graine d'essai publique (trois graines fixes), jamais une clef du projet.
Each home's identity key is a public trial seed (three fixed seeds), never a project key.
"""
import json
import os
import shutil
import stat
import sys

sys.path.insert(0, os.path.join(os.getcwd(), "triade"))   # le paquet de la référence, depuis la racine du dépôt · the reference's package, from the repository root
from triade import crypto, identity  # noqa: E402
from triade.journal import Journal  # noqa: E402

OUT = os.path.abspath(sys.argv[1])
SEED_A, SEED_B, SEED_C = bytes(range(32)), bytes(range(32, 64)), bytes(range(64, 96))   # trois graines d'essai publiques · three public trial seeds
PUB = {s: crypto.ed25519_publickey(s) for s in (SEED_A, SEED_B, SEED_C)}
ISSUED = "2026-12-30T12:00:00Z"


def genesis_by(j, seed):
    j.append(identity.GENESIS, identity._signed(seed, identity.genesis_payload(PUB[seed], ISSUED)), stream="system")


def acts(j):
    j.append("act", {"tool": "web.search", "query": "TRIADE journal", "result_count": 7})
    j.append("note", {"text": "trois sources résumées", "lang": "fr"})


def statement_hash_a_to_b():
    return identity.statement_hash(identity.sign_statement(identity.make_statement("zetaos", PUB[SEED_A], PUB[SEED_B], ISSUED), SEED_A))


def authorize(j):
    """Une autorisation de la clef courante (A), comme la commande `identity authorize` l'écrit · an authorization by the current key (A), as the `identity authorize` command writes it."""
    identity.append_authorization(j, statement_hash_a_to_b(), None, None)
    payloads = [e["payload"] for e in j.iter_entries() if e["type"] == identity.AUTHORIZATION]
    return identity.entry_hash(payloads[-1])


def build(name, scenario):
    home = os.path.join(OUT, name)
    shutil.rmtree(home, ignore_errors=True)
    os.makedirs(home)
    with Journal(home, fsync="never") as j:
        j.ensure_identity()
    # la clef d'essai A devient celle du domicile · the trial key A becomes the home's
    kdir = os.path.join(home, "keys")
    with open(os.path.join(kdir, "identity.seed"), "wb") as fh:
        fh.write(SEED_A)
    os.chmod(os.path.join(kdir, "identity.seed"), 0o600)
    with open(os.path.join(kdir, "identity.pub"), "wb") as fh:
        fh.write(PUB[SEED_A])
    with Journal(home, fsync="never") as j:
        scenario(j)
    # ni graine ni verrou ne demeurent · neither seed nor lock remains
    for f in os.listdir(kdir):
        if f != "identity.pub":
            os.remove(os.path.join(kdir, f))
    lock = os.path.join(home, "journal", ".lock")
    if os.path.exists(lock):
        os.remove(lock)
    return home


def record(home):
    """Le verdict de l'oracle, lu sur le domicile tel qu'il sera gelé · the oracle's verdict, read on the home as it will be frozen."""
    expected = identity.continuity(home)
    with open(os.path.join(home, "expected.json"), "w", encoding="utf-8") as fh:
        json.dump(expected, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    return expected


def s_none(j):
    acts(j)


def s_linked_genesis(j):
    identity.append_genesis(j)
    acts(j)


def s_linked_rotation(j):
    identity.append_genesis(j)
    acts(j)
    h = authorize(j)
    identity.append_rotation(j, SEED_A, PUB[SEED_B], "trial", h)
    acts(j)


def s_unlinked_rotation_without_authorization(j):
    identity.append_genesis(j)
    identity.append_rotation(j, SEED_A, PUB[SEED_B], "trial", None)


def s_unlinked_rotation_unknown_authorization(j):
    identity.append_genesis(j)
    identity.append_rotation(j, SEED_A, PUB[SEED_B], "trial", "00" * 32)


def s_unlinked_rotation_by_another_key(j):
    identity.append_genesis(j)
    h = authorize(j)
    identity.append_rotation(j, SEED_C, PUB[SEED_B], "trial", h)


def s_revoked(j):
    identity.append_genesis(j)
    identity.append_revocation(j, SEED_A, "trial")


def s_revoked_after_rotation(j):
    identity.append_genesis(j)
    h = authorize(j)
    identity.append_rotation(j, SEED_A, PUB[SEED_B], "trial", h)
    identity.append_revocation(j, SEED_B, "trial")


def s_unlinked_revocation_by_another_key(j):
    identity.append_genesis(j)
    identity.append_revocation(j, SEED_B, "trial")


def s_unlinked_second_genesis(j):
    identity.append_genesis(j)
    genesis_by(j, SEED_B)


def s_unlinked_rotation_before_genesis(j):
    identity.append_rotation(j, SEED_A, PUB[SEED_B], "trial", None)


def s_unlinked_authorization_by_another_key(j):
    identity.append_genesis(j)
    h = authorize(j)
    forged = identity._signed(SEED_C, identity.authorization_payload(statement_hash_a_to_b(), None, None, ISSUED))
    j.append(identity.AUTHORIZATION, forged, stream="system")
    identity.append_rotation(j, SEED_A, PUB[SEED_B], "trial", h)


def s_unlinked_authorization_cleared_by_rotation(j):
    identity.append_genesis(j)
    h = authorize(j)
    identity.append_rotation(j, SEED_A, PUB[SEED_B], "trial", h)
    identity.append_rotation(j, SEED_B, PUB[SEED_C], "trial-again", h)


def s_unlinked_genesis_signature_broken(j):
    entry = identity._signed(SEED_A, identity.genesis_payload(PUB[SEED_A], ISSUED))
    entry["sig"] = entry["sig"][:-1] + ("0" if entry["sig"][-1] != "0" else "1")
    j.append(identity.GENESIS, entry, stream="system")


def s_linked_two_segments(j):
    identity.append_genesis(j)
    acts(j)
    j.seal()
    h = authorize(j)
    identity.append_rotation(j, SEED_A, PUB[SEED_B], "trial", h)
    acts(j)
    j.seal()


def s_linked_journal_altered(j):
    s_linked_rotation(j)
    j.seal()


SCENARIOS = [
    ("none", s_none),
    ("linked-genesis", s_linked_genesis),
    ("linked-rotation", s_linked_rotation),
    ("linked-two-segments", s_linked_two_segments),
    ("revoked", s_revoked),
    ("revoked-after-rotation", s_revoked_after_rotation),
    ("unlinked-rotation-without-authorization", s_unlinked_rotation_without_authorization),
    ("unlinked-rotation-unknown-authorization", s_unlinked_rotation_unknown_authorization),
    ("unlinked-rotation-by-another-key", s_unlinked_rotation_by_another_key),
    ("unlinked-rotation-before-genesis", s_unlinked_rotation_before_genesis),
    ("unlinked-revocation-by-another-key", s_unlinked_revocation_by_another_key),
    ("unlinked-second-genesis", s_unlinked_second_genesis),
    ("unlinked-authorization-by-another-key", s_unlinked_authorization_by_another_key),
    ("unlinked-authorization-cleared-by-rotation", s_unlinked_authorization_cleared_by_rotation),
    ("unlinked-genesis-signature-broken", s_unlinked_genesis_signature_broken),
    ("linked-journal-altered", s_linked_journal_altered),
]

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
for name, scenario in SCENARIOS:
    home = build(name, scenario)
    if name == "linked-journal-altered":
        # un octet d'un acte (le « 7 » de result_count), dans le segment scellé · one byte of an act (the "7" of result_count), in the sealed segment
        seg = os.path.join(home, "journal", "seg-00000001.jl")
        os.chmod(seg, 0o644)
        data = open(seg, "rb").read()
        i = next(i for i, b in enumerate(data) if b == ord("7"))
        with open(seg, "wb") as fh:
            fh.write(data[:i] + b"8" + data[i + 1:])
        os.chmod(seg, 0o444)
    e = record(home)
    print("%-46s %-9s identity=%s faults=%d trail=%d journal_verified=%s" % (name, e["verdict"], (e["identity"] or "none")[:8], len(e["errors"]), len(e["trail"]), e["journal_verified"]))
