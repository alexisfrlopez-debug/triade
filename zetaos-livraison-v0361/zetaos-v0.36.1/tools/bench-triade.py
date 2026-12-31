"""La mesure du budget volumétrique du cœur TRIADE — protocole publié, environnement publié.

    python3 tools/bench-triade.py            (depuis la racine du dépôt · from the repository root)

Protocole : un domicile neuf sur le disque de la machine ; 2 000 entrées d'un
geste système type (≈ 200 octets de charge utile) écrites en `fsync` à chaque
écriture (le mode par défaut), trois passes, la médiane retenue ; puis la
vérification intégrale du journal, trois passes, la médiane ; puis 200 tours de
session chiffrés de 2 Kio. La fiche d'environnement accompagne le résultat.

The TRIADE core's volume budget measurement — a published protocol, a published
environment. Protocol: a fresh home on the machine's disk; 2,000 entries of a
typical system gesture (≈ 200 bytes of payload) written with `fsync` on every
write (the default mode), three passes, the median kept; then the journal's full
verification, three passes, the median; then 200 encrypted session turns of
2 KiB. The environment sheet accompanies the result.
"""
import json
import os
import platform
import shutil
import statistics
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "triade"))

from triade import crypto  # noqa: E402
from triade.journal import Journal  # noqa: E402
from triade.sessions import SessionStore  # noqa: E402

N = 2000
PAYLOAD = {"gesture": "window.focus", "app": "zeta-browser", "tab": "identity-7", "title_hash": "0" * 16,
           "x": 1024, "y": 768, "w": 1280, "h": 720, "note": "x" * 120}


def median_of(fn, passes=3):
    return statistics.median([fn() for _ in range(passes)])


def main() -> int:
    d = tempfile.mkdtemp(prefix="triade-bench-")
    home = os.path.join(d, "home")
    j = Journal(home, max_entries=10_000, max_bytes=64 * 1024 * 1024)
    j.ensure_identity()

    def write_pass():
        h = os.path.join(d, "h%d" % (len(os.listdir(d))))
        jj = Journal(h, fsync="always")
        with jj:
            t0 = time.monotonic()
            for i in range(N):
                jj.append("system.gesture", dict(PAYLOAD, i=i))
            return N / (time.monotonic() - t0)

    def write_nofsync():
        h = os.path.join(d, "h%d" % (len(os.listdir(d))))
        jj = Journal(h, fsync="never")
        with jj:
            t0 = time.monotonic()
            for i in range(N):
                jj.append("system.gesture", dict(PAYLOAD, i=i))
            return N / (time.monotonic() - t0)

    with j:
        for i in range(N):
            j.append("system.gesture", dict(PAYLOAD, i=i))
    size = os.path.getsize(j._segment_path(1))

    def verify_pass():
        t0 = time.monotonic()
        j.verify()
        return N / (time.monotonic() - t0)

    st = SessionStore(j)
    st.setup_file()
    st.unlock()
    sid = st.create("bench", "bench")

    def turns_pass():
        t0 = time.monotonic()
        for i in range(200):
            st.append_turn(sid, "user", "é" * 1024)
        return 200 / (time.monotonic() - t0)

    res = {
        "protocol": {"entries_per_pass": N, "passes": 3, "statistic": "median", "fsync": "always (default) / never",
                     "payload_bytes_approx": 200, "turn_bytes": 2048, "turns": 200},
        "environment": {"distribution": platform.platform(), "python": platform.python_version(), "backend": crypto.BACKEND,
                        "root_filesystem": next((l.split()[2] for l in open("/proc/mounts") if l.split()[1] == "/"), "unknown")},
        "entries_per_second_fsync": round(median_of(write_pass)),
        "entries_per_second_nofsync": round(median_of(write_nofsync)),
        "verify_entries_per_second": round(median_of(verify_pass)),
        "bytes_per_entry": round(size / N, 1),
        "encrypted_turns_per_second_2kib": round(median_of(turns_pass)),
        "one_year_one_gesture_per_minute": {"entries": 525_600, "bytes": round(size / N * 525_600), "segments": 3},
    }
    shutil.rmtree(d, ignore_errors=True)
    out = os.path.join(ROOT, "docs", "bench-triade.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False, sort_keys=True)
        fh.write("\n")
    print(json.dumps(res, indent=1, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
