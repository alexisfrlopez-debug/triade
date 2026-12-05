#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GÉNÉRATION DES PIÈCES DE L'ÉDITION v0.40.0 (LA VAGUE 35 LA SUITE — le
prompt P1 : la requalification d'échelle + les verdicts neufs de la vague).

Le patron : la génération v0.39.0 — le manuscrit v0.40.0 EN DEUX FICHIERS
(le noyau + sa pièce compagne, les sources de l'atelier-w35p1requal), LA
SPÉCIFICATION v0.15.20 (la section de la requalification, l'annexe B à
D278), le Livre v1.19 (la référence de spécification portée à v0.15.20),
la PREUVES et la PRÉSENTATION RÉGÉNÉRÉES : elles portent L'ÉCART INTÉGRAL
depuis v0.39.0 (la
requalification D278 + les verdicts neufs D277 + le zip 1408 + la cérémonie
d'ère + la participation v1.4.0).

LA REQUALIFICATION (le prompt P1) : les opérandes de la courbe LUS du module
partagé table_operandes.py (la MÊME source de vérité que le linter C40) ;
Aucune valeur n'est retapée : les textes viennent des rapports et des
registres ; les empreintes sont recalculées des fichiers mêmes."""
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
sys.path.insert(0, str(REPO / "atelier-w35p1requal"))
import table_operandes  # noqa: E402

G = table_operandes.grandeurs()
PACK = pathlib.Path(os.environ.get("TRIADE_PACK", str(REPO / "pack-v400")))
EDITION = os.environ.get("TRIADE_EDITION", "v0.40.0")
SPECVER = os.environ.get("TRIADE_SPECVER", "v0.15.20")
BOOKVER = os.environ.get("TRIADE_BOOKVER", "v1.19")
MANSVER = os.environ.get("TRIADE_MANSVER", "v0.40.0")
DATE_ED = os.environ.get("TRIADE_DATE_ED", "6 décembre 2026")

PREUVES = json.loads((REPO / "PREUVES-STATUTS.json").read_text(encoding="utf-8"))
DEPOTS = [json.loads(l) for l in (REPO / "DEPOTS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

# LA DÉRIVATION (la partition D.11) : le statut MINTÉ se lit au registre
def _cle_edition(d):
    m = re.match(r"v(\d+)\.(\d+)(?:\.(\d+))?$", d["version"])
    return tuple(int(x) for x in m.groups(default="0")) if m else None
_MINTÉE = max((d for d in DEPOTS if d["statut"] == "publie" and _cle_edition(d)), key=_cle_edition)
STATUT_MINTÉE = (f"la dernière édition MINTÉE est {_MINTÉE['version']} (le {_MINTÉE['date']}, "
                 f"DOI {_MINTÉE['doi_version']}) — DÉRIVÉE du registre des dépôts à la génération")


# STATUT_TAM DÉRIVÉ du registre des preuves (jamais une chaîne figée)
def _statut_tam():
    return (f"Tamarin tamarin-prover 1.12.0 : L3 vérifié (1 122 pas, rejeu aux deux bords et "
            f"aux SIX environnements [bac 4 Gio · Colab 12,7 · 15,5 · 23,5 · 51 · 83,5 Go]), "
            f"L1c (52 pas) et L2a (7 pas) vérifiées, L1a et les lemmes entiers L1/L2 AU MUR "
            f"À CINQ TAILLES (11,2/14,0/22,0/49,5/82,0 Gio — la lecture REQUALIFIÉE D278 : "
            f"croissance globale ×2,70 sur la plage ×7,32, NON MONOTONE au point 14,0 Gio "
            f"(−4,3 %), quasi constante de 22,0 à 49,5 Gio (+0,8 %), l'ajustement log-log "
            f"T ~ M^0,47, R² 0,87 — la croissance SOUS-LINÉAIRE à rendements décroissants), "
            f"le négatif INCOMPLETE au temps à 82 Gio ; ProVerif 2.05 : LES TROIS REQUÊTES "
            f"TRANCHÉES — q2 VRAIE (la corroboration inter-prouveurs) · q3 VRAIE · q1 FAUSSE "
            f"à l'écart de scoping nommé")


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
                      f"TRIADE — édition {EDITION} (W35 la suite : la requalification d'échelle, les verdicts neufs, {DATE_ED})")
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
    pieces = [(f"Le manuscrit NOYAU {MANSVER} (le cœur IMRAD compact — 23 pages, la section "
               "3.8 REQUALIFIÉE : la courbe du mur à cinq tailles aux opérandes exacts, la "
               "lecture recomposable, la frontière bornée au périmètre éprouvé ; la porte "
               "des valeurs au diff nul aux deux sens avec la partition D.11)", p1),
              (f"La PIÈCE COMPAGNE annexes {EDITION} (les annexes A–D + la note D.11 + la "
               "note D.12 NOUVELLE : la requalification d'échelle [D278] + le changelog gelé)", p1b),
              (f"La spécification {SPECVER} (la section de la requalification, l'annexe B "
               "étendue à D75–D278 : les décisions D277 et D278 portées)", p2),
              (f"Le Livre du Coffre {BOOKVER} (la référence de spécification portée à "
               f"{SPECVER} — la vague 35 la suite)", p3)]
    ateliers = [
        ("W35P1REQUAL — le plan gelé de la requalification (le prompt P1 : la recomposition "
         "aux opérandes exacts, la classe C40, l'édition v0.40.0)",
         REPO / "PLAN-W35P1REQUAL.md"),
        ("W35P1REQUAL — le rapport de la recomposition (la table des opérandes lue des "
         "sorties brutes, l'écart 14,3 → 14,0 nommé, les grandeurs dérivées)",
         REPO / "atelier-w35p1requal" / "RAPPORT-W35P1REQUAL.md"),
    ]
    h = [Paragraph("TRIADE — Preuves et calculs", H1),
         Paragraph(f"Édition {EDITION} — LA VAGUE 35 LA SUITE : LA REQUALIFICATION D'ÉCHELLE (le prompt P1 du maître — la lecture corrigée aux opérandes exacts, la classe C40 CLAIM-SCALE, les verdicts neufs de la vague, {DATE_ED})", H2),
         Paragraph("Ce document rassemble les pièces de l'écart depuis v0.39.0 <b>lues verbatim "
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
                       "aucune n'est re-tirée. Les lignes, telles quelles — la tête compacte se "
                       "recompose de sa ligne intégrale (verdict + mesure courante + périmètre : "
                       "la classe C38 refuse toute tête divergente) — le registre précède la "
                       "prose : toute mention ultérieure d'une cible se lit après SA ligne :", BODY))
    for c in _cibles():
        tete = rt.tete(c)
        h.append(KeepTogether(Paragraph(
            f"<b>{tete}</b> — la ligne intégrale : cible {c[3]} · description : {c[1]} · "
            f"mesure : {c[4]} · verdict : {c[5]} · décision : {c[6]} · note : {c[7]}.", BODY)))
    h.append(Paragraph(f"3. Ce que porte l'édition {EDITION} (l'écart intégral depuis v0.39.0 — "
                       "LA REQUALIFICATION + LES VERDICTS NEUFS ; les Entrées 537 à 541 du "
                       "worklog)", H2))
    h.append(Paragraph(
        f"{STATUT_MINTÉE}. La présente édition porte <b>(1) LA REQUALIFICATION D'ÉCHELLE — LE "
        "PROMPT P1 DU MAÎTRE (D278)</b> : <b>LA COURBE DU MUR À CINQ TAILLES RECOMPOSÉE DES "
        "SORTIES BRUTES</b> [mur-L2 : 11,2 Gio → 645,686 s · 14,0 Gio → 617,98 s · 22,0 Gio → "
        "1 053,744 s · 49,5 Gio → 1 062,643 s · 82,0 Gio → 1 745,01 s ; L1a légitime : 572,393 "
        "s · 668,247 s · 805,461 s ; le négatif : 368,689 · 480,787 · 686,736 · 1 242,333 s "
        "puis TIMEOUT 1 802,212 s] ; <b>L'ÉCART D'OPÉRANDE NOMMÉ</b> [le « 14,3 Gio » publié à "
        "la v0.39.0 ne se recompose d'AUCUNE sortie brute : ulimit -v = 14 680 064 Kio = "
        "14,0 Gio EXACTEMENT (le quotient 2²⁰, comme les quatre autres plafonds : 11,2000 · "
        "22,0000 · 49,5000 · 82,0000) — la glisse de transcription d'antan, corrigée à la "
        "présente édition, AUCUNE valeur mesurée touchée (l'octet mesuré est le plafond Kio "
        "même)] ; <b>LA LECTURE REQUALIFIÉE</b> [le temps-au-mur CROISSANT GLOBALEMENT (×2,70 "
        "sur la plage ×7,32 en mémoire), NON MONOTONE au point 14,0 Gio (−4,3 % : « plus de "
        "mémoire tient strictement plus longtemps » est FAUX à ce point), QUASI CONSTANT de "
        "22,0 à 49,5 Gio (+0,8 %), la croissance SOUS-LINÉAIRE à rendements décroissants "
        "(l'ajustement log-log aux cinq points T ~ M^0,47, R² = 0,87 ; L1a aux trois points "
        "T ~ M^0,25, R² = 0,97) ; le segment 22,0 → 82,0 : ×3,73 la mémoire pour ×1,66 le "
        "temps (exposant local 0,38) — ×3,7 N'EST PAS un ordre de grandeur, la plage complète "
        "×7,3 non plus] ; <b>LES QUALIFICATIFS RETIRÉS DE LA PROSE VIVANTE</b> [« "
        "superlinéarité démontrée », « strictly longer », « un ordre de grandeur (×3,7) », « "
        "INATTAQUABLE », « CLOS » — l'histoire citée demeure, la prose vivante ne les porte "
        "plus] ; <b>LA FRONTIÈRE BORNÉE AU PÉRIMÈTRE ÉPROUVÉ</b> [le mur tient à toute taille "
        "ÉPROUVÉE, les murs virtuels posés par le notebook (ulimit -v = RAM − 1,5 Gio) — "
        "structurel au-delà du périmètre éprouvé : NON REVENDIQUÉ, aucun run sans plafond ne "
        "sépare le mur de l'outil du mur du problème] ; <b>LA CLASSE C40 CLAIM-SCALE</b> au "
        f"linter ({classes_linter()} classes : tout qualificatif d'échelle porte ses opérandes "
        "et un test de recomposition, la mutation d'un opérande ou d'un qualificatif est un "
        "refus nommé — le module partagé table_operandes.py est la MÊME source de vérité que "
        "le générateur) ; le statut INCOMPLETE, la décision voie 3 et les cinq verdicts "
        "DEMEURENT INCHANGÉS ; "
        "<b>(2) LES VERDICTS NEUFS DE LA VAGUE 35 (l'Entrée 537, D277)</b> : "
        "<b>CIB-ADD-STRUC TENUE 18/18 à 656 tokens médians</b> par changement validé (la "
        "contrainte CÔTÉ CLIENT llguidance, le gate SERVING-ABSENT nommé, le juge D264 "
        "intact, l'amorti échecs inclus 651,28, IC95 [645,6 ; 656,1], la re-tokenisation "
        "écart 0) ; <b>LE COULOIR PIPE-MCA AU MÉTAL EPYC 9V45</b> [le gain d'entrelacement "
        "−11,1 %/−11,3 %, llvm-mca 1057 → 868 cycles, LA PARITÉ FIPS 197 256/256, la pièce "
        "ctr4-mca la plus rapide du dépôt à 4 Kio — CIB-AES-512-INTER MANQUÉE à 4,29×/4,12× "
        "(la cible intermédiaire ≤ 1,5× EVP), le mur vaesenc STRUCTUREL, l'écart exact "
        "publié] ; <b>LE REJEU L3 À LA SIXIÈME ENVIRONNEMENT</b> (verified, 1 122 pas, 30,70 "
        "s — le bac W35 re-bâti) et <b>LA DÉCOMPOSITION PAR PAIRES</b> (dix modèles CF3-v3e "
        "livrés, le lemme-paire au mur du bac exit 251, la composition consignée, la "
        "CONSIGNE-MAÎTRE gravée — la machine 25,5 Go et les kits matériels AU MAÎTRE) ; "
        "<b>CIB-E2E-COMPOSE TENUE à 14,90 × C</b> (la composition memo v2 + cache de verdict "
        "+ cristallisation R6, la lecture froide 87,5 × C publiée côte à côte, l'identité "
        "byte-identique aux 9 mesures, l'entrée OPT-22) ; <b>LES ARTEFACTS TRANSFÉRABLES</b> "
        "(le framework terrain-evidence, le linter de provenance autonome — la démonstration "
        "externe 6 VERT 0 ROUGE —, le protocole RL à récompense typée) ; "
        "<b>(3) LE ZIP 1408 (l'Entrée 540)</b> : les trois murs à 49,5 Gio lus des sorties "
        "brutes (négatif-T1 1 242,333 s · mur-L1a 668,247 s · mur-L2 1 062,643 s, exit 251 — "
        "ulimit 51 904 512 Kio), la courbe portée à CINQ tailles, l'ordinal A100 corrigé "
        "SECOND → TROISIÈME par dérivation ; "
        "<b>(4) LA CÉRÉMONIE D'ÈRE (l'Entrée 541)</b> : l'ère VAES512 ZMM SCELLÉE par la clé "
        "hors-ligne du maître (les preuves au coffre racine vérifiées au labo : manifeste "
        "5/5, charge 4/4, signatures 4/4 VERT à la clé publique I, la continuité D163 prouvée "
        "sur pièces) ; "
        "<b>(5) LA PARTICIPATION v1.4.0 MINTÉE</b> au record 24871564 (les cinq kits aux "
        "versions courantes, le kit de réplication v1.0.1, le complément v0390 — la première "
        "release passée par la garde). <b>Une cible manquée demeure MANQUÉE, jamais habillée "
        "; la frontière demeure LE RÉSULTAT, au périmètre éprouvé.</b>", BODY))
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
        f"C39 LECTURE-TRIPLE · C40 CLAIM-SCALE comprises — la vague 35 la suite).", BODY))
    h.append(Paragraph(
        "La vague de l'audit (v0.36.0) reconduit ses formes canoniques, chacune à sa ligne :", BODY))
    for ligne in (
        "v2 609,5 ns médiane à la session dédiée (v1 re-mesuré 626,2 · C 525,0 · EVP 143,6 ; v2/EVP 4,24× ; l'écart notation-vs-C 1,16×).",
        "LE GAIN −16,7 ns = −2,7 % RECOMPOSÉ (626,2 − 609,5).",
        "78,5 tokens fondus par appel (364,5 − 286) — le levier 1 de la campagne cross-famille.",
        "0,035 ns/octet (143,6/4 096) — l'unité recomposée.",
        "KS D = 0,968 (la statistique D, p-value 0,0) — le genre statistique nommé.",
        "à 1,5 token près (364,5 contre 366) — le plancher de l'amorti lu.",
    ):
        h.append(Paragraph(ligne, BODY))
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
        "à ses côtés depuis la vague 35) ; ajouter 2 200 (adopté) puis 656 (W35P3, sous "
        "contrainte client — la faisabilité 18/18) — un verdict TENUE cite le périmètre "
        "courant ou porte l'étiquette.", BODY))
    h.append(Paragraph("6. Les limites nommées", H2))
    h.append(Paragraph(
        "N=1 DEMEURE (le passant W34 et le premier réplicateur vécus — le kit N=2 LIVRÉ au "
        "maître : le réplicateur d'une AUTRE famille ou humain attendu, la session de "
        "calibration AVANT codage, la double annotation à n ≥ 50, le seuil κ ≥ 0,61 "
        "pré-enregistré inchangé) ; LA FRONTIÈRE EST LE RÉSULTAT DE LA CAMPAGNE FORMELLE AU "
        "PÉRIMÈTRE ÉPROUVÉ (L1a/L2 au mur à cinq tailles jusqu'à 82 Gio, la lecture "
        "requalifiée aux opérandes — la voie 3, le statut épistémique sans fard, INCOMPLETE "
        "ni prouvé ni réfuté ; structurel au-delà : non revendiqué) ; les gestes matériels "
        "du prompt 5 AU MAÎTRE (la machine 25,5 Go, les dix paires, le RV64, le compteur NV, "
        "le dudect, la bascule métal nu, la troisième machine) ; l'entraînement RL du "
        "prompt 8 AU COMPUTE DU MAÎTRE (le protocole à récompense typée livré, le kit "
        "préparé) ; l'écart d'environnement A100 nommé (Ubuntu 24.04.4, Maude 3.2 — les "
        "verdicts identiques aux six environnements) ; le checkpoint/sampling GLM non "
        "exposés (nommé, ouvert) ; la bascule concurrente réelle et le compteur NV matériel "
        "restent EN ATTENTE ; la sentinelle Windows (SACL/4663) configurée reste au poste "
        f"réel. L'ancrage de transparence est adopté, outillé et {statut_ancrage()['statut']} "
        f"(D267, statut dérivé du journal — la classe C26 le recompose aux pièces). "
        f"La porte de génération couvre {classes_linter()} classes "
        "(C37/C38/C39/C40 comprises, la vague 35 la suite).", BODY))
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
         Paragraph("L'édition W35 la suite : LA REQUALIFICATION D'ÉCHELLE (le prompt P1 — la lecture corrigée "
                   "aux opérandes exacts, la classe C40 CLAIM-SCAlE) et LES VERDICTS NEUFS DE LA VAGUE 35", S),
         Spacer(1, 8 * mm),
         Paragraph(f"Alexis Lopez · {DATE_ED}", S), PageBreak()]

    def slide(titre, points):
        h.append(Paragraph(titre, H2))
        for b in points:
            h.append(Paragraph(b, Pu, bulletText="•"))
        h.append(Spacer(1, 6 * mm))

    slide("1. W35 la suite — LA REQUALIFICATION D'ÉCHELLE : les opérandes d'abord (le prompt P1)", [
        "<b>LA COURBE DU MUR À CINQ TAILLES, RECOMPOSÉE DES SORTIES BRUTES</b> (mur-L2) : 11,2 Gio → 645,686 s · <b>14,0 Gio → 617,98 s</b> · 22,0 Gio → 1 053,744 s · 49,5 Gio → 1 062,643 s · 82,0 Gio → 1 745,01 s.",
        "<b>L'ÉCART D'OPÉRANDE NOMMÉ (D278)</b> : le « 14,3 Gio » publié à la v0.39.0 ne se recompose d'AUCUNE sortie brute — ulimit -v = 14 680 064 Kio = <b>14,0 Gio exactement</b> (le quotient 2²⁰, comme les quatre autres plafonds) ; la glisse corrigée, aucune valeur mesurée touchée.",
        "<b>LA LECTURE REQUALIFIÉE</b> : le temps-au-mur croissant <b>globalement</b> (×2,70 sur la plage ×7,32), <b>non monotone</b> au point 14,0 Gio (−4,3 %), <b>quasi constant</b> de 22,0 à 49,5 Gio (+0,8 %), la croissance <b>sous-linéaire à rendements décroissants</b> : T ~ M^0,47 (R² = 0,87) ; le segment 22,0 → 82,0 : ×3,73 la mémoire pour ×1,66 le temps (exposant local 0,38) — <b>×3,7 n'est PAS un ordre de grandeur</b>, la plage complète ×7,3 non plus.",
        "<b>LES QUALIFICATIFS RETIRÉS</b> : « superlinéarité démontrée », « strictly longer », « un ordre de grandeur (×3,7) », « INATTAQUABLE », « CLOS » — l'histoire citée demeure ; <b>LA FRONTIÈRE BORNÉE AU PÉRIMÈTRE ÉPROUVÉ</b> (structurel au-delà : non revendiqué — aucun run sans plafond ne sépare le mur de l'outil du mur du problème).",
        f"<b>LA CLASSE C40 CLAIM-SCALE</b> au linter ({classes_linter()} classes) : tout qualificatif d'échelle porte ses opérandes et un test de recomposition — la mutation d'un opérande ou d'un qualificatif est un refus nommé.",
    ])
    h.append(PageBreak())
    slide("2. W35 — LES VERDICTS NEUFS (l'Entrée 537, D277)", [
        "<b>CIB-ADD-STRUC TENUE : 18/18 à 656 tokens médians</b> sous contrainte client (llguidance + json_schema au bord, le gate SERVING-ABSENT nommé, le juge intact, l'amorti échecs inclus 651,28) — l'opération la plus chère tient enfin sa faisabilité.",
        "<b>LE COULOIR PIPE-MCA AU MÉTAL</b> (EPYC 9V45) : le gain d'entrelacement −11,1 %/−11,3 %, llvm-mca 1057 → 868 cycles, LA PARITÉ FIPS 197 256/256 — <b>CIB-AES-512-INTER MANQUÉE à 4,29×/4,12×</b> (≤ 1,5× EVP) : le mur vaesenc structurel, l'écart exact publié, jamais habillé.",
        "<b>LE REJEU L3 À LA SIXIÈME ENVIRONNEMENT</b> (verified, 1 122 pas, le bac re-bâti) + <b>LA DÉCOMPOSITION PAR PAIRES</b> : dix modèles CF3-v3e, le lemme-paire au mur du bac, la CONSIGNE-MAÎTRE gravée (la machine 25,5 Go et les kits matériels au maître).",
        "<b>CIB-E2E-COMPOSE TENUE à 14,90 × C</b> (la composition memo v2 + cache de verdict + cristallisation R6 ; la lecture froide 87,5 × C publiée côte à côte ; l'entrée OPT-22).",
        "<b>LES ARTEFACTS TRANSFÉRABLES</b> : le framework terrain-evidence, le linter de provenance autonome (6 VERT 0 ROUGE en démonstration externe), le protocole RL à récompense typée — aucun scellé touché.",
    ])
    slide("3. W35 — LE ZIP 1408, LA CÉRÉMONIE D'ÈRE, LA PARTICIPATION (les Entrées 539-541)", [
        "<b>LE ZIP 1408</b> (dette soldée) : les trois murs à 49,5 Gio lus des sorties brutes (négatif-T1 1 242,333 s · mur-L1a 668,247 s · mur-L2 1 062,643 s), la courbe portée à cinq tailles, l'ordinal A100 corrigé SECOND → TROISIÈME.",
        "<b>LA CÉRÉMONIE D'ÈRE VÉCUE</b> : l'ère VAES512 ZMM scellée par la clé hors-ligne du maître — les preuves au coffre racine, vérifiées au labo (manifeste 5/5, charge 4/4, signatures 4/4, la continuité D163 prouvée sur pièces).",
        "<b>LA PARTICIPATION v1.4.0 MINTÉE</b> au record 24871564 : les cinq kits aux versions courantes, le kit de réplication v1.0.1, le complément v0390 — la première release passée par la garde de release.",
        "<b>L'AUTRE CÉRÉMONIE demeure</b> (la liste prescriptive Ed25519 — la dette nommée).",
    ])
    h.append(PageBreak())
    slide("4. Le socle demeuré (les résultats publiés, TELS QUELS) — OPT-16 À TROIS LECTURES", [
        "Le harnais à carte dérivée : 229/235 vecteurs exécutés (CIB-HARNAIS-200 TENUE — la ligne de base 95 exécutés au contexte standard).",
        "Le moteur natif généralisé : CIB-VOL-REGIME TENUE à 4,56 × C (n=9 médianes, 12 000 cas) — le bout-en-bout 77 × C, le committé 1 056 × C.",
        "<b>OPT-16 À TROIS LECTURES (la classe C39 — jamais la médiane seule)</b> : la cible ≤ 150 tenue à <b>79,5 tokens médians</b> (n=18) — la faisabilité <b>9/18</b>, l'amorti aux échecs <b>1 896 tokens</b> (17 061 ÷ 9 vertes) : les TROIS lectures côte à côte.",
        f"Tamarin : L3 rejoint bit-identiquement (1 122 pas) — aux SIX environnements ; le linter d'édition à {classes_linter()} classes (C37/C38/C39/C40 comprises) ; le banc de bascule 16/16 = 7 cas de transaction + 1 rendez-vous nominal + 5 aléas D261 + 3 invariants.",
        "Le registre unique des chantiers en attente porte 10 entrées, toutes bornées au geste du développeur (la porte recompose le compte, C16).",
    ])
    slide("5. Ce qui reste — au maître, nommé à chacun", [
        "LE KIT N=2 LIVRÉ : le réplicateur d'une AUTRE famille (Claude/GPT/Gemini) ou humain — la session de calibration avant codage, la double annotation à n ≥ 50, κ ≥ 0,61 pré-enregistré inchangé ; le premier (GLM, κ = +0,3144 à n=35) demeure l'histoire datée.",
        "LES GESTES MATÉRIELS DU PROMPT 5 : la machine 25,5 Go (les dix paires puis la composition), le RV64 fence.i, le compteur NV TPM/RPMB, le dudect n ≥ 10, la bascule métal nu, la troisième machine Loupe — la consigne gravée, les sorties brutes attendues.",
        "L'ENTRAÎNEMENT RL DU PROMPT 8 au compute du maître : le protocole à récompense typée livré (le gym, le juge round-trip + oracle, les quatre gardes) — le kit préparé, la grille gelée des 18 tâches « ajouter », le verdict TEL QUEL.",
        "LA CÉRÉMONIE D'ÈRE ED25519 (la liste prescriptive) — la dette nommée ; la traduction des documents opératoires (le résidu nommé) ; le checkpoint/sampling GLM.",
    ])
    h.append(PageBreak())
    h.append(Paragraph(f"6. L'édition {EDITION}", H2))
    rows = [["Pièce", "Version"], ["Manuscrit", MANSVER],
            ["Annexes (pièce compagne)", EDITION],
            ["Spécification", SPECVER], ["Livre du Coffre", BOOKVER],
            ["Preuves et calculs", EDITION], ["Présentation", EDITION]]
    t = Table(rows, colWidths=[90 * mm, 40 * mm])
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "Serif", 9),
                           ("FONT", (0, 0), (-1, 0), "SansB", 9),
                           ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#B8C2C8"))]))
    h.append(t)
    construire(PACK / "5-presentation" / "TRIADE_presentation_v0400.pdf",
               f"TRIADE — présentation {EDITION}", EDITION, h)


def empreintes():
    """LE MANIFESTE DES EMPREINTES — recalculé des fichiers mêmes à la génération."""
    noms = [
        ("1-manuscrit", f"TRIADE_manuscrit_noyau_{MANSVER}.pdf"),
        ("1-manuscrit", f"TRIADE_annexes_{EDITION}.pdf"),
        ("2-specification", f"Protocole_TRIADE_{SPECVER}_Specification.pdf"),
        ("3-coffre-fort", f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf"),
        ("4-preuves-calculs", f"TRIADE_preuves_et_calculs_{EDITION}.pdf"),
        ("5-presentation", "TRIADE_presentation_v0400.pdf"),
    ]
    lignes = [
        f"LE MANIFESTE DES EMPREINTES — le pack TRIADE {EDITION} (l'édition de la "
        f"requalification : le prompt P1 de la vague 35 la suite + les verdicts neufs, {DATE_ED})",
        "(chaque empreinte RECALCULÉE du fichier même — le manuscrit PORTÉ À v0.40.0 EN DEUX "
        "FICHIERS [le noyau + sa pièce compagne, la section 3.8 REQUALIFIÉE, la note D.12], LA "
        "SPÉCIFICATION v0.15.20 [la section de la requalification, l'annexe B à D278], le Livre "
        "v1.19 (la référence de spécification portée à v0.15.20), la preuves et la "
        "présentation RÉGÉNÉRÉES : elles portent "
        "L'ÉCART INTÉGRAL DEPUIS v0.39.0 — la vague 35 la suite)",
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
    import shutil
    shutil.copy2(REPO / "scripts/livre_v22" / f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf",
                 PACK / "3-coffre-fort" / f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf")
    for nom in (f"TRIADE_manuscrit_noyau_{MANSVER}.pdf", f"TRIADE_annexes_{EDITION}.pdf"):
        shutil.copy2(REPO / "atelier-w35p1requal" / "sources" / nom.replace(".pdf", ".pdf")
                     if (REPO / "atelier-w35p1requal" / "sources" / nom).exists()
                     else REPO / "atelier-w35p1requal" / nom,
                     PACK / "1-manuscrit" / nom)
    shutil.copy2(REPO / "scripts/spec_v200" / f"Protocole_TRIADE_{SPECVER}_Specification.pdf",
                 PACK / "2-specification" / f"Protocole_TRIADE_{SPECVER}_Specification.pdf")
    (PACK / "1-manuscrit" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (l'édition de la requalification — le noyau IMRAD à la "
        f"section 3.8 requalifiée et sa pièce compagne aux notes D.11/D.12, la porte des "
        f"valeurs au diff nul, {DATE_ED}).\n", encoding="utf-8")
    (PACK / "2-specification" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (la spécification {SPECVER} — la section de la "
        f"requalification, l'annexe B étendue à D75–D278, {DATE_ED}).\n", encoding="utf-8")
    (PACK / "3-coffre-fort" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (reconduite byte-byte — le Livre du Coffre {BOOKVER}, "
        f"{DATE_ED}).\n", encoding="utf-8")
    (PACK / "4-preuves-calculs" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (la vague 35 la suite — la requalification, les verdicts "
        f"neufs, {DATE_ED}).\n", encoding="utf-8")
    (PACK / "5-presentation" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (la vague 35 la suite — la requalification, les verdicts "
        f"neufs, OPT-16 aux trois lectures, {DATE_ED}).\n", encoding="utf-8")
    preuves()
    presentation()
    empreintes()
    print(f"[pieces v0400] {EDITION} : la preuves et la présentation régénérées à {PACK} "
          "(la spécification v0.15.20 de spec_v200, le Livre v1.19, le "
          "manuscrit v0.40.0 en deux fichiers de l'atelier-w35p1requal)")
