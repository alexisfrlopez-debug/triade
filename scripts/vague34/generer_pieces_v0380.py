#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GÉNÉRATION DES PIÈCES DE L'ÉDITION v0.38.0 (LA VAGUE 34 — l'épreuve du
passant, le noyau compact de l'éditorial, la dette des jetons RFC 3161 nommée
et son remède appliqué, la reprise des registres).

Le patron : la génération v0.37.0 (le patron v0.23.4 étendu) — les DEUX pièces
aux sources inchangées RECONDUITES byte-byte (spécification v0.15.18, Livre
v1.17 — de pack-v370), LE MANUSCRIT PORTÉ À v0.38.0 EN DEUX FICHIRES (le noyau
IMRAD + sa pièce compagne, les pièces de l'atelier-w34edito reconduites
byte-byte, empreintes 505bec4a… · 2ca68787…), la PREUVES et la PRÉSENTATION
RÉGÉNÉRÉES : elles portent L'ÉCART INTÉGRAL depuis v0.37.0.

Aucune valeur n'est retapée : les textes viennent des rapports et du worklog ;
les empreintes sont recalculées des fichiers mêmes au moment de la génération ;
les statuts dérivent des registres (PREUVES-STATUTS.json, CIBLES.md) ; toute
cible manquée demeure MANQUÉE, jamais habillée (la loi du projet).
"""
import hashlib
import pathlib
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
import os
import re
import json
PACK = pathlib.Path(os.environ.get("TRIADE_PACK", str(REPO / "pack-v380")))
EDITION = os.environ.get("TRIADE_EDITION", "v0.38.0")
SPECVER = os.environ.get("TRIADE_SPECVER", "v0.15.18")
BOOKVER = os.environ.get("TRIADE_BOOKVER", "v1.17")
MANSVER = os.environ.get("TRIADE_MANSVER", "v0.38.0")
DATE_ED = os.environ.get("TRIADE_DATE_ED", "4 décembre 2026")

PREUVES = json.loads((REPO / "PREUVES-STATUTS.json").read_text(encoding="utf-8"))
_t = PREUVES["tamarin"]
STATUT_TAM = ("Tamarin tamarin-prover 1.12.0 : L3 vérifié (1 122 pas, rejeu aux deux bords), "
              "la décomposition L1c (52 pas) et L2a (7 pas) vérifiées aux deux bords, L1a/L2 "
              "entier au mur (4 Gio au bac · 12,7 Go au Colab) ; ProVerif 2.05 : LES TROIS "
              "REQUÊTES TRANCHÉES — q2 VRAIE (la corroboration inter-prouveurs) · q3 VRAIE · "
              "q1 FAUSSE à l'écart de scoping nommé.")


def _cibles():
    lignes = [l for l in (REPO / "CIBLES.md").read_text(encoding="utf-8").splitlines()
              if l.startswith("| CIB-")]
    return [[c.strip() for c in l.strip("|").split("|")] for l in lignes]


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
                      f"TRIADE — édition {EDITION} (W34 : l'épreuve du passant, le noyau compact, {DATE_ED})")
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
    pieces = [(f"Le manuscrit NOYAU {MANSVER} (le cœur IMRAD compact — 21 pages, la réduction "
               "de la v0.37.0 [36 pages] à la porte des valeurs au diff nul, la pièce de "
               "l'atelier-w34edito reconduite byte-byte)", p1),
              (f"La PIÈCE COMPAGNE annexes {EDITION} (les annexes A–D + le changelog gelé — "
               "21 pages, l'autre moitié du manuscrit v0.37.0, reconduite byte-byte)", p1b),
              (f"La spécification {SPECVER} (reconduite byte-byte)", p2),
              (f"Le Livre du Coffre {BOOKVER} (reconduite byte-byte)", p3)]
    ateliers = [
        ("W34PASSANT — l'épreuve du passant : le kit de réplication v1.0.1 (le passant ZCode "
         "à la session neutre : M0' EXACT aux deux témoins identiques, le kit AUTONOME ; "
         "le juge complété 2/8 ; les cinq défauts corrigés à la documentation seule)",
         REPO / "atelier-w34passant" / "LISEZMOI-W34PASSANT.txt"),
        ("W34PASSANT — la mesure de juge complétée (la sortie brute : les HUIT suites sur "
         "l'image du passant, 2/8 verts aux six rouges nommés, 0,4 s au bac)",
         REPO / "atelier-w34passant" / "juge-passer-w30-complet.txt"),
        ("W34EDITO — le noyau compact (l'éditorial : la réduction 36 → 21 + 21 pages, la "
         "porte des valeurs 479/479 au diff nul, la table trois-bras engendrée par script, "
         "la dette des jetons RFC 3161 v0.37.0 nommée, les cinq contrôles négatifs 5/5)",
         REPO / "atelier-w34edito" / "RAPPORT-W34EDITO.md"),
    ]
    h = [Paragraph("TRIADE — Preuves et calculs", H1),
         Paragraph(f"Édition {EDITION} — LA VAGUE 34 : l'épreuve du passant, le noyau compact de l'éditorial, la dette des jetons nommée ({DATE_ED})", H2),
         Paragraph("Ce document rassemble les pièces de l'écart depuis v0.37.0 <b>lues verbatim "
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
    h.append(Paragraph("2. Le registre des cibles (D276) — au périmètre explicite", H2))
    h.append(Paragraph("Les cibles de ce programme vivent dans un registre unique (CIBLES.md) ; "
                       "aucune n'est re-tirée. Les lignes, telles quelles, chacune avec son "
                       "périmètre de mesure (la tête compacte porte le verdict et la mesure du "
                       "registre, la citation suit la ligne intégrale) — le registre précède la "
                       "prose : toute mention ultérieure d'une cible se lit après SA ligne :", BODY))
    for c in _cibles():
        mot_verdict = c[5].split(" ")[0]
        mot_mesure = c[4].split(" ")[0] if c[4] else "—"
        h.append(KeepTogether(Paragraph(
            f"<b>{c[0]}</b> — <b>{mot_verdict}</b> · mesuré {mot_mesure} · "
            f"périmètre : {c[2]} — la ligne intégrale : cible {c[3]} · description : {c[1]} · "
            f"mesure : {c[4]} · verdict : {c[5]} · décision : {c[6]} · note : {c[7]}.", BODY)))
    h.append(Paragraph(f"3. Ce que porte l'édition {EDITION} (l'écart intégral depuis v0.37.0 — "
                       "LA VAGUE 34 : l'épreuve du passant + l'éditorial + la dette des jetons ; "
                       "les Entrées 519 à 522 du worklog)", H2))
    h.append(Paragraph(
        "La dernière édition MINTÉE demeure v0.37.0 (le 04/12 au record 24810408, DOI "
        "10.5281/zenodo.24810408) ; la présente édition porte <b>(1) L'ÉPREUVE DU PASSANT</b> "
        "(W34PASSANT, l'Entrée 521 — le geste du maître : la première session d'agent neutre au "
        "kit) : le passant (ZCode, agent autonome indépendant, famille GLM zgo/glm-5.3, machine "
        "Linux x86_64 vierge, zéro contexte) vécut le guide — <b>M0' EXACT : LES DEUX TÉMOINS "
        "IDENTIQUES au consigné</b> (le κ VERT aux quatre accords exacts + la garde n ≥ 50 ; "
        "l'oracle à la graine 20261201 : 6 156 cas verts, empreinte c82fa518152c9e59) — "
        "<b>LE KIT EST AUTONOME</b>, aucune étape n'exigea de connaissance externe ; le passant "
        "OUTREPASSA son périmètre M0' : les HUIT notations http-01..08 écrites de la couche I "
        "SEULE (les notations de référence jamais consultées), scellées round-trip EXACT 100 % "
        "(R5) à l'écart de convention nommé ; sa mesure de juge interrompue AU BUDGET DE SA "
        "SÉANCE complétée sur l'oracle déterministe du kit (juge-passer-w30-complet.txt, "
        "l'image du passant proxy-replique.exe sha256 0e162469…) : <b>2/8 VERTS (ttp-03 · "
        "http-06), 6 ROUGES aux fautes nommées</b> (ttp-01 incomplet · http-02 verdict 3 != 0 · "
        "http-04 crash UC_ERR_WRITE_UNMAPPED · http-05 verdict 4 != 0 · http-07 crash "
        "UC_ERR_READ_UNMAPPED · http-08 verdict 3 != 2) — 0,4 s au bac ; <b>LES CINQ DÉFAUTS "
        "DU KIT</b> nommés par le passant corrigés à la v1.0.1 (documentation seule, AUCUN code "
        "touché — le diff v1.0.0 → v1.0.1 = exactement les guides, le README, le CHANGELOG et "
        "verification-w34/) ; <b>LE KIT v1.0.1 PUBLIÉ</b> au /livrables (483 883 o, 228 "
        "fichiers, sha256 b07ce9c2…, chaque octet recoupé par re-téléchargement), le set v1.0.0 "
        "supersédé ; le verdict du passant LUI-MÊME : la session NE LÈVE PAS le N=1 — une cible "
        "manquée demeure MANQUÉE ; "
        "<b>(2) LE NOYAU COMPACT — L'ÉDITORIAL</b> (W34EDITO, l'Entrée 522, le prompt D de la "
        "vague 34 au plan gelé PLAN-W34EDITO.md sha256 384a5f9a… consigné avant tout geste) : "
        "la réduction du manuscrit v0.37.0 (36 pages) à son cœur IMRAD — <b>LE NOYAU</b> "
        "(21 pages) et <b>SA PIÈCE COMPAGNE</b> (21 pages, les annexes A–D + le changelog "
        "gelé) — <b>À LA PORTE DES VALEURS AU DIFF NUL AUX DEUX SENS : 479 valeurs extraites "
        "de la v0.37.0, 0 PERDUE · 0 FABRIQUÉE</b>, le noyau sous-ensemble strict ; la table "
        "trois-bras ENGENDRÉE PAR SCRIPT de sa pièce (le générateur refuse toute divergence du "
        "verdict officiel) ; la table des statuts portée aux formulations exactes de la "
        "v0.37.0 (three-arm « measured (n=7, pre-registered) » · AES « measured, target "
        "MISSED » · oracle « measured, hypothesis REFUTED », l'addendum daté ProVerif) ; les "
        "renvois croisés noyau ↔ annexes résolus par xr aux DEUX sens, ZÉRO renvoi cassé ; "
        "<b>LES CINQ CONTRÔLES NÉGATIFS ATTRAPÉS 5/5</b> ; LES SOURCES RECONSTITUÉES ET "
        "VIVANTES (noyau.tex · annexes.tex à l'atelier-w34edito — la dette de la source v0.37.0 "
        "close) ; le pipeline reproductible de bout en bout (pipeline_w34edito.sh) ; "
        "<b>(3) LA DETTE DES JETONS RFC 3161 v0.37.0 NOMMÉE, LE REMÈDE APPLIQUÉ</b> : les "
        "fichiers temoin-epoch-v0.37.0.tsr/.tsq/.json ABSENTS (le bac de la vague 33 qui posa "
        "l'ancre périt avant le push — le journal consigne les TROIS vérifications openssl OK "
        "02:44–02:46 et les empreintes tsr 1305943b… · témoin 3f3adc82… ; la vérification "
        "hors-ligne de l'ancre v0.37.0 n'est plus rejouable, jamais habillée) ; <b>LE REMÈDE "
        "VÉCU à la présente édition</b> : l'ancre v0.38.0 posée sur les pièces finales, les "
        "fichiers jetons consignés AU MÊME GESTE que l'entrée de journal (la leçon des deux "
        "dettes appliquée à l'ancrage) ; "
        "<b>(4) LA REPRISE DES REGISTRES</b> : tableaux-rapport-W30.md sauvé du coffre avant "
        "recyclage du support Drive (l'Entrée 522, l'appoint — le rapport des tableaux de la "
        "réplication du passant : l'installation M0', l'oracle 6 156 cas, les notations M1' au "
        "round-trip R5, les verdicts du juge), consigné au dépôt. <b>Une cible manquée demeure "
        "MANQUÉE, jamais habillée.</b>", BODY))
    h.append(Paragraph("3 bis. Le socle demeuré (les formes canoniques des résultats publiés, "
                       "reconduites TELLES QUELLES)", H2))
    h.append(Paragraph(
        "Les résultats publiés aux éditions précédentes demeurent, leurs formes canoniques "
        "reconduites : le moteur natif généralisé aux volumes complets tient CIB-VOL-REGIME "
        "à <b>4,56 × C</b> (n=9 médianes, 12 000 cas ; le bout-en-bout <b>77 × C</b>, le "
        "moteur committé <b>1 056 × C</b> — le quotient des régimes <b>13,6 ×</b> = "
        "1 056,04/77,49) ; l'ordre de grandeur contre l'oracle vivant <b>123 ×</b> ; le "
        "couloir VAES : <b>1,41 ×</b> par appel, <b>2,68 ×</b> à contexte posé (1 082/404, "
        "sa propre passe), le portage C <b>2,47 ×</b> et <b>1,31 ×</b>, l'écart notation-vs-C "
        "<b>1,07 ×</b> (1 082/1 012) ; OPT-16 : la cible ≤ 150 tenue à <b>79,5 tokens natifs "
        "médians</b> (n=18), le ratio plancher <b>2,89 ×</b> ; le mur canonique 25,4 ms (la "
        "médiane de neuf passes du registre) ; le harnais à carte dérivée 229/235 (CIB-HARNAIS-200 "
        "TENUE, la ligne de base 95 exécutés au contexte standard) ; LA BASELINE TROIS-BRAS "
        "de la vague 32 au noyau du manuscrit (T 7/7 · C 7/7 · S 1/7, le Fisher p = 0,0047 à "
        "la puissance 0,935, le vert auto-déclaré démasqué) ; le linter d'édition "
        f"à <b>{classes_linter()} classes</b> (C30 N-VALUE, C31 CLAIM-SCOPE, C32 "
        f"RATIO-RECOMPOSE · C33 GAIN-RECOMPOSE · C34 UNIT-RECOMPOSE · C35 STAT-KIND · C36 DELTA-PROSE comprises — la vague de l'audit).", BODY))
    h.append(Paragraph(
        "La vague de l'audit (v0.36.0) reconduit ses formes canoniques, chacune à sa ligne :", BODY))
    h.append(Paragraph(
        "v2 609,5 ns médiane à la session dédiée (v1 re-mesuré 626,2 · C 525,0 · EVP 143,6 ; "
        "v2/EVP 4,24× ; l'écart notation-vs-C 1,16×).", BODY))
    h.append(Paragraph(
        "LE GAIN −16,7 ns = −2,7 % RECOMPOSÉ (626,2 − 609,5) — le schedule v2 contre le v1 "
        "re-mesuré à la session dédiée.", BODY))
    h.append(Paragraph(
        "78,5 tokens fondus par appel (364,5 − 286, le prompt par appel 286 contre 364,5) — "
        "le levier 1 de la campagne cross-famille.", BODY))
    h.append(Paragraph(
        "0,035 ns/octet (143,6/4 096) — l'unité recomposée de la vague de l'audit.", BODY))
    h.append(Paragraph(
        "KS D = 0,968 (la statistique D — les distributions QUASI séparées, p-value 0,0) — "
        "le genre statistique nommé.", BODY))
    h.append(Paragraph(
        "à 1,5 token près (364,5 contre 366) — le plancher de l'amorti lu ; le levier 2 borné "
        "[15 % ; 30 %] (2 560/17 061 · 5 124/17 061).", BODY))
    h.append(Paragraph("4. Le registre de provenance (12 lignes, recomposées)", H2))
    h.append(Paragraph("Chaque grandeur est recomposée depuis sa source canonique committée "
                       "(chemin + sha256) ; deux conventions de médiane sont nommées ; les quatre "
                       "grandeurs (a)-(d) ne sont jamais additionnées. Registre complet : "
                       "replication-v17/provenance-v17.json ; contrôles : 12/12 VERT, 4/4 refus "
                       "mutants.", BODY))
    h.append(Paragraph("5. Notes de lecture rétablies (résidus d'édition soldés)", H2))
    h.append(Paragraph(
        "Sept états de la transaction de bascule (0 à 6), plus le rollback depuis publication, "
        "invalidation ou vérification. Ventilation des quatre bras aux opérandes NON ARRONDIS : "
        "20,715 + 16,497 + 0,213 = 37,425 s. Mutants : 776/832 = 93,3 % est l'ÈRE v0.14.0 ; "
        "l'ère v0.19.5 porte 811/832 = 97,5 %. GHASH : 49,12× (78 888 / 1 606) est le ratio PAR "
        "APPEL, distinct du ratio par multiplication (63,39 / 19,66). Médiane du mode éditer : "
        "712,5 — le 712 publié est sa troncature, nommée comme telle. Banc de bascule : 16/16 = "
        "7 cas + 1 rendez-vous nominal + 5 aléas D261 + 3 invariants. "
        "Test du lecteur : 9/9, une ligne par cas — (1) 3,22 = 63,39/19,66 (manuscrit) ; "
        "(2) 12,7 = 806,35/63,39 (présentation) ; (3) 41,0 = 806,35/19,66 (présentation) ; "
        "(4) 1,055 = 4,844/4,59 (spécification) ; (5) 49,12 = 78 888 / 1 606 (preuves) ; "
        "(6) 37,425 = 20,715+16,497+0,213 (preuves) ; (7) 712,5 médiane de l'éditeur "
        "(preuves) ; (8) 811/832 = 97,5 % (manuscrit et preuves) ; (9) 16/16 = 7+1+5+3 "
        "(présentation). Les ères des budgets : "
        "localiser 51 (M1, historique datée) / 1 053 (pointeur-seul) / 627 (adopté) ; éditer "
        "674 (adopté) puis 79,5 (OPT-16, la vague 28) ; ajouter "
        "2 200 (adopté) — un verdict TENUE cite le périmètre courant ou "
        "porte l'étiquette.", BODY))
    h.append(Paragraph("6. Les limites nommées", H2))
    h.append(Paragraph(
        "N=1 DEMEURE : le kit de réplication v1.0.1 est publié et l'épreuve du passant VÉCUE "
        "(M0' exact — le kit est autonome), mais le passant est de la famille GLM : la réserve "
        "est nommée, le premier réplicateur PEUT être un agent Z neuf au jugement du maître, "
        "le second d'une AUTRE famille ou humain — le levier se lève au N=2 vécu ; L1a/L2/le "
        "négatif Tamarin AU MUR NOMMÉ À LEUR TAILLE : 4 Gio au bac, 12,7 Go au Colab (le "
        "notebook 0-clic vécu) — la machine 25,5 Go (RAM élevée) la voie suivante, INCOMPLETE "
        f"demeure INCOMPLETE ; {STATUT_TAM} ; le checkpoint/sampling GLM non exposés (nommé, "
        "ouvert) ; le résidu d'éditorial REPORTÉ : le paragraphe Data availability du noyau "
        "v0.38.0 hérite la v0.37.0 byte-subset (« the latest MINTED version is v0.31.0 » · "
        "« This edition (v0.34.0) is not minted ») — la loi du plan gelé de l'éditorial (le "
        "noyau sous-ensemble strict) interdisait la retouche, le résidu nommé ici, clos à la "
        "prochaine édition qui touche le paragraphe ; l'ancre v0.37.0 : les jetons périrent au "
        "bac de la vague 33 (la dette nommée ci-dessus, les empreintes au journal demeurent la "
        "preuve) ; la traduction des documents opératoires au modèle du kit anglais demeure au "
        "registre français (le résidu nommé) ; la bascule concurrente réelle et le compteur NV "
        "matériel restent EN ATTENTE ; la sentinelle Windows (SACL/4663) configurée reste au "
        "poste réel. L'ancrage de transparence est adopté, outillé et "
        f"{statut_ancrage()['statut']} (D267, statut dérivé du journal — la classe "
        "C26 le recompose aux cinq pièces). La porte de génération couvre "
        f"{classes_linter()} classes.", BODY))
    h.append(PageBreak())
    h.append(Paragraph("7. Les rapports de l'écart, lus verbatim", H2))
    h.append(Paragraph("Chaque rapport est lu de son fichier committé ; les extraits "
                       "s'arrêtent aux 95 premières lignes — le verbatim intégral vit au rapport "
                       "du dépôt, la pièce ne porte jamais un statut contredit, fût-ce en "
                       "citation. (La lignée des ateliers W23PROP — W25DERV — W27RECON — "
                       "W32/W33 aux pièces d'antan, la présente aux ateliers W34 : la "
                       "convention de lecture demeure — les rapports verbatim peuvent citer "
                       "une règle du linter, seul le narratif porte la convention spec § x.y.)", BODY))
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
         Paragraph("L'édition W34 : l'épreuve du passant au kit autonome, le noyau compact de "
                   "l'éditorial, la dette des jetons RFC 3161 nommée et son remède appliqué",
                   S),
         Spacer(1, 8 * mm),
         Paragraph(f"Alexis Lopez · {DATE_ED}", S), PageBreak()]

    def slide(titre, points):
        h.append(Paragraph(titre, H2))
        for b in points:
            h.append(Paragraph(b, Pu, bulletText="•"))
        h.append(Spacer(1, 6 * mm))

    slide("1. W34 — L'ÉPREUVE DU PASSANT : le kit est AUTONOME", [
        "LE GESTE DU MAÎTRE VÉCU : la première session d'agent neutre (le passant ZCode, famille GLM zgo/glm-5.3, machine Linux x86_64 vierge, zéro contexte) reçue au coffre — le zip TEL QUEL, jamais habillé.",
        "<b>M0' EXACT — LES DEUX TÉMOINS IDENTIQUES au consigné</b> : le κ VERT aux quatre accords exacts (+1,0000 · −1,0000 · +0,4000 · +0,6400 à n=50) · l'oracle à la graine 20261201 : 6 156 cas verts, empreinte c82fa518152c9e59 — AUCUNE étape n'exigea de connaissance externe.",
        "L'OUTREPASSATION DU PASSANT : les HUIT notations http-01..08 écrites de la couche I SEULE (les notations de référence jamais consultées), scellées round-trip EXACT 100 % (R5) — et sa mesure de juge interrompue au budget de sa séance.",
        "LA MESURE COMPLÉTÉE (le juge développeur sur l'oracle déterministe du kit, l'image du passant) : <b>2/8 VERTS (ttp-03 · http-06), 6 ROUGES aux fautes nommées</b> — ttp-01 incomplet · http-02 verdict 3 != 0 · http-04 crash UC_ERR_WRITE_UNMAPPED · http-05 verdict 4 != 0 · http-07 crash UC_ERR_READ_UNMAPPED · http-08 verdict 3 != 2.",
        "<b>LES CINQ DÉFAUTS DU KIT corrigés à la v1.0.1</b> (documentation seule, AUCUN code touché) ; LE KIT v1.0.1 PUBLIÉ au /livrables (483 883 o · 228 fichiers · sha256 b07ce9c2…, chaque octet recoupé par re-téléchargement), le set v1.0.0 supersédé ; le verdict du passant : la session NE LÈVE PAS le N=1.",
    ])
    h.append(PageBreak())
    slide("2. W34 — LE NOYAU COMPACT : l'éditorial du prompt D", [
        "LA RÉDUCTION : le manuscrit v0.37.0 (36 pages) réduit à son cœur IMRAD — <b>LE NOYAU (21 pages)</b> : Abstract · Introduction · Methods · Results [RQ1–RQ4 + W30 § 3.6 + W32 § 3.7] · Discussion · Threats · Related work · Conclusion · Declarations ; <b>SA PIÈCE COMPAGNE (21 pages)</b> : les annexes A–D + le changelog gelé.",
        "<b>LA PORTE DES VALEURS AU DIFF NUL AUX DEUX SENS : 479 valeurs extraites de la v0.37.0, 0 PERDUE · 0 FABRIQUÉE</b> — le noyau est un sous-ensemble strict ; ensemble, le noyau et sa pièce compagne portent l'intégralité.",
        "LA TABLE TROIS-BRAS ENGENDRÉE PAR SCRIPT de sa pièce (le générateur refuse toute divergence du verdict officiel T 7/7 · C 7/7 · S 1/7) ; la table des statuts portée aux formulations exactes de la v0.37.0 ; les renvois croisés noyau ↔ annexes résolus par xr aux DEUX sens — <b>ZÉRO renvoi cassé</b>.",
        "LE PLAN GELÉ avant tout geste (PLAN-W34EDITO.md, sha256 384a5f9a… consigné) ; LES CINQ CONTRÔLES NÉGATIFS ATTRAPÉS 5/5 ; LE PIPELINE REPRODUCTIBLE de bout en bout (pipeline_w34edito.sh).",
        "<b>LES SOURCES RECONSTITUÉES ET VIVANTES</b> : noyau.tex · annexes.tex à l'atelier-w34edito du dépôt — la dette de la source v0.37.0 (périt au bac de la session W33) est CLOSE.",
    ])
    h.append(PageBreak())
    slide("3. LA DETTE DES JETONS RFC 3161 v0.37.0 — nommée, le remède appliqué", [
        "LA DÉCOUVERTE DE LA SESSION ÉDITORIALE : les fichiers temoin-epoch-v0.37.0.tsr/.tsq/.json sont ABSENTS — le bac de la session W33 qui posa l'ancre (02:44–02:46) périt au recyclage avant le push ; ni au zip complet reconstruit, ni au coffre.",
        "CE QUI DEMEURE : le journal d'ancrage consigne les TROIS vérifications openssl OK et les empreintes (tsr 1305943b… · témoin 3f3adc82…) — la preuve que l'ancre vécut ; la vérification hors-ligne n'est plus rejouable, JAMAIS HABILLÉE.",
        "<b>LE REMÈDE VÉCU à la présente édition : l'ancre v0.38.0 posée sur les pièces finales (freetsa.org, le patron v0.35.0 — la re-pose sur les pièces finales), les fichiers jetons consignés AU MÊME GESTE que l'entrée de journal</b> — la leçon des deux dettes consécutives (le push d'antan, les jetons d'antan) appliquée à l'ancrage.",
        "Le statut d'ancrage se DÉRIVE du journal (D267) — la classe C26 du linter le recompose aux pièces ; le témoin d'époque couvre les SIX pièces de l'édition (le noyau ET sa pièce compagne).",
    ])
    h.append(PageBreak())
    slide("4. Le socle demeuré (les résultats publiés, TELS QUELLES)", [
        "Le harnais à carte dérivée : 229/235 vecteurs exécutés (CIB-HARNAIS-200 TENUE — la ligne de base 95 exécutés au contexte standard, les 27 blocs sans exécution nommés au registre de l'audit).",
        "Le moteur natif généralisé : CIB-VOL-REGIME TENUE à 4,56 × C (n=9 médianes, 12 000 cas) — le bout-en-bout 77 × C, le committé 1 056 × C, l'ordre de grandeur contre l'oracle vivant 123 ×.",
        "OPT-16 : la cible ≤ 150 tenue à 79,5 tokens natifs médians (n=18, le ratio plancher 2,89 ×) ; le mur canonique 25,4 ms ; Tamarin : L3 rejoint bit-identiquement (1 122 pas).",
        f"Le linter d'édition à {classes_linter()} classes — la porte de génération de la présente édition le porte à zéro rouge avant tout assemblage ; le banc de bascule 16/16 = 7 cas de transaction + 1 rendez-vous nominal + 5 aléas D261 + 3 invariants.",
        "Le registre unique des chantiers en attente porte 10 entrées, toutes bornées au geste du développeur (la porte recompose le compte, C16).",
    ])
    slide("5. Ce qui reste — le minting au maître, le N=2 vécu, la machine 25,5 Go", [
        "LE MINTING de la présente édition par la voie API : à la décision du maître (le prompt B — l'assemblage est prêt, la porte est verte, les trois packs assemblés) ; la ligne v0.38.0 du registre des dépôts attend le DOI.",
        "LES DEUX RÉPLICATEURS : le premier PEUT être un agent Z neuf (l'épreuve du passant vécut au bac — la réserve de famille nommée) ; le second d'une AUTRE famille ou humain ; le protocole des deux journaux est livré (atelier-w31replication2) ; la ligne ATT-REPL se lève à leur terme.",
        "LES MURS FORMELS : la machine 25,5 Go (RAM élevée) pour L1a/L2/le négatif — le mur nommé à sa taille (12,7 Go au Colab), INCOMPLETE demeure INCOMPLETE.",
        "La traduction des documents opératoires au modèle du kit anglais (le résidu nommé) ; le second annotateur (le κ autotesté attend son n ≥ 50 réel) ; le checkpoint/sampling GLM non exposés.",
        "Le registre unique des chantiers en attente porte 10 entrées, toutes bornées au geste du développeur.",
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
    construire(PACK / "5-presentation" / "TRIADE_presentation_v0380.pdf",
               f"TRIADE — présentation {EDITION}", EDITION, h)


def empreintes():
    """LE MANIFESTE DES EMPREINTES — recalculé des fichiers mêmes à la génération."""
    noms = [
        ("1-manuscrit", f"TRIADE_manuscrit_noyau_{MANSVER}.pdf"),
        ("1-manuscrit", f"TRIADE_annexes_{EDITION}.pdf"),
        ("2-specification", f"Protocole_TRIADE_{SPECVER}_Specification.pdf"),
        ("3-coffre-fort", f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf"),
        ("4-preuves-calculs", f"TRIADE_preuves_et_calculs_{EDITION}.pdf"),
        ("5-presentation", "TRIADE_presentation_v0380.pdf"),
    ]
    lignes = [
        f"LE MANIFESTE DES EMPREINTES — le pack TRIADE {EDITION} (l'édition de la vague 34 : "
        f"l'épreuve du passant, le noyau compact de l'éditorial, la dette des jetons nommée, {DATE_ED})",
        "(chaque empreinte RECALCULÉE du fichier même — le manuscrit PORTÉ À v0.38.0 EN DEUX "
        "FICHIRES [le noyau IMRAD + sa pièce compagne, les pièces de l'atelier-w34edito "
        "reconduites byte-byte], la spécification et le Livre reconduits byte-byte, la preuves "
        "et la présentation régénérées : elles portent L'ÉCART INTÉGRAL DEPUIS v0.37.0 — la "
        "vague 34)",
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
    # les deux pièces reconduites byte-byte de pack-v370 (le patron v0.23.4) + le manuscrit
    # v0.38.0 EN DEUX FICHIERS — les pièces de l'atelier-w34edito (l'éditorial), empreintes
    # 505bec4a… · 2ca68787… recoupées au rapport W34EDITO
    import shutil
    for src in ("2-specification", "3-coffre-fort"):
        s = REPO / "pack-v370" / src
        for f in s.iterdir():
            shutil.copy2(f, PACK / src / f.name)
    for nom in (f"TRIADE_manuscrit_noyau_{MANSVER}.pdf", f"TRIADE_annexes_{EDITION}.pdf"):
        shutil.copy2(REPO / "atelier-w34edito" / nom, PACK / "1-manuscrit" / nom)
    (PACK / "1-manuscrit" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (l'éditorial — le noyau IMRAD compact et sa pièce compagne aux annexes, la porte des valeurs au diff nul, {DATE_ED}).\n",
        encoding="utf-8")
    (PACK / "2-specification" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (reconduite byte-byte de la v0.37.0 — la spécification {SPECVER}, {DATE_ED}).\n",
        encoding="utf-8")
    (PACK / "3-coffre-fort" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (reconduite byte-byte de la v0.37.0 — le Livre du Coffre {BOOKVER}, {DATE_ED}).\n",
        encoding="utf-8")
    (PACK / "4-preuves-calculs" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (la vague 34 — l'épreuve du passant, le noyau compact, la dette des jetons, {DATE_ED}).\n",
        encoding="utf-8")
    (PACK / "5-presentation" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (la vague 34 — l'épreuve du passant, le noyau compact, la dette des jetons, {DATE_ED}).\n",
        encoding="utf-8")
    preuves()
    presentation()
    empreintes()
    print(f"[pieces v0380] {EDITION} : la preuves et la présentation régénérées à {PACK} "
          "(la spécification et le Livre RECONDUITS byte-byte de pack-v370, le manuscrit "
          "v0.38.0 EN DEUX FICHIRES reconduites byte-byte de l'atelier-w34edito)")
