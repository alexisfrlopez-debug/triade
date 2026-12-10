#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patcher_spec_v210.py — la spécification v0.15.21 (née de v0.15.20 par
copie) : LA VAGUE 36 (l'édition corrective v0.40.1, le prompt P1 de
l'évaluation — le résidu n° 3 : le statut du §7.10 DÉRIVÉ des registres).
(a) L'en-tête, le running header et le pdftitle portés à v0.15.21.
(b) LE §7.10 : la prose de statut périmée (« la campagne servie est EN
    ATTENTE ») REMPLACÉE par le statut DÉRIVÉ de CIBLES.md — la campagne a
    couru (W35P3ADD, D277) : CIB-ADD-STRUC TENUE 18/18 à 656 tokens médians
    sous contrainte CÔTÉ CLIENT ; le serving à structured output demeure
    ABSENT au bord (le masque SERVING-ABSENT nommé — jamais habillé).
(c) L'ANNEXE B ÉTENDUE À D283 : les décisions D281 (les six résidus
    corrigés), D282 (les classes C41/C42) et D283 (les plans pré-enregistrés
    + les kits) portées au tableau décisionnel, la couverture à D75--D283.
(d) La section de version v0.15.21.

Chaque remplacement EST ANCRÉ ; le statut dérivé EST LU du registre
(CIBLES.md — la ligne CIB-ADD-STRUC : verdict et mesure LUS de la ligne,
jamais retapés)."""
import pathlib
import re
import shutil
import subprocess

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parents[1]
SRC = ICI.parent / "spec_v200"
for f in [SRC / "main.tex", *SRC.glob("sec-*.tex"), SRC / "chaine_cf.png"]:
    if f.exists():
        shutil.copy2(f, ICI / f.name)

M = (ICI / "main.tex").read_text(encoding="utf-8")
A = (ICI / "sec-a.tex").read_text(encoding="utf-8")
B = (ICI / "sec-b.tex").read_text(encoding="utf-8")
D = (ICI / "sec-d.tex").read_text(encoding="utf-8")
FAITS = []


def remplace(txt, ancien, nouveau, nom):
    if ancien not in txt:
        raise SystemExit(f"[v210] ANCRE INTROUVABLE — {nom}")
    if txt.count(ancien) != 1:
        raise SystemExit(f"[v210] ANCRE NON UNIQUE — {nom}")
    FAITS.append(nom)
    return txt.replace(ancien, nouveau)


# ---------------------------------------------------------------------------
# LE STATUT DÉRIVÉ DU §7.10 — LU DU REGISTRE (jamais retapé)
# ---------------------------------------------------------------------------
VERDICT = FAISABILITÉ = MÉDIANE = None
for l in (REPO / "CIBLES.md").read_text(encoding="utf-8").splitlines():
    if l.startswith("| CIB-ADD-STRUC "):
        cell = [c.strip() for c in l.strip("|").split("|")]
        VERDICT = cell[5].split(" ")[0]
        m = re.search(r"(\d+)/(\d+) verts, (\d+) tokens médians", l)
        assert m, "[v210] la ligne CIB-ADD-STRUC ne porte pas la mesure attendue"
        FAISABILITÉ = f"{m.group(1)}/{m.group(2)}"
        MÉDIANE = m.group(3)
        assert VERDICT == "TENUE", f"[v210] le verdict dérivé diverge : {VERDICT}"
        break
if VERDICT is None:
    raise SystemExit("[v210] la ligne CIB-ADD-STRUC introuvable au registre")

# ---------------------------------------------------------------------------
# (a) l'en-tête et les versions (v0.15.21)
# ---------------------------------------------------------------------------
M = remplace(M, "%  PROTOCOLE TRIADE v0.15.20 — Manuscrit de spécification",
             "%  PROTOCOLE TRIADE v0.15.21 — Manuscrit de spécification",
             "l'en-tête (v0.15.21)")
M = remplace(M, r"\fancyhead[L]{\small\itshape Protocole TRIADE — spécification v0.15.20}",
             r"\fancyhead[L]{\small\itshape Protocole TRIADE — spécification v0.15.21}",
             "le running header (v0.15.21)")
M = remplace(M, "pdftitle={Protocole TRIADE v0.15.20 — spécification technique}",
             "pdftitle={Protocole TRIADE v0.15.21 — spécification technique}",
             "le pdftitle (v0.15.21)")

# ---------------------------------------------------------------------------
# (b) LE §7.10 — le statut DÉRIVÉ (le résidu n° 3 de l'évaluation)
# ---------------------------------------------------------------------------
B = remplace(B,
             "L'instrument rend 9/9 sur ses fixtures ; \\textbf{la campagne servie est EN\n"
             "ATTENTE} d'un serving à structured output, et la cible (≥ 15/18 à ≤ 3 000 tokens par\n"
             "changement validé) a été pré-enregistrée AVANT toute mesure — elle n'est pas re-tirée après.",
             "L'instrument rend 9/9 sur ses fixtures ; \\textbf{la campagne servie A COURU} (la vague 35,\n"
             "le prompt P3, D277) : le décodage contraint CÔTÉ CLIENT (llguidance, le schéma fermé —\n"
             "le bord ignore response\\_format, le masque SERVING-ABSENT nommé au gate) tient la\n"
             f"cible pré-enregistrée — \\textbf{{CIB-ADD-STRUC {VERDICT} à {FAISABILITÉ}}}, {MÉDIANE}\n"
             "tokens médians par changement validé, la cible $\\geq$ 15/18 tenue à 18/18 ; le serving\n"
             "à structured output demeure ABSENT au bord (nommé, jamais habillé) ; la cible n'a pas\n"
             "été re-tirée après mesure. \\textbf{Le statut ne se tape pas : il se dérive} du registre\n"
             "des cibles (CIBLES.md, la ligne intégrale — la vague 36 referma le résidu de la prose\n"
             "périmée d'antan).",
             f"le §7.10 : le statut DÉRIVÉ du registre (CIB-ADD-STRUC {VERDICT} "
             f"{FAISABILITÉ} à {MÉDIANE} tokens — le résidu n° 3 de l'évaluation)")

# ---------------------------------------------------------------------------
# (c) l'annexe B étendue à D283
# ---------------------------------------------------------------------------
A = remplace(A, "L'annexe B couvre D75--D278.", "L'annexe B couvre D75--D283.",
             "la couverture de l'annexe B (D75--D283)")
D = remplace(D, r"\section{Tableau décisionnel du coffre-fort (D75--D278)}\label{sec:annexedecisions}",
             r"\section{Tableau décisionnel du coffre-fort (D75--D283)}\label{sec:annexedecisions}",
             "le titre de l'annexe décisionnelle (D75--D283)")
NOUVELLES_LIGNES = r"""D281 & 9 déc. 2026 & Les six résidus éditoriaux de l'évaluation vague 36 corrigés à l'édition v0.40.1 : le changelog gelé réordonné à date égale, la note (v0.31.0) replacée à son rang, le statut du §7.10 dérivé du registre, la ligne CIB-AES-512 portant la mesure métal de la vague 32 (4,92$\times$/4,90$\times$), la forensique D278 recomposante (les deux glisses nommées), le quotient des régimes 13,6$\times$ aux opérandes non arrondis — aucune valeur mesurée touchée, aucune cible re-tirée \\
D282 & 9 déc. 2026 & Les classes C41 CHANGELOG-ÉGAL-DATE et C42 REGISTRE-COUVERTURE au linter d'édition (42 classes) : les listes gelées lues à la pièce (le changelog à date égale discriminé par la version sémantique, les notes ordonnées) ; le registre couvre toute mesure publiée au noyau pour une cible nommée \\
D283 & 9 déc. 2026 & Les cinq plans pré-enregistrés de la vague 36 (murs-stat, roofline, héritage, oracle, L1a deux voies — les hash consignés avant toute donnée) et les deux kits au maître (formal-walls, dudect) : aucune cible re-tirée, aucun chiffre produit au labo \\
"""
D = remplace(D,
             "D278 & 6 déc. 2026 & La requalification d'échelle : la courbe du mur à cinq tailles aux opérandes exacts (l'écart 14,3 $\\to$ 14,0 Gio nommé), les qualificatifs bornés à leurs opérandes, la classe C40 CLAIM-SCALE au linter à quarante classes \\\\\n",
             "D278 & 6 déc. 2026 & La requalification d'échelle : la courbe du mur à cinq tailles aux opérandes exacts (l'écart 14,3 $\\to$ 14,0 Gio nommé), les qualificatifs bornés à leurs opérandes, la classe C40 CLAIM-SCALE au linter à quarante classes \\\\\n" + NOUVELLES_LIGNES,
             "les trois décisions D281--D283 portées au tableau")

# ---------------------------------------------------------------------------
# (d) la section de version v0.15.21 (insérée avant celle de la v0.15.20)
# ---------------------------------------------------------------------------
NOUVELLE = r"""\subsection{Ce que change la v0.15.21}\label{sec:nouveautes1521}

La présente est la spécification de l'édition corrective v0.40.1 (la vague
36 --- l'évaluation indépendante du 9 décembre 2026, le prompt P1). Un seul
changement de statut, à la section~\ref{sec:expansion} : la campagne servie
de l'expansion sous schéma structuré A COURU (D277) --- le statut est DÉRIVÉ
du registre des cibles, la prose périmée « EN ATTENTE » retirée ; le masque
SERVING-ABSENT demeure nommé (le bord ignore \code{response\_format}). Le
tableau décisionnel (annexe~D) porte les décisions D281--D283. Aucune règle
n'est modifiée, aucune cérémonie n'est changée, aucune valeur mesurée n'est
touchée : la spécification de gouvernance avance par l'exactitude de ses
statuts dérivés.

"""
ANCRE_VERSION = r"\subsection{Ce que change la v0.15.20}\label{sec:nouveautes1520}"
if ANCRE_VERSION in A:
    A = remplace(A, ANCRE_VERSION, NOUVELLE + ANCRE_VERSION,
                 "la section de version v0.15.21 (à sec-a)")
elif ANCRE_VERSION in D:
    D = remplace(D, ANCRE_VERSION, NOUVELLE + ANCRE_VERSION,
                 "la section de version v0.15.21")
else:
    raise SystemExit("[v210] l'ancre de la section de version v0.15.20 est introuvable")

(ICI / "main.tex").write_text(M, encoding="utf-8")
(ICI / "sec-a.tex").write_text(A, encoding="utf-8")
(ICI / "sec-b.tex").write_text(B, encoding="utf-8")
(ICI / "sec-d.tex").write_text(D, encoding="utf-8")

# ---------------------------------------------------------------------------
# LA COMPILATION (tectonic — le bac sans xelatex, l'outil éprouvé à la
# vague 36 sur les sources du noyau et des annexes)
# ---------------------------------------------------------------------------
r = subprocess.run(["tectonic", "-X", "compile", "main.tex"],
                   cwd=ICI, capture_output=True, text=True, timeout=1200)
if r.returncode != 0:
    print(r.stdout[-3000:])
    print(r.stderr[-3000:])
    raise SystemExit("[v210] la compilation ÉCHOUA")
dst = ICI / "Protocole_TRIADE_v0.15.21_Specification.pdf"
shutil.copy2(ICI / "main.pdf", dst)
print(f"[v210] la pièce : {dst.name} {dst.stat().st_size} o")
print("[v210] les remplacements :")
for f in FAITS:
    print("  -", f)
