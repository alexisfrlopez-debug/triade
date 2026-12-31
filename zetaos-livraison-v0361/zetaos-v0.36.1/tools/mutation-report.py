"""Écrit docs/mutation-triade-rs.json depuis les résultats de cargo-mutants — le score né de l'outil, jamais saisi.
Writes docs/mutation-triade-rs.json from cargo-mutants' results — the score born of the tool, never typed.

Usage (from the repository root): python3 -I tools/mutation-report.py <mutants.out dir> [<mutants.out dir> ...] <repository root> [--complete]

Une passe peut tenir en plusieurs dossiers (un par morceau de la passe : les mutants d'un même groupe de positions) ; ils se fusionnent,
chaque mutant compté une fois. Les dossiers se lisent du plus ancien au plus récent : pour un mutant rejoué dans un dossier plus récent
(ses épreuves ayant changé), le sort le plus récent l'emporte. · A pass may span several folders (one per chunk of the run: the mutants of
one group of positions); they merge, each mutant counted once. The folders are read oldest to newest: for a mutant re-run in a newer folder
(its trials having changed), the newest outcome wins.
"""
import collections
import datetime
import json
import os
import re
import shutil
import subprocess
import sys

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
COMPLETE = "--complete" in sys.argv
ROOT = ARGS[-1]
DIRS = ARGS[:-1]
TEST_SET = "-- --lib --test conformity --test identity --test reader --test mcp_tsa --test write -- --skip a_passphrase_envelope"
FILTER = "-F '^src/(json|merkle|chain|primitives|identity|journal)\\.rs:'"


def outcomes():
    """Le sort de chaque mutant : lu dans tous les dossiers, du plus ancien au plus récent — le plus récent l'emporte · each mutant's
    outcome: read in every folder, oldest to newest — the newest wins."""
    status = {}
    for d in DIRS:
        for kind in ("caught", "missed", "unviable", "timeout"):
            p = os.path.join(d, kind + ".txt")
            if os.path.exists(p):
                with open(p, encoding="utf-8") as fh:
                    for line in fh:
                        if line.strip():
                            status[line.rstrip("\n")] = kind
    return status


def file_of(mutant):
    return mutant.split(":")[0]


def func_of(mutant):
    m = re.search(r" in (\w+)$", mutant)
    return m.group(1) if m else re.search(r"replace (\w+)", mutant).group(1)


def version(tool):
    exe = shutil.which(tool) or os.path.join(os.path.expanduser("~/.cargo/bin"), tool)
    for args in (["--version"], ["mutants", "--version"]):   # cargo-mutants se dit par sa sous-commande · cargo-mutants speaks through its subcommand
        try:
            out = subprocess.run([exe] + args, capture_output=True, text=True, timeout=60).stdout.strip()
        except Exception:
            out = ""
        if out:
            return out
    return ""


STATUS = outcomes()
caught = sorted(m for m, k in STATUS.items() if k == "caught")
missed = sorted(m for m, k in STATUS.items() if k == "missed")
unviable = sorted(m for m, k in STATUS.items() if k == "unviable")
timeout = sorted(m for m, k in STATUS.items() if k == "timeout")
found = {}
for d in DIRS:
    mp = os.path.join(d, "mutants.json")
    if os.path.exists(mp):
        try:
            for m in json.load(open(mp, encoding="utf-8")):
                found[(m["file"], m["span"]["start"]["line"], m["span"]["start"]["column"], m["replacement"])] = True
        except Exception:
            pass
total_mutants = len(found) or None
tested = len(caught) + len(missed) + len(unviable) + len(timeout)
if COMPLETE and total_mutants and tested != total_mutants:
    sys.exit(f"--complete said, but {tested} mutants were tested of {total_mutants} found · --complete est dit, mais {tested} mutants testés sur {total_mutants} trouvés")
viable = len(caught) + len(missed)
per_file = collections.OrderedDict()
for f in sorted({file_of(m) for m in caught + missed + unviable + timeout}):
    c = sum(1 for m in caught if file_of(m) == f)
    s = sum(1 for m in missed if file_of(m) == f)
    u = sum(1 for m in unviable if file_of(m) == f)
    t = sum(1 for m in timeout if file_of(m) == f)
    per_file[f] = {"caught": c, "survived": s, "unviable": u, "timeout": t, "viable": c + s,
                   "score_pct": round(100.0 * c / (c + s), 1) if (c + s) else None}
survivors_by_function = collections.Counter(func_of(m) for m in missed)
report = collections.OrderedDict([
    ("_lisez_moi", {
        "fr": "Le score de mutation du cœur Rust (triade-rs), lu aux sorties de cargo-mutants — jamais saisi. Six modules du cœur (JSON canonique, Merkle, "
              "chaînage, primitives, identité, journal) ; toute la suite (les épreuves d'identité et de lecture comprises) sauf la seule épreuve lente (scrypt, ~80 s, qui ne tue aucun mutant logique). "
              "La passe court par morceaux (un morceau : les mutants d'un groupe de positions dans un même fichier) ; les dossiers se fusionnent, chaque mutant compté une fois, et pour un mutant "
              "rejoué (ses épreuves ayant changé), le dossier le plus récent l'emporte. « survived » (missed.txt de l'outil) : le mutant ne change aucun verdict des épreuves — un trou de test, nommé par fonction. "
              "« complete » dit si la passe a achevé (tout mutant trouvé a été testé). Un module peut avoir été rejoué sur un arbre final, sous un jeu d'épreuves élargi "
              "(des épreuves nouvelles) : les modules sans survivant sous le jeu antérieur gardent leur résultat — un jeu plus large ne peut tuer davantage ; le dossier de conception dit ce qui fut rejoué.",
        "en": "The Rust core's mutation score (triade-rs), read from cargo-mutants' outputs — never typed. Six core modules (canonical JSON, Merkle, "
              "chaining, primitives, identity, journal); the whole suite (identity and reader trials included) but the one slow trial (scrypt, ~80 s, which kills no logic mutant). "
              "The pass runs in chunks (a chunk: the mutants of one group of positions in one file); the folders merge, each mutant counted once, and for a mutant "
              "re-run (its trials having changed), the newest folder wins. 'survived' (the tool's missed.txt): the mutant changes no trial's verdict — a test gap, named by function. "
              "'complete' tells whether the run finished (every mutant found was tested). A module may have been re-run on a final tree, under a wider trial set "
              "(new trials): the modules without a survivor under the earlier set keep their result — a wider set can only kill more; the design document tells what was re-run."}),
    ("complete", COMPLETE),
    ("generated_at", datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")),
    ("environment", {"rustc": version("rustc"), "cargo-mutants": version("cargo-mutants"), "cores": os.cpu_count(),
                     "chunks": len(DIRS),
                     "command": f"cd triade-rs && cargo mutants --in-place {FILTER} <filter of the chunk's positions> --output <dir> "
                                f"--timeout 600 --build-timeout 600 {TEST_SET}   (one run per chunk · un passage par morceau)"}),
    ("mutants_found", total_mutants),
    ("mutants_tested", tested),
    ("caught", len(caught)),
    ("survived", len(missed)),
    ("unviable", len(unviable)),
    ("timeout", len(timeout)),
    ("viable", viable),
    ("score_pct", round(100.0 * len(caught) / viable, 1) if viable else None),
    ("per_file", per_file),
    ("survivors_by_function", dict(survivors_by_function.most_common())),
    ("survivors", missed),
])
path = os.path.join(ROOT, "docs", "mutation-triade-rs.json")
with open(path, "w", encoding="utf-8") as fh:
    json.dump(report, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
print(json.dumps({k: report[k] for k in ("complete", "mutants_found", "mutants_tested", "caught", "survived", "unviable", "score_pct")}, ensure_ascii=False))
for f, v in per_file.items():
    print("  %-18s caught %3d  survived %3d  unviable %2d  score %s" % (f, v["caught"], v["survived"], v["unviable"], v["score_pct"]))
