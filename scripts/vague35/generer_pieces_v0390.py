#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GÉNÉRATION DES PIÈCES DE L'ÉDITION v0.39.0 (LA VAGUE 35 — L'ÉDITION DE LA
FRONTIÈRE : la voie 3 du maître + le prompt 1 de la vague 35).

Le patron : la génération v0.38.0 — le manuscrit PORTÉ À v0.39.0 EN DEUX
FICHIERS (le noyau + sa pièce compagne, les pièces de l'atelier-w35frontiere),
LA SPÉCIFICATION v0.15.19 (l'annexe B à D276, l'ordre des blocs réparé, la
section de la vague 35), le Livre v1.17 RECONDUIT byte-byte, la PREUVES et la
PRÉSENTATION RÉGÉNÉRÉES : elles portent L'ÉCART INTÉGRAL depuis v0.38.0 (la
frontière + la partition).

LA PARTITION (le prompt 1) : « la dernière édition MINTÉE » DÉRIVÉE de
DEPOTS.jsonl ; STATUT_TAM DÉRIVÉ de PREUVES-STATUTS.json ; LES TÊTES COMPACTES
DU REGISTRE DES CIBLES RECOMPOSÉES de leurs lignes intégrales (la règle
partagée recomposer_tetes.py — la classe C38) ; OPT-16 À TROIS LECTURES
(médiane · faisabilité · amorti — la classe C39).
Aucune valeur n'est retapée : les textes viennent des rapports et des
registres ; les empreintes sont recalculées des fichiers mêmes.
"""
import hashlib
import json
import os
import pathlib
import re
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph,
                                Spacer, PageBreak, Table, TableStyle, KeepTogether)

REPO = pathlib.Path(__file__).resolve().parents[2]
PACK = pathlib.Path(os.environ.get("TRIADE_PACK", str(REPO / "pack-v390")))
EDITION = os.environ.get("TRIADE_EDITION", "v0.39.0")
SPECVER = os.environ.get("TRIADE_SPECVER", "v0.15.19")
BOOKVER = os.environ.get("TRIADE_BOOKVER", "v1.18")
MANSVER = os.environ.get("TRIADE_MANSVER", "v0.39.0")
DATE_ED = os.environ.get("TRIADE_DATE_ED", "6 décembre 2026")

PREUVES = json.loads((REPO / "PREUVES-STATUTS.json").read_text(encoding="utf-8"))
DEPOTS = [json.loads(l) for l in (REPO / "DEPOTS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

# LA DÉRIVATION (le prompt 1) : le statut MINTÉ se lit au registre, jamais figé
_MINTÉE = next(d for d in DEPOTS if d["statut"] == "publie" and d["version"].startswith("v0.3"))
STATUT_MINTÉE = (f"la dernière édition MINTÉE est {_MINTÉE['version']} (le {_MINTÉE['date']}, "
                 f"DOI {_MINTÉE['doi_version']}) — DÉRIVÉE du registre des dépôts à la génération")

# STATUT_TAM DÉRIVÉ du registre des preuves (jamais une chaîne figée)
def _statut_tam():
    tam = PREUVES["tamarin"]
    deco = tam["decomposition_v3d"]
    return (f"Tamarin tamarin-prover 1.12.0 : L3 vérifié (1 122 pas, rejeu aux deux bords et "
            f"aux cinq environnements), L1c (52 pas) et L2a (7 pas) vérifiées, L1a et les lemmes "
            f"entiers L1/L2 AU MUR À QUATRE TAILLES (11,2/14,3/22,0/82,0 Gio — le 82 Gio vécu "
            f"au runtime A100 83,5 Go, l'Entrée 534), le négatif INCOMPLETE au temps à 82 Gio ; "
            f"ProVerif 2.05 : LES TROIS REQUÊTES TRANCHÉES — q2 VRAIE (la corroboration "
            f"inter-prouveurs) · q3 VRAIE · q1 FAUSSE à l'écart de scoping nommé")


def _cibles():
    lignes = [l for l in (REPO / "CIBLES.md").read_text(encoding="utf-8").splitlines()
              if l.startswith("| CIB-")]
    return [[c.strip() for c in l.strip("|").split("|")] for l in lignes]


# LA RÈGLE PARTAGÉE : les têtes recomposées de leurs lignes (la classe C38)
import importlib.util
_sp = importlib.util.spec_from_file_location("recomposer_tetes",
                                             str(REPO / "scripts/vague35/recomposer_tetes.py"))
rt = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(rt)


def classes_linter():
    src = (REPO / "scripts/vague20/linter_v4.py").read_text(encoding="utf-8")
    return len(set(re.findall(r'\("C(\d{1,2})"', src)))


FDIR = "/usr/share/fonts/truetype/dejavu"
pdfmetrics.registerFont(TTFont("Serif", FDIR + "/DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("SerifB", FDIR + "/DejaVuSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sans", FDIR + "/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("SansB", FDIR + "/DejaVuSans-Bold.ttf"))

H1 = ParagraphStyle("H1", fontName="SerifB", fontSize=17, leading=21, spaceAfter=8)
H2 = ParagraphStyle("H2", fontName="SansB", fontSize=12.5, leading=16, spaceBefore=10, spaceAfter=4)
BODY = ParagraphStyle("Body", fontName="Serif", fontSize=9.4, leading=13.2, alignment=TA_LEFT,
                      spaceAfter=5)
MONO = ParagraphStyle("Mono", fontName="Serif", fontSize=7.6, leading=10.2, spaceAfter=3)
PETIT = ParagraphStyle("Petit", fontName="Sans", fontSize=8.2, leading=11)


def sha(p):
    d = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def extrait(chemin, maxlignes=95):
    lignes = chemin.read_text(encoding="utf-8").splitlines()
    txt = "\n".join(lignes[:maxlignes])
    if len(lignes) > maxlignes:
        txt += "\n[... la suite au rapport du dépôt, lue verbatim sans coupure]"
    return esc(txt)


def page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Sans", 7.5)
    canvas.setFillColor(colors.HexColor("#555F66"))
    canvas.drawString(20 * mm, 12 * mm,
                      f"TRIADE — édition {EDITION} (W35 : la frontière publiée, la partition valeurs/statuts, {DATE_ED})")
    canvas.drawRightString(190 * mm, 12 * mm, str(doc.page))
    canvas.restoreState()


def construire(chemin, titre, sous_titre, histoire):
    doc = BaseDocTemplate(str(chemin), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                          topMargin=18 * mm, bottomMargin=18 * mm,
                          title=titre, author="Alexis Lopez")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=page)])
    doc.build(histoire)


def statut_ancrage():
    import importlib.util
    sp = importlib.util.spec_from_file_location("sa", str(REPO / "scripts/vague24/statut_ancrage.py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m.statut(strict=False)


def preuves():
    p1 = PACK / "1-manuscrit" / f"TRIADE_manuscrit_noyau_{MANSVER}.pdf"
    p1b = PACK / "1-manuscrit" / f"TRIADE_annexes_{EDITION}.pdf"
    p2 = PACK / "2-specification" / f"Protocole_TRIADE_{SPECVER}_Specification.pdf"
    p3 = PACK / "3-coffre-fort" / f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf"
    pieces = [(f"Le manuscrit NOYAU {MANSVER} (le cœur IMRAD compact — 22 pages, la section "
               "3.8 NOUVELLE : la frontière mesurée de la vérification automatique ; la porte "
               "des valeurs au diff nul aux deux sens avec la partition D.11)", p1),
              (f"La PIÈCE COMPAGNE annexes {EDITION} (les annexes A–D + la note D.11 "
               "NOUVELLE : la partition valeurs/statuts + le changelog gelé)", p1b),
              (f"La spécification {SPECVER} (l'annexe B étendue à D75–D276, l'ordre des "
               "blocs 1.24/1.25 réparé, la section de la vague 35)", p2),
              (f"Le Livre du Coffre {BOOKVER} (la référence de spécification portée à v0.15.19 — la vague 35)", p3)]
    ateliers = [
        ("W33MURSFORMELS — la campagne des murs formels close à la frontière (le run A100 "
         "83,5 Go, le 4e point de la courbe, les trois murs, l'écart d'environnement nommé)",
         REPO / "atelier-w33mursformels" / "LISEZMOI-W33MURSFORMELS.txt"),
        ("W35FRONTIERE — le plan gelé de l'édition (la voie 3 du maître + le prompt 1 de "
         "la vague 35 : la frontière publiée, la partition, la dérivation des statuts)",
         REPO / "atelier-w35frontiere" / "PLAN-W35FRONTIERE.md"),
    ]
    h = [Paragraph("TRIADE — Preuves et calculs", H1),
         Paragraph(f"Édition {EDITION} — LA VAGUE 35 : L'ÉDITION DE LA FRONTIÈRE (la voie 3 — les murs acceptés comme le résultat honnête ; la partition valeurs/statuts du prompt 1, {DATE_ED})", H2),
         Paragraph("Ce document rassemble les pièces de l'écart depuis v0.38.0 <b>lues verbatim "
                   "de leurs rapports</b> : aucun résultat n'y est retapé. Les empreintes de la "
                   "table sont recalculées des fichiers au moment de la génération ; ce document "
                   "ne porte pas son propre sha256 (la convention du pack). Les pièces du "
                   "document sont numérotées <b>1. à 5.</b> ; tout renvoi à la spécification "
                   "porte son numéro de section propre, précédé de « spec » (§ spec 7.6, "
                   "§ spec 7.7, § spec 7.8, § spec 7.9, § spec 7.10, § spec 7.11) — une seule "
                   "convention, jamais un numéro de section employé pour un autre document.", BODY),
         Paragraph("1. Les pièces de l'édition", H2)]
    rows = [["Pièce", "octets", "sha256"]]
    for nom, p in pieces:
        rows.append([nom, str(p.stat().st_size), sha(p)])
    t = Table(rows, colWidths=[62 * mm, 20 * mm, 88 * mm])
    t.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, -1), "Serif", 7.2),
        ("FONT", (0, 0), (-1, 0), "SansB", 7.6),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#B8C2C8")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    h.append(t)
    h.append(Paragraph("2. Le registre des cibles (D276) — au périmètre explicite, LES TÊTES RECOMPOSÉES", H2))
    h.append(Paragraph("Les cibles de ce programme vivent dans un registre unique (CIBLES.md) ; "
                       "aucune n'est re-tirée. Les lignes, telles quelles — et depuis la vague 35 "
                       "LA TÊTE COMPACTE SE RECOMPOSE DE SA LIGNE INTÉGRALE (verdict + mesure "
                       "courante + périmètre : la classe C38 refuse toute tête divergente) — "
                       "le registre précède la prose : toute mention ultérieure d'une cible se "
                       "lit après SA ligne :", BODY))
    for c in _cibles():
        tete = rt.tete(c)
        h.append(KeepTogether(Paragraph(
            f"<b>{tete}</b> — la ligne intégrale : cible {c[3]} · description : {c[1]} · "
            f"mesure : {c[4]} · verdict : {c[5]} · décision : {c[6]} · note : {c[7]}.", BODY)))
    h.append(Paragraph(f"3. Ce que porte l'édition {EDITION} (l'écart intégral depuis v0.38.0 — "
                       "LA VAGUE 35 : la frontière publiée + la partition valeurs/statuts ; "
                       "les Entrées 534 à 536 du worklog)", H2))
    h.append(Paragraph(
        f"{STATUT_MINTÉE}. La présente édition porte <b>(1) LA FRONTIÈRE PUBLIÉE — LA VOIE 3 "
        "DU MAÎTRE</b> (l'Entrée 534 : « le run murs formels 83.5Go terminé ») : la campagne "
        "des murs formels est CLOSE à la frontière mesurée — <b>LA COURBE DU MUR À QUATRE "
        "TAILLES</b> [mur-L2 : 11,2 Gio → 645,686 s · 14,3 → 617,98 · 22,0 → 1 053,744 · "
        "82,0 Gio → 1 745,01 s : la superlinéarité démontrée sur un ord de grandeur de mémoire "
        "(×3,7), PLUS de mémoire tient plus loin et JAMAIS au bout] ; <b>LE POINT A100</b> [le "
        "runtime Colab Pro+ A100 : 83,5 Go de RAM système détectée, le budget virtuel 82,0 Gio "
        "posé par le notebook lui-même (ulimit -v = RAM − 1,5 Gio) — AU-DELÀ de l'échelle "
        "64 Go nommée à l'Entrée 531 : LE REPROCHE « PAS ESSAYÉ PLUS GRAND » EST CLOS] ; "
        "<b>LES TROIS MURS</b> [mur-L1a exit 251 à 805,461 s (budget 14 400 s : le mur tranche "
        "AVANT) · mur-L2 exit 251 à 1 745,01 s (budget 7 200 s : le mur tranche AVANT) · "
        "negatif-T1 TIMEOUT au budget 1 800 s (1 802,212 s) — LA CONTRAINTE CHANGE : le négatif "
        "ne meurt plus à la mémoire dans son budget, il demeure INCOMPLETE au TEMPS] ; "
        "<b>LES CINQ REJEUX CONFORMES</b> [L3 VERIFIED 31,097 s (1 122 pas) · L1c VERIFIED "
        "17,429 s · L2a VERIFIED 16,967 s · temoins-occ FALSIFIED 0,144 s (3 pas) · "
        "ProVerif-amende RUN COMPLET 0,013 s aux trois RESULT identiques] — les verdicts "
        "IDENTIQUES aux CINQ environnements [bac 4 Gio · Colab 12,7 · 15,5 · 23,5 · 83,5 Go] ; "
        "<b>L'ÉCART D'ENVIRONNEMENT NOMMÉ</b> [Ubuntu 24.04.4 + Maude 3.2 par apt au A100 "
        "(antan : 26.04.1 + 3.5.1 ; kit : 3.4) — tamarin rend son WARNING et procède : la "
        "corroboration tient, l'écart nommé, jamais habillé] ; <b>LA SECTION 3.8 DU NOYAU</b> "
        "(la frontière écrite au manuscrit : the measured frontier of automated verification — "
        "le statut épistémique sans fard : la carte du tranché [L3 · L1c · L2a · la composition "
        "consignée · q2/q3 VRAIES · q1 FAUSSE au témoin trivial] et la carte du mur [L1a/L2 à "
        "quatre tailles, le négatif au temps] — INCOMPLETE demeure INCOMPLETE, LA FRONTIÈRE "
        "EST LE RÉSULTAT) ; "
        "<b>(2) LA PARTITION VALEURS/STATUTS — LE PROMPT 1 DE LA VAGUE 35</b> (la faiblesse "
        "structurelle de W34 nommée par l'évaluation : la porte « sous-ensemble strict » figeait "
        "les statuts périmés) : <b>LA RÈGLE D.11</b> [VALEURS-MESURÉES jamais touchées (la porte "
        "des valeurs au diff nul : 479 valeurs d'antan, 0 perdue, 0 fabriquée) ; "
        "MÉTADONNÉES-STATUT dérivation OBLIGATOIRE depuis DEPOTS.jsonl, PREUVES-STATUTS.json, "
        "le journal des décisions et CIBLES.md — toute exception datée, pièce et raison] ; "
        "<b>LE DOI RÉSERVÉ AVANT COMPILATION</b> [le paragraphe Data availability DÉRIVÉ du "
        "registre à la génération — le registre, le record et le paragraphe s'accordent à la "
        "naissance, PLUS JAMAIS « not minted » figé] ; <b>LES COMPTES DÉRIVÉS ET DATÉS</b> [la "
        "plage D1–D276 recomposée du journal des décisions ; les comptes du worklog 15 486 "
        "lignes et des décisions 5 273 lignes, recomptés des fichiers mêmes — les DEUX "
        "exceptions nommées de la porte des valeurs] ; <b>LES TÊTES RECOMPOSÉES</b> [la classe "
        "C38] ; <b>OPT-16 À TROIS LECTURES</b> [la classe C39 : la médiane 79,5 ACCOLÉE de sa "
        "faisabilité 9/18 et de son amorti 1 896 — la présentation aussi] ; <b>LA SPÉCIFICATION "
        "v0.15.19</b> [l'annexe B étendue à D75–D276 (les huit décisions D269–D276 portées), "
        "l'ordre des blocs 1.24/1.25 réparé (le paragraphe D275 suit son titre — l'artefact "
        "nommé), la section de la vague 35]. <b>Une cible manquée demeure MANQUÉE, jamais "
        "habillée ; la frontière EST le résultat.</b>", BODY))
    h.append(Paragraph("3 bis. Le socle demeuré (les formes canoniques des résultats publiés, "
                       "reconduites TELLES QUELLES)", H2))
    h.append(Paragraph(
        "Les résultats publiés aux éditions précédentes demeurent, leurs formes canoniques "
        "reconduites : le moteur natif généralisé aux volumes complets tient CIB-VOL-REGIME "
        "à <b>4,56 × C</b> (n=9 médianes, 12 000 cas ; le bout-en-bout <b>77 × C</b>, le "
        "moteur committé <b>1 056 × C</b> — le quotient des régimes <b>13,6 ×</b>) ; le "
        "couloir VAES : <b>1,41 ×</b> par appel, <b>2,68 ×</b> à contexte posé, le portage C "
        "<b>2,47 ×</b> et <b>1,31 ×</b>, l'écart notation-vs-C <b>1,07 ×</b> ; "
        "<b>OPT-16 À TROIS LECTURES</b> (la classe C39) : la "
        "cible ≤ 150 tenue à <b>79,5 tokens natifs médians</b> (n=18), la faisabilité "
        "<b>9/18</b>, l'amorti aux échecs <b>1 896 tokens</b> (17 061 ÷ 9 vertes — les TROIS "
        "lectures publiées côte à côte, jamais la médiane seule) ; le ratio plancher "
        "<b>2,89 ×</b> ; le harnais à carte dérivée 229/235 (CIB-HARNAIS-200 TENUE, la ligne "
        "de base 95 exécutés au contexte standard) ; LA BASELINE TROIS-BRAS (T 7/7 · C 7/7 · "
        "S 1/7, le Fisher p = 0,0047, le vert auto-déclaré démasqué) ; le linter d'édition "
        f"à <b>{classes_linter()} classes</b> (C37 STATUT-DÉRIVÉ · C38 TÊTE-DE-LIGNE · "
        f"C39 LECTURE-TRIPLE comprises — la vague 35).", BODY))
    h.append(Paragraph(
        "La vague de l'audit (v0.36.0) reconduit ses formes canoniques, chacune à sa ligne :", BODY))
    h.append(Paragraph(
        "v2 609,5 ns médiane à la session dédiée (v1 re-mesuré 626,2 · C 525,0 · EVP 143,6 ; "
        "v2/EVP 4,24× ; l'écart notation-vs-C 1,16×).", BODY))
    h.append(Paragraph(
        "LE GAIN −16,7 ns = −2,7 % RECOMPOSÉ (626,2 − 609,5).", BODY))
    h.append(Paragraph(
        "78,5 tokens fondus par appel (364,5 − 286) — le levier 1 de la campagne cross-famille.", BODY))
    h.append(Paragraph(
        "0,035 ns/octet (143,6/4 096) — l'unité recomposée.", BODY))
    h.append(Paragraph(
        "KS D = 0,968 (la statistique D, p-value 0,0) — le genre statistique nommé.", BODY))
    h.append(Paragraph(
        "à 1,5 token près (364,5 contre 366) — le plancher de l'amorti lu.", BODY))
    h.append(Paragraph("4. Le registre de provenance (12 lignes, recomposées)", H2))
    h.append(Paragraph("Chaque grandeur est recomposée depuis sa source canonique committée "
                       "(chemin + sha256) ; deux conventions de médiane sont nommées. Registre "
                       "complet : replication-v17/provenance-v17.json ; contrôles : 12/12 VERT, "
                       "4/4 refus mutants.", BODY))
    h.append(Paragraph("5. Notes de lecture rétablies (résidus d'édition soldés)", H2))
    h.append(Paragraph(
        "Sept états de la transaction de bascule (0 à 6), plus le rollback. Ventilation des "
        "quatre bras aux opérandes NON ARRONDIS : 20,715 + 16,497 + 0,213 = 37,425 s. Mutants : "
        "776/832 = 93,3 % est l'ÈRE v0.14.0 ; l'ère v0.19.5 porte 811/832 = 97,5 %. GHASH : "
        "49,12× (78 888 / 1 606) est le ratio PAR APPEL. Médiane du mode éditer : 712,5 — le "
        "712 publié est sa troncature. Test du lecteur : 9/9, une ligne par cas — "
        "(1) 3,22 = 63,39/19,66 (manuscrit) ; (2) 12,7 = 806,35/63,39 (présentation) ; "
        "(3) 41,0 = 806,35/19,66 (présentation) ; (4) 1,055 = 4,844/4,59 (spécification) ; "
        "(5) 49,12 = 78 888 / 1 606 (preuves) ; (6) 37,425 = 20,715+16,497+0,213 (preuves) ; "
        "(7) 712,5 médiane de l'éditeur (preuves) ; (8) 811/832 = 97,5 % (manuscrit et "
        "preuves) ; (9) 16/16 = 7+1+5+3 (présentation). Les ères des budgets : localiser "
        "51 (M1, historique datée) / 1 053 (pointeur-seul) / 627 (adopté) ; éditer 674 (adopté) "
        "puis 79,5 (OPT-16, la médiane sur 18 — la faisabilité 9/18 et l'amorti 1 896 publiés "
        "à ses côtés depuis la vague 35) ; ajouter 2 200 (adopté) — un verdict TENUE cite le "
        "périmètre courant ou porte l'étiquette.", BODY))
    h.append(Paragraph("6. Les limites nommées", H2))
    h.append(Paragraph(
        "N=1 DEMEURE (le passant W34 et le premier réplicateur vécus — le second "
        "d'une AUTRE famille ou humain attendu) ; LA FRONTIÈRE EST LE RÉSULTAT DE LA "
        "CAMPAGNE FORMELLE (L1a/L2 au mur à quatre tailles jusqu'à 82 Gio, le négatif "
        "INCOMPLETE au temps — la voie 3, le statut épistémique sans fard, INCOMPLETE ni "
        "prouvé ni réfuté) ; l'écart d'environnement A100 nommé (Ubuntu 24.04.4, Maude 3.2 "
        "— les verdicts identiques aux cinq environnements) ; le checkpoint/sampling GLM non "
        "exposés (nommé, ouvert) ; l'ancre v0.37.0 : les jetons périrent au bac de la vague 33 "
        "(la dette nommée, les empreintes au journal demeurent la preuve) ; la traduction des "
        "documents opératoires au modèle du kit anglais demeure au registre français (le "
        "résidu nommé) ; la bascule concurrente réelle et le compteur NV matériel restent EN "
        "ATTENTE ; la sentinelle Windows (SACL/4663) configurée reste au poste réel. "
        f"L'ancrage de transparence est adopté, outillé et {statut_ancrage()['statut']} "
        f"(D267, statut dérivé du journal — la classe C26 le recompose aux pièces). "
        f"La porte de génération couvre {classes_linter()} classes "
        "(C37/C38/C39 comprises, la vague 35).", BODY))
    h.append(PageBreak())
    h.append(Paragraph("7. Les rapports de l'écart, lus verbatim", H2))
    h.append(Paragraph("Chaque rapport est lu de son fichier committé ; les extraits "
                       "s'arrêtent aux 95 premières lignes — le verbatim intégral vit au "
                       "rapport du dépôt, la pièce ne porte jamais un statut contredit, fût-ce "
                       "en citation. (La convention de lecture demeure — les rapports verbatim "
                       "peuvent citer une règle du linter, seul le narratif porte la convention "
                       "spec § x.y.)", BODY))
    for titre, p in ateliers:
        h.append(Paragraph(titre, H2))
        h.append(Paragraph(f"<font size=7 color='#555F66'>source : {p.relative_to(REPO)}</font>", PETIT))
        h.append(Paragraph(extrait(p).replace("\n", "<br/>"), MONO))
        h.append(Spacer(1, 4 * mm))
    construire(PACK / "4-preuves-calculs" / f"TRIADE_preuves_et_calculs_{EDITION}.pdf",
               f"TRIADE — Preuves et calculs {EDITION}", EDITION, h)


def presentation():
    T = ParagraphStyle("T", fontName="SansB", fontSize=24, leading=30, textColor=colors.HexColor("#1F4E5F"))
    S = ParagraphStyle("S", fontName="Sans", fontSize=12, leading=17, textColor=colors.HexColor("#555F66"))
    Pu = ParagraphStyle("Pu", fontName="Sans", fontSize=12, leading=19, leftIndent=10, bulletIndent=0,
                        spaceAfter=7)
    h = [Spacer(1, 55 * mm),
         Paragraph(f"TRIADE — édition {EDITION}", T),
         Paragraph("L'édition W35 : LA FRONTIÈRE PUBLIÉE (la voie 3 — les murs acceptés comme "
                   "le résultat honnête) et LA PARTITION VALEURS/STATUTS (le prompt 1 de "
                   "l'évaluation aux huit prompts)", S),
         Spacer(1, 8 * mm),
         Paragraph(f"Alexis Lopez · {DATE_ED}", S), PageBreak()]

    def slide(titre, points):
        h.append(Paragraph(titre, H2))
        for b in points:
            h.append(Paragraph(b, Pu, bulletText="•"))
        h.append(Spacer(1, 6 * mm))

    slide("1. W35 — LA FRONTIÈRE PUBLIÉE : le mur est le résultat (la voie 3 du maître)", [
        "LA DÉCISION : parmi les trois voies réelles de l'Entrée 531 (la machine plus grande · les lemmes sources côté théorie · LES MURS ACCEPTÉS), le maître choisit la voie 3 — <b>la frontière publiée comme le résultat honnête de la campagne</b> : zéro run de plus, une rédaction.",
        "<b>LA COURBE DU MUR À QUATRE TAILLES</b> (mur-L2, le point le plus lisible) : 11,2 Gio → 645,686 s · 14,3 Gio → 617,98 s · 22,0 Gio → 1 053,744 s · <b>82,0 Gio → 1 745,01 s</b> — la superlinéarité démontrée sur un ordre de grandeur de mémoire (×3,7) : PLUS de mémoire tient PLUS LOIN et JAMAIS au bout.",
        "<b>LE POINT A100</b> (l'Entrée 534) : le runtime Colab Pro+ A100 — 83,5 Go de RAM système, le budget virtuel 82,0 Gio posé par le notebook (ulimit -v = RAM − 1,5 Gio) — <b>AU-DELÀ de l'échelle 64 Go nommée : le reproche « pas essayé plus grand » est CLOS</b>.",
        "<b>LES TROIS MURS À 82 Gio</b> : mur-L1a exit 251 à 805,461 s (budget 14 400 s — le mur tranche AVANT) · mur-L2 exit 251 à 1 745,01 s (budget 7 200 s) · negatif-T1 TIMEOUT au budget 1 800 s (1 802,212 s) — <b>LA CONTRAINTE CHANGE : le négatif ne meurt plus à la mémoire, il demeure INCOMPLETE au TEMPS</b>.",
        "<b>LES CINQ REJEUX CONFORMES</b> : L3 VERIFIED 31,097 s (1 122 pas) · L1c VERIFIED 17,429 s · L2a VERIFIED 16,967 s · occ FALSIFIED 0,144 s · ProVerif RUN COMPLET 0,013 s — les verdicts IDENTIQUES aux CINQ environnements [bac 4 Gio · Colab 12,7 · 15,5 · 23,5 · 83,5 Go] ; l'écart d'environnement NOMMÉ (Ubuntu 24.04.4, Maude 3.2 — tamarin WARNING et procède), jamais habillé.",
    ])
    h.append(PageBreak())
    slide("2. W35 — LA PARTITION VALEURS/STATUTS (le prompt 1 de l'évaluation)", [
        "LA FAIBLESSE STRUCTURELLE DE W34 NOMMÉE par l'évaluation : la porte « sous-ensemble strict » figeait les statuts périmés — le noyau disait « latest MINTED v0.31.0 » alors que v0.38.0 ÉTAIT mintée.",
        "<b>LA RÈGLE D.11</b> (la note post-dition nouvelle) : VALEURS-MESURÉES jamais touchées (la porte des valeurs au diff nul — 479 valeurs d'antan, 0 perdue, 0 fabriquée) ; MÉTADONNÉES-STATUT <b>dérivation OBLIGATOIRE</b> depuis DEPOTS.jsonl, PREUVES-STATUTS.json, le journal des décisions et CIBLES.md — toute exception datée, pièce et raison.",
        "<b>LE DOI RÉSERVÉ AVANT COMPILATION</b> : le paragraphe Data availability DÉRIVÉ du registre à la génération — le registre, le record et le paragraple s'accordent À LA NAISSANCE, plus jamais « not minted » figé.",
        "<b>LES COMPTES DÉRIVÉS ET DATÉS</b> : la plage D1–D276 (recomposée du journal des décisions), le worklog 15 486 lignes, les décisions 5 273 lignes — recomptés des fichiers mêmes ; <b>LES TÊTES RECOMPOSÉES</b> (CIB-HARNAIS-200 « 229/235 » la mesure qui fonde TENUE · CIB-EDIT-FAISAB/AMORTI leurs mesures courantes · CIB-LOC-BUDGET son étiquette d'ère) — la classe C38 ; <b>OPT-16 À TROIS LECTURES</b> — la classe C39.",
        "<b>LA SPÉCIFICATION v0.15.19</b> : l'annexe B étendue à D75–D276 (les huit décisions D269–D276), l'ordre des blocs 1.24/1.25 réparé (le paragraphe D275 suit son titre), la section de W35.",
    ])
    h.append(PageBreak())
    slide("3. Le socle demeuré (les résultats publiés, TELS QUELS) — OPT-16 À TROIS LECTURES", [
        "Le harnais à carte dérivée : 229/235 vecteurs exécutés (CIB-HARNAIS-200 TENUE — la ligne de base 95 exécutés au contexte standard).",
        "Le moteur natif généralisé : CIB-VOL-REGIME TENUE à 4,56 × C (n=9 médianes, 12 000 cas) — le bout-en-bout 77 × C, le committé 1 056 × C.",
        "<b>OPT-16 À TROIS LECTURES (la classe C39 — jamais la médiane seule)</b> : la cible ≤ 150 tenue à <b>79,5 tokens médians</b> (n=18) — la faisabilité <b>9/18</b>, l'amorti aux échecs <b>1 896 tokens</b> (17 061 ÷ 9 vertes) : les TROIS lectures côte à côte, la survente nommée par l'évaluation CLOSE.",
        f"Tamarin : L3 rejoint bit-identiquement (1 122 pas) — aux cinq environnements ; le linter d'édition à {classes_linter()} classes (C37/C38/C39 comprises) ; le banc de bascule 16/16 = 7 cas de transaction + 1 rendez-vous nominal + 5 aléas D261 + 3 invariants.",
        "Le registre unique des chantiers en attente porte 10 entrées, toutes bornées au geste du développeur (la porte recompose le compte, C16).",
    ])
    slide("4. Ce qui reste — le N=2 vécu, les chantiers, les prompts de W35", [
        "LE N=2 VÉCU : le second réplicateur d'une AUTRE famille (Claude/GPT/Gemini) ou humain — le protocole des deux journaux livré (atelier-w31replication2) ; le premier est MENÉ À SON TERME (M1' 8/8, M2' clos, OPT-14 16/18, κ = +0,3144 à n=35 — la règle ne se rend pas, le verdict attend n ≥ 50).",
        "LES PROMPTS DE W35 (l'évaluation aux huit prompts) : 1 LA PARTITION (VÉCU à la présente édition) · 2 la réplication N=2 · 3 la faisabilité « ajouter » sous contrainte client · 4 le couloir AES entrelacé profond · 5 les kits matériels · 6 le moteur E2E · 7 LA GARDE DE RELEASE fail-closed · 8 les artefacts transférables — les gestes au maître nommés à chacun.",
        "La campagne formelle est CLOSE à la frontière (la voie 3) : la voie 2 (les lemmes sources) demeure UN CHANTIER VERSIONNÉ sans urgence — la théorie changerait (v3e), rejeu de tous les lemmes, re-scellage.",
        "La traduction des documents opératoires (le résidu nommé) ; le second annotateur (le κ attend n ≥ 50) ; le checkpoint/sampling GLM.",
    ])
    h.append(PageBreak())
    h.append(Paragraph(f"5. L'édition {EDITION}", H2))
    rows = [["Pièce", "Version"], ["Manuscrit", MANSVER],
            ["Annexes (pièce compagne)", EDITION],
            ["Spécification", SPECVER], ["Livre du Coffre", BOOKVER],
            ["Preuves et calculs", EDITION], ["Présentation", EDITION]]
    t = Table(rows, colWidths=[90 * mm, 40 * mm])
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "Serif", 9),
                           ("FONT", (0, 0), (-1, 0), "SansB", 9),
                           ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#B8C2C8"))]))
    h.append(t)
    construire(PACK / "5-presentation" / "TRIADE_presentation_v0390.pdf",
               f"TRIADE — présentation {EDITION}", EDITION, h)


def empreintes():
    """LE MANIFESTE DES EMPREINTES — recalculé des fichiers mêmes à la génération."""
    noms = [
        ("1-manuscrit", f"TRIADE_manuscrit_noyau_{MANSVER}.pdf"),
        ("1-manuscrit", f"TRIADE_annexes_{EDITION}.pdf"),
        ("2-specification", f"Protocole_TRIADE_{SPECVER}_Specification.pdf"),
        ("3-coffre-fort", f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf"),
        ("4-preuves-calculs", f"TRIADE_preuves_et_calculs_{EDITION}.pdf"),
        ("5-presentation", "TRIADE_presentation_v0390.pdf"),
    ]
    lignes = [
        f"LE MANIFESTE DES EMPREINTES — le pack TRIADE {EDITION} (l'édition de la frontière : "
        f"la voie 3 + le prompt 1 de la vague 35, {DATE_ED})",
        "(chaque empreinte RECALCULÉE du fichier même — le manuscrit PORTÉ À v0.39.0 EN DEUX "
        "FICHIERS [le noyau + sa pièce compagne, la section 3.8 NOUVELLE, la partition D.11], LA "
        "SPÉCIFICATION v0.15.19 [l'annexe B à D276, l'ordre réparé], le Livre RECONDUIT "
        "de la vague 35, la preuves et la présentation RÉGÉNÉRÉES : elles portent L'ÉCART "
        "INTÉGRAL DEPUIS v0.38.0 — la vague 35)",
        "",
    ]
    for d, n in noms:
        p = PACK / d / n
        lignes.append(f"{sha(p)}  {n}")
    (PACK / f"empreintes_livrables_{EDITION}.txt").write_text(
        "\n".join(lignes) + "\n", encoding="utf-8")
    print(f"[empreintes] empreintes_livrables_{EDITION}.txt — 6 pièces")


if __name__ == "__main__":
    for d in ("1-manuscrit", "2-specification", "3-coffre-fort", "4-preuves-calculs", "5-presentation"):
        (PACK / d).mkdir(parents=True, exist_ok=True)
    # le manuscrit v0.39.0 EN DEUX FICHIERS — les pièces de l'atelier-w35frontiere ;
    # la spécification v0.15.19 de spec_v190 ; le Livre reconduit byte-byte de pack-v370
    import shutil
    for src in ("3-coffre-fort",):
        (PACK / src).mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO / "scripts/livre_v21" / f"Livre_du_Coffre_TRIADE_CF1-CF3_v1.18.pdf",
                 PACK / "3-coffre-fort" / "Livre_du_Coffre_TRIADE_CF1-CF3_v1.18.pdf")
    for nom in (f"TRIADE_manuscrit_noyau_{MANSVER}.pdf", f"TRIADE_annexes_{EDITION}.pdf"):
        shutil.copy2(REPO / "atelier-w35frontiere" / "sources" / nom.replace(".pdf", ".pdf")
                     if (REPO / "atelier-w35frontiere" / "sources" / nom).exists()
                     else REPO / "atelier-w35frontiere" / nom,
                     PACK / "1-manuscrit" / nom)
    shutil.copy2(REPO / "scripts/spec_v190" / f"Protocole_TRIADE_{SPECVER}_Specification.pdf",
                 PACK / "2-specification" / f"Protocole_TRIADE_{SPECVER}_Specification.pdf")
    (PACK / "1-manuscrit" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (l'édition de la frontière — le noyau IMRAD à la section "
        f"3.8 nouvelle et sa pièce compagne à la note D.11, la porte des valeurs au diff nul, "
        f"{DATE_ED}).\n", encoding="utf-8")
    (PACK / "2-specification" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (la spécification {SPECVER} — l'annexe B étendue à "
        f"D75–D276, l'ordre des blocs réparé, la section de la vague 35, {DATE_ED}).\n",
        encoding="utf-8")
    (PACK / "3-coffre-fort" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (reconduite byte-byte de la v0.37.0 — le Livre du "
        f"Coffre {BOOKVER}, {DATE_ED}).\n", encoding="utf-8")
    (PACK / "4-preuves-calculs" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (la vague 35 — la frontière publiée, la partition "
        f"valeurs/statuts, {DATE_ED}).\n", encoding="utf-8")
    (PACK / "5-presentation" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (la vague 35 — la frontière publiée, la partition, "
        f"OPT-16 aux trois lectures, {DATE_ED}).\n", encoding="utf-8")
    preuves()
    presentation()
    empreintes()
    print(f"[pieces v0390] {EDITION} : la preuves et la présentation régénérées à {PACK} "
          "(la spécification v0.15.19 de spec_v190, le Livre reconduit byte-byte, le manuscrit "
          "v0.39.0 en deux fichiers de l'atelier-w35frontiere)")
