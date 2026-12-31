"""Le manifeste des épreuves — les chiffres naissent des harnais, jamais d'une saisie.

    python3 tools/manifeste-epreuves.py            (depuis la racine du dépôt · from the repository root)

Les deux harnais courent (le cœur TRIADE sur ses deux voies, la Couche sur la
machine), chaque résultat se lit dans la sortie structurée, et le manifeste
`docs/manifeste-epreuves.json` porte : les comptes, l'environnement de la passe
(fiche d'environnement : distribution, noyau, Python, bibliothèque, versions de
bubblewrap et rclone, modèle de processeur, date, commit). Les documents citent
le manifeste ; `tools/verif-coherence-docs.py` refuse toute divergence.

The trial manifest — figures are born of the harnesses, never typed. Both
harnesses run (the TRIADE core on both routes, the Layer on the machine), every
result is read from the structured output, and `docs/manifeste-epreuves.json`
carries: the counts, the run's environment (environment sheet: distribution,
kernel, Python, library, bubblewrap and rclone versions, processor model, date,
commit). The documents quote the manifest; `tools/verif-coherence-docs.py`
refuses any divergence.
"""
import datetime
import json
import os
import platform
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # comptes.py vit à côté · comptes.py lives alongside
from comptes import source_counts  # noqa: E402
OUT = os.path.join(ROOT, "docs", "manifeste-epreuves.json")
if "--out" in sys.argv[1:]:  # la porte d'intégration continue écrit ailleurs : le manifeste commis reste celui de l'atelier
    OUT = sys.argv[sys.argv.index("--out") + 1]  # the continuous-integration gate writes elsewhere: the committed manifest stays the workshop's


def _ver(cmd):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return (out.stdout or out.stderr).strip().splitlines()[0] if (out.stdout or out.stderr).strip() else None
    except Exception:
        return None


def environment() -> dict:
    osr = {}
    try:
        for line in open("/etc/os-release", encoding="utf-8"):
            if "=" in line:
                k, v = line.rstrip("\n").split("=", 1)
                osr[k] = v.strip('"')
    except OSError:
        pass
    cpu = None
    try:
        for line in open("/proc/cpuinfo", encoding="utf-8"):
            if line.lower().startswith("model name"):
                cpu = line.split(":", 1)[1].strip()
                break
    except OSError:
        pass
    commit = _ver(["git", "rev-parse", "--short", "HEAD"])
    crypto = None
    try:
        sys.path.insert(0, os.path.join(ROOT, "triade"))
        import cryptography  # type: ignore
        crypto = cryptography.__version__
    except Exception:
        pass
    rustc = _ver(["rustc", "--version"]) or _ver([os.path.expanduser("~/.cargo/bin/rustc"), "--version"])
    if rustc:
        rustc = rustc.split(" (")[0].replace("rustc ", "")
    fs = None
    try:
        for line in open("/proc/mounts", encoding="utf-8"):
            parts = line.split()
            if parts[1] == "/":
                fs = parts[2]
    except OSError:
        pass
    return {
        "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "distribution": osr.get("PRETTY_NAME", "unknown"),
        "kernel": platform.release(),
        "python": platform.python_version(),
        "cryptography": crypto,
        "bubblewrap": (_ver(["bwrap", "--version"]) or "absent · missing").replace("bubblewrap ", ""),
        "rclone": (_ver(["rclone", "--version"]) or "absent · missing").replace("rclone ", ""),
        "rustc": rustc or "absent · missing",
        "processor": cpu,
        "root_filesystem": fs,
        "commit": commit,
    }


def triade() -> dict:
    res = {}
    for route in ("auto", "python"):
        tmp = "/tmp/triade-run-%s.json" % route
        rc = subprocess.run([sys.executable, os.path.join(ROOT, "triade", "tests", "run.py"), "--backend", route, "--quiet", "--json", tmp],
                            cwd=os.path.join(ROOT, "triade"), capture_output=True, text=True)
        try:
            with open(tmp, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError) as e:
            # une sortie illisible nomme sa cause : code de sortie du harnais, tête du fichier, sa stderr — jamais un jeton
            # an unreadable output names its cause: the harness's exit code, the file's head, its stderr — never a token
            head = open(tmp, encoding="utf-8", errors="replace").read(400) if os.path.exists(tmp) else "(absent)"
            log = open(tmp + ".log", encoding="utf-8", errors="replace").read() if os.path.exists(tmp + ".log") else ""
            raise SystemExit("harnais TRIADE · TRIADE harness (--backend %s) : sortie illisible · unreadable output (%s) ; "
                             "code de sortie · exit code %s ; tête · head %r ; journal · log tail %r" % (route, e, rc.returncode, head, log[-1500:]))
        key = "fast" if route == "auto" else "pure"
        res[key] = {"backend": data["backend"], "run": data["run"], "passed": data["passed"], "failed": data["failed"],
                    "errors": data["errors"], "skipped": len(data["skipped"]), "skipped_ids": [s["id"] for s in data["skipped"]],
                    "duration_s": data["duration_s"], "exit_code": rc.returncode}
    return res


def couche_version() -> str:
    """La version de la Couche, lue au titre de son README — une seule source · the Layer's version, read from its README's title — one source only."""
    with open(os.path.join(ROOT, "couche", "README.md"), encoding="utf-8") as fh:
        m = re.search(r"v(\d+\.\d+\.\d+)", fh.read(400))
    return m.group(1) if m else "unknown"


def couche() -> dict:
    p = subprocess.run(["bash", os.path.join(ROOT, "couche", "tests", "run-tests.sh")], capture_output=True, text=True)
    out = p.stdout + p.stderr
    passed = re.findall(r"^\[OK \] (.*)$", out, re.M)
    failed = re.findall(r"^\[KO \] (.*)$", out, re.M)
    skipped = re.findall(r"^\[SAUT\] (.*)$", out, re.M)
    return {"passed": len(passed), "failed": len(failed), "skipped": len(skipped), "skipped_reasons": skipped,
            "failed_ids": failed, "exit_code": p.returncode}


def rust_core() -> dict:
    """Le cœur Rust : présent, sa version, et le verdict de la suite gelée — lu au binaire, jamais tapé.
    The Rust core: present, its version, and the frozen suite's verdict — read from the binary, never typed."""
    binary = None
    for profile in ("release", "debug"):
        p = os.path.join(ROOT, "triade-rs", "target", profile, "triade-rs")
        if os.path.isfile(p):
            binary = p
            break
    if not binary:
        return {"present": False, "version": None, "conformity": None}
    out = {"present": True}
    try:
        v = subprocess.run([binary, "--version"], capture_output=True, text=True, timeout=30).stdout
        out["version"] = re.search(r"(\d+\.\d+\.\d+)", v).group(1) if re.search(r"(\d+\.\d+\.\d+)", v) else None
        r = subprocess.run([binary, "conformity", "--vectors", os.path.join(ROOT, "conformity", "vectors")], capture_output=True, text=True, timeout=120)
        c = json.loads(r.stdout)
        # le verdict se dit aussi par familles — gelés, adversariaux, identité — lues au binaire, jamais tapées
        # the verdict also tells itself by families — frozen, adversarial, identity — read from the binary, never typed
        families = {k: c[k] for k in ("frozen", "adversarial", "identity") if k in c}
        out["conformity"] = {"ok": c["ok"], "held": c["held"], "total": c["total"], "exit_code": r.returncode, **families}
    except Exception as exc:  # noqa: BLE001
        out["conformity"] = {"ok": False, "error": str(exc)}
    return out


def main() -> int:
    env = environment()
    print("== TRIADE, voie de la machine · the machine's route ==", file=sys.stderr)
    t = triade()
    print("== La Couche · the Layer ==", file=sys.stderr)
    c = couche()
    manifest = {
        "v": 1,
        "generated_at": env["date"],
        "environment": env,
        "triade": {"version": "2.1.0", "format": 2, "fast": t["fast"], "pure": t["pure"]},
        "triade_rs": rust_core(),
        "couche": {"version": couche_version(), **c},
        "figures": {
            # les comptes nés des sources : lignes des tableaux, épreuves croisées — jamais tapés · the counts born from the sources: table rows, crossed trials — never typed
            **source_counts(ROOT),
            "triade_trials": t["fast"]["run"],
            "triade_passed_fast": t["fast"]["passed"],
            "triade_passed_pure": t["pure"]["passed"],
            "triade_skipped_pure": t["pure"]["skipped"],
            "couche_passed": c["passed"],
            "couche_skipped": c["skipped"],
            "couche_failed": c["failed"],
        },
    }
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=1, ensure_ascii=False, sort_keys=True)
        fh.write("\n")
    print(json.dumps(manifest["figures"], indent=1))
    print("written:", OUT)
    return 0 if (t["fast"]["failed"] == 0 and t["pure"]["failed"] == 0 and c["failed"] == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
