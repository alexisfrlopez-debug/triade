#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patcher_spec_v190.py — la spécification v0.15.19 (née de v0.15.18 par copie) :
LA VAGUE 35 (l'édition de la frontière). (a) L'en-tête, le running header et le
pdftitle portés à v0.15.19. (b) L'ORDRE DES BLOCS §1.24/§1.25 RÉPARÉ : le
paragraphe D275 (la prose de statut dérivée) suit désormais SON TITRE —
l'artefact nommé par l'évaluation de la vague 35 (le paragraphe vivait après la
section v0.15.17). (c) L'ANNEXE B ÉTENDUE À LA PLAGE RÉELLE : les décisions
D269–D276 portées au tableau décisionnel, la mention de couverture mise à
D75–D276. (d) La section de version v0.15.19 (la frontière + la partition).
Chaque remplacement EST ANCRÉ."""
import pathlib
import shutil

ICI = pathlib.Path(__file__).resolve().parent
SRC = ICI.parent / "spec_v160"
for f in [SRC / "main.tex", *SRC.glob("sec-*.tex"), SRC / "chaine_cf.png"]:
    if f.exists():
        shutil.copy2(f, ICI / f.name)

M = (ICI / "main.tex").read_text(encoding="utf-8")
A = (ICI / "sec-a.tex").read_text(encoding="utf-8")
D = (ICI / "sec-d.tex").read_text(encoding="utf-8")
FAITS = []


def remplace(txt, ancien, nouveau, nom):
    if ancien not in txt:
        raise SystemExit(f"[v190] ANCRE INTROUVABLE — {nom}")
    if txt.count(ancien) != 1:
        raise SystemExit(f"[v190] ANCRE NON UNIQUE — {nom}")
    FAITS.append(nom)
    return txt.replace(ancien, nouveau)


# ---- l'en-tête et les versions (v0.15.19) -----------------------------------
M = remplace(M, "%  PROTOCOLE TRIADE v0.15.18 — Manuscrit de spécification",
             "%  PROTOCOLE TRIADE v0.15.19 — Manuscrit de spécification",
             "l'en-tête (v0.15.19)")
M = remplace(M, r"\fancyhead[L]{\small\itshape Protocole TRIADE — spécification v0.15.18}",
             r"\fancyhead[L]{\small\itshape Protocole TRIADE — spécification v0.15.19}",
             "le running header (v0.15.19)")
M = remplace(M, "pdftitle={Protocole TRIADE v0.15.18 — spécification technique}",
             "pdftitle={Protocole TRIADE v0.15.19 — spécification technique}",
             "le pdftitle (v0.15.19)")

# ---- (b) L'ORDRE DES BLOCS RÉPARÉ : le paragraphe D275 suit son titre --------
# le paragraphe D275 (la prose de statut dérivée) vivait APRÈS la section
# v0.15.17 (l'artefact d'extraction nommé) — il remonte sous SON titre.
PARAGRAPHE_D275 = """La v0.15.16 applique à la prose de statut la règle que D274 avait posée pour l'ancrage (D275) : le
paragraphe de disponibilité des données se dérive du registre de dépôt (\\code{DEPOTS.jsonl}, douze
dépôts, dernier publié v0.26.0, édition courante non mintée), les verdicts symboliques se dérivent
du registre de preuve (\\code{PREUVES-STATUTS.json} : Tamarin L3 vérifié (rejeu bit-identique), la décomposition L1c/L2a vérifiée au bac, L1a et les lemmes entiers L1/L2 au mur
mémoire, ProVerif livré et non exécuté), l'édition accompagnée du § 2.1 du manuscrit est la
v0.15.16, le ratio par multiplication s'écrit dans l'ordre canonique et le titre de l'annexe B se
recompose du contenu de sa table. Quatre classes de linter les vérifient : C21, C22, C23, C24.

"""
# il vit actuellement entre la première phrase de la v0.15.17 et sa suite
TITRE_D275 = "\\subsection{Ce que change la v0.15.16 — la prose de statut dérivée (D275)}\\label{sec:nouveautes1515}\n"
assert TITRE_D275 in A, "le titre D275 est introuvable"
assert PARAGRAPHE_D275 in A, "le paragraphe D275 est introuvable (ancre)"
# 1. le retirer de sa place fautive (après la section v0.15.17)
A = remplace(A, "\n" + PARAGRAPHE_D275, "\n", "le paragraphe D275 retiré de sa place fautive")
# 2. le remettre sous SON titre
A = remplace(A, TITRE_D275, TITRE_D275 + "\n" + PARAGRAPHE_D275,
             "le paragraphe D275 remis sous son titre (l'ordre réparé)")

# ---- (c) L'ANNEXE B ÉTENDUE : la couverture et les huit décisions ------------
A = remplace(A, "L'annexe B couvre D75--D268.", "L'annexe B couvre D75--D276.",
             "la couverture de l'annexe B (D75--D276)")
D = remplace(D, r"\section{Tableau décisionnel du coffre-fort (D75--D268)}\label{sec:annexedecisions}",
             r"\section{Tableau décisionnel du coffre-fort (D75--D276)}\label{sec:annexedecisions}",
             "le titre de l'annexe décisionnelle (D75--D276)")
NOUVELLES_LIGNES = r"""D269 & 24 nov. 2026 & La porte lit la prose : quinze classes, quatre résidus soldés (la classe C25 refuse tout écart au registre des cibles) \\
D270 & 24 nov. 2026 & L'ancrage de transparence est appliqué ; le coffre durci sur copies (les vérifications hors ligne au même geste que le journal) \\
D271 & 24 nov. 2026 & L'audit tiré par le contenu, le registre des statuts, le ré-ancrage des pièces à chaque édition \\
D272 & 24 nov. 2026 & La cible relative, les contextes d'exécution, le compte des fault, la péremption \\
D273 & 24 nov. 2026 & La borne dérivée du journal, les harnais par bloc, les cibles relatives (CIB-HARNAIS-200, CIB-AES-105) \\
D274 & 24 nov. 2026 & Le statut se dérive, le compte se recompose, le titre s'aligne (la vague de l'audit) \\
D275 & 24 nov. 2026 & La prose de statut se dérive : dépôts, preuves, titre d'annexe (les classes C21--C24) \\
D276 & 24 nov. 2026 & Le registre des cibles, le sujet nommé, la classe C25 (la seule autorité) \\
"""
D = remplace(D, "D268 & 24 nov. 2026 & La porte de génération porte le linter : onze classes fail-closed, six résidus soldés, quatre contrôles négatifs \\\\\n",
             "D268 & 24 nov. 2026 & La porte de génération porte le linter : onze classes fail-closed, six résidus soldés, quatre contrôles négatifs \\\\\n" + NOUVELLES_LIGNES,
             "les huit décisions D269--D276 portées au tableau")

# ---- (d) la section de version v0.15.19 -------------------------------------
NOUVELLE = r"""\subsection{Ce que change la v0.15.19}\label{sec:nouveautes1519}

La v0.15.19 porte la frontière et la partition de la vague 35 (l'édition de la
frontière du manuscrit v0.39.0) : le tableau décisionnel étendu à la plage
réelle du journal (D75--D276 : les huit décisions D269--D276 portées, la
couverture dite exacte) ; l'ordre des blocs de la v0.15.16 réparé — le
paragraphe D275 suit désormais son titre, l'artefact nommé par l'évaluation
de la vague 35 ; la campagne des murs formels close à la frontière publiée
(la courbe du mur à quatre tailles jusqu'à 82 Gio — un runtime A100 au-delà
de l'échelle 64 Go nommée, les cinq rejeux aux verdicts identiques aux cinq
environnements, l'écart d'environnement nommé : Ubuntu 24.04.4 et Maude 3.2
par apt) ; la partition valeurs/statuts (la note D.11 du manuscrit) : la
prose de statut — disponibilité des données, plage des décisions, comptes
des journaux — se \textbf{dérive} des registres à chaque génération, jamais
une prose figée. Aucune règle modifiée, aucune couche d'exécution ajoutée,
aucune valeur mesurée modifiée : le protocole consigne, il ne légifère pas
(le modèle D180).

"""
A = remplace(A, r"\section{La couche I : format normalisé des spécifications}\label{sec:coucheI}",
             NOUVELLE + r"\section{La couche I : format normalisé des spécifications}\label{sec:coucheI}",
             "la section de version v0.15.19")

(ICI / "main.tex").write_text(M, encoding="utf-8")
(ICI / "sec-a.tex").write_text(A, encoding="utf-8")
(ICI / "sec-d.tex").write_text(D, encoding="utf-8")
print(f"[v190] {len(FAITS)} remplacements ancrés :")
for f in FAITS:
    print(f"  - {f}")
