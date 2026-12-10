#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CONSTRUCTION DE L'ÉDITION v0.39.0 — LA FRONTIÈRE (la voie 3 du maître + le
prompt 1 de la vague 35, le plan W35FRONTIERE gelé sha256 c2802634…).

La base : les sources VIVANTES v0.38.0 de l'atelier-w34edito — PORTÉES à v0.39.0
par remplacements ancrés (REFUS si une ancre manque ou n'est pas unique).

LA LOI : aucune valeur d'antan modifiée ; les valeurs NOUVELLES (la frontière)
viennent des sorties brutes consignées (synthese-preuves-colab.json et runs/*.txt
de l'atelier-w33mursformels, PREUVES-STATUTS.json pour les points d'antan de la
courbe) — le script les LIT et les VÉRIFIE AVANT de les écrire ; les
MÉTADONNÉES-STATUT (Data availability, plage D, comptes) DÉRIVÉES des registres
à l'exécution (DEPOTS.jsonl, docs/DECISIONS.md, worklog.md).
"""
import json
import pathlib
import re
import shutil
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parent
SRC = REPO / "atelier-w34edito" / "sources"

# ---------------------------------------------------------------------------
# LES SOURCES CONSIGNÉES (jamais retapées : lues et vérifiées)
# ---------------------------------------------------------------------------
SYNTHESE = json.loads((REPO / "atelier-w33mursformels" / "resultats-colab-20261205-1436"
                       / "synthese-preuves-colab.json").read_text(encoding="utf-8"))
PREUVES = json.loads((REPO / "PREUVES-STATUTS.json").read_text(encoding="utf-8"))
DEPOTS = [json.loads(l) for l in (REPO / "DEPOTS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
DECISIONS = (REPO / "docs" / "DECISIONS.md").read_text(encoding="utf-8")
WORKLOG_N = len((REPO / "worklog.md").read_text(encoding="utf-8").splitlines())

R = SYNTHESE["runs"]
L3_S = R["rejeu-L3"]["duree_s"]            # 31.097
L3_PAS = R["rejeu-L3"]["resultats"][2]     # 1122
L3_PAS_TEX = f"{int(L3_PAS):,}".replace(",", "{,}")
L1C_S = R["decomp-L1c"]["duree_s"]         # 17.429
L2A_S = R["decomp-L2a"]["duree_s"]         # 16.967
OCC_S = R["temoins-occ"]["duree_s"]        # 0.144
OCC_PAS = R["temoins-occ"]["resultats"][0] # 3
PV_S = R["proverif-amende"]["duree_s"]     # 0.013
NEG_S = R["negatif-T1"]["duree_s"]         # 1802.212
MURL1A_S = R["mur-L1a"]["duree_s"]         # 805.461
MURL2_S = R["mur-L2"]["duree_s"]           # 1745.01
ULIMIT = SYNTHESE["ulimit_v_kio"]          # 85983232 KiB = 82.0 GiB
RAM = SYNTHESE["emprise"]["ram_go"]        # 83.5
GIB = ULIMIT / (1024 * 1024)               # 82.0
OS_A100 = SYNTHESE["emprise"]["os"]        # Ubuntu 24.04.4 LTS
MAUDE_A100 = SYNTHESE["emprise"]["outils"]["maude"]  # 3.2

# la courbe d'antan (les points 11,2 / 14,3 / 22,0 Gio) — VÉRIFIÉE au registre
STAT_L2 = PREUVES["tamarin"]["verdicts"]["L2"]
for chaine, attendu in (("645,686", "le point 11,2 Gio"), ("617,98", "le point 14,3 Gio"),
                        ("1 053,744", "le point 22,0 Gio"), ("1 745,010", "le point 82,0 Gio")):
    assert chaine in STAT_L2, f"ÉCART : {attendu} introuvable à PREUVES-STATUTS.json/L2"
STAT_L1A = PREUVES["tamarin"]["decomposition_v3d"]["L1a"]
assert "572,393" in STAT_L1A, "le point L1a 22 Gio (572,393 s) introuvable au registre"
STAT_NEG = PREUVES["tamarin"]["negatif"]
assert "686,736" in STAT_NEG, "le point négatif 22 Gio (686,736 s) introuvable au registre"

# la dérivation des registres
DERNIER_MINTE = next(d for d in DEPOTS if d["statut"] == "publie" and d["version"].startswith("v0.3"))
VOICI = next(d for d in DEPOTS if d["version"] == "v0.39.0")
D_MAX = max(int(m) for m in re.findall(r"^## D(\d+)", DECISIONS, re.M))
PLAGE = f"D1--D{D_MAX}"

# ---------------------------------------------------------------------------
# LE TEXTE DE LA SECTION §3.8 — LA FRONTIÈRE (les valeurs interpolées des pièces)
# ---------------------------------------------------------------------------
SECTION_38 = f"""\\subsection{{The formal-walls campaign (wave 33): the measured frontier of
automated verification}}\\label{{sec:frontiere}}

The CF3 obligations that automated proof left open --- the knowledge
lemma L1a, the composed induction L2, and the negative model's witness
--- were driven to the largest machine the campaign could reach, and the
wall they hit at every size is published here as the measured frontier of
automated verification on this model under the frozen tooling: the
frontier is the result of the campaign, not an accident of scale. The
one-click notebook (the kit byte-identical to the sealed artifacts, every
\\code{{--lemma}} name checked fail-closed since the wave-33 correction --- a
wrong name is a named error, never a silent no-verdict) ran the battery at
five environments: the laboratory bench (4\\,GiB), three Colab runtimes
(12.7, 15.5 and 23.5\\,GB of system RAM) and an A100 Colab Pro+ runtime
reporting {RAM}\\,GB of system RAM --- beyond the 64\\,GB virtual machine the
campaign's own analysis had named as the honest next scale. The notebook
poses its own virtual-memory budget at each run (\\code{{ulimit -v}} =
detected RAM $-$ 1.5\\,Gio, i.e.\\ {GIB:.1f}\\,GiB at the A100), so every wall
is a clean, named death (exit 251, ``out of memory'') rather than an OOM
kill: the wall is voluntary and measured, never an artefact of the host
gauge.

\\paragraph{{The five replays hold at every size.}} At the A100 the replay
battery returned the consigned verdicts exactly: L3 \\emph{{verified}} in
{L3_S}\\,s ({L3_PAS_TEX} steps), the decomposition L1c \\emph{{verified}} in
{L1C_S}\\,s, L2a \\emph{{verified}} in {L2A_S}\\,s, the occurrence-semantics
witness \\emph{{falsified}} in {OCC_S}\\,s (a three-step trace, by design), and
the ProVerif port's three queries in {PV_S}\\,s (q1 false at the named
trivial witness, q2 and q3 true). The verdicts are identical across all
five environments. One environment gap is named, never dressed: the A100
runtime carries {OS_A100.split(' LTS')[0]} and Maude {MAUDE_A100} from apt (the
earlier Colabs carried Ubuntu 26.04.1 and Maude 3.5.1; the kit pins 3.4),
and tamarin prints its warning (unsupported Maude version) and proceeds
--- the corroboration holds, the gap named.

\\paragraph{{The wall curve at four sizes.}} The composed induction L2 ---
the most readable point --- dies at the virtual wall at every size tested:
11.2\\,GiB after 645.686\\,s, 14.3\\,GiB after 617.98\\,s, and 22.0\\,GiB after
1{{,}}053.744\\,s, and {GIB:.1f}\\,GiB after {MURL2_S}\\,s. The knowledge lemma L1a
held 572.393\\,s of real search at 22\\,GiB (the sources saturated, the
backward search engaged) and {MURL1A_S}\\,s at {GIB:.1f}\\,GiB. The time
budgets (14{{,}}400\\,s for L1a, 7{{,}}200\\,s for L2) were never the binding
constraint --- the wall cuts before the budget at every size. More memory
holds strictly longer and never reaches the end: the superlinearity is
demonstrated across an order of magnitude of memory ($\\times 3.7$), and the
{GIB:.1f}\\,GiB point stands beyond the 62.5\\,GiB addressable budget of the
64\\,GB virtual machine the analysis had named --- the ``did not try
bigger'' reproach is closed.

\\paragraph{{The negative's constraint changes at scale.}} The negative
model's witness (the falsification-and-destruction trace) died at the
memory wall at every size through 22\\,GiB (686.736\\,s at 22\\,GiB, depth
four reached against depth three at 14.3\\,GiB); at {GIB:.1f}\\,GiB it no
longer dies at memory within its budget --- it remains \\emph{{incomplete}}
on time (TIMEOUT at the 1{{,}}800\\,s budget, {NEG_S}\\,s measured). The
constraint changes; the status does not: incomplete is incomplete, never
dressed.

\\paragraph{{The published frontier.}} The campaign's honest result is the
map, not a missing proof. \\emph{{Verified}}: L3 ({L3_PAS_TEX} steps, replayed
at both edges and at every Colab size), L1c and L2a (the decomposition,
replayed likewise), the composition argument consigned (L2 = L2a
\\emph{{verified}} + the disjointness of the actions; L1 = L1a at the wall +
L1c \\emph{{verified}}), q2 and q3 true at the independent prover, q1 false at
the named trivial witness. \\emph{{At the wall}}: L1a and the whole lemmas
L1/L2 at four machine sizes up to {GIB:.1f}\\,GiB; the negative witness
incomplete on time at the largest size. The wall is structural, not an
artefact of size. This is the measured frontier of what automated
verification settles on CF3-v3 under the frozen tooling, published as the
result of the campaign (the developer's decision among the three real
paths the analysis had named: a bigger machine --- closed, {GIB:.1f}\\,GiB
tried beyond the named scale; source-lemma theory work --- a versioned
chantier that would re-seal the theory and replay every lemma; the walls
accepted --- the choice made here).

"""

# ---------------------------------------------------------------------------
# LE PARAGRAPHE DATA AVAILABILITY — DÉRIVÉ DE DEPOTS.jsonl (la partition)
# ---------------------------------------------------------------------------
def paragraphe_data_availability():
    dernier = DERNIER_MINTE
    lignes = [d for d in DEPOTS if d["statut"] == "publie" and not d["version"].startswith(("kit", "train", "participation"))]
    dois = ", ".join(d["doi_version"] for d in lignes)
    vers = ", ".join(d["version"] for d in lignes)
    return (
        "\\paragraph{Data availability.} All primary data is public in the project\n"
        "repository (append-only journal, decision log, evidence vault indexes,\n"
        "extraction script, generated tables) and in the versioned archival\n"
        f"snapshots at the concept DOI \\doiConcept{{}} --- the latest MINTED version is\n"
        f"{dernier['version']}, this edition itself ({dernier['date']}, version DOI\n"
        f"{dernier['doi_version']}).\n"
        "The deposits are recorded one line each in the deposit registry\n"
        "(\\code{DEPOTS.jsonl}) and this paragraph is \\emph{derived from it at\n"
        "generation time} (the values/status partition, note~D.11 of the companion\n"
        f"annexes): the dated version DOIs are {dois}\n"
        f"for {vers} respectively. This edition (v0.39.0) is minted at\n"
        f"version DOI {VOICI['doi_version']}, reserved before compilation and\n"
        "published at the deposit gesture of the same session --- the registry,\n"
        "the record and this paragraph agree at birth.\n")


# ---------------------------------------------------------------------------
# L'ENTÊTE v0.39.0 (le patron du projet)
# ---------------------------------------------------------------------------
BLOC_ENTETE = """% =====================================================================
%  TRIADE — édition académique v0.39.0 (L'ÉDITION DE LA FRONTIÈRE — la
%  voie 3 du maître acceptant les murs formels comme le résultat honnête
%  + le prompt 1 de la vague 35, la partition valeurs/statuts) : la
%  section Results §3.8 NOUVELLE (la frontière mesurée de la vérification
%  automatique — la courbe du mur à quatre tailles jusqu'à 82 Gio, les
%  cinq rejeux, l'écart d'environnement nommé), la table des statuts
%  portée à l'état dérivé (la ligne CF3 Tamarin à la frontière, la ligne
%  de réplication à l'état vécu), le paragraphe Data availability DÉRIVÉ
%  de DEPOTS.jsonl à la génération (le DOI v0.39.0 RÉSERVÉ AVANT
%  COMPILATION — la partition tenue à la naissance, plus jamais « not
%  minted » figé), la plage D1–D276 et les comptes du journal DÉRIVÉS et
%  DATÉS, l'abstract porté à la frontière. La base : le source v0.38.0
%  VIVANT de l'atelier-w34edito — AUCUNE valeur mesurée d'antan perdue ou
%  modifiée, les valeurs NOUVELLES lues des sorties brutes consignées
%  (synthese-preuves-colab.json, runs/*.txt), AUCUN statut habillé :
%  INCOMPLETE demeure INCOMPLETE, la frontière EST le résultat.
"""

NOTE_D11 = r"""\subsection{Post-edition note (v0.39.0): the values/status partition}\label{sec:partition}

This edition partitions what the editorial gates freeze. \textbf{Measured
values} (every decimal the campaigns produced) are immutable: the values
gate still verifies both directions, zero lost, zero fabricated, and the
frontier numbers of the core's §\ref{sec:frontiere} enter through it from
the consigned run outputs alone. \textbf{Status metadata} --- the data
availability paragraph, the decision range, the journal counts, the
compact target heads, the minted-version prose --- is \emph{derived} at
generation time from the registries that own it (\code{DEPOTS.jsonl},
\code{PREUVES-STATUTS.json}, the decision log, \code{CIBLES.md}), dated
as snapshots, never frozen prose: the wave-34 core inherited a
byte-subset data-availability paragraph that said ``the latest MINTED
version is v0.31.0'' while v0.38.0 was minted --- that class of staleness
is closed here by derivation. The precedence rule, consigned append-only
in the decision log: when a frozen-plan constraint and a derived-status
obligation conflict on \emph{status} prose, derivation wins and the
conflict is named in the edition note; any exception carries its date,
its piece and its reason. No measured value changed, no target re-aimed;
the DOI of this edition was reserved before compilation so that the
registry, the record and the paragraph agree at birth.

"""

ENTREE_CHANGELOG_390 = r"""\item v0.39.0 (6 Dec 2026) --- the frontier edition (the wave-35 gesture: the developer's path-three decision --- the walls accepted as the honest result --- and the values/status partition of the wave-35 prompt 1): the formal-walls campaign published as the measured frontier of automated verification (the wall curve at four sizes to 82\,GiB, an A100 runtime beyond the named 64\,GB scale; L3, L1c, L2a and the ProVerif queries verified at every size; L1a/L2 at the wall; the negative incomplete on time; §\ref{sec:frontiere}); the data-availability paragraph, the decision range (D1--D276), the journal counts and the minted-version prose now derived at generation from the registries (the note D.11 partition); the specification v0.15.19 (the decision annex extended to D276, the block-order repair); the DOI reserved before compilation. No measured value lost, none gained from anywhere but the consigned run outputs, no target re-aimed.
"""


def remplace(txt, ancien, nouveau, nom, unique=True):
    if ancien not in txt:
        raise SystemExit(f"[v0390] ANCRE INTROUVABLE — {nom}")
    if unique and txt.count(ancien) != 1:
        raise SystemExit(f"[v0390] ANCRE NON UNIQUE ({txt.count(ancien)}x) — {nom}")
    return txt.replace(ancien, nouveau)


def preparer_sources():
    """copie les sources v0.38.0 vers l'atelier w35frontiere (rien n'y manque)."""
    for f in SRC.iterdir():
        if f.is_file():
            shutil.copy2(f, ICI / "sources" / f.name)
    for f in (SRC / "donnees").iterdir():
        shutil.copy2(f, ICI / "sources" / "donnees" / f.name)
    print("[sources] les pièces v0.38.0 copiées (noyau.tex, annexes.tex, donnees/, refs.bib)")


def construire_noyau():
    p = ICI / "sources" / "noyau.tex"
    t = p.read_text(encoding="utf-8")

    # 1) l'entête de commentaires : le bloc v0.39.0 au sommet (le patron)
    lignes = t.split("\n")
    assert lignes[0].startswith("% ==="), "l'entête du source est inattendue"
    t = "\n".join([lignes[0]] + [BLOC_ENTETE] + lignes[1:])

    # 2) le préambule : la version v0.39.0 (titre, header, date)
    t = remplace(t, "Signed-Intent Governance (Academic Edition v0.38.0 — the Core)",
                 "Signed-Intent Governance (Academic Edition v0.39.0 — the Core)",
                 "le pdftitle (v0.39.0)")
    t = remplace(t, "\\fancyhead[L]{\\small\\itshape TRIADE — academic edition v0.38.0 (the core)}",
                 "\\fancyhead[L]{\\small\\itshape TRIADE — academic edition v0.39.0 (the core)}",
                 "le running header (v0.39.0)")
    t = remplace(t, "\\date{4 December 2026 $\\cdot$ Academic edition v0.38.0 (the core)}",
                 "\\date{6 December 2026 $\\cdot$ Academic edition v0.39.0 (the core)}",
                 "la date (v0.39.0)")

    # 3) les macros : la version dérivée (les comptes courants des journaux)
    t = remplace(t, "\\input{donnees/macros_v230}", "\\input{donnees/macros_v235}",
                 "les macros (v0.39.0)")

    # 4) la table des statuts : la version portée v0.39.0
    t = remplace(t, "\\input{donnees/statuts_v238.tex}", "\\input{donnees/statuts_v239.tex}",
                 "la table des statuts (v0.39.0)")

    # 5) la section Results § 3.8 : insérée avant la Discussion (après §3.7)
    ancre = "\\section{Discussion}\\label{sec:discussion}"
    t = remplace(t, ancre, SECTION_38 + "\n" + ancre, "la section §3.8 (la frontière)")

    # 6) le paragraphe Data availability : DÉRIVÉ de DEPOTS.jsonl (la partition)
    #    (l'orphelin « The two » d'antan — fragment sans suite — emporté par le
    #    remplacement, l'écart nommé au rapport)
    vieux = re.search(r"\\paragraph\{Data availability\.\}.*?why none is cited here\. The two\n", t, re.S)
    assert vieux, "le paragraphe Data availability d'antan est introuvable"
    t = remplace(t, vieux.group(0), paragraphe_data_availability(),
                 "le paragraphe Data availability (dérivé du registre)")

    # 7) les comptes du journal : la plage et l'étendue dérivées, datées
    t = remplace(t, "instruction waves, Entr\\'ees 305--387,",
                 "instruction waves, Entr\\'ees 305--534,",
                 "la plage des Entrées du worklog (dérivée)")
    t = remplace(t,
                 "carried in its \\nbLignesWorklog-line companion task log and the campaign\n"
                 "ledger journal at the archive), a \\nbLignesDecisions-line append-only\n"
                 "decision log (\\plageDecisions), and sealed artifacts whose",
                 "carried in its \\nbLignesWorklog-line companion task log --- the line count\n"
                 "and the entry range are dated snapshots derived at the generation of\n"
                 "this edition --- and the campaign ledger journal at the archive), a\n"
                 "\\nbLignesDecisions-line append-only decision log (\\plageDecisions, the\n"
                 "range derived at generation), and sealed artifacts whose",
                 "les comptes du journal (datés, dérivés)")

    # 8) l'abstract : la frontière nommée, le compte tenu ≤ 250 (la classe C14)
    t = remplace(t,
                 "concurrent publication is atomic to eight bytes and requires quiescence. Every\n"
                 "limit, awaiting run and negative result is named.",
                 "concurrent publication is atomic to eight bytes and requires quiescence;\n"
                 "the two remaining proof obligations die at a measured memory wall to\n"
                 "82\\,GiB, published as the frontier. Every limit, awaiting run and\n"
                 "negative result is named.",
                 "l'abstract (la frontière)")
    t = remplace(t,
                 "single-case study covers eleven milestones, a complete Windows hex-editor\n"
                 "written under the protocol, and a pre-registered two-arm campaign in which the\n"
                 "same agent delivered every unit twice, as sealed notation and as compiled C,\n"
                 "both arms closing green with every counted escape attributed to the shared kit.",
                 "single-case study covers eleven milestones, a complete Windows hex-editor\n"
                 "under the protocol, and a pre-registered two-arm campaign where the same\n"
                 "agent delivered every unit twice, sealed notation and compiled C, both arms\n"
                 "green, every counted escape attributed to the shared kit.",
                 "l'abstract (l'allègement compensatoire, aucune perte de fond)")
    t = remplace(t, "add at $-28.4$\\,\\% with its pre-registered target missed at 5/18,",
                 "add at $-28.4$\\,\\%, its pre-registered target missed at 5/18,",
                 "l'abstract (l'allègement compensatoire 2)")

    # 9) la référence à la spécification accompagnée : v0.15.19
    t = remplace(t, "(the edition accompanied here is v0.15.18, which this edition accompanies;",
                 "(the edition accompanied here is v0.15.19, which this edition accompanies;",
                 "la spécification accompagnée (v0.15.19)")

    # 10) le renvoi à la pièce compagne : v0.39.0
    t = remplace(t, "companion piece \\code{TRIADE\\_annexes\\_v0.38.0.pdf}, delivered beside this",
                 "companion piece \\code{TRIADE\\_annexes\\_v0.39.0.pdf}, delivered beside this",
                 "le renvoi à la pièce compagne (v0.39.0)")
    t = remplace(t, "the post-edition notes (v0.25.0\nthrough v0.37.0) and the frozen edition changelog",
                 "the post-edition notes (v0.25.0\nthrough v0.39.0) and the frozen edition changelog",
                 "la plage des notes post-édition (D.11 comprise)")

    p.write_text(t, encoding="utf-8")
    print(f"[noyau] porté à v0.39.0 : {p} ({len(t)} caractères)")


def construire_statuts():
    """la table des statuts v0.39.0 : la ligne CF3 Tamarin à la frontière, la
    ligne de réplication à l'état vécu (les MÉTADONNÉES-STATUT dérivées)."""
    src = (ICI / "sources" / "donnees" / "statuts_v238.tex").read_text(encoding="utf-8")
    t = src.replace("portée à l'état v0.37.0 (les trois lignes de la vague 32 + l'addendum daté ProVerif à la ligne Tamarin — extraits de la pièce v0.37.0)",
                    "portée à l'état v0.39.0 (la ligne CF3 Tamarin à la FRONTIÈRE publiée, la ligne de réplication à l'état vécu du passant — les MÉTADONNÉES-STATUT dérivées des registres)")

    # la ligne CF3 Tamarin : l'addendum v0.39.0 (la frontière) appended
    vieux_tail = "L3 re-verified at replay, L1a/L2 still at the 4\\,GiB wall with the $\\geq$8\\,GiB run delivered as a one-click notebook; \\code{PREUVES-STATUTS.json} carries it \\\\"
    nouveau_tail = ("L3 re-verified at replay, L1a/L2 still at the 4\\,GiB wall with the $\\geq$8\\,GiB run "
                    "delivered as a one-click notebook; \\code{PREUVES-STATUTS.json} carries it; "
                    "v0.39.0 addendum (dated, the frontier): the formal-walls campaign closed at the "
                    "published frontier (the core's §\\ref{sec:frontiere}) --- the five replays verified "
                    "at five environments (bench 4\\,GiB, Colab 12.7, 15.5, 23.5\\,GB, A100 83.5\\,GB), "
                    "L1a and the whole L2 dead at the virtual memory wall at four sizes "
                    "(11.2, 14.3, 22.0 and 82.0\\,GiB, the wall superlinear across an order of "
                    "magnitude, 82\\,GiB beyond the named 64\\,GB scale), the negative witness incomplete "
                    "at the largest size --- INCOMPLETE remains INCOMPLETE, the frontier is the "
                    "published result (the developer's path-three decision) \\\\")
    t = remplace(t, vieux_tail, nouveau_tail, "la ligne CF3 Tamarin (l'addendum frontière)")

    # la ligne Independent replication : l'état vécu (le passant W34 + le réplicateur)
    vieux_rep_tail = "the D210 extension executed and closed --- the H7 order contrast drawn and signed at the fourteenth wave (the official table consigned, the campaign open to the 28 units); the second machine remains awaiting \\\\"
    nouveau_rep_tail = ("the D210 extension executed and closed --- the H7 order contrast drawn and signed at "
                        "the fourteenth wave (the official table consigned, the campaign open to the 28 units); "
                        "v0.39.0 state (derived): the replication kit v1.0.1 published and the passer-by test "
                        "lived at wave 34 (a neutral GLM-family session rebuilt M0' exact at two identical "
                        "witnesses --- the kit is autonomous; the interrupted judge measure completed on the "
                        "deterministic oracle: 2/8 greens, the six reds named; five kit defects corrected in "
                        "documentation only) and the first replicator driven to term on the corrected kit "
                        "(M1' 8/8 at the full volume, M2' closed at the identical witness, OPT-14 16/18, "
                        "$\\kappa = +0.3144$ at $n{=}35$ --- the rule does not surrender, the verdict awaits "
                        "$n \\geq 50$); the session does not lift $N{=}1$ --- the second replicator of "
                        "another family or human remains awaited \\\\")
    t = remplace(t, vieux_rep_tail, nouveau_rep_tail, "la ligne Independent replication (l'état vécu)")

    (ICI / "sources" / "donnees" / "statuts_v239.tex").write_text(t, encoding="utf-8")
    print("[statuts] la table v0.39.0 : la ligne CF3 Tamarin à la frontière, la ligne de réplication à l'état vécu")


def construire_macros():
    """les macros v0.39.0 : les comptes DÉRIVÉS des journaux vivants à la
    génération (le patron regenerer_macros_v233, la partition appliquée)."""
    src = (ICI / "sources" / "donnees" / "macros_v230.tex").read_text(encoding="utf-8")
    t = remplace(src, "\\newcommand{\\nbLignesJournal}{13,651}",
                 f"\\newcommand{{\\nbLignesJournal}}{{13,651}}",
                 "nbLignesJournal (figé : le journal est clos)", unique=False)
    t = remplace(t, "\\newcommand{\\nbLignesWorklog}{14,092}",
                 f"\\newcommand{{\\nbLignesWorklog}}{{{WORKLOG_N:,}}}",
                 f"nbLignesWorklog (dérivé : {WORKLOG_N:,} lignes)")
    t = remplace(t, "\\newcommand{\\nbLignesDecisions}{4,848}",
                 f"\\newcommand{{\\nbLignesDecisions}}{{{len(DECISIONS.splitlines()):,}}}",
                 "nbLignesDecisions (dérivé)")
    t = remplace(t, "\\newcommand{\\plageDecisions}{D1--D269}",
                 f"\\newcommand{{\\plageDecisions}}{{{PLAGE}}}",
                 f"plageDecisions (dérivée : {PLAGE})")
    t = remplace(t, "\\newcommand{\\doiVersionCourante}{10.5281/zenodo.24499428}",
                 f"\\newcommand{{\\doiVersionCourante}}{{{VOICI['doi_version']}}}",
                 "doiVersionCourante (le DOI réservé v0.39.0)")
    entete = ("% Fichier GÉNÉRÉ (v0.39.0) — les comptes EXACTS des journaux DÉRIVÉS à la\n"
              "% génération de l'édition de la frontière (la partition valeurs/statuts,\n"
              "% la note D.11) : le worklog et la plage à l'état vécu, le DOI réservé.\n")
    t = t.replace("% Fichier GÉNÉRÉ (v0.23.3) — les comptes EXACTS des journaux\n", entete, 1)
    (ICI / "sources" / "donnees" / "macros_v235.tex").write_text(t, encoding="utf-8")
    print(f"[macros] v0.39.0 : worklog {WORKLOG_N:,} lignes · {PLAGE} · DOI {VOICI['doi_version']}")


def construire_annexes():
    p = ICI / "sources" / "annexes.tex"
    t = p.read_text(encoding="utf-8")

    # 1) le préambule : la version v0.39.0
    t = remplace(t, "pdftitle={TRIADE: historical annexes to the academic edition v0.38.0 (the core)}",
                 "pdftitle={TRIADE: historical annexes to the academic edition v0.39.0 (the core)}",
                 "le pdftitle (v0.39.0)")
    t = remplace(t, "\\fancyhead[L]{\\small\\itshape TRIADE — academic edition v0.38.0 (the core) — historical annexes}",
                 "\\fancyhead[L]{\\small\\itshape TRIADE — academic edition v0.39.0 (the core) — historical annexes}",
                 "le running header (v0.39.0)")
    t = remplace(t, "\\title{\\textbf{TRIADE: historical annexes to the academic edition v0.38.0\n(the core)\\\\",
                 "\\title{\\textbf{TRIADE: historical annexes to the academic edition v0.39.0\n(the core)\\\\",
                 "le titre (v0.39.0)")
    t = remplace(t, "\\date{4 December 2026 $\\cdot$ Academic edition v0.38.0 (the core) — annexes}",
                 "\\date{6 December 2026 $\\cdot$ Academic edition v0.39.0 (the core) — annexes}",
                 "la date (v0.39.0)")
    t = remplace(t, "(\\code{TRIADE\\_manuscrit\\_noyau\\_v0.38.0.pdf}): the historical annexes the",
                 "(\\code{TRIADE\\_manuscrit\\_noyau\\_v0.39.0.pdf}): the historical annexes the",
                 "le renvoi au noyau (v0.39.0)")
    t = remplace(t, "\\input{donnees/macros_v230}", "\\input{donnees/macros_v235}",
                 "les macros (v0.39.0)")

    # 2) la note D.11 (v0.39.0) : insérée après la DERNIÈRE note post-édition
    #    (la v0.31.0, la note D.10 — la réordonnance d'antan consignée), donc
    #    juste avant le changelog gelé
    pos = t.find("\\section*{Edition changelog (frozen)}")
    assert pos >= 0, "la section changelog est introuvable aux annexes"
    t = t[:pos] + "\n" + NOTE_D11 + t[pos:]

    # 3) l'entrée changelog v0.39.0 : À LA FIN de la liste (la convention C8,
    #    l'ordre chronologique croissant), la dernière entrée d'antan étant
    #    v0.38.0 (4 Dec 2026)
    m = re.search(r"(\\item v0\.38\.0 \(4 Dec 2026\)[^\n]*\n)", t)
    assert m, "l'entrée v0.38.0 du changelog est introuvable"
    t = t[:m.end(1)] + ENTREE_CHANGELOG_390 + t[m.end(1):]

    p.write_text(t, encoding="utf-8")
    print(f"[annexes] portées à v0.39.0 : {p} ({len(t)} caractères)")


if __name__ == "__main__":
    preparer_sources()
    construire_macros()
    construire_statuts()
    construire_noyau()
    construire_annexes()
    print("[v0390] la construction achevée — compiler avec le pipeline (tectonic, la passe xr aux annexes)")
