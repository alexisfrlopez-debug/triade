#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CONSTRUCTION DU NOYAU v0.38.0 ET DE SES ANNEXES (le prompt D, vague 34).

Le noyau (sources/noyau.tex) : le source main.tex à l'état v0.34.0 PORTÉ à
l'état v0.37.0 (la section Results § 3.7 — the wave-32 campaigns — rédigée
de la pièce PDF, la table trois-bras engendrée par script, la table des
statuts portée à statuts_v238.tex) puis RÉDUIT à son cœur IMRAD : les
annexes historiques déplacées à la pièce compagne.

Les annexes (sources/annexes.tex) : le préambule propre + la zone annexes
du main.tex (A–D, le changelog gelé) PORTÉE de la note D.9 (v0.37.0) et de
l'entrée changelog v0.37.0 + l'entrée v0.38.0 (l'édition noyau).

Aucune valeur n'est tapée : la § 3.7 est rédigée du texte de la pièce PDF
v0.37.0 ; les statuts sont portés par porter_statuts_v238.py ; la table
trois-bras est engendrée de la pièce JSON par generer_table_trois_bras.py.
"""
import pathlib
import re

ICI = pathlib.Path(__file__).resolve().parent
SRC = ICI.parent / "edition-v0230/main.tex"

# ---------------------------------------------------------------------------
# La section Results § 3.7 — rédigée du texte de la pièce PDF v0.37.0
# ---------------------------------------------------------------------------
SECTION_37 = r"""\subsection{The wave-32 campaigns: the three-arm baseline, bare metal, the
cost target closed, and a falsified independence hypothesis}\label{sec:vague32}

Four campaigns of the wave-32 pack (v0.36.0), all pre-registered (the six
plans frozen by hash before any data, \code{EMPREINTES-PLANS-VAGUE32.txt}
consigned), close the four open questions the previous editions had left.

\paragraph{The three-arm baseline against the standard agent workflow.} The
evaluation's named gap --- no baseline against the mainstream agent workflow
(high-level source, compiler, tests, free correction loop) --- was closed by
the pre-registered three-arm campaign (plan hash 15352d74$\ldots$,
stratified order, seed 20261202, stop rules bounded in code). The same agent
ran the same layer-I contracts in three arms: T (hand-written notation under
full governance), C (compiled C under the same contracts) and S (the
standard workflow: no governance, no sealed map, the judge inactive by
design --- the escape, when there is one, is named at the test piece). The
measured table ($n{=}7$ units, both runs closed at the D207 stop rule ---
the rule fired at the term of the suite, no unit left):

\input{donnees/table-trois-bras.tex}

Six of the seven S units fail at their own verification, each escape named
at its piece: the false golden vector of the S harness (loupe-13: the
expected value was wrong, the piece was right), the reference model that
ignores the protocol's two-digit contract (loupe-16), the
completion-truncated harness (loupe-05: 4{,}095 tokens, the code block never
closed), the POSIX-typed harness that conflicts with the shim (loupe-02),
two pieces that never compile under the sealed shim's closed include list
(loupe-01, application) --- and the single S ``green'' is self-declared: the
harness's final all-green line is unconditional (printed over four red
vectors of its own journal). At the three units that spent the full
correction loop at the harness, S cost 3.6$\times$ (loupe-13), 4.6$\times$
(loupe-16) and 4.3$\times$ (loupe-02) the C arm and stayed red; the whole S
arm spent 294{,}376 tokens over 46 calls. The exact Fisher test on
feasibility gives $p = 0.0047$ (T$\times$S and C$\times$S, $n = 7$ per
arm), power 0.935 at the observed alternative --- with the named reserve
that the single S green is the self-declared artefact, so $p$ underestimates
the real gap. The reading is structural: the standard workflow writes
conformant pieces and fails at its own verification --- the governance
regime buys the verification, not the writing.

\paragraph{Bare metal: the AES target missed, the schedule target held, the
static-analysis prediction confirmed.} The CIB-AES-512 target ($\leq$
1.05$\times$ OpenSSL EVP at set context, 4{,}096 bytes) was measured on a
GitHub bare-metal runner (AMD EPYC 9V45, Zen 5, its CPU fingerprint
consigned, six pieces at four green gates each, mutants refused): the sealed
v2 schedule runs 495.7\,ns (session A) and 490.8\,ns (session B) against
EVP's 100.7/100.2\,ns --- 4.92$\times$ and 4.90$\times$: the target is
missed and the wall is the vaesenc throughput itself (EVP gains more than
the notation at the metal, $-30\%$ vs.\ $-19\%$), never dressed up. The
pre-registered CIB-SCHED-NC105 target (notation/C $\leq$ 1.05$\times$
same-day same-machine) is held by the llvm-mca-guided ctr4 interleave
variant: 438.1/425.1\,ns and 429.1/411.6\,ns, i.e.\ 1.03$\times$ and
1.04$\times$. The llvm-mca prediction (19.1.7, structural analysis only ---
no performance figure out of the lab) is confirmed in both directions: the
two named bottlenecks (the port-5 shuffle pressure 38.70\%, the port-0 AES
pressure 23.08\%, the 130.0-cycle resource ceiling identical for the v2
schedule and the compiled port) and the lever that masks the serial vaesenc
dependencies without touching the ceiling --- the CTR interleave depth.

\paragraph{The cost target closed at three families.} The CIB-EDIT-AMORTI
target (amortised prompt cost per validated change $\leq$ 150) is held at
the three families of the wave-32 cost campaign (the live T7 notebook, the
persistent-cache + schema leg, the counting convention named: the shared
prefix amortised once, account v3): qwen14b 18/18 feasible at 101.7 tokens,
qwen7b 17/18 at 121.6, sftdpo 17/18 at 121.3 --- feasibility $\geq$ 15 held
everywhere. The convention is contestable, so the refactured reading (the
prefix paid at every call) is published alongside: 272.6 (95\%~CI
$[270.1;\,275.4]$, $n{=}18$ tasks), 323.9 and 323.6 --- and the campaign's
own earlier miss (the jambe-e measurement of 03/12 morning: 501.8, 496.9,
491.6) is published beside the pass, never erased. The decomposed gains
over the miss recompose exactly: the V2/V3 payload sheds 229.2/173.0/168.0
tokens and the account-v3 amortisation sheds 170.9/202.3/202.3, summing to
the measured gains 400.1 (4.93$\times$), 375.3 (4.09$\times$) and 370.3
(4.05$\times$); the cached/prompt ratio is 80.4\% (3{,}259/4{,}054) at
qwen14b and 80.6\% (3{,}745/4{,}648) at the 7b families.

\paragraph{A falsified independence hypothesis, published as such.} The
oracle's inter-family independence hypothesis (an open-weights family
regenerates the constants the border family cannot) was tested at the second
serving and refuted: across the two open-weights families (qwen14b the
principal run, qwen7b the verification replay), 0 of 128 cryptographic
constants regenerate; the oracle vectors pass 6/18 and 4/18 respectively;
what the families recite is the memorised public RFC digests and the IV,
nothing else. The hypothesis is falsified at replay and published as a clean
negative result --- the oracle's circularity is named and measured, exactly
as the governance discipline requires.

"""

# ---------------------------------------------------------------------------
# Le renvoi aux annexes (à la place de la zone annexes, dans le noyau)
# ---------------------------------------------------------------------------
RENOI_ANNEXES = r"""% ===================================================================
\section*{Historical annexes: the separate companion piece}\label{sec:annexes-piece}
\addcontentsline{toc}{section}{Historical annexes: the separate companion piece}
\noindent The extended results programmes (the v0.11.0, v0.14.0 and
v0.15.0 programmes), the generated evidence tables, the optimisation
journal (``distance to the floor''), the post-edition notes (v0.25.0
through v0.37.0) and the frozen edition changelog live in the separate
companion piece \code{TRIADE\_annexes\_v0.38.0.pdf}, delivered beside this
core. No measured value is dropped by that move: every value of the full
edition v0.37.0 (DOI 10.5281/zenodo.24810408) lives either in this core or
in the companion piece, and this core is a strict subset of it --- the
value gate of the core edition verifies both directions, and no status is
re-aimed, softened or dressed by the restructure.

"""

# ---------------------------------------------------------------------------
# L'entête de commentaires de l'édition v0.38.0 (le patron du projet)
# ---------------------------------------------------------------------------
BLOC_ENTETE = r"""% =====================================================================
%  TRIADE — édition académique v0.38.0 (LE NOYAU COMPACT — l'éditorial de
%  la vague 34, le prompt D) : le manuscrit réduit à son cœur IMRAD — les
%  annexes historiques (les programmes étendus, les tables engendrées, le
%  journal OPT, les notes post-édition, le changelog gelé) PORTÉES À LA
%  PIÈCE COMPAGNE TRIADE_annexes_v0.38.0.pdf. La base : le source à l'état
%  v0.34.0 PORTÉ à l'état v0.37.0 [la section Results § 3.7 de la vague 32
%  rédigée de la pièce PDF, la table trois-bras ENGENDRÉE PAR SCRIPT de
%  table-trois-bras.json, la table des statuts portée aux trois lignes
%  nouvelles et à l'addendum daté ProVerif] — AUCUNE valeur mesurée perdue,
%  AUCUN statut habillé : le noyau est un SOUS-ENSEMBLE STRICT de la
%  v0.37.0 (DOI 10.5281/zenodo.24810408) et toute valeur de la v0.37.0 vit
%  dans le noyau OU aux annexes — la porte des valeurs vérifie les deux
%  sens (le diff nul attendu).
"""


def couper_annexes(texte):
    """Sépare le cœur et la zone annexes (de \\appendix à \\bibliography)."""
    i = texte.index("\n\\appendix\n")
    j = texte.index("\n\\bibliography{refs}")
    coeur = texte[:i]
    annexes = texte[i + len("\n\\appendix\n"):j]
    fin = texte[j:]
    return coeur, annexes, fin


def construire_noyau():
    src = SRC.read_text(encoding="utf-8")
    coeur, annexes, fin = couper_annexes(src)

    # 1) l'entête de commentaires : le bloc v0.38.0 au sommet (le patron)
    lignes = coeur.split("\n")
    # le fichier commence par % ===== puis le bloc v0.34.0 : insérer après la
    # première ligne de séparation
    assert lignes[0].startswith("% ==="), "l'entête du source est inattendue"
    coeur = "\n".join([lignes[0]] + [BLOC_ENTETE] + lignes[1:])

    # 2) le préambule : la version v0.38.0 (fancyhead, pdftitle, date)
    coeur = coeur.replace(
        "TRIADE: Enabling LLM Agents to Write Native Code by Hand Under "
        "Signed-Intent Governance (Academic Edition v0.34.0)",
        "TRIADE: Enabling LLM Agents to Write Native Code by Hand Under "
        "Signed-Intent Governance (Academic Edition v0.38.0 — the Core)")
    coeur = coeur.replace(
        "\\fancyhead[L]{\\small\\itshape TRIADE — academic edition v0.34.0}",
        "\\fancyhead[L]{\\small\\itshape TRIADE — academic edition v0.38.0 "
        "(the core)}")
    coeur = coeur.replace(
        "\\date{1 December 2026 $\\cdot$ Academic edition v0.34.0}",
        "\\date{4 December 2026 $\\cdot$ Academic edition v0.38.0 (the core)}")

    # 3) la table des statuts : la version portée v0.38.0
    coeur = coeur.replace("\\input{donnees/statuts_v230.tex}",
                          "\\input{donnees/statuts_v238.tex}")
    assert "statuts_v238" in coeur, "l'input des statuts n'a pas suivi"

    # 4) la section Results § 3.7 : insérée avant la Discussion
    ancre = "\\section{Discussion}\\label{sec:discussion}"
    assert ancre in coeur, "l'ancre Discussion est introuvable"
    coeur = coeur.replace(ancre, SECTION_37 + "\n" + ancre)

    # 5) le renvoi aux annexes (à la place de la zone annexes)
    coeur = coeur + "\n" + RENOI_ANNEXES + "\n"

    # 6) la bibliographie conservée (le cœur cite ses références)
    coeur = coeur + fin

    sortie = ICI / "sources/noyau.tex"
    sortie.write_text(coeur, encoding="utf-8")
    return sortie, annexes


NOTE_D9 = r"""\subsection{Post-edition note (v0.37.0): the wave-32 campaigns enter the
Results}

This edition carries the four wave-32 results into the IMRAD core
(§\ref{sec:vague32}): the three-arm baseline (T 7/7, C 7/7, S 1/7 --- the
table generated by script from \code{table-trois-bras.json}, the six named
escapes, the D207 stop, the 3.6--4.6$\times$ cost, Fisher $p = 0.0047$ with
the self-declared-green reserve), the bare-metal AES miss
(4.92$\times$/4.90$\times$ --- the target missed, never dressed) beside the
held schedule target (1.03$\times$/1.04$\times$, the llvm-mca prediction
confirmed both ways), the closed cost target at three families
(101.7/121.6/121.3 at account v3, the refactured reading and the earlier
miss published beside), and the falsified oracle-independence hypothesis
(0/128 at both families, a clean negative). No measured value changed and
no target re-aimed; the three-arm table is the only generated table and
recomposes from its piece byte-exactly.

"""

ENTREE_CHANGELOG_370 = r"""\item v0.37.0 (4 Dec 2026) --- the wave-32 edition: the three-arm baseline (T 7/7, C 7/7, S 1/7, the named escapes, Fisher $p = 0.0047$), bare metal (AES missed 4.92$\times$, schedule held 1.03$\times$, llvm-mca confirmed), the cost target closed at three families (101.7/121.6/121.3, the refactured and the earlier miss beside), the falsified oracle-independence hypothesis (0/128).
"""

ENTREE_CHANGELOG_380 = r"""\item v0.38.0 (4 Dec 2026) --- the core edition (the wave-34 editorial): the manuscript reduced to its IMRAD core, the historical annexes (the extended results programmes, the generated tables, the optimisation journal, the post-edition notes, this frozen changelog) moved to the separate companion piece \code{TRIADE\_annexes\_v0.38.0.pdf}; the wave-32 results carried in the core (§\ref{sec:vague32}); no measured value lost, none gained, no target re-aimed --- the core is a strict subset of v0.37.0, the value gate verifies both directions.
"""

PREAMBULE_ANNEXES = r"""\documentclass[10pt,a4paper]{article}
\usepackage{fontspec}
\setmainfont{Liberation Serif}
\usepackage[french,english]{babel}
\usepackage{amsmath,amssymb}
\usepackage{geometry}
\usepackage{graphicx}
\usepackage{xcolor}
\definecolor{liaison}{RGB}{0,62,114}
\usepackage{booktabs}
\usepackage{tabularx}
\usepackage{longtable}
\usepackage{enumitem}
\setlist{noitemsep,topsep=2pt,leftmargin=*}
\usepackage{microtype}
\usepackage{url}
\usepackage[numbers,sort&compress]{natbib}
\usepackage{xr}
\externaldocument{noyau}
\usepackage{fancyhdr}
\usepackage[colorlinks=true, linkcolor=liaison, citecolor=liaison,
            urlcolor=liaison, unicode=true,
            pdftitle={TRIADE: historical annexes to the academic edition v0.38.0 (the core)},
            pdfauthor={Alexis Lopez}]{hyperref}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\small\itshape TRIADE — academic edition v0.38.0 (the core) — historical annexes}
\fancyhead[R]{\small\thepage}
\renewcommand{\headrulewidth}{0.3pt}

\newcommand{\code}[1]{\texttt{\small #1}}
\newcommand{\RQ}[1]{\textbf{RQ#1}}

\input{donnees/macros_v230}

\title{\textbf{TRIADE: historical annexes to the academic edition v0.38.0
(the core)\\
\large The extended results programmes, the generated evidence tables, the
optimisation journal, the post-edition notes and the frozen changelog ---
the companion piece to the IMRAD core}}
\author{Alexis Lopez\thanks{Independent researcher; corresponding author.
Project repository: \code{alexisfrlopez-debug/triade} (GitHub mirror).}}
\date{4 December 2026 $\cdot$ Academic edition v0.38.0 (the core) — annexes}

\begin{document}
\maketitle
\thispagestyle{fancy}

\noindent These annexes are the companion piece to the IMRAD core
(\code{TRIADE\_manuscrit\_noyau\_v0.38.0.pdf}): the historical annexes the
core edition moved out of the manuscript proper. Every measured value they
carry is unchanged from the full edition v0.37.0 (DOI
10.5281/zenodo.24810408); together, the core and this piece carry every
value of that edition --- none dropped, none gained.

\appendix

"""


def construire_annexes(annexes):
    # 1) la note D.9 (v0.37.0) : insérée après la note D.8 (v0.34.0)
    ancre_d8_fin = None
    m = re.search(
        r"(\\subsection\{Post-edition note \(v0\.34\.0\): the wave-30 "
        r"campaigns enter the Results\}.*?)(\n\n\\subsection)",
        annexes, re.S)
    assert m, "la note D.8 (v0.34.0) est introuvable aux annexes"
    annexes = annexes[:m.end(1)] + "\n\n" + NOTE_D9 + annexes[m.end(1):]

    # 2) les entrées changelog v0.37.0 et v0.38.0 : À LA FIN de la liste —
    #    la convention C8 du linter (l'ordre chronologique CROISSANT : la
    #    correction v0.36.0 de la classe C8), la dernière entrée d'antan
    #    étant v0.34.0 (1 Dec 2026)
    m = re.search(r"(\\item v0\.34\.0 \(1 Dec 2026\)[^\n]*\n)", annexes)
    assert m, "l'entrée v0.34.0 du changelog est introuvable"
    insert = ENTREE_CHANGELOG_370 + ENTREE_CHANGELOG_380
    annexes = annexes[:m.end(1)] + insert + annexes[m.end(1):]

    # 3) le préambule propre + la fin
    sortie = ICI / "sources/annexes.tex"
    texte = PREAMBULE_ANNEXES + "\n" + annexes + "\n\n\\end{document}\n"
    sortie.write_text(texte, encoding="utf-8")
    return sortie


if __name__ == "__main__":
    n, a = construire_noyau()
    print("Le noyau construit :", n)
    b = construire_annexes(a)
    print("Les annexes construites :", b)
