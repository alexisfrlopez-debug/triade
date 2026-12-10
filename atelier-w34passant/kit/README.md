# TRIADE Replication Kit — README (for the external replicator)

**Version v1.0.1 (2026-12-04)** — the passer's test integrated: five kit
defects named by the first neutral-agent session, corrected in the guides and
re-tested (see `CHANGELOG.md`). Both witnesses render exactly on this version.

**What this is.** An autonomous kit to replicate the TRIADE method (a governance
protocol where an LLM agent writes pure native machine code under signed-intent
governance: layer I specifications, sealed bytes, encrypted map) on a target
application OTHER than the original one. You, an external developer, follow the
step-by-step guide and produce an append-only journal of your work. Two
independent replicators passing lifts the project's N=1 limitation.

**Where to start.** Read `STEP-BY-STEP-GUIDE.md` (English) — the M0'-M2' route,
under five developer-days. The French original `GUIDE-PAS-A-PAS.md` carries the
same content.

**What is inside**

```
STEP-BY-STEP-GUIDE.md ......... this route, in standard English (the operative guide)
GUIDE-PAS-A-PAS.md ............ the French original (same content, kept for the record)
CHANGELOG.md .................. the kit's own versioned history (v1.0.1: the passer's
                                test integrated — five named defects corrected)
cible-m3-http/m3/ ............. the TARGET: the M3-HTTP parser (13 specs http-01..12 +
                                tcp-13, layer I/ ; the oracle oracle_m3.py ; the
                                reference notation/ + proxy.exe — look ONLY after
                                writing yours)
annotateur-fl/ ................ the self-tested Cohen's κ calculator + the F/L grid
                                (F1-F5 · L1-L3) + the annotation instructions + the
                                PRE-REGISTERED acceptance rule κ ≥ 0.61 on n ≥ 50
extraire_journal.py ........... programmatic journal extraction (tables recompose
                                themselves — zero hand-typed values)
MODELE-RAPPORT-REPLICATION.md . the replicator's append-only report template
```

**The two autotests (run them first — both must be green)**

1. `python3 annotateur-fl/calculateur_kappa.py` → GREEN (four exact fixtures
   + the n ≥ 50 guard);
2. The oracle run at seed 20261201, reduced volume → **6,156 green cases,
   fingerprint `c82fa518152c9e59`** (the exact command is in the guide, § M0').

**The discipline, in one paragraph.** Seeds are registered BEFORE the
measurements; fingerprints are recorded AFTER; every rejection is named, never
dressed up; the notation is sealed by the exact round-trip (R5); the verdict is
decided by the code, not by the author; missed targets are published as missed.
The replication fraud is copying the reference notation before writing yours —
the order of the route forbids it.

**What the replication does not prove.** Cryptographic sovereignty (the vault
stays with the original developer), hardware constant-time (separate field
kits), and a single passing replication does not lift N=1 — two independent
replicators do.

**Where the results go.** Your journal (`journal-replication.jsonl`), your
report (from the template), your annotations (both coders, before any
reconciliation) and your measured costs. Everything is recomposed
programmatically by `extraire_journal.py`.
