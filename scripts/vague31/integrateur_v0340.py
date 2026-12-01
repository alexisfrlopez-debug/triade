#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""integrateur_v0340.py — L'INTÉGRATION DE LA VAGUE 30 AU CŒUR IMRAD (W31, le
prompt 7 : « le résultat négatif cross-famille et l'adjudication TC
multi-machines entrent aux Results ; le journal d'optimisation et les notes
post-édition demeurent en annexes ; toute médiane publiée porte son n= (C30) et
toute revendication son scope (C31) »).

LE MANUSCRIT v0.34.0 (la source edition-v0230/main.tex, la chaîne IMRAD
d'antan reconduite — la vague 28 l'avait restructurée, la présente vague 31 y
porte DEUX campagnes au cœur des Results) :
  - NOUVELLE SOUS-SECTION aux Results : « Cross-family prompt compression and
    multi-machine constant-time adjudication (the wave-30/31 campaigns) » —
    le négatif cross-famille (le comprimé 7/18 contre le standard 17/18, le
    Fisher exact p = 0,000945, l'amorti 743,4 contre 2 167,0) ET l'adjudication
    TC multi-machines (la batterie trois siliciums, le témoin inéliminable de
    la re-batterie w31, H1 compatible — la fonte d'antan retirée, le DCE
    confondu nommé) ;
  - une NOTE POST-ÉDITION v0.34.0 (aux annexes) ;
  - l'entrée CHANGELOG v0.34.0 ;
  - l'entête, le pdftitle, la date PORTÉS à v0.34.0.

AUCUNE valeur mesurée existante n'est modifiée ; les médianes ajoutées portent
leur n= (C30) ; les revendications portent leur scope (C31). Les pièces de
mesure : resultats-crossfamille-glm.json (w30famille) · rapport-w31tempsconstant
.txt (la re-batterie) · rapport-w31opt21.txt — les chiffres cités s'y
recomposent.
"""
import pathlib
import re

R = pathlib.Path(__file__).resolve().parents[2]
MAIN = R / "edition-v0230" / "main.tex"

s = MAIN.read_text(encoding="utf-8")
S0 = s
FAITS = []


def ancre(texte, attendu, remplacement):
    global s
    n = s.count(attendu)
    assert n >= 1, f"ANCRE ABSENTE : {attendu[:70]!r}"
    s = s.replace(attendu, remplacement, 1)
    FAITS.append(f"ancre posée : {attendu[:48]!r}…")


# ---------------------------------------------------------------------------
# 1. L'ENTÊTE PORTÉ À v0.34.0
# ---------------------------------------------------------------------------
ancre(s, "%  TRIADE — édition académique v0.33.0 (manuscrit IMRAD, anglais)",
      "%  TRIADE — édition académique v0.34.0 (manuscrit IMRAD, anglais) — la vague 30 portée au cœur")
s = re.sub(r"Academic Edition v0\.33\.0", "Academic Edition v0.34.0", s)
s = re.sub(r"academic edition v0\.33\.0", "academic edition v0.34.0", s)
s = s.replace("TRIADE — academic edition v0.33.0", "TRIADE — academic edition v0.34.0")
ancre(s, "\\date{26 November 2026 $\\cdot$ Academic edition v0.33.0}",
      "\\date{1 December 2026 $\\cdot$ Academic edition v0.34.0}")

# ---------------------------------------------------------------------------
# 2. LA NOUVELLE SOUS-SECTION AUX RESULTS (la vague 30 au cœur)
# ---------------------------------------------------------------------------
NOUVELLE = r"""\subsection{Cross-family prompt compression and multi-machine
constant-time adjudication (the wave-30/31 campaigns)}\label{sec:crossfamille-tc}

Two campaigns of the wave-30 pack (v0.35.0), both pre-registered before any
measurement, close the two open empirical questions that the IMRAD core had
left to the annexes.

\paragraph{The cross-family compression campaign is a measured negative
result.} The same 18-task edition grid (seed 20261117, canonical order never
redrawn, closed schema, three-tour repair loop, native usage budget) ran the
standard prompt against the compressed prompt on the same border. The
standard variant succeeds on 17 of 18 tasks (median completion 75.0 tokens,
$n=18$ tasks; median prompt per call 364.5, $n=30$ calls), the amortised cost
per validated change 743.4 tokens (bootstrap 95\%~CI $[568.4;\,1002.7]$,
$n=18$). The compressed variant succeeds on 7 of 18 tasks (10 schema
violations and one out-of-format refusal across three tours), amortised cost
2167.0 tokens (95\%~CI $[1246.3;\,5478.7]$, $n=18$). The exact Fisher test on
feasibility gives $p=0.000945$: the per-call token saving (median prompt 286,
$-21.5\%$) is purchased by a significant loss of feasibility, which more than
triples the amortised cost per validated change. The lexicographic policy
(security $>$ performance $>$ optimisation $>$ token cost) keeps the standard
prompt in production; the negative result is published as such, and no target
was re-aimed to recover it.

\paragraph{The multi-machine constant-time adjudication now rests on a
positive control that fires on every machine.} The pre-registered battery
($N \in \{60, 200, 400\}$, $n = 10$ interleaved runs, pinned core, per-silicon
chrono) ran on three machines: the lab VM, a bare-metal x86-64 runner and a
bare-metal ARM64 runner. The wave-30 battery caught its seeded dependent-loop
witness on the VM ($|t|$ up to 70.9) but not on the x86-64 runner ($|t|<1$):
dead-code elimination at \code{-O2} was the named cause, and the wave-31
re-battery rebuilt the witness as ineliminable (volatile accumulation,
consumed value, sink published to the stream). The re-battery (Welch $|t|>5$
convention, TOST equivalence at a pre-registered $1\%$ margin, Holm-corrected
family of 18 tests per machine, strict run-count aggregator) fires the witness
on all three machines ($|t|$ from 23 to 313), and adjudicates: no $N{=}200$
peak reproduces on the bare-metal runners (the VM shows one, dissipated at
$N{=}400$); the marginal ARM64 signal of wave 30 (sha256 at $N{=}400$,
$|t|=5.29$) does not reproduce at re-measurement ($|t|=2.87$, $n=8000$ per
class) and is published as unreproduced; two shared two-machine signals
(\emph{hmac-sha256} at $N{=}400$ and \emph{hkdf} at $N{=}60$) do not carry
the full cross-machine signature of a genuine dependence and await
reproduction. Hypothesis H1 (virtual clock noise) is compatible with the form
of the data; the wave-30 amplitude-melting corroboration is withdrawn (it was
the DCE confounder); H2 remains non-separated; H3 is contradicted at the
multi-machine level, and the notation arm (bit-identical instruction traces
across secret classes, 4 of 4 families) stands. Constant-time execution on
real silicon remains what it was: measured, bounded, never \emph{proven}.

"""
ANCRE_RESULTS = "\\section{Discussion}\\label{sec:discussion}"
assert s.count(ANCRE_RESULTS) == 1
s = s.replace(ANCRE_RESULTS, NOUVELLE + ANCRE_RESULTS, 1)
FAITS.append("la sous-section cross-famille + TC posée aux Results (avant la Discussion)")

# ---------------------------------------------------------------------------
# 3. LA NOTE POST-ÉDITION v0.34.0 (aux annexes)
# ---------------------------------------------------------------------------
NOTE = r"""\subsection{Post-edition note (v0.34.0): the wave-30 campaigns enter the Results}
\label{sec:note-v0340}
This edition carries the two strongest wave-30 results into the IMRAD core
(\S\ref{sec:crossfamille-tc}): the cross-family compression negative (Fisher
$p=0.000945$ on feasibility, amortised cost 743.4 vs.\ 2167.0, the compressed
prompt withdrawn from production) and the multi-machine constant-time
adjudication, as re-measured by the wave-31 re-battery (the ineliminable
witness firing on all three machines, the withdrawn melting corroboration, the
unreproduced ARM64 marginal). The optimisation journal (\S\ref{sec:floor}) and
the earlier post-edition notes remain annexes; the OPT-21 campaign (the
client-side grammar arm measured 7/18 at amortised 1019.9 vs.\ the standard
11/18 at 1510.8, Fisher $p=0.318$, the border named SERVING-ABSENT for schema
application and cached tokens) remains at its atelier with the Colab legs
delivered to the open-weights kit. No measured value changed and no target
re-aimed.

"""
ANCRE_NOTE = "\\subsection{Post-edition note (v0.31.0): one registry for targets}"
assert s.count(ANCRE_NOTE) == 1, "l'ancre de la note v0.31.0 absente"
s = s.replace(ANCRE_NOTE, NOTE + ANCRE_NOTE, 1)
FAITS.append("la note post-édition v0.34.0 posée (avant la note v0.31.0)")

# ---------------------------------------------------------------------------
# 4. L'ENTRÉE CHANGELOG v0.34.0
# ---------------------------------------------------------------------------
CHANGELOG = (r"\item v0.34.0 (1 December 2026) --- the twenty-ninth wave: the "
             r"wave-30 campaigns enter the IMRAD core --- the cross-family "
             r"compression negative (17/18 vs.\ 7/18, Fisher $p=0.000945$, "
             r"amortised 743.4 vs.\ 2167.0) and the multi-machine constant-time "
             r"adjudication as re-measured by the wave-31 re-battery (the "
             r"ineliminable witness firing on all three machines, the melting "
             r"corroboration withdrawn as the DCE confounder, the ARM64 "
             r"marginal unreproduced, the shared signals named and awaiting "
             r"reproduction); every added median carries its $n$= and every "
             r"claim its scope. No measured value changed and no target re-aimed.")
ANCRE_CHG = "\\item v0.33.0 (26 Nov 2026) --- the present edition"
assert s.count(ANCRE_CHG) >= 1, "l'ancre du changelog v0.33.0 absente"
s = s.replace(ANCRE_CHG, CHANGELOG + "\n" + ANCRE_CHG.replace(
    "the present edition", "the previous IMRAD restructuring"), 1)
FAITS.append("l'entrée changelog v0.34.0 posée")

MAIN.write_text(s, encoding="utf-8")
print(f"[intégré] {len(FAITS)} ancrages :")
for f in FAITS:
    print("  -", f)
assert len(s) > len(S0), "le manuscrit a rétréci (!)"
print(f"[écrit] {MAIN} ({len(s)} octets, avant {len(S0)})")
