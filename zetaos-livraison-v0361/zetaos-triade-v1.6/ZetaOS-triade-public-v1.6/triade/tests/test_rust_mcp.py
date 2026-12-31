"""Épreuves croisées du Rust : le client du registre (`anchor`, `verify-receipt`), le serveur
`serve-mcp` (les deux ères, les sept outils), le banc de mesures. Le faux registre des épreuves
est celui de la référence (`tests/test_v2._MockRekor` : API v1, vraies clés ECDSA P-256). Sans
le binaire Rust sur la machine, chaque épreuve se saute, dite.

Crossed trials of the Rust: the log client (`anchor`, `verify-receipt`), the `serve-mcp` server
(both eras, the seven tools), the measurement bench. The trial mock log is the reference's
(`tests/test_v2._MockRekor`: v1 API, real ECDSA P-256 keys). Without the Rust binary on the
machine, every trial skips, stated.
"""
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import unittest

from triade.journal import Journal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN_DIR = os.path.abspath(os.path.join(ROOT, "..", "triade-rs", "target"))
BINARY = None
for _profile in ("release", "debug"):
    _p = os.path.join(BIN_DIR, _profile, "triade-rs")
    if os.path.isfile(_p) and os.access(_p, os.X_OK):
        BINARY = os.path.abspath(_p)
        break
WHY = "le binaire triade-rs n'est pas construit sur cette machine (cargo build --release dans triade-rs/) · the triade-rs binary is not built on this machine (cargo build --release in triade-rs/)"

MODERN = "2026-07-28"
META = {"io.modelcontextprotocol/protocolVersion": MODERN, "io.modelcontextprotocol/clientCapabilities": {}}


def run_mcp(home, lines, lang="en"):
    """Le serveur sur un vrai tuyau : les requêtes vont sur l'entrée, les réponses se lisent.
    The server over a real pipe: requests go to stdin, responses are read."""
    p = subprocess.run([BINARY, "serve-mcp", "--home", home, "--lang", lang], input="".join(l + "\n" for l in lines),
                       capture_output=True, text=True, timeout=120)
    return [json.loads(x) for x in p.stdout.splitlines() if x.strip()], p.returncode, p.stderr


def _home_with_session(d):
    """Un domicile né par la référence : cinq entrées, une session d'un tour, sa clé détruite,
    trois entrées encore, tout scellé, plus une entrée non scellée."""
    home = os.path.join(d, "home")
    j = Journal(home, max_entries=20)
    with j:
        j.ensure_identity()
        for i in range(5):
            j.append("act", {"i": i})
        j.seal()
        from triade.sessions import SessionStore
        store = SessionStore(j)
        store.setup_file()
        store.unlock()
        sid = store.create("s-x")
        store.append_turn(sid, "user", "Bonjour")
        store.destroy(sid)
        for i in range(6, 9):
            j.append("act", {"i": i})
        j.seal()
        j.append("act", {"i": 9})
    return home


@unittest.skipUnless(BINARY, WHY)
class TestRustAnchor(unittest.TestCase):
    """Le client du registre en Rust : déposer au faux registre, puis prouver le reçu par les
    deux implantations — le Python de référence et le Rust."""

    @classmethod
    def setUpClass(cls):
        from tests.test_v2 import _MockRekor
        cls.log = _MockRekor()
        cls.d = tempfile.mkdtemp(prefix="triade-rs-anchor-")
        cls.home = _home_with_session(cls.d)

    @classmethod
    def tearDownClass(cls):
        cls.log.stop()
        shutil.rmtree(cls.d, ignore_errors=True)

    def _run(self, *args):
        return subprocess.run([BINARY, *args], capture_output=True, text=True, timeout=300)

    def test_01_the_rust_anchor_lays_a_receipt_the_python_reference_proves(self):
        rep = Journal(self.home).verify()
        self.assertTrue(rep.ok)
        r = self._run("anchor", "--home", self.home, "--rekor", self.log.url)
        self.assertEqual(r.returncode, 0, r.stderr)
        receipt_path = os.path.join(self.home, "anchors", "rekor", "seg-00000002.json")
        self.assertTrue(os.path.isfile(receipt_path), r.stdout)
        receipt = json.loads(open(receipt_path, encoding="utf-8").read())
        self.assertEqual(receipt["seg"], 2)
        self.assertEqual(receipt["manifest_hash"], rep.last_manifest_hash)
        # la clé du registre s'épingle au domicile · the log's key is pinned at the home
        self.assertTrue(os.path.isfile(os.path.join(self.home, "anchors", "rekor.pem")))
        # la référence Python éprouve le même reçu, en ligne · the Python reference proves the same receipt, online
        from triade.anchor import rekor_verify
        res = rekor_verify(receipt, receipt["manifest_hash"], url=self.log.url)
        self.assertTrue(res["ok"], res)
        # le Rust l'éprouve aussi, hors ligne comme en ligne · Rust proves it too, offline as online
        r = self._run("verify-receipt", "--receipt", receipt_path, "--rekor", self.log.url)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(json.loads(r.stdout)["ok"])
        r = self._run("verify-receipt", "--receipt", receipt_path)
        self.assertEqual(r.returncode, 0, r.stdout)
        offline = json.loads(r.stdout)
        self.assertTrue(offline["ok"], offline)
        # le faux registre ne joint pas d'enveloppe de point de contrôle à la preuve : hors ligne,
        # le reçu porte le hachage et l'inclusion, l'enveloppe se dit absente ; les reçus du vrai
        # registre la portent — le reçu de la seconde ancre du projet s'en est prouvé hors ligne.
        # the mock log joins no checkpoint envelope to the proof: offline, the receipt carries
        # the hash and the inclusion, the envelope is said absent; the real log's receipts carry
        # it — the project's second anchor's receipt proved offline with it.
        self.assertTrue(offline["checks"]["hash_matches"])
        self.assertTrue(offline["checks"]["inclusion_proof"])
        self.assertTrue(any("enveloppe" in u for u in offline["unverified"]), offline["unverified"])
        # le journal du domicile demeure intègre, l'ancre n'y touche pas · the home's journal stays intact, the anchor does not touch it
        after = Journal(self.home).verify()
        self.assertTrue(after.ok)
        self.assertEqual((after.entries, after.head_seq), (rep.entries, rep.head_seq))

    def test_02_a_repeated_submission_still_proves(self):
        # le même manifeste redéposé : le vrai registre répond 409 et l'entrée se relit (éprouvé au
        # vrai registre par la référence) ; le faux registre accepte un second exemplaire — dans les
        # deux cas, le client rend un reçu qui se prouve.
        # the same manifest re-laid: the real log answers 409 and the entry is re-read (proven at
        # the real log by the reference); the mock accepts a second copy — either way, the client
        # returns a receipt that proves.
        r = self._run("anchor", "--home", self.home, "--rekor", self.log.url)
        self.assertEqual(r.returncode, 0, r.stderr)
        receipt = json.loads(r.stdout)
        self.assertGreaterEqual(receipt["logIndex"], 0)
        from triade.anchor import rekor_verify
        self.assertTrue(rekor_verify(receipt, receipt["manifest_hash"], url=self.log.url)["ok"])

    def test_03_an_unsealed_journal_refuses_to_anchor(self):
        d = tempfile.mkdtemp(prefix="triade-rs-anchor-3-")
        try:
            home = os.path.join(d, "home")
            j = Journal(home, max_entries=20)
            with j:
                j.ensure_identity()
                j.append("act", {"i": 1})       # rien de scellé · nothing sealed
            r = self._run("anchor", "--home", home, "--rekor", self.log.url)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("sceller", r.stderr)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_04_http_elsewhere_than_https_or_loopback_is_refused(self):
        r = self._run("anchor", "--home", self.home, "--rekor", "http://rekor.example.com")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("https", r.stderr)
        self.assertIn("boucle locale", r.stderr)


@unittest.skipUnless(BINARY, WHY)
class TestRustMcpBothEras(unittest.TestCase):
    """Le serveur `serve-mcp` : les deux ères du Model Context Protocol, les sept outils,
    le domicile octet pour octet inchangé, la queue coupée dite, le réseau ouvert au seul
    éprouvement d'un reçu."""

    @classmethod
    def setUpClass(cls):
        from tests.test_v2 import _MockRekor
        cls.log = _MockRekor()
        cls.d = tempfile.mkdtemp(prefix="triade-rs-mcp-")
        cls.home = _home_with_session(cls.d)
        # un reçu du registre, posé par le client Rust · a log receipt, laid by the Rust client
        p = subprocess.run([BINARY, "anchor", "--home", cls.home, "--rekor", cls.log.url], capture_output=True, text=True, timeout=300)
        assert p.returncode == 0, p.stderr

    @classmethod
    def tearDownClass(cls):
        cls.log.stop()
        shutil.rmtree(cls.d, ignore_errors=True)

    def call(self, name, arguments, lang="en", rid=99):
        lines = [json.dumps({"jsonrpc": "2.0", "id": rid, "method": "tools/call",
                             "params": {"_meta": META, "name": name, "arguments": arguments}})]
        resp, code, err = run_mcp(self.home, lines, lang)
        self.assertEqual(code, 0, err)
        self.assertEqual(len(resp), 1)
        return resp[0]["result"]

    def test_01_discover_and_list_in_the_modern_era(self):
        req = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "server/discover", "params": {"_meta": META}})
        resp, code, err = run_mcp(self.home, [req])
        self.assertEqual(code, 0, err)
        r = resp[0]["result"]
        self.assertEqual(r["resultType"], "complete")
        self.assertIn(MODERN, r["supportedVersions"])
        self.assertIn("2024-11-05", r["supportedVersions"])
        self.assertEqual(r["capabilities"], {"tools": {"listChanged": False}})
        self.assertIn("READ-ONLY", r["instructions"])
        self.assertEqual(r["_meta"]["io.modelcontextprotocol/serverInfo"]["name"], "triade-mcp")
        req = json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {"_meta": META}})
        resp, _, _ = run_mcp(self.home, [req])
        tools = resp[0]["result"]["tools"]
        self.assertEqual([t["name"] for t in tools],
                         ["journal_verify", "journal_status", "journal_read", "entry_proof", "verify_proof", "session_status", "verify_log_receipt", "verify_tsa_receipt"])
        for t in tools:
            self.assertEqual(t["annotations"]["readOnlyHint"], True)
            self.assertEqual(t["annotations"]["destructiveHint"], False)
            self.assertEqual(t["annotations"]["openWorldHint"], t["name"] == "verify_log_receipt")
            self.assertEqual(t["outputSchema"], {"type": "object"})

    def test_02_the_tools_against_a_reference_journal(self):
        rep = Journal(self.home).verify().as_dict()
        pub = open(os.path.join(self.home, "keys", "identity.pub"), "rb").read().hex()
        r = self.call("journal_verify", {})
        for k in ("ok", "entries", "segments", "sealed", "head_seq", "head_hash", "last_manifest_hash", "signed"):
            self.assertEqual(r["structuredContent"][k], rep[k], k)
        self.assertEqual(r["structuredContent"]["public_key"], pub)
        self.assertFalse(r.get("isError", False))
        # une ancre externe atteinte · a reached external anchor
        r = self.call("journal_verify", {"anchor": {"head_seq": rep["head_seq"], "head_hash": rep["head_hash"]}})
        self.assertTrue(r["structuredContent"]["ok"])
        # une ancre externe dépassée se nomme · a surpassed external anchor is named
        r = self.call("journal_verify", {"anchor": {"head_seq": rep["head_seq"] - 1, "head_hash": rep["head_hash"]}})
        self.assertFalse(r["structuredContent"]["ok"])
        self.assertTrue(any("ancre externe" in e for e in r["structuredContent"]["errors"]), r["structuredContent"]["errors"])
        # la clé attendue lie la vérification · the expected key binds the verification
        r = self.call("journal_verify", {"expected_pubkey": pub})
        self.assertTrue(r["structuredContent"]["ok"])
        self.assertEqual(r["structuredContent"]["pinned_public_key"], pub)
        r = self.call("journal_verify", {"expected_pubkey": "00" * 32})
        self.assertFalse(r["structuredContent"]["ok"])
        # l'état à publier · the state to publish
        r = self.call("journal_status", {})
        s = r["structuredContent"]
        self.assertEqual((s["head_seq"], s["head_hash"], s["last_manifest_hash"]), (rep["head_seq"], rep["head_hash"], rep["last_manifest_hash"]))
        self.assertEqual(s["public_key"], pub)
        self.assertEqual(s["verified_ok"], True)
        self.assertEqual(s["log_receipts"], 1)
        # la relecture · the re-reading
        r = self.call("journal_read", {"limit": 3})
        s = r["structuredContent"]
        self.assertEqual([e["seq"] for e in s["entries"]], [1, 2, 3])
        self.assertEqual((s["count"], s["next_seq"], s["truncated"]), (3, 4, True))
        r = self.call("journal_read", {"since_seq": 7, "limit": 100})
        self.assertEqual([e["seq"] for e in r["structuredContent"]["entries"]], [8, 9, 10, 11, 12])
        r = self.call("journal_read", {"stream": "ai:s-x"})
        self.assertEqual(r["structuredContent"]["count"], 3)   # created, turn, key.destroyed
        # la preuve d'une entrée seule, vérifiée contre la clé attendue · one entry's proof
        r = self.call("entry_proof", {"seq": 3})
        proof = r["structuredContent"]
        self.assertEqual((proof["v"], proof["seg"], proof["seq"]), (2, 1, 3))
        r = self.call("verify_proof", {"proof": proof, "expected_pubkey": pub})
        self.assertTrue(r["structuredContent"]["ok"])
        forged = json.loads(json.dumps(proof))
        forged["entry"]["payload"]["i"] = 99
        r = self.call("verify_proof", {"proof": forged, "expected_pubkey": pub})
        self.assertFalse(r["structuredContent"]["ok"])
        # le squelette d'une session IA · an AI session's skeleton
        r = self.call("session_status", {"sid": "s-x"})
        s = r["structuredContent"]
        self.assertEqual((s["exists"], s["turns"], s["key"]), (True, 1, "destroyed"))
        self.assertIn("erasure_certificate", s)
        self.assertTrue(s["journal_verified"])

    def test_03_the_protocol_faults_of_the_modern_era(self):
        req = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}})
        resp, _, _ = run_mcp(self.home, [req])
        self.assertEqual(resp[0]["error"]["code"], -32602)
        bad_meta = {"io.modelcontextprotocol/protocolVersion": "2030-01-01", "io.modelcontextprotocol/clientCapabilities": {}}
        req = json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {"_meta": bad_meta}})
        resp, _, _ = run_mcp(self.home, [req])
        err = resp[0]["error"]
        self.assertEqual(err["code"], -32022)
        self.assertEqual(err["data"]["supported"][0], MODERN)
        req = json.dumps({"jsonrpc": "2.0", "id": 3, "method": "ping", "params": {"_meta": META}})
        resp, _, _ = run_mcp(self.home, [req])
        self.assertEqual(resp[0]["error"]["code"], -32601)
        req = json.dumps({"jsonrpc": "2.0", "id": 4, "method": "unknown/method", "params": {"_meta": META}})
        resp, _, _ = run_mcp(self.home, [req])
        self.assertEqual(resp[0]["error"]["code"], -32601)
        # une notification ne reçoit jamais de réponse · a notification is never answered
        req = json.dumps({"jsonrpc": "2.0", "method": "tools/list", "params": {"_meta": META}})
        resp, _, _ = run_mcp(self.home, [req])
        self.assertEqual(resp, [])
        # une ligne vide n'est pas un message ; une ligne cassée vaut une faute d'analyse ·
        # an empty line is not a message; a broken line is a parse fault
        resp, _, _ = run_mcp(self.home, ["", "{not json"])
        self.assertEqual(len(resp), 1)
        self.assertEqual(resp[0]["error"]["code"], -32700)

    def test_04_the_tool_faults_are_answers_not_protocol_faults(self):
        # un outil inconnu est une faute de protocole, pas une réponse d'exécution · an unknown
        # tool is a protocol fault, not an execution answer
        lines = [json.dumps({"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"_meta": META, "name": "nope", "arguments": {}}})]
        resp, _, _ = run_mcp(self.home, lines)
        self.assertEqual(resp[0]["error"]["code"], -32602)
        # l'argument manquant · the missing argument
        r = self.call("entry_proof", {})
        self.assertTrue(r.get("isError"))
        self.assertIn("missing required argument", r["structuredContent"]["error"])
        # l'argument inconnu · the unknown argument
        r = self.call("journal_status", {"x": 1})
        self.assertTrue(r.get("isError"))
        self.assertIn("unknown argument(s)", r["structuredContent"]["error"])
        # le champ mal né · the malformed field
        r = self.call("entry_proof", {"seq": "x"})
        self.assertTrue(r.get("isError"))
        # une entrée non scellée se dit · an unsealed entry is told
        r = self.call("session_status", {"sid": "bad sid!"})
        self.assertTrue(r.get("isError"))

    def test_05_the_legacy_era_shakes_hands_first(self):
        req = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}})
        resp, code, err = run_mcp(self.home, [req, json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})])
        self.assertEqual(code, 0, err)
        self.assertEqual(resp[0]["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual(resp[0]["result"]["serverInfo"]["name"], "triade-mcp")
        self.assertIn("READ-ONLY", resp[0]["result"]["instructions"])
        self.assertEqual(len(resp[1]["result"]["tools"]), 8)
        # ping avant la poignée de main : permis · ping before the handshake: allowed
        resp, _, _ = run_mcp(self.home, [json.dumps({"jsonrpc": "2.0", "id": 3, "method": "ping", "params": {}})])
        self.assertEqual(resp[0]["result"], {})
        # sans poignée de main, sans métadonnées modernes : refus nommé · no handshake, no modern
        # metadata: a named refusal
        resp, _, _ = run_mcp(self.home, [json.dumps({"jsonrpc": "2.0", "id": 4, "method": "tools/list", "params": {}})])
        self.assertEqual(resp[0]["error"]["code"], -32602)
        self.assertIn("initialize", resp[0]["error"]["message"])
        # l'appel hérité porte les mêmes résultats · the legacy call carries the same results
        lines = [json.dumps({"jsonrpc": "2.0", "id": 5, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}}),
                 json.dumps({"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "journal_verify", "arguments": {}}})]
        resp, _, _ = run_mcp(self.home, lines)
        self.assertEqual(resp[1]["result"]["structuredContent"]["ok"], True)
        self.assertNotIn("resultType", resp[1]["result"])   # l'ère héritée ne porte pas de resultType · the legacy era carries no resultType

    def test_06_the_home_is_untouched_and_keyless(self):
        # l'arbre entier, octet pour octet, après que tous les outils ont couru · the whole tree,
        # byte for byte, after every tool has run
        def snapshot(root):
            out = {}
            for dirpath, _dirs, files in os.walk(root):
                for f in sorted(files):
                    p = os.path.join(dirpath, f)
                    out[os.path.relpath(p, root)] = hashlib.sha256(open(p, "rb").read()).hexdigest()
            return out
        before = snapshot(self.home)
        pub = open(os.path.join(self.home, "keys", "identity.pub"), "rb").read().hex()
        proof = self.call("entry_proof", {"seq": 2})["structuredContent"]
        for name, arguments in (("journal_verify", {"expected_pubkey": pub}), ("journal_status", {}), ("journal_read", {"limit": 5}),
                               ("entry_proof", {"seq": 2}), ("verify_proof", {"proof": proof, "expected_pubkey": pub}),
                               ("session_status", {"sid": "s-x"})):
            r = self.call(name, arguments)
            self.assertFalse(r.get("isError", False), (name, r.get("structuredContent")))
        self.assertEqual(snapshot(self.home), before)
        # la graine et l'enveloppe détruites : le serveur répond quand même — il n'en tient rien ·
        # seed and envelope destroyed: the server still answers — it holds none of them
        d = tempfile.mkdtemp(prefix="triade-rs-mcp-6-")
        try:
            home = _home_with_session(d)
            pub = open(os.path.join(home, "keys", "identity.pub"), "rb").read().hex()
            os.chmod(os.path.join(home, "keys", "identity.seed"), 0o000)
            shutil.rmtree(os.path.join(home, "keys", "sessions"))
            lines = [json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"_meta": META, "name": "journal_verify", "arguments": {"expected_pubkey": pub}}})]
            resp, code, err = run_mcp(home, lines)
            self.assertEqual(code, 0, err)
            self.assertTrue(resp[0]["result"]["structuredContent"]["ok"], resp[0])
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_07_a_torn_tail_is_told_not_repaired(self):
        d = tempfile.mkdtemp(prefix="triade-rs-mcp-7-")
        try:
            home = _home_with_session(d)
            active = os.path.join(home, "journal", "seg-00000003.jl")
            with open(active, "a", encoding="utf-8") as fh:
                fh.write('{"seq":10,"ts":"2026')    # une écriture coupée · a torn write
            lines = [json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"_meta": META, "name": "journal_read", "arguments": {}}}),
                     json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"_meta": META, "name": "journal_verify", "arguments": {}}})]
            resp, code, err = run_mcp(home, lines)
            self.assertEqual(code, 0, err)
            self.assertTrue(resp[0]["result"].get("isError"))
            self.assertIn("écriture coupée", resp[0]["result"]["structuredContent"]["error"])
            self.assertFalse(resp[1]["result"]["structuredContent"]["ok"])
            # le fichier n'est PAS réparé · the file is NOT repaired
            with open(active, encoding="utf-8") as fh:
                self.assertTrue(fh.read().endswith('{"seq":10,"ts":"2026'))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_08_the_log_receipt_is_proven_by_the_tool_against_the_mock(self):
        r = self.call("verify_log_receipt", {"rekor_url": self.log.url})
        s = r["structuredContent"]
        self.assertTrue(s["ok"], s)
        self.assertEqual(s["seg"], 2)
        self.assertTrue(s["pinned_log_key"])
        r = self.call("verify_log_receipt", {"seg": 2, "rekor_url": self.log.url})
        self.assertTrue(r["structuredContent"]["ok"])
        # un registre hors de portée se dit · an unreachable log is told
        r = self.call("verify_log_receipt", {"rekor_url": "https://rekor.inexistant.example"})
        self.assertTrue(r.get("isError") or not r["structuredContent"]["ok"])
        # le réseau ailleurs qu'au registre est refusé · the network elsewhere than a log is refused
        r = self.call("verify_log_receipt", {"rekor_url": "http://192.168.1.1"})
        self.assertTrue(r.get("isError"))


@unittest.skipUnless(BINARY, WHY)
class TestRustBench(unittest.TestCase):
    """Le banc : les mesures courent, les paires qui doivent coûter pareil restent dans la borne
    dite, la santé des primitives tient. Une mesure n'est pas une preuve — la borne le dit."""

    def test_01_the_measurements_run_and_stay_within_the_stated_bound(self):
        p = subprocess.run([BINARY, "bench", "--rounds", "512"], capture_output=True, text=True, timeout=600)
        self.assertEqual(p.returncode, 0, p.stderr)
        v = json.loads(p.stdout)
        self.assertEqual(v["rounds"], 512)
        self.assertIn("ed25519_verify", v["ops"])
        for k in ("valid_signature_verified", "invalid_signature_refused", "intact_plaintext_recovered", "tampered_ciphertext_refused"):
            self.assertTrue(v["sanity"][k], k)
        for k in ("ed25519_verify_valid_vs_invalid", "aead_decrypt_intact_vs_tampered"):
            ratio = float(v["pairs_that_must_cost_alike"][k])
            self.assertTrue(0.0 < ratio < 3.0, "%s : %.3f sort de la borne · out of the bound" % (k, ratio))
