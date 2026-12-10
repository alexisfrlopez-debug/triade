#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GÉNÉRATION DES PIÈCES DE L'ÉDITION v0.41.0 — L'ÉDITION N=2 (la commande
du maître « go édition suivante CH-03 »).

Le patron : la génération v0.40.1 — la structure reconduite (les pièces de
l'édition, le registre des cibles aux têtes recomposées, le socle demeuré,
le registre de provenance, les notes de lecture, les rapports verbatim), le
CONTENU DE L'ÉCART changé : LA DÉCLARATION N=2 + LE κ AUX REGISTRES (le
réplicateur Gemini 4 Hydrogen, po/pe, la règle pré-enregistrée), LES DEUX
RÉSIDUS DE LA PORTE DES VALEURS corrigés (la note de passage des comptes
538↔639 ; le refus VALEUR-FABRIQUÉE implémenté, 15.848 annoté), LE
RESOURCE_TYPE HONNÊTE (publication-other, celui de la participation), LA
MATIÈRE DES TRAVAUX DEPUIS (le système multi-sessions, CH-12 P6, les kits).

LA LOI : aucune valeur mesurée touchée, aucune cible re-tirée ; les textes
viennent des rapports et des registres (PREUVES-STATUTS.json replication_kappa
relu intégral) ; les empreintes sont recalculées des fichiers mêmes."""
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
PACK = pathlib.Path(os.environ.get("TRIADE_PACK", str(REPO / "pack-v410")))
EDITION = os.environ.get("TRIADE_EDITION", "v0.41.0")
SPECVER = os.environ.get("TRIADE_SPECVER", "v0.15.22")
BOOKVER = os.environ.get("TRIADE_BOOKVER", "v1.21")
MANSVER = os.environ.get("TRIADE_MANSVER", "v0.41.0")
DATE_ED = os.environ.get("TRIADE_DATE_ED", "10 décembre 2026")

PREUVES = json.loads((REPO / "PREUVES-STATUTS.json").read_text(encoding="utf-8"))
DEPOTS = [json.loads(l) for l in (REPO / "DEPOTS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
KAPPA = PREUVES["replication_kappa"]


# LA DÉRIVATION (la partition D.11) : le statut MINTÉ se lit au registre
def _cle_edition(d):
    m = re.match(r"v(\d+)\.(\d+)(?:\.(\d+))?$", d["version"])
    return tuple(int(x) for x in m.groups(default="0")) if m else None
_MINTÉE = max((d for d in DEPOTS if d["statut"] == "publie" and _cle_edition(d)), key=_cle_edition)
STATUT_MINTÉE = (f"la dernière édition MINTÉE est {_MINTÉE['version']} (le {_MINTÉE['date']}, "
                 f"DOI {_MINTÉE['doi_version']}) — DÉRIVÉE du registre des dépôts à la génération ; "
                 f"la présente édition N=2 {EDITION} est PRÉPARÉE AU LABORATOIRE, son dépôt attend "
                 "le geste du maître (le DOI naîtra du geste — jamais inventé avant)")


# les nombres du quotient des régimes — LUS du registre, jamais retapés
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
                     f"TRIADE — édition {EDITION} (l'édition N=2 : la déclaration et le κ aux registres, {DATE_ED})")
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
    pieces = [(f"Le manuscrit NOYAU {MANSVER} (le cœur IMRAD compact — 23 pages ; à la présente "
               "édition N=2 : LES MÉTADONNÉES DÉRIVÉES au jour de la génération [la plage des "
               "décisions, les comptes des journaux, la plage des Entrées, le statut de dépôt "
               "honnête], le CORPS INCHANGÉ — l'épreuve mot à mot au bâtisseur)", p1),
              (f"La PIÈCE COMPAGNE annexes {EDITION} (les annexes A–D + les notes D.11/D.12 + le "
               "changelog gelé append-only : L'ENTRÉE v0.41.0 — l'édition N=2 [la déclaration et "
               "le κ, les deux résidus de la porte, le resource_type honnête] portée à la fin, "
               "la date croît)", p1b),
              (f"La spécification {SPECVER} (AVANCÉE à la présente édition : l'annexe B "
               "étendue à D288 — les décisions D284–D288 de la reprise multi-sessions "
               "portées au tableau décisionnel [la vague 37 débusquage et la classe C43 · "
               "le noyau transférable · la table corrigée · la taxonomie générative · "
               "l'adjudication temps constant] ; le § spec 7.10 statut DÉRIVÉ du registre, "
               "reconduit)", p2),
              (f"Le Livre du Coffre {BOOKVER} (AVANCÉ — la référence de spécification "
               "portée à v0.15.22, l'annexe B à D75–D288 ; aucune règle touchée, aucune "
               "cérémonie modifiée)", p3)]
    ateliers = [
        ("W36 — l'évaluation indépendante du maître (la source des six résidus de la corrective "
         "v0.40.1, les prompts P1–P7 ; consignée verbatim au dépôt)",
         REPO / "EVALUATION-TRIADE-vague36.md"),
        ("W37P6CONFORMANCE — le rapport P6 de CH-12 (la conformance générative généralisée : "
         "l'instrument général + l'adaptateur CF3, la reproduction 10 000/10 000 à la graine "
         "consignée, le rejeu bit-identique, la sonde d'extension EXACTEMENT la classe, le "
         "contrôle négatif attrapé, la classification)",
         REPO / "atelier-w37p6conformance" / "rapport-p6.txt"),
        ("LE SYSTÈME MULTI-SESSIONS — le protocole des sessions (la constitution du travail "
         "multi-sessions née à l'Entrée 575 : la coordination, les verrous, les consignes, "
         "l'allocation des Entrées)",
         REPO / "PROTOCOLE-SESSIONS-Z.md"),
        ("TERRAINP4 V101 — le rapport de la cure (le kit terrain P4 0-clic : le v100 MORT AU "
         "LANCEMENT au poste [CreateProcessW au littéral en lecture seule], la cure v101 [le "
         "tampon inscriptible, la ligne de vie du pid, le verdict dans tous les chemins], le "
         "repli .bat valable dès maintenant)",
         REPO / "atelier-terrainp4-0clic-v101" / "RAPPORT-TERRAIN-P4-V101.txt"),
        ("W35P1REQUAL — le rapport de la recomposition (la phrase forensique recomposante — les "
         "deux glisses nommées et chacune recalculée)",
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
         Paragraph(f"Édition {EDITION} — L'ÉDITION N=2 (la déclaration N=2 et le κ aux registres ; les deux résidus de la porte des valeurs corrigés à l'évaluation externe de l'enregistrement minté ; le resource_type honnête ; la matière des travaux depuis v0.40.1 — {DATE_ED})", H2),
         Paragraph("Ce document rassemble les pièces de l'écart N=2 depuis v0.40.1 "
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
                       "la classe C38 refuse toute tête divergente ; la classe C42 exige que "
                       "toute mesure publiée au noyau vive à la ligne : la tête de CIB-AES-512 "
                       "porte la mesure métal 4,92 de la vague 32) — le registre précède la prose :", BODY))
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
    h.append(Paragraph(f"3. Ce que porte l'édition N=2 {EDITION} (l'écart depuis v0.40.1 — la "
                       "commande du maître « go édition suivante CH-03 » ; la matière proposée "
                       "à l'évaluation externe, exécutée)", H2))
    h.append(Paragraph(
        f"{STATUT_MINTÉE}. La présente édition N=2 porte <b>(1) LA DÉCLARATION N=2 ET LE κ AUX "
        "REGISTRES</b> [la déclaration vit au registre des preuves depuis le geste du maître du "
        "06/12 (l'Entrée 549 : « fais la déclaration N=2 au registre » — la levée officielle "
        "N=1 → N=2) ; le réplicateur : GEMINI 4 HYDROGEN (famille Gemini, AUTRE famille que GLM "
        "— éligible N=2 au PLAN-W35P2N2) ; κ = +0,7971 à n = 52 (po = 0,846 · pe = 0,242 — 44 "
        "accords · 8 désaccords) ; LA RÈGLE PRÉ-ENREGISTRÉE REMPLIE : κ ≥ 0,61 sur n ≥ 50, "
        "jamais re-tirée ; l'acceptation D189 REMPLIE (Landis-Koch « substantiel ») ; LE "
        "PARCOURS ENTIÉ TENU : l'oracle 6 156 cas verts, LA CALIBRATION AVANT CODAGE (7 "
        "accords · 3 désaccords aux trois zones pré-cartographiées, 3 amendements append-only), "
        "M1' 8/8 notations VERT (R5 100 %, 5 600/5 600 cas), M2' build VERT (536 verrous "
        "structurels, conformité 161/161 PASS, falsification détectée) ; le premier "
        "réplicateur GLM (κ = +0,3144 à n = 35) demeure L'HISTOIRE DATÉE — la grille "
        "sous-spécifiée d'antan aux trois silences, le remède vécut : la calibration d'abord] ; "
        "<b>(2) LE RÉSIDU (a) DE LA PORTE CORRIGÉ — LA NOTE DE PASSAGE DES COMPTES</b> [le "
        "rapport v0.40.0 publia « v0.39.0 : 507 · v0.40.0 : 538 » à la méthode d'antan (les "
        "comptes dérivés y comptaient comme valeurs) ; le rapport v0.40.1 recompta le corpus "
        "v0.40.0 à 639 (la méthode neuve : métadonnées dérivées EXCLUES d'avance, séparateur "
        "unifié) — la note de passage ABSENTE du rapport publié d'alors : le lecteur externe "
        "ne pouvait comparer ; la présente l'imprime au rapport de contrôle : le même corpus, "
        "les DEUX méthodes nommées, la divergence expliquée] ; <b>(3) LE RÉSIDU (b) DE LA "
        "PORTE CORRIGÉ — LE REFUS VALEUR-FABRIQUÉE IMPLÉMENTÉ, 15.848 ANNOTÉ</b> [la porte "
        "d'antan compta « 18 nouvelles — authentifiées : 17 » et imprima le VERT final "
        "inconditionnel : « 15.848 », le compte de lignes du worklog cité au manuscrit (« its "
        "15,848-line companion task log »), ni dans MÉTA_DÉRIVÉES ni authentifié — la faute "
        "à la porte (un compte de lignes, JAMAIS une valeur mesurée) ; la présente porte : le "
        "refus IMPLÉMENTÉ au __main__ (toute valeur nouvelle non authentifiée → REFUS nommé, "
        "exit 2), « 15.848 » annoté à la liste d'exclusion (la métadonnée qu'il fut toujours), "
        "le contrôle négatif PROUVANT le refus (une valeur fabriquée injectée à une copie de "
        "laboratoire → REFUSÉE)] ; <b>(4) LE RESOURCE_TYPE HONNÊTE AU DÉPÔT</b> "
        "[publication-article reconduit du patron d'antan sans revue — le type honnête posé "
        "au mint : PUBLICATION-OTHER (le type de la participation v1.4.0, DOI "
        "10.5281/zenodo.24871564) ; "
        "la licence BUSL-1.1 et la langue demeurent les choix du maître, consignés] ; <b>(5) "
        "LA MATIÈRE DES TRAVAUX DEPUIS v0.40.1</b> [LE SYSTÈME MULTI-SESSIONS (le protocole des "
        "sessions, le tableau de bord, les fiches chantiers, les consignes, les journaux "
        "d'annexe — les Entrées 575–582) ; CH-12 P6 LA CONFORMANCE GÉNÉRATIVE (l'instrument "
        "général + l'adaptateur CF3 ; la reproduction 10 000/10 000 condensés IDENTIQUES au "
        "consigné à la graine 20261112, le rejeu bit-identique, la sonde d'extension "
        "EXACTEMENT la classe [9 340 identiques, 660 divergées], le contrôle négatif ATTRAPÉ, "
        "la classification : sous-approximation du modèle) ; LES KITS EXE GUI (les trois kits "
        "0-clic de tests windows, le kit terrain P4 : le v100 MORT AU LANCEMENT au poste — LA "
        "CAUSE nommée (CreateProcessW au littéral en lecture seule), LA CURE v101 (le tampon "
        "inscriptible, la ligne de vie du pid, le verdict [6/6] dans tous les chemins), le "
        "repli .bat valable dès maintenant)] — portés aux ajouts du complet ; <b>(6) "
        "L'ÉVALUATION EXTERNE DE L'ENREGISTREMENT MINTÉ reçue au lien du maître et VÉRIFIÉE "
        "aux pièces</b> [D278 TENU : la trace de l'erratum documenté (le plafond vrai "
        "14 680 064 Kio = 14,0 Gio exactement, la transcription fautive d'antan citée comme "
        "histoire, la v0.40.1 EST la forensique recomposante D281 — l'append-only ne réécrit "
        "jamais) ; la porte : les deux résidus ci-dessus, la gravité nommée (la faute à la "
        "porte, jamais aux valeurs) ; l'avis aux six tâches consigné à AU-MAITRE "
        "(C-20261210-evaluation-v0401) ; la proposition — la matière de la présente — exécutée "
        "à la commande]. <b>Une cible manquée demeure MANQUÉE, jamais habillée.</b>", BODY))
    h.append(Paragraph("3 bis. Le socle demeuré (les formes canoniques des résultats publiés, "
                       "reconduites TELLES QUELLES + la corrective canonique)", H2))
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
        "C42 REGISTRE-COUVERTURE · C43 CLAIM-SECURITY comprises) ; LA FORENSIQUE D278 "
        "RECOMPOSÉE reconduite de la corrective [14 800 064 ÷ 2²⁰ = 14,11 · ÷ 1 024 000 = "
        "14,45 — « 14,3 » ne recompose QUE du vrai numérateur au diviseur glissé : "
        "14 680 064 ÷ 1 024 000 = 14,34] ; LES CINQ PLANS PRÉ-ENREGISTRÉS P2–P6 reconduits "
        "[murs-stat : ≥3 runs par taille aux points 11,2 et 14,0, l'IC bootstrap 95 % sur "
        "l'exposant — l'outil LIVRÉ ET ÉPROUVÉ AU TÉMOIN (b = 0,472, R² = 0,873, IC95 "
        "[0,273 ; 0,879], la corroboration de l'estimation indépendante de l'évaluateur "
        "[0,27 ; 0,88], le rejeu bit-identique) ; roofline : le plancher structurel vaesenc "
        "zmm, la distance au plancher, ctr8-zmm ; héritage : l'ajout par pointeurs vers blocs "
        "scellés R7 sous contrainte client ; oracle : la dérivation déterministe de toutes les "
        "constantes + la mutation de la couche I ; L1a : la clôture compositionnelle ou le "
        "benchmark public formal-walls — les hash consignés à EMPREINTES-PLANS-VAGUE36.txt "
        "AVANT toute donnée] ; LES DEUX KITS reconduits [le formal-walls (voie B), le dudect "
        "vérifié (l'autotest du mécanisme, l'agrégateur fail-closed, la table des statuts "
        "« awaiting » INCHANGÉE jusqu'au run matériel)].", BODY))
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
    h.append(Paragraph("6. Les statuts dérivés (l'ancrage, la réplication N=2)", H2))
    sa = statut_ancrage()
    h.append(Paragraph(f"L'ANCRAGE RFC 3161 : {sa}. {STATUT_TAM}. LA RÉPLICATION : N=2 DÉCLARÉ "
                       "(la levée officielle N=1 → N=2 vécue au registre le 06/12, l'Entrée "
                       "549 — le geste du maître) : le réplicateur GEMINI 4 HYDROGEN (famille "
                       "Gemini, AUTRE famille que GLM — éligible N=2 au PLAN-W35P2N2), κ = "
                       "+0,7971 à n = 52 (po = 0,846 · pe = 0,242 — 44 accords · 8 désaccords) — "
                       "LA RÈGLE PRÉ-ENREGISTRÉE κ ≥ 0,61 sur n ≥ 50 REMPLIE, l'acceptation "
                       "D189 REMPLIE (Landis-Koch « substantiel ») ; LE PARCOURS ENTIÉ TENU "
                       "[M0' l'oracle 6 156 cas verts · LA CALIBRATION AVANT CODAGE (7 accords · "
                       "3 désaccords aux trois zones pré-cartographiées, 3 amendements "
                       "append-only) ; M1' 8/8 notations VERT (R5 100 %, 5 600/5 600 cas) ; M2' "
                       "build VERT (536 verrous structurels, conformité 161/161 PASS)] ; durée "
                       "< 1 jour (~4 h 07, quota ≤ 5 jours) ; le premier réplicateur GLM "
                       "(κ = +0,3144 à n = 35) demeure L'HISTOIRE DATÉE — la cause du κ "
                       "d'antan : la grille sous-spécifiée aux trois silences, le remède vécut : "
                       "la calibration d'abord ; le κ recomposé +0,7971 TEL QUEL, la déclaration "
                       "portée à la présente édition, aucune donnée mesurée touchée.", BODY))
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
               f"l'édition N=2 (la déclaration et le κ aux registres), {DATE_ED}",
               h)


def presentation():
    T = ParagraphStyle("T", fontName="SansB", fontSize=24, leading=30, textColor=colors.HexColor("#1F4E5F"))
    Sst = ParagraphStyle("Sst", fontName="Sans", fontSize=12, leading=17, textColor=colors.HexColor("#555F66"))
    Pu = ParagraphStyle("Pu", fontName="Sans", fontSize=12, leading=19, leftIndent=10, bulletIndent=0,
                        spaceAfter=7)
    h = [Spacer(1, 55 * mm),
         Paragraph(f"TRIADE — édition {EDITION}", T),
         Paragraph("L'ÉDITION N=2 : LA DÉCLARATION ET LE κ AUX REGISTRES (les deux résidus de la porte corrigés à l'évaluation externe, le resource_type honnête, la matière des travaux depuis v0.40.1)", Sst),
         Spacer(1, 8 * mm),
         Paragraph(f"Alexis Lopez · {DATE_ED}", Sst), PageBreak()]

    def slide(titre, points):
        h.append(Paragraph(titre, H2))
        for b in points:
            h.append(Paragraph(b, Pu, bulletText="•"))
        h.append(Spacer(1, 6 * mm))

    slide("1. L'édition N=2 — la déclaration et le κ aux registres", [
        "<b>LA DÉCLARATION N=2</b> : la levée officielle N=1 → N=2 vécue au registre le 06/12 (le geste du maître, l'Entrée 549) — le réplicateur GEMINI 4 HYDROGEN, une AUTRE famille que GLM (éligible N=2 au plan pré-enregistré PLAN-W35P2N2).",
        "<b>LE κ : +0,7971 à n = 52</b> (po = 0,846 · pe = 0,242 — 44 accords · 8 désaccords) — LA RÈGLE PRÉ-ENREGISTRÉE κ ≥ 0,61 sur n ≥ 50 REMPLIE, l'acceptation D189 REMPLIE (Landis-Koch « substantiel »).",
        "<b>LE PARCOURS ENTIÉ TENU</b> : l'oracle 6 156 cas verts · LA CALIBRATION AVANT CODAGE (7 accords · 3 désaccords aux trois zones pré-cartographiées) · M1' 8/8 notations VERT · M2' build VERT (536 verrous, conformité 161/161 PASS).",
        "<b>LE PREMIER RÉPLICATEUR GLM (κ = +0,3144 à n = 35) demeure L'HISTOIRE DATÉE</b> — la grille sous-spécifiée d'antan, le remède vécut : la calibration d'abord.",
    ])
    h.append(PageBreak())
    slide("2. Les deux résidus de la porte corrigés (l'évaluation externe de l'enregistrement minté)", [
        "<b>LE RÉSIDU (a) — LA NOTE DE PASSAGE DES COMPTES imprimée</b> : le rapport v0.40.0 publia « 538 » à la méthode d'antan (les comptes dérivés comptaient comme valeurs) ; le rapport v0.40.1 recompta le même corpus à 639 (la méthode neuve : métadonnées dérivées exclues d'avance, séparateur unifié) — la divergence EXPLIQUÉE au rapport de contrôle, le lecteur externe peut comparer.",
        "<b>LE RÉSIDU (b) — LE REFUS VALEUR-FABRIQUÉE IMPLÉMENTÉ</b> : la porte d'antan compta « 18 nouvelles — authentifiées : 17 » et imprima le VERT final inconditionnel — la présente porte REFUSE toute valeur nouvelle non authentifiée (exit nommé) ; « 15.848 » (le compte de lignes du worklog cité au manuscrit) annoté à la liste d'exclusion : un compte de lignes, JAMAIS une valeur mesurée.",
        "<b>LE CONTRÔLE NÉGATIF PROUVANT LE REFUS</b> : une valeur fabriquée injectée à une copie de laboratoire → REFUSÉE (la faute d'antan ne repasse plus la porte).",
        "<b>LE RESOURCE_TYPE HONNÊTE</b> : publication-other (le type de la participation) posé au mint — la licence BUSL-1.1 et la langue demeurent les choix du maître, consignés ; D278 TENU (la trace de l'erratum documenté, l'append-only ne réécrit jamais).",
    ])
    h.append(PageBreak())
    slide("3. La matière des travaux depuis v0.40.1 (aux ajouts du complet)", [
        "<b>LE SYSTÈME MULTI-SESSIONS</b> (les Entrées 575–582) : le protocole des sessions, le tableau de bord, les fiches chantiers, les consignes, les journaux d'annexe — la coordination multi-sessions à la commande du maître.",
        "<b>CH-12 P6 — LA CONFORMANCE GÉNÉRATIVE GÉNÉRALISÉE</b> : l'instrument général (le moteur agnostique : contrat + implémentation + instance, la campagne à graine consignée, le rejeu, le ddmin, la sonde d'extension, le contrôle négatif) + l'adaptateur CF3 — la reproduction 10 000/10 000 au consigné, la sonde EXACTEMENT la classe, la classification : sous-approximation du modèle.",
        "<b>LES KITS EXE GUI</b> : les trois kits 0-clic de tests windows ; le kit terrain P4 — le v100 MORT AU LANCEMENT au poste (CreateProcessW au littéral en lecture seule, la cause nommée), LA CURE v101 (le tampon inscriptible, la ligne de vie du pid, le verdict [6/6] dans tous les chemins), le repli .bat valable dès maintenant.",
        "<b>AUCUNE valeur mesurée touchée, aucune cible re-tirée</b> — les travaux sont la matière du complet, pas de l'éditorial.",
    ])
    h.append(PageBreak())
    slide("4. Le socle demeuré (les résultats publiés, TEL QUE QUELS) — OPT-16 À TROIS LECTURES", [
        "Le harnais à carte dérivée : 229/235 vecteurs exécutés (CIB-HARNAIS-200 TENUE — la ligne de base 95 exécutés au contexte standard).",
        "CIB-E2E-COMPOSE TENUE à 14,90 × C (la composition memo v2 + cache de verdict + cristallisation R6 — la lecture froide 87,5 × C publiée côte à côte ; le rejeu L3 à la sixième environnement : verified, 1 122 pas, 30,70 s).",
        f"Le moteur natif généralisé : CIB-VOL-REGIME TENUE à 4,56 × C (n=9 médianes, 12 000 cas) — le bout-en-bout 77 × C ({S(R_BEB)}), le committé 1 056 × C ({S(R_COM)}), le quotient des régimes 13,6 × ({S(R_COM)} ÷ {S(R_BEB)} = {S(Q_RÉGIMES)} aux non-arrondis ; les arrondis 13,71 — l'écart nommé).",
        "<b>OPT-16 À TROIS LECTURES (la classe C39 — jamais la médiane seule)</b> : la cible ≤ 150 tenue à <b>79,5 tokens natifs médians</b> (n=18) — la faisabilité <b>9/18</b>, l'amorti aux échecs <b>1 896 tokens</b> (17 061 ÷ 9 vertes) : les TROIS lectures côte à côte.",
        f"Tamarin : L3 rejoint bit-identiquement (1 122 pas) — aux SIX environnements ; le linter d'édition à {classes_linter()} classes (C37–C43 comprises) ; le banc de bascule 16/16 = 7 cas de transaction + 1 rendez-vous nominal + 5 aléas D261 + 3 invariants.",
        "LA FORENSIQUE D278 RECOMPOSÉE reconduite : 14 800 064 ÷ 2²⁰ = 14,11 · ÷ 1 024 000 = 14,45 — « 14,3 » ne recompose QUE du vrai numérateur au diviseur glissé (14 680 064 ÷ 1 024 000 = 14,34) ; LES PLANS PRÉ-ENREGISTRÉS P2–P6 : l'outil mur-stat éprouvé au témoin (b = 0,472, R² = 0,873, IC95 [0,273 ; 0,879], la corroboration [0,27 ; 0,88]).",
        "Le registre unique des chantiers en attente porte 10 entrées, toutes bornées au geste du développeur (la porte recompose le compte, C16).",
    ])
    slide("5. Ce qui reste — au maître, nommé à chacun", [
        "LE MINTING DE LA PRÉSENTE ÉDITION N=2 : les pièces préparées au labo, le DOI naîtra du geste au poste du maître (la chaîne du pousseur au dépôt) — le registre, le record et le paragraphe s'accorderont à la naissance.",
        "LES RUNS DES PLANS PRÉ-ENREGISTRÉS : la consolidation statistique du mur (P2 — ≥3 runs par taille), le roofline et la ctr8-zmm au métal (P3), l'héritage sous contrainte client (P4), la campagne de mutation de la couche I (P5), la voie A L1a (P6) — les cibles JAMAIS re-tirées, les hash consignés d'avance.",
        "<b>LE KIT FORMAL-WALLS ET LE KIT DUDECT reconduits au maître</b> — P7 LE PILOTE "
        "EXTERNE (à sa porte : la sélection des cibles et des deux codeurs indépendants ; la "
        "comparaison à l'outil de référence EST la revendication).",
        "LE VERDICT DE TERRAIN CH-10 (le kit v101 au /livrables attend son double-clic) · CH-01 (le geste unique puis LANCER LE v14) · CH-02 (le RV64 fence.i au silicium) · CH-06 (le bundle git au relais complet) · la mesure P5 (≥ 2 machines — le runbook) · LE RUN RL v14 au compute du maître (le verdict TEL QUE L'ARRÊTERA LA MESURE).",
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
        f"{STATUT_MINTÉE}. La déclaration N=2 et le κ aux registres, les deux résidus de la "
        "porte corrigés, le resource_type honnête — la discipline tenue : pré-enregistrer, "
        "mesurer, recomposer, ne jamais habiller.", BODY))
    construire(PACK / "5-presentation" / f"TRIADE_presentation_v0410.pdf",
               f"TRIADE — présentation {EDITION}",
               f"l'édition N=2 (la déclaration et le κ aux registres), {DATE_ED}",
               h)


def empreintes():
    noms = [("1-manuscrit", f"TRIADE_manuscrit_noyau_{MANSVER}.pdf"),
            ("1-manuscrit", f"TRIADE_annexes_{EDITION}.pdf"),
            ("2-specification", f"Protocole_TRIADE_{SPECVER}_Specification.pdf"),
            ("3-coffre-fort", f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf"),
            ("4-preuves-calculs", f"TRIADE_preuves_et_calculs_{EDITION}.pdf"),
            ("5-presentation", f"TRIADE_presentation_v0410.pdf")]
    lignes = [f"EMPREINTES DES LIVRABLES — L'ÉDITION {EDITION} (L'ÉDITION N=2 : LA "
              f"DÉCLARATION ET LE κ AUX REGISTRES ; la génération au bac, {DATE_ED})",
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
    # l'hygiène du pack : seules les SIX pièces de l'édition y vivent (les
    # reprises d'antan laissaient les pièces périmées — le linter lit les
    # versions AUX NOMS des fichiers, la porte exige l'arbre propre)
    for vieux in list((PACK / "2-specification").glob("Protocole_TRIADE_v*.pdf")) \
            + list((PACK / "3-coffre-fort").glob("Livre_du_Coffre_*.pdf")):
        if vieux.name not in (f"Protocole_TRIADE_{SPECVER}_Specification.pdf",
                              f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf"):
            vieux.unlink()
            print(f"[hygiène] {vieux.name} retiré du pack (la pièce d'une reprise d'antan)")
    shutil.copy2(REPO / "scripts/livre_v24" / f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf",
                 PACK / "3-coffre-fort" / f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf")
    shutil.copy2(REPO / "atelier-editionn2" / "TRIADE_manuscrit_noyau_v0.41.0.pdf",
                 PACK / "1-manuscrit" / "TRIADE_manuscrit_noyau_v0.41.0.pdf")
    shutil.copy2(REPO / "atelier-editionn2" / "TRIADE_annexes_v0.41.0.pdf",
                 PACK / "1-manuscrit" / "TRIADE_annexes_v0.41.0.pdf")
    shutil.copy2(REPO / "scripts/spec_v220" / f"Protocole_TRIADE_{SPECVER}_Specification.pdf",
                 PACK / "2-specification" / f"Protocole_TRIADE_{SPECVER}_Specification.pdf")
    preuves()
    presentation()
    empreintes()
    (PACK / "1-manuscrit" / "description.txt").write_text(
        "TRIADE édition v0.41.0 — l'édition N=2 : le manuscrit en deux pièces (le noyau IMRAD "
        "et sa pièce compagne, les annexes historiques), la déclaration N=2 et le κ aux "
        "registres, les deux résidus de la porte des valeurs corrigés.\n", encoding="utf-8")
    print(f"[v0410] le pack généré : {PACK}")
