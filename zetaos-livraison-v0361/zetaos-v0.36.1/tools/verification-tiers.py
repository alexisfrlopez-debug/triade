"""Ce qu'un TIERS vérifie, sans aucun secret, depuis le seul dépôt public — la continuité d'identité, les ancres, la suite gelée ·
what a THIRD PARTY verifies, without any secret, from the public repository alone — identity continuity, the anchors, the frozen suite.

    python3 -I tools/verification-tiers.py            (depuis la racine du dépôt · from the repository root; triade-rs construit · built: cd triade-rs && cargo build --release)

FR — Aucun domicile, aucune graine, aucune clef privée : des fichiers publics, des clefs publiques épinglées, des reçus. Chaque
contrôle rend son verdict ; un seul qui ne tient fait échouer l'ensemble. Ce qu'aucun script ne peut prouver se dit : la
reconstruction d'un séquestre à seuil exige les morceaux, qui sont matière secrète — le tiers l'éprouve sur ses propres données.
EN — No home, no seed, no private key: public files, pinned public keys, receipts. Every check returns its verdict; a single one
that does not hold fails the whole. What no script can prove is stated: rebuilding a threshold escrow needs the shares, which are
secret material — the third party proves it on its own data.
"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANC = os.path.join(ROOT, "docs", "ancres-projet")
FROM = "1e33ef9e30fc1a9fb9d93970e9ee5e7d0f71f52d0d75d84f686b289f2e5f6a9b"
ROOT_PEM = os.path.join(ANC, "tsa", "freetsa-racine-2026-12-29.pem")


def run(argv, cwd=None):
    p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def main() -> int:
    results = []

    def check(name, argv, cwd=None, ok=lambda code, out: code == 0):
        code, out = run(argv, cwd)
        results.append((name, code, bool(ok(code, out)), out[-300:]))

    py = sys.executable
    check("la déclaration de rotation pré-signée, ses reçus hors ligne · the pre-signed rotation statement, its receipts offline",
          [py, "-m", "triade", "identity", "verify", os.path.join(ANC, "declaration-rotation-20261230.json"), "--expect-from", FROM,
           "--receipt", os.path.join(ANC, "rotation-rekor-20261230.json"), "--tsa-receipt", os.path.join(ANC, "rotation-tsa-20261230.json"),
           "--tsa-root", ROOT_PEM], cwd=os.path.join(ROOT, "triade"))
    rs = os.path.join(ROOT, "triade-rs", "target", "release", "triade-rs")
    if os.path.exists(rs):
        check("la suite gelée et les vecteurs adversariaux, tenus par le cœur Rust · the frozen suite and the adversarial vectors, held by the Rust core",
              [rs, "conformity", "--vectors", os.path.join("..", "conformity", "vectors")], cwd=os.path.join(ROOT, "triade-rs"),
              ok=lambda code, out: code == 0 and json.loads(out).get("held") == 66)
    else:
        results.append(("la suite gelée par le cœur Rust (binaire absent · binary absent)", None, False, "cd triade-rs && cargo build --release"))
    with tempfile.TemporaryDirectory(prefix="triade-tiers-") as tmp:
        env_home = os.path.join(tmp, "home")
        check("un domicile jetable pour lire les ancres publiées · a throwaway home to read the published anchors",
              [py, "-m", "triade", "--home", env_home, "init", "--allow-ephemeral", "--kek", "file", "--lang", "en"], cwd=os.path.join(ROOT, "triade"))
        for name in sorted(os.listdir(ANC)):
            if name.startswith("rekor-") and name.endswith(".json"):
                check("l'ancre au registre %s, relue et éprouvée · the log anchor %s, re-read and proven" % (name, name),
                      [py, "-m", "triade", "--home", env_home, "verify", "--lang", "en", "--against-log", os.path.join(ANC, name)], cwd=os.path.join(ROOT, "triade"))
            if name.startswith("tsa-") and name.endswith(".json"):
                check("l'ancre à l'autorité de temps %s, éprouvée à la racine épinglée · the time anchor %s, proven against the pinned root" % (name, name),
                      [py, "-m", "triade", "--home", env_home, "verify", "--lang", "en", "--against-tsa", os.path.join(ANC, name), "--tsa-root", ROOT_PEM], cwd=os.path.join(ROOT, "triade"))
    failed = [r for r in results if not r[2]]
    for name, code, ok, out in results:
        print("%s  %s%s" % ("[OK ]" if ok else "[KO ]", name, "" if ok else " — code %s · %s" % (code, out)))
    print("%d contrôles tenus · checks held, %d en échec · failed" % (len(results) - len(failed), len(failed)))
    print("Non prouvable ici, dit · not provable here, stated: la reconstruction du séquestre à seuil (matière secrète) ; l'absence d'égarement entre clients "
          "hors les domiciles comparés · the threshold escrow's rebuilding (secret material); the absence of equivocation between clients outside the compared homes.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
