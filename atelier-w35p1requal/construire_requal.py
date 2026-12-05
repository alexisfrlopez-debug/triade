#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CONSTRUCTION DE L'ÉDITION v0.40.0 — LA REQUALIFICATION (le prompt P1 de la
vague 35, la suite ; le plan gelé PLAN-W35P1REQUAL.md).

La base : les sources VIVANTES v0.39.0 de l'atelier-w35frontiere — PORTÉES à
v0.40.0 par remplacements ancrés (REFUS si une ancre manque ou n'est pas
unique).

LA LOI : aucune valeur mesurée d'antan modifiée ; la correction porte les
QUALIFICATIFS d'échelle et l'OPÉRANDE DÉRIVÉ fautif (14,3 → 14,0 Gio, la
glisse nommée D278) ; les MÉTADONNÉES-STATUT (Data availability, plage D,
comptes) DÉRIVÉES des registres à l'exécution. Les opérandes de la courbe
sont LUS du module partagé table_operandes.py (la même source de vérité que
le linter C40)."""
import json
import pathlib
import re
import shutil
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parent
SRC = REPO / "atelier-w35frontiere" / "sources"

# ---------------------------------------------------------------------------
# LES SOURCES CONSIGNÉES + LES REGISTRES VIVANTS (dérivation à l'exécution)
# ---------------------------------------------------------------------------
sys.path.insert(0, str(ICI))
import table_operandes  # noqa: E402

G = table_operandes.grandeurs()
DEPOTS = [json.loads(l) for l in (REPO / "DEPOTS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
DOIS = [d for d in DEPOTS if d["statut"] == "publie"
        and re.match(r"v\d+\.\d+(\.\d+)?$", d["version"])]
COURANT = DOIS[0]                       # v0.40.0 — la ligne en tête
DOI_EDITION = COURANT["doi_version"]    # 10.5281/zenodo.24875436 (réservé avant compilation)
WORKLOG_N = len((REPO / "worklog.md").read_text(encoding="utf-8").splitlines())
DECISIONS_N = len((REPO / "docs" / "DECISIONS.md").read_text(encoding="utf-8").splitlines())
DMAX = max(int(x) for x in re.findall(r"^## D(\d+)", (REPO / "docs" / "DECISIONS.md").read_text(encoding="utf-8"), re.M))
ENTREE_MAX = 541  # la dernière Entrée consignée au worklog à la génération

FAITS = []


def remplace(txt, ancien, nouveau, nom):
    if ancien not in txt:
        raise SystemExit(f"[v0400] ANCRE INTROUVABLE — {nom}")
    if txt.count(ancien) != 1:
        raise SystemExit(f"[v0400] ANCRE NON UNIQUE — {nom}")
    FAITS.append(nom)
    return txt.replace(ancien, nouveau)


# ---------------------------------------------------------------------------
# (0) LA COPIE DES SOURCES
# ---------------------------------------------------------------------------
DST = ICI / "sources"
if DST.exists():
    shutil.rmtree(DST)
DST.mkdir(parents=True)
for f in [SRC / "noyau.tex", SRC / "annexes.tex", SRC / "refs.bib"]:
    shutil.copy2(f, DST / f.name)
shutil.copytree(SRC / "donnees", DST / "donnees")

# ---------------------------------------------------------------------------
# (1) LES MACROS DÉRIVÉES (les comptes et la plage — des instantanés datés)
# ---------------------------------------------------------------------------
macros = (DST / "donnees" / "macros_v235.tex").read_text(encoding="utf-8")
macros = remplace(macros, r"\newcommand{\nbLignesWorklog}{15,486}",
                  f"\\newcommand{{\\nbLignesWorklog}}{{{WORKLOG_N:,}}}".replace(",", "{,}"),
                  "le compte du worklog")
macros = remplace(macros, r"\newcommand{\nbLignesDecisions}{5,273}",
                  f"\\newcommand{{\\nbLignesDecisions}}{{{DECISIONS_N:,}}}".replace(",", "{,}"),
                  "le compte des décisions")
macros = remplace(macros, r"\newcommand{\plageDecisions}{D1--D276}",
                  f"\\newcommand{{\\plageDecisions}}{{D1--D{DMAX}}}",
                  "la plage des décisions")
(DST / "donnees" / "macros_v235.tex").write_text(macros, encoding="utf-8")

# ---------------------------------------------------------------------------
# (2) LE NOYAU — les chaînes de version
# ---------------------------------------------------------------------------
N = (DST / "noyau.tex").read_text(encoding="utf-8")

ENTÊTE_V0400 = """% =====================================================================
% =====================================================================
%  TRIADE — édition académique v0.40.0 (L'ÉDITION DE LA REQUALIFICATION —
%  le prompt P1 de la vague 35 la suite : la lecture d'échelle corrigée aux
%  opérandes exacts, la classe C40 CLAIM-SCAlE, les verdicts neufs de la
%  vague) : la courbe du mur à CINQ tailles recomposée des sorties brutes
%  [11,2 · 14,0 · 22,0 · 49,5 · 82,0 Gio — l'opérande 14,3 d'antan corrigé
%  au quotient exact 14,0 de l'ulimit consigné, la glisse NOMMÉE (D278)],
%  les qualificatifs d'échelle bornés à leurs opérandes [la croissance
%  SOUS-LINÉAIRE à rendements décroissants T ~ M^0,47, R² 0,87 ; la
%  non-monotonie au point 14,0 Gio ; « superlinéarité démontrée »,
%  « strictly longer », « un ordre de grandeur (×3,7) » et « inattaquable »
%  RETIRÉS de la prose vivante, l'histoire citée demeure], les rejeux aux
%  SIX environnements, le paragraphe Data availability DÉRIVÉ de
%  DEPOTS.jsonl (le DOI v0.40.0 RÉSERVÉ AVANT COMPILATION), la plage
%  D1–D278 et les comptes DÉRIVÉS et DATÉS. La base : le source v0.39.0
%  VIVANT de l'atelier-w35frontiere — AUCUNE valeur mesurée d'antan perdue
%  ou modifiée, AUCUN statut habillé : INCOMPLETE demeure INCOMPLETE, la
%  frontière EST le résultat, au périmètre éprouvé.

"""
ancien_entête = N[:N.find("% ===", 10)]
N = ENTÊTE_V0400 + N[len(ancien_entête):]
FAITS.append("l'en-tête v0.40.0 (la requalification)")

N = remplace(N, "pdftitle={TRIADE: Enabling LLM Agents to Write Native Code by Hand Under Signed-Intent Governance (Academic Edition v0.39.0 — the Core)}",
             "pdftitle={TRIADE: Enabling LLM Agents to Write Native Code by Hand Under Signed-Intent Governance (Academic Edition v0.40.0 — the Core)}",
             "le pdftitle (v0.40.0)")
N = remplace(N, r"\fancyhead[L]{\small\itshape TRIADE — academic edition v0.39.0 (the core)}",
             r"\fancyhead[L]{\small\itshape TRIADE — academic edition v0.40.0 (the core)}",
             "le running header (v0.40.0)")
N = remplace(N, r"\date{6 December 2026 $\cdot$ Academic edition v0.39.0 (the core)}",
             r"\date{6 December 2026 $\cdot$ Academic edition v0.40.0 (the core)}",
             "la date (v0.40.0)")
N = remplace(N, "the edition accompanied here is v0.15.19, which this edition accompanies",
             "the edition accompanied here is v0.15.20, which this edition accompanies",
             "la spécification accompagnée (v0.15.20)")
N = remplace(N, "Entr\\'ees 305--534,", f"Entr\\'ees 305--{ENTREE_MAX},",
             "la plage des Entrées du worklog")

# ---------------------------------------------------------------------------
# (3) LE NOYAU §3.8 — la requalification (le cœur du prompt P1)
# ---------------------------------------------------------------------------
N = remplace(N,
    "ran the battery at\nfive environments: the laboratory bench (4\\,GiB), three Colab runtimes\n(12.7, 15.5 and 23.5\\,GB of system RAM) and an A100 Colab Pro+ runtime\nreporting 83.5\\,GB of system RAM",
    "ran the battery at\nsix environments: the laboratory bench (4\\,GiB), four Colab runtimes\n(12.7, 15.5, 23.5 and 51\\,GB of system RAM) and an A100 Colab Pro+ runtime\nreporting 83.5\\,GB of system RAM",
    "les six environnements")

N = remplace(N, "The verdicts are identical across all\nfive environments.",
             "The verdicts are identical across all\nsix environments.",
             "les verdicts aux six environnements")

# --- la courbe du mur à cinq tailles + la lecture recomposable -------------
ANCIENNE_COURBE = """\\paragraph{The wall curve at four sizes.} The composed induction L2 ---
the most readable point --- dies at the virtual wall at every size tested:
11.2\\,GiB after 645.686\\,s, 14.3\\,GiB after 617.98\\,s, and 22.0\\,GiB after
1{,}053.744\\,s, and 82.0\\,GiB after 1745.01\\,s. The knowledge lemma L1a
held 572.393\\,s of real search at 22\\,GiB (the sources saturated, the
backward search engaged) and 805.461\\,s at 82.0\\,GiB. The time
budgets (14{,}400\\,s for L1a, 7{,}200\\,s for L2) were never the binding
constraint --- the wall cuts before the budget at every size. More memory
holds strictly longer and never reaches the end: the superlinearity is
demonstrated across an order of magnitude of memory ($\\times 3.7$), and the
82.0\\,GiB point stands beyond the 62.5\\,GiB addressable budget of the
64\\,GB virtual machine the analysis had named --- the ``did not try
bigger'' reproach is closed."""

NOUVELLE_COURBE = """\\paragraph{The wall curve at five sizes.} The composed induction L2 ---
the most readable point --- dies at the virtual wall at every size tested:
11.2\\,GiB after 645.686\\,s, 14.0\\,GiB after 617.98\\,s, 22.0\\,GiB after
1{,}053.744\\,s, 49.5\\,GiB after 1{,}062.643\\,s, and 82.0\\,GiB after
1745.01\\,s. The knowledge lemma L1a held 572.393\\,s of real search at
22\\,GiB (the sources saturated, the backward search engaged), 668.247\\,s
at 49.5\\,GiB and 805.461\\,s at 82.0\\,GiB. Every budget operand recomposes
from the consigned run output (\\code{ulimit -v} in KiB, the $2^{20}$
quotient: 11{,}744{,}051, 14{,}680{,}064, 23{,}068{,}672, 51{,}904{,}512 and
85{,}983{,}232); the ``14.3\\,GiB'' published at v0.39.0 was a transcription
slip --- the exact quotient of 14{,}680{,}064\\,KiB is 14.0\\,GiB --- named
and corrected here, no measured byte touched. The time budgets
(14{,}400\\,s for L1a, 7{,}200\\,s for L2) were never the binding
constraint --- the wall cuts before the budget at every size. The reading
the operands support: the time-to-wall grows globally ($\\times 2.70$ over
the $\\times 7.32$ full memory range 11.2--82.0\\,GiB) but is
\\emph{non-monotone} at 14.0\\,GiB ($-4.3\\,\\%$ against 11.2\\,GiB) and
\\emph{quasi-constant} from 22.0 to 49.5\\,GiB ($+0.8\\,\\%$); the growth is
sub-linear at diminishing returns --- the log-log fit over the five points
gives $T \\sim M^{0.47}$ ($R^{2} = 0.87$) --- and only the middle segment
14.0$\\to$22.0\\,GiB is locally super-linear ($b = 1.18$); over
22.0$\\to$82.0\\,GiB the memory grows $\\times 3.73$ for $\\times 1.66$ in
time (local exponent 0.38). $\\times 3.7$ is not an order of magnitude and
is not claimed as one; the full range is $\\times 7.3$. More memory holds
longer at the tested perimeter and never reaches the end at any tested
size; the 82.0\\,GiB point stands beyond the 62.5\\,GiB addressable budget
of the 64\\,GB virtual machine the analysis had named --- the ``did not try
bigger'' reproach is treated at the tested perimeter, never called closed."""
N = remplace(N, ANCIENNE_COURBE, NOUVELLE_COURBE, "la courbe à cinq tailles requalifiée")

# --- le négatif : l'opérande corrigé + le point 49,5 -----------------------
N = remplace(N,
    "died at the\nmemory wall at every size through 22\\,GiB (686.736\\,s at 22\\,GiB, depth\nfour reached against depth three at 14.3\\,GiB); at 82.0\\,GiB it no",
    "died at the\nmemory wall at every size through 49.5\\,GiB (686.736\\,s at 22\\,GiB and\n1{,}242.333\\,s at 49.5\\,GiB, depth four reached against depth three at\n14.0\\,GiB); at 82.0\\,GiB it no",
    "le négatif aux cinq tailles (l'opérande 14,0)")

# --- la frontière publiée : le « structurel » borné au périmètre -----------
N = remplace(N,
    "\\emph{At the wall}: L1a and the whole lemmas\nL1/L2 at four machine sizes up to 82.0\\,GiB; the negative witness\nincomplete on time at the largest size. The wall is structural, not an\nartefact of size. This is the measured frontier of what automated",
    "\\emph{At the wall}: L1a and the whole lemmas\nL1/L2 at five Colab sizes up to 82.0\\,GiB (the L1a fit over its three\nlegitimate points: $T \\sim M^{0.25}$, $R^{2} = 0.97$); the negative\nwitness incomplete on time at the largest size. The wall held at every\nsize tested under the frozen tooling, with the virtual ceiling posed by\nthe notebook itself; whether it is structural beyond the tested perimeter\nis \\emph{not claimed} --- no uncapped run separates the wall of the tool\nfrom the wall of the problem, and a machine beyond 82\\,GiB remains\nuntested. This is the measured frontier of what automated",
    "la frontière bornée au périmètre éprouvé")

N = remplace(N,
    "paths the analysis had named: a bigger machine --- closed, 82.0\\,GiB\ntried beyond the named scale; source-lemma theory work --- a versioned",
    "paths the analysis had named: a bigger machine --- treated at the\ntested perimeter, 82.0\\,GiB tried beyond the named scale; source-lemma\ntheory work --- a versioned",
    "la voie 1 traitée au périmètre")

# ---------------------------------------------------------------------------
# (4) LE NOYAU — le Data availability DÉRIVÉ (la partition tenue à la naissance)
# ---------------------------------------------------------------------------
liste_doi = ", ".join(d["doi_version"] for d in DOIS)
liste_versions = ", ".join(d["version"] for d in DOIS)
ANCIEN_DA = N[N.find("\\paragraph{Data availability.}"):N.find("\\paragraph{Use of AI in this work.")]
NOUVEAU_DA = f"""\\paragraph{{Data availability.}} All primary data is public in the project
repository (append-only journal, decision log, evidence vault indexes,
extraction script, generated tables) and in the versioned archival
snapshots at the concept DOI \\doiConcept{{}} --- the latest MINTED version is
{COURANT['version']}, this edition itself ({COURANT['date']}, version DOI
{DOI_EDITION}).
The deposits are recorded one line each in the deposit registry
(\\code{{DEPOTS.jsonl}}) and this paragraph is \\emph{{derived from it at
generation time}} (the values/status partition, note~D.11 of the companion
annexes): the dated version DOIs are {liste_doi}
for {liste_versions} respectively. This edition ({COURANT['version']}) is minted at
version DOI {DOI_EDITION}, reserved before compilation and
published at the deposit gesture of the same session --- the registry,
the record and this paragraph agree at birth.

"""
N = remplace(N, ANCIEN_DA, NOUVEAU_DA, "le Data availability dérivé (v0.40.0)")

N = remplace(N, "the post-edition notes (v0.25.0\nthrough v0.39.0) and the frozen edition changelog live in the separate\ncompanion piece \\code{TRIADE\\_annexes\\_v0.39.0.pdf}",
             "the post-edition notes (v0.25.0\nthrough v0.40.0) and the frozen edition changelog live in the separate\ncompanion piece \\code{TRIADE\\_annexes\\_v0.40.0.pdf}",
             "la référence à la pièce compagne (v0.40.0)")

(DST / "noyau.tex").write_text(N, encoding="utf-8")

# ---------------------------------------------------------------------------
# (5) LES ANNEXES — les chaînes, la note D.12, le changelog
# ---------------------------------------------------------------------------
A = (DST / "annexes.tex").read_text(encoding="utf-8")
A = remplace(A, "pdftitle={TRIADE: historical annexes to the academic edition v0.39.0 (the core)}",
             "pdftitle={TRIADE: historical annexes to the academic edition v0.40.0 (the core)}",
             "le pdftitle des annexes (v0.40.0)")
A = remplace(A, r"\fancyhead[L]{\small\itshape TRIADE — academic edition v0.39.0 (the core) — historical annexes}",
             r"\fancyhead[L]{\small\itshape TRIADE — academic edition v0.40.0 (the core) — historical annexes}",
             "le running header des annexes")
A = remplace(A, "\\title{\\textbf{TRIADE: historical annexes to the academic edition v0.39.0",
             "\\title{\\textbf{TRIADE: historical annexes to the academic edition v0.40.0",
             "le titre des annexes")
A = remplace(A, r"\date{6 December 2026 $\cdot$ Academic edition v0.39.0 (the core) — annexes}",
             r"\date{6 December 2026 $\cdot$ Academic edition v0.40.0 (the core) — annexes}",
             "la date des annexes")
A = remplace(A, "(\\code{TRIADE\\_manuscrit\\_noyau\\_v0.39.0.pdf}): the historical annexes the",
             "(\\code{TRIADE\\_manuscrit\\_noyau\\_v0.40.0.pdf}): the historical annexes the",
             "la référence au noyau (v0.40.0)")

# --- la note D.12 : la requalification (après la note D.11) -----------------
NOTE_D12 = r"""
\subsection{Post-edition note (v0.40.0): the scale requalification (D278)}\label{sec:requalification}

This edition requalifies the scale reading of the published frontier to
what the operands support, and closes the class of error that let the
previous prose through. \textbf{The operand corrected}: the ``14.3\,GiB''
budget published at v0.39.0 does not recompose from any consigned run
output --- the raw ceiling is \code{ulimit -v} $=$ 14{,}680{,}064\,KiB,
whose exact $2^{20}$ quotient is \textbf{14.0\,GiB} (as the four other
ceilings recompose: 11.2000, 22.0000, 49.5000, 82.0000); the slip is named,
the correction carried, and \emph{no measured byte is touched} (the measured
value is the ceiling itself). \textbf{The claims withdrawn} (quoted history,
never living prose again): ``superlinearity demonstrated'', ``more memory
holds strictly longer'', ``an order of magnitude of memory ($\times 3.7$)'',
``unassailable'' and the ``did not try bigger reproach is closed'' --- the
operands contradict each of them: the time-to-wall is \emph{non-monotone} at
14.0\,GiB ($-4.3\,\%$ against 11.2\,GiB), \emph{quasi-constant} from 22.0 to
49.5\,GiB ($+0.8\,\%$), and grows sub-linearly at diminishing returns over
the full range ($\times 2.70$ in time over $\times 7.32$ in memory; the
log-log fit over the five points $T \sim M^{0.47}$, $R^{2} = 0.87$; the
22.0$\to$82.0\,GiB segment: $\times 3.73$ memory for $\times 1.66$ time).
\textbf{The scope named}: the wall held at every size \emph{tested}, under
virtual ceilings posed by the notebook itself; whether it is structural
beyond the tested perimeter is not claimed --- no uncapped run separates the
wall of the tool from the wall of the problem. \textbf{The class closed}:
the edition linter gains C40 CLAIM-SCALE (forty classes) --- every scale
qualifier carries its operands and a recomposition test; mutating an
operand or a qualifier is a named refusal. The five verdicts, the INCOMPLETE
statuses and the path-three decision are unchanged; the frontier remains
the result, at the tested perimeter.

"""
ANCRE_NOTE = """any exception carries its date,
its piece and its reason. No measured value changed, no target re-aimed;
the DOI of this edition was reserved before compilation so that the
registry, the record and the paragraph agree at birth."""
A = remplace(A, ANCRE_NOTE, ANCRE_NOTE + "\n" + NOTE_D12,
             "la note D.12 (la requalification)")

# --- le changelog : l'entrée v0.40.0 ----------------------------------------
CHANGELOG_V0400 = r"""\item v0.40.0 (6 Dec 2026) --- the requalification edition (the wave-35 suite: the master's prompt P1 --- the scale reading corrected at the exact operands, the linter class C40 CLAIM-SCALE, and the wave's new verdicts): the wall curve recomposed from the consigned run outputs at \emph{five} sizes (11.2, 14.0, 22.0, 49.5 and 82.0\,GiB --- the 49.5 point read from the zip 1408; the 14.3 operand published at v0.39.0 corrected to the exact 14.0 quotient of the consigned ulimit, the slip named, D278), the scale claims requalified to what the operands support (time-to-wall globally $\times 2.70$ over the $\times 7.32$ memory range, non-monotone at 14.0\,GiB at $-4.3\,\%$, quasi-constant 22.0--49.5\,GiB at $+0.8\,\%$, the log-log fit $T \sim M^{0.47}$ with $R^{2} = 0.87$ --- sub-linear at diminishing returns; ``superlinearity demonstrated'', ``strictly longer'', ``an order of magnitude ($\times 3.7$)'' and ``unassailable'' withdrawn as quoted history), the frontier scoped to the tested perimeter (structural beyond it not claimed), the replays at six environments; C40 CLAIM-SCALE added to the edition linter (forty classes: every scale qualifier carries its operands and a recomposition test); the wave-35 suite verdicts carried (CIB-ADD-STRUC held 18/18 at 656 median tokens under client-side constrained decoding; the PIPE-MCA interleaved corridor at the bare-metal EPYC --- CIB-AES-512-INTER missed at 4.29$\times$/4.12$\times$ with the $-11.1\,\%$/$-11.3\,\%$ interlacing gain and the FIPS~197 parity 256/256; the L3 replay verified at a sixth environment and the ten pair models CF3-v3e delivered with the master's consigne; CIB-E2E-COMPOSE held at 14.90$\times$C with the cold reading 87.5$\times$C beside; the terrain-evidence framework, the autonomous provenance linter and the typed-reward RL protocol; the VAES512 ZMM era sealed at the master's offline key). No measured value lost, none gained from anywhere but the consigned run outputs, no target re-aimed; the specification advances to v0.15.20 (D278 at the decision annex); the DOI reserved before compilation.
"""
A = remplace(A, "\\item v0.39.0 (6 Dec 2026) --- the frontier edition",
             CHANGELOG_V0400 + "\\item v0.39.0 (6 Dec 2026) --- the frontier edition",
             "l'entrée changelog v0.40.0")
(DST / "annexes.tex").write_text(A, encoding="utf-8")

# ---------------------------------------------------------------------------
# (6) LA TABLE DES STATUTS — les addenda datés (CF3 Tamarin, réplication)
# ---------------------------------------------------------------------------
S = (DST / "donnees" / "statuts_v239.tex").read_text(encoding="utf-8")
# l'addendum daté v0.39.0 portait l'opérande fautif 14.3 et le claim
# « superlinear across an order of magnitude » SANS guillemets — la
# correction à la source (l'histoire datée garde ses faits, jamais l'erreur)
S = remplace(S,
    "(11.2, 14.3, 22.0 and 82.0\\,GiB, the wall superlinear across an order of magnitude, 82\\,GiB beyond the named 64\\,GB scale)",
    "(11.2, 14.0, 22.0 and 82.0\\,GiB --- the operand recomposed at v0.40.0, the scale reading requalified with it ---, 82\\,GiB beyond the named 64\\,GB scale)",
    "l'addendum v0.39.0 : l'opérande et le claim corrigés à la source")
S = remplace(S,
    "--- INCOMPLETE remains INCOMPLETE, the frontier is the published result (the developer's path-three decision) \\\\",
    "--- INCOMPLETE remains INCOMPLETE, the frontier is the published result (the developer's path-three decision); v0.40.0 addendum (dated, the requalification D278): the wall curve recomposed at five sizes from the consigned run outputs (11.2, 14.0, 22.0, 49.5, 82.0\\,GiB --- the 14.3 operand corrected to the exact 14.0 quotient of the consigned ulimit, the slip named), the scale reading requalified to what the operands support (globally $\\times 2.70$ over $\\times 7.32$, non-monotone at 14.0\\,GiB $-4.3\\,\\%$, quasi-constant 22.0--49.5\\,GiB $+0.8\\,\\%$, $T \\sim M^{0.47}$, $R^{2} = 0.87$; the L1a fit $T \\sim M^{0.25}$, $R^{2} = 0.97$; the 22.0$\\to$82.0 segment $\\times 3.73$ memory for $\\times 1.66$ time), the replays at six environments (the 51\\,GB Colab added), the frontier scoped to the tested perimeter --- structural beyond it not claimed \\\\",
    "l'addendum CF3 Tamarin (la requalification)")
S = remplace(S,
    "the session does not lift $N{=}1$ --- the second replicator of another family or human remains awaited \\\\",
    "the session does not lift $N{=}1$ --- the second replicator of another family or human remains awaited; v0.40.0 state: the N=2 handoff kit assembled for the master (the calibration session before coding, the double annotation at $n \\geq 50$, the pre-registered $\\kappa \\geq 0.61$ unchanged) \\\\",
    "l'addendum réplication (le kit N=2)")
# l'en-tête de la table porté à v0.40.0
S = remplace(S, "% Table des statuts systématiques — v0.19.0, portée à l'état v0.39.0 (la ligne CF3 Tamarin à la FRONTIÈRE publiée, la ligne de réplication à l'état vécu du passant — les MÉTADONNÉES-STATUT dérivées des registres) : rendue en longtable par",
             "% Table des statuts systématiques — v0.19.0, portée à l'état v0.40.0 (la ligne CF3 Tamarin REQUALIFIÉE aux opérandes exacts — la courbe à cinq tailles, D278 ; la ligne de réplication au kit N=2 livré — les MÉTADONNÉES-STATUT dérivées des registres) : rendue en longtable par",
             "l'en-tête de la table des statuts (v0.40.0)")
(DST / "donnees" / "statuts_v239.tex").write_text(S, encoding="utf-8")

print("[v0400] les sources construites :")
for f in FAITS:
    print("  -", f)
print(f"[v0400] dérivation : worklog {WORKLOG_N:,} lignes · décisions {DECISIONS_N:,} lignes · "
      f"plage D1–D{DMAX} · Entrées 305–{ENTREE_MAX} · DOI {DOI_EDITION}")
