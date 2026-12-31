"""Épreuves du serveur `triade-mcp` : les deux ères du Model Context Protocol (moderne sans
état, héritée à poignée de main), la lecture seule et l'absence de clé prouvées, le journal
exposé à un agent sans qu'un octet du domicile change, la queue coupée dite et non réparée,
le cadrage stdio sur un vrai tuyau, le reçu du registre éprouvé.

Trials of the `triade-mcp` server: both eras of the Model Context Protocol (the stateless
modern one, the legacy handshake), read-only and keyless proven, the journal exposed to an
agent without one byte of the home changing, a torn tail told and not repaired, stdio framing
over a real pipe, the log receipt proven.
"""
import hashlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

from triade import anchor, mcp
from triade.journal import Journal
from triade.sessions import SessionStore

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
META = {"io.modelcontextprotocol/protocolVersion": mcp.MODERN, "io.modelcontextprotocol/clientInfo": {"name": "trial", "version": "0"},
        "io.modelcontextprotocol/clientCapabilities": {}}
GOOD_KEY = "aa" * 32
BAD_KEY = "bb" * 32


def _home(prefix="triade-mcp-"):
    d = tempfile.mkdtemp(prefix=prefix)
    return d, os.path.join(d, "home")


def _tree(home):
    """L'empreinte de tout le domicile : contenu, mode, taille — pas la date de modification
    (une lecture ne la change pas, une écriture si) · the fingerprint of the whole home."""
    out = []
    for dirpath, dirnames, filenames in os.walk(home):
        for n in sorted(dirnames):
            p = os.path.join(dirpath, n)
            out.append(("d", os.path.relpath(p, home), oct(stat.S_IMODE(os.stat(p).st_mode))))
        for n in sorted(filenames):
            p = os.path.join(dirpath, n)
            st = os.stat(p)
            out.append(("f", os.path.relpath(p, home), oct(stat.S_IMODE(st.st_mode)), st.st_size, hashlib.sha256(open(p, "rb").read()).hexdigest()))
    return sorted(out)


def _build(home):
    """Un domicile vrai : scellé, sessions créées, relues, détruites, puis un scellé de plus.
    A real home: sealed, sessions created, read, destroyed, then one more seal."""
    j = Journal(home, max_entries=20)
    with j:
        j.ensure_identity()
        for i in range(3):
            j.append("act", {"i": i})
        store = SessionStore(j)
        store.setup_file()
        store.unlock()
        sid = store.create("s-demo", title="démo")
        store.append_turn(sid, "user", "Bonjour, mot-de-passe-secret-123")
        store.append_turn(sid, "assistant", "Bonjour, comment puis-je aider ?")
        store.checkpoint(sid, {"model": "m", "ctx": 2})
        j.seal()
        store.destroy(sid)
        j.append("act", {"after": "seal"})
    return j


class _Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d, cls.home = _home()
        _build(cls.home)
        cls.srv = mcp.Server(cls.home, "en")
        cls.pub = open(os.path.join(cls.home, "keys", "identity.pub"), "rb").read().hex()
        # la poignée de main héritée, une fois par classe · the legacy handshake, once per class
        cls.srv.handle({"jsonrpc": "2.0", "id": "init", "method": "initialize", "params": {"protocolVersion": "2025-11-25"}})

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def modern(self, method, params=None, rid=1):
        with mcp.Guard(self.home):
            return self.srv.handle({"jsonrpc": "2.0", "id": rid, "method": method, "params": {**(params or {}), "_meta": dict(META)}})

    def legacy(self, method, params=None, rid="L"):
        msg = {"jsonrpc": "2.0", "method": method, "params": params or {}}
        if rid is not None:
            msg["id"] = rid                     # sans id : une notification · without id: a notification
        with mcp.Guard(self.home):
            return self.srv.handle(msg)

    def call(self, name, args=None):
        r = self.modern("tools/call", {"name": name, "arguments": args or {}})
        return r["result"]

    def content(self, name, args=None):
        return self.call(name, args)["structuredContent"]


class TestToolList(_Base):
    def test_every_tool_is_read_only_closed_and_schema_bound(self):
        for r in (self.modern("tools/list"), self.legacy("tools/list")):
            tools = r["result"]["tools"]
            names = [t["name"] for t in tools]
            self.assertEqual(names, [t[0] for t in mcp.TOOLS])
            for t in tools:
                self.assertRegex(t["name"], r"^[A-Za-z0-9_.-]{1,128}$")
                self.assertEqual(t["inputSchema"]["type"], "object")
                self.assertIs(t["inputSchema"]["additionalProperties"], False)
                self.assertEqual(t["outputSchema"], {"type": "object"})
                a = t["annotations"]
                self.assertTrue(a["readOnlyHint"])
                self.assertFalse(a["destructiveHint"])
                self.assertTrue(a["idempotentHint"])
                self.assertEqual(a["openWorldHint"], t["name"] == "verify_log_receipt")
                self.assertTrue(t["description"])
        for name, fn, _o, schema, _fr, _en in mcp.TOOLS:
            self.assertTrue(all(k in schema["properties"] for k in schema.get("required", [])), name)


class TestLegacyEra(_Base):
    def test_handshake_echoes_a_supported_version_and_serves(self):
        r = self.legacy("initialize", {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "c", "version": "1"}})
        self.assertEqual(r["result"]["protocolVersion"], "2025-03-26")
        self.assertEqual(r["result"]["capabilities"], {"tools": {"listChanged": False}})
        self.assertEqual(r["result"]["serverInfo"], {"name": "triade-mcp", "version": mcp.MCP_VERSION})
        self.assertIn("READ-ONLY", r["result"]["instructions"])
        self.assertNotIn("resultType", r["result"])
        self.assertIsNone(self.legacy("notifications/initialized", rid=None))
        self.assertEqual(self.legacy("ping")["result"], {})
        r = self.legacy("tools/call", {"name": "journal_status", "arguments": {}})
        self.assertNotIn("resultType", r["result"])
        self.assertEqual(r["result"]["structuredContent"]["head_seq"], 9)

    def test_unknown_requested_version_falls_back_to_the_latest_legacy(self):
        r = self.legacy("initialize", {"protocolVersion": "1900-01-01"})
        self.assertEqual(r["result"]["protocolVersion"], "2025-11-25")
        self.assertEqual(self.srv.legacy_version, "2025-11-25")
        # une version moderne passée par la poignée de main reste servie à l'ère héritée · a modern version through the handshake stays legacy
        r = self.legacy("initialize", {"protocolVersion": mcp.MODERN})
        self.assertEqual(r["result"]["protocolVersion"], "2025-11-25")

    def test_request_before_initialize_is_refused_by_name(self):
        srv = mcp.Server(self.home, "en")
        with self.assertRaises(mcp._Rpc) as cm:
            with mcp.Guard(self.home):
                srv.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        self.assertEqual(cm.exception.code, mcp.INVALID_PARAMS)
        self.assertIn("initialize", cm.exception.message)


class TestModernEra(_Base):
    def test_discover_carries_versions_capabilities_and_identity(self):
        r = self.modern("server/discover")
        res = r["result"]
        self.assertEqual(res["resultType"], "complete")
        self.assertEqual(res["supportedVersions"], [mcp.MODERN, "2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"])
        self.assertEqual(res["capabilities"], {"tools": {"listChanged": False}})
        self.assertEqual(res["_meta"][mcp.META_SERVER_INFO]["name"], "triade-mcp")
        self.assertGreater(res["ttlMs"], 0)
        self.assertTrue(res["instructions"])
        for res in (self.modern("tools/list")["result"], self.call("journal_status")):
            self.assertEqual(res["resultType"], "complete")
            self.assertEqual(res["_meta"][mcp.META_SERVER_INFO]["version"], mcp.MCP_VERSION)

    def test_per_request_metadata_is_required(self):
        srv = mcp.Server(self.home, "en")              # vierge de toute poignée de main · virgin of any handshake
        for params in ({}, {"_meta": {"other": 1}}, {"_meta": {mcp.META_VERSION: mcp.MODERN}},
                       {"_meta": {mcp.META_CLIENT_CAPS: {}}}):
            with self.assertRaises(mcp._Rpc) as cm:
                with mcp.Guard(self.home):
                    srv.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": params})
            self.assertEqual(cm.exception.code, mcp.INVALID_PARAMS, params)
        # après la poignée de main, un `_meta` hérité sans version est servi à l'ère héritée · after the handshake, a legacy `_meta` without a version is served in the legacy era
        srv.handle({"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}})
        with mcp.Guard(self.home):
            self.assertIn("tools", srv.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {"_meta": {"progressToken": 7}}})["result"])
        with self.assertRaises(mcp._Rpc) as cm:
            with mcp.Guard(self.home):
                self.srv.handle({"jsonrpc": "2.0", "id": 1, "method": "server/discover", "params": {"_meta": {"x": 1}}})
        self.assertEqual(cm.exception.code, mcp.INVALID_PARAMS)

    def test_unsupported_version_names_the_supported_ones(self):
        bad = dict(META, **{mcp.META_VERSION: "1900-01-01"})
        with self.assertRaises(mcp._Rpc) as cm:
            with mcp.Guard(self.home):
                self.srv.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {"_meta": bad}})
        self.assertEqual(cm.exception.code, mcp.UNSUPPORTED_PROTOCOL_VERSION)
        self.assertEqual(cm.exception.data, {"supported": mcp.SUPPORTED, "requested": "1900-01-01"})

    def test_ping_is_retired_in_the_modern_era(self):
        with self.assertRaises(mcp._Rpc) as cm:
            self.modern("ping")
        self.assertEqual(cm.exception.code, mcp.METHOD_NOT_FOUND)


class TestProtocolErrors(_Base):
    def test_json_rpc_faults_are_named(self):
        cases = [
            ([], mcp.INVALID_REQUEST),                                              # un lot · a batch
            ({"jsonrpc": "1.0", "id": 1, "method": "ping"}, mcp.INVALID_REQUEST),
            ({"jsonrpc": "2.0", "id": None, "method": "ping"}, mcp.INVALID_REQUEST),
            ({"jsonrpc": "2.0", "id": [1], "method": "ping"}, mcp.INVALID_REQUEST),
            ({"jsonrpc": "2.0", "method": "nope.nope", "id": 1}, mcp.METHOD_NOT_FOUND),
            ({"jsonrpc": "2.0", "method": "tools/call", "id": 1, "params": {"name": 7}}, mcp.INVALID_PARAMS),
            ({"jsonrpc": "2.0", "method": "tools/call", "id": 1, "params": {"name": "journal_status", "arguments": []}}, mcp.INVALID_PARAMS),
        ]
        for msg, code in cases:
            with self.assertRaises(mcp._Rpc) as cm:
                with mcp.Guard(self.home):
                    self.srv.handle(msg)
            self.assertEqual(cm.exception.code, code, msg)

    def test_unknown_tool_is_a_protocol_error_bad_arguments_an_execution_error(self):
        with self.assertRaises(mcp._Rpc) as cm:
            self.call("nope")
        self.assertEqual(cm.exception.code, mcp.INVALID_PARAMS)
        self.assertIn("Unknown tool", cm.exception.message)
        r = self.call("journal_read", {"limit": "x"})
        self.assertTrue(r["isError"])
        self.assertIn("limit must be an integer", r["structuredContent"]["error"])
        r = self.call("entry_proof", {})
        self.assertTrue(r["isError"])
        self.assertIn("missing required", r["structuredContent"]["error"])
        r = self.call("journal_status", {"home": "/elsewhere"})
        self.assertTrue(r["isError"])
        self.assertIn("unknown argument", r["structuredContent"]["error"])

    def test_parse_errors_over_the_stream(self):
        srv = mcp.Server(self.home, "en")
        out = io.BytesIO()
        with mcp.Guard(self.home):
            mcp.serve(srv, io.BytesIO(b"not json\n\n[1,2]\n{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"ping\"}\n"), out)
        lines = [json.loads(x) for x in out.getvalue().splitlines()]
        self.assertEqual([x.get("error", {}).get("code") for x in lines], [-32700, -32600, None])
        self.assertEqual([x["id"] for x in lines], [None, None, 1])
        self.assertEqual(lines[2]["result"], {})           # le ping hérité répond avant la poignée de main · legacy ping answers before the handshake
        self.assertEqual(len(lines), 3)                     # la ligne vide n'est pas un message · the empty line is no message


class TestToolsAgainstAJournal(_Base):
    def test_verify_binds_to_the_callers_key_and_anchor(self):
        v = self.content("journal_verify")
        self.assertTrue(v["ok"])
        self.assertEqual((v["entries"], v["sealed"], v["head_seq"]), (9, 1, 9))
        self.assertEqual(v["public_key"], self.pub)
        self.assertIsNone(v["pinned_public_key"])
        self.assertTrue(self.content("journal_verify", {"expected_pubkey": self.pub})["ok"])
        v = self.content("journal_verify", {"expected_pubkey": BAD_KEY})
        self.assertFalse(v["ok"])
        self.assertTrue(any("signature invalid" in e for e in v["errors"]))
        head = self.content("journal_status")
        self.assertTrue(self.content("journal_verify", {"anchor": {"head_seq": 9, "head_hash": head["head_hash"],
                                                                   "last_manifest_hash": head["last_manifest_hash"]}})["ok"])
        v = self.content("journal_verify", {"anchor": {"head_seq": 9, "head_hash": BAD_KEY}})
        self.assertFalse(v["ok"])
        self.assertTrue(any("external anchor" in e for e in v["errors"]))
        v = self.content("journal_verify", {"anchor": {"head_seq": 99, "head_hash": head["head_hash"]}})
        self.assertFalse(v["ok"])
        self.assertTrue(any("truncated" in e for e in v["errors"]))

    def test_status_reads_the_head_and_the_public_key(self):
        s = self.content("journal_status")
        self.assertEqual(s["format"], 2)
        self.assertEqual((s["head_seq"], s["manifests"], s["public_key"], s["verified_ok"]), (9, 1, self.pub, True))
        self.assertEqual(s["log_receipts"], 0)

    def test_read_resumes_and_filters(self):
        r = self.content("journal_read", {"limit": 4})
        self.assertEqual([e["seq"] for e in r["entries"]], [1, 2, 3, 4])
        self.assertEqual((r["count"], r["next_seq"], r["truncated"]), (4, 5, True))
        r = self.content("journal_read", {"since_seq": 4, "limit": 100})
        self.assertEqual([e["seq"] for e in r["entries"]], [5, 6, 7, 8, 9])
        self.assertEqual((r["next_seq"], r["truncated"]), (10, False))   # next_seq dit où reprendre · next_seq tells where to resume
        r = self.content("journal_read", {"stream": "system"})
        self.assertEqual([e["type"] for e in r["entries"]], ["act", "act", "act", "act"])
        r = self.content("journal_read", {"type": "session.turn"})
        self.assertEqual(r["count"], 2)
        # chaque entrée relue se recompute · every re-read entry recomputes
        from triade.journal import entry_hash
        for e in r["entries"]:
            body = {k: e[k] for k in ("seq", "ts", "type", "stream", "prev", "payload")}
            self.assertEqual(entry_hash(e["prev"], body), e["hash"])

    def test_proof_and_verify_proof(self):
        p = self.content("entry_proof", {"seq": 2})
        self.assertEqual((p["v"], p["seg"], p["seq"]), (2, 1, 2))
        self.assertTrue(p["merkle_path"])
        v = self.content("verify_proof", {"proof": p, "expected_pubkey": self.pub})
        self.assertTrue(v["ok"])
        self.assertEqual(v["expected_pubkey"], self.pub)
        self.assertFalse(self.content("verify_proof", {"proof": p, "expected_pubkey": BAD_KEY})["ok"])
        forged = json.loads(json.dumps(p))
        forged["entry"]["payload"]["i"] = 99
        v = self.content("verify_proof", {"proof": forged, "expected_pubkey": self.pub})
        self.assertFalse(v["ok"])
        self.assertTrue(any("hash mismatch" in e for e in v["errors"]))
        forged = json.loads(json.dumps(p))
        forged["merkle_path"] = []
        self.assertFalse(self.content("verify_proof", {"proof": forged, "expected_pubkey": self.pub})["ok"])
        r = self.call("entry_proof", {"seq": 9})           # le segment actif n'est pas scellé · the active segment is not sealed
        self.assertTrue(r["isError"])
        self.assertIn("not in a sealed segment", r["structuredContent"]["error"])

    def test_session_status_proves_the_erasure_without_the_plaintext(self):
        s = self.content("session_status", {"sid": "s-demo"})
        self.assertEqual((s["exists"], s["turns"], s["checkpoints"], s["last_checkpoint_seq"]), (True, 2, 1, 7))
        self.assertEqual((s["first_seq"], s["last_seq"]), (4, 8))
        self.assertEqual(s["key"], "destroyed")
        self.assertEqual(s["destroyed_seq"], 8)
        cert = s["erasure_certificate"]
        for k in ("sid", "key_fingerprint", "method", "key_filesystem", "residue_risk", "bytes", "destroyed_at"):
            self.assertIn(k, cert)
        self.assertEqual(cert["method"], "overwrite-then-unlink")
        self.assertTrue(s["journal_verified"])
        self.assertNotIn("mot-de-passe-secret", json.dumps(s, ensure_ascii=False))
        self.assertNotIn("Bonjour", json.dumps(s, ensure_ascii=False))
        self.assertNotIn("démo", json.dumps(s, ensure_ascii=False))
        s = self.content("session_status", {"sid": "s-never"})
        self.assertEqual((s["exists"], s["key"]), (False, None))
        self.assertTrue(self.call("session_status", {"sid": "../etc"})["isError"])

    def test_log_receipt_without_receipt_is_an_execution_error(self):
        r = self.call("verify_log_receipt")
        self.assertTrue(r["isError"])
        self.assertIn("no transparency-log receipt", r["structuredContent"]["error"])


class TestReadOnlyAndKeyless(_Base):
    def test_the_home_is_byte_for_byte_untouched_and_only_readable_files_open(self):
        before = _tree(self.home)
        with mcp.Guard(self.home) as g:
            for name, _fn, _o, schema, _fr, _en in mcp.TOOLS:
                args = {"entry_proof": {"seq": 1}, "verify_proof": {"proof": self.content("entry_proof", {"seq": 1}), "expected_pubkey": self.pub},
                        "session_status": {"sid": "s-demo"}}.get(name, {})
                self.call(name, args)
            opened = set(g.opened)
        self.assertEqual(_tree(self.home), before)
        self.assertIn("keys/identity.pub", opened)
        self.assertIn("journal/manifests.jl", opened)
        for forbidden in ("keys/identity.seed", "keys/kek.bin", "keys/kek.json"):
            self.assertNotIn(forbidden, opened)
            self.assertFalse(any(p.startswith("keys/sessions") for p in opened))

    def test_writes_and_mutations_are_refused_and_named(self):
        with mcp.Guard(self.home):
            with self.assertRaises(mcp.ReadOnlyError):
                open(os.path.join(self.home, "journal", "x"), "w")
            with self.assertRaises(mcp.ReadOnlyError):
                open("/tmp/anywhere-%d" % os.getpid(), "w")
            with self.assertRaises(mcp.ReadOnlyError):
                os.open(os.path.join(self.home, "journal", "y"), os.O_WRONLY | os.O_CREAT)
            with self.assertRaises(mcp.ReadOnlyError):
                os.remove(os.path.join(self.home, "journal", "FORMAT"))
            with self.assertRaises(mcp.ReadOnlyError):
                os.makedirs(os.path.join(self.home, "journal", "z"))
            with self.assertRaises(mcp.ReadOnlyError):
                open(os.path.join(self.home, "keys", "identity.seed"), "rb")
            with self.assertRaises(mcp.ReadOnlyError):
                open(os.path.join(self.home, "keys", "kek.bin"), "rb")
            with self.assertRaises(mcp.ReadOnlyError):
                open(os.path.join(self.home, "keys", "sessions", "s-demo.wrapped"), "rb")
            with self.assertRaises(mcp.ReadOnlyError):
                self.srv.j.lock()
            with self.assertRaises(mcp.ReadOnlyError):
                self.srv.j.append("act", {})
            with self.assertRaises(mcp.ReadOnlyError):
                self.srv.j.seal()
            self.assertIsNone(self.srv.j._seed)
            self.assertFalse(self.srv.j.has_private_key())
        # la garde levée, les gestes redeviennent possibles · the guard lifted, gestures are possible again
        j = Journal(self.home)
        with j:
            j.append("act", {"after": "guard"})
        self.assertEqual(j.verify().head_seq, 10)

    def test_a_torn_tail_is_told_not_repaired(self):
        d, home = _home("triade-mcp-torn-")
        try:
            _build(home)
            seg = os.path.join(home, "journal", "seg-00000002.jl")
            with open(seg, "ab") as fh:
                fh.write(b'{"seq":10,"ts":"2026-01-01T00:00:00.000000Z","type":"act","stream":"system","prev":"')
            size = os.path.getsize(seg)
            srv = mcp.Server(home, "en")
            with mcp.Guard(home):
                r = srv.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "journal_read", "arguments": {}, "_meta": dict(META)}})
                self.assertTrue(r["result"]["isError"])
                self.assertIn("torn write", r["result"]["structuredContent"]["error"])
                r = srv.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "journal_verify", "arguments": {}, "_meta": dict(META)}})
                self.assertFalse(r["result"]["structuredContent"]["ok"])
                self.assertTrue(any("malformed line" in e for e in r["result"]["structuredContent"]["errors"]))
            self.assertEqual(os.path.getsize(seg), size)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_a_home_without_a_format_2_journal_is_refused(self):
        d = tempfile.mkdtemp(prefix="triade-mcp-none-")
        try:
            with self.assertRaises(mcp.JournalError):
                mcp.ReadOnlyJournal(d)
            # en processus séparé : la ligne de commande nomme le domicile sans journal · in a separate process: the command line names the journal-less home
            p = subprocess.run([sys.executable, "-m", "triade.mcp", "--home", d], capture_output=True, text=True, timeout=120,
                               env=dict(os.environ, PYTHONPATH=ROOT, PYTHONDONTWRITEBYTECODE="1"))
            self.assertEqual(p.returncode, 1)
            self.assertIn("no TRIADE format-2 journal", p.stderr)
            self.assertEqual(p.stdout, "")
        finally:
            shutil.rmtree(d, ignore_errors=True)


class TestStdioFraming(unittest.TestCase):
    def test_a_real_pipe_serves_both_eras_and_exits_at_eof(self):
        d, home = _home("triade-mcp-pipe-")
        try:
            _build(home)
            before = _tree(home)
            env = dict(os.environ, PYTHONPATH=ROOT, PYTHONDONTWRITEBYTECODE="1")
            p = subprocess.Popen([sys.executable, "-m", "triade.mcp", "--home", home], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, env=env)
            reqs = [
                {"jsonrpc": "2.0", "id": 1, "method": "server/discover", "params": {"_meta": dict(META)}},
                {"jsonrpc": "2.0", "id": "a", "method": "tools/call", "params": {"name": "journal_status", "arguments": {}, "_meta": dict(META)}},
                {"jsonrpc": "2.0", "id": 2, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": 3, "method": "ping"},
                {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "journal_status", "arguments": {}}},
            ]
            payload = "".join(json.dumps(r) + "\n" for r in reqs)
            out, err = p.communicate(payload.encode("utf-8"), timeout=120)
            self.assertEqual(p.returncode, 0, err)
            lines = out.decode("utf-8").split("\n")
            self.assertEqual(lines[-1], "")
            lines = lines[:-1]
            msgs = [json.loads(x) for x in lines]
            self.assertEqual([m["id"] for m in msgs], [1, "a", 2, 3, 4])
            self.assertEqual(msgs[0]["result"]["resultType"], "complete")
            self.assertEqual(msgs[2]["result"]["protocolVersion"], "2025-06-18")
            self.assertEqual(msgs[3]["result"], {})
            self.assertNotIn("resultType", msgs[4]["result"])
            self.assertEqual(msgs[4]["result"]["structuredContent"]["head_seq"], 9)
            self.assertEqual(err, b"")
            self.assertEqual(_tree(home), before)
        finally:
            shutil.rmtree(d, ignore_errors=True)


@unittest.skipUnless(anchor._EC, "la bibliothèque cryptography est absente · the cryptography library is absent")
class TestLogReceipt(unittest.TestCase):
    """Le reçu du registre éprouvé par l'outil, contre un faux registre local aux vraies clés.
    The log receipt proven by the tool, against a local mock log with real keys."""

    @classmethod
    def setUpClass(cls):
        try:
            from tests.test_v2 import _MockRekor
        except ImportError:
            from test_v2 import _MockRekor
        cls.log = _MockRekor()
        cls.d, cls.home = _home("triade-mcp-rekor-")
        j = Journal(cls.home, max_entries=20)
        with j:
            j.ensure_identity()
            for i in range(3):
                j.append("act", {"i": i})
            m = j.seal()
            seed = j._seed
        cls.manifest = dict(j.manifests()[-1])
        cls.manifest["pubkey"] = j.public_key().hex()
        receipt = anchor.rekor_submit(cls.manifest, url=cls.log.url, seed=seed)
        receipt["manifest_hash"] = m["hash"]
        receipt["seg"] = m["seg"]
        rdir = os.path.join(cls.home, "anchors", "rekor")
        os.makedirs(rdir, mode=0o700, exist_ok=True)
        cls.path = os.path.join(rdir, "seg-%08d.json" % m["seg"])
        with open(cls.path, "w", encoding="utf-8") as fh:
            json.dump(receipt, fh, sort_keys=True, indent=1)
        anchor.pin_key(os.path.join(cls.home, "anchors", "rekor.pem"), cls.log.pem)
        cls.srv = mcp.Server(cls.home, "en")

    @classmethod
    def tearDownClass(cls):
        cls.log.stop()
        shutil.rmtree(cls.d, ignore_errors=True)

    def call(self, args):
        with mcp.Guard(self.home):
            return self.srv.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
                "name": "verify_log_receipt", "arguments": args, "_meta": dict(META)}})["result"]

    def test_the_receipt_is_proven_end_to_end(self):
        r = self.call({"rekor_url": self.log.url})
        self.assertFalse(r.get("isError", False), r)
        c = r["structuredContent"]
        self.assertTrue(c["ok"], c)
        # le faux registre ne joint pas de point de contrôle à la preuve : la racine se rattache par une preuve de cohérence
        # the mock log joins no checkpoint to the proof: the root binds through a consistency proof
        for k in ("hash_matches", "inclusion_proof", "checkpoint_signature", "consistency", "signed_entry_timestamp"):
            self.assertTrue(c["checks"][k], k)
        self.assertEqual((c["seg"], c["manifest_hash"]), (self.manifest["seg"], self.manifest["hash"]))
        self.assertTrue(c["pinned_log_key"])
        self.assertTrue(self.call({"seg": self.manifest["seg"], "rekor_url": self.log.url})["structuredContent"]["ok"])

    def test_a_segment_without_receipt_and_a_forged_receipt_fail(self):
        r = self.call({"seg": 99, "rekor_url": self.log.url})
        self.assertTrue(r["isError"])
        self.assertIn("no receipt for segment 99", r["structuredContent"]["error"])
        r = self.call({"rekor_url": "http://insecure.example"})
        self.assertTrue(r["isError"])
        with open(self.path, "r", encoding="utf-8") as fh:
            forged = json.load(fh)
        forged["logIndex"] = 99
        with open(self.path, "r", encoding="utf-8") as fh:
            original = fh.read()
        try:
            with open(self.path, "w", encoding="utf-8") as fh:
                json.dump(forged, fh)
            r = self.call({"rekor_url": self.log.url})
            self.assertFalse(r.get("isError", False))
            self.assertFalse(r["structuredContent"]["ok"])
            self.assertTrue(r["structuredContent"]["errors"])
        finally:
            with open(self.path, "w", encoding="utf-8") as fh:
                fh.write(original)                    # le reçu vrai revient · the true receipt returns


class TestTsaReceipt(_Base):
    """Le huitième outil — un reçu RFC 3161 éprouvé sans réseau, à la racine que l'APPELANT nomme · the eighth tool — an RFC 3161 receipt proven with no network, against the root the CALLER names."""

    ROOT_FP = "a6379e7cecc05faa3cbf076013d745e327bbbaa38c0b9af22469d4701d18aabc"   # la racine FreeTSA publiée · the published FreeTSA root
    ROOT_PEM = open(os.path.join(ROOT, "tests", "vectors", "freetsa-racine-2026-12-29.pem"), encoding="ascii").read()
    PIN = {"root_pem": ROOT_PEM, "root_sha256": ROOT_FP}

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        d = os.path.join(cls.home, "anchors", "tsa")
        os.makedirs(d, mode=0o700)
        # un vrai jeton d'une autorité publique, gelé au dossier des ancres · a real token of a public authority, frozen in the anchors folder
        shutil.copy(os.path.join(ROOT, "tests", "vectors", "tsa-recu-reel-20261230.json"), os.path.join(d, "seg-00000001.json"))

    def test_the_real_receipt_verifies_against_the_root_the_caller_names(self):
        try:
            import cryptography  # noqa: F401
        except Exception:  # noqa: BLE001
            self.skipTest("la bibliothèque cryptography est absente : la signature du jeton ne se vérifie pas · the cryptography library is absent: the token's signature is not verified")
        r = self.call("verify_tsa_receipt", dict(self.PIN))
        self.assertFalse(r.get("isError"), r)
        c = r["structuredContent"]
        self.assertTrue(c["ok"], c["errors"])
        self.assertTrue(c["root_named_by_caller"])
        self.assertTrue(c["signature_verified"])
        self.assertEqual(c["seg"], 1)
        self.assertIn("none", c["network"])
        self.assertTrue(str(c["gen_time"]).startswith("20261229211221"), c["gen_time"])

    def test_a_wrong_root_or_a_missing_root_never_presumes_trust(self):
        r = self.call("verify_tsa_receipt", {**self.PIN, "root_sha256": "00" * 32})
        self.assertFalse(r["structuredContent"]["ok"])
        r = self.call("verify_tsa_receipt", {})
        self.assertFalse(r["structuredContent"]["root_named_by_caller"])
        self.assertFalse(r["structuredContent"]["ok"])
        r = self.call("verify_tsa_receipt", {"root_pem": self.ROOT_PEM})
        self.assertFalse(r["structuredContent"]["root_named_by_caller"])
        self.assertFalse(r["structuredContent"]["ok"])
        self.assertTrue(self.call("verify_tsa_receipt", {"root_sha256": "abc"})["isError"])
        self.assertTrue(self.call("verify_tsa_receipt", {"root_pem": "not a certificate"})["isError"])
        self.assertTrue(self.call("verify_tsa_receipt", {"seg": 2, **self.PIN})["isError"])

    def test_the_tool_opens_no_network_and_is_listed(self):
        names = [t[0] for t in mcp.TOOLS]
        self.assertEqual(len(names), 8)
        self.assertIn("verify_tsa_receipt", names)
        opened = [t[2] for t in mcp.TOOLS if t[0] == "verify_tsa_receipt"]
        self.assertEqual(opened, [False])
        before = _tree(self.home)
        self.call("verify_tsa_receipt", dict(self.PIN))
        self.assertEqual(before, _tree(self.home))


RUST_BINARY = None
for _profile in ("release", "debug"):
    _p = os.path.abspath(os.path.join(ROOT, "..", "triade-rs", "target", _profile, "triade-rs"))
    if os.path.isfile(_p) and os.access(_p, os.X_OK):
        RUST_BINARY = _p
        break
RUST_META = {mcp.META_VERSION: mcp.MODERN, mcp.META_CLIENT_CAPS: {}}


def _rust_lines(home, lines, lang="en"):
    """Le serveur Rust sur un vrai tuyau, les mêmes trames JSON-RPC · the Rust server over a real pipe, the same JSON-RPC frames."""
    p = subprocess.run([RUST_BINARY, "serve-mcp", "--home", home, "--lang", lang], input="".join(l + "\n" for l in lines),
                       capture_output=True, text=True, timeout=120)
    return p.returncode, [json.loads(x) for x in p.stdout.splitlines() if x.strip()], p.stderr


@unittest.skipUnless(RUST_BINARY and anchor._EC, "le binaire triade-rs n'est pas construit, ou la bibliothèque cryptography est absente · the triade-rs binary is not built, or the cryptography library is absent")
class TestRustParityEightTools(_Base):
    """Les deux serveurs, un seul domicile : les huit outils rendent des verdicts identiques — le reçu RFC 3161
    réel, une empreinte fausse, aucune racine, un jeton forgé d'un bit — et le serveur Rust n'ouvre rien en écriture.
    The two servers, one home: the eight tools return identical verdicts — the real RFC 3161 receipt, a wrong
    fingerprint, no root, a token forged by one bit — and the Rust server opens nothing for writing."""

    PIN = TestTsaReceipt.PIN
    E_PIN = "racine : l'empreinte du certificat de confiance ne correspond pas à l'épinglage · root: the trusted certificate's fingerprint does not match the pin"

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        d = os.path.join(cls.home, "anchors", "tsa")
        os.makedirs(d, mode=0o700)
        shutil.copy(os.path.join(ROOT, "tests", "vectors", "tsa-recu-reel-20261230.json"), os.path.join(d, "seg-00000001.json"))

    def rust(self, name, args):
        frame = json.dumps({"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"_meta": dict(RUST_META), "name": name, "arguments": args}})
        code, msgs, err = _rust_lines(self.home, [frame])
        self.assertEqual(code, 0, err)
        self.assertEqual(len(msgs), 1, err)
        self.assertNotIn("error", msgs[0], msgs[0])
        return msgs[0]["result"]

    def same(self, name, args):
        """Les deux serveurs, la même requête : le contenu structuré doit être identique · both servers, one request: the structured content must be identical."""
        py, rs = self.call(name, args), self.rust(name, args)
        self.assertEqual(rs.get("isError", False), py.get("isError", False), (name, args, rs, py))
        self.assertEqual(rs["structuredContent"], py["structuredContent"], (name, args))
        return rs["structuredContent"]

    def test_01_the_real_receipt_bears_identical_verdicts(self):
        self.same("verify_tsa_receipt", {"seg": 1, **self.PIN})
        c = self.same("verify_tsa_receipt", dict(self.PIN))          # le dernier reçu par défaut · the latest receipt by default
        self.assertTrue(c["ok"], c["errors"])
        self.assertTrue(c["signature_verified"])
        self.assertEqual(c["checks"]["time"], "2026-12-29T21:12:21.802000+00:00")
        self.assertEqual(c["serial"], 188569125)
        self.assertIn("none", c["network"])

    def test_02_a_wrong_fingerprint_bears_identical_verdicts(self):
        c = self.same("verify_tsa_receipt", {**self.PIN, "root_sha256": "00" * 32})
        self.assertFalse(c["ok"])
        self.assertEqual(c["errors"], [self.E_PIN])
        self.assertFalse(c["signature_verified"])

    def test_03_no_root_presumes_nothing_identically(self):
        for args in ({}, {"root_pem": TestTsaReceipt.ROOT_PEM}, {"root_sha256": TestTsaReceipt.ROOT_FP}):
            c = self.same("verify_tsa_receipt", args)
            self.assertFalse(c["ok"], args)
            self.assertFalse(c["root_named_by_caller"], args)

    def test_04_a_forged_token_is_refused_identically(self):
        import base64
        tdir = os.path.join(self.home, "anchors", "tsa")
        with open(os.path.join(ROOT, "tests", "vectors", "tsa-recu-reel-20261230.json"), encoding="utf-8") as fh:
            real = json.load(fh)
        token = base64.b64decode(real["token_b64"])
        flips = [(2, token.index(bytes.fromhex(real["imprint_hex"]))), (3, len(token) - 1)]   # l'empreinte, la signature · the imprint, the signature
        try:
            for seg, at in flips:
                raw = bytearray(token)
                raw[at] ^= 1                                                 # un bit, et un seul · one bit, and one alone
                forged = dict(real, token_b64=base64.b64encode(bytes(raw)).decode("ascii"), seg=seg)
                with open(os.path.join(tdir, "seg-%08d.json" % seg), "w", encoding="utf-8") as fh:
                    json.dump(forged, fh, sort_keys=True, indent=1)
                c = self.same("verify_tsa_receipt", {"seg": seg, **self.PIN})
                self.assertFalse(c["ok"], seg)
                self.assertTrue(c["errors"], seg)
                self.assertFalse(c["signature_verified"], seg)
        finally:
            for seg, _ in flips:
                os.remove(os.path.join(tdir, "seg-%08d.json" % seg))

    def test_05_bad_arguments_are_execution_errors_in_both_servers(self):
        for args in ({"root_sha256": "abc"}, {"root_pem": "not a certificate"}, {"seg": 9, **self.PIN}, {"nope": 1}):
            py, rs = self.call("verify_tsa_receipt", args), self.rust("verify_tsa_receipt", args)
            self.assertTrue(py.get("isError"), args)
            self.assertTrue(rs.get("isError"), args)
            self.assertEqual(py["structuredContent"]["tool"], rs["structuredContent"]["tool"])
        self.assertIn("no receipt for segment 9", self.rust("verify_tsa_receipt", {"seg": 9, **self.PIN})["structuredContent"]["error"])

    def test_06_the_legacy_era_serves_the_eighth_tool_identically(self):
        frames = [json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}}),
                  json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}),
                  json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "verify_tsa_receipt", "arguments": dict(self.PIN)}})]
        code, msgs, err = _rust_lines(self.home, frames)
        self.assertEqual(code, 0, err)
        self.assertEqual(len(msgs), 3)
        self.assertEqual([t["name"] for t in msgs[1]["result"]["tools"]], [t[0] for t in mcp.TOOLS])
        self.assertNotIn("resultType", msgs[2]["result"])
        self.assertEqual(msgs[2]["result"]["structuredContent"], self.content("verify_tsa_receipt", dict(self.PIN)))

    def test_07_all_eight_tools_agree_and_the_rust_server_writes_nothing(self):
        proof = self.content("entry_proof", {"seq": 1})
        cases = [("journal_verify", {}), ("journal_verify", {"expected_pubkey": BAD_KEY}), ("journal_status", {}), ("journal_read", {"limit": 4}),
                 ("entry_proof", {"seq": 2}), ("verify_proof", {"proof": proof, "expected_pubkey": self.pub}), ("session_status", {"sid": "s-demo"}),
                 ("verify_tsa_receipt", dict(self.PIN)), ("verify_tsa_receipt", {"root_sha256": "00" * 32, "root_pem": TestTsaReceipt.ROOT_PEM})]
        before = _tree(self.home)
        for name, args in cases:
            py, rs = self.call(name, args)["structuredContent"], self.rust(name, args)["structuredContent"]
            self.assertEqual(rs.get("ok"), py.get("ok"), (name, args))
            if name == "verify_tsa_receipt":                      # le huitième outil : verdicts identiques, errements compris · the eighth tool: identical verdicts, errors included
                self.assertEqual(rs.get("errors"), py.get("errors"), (name, args))
        self.assertEqual(_tree(self.home), before)
        # aucun reçu du registre : l'outil le dit dans les deux serveurs · no log receipt: both servers say it
        py, rs = self.call("verify_log_receipt", {}), self.rust("verify_log_receipt", {})
        self.assertTrue(py["isError"] and rs["isError"])
        self.assertEqual(_tree(self.home), before)
