"""Les domiciles du lecteur gelés — la référence épingle son propre verdict sur vingt-trois journaux altérés que le Rust relit aussi · the frozen reader homes — the reference pins its own verdict over twenty-three altered journals the Rust reads too.

FR — Vingt-trois domiciles écrits une fois par la référence (`tools/gen-reader-fixtures.py`, graine d'essai publique, graine retirée) :
intacts (ouvert, scellé, plusieurs segments), queue ouverte coupée au milieu d'une ligne ou privée de sa fin de ligne, ligne vide,
ligne dédoublée, lignes voisinées, ligne illisible, segment scellé inscriptible, tronqué, privé de sa fin de ligne, octet basculé,
second segment altéré, manifeste retouché, absent ou privé de son compte (segment scellé à une entrée), clef absente, marqueur
d'un autre format (TRIADE-3) ou mal formé. Le verdict consigné à côté de chacun (comptes, bornes, genres d'erreur) est celui de la
référence : le marqueur FORMAT présent se LIT — un journal d'un autre format se refuse nommément, jamais ne se vérifie comme
format 2 (défaut trouvé par ces domiciles : avant, un journal marqué TRIADE-3 se vérifiait « ok » sans un mot).
EN — Twenty-three homes written once by the reference (`tools/gen-reader-fixtures.py`, public trial seed, seed removed): intact (open,
sealed, several segments), an open tail cut mid-line or stripped of its newline, a blank line, a doubled line, neighbouring lines
swapped, an unreadable line, a sealed segment writable, truncated, stripped of its newline, a flipped byte, a second segment
altered, a manifest retouched, absent or without its count (a sealed segment with one entry), an absent key, a marker of another
format (TRIADE-3) or malformed. The verdict recorded beside each (counts, bounds, error kinds) is the reference's: a present FORMAT
marker is READ — a journal of another format is refused by name, never verified as format 2 (a defect these homes found: before, a
journal marked TRIADE-3 verified "ok" without a word).
"""
import contextlib
import json
import os
import unittest

from triade.journal import Journal, JournalError
try:
    from tests.test_differential import _kind      # `python3 -m unittest discover -s tests -t .` depuis triade/ · from triade/
except ImportError:                               # `python3 -m unittest tests.test_frozen_reader`
    from test_differential import _kind

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURES = os.path.join(ROOT, "..", "conformity", "fixtures", "reader")
FIELDS = ("ok", "entries", "segments", "sealed", "head_seq", "head_hash", "last_manifest_hash", "signed", "torn_bytes")
# le seul segment scellé qu'un domicile garde inscriptible : c'est le sujet de ce domicile · the one sealed segment a home keeps writable: that home's subject
WRITABLE_SUBJECT = {"sealed-writable": "seg-00000001.jl"}


def _homes():
    return sorted(d for d in os.listdir(FIXTURES) if os.path.isdir(os.path.join(FIXTURES, d)))


def _sealed(home):
    out = []
    path = os.path.join(home, "journal", "manifests.jl")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            out = [os.path.join(home, "journal", "seg-%08d.jl" % json.loads(line)["seg"]) for line in fh if line.strip()]
    return out


@contextlib.contextmanager
def _sealed_read_only(home):
    """Les segments scellés en lecture seule le temps d'un verdict, puis leur mode rendu. Git ne conserve pas ce mode : dans tout
    clone neuf ils se lisent inscriptibles, et le verdict consigné par la référence (qui les avait scellés) ne reviendrait pas —
    deux épreuves rouges à l'intégration continue l'ont nommé. Le segment sujet de « sealed-writable » reste inscriptible.
    The sealed segments read-only for the time of a verdict, then their mode returned. Git keeps no such mode: in every fresh clone
    they read writable, and the verdict the reference recorded (having sealed them) would not come back — two red trials in continuous
    integration named it. The subject segment of "sealed-writable" stays writable."""
    modes = {}
    for seg in _sealed(home):
        if os.path.basename(seg) == WRITABLE_SUBJECT.get(os.path.basename(home)):
            continue
        modes[seg] = os.stat(seg).st_mode & 0o777
        os.chmod(seg, 0o444)
    try:
        yield
    finally:
        for seg, mode in modes.items():
            os.chmod(seg, mode)


def _verdict(home):
    try:
        return Journal(home).verify().as_dict()
    except JournalError as exc:
        return {"ok": False, "errors": [str(exc)]}


class FrozenReaderHomes(unittest.TestCase):
    """Le verdict consigné est celui de la référence, aujourd'hui · the recorded verdict is the reference's, today."""

    def test_01_twenty_three_homes_no_seed_inside(self):
        homes = _homes()
        self.assertEqual(len(homes), 23, homes)
        for name in homes:
            keys = os.path.join(FIXTURES, name, "keys")
            if os.path.isdir(keys):
                # le domicile « keys-removed » garde un dossier vide : l'ouverture du journal le recrée · the "keys-removed" home keeps an empty folder: opening the journal recreates it
                self.assertEqual(os.listdir(keys), [] if name == "keys-removed" else ["identity.pub"], "%s keeps its public key only · ne garde que sa clef publique" % name)

    def test_02_the_reference_renders_the_recorded_verdict_today(self):
        for name in _homes():
            home = os.path.join(FIXTURES, name)
            with open(os.path.join(home, "expected.json"), encoding="utf-8") as fh:
                expected = json.load(fh)
            with _sealed_read_only(home):
                got = _verdict(home)
            for key in FIELDS:
                self.assertEqual(got.get(key), expected[key], "%s: %s differs from the recorded verdict · diffère du verdict consigné" % (name, key))
            self.assertEqual(sorted(_kind(e) for e in got.get("errors") or []), expected["errors"], "%s: error kinds · genres d'erreur" % name)

    def test_03_a_journal_of_another_format_is_refused_by_name(self):
        """Le marqueur présent se lit : jamais un journal TRIADE-3 ne se vérifie comme format 2 · a present marker is read: never does a TRIADE-3 journal verify as format 2."""
        for name in ("format-3-marker", "format-marker-malformed"):
            with self.assertRaises(JournalError, msg="%s must be refused · doit être refusé" % name) as caught:
                Journal(os.path.join(FIXTURES, name)).verify()
            self.assertIn("format", str(caught.exception).lower())
        with _sealed_read_only(os.path.join(FIXTURES, "intact")):
            self.assertTrue(_verdict(os.path.join(FIXTURES, "intact"))["ok"])

    def test_04_the_faults_are_all_named(self):
        kinds = set()
        for name in _homes():
            with open(os.path.join(FIXTURES, name, "expected.json"), encoding="utf-8") as fh:
                kinds.update(json.load(fh)["errors"])
        for named in ("malformed line", "hash mismatch", "prev_manifest mismatch", "seq", "Merkle root", "digest mismatch", "bounds mismatch", "writable", "unsealed", "no public key", "format"):
            self.assertIn(named, kinds, "%s is named by no frozen home · n'est nommé par aucun domicile gelé" % named)

    def test_05_a_sealed_manifest_without_its_count_is_a_bounds_mismatch(self):
        """Un manifeste scellé qui a perdu son compte ne vaut jamais « une entrée » par défaut : le désaccord des bornes se nomme,
        fût-ce sur un segment à une seule entrée · a sealed manifest that lost its count is never worth "one entry" by default:
        the bounds mismatch is named, even on a segment with a single entry."""
        home = os.path.join(FIXTURES, "sealed-one-entry-manifest-without-entries")
        with open(os.path.join(home, "journal", "manifests.jl"), encoding="utf-8") as fh:
            self.assertNotIn("entries", json.loads(fh.readline()), "the manifest carries no count · le manifeste ne porte aucun compte")
        with _sealed_read_only(home):
            got = _verdict(home)
        self.assertFalse(got["ok"])
        self.assertIn("bounds mismatch", sorted(_kind(e) for e in got["errors"]))


if __name__ == "__main__":
    unittest.main()
