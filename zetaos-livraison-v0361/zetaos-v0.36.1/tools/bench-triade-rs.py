"""Le banc de la voie d'écriture Rust — le protocole de `tools/bench-triade.py`, la fiche d'environnement publiée ·
the Rust write path's bench — the protocol of `tools/bench-triade.py`, the environment sheet published.

    python3 -I tools/bench-triade-rs.py            (depuis la racine du dépôt · from the repository root)

FR — Pilote le binaire `triade-rs bench-write`, rend les comptes entiers comme ceux de la référence, et inscrit la fiche
d'environnement : distribution, noyau, processeur, versions de rustc et de cargo, système de fichiers du disque mesuré.
EN — Drives the `triade-rs bench-write` binary, renders the figures as integers like the reference's, and records the
environment sheet: distribution, kernel, processor, rustc and cargo versions, the measured disk's filesystem.
"""
import json
import os
import platform
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, "triade-rs", "target", "release", "triade-rs")


def version(argv):
    try:
        return subprocess.run(argv, capture_output=True, text=True, timeout=60).stdout.strip().splitlines()[0]
    except Exception:  # noqa: BLE001 — l'outil absent se dit · the absent tool is stated
        return "absent · missing"


def main() -> int:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    with tempfile.TemporaryDirectory(prefix="triade-rs-bench-root-") as root:
        p = subprocess.run([BIN, "bench-write", "--home", root, "--rounds", str(n)], capture_output=True, text=True)
    if p.returncode != 0:
        sys.stderr.write(p.stderr)
        return p.returncode
    res = json.loads(p.stdout)
    for k in ("bytes_per_entry", "encrypted_turns_per_second_2kib", "entries_per_second_fsync", "entries_per_second_nofsync", "verify_entries_per_second"):
        res[k] = int(round(float(res.pop(k))))
    cpu = next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo", encoding="utf-8") if l.startswith("model name")), "unknown")
    res["environment"].update({"distribution": platform.platform(), "processor": cpu, "rustc": version(["rustc", "--version"]),
                               "cargo": version(["cargo", "--version"]), "host": platform.machine()})
    res["one_year_one_gesture_per_minute"] = {"entries": 525600, "bytes": round(res["bytes_per_entry"] * 525600), "segments": 3}
    out = os.path.join(ROOT, "docs", "bench-triade-rs.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False, sort_keys=True)
        fh.write("\n")
    print(json.dumps(res, indent=1, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
