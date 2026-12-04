# TRIADE Replication Kit — Step-by-Step Guide (M3-HTTP edition, W30REPLICATION)

**The TRIADE autonomous replication kit (wave 30, Axis 1 of the evaluation) — replicate
the TRIADE method on a target application OTHER than Loupe, as an EXTERNAL developer,
in less than five working days, with Cohen's κ as the annotation judge.**

You are the replicating developer. This guide is your route. Everything you need lives
in this kit; nothing requires access to the original developer's vault.

## 1. Prerequisites (½ hour)

- A Linux or Windows machine with Python 3.10+ and gcc;
- `pip install unicorn keystone-engine capstone pefile pynacl` (the exact emulation
  stack — versions proven at the generation bench: unicorn 2.1.4 · keystone · capstone;
  record the exact versions of your machine in your report);
- Access to the reference repository is NOT required: the kit is self-contained.

## 2. The ground: the target application ≠ Loupe (the protocol's third part)

The target domain is **M3-HTTP: a network protocol parser** (thirteen specifications
http-01 … http-12 + tcp-13, layer I in `cible-m3-http/m3/I/`). This is a DIFFERENT
domain from Loupe (the hex editor of the manuscript) — the replication measures the
METHOD, not the artifact.

- **THE SPECIFICATIONS**: thirteen contract documents (written-before-code, R2) —
  every untrusted byte has a defined behavior, every failure is named;
- **THE JUDGE**: `cible-m3-http/m3/oracle_m3.py` — the ephemeral oracle DERIVED FROM
  LAYER I (never from the notation): hostile inputs, exact verdicts, canaries,
  falsification. The project rule: **the verdict is decided by the code**;
- **THE REFERENCE SOLUTION**: the existing `.asm` notation modules
  (`cible-m3-http/m3/notation/`) and the `proxy.exe` image — you look at them ONLY
  AFTER writing your own (the protocol requires it: copying the reference is the
  replication fraud; the cost measurement wants YOUR turns).

## 3. The milestones M0'–M2' (the under-five-days route)

### M0' — INSTALLATION AND THE ORACLE RUN (½ day)

1. Install the prerequisites. 2. Run the judge on the reference image:

```bash
cd cible-m3-http/m3
python3 -c "import oracle_m3 as O; exe=open('proxy.exe','rb').read(); \
print(O.executer(exe, graine=20261201, volume='reduit'))"
```

   Expected: a few thousand GREEN cases and the sha fingerprint of the verdict
   (at the generation bench, seed 20261201: **6,156 green cases, fingerprint
   c82fa518152c9e59**). If your judge is green, your installation is good —
   RECORD your seed and fingerprint in the journal (§ 5).

3. THE κ AUTOTEST: `python3 annotateur-fl/calculateur_kappa.py` — expected
   `VERT` (GREEN) (four exact agreements by construction + the n ≥ 50 guard).

### M1' — YOUR NOTATIONS http-01..08 (two days)

Write, module by module, YOUR assembly notation (x86-64, the contracts of each
specification) for the eight leaf parsers:

| module | the contract (layer I) | the judge |
|---|---|---|
| http-01-ligne | the request line: method, target, version | exact verdicts + fields |
| http-02-cible | the target: shape, bounded lengths | named rejections |
| http-03-entete | the header line: name, value | exact splitting |
| http-04-chercher | case-insensitive search | position or absence |
| http-05-nombre | Content-Length: leading zeros rejected | bounded values |
| http-06-tete | the full head: STRICT CRLF, limits | named 400 |
| http-07-autorite | the authority: fail BEFORE getaddrinfo | E1 verdicts |
| http-08-session | the session: one request per connection | exact responses |

The TRIADE discipline (manuscript § methods): notation sealed by the EXACT
round-trip (assemble → disassemble → same bytes, R5), the oracle judges your
module ALONE before integration, every rejection is NAMED, never dressed up.

### M2' — THE JUDGE, THE COSTS, THE DOUBLE ANNOTATION (one to two days)

1. The judge at reduced volume on YOUR modules: aim for green per module, record
   seeds and fingerprints;
2. THE TOKEN COST: develop through YOUR LLM agent (any family — the measurement
   protocol is the OPT-14 grid: native `usage` budget, n=18 tasks, ≤ 3 turns per
   task). Compare to the manuscript's published budgets: locate 627 · edit 674 ·
   add 2,200 (medians) — record YOUR deviation, it IS the replication data;
3. THE DOUBLE ANNOTATION: after ≥ 50 items annotated on the F/L grid
   (`annotateur-fl/grille-fl.csv`: F1 loader/image · F2 ABI/hardware ·
   F3 loader semantics · F4 system conventions · F5 environment · L1 logic ·
   L2 structure · L3 harness), recruit the second annotator, cross:
   `python3 annotateur-fl/calculateur_kappa.py ann1.csv ann2.csv`
   — THE PRE-REGISTERED ACCEPTANCE RULE: **κ ≥ 0.61 on n ≥ 50** (Landis & Koch,
   substantial). Below the threshold: the grid is misunderstood — retrain,
   re-annotate, NEVER dress it up.

## 4. Time budgets (the "under five days" check)

| milestone | estimate | lived at the bench (kit generation) |
|---|---|---|
| M0' | ½ day | installation + green oracle: **minutes** (6,156 green cases) |
| M1' | 2 days | writing the notations — THE real part of the work |
| M2' | 1 to 2 days | the judge + costs + double annotation |
| **TOTAL** | **≤ 5 developer-days** | the M0'-M2' replication fits in five days |

## 5. The append-only journal (the discipline of the report)

Every replication gesture goes to the journal (`journal-replication.jsonl`, one
line per event, NEVER backdated — the template at `MODELE-RAPPORT-REPLICATION.md`):
seeds BEFORE the measurements, fingerprints AFTER, missed targets stay MISSED.
Programmatic extraction: `python3 extraire_journal.py journal-replication.jsonl`
— the report's tables are recomposed from the journal, **zero values typed by
hand** (the original repository's rule, carried over byte-byte).

## 6. What the replication does NOT prove (the boundaries)

- cryptographic sovereignty (the vault ceremonies remain the original developer's —
  the replication carries the notation and measurement METHOD, not the vault);
- hardware constant-time (the field dudect kits remain — the W30 multi-machine
  battery lives in the repository);
- N=1 is lifted for the METHOD once TWO independent replicators pass — not
  before: a single replication remains n=2, the evaluation named it.
