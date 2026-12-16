#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patcher_spec_v230.py — la spécification v0.15.23 (née de v0.15.22 par
copie) : L'ÉDITION DU RUN RL v0.42.0 (la commande du maître « Evaluation
avant/après au manuscrit de la publication » ; le minting préparé au
pousseur 1-clic — la porte C2/C37 exigea l'avance, les mises à jour de la
spécification vivent au geste du minting).
(a) L'en-tête, le running header et le pdftitle portés à v0.15.23.
(b) L'ANNEXE B ÉTENDUE À D306 : les décisions D289–D306 portées au tableau
    décisionnel (la cérémonie de re-signature CH-04 ; le retour
    d'expérience du recodage VoixLocale-MC au manuel agent — les
    propositions P1–P8, la table des pièges 7–38 ; le kit développeur
    v1.4.1→v1.4.3 ; le coffre neural ; la vague A7 au téléphone), la
    couverture à D75--D306.
(c) La section de version v0.15.23.

AUCUNE règle modifiée, aucune cérémonie changée, aucune valeur mesurée
touchée : la spécification de gouvernance avance par l'exactitude de ses
tableaux décisionnels. Chaque remplacement EST ANCRÉ."""
import pathlib
import shutil
import subprocess

ICI = pathlib.Path(__file__).resolve().parent
SRC = ICI.parent / "spec_v220"
for f in [SRC / "main.tex", *SRC.glob("sec-*.tex"), SRC / "chaine_cf.png"]:
    if f.exists():
        shutil.copy2(f, ICI / f.name)

M = (ICI / "main.tex").read_text(encoding="utf-8")
A = (ICI / "sec-a.tex").read_text(encoding="utf-8")
D = (ICI / "sec-d.tex").read_text(encoding="utf-8")
FAITS = []


def remplace(txt, ancien, nouveau, nom):
    if ancien not in txt:
        raise SystemExit(f"[v230] ANCRE INTROUVABLE — {nom}")
    if txt.count(ancien) != 1:
        raise SystemExit(f"[v230] ANCRE NON UNIQUE — {nom}")
    FAITS.append(nom)
    return txt.replace(ancien, nouveau)


# ---------------------------------------------------------------------------
# (a) l'en-tête et les versions (v0.15.23)
# ---------------------------------------------------------------------------
M = remplace(M, "%  PROTOCOLE TRIADE v0.15.22 — Manuscrit de spécification",
             "%  PROTOCOLE TRIADE v0.15.23 — Manuscrit de spécification",
             "l'en-tête (v0.15.23)")
M = remplace(M, r"\fancyhead[L]{\small\itshape Protocole TRIADE — spécification v0.15.22}",
             r"\fancyhead[L]{\small\itshape Protocole TRIADE — spécification v0.15.23}",
             "le running header (v0.15.23)")
M = remplace(M, "pdftitle={Protocole TRIADE v0.15.22 — spécification technique}",
             "pdftitle={Protocole TRIADE v0.15.23 — spécification technique}",
             "le pdftitle (v0.15.23)")

# ---------------------------------------------------------------------------
# (b) l'annexe B étendue à D306 (l'édition du run RL — les décisions
#     D289–D306 portées au tableau décisionnel)
# ---------------------------------------------------------------------------
A = remplace(A, "L'annexe B couvre D75--D288.", "L'annexe B couvre D75--D306.",
             "la couverture de l'annexe B (D75--D306)")
D = remplace(D, r"\section{Tableau décisionnel du coffre-fort (D75--D288)}\label{sec:annexedecisions}",
             r"\section{Tableau décisionnel du coffre-fort (D75--D306)}\label{sec:annexedecisions}",
             "le titre de l'annexe décisionnelle (D75--D306)")
NOUVELLES_LIGNES = r"""D289 & 11 déc. 2026 & La re-signature de la liste prescriptive vécue, la seconde du cycle (CH-04 à la commande du maître) : l'état 594 signé à la même clé d'ère Ed25519 (la lignée D279 ressert), le retour minimal au /Test, le commit liste + signature ensemble \\
D290 & 14 déc. 2026 & La table des pièges de convention x86-64 au manuel agent (P1 du retour d'expérience du recodage VoixLocale-MC) \\
D291 & 14 déc. 2026 & La disposition mémoire contractuelle unique, neuvième livrable de la fiche de profil (P2) \\
D292 & 14 déc. 2026 & La couverture de spécification mécanique (P3) : chaque pre/post/invariant relie au moins un vecteur \\
D293 & 14 déc. 2026 & Le recodage comme audit (P4) : tout écart entre la couche I écrite-avant-code et le comportement du programme \\
D294 & 14 déc. 2026 & La surface de la porte R10 spécifiée (P5) \\
D295 & 14 déc. 2026 & La complétude et le déterminisme du round-trip de notation (P6) \\
D296 & 14 déc. 2026 & Le traceur du kit de terrain du profil (P7) \\
D297 & 14 déc. 2026 & Le compteur de cristallisation instrumenté (P8) \\
D298 & 14 déc. 2026 & La table des pièges rendue à la mère : 7--21 (le dossier leçons-recodage-triade traité) \\
D299 & 14 déc. 2026 & Le linter étendu aux motifs détectables des pièges 7, 9, 19 (v1.4.1 du kit) \\
D300 & 14 déc. 2026 & Le livret du coffre neural : la livraison au coffre de l'artefact d'essai \\
D301 & 14 déc. 2026 & Le patron de l'interface externe au manuel § 7.7 (le 21\textsuperscript{e} piège) \\
D302 & 15 déc. 2026 & Le reste du RETEX rendu au manuel : P14, P15, P16 + le REX du kit (v0.4.9) \\
D303 & 15 déc. 2026 & Les deux restes du RETEX servis : P12 et P13 entrent au kit (v1.4.2) \\
D304 & 15 déc. 2026 & La consignation de la fin de campagne au RETEX : les pièges 31--36 et les propositions P17--P20 \\
D305 & 15 déc. 2026 & Le manuel agent passe v0.4.11 : la mère porte la table entière (les pièges 22--36, P17), le bassin et le bilan (P18), la livraison au premier scellé (P19) — et le kit v1.4.3 \\
D306 & 16 déc. 2026 & Le manuel agent passe v0.4.12 : la vague A7 au téléphone — la règle du gardien lue à sa source (piège 37, P27), le repli ne requiert jamais ce qu'il remplace (piège 38, P28) \\
"""
ANCRE_D288 = "D288 & 9 déc. 2026 & L'adjudication temps constant réutilisable : le canal structurel (le hash de trace complète, les valeurs jamais hachées), le témoin positif inéliminable, TOST et Holm (P5 de la vague 37, le chantier CH-11) \\\\\n"
D = remplace(D, ANCRE_D288, ANCRE_D288 + NOUVELLES_LIGNES,
             "les dix-huit décisions D289--D306 portées au tableau")

# ---------------------------------------------------------------------------
# (c) la section de version v0.15.23 (insérée avant celle de la v0.15.22)
# ---------------------------------------------------------------------------
NOUVELLE = r"""\subsection{Ce que change la v0.15.23}\label{sec:nouveautes1523}

La présente est la spécification de l'édition du run RL v0.42.0 (la commande
du maître du 16 décembre 2026 --- l'évaluation avant/après du run RL portée
au manuscrit de la publication ; le minting préparé au pousseur 1-clic).
Les décisions portées au tableau décisionnel : D289--D306 (la cérémonie de
re-signature de la liste prescriptive, la seconde du cycle ; le retour
d'expérience du recodage VoixLocale-MC rendu au manuel agent --- les
propositions P1--P8, la table des pièges de convention étendue 7--38, le
recodage comme audit ; le kit développeur v1.4.1 à v1.4.3 ; le livret du
coffre neural ; la vague A7 au téléphone --- la règle du gardien, le repli
qui ne requiert jamais ce qu'il remplace). Aucune règle n'est modifiée,
aucune cérémonie n'est changée, aucune valeur mesurée n'est touchée : la
spécification de gouvernance avance par l'exactitude de ses tableaux
décisionnels.

"""
ANCRE_VERSION = r"\subsection{Ce que change la v0.15.22}\label{sec:nouveautes1522}"
if ANCRE_VERSION in A:
    A = remplace(A, ANCRE_VERSION, NOUVELLE + ANCRE_VERSION,
                 "la section de version v0.15.23 (à sec-a)")
elif ANCRE_VERSION in D:
    D = remplace(D, ANCRE_VERSION, NOUVELLE + ANCRE_VERSION,
                 "la section de version v0.15.23")
else:
    raise SystemExit("[v230] l'ancre de la section de version v0.15.22 est introuvable")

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
    raise SystemExit("[v230] la compilation ÉCHOUA")
dst = ICI / "Protocole_TRIADE_v0.15.23_Specification.pdf"
shutil.copy2(ICI / "main.pdf", dst)
print(f"[v230] la pièce : {dst.name} {dst.stat().st_size} o")
print("[v230] les remplacements :")
for f in FAITS:
    print("  -", f)
