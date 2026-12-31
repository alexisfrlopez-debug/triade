"""Épreuves différentielles : journaux aléatoires longs, écrits par l'une des implantations, vérifiés par les deux.

    python3 tests/run.py                         (la voie de la machine · the machine's route)
    python3 tests/run.py --backend python        (la voie Python pur · the pure-Python route)

FR — Un générateur explicite (LCG 64 bits, graine fixée) bâtit des journaux longs : des entrées aux charges utiles
nouées (Unicode, entiers de toute taille, listes, booléens, clés astrales), des scellés, des sessions IA créées,
alimentées, détruites. La moitié des journaux s'écrit par l'implantation Python, l'autre par le binaire Rust ; puis
chaque journal se vérifie PAR LES DEUX et les verdicts doivent être égaux champ pour champ (tête, racine, comptes,
signature, erreurs). Les preuves d'inclusion se croisent (l'une produite par Python, vérifiée par Rust, et réciproquement).
Alors six altérations s'appliquent à une copie (octet basculé dans un segment scellé ou ouvert, queue tronquée, ligne
dupliquée, deux lignes voisinées, manifeste altéré, clefs retirées) : les deux implantations doivent dire la même chose —
même verdict, mêmes genres d'erreur. Un écart est un défaut de l'une ou de l'autre, nommé. Le faufilage déterministe
trouve ce que la relecture manque ; le différenciel trouve ce qu'une seule implantation se trompe à ignorer.
EN — An explicit generator (64-bit LCG, fixed seed) builds long journals: entries with knotted payloads (Unicode,
integers of every size, lists, booleans, astral keys), seals, AI sessions created, fed, destroyed. Half the journals are
written by the Python implementation, half by the Rust binary; then every journal is verified BY BOTH and the verdicts
must be equal field for field (head, root, counts, signature, errors). Inclusion proofs cross (one produced by Python,
verified by Rust, and conversely). Then six alterations are applied to a copy (a byte flipped in a sealed or open segment,
a truncated tail, a duplicated line, two neighbouring lines swapped, an altered manifest, keys removed): both
implementations must say the same thing — same verdict, same error kinds. A divergence is a defect of one or the other,
named. Deterministic fuzzing finds what re-reading misses; the differential finds what only one implementation gets wrong.
"""
import json
import os
import random
import re
import shutil
import stat
import subprocess
import tempfile
import unittest

from triade.journal import Journal, canonical_json, PayloadError

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BINARY = None
for _profile in ("release", "debug"):
    _p = os.path.join(ROOT, "..", "triade-rs", "target", _profile, "triade-rs")
    if os.path.isfile(_p) and os.access(_p, os.X_OK):
        BINARY = os.path.abspath(_p)
        break
WHY = "le binaire triade-rs n'est pas construit sur cette machine (cargo build --release dans triade-rs/) · the triade-rs binary is not built on this machine (cargo build --release in triade-rs/)"

# le générateur explicite : la même graine donne les mêmes journaux, d'une machine à l'autre · the explicit generator: the
# same seed yields the same journals, from machine to machine
SEED = 0x5A1ADE2026
N_JOURNALS = 24
OPS_MIN, OPS_MAX = 40, 160

ALPHABETS = ["latin", "CJK", "emoji", "rtl", "combining", "ascii"]


def _rng(seed):
    return random.Random(seed)


def _string(rng):
    kind = rng.choice(ALPHABETS)
    n = rng.choice([0, 1, 2, 7, 40, 300])
    if kind == "latin":
        return "".join(rng.choice("éèêëàâäîïôöûüçÉÀÇœæ«»—’") for _ in range(n))
    if kind == "CJK":
        return "".join(chr(rng.randint(0x4E00, 0x9FFF)) for _ in range(n))
    if kind == "emoji":
        return "".join(chr(rng.randint(0x1F300, 0x1F64F)) for _ in range(n))
    if kind == "rtl":
        return "".join(chr(rng.randint(0x0590, 0x05FF)) for _ in range(n))
    if kind == "combining":
        return "e" + "".join(chr(rng.randint(0x0300, 0x036F)) for _ in range(n))
    return "".join(chr(rng.randint(0x20, 0x7E)) for _ in range(n))


def _value(rng, depth=0):
    """Une charge utile nouée : objets, listes, entiers de toute taille, chaînes de tous alphabets — jamais de flottant
    (le sous-ensemble I-JSON du format 2 les refuse). · a knotted payload: objects, lists, integers of every size,
    strings of every alphabet — never a float (format 2's I-JSON subset refuses them)."""
    k = rng.randint(0, 9 if depth < 2 else 6)
    if k == 0:
        # tout entier tient dans I-JSON : au-delà de +/-(2^53-1) le format refuse — l'épreuve 02 le vérifie à part · every
        # integer fits I-JSON: beyond +/-(2^53-1) the format refuses — trial 02 checks it apart
        return rng.choice([0, 1, -1, 2 ** 53 - 1, -(2 ** 53 - 1), rng.randint(-10 ** 12, 10 ** 12)])
    if k == 1:
        return rng.choice([True, False, None])
    if k in (2, 3, 4):
        return _string(rng)
    if k == 5:
        return [_value(rng, depth + 1) for _ in range(rng.randint(0, 4))]
    return {_string(rng) or "k%d" % i: _value(rng, depth + 1) for i in range(rng.randint(0, 4))}


def _op(rng, state):
    """L'opération suivante : entrée, scellé, session — l'état suit les sessions ouvertes, pour que tour et destruction
    visent une session qui existe. · the next operation: entry, seal, session — the state follows the open sessions, so
    a turn or a destruction targets a session that exists."""
    r = rng.random()
    if r < 0.72:
        # la charge utile est un OBJET (le format 2 l'exige), noué à l'intérieur · the payload is an OBJECT (format 2 requires it), knotted within
        payload = {(_string(rng) or "k%d" % i): _value(rng) for i in range(rng.randint(0, 5))}
        return ("append", rng.choice(["act", "note", "mcp.call", "mcp.result", "identity.check", "épreuve"]), payload, rng.choice(["system", "agent", "user", "flux-é"]))
    if r < 0.86:
        return ("seal", rng.choice(["manual", "rotation", "session close", "ancrage"]))
    if r < 0.92 and state["open"]:
        return ("turn", rng.choice(state["open"]), rng.choice(["user", "assistant", "tool", "system"]), _string(rng))
    if r < 0.96 and len(state["open"]) > 1:
        return ("destroy", state["open"].pop(rng.randrange(len(state["open"]))))
    sid = "s-%d" % state["n"]
    state["open"].append(sid)
    state["n"] += 1
    return ("create", sid, _string(rng))


def _run(*args):
    p = subprocess.run([BINARY, *args], capture_output=True, text=True, timeout=300)
    return p.returncode, p.stdout, p.stderr


def _rust_json(*args):
    rc, out, err = _run(*args)
    try:
        return rc, json.loads(out)
    except json.JSONDecodeError:
        return rc, {"_stdout": out[-400:], "_stderr": err[-400:]}


def _write_with_python(home, ops):
    """Écrit le journal par l'implantation de référence ; rend les identifiants de session créés. · writes the journal
    through the reference implementation; returns the created session ids."""
    from triade.sessions import SessionStore
    state = {"open": [], "n": 0}
    j = Journal(home, max_entries=rng_of(ops).choice([10, 25, 100, 10_000]))
    with j:
        j.ensure_identity()
        store = SessionStore(j)
        store.setup_file()
        store.unlock()
        for op in ops:
            _apply_python(j, store, state, op)
    return state


def rng_of(ops):
    return _rng(SEED ^ (len(ops) * 2654435761))


def _apply_python(j, store, state, op):
    if op[0] == "append":
        j.append(op[1], op[2], stream=op[3])
    elif op[0] == "seal":
        j.seal(op[1])
    elif op[0] == "create":
        sid = store.create(op[1], op[2])
        state["open"].append(sid)
        state["n"] += 1
    elif op[0] == "turn":
        store.append_turn(op[1], op[2], op[3])
    elif op[0] == "destroy":
        store.destroy(op[1])


def _write_with_rust(home, ops):
    """Écrit le journal par le binaire Rust, à l'identique ; rend les identifiants de session créés. · writes the journal
    through the Rust binary, identically; returns the created session ids."""
    state = {"open": [], "n": 0}
    rc, v = _rust_json("init", "--home", home)
    if rc != 0:
        raise AssertionError("rust init: %s" % v)
    for op in ops:
        if op[0] == "append":
            rc, v = _rust_json("append", "--home", home, "--type", op[1], "--stream", op[3], "--json", canonical_json(op[2]))
            if rc != 0:
                raise AssertionError("rust append: %s" % v)
        elif op[0] == "seal":
            rc, v = _rust_json("seal", "--home", home, "--reason", op[1])
            if rc != 0:
                raise AssertionError("rust seal: %s" % v)
        elif op[0] == "create":
            rc, v = _rust_json("session", "create", "--home", home, "--sid", op[1], "--title", op[2])
            if rc != 0:
                raise AssertionError("rust session create: %s" % v)
            state["open"].append(op[1])
            state["n"] += 1
        elif op[0] == "turn":
            rc, _ = _rust_json("session", "turn", "--home", home, "--sid", op[1], "--role", op[2], "--text", op[3])
        elif op[0] == "destroy":
            rc, _ = _rust_json("session", "destroy", "--home", home, "--sid", op[1])
    return state


def _verdict(home):
    """Les deux verdicts, normalisés : Python rend un verdict OU lève l'erreur NOMMÉE (JournalError — la règle du lecteur),
    Rust rend un verdict ou un code de sortie avec sa ligne d'erreur ; l'exception nommée devient un verdict négatif qui
    porte son genre, et se compare pareil. · both verdicts, normalised: Python returns a verdict OR raises the NAMED error
    (JournalError — the reader's rule), Rust returns a verdict or an exit code with its error line; the named exception
    becomes a negative verdict carrying its kind, and compares alike."""
    from triade.journal import JournalError
    try:
        py = Journal(home).verify().as_dict()
    except JournalError as exc:
        py = {"ok": False, "errors": [str(exc)], "entries": None, "segments": None, "sealed": None, "head_seq": None, "head_hash": None, "last_manifest_hash": None, "signed": None, "_raised": True}
    rc, rs = _rust_json("verify", "--home", home)
    if "_stdout" in rs:
        # le binaire n'a pas rendu de JSON : sa dernière ligne d'erreur est le genre · the binary returned no JSON: its last error line is the kind
        text = (rs.get("_stderr") or rs.get("_stdout") or "").strip()
        last = text.splitlines()[-1] if text else "unreadable"
        rs = {"ok": False, "errors": [last], "_unreadable": True}
    return py, rs, rc


FIELDS = ("ok", "entries", "segments", "sealed", "head_seq", "head_hash", "last_manifest_hash", "signed")


def _kind(msg):
    """Le genre d'une erreur, par mots-clés — les deux implantations nomment pareil, à la formulation près. Les genres
    propres d'abord ; jamais « manifest » ni « seg », préfixes de la moitié des messages. · an error's kind, by keywords —
    both implementations name alike, wording aside. The specific kinds first; never "manifest" or "seg", prefixes of half
    the messages."""
    low = msg.lower()
    for word, kind in (("malformed line", "malformed line"), ("malformed entry hash", "malformed entry hash"), ("hash mismatch", "hash mismatch"),
                       ("prev_manifest mismatch", "prev_manifest mismatch"), ("prev mismatch", "prev_manifest mismatch"),
                       ("merkle root", "Merkle root"), ("merkle inclusion", "Merkle root"), ("digest mismatch", "digest mismatch"), ("bounds mismatch", "bounds mismatch"),
                       ("unsigned", "unsigned"),
                       ("signature invalid", "signature invalid"), ("signature malformed", "signature invalid"), ("signature", "signature invalid"),
                       ("writable", "writable"), ("unsealed", "unsealed"), ("torn", "torn"), ("seq", "seq"), ("format", "format"),
                       ("no public key", "no public key"), ("aucune clé publique", "no public key"),
                       ("public key", "key"), ("clé publique", "key"), ("clef", "key"), ("identity", "identity"), ("refused", "refused"),
                       ("entry missing", "entry missing"), ("entrée sans", "entry missing"), ("sans '", "entry missing"),
                       ("malformed", "malformed"), ("unexpected end", "unexpected end"), ("trailing", "trailing"), ("not found", "not found"), ("absent", "absent")):
        if word in low:
            return kind
    return msg[:30]


def _chmod_w(path):
    os.chmod(path, os.stat(path).st_mode | 0o200)


def _flip_hex(path, n):
    """Bascule un octet en gardant le caractère hexadécimal (sinon les deux voies ne lisent pas pareil — piège connu). ·
    flips a byte keeping the character hexadecimal (otherwise the two routes read differently — a known pitfall)."""
    b = bytearray(open(path, "rb").read())
    if len(b) <= n:
        return
    b[n] ^= 1
    if chr(b[n]) not in "0123456789abcdef":
        b[n] ^= 3
    # réécrire un segment scellé demande d'en ôter le mode 0444 — la réécriture le laisse voir (les deux le nomment)
    # rewriting a sealed segment asks to lift its 0444 mode — the rewriting leaves it seen (both name it)
    os.chmod(path, os.stat(path).st_mode | 0o200)
    with open(path, "wb") as fh:
        fh.write(b)


def _alterations(home, rng):
    """Six altérations, chacune une fonction sur une copie. · six alterations, each a function over a copy."""
    jdir = os.path.join(home, "journal")
    allsegs = sorted(f for f in os.listdir(jdir) if f.endswith(".jl") and f.startswith("seg-")) if os.path.isdir(jdir) else []
    segs = [f for f in allsegs if os.path.getsize(os.path.join(jdir, f)) >= 96]   # un segment vide n'a rien à altérer · an empty segment has nothing to alter
    sealed = [f for f in segs if not os.access(os.path.join(jdir, f), os.W_OK)] or segs
    out = {}
    if segs:
        s = rng.choice(segs)
        out["byte in a segment"] = lambda t, s=s: _flip_hex(os.path.join(t, "journal", s), rng.randint(10, max(11, os.path.getsize(os.path.join(home, "journal", s)) - 10)))
        out["truncated tail"] = lambda t, s=segs[-1]: (_chmod_w(os.path.join(t, "journal", s)), os.truncate(os.path.join(t, "journal", s), max(0, os.path.getsize(os.path.join(home, "journal", s)) - rng.randint(1, 200))))
        out["duplicated line"] = _dup_line(segs[-1])
        out["two lines swapped"] = _swap_lines(rng.choice(segs))
    if os.path.isfile(os.path.join(jdir, "manifests.jl")):
        out["manifest altered"] = lambda t: _flip_hex(os.path.join(t, "journal", "manifests.jl"), rng.randint(10, max(11, os.path.getsize(os.path.join(home, "journal", "manifests.jl")) - 10)))
    out["keys removed"] = lambda t: shutil.rmtree(os.path.join(t, "keys"), ignore_errors=True)
    return out


def _dup_line(seg):
    def f(t):
        p = os.path.join(t, "journal", seg)
        lines = open(p, "rb").read().split(b"\n")
        keep = [l for l in lines if l.strip()]
        if not keep:
            return
        i = rng_of(keep).randrange(len(keep))
        keep.insert(i, keep[i])
        _chmod_w(p)
        open(p, "wb").write(b"\n".join(keep) + b"\n")
    return f


def _swap_lines(seg):
    def f(t):
        p = os.path.join(t, "journal", seg)
        keep = [l for l in open(p, "rb").read().split(b"\n") if l.strip()]
        if len(keep) < 2:
            return
        i = rng_of(keep).randrange(len(keep) - 1)
        keep[i], keep[i + 1] = keep[i + 1], keep[i]
        _chmod_w(p)
        open(p, "wb").write(b"\n".join(keep) + b"\n")
    return f


def _copy_home(home):
    t = tempfile.mkdtemp(prefix="triade-diff-")
    dst = os.path.join(t, "home")
    shutil.copytree(home, dst)
    for dirpath, _dirs, files in os.walk(dst):
        for f in files:
            os.chmod(os.path.join(dirpath, f), 0o600)
    # les segments scellés restent 0444 : la vérification de la référence lit le mode · sealed segments stay 0444: the
    # reference's verification reads the mode
    for f in os.listdir(os.path.join(dst, "journal")):
        if f.startswith("seg-") and f.endswith(".jl"):
            src_mode = stat.S_IMODE(os.stat(os.path.join(home, "journal", f)).st_mode)
            os.chmod(os.path.join(dst, "journal", f), src_mode)
    return t, dst


@unittest.skipUnless(BINARY, WHY)
class TestDifferential(unittest.TestCase):
    """Journaux longs et aléatoires : les deux implantations doivent dire la même chose. · long, random journals: both
    implementations must say the same thing."""

    def test_01_long_random_journals_verify_alike_and_survive_alterations_alike(self):
        summary = {"journals": 0, "ops": 0, "python-written": 0, "rust-written": 0, "alterations": 0, "proofs": 0}
        for n in range(N_JOURNALS):
            rng = _rng(SEED + n)
            ostate = {"open": [], "n": 0}
            ops = [_op(rng, ostate) for _ in range(rng.randint(OPS_MIN, OPS_MAX))]
            base = tempfile.mkdtemp(prefix="triade-diff-%02d-" % n)
            try:
                home = os.path.join(base, "home")
                if n % 2 == 0:
                    _write_with_python(home, ops)
                    summary["python-written"] += 1
                else:
                    _write_with_rust(home, ops)
                    summary["rust-written"] += 1
                summary["journals"] += 1
                summary["ops"] += len(ops)
                # 1. les deux verdicts, champ pour champ · both verdicts, field for field
                py, rs, rc = _verdict(home)
                self.assertEqual(rc, 0, "journal %d : rust exit %d · %s" % (n, rc, rs))
                for k in FIELDS:
                    self.assertEqual(py[k], rs[k], "journal %d, champ · field %r : python %r, rust %r" % (n, k, py[k], rs[k]))
                self.assertEqual(sorted(_kind(e) for e in py["errors"]), sorted(_kind(e) for e in rs["errors"]), "journal %d : genres d'erreur · error kinds" % n)
                self.assertTrue(py["ok"], "journal %d : le journal sain ne vérifie pas · the sound journal does not verify: %s" % (n, py["errors"]))
                # 2. les preuves se croisent · the proofs cross
                # « sealed » compte les segments scellés ; les entrées scellées vont jusqu'au last_seq du dernier manifeste ·
                # "sealed" counts sealed segments; sealed entries run to the last manifest's last_seq
                _mans = Journal(home).manifests()
                sealed_upto = _mans[-1]["last_seq"] if _mans else 0
                if sealed_upto >= 1:
                    for _ in range(min(5, sealed_upto)):
                        seq = rng.randint(1, sealed_upto)
                        rc, rp = _rust_json("proof", "--home", home, "--seq", str(seq))
                        self.assertEqual(rc, 0, rp)
                        pp = Journal(home).proof(seq)
                        self.assertEqual(canonical_json(rp), canonical_json(pp), "journal %d, preuve · proof %d" % (n, seq))
                        summary["proofs"] += 1
                # une entrée non scellée : les deux refusent, du même genre · an unsealed entry: both refuse, of the same kind
                if py["entries"] > sealed_upto:
                    from triade.journal import JournalError
                    with self.assertRaises(JournalError) as cm:
                        Journal(home).proof(py["entries"])
                    rc, rp = _rust_json("proof", "--home", home, "--seq", str(py["entries"]))
                    self.assertNotEqual(rc, 0)
                    # les deux refusent en nommant la même entrée · both refuse, naming the same entry
                    self.assertIn(str(py["entries"]), str(cm.exception))
                    self.assertIn(str(py["entries"]), rp.get("_stderr", ""))
                    self.assertRegex(rp.get("_stderr", "").lower() + str(cm.exception).lower(), r"scell|sealed")
                # 3. l'autre implantation écrit la suite · the other implementation writes what follows
                if n % 2 == 0:
                    rc, v = _rust_json("append", "--home", home, "--type", "act", "--stream", "agent", "--json", canonical_json({"by": "rust", "after": "python"}))
                    self.assertEqual(rc, 0, v)
                    rc, v = _rust_json("seal", "--home", home, "--reason", "cross")
                    self.assertEqual(rc, 0, v)
                else:
                    with Journal(home) as j:
                        j.append("act", {"by": "python", "after": "rust"}, stream="agent")
                        j.seal("cross")
                py2, rs2, rc2 = _verdict(home)
                self.assertEqual(rc2, 0, rs2)
                for k in FIELDS:
                    self.assertEqual(py2[k], rs2[k], "journal %d (croisé), champ · field %r" % (n, k))
                self.assertEqual(py2["entries"], py["entries"] + 1)
                self.assertEqual(py2["segments"], py["segments"] + 1)
                # 4. les altérations : même verdict, mêmes genres · the alterations: same verdict, same kinds
                for name, alter in _alterations(home, rng).items():
                    t, dst = _copy_home(home)
                    try:
                        alter(dst)
                        apy, ars, arc = _verdict(dst)
                        self.assertEqual(apy["ok"], ars["ok"], "journal %d, altération · alteration %r : python ok=%r, rust ok=%r\n  py=%s\n  rs=%s" % (n, name, apy["ok"], ars["ok"], apy["errors"][:3], ars.get("errors", ars)[:3]))
                        if not apy["ok"]:
                            self.assertEqual(sorted(_kind(e) for e in apy["errors"]), sorted(_kind(e) for e in ars["errors"]), "journal %d, altération · alteration %r : genres · kinds" % (n, name))
                        summary["alterations"] += 1
                    finally:
                        shutil.rmtree(t, ignore_errors=True)
            finally:
                shutil.rmtree(base, ignore_errors=True)
        # le différenciel a tourné assez pour dire quelque chose · the differential ran long enough to say something
        self.assertGreaterEqual(summary["journals"], N_JOURNALS)
        self.assertGreaterEqual(summary["ops"], N_JOURNALS * OPS_MIN)
        self.assertEqual(summary["python-written"], summary["rust-written"])
        self.assertGreaterEqual(summary["alterations"], N_JOURNALS * 5)
        print("\n   différenciel · differential : %s" % json.dumps(summary, sort_keys=True), file=__import__("sys").stderr)

    def test_02_a_float_or_an_oversized_integer_is_refused_by_both_alike(self):
        """Le sous-ensemble I-JSON refuse les flottants et les entiers au-delà de +/-(2^53-1) : les deux implantations
        refusent pareil, et le journal reste sain. · the I-JSON subset refuses floats and integers beyond +/-(2^53-1):
        both implementations refuse alike, and the journal stays sound."""
        for writer in ("python", "rust"):
            base = tempfile.mkdtemp(prefix="triade-diff-float-")
            try:
                home = os.path.join(base, "home")
                if writer == "python":
                    _write_with_python(home, [("append", "act", {"a": 1}, "system")])
                else:
                    _write_with_rust(home, [("append", "act", {"a": 1}, "system")])
                for bad, label in (("1.5", "flottant · float"), ("9007199254740992", "entier trop grand · oversized integer"), ("-9007199254740992", "entier trop petit · oversized negative integer")):
                    if writer == "python":
                        with self.assertRaises(PayloadError, msg=label):
                            with Journal(home) as j:
                                j.append("act", {"x": json.loads(bad)}, stream="system")
                    else:
                        rc, v = _rust_json("append", "--home", home, "--type", "act", "--json", '{"x":%s}' % bad)
                        self.assertNotEqual(rc, 0, "rust accepta un %s · rust accepted a %s: %s" % (label, label, v))
                        # le journal écrit par Rust, que PYTHON éprouve aussi · the journal written by Rust, that PYTHON tries too
                        with self.assertRaises(PayloadError, msg=label):
                            with Journal(home) as j:
                                j.append("act", {"x": json.loads(bad)}, stream="system")
                py, rs, _ = _verdict(home)
                self.assertEqual(py["ok"], True)
                self.assertEqual(rs["ok"], True)
                self.assertEqual(py["entries"], 1)
            finally:
                shutil.rmtree(base, ignore_errors=True)


    def test_03_a_forged_manifest_loses_a_field_both_name_the_mismatch_alike(self):
        """Neuf champs du manifeste, chacun renommé tour à tour : les deux implantations refusent, rendent un verdict (jamais
        une faute de lecteur), et nomment les mêmes genres — nommé par le différenciel : le Rust s'arrêtait sans verdict, la
        référence levait KeyError. · nine manifest fields, each renamed in turn: both implementations refuse, return a
        verdict (never a reader fault), and name the same kinds — named by the differential: Rust stopped without a
        verdict, the reference raised KeyError."""
        base = tempfile.mkdtemp(prefix="triade-diff-forged-")
        try:
            home = os.path.join(base, "home")
            _write_with_python(home, [("append", "act", {"a": 1}, "system"), ("seal", "manual"), ("append", "act", {"b": 2}, "system")])
            from triade.journal import JournalError
            for old, new in (('"merkle_root"', '"merkle_roOt"'), ('"sha256"', '"sha256_"'), ('"entries"', '"entrees"'), ('"first_hash"', '"firsthash"'),
                             ('"last_hash"', '"lasthash"'), ('"prev_manifest"', '"prevmanifest"'), ('"hash"', '"hash_"'), ('"sig"', '"sig_"')):
                t, dst = _copy_home(home)
                try:
                    path = os.path.join(dst, "journal", "manifests.jl")
                    text = open(path, encoding="utf-8").read()
                    self.assertIn(old, text, old)
                    open(path, "w", encoding="utf-8").write(text.replace(old, new, 1))
                    try:
                        apy = Journal(dst).verify().as_dict()
                    except JournalError as exc:
                        apy = {"ok": False, "errors": [str(exc)]}
                    self.assertFalse(apy["ok"], "%s renommé : la référence accepta · renamed: the reference accepted" % old)
                    arc, ars = _rust_json("verify", "--home", dst)
                    self.assertNotIn("_stdout", ars, "%s renommé : le Rust ne rendit aucun verdict · renamed: Rust returned no verdict: %s" % (old, ars.get("_stderr")))
                    self.assertFalse(ars["ok"], "%s renommé : le Rust accepta · renamed: Rust accepted" % old)
                    self.assertEqual(sorted(_kind(e) for e in apy["errors"]), sorted(_kind(e) for e in ars["errors"]), "%s renommé · renamed" % old)
                finally:
                    shutil.rmtree(t, ignore_errors=True)
        finally:
            shutil.rmtree(base, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
