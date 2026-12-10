#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patcher_spec_v220.py — la spécification v0.15.22 (née de v0.15.21 par
copie) : L'ÉDITION N=2 v0.41.0 (la commande du maître « go édition suivante
CH-03 » — la déclaration N=2 et le κ aux registres, les deux résidus de la
porte des valeurs corrigés, le resource_type honnête).
(a) L'en-tête, le running header et le pdftitle portés à v0.15.22.
(b) L'ANNEXE B ÉTENDUE À D288 : les décisions de la reprise multi-sessions
    D284 (la vague 37 débusquage, la classe C43), D285 (le noyau
    transférable P1), D286 (la table historique corrigée), D287 (la
    taxonomie générative P2), D288 (l'adjudication temps constant P5)
    portées au tableau décisionnel, la couverture à D75--D288.
(c) La section de version v0.15.22.

AUCUNE règle modifiée, aucune cérémonie changée, aucune valeur mesurée
touchée : la spécification de gouvernance avance par l'exactitude de ses
tableaux décisionnels. Chaque remplacement EST ANCRÉ."""
import pathlib
import shutil
import subprocess

ICI = pathlib.Path(__file__).resolve().parent
SRC = ICI.parent / "spec_v210"
for f in [SRC / "main.tex", *SRC.glob("sec-*.tex"), SRC / "chaine_cf.png"]:
    if f.exists():
        shutil.copy2(f, ICI / f.name)

M = (ICI / "main.tex").read_text(encoding="utf-8")
A = (ICI / "sec-a.tex").read_text(encoding="utf-8")
D = (ICI / "sec-d.tex").read_text(encoding="utf-8")
FAITS = []


def remplace(txt, ancien, nouveau, nom):
    if ancien not in txt:
        raise SystemExit(f"[v220] ANCRE INTROUVABLE — {nom}")
    if txt.count(ancien) != 1:
        raise SystemExit(f"[v220] ANCRE NON UNIQUE — {nom}")
    FAITS.append(nom)
    return txt.replace(ancien, nouveau)


# ---------------------------------------------------------------------------
# (a) l'en-tête et les versions (v0.15.22)
# ---------------------------------------------------------------------------
M = remplace(M, "%  PROTOCOLE TRIADE v0.15.21 — Manuscrit de spécification",
             "%  PROTOCOLE TRIADE v0.15.22 — Manuscrit de spécification",
             "l'en-tête (v0.15.22)")
M = remplace(M, r"\fancyhead[L]{\small\itshape Protocole TRIADE — spécification v0.15.21}",
             r"\fancyhead[L]{\small\itshape Protocole TRIADE — spécification v0.15.22}",
             "le running header (v0.15.22)")
M = remplace(M, "pdftitle={Protocole TRIADE v0.15.21 — spécification technique}",
             "pdftitle={Protocole TRIADE v0.15.22 — spécification technique}",
             "le pdftitle (v0.15.22)")

# ---------------------------------------------------------------------------
# (b) l'annexe B étendue à D288 (la reprise multi-sessions — les décisions
#     D284–D288 portées au tableau décisionnel)
# ---------------------------------------------------------------------------
A = remplace(A, "L'annexe B couvre D75--D283.", "L'annexe B couvre D75--D288.",
             "la couverture de l'annexe B (D75--D288)")
D = remplace(D, r"\section{Tableau décisionnel du coffre-fort (D75--D283)}\label{sec:annexedecisions}",
             r"\section{Tableau décisionnel du coffre-fort (D75--D288)}\label{sec:annexedecisions}",
             "le titre de l'annexe décisionnelle (D75--D288)")
NOUVELLES_LIGNES = r"""D284 & 9 déc. 2026 & La vague 37 « débusquage » : le pivot vers l'instrument de découverte de failles pré-enregistré — la classe C43 CLAIM-SECURITY au linter d'édition à quarante-trois classes (les qualificatifs de sécurité bannis hors citation, l'exigence de périmètre sur l'audit intégral, la couverture des comptes de crashes), les chantiers P1–P6 aux plans gelés avant toute donnée \\
D285 & 9 déc. 2026 & Le noyau transférable émis et rejoué sur les douze runs Loupe (P1 de la vague 37, le chantier CH-07) : la boucle d'émission portable au bac, le rejeu au témoin d'antan, la requalification des vingt-et-un re-tués à la base corrigée \\
D286 & 9 déc. 2026 & La table historique extraire\_donnees\_v100 corrigée : la colonne pièce des runs 4 et 7 rétablie aux empreintes assertées (la commande du maître, l'édition publiée intacte) \\
D287 & 9 déc. 2026 & La taxonomie X1--X8 rendue générative : la table différentielle, les cinq sondes, la batterie falsifiée (P2 de la vague 37, le chantier CH-08) — les écarts sans sonde nommés \\
D288 & 9 déc. 2026 & L'adjudication temps constant réutilisable : le canal structurel (le hash de trace complète, les valeurs jamais hachées), le témoin positif inéliminable, TOST et Holm (P5 de la vague 37, le chantier CH-11) \\
"""
ANCRE_D283 = "D283 & 9 déc. 2026 & Les cinq plans pré-enregistrés de la vague 36 (murs-stat, roofline, héritage, oracle, L1a deux voies — les hash consignés avant toute donnée) et les deux kits au maître (formal-walls, dudect) : aucune cible re-tirée, aucun chiffre produit au labo \\\\\n"
D = remplace(D, ANCRE_D283, ANCRE_D283 + NOUVELLES_LIGNES,
             "les cinq décisions D284--D288 portées au tableau")

# ---------------------------------------------------------------------------
# (c) la section de version v0.15.22 (insérée avant celle de la v0.15.21)
# ---------------------------------------------------------------------------
NOUVELLE = r"""\subsection{Ce que change la v0.15.22}\label{sec:nouveautes1522}

La présente est la spécification de l'édition N=2 v0.41.0 (la commande du
maître du 10 décembre 2026 --- la déclaration N=2 et le $\kappa$ portés aux
registres, les deux résidus de la porte des valeurs de l'évaluation externe
corrigés, le resource type honnête au dépôt). Les décisions de la reprise
multi-sessions portées au tableau décisionnel : D284--D288 (la vague 37
« débusquage » et la classe C43 ; le noyau transférable P1 ; la table
historique corrigée ; la taxonomie générative P2 ; l'adjudication temps
constant P5). Aucune règle n'est modifiée, aucune cérémonie n'est changée,
aucune valeur mesurée n'est touchée : la spécification de gouvernance
avance par l'exactitude de ses tableaux décisionnels.

"""
ANCRE_VERSION = r"\subsection{Ce que change la v0.15.21}\label{sec:nouveautes1521}"
if ANCRE_VERSION in A:
    A = remplace(A, ANCRE_VERSION, NOUVELLE + ANCRE_VERSION,
                 "la section de version v0.15.22 (à sec-a)")
elif ANCRE_VERSION in D:
    D = remplace(D, ANCRE_VERSION, NOUVELLE + ANCRE_VERSION,
                 "la section de version v0.15.22")
else:
    raise SystemExit("[v220] l'ancre de la section de version v0.15.21 est introuvable")

(ICI / "main.tex").write_text(M, encoding="utf-8")
(ICI / "sec-a.tex").write_text(A, encoding="utf-8")
(ICI / "sec-d.tex").write_text(D, encoding="utf-8")

# ---------------------------------------------------------------------------
# LA COMPILATION (tectonic — le bac, l'outil éprouvé à la vague 36)
# ---------------------------------------------------------------------------
r = subprocess.run(["tectonic", "-X", "compile", "main.tex"],
                   cwd=ICI, capture_output=True, text=True, timeout=1200)
if r.returncode != 0:
    print(r.stdout[-3000:])
    print(r.stderr[-3000:])
    raise SystemExit("[v220] la compilation ÉCHOUA")
dst = ICI / "Protocole_TRIADE_v0.15.22_Specification.pdf"
shutil.copy2(ICI / "main.pdf", dst)
print(f"[v220] la pièce : {dst.name} {dst.stat().st_size} o")
print("[v220] les remplacements :")
for f in FAITS:
    print("  -", f)
