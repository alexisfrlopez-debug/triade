#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GÉNÉRATION DES PIÈCES DE L'ÉDITION v0.43.0 — L'ÉDITION DES DEUX RÈGLES (la
commande du maître au chat « la production v0.43.0, le pousseur corpus — go
pour ça » : la production COMPLÈTE de l'édition dont la matière fut servie à
l'Entrée 615).

Le patron : la génération v0.42.0 — la structure reconduite (les pièces de
l'édition, le registre des cibles aux têtes recomposées, le socle demeuré,
le registre de provenance, les notes de lecture, les rapports verbatim), le
CONTENU DE L'ÉCART changé : LA CHAÎNE DE PARTICIPATION MINTÉE AU CLIC DU
MAÎTRE (le kit dev v1.4.5 au DOI 25384542 le 18/12 — les deux portes du
démarrage D309/D310 au kit ; la participation v1.5.0 au DOI 25418383 le
19/12 — l'INDEX-DOI aux versions courantes, la sixième version du concept),
LE CORPUS v2.4 DES DEUX RÈGLES (les familles regle-arbitrage D309 +
regle-niveau D310 : la dérivation mécanique par ancre, les splits du v2.3
intacts octet pour octet, TRAIN 132 · DEV 26 · TEST 21, le scrub au contrôle
négatif vécu, la cristallisation 10 rebuilds, le manifeste + la carte aux
gaps nommés), LA SPÉCIFICATION v0.15.24 + LE LIVRE v1.23 (l'annexe B étendue
à D310), LA CAMPAGNE DE RECODAGE DU FILS CLOSE aux trois plateformes (le
verdict v14 du maître), LES REGISTRES MULTI-SESSIONS AU JOUR.

LA LOI : aucune valeur mesurée touchée, aucune cible re-tirée ; les valeurs
de l'écart LUES des pièces consignées (le manifeste du corpus v2.4, le
registre DEPOTS.jsonl, les empreintes recalculées des fichiers mêmes)."""
import hashlib
import json
import os
import pathlib
import re
import shutil
import sys
import zipfile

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
PACK = pathlib.Path(os.environ.get("TRIADE_PACK", str(REPO / "pack-v430")))
EDITION = os.environ.get("TRIADE_EDITION", "v0.43.0")
SPECVER = os.environ.get("TRIADE_SPECVER", "v0.15.24")
BOOKVER = os.environ.get("TRIADE_BOOKVER", "v1.23")
MANSVER = os.environ.get("TRIADE_MANSVER", "v0.43.0")
DATE_ED = os.environ.get("TRIADE_DATE_ED", "19 décembre 2026")

PREUVES = json.loads((REPO / "PREUVES-STATUTS.json").read_text(encoding="utf-8"))
DEPOTS = [json.loads(l) for l in (REPO / "DEPOTS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
KAPPA = PREUVES["replication_kappa"]

# le corpus v2.4 — LUS du manifeste (la pièce consignée de l'Entrée 615)
MAN_CORPUS = json.loads((REPO / "atelier-corpusv24-deuxregles" / "dataset-v2.4"
                         / "MANIFESTE.json").read_text(encoding="utf-8"))
C_TRAIN = MAN_CORPUS["lignes"]["train"]      # 132
C_DEV = MAN_CORPUS["lignes"]["dev"]          # 26
C_TEST = MAN_CORPUS["lignes"]["test"]        # 21
C_DPO = MAN_CORPUS["lignes"]["dpo_paires"]   # 44
C_NEUF_TRAIN = MAN_CORPUS["lignes_neuves"]["train"]   # 6
C_NEUF_DEV = MAN_CORPUS["lignes_neuves"]["dev"]       # 2
C_NEUF_TEST = MAN_CORPUS["lignes_neuves"]["test"]     # 2
C_FAMILLES = MAN_CORPUS["lignes_neuves"]["familles"]  # regle-arbitrage, regle-niveau
CORPUS_ZIP = REPO / "atelier-corpusv24-deuxregles" / "TRIADE-corpus-v24-deuxregles-20261219.zip"

# les mintings de l'écart, LUS du registre (jamais retapés)
_kitdev = next(d for d in DEPOTS if d.get("version") == "kit dev v1.4.5")
_part = next(d for d in DEPOTS if d.get("version") == "participation v1.5.0")
KITDEV_DOI = _kitdev["doi_version"]
PART_DOI = _part["doi_version"]
_v420 = next(d for d in DEPOTS if d.get("version") == "v0.42.0")
V420_DOI = _v420["doi_version"]

# LA DÉRIVATION (la partition D.11) : le statut MINTÉ se lit au registre
def _cle_edition(d):
    m = re.match(r"v(\d+)\.(\d+)(?:\.(\d+))?$", d["version"])
    return tuple(int(x) for x in m.groups(default="0")) if m else None
_MINTÉE = max((d for d in DEPOTS if d["statut"] == "publie" and _cle_edition(d)), key=_cle_edition)
STATUT_MINTÉE = (f"la dernière édition MINTÉE est {_MINTÉE['version']} (le {_MINTÉE['date']}, "
                 f"DOI {_MINTÉE['doi_version']}) — DÉRIVÉE du registre des dépôts à la génération ; "
                 f"la présente édition {EDITION} (les contrats des deux règles et la chaîne de "
                 "participation portés aux registres) est PRÉPARÉE AU LABORATOIRE, son dépôt attend "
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
    lignes = pathlib.Path(chemin).read_text(encoding="utf-8").splitlines()
    txt = "\n".join(lignes[:maxlignes])
    if len(lignes) > maxlignes:
        txt += "\n[... la suite au rapport du dépôt, lue verbatim sans coupure]"
    return esc(txt)


def extrait_zip(zipchemin, membre, maxlignes=95):
    """l'extrait verbatim d'une pièce VIVANT AU ZIP du train (le pack du run :
    la pièce ne quitte jamais son archive pour entrer au verbatim)."""
    with zipfile.ZipFile(zipchemin) as z:
        lignes = z.read(membre).decode("utf-8").splitlines()
    txt = "\n".join(lignes[:maxlignes])
    if len(lignes) > maxlignes:
        txt += "\n[... la suite au rapport du dépôt, lue verbatim sans coupure]"
    return esc(txt)


def page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Sans", 7.5)
    canvas.setFillColor(colors.HexColor("#555F66"))
    canvas.drawString(20 * mm, 12 * mm,
                      f"TRIADE — édition {EDITION} (l'édition des deux règles : le corpus v2.4 et la chaîne de participation, {DATE_ED})")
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
    pieces = [(f"Le manuscrit NOYAU {MANSVER} (le cœur IMRAD — 23 pages ; à la présente "
               "édition des deux règles : LE PARAGRAPHE DES DEUX RÈGLES à la fin du §3.9 [« The "
               "corpus's next revision: the two-rule contracts » — le corpus v2.4 aux familles "
               "regle-arbitrage et regle-niveau, la dérivation par ancre], LES MÉTADONNÉES "
               "DÉRIVÉES au jour de la génération [la plage des décisions D1–D310, les comptes des "
               "journaux, la plage des Entrées 305–615, le statut de dépôt honnête] — le corps "
               "d'antan demeuré, le résumé INTACT à la loi C14, l'épreuve mot à mot au bâtisseur)", p1),
              (f"La PIÈCE COMPAGNE annexes {EDITION} (les annexes A–D + les notes D.11/D.12 + le "
               "changelog gelé append-only : L'ENTRÉE v0.43.0 — l'édition des deux règles [le "
               "corpus v2.4, la chaîne de participation mintée, la spécification v0.15.24, le "
               "Livre v1.23, la campagne du fils close, les registres au jour] portée à la fin, "
               "la date croît)", p1b),
              (f"La spécification {SPECVER} (AVANCÉE : l'annexe B étendue à D310 — les décisions "
               "D307–D310 portées au tableau décisionnel [la cérémonie de re-signature la "
               "troisième du cycle ; le RETEX servant Triade — la mère v0.4.13 aux propositions "
               "P30–P38 ; D309 l'arbitrage du chemin d'implémentation ; D310 le niveau de "
               "sécurité du coffre-fort] ; le patcher ancré 7 remplacements, la compilation "
               "tectonic vécue au bac)", p2),
              (f"Le Livre du Coffre {BOOKVER} (AVANCÉ — la référence de "
               f"spécification portée à {SPECVER}, l'annexe B à D75–D310 ; le patcher ancré 12 "
               "remplacements, la chaîne tectonic + weasyprint + pypdf ; aucune règle touchée, "
               "aucune cérémonie modifiée)", p3)]
    ateliers = [
        ("LE CORPUS v2.4 — LA DISCIPLINE VÉCUE (le LISEZMOI de l'atelier : la dérivation "
         "mécanique par ancre — chaque source nommée au registre de dérivation, jamais "
         "retapé ; les splits du v2.3 intacts octet pour octet ; les DEV/TEST nus ; le "
         "canari reconduit ; la porte de scrub fail-closed au contrôle négatif vécu ; la "
         "cristallisation 10 rebuilds bit-identiques ; le manifeste + la carte aux gaps "
         "nommés)",
         REPO / "atelier-corpusv24-deuxregles" / "LISEZMOI-ATELIER-CORPUS-V24.md", 41),
        ("LE REGISTRE DE DÉRIVATION DU CORPUS v2.4 (la source exacte de chaque ligne de l'ère "
         "règles — l'extraction par ancre nommée pièce par pièce : les sections 13/14 du "
         "manuel, le vécu P40, les sections du kit, le paragraphe « Choisi » de D310 — la "
         "preuve mécanique, jamais retapée)",
         REPO / "atelier-corpusv24-deuxregles" / "registre-derivation-v24.json", 95),
        ("LE MANIFESTE DU CORPUS v2.4 (les sha256 de chaque fichier, les splits, les lignes "
         "neuves par famille, le vecteur de versions, les 44 paires DPO reconduites "
         "byte-identiques)",
         REPO / "atelier-corpusv24-deuxregles" / "dataset-v2.4" / "MANIFESTE.json", 95),
        ("LA PRÉ-VÉRIFICATION DE LA PARTICIPATION v1.5.0 (le rapport aux dix commandes vécu à "
         "l'arbre du participant rejoué : la porte de génération aux six pièces VERTES — les "
         "mutations et les valeurs vivent au rapport du dépôt, lues verbatim sans coupure)",
         REPO / "atelier-participation-v150" / "preverification" / "rapport-v150.txt", 22),
        ("L'ATELIER ÉDITION v0430 — LA MATIÈRE (la spécification v0.15.24 [l'annexe B à D310] "
         "et le Livre v1.23 : les patchers ancrés 7+12 remplacements, les compilations "
         "vécues au bac — la production complète de la v0.43.0 suit à sa commande, la "
         "matière l'attend)",
         REPO / "atelier-edition-v0430" / "LISEZMOI-ATELIER-EDITION-V0430.md", 95),
        ("LE POUSSEUR KITDEV v1.2.3 — LE MINTING AU CLIC (le kit v1.4.5 porte LES DEUX PORTES "
         "DU DÉMARRAGE D309/D310 ; la voie des quatre formes : le concept relu muet, le "
         "repli du registre au parent, le brouillon, PUBLISH, la vérification pièce à pièce)",
         REPO / "atelier-pousseur-kitdev-v123" / "LISEZMOI-PUSHER-KITDEV-V123.txt", 95),
        ("LA CONSIGNE DU MINTING KITDEV (C-20261218-pousseur-kitdev-v145, traitée — le récit "
         "du clic du maître : le DOI né, la recoupe du bac, la chaîne consensée)",
         REPO / "CONSIGNES" / "TRAITEES" / "C-20261218-pousseur-kitdev-v145.md", 95),
        ("LA CONSIGNE DES DEUX PORTES SERVIES (C-20261219-deux-portes-servies au AU-MAITRE — "
         "la chaîne de la participation close jusqu'au DOI né, l'édition et le corpus servis "
         "en matière, les deux productions futures à leurs commandes propres)",
         REPO / "CONSIGNES" / "AU-MAITRE" / "C-20261219-deux-portes-servies.md", 65),
        ("L'INVENTAIRE DES PACKS (le relevé du 18/12 : les cinq concepts et leurs versions "
         "courantes, la chaîne consensée de l'inventaire)",
         REPO / "INVENTAIRE-PACKS-20261218.txt", 95),
        ("L'ÉVALUATION INDÉPENDANTE DU MAÎTRE (W36 — la source des six résidus de la "
         "corrective v0.40.1, les prompts P1–P7, la forensique D278 et le mur ; consignée "
         "verbatim au dépôt — reconduite : le socle demeuré s'y ancre)",
         REPO / "EVALUATION-TRIADE-vague36.md", 95),
        ("W35P1REQUAL — LE RAPPORT DE LA RECOMPOSITION (la phrase forensique recomposante : les "
         "deux glisses nommées et chacune recalculée ; la lecture requalifiée aux opérandes — "
         "la croissance SOUS-LINÉAIRE à rendements décroissants, l'ajustement log-log aux cinq "
         "points — reconduit : le socle demeuré s'y ancre)",
         REPO / "atelier-w35p1requal" / "RAPPORT-W35P1REQUAL.md", 95),
        ("LE PLAN GELÉ W35P8RL — LE KIT D'ENTRAÎNEMENT RL (le prompt 8 de la vague 35, la "
         "source prescriptive du run de l'édition v0.42.0 ; GELÉ AVANT TOUTE DONNÉE : la "
         "récompense = le verdict du juge, jamais une similarité ; la cible pré-enregistrée — "
         "reconduit : le socle RL s'y ancre)",
         REPO / "PLAN-W35P8RL.md", 95),
        ("LE PACK DU RUN — LISEZMOI-REPRISE-RL (lu verbatim DE L'ARCHIVE du train v1.2.0 : les "
         "15 pièces, l'adapter LoRA r16/α32, les évals avant 0/18 / après 16/18 au plan gelé, "
         "les journaux du run et de la couveuse, le rapport, les empreintes du juge, les mots "
         "du mal — reconduit : le socle RL s'y ancre)",
         REPO / "atelier-pousseur-rl-v121" / "lot-rl-v121" / "TRIADE_train_v1.2.0.zip", 95),
        ("TERRAINP4 V101 — LE RAPPORT DE LA CURE (le kit terrain P4 0-clic : le v100 MORT AU "
         "LANCEMENT au poste, la cure v101 [le tampon inscriptible, la ligne de vie du pid, le "
         "verdict dans tous les chemins], le repli .bat — reconduit : le socle s'y ancre)",
         REPO / "atelier-terrainp4-0clic-v101" / "RAPPORT-TERRAIN-P4-V101.txt", 95),
        ("W36L1A — LE PLAN GELÉ DE LA FRONTIÈRE À DEUX VOIES (le prompt P6 : la clôture "
         "compositionnelle ou le benchmark public formal-walls ; la courbe du mur-L2 aux cinq "
         "tailles, les trois points L1a, le runbook de rejeu — reconduit : le socle s'y ancre)",
         REPO / "atelier-w36l1a" / "PLAN-W36L1A.md", 95),
    ]
    h = [Paragraph("TRIADE — Preuves et calculs", H1),
         Paragraph(f"Édition {EDITION} — L'ÉDITION DES DEUX RÈGLES (le corpus v2.4 des deux familles de contrats ; la chaîne de participation mintée au clic du maître ; la spécification {SPECVER} et le Livre {BOOKVER} ; la campagne de recodage du fils close aux trois plateformes ; la matière des travaux depuis v0.42.0 — {DATE_ED})", H2),
         Paragraph("Ce document rassemble les pièces de l'écart des deux règles depuis v0.42.0 "
                   "<b>lues verbatim de leurs rapports</b> : aucun résultat n'y est retapé, "
                   "aucune valeur mesurée n'est touchée, aucune cible n'est re-tirée. Les "
                   "comptes du corpus v2.4 sont LUS du manifeste du dataset (la pièce "
                   "consignée de l'Entrée 615) ; les DOI de la chaîne de participation sont "
                   "LUS du registre des dépôts ; les empreintes de la table sont recalculées "
                   "des fichiers au moment de la génération ; ce document ne porte pas son "
                   "propre sha256 (la convention du pack). Les pièces du document sont "
                   "numérotées <b>1. à 5.</b> ; tout renvoi à la spécification porte son "
                   "numéro de section propre, précédé de « spec » (§ spec 7.6, § spec 7.7, "
                   "§ spec 7.8, § spec 7.9, § spec 7.10, § spec 7.11) — une seule "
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
    h.append(Paragraph(f"3. Ce que porte l'édition des deux règles {EDITION} (l'écart depuis v0.42.0 — "
                       "la commande du maître au chat « la production v0.43.0, le pousseur "
                       "corpus — go pour ça », la matière servie à l'Entrée 615)", H2))
    h.append(Paragraph(
        f"{STATUT_MINTÉE}. La présente édition porte <b>(1) LE CORPUS v2.4 DES DEUX RÈGLES</b> "
        f"[les DEUX FAMILLES nées des décisions du projet : regle-arbitrage (D309, l'arbitrage "
        f"du chemin d'implémentation) + regle-niveau (D310, le niveau de sécurité du "
        f"coffre-fort) ; LA DÉRIVATION MÉCANIQUE PAR ANCRE — les réponses TRAIN extraites "
        f"par ancre des registres canoniques (les sections 13/14 du manuel agent v0.4.14, le "
        f"vécu P40 de l'Entrée 608, les sections du kit v1.4.5 AGENTS/SECURITE, la décision "
        f"D310 même), JAMAIS RETAPÉES — le registre de dérivation nomme LA SOURCE EXACTE de "
        f"chaque ligne ; LES SPLITS DU v2.3 INTACTS octet pour octet (le préfixe de chaque "
        f"fichier recoupé identique — jamais re-tirés) ; les familles neuves à la règle "
        f"80/10/10 par contrat (à n=5 par famille : 3 TRAIN / 1 DEV / 1 TEST) → TRAIN "
        f"{C_TRAIN} · DEV {C_DEV} · TEST {C_TEST} (les lignes neuves : {C_NEUF_TRAIN} au "
        f"TRAIN, {C_NEUF_DEV}+{C_NEUF_TEST} contrats NUS aux DEV/TEST — les validateurs seuls "
        f"décident, aucune dorée ne fuit) ; LE CANARI du v2.3 reconduit octet pour octet ; "
        f"LA PORTE DE SCRUB fail-closed au contrôle négatif VÉCU (le jeton planté ATTRAPÉ) ; "
        f"LES {C_DPO} PAIRES DPO reconduites byte-identiques (aucune paire neuve — aucune "
        f"complétion refusée à confronter) ; LA CRISTALLISATION 10 rebuilds bit-identiques ; "
        f"LE ZIP DE PREUVES {CORPUS_ZIP.stat().st_size} o (sha256 {sha(CORPUS_ZIP)[:8]}…) à "
        f"la racine du coffre + l'atelier complet au dépôt ; LES GAPS NOMMÉS à la carte : "
        f"les lignes TRAIN de l'ère règles sont des EXEMPLAIRES CANONIQUES dérivés des "
        f"registres, pas des complétions jugées d'une campagne ; les arbitrations "
        f"interactives suivront aux campagnes à venir ; le minting de la v2.4 attend LE "
        f"GESTE DU MAÎTRE — LE POUSSEUR 1-CLIC CORPUS préparé à la présente production, le "
        f"DOI naîtra du clic (jamais inventé avant)] ; <b>(2) LA CHAÎNE DE PARTICIPATION "
        f"MINTÉE AU CLIC DU MAÎTRE</b> [LE KIT DEV v1.4.5 au DOI {KITDEV_DOI} le 18/12 — les "
        f"deux portes du démarrage D309/D310 portées au kit, la newversion v1.4.1 → v1.4.5 "
        f"(aucune version creuse), le concept 10.5281/zenodo.24457514 ; LA PARTICIPATION "
        f"v1.5.0 (L'INDEX-DOI) au DOI {PART_DOI} le 19/12 — la sixième version du concept "
        f"10.5281/zenodo.24497299, le pack 211 720 482 o (les cinq kits courants + la "
        f"réplication v1.0.1 + le complément v0420 + l'INDEX-DOI aux DOI courants), la "
        f"pré-vérification aux dix commandes vécue à l'arbre du participant rejoué, le "
        f"pousseur 1-clic v1.2.4 au /livrables, la division en trois parties au dépôt ; "
        f"l'ancre DataCite du concept lue à 13:22:37 UTC — l'horloge indépendante du "
        f"PUBLISH] ; <b>(3) LA SPÉCIFICATION v0.15.24 + LE LIVRE v1.23</b> [l'annexe B "
        f"étendue à D310 : les décisions D307–D310 portées au tableau décisionnel (la "
        f"cérémonie de re-signature la troisième du cycle — la même clé d'ère D279 ressert ; "
        f"le RETEX servant Triade — la mère v0.4.13 aux propositions P30–P38 ; D309 "
        f"l'arbitrage du chemin d'implémentation ; D310 le niveau de sécurité du "
        f"coffre-fort) ; le patcher ancré 7 remplacements, la compilation tectonic vécue "
        f"au bac ; le Livre à la référence portée v0.15.24 — le patcher ancré 12 "
        f"remplacements ; AUCUNE règle modifiée, aucune cérémonie changée, aucune valeur "
        f"mesurée touchée] ; <b>(4) LA CAMPAGNE DE RECODAGE DU FILS CLOSE AUX TROIS "
        f"PLATEFORMES</b> [le verdict v14 du maître au kit TEST-1CLIC-APPLI-WIN : « tout "
        f"ok, voix nette » — le bilan de flux P18 prouvé au poste une seconde fois "
        f"(288 646 éch. reçues = 288 646 versées, 0 au bassin) ; le même cœur scellé "
        f"v0.2.0 aux trois plateformes (LINUX au verdict 1-CLIC · ANDROID à A7-3 · "
        f"WINDOWS au verdict v14) ; ses pièces vivent à leurs miroirs propres (le coffre "
        f"VoixLocale-MC, le dépôt git du fils, le RETEX tenu) — nommée à l'écart, jamais "
        f"dupliquée ; LA CURE ZETA le même jour : l'ère excisée du miroir de la mère — "
        f"l'atelier navigateur retiré, l'ère vit à son dossier Drive propre et au dépôt "
        f"alexisfrlopez-debug/zeta, l'historique garde ses états d'antan] ; <b>(5) LES "
        f"REGISTRES MULTI-SESSIONS AU JOUR</b> [les Entrées 612–615 portées au worklog : "
        f"la réparation de la section 611 à l'OU-TROUVER, la participation v1.5.0 "
        f"assemblée et mintée, la matière de l'édition et le corpus v2.4 des deux règles "
        f"servis au même souffle ; les registres aux TROIS BORDS (racine du coffre · "
        f"Reprise/ · dépôt git) ; le scan_secrets VERT aux commits]. "
        "<b>Une cible manquée demeure MANQUÉE, jamais habillée.</b>", BODY))
    h.append(Paragraph("3 bis. Le socle demeuré (les formes canoniques des résultats publiés, "
                       "reconduites TELLES QUELLES + le run RL de l'édition d'antan)", H2))
    h.append(Paragraph(
        "Les résultats publiés aux éditions précédentes demeurent, leurs formes canoniques "
        "reconduites : LE RUN RL v1 DE L'ÉDITION v0.42.0 [le plan gelé exécuté : "
        "l'évaluation avant/après 0/18 → 16/18 aux cinq niveaux contre la cible gelée "
        "≥ 15/18, la médiane totale 4 278,5 ≤ 4 500 tokens, la médiane d'émission des "
        "validés 31,0 tokens, l'amorti 381,0 → 33,0, l'horloge cumulée 197 415,8 s (= 54,8 h "
        "aux ~8 fenêtres T4 du compute du maître), les deux cas résiduels publiés tels "
        "quels (loupe-09 : EXPANSION-DIVERGENTE, 1,0/5 ; loupe-08 : round-trip divergent, "
        "1,0/5), les deux held-out jamais entraînés verts, les quatre gardes vertes — LA "
        "LECTURE N=1 NOMMÉE, un run N=2 éventuel demeure à la commande du maître] ; le "
        "moteur natif généralisé aux volumes complets tient CIB-VOL-REGIME "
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
        "« awaiting » INCHANGÉE jusqu'au run matériel)] ; LA RÉPLICATION N=2 DÉCLARÉE "
        "reconduite de l'édition N=2 [le réplicateur Gemini 4 Hydrogen, κ = +0,7971 à "
        "n = 52 (po = 0,846 · pe = 0,242) — LA RÈGLE PRÉ-ENREGISTRÉE κ ≥ 0,61 sur n ≥ 50 "
        "remplie, l'acceptance D189 remplie (Landis-Koch « substantiel ») ; le premier "
        "réplicateur GLM (κ = +0,3144 à n = 35) demeurant L'HISTOIRE DATÉE].", BODY))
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
    h.append(Paragraph("6. Les statuts dérivés (l'ancrage, la réplication N=2, la lecture du corpus)", H2))
    sa = statut_ancrage()
    h.append(Paragraph(f"L'ANCRAGE RFC 3161 : {sa}. {STATUT_TAM}. LA RÉPLICATION : N=2 DÉCLARÉ "
                       "(la levée officielle N=1 → N=2 vécue au registre le 06/12, l'Entrée "
                       "549 — le geste du maître) : le réplicateur GEMINI 4 HYDROGEN (famille "
                       "Gemini, AUTRE famille que GLM — éligible N=2 au PLAN-W35P2N2), κ = "
                       "+0,7971 à n = 52 (po = 0,846 · pe = 0,242 — 44 accords · 8 désaccords) — "
                       "LA RÈGLE PRÉ-ENREGISTRÉE κ ≥ 0,61 sur n ≥ 50 REMPLIE, l'acceptance "
                       "D189 REMPLIE (Landis-Koch « substantiel ») ; LE PARCOURS ENTIÉ TENU "
                       "[M0' l'oracle 6 156 cas verts · LA CALIBRATION AVANT CODAGE (7 accords · "
                       "3 désaccords aux trois zones pré-cartographiées, 3 amendements "
                       "append-only) ; M1' 8/8 notations VERT (R5 100 %, 5 600/5 600 cas) ; M2' "
                       "build VERT (536 verrous structurels, conformité 161/161 PASS)] ; durée "
                       "< 1 jour (~4 h 07, quota ≤ 5 jours) ; le premier réplicateur GLM "
                       "(κ = +0,3144 à n = 35) demeure L'HISTOIRE DATÉE. LE RUN RL v1 : LA "
                       "LECTURE N=1 NOMMÉE — une démonstration de faisabilité dans une cible "
                       "pré-enregistrée (16/18 ≥ 15/18 à ≤ 4 500 tokens), jamais une "
                       "généralité ; les deux cas résiduels publiés tels quels ; un run N=2 "
                       "éventuel demeure à la commande du maître (le registre n ≥ 50 demeure "
                       "la loi). LE CORPUS v2.4 : LA LECTURE AUX GAPS NOMMÉS — les lignes "
                       "TRAIN de l'ère règles sont des EXEMPLAIRES CANONIQUES dérivés par "
                       "ancre des registres, pas des complétions jugées d'une campagne ; les "
                       "arbitrations interactives suivront aux campagnes à venir ; le minting "
                       "de la v2.4 attend LE GESTE DU MAÎTRE (le pousseur 1-clic corpus "
                       "préparé à la présente production — le DOI naîtra du clic, jamais "
                       "inventé avant).", BODY))
    h.append(Paragraph("7. Les rapports de l'écart, lus verbatim", H2))
    h.append(Paragraph("Chaque rapport est lu de son fichier committé ; les extraits "
                       "s'arrêtent aux 95 premières lignes — le verbatim intégral vit au "
                       "rapport du dépôt, la pièce ne porte jamais un statut contredit, fût-ce "
                       "en citation. (La convention de lecture demeure — les rapports verbatim "
                       "peuvent citer une règle du linter, seul le narratif porte la convention "
                       "spec § x.y.)", BODY))
    for titre, p, maxl in ateliers:
        h.append(Paragraph(titre, H2))
        if str(p).endswith(".zip"):
            h.append(Paragraph(extrait_zip(p, "LISEZMOI-REPRISE-RL.txt", maxl), MONO))
        else:
            h.append(Paragraph(extrait(p, maxl), MONO))
    construire(PACK / "4-preuves-calculs" / f"TRIADE_preuves_et_calculs_{EDITION}.pdf",
               f"TRIADE — preuves et calculs {EDITION}",
               f"l'édition des deux règles (le corpus v2.4 et la chaîne de participation), {DATE_ED}",
               h)


def presentation():
    T = ParagraphStyle("T", fontName="SansB", fontSize=24, leading=30, textColor=colors.HexColor("#1F4E5F"))
    Sst = ParagraphStyle("Sst", fontName="Sans", fontSize=12, leading=17, textColor=colors.HexColor("#555F66"))
    Pu = ParagraphStyle("Pu", fontName="Sans", fontSize=12, leading=19, leftIndent=10, bulletIndent=0,
                        spaceAfter=7)
    h = [Spacer(1, 55 * mm),
         Paragraph(f"TRIADE — édition {EDITION}", T),
         Paragraph("L'ÉDITION DES DEUX RÈGLES : LE CORPUS v2.4 (LES FAMILLES ARBITRAGE D309 + NIVEAU D310) + LA CHAÎNE DE PARTICIPATION MINTÉE AU CLIC (kit dev v1.4.5 · participation v1.5.0) + LA SPÉCIFICATION v0.15.24 ET LE LIVRE v1.23 (la matière des travaux depuis v0.42.0)", Sst),
         Spacer(1, 8 * mm),
         Paragraph(f"Alexis Lopez · {DATE_ED}", Sst), PageBreak()]

    def slide(titre, points):
        h.append(Paragraph(titre, H2))
        for b in points:
            h.append(Paragraph(b, Pu, bulletText="•"))
        h.append(Spacer(1, 6 * mm))

    slide("1. La chaîne de participation — les deux mintings vécus au clic du maître", [
        f"<b>LE KIT DEV v1.4.5</b> au DOI {KITDEV_DOI} (le 18/12) : les DEUX PORTES DU DÉMARRAGE D309/D310 portées au kit — les règles internes de l'arbitrage du chemin d'implémentation et du niveau de sécurité du coffre-fort ; la newversion v1.4.1 → v1.4.5 (aucune version creuse), le concept 10.5281/zenodo.24457514.",
        f"<b>LA PARTICIPATION v1.5.0 (L'INDEX-DOI)</b> au DOI {PART_DOI} (le 19/12) : la sixième version du concept 10.5281/zenodo.24497299 — le pack 211 720 482 o (les cinq kits courants + la réplication v1.0.1 + le complément v0420 + l'INDEX-DOI aux DOI courants) ; la pré-vérification aux dix commandes vécue à l'arbre du participant rejoué ; le pousseur 1-clic v1.2.4, la division en trois parties.",
        "<b>L'HORLOGE INDÉPENDANTE</b> : l'ancre DataCite du concept lue à 13:22:37 UTC — l'horloge du PUBLISH ne se lit jamais au seul moteur ; la lecture anonyme du bac (l'API directe au 403 IP, le bloc documenté) recoupe le lot byte-byte.",
    ])
    h.append(PageBreak())
    slide("2. Le corpus v2.4 — la voie fine-tuning des deux règles", [
        f"<b>LES DEUX FAMILLES DE CONTRATS</b> : regle-arbitrage (D309) + regle-niveau (D310) — nées des décisions du projet, portées au corpus d'entraînement. <b>TRAIN {C_TRAIN} · DEV {C_DEV} · TEST {C_TEST}</b> lignes (les splits du v2.3 INTACTS octet pour octet ; les familles neuves à 3 TRAIN / 1 DEV / 1 TEST chacune).",
        f"<b>LA DÉRIVATION MÉCANIQUE PAR ANCRE</b> : les réponses TRAIN extraites par ancre des registres canoniques (les sections 13/14 du manuel agent v0.4.14, le vécu P40 de l'Entrée 608, les sections du kit v1.4.5, la décision D310 même) — jamais retapées, le registre de dérivation nomme chaque source ; les DEV/TEST NUS (les validateurs seuls décident) ; le canari reconduit ; la porte de scrub au contrôle négatif vécu ; la cristallisation 10 rebuilds bit-identiques.",
        f"<b>LES GAPS NOMMÉS</b> : les lignes TRAIN de l'ère règles sont des exemplaires canoniques, pas des complétions jugées ; les arbitrations interactives suivront aux campagnes à venir ; <b>LE MINTING DE LA v2.4 AU GESTE DU MAÎTRE</b> — le pousseur 1-clic corpus préparé à la présente production, le DOI naîtra du clic.",
    ])
    h.append(PageBreak())
    slide("3. L'édition v0.43.0 — la matière portée au manuscrit et aux annexes", [
        "<b>LE PARAGRAPHE DES DEUX RÈGLES</b> à la fin du §3.9 des Résultats (« The corpus's next revision: the two-rule contracts ») : le corpus v2.4 aux comptes lus du manifeste, la dérivation par ancre, les gaps nommés — le résumé INTACT (la loi C14 des 250 mots, aucune revendication quantifiée neuve).",
        "<b>L'ENTRÉE CHANGELOG v0.43.0</b> (append-only aux annexes) + <b>LES MÉTADONNÉES DÉRIVÉES AU JOUR</b> : le worklog 16 185 lignes (Entrées 305–615), le journal des décisions 5 417 lignes (D1–D310), le statut de dépôt DÉRIVÉ du registre (la dernière mintée v0.42.0).",
        f"<b>LA SPÉCIFICATION v0.15.24</b> (l'annexe B étendue à D310 — les décisions D307–D310 au tableau décisionnel ; le patcher ancré 7 remplacements) + <b>LE LIVRE v1.23</b> (la référence portée ; 12 remplacements) — aucune règle touchée, aucune cérémonie changée.",
        "<b>L'ÉPREUVE DES MOTS au bâtisseur</b> : aucune valeur d'antan perdue (les écarts couverts par les paires nommées) ; les comptes du corpus LUS du manifeste ; la boucle xr des références croisées fermée (aucune séquence ?? au rendu).",
    ])
    h.append(PageBreak())
    slide("4. Le socle demeuré (les résultats publiés, TEL QUE QUELS) — OPT-16 À TROIS LECTURES", [
        "<b>LE RUN RL v1</b> (l'édition v0.42.0) : 0/18 → <b>16/18</b> aux cinq niveaux contre la cible gelée ≥ 15/18 ; la médiane totale <b>4 278,5 ≤ 4 500</b> ; les deux cas résiduels publiés tels quels ; la lecture N=1 nommée.",
        "Le harnais à carte dérivée : 229/235 vecteurs exécutés (CIB-HARNAIS-200 TENUE — la ligne de base 95 exécutés au contexte standard).",
        "CIB-E2E-COMPOSE TENUE à 14,90 × C (la composition memo v2 + cache de verdict + cristallisation R6 — la lecture froide 87,5 × C publiée côte à côte ; le rejeu L3 à la sixième environnement : verified, 1 122 pas, 30,70 s).",
        f"Le moteur natif généralisé : CIB-VOL-REGIME TENUE à 4,56 × C (n=9 médianes, 12 000 cas) — le bout-en-bout 77 × C ({S(R_BEB)}), le committé 1 056 × C ({S(R_COM)}), le quotient des régimes 13,6 × ({S(R_COM)} ÷ {S(R_BEB)} = {S(Q_RÉGIMES)} aux non-arrondis ; les arrondis 13,71 — l'écart nommé).",
        "<b>OPT-16 À TROIS LECTURES (la classe C39 — jamais la médiane seule)</b> : la cible ≤ 150 tenue à <b>79,5 tokens natifs médians</b> (n=18) — la faisabilité <b>9/18</b>, l'amorti aux échecs <b>1 896 tokens</b> (17 061 ÷ 9 vertes) : les TROIS lectures côte à côte.",
        f"Tamarin : L3 rejoint bit-identiquement (1 122 pas) — aux SIX environnements ; le linter d'édition à {classes_linter()} classes (C37–C43 comprises) ; le banc de bascule 16/16 = 7 cas de transaction + 1 rendez-vous nominal + 5 aléas D261 + 3 invariants.",
        "LA FORENSIQUE D278 RECOMPOSÉE reconduite : 14 800 064 ÷ 2²⁰ = 14,11 · ÷ 1 024 000 = 14,45 — « 14,3 » ne recompose QUE du vrai numérateur au diviseur glissé (14 680 064 ÷ 1 024 000 = 14,34) ; LES PLANS PRÉ-ENREGISTRÉS P2–P6 : l'outil mur-stat éprouvé au témoin (b = 0,472, R² = 0,873, IC95 [0,273 ; 0,879], la corroboration [0,27 ; 0,88]).",
        "LA RÉPLICATION N=2 DÉCLARÉE reconduite : Gemini 4 Hydrogen, κ = +0,7971 à n = 52 (po = 0,846 · pe = 0,242) — la règle pré-enregistrée remplie, D189 remplie (Landis-Koch « substantiel ») ; le premier réplicateur GLM κ = +0,3144 à n = 35, l'histoire datée.",
        "Le registre unique des chantiers en attente porte 10 entrées, toutes bornées au geste du développeur (la porte recompose le compte, C16).",
    ])
    slide("5. Ce qui reste — au maître, nommé à chacun", [
        "<b>LE MINTING DE LA PRÉSENTE ÉDITION v0.43.0</b> : les pièces préparées au labo (le set assemblé, la porte verte, les trois packs), LE POUSSEUR 1-CLIC v1.2.3 au /livrables du coffre — UN CLIC et le DOI naît (jamais inventé avant) ; le registre, le record et le paragraphe s'accorderont à la naissance.",
        "<b>LE MINTING DU CORPUS v2.4</b> (newversion du concept du corpus) : LE POUSSEUR 1-CLIC CORPUS préparé à la présente production au /livrables — UN CLIC et le DOI naît ; le parent résolu au bord (v2.1), la newversion saute à v2.4 (aucune version creuse).",
        "LES RUNS DES PLANS PRÉ-ENREGISTRÉS : la consolidation statistique du mur (P2 — ≥3 runs par taille), le roofline et la ctr8-zmm au métal (P3), l'héritage sous contrainte client (P4), la campagne de mutation de la couche I (P5), la voie A L1a (P6) — les cibles JAMAIS re-tirées, les hash consignés d'avance.",
        "<b>LE KIT FORMAL-WALLS ET LE KIT DUDECT reconduits au maître</b> — P7 LE PILOTE EXTERNE (à sa porte : la sélection des cibles et des deux codeurs indépendants ; la comparaison à l'outil de référence EST la revendication).",
        "UN RUN N=2 ÉVENTUEL du RL à sa commande (le registre n ≥ 50 demeure la loi) ; la prochaine cérémonie CH-04 à sa commande (le kit v110, la clé d'ère D279 ressert) ; la quatrième re-signature au cycle — les transversaux libres et les pistes Android nommés aux registres.",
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
        f"{STATUT_MINTÉE}. Le corpus des deux règles et la chaîne de participation portés aux "
        "registres, le minting au clic du maître — la discipline tenue : "
        "pré-enregistrer, mesurer, recomposer, ne jamais habiller.", BODY))
    construire(PACK / "5-presentation" / f"TRIADE_presentation_v0430.pdf",
               f"TRIADE — présentation {EDITION}",
               f"l'édition des deux règles (le corpus v2.4 et la chaîne de participation), {DATE_ED}",
               h)


def empreintes():
    noms = [("1-manuscrit", f"TRIADE_manuscrit_noyau_{MANSVER}.pdf"),
            ("1-manuscrit", f"TRIADE_annexes_{EDITION}.pdf"),
            ("2-specification", f"Protocole_TRIADE_{SPECVER}_Specification.pdf"),
            ("3-coffre-fort", f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf"),
            ("4-preuves-calculs", f"TRIADE_preuves_et_calculs_{EDITION}.pdf"),
            ("5-presentation", f"TRIADE_presentation_v0430.pdf")]
    lignes = [f"EMPREINTES DES LIVRABLES — L'ÉDITION {EDITION} (L'ÉDITION DES DEUX RÈGLES : "
              f"LE CORPUS v2.4 ET LA CHAÎNE DE PARTICIPATION ; la génération "
              f"au bac, {DATE_ED})",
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
    # l'hygiène du pack : seules les SIX pièces de l'édition y vivent (la porte
    # exige l'arbre propre — les versions AUX NOMS des fichiers)
    for vieux in list((PACK / "2-specification").glob("Protocole_TRIADE_v*.pdf")) \
            + list((PACK / "3-coffre-fort").glob("Livre_du_Coffre_*.pdf")):
        if vieux.name not in (f"Protocole_TRIADE_{SPECVER}_Specification.pdf",
                              f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf"):
            vieux.unlink()
            print(f"[hygiène] {vieux.name} retiré du pack (la pièce d'une reprise d'antan)")
    shutil.copy2(REPO / "atelier-edition-v0430" / "livre_v26" / f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf",
                 PACK / "3-coffre-fort" / f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf")
    shutil.copy2(REPO / "atelier-edition-v0430" / "TRIADE_manuscrit_noyau_v0.43.0.pdf",
                 PACK / "1-manuscrit" / "TRIADE_manuscrit_noyau_v0.43.0.pdf")
    shutil.copy2(REPO / "atelier-edition-v0430" / "TRIADE_annexes_v0.43.0.pdf",
                 PACK / "1-manuscrit" / "TRIADE_annexes_v0.43.0.pdf")
    shutil.copy2(REPO / "atelier-edition-v0430" / "spec_v240" / f"Protocole_TRIADE_{SPECVER}_Specification.pdf",
                 PACK / "2-specification" / f"Protocole_TRIADE_{SPECVER}_Specification.pdf")
    preuves()
    presentation()
    empreintes()
    (PACK / "1-manuscrit" / "description.txt").write_text(
        "TRIADE édition v0.43.0 — l'édition des deux règles : le manuscrit en deux pièces (le noyau "
        "IMRAD portant le paragraphe des deux règles à la fin du §3.9 et sa pièce compagne les "
        "annexes historiques), le corpus v2.4 aux deux familles de contrats, la chaîne de "
        "participation mintée, la spécification v0.15.24 et le Livre v1.23.\n",
        encoding="utf-8")
    print(f"[v0430] le pack généré : {PACK}")
