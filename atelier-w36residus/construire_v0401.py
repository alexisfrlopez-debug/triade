#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CONSTRUCTION DE L'ÉDITION v0.40.1 — LA VAGUE 36, LE PROMPT P1 (l'évaluation
du maître : les six résidus éditoriaux corrigés, AUCUNE valeur mesurée touchée,
AUCUNE cible re-tirée).

La base : les sources VIVANTES v0.40.0 de l'atelier-w35p1requal — PORTÉES à
v0.40.1 par remplacements ancrés (REFUS si une ancre manque ou n'est pas
unique). LES SIX RÉSIDUS (l'évaluation vague 36 §3.3) :
  (1) le changelog gelé : v0.39.0 PRÉCÈDE v0.40.0 à date égale (l'ordre
      secondaire : la version sémantique — la classe C41 REFUSE l'inversion) ;
  (2) la note (v0.31.0) REPLACÉE à son rang de version (avant la note
      v0.33.0 — la numérotation D.7–D.12 suit, LaTeX renumérote) ;
  (3) le statut du §7.10 de la spécification DÉRIVÉ des registres (à la
      spécification v0.15.21, patcher_spec_v210.py — la campagne servie A
      COURU : CIB-ADD-STRUC TENUE) ;
  (4) la ligne intégrale CIB-AES-512 PORTE la mesure métal de la vague 32
      (4,92×/4,90× à l'EVP 100,7/100,2 ns — maj_cibles_w36.py ; la tête
      compacte se RECOMPOSE de la ligne, la classe C42 refuse l'écart) ;
  (5) la forensique de l'erratum D278 RECOMPOSANTE (les DEUX glisses nommées :
      le numérateur transcrit fautivement 14 680 064 → 14 800 064 ET le
      diviseur 1 048 576 → 1 024 000 — 14 800 064 ÷ 1 024 000 = 14,45, PAS
      14,34 ; seul le VRAI numérateur au diviseur glissé donne 14,34) ;
  (6) « le quotient des régimes 13,6 × » RECOMPOSÉ aux opérandes non arrondis
      (1 056,04 ÷ 77,49 = 13,63 — les arrondis imprimés 1 056 ÷ 77 = 13,71,
      l'écart d'arrondi nommé) — au générateur de pièces.

LA LOI (la partition D.11) : aucune valeur mesurée d'antan modifiée ; les
corrections portent les MÉTADONNÉES-STATUT et la prose de dérivation."""
import pathlib
import re
import shutil
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parent
SRC = REPO / "atelier-w35p1requal" / "sources"

FAITS = []


def remplace(txt, ancien, nouveau, nom):
    if ancien not in txt:
        raise SystemExit(f"[v0401] ANCRE INTROUVABLE — {nom}")
    if txt.count(ancien) != 1:
        raise SystemExit(f"[v0401] ANCRE NON UNIQUE — {nom}")
    FAITS.append(nom)
    return txt.replace(ancien, nouveau)


# ---------------------------------------------------------------------------
# (0) LA COPIE DES SOURCES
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
# (1) LE CHANGELOG GELÉ : v0.39.0 PRÉCÈDE v0.40.0 À DATE ÉGALE
#     (l'ordre secondaire : la version sémantique)
# ---------------------------------------------------------------------------
DEBUT_40 = "\\item v0.40.0 (6 Dec 2026)"
DEBUT_39 = "\\item v0.39.0 (6 Dec 2026)"
if A.count(DEBUT_40) != 1 or A.count(DEBUT_39) != 1:
    raise SystemExit("[v0401] les entrées du changelog : ancres non uniques")
i40, i39 = A.find(DEBUT_40), A.find(DEBUT_39)
if not (i40 < i39):
    raise SystemExit("[v0401] l'ordre d'antan n'est pas celui attendu (v0.40.0 avant v0.39.0)")
# l'entrée v0.40.0 : de son \item à l'entrée v0.39.0 (l'entrée suit, contiguë)
ENTREE_40 = A[i40:i39]
# l'entrée v0.39.0 : de son \item à \end{itemize}
i_end = A.find("\\end{itemize}", i39)
ENTREE_39 = A[i39:i_end]
# LE REPLACEMENT : v0.39.0 PUIS v0.40.0 (l'ordre sémantique à date égale)
A = A[:i40] + ENTREE_39 + ENTREE_40 + A[i_end:]
FAITS.append("(1) le changelog gelé : v0.39.0 précède v0.40.0 à date égale "
             "(l'ordre sémantique — le résidu n° 1 de l'évaluation vague 36)")

# ---------------------------------------------------------------------------
# (2) LA NOTE (v0.31.0) REPLACÉE À SON RANG (avant la note v0.33.0)
# ---------------------------------------------------------------------------
NOTE_31 = "\\subsection{Post-edition note (v0.31.0): one registry for targets}"
NOTE_33 = "\\subsection{Post-edition note (v0.33.0): the IMRAD core, the derived"
if A.count(NOTE_31) != 1 or A.count(NOTE_33) != 1:
    raise SystemExit("[v0401] les notes d'édition : ancres non uniques")
i31 = A.find(NOTE_31)
i31_fin = A.find("\\subsection", i31 + len(NOTE_31))
BLOC_31 = A[i31:i31_fin].rstrip() + "\n\n"
i33 = A.find(NOTE_33)
if not (i33 < i31):
    raise SystemExit("[v0401] la note v0.31.0 n'est pas après la note v0.33.0 "
                     "(l'état d'antan attendu : le résidu n° 2)")
# ÔTER le bloc v0.31.0 de sa place fautive (entre les notes v0.37.0 et v0.39.0)
A = A[:i31] + A[i31_fin:]
# LE REPLACEMENT : la note v0.31.0 avant la note v0.33.0 (son rang de version)
i33 = A.find(NOTE_33)
A = A[:i33] + BLOC_31 + A[i33:]
FAITS.append("(2) la note (v0.31.0) replacée avant la note (v0.33.0) — la "
             "numérotation D.7–D.12 suit (LaTeX renumérote), le résidu n° 2")

# ---------------------------------------------------------------------------
# (6) « LE QUOTIENT DES RÉGIMES 13,6 × » : LES OPÉRANDES NON ARRONDIS NOMMÉS
#     (la note v0.33.0 porte la forme imprimée d'antan ; la recomposition vit
#     au preuves v0.40.1 — generer_pieces_v0401.py ; la phrase d'antan porte
#     désormais ses opérandes non arrondis AUSSI aux annexes)
# ---------------------------------------------------------------------------
ANCRE_REGIMES = ("(the committed engine's 1056x C and the 77x C end-to-end convention\n"
                 "published alongside); the structured edit holds")
ANCRE_REGIMES_CORR = ("(the committed engine's 1056x C and the 77x C end-to-end convention\n"
                      "published alongside --- the regime quotient 13.6x recomposing only at the\n"
                      "unrounded registry operands, 1056.04 $\\div$ 77.49 $=$ 13.63, the printed\n"
                      "roundings 1056 $\\div$ 77 giving 13.71: the rounding gap named, the\n"
                      "corrective release v0.40.1 carrying it); the structured edit holds")
A = remplace(A, ANCRE_REGIMES, ANCRE_REGIMES_CORR,
             "(6) le quotient des régimes 13,6× : les opérandes non arrondis "
             "nommés aux annexes aussi (1 056,04 ÷ 77,49 = 13,63)")

# ---------------------------------------------------------------------------
# (7) LES CHAÎNES DE VERSION v0.40.0 → v0.40.1 (l'édition corrective)
# ---------------------------------------------------------------------------
A = remplace(A, "pdftitle={TRIADE: historical annexes to the academic edition v0.40.0 (the core)},",
             "pdftitle={TRIADE: historical annexes to the academic edition v0.40.1 (the core)},",
             "le pdftitle (v0.40.1)")
A = remplace(A, r"\fancyhead[L]{\small\itshape TRIADE — academic edition v0.40.0 (the core) — historical annexes}",
             r"\fancyhead[L]{\small\itshape TRIADE — academic edition v0.40.1 (the core) — historical annexes}",
             "le running header (v0.40.1)")
A = remplace(A, "\\title{\\textbf{TRIADE: historical annexes to the academic edition v0.40.0",
             "\\title{\\textbf{TRIADE: historical annexes to the academic edition v0.40.1",
             "le titre (v0.40.1)")
A = remplace(A, "\\date{6 December 2026 $\\cdot$ Academic edition v0.40.0 (the core) — annexes}",
             "\\date{9 December 2026 $\\cdot$ Academic edition v0.40.1 (the core) — annexes}",
             "la date (9 décembre 2026, l'édition corrective)")
# le noyau DEMEURE v0.40.0 (la pièce reconduite byte-byte — la référence suit)
A = remplace(A, "These annexes are the companion piece to the IMRAD core\n(\\code{TRIADE\\_manuscrit\\_noyau\\_v0.40.0.pdf}): the historical annexes the\ncore edition moved out of the manuscript proper.",
             "These annexes are the companion piece to the IMRAD core\n(\\code{TRIADE\\_manuscrit\\_noyau\\_v0.40.0.pdf}, reconducted byte-byte at the\ncorrective edition): the historical annexes the core edition moved out of the\nmanuscript proper.",
             "la référence au noyau v0.40.0 reconduit byte-byte")

# ---------------------------------------------------------------------------
# (8) L'ENTRÉE CHANGELOG v0.40.1 (la corrective, À LA FIN — la date croît)
# ---------------------------------------------------------------------------
ENTRÉE_401 = r"""\item v0.40.1 (9 Dec 2026) --- the corrective release (the wave-36 evaluation, prompt P1: the six editorial residuals closed --- no measured value touched, no target re-aimed): the frozen changelog reordered at equal dates (v0.39.0 now precedes v0.40.0, the semantic secondary order --- the new linter class C41 refuses the equal-date inversion); the post-edition note (v0.31.0) moved to its version rank before the note (v0.33.0), the note numbering D.7--D.12 following; the specification \S7.10 status now derived from the registries (the served campaign ran: CIB-ADD-STRUC held 18/18 at 656 median tokens under client-side constrained decoding, the serving-side structured output still absent at the border --- the SERVING-ABSENT gate named; the stale ``EN ATTENTE'' prose retired); the CIB-AES-512 register line now carries the wave-32 bare-metal measurement (4.92$\times$/4.90$\times$ at EVP 100.7/100.2\,ns, atelier-w32vaes512metal) and the compact head recomposes from the integral line (the new class C42); the D278 erratum forensics now recomposes itself (the quoted numerator 14\,800\,064 at the slipped divisor 1\,024\,000 gives 14.45, not 14.34 --- both slips named: the numerator mis-transcribed 14\,680\,064 $\to$ 14\,800\,064 AND the divisor 1\,048\,576 $\to$ 1\,024\,000, the quoted ``14.3'' recomposing only from the true numerator at the slipped divisor, 14\,680\,064 $\div$ 1\,024\,000 $=$ 14.34); the regime quotient 13.6$\times$ now carrying its unrounded operands (1\,056.04 $\div$ 77.49 $=$ 13.63, the printed roundings 1\,056 $\div$ 77 giving 13.71 --- the rounding gap named); the edition linter gains C41 CHANGELOG-EQUAL-DATE and C42 REGISTRE-COUVERTURE, extended by the wave-37 flaw-hunting discussion (the master's second Qwen discussion, prompt P8): C43 CLAIM-SECURITY --- the banned security qualifiers outside quotation, the perimeter requirement on full audits, the coverage requirement on crash counts; forty-three classes). The specification advances to v0.15.21; the DOI will be reserved at the master's minting station (the registry, the record and the paragraph agreeing at birth --- none invented before).
"""
A = remplace(A, "\\end{itemize}\n\n% -----------------------",
             ENTRÉE_401 + "\\end{itemize}\n\n% -----------------------",
             "l'entrée changelog v0.40.1 (la corrective)")

(DST / "annexes.tex").write_text(A, encoding="utf-8")

# ---------------------------------------------------------------------------
# (9) LA COMPILATION (tectonic — le bac : xelatex y fut absent, tectonic
#     éprouvé AU TEXTE IDENTIQUE sur les sources v0.40.0 avant le geste)
# ---------------------------------------------------------------------------
r = subprocess.run(["tectonic", "-X", "compile", "annexes.tex"],
                   cwd=DST, capture_output=True, text=True, timeout=900)
if r.returncode != 0:
    print(r.stdout[-3000:])
    print(r.stderr[-3000:])
    raise SystemExit("[v0401] la compilation des annexes ÉCHOUA")
src_pdf = DST / "annexes.pdf"
dst_pdf = ICI / "TRIADE_annexes_v0.40.1.pdf"
shutil.copy2(src_pdf, dst_pdf)

print("[v0401] les sources construites :")
for f in FAITS:
    print("  -", f)
print(f"[v0401] la pièce : {dst_pdf.name} {dst_pdf.stat().st_size} o")

# ---------------------------------------------------------------------------
# (10) LE NOYAU v0.40.1 — les MÉTADONNÉES DÉRIVÉES (la partition D.11 : le
#      corps INCHANGÉ, les comptes/plages/statuts DÉRIVÉS des registres au
#      jour de la génération). La plage des décisions DOIT égaler le journal
#      (la classe C37 refuse l'écart) : les décisions D281–D283 de la vague
#      36 sont consignées AVANT la construction.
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
MAC = remplace(MAC, r"\newcommand{\nbLignesWorklog}{15{,}554}",
               "\\newcommand{\\nbLignesWorklog}{" + f"{WORKLOG_N:,}".replace(",", "{,}") + "}",
               f"le compte du worklog ({WORKLOG_N:,} lignes — dérivé)")
MAC = remplace(MAC, r"\newcommand{\nbLignesDecisions}{5{,}276}",
               "\\newcommand{\\nbLignesDecisions}{" + f"{DECISIONS_N:,}".replace(",", "{,}") + "}",
               f"le compte des décisions ({DECISIONS_N:,} lignes — dérivé)")
MAC = remplace(MAC, r"\newcommand{\plageDecisions}{D1--D278}",
               f"\\newcommand{{\\plageDecisions}}{{D1--D{DMAX}}}",
               f"la plage des décisions (D1–D{DMAX} — dérivée)")
(DST / "donnees" / "macros_v235.tex").write_text(MAC, encoding="utf-8")

# le noyau : les chaînes d'édition et le statut de dépôt HONNÊTE
N = remplace_noyau(N, "pdftitle={TRIADE: Enabling LLM Agents to Write Native Code by Hand Under Signed-Intent Governance (Academic Edition v0.40.0 — the Core)},",
             "pdftitle={TRIADE: Enabling LLM Agents to Write Native Code by Hand Under Signed-Intent Governance (Academic Edition v0.40.1 — the Core)},",
             "le pdftitle du noyau (v0.40.1)")
N = remplace_noyau(N, r"\fancyhead[L]{\small\itshape TRIADE — academic edition v0.40.0 (the core)}",
             r"\fancyhead[L]{\small\itshape TRIADE — academic edition v0.40.1 (the core)}",
             "le running header du noyau (v0.40.1)")
N = remplace_noyau(N, r"\date{6 December 2026 $\cdot$ Academic edition v0.40.0 (the core)}",
             r"\date{9 December 2026 $\cdot$ Academic edition v0.40.1 (the core)}",
             "la date du noyau (9 décembre 2026)")
N = remplace_noyau(N, "consigned through 304; the campaign closures, the extension and the\ninstruction waves, Entr\\'ees 305--541,",
             f"consigned through 304; the campaign closures, the extension and the\ninstruction waves, Entr\\'ees 305--{ENTRÉE_MAX},",
             f"la plage des Entrées (305–{ENTRÉE_MAX} — dérivée du worklog)")
N = remplace_noyau(N, "(the edition accompanied here is v0.15.20, which this edition accompanies;",
             "(the edition accompanied here is v0.15.21, which this edition accompanies;",
             "la référence de spécification (v0.15.21)")
N = remplace_noyau(N, "v0.40.0, this edition itself (2026-12-06, version DOI\n10.5281/zenodo.24875436).",
             "v0.40.0 (2026-12-06, version DOI\n10.5281/zenodo.24875436); this edition (v0.40.1) is the corrective release of\nthe wave-36 evaluation.",
             "le statut de dépôt : la dernière MINTÉE demeure v0.40.0 (dérivée du registre)")
N = remplace_noyau(N, "This edition (v0.40.0) is minted at\nversion DOI 10.5281/zenodo.24875436, reserved before compilation and\npublished at the deposit gesture of the same session --- the registry,\nthe record and this paragraph agree at birth.",
             "The deposit of this corrective edition (v0.40.1) is prepared at the\nmaster's minting station (the Zenodo API is unreachable from the\nlaboratory): its version DOI will be reserved at the minting gesture,\nso that the registry, the record and this paragraph agree at birth ---\nnone invented before the gesture, the derivation rule held.",
             "le statut de dépôt : la v0.40.1 préparée, le DOI au geste du maître")
N = remplace_noyau(N, "companion piece \\code{TRIADE\\_annexes\\_v0.40.0.pdf}, delivered beside this",
             "companion piece \\code{TRIADE\\_annexes\\_v0.40.1.pdf}, delivered beside this",
             "la référence à la pièce compagne (annexes v0.40.1)")
(DST / "noyau.tex").write_text(N, encoding="utf-8")
FAITS.append(f"le noyau v0.40.1 : les métadonnées dérivées (worklog {WORKLOG_N:,} · "
             f"décisions {DECISIONS_N:,} · plage D1–D{DMAX} · Entrées 305–{ENTRÉE_MAX} · "
             "le statut de dépôt honnête — le corps INCHANGÉ)")

r = subprocess.run(["tectonic", "-X", "compile", "noyau.tex"],
                   cwd=DST, capture_output=True, text=True, timeout=900)
if r.returncode != 0:
    print(r.stdout[-3000:])
    print(r.stderr[-3000:])
    raise SystemExit("[v0401] la compilation du noyau ÉCHOUA")
src_pdf = DST / "noyau.pdf"
dst_pdf = ICI / "TRIADE_manuscrit_noyau_v0.40.1.pdf"
shutil.copy2(src_pdf, dst_pdf)
print(f"[v0401] la pièce : {dst_pdf.name} {dst_pdf.stat().st_size} o")

# ---------------------------------------------------------------------------
# (11) L'ÉPREUVE DU CORPS INCHANGÉ — le texte du noyau v0.40.1 == v0.40.0 à
#      la partition près (les comptes dérivés, les plages, le statut de
#      dépôt, la référence de spécification — les lignes NOMMÉES) : la
#      valeur mesurée ne peut avoir bougé.
# ---------------------------------------------------------------------------
def _txt(p):
    return subprocess.run(["pdftotext", str(p), "-"], capture_output=True, text=True).stdout

ancien = _txt(REPO / "atelier-w35p1requal" / "TRIADE_manuscrit_noyau_v0.40.0.pdf")
neuf = _txt(dst_pdf)
ra = re.sub(r"\s+", " ", ancien)
rn = re.sub(r"\s+", " ", neuf)
motifs_autorisés = ["v0.40.0", "v0.40.1", "v0.15.20", "v0.15.21", "305--541", f"305--{ENTRÉE_MAX}",
                    "9 December 2026", "6 December 2026", "D1–D278", f"D1–D{DMAX}",
                    "15,554", f"{WORKLOG_N:,}", "5,276", f"{DECISIONS_N:,}",
                    "13,651", "corrective release", "master's minting station",
                    "none invented before the gesture", "wave-36 evaluation", "24875436",
                    "reserved at the minting gesture", "derivation rule held",
                    "annexes_v0.40.0", "annexes_v0.40.1", "minted", "agree at birth",
                    "at the deposit gesture", "unreachable from the", "will be reserved"]
# l'épreuve MOT À MOT : les mots autorisés dérivent des PAIRES DE
# REMPLACEMENT elles-mêmes (la liste fermée et nommée des métadonnées
# dérivées) — pdftotext recoupe les lignes, jamais le contenu
TOKRE = r"[\w.,;:()\-–—'’×%/]+"


def _norm(s):
    # la normalisation typographique : LaTeX « -- » → le tiret d'pdftotext,
    # les échappements et accolades ôtés (la COMPARAISON DES MOTS, pas des octets)
    return (s.replace("\\", "").replace("{", "").replace("}", "").replace("--", "–")
            .replace("\u2019", '"').replace("'", '"'))


mots_autorisés = set()
for a, n in PAIRES_NOYAU:
    mots_autorisés |= set(re.findall(TOKRE, _norm(a))) | set(re.findall(TOKRE, _norm(n)))
mots_autorisés |= {f"{WORKLOG_N:,}", f"{DECISIONS_N:,}", f"D{DMAX}", f"{ENTRÉE_MAX}",
                  "15,554", "5,276", "D278", "541", f"{WORKLOG_N:,}-line",
                  f"{DECISIONS_N:,}-line", "13,651-line"}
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
    print("[v0401] MOTS ÉCARTÉS DU CORPS DU NOYAU HORS DES PAIRES DE REMPLACEMENT :")
    for w in sorted(set(hors))[:30]:
        print("   ", w[:120])
    raise SystemExit("[v0401] le corps du noyau CHANGEA AU-DELÀ des métadonnées dérivées")
FAITS.append("l'épreuve du corps inchangé : les écarts du noyau v0.40.0 → v0.40.1 "
             "tous couverts par les métadonnées dérivées nommées (les motifs autorisés)")

print("[v0401] les pièces du noyau :")
for f in FAITS[-2:]:
    print("  -", f)
