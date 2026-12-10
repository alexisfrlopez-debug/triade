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

**The tooling route (added in v1.0.1 — it shipped undocumented and the first
passer had to re-invent it)**:

1. Draft YOUR eight leaf modules with labels in
   `cible-m3-http/m3/notation/brouillons/` — one instruction per line, `;`
   comments, local labels as `.name:` lines; jumps `jcc .name` / `jmp .name`,
   local helpers `call .name`, data addresses `lea reg, [.name]` or
   `lea reg, [rip + SYMBOL]`, sibling blocks called by name (`call HTTP_LIGNE`).
   Replace the eight leaf draft FILES with yours (do not open the shipped leaf
   drafts before writing yours — they are the reference solution); KEEP the
   five integrator drafts (http-09..12, tcp-13) as shipped: the replication
   writes the eight leaf parsers only.
2. Resolve labels to literal addresses with the author's tool:
   `python3 cible-m3-http/m3/outils/auteur.py` — keystone assembles
   line-by-line and takes no labels; the tool does the address arithmetic
   (local labels → literal jump/call targets, block/data symbols from
   layout.py, RIP-relative displacements) and emits the explicit WYSIWYG
   notation `notation/*.asm` — the only form `build_m3.py` reads, and the
   form the R5 seal judges. Writing literal addresses directly (no labels)
   is equally valid. ADDRESSING CONVENTION: the tool emits RVA literals
   (`jmp 0x4c09`) and `build_m3.py` assembles at the RVA base; absolute VA
   literals (`jmp 0x140004c09`) assembled at the VA base seal the SAME bytes
   (relative displacements are base-invariant) — either convention passes
   the judge, name yours in your report.
3. Each module must fit its slot — the D8 discipline (layout.py, BLOCS_M3):

| module | slot RVA | size | | module | slot RVA | size |
|---|---|---|---|---|---|
| http-01 | 0x4C00 | 0x80 | | http-05 | 0x5080 | 0xC0 |
| http-02 | 0x4C80 | 0x200 | | http-06 | 0x5140 | 0xC0 |
| http-03 | 0x4E80 | 0xC0 | | http-07 | 0x5200 | 0x180 |
| http-04 | 0x4F40 | 0x140 | | http-08 | 0x5380 | 0x140 |

   First-passer lived experience: early drafts may exceed the slots (theirs:
   http-03 195 o > 0xC0, http-07 412 o > 0x180, http-08 401 o > 0x140) —
   proven compaction passes: a factored epilogue, volatile registers,
   `xor ecx, ecx` for null qwords, direct `cmp byte` on memory.

### M2' — THE JUDGE, THE COSTS, THE DOUBLE ANNOTATION (one to two days)

1. The judge at reduced volume on YOUR modules — the exact commands (added in
   v1.0.1):
   - build YOUR image: `python3 cible-m3-http/m3/build_m3.py` — it assembles
     the 13 blocks (yours for the eight leaves, the shipped integrators for
     the rest) and re-runs R5, the structural contract and the full-volume
     differential oracle; on first build, fresh EPHEMERAL project keys are
     generated at `cible-m3-http/.keys/` — your card is signed with YOUR
     ephemeral key (the layer-C vault ceremonies stay with the original
     developer, § 6);
   - the reduced-volume judge:
     `python3 cible-m3-http/m3/build_m3.py --verifier --graine <seed> --volume reduit`
     (on the REFERENCE image at seed 20261201: 6,156 green cases, fingerprint
     c82fa518152c9e59);
   - per-module diagnosis — a faulty module can crash or loop under
     emulation: run the suites one by one,
     `oracle_m3.suite_http01..08(exe, seed, n)` (n = 800/600 per the block
     table), each under its own timeout; the module-by-module pattern
     isolates the first fault by name. Aim for green per module, record
     seeds and fingerprints;
   - durations (measured): on a healthy image each suite runs in fractions
     of a second at the bench (800 cases ≈ 0.07 s); the first passer's
     slower machine lived ~1 min per suite — budget your session for the
     worst case. The route is RESUMABLE: the journal and the sealed
     notations are the checkpoint (the first passer's session was cut
     mid-judge by its time budget; the artifacts carried the full state).
2. THE TOKEN COST: develop through YOUR LLM agent (any family — the measurement
   protocol is the OPT-14 grid: native `usage` budget, n=18 tasks, ≤ 3 turns per
   task). The grid is a DEDICATED measurement campaign — one agent loop per
   task, its own sitting AFTER M1' is green, never squeezed into the
   development session. Compare to the manuscript's published budgets: locate
   627 · edit 674 · add 2,200 (medians) — record YOUR deviation, it IS the
   replication data;
3. THE DOUBLE ANNOTATION: after ≥ 50 items annotated on the F/L grid
   (`annotateur-fl/grille-fl.csv`: F1 loader/image · F2 ABI/hardware ·
   F3 loader semantics · F4 system conventions · F5 environment · L1 logic ·
   L2 structure · L3 harness), recruit the second annotator, cross:
   `python3 annotateur-fl/calculateur_kappa.py ann1.csv ann2.csv`
   — THE PRE-REGISTERED ACCEPTANCE RULE: **κ ≥ 0.61 on n ≥ 50** (Landis & Koch,
   substantial). The registry is MULTI-SESSION by nature: ≥ 50 LIVED defect
   items accumulate across the whole development (a single session typically
   yields a handful — the first passer's produced one named defect); never
   force or invent items. Below the threshold: the grid is misunderstood —
   retrain, re-annotate, NEVER dress it up.

## 4. Time budgets (the "under five days" check)

| milestone | estimate | lived at the bench (kit generation) | lived by the first passer (v1.0.0 kit) |
|---|---|---|---|
| M0' | ½ day | installation + green oracle: **minutes** (6,156 green cases; the reference oracle run ≈ 1 s) | minutes — both witnesses EXACT (fingerprint identical) |
| M1' | 2 days | writing the notations — THE real part of the work | 8/8 drafted, sealed R5 100 %, compacted into their slots, one session |
| M2' | 1 to 2 days | the judge + costs + double annotation | the judge: fractions of a second per suite at the bench, ~1 min per suite at the passer's machine; OPT-14 and the double annotation are their own sittings (multi-session) |
| **TOTAL** | **≤ 5 developer-days** | the M0'-M2' replication fits in five days | cut mid-judge by the session budget — the route resumed from the artifacts |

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
