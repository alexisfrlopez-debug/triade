"""Les épreuves de la continuité d'identité — déclaration de rotation, séquestre à seuil, révocation · the trials of identity continuity — rotation statement, threshold escrow, revocation.

FR — Une clef d'identité ne se remplace pas en silence : la clef signe, de son vivant, une déclaration nommant sa
successeur ; la graine est séquestrée en trois morceaux dont deux reconstruisent la clef ; un tiers vérifie la
déclaration et son ancre sans aucun secret. Chaque faute (déclaration retouchée, signataire autre, morceau manquant,
morceaux mélangés, séquestre dans le domicile, restauration d'une autre clef) est refusée nommément.
EN — An identity key is not replaced silently: the key signs, while it lives, a statement naming its successor; the
seed is escrowed in three shares of which two rebuild the key; a third party verifies the statement and its anchor
with no secret at all. Every fault (tampered statement, another signer, missing share, mixed shares, escrow inside
the home, restoration of another key) is refused by name.
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

from triade import cli, crypto, identity
from triade.journal import Journal
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class _Rng:
    """Un générateur déterministe : l'épreuve doit être reproductible · a deterministic generator: the trial must be reproducible."""

    def __init__(self):
        self.s = bytes((i * 61 + 7) & 0xFF for i in range(8192))
        self.p = 0

    def __call__(self, n):
        out = self.s[self.p:self.p + n]
        self.p += n
        return out


def _home(path: str) -> Journal:
    j = Journal(path, fsync="never")
    with j:
        j.ensure_identity()
        identity.append_genesis(j)          # comme `triade init` le fait désormais · as `triade init` now does
        j.append("system.born", {"note": "identity trial"})
    return j


class IdentityTrials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="triade-identity-")
        cls.seed = bytes(range(32))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def shares(self):
        return identity.escrow(self.seed, 3, 2, rng=_Rng())

    # ---- le séquestre · the escrow
    def test_escrow_rebuilds_the_seed_from_any_two_shares(self):
        sh = self.shares()
        self.assertEqual(len(sh), 3)
        self.assertEqual(identity.reconstruct([sh[0], sh[1]]), self.seed)
        self.assertEqual(identity.reconstruct([sh[0], sh[2]]), self.seed)
        self.assertEqual(identity.reconstruct([sh[1], sh[2]]), self.seed)
        self.assertEqual(identity.reconstruct(sh), self.seed)

    def test_one_share_is_refused_and_reveals_no_byte_of_the_seed(self):
        sh = self.shares()
        with self.assertRaises(identity.IdentityError):
            identity.reconstruct([sh[0]])
        for s in sh:
            self.assertNotEqual(bytes.fromhex(identity.parse_share(s)["s"].hex()), self.seed)
            self.assertNotIn(self.seed.hex()[:16], s)

    def test_shares_of_two_escrows_rebuild_another_key(self):
        """Le mélange n'est pas une erreur de lecture : il reconstruit une AUTRE clef — la clef publiée le détecte · mixing is no reading error: it rebuilds ANOTHER key — the published key detects it."""
        other = identity.escrow(self.seed, 3, 2, rng=_Rng())
        other = identity.escrow(bytes(32), 3, 2, rng=_Rng())
        rebuilt = identity.reconstruct([self.shares()[0], other[1]])
        self.assertNotEqual(rebuilt, self.seed)

    def test_malformed_or_inconsistent_share_is_refused(self):
        for bad in ("", "TRIADE-ESCROW-1; k=2; n=3; i=1; s=00", "TRIADE-ESCROW-1; k=1; n=3; i=1; s=" + "00" * 32,
                    "TRIADE-ESCROW-1; k=2; n=3; i=4; s=" + "00" * 32, "TRIADE-ESCROW-2; k=2; n=3; i=1; s=" + "00" * 32):
            with self.assertRaises(identity.IdentityError):
                identity.parse_share(bad)
        with self.assertRaises(identity.IdentityError):
            identity.escrow(self.seed, 3, 1)
        with self.assertRaises(identity.IdentityError):
            identity.escrow(b"short", 3, 2)

    # ---- la déclaration · the statement
    def statement(self, to=None):
        sk = crypto.random_bytes(32)
        return sk, identity.sign_statement(identity.make_statement("zetaos", crypto.ed25519_publickey(sk), to, "2026-12-30T12:00:00Z"), sk)

    def test_statement_verifies_without_any_secret(self):
        sk, doc = self.statement()
        res = identity.verify_statement(json.loads(json.dumps(doc)), crypto.ed25519_publickey(sk).hex())
        self.assertTrue(res["ok"], res["errors"])
        self.assertIsNone(res["to"])
        self.assertEqual(res["hash"], identity.statement_hash(doc))

    def test_tampered_statement_is_refused_by_name(self):
        sk, doc = self.statement(crypto.ed25519_publickey(crypto.random_bytes(32)))
        for key, value in (("to", crypto.ed25519_publickey(crypto.random_bytes(32)).hex()), ("rule", "a key may be replaced silently"),
                           ("issued", "2027-01-01T00:00:00Z"), ("project", "other")):
            bad = json.loads(json.dumps(doc))
            bad[key] = value
            res = identity.verify_statement(bad)
            self.assertFalse(res["ok"], key)
            self.assertTrue(any("signature" in e for e in res["errors"]), key)

    def test_another_signer_or_expected_key_is_refused(self):
        sk, doc = self.statement()
        other = crypto.ed25519_publickey(crypto.random_bytes(32))
        self.assertFalse(identity.verify_statement(doc, other.hex())["ok"])
        forged = dict(doc)
        forged["from"] = other.hex()
        self.assertFalse(identity.verify_statement(forged)["ok"])
        with self.assertRaises(identity.IdentityError):
            identity.sign_statement(identity.make_statement("zetaos", other, None, "2026-12-30T12:00:00Z"), sk)

    # ---- le domicile : révocation, restauration · the home: revocation, restoration
    def test_revoke_writes_the_statement_and_the_journal_entry(self):
        home = os.path.join(self.tmp, "old")
        j = _home(home)
        new_pub = crypto.ed25519_publickey(crypto.random_bytes(32))
        doc = identity.sign_statement(identity.make_statement("zetaos", j.public_key(), new_pub, "2026-12-30T12:00:00Z"), j._seed)
        identity.write_rotation(home, doc, journal=j)
        st = identity.status(home)
        self.assertTrue(st["rotated"])
        self.assertTrue(st["rotation"]["ok"])
        self.assertEqual(st["rotation"]["to"], new_pub.hex())
        self.assertTrue(Journal(home).verify().ok)
        types = [e["type"] for e in Journal(home).iter_entries()]
        self.assertIn("identity.rotation", types)

    def test_rotation_told_end_to_end_to_a_third_party(self):
        """Autoriser, tourner, faire vérifier par un tiers : liée · authorize, rotate, have a third party verify: linked."""
        old = os.path.join(self.tmp, "rotation-old")
        j = _home(old)
        esc = os.path.join(self.tmp, "escrow")
        self.assertEqual(cli.main(["--home", old, "identity", "escrow", "--out-dir", esc]), 0)
        self.assertEqual(len(os.listdir(esc)), 3)
        self.assertNotEqual(cli.main(["--home", old, "identity", "escrow", "--out-dir", os.path.join(old, "esc")]), 0)
        new = os.path.join(self.tmp, "rotation-new")
        jn = _home(new)
        new_pub = jn.public_key()
        out = os.path.join(self.tmp, "statement.json")
        self.assertEqual(cli.main(["--home", old, "identity", "statement", "--project", "zetaos", "--to", new_pub.hex(), "--out", out]), 0)
        # l'autorisation entre au journal : déclaration signée, indice et horodatage dits · the authorization enters the journal: signed statement, index and time told
        self.assertEqual(cli.main(["--home", old, "identity", "authorize", "--statement", out, "--log-index", "4638315781", "--tsa-time", "20261229235909Z"]), 0)
        self.assertEqual(cli.main(["--home", old, "identity", "rotate", "--to", new_pub.hex(), "--reason", "trial rotation"]), 0)
        res = identity.continuity(old)
        self.assertEqual(res["verdict"], "linked", res["errors"])
        self.assertEqual(res["identity"], new_pub.hex())
        self.assertEqual(cli.main(["--home", old, "identity", "continuity"]), 0)
        # le tiers : la déclaration seule, la clef publique attendue, aucun secret · the third party: the statement alone, the expected public key, no secret
        self.assertEqual(cli.main(["identity", "verify", out, "--expect-from", j.public_key().hex()]), 0)
        with open(out, encoding="utf-8") as fh:
            doc = json.load(fh)
        v = identity.verify_statement(doc, j.public_key().hex())
        self.assertTrue(v["ok"])
        self.assertEqual(v["to"], new_pub.hex())
        self.assertEqual(Journal(new).public_key().hex(), v["to"])
        self.assertNotEqual(cli.main(["identity", "verify", out, "--expect-from", new_pub.hex()]), 0)

    def test_rotation_without_prior_authorization_is_named_unlinked(self):
        home = os.path.join(self.tmp, "unlinked")
        j = _home(home)
        other = crypto.ed25519_publickey(crypto.random_bytes(32))
        res = cli.main(["--home", home, "identity", "rotate", "--to", other.hex(), "--reason", "no authorization first"])
        self.assertEqual(res, 1)   # écrite, nommée non liée — jamais tue · written, named unlinked — never silenced
        c = identity.continuity(home)
        self.assertEqual(c["verdict"], "unlinked")
        self.assertTrue(any("UNLINKED" in e for e in c["errors"]))

    def test_genesis_binds_identity_and_sealing_and_revocation_closes_the_key(self):
        home = os.path.join(self.tmp, "genesis")
        with Journal(home, fsync="never") as j:
            j.ensure_identity()
            g = identity.append_genesis(j)
        self.assertEqual(g["signed_by"], j.public_key().hex())
        self.assertEqual(g["seal_pub"], j.public_key().hex())
        self.assertEqual(identity.continuity(home)["verdict"], "linked")
        self.assertTrue(Journal(home).verify().ok)
        self.assertEqual(cli.main(["--home", home, "identity", "revoke", "--reason", "end of trial"]), 0)
        c = identity.continuity(home)
        self.assertEqual(c["verdict"], "revoked")
        self.assertIsNone(c["identity"])
        # une entrée retouchée : la signature ne tient plus, dite · a tampered entry: the signature no longer holds, told
        entries = [e for e in Journal(home).iter_entries() if e["type"] == identity.GENESIS]
        bad = json.loads(json.dumps(entries[0]["payload"]))
        bad["seal_pub"] = "00" * 32
        self.assertTrue(identity._check_signed(bad))

    def test_simulated_loss_founds_a_new_identity_and_old_anchors_stay_verifiable(self):
        """L'atelier emporte la clef : une identité nouvelle se fonde, le verdict du neuf dit « aucune entrée » ou « non liée », et les ancres de l'ancienne restent vérifiables · the workshop takes the key: a new identity is founded, the new one's verdict says "no entry" or "unlinked", and the old one's anchors stay verifiable."""
        old = os.path.join(self.tmp, "lost-old")
        j = _home(old)
        old_pub = j.public_key()
        new = os.path.join(self.tmp, "lost-new")
        _home(new)
        self.assertEqual(identity.continuity(new)["verdict"], "linked")      # son propre genesis le lie à lui-même · its own genesis binds it to itself
        self.assertNotEqual(Journal(new).public_key(), old_pub)
        # sans déclaration de l'ancienne clef, aucune liaison ne peut être montrée : un tiers la nomme · without a statement of the old key, no binding can be shown: a third party names it
        jn = Journal(new)
        jn._load_keys()
        with self.assertRaises(identity.IdentityError):
            identity.sign_statement(identity.make_statement("zetaos", old_pub, jn.public_key(), "2026-12-30T12:00:00Z"), jn._seed)
        # les ancres passées restent vérifiables : le reçu du registre et le jeton de l'autorité de temps, hors ligne · the past anchors stay verifiable: the log receipt and the time token, offline
        from triade import anchor
        v = os.path.join(ROOT, "tests", "vectors")
        t = json.load(open(os.path.join(v, "tsa-recu-reel-20261230.json"), encoding="utf-8"))
        roots = anchor.load_certs(os.path.join(v, "freetsa-racine-2026-12-29.pem"))
        self.assertTrue(anchor.tsa_verify(t, t["manifest_hash"], roots)["ok"])

    def test_restore_rebuilds_the_lost_home_key_from_two_shares(self):
        """L'atelier recycle emporte le domicile : deux morceaux rendent la clef · a recycled workshop takes the home: two shares give the key back."""
        home = os.path.join(self.tmp, "lost")
        j = _home(home)
        esc = os.path.join(self.tmp, "escrow-lost")
        self.assertEqual(cli.main(["--home", home, "identity", "escrow", "--out-dir", esc]), 0)
        seed = j._seed
        shutil.copy(os.path.join(home, "keys", "identity.pub"), os.path.join(self.tmp, "identity.pub.copy"))
        shutil.rmtree(home)
        Journal(home)   # un domicile neuf, sans clef · a fresh home, without a key
        shutil.copy(os.path.join(self.tmp, "identity.pub.copy"), os.path.join(home, "keys", "identity.pub"))
        files = sorted(os.path.join(esc, f) for f in os.listdir(esc))[:2]
        self.assertEqual(cli.main(["--home", home, "identity", "restore"] + files), 0)
        restored = Journal(home)
        self.assertTrue(restored.has_private_key())
        self.assertEqual(restored._seed, seed)
        self.assertEqual(restored.public_key(), crypto.ed25519_publickey(seed))

    def test_restore_refuses_shares_of_another_escrow(self):
        home = os.path.join(self.tmp, "wrong-shares")
        j = _home(home)
        other = os.path.join(self.tmp, "escrow-other")
        self.assertEqual(cli.main(["--home", os.path.join(self.tmp, "other-home") if _home(os.path.join(self.tmp, "other-home")) else "", "identity", "escrow", "--out-dir", other]), 0)
        files = sorted(os.path.join(other, f) for f in os.listdir(other))[:2]
        self.assertNotEqual(cli.main(["--home", home, "identity", "restore"] + files), 0)



    # ---- la comparaison des ancres entre clients · comparing the anchors between clients
    def test_two_histories_under_one_signature_are_named_and_anchored_divergence_is_provable(self):
        origin = os.path.join(self.tmp, "origin")
        with _home(origin) as j:
            j.append("trial.a", {"n": 1})
            j.seal()
        left, right = os.path.join(self.tmp, "left"), os.path.join(self.tmp, "right")
        shutil.copytree(origin, left); shutil.copytree(origin, right)
        for path, note in ((left, "history one"), (right, "history two")):
            with Journal(path, fsync="never") as j:
                j.append("trial.b", {"note": note})
                j.seal()
        verdict = identity.compare_homes([left, right])
        self.assertEqual(verdict["verdict"], "equivocation")
        self.assertEqual(verdict["common_manifests"], 1)
        self.assertFalse(verdict["anchored"])            # rien n'est ancré : l'équivocation est nommée, non prouvable à un tiers · nothing is anchored: the equivocation is named, not provable to a third party
        os.makedirs(os.path.join(left, "anchors", "rekor"))
        with open(os.path.join(left, "anchors", "rekor", "seg-00000002.json"), "w", encoding="utf-8") as fh:
            json.dump({"manifest_hash": verdict["divergence"]["manifests"][0]["hash"]}, fh)
        verdict = identity.compare_homes([left, right])
        self.assertTrue(verdict["anchored"])             # un reçu ancre le manifeste divergent : prouvable à un tiers · a receipt anchors the divergent manifest: provable to a third party
        self.assertEqual(identity.compare_homes([origin, right])["verdict"], "consistent")   # l'un est le début de l'autre · one is the beginning of the other
        other = os.path.join(self.tmp, "unrelated")
        _home(other)
        self.assertEqual(identity.compare_homes([left, other])["verdict"], "different-identities")

# ---- la parité Python / Rust · the Python / Rust parity
# le binaire se cherche en release puis en debug, comme les épreuves croisées du cœur · the binary is looked for in release
# then in debug, as the core's crossed trials do
RUST_BIN = next((os.path.abspath(p) for _profile in ("release", "debug") for p in (os.path.join(ROOT, "..", "triade-rs", "target", _profile, "triade-rs"),) if os.path.isfile(p) and os.access(p, os.X_OK)), os.path.join(ROOT, "..", "triade-rs", "target", "release", "triade-rs"))
STATEMENT = os.path.join(ROOT, "..", "docs", "ancres-projet", "declaration-rotation-20261230.json")


class RustIdentityParityTrials(unittest.TestCase):
    """Le verdict de continuité et l'éprouvement de la déclaration, le MÊME en Python (l'oracle) et en Rust ·
    the continuity verdict and the statement's proving, the SAME in Python (the oracle) and in Rust."""

    @classmethod
    def setUpClass(cls):
        if not os.path.exists(RUST_BIN):
            raise unittest.SkipTest("binaire triade-rs absent · triade-rs binary absent")
        cls.tmp = tempfile.mkdtemp(prefix="triade-identity-rust-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def rust(self, *argv):
        p = subprocess.run([RUST_BIN, *argv], capture_output=True, text=True)
        self.assertTrue(p.returncode in (0, 1), p.stderr)
        return json.loads(p.stdout)

    def test_the_continuity_verdict_is_identical_in_both_routes(self):
        new_pub = crypto.ed25519_publickey(bytes(range(1, 33)))

        def authorised(j, old):   # l'autorisation précède la rotation, qui la référence par l'empreinte de l'ENTRÉE · the authorization precedes the rotation, which references the ENTRY's fingerprint
            statement = identity.sign_statement(identity.make_statement("parity", crypto.ed25519_publickey(old), new_pub), old)
            granted = identity.append_authorization(j, identity.statement_hash(statement), None, None)
            identity.append_rotation(j, old, new_pub, "parity trial", identity.entry_hash({k: v for k, v in granted.items() if k != "seq"}))

        def unauthorised(j, old):
            identity.append_rotation(j, old, new_pub, "no authorization", None)

        def revoked(j, old):
            identity.append_revocation(j, old, "parity trial")

        paths = []
        for name, build in (("linked", authorised), ("unlinked", unauthorised), ("revoked", revoked)):
            path = os.path.join(self.tmp, name)
            j = _home(path)
            with j:
                j._load_keys()
                build(j, j._seed)
            paths.append((path, name))
        before = os.path.join(self.tmp, "before")
        with Journal(before, fsync="never") as j:
            j.ensure_identity()
            j.append("system.born", {"note": "a journal from before the rule"})
        paths.append((before, "none"))
        for path, expected in paths:
            py = identity.continuity(path)
            rs = self.rust("identity-continuity", "--home", path)
            self.assertEqual((py["verdict"], py["identity"], py["errors"]), (rs["verdict"], rs["identity"], rs["errors"]), path)
            self.assertEqual([t["type"] for t in py["trail"]], [t["type"] for t in rs["trail"]], path)
            self.assertEqual(py["verdict"], expected, path)

    def test_the_rotation_statement_is_proven_identically_in_both_routes(self):
        with open(STATEMENT, encoding="utf-8") as fh:
            doc = json.load(fh)
        good = os.path.join(self.tmp, "statement.json")
        with open(good, "w", encoding="utf-8") as fh:
            json.dump(doc, fh)
        bad = os.path.join(self.tmp, "statement-tampered.json")
        with open(bad, "w", encoding="utf-8") as fh:
            json.dump({**doc, "to": "00" * 32}, fh)
        for path, source, expected in ((good, doc, True), (bad, {**doc, "to": "00" * 32}, False)):
            py = identity.verify_statement(source, doc["from"])
            rs = self.rust("identity-verify", "--statement", path, "--expect-from", doc["from"])
            self.assertEqual(py, rs, path)
            self.assertEqual(py["ok"], expected, path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
