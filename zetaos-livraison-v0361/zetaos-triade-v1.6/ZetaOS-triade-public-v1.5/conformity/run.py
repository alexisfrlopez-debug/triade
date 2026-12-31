"""La suite de conformité du format 2 — l'oracle partagé des implantations du cœur TRIADE.

    python3 conformity/run.py                     (depuis la racine du dépôt · from the repository root)

FR — Le format 2 est GELÉ (30/12/2026) : ces vecteurs sont le juge de paix. Toute implantation
du cœur — Python de référence, Rust de la branche agents, toute implantation tierce — doit
reproduire ces sorties octet pour octet et refuser ce qui est marqué refusé. Les vecteurs sont
figés : les régénérer ou les modifier serait trahir le gel ; une évolution du format donnera le
format 3 et une suite neuve. Une implantation qui échoue ici n'est pas une implantation du
format 2.

EN — Format 2 is FROZEN (30/12/2026): these vectors are the arbiter. Any implementation of the
core — the reference Python, the agents branch's Rust, any third-party one — must reproduce
these outputs byte for byte and refuse what is marked refused. The vectors are frozen:
regenerating or editing them would betray the freeze; an evolution of the format will yield
format 3 and a fresh suite. An implementation that fails here is not an implementation of
format 2.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "triade"))

from triade import crypto                    # noqa: E402
from triade.journal import PayloadError, canonical_json, entry_hash  # noqa: E402
from triade.merkle import inclusion_proof, root_of, verify_proof    # noqa: E402

VEC = os.path.join(ROOT, "conformity", "vectors")


def load(name):
    with open(os.path.join(VEC, name), encoding="utf-8") as fh:
        return json.load(fh)


def check_crypto(fail):
    v = load("crypto.json")
    for c in v["ed25519"]:
        seed, msg, sig = bytes.fromhex(c["seed_hex"]), bytes.fromhex(c["msg_hex"]), bytes.fromhex(c["sig_hex"])
        pub = bytes.fromhex(c["pub_hex"])
        if crypto.ed25519_publickey(seed) != pub:
            fail.append("ed25519 %s : clé publique · public key" % c["name"])
        if crypto.ed25519_sign(seed, msg) != sig:
            fail.append("ed25519 %s : signature" % c["name"])
        if not crypto.ed25519_verify(pub, msg, sig):
            fail.append("ed25519 %s : vérification · verification" % c["name"])
    a = v["aead"]
    out = crypto.aead_encrypt(bytes.fromhex(a["key_hex"]), bytes.fromhex(a["nonce_hex"]),
                              bytes.fromhex(a["plain_hex"]), bytes.fromhex(a["aad_hex"]))
    if out.hex() != a["cipher_and_tag_hex"]:
        fail.append("aead %s : chiffre ou étiquette · cipher or tag" % a["name"])
    if crypto.aead_decrypt(bytes.fromhex(a["key_hex"]), bytes.fromhex(a["nonce_hex"]), out,
                           bytes.fromhex(a["aad_hex"])) != bytes.fromhex(a["plain_hex"]):
        fail.append("aead %s : déchiffrement · decryption" % a["name"])
    for c in v["hkdf"]:
        okm = crypto.hkdf_sha256(bytes.fromhex(c["ikm_hex"]), bytes.fromhex(c["salt_hex"]),
                                 bytes.fromhex(c["info_hex"]), c["length"])
        if okm.hex() != c["okm_hex"]:
            fail.append("hkdf %s" % c["name"])


def check_jcs(fail):
    for c in load("jcs.json")["cases"]:
        if "refuse" in c:
            try:
                canonical_json(c["input"])
                fail.append("jcs %s : accepté à tort · wrongly accepted" % c["name"])
            except PayloadError:
                pass
        elif canonical_json(c["input"]) != c["canonical"]:
            fail.append("jcs %s : forme canonique divergente · diverging canonical form" % c["name"])


def check_domain_hash(fail):
    for c in load("domain-hash.json")["cases"]:
        data = bytes.fromhex(c["data_hex"]) if "data_hex" in c else c["data_utf8"].encode("utf-8")
        if crypto.domain_hash(c["tag"], data).hex() != c["sha256_hex"]:
            fail.append("domaine · domain %s" % c["tag"])


def check_merkle(fail):
    for c in load("merkle.json")["cases"]:
        leaves, root, p = c["leaves"], c["root"], c["proof"]
        if root_of(leaves).hex() != root:
            fail.append("merkle %s : racine · root" % c["name"])
        if inclusion_proof(leaves, p["index"]) != p["path"]:
            fail.append("merkle %s : chemin d'inclusion · inclusion path" % c["name"])
        if not verify_proof(leaves[p["index"]], p["path"], root):
            fail.append("merkle %s : preuve rejetée à tort · proof wrongly rejected" % c["name"])


def check_chain(fail):
    v = load("chain.json")
    prev = v["genesis_prev"]
    for e in v["entries"]:
        if e["prev"] != prev:
            fail.append("chaîne · chain seq %d : prev" % e["body"]["seq"])
        if entry_hash(e["prev"], e["body"]) != e["hash"]:
            fail.append("chaîne · chain seq %d : hachage · hash" % e["body"]["seq"])
        prev = e["hash"]


def check_adversarial(fail):
    """Les vecteurs adversariaux — écrits indépendamment de la référence, hors du gel · the adversarial vectors — written independently of the reference, outside the freeze."""
    path = os.path.join(ROOT, "conformity", "adversarial", "vectors.json")
    if not os.path.exists(path):
        fail.append("adversarial : vecteurs absents · vectors missing")
        return
    with open(path, encoding="utf-8") as fh:
        v = json.load(fh)
    for c in v["jcs"]:
        label = "adversarial jcs %s" % c["name"][:50]
        if "refuse" in c:
            try:
                canonical_json(c["input"])
                fail.append("%s : accepté à tort · wrongly accepted" % label)
            except PayloadError:
                pass
        elif canonical_json(c["input"]) != c["canonical"]:
            fail.append("%s : forme canonique divergente · diverging canonical form" % label)
    for c in v["merkle"]:
        got = verify_proof(c["leaf"], c["path"], c["root"])
        if got != (c["expect"] == "verify"):
            fail.append("adversarial merkle %s : %s attendu, %s · expected %s, got %s" % (c["name"][:50], c["expect"], "verify" if got else "refuse", c["expect"], "verify" if got else "refuse"))


def check_identity(fail):
    """Les domaines d'identité GELÉS du format 2, épinglés octet pour octet · format 2's FROZEN identity domains, pinned byte for byte.

    `triale-rotation-v1` et `triale-identity-entry-v1` portent une orthographe historique : signés dans la déclaration de rotation
    ancrée au registre et chez l'autorité de temps, les « corriger » casserait cette signature et diviserait les implantations.
    -----
    `triale-rotation-v1` and `triale-identity-entry-v1` carry a historical spelling: signed in the rotation statement anchored at
    the log and at the time authority, "correcting" them would break that signature and split the implementations.
    """
    from triade import identity
    v = load("identity.json")
    seed, pub = bytes.fromhex(v["seed_hex"]), None
    if identity.DOMAIN.hex() != v["statement_domain_hex"]:
        fail.append("identité : le domaine de la déclaration n'est pas celui gelé · identity: the statement domain is not the frozen one")
    if identity.ENTRY_DOMAIN.hex() != v["entry_domain_hex"]:
        fail.append("identité : le domaine des entrées n'est pas celui gelé · identity: the entry domain is not the frozen one")
    signed = identity.sign_statement(dict(v["statement"]), seed)
    if signed["signature"]["value"] != v["statement_sig_hex"]:
        fail.append("identité : signature de la déclaration · identity: statement signature")
    if signed["_type"] != v["statement_type"]:
        fail.append("identité : type de la déclaration · identity: statement type")
    body = {k: x for k, x in signed.items() if k != "signature"}
    if crypto.sha256(identity.DOMAIN + canonical_json(body).encode("utf-8")).hex() != v["statement_hash_hex"]:
        fail.append("identité : empreinte de la déclaration · identity: statement hash")
    if identity.verify_statement(signed, None)["ok"] is not True:
        fail.append("identité : la déclaration gelée ne vérifie pas · identity: the frozen statement does not verify")
    # la forme « corrigée » NE VÉRIFIE PAS · the "corrected" form DOES NOT VERIFY
    from_pub = bytes.fromhex(v["statement"]["from"])
    corrected = b"triade-rotation-v1\x00" + canonical_json(v["statement"]).encode("utf-8")
    if crypto.ed25519_verify(from_pub, corrected, bytes.fromhex(v["statement_sig_hex"])):
        fail.append("identité : la forme « corrigée » (triade-) vérifie à tort · identity: the 'corrected' form (triade-) wrongly verifies")
    entry = identity._signed(seed, {k: x for k, x in v["entry"].items() if k not in ("schema", "signed_by", "sig")})
    if entry["sig"] != v["entry_sig_hex"] or entry["signed_by"] != v["entry"]["signed_by"]:
        fail.append("identité : signature de l'entrée d'identité · identity: identity entry signature")
    if identity._check_signed({**v["entry"], "sig": v["entry_sig_hex"]}):
        fail.append("identité : l'entrée gelée ne tient pas · identity: the frozen entry does not hold")
    if crypto.sha256(identity.ENTRY_DOMAIN + canonical_json(v["entry"]).encode("utf-8")).hex() != v["entry_hash_hex"]:
        fail.append("identité : empreinte de l'entrée · identity: entry hash")
    corrected_entry = b"triade-identity-entry-v1\x00" + canonical_json(v["entry"]).encode("utf-8")
    if crypto.ed25519_verify(from_pub, corrected_entry, bytes.fromhex(v["entry_sig_hex"])):
        fail.append("identité : l'entrée sous la forme « corrigée » vérifie à tort · identity: the entry under the 'corrected' form wrongly verifies")


def run() -> list:
    fail = []
    check_adversarial(fail)
    check_crypto(fail)
    check_jcs(fail)
    check_domain_hash(fail)
    check_merkle(fail)
    check_chain(fail)
    check_identity(fail)
    return fail


if __name__ == "__main__":
    failures = run()
    if failures:
        print("CONFORMITÉ · CONFORMITY: %d échecs · failures" % len(failures))
        for f in failures:
            print("  -", f)
        sys.exit(1)
    print("conformité tenue : primitives, JSON canonique, domaines, Merkle, chaînage, domaines d'identité · conformity held: primitives, canonical JSON, domains, Merkle, chaining, identity domains")
    sys.exit(0)
