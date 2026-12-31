"""La reproductibilité, mesurée — deux constructions indépendantes, leurs empreintes comparées · reproducibility, measured — two independent builds, their fingerprints compared.

    python3 -I tools/reproductible.py            (depuis la racine du dépôt · from the repository root)

FR — Le binaire Rust est construit deux fois dans deux dossiers cibles distincts, sans incrément, les chemins remappés ; les deux
archives (Couche, cœur public) sont bâties deux fois ; les cinq PDF sont rendus deux fois. Chaque paire d'empreintes SHA-256 se
compare ; la fiche d'environnement accompagne le résultat (`docs/reproductibilite.json`). Ce qui ne se reproduit pas se dit.
EN — The Rust binary is built twice in two distinct target folders, without incremental compilation, paths remapped; the two
archives (Layer, public core) are built twice; the five PDFs are rendered twice. Each pair of SHA-256 fingerprints is compared;
the environment sheet accompanies the result (`docs/reproductibilite.json`). What does not reproduce is stated.
"""
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDFS = ["ZetaOS-dossier-complet-v1.2.pdf", "ZetaOS-dossier-de-conception-v1.10.pdf", "ZetaOS-guide-de-presentation-v1.10.pdf",
        "ZetaOS-modele-de-menace-v1.4.pdf", "ZetaOS-triade-specification-v2.3.0.pdf"]


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def run(argv, env=None, cwd=None):
    p = subprocess.run(argv, env=env, cwd=cwd, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit("%s : exit %d\n%s" % (argv[0], p.returncode, (p.stderr or p.stdout)[-600:]))
    return p.stdout


def version(argv):
    return run(argv).strip().splitlines()[0]


def pair(label, build):
    a, b = build("a"), build("b")
    return label, {"a": sha(a), "b": sha(b), "identical": sha(a) == sha(b)}


def main() -> int:
    commit = run(["git", "rev-parse", "HEAD"], cwd=ROOT).strip()
    epoch = run(["git", "log", "-1", "--format=%ct", "HEAD"], cwd=ROOT).strip()
    home = os.environ.get("HOME", "")
    cargo = os.path.join(home, ".cargo", "bin", "cargo")
    rustc = os.path.join(home, ".cargo", "bin", "rustc")
    node = shutil.which("node")
    tmp = tempfile.mkdtemp(prefix="zetaos-reproductible-")
    res = {"commit": commit[:7], "source_date_epoch": int(epoch), "environment": {
        "distribution": platform.platform(), "processor": next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo", encoding="utf-8") if l.startswith("model name")), "unknown"),
        "rustc": version([rustc, "--version"]), "rustc_verbose": " ".join(version([rustc, "-vV"]).split()),
        "cargo": version([cargo, "--version"]), "node": version([node, "--version"]) if node else "absent · missing"},
        "commands": {
            "rust": "CARGO_INCREMENTAL=0 RUSTFLAGS=\"--remap-path-prefix=<CARGO_HOME>=/cargo-home --remap-path-prefix=<dossier cible · target folder>=/target --remap-path-prefix=<dépôt · repository>=.\" cargo build --release --locked (deux dossiers cibles · two target folders)",
            "couche_kit": "python3 -I tools/build-kit.py", "public_core": "python3 -I tools/build-public.py", "pdfs": "node scripts/render_native.js --all --out <dossier · folder>"}}
    # trois remappages : le dépôt, le dossier des dépendances (sous le dossier personnel, donc différent d'une machine à l'autre),
    # le dossier cible — le binaire n'embarque aucun chemin propre à la machine ·
    # three remappings: the repository, the dependencies' folder (under the home folder, hence different from one machine to the next),
    # the target folder — the binary embeds no path proper to the machine
    cargo_home = os.environ.get("CARGO_HOME") or os.path.join(home, ".cargo")
    remap = "--remap-path-prefix=%s=/cargo-home --remap-path-prefix=%%s=/target --remap-path-prefix=%s=." % (cargo_home, ROOT)
    env = dict(os.environ, CARGO_INCREMENTAL="0", SOURCE_DATE_EPOCH=epoch)

    def rust(tag):
        target = os.path.join(tmp, "rust-" + tag)
        run([cargo, "build", "--release", "--locked"], env=dict(env, CARGO_TARGET_DIR=target, RUSTFLAGS=remap % target), cwd=os.path.join(ROOT, "triade-rs"))
        return os.path.join(target, "release", "triade-rs")

    def kit(tag):
        out = run([sys.executable, "-I", os.path.join(ROOT, "tools", "build-kit.py")], cwd=ROOT)
        m = re.search(r"(\S+\.zip)", out)
        path = m.group(1)
        copy = os.path.join(tmp, "kit-" + tag + ".zip")
        shutil.copyfile(path, copy)
        return copy

    def public(tag):
        script = os.path.join(ROOT, "tools", "build-public.py")
        if not os.path.exists(script):
            return None
        out = run([sys.executable, "-I", script], cwd=ROOT)
        m = re.search(r"(\S+\.zip)", out)
        copy = os.path.join(tmp, "public-" + tag + ".zip")
        shutil.copyfile(m.group(1), copy)
        return copy

    def pdf(tag, name):
        folder = os.path.join(tmp, "pdf-" + tag)
        if not os.path.exists(os.path.join(folder, name)):
            run([node, os.path.join(ROOT, "scripts", "render_native.js"), "--all", "--out", folder], cwd=ROOT, env=dict(os.environ, SOURCE_DATE_EPOCH=epoch))
        return os.path.join(folder, name)

    only_pdfs = "--only-pdfs" in sys.argv
    if os.path.exists(cargo) and not only_pdfs:
        label, r = pair("rust_binary", rust)
        res["rust_binary"] = r
    elif not os.path.exists(cargo):
        res["rust_binary"] = {"identical": None, "why": "cargo absent"}
    if os.path.exists(os.path.join(ROOT, "tools", "build-kit.py")) and not only_pdfs:
        res["couche_kit"] = pair("couche_kit", kit)[1]
    res["public_core"] = pair("public_core", public)[1] if (not only_pdfs and os.path.exists(os.path.join(ROOT, "tools", "build-public.py"))) else {"identical": None, "why": "tools/build-public.py absent"}
    if node:
        res["pdfs"] = {}
        for name in PDFS:
            a, b = pdf("a", name), pdf("b", name)
            res["pdfs"][name] = {"a": sha(a), "b": sha(b), "identical": sha(a) == sha(b)}
    shutil.rmtree(tmp, ignore_errors=True)
    res["all_identical"] = all(v.get("identical") for k, v in res.items() if k in ("rust_binary", "couche_kit", "public_core")) and all(v["identical"] for v in res.get("pdfs", {}).values())
    out = os.path.join(ROOT, "docs", "reproductibilite.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False, sort_keys=True)
        fh.write("\n")
    print(json.dumps({k: (v.get("identical") if isinstance(v, dict) and "identical" in v else v) for k, v in res.items() if k in ("rust_binary", "couche_kit", "public_core", "pdfs", "all_identical")}, indent=1))
    return 0 if res["all_identical"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
