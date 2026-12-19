#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CONSTRUCTION DE L'ÉDITION v0.43.0 — L'ÉDITION DES DEUX RÈGLES (la commande du
maître au chat « la production v0.43.0, le pousseur corpus — go pour ça » : la
production COMPLÈTE de l'édition dont la matière fut servie à l'Entrée 615 —
la spécification v0.15.24, le Livre v1.23, le corpus v2.4 des deux règles).

La base : les sources VIVANTES v0.42.0 de l'atelier-edition-v0420 (extraites du
complet v0.42.0 REMONTÉ de ses deux parties — md5 f4ffd7c4… recoupé) — PORTÉES
à v0.43.0 par remplacements ancrés (REFUS si une ancre manque ou n'est pas
unique).

LA LOI (la partition D.11) : aucune valeur mesurée d'antan modifiée, aucune
perdue ; les NOUVELLES valeurs (les comptes du corpus v2.4, les DOI de la
chaîne de participation) sont toutes AUTHENTIFIÉES à leurs pièces consignées
(le manifeste du dataset v2.4, DEPOTS.jsonl, le registre de dérivation) ; les
MÉTADONNÉES DÉRIVÉES régénérées au jour de la génération (le worklog 16 185
 lignes à l'Entrée 615 ; le journal des décisions 5 417 lignes à D310 ; le
statut de dépôt DÉRIVÉ de DEPOTS.jsonl : la dernière mintée est v0.42.0 au DOI
10.5281/zenodo.25308659 ; le DOI de la v0.43.0 naît du geste du maître).

Le corps du noyau porte UN PARAGRAPHE NEUF à la fin du §3.9 (le corpus v2.4
des deux règles) ; le résumé demeure INTACT (la loi C14 des 250 mots —
l'édition n'ajoute aucune revendication quantifiée au résumé).
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys
from collections import Counter

ICI = pathlib.Path(__file__).resolve().parent
TRAVAIL = ICI.parent                      # la racine du dépôt
SRC = ICI / "sources-vivantes"            # la base v0.42.0 (l'édition du run RL)
DST = ICI / "sources"
REGISTRES = TRAVAIL                       # worklog.md · docs/DECISIONS.md · DEPOTS.jsonl

FAITS = []
PAIRES_NOYAU = []  # (ancien, nouveau) — les paires du noyau, pour l'épreuve des mots


def remplace(txt, ancien, nouveau, nom):
    if ancien not in txt:
        raise SystemExit(f"[v0430] ANCRE INTROUVABLE — {nom}")
    if txt.count(ancien) != 1:
        raise SystemExit(f"[v0430] ANCRE NON UNIQUE — {nom}")
    FAITS.append(nom)
    return txt.replace(ancien, nouveau)


def remplace_noyau(txt, ancien, nouveau, nom):
    global N
    N = remplace(txt, ancien, nouveau, nom)
    PAIRES_NOYAU.append((ancien, nouveau))
    return N


# ---------------------------------------------------------------------------
# (0) LA COPIE DES SOURCES (la base v0.42.0 — l'édition du run RL vivante)
# ---------------------------------------------------------------------------
if DST.exists():
    shutil.rmtree(DST)
DST.mkdir(parents=True)
for f in ["noyau.tex", "annexes.tex", "refs.bib"]:
    shutil.copy2(SRC / f, DST / f)
shutil.copytree(SRC / "donnees", DST / "donnees")

# ---------------------------------------------------------------------------
# (1) LES VALEURS DE LOI — LUES DES PIÈCES CONSIGNÉES (jamais tapées à la
#     main ; chaque chiffre du manuscrit NAÎT ici, de la pièce même)
# ---------------------------------------------------------------------------
# le corpus v2.4 : les comptes LUS du manifeste du dataset (la pièce consignée)
MAN_CORPUS = json.loads(
    (TRAVAIL / "atelier-corpusv24-deuxregles" / "dataset-v2.4" / "MANIFESTE.json")
    .read_text(encoding="utf-8"))
CORPUS_TRAIN = int(MAN_CORPUS["lignes"]["train"])   # 132
CORPUS_DEV = int(MAN_CORPUS["lignes"]["dev"])       # 26
CORPUS_TEST = int(MAN_CORPUS["lignes"]["test"])     # 21
CORPUS_DPO = int(MAN_CORPUS["lignes"]["dpo_paires"])  # 44
assert (CORPUS_TRAIN, CORPUS_DEV, CORPUS_TEST) == (132, 26, 21), \
    f"[v0430] les comptes du corpus divergent du manifeste : {(CORPUS_TRAIN, CORPUS_DEV, CORPUS_TEST)}"

# les DOI de la chaîne de participation, LUS du registre des dépôts
DEPOTS = [json.loads(l) for l in (REGISTRES / "DEPOTS.jsonl")
          .read_text(encoding="utf-8").splitlines() if l.strip()]
_kitdev = next(d for d in DEPOTS if d.get("version") == "kit dev v1.4.5")
_part = next(d for d in DEPOTS if d.get("version") == "participation v1.5.0")
KITDEV_DOI = _kitdev["doi_version"]        # 10.5281/zenodo.25384542
PART_DOI = _part["doi_version"]            # 10.5281/zenodo.25418383
assert KITDEV_DOI == "10.5281/zenodo.25384542" and PART_DOI == "10.5281/zenodo.25418383"

# ---------------------------------------------------------------------------
# (2) LES MÉTADONNÉES DÉRIVÉES — des registres mêmes, au jour de la génération
# ---------------------------------------------------------------------------
WL_TXT = (REGISTRES / "worklog.md").read_text(encoding="utf-8")
DEC_TXT = (REGISTRES / "docs" / "DECISIONS.md").read_text(encoding="utf-8")

DMAX = max(int(x) for x in re.findall(r"^## D(\d+)", DEC_TXT, re.M))
WORKLOG_N = len(WL_TXT.splitlines())
DECISIONS_N = len(DEC_TXT.splitlines())
ENTREE_MAX = max(int(x) for x in re.findall(r"^## Entrée (\d+)", WL_TXT, re.M))
assert (DMAX, ENTREE_MAX) == (310, 615), \
    f"[v0430] les registres divergent : D{DMAX}, Entrée {ENTREE_MAX}"
assert WORKLOG_N == 16185 and DECISIONS_N == 5417, \
    f"[v0430] les comptes dérivés divergent : {WORKLOG_N} / {DECISIONS_N}"

# la dernière MINTÉE AU SENS DES ÉDITIONS (les vX.Y.Z pures, jamais les packs)
DERNIERE = next(d for d in DEPOTS
                if d.get("statut") == "publie"
                and re.match(r"v\d+\.\d+\.\d+$", str(d.get("version", ""))))
assert DERNIERE["version"] == "v0.42.0" and DERNIERE["statut"] == "publie"
DERNIERE_DOI = DERNIERE["doi_version"]
DERNIERE_DATE = DERNIERE["date"]

# ---------------------------------------------------------------------------
# (3) LES ANNEXES v0.43.0 — les chaînes de version + L'ENTRÉE CHANGELOG
# ---------------------------------------------------------------------------
A = (DST / "annexes.tex").read_text(encoding="utf-8")

A = remplace(A, "pdftitle={TRIADE: historical annexes to the academic edition v0.42.0 (the core)},",
             "pdftitle={TRIADE: historical annexes to the academic edition v0.43.0 (the core)},",
             "le pdftitle (v0.43.0)")
A = remplace(A, "\\fancyhead[L]{\\small\\itshape TRIADE — academic edition v0.42.0 (the core) — historical annexes}",
             "\\fancyhead[L]{\\small\\itshape TRIADE — academic edition v0.43.0 (the core) — historical annexes}",
             "le running header (v0.43.0)")
A = remplace(A, "\\title{\\textbf{TRIADE: historical annexes to the academic edition v0.42.0",
             "\\title{\\textbf{TRIADE: historical annexes to the academic edition v0.43.0",
             "le titre (v0.43.0)")
A = remplace(A, "\\date{16 December 2026 $\\cdot$ Academic edition v0.42.0 (the core) — annexes}",
             "\\date{19 December 2026 $\\cdot$ Academic edition v0.43.0 (the core) — annexes}",
             "la date (19 décembre 2026, l'édition des deux règles)")
A = remplace(A,
             "(\\code{TRIADE\\_manuscrit\\_noyau\\_v0.42.0.pdf} --- its body carrying the RL-run edition's\nresults (the before/after evaluation of the executed training plan) with the\nderived metadata at the day of generation):",
             "(\\code{TRIADE\\_manuscrit\\_noyau\\_v0.43.0.pdf} --- its body carrying the two-rule edition's\ncorpus contracts (the v2.4 two-rule families derived by anchor) with the\nderived metadata at the day of generation):",
             "la référence au noyau v0.43.0 (le corps portant les contrats des deux règles)")

_WL_N_TEX = f"{WORKLOG_N:,}".replace(",", "{,}")
_DEC_N_TEX = f"{DECISIONS_N:,}".replace(",", "{,}")
ENTREE_430 = (
    "\\item v0.43.0 (19 Dec 2026) --- the two-rule edition (the master's command at the chat: the corpus's two-rule contracts, the production of the complete edition): the adoption corpus advanced to v2.4 with the two rule families born of the project's own decisions --- \\code{regle-arbitrage} (D309, the implementation-path arbitration) and \\code{regle-niveau} (D310, the vault-security level) --- whose TRAIN lines are canonical exemplars \\emph{derived by anchor} from the canonical registries (the agent manual's sections 13 and 14, the lived P40 arbitration, the development kit's startup and security sections, the D310 decision's own text --- never retyped, the derivation registry naming each source), the v2.3 splits preserved byte-for-byte, the counts now TRAIN " + str(CORPUS_TRAIN) + " / DEV " + str(CORPUS_DEV) + " / TEST " + str(CORPUS_TEST) + " lines (three TRAIN exemplars and two bare contracts per family, the validators alone judging the bare ones), the canary reconducted, the scrub gate's negative control lived, ten rebuilds bit-identical, the manifest and the dataset card carrying the named gaps (the TRAIN lines are canonical exemplars, not judged completions; the interactive arbitrations follow at the campaigns to come; the minting of v2.4 reserved at the master's gesture); the participation chain minted at the master's clicks (the development kit v1.4.5 at " + KITDEV_DOI + " on 18 December --- the two startup rules D309/D310 carried to the kit; the participation index v1.5.0 at " + PART_DOI + " on 19 December, the sixth version of concept 10.5281/zenodo.24497299); the specification advanced to v0.15.24 (the annex B extended to D310: the four decisions D307--D310 at the decision table) and the Book of the Vault to v1.23; the son project's recoding campaign closed at all three platforms (the master's v14 verdict at the Windows gate, 17 December); the multi-session registries carried through Entr\\'ee " + str(ENTREE_MAX) + "; the derived metadata regenerated at the day of generation (the worklog through Entr\\'ee " + str(ENTREE_MAX) + " at " + _WL_N_TEX + " lines, the decision log through D" + str(DMAX) + " at " + _DEC_N_TEX + " lines, the deposit status derived from the registry: the latest minted version is v0.42.0 at 10.5281/zenodo.25308659); no measured value of the antan touched, none lost, none fabricated; the DOI of this edition reserved at the master's minting gesture.\n"
)

A = remplace(A, "\\end{itemize}\n\n% ------------------------------------------------------------------",
             ENTREE_430 + "\\end{itemize}\n\n% ------------------------------------------------------------------",
             "l'entrée changelog v0.43.0 (l'édition des deux règles)")

(DST / "annexes.tex").write_text(A, encoding="utf-8")

# ---------------------------------------------------------------------------
# (4) LA COMPILATION CROISÉE DES ANNEXES (tectonic --keep-intermediates : le
#     paquet xr exige les .aux — annexes.aux nourrit le noyau, noyau.aux
#     nourrit les annexes ; DEUX passes chacun pour refermer la boucle)
# ---------------------------------------------------------------------------
for passe in (1, 2):
    r = subprocess.run(["tectonic", "-X", "compile", "--keep-intermediates", "annexes.tex"],
                       cwd=DST, capture_output=True, text=True, timeout=900)
    if r.returncode != 0:
        print(r.stdout[-3000:])
        print(r.stderr[-3000:])
        raise SystemExit(f"[v0430] la compilation des annexes ÉCHOUA (passe {passe})")
    if passe == 1:  # la boucle xr : annexes.aux doit exister AVANT le noyau
        r = subprocess.run(["tectonic", "-X", "compile", "--keep-intermediates", "noyau.tex"],
                           cwd=DST, capture_output=True, text=True, timeout=900)
        if r.returncode != 0:
            print(r.stdout[-3000:])
            print(r.stderr[-3000:])
            raise SystemExit("[v0430] la compilation du noyau ÉCHOUA (passe 1)")
shutil.copy2(DST / "annexes.pdf", ICI / "TRIADE_annexes_v0.43.0.pdf")
print(f"[v0430] la pièce : TRIADE_annexes_v0.43.0.pdf "
      f"{(ICI / 'TRIADE_annexes_v0.43.0.pdf').stat().st_size} o")

# ---------------------------------------------------------------------------
# (5) LE NOYAU v0.43.0 — le corps portant les contrats, les métadonnées dérivées
# ---------------------------------------------------------------------------
N = (DST / "noyau.tex").read_text(encoding="utf-8")

# les macros : les comptes et la plage, DÉRIVÉS des registres mêmes
MAC = (DST / "donnees" / "macros_v235.tex").read_text(encoding="utf-8")
MAC = remplace(MAC, "\\newcommand{\\nbLignesWorklog}{15{,}955}",
               "\\newcommand{\\nbLignesWorklog}{" + f"{WORKLOG_N:,}".replace(",", "{,}") + "}",
               f"le compte du worklog ({WORKLOG_N:,} lignes — dérivé)")
MAC = remplace(MAC, "\\newcommand{\\nbLignesDecisions}{5{,}396}",
               "\\newcommand{\\nbLignesDecisions}{" + f"{DECISIONS_N:,}".replace(",", "{,}") + "}",
               f"le compte des décisions ({DECISIONS_N:,} lignes — dérivé)")
MAC = remplace(MAC, "\\newcommand{\\plageDecisions}{D1--D306}",
               f"\\newcommand{{\\plageDecisions}}{{D1--D{DMAX}}}",
               f"la plage des décisions (D1–D{DMAX} — dérivée)")
(DST / "donnees" / "macros_v235.tex").write_text(MAC, encoding="utf-8")

# les chaînes d'édition
N = remplace_noyau(N, "(Academic Edition v0.42.0 — the Core)},",
             "(Academic Edition v0.43.0 — the Core)},",
             "le pdftitle du noyau (v0.43.0)")
N = remplace_noyau(N, "\\fancyhead[L]{\\small\\itshape TRIADE — academic edition v0.42.0 (the core)}",
             "\\fancyhead[L]{\\small\\itshape TRIADE — academic edition v0.43.0 (the core)}",
             "le running header du noyau (v0.43.0)")
N = remplace_noyau(N, "\\date{16 December 2026 $\\cdot$ Academic edition v0.42.0 (the core)}",
             "\\date{19 December 2026 $\\cdot$ Academic edition v0.43.0 (the core)}",
             "la date du noyau (19 décembre 2026)")
N = remplace_noyau(N, "consigned through 304; the campaign closures, the extension and the\ninstruction waves, Entr\\'ees 305--596,",
             "consigned through 304; the campaign closures, the extension and the\ninstruction waves, Entr\\'ees 305--615,",
             f"la plage des Entrées (305–{ENTREE_MAX} — dérivée du worklog)")

# le statut de dépôt HONNÊTE : la dernière mintée est v0.42.0 (DÉRIVÉE du
# registre) ; la présente édition des deux règles préparée au laboratoire —
# le DOI naît du geste du maître (jamais inventé avant)
N = remplace_noyau(N,
             "the latest MINTED version is\nv0.41.0 (2026-12-10, version DOI\n10.5281/zenodo.25045491); this edition (v0.42.0) is the RL-run edition --- the\nexecuted typed-reward run of the pre-registered training plan carried to the\nResults (the before/after evaluation: 0/18 to 16/18 feasible tasks, the frozen\ntarget met), the derived metadata regenerated at the day of generation.",
             "the latest MINTED version is\nv0.42.0 (2026-12-16, version DOI\n10.5281/zenodo.25308659); this edition (v0.43.0) is the two-rule edition --- the\ncorpus's two-rule contracts (the D309/D310 families, derived by anchor from the\ncanonical registries) and the minted participation chain carried to the\nregistries, the specification advanced to v0.15.24, the derived metadata\nregenerated at the day of generation.",
             "le statut de dépôt : la dernière MINTÉE est v0.42.0 (25308659 — dérivée du registre)")
N = remplace_noyau(N, "the dated version DOIs are 10.5281/zenodo.25045491, 10.5281/zenodo.25039970, 10.5281/zenodo.24875436,",
             "the dated version DOIs are 10.5281/zenodo.25308659, 10.5281/zenodo.25045491, 10.5281/zenodo.25039970, 10.5281/zenodo.24875436,",
             "la liste des DOIs datés (le DOI v0.42.0 en tête — dérivée du registre)")
N = remplace_noyau(N, "for v0.41.0, v0.40.1, v0.40.0, v0.39.0, v0.38.0, v0.37.0, v0.36.0, v0.35.0,",
             "for v0.42.0, v0.41.0, v0.40.1, v0.40.0, v0.39.0, v0.38.0, v0.37.0, v0.36.0, v0.35.0,",
             "les versions datées (v0.42.0 en tête — dérivée du registre)")
N = remplace_noyau(N, "The deposit of this RL-run edition (v0.42.0) is minted at the master's",
             "The deposit of this two-rule edition (v0.43.0) is minted at the master's",
             "le statut de dépôt : la v0.43.0 au geste du maître (le DOI réservé au geste)")
N = remplace_noyau(N, "companion piece \\code{TRIADE\\_annexes\\_v0.42.0.pdf}, delivered beside this",
             "companion piece \\code{TRIADE\\_annexes\\_v0.43.0.pdf}, delivered beside this",
             "la référence à la pièce compagne (annexes v0.43.0)")

# la référence à la spécification accompagnée (AVANCÉE : l'annexe B à D310)
N = remplace_noyau(N, "the edition accompanied here is v0.15.23, which this edition accompanies",
             "the edition accompanied here is v0.15.24, which this edition accompanies",
             "la référence à la spécification (v0.15.24 — l'annexe B à D310)")

# ---------------------------------------------------------------------------
# (6) LE PARAGRAPHE DES DEUX RÈGLES — à la fin du §3.9 (chaque compte LU du
#     manifeste du corpus v2.4, la pièce consignée de l'Entrée 615)
# ---------------------------------------------------------------------------
PARAGRAPHE_REGLES = """\\paragraph{The corpus's next revision: the two-rule contracts.}\\label{sec:deuxregles}
The repaired corpus v2.3 that fed the run has since gained a v2.4 revision
carrying the two rule families born of the project's own decisions:
\\code{regle-arbitrage} (the D309 implementation-path arbitration) and
\\code{regle-niveau} (the D310 vault-security level). Their TRAIN lines are
canonical exemplars \\emph{derived by anchor} from the canonical registries
(the agent manual's sections 13 and 14, the lived P40 arbitration, the
development kit's startup and security sections, the D310 decision's own
text --- never retyped, the derivation registry naming each source); the
v2.3 splits are preserved byte-for-byte, the counts now TRAIN """ + str(CORPUS_TRAIN) + """ / DEV
""" + str(CORPUS_DEV) + """ / TEST """ + str(CORPUS_TEST) + """ lines (three TRAIN exemplars and two bare contracts per
family, the validators alone judging the bare ones); the canary is
reconducted, the scrub gate's negative control lived, ten rebuilds
bit-identical. The two families open a fine-tuning path (the contracts to
be judged at the campaigns to come), not a trained result: no claim is
made beyond the derivation, and the gaps are named at the manifest.


"""

N = remplace_noyau(N, "\\section{Discussion}\\label{sec:discussion}",
            PARAGRAPHE_REGLES + "\\section{Discussion}\\label{sec:discussion}",
            "le paragraphe des deux règles (le corpus v2.4 à la fin du §3.9)")

(DST / "noyau.tex").write_text(N, encoding="utf-8")

for passe in ("la première", "la seconde"):
    r = subprocess.run(["tectonic", "-X", "compile", "--keep-intermediates", "noyau.tex"],
                       cwd=DST, capture_output=True, text=True, timeout=900)
    if r.returncode != 0:
        print(r.stdout[-3000:])
        print(r.stderr[-3000:])
        raise SystemExit(f"[v0430] la compilation du noyau ÉCHOUA ({passe} passe)")
    if passe == "la seconde":
        shutil.copy2(DST / "noyau.pdf", ICI / "TRIADE_manuscrit_noyau_v0.43.0.pdf")
print(f"[v0430] la pièce : TRIADE_manuscrit_noyau_v0.43.0.pdf "
      f"{(ICI / 'TRIADE_manuscrit_noyau_v0.43.0.pdf').stat().st_size} o")

# la garde des références croisées : AUCUN ?? au texte rendu
_txt_noyau = subprocess.run(["pdftotext", str(ICI / "TRIADE_manuscrit_noyau_v0.43.0.pdf"), "-"],
                            capture_output=True, text=True).stdout
_txt_annexes = subprocess.run(["pdftotext", str(ICI / "TRIADE_annexes_v0.43.0.pdf"), "-"],
                              capture_output=True, text=True).stdout
if "??" in _txt_noyau or "??" in _txt_annexes:
    raise SystemExit("[v0430] RÉFÉRENCES CROISÉES NON RÉSOLUES (?? au texte rendu) — la boucle xr n'est pas fermée")
FAITS.append("les références croisées résolues (la boucle xr fermée : aucune séquence ?? au rendu)")

# ---------------------------------------------------------------------------
# (7) L'ÉPREUVE DES MOTS — AUCUNE valeur d'antan perdue : chaque mot du noyau
#     v0.42.0 doit vivre au v0.43.0 (au-dehors des paires nommées et du
#     paragraphe neuf) ; l'inverse (les mots neufs) est couvert par la source
#     même du noyau neuf (dont les comptes sont LUS des pièces consignées).
# ---------------------------------------------------------------------------
def _txt(p):
    return subprocess.run(["pdftotext", str(p), "-"], capture_output=True,
                          text=True).stdout


ancien = _txt(ICI / "TRIADE_manuscrit_noyau_v0.42.0.pdf")
neuf = _txt(ICI / "TRIADE_manuscrit_noyau_v0.43.0.pdf")

TOKRE = r"[\w.,;:()\-–—'’×%/=≈$\\{}]+"


def _norm(s):
    for latex, glyphe in [("\\alpha", "α"), ("\\beta", "β"), ("\\approx", "≈"),
                          ("\\times", "×"), ("\\to", "→"), ("\\geq", "≥"),
                          ("\\leq", "≤"), ("\\,", " ")]:
        s = s.replace(latex, glyphe)
    return (s.replace("\\", "").replace("{", "").replace("}", "").replace("--", "–")
            .replace("\u2019", '"').replace("'", '"'))


ma = re.findall(TOKRE, ancien)
mn = re.findall(TOKRE, neuf)
ca, cn = Counter(ma), Counter(mn)


def _couvert(w, autorises):
    if w in autorises:
        return True
    nu = w.strip(",.;:()")
    if nu in autorises:
        return True
    return any(m in w or w in m for m in autorises)


# (a) LES PERTES — la loi d'antan : chaque mot du noyau v0.42.0 disparu doit
#     vivre aux PAIRES DE REMPLACEMENT NOMMÉES (jamais une valeur perdue)
mots_pairs = set()
for a, n in PAIRES_NOYAU:
    mots_pairs |= set(re.findall(TOKRE, _norm(a))) | set(re.findall(TOKRE, _norm(n)))
mots_pairs |= {f"{WORKLOG_N:,}", f"{DECISIONS_N:,}", f"D{DMAX}", f"{ENTREE_MAX}",
               "15,955", "5,396", "D1--D306", "D1–D306", "596", "305--596",
               "25045491", "25308659", "0.42", "0.43", "15.955", "16.185"}
pertes = [w for w in ca if ca[w] > cn.get(w, 0)]
hors_pertes = [w for w in pertes if not _couvert(w, mots_pairs)]
if hors_pertes:
    print("[v0430] VALEURS DE L'ANTAN PERDUES HORS DES PAIRES NOMMÉES :")
    for w in sorted(set(hors_pertes))[:30]:
        print("   ", w[:120])
    raise SystemExit("[v0430] une valeur mesurée d'antan fut perdue")

# (b) LES AJOUTS — chaque mot nouveau doit vivre au noyau-source neuf (dont
#     les comptes sont LUS des pièces consignées aux (1) — jamais une valeur
#     fabriquée) ou aux paires nommées
source_neuf = (DST / "noyau.tex").read_text(encoding="utf-8")
mots_source = set(re.findall(TOKRE, _norm(source_neuf)))
ajouts = [w for w in cn if cn[w] > ca.get(w, 0)]
hors_ajouts = [w for w in ajouts if not _couvert(w, mots_pairs | mots_source)]
if hors_ajouts:
    print("[v0430] MOTS NEUFS HORS DE LA SOURCE ET DES PAIRES :")
    for w in sorted(set(hors_ajouts))[:30]:
        print("   ", w[:120])
    raise SystemExit("[v0430] un mot neuf sans source — impossible par construction")
FAITS.append("l'épreuve des mots : aucune valeur de l'antan perdue "
             "(les écarts couverts par les paires nommées)")

print("[v0430] LES FAITS :")
for f in FAITS:
    print("   -", f)
print("[v0430] MÉTADONNÉES DÉRIVÉES : worklog %s lignes (Entrée %s) · "
      "décisions %s lignes (D%s) · dernière mintée %s (%s) · corpus v2.4 %s/%s/%s" %
      (f"{WORKLOG_N:,}", ENTREE_MAX, f"{DECISIONS_N:,}", DMAX,
       DERNIERE["version"], DERNIERE_DOI, CORPUS_TRAIN, CORPUS_DEV, CORPUS_TEST))
