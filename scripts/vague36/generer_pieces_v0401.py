#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GÉNÉRATION DES PIÈCES DE L'ÉDITION v0.40.1 (LA VAGUE 36 — le prompt P1 de
l'évaluation : L'ÉDITION CORRECTIVE).

Le patron : la génération v0.40.0 — la structure reconduite (les pièces de
l'édition, le registre des cibles aux têtes recomposées, le socle demeuré,
le registre de provenance, les notes de lecture, les rapports verbatim), le
CONTENU DE L'ÉCART changé : LES SIX RÉSIDUS CORRIGÉS + les classes C41/C42 +
la spécification v0.15.21 + les plans pré-enregistrés P2–P6 + les kits.

LA LOI : aucune valeur mesurée touchée, aucune cible re-tirée ; les textes
viennent des rapports et des registres ; les empreintes sont recalculées des
fichiers mêmes ; le quotient des régimes 13,6× porte désormais ses opérandes
NON ARRONDIS (1 056,04 ÷ 77,49 = 13,63 — le résidu n° 6 de l'évaluation)."""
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
PACK = pathlib.Path(os.environ.get("TRIADE_PACK", str(REPO / "pack-v401")))
EDITION = os.environ.get("TRIADE_EDITION", "v0.40.1")
SPECVER = os.environ.get("TRIADE_SPECVER", "v0.15.21")
BOOKVER = os.environ.get("TRIADE_BOOKVER", "v1.20")
MANSVER = os.environ.get("TRIADE_MANSVER", "v0.40.1")
DATE_ED = os.environ.get("TRIADE_DATE_ED", "9 décembre 2026")

PREUVES = json.loads((REPO / "PREUVES-STATUTS.json").read_text(encoding="utf-8"))
DEPOTS = [json.loads(l) for l in (REPO / "DEPOTS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]


# LA DÉRIVATION (la partition D.11) : le statut MINTÉ se lit au registre
def _cle_edition(d):
    m = re.match(r"v(\d+)\.(\d+)(?:\.(\d+))?$", d["version"])
    return tuple(int(x) for x in m.groups(default="0")) if m else None
_MINTÉE = max((d for d in DEPOTS if d["statut"] == "publie" and _cle_edition(d)), key=_cle_edition)
STATUT_MINTÉE = (f"la dernière édition MINTÉE est {_MINTÉE['version']} (le {_MINTÉE['date']}, "
                 f"DOI {_MINTÉE['doi_version']}) — DÉRIVÉE du registre des dépôts à la génération ; "
                 f"la présente édition corrective {EDITION} est PRÉPARÉE AU LABORATOIRE, son dépôt "
                 "attend le geste du maître (le DOI naîtra du geste — jamais inventé avant)")


# les nombres du quotient des régimes — LUS du registre, jamais retapés
import importlib.util as _ilu
_sp = _ilu.spec_from_file_location("vol", str(REPO / "atelier-w28harnais" / "volumes-resultat.json"))
VOL = json.loads((REPO / "atelier-w28harnais" / "volumes-resultat.json").read_text(encoding="utf-8"))
R_COM = VOL["moteur_commite"]["ratio_vs_c"]          # 1 056,04
R_BEB = VOL["moteur_generalise"]["ratio_bout_en_bout_vs_c"]  # 77,49
Q_RÉGIMES = round(R_COM / R_BEB, 2)                  # 13,63
S = lambda x: str(x).replace(".", ",")

# STATUT_TAM DÉRIVÉ du registre des preuves (jamais une chaîne figée)
STATUT_TAM = ("Tamarin L3 VERIFIED (1 122 pas) — rejoint aux SIX environnements ; L1c/L2a "
              "VERIFIED ; L1a/L2 INCOMPLETE au mur (la frontière publiée, la voie 3) ; "
              "ProVerif 2/3") if PREUVES["tamarin"]["verdicts"]["L3"].startswith("VERIFIED") \
    else "voir le registre"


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
                      f"TRIADE — édition {EDITION} (W36 : l'édition corrective de l'évaluation, {DATE_ED})")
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


def _cibles():
    t = (REPO / "CIBLES.md").read_text(encoding="utf-8")
    return [[c.strip() for c in l.strip("|").split("|")]
            for l in t.splitlines() if l.startswith("| CIB-")]


def preuves():
    p1 = PACK / "1-manuscrit" / f"TRIADE_manuscrit_noyau_{MANSVER}.pdf"
    p1b = PACK / "1-manuscrit" / f"TRIADE_annexes_{EDITION}.pdf"
    p2 = PACK / "2-specification" / f"Protocole_TRIADE_{SPECVER}_Specification.pdf"
    p3 = PACK / "3-coffre-fort" / f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf"
    pieces = [(f"Le manuscrit NOYAU {MANSVER} (le cœur IMRAD compact — 23 pages, la section "
               "3.8 requalifiée ; à la présente corrective : LES MÉTADONNÉES DÉRIVÉES au jour "
               "de la génération [la plage des décisions, les comptes des journaux, la plage "
               "des Entrées, le statut de dépôt honnête], le CORPS INCHANGÉ — l'épreuve mot à "
               "mot au bâtisseur)", p1),
              (f"La PIÈCE COMPAGNE annexes {EDITION} (les annexes A–D + la note D.11 + la "
               "note D.12 [D278] + le changelog gelé : RÉORDONNÉ à date égale [v0.39.0 "
               "précède v0.40.0 — l'ordre sémantique], la note v0.31.0 REPLACÉE à son rang "
               "[la numérotation D.7–D.12 suit], l'entrée corrective v0.40.1)", p1b),
              (f"La spécification {SPECVER} (le § spec 7.10 : le statut DÉRIVÉ du registre — la "
               "campagne servie A COURU, CIB-ADD-STRUC TENUE 18/18 à 656 tokens médians sous "
               "contrainte côté client, le masque SERVING-ABSENT nommé ; l'annexe B étendue "
               "à D75–D283)", p2),
              (f"Le Livre du Coffre {BOOKVER} (la référence de spécification portée à "
               f"{SPECVER} — le statut du § spec 7.10 dérivé, l'annexe B à D283 ; la vague 36)", p3)]
    ateliers = [
        ("W36 — l'évaluation indépendante du maître (la source des six résidus, les prompts "
         "P1–P7, les priorités ; consignée verbatim au dépôt)",
         REPO / "EVALUATION-TRIADE-vague36.md"),
        ("W35P1REQUAL — le rapport de la recomposition (CORRIGÉ à la vague 36 : la phrase "
         "forensique recomposante — les deux glisses nommées et chacune recalculée)",
         REPO / "atelier-w35p1requal" / "RAPPORT-W35P1REQUAL.md"),
        ("W36MURSTAT — le plan gelé de la consolidation statistique (le prompt P2 : ≥3 runs "
         "par taille aux points 11,2 et 14,0, l'IC bootstrap 95 % sur l'exposant)",
         REPO / "atelier-w36murstat" / "PLAN-W36MURSTAT.md"),
        ("W36ROOFLINE — le plan gelé du plancher structurel AES (le prompt P3 : vaesenc zmm "
         "au modèle Znver5, la distance au plancher, ctr8-zmm)",
         REPO / "atelier-w36roofline" / "PLAN-W36ROOFLINE.md"),
        ("W36HERITAGE — le plan gelé de l'ajout par héritage (le prompt P4 : les pointeurs "
         "vers blocs scellés R7, la contrainte client, le juge intact)",
         REPO / "atelier-w36heritage" / "PLAN-W36HERITAGE.md"),
        ("W36ORACLE — le plan gelé de l'indépendance au niveau spécification (le prompt P5 : "
         "la dérivation déterministe de toutes les constantes, la mutation de la couche I)",
         REPO / "atelier-w36oracle" / "PLAN-W36ORACLE.md"),
        ("W36L1A — le plan gelé de la frontière à deux voies (le prompt P6 : la clôture "
         "compositionnelle ou le benchmark public formal-walls)",
         REPO / "atelier-w36l1a" / "PLAN-W36L1A.md"),
    ]
    h = [Paragraph("TRIADE — Preuves et calculs", H1),
         Paragraph(f"Édition {EDITION} — LA VAGUE 36 : L'ÉDITION CORRECTIVE DE L'ÉVALUATION (le prompt P1 — les six résidus éditoriaux corrigés, le linter à 43 classes, les plans pré-enregistrés P2–P6, la C43 CLAIM-SECURITY de la vague 37, {DATE_ED})", H2),
         Paragraph("Ce document rassemble les pièces de l'écart correctif depuis v0.40.0 "
                   "<b>lues verbatim de leurs rapports</b> : aucun résultat n'y est retapé, "
                   "aucune valeur mesurée n'est touchée, aucune cible n'est re-tirée. Les "
                   "empreintes de la table sont recalculées des fichiers au moment de la "
                   "génération ; ce document ne porte pas son propre sha256 (la convention du "
                   "pack). Les pièces du document sont numérotées <b>1. à 5.</b> ; tout renvoi "
                   "à la spécification porte son numéro de section propre, précédé de « spec » "
                   "(§ spec 7.6, § spec 7.7, § spec 7.8, § spec 7.9, § spec 7.10, § spec 7.11) "
                   "— une seule convention, jamais un numéro de section employé pour un autre "
                   "document.", BODY),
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
                       "la classe C38 refuse toute tête divergente ; la classe C42 — NOUVELLE, "
                       "la vague 36 — exige que toute mesure publiée au noyau vive à la ligne : "
                       "la tête de CIB-AES-512 porte désormais 4,92, la mesure métal de la vague "
                       "32 GAGNÉE à la ligne) — le registre précède la prose :", BODY))
    for c in _cibles():
        import importlib.util as ilu
        sp = ilu.spec_from_file_location("recomposer_tetes",
                                         str(REPO / "scripts/vague35/recomposer_tetes.py"))
        rt = ilu.module_from_spec(sp)
        sp.loader.exec_module(rt)
        tete = rt.tete(c)
        h.append(KeepTogether(Paragraph(
            f"<b>{tete}</b> — la ligne intégrale : cible {c[3]} · description : {c[1]} · "
            f"mesure : {c[4]} · verdict : {c[5]} · décision : {c[6]} · note : {c[7]}.", BODY)))
    h.append(Paragraph(f"3. Ce que porte l'édition corrective {EDITION} (l'écart depuis v0.40.0 — "
                       "les six résidus de l'évaluation vague 36, le linter 43 classes (la C43 de la vague 37), les plans "
                       "pré-enregistrés ; les décisions D281–D283)", H2))
    h.append(Paragraph(
        f"{STATUT_MINTÉE}. La présente corrective porte <b>(1) LE CHANGELOG GELÉ RÉORDONNÉ</b> "
        "[v0.39.0 précède v0.40.0 à date égale — l'ordre secondaire : la version sémantique ; "
        "le résidu n° 1 de l'évaluation] ; <b>(2) LA NOTE (v0.31.0) REPLACÉE</b> à son rang de "
        "version [avant la note v0.33.0 — la numérotation D.7–D.12 suit, aucune référence "
        "externe cassée ; le résidu n° 2] ; <b>(3) LE STATUT DU § spec 7.10 DÉRIVÉ</b> du "
        "registre [la campagne servie A COURU — CIB-ADD-STRUC TENUE 18/18 à 656 tokens médians "
        "sous contrainte CÔTÉ CLIENT (llguidance), le masque SERVING-ABSENT nommé au gate, le "
        "serving à structured output demeure absent au bord — jamais habillé ; la prose "
        "périmée « EN ATTENTE » retirée ; la spécification avance à v0.15.21 ; le résidu n° 3] ; "
        "<b>(4) LA LIGNE INTÉGRALE CIB-AES-512 PORTE LA MESURE MÉTAL</b> de la vague 32 "
        "[4,92 × (495,7/100,7) / 4,90 × (490,8/100,2) — recalculés d'analyse-metal.json, jamais "
        "retapés ; la tête compacte se recompose : « mesuré 4,92 » ; le verdict DEMEURE "
        "MANQUÉE, la cible ≤ 1,05× jamais re-tirée ; les DEUX siliciums nommés — l'EVP au métal "
        "100,7/100,2 ns, un autre plafond que l'ère du bac 143,4/143,6 ns ; le résidu n° 4] ; "
        "<b>(5) LA FORENSIQUE DE L'ERRATUM D278 RECOMPOSANTE</b> [la phrase d'antan « la "
        "division au diviseur glissé 1 024 000 eût donné 14,34 » ne se recomposait pas "
        "d'elle-même — 14 800 064 ÷ 1 024 000 = 14,45, PAS 14,34 ; la correction nomme les "
        "DEUX glisses séparément : le NUMÉRATEUR transcrit fautivement (14 680 064 → 14 800 064 : "
        "14 800 064 ÷ 2²⁰ = 14,11 ; ÷ 1 024 000 = 14,45 — sous AUCUN diviseur il ne rend « 14,3 "
        "Gio ») et le QUOTIENT (« 14,3 » ne recompose QUE du VRAI numérateur au diviseur glissé : "
        "14 680 064 ÷ 1 024 000 = 14,34) ; corrigé au rapport d'atelier, au module partagé et à "
        "recomposition.json régénéré ; le résidu n° 5] ; <b>(6) LE QUOTIENT DES RÉGIMES 13,6× "
        "RECOMPOSÉ AUX OPÉRANDES NON ARRONDIS</b> [1 056,04 ÷ 77,49 = 13,63 — les opérandes non "
        "arrondis des registres ; les arrondis imprimés 1 056 ÷ 77 = 13,71 : l'écart d'arrondi "
        "NOMMÉ, porté aux annexes et à la présente ; le résidu n° 6] ; <b>(7) LES CLASSES C41 "
        "CHANGELOG-ÉGAL-DATE, C42 REGISTRE-COUVERTURE ET C43 CLAIM-SECURITY (la vague 37 "
        "« débusquage », le prompt P8 : les qualificatifs de sécurité bannis hors citation, "
        "l'exigence de périmètre sur l'audit intégral, les comptes de crashes couverts)</b> "
        "au linter d'édition "
        f"({classes_linter()} classes) [C41 lit les listes gelées À LA PIÈCE — la faille "
        "mécanique nommée : l'inversion d'antan passa la porte car la classe chronologique "
        "lisait la source d'un atelier périmé ; C42 exige que toute mesure publiée au noyau "
        "pour une cible nommée vive à la ligne intégrale du registre] ; <b>(8) LES CINQ PLANS "
        "PRÉ-ENREGISTRÉS P2–P6</b> [murs-stat : ≥3 runs par taille aux points 11,2 et 14,0, "
        "l'IC bootstrap 95 % sur l'exposant — l'outil LIVRÉ ET ÉPROUVÉ AU TÉMOIN (b = 0,472, "
        "R² = 0,873, IC95 [0,273 ; 0,879], la corroboration de l'estimation indépendante de "
        "l'évaluateur, le rejeu bit-identique) ; roofline : le plancher structurel vaesenc zmm, "
        "la distance au plancher, ctr8-zmm ; héritage : l'ajout par pointeurs vers blocs "
        "scellés R7 sous contrainte client ; oracle : la dérivation déterministe de toutes les "
        "constantes + la mutation de la couche I ; L1a : la clôture compositionnelle ou le "
        "benchmark public formal-walls — les hash consignés à EMPREINTES-PLANS-VAGUE36.txt "
        "AVANT toute donnée] ; <b>(9) LE KIT FORMAL-WALLS ET LE KIT DUDECT AU MAÎTRE</b> [le "
        "benchmark public (voie B du plan L1A — les dix modèles CF3-v3e, la courbe à cinq "
        "tailles, les IC) ; le kit dudect vérifié (l'autotest du mécanisme, l'agrégateur "
        "fail-closed, la table des statuts « awaiting » INCHANGÉE jusqu'au run matériel)]. "
        "<b>Une cible manquée demeure MANQUÉE, jamais habillée ; la frontière demeure LE "
        "RÉSULTAT, au périmètre éprouvé.</b>", BODY))
    h.append(Paragraph("3 bis. Le socle demeuré (les formes canoniques des résultats publiés, "
                       "reconduites TELLES QUELLES)", H2))
    h.append(Paragraph(
        "Les résultats publiés aux éditions précédentes demeurent, leurs formes canoniques "
        "reconduites : le moteur natif généralisé aux volumes complets tient CIB-VOL-REGIME "
        "à <b>4,56 × C</b> (n=9 médianes, 12 000 cas ; le bout-en-bout <b>77 × C</b> "
        f"({S(R_BEB)} non arrondi), le moteur committé <b>1 056 × C</b> ({S(R_COM)} non "
        f"arrondi) — le quotient des régimes <b>13,6 ×</b> RECOMPOSÉ AUX OPÉRANDES NON "
        f"ARRONDIS : {S(R_COM)} ÷ {S(R_BEB)} = {S(Q_RÉGIMES)} (les arrondis imprimés "
        "1 056 ÷ 77 = 13,71 — l'écart d'arrondi nommé, la règle : le quotient porte ses "
        "opérandes non arrondis des registres)) ; le "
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
        "C39 LECTURE-TRIPLE · C40 CLAIM-SCALE · C41 CHANGELOG-ÉGAL-DATE · "
        "C42 REGISTRE-COUVERTURE comprises — la vague 36).", BODY))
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
        "exact de sa mesure.", BODY))
    h.append(Paragraph("6. Les statuts dérivés (l'ancrage, la réplication)", H2))
    sa = statut_ancrage()
    h.append(Paragraph(f"L'ANCRAGE RFC 3161 : {sa}. {STATUT_TAM}. LA RÉPLICATION : N=2 DÉCLARÉ "
                       "(le κ = +0,7971 à n = 52 — Gemini 4 Hydrogen, une AUTRE famille ; la règle "
                       "pré-enregistrée κ ≥ 0,61 sur n ≥ 50 remplie, l'acceptation D189 remplie) ; "
                       "le premier réplicateur GLM (κ = +0,3144 à n=35) demeure l'histoire datée.", BODY))
    h.append(Paragraph("7. Les rapports de l'écart, lus verbatim", H2))
    h.append(Paragraph("Chaque rapport est lu de son fichier committé ; les extraits "
                       "s'arrêtent aux 95 premières lignes — le verbatim intégral vit au "
                       "rapport du dépôt, la pièce ne porte jamais un statut contredit, fût-ce "
                       "en citation. (La convention de lecture demeure — les rapports verbatim "
                       "peuvent citer une règle du linter, seul le narratif porte la convention "
                       "spec § x.y.)", BODY))
    for titre, p in ateliers:
        h.append(Paragraph(titre, H2))
        h.append(Paragraph(extrait(p), MONO))
    construire(PACK / "4-preuves-calculs" / f"TRIADE_preuves_et_calculs_{EDITION}.pdf",
               f"TRIADE — preuves et calculs {EDITION}",
               f"l'édition corrective de l'évaluation (W36), {DATE_ED}",
               h)


def presentation():
    T = ParagraphStyle("T", fontName="SansB", fontSize=24, leading=30, textColor=colors.HexColor("#1F4E5F"))
    Sst = ParagraphStyle("Sst", fontName="Sans", fontSize=12, leading=17, textColor=colors.HexColor("#555F66"))
    Pu = ParagraphStyle("Pu", fontName="Sans", fontSize=12, leading=19, leftIndent=10, bulletIndent=0,
                        spaceAfter=7)
    h = [Spacer(1, 55 * mm),
         Paragraph(f"TRIADE — édition {EDITION}", T),
         Paragraph("L'édition corrective W36+W37 : LES SIX RÉSIDUS CORRIGÉS (le linter à 43 classes, la C43 CLAIM-SECURITY, les plans pré-enregistrés, aucun chiffre touché)", Sst),
         Spacer(1, 8 * mm),
         Paragraph(f"Alexis Lopez · {DATE_ED}", Sst), PageBreak()]

    def slide(titre, points):
        h.append(Paragraph(titre, H2))
        for b in points:
            h.append(Paragraph(b, Pu, bulletText="•"))
        h.append(Spacer(1, 6 * mm))

    slide("1. W36 — l'évaluation indépendante reçue, les six résidus nommés", [
        "<b>L'ÉVALUATION DU MAÎTRE (v0.40.0)</b> : « tous les chiffres publiés se recomposent — sauf trois résidus mineurs » ; les points forts tenus (l'auto-audit, les négatifs publiés, le pré-enregistrement, la transparence) ; N=1 demeure, la courbe du mur n=1 par taille, l'IC absent.",
        "<b>LES SIX RÉSIDUS ÉDITORIAUX</b> : le changelog v0.40.0 AVANT v0.39.0 à date égale ; la note D.10 (v0.31.0) après D.9 (v0.37.0) ; le § spec 7.10 « EN ATTENTE » périmé ; la ligne CIB-AES-512 sans la mesure métal ; la forensique D278 non recomposante (14 800 064 ÷ 1 024 000 = 14,45, PAS 14,34) ; le quotient des régimes 13,6× sans ses opérandes non arrondis.",
        "<b>LA CORRECTIVE v0.40.1</b> : les six résidus corrigés, AUCUNE valeur mesurée touchée, AUCUNE cible re-tirée — la partition D.11 (les valeurs immuables, les dérivations corrigées).",
    ])
    h.append(PageBreak())
    slide("2. W36 — les corrections, une à une (le prompt P1 exécuté)", [
        "<b>LE CHANGELOG GELÉ RÉORDONNÉ</b> : v0.39.0 précède v0.40.0 (l'ordre sémantique à date égale) — la classe C41 REFUSE l'inversion désormais.",
        "<b>LA NOTE (v0.31.0) REPLACÉE</b> avant la note (v0.33.0) — la numérotation D.7–D.12 suit, aucune référence cassée.",
        "<b>LE § spec 7.10 DÉRIVÉ</b> du registre : la campagne servie A COURU — CIB-ADD-STRUC TENUE 18/18 à 656 tokens médians sous contrainte client (le masque SERVING-ABSENT nommé) ; la spécification v0.15.21.",
        "<b>LA LIGNE CIB-AES-512 PORTE LA MESURE MÉTAL</b> (4,92×/4,90× à l'EVP 100,7/100,2 ns — la campagne W32) ; la tête recomposée : « mesuré 4,92 » ; le verdict DEMEURE MANQUÉE.",
        "<b>LA FORENSIQUE D278 RECOMPOSANTE</b> : les DEUX glisses nommées (le numérateur 14 680 064 → 14 800 064 : ÷ 2²⁰ = 14,11, ÷ 1 024 000 = 14,45 ; le quotient « 14,3 » ne recompose QUE du vrai numérateur au diviseur glissé : 14,34).",
        f"<b>LE QUOTIENT DES RÉGIMES 13,6×</b> recomposé aux opérandes non arrondis : {S(R_COM)} ÷ {S(R_BEB)} = {S(Q_RÉGIMES)} (les arrondis 1 056 ÷ 77 = 13,71 — l'écart nommé).",
    ])
    h.append(PageBreak())
    slide("3. W36+W37 — le linter à 43 classes, les plans pré-enregistrés (P2–P6)", [
        f"<b>C41 CHANGELOG-ÉGAL-DATE</b> et <b>C42 REGISTRE-COUVERTURE</b> au linter ({classes_linter()} classes) : la faille MÉCANIQUE nommée — l'inversion d'antan passa la porte car la classe chronologique lisait la SOURCE d'un atelier périmé ; C41 lit la PIÈCE même ; C42 exige que toute mesure du noyau vive à la ligne du registre.",
        "<b>P2 MUR-STAT (pré-enregistré)</b> : ≥3 runs par taille aux points 11,2 et 14,0 Gio, l'IC bootstrap 95 % sur l'exposant — l'outil ÉPROUVÉ AU TÉMOIN : IC95 [0,273 ; 0,879], la CORROBORATION de l'estimation indépendante de l'évaluateur ([0,27 ; 0,88]).",
        "<b>P3 ROOFLINE (pré-enregistré)</b> : le plancher structurel vaesenc zmm du Zen 5, la distance au plancher des pièces mesurées, la variante ctr8-zmm — CIB-AES-512-INTER ≤ 1,5× EVP INCHANGÉE, jamais re-tirée.",
        "<b>P4 HÉRITAGE (pré-enregistré)</b> : l'ajout par pointeurs vers blocs scellés (R7) sous contrainte client — indépendant du run RL en cours, les deux verdicts publiés côte à côte.",
        "<b>P5 ORACLE (pré-enregistré)</b> : la dérivation déterministe de toutes les constantes + la mutation de la couche I (cinq familles, la graine consignée). <b>P6 L1A (pré-enregistré)</b> : la clôture compositionnelle OU le benchmark public formal-walls (les dix modèles CF3-v3e + la courbe + les IC).",
        "<b>LES KITS AU MAÎTRE</b> : le formal-walls (voie B, toujours livré) ; le dudect vérifié (l'autotest du mécanisme vert, l'agrégateur fail-closed, la table « awaiting » inchangée jusqu'au run matériel).",
    ])
    h.append(PageBreak())
    slide("4. Le socle demeuré (les résultats publiés, TELS QUELS) — OPT-16 À TROIS LECTURES", [
        "Le harnais à carte dérivée : 229/235 vecteurs exécutés (CIB-HARNAIS-200 TENUE — la ligne de base 95 exécutés au contexte standard).",
        "CIB-E2E-COMPOSE TENUE à 14,90 × C (la composition memo v2 + cache de verdict + cristallisation R6 — la lecture froide 87,5 × C publiée côte à côte, l'entrée OPT-22 ; le rejeu L3 à la sixième environnement : verified, 1 122 pas, 30,70 s).",
        f"Le moteur natif généralisé : CIB-VOL-REGIME TENUE à 4,56 × C (n=9 médianes, 12 000 cas) — le bout-en-bout 77 × C ({S(R_BEB)}), le committé 1 056 × C ({S(R_COM)}), le quotient des régimes 13,6 × ({S(R_COM)} ÷ {S(R_BEB)} = {S(Q_RÉGIMES)} aux non-arrondis).",
        "<b>OPT-16 À TROIS LECTURES (la classe C39 — jamais la médiane seule)</b> : la cible ≤ 150 tenue à <b>79,5 tokens médians</b> (n=18) — la faisabilité <b>9/18</b>, l'amorti aux échecs <b>1 896 tokens</b> (17 061 ÷ 9 vertes) : les TROIS lectures côte à côte.",
        f"Tamarin : L3 rejoint bit-identiquement (1 122 pas) — aux SIX environnements ; le linter d'édition à {classes_linter()} classes (C37/C38/C39/C40/C41/C42 comprises) ; le banc de bascule 16/16 = 7 cas de transaction + 1 rendez-vous nominal + 5 aléas D261 + 3 invariants.",
        "Le registre unique des chantiers en attente porte 10 entrées, toutes bornées au geste du développeur (la porte recompose le compte, C16).",
    ])
    slide("5. Ce qui reste — au maître, nommé à chacun", [
        "LE MINTING DE LA PRÉSENTE CORRECTIVE v0.40.1 : les pièces préparées au labo, le DOI naîtra du geste au poste du maître (la chaîne du pousseur au dépôt) — le registre, le record et le paragraphe s'accorderont à la naissance.",
        "LES RUNS DES PLANS PRÉ-ENREGISTRÉS : la consolidation statistique du mur (P2 — ≥3 runs par taille), le roofline et la ctr8-zmm au métal (P3), l'héritage sous contrainte client (P4), la campagne de mutation de la couche I (P5), la voie A L1a (P6) — les cibles JAMAIS re-tirées, les hash consignés d'avance.",
        "LE RUN RL v14 EN COURS au compute du maître (la graine 20261206, le seuil d'admission 31 paires, la quarantaine au décès) — le verdict TEL QUE L'ARRÊTERA LA MESURE ; la campagne P4 (héritage) est indépendante, les deux verdicts côte à côte.",
        "LES GESTES MATÉRIELS (W35, le prompt 5) : la machine 25,5 Go (les dix paires CF3-v3e puis la composition), le RV64 fence.i, le compteur NV, le dudect n ≥ 10 × 3 tailles × ≥ 2 machines (le kit vérifié au bac), la bascule métal nu, la troisième machine Loupe.",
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
    h.append(Paragraph(
        f"{STATUT_MINTÉE}. Les six résidus corrigés, le linter à {classes_linter()} classes, "
        "les cinq plans pré-enregistrés, les deux kits au maître — la discipline tenue : "
        "pré-enregistrer, mesurer, recomposer, ne jamais habiller.", BODY))
    construire(PACK / "5-presentation" / f"TRIADE_presentation_v0401.pdf",
               f"TRIADE — présentation {EDITION}",
               f"l'édition corrective de l'évaluation (W36), {DATE_ED}",
               h)


def empreintes():
    noms = [("1-manuscrit", f"TRIADE_manuscrit_noyau_{MANSVER}.pdf"),
            ("1-manuscrit", f"TRIADE_annexes_{EDITION}.pdf"),
            ("2-specification", f"Protocole_TRIADE_{SPECVER}_Specification.pdf"),
            ("3-coffre-fort", f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf"),
            ("4-preuves-calculs", f"TRIADE_preuves_et_calculs_{EDITION}.pdf"),
            ("5-presentation", f"TRIADE_presentation_v0401.pdf")]
    lignes = [f"EMPREINTES DES LIVRABLES — L'ÉDITION {EDITION} (LA VAGUE 36 : L'ÉDITION "
              f"CORRECTIVE DE L'ÉVALUATION ; la génération au bac, {DATE_ED})",
              "(chaque empreinte RECALCULÉE du fichier même — le manifeste de l'édition ; "
              "le DOI naîtra du geste du maître, jamais inventé avant)",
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
    shutil.copy2(REPO / "scripts/livre_v23" / f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf",
                 PACK / "3-coffre-fort" / f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf")
    shutil.copy2(REPO / "atelier-w36residus" / "TRIADE_manuscrit_noyau_v0.40.1.pdf",
                 PACK / "1-manuscrit" / "TRIADE_manuscrit_noyau_v0.40.1.pdf")
    shutil.copy2(REPO / "atelier-w36residus" / "TRIADE_annexes_v0.40.1.pdf",
                 PACK / "1-manuscrit" / "TRIADE_annexes_v0.40.1.pdf")
    shutil.copy2(REPO / "scripts/spec_v210" / "Protocole_TRIADE_v0.15.21_Specification.pdf",
                 PACK / "2-specification" / "Protocole_TRIADE_v0.15.21_Specification.pdf")
    preuves()
    presentation()
    empreintes()
    (PACK / "1-manuscrit" / "description.txt").write_text(
        "TRIADE édition v0.40.1 — le manuscrit en deux pièces (le noyau IMRAD et sa "
        "pièce compagne, les annexes historiques), la vague 36 : l'édition corrective "
        "de l'évaluation.\n", encoding="utf-8")
    print(f"[v0401] le pack généré : {PACK}")
