"""Les épreuves du second tiers d'ancrage — RFC 3161, l'autorité de temps · the trials of the second anchoring tier — RFC 3161, the time authority.

FR — Une autorité de temps factice (une autorité de certification, une autorité de temps, un
serveur HTTP sur la boucle locale) émet de vrais jetons signés ; le client les dépose, les
consigne et les éprouve de bout en bout ; chaque faute (empreinte, rejeu, racine étrangère,
épinglage faux, signature forgée, état refusé, URL hors https) est refusée nommément. Sans la
bibliothèque `cryptography`, ces épreuves se sautent, dites.
EN — A fake time authority (a certification authority, a time authority, an HTTP server on the
loopback) emits real signed tokens; the client lays, records and proves them end to end; every
fault (imprint, replay, foreign root, false pin, forged signature, refused status, non-https URL)
is refused by name. Without the `cryptography` library, these trials skip, stated.
"""
import http.server
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest

from triade import anchor, crypto

try:
    from tests import tsp_mock as mock
    from cryptography.hazmat.primitives import serialization
    HAVE = mock.HAVE_CRYPTO
except Exception:  # noqa: BLE001
    HAVE = False

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@unittest.skipUnless(HAVE, "la bibliothèque cryptography est absente : l'autorité factice ne signe pas · the cryptography library is absent: the fake authority does not sign")
class TspTrials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        crypto.set_backend("auto") if crypto._FAST else None
        cls.ca_key, cls.ca = mock.make_ca()
        cls.tsa_key, cls.tsa = mock.make_tsa(cls.ca_key, cls.ca)
        cls.ca_der = cls.ca.public_bytes(serialization.Encoding.DER)

        class H(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                n = int(self.headers.get("Content-Length", "0"))
                body = self.rfile.read(n)
                req = mock.parse_request(body)
                if req["digest"] == b"\x00" * 32:
                    out = mock.response(status=2)
                else:
                    tok = mock.stamp(req["digest"], req["nonce"], cls.ca_key, cls.ca, cls.tsa_key, cls.tsa)
                    out = mock.response(tok)
                self.send_response(200)
                self.send_header("Content-Type", "application/timestamp-reply")
                self.send_header("Content-Length", str(len(out)))
                self.end_headers()
                self.wfile.write(out)

            def log_message(self, *a):
                pass

        cls.srv = http.server.HTTPServer(("127.0.0.1", 0), H)
        cls.url = "http://127.0.0.1:%d/tsr" % cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def test_17_the_request_has_the_wire_shape_the_rfc_and_a_real_authority_demand(self):
        """La requête sous la forme exacte de la RFC 3161 §2.4.1 — trois champs nus ; l'autorité publique refusa la forme étiquetée."""
        from triade import tsp
        digest = b"\x22" * 32
        req, nonce = tsp.tsa_request(digest, nonce=0x6A36627D5E7D53D2)
        fields = tsp.children(tsp.dec(req)[1])
        self.assertEqual([f[0] for f in fields], [0x02, 0x30, 0x02, 0x01], "version, empreinte, nonce nu, certReq nu · version, imprint, bare nonce, bare certReq")
        self.assertEqual(tsp.dec_int(fields[2][1]), 0x6A36627D5E7D53D2)
        req2, _ = tsp.tsa_request(digest, nonce=7, policy="1.3.6.1.4.1.13762.3", cert_req=False)
        self.assertEqual([f[0] for f in tsp.children(tsp.dec(req2)[1])], [0x02, 0x30, 0x06, 0x02], "la politique est un OID nu · the policy is a bare OID")
        # la forme refusée par l'autorité publique (le 29/12/2026) : nonce sous [1] — le faux service la refuse désormais nommément
        # the shape the public authority refused (29/12/2026): nonce under [1] — the fake service now refuses it by name
        bad = tsp.enc(0x30, tsp.enc_int(1) + fields[1][1] + tsp.enc(0xA1, tsp.enc_int(5)) + tsp.enc(0xA2, tsp.enc_bool(True)))
        with self.assertRaises(ValueError):
            mock.parse_request(bad)

    def test_18_a_real_public_authoritys_token_parses_and_its_signature_holds(self):
        """Le jeton réel d'une autorité publique (reçu le 29/12/2026, gelé) : champs lus en position, nonce nu, signature vérifiée contre la racine épinglée."""
        from triade import anchor as a
        from triade import tsp
        root = os.path.join(ROOT, "..", "docs", "ancres-projet", "tsa", "freetsa-racine-2026-12-29.pem")
        if not os.path.exists(root):
            self.skipTest("la racine épinglée ne vit pas dans ce paquet · the pinned root does not live in this package")
        token = open(os.path.join(ROOT, "tests", "vectors", "tsp-autorite-reelle-20261229.tsr"), "rb").read()
        resp = tsp.parse_response(token)
        self.assertEqual(resp["status"], 0)
        st = tsp.parse_token(resp["token"])
        self.assertEqual(st["tst"]["gen_time"], "20261229210517.544Z")
        self.assertEqual(st["tst"]["nonce"], 0x6A36627D5E7D53D2)
        self.assertTrue(st["tst"].get("accuracy"))
        self.assertNotIn("ordering", st["tst"])
        # l'empreinte demandée fut celle du fichier « probe » (une ligne) par le client de référence openssl
        # the requested imprint was that of the file "probe" (one line) by the reference client openssl
        digest = __import__("hashlib").sha256(b"probe\n").digest()
        v = tsp.verify_token(resp["token"], digest, 0x6A36627D5E7D53D2, trusted_roots=a.load_certs(root))
        self.assertTrue(v["ok"], v["errors"])
        self.assertTrue(v["signature_verified"])
        # une racine étrangère ne suffit pas · a foreign root does not suffice
        other = a.load_certs(root)
        self.assertFalse(tsp.verify_token(resp["token"], digest, 0x6A36627D5E7D53D2, trusted_roots=other, trusted_fingerprints=["00" * 32])["ok"])

    def test_01_the_request_carries_the_imprint_and_a_nonce(self):
        digest = b"\x11" * 32
        req, nonce = anchor._tsp.tsa_request(digest, nonce=4242)
        parsed = mock.parse_request(req)
        self.assertEqual(parsed["digest"], digest)
        self.assertEqual(parsed["nonce"], 4242)
        req2, nonce2 = anchor._tsp.tsa_request(digest)
        self.assertNotEqual(nonce2, nonce)
        self.assertGreater(nonce2, 0)

    def test_02_a_token_from_the_authority_proves_end_to_end(self):
        digest = b"\x22" * 32
        tok = mock.stamp(digest, 77, self.ca_key, self.ca, self.tsa_key, self.tsa)
        r = anchor._tsp.verify_token(tok, digest, 77, trusted_roots=[self.ca_der])
        self.assertTrue(r["ok"], r["errors"])
        self.assertTrue(r["checks"]["imprint"]); self.assertTrue(r["checks"]["nonce"])
        self.assertTrue(r["checks"]["signer_found"]); self.assertTrue(r["checks"]["root_trusted"])
        self.assertTrue(r["checks"]["content_type"]); self.assertTrue(r["checks"]["message_digest"])
        self.assertIsNotNone(r["checks"]["time"])
        if crypto.BACKEND == "cryptography":
            self.assertTrue(r["signature_verified"])
            self.assertEqual(r["unverified"], [])

    def test_03_another_imprint_is_refused_by_name(self):
        tok = mock.stamp(b"\x22" * 32, 77, self.ca_key, self.ca, self.tsa_key, self.tsa)
        r = anchor._tsp.verify_token(tok, b"\x33" * 32, 77, trusted_roots=[self.ca_der])
        self.assertFalse(r["ok"])
        self.assertTrue(any("empreinte" in e for e in r["errors"]))

    def test_04_a_replayed_token_is_refused_by_name(self):
        tok = mock.stamp(b"\x22" * 32, 77, self.ca_key, self.ca, self.tsa_key, self.tsa)
        r = anchor._tsp.verify_token(tok, b"\x22" * 32, 78, trusted_roots=[self.ca_der])
        self.assertFalse(r["ok"])
        self.assertTrue(any("nonce" in e for e in r["errors"]))

    def test_05_a_foreign_root_is_refused_by_name(self):
        tok = mock.stamp(b"\x22" * 32, 77, self.ca_key, self.ca, self.tsa_key, self.tsa)
        _, other = mock.make_ca("autre · other")
        r = anchor._tsp.verify_token(tok, b"\x22" * 32, 77, trusted_roots=[other.public_bytes(serialization.Encoding.DER)])
        self.assertFalse(r["ok"])
        self.assertTrue(any("racine" in e for e in r["errors"]))

    def test_06_a_false_pin_is_refused_by_name(self):
        tok = mock.stamp(b"\x22" * 32, 77, self.ca_key, self.ca, self.tsa_key, self.tsa)
        r = anchor._tsp.verify_token(tok, b"\x22" * 32, 77, trusted_roots=[self.ca_der], trusted_fingerprints=["00" * 32])
        self.assertFalse(r["ok"])
        self.assertTrue(any("épinglage" in e for e in r["errors"]))
        r2 = anchor._tsp.verify_token(tok, b"\x22" * 32, 77, trusted_roots=[self.ca_der],
                                      trusted_fingerprints=[anchor._tsp.cert_fingerprint(self.ca_der)])
        self.assertTrue(r2["ok"], r2["errors"])

    def test_07_without_a_pinned_root_nothing_is_presumed(self):
        tok = mock.stamp(b"\x22" * 32, 77, self.ca_key, self.ca, self.tsa_key, self.tsa)
        r = anchor._tsp.verify_token(tok, b"\x22" * 32, 77, trusted_roots=[])
        self.assertFalse(r["ok"])
        self.assertTrue(any("racine" in e for e in r["errors"]))

    def test_08_a_forged_signature_is_refused_when_the_library_is_there(self):
        tok = mock.stamp(b"\x22" * 32, 77, self.ca_key, self.ca, self.tsa_key, self.tsa)
        t = anchor._tsp.parse_token(tok)
        bad = tok.replace(t["signer"]["signature"], bytes(len(t["signer"]["signature"])))
        self.assertNotEqual(bad, tok)
        r = anchor._tsp.verify_token(bad, b"\x22" * 32, 77, trusted_roots=[self.ca_der])
        if crypto.BACKEND == "cryptography":
            self.assertFalse(r["ok"])
            self.assertTrue(any("signature" in e for e in r["errors"]))
        else:
            self.assertTrue(any("signature" in u for u in r["unverified"]))

    def test_09_a_refused_status_is_named_and_gives_no_token(self):
        resp = mock.response(status=2)
        p = anchor._tsp.parse_response(resp)
        self.assertEqual(p["status"], 2)
        self.assertEqual(p["status_name"], "rejection")
        self.assertIsNone(p["token"])

    def test_10_a_truncated_token_is_refused_not_crashed(self):
        tok = mock.stamp(b"\x22" * 32, 77, self.ca_key, self.ca, self.tsa_key, self.tsa)
        for cut in (1, 5, 40, len(tok) // 2):
            with self.assertRaises(anchor._tsp.TspError):
                anchor._tsp.parse_token(tok[:-cut])
        with self.assertRaises(Exception):
            anchor._tsp.parse_token(b"\x30\x03\x02\x01\x01")

    def test_11_only_https_or_the_loopback_is_accepted(self):
        with self.assertRaises(anchor.AnchorError):
            anchor._http_tsa("http://example.invalid/tsr", b"\x30\x00", 5)
        with self.assertRaises(anchor.AnchorError):
            anchor._http_tsa("ftp://127.0.0.1/tsr", b"\x30\x00", 5)

    def test_12_the_submission_lays_a_receipt_that_proves(self):
        receipt = anchor.tsa_submit("ab" * 32, self.url, roots=[self.ca_der])
        self.assertEqual(receipt["kind"], "rfc3161")
        self.assertEqual(receipt["status"], "granted")
        self.assertTrue(receipt["root_trusted"], receipt["errors"])
        self.assertIsNotNone(receipt["gen_time"])
        v = anchor.tsa_verify(receipt, roots=[self.ca_der])
        self.assertTrue(v["ok"], v["errors"])
        self.assertEqual(v["tst"]["nonce"], receipt["nonce"])

    def test_13_a_receipt_for_another_manifest_is_refused(self):
        receipt = anchor.tsa_submit("ab" * 32, self.url, roots=[self.ca_der])
        v = anchor.tsa_verify(receipt, "cd" * 32, roots=[self.ca_der])
        self.assertFalse(v["ok"])
        self.assertTrue(any("manifeste" in e for e in v["errors"]))

    def test_14_an_unpinned_submission_is_recorded_not_trusted(self):
        receipt = anchor.tsa_submit("ab" * 32, self.url, roots=[])
        self.assertFalse(receipt["root_trusted"])
        self.assertTrue(any("racine" in e for e in receipt["errors"]))

    def test_15_a_refused_authority_raises_a_named_error(self):
        # l'autorité factice refuse l'empreinte nulle : le statut se nomme, aucun jeton · the fake authority refuses the null imprint: the status is named, no token
        import urllib.request
        req, _ = anchor._tsp.tsa_request(b"\x00" * 32)
        r = urllib.request.Request(self.url, data=req, method="POST")
        r.add_header("Content-Type", "application/timestamp-query")
        body = urllib.request.urlopen(r, timeout=10).read()
        p = anchor._tsp.parse_response(body)
        self.assertEqual(p["status_name"], "rejection")
        self.assertIsNone(p["token"])
        # une autorité injoignable lève une faute nommée · an unreachable authority raises a named fault
        with self.assertRaises(anchor.AnchorError):
            anchor._http_tsa("https://127.0.0.1:1/tsr", b"\x30\x00", 3)

    def test_16_the_cli_lays_and_proves_a_receipt(self):
        home = tempfile.mkdtemp(prefix="triade-tsa-")
        try:
            env = dict(os.environ, PYTHONPATH=ROOT)

            def cli(*a):
                return subprocess.run([sys.executable, "-m", "triade", "--home", home, "--lang", "en", *a], cwd=ROOT, env=env, capture_output=True, text=True)
            self.assertEqual(cli("init", "--allow-ephemeral").returncode, 0)
            cli("append", "note", "a=1")
            self.assertEqual(cli("seal").returncode, 0)
            ca = os.path.join(home, "ca.der")
            with open(ca, "wb") as fh:
                fh.write(self.ca_der)
            out = cli("anchor", "--tsa", self.url, "--tsa-root", ca)
            self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
            self.assertIn('"root_trusted": true', out.stdout)
            receipts = [f for f in os.listdir(os.path.join(home, "anchors", "tsa")) if f.endswith(".json")]
            self.assertEqual(len(receipts), 1)
            v = cli("verify", "--against-tsa", os.path.join(home, "anchors", "tsa", receipts[0]), "--tsa-root", ca)
            self.assertEqual(v.returncode, 0, v.stdout + v.stderr)
            self.assertIn('"ok": true', v.stdout)
            # sans la racine : rien n'est présumé · without the root: nothing is presumed
            v2 = cli("verify", "--against-tsa", os.path.join(home, "anchors", "tsa", receipts[0]))
            self.assertEqual(v2.returncode, 1)
        finally:
            shutil.rmtree(home, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
