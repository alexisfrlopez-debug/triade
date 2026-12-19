#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patcher_spec_v240.py — la spécification v0.15.24 (née de v0.15.23 par
copie) : LA MATIÈRE DE LA PROCHAINE ÉDITION (la commande du maître du
19/12/2026 « minting participation ok, go pour la suite + edition et
corpus » — la voie ÉDITION de l'inventaire : « la matière de la prochaine
édition (la spécification v0.15.24, le Livre v1.23, l'annexe B à D310) » ;
la production complète de l'édition v0.43.0 — manuscrit, annexes, preuves,
présentation, complet — suit à sa commande propre).
(a) L'en-tête, le running header et le pdftitle portés à v0.15.24.
(b) L'ANNEXE B ÉTENDUE À D310 : les décisions D307–D310 portées au tableau
    décisionnel (la cérémonie de re-signature la troisième du cycle ; le
    RETEX servant Triade — l'audit de complétude, la mère v0.4.13 aux
    propositions P30–P38 ; D309 l'arbitrage du chemin d'implémentation ;
    D310 le niveau de sécurité du coffre-fort au démarrage), la couverture
    à D75--D310.
(c) La section de version v0.15.24.

AUCUNE règle modifiée, aucune cérémonie changée, aucune valeur mesurée
touchée : la spécification de gouvernance avance par l'exactitude de ses
tableaux décisionnels. Chaque remplacement EST ANCRÉ."""
import pathlib
import shutil
import subprocess

ICI = pathlib.Path(__file__).resolve().parent
SRC = ICI.parent / "spec_v230"
for f in [SRC / "main.tex", *SRC.glob("sec-*.tex"), SRC / "chaine_cf.png"]:
    if f.exists():
        shutil.copy2(f, ICI / f.name)

M = (ICI / "main.tex").read_text(encoding="utf-8")
A = (ICI / "sec-a.tex").read_text(encoding="utf-8")
D = (ICI / "sec-d.tex").read_text(encoding="utf-8")
FAITS = []


def remplace(txt, ancien, nouveau, nom):
    if ancien not in txt:
        raise SystemExit(f"[v240] ANCRE INTROUVABLE — {nom}")
    if txt.count(ancien) != 1:
        raise SystemExit(f"[v240] ANCRE NON UNIQUE — {nom}")
    FAITS.append(nom)
    return txt.replace(ancien, nouveau)


# ---------------------------------------------------------------------------
# (a) l'en-tête et les versions (v0.15.24)
# ---------------------------------------------------------------------------
M = remplace(M, "%  PROTOCOLE TRIADE v0.15.23 — Manuscrit de spécification",
             "%  PROTOCOLE TRIADE v0.15.24 — Manuscrit de spécification",
             "l'en-tête (v0.15.24)")
M = remplace(M, r"\fancyhead[L]{\small\itshape Protocole TRIADE — spécification v0.15.23}",
             r"\fancyhead[L]{\small\itshape Protocole TRIADE — spécification v0.15.24}",
             "le running header (v0.15.24)")
M = remplace(M, "pdftitle={Protocole TRIADE v0.15.23 — spécification technique}",
             "pdftitle={Protocole TRIADE v0.15.24 — spécification technique}",
             "le pdftitle (v0.15.24)")

# ---------------------------------------------------------------------------
# (b) l'annexe B étendue à D310 (les deux portes du démarrage — les
#     décisions D307–D310 portées au tableau décisionnel)
# ---------------------------------------------------------------------------
A = remplace(A, "L'annexe B couvre D75--D306.", "L'annexe B couvre D75--D310.",
             "la couverture de l'annexe B (D75--D310)")
D = remplace(D, r"\section{Tableau décisionnel du coffre-fort (D75--D306)}\label{sec:annexedecisions}",
             r"\section{Tableau décisionnel du coffre-fort (D75--D310)}\label{sec:annexedecisions}",
             "le titre de l'annexe décisionnelle (D75--D310)")
NOUVELLES_LIGNES = r"""D307 & 17 déc. 2026 & La re-signature de la liste prescriptive vécue, la troisième du cycle : la liste régénérée aux empreintes de l'état 599 signée à la même clé d'ère Ed25519 (la lignée D279 ressert de cérémonie en cérémonie), la vérification à la commande exacte de la garde, le commit liste + signature ensemble \\
D308 & 18 déc. 2026 & Le RETEX servant Triade : l'audit de complétude au geste du maître, l'écart du dépôt soldé, la mère passe v0.4.13 aux propositions P30--P38 (la clôture balaye ses registres de synthèse, l'ID copié par la machine, la recoupe de l'import au geste même) \\
D309 & 18 déc. 2026 & L'arbitrage du chemin d'implémentation : langage machine ou autre, décidé contre la fonction objectif --- une décision écrite et justifiée avant le premier octet, les quatre conditions de base (sécurité, performance, optimisation, coût en tokens) pesées, l'agent propose et justifie, le développeur décide (le manuel v0.4.14 § 13, le kit v1.4.5) \\
D310 & 18 déc. 2026 & Le niveau de sécurité du coffre-fort au démarrage : trois niveaux suggérables (allégé, standard, renforcé) agissant sur des leviers existants, l'agent suggère avec sa justification écrite, le développeur décide toujours --- l'équilibre contrainte/sécurité posé en règle (le manuel v0.4.14 § 14, le kit v1.4.5) \\
"""
ANCRE_D306 = "D306 & 16 déc. 2026 & Le manuel agent passe v0.4.12 : la vague A7 au téléphone — la règle du gardien lue à sa source (piège 37, P27), le repli ne requiert jamais ce qu'il remplace (piège 38, P28) \\\\\n"
D = remplace(D, ANCRE_D306, ANCRE_D306 + NOUVELLES_LIGNES,
             "les quatre décisions D307--D310 portées au tableau")

# ---------------------------------------------------------------------------
# (c) la section de version v0.15.24 (insérée avant celle de la v0.15.23)
# ---------------------------------------------------------------------------
NOUVELLE = r"""\subsection{Ce que change la v0.15.24}\label{sec:nouveautes1524}

La présente est la spécification qui porte les deux portes du démarrage (la
commande du maître du 18 décembre 2026 --- l'arbitrage du chemin
d'implémentation et le niveau de sécurité du coffre-fort au démarrage ; la
matière préparée le 19 décembre à la commande « go pour la suite + edition
et corpus », la participation v1.5.0 mintée le même jour --- l'INDEX-DOI
aux versions courantes). Les décisions portées au tableau décisionnel :
D307--D310 (la cérémonie de re-signature de la liste prescriptive, la
troisième du cycle --- la clé d'ère ressert ; le RETEX servant Triade ---
l'audit de complétude au geste du maître, la mère v0.4.13 aux propositions
P30--P38 ; D309 l'arbitrage du chemin d'implémentation : coder en langage
machine ou différemment devient une décision écrite et justifiée avant le
premier octet --- les quatre conditions de base posées dès le départ pesées
l'une après l'autre contre la fonction objectif, l'agent propose et
justifie, le développeur décide ; D310 le niveau de sécurité du
coffre-fort au démarrage : trois niveaux suggérables --- allégé, standard,
renforcé --- agissant sur des leviers qui existent déjà, l'agent suggère
avec sa justification écrite, le développeur décide toujours ; les deux
règles portées au manuel agent v0.4.14, au kit développeur v1.4.5 et aux
sessions Z --- l'INSTRUCTION-DEMARRAGE porte les deux ordres permanents).
Aucune règle n'est modifiée, aucune cérémonie n'est changée, aucune valeur
mesurée n'est touchée : la spécification de gouvernance avance par
l'exactitude de ses tableaux décisionnels.

"""
ANCRE_VERSION = r"\subsection{Ce que change la v0.15.23}\label{sec:nouveautes1523}"
if ANCRE_VERSION in A:
    A = remplace(A, ANCRE_VERSION, NOUVELLE + ANCRE_VERSION,
                 "la section de version v0.15.24 (à sec-a)")
elif ANCRE_VERSION in D:
    D = remplace(D, ANCRE_VERSION, NOUVELLE + ANCRE_VERSION,
                 "la section de version v0.15.24")
else:
    raise SystemExit("[v240] l'ancre de la section de version v0.15.23 est introuvable")

(ICI / "main.tex").write_text(M, encoding="utf-8")
(ICI / "sec-a.tex").write_text(A, encoding="utf-8")
(ICI / "sec-d.tex").write_text(D, encoding="utf-8")

# ---------------------------------------------------------------------------
# LA COMPILATION (tectonic — le bac, l'outil éprouvé)
# ---------------------------------------------------------------------------
r = subprocess.run(["tectonic", "-X", "compile", "main.tex"],
                   cwd=ICI, capture_output=True, text=True, timeout=1200)
if r.returncode != 0:
    print(r.stdout[-3000:])
    print(r.stderr[-3000:])
    raise SystemExit("[v240] la compilation ÉCHOUA")
dst = ICI / "Protocole_TRIADE_v0.15.24_Specification.pdf"
shutil.copy2(ICI / "main.pdf", dst)
print(f"[v240] la pièce : {dst.name} {dst.stat().st_size} o")
print("[v240] les remplacements :")
for f in FAITS:
    print("  -", f)
