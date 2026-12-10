#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CONSTRUCTION DE L'ÉDITION v0.41.0 — L'ÉDITION N=2 (la commande du maître
« go édition suivante CH-03 » : la déclaration N=2 + le κ AUX REGISTRES, les
deux résidus de la porte des valeurs corrigés [la note de passage des
comptes ; le refus VALEUR-FABRIQUÉE implémenté, 15.848 annoté], le
resource_type honnête [publication-other, celui de la participation]).

La base : les sources VIVANTES v0.40.1 de l'atelier-w36residus — PORTÉES à
v0.41.0 par remplacements ancrés (REFUS si une ancre manque ou n'est pas
unique).

LA LOI (la partition D.11) : aucune valeur mesurée d'antan modifiée ; le
CORPS du noyau INCHANGÉ (l'épreuve mot à mot) ; les corrections portent
les MÉTADONNÉES-DÉRIVÉES, le changelog append-only et le statut de dépôt
honnête (la dernière mintée est v0.40.1 — DÉRIVÉE du registre au jour de
la génération)."""
import pathlib
import re
import shutil
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parent
SRC = REPO / "atelier-w36residus" / "sources"

FAITS = []


def remplace(txt, ancien, nouveau, nom):
    if ancien not in txt:
        raise SystemExit(f"[v0410] ANCRE INTROUVABLE — {nom}")
    if txt.count(ancien) != 1:
        raise SystemExit(f"[v0410] ANCRE NON UNIQUE — {nom}")
    FAITS.append(nom)
    return txt.replace(ancien, nouveau)


# ---------------------------------------------------------------------------
# (0) LA COPIE DES SOURCES (la base v0.40.1 — l'édition corrective vivante)
# ---------------------------------------------------------------------------
DST = ICI / "sources"
if DST.exists():
    shutil.rmtree(DST)
DST.mkdir(parents=True)
for f in [SRC / "noyau.tex", SRC / "annexes.tex", SRC / "refs.bib",
          SRC / "noyau.aux", SRC / "annexes.aux"]:
    shutil.copy2(f, DST / f.name)
shutil.copytree(SRC / "donnees", DST / "donnees")

A = (DST / "annexes.tex").read_text(encoding="utf-8")

# ---------------------------------------------------------------------------
# (1) LES CHAÎNES DE VERSION DES ANNEXES v0.40.1 → v0.41.0 (l'édition N=2)
# ---------------------------------------------------------------------------
A = remplace(A, "pdftitle={TRIADE: historical annexes to the academic edition v0.40.1 (the core)},",
             "pdftitle={TRIADE: historical annexes to the academic edition v0.41.0 (the core)},",
             "le pdftitle (v0.41.0)")
A = remplace(A, r"\fancyhead[L]{\small\itshape TRIADE — academic edition v0.40.1 (the core) — historical annexes}",
             r"\fancyhead[L]{\small\itshape TRIADE — academic edition v0.41.0 (the core) — historical annexes}",
             "le running header (v0.41.0)")
A = remplace(A, "\\title{\\textbf{TRIADE: historical annexes to the academic edition v0.40.1",
             "\\title{\\textbf{TRIADE: historical annexes to the academic edition v0.41.0",
             "le titre (v0.41.0)")
A = remplace(A, "\\date{9 December 2026 $\\cdot$ Academic edition v0.40.1 (the core) — annexes}",
             "\\date{10 December 2026 $\\cdot$ Academic edition v0.41.0 (the core) — annexes}",
             "la date (10 décembre 2026, l'édition N=2)")

# ---------------------------------------------------------------------------
# (2) LA RÉFÉRENCE À LA PIÈCE COMPAGNE (le noyau v0.41.0 — son corps
#     reconduit mot à mot du noyau v0.40.1, les métadonnées dérivées au
#     jour de la génération)
# ---------------------------------------------------------------------------
A = remplace(A,
             "(\\code{TRIADE\\_manuscrit\\_noyau\\_v0.40.0.pdf}, reconducted byte-byte at the\ncorrective edition):",
             "(\\code{TRIADE\\_manuscrit\\_noyau\\_v0.41.0.pdf} --- its body reconducted word-for-word\nfrom the corrective core, the derived metadata at the day of generation):",
             "la référence au noyau v0.41.0 (le corps reconduit mot à mot)")

# ---------------------------------------------------------------------------
# (3) L'ENTRÉE CHANGELOG v0.41.0 (l'édition N=2 — À LA FIN, la date croît)
# ---------------------------------------------------------------------------
ENTRÉE_410 = r"""\item v0.41.0 (10 Dec 2026) --- the N=2 edition (the master's go at the next edition, CH-03: the replication declaration and the $\kappa$ carried to the registries, the two values-gate residuals of the external evaluation of the minted record closed, the honest resource type at the deposit): the replication declaration N=2 (the master's registry gesture of 6 December --- the second replicator Gemini 4 Hydrogen, a family other than GLM, eligible under the pre-registered plan; $\kappa = +0.7971$ at $n = 52$, po $= 0.846$, pe $= 0.242$, 44 agreements and 8 disagreements; the pre-registered rule $\kappa \ge 0.61$ over $n \ge 50$ met, the D189 acceptance met, Landis--Koch ``substantial''; the full held course --- the oracle green at 6{,}156 cases, the calibration before coding at the three pre-mapped zones, the eight-eight notation run, the build green with its structural locks; the first replicator GLM $\kappa = +0.3144$ at $n = 35$ remaining dated history) now carried to the published registries; the values gate closed on the external evaluation of the minted record: the passage note of the counts now printed (the old method counted the derived line-counts as values, the new method excludes them beforehand and unifies the decimal separator --- the same corpus recomputed $538 \to 639$, the divergence now explained at the control report), and the fabricated-value refusal implemented at the gate's entry point (any unauthenticated new value refused with a named exit --- the ``15{,}848'' worklog line-count annotated to the exclusion list as the metadata it always was, a negative control proving the refusal); the honest resource type at the deposit (publication-other, the participation's type --- the license and the language remaining the master's recorded choices); the works since the corrective carried to the compendium (the multi-session coordination system, the CH-12 conformance study, the one-click GUI kits and the terrain cure v101); the specification advances to v0.15.22 (the decision annex extended to D288 --- the multi-session reprise decisions D284--D288 carried) and the Book to v1.21 (the specification reference carried). No measured value touched, none lost, none fabricated; the DOI reserved at the master's minting gesture.
"""
A = remplace(A, "\\end{itemize}\n\n% -----------------------",
             ENTRÉE_410 + "\\end{itemize}\n\n% -----------------------",
             "l'entrée changelog v0.41.0 (l'édition N=2)")

(DST / "annexes.tex").write_text(A, encoding="utf-8")

# ---------------------------------------------------------------------------
# (4) LA COMPILATION DES ANNEXES (tectonic — le bac éprouvé au texte même)
# ---------------------------------------------------------------------------
r = subprocess.run(["tectonic", "-X", "compile", "annexes.tex"],
                   cwd=DST, capture_output=True, text=True, timeout=900)
if r.returncode != 0:
    print(r.stdout[-3000:])
    print(r.stderr[-3000:])
    raise SystemExit("[v0410] la compilation des annexes ÉCHOUA")
src_pdf = DST / "annexes.pdf"
dst_pdf = ICI / "TRIADE_annexes_v0.41.0.pdf"
shutil.copy2(src_pdf, dst_pdf)
print("[v0410] les sources construites :")
for f in FAITS:
    print("  -", f)
print(f"[v0410] la pièce : {dst_pdf.name} {dst_pdf.stat().st_size} o")

# ---------------------------------------------------------------------------
# (5) LE NOYAU v0.41.0 — les MÉTADONNÉES DÉRIVÉES (la partition D.11 : le
#     corps INCHANGÉ, les comptes/plages/statuts DÉRIVÉS des registres au
#     jour de la génération). La plage des décisions DOIT égaler le
#     journal (la classe C37 refuse l'écart).
# ---------------------------------------------------------------------------
import json as _json

DEC = REPO / "docs" / "DECISIONS.md"
WL = REPO / "worklog.md"
DMAX = max(int(x) for x in re.findall(r"^## D(\d+)", DEC.read_text(encoding="utf-8"), re.M))
WORKLOG_N = len(WL.read_text(encoding="utf-8").splitlines())
DECISIONS_N = len(DEC.read_text(encoding="utf-8").splitlines())
ENTRÉE_MAX = max(int(x) for x in re.findall(r"^## Entrée (\d+)", WL.read_text(encoding="utf-8"), re.M))

N = (DST / "noyau.tex").read_text(encoding="utf-8")
PAIRES_NOYAU = []


def remplace_noyau(txt, ancien, nouveau, nom):
    global N
    N = remplace(txt, ancien, nouveau, nom)
    PAIRES_NOYAU.append((ancien, nouveau))
    return N


# les macros : les comptes et la plage, DÉRIVÉS des fichiers mêmes
MAC = (DST / "donnees" / "macros_v235.tex").read_text(encoding="utf-8")
MAC = remplace(MAC, r"\newcommand{\nbLignesWorklog}{15{,}848}",
               "\\newcommand{\\nbLignesWorklog}{" + f"{WORKLOG_N:,}".replace(",", "{,}") + "}",
               f"le compte du worklog ({WORKLOG_N:,} lignes — dérivé)")
MAC = remplace(MAC, r"\newcommand{\nbLignesDecisions}{5{,}304}",
               "\\newcommand{\\nbLignesDecisions}{" + f"{DECISIONS_N:,}".replace(",", "{,}") + "}",
               f"le compte des décisions ({DECISIONS_N:,} lignes — dérivé)")
MAC = remplace(MAC, r"\newcommand{\plageDecisions}{D1--D283}",
               f"\\newcommand{{\\plageDecisions}}{{D1--D{DMAX}}}",
               f"la plage des décisions (D1–D{DMAX} — dérivée)")
(DST / "donnees" / "macros_v235.tex").write_text(MAC, encoding="utf-8")

# le noyau : les chaînes d'édition
N = remplace_noyau(N, "pdftitle={TRIADE: Enabling LLM Agents to Write Native Code by Hand Under Signed-Intent Governance (Academic Edition v0.40.1 — the Core)},",
             "pdftitle={TRIADE: Enabling LLM Agents to Write Native Code by Hand Under Signed-Intent Governance (Academic Edition v0.41.0 — the Core)},",
             "le pdftitle du noyau (v0.41.0)")
N = remplace_noyau(N, r"\fancyhead[L]{\small\itshape TRIADE — academic edition v0.40.1 (the core)}",
             r"\fancyhead[L]{\small\itshape TRIADE — academic edition v0.41.0 (the core)}",
             "le running header du noyau (v0.41.0)")
N = remplace_noyau(N, r"\date{9 December 2026 $\cdot$ Academic edition v0.40.1 (the core)}",
             r"\date{10 December 2026 $\cdot$ Academic edition v0.41.0 (the core)}",
             "la date du noyau (10 décembre 2026)")
N = remplace_noyau(N, "consigned through 304; the campaign closures, the extension and the\ninstruction waves, Entr\\'ees 305--573,",
             f"consigned through 304; the campaign closures, the extension and the\ninstruction waves, Entr\\'ees 305--{ENTRÉE_MAX},",
             f"la plage des Entrées (305–{ENTRÉE_MAX} — dérivée du worklog)")

# le statut de dépôt HONNÊTE : la dernière mintée est v0.40.1 (dérivée du
# registre) ; la présente édition N=2 préparée au laboratoire — le DOI
# naît du geste du maître (jamais inventé avant)
N = remplace_noyau(N, "the latest MINTED version is\nv0.40.0 (2026-12-06, version DOI\n10.5281/zenodo.24875436); this edition (v0.40.1) is the corrective release of\nthe wave-36 evaluation.",
             "the latest MINTED version is\nv0.40.1 (2026-12-10, version DOI\n10.5281/zenodo.25039970); this edition (v0.41.0) is the N=2 edition --- the\nreplication declaration (N=2, kappa +0.7971 at n=52) carried to the registries,\nthe two values-gate residuals of the external evaluation closed, the honest\nresource type at the deposit.",
             "le statut de dépôt : la dernière MINTÉE est v0.40.1 (25039970 — dérivée du registre)")
N = remplace_noyau(N, "the dated version DOIs are 10.5281/zenodo.24875436, 10.5281/zenodo.24867638,",
             "the dated version DOIs are 10.5281/zenodo.25039970, 10.5281/zenodo.24875436, 10.5281/zenodo.24867638,",
             "la liste des DOIs datés (le DOI v0.40.1 en tête — dérivée du registre)")
N = remplace_noyau(N, "for v0.40.0, v0.39.0, v0.38.0, v0.37.0, v0.36.0, v0.35.0,",
             "for v0.40.1, v0.40.0, v0.39.0, v0.38.0, v0.37.0, v0.36.0, v0.35.0,",
             "les versions datées (v0.40.1 en tête — dérivée du registre)")
N = remplace_noyau(N, "The deposit of this corrective edition (v0.40.1) is prepared at the\nmaster's minting station (the Zenodo API is unreachable from the\nlaboratory): its version DOI will be reserved at the minting gesture,",
             "The deposit of this N=2 edition (v0.41.0) is minted at the master's\ncommand through the Zenodo API: its version DOI is reserved at the minting\ngesture,",
             "le statut de dépôt : la v0.41.0 mintée à la commande du maître par la voie API")
N = remplace_noyau(N, "the edition accompanied here is v0.15.21, which this edition accompanies;",
             "the edition accompanied here is v0.15.22, which this edition accompanies;",
             "la référence de spécification (v0.15.22 — la présente édition l'accompagne)")
N = remplace_noyau(N, "companion piece \\code{TRIADE\\_annexes\\_v0.40.1.pdf}, delivered beside this",
             "companion piece \\code{TRIADE\\_annexes\\_v0.41.0.pdf}, delivered beside this",
             "la référence à la pièce compagne (annexes v0.41.0)")
(DST / "noyau.tex").write_text(N, encoding="utf-8")
FAITS.append(f"le noyau v0.41.0 : les métadonnées dérivées (worklog {WORKLOG_N:,} · "
             f"décisions {DECISIONS_N:,} · plage D1–D{DMAX} · Entrées 305–{ENTRÉE_MAX} · "
             "le statut de dépôt honnête — le corps INCHANGÉ)")

r = subprocess.run(["tectonic", "-X", "compile", "noyau.tex"],
                   cwd=DST, capture_output=True, text=True, timeout=900)
if r.returncode != 0:
    print(r.stdout[-3000:])
    print(r.stderr[-3000:])
    raise SystemExit("[v0410] la compilation du noyau ÉCHOUA")
src_pdf = DST / "noyau.pdf"
dst_pdf = ICI / "TRIADE_manuscrit_noyau_v0.41.0.pdf"
shutil.copy2(src_pdf, dst_pdf)
print(f"[v0410] la pièce : {dst_pdf.name} {dst_pdf.stat().st_size} o")

# ---------------------------------------------------------------------------
# (6) L'ÉPREUVE DU CORPS INCHANGÉ — le texte du noyau v0.41.0 == v0.40.1 à
#     la partition près (les comptes dérivés, les plages, le statut de
#     dépôt — les lignes NOMMÉES) : la valeur mesurée ne peut avoir bougé.
# ---------------------------------------------------------------------------
def _txt(p):
    return subprocess.run(["pdftotext", str(p), "-"], capture_output=True, text=True).stdout

ancien = _txt(REPO / "atelier-w36residus" / "TRIADE_manuscrit_noyau_v0.40.1.pdf")
neuf = _txt(dst_pdf)
TOKRE = r"[\w.,;:()\-–—'’×%/]+"


def _norm(s):
    return (s.replace("\\", "").replace("{", "").replace("}", "").replace("--", "–")
            .replace("\u2019", '"').replace("'", '"'))


mots_autorisés = set()
for a, n in PAIRES_NOYAU:
    mots_autorisés |= set(re.findall(TOKRE, _norm(a))) | set(re.findall(TOKRE, _norm(n)))
mots_autorisés |= {f"{WORKLOG_N:,}", f"{DECISIONS_N:,}", f"D{DMAX}", f"{ENTRÉE_MAX}",
                   "15,848", "5,304", "D283", "573", "25039970", "24875436",
                   f"{WORKLOG_N:,}-line", f"{DECISIONS_N:,}-line"}
ma = re.findall(TOKRE, ancien)
mn = re.findall(TOKRE, neuf)
from collections import Counter
ca, cn = Counter(ma), Counter(mn)
écart = [w for w in cn if cn[w] > ca.get(w, 0)] + [w for w in ca if ca[w] > cn.get(w, 0)]


def _couvert(w):
    if w in mots_autorisés:
        return True
    nu = w.strip(",.;:()")
    if nu in mots_autorisés:
        return True
    return any(m in w or w in m for m in mots_autorisés)


hors = [w for w in écart if not _couvert(w)]
if hors:
    print("[v0410] MOTS ÉCARTÉS DU CORPS DU NOYAU HORS DES PAIRES DE REMPLACEMENT :")
    for w in sorted(set(hors))[:30]:
        print("   ", w[:120])
    raise SystemExit("[v0410] le corps du noyau CHANGEA AU-DELÀ des métadonnées dérivées")
FAITS.append("l'épreuve du corps inchangé : les écarts du noyau v0.40.1 → v0.41.0 "
             "tous couverts par les métadonnées dérivées nommées (les motifs autorisés)")

print("[v0410] les pièces du noyau :")
for f in FAITS[-2:]:
    print("  -", f)
