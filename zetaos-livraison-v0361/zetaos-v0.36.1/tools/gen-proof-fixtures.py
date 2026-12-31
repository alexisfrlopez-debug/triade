"""Écrit les vecteurs gelés de la preuve d'inclusion — par la référence Python, l'oracle.
Writes the inclusion proof's frozen vectors — by the Python reference, the oracle.

Usage (racine du dépôt · repository root) : python3 -I tools/gen-proof-fixtures.py <dossier de sortie · output folder>

FR — Un journal de trois segments (3, 2, 2 entrées : deux scellés, le dernier ouvert), écrit par la référence sous une graine
d'essai publique (retirée ensuite). Cinq preuves (les entrées des segments scellés), telles que la référence les produit ; les
refus de la référence pour une entrée hors segment scellé ; douze preuves retouchées de toutes les façons qu'une preuve peut
l'être (charge retouchée, clef qui n'est pas la bonne, signature retirée ou qui ne se décode pas, hachage de manifeste retouché,
pas de chemin retouché ou absent, manifeste absent ou sans son précédent, entrée absente ou privée d'un champ) et le genre de
leurs fautes, tel que la référence les nomme. Le Rust doit produire les mêmes preuves et rendre les mêmes genres.
EN — A journal of three segments (3, 2, 2 entries: two sealed, the last open), written by the reference under a public trial
seed (removed afterwards). Five proofs (the sealed segments' entries) as the reference produces them; the reference's refusals
for an entry outside a sealed segment; twelve proofs retouched every way a proof can be (a retouched payload, the key that is not
the right one, a signature removed or that does not decode, a retouched manifest hash, a retouched or absent path, an absent
manifest or one without its predecessor, an absent entry or one stripped of a field) and the kind of their faults, as the
reference names them. The Rust must produce the same proofs and return the same kinds.
Aucune clef privée ne demeure dans le domicile gelé. · No private key remains in the frozen home.
"""
import copy
import json
import os
import shutil
import sys

ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "triade"))
sys.path.insert(0, os.path.join(ROOT, "triade", "tests"))
from triade import crypto  # noqa: E402
from triade.journal import Journal, JournalError, canonical_json  # noqa: E402
from test_differential import _kind  # noqa: E402  (le classifieur des genres, le même que le harnais différentiel · the kinds' classifier, the differential harness' own)

OUT = os.path.abspath(sys.argv[1])
HOME = os.path.join(OUT, "home")
SEED = bytes(range(32))        # une graine d'essai publique · a public trial seed
OTHER = bytes(range(1, 33))    # une autre graine d'essai : la clef qui n'est pas la bonne · another trial seed: the key that is not the right one
PLAN = (3, 2, 2)               # deux segments scellés, le dernier ouvert · two sealed segments, the last open
SEALED = sum(PLAN[:-1])        # les cinq entrées qu'une preuve peut livrer · the five entries a proof can disclose


def payload(i):
    return {"tool": "web.search", "query": "proof trial %d" % i, "result_count": i} if i % 2 == 0 else {"text": "note %d" % i, "lang": "fr"}


def strip(home):
    """Ni graine ni verrou ne demeurent · neither seed nor lock remains."""
    for f in os.listdir(os.path.join(home, "keys")):
        if f != "identity.pub":
            os.remove(os.path.join(home, "keys", f))
    lock = os.path.join(home, "journal", ".lock")
    if os.path.exists(lock):
        os.remove(lock)


def flip_hex(text):
    """Bascule un chiffre hexadécimal au milieu · flips one hexadecimal digit in the middle."""
    i = len(text) // 2
    return text[:i] + ("1" if text[i] == "0" else "0") + text[i + 1:]


shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
os.makedirs(HOME)
with Journal(HOME, fsync="never") as j:
    j.ensure_identity()
with open(os.path.join(HOME, "keys", "identity.seed"), "wb") as fh:
    fh.write(SEED)
os.chmod(os.path.join(HOME, "keys", "identity.seed"), 0o600)
with open(os.path.join(HOME, "keys", "identity.pub"), "wb") as fh:
    fh.write(crypto.ed25519_publickey(SEED))
i = 0
with Journal(HOME, fsync="never") as j:
    for k, n in enumerate(PLAN):
        for _ in range(n):
            j.append("act" if i % 2 == 0 else "note", payload(i), stream="system")
            i += 1
        if k < len(PLAN) - 1:
            j.seal()

pub = crypto.ed25519_publickey(SEED)
other_pub = crypto.ed25519_publickey(OTHER)
with Journal(HOME, fsync="never") as j:
    proofs = {str(seq): j.proof(seq) for seq in range(1, SEALED + 1)}
    refused = {}
    for seq in (0, SEALED + 1, SEALED + 2, SEALED + 9):
        try:
            j.proof(seq)
            refused[str(seq)] = None
        except JournalError as exc:
            refused[str(seq)] = str(exc)

cases = []


def case(name, proof, key, key_name="home"):
    """Le verdict de l'oracle, sous la clef dite : « home » — celle du domicile ; « other » — une clef qui n'est pas la bonne ·
    the oracle's verdict, under the said key: "home" — the home's; "other" — a key that is not the right one."""
    rep = Journal.verify_proof(proof, key)
    cases.append({"name": name, "proof": proof, "key": key_name, "kinds": sorted(_kind(e) for e in rep.errors)})


def retouch(name, edit, key=pub):
    p = copy.deepcopy(proofs["2"])
    edit(p)
    case(name, p, key)


for seq in range(1, SEALED + 1):
    case("valid-%d" % seq, copy.deepcopy(proofs[str(seq)]), pub)
retouch("payload-retouched", lambda p: p["entry"]["payload"].__setitem__("text", "retouched"))
case("wrong-key", copy.deepcopy(proofs["2"]), other_pub, "other")
retouch("sig-removed", lambda p: p["manifest"].__delitem__("sig"))
retouch("sig-not-a-string", lambda p: p["manifest"].__setitem__("sig", 123))
retouch("sig-not-hex", lambda p: p["manifest"].__setitem__("sig", "zz"))
retouch("manifest-hash-retouched", lambda p: p["manifest"].__setitem__("hash", flip_hex(p["manifest"]["hash"])))
retouch("path-step-retouched", lambda p: p["merkle_path"][0].__setitem__("hash", flip_hex(p["merkle_path"][0]["hash"])))
retouch("path-absent", lambda p: p.__delitem__("merkle_path"))
retouch("manifest-absent", lambda p: p.__delitem__("manifest"))
retouch("prev-manifest-absent", lambda p: p["manifest"].__delitem__("prev_manifest"))
retouch("entry-absent", lambda p: p.__delitem__("entry"))
retouch("entry-field-absent", lambda p: p["entry"].__delitem__("payload"))
assert len(cases) == SEALED + 12, len(cases)

vectors = {
    "_lisez_moi": {
        "fr": "Les vecteurs gelés de la preuve d'inclusion, écrits une fois par la référence Python (`tools/gen-proof-fixtures.py`, graine d'essai publique, "
              "graine retirée) : `proofs` — la preuve de chacune des cinq entrées des segments scellés du domicile `home` ; `refused` — le refus de la référence "
              "pour une entrée hors segment scellé ; `cases` — des preuves retouchées et le genre de leurs fautes (`kinds`, le classifieur du harnais "
              "différentiel), sous la clef dite (`key` : « home » — `pubkey`, celle du domicile ; « other » — `other_pubkey`, une clef qui n'est pas la bonne). "
              "Les deux implantations produisent ces preuves et rendent ces genres.",
        "en": "The inclusion proof's frozen vectors, written once by the Python reference (`tools/gen-proof-fixtures.py`, public trial seed, seed removed): "
              "`proofs` — the proof of each of the five entries of the home `home`'s sealed segments; `refused` — the reference's refusal for an entry "
              "outside a sealed segment; `cases` — retouched proofs and the kind of their faults (`kinds`, the differential harness' classifier), under "
              "the said key (`key`: \"home\" — `pubkey`, the home's; \"other\" — `other_pubkey`, a key that is not the right one). Both implementations "
              "produce these proofs and return these kinds.",
    },
    "pubkey": pub.hex(),
    "other_pubkey": other_pub.hex(),
    "plan": list(PLAN),
    "proofs": proofs,
    "refused": refused,
    "cases": cases,
}
with open(os.path.join(OUT, "vectors.json"), "w", encoding="utf-8") as fh:
    json.dump(vectors, fh, indent=1, sort_keys=True, ensure_ascii=False)
    fh.write("\n")
strip(HOME)

for seq in range(1, SEALED + 1):
    p = proofs[str(seq)]
    print("proof %-2d seg %d path %d pas · steps · %s" % (seq, p["seg"], len(p["merkle_path"]), canonical_json(p)[:60]))
for seq, msg in sorted(refused.items(), key=lambda kv: int(kv[0])):
    print("refuse %-2d %s" % (int(seq), msg))
for c in cases:
    print("case   %-26s %s" % (c["name"], c["kinds"]))
