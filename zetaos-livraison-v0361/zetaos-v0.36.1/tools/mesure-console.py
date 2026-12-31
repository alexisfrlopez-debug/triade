"""L'effet de la console d'audit, mesuré sur le parcours d'audit · the audit console's effect, measured on the audit journey.

    python3 -I tools/mesure-console.py            (depuis la racine du dépôt · from the repository root)

FR — Deux parcours du même audit sur le même domicile : sans la console (les commandes de lecture, une à une) et avec (une
commande, une page de données). On compte les gestes, on mesure la durée, et l'on compare les verdicts un à un : la console ne
dit rien que les commandes ne disent. L'acceptation chez le parent Zeta n'est pas une mesure d'atelier : elle se dit, non mesurée.
EN — Two journeys of one audit over one home: without the console (the read commands, one by one) and with it (one command, one
data page). Gestures are counted, duration measured, and the verdicts compared one by one: the console says nothing the commands
do not say. Acceptance at the Zeta parent is not a workshop measurement: it is stated, not measured.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(argv, cwd=None):
    t0 = time.monotonic()
    p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True)
    return p.returncode, p.stdout, time.monotonic() - t0


def js_object(text):
    m = re.search(r"=\s*(\{.*\})\s*;?\s*$", text, re.S)
    return json.loads(m.group(1)) if m else {}


def _continuity(status):
    c = status.get("continuity") if isinstance(status, dict) else None
    return c.get("verdict") if isinstance(c, dict) else c


def _has_path(proof):
    return isinstance(proof, dict) and any(isinstance(v, list) and v for v in proof.values())   # un chemin est une liste de hachages · a path is a list of hashes


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="zetaos-console-mesure-") as tmp:
        prefix = os.path.join(tmp, "prefix")
        code, out, _ = run(["bash", os.path.join(ROOT, "couche", "installer.sh"), "--prefix", prefix, "--sysconf", os.path.join(tmp, "sysconf"), "--without-zeta", "--lang", "en", "--with-console", "--allow-ephemeral"])
        if code != 0:
            sys.stderr.write(out[-400:])
            return code
        home = os.environ.get("ZETAOS_TRIADE_HOME") or os.path.join(prefix, "share", "zetaos", "triade")
        tri = os.path.join(prefix, "bin", "triade")
        for i in range(5):
            run([tri, "--home", home, "append", "audit.measure", json.dumps({"n": i}), "--allow-ephemeral"])
        run([tri, "--home", home, "seal"])
        t0 = time.monotonic()
        cmds = {"verify": [tri, "--home", home, "verify"], "proof": [tri, "--home", home, "proof", "1"],
                "identity_status": [tri, "--home", home, "identity", "status"], "doctor": [tri, "--home", home, "doctor", "--json"]}
        verdicts = {}
        for label, argv in cmds.items():
            code, out, _ = run(argv)
            try:
                verdicts[label] = json.loads(out)
            except ValueError:
                verdicts[label] = {"_raw": out[-120:]}
        without = {"commands": len(cmds), "seconds": round(time.monotonic() - t0, 3)}
        data = os.path.join(tmp, "console-data.js")
        t0 = time.monotonic()
        code, out, _ = run([os.path.join(prefix, "bin", "zeta-console"), "--home", home, "--lang", "en", "--out", data, "--no-open"])
        with_console = {"commands": 1, "seconds": round(time.monotonic() - t0, 3), "exit": code}
        page = js_object(open(data, encoding="utf-8").read()) if os.path.exists(data) else {}
        parity = {
            "integrity_verdict": page.get("verify", {}).get("ok") == verdicts.get("verify", {}).get("ok"),
            "continuity_verdict": _continuity(page.get("identity", {})) == _continuity(verdicts.get("identity_status", {})),
            "inclusion_path_present": _has_path(page.get("inclusion_proof_of_entry_1")) and _has_path(verdicts.get("proof")),
            "doctor_posture_present": bool(page.get("doctor")) and bool(verdicts.get("doctor")),
            "banner_present": bool(page.get("banner")),
            "no_key_material_in_data": not re.search(r"[0-9a-f]{64}", json.dumps(page.get("identity", {})).replace(page.get("identity", {}).get("public_key", ""), "")),
        }
        res = {"journey_without_console": without, "journey_with_console": with_console, "parity": parity,
               "stated": "l'acceptation chez le parent Zeta n'est pas mesurée ici · acceptance at the Zeta parent is not measured here"}
    out = os.path.join(ROOT, "docs", "effet-console.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False, sort_keys=True)
        fh.write("\n")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return 0 if all(parity.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
