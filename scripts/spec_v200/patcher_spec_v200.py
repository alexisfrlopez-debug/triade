#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patcher_spec_v200.py — la spécification v0.15.20 (née de v0.15.19 par
copie) : LA VAGUE 35 LA SUITE (l'édition de la requalification v0.40.0).
(a) L'en-tête, le running header et le pdftitle portés à v0.15.20.
(b) L'ANNEXE B ÉTENDUE À D278 : les décisions D277 (la vague 35 aux prompts
3-6 et 8) et D278 (la requalification d'échelle) portées au tableau
décisionnel, la mention de couverture mise à D75--D278.
(c) La section de version v0.15.20 (la requalification + la classe C40).
Chaque remplacement EST ANCRÉ."""
import pathlib
import shutil

ICI = pathlib.Path(__file__).resolve().parent
SRC = ICI.parent / "spec_v190"
for f in [SRC / "main.tex", *SRC.glob("sec-*.tex"), SRC / "chaine_cf.png"]:
    if f.exists():
        shutil.copy2(f, ICI / f.name)

M = (ICI / "main.tex").read_text(encoding="utf-8")
A = (ICI / "sec-a.tex").read_text(encoding="utf-8")
D = (ICI / "sec-d.tex").read_text(encoding="utf-8")
FAITS = []


def remplace(txt, ancien, nouveau, nom):
    if ancien not in txt:
        raise SystemExit(f"[v200] ANCRE INTROUVABLE — {nom}")
    if txt.count(ancien) != 1:
        raise SystemExit(f"[v200] ANCRE NON UNIQUE — {nom}")
    FAITS.append(nom)
    return txt.replace(ancien, nouveau)


# ---- (a) l'en-tête et les versions (v0.15.20) --------------------------------
M = remplace(M, "%  PROTOCOLE TRIADE v0.15.19 — Manuscrit de spécification",
             "%  PROTOCOLE TRIADE v0.15.20 — Manuscrit de spécification",
             "l'en-tête (v0.15.20)")
M = remplace(M, r"\fancyhead[L]{\small\itshape Protocole TRIADE — spécification v0.15.19}",
             r"\fancyhead[L]{\small\itshape Protocole TRIADE — spécification v0.15.20}",
             "le running header (v0.15.20)")
M = remplace(M, "pdftitle={Protocole TRIADE v0.15.19 — spécification technique}",
             "pdftitle={Protocole TRIADE v0.15.20 — spécification technique}",
             "le pdftitle (v0.15.20)")

# ---- (b) l'annexe B étendue à D278 -------------------------------------------
A = remplace(A, "L'annexe B couvre D75--D276.", "L'annexe B couvre D75--D278.",
             "la couverture de l'annexe B (D75--D278)")
D = remplace(D, r"\section{Tableau décisionnel du coffre-fort (D75--D276)}\label{sec:annexedecisions}",
             r"\section{Tableau décisionnel du coffre-fort (D75--D278)}\label{sec:annexedecisions}",
             "le titre de l'annexe décisionnelle (D75--D278)")
NOUVELLES_LIGNES = r"""D277 & 6 déc. 2026 & La vague 35 aux prompts 3-6 et 8 : CIB-ADD-STRUC tenue 18/18 sous contrainte client (656 tokens médians), le couloir PIPE-MCA mesuré au métal (CIB-AES-512-INTER manquée à 4,29$\times$/4,12$\times$, la parité FIPS 197 256/256), la décomposition par paires livrée (dix modèles CF3-v3e), l'E2E composé tenu (14,90 $\times$ C, OPT-22), les artefacts transférables extraits \\
D278 & 6 déc. 2026 & La requalification d'échelle : la courbe du mur à cinq tailles aux opérandes exacts (l'écart 14,3 $\to$ 14,0 Gio nommé), les qualificatifs bornés à leurs opérandes, la classe C40 CLAIM-SCALE au linter à quarante classes \\
"""
D = remplace(D, "D276 & 24 nov. 2026 & Le registre des cibles, le sujet nommé, la classe C25 (la seule autorité) \\\\\n",
             "D276 & 24 nov. 2026 & Le registre des cibles, le sujet nommé, la classe C25 (la seule autorité) \\\\\n" + NOUVELLES_LIGNES,
             "les deux décisions D277--D278 portées au tableau")

# ---- (c) la section de version v0.15.20 ---------------------------------------
NOUVELLE = r"""\subsection{Ce que change la v0.15.20}\label{sec:nouveautes1520}

La v0.15.20 porte la requalification d'échelle de la vague 35 la suite
(l'édition v0.40.0 du manuscrit) : la courbe du mur recomposée des sorties
brutes à \textbf{cinq tailles} (11,2 $\cdot$ 14,0 $\cdot$ 22,0 $\cdot$ 49,5
$\cdot$ 82,0 Gio — l'opérande « 14,3 Gio » publié à la v0.39.0 corrigé au
quotient exact 14,0 de l'ulimit consigné, la glisse de transcription nommée,
aucune valeur mesurée touchée) ; les \textbf{qualificatifs d'échelle bornés
à leurs opérandes} (la lecture recomposable : le temps-au-mur croissant
globalement $\times$2,70 sur la plage $\times$7,32, non monotone au point
14,0 Gio [$-4,3$\,\%], quasi constant de 22,0 à 49,5 Gio [$+0,8$\,\%],
l'ajustement log-log aux cinq points $T \sim M^{0,47}$ [$R^2 = 0,87$] — la
croissance sous-linéaire à rendements décroissants ; « superlinéarité
démontrée », « strictly longer », « un ordre de grandeur ($\times$3,7) »,
« inattaquable » et « CLOS » retirés de la prose vivante, l'histoire citée
demeure) ; la frontière bornée au \textbf{périmètre éprouvé} (structurel
au-delà : non revendiqué — aucun run sans plafond ne sépare le mur de
l'outil du mur du problème) ; la classe \textbf{C40 CLAIM-SCALE} au linter
de l'édition (quarante classes : tout qualificatif d'échelle porte ses
opérandes et un test de recomposition, la mutation d'un opérande ou d'un
qualificatif est un refus nommé) ; les rejeux aux six environnements et les
verdicts neufs de la vague au registre des cibles (CIB-ADD-STRUC tenue,
CIB-AES-512-INTER manquée, CIB-E2E-COMPOSE tenue). Aucune règle modifiée,
aucune couche d'exécution ajoutée, aucune valeur mesurée modifiée : le
protocole consigne, il ne légifère pas (le modèle D180).

"""
A = remplace(A, r"\section{La couche I : format normalisé des spécifications}\label{sec:coucheI}",
             NOUVELLE + r"\section{La couche I : format normalisé des spécifications}\label{sec:coucheI}",
             "la section de version v0.15.20")

(ICI / "main.tex").write_text(M, encoding="utf-8")
(ICI / "sec-a.tex").write_text(A, encoding="utf-8")
(ICI / "sec-d.tex").write_text(D, encoding="utf-8")
print(f"[v200] {len(FAITS)} remplacements ancrés :")
for f in FAITS:
    print(f"  - {f}")
