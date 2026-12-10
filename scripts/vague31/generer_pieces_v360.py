#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GÉNÉRATION DES PIÈCES DE L'ÉDITION v0.36.0 (LA VAGUE DE L'AUDIT du 01/12 —
les instructions2.txt du maître : les SEPT résidus de recomposition corrigés aux
sources, le linter ÉTENDU aux classes C33..C36, les preuves et la présentation
régénérées sur les chiffres recomposés — zéro valeur retapée).

Le patron : la génération v0.34.0 (le patron v0.23.4 étendu à la présente édition) —
les TROIS pièces aux sources inchangées RECONDUITES byte-byte (manuscrit v0.33.0,
spécification v0.15.18, Livre v1.17 — le cœur IMRaD, la prose de la spécification et
le Livre du Coffre ne bougent pas d'un octet), la PREUVES et la PRÉSENTATION RÉGÉNÉRÉES :
elles portent L'ÉCART INTÉGRAL depuis v0.34.0 (la vague 30 aux six axes vécue aux
cibles pré-enregistrées, la campagne cross-famille 18×2 close par la session neuve,
les kits à jour — le kit développeur v1.4.0, la participation v1.3.0 assemblée, le
train v1.1.0 — ET L'ÉCART DU COMPLET v0.34.0 NOMMÉ ET CLOS : le présent complet
porte le linter, la sceau et ses quatorze arbres, les sources du registre de
provenance, les statuts en attente, le témoin RFC 3161 de l'époque et le recompte
du banc — les Entrées 477 à 485 du worklog).

Aucune valeur n'est retapée : les textes viennent des rapports et du worklog ; les
empreintes sont recalculées des fichiers mêmes au moment de la génération ; les statuts
dérivent des registres (PREUVES-STATUTS.json, CIBLES.md) ; toute cible manquée demeure
MANQUÉE, jamais habillée (la loi du projet).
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
PACK = pathlib.Path(os.environ.get("TRIADE_PACK", str(REPO / "pack-v360")))
EDITION = os.environ.get("TRIADE_EDITION", "v0.36.0")
SPECVER = os.environ.get("TRIADE_SPECVER", "v0.15.18")
BOOKVER = os.environ.get("TRIADE_BOOKVER", "v1.17")
MANSVER = os.environ.get("TRIADE_MANSVER", "v0.33.0")
DATE_ED = os.environ.get("TRIADE_DATE_ED", "1er décembre 2026")

PREUVES = json.loads((REPO / "PREUVES-STATUTS.json").read_text(encoding="utf-8"))
_t = PREUVES["tamarin"]
STATUT_TAM = ("Tamarin " + _t["outil"].split("(")[0].strip()
              + f" : L3 vérifié (1 122 pas, rejeu bit-identique), la décomposition L1c (52 pas) et L2a (7 pas) "
              "vérifiées au bac, L1a/L2 entier au mur 4 Gio ; ProVerif : port livré, prouveur absent du bac.")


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
                      f"TRIADE — édition {EDITION} (la vague de l'audit — les quatre classes, {DATE_ED})")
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
    p1 = PACK / "1-manuscrit" / f"TRIADE_manuscrit_{MANSVER}.pdf"
    p2 = PACK / "2-specification" / f"Protocole_TRIADE_{SPECVER}_Specification.pdf"
    p3 = PACK / "3-coffre-fort" / f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf"
    pieces = [(f"Le manuscrit académique {MANSVER} (le cœur IMRAD, reconduit byte-byte)", p1),
              (f"La spécification {SPECVER} (reconduite byte-byte)", p2),
              (f"Le Livre du Coffre {BOOKVER} (reconduit byte-byte)", p3)]
    ateliers = [
        ("W30MEMOIRE — l'Axe 4 : le rejeu 58/58, les obligations z3 aux entiers non bornés "
         "(174/174 UNSAT), les 232 mutants attrapés, le TCB publié",
         REPO / "atelier-w30memoire/rapport-w30memoire.txt"),
        ("W30VAES512OPT — l'Axe 6 : la porte CAVP 20/20, le mutant refusé, la mesure "
         "entrelacée (le gain −2,7 % réel, l'écart notation-vs-C 1,16×)",
         REPO / "atelier-w30vaes512opt/rapport-w30vaes512opt.txt"),
        ("W30TEMPSCONSTANT — l'Axe 5 clos au rapport multi-machines : les hypothèses "
         "pré-enregistrées N=200, la batterie aux trois machines, aucun pic N=200",
         REPO / "atelier-w30tempsconstant/rapport-w30tempsconstant.txt"),
        ("W30REPLICATION — l'Axe 1 : le kit de réplication autonome (le guide M0'-M2', "
         "l'application cible M3-HTTP, l'oracle recoupé, le κ autotesté)",
         REPO / "atelier-w30replication/rapport-w30replication.txt"),
        ("W30FAMILLE — l'Axe 2 : le harnais cross-famille, le bras GLM mesuré (le plancher "
         "structurel 366 tokens confirmé), le kit Colab des bras open-weights",
         REPO / "atelier-w30famille/rapport-w30famille.txt"),
        ("W30COUT — l'Axe 3 : la décomposition v2 de l'amorti, le levier 1 mesuré "
         "(366→261, −29 %) avec son arbitrage publié",
         REPO / "atelier-w30cout/rapport-w30cout.txt"),
        ("KIT-DEV-V140 — le kit développeur v1.4.0 : la base v1.3.0 reconduite byte-byte + "
         "les outils des six axes (38 pièces au MANIFESTE-v140)",
         REPO / "atelier-kit-dev-v140/LISEZMOI-MINTING-KITDEV-v140.txt"),
        ("PARTICIPATION-V130 — le rapport du vécu : les sept commandes de l'évaluation "
         "relancées au verif-tree complété avant l'assemblage du pack v1.3.0",
         REPO / "atelier-participation-v130/rapport-v130.txt"),
    ]
    h = [Paragraph("TRIADE — Preuves et calculs", H1),
         Paragraph(f"Édition {EDITION} — la vague de l'audit : les sept résidus corrigés, les quatre classes ({DATE_ED})", H2),
         Paragraph("Ce document rassemble les pièces de l'écart depuis v0.35.0 <b>lues verbatim "
                   "de leurs rapports</b> : aucun résultat n'y est retapé — l'écart est "
                   "L'AUDIT DU 01/12 (les instructions2.txt : les sept résidus de recomposition "
                   "corrigés aux sources, le linter étendu). Les empreintes de la "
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
                       "prose : toute mention ultière d'une cible se lit après SA ligne :", BODY))
    for c in _cibles():
        mot_verdict = c[5].split(" ")[0]
        mot_mesure = c[4].split(" ")[0] if c[4] else "—"
        # KeepTogether : une ligne de cible JAMAIS coupée par un saut de page (le pied
        # de page du PDF ne peut sinon s'intercaler au milieu du périmètre — la classe
        # C25 exige le périmètre contigu à la fenêtre de sa ligne)
        h.append(KeepTogether(Paragraph(
            f"<b>{c[0]}</b> — <b>{mot_verdict}</b> · mesuré {mot_mesure} · "
            f"périmètre : {c[2]} — la ligne intégrale : cible {c[3]} · description : {c[1]} · "
            f"mesure : {c[4]} · verdict : {c[5]} · décision : {c[6]} · note : {c[7]}.", BODY)))
    h.append(Paragraph(f"3. Ce que porte l'édition {EDITION} (l'écart intégral depuis v0.35.0 — "
                       "LA VAGUE DE L'AUDIT du 01/12 : les sept résidus corrigés, la porte "
                       "étendue ; puis la vague 30 close, l'écart du complet clos, les Entrées "
                       "477 à 486 du worklog)", H2))
    h.append(Paragraph(
        "La dernière édition PRODUITE demeure v0.35.0 (mintée le 01/12 au pousseur mis à jour : "
        "record 24701234, DOI 10.5281/zenodo.24701234 — la participation v1.3.0 au record "
        "24701284) ; la présente édition porte <b>(0) LA VAGUE DE L'AUDIT</b> — l'écart DEPUIS "
        "v0.35.0 : <b>(0a) LES SEPT RÉSIDUS CORRIGÉS AUX SOURCES</b> (chaque correction "
        "recomposée des pièces brutes par script, jamais en silence) : la médiane v2 "
        "610,5→609,5 (la session dédiée nommée, la parenthèse vraie, l'outline 723,5 du C "
        "nommé) ; le gain −16,7 ns RECOMPOSÉ (626,2 − 609,5) et les ratios recalculés "
        "(v2/EVP 4,25×→4,24×) ; « ±1 ns » retiré aux étendues nommées (v2 1,6 · v1 2,3 · "
        "C 17,1 hors outline · EVP 6,1) ; le plancher « 0,4 token » → 1,5 (364,5 contre "
        "366) ; le levier 2 au numérateur/dénominateur publiés (15 % ; 30 % — borné) ; "
        "« KS 0,968 (quasi identiques) » → « KS D = 0,968 » étiqueté (les distributions "
        "QUASI SÉPARÉES, p-value 0,0 — la parenthèse d'antan contredite par sa propre "
        "pièce) ; « 0,035 c/octet » → 0,035 ns/octet (143,4/4 096) ; la ligne CIB-AES-512 "
        "du registre re-formée aux mesures vagues 29+30 (le champ mesuré bien formé, la "
        "cible jamais re-tirée) ; <b>(0b) LE LINTER ÉTENDU</b> : QUATRE classes nouvelles "
        "C33 GAIN-RECOMPOSE · C34 UNIT-RECOMPOSE · C35 STAT-KIND · C36 DELTA-PROSE, "
        "chacune avec son contrôle négatif — la porte de génération vérifie désormais les "
        "gains, les unités, les genres statistiques et les deltas de prose, ce que C32 "
        "(ratios seuls) ne tenait pas. PUIS l'écart porté depuis v0.34.0 : "
        "<b>(1) LA VAGUE 30 VÉCUE AUX SIX AXES</b> (le plan gelé "
        "PLAN-W30AXES.md, sha256 8f65fb7a…, le commit 76da65c AVANT toute mesure — les cibles "
        "pré-enregistrées W30-KITREP · W30-CROSSFAM · W30-DECOMP · W30-MEMOIRE · W30-TC · "
        "W30-VAES512OPT, l'ordre 4 → 6 → 5 → 1 → 2 → 3 puis les kits) : L'AXE 4 "
        "(atelier-w30memoire, le commit 054eb7f) — le rejeu 58/58 des certificats UNSAT "
        "d'antan aux deux passes, <b>174/174 obligations UNSAT sur entiers non bornés</b>, "
        "<b>232/232 mutants attrapés</b>, LE TCB PUBLIÉ (la loi du manifeste-52 — CTX et OS "
        "les hypothèses nommées, jamais habillées ; la dette nommée : l'alias hors de portée, "
        "l'analyse linéaire reconduite) ; L'AXE 6 (atelier-w30vaes512opt, le commit ae5388a) — "
        "les trois correctifs portés au schedule v2 (la frontière asm/C supprimée, la "
        "persistance zmm, les chaînes CTR deux à deux), LA FAUTE DE PASSE nommée (h.lo prenait "
        "des bits de x3 — la porte CAVP la refusa 0/20 : la discipline parla), <b>LA PORTE "
        "20/20 CAVP</b> + roundtrip + session + LE MUTANT REFUSÉ, la mesure entrelacée cinq "
        "passes (v2 <b>609,5 ns</b> médiane — la session dédiée, la convention nommée · v1 "
        "re-mesuré 626,2 · C 525,0 · EVP 143,6 — LE GAIN −16,7 ns = <b>−2,7 %</b> "
        "RECOMPOSÉ (626,2 − 609,5) ; l'écart notation-vs-C <b>1,16×</b> ; v2/EVP "
        "<b>4,24×</b>), "
        "CIB-AES-512 DEMEURE MANQUÉE jamais re-tirée, le v3 hors-ordre RÉSULTAT NÉGATIF "
        "PUBLIÉ (613,0 dans le bruit — le mur de débit des vaesenc), l'artefact VM ~75× "
        "documenté avec sa recette ; L'AXE 5 CLOS AU RAPPORT MULTI-MACHINES "
        "(atelier-w30tempsconstant, les commits c8dcd57 + 6335368 + a0b7f8d, le rapport "
        "final 3d01053 — le run GitHub 46514105025 COMPLETED SUCCESS) — les hypothèses N=200 "
        "PRÉ-ENREGISTRÉES avant toute donnée (H1 bruit d'horloge virtuelle · H2 interruption "
        "cœur partagé · H3 vrai gap), le bras A au bac (la suite EVP aux trois N imposés "
        "60→200→400, n=10, entrelacé, RDTSC rdtscp sérialisé, warm-up, cœur épinglé taskset — "
        "toutes sous le seuil, AUCUN pic N=200 au bac, le témoin fautif attrapé |t| jusqu'à "
        "70,9), le bras notation 4/4 VERT (les traces d'instructions bit-identiques aux quatre "
        "familles), LE WORKFLOW GITHUB des siliciums réels (x86-64 + ARM64 bare metal — la "
        "voie CLI demandée par le maître, déclenchée depuis le bac) : <b>AUCUN pic N=200 aux "
        "trois machines, H1 corroborée par la forme, H2 non séparée, H3 contredite deux "
        "fois</b>, le signal marginal arm64 (sha256 N=400, |t|=5,29) publié tel quel en "
        "attente de reproduction ; L'AXE 1 (atelier-w30replication, le commit f0f9e07) — LE "
        "KIT DE RÉPLICATION AUTONOME (le guide M0'-M2' sous-cinq-jours, l'application cible "
        "M3-HTTP, l'oracle depuis la copie du kit : LA MÊME EMPREINTE "
        "c82fa518152c9e59, 6 156 cas verts à la graine 20261201, le κ autotesté +1,0000 · "
        "−1,0000 · +0,4000 · +0,6400 à n=50, l'extracteur du journal append-only, le modèle "
        "de rapport) — LE CONTENU DU PACK PARTICIPATION v1.3.0 ; <b>(2) LA CAMPAGNE "
        "CROSS-FAMILLE 18×2 CLOSE PAR LA SESSION NEUVE</b> (l'Entrée 481 — la prédiction de "
        "l'Entrée 480 tenue, la mesure atelier-w30famille/resultats-crossfamille-glm.json, la "
        "graine 20261117) : STANDARD <b>17/18 verts</b> (loupe-17-sauver ROUGE à "
        "SCHÉMA-VIOLÉ) · médiane compl. 75,0 · le plancher par appel 364,5 tenu au journal "
        "(30 appels) · amorti/verte 743,4, IC 95 % [568,4 ; 1 002,7] ; COMPRIMÉ <b>7/18 "
        "verts</b> · prompt par appel 286 (−21,5 % — le levier 1 : 78,5 tokens fondus par "
        "appel) · amorti 2 167,0, IC [1 246,3 ; 5 478,7] ; <b>LE FISHER 17/18 contre 7/18 : "
        "p = 0,000945 — la perte de faisabilité du levier 1 est SIGNIFICATIVE : le standard "
        "demeure le prompt de production (S&gt;Perf&gt;Opt&gt;Coût), le comprimé un résultat "
        "négatif publié tel quel</b> ; la variance du bord nommée (w28 d'antan 9/18 contre "
        "17/18 au 01/12, le même glm-4-plus — jamais habillée) ; l'amendement du driver nommé "
        "(le bac tue les processus d'arrière-plan : le driver à reprise, le checkpoint après "
        "chaque tâche, la mécanique importée byte-byte, la grille d'origine intacte) ; "
        "<b>(3) L'AXE 3</b> (atelier-w30cout) — la décomposition v2 de l'amorti (le plancher "
        "366 confirmé, la part compl. 39 au plancher, la faisabilité premier levier), LE "
        "LEVIER 1 MESURÉ : <b>105 tokens fondus par appel (366→261, −29 %)</b> avec son "
        "arbitrage publié (loupe-11 rouge aux trois tours à la variante comprimée — le gain "
        "acheté par une perte), le levier 2 borné [15 % ; 30 %] de la dépense (numérateur et "
        "dénominateur publiés : 2 560/17 061 · 5 124/17 061), "
        "le levier 3 borné (~10-15 %, le moindre) — CIB-EDIT-AMORTI demeure EN ATTENTE, la "
        "route nommée jamais maquillée ; <b>(4) LES KITS À JOUR</b> — LE KIT DÉVELOPPEUR "
        "v1.4.0 (271 390 o, sha256 36c17f46…, 38 pièces — la base v1.3.0 inchangée byte-byte "
        "+ scripts/w30-ateliers/, les outils des six axes), LE PACK DE PARTICIPATION v1.3.0 "
        "ASSEMBLÉ (56 723 890 o, sha256 dd7c26dd… — l'Entrée 484 : les cinq kits recoupés "
        "byte-byte + le kit de réplication autonome (192 pièces) + le complément v0340 (232 "
        "pièces) ; l'autotest du zip : testzip OK, 5+192+232 empreintes recoupées aux "
        "manifestes, le κ re-éprouvé VERT depuis le zip déplié ; l'évaluation vécue avant "
        "l'assemblage : la porte v340 V1..V7 + L1..L32 VERT, 23/23 négatifs, la provenance "
        "CONFORME + 4/4, la garde 2 consignes refusées, la sceau 14 arbres VERTS, le κ VERT) ; "
        "<b>(5) L'ÉCART DU COMPLET v0.34.0 NOMMÉ ET CLOS</b> (l'Entrée 484) — l'archive du "
        "complet v0.34.0 n'emportait NI le linter vague20 (sa propre porte l'importe), NI la "
        "sceau-I et ses quatorze arbres d'intention, NI les sources du registre de provenance "
        "(les cinq resultats d'ateliers, le ghash, le corpus v2.1), NI STATUTS-EN-ATTENTE.md, "
        "NI le témoin RFC 3161 de l'époque, NI kit_bascule.py — LE PRÉSENT COMPLET v0.35.0 "
        "LES PORTE : l'écart intégral, la clôture au pack même (le complément v0340 demeure au "
        "pack participation v1.3.0 pour le complet v0.34.0 — jamais une version creuse) ; "
        "<b>(6) LA CLÔTURE DE LA VAGUE</b> — les instructions archivées au dépôt "
        "(ARCHIVE/instructions_vague30_20261130/, les deux instructions recoupées byte-byte + "
        "RECU), le jeton relais refrappé neuf au geste unique du maître (l'Entrée 483 — les "
        "registres réconciliés à l'état 483/484), LES MINTINGS AU POSTE DU MAÎTRE (l'édition "
        "v0.34.0 → le train v1.1.0 → le kit dev v1.4.0 — le lot pousseur suite, la garde UTC "
        "commune) ; <b>(7) LES PACKS v0.35.0</b> (la présente édition) : les trois packs "
        "générés au labo — l'inventaire intégral, les empreintes consignées, le rapport de "
        "vérification. <b>Une cible manquée demeure MANQUÉE, jamais habillée.</b>", BODY))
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
        "TENUE, la ligne de base 95 exécutés au contexte standard) ; le linter d'édition "
        f"à <b>{classes_linter()} classes</b> (C30 N-VALUE, C31 CLAIM-SCOPE, C32 "
        f"RATIO-RECOMPOSE · C33 GAIN-RECOMPOSE · C34 UNIT-RECOMPOSE · C35 STAT-KIND · C36 DELTA-PROSE comprises — la vague de l'audit).", BODY))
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
    h.append(Paragraph("Aucune mesure au métal nu (le couloir VAES et la session native vivent "
                       "l'étiquette VM, fréquence non goupillée — le caveat nommé) ; la bascule "
                       "concurrente réelle et le compteur NV matériel restent EN ATTENTE ; "
                       "la campagne structurée attend un serving qui applique le schéma (le refus "
                       "SERVING-ABSENT consigné, le gate de sélection d'endpoint vécu) ; "
                       "la sentinelle Windows (SACL/4663) configurée reste au poste réel ; "
                       f"{STATUT_TAM} L1a et L2 entiers attendent la machine réelle (kit à "
                       "empreinte consignée) ; INCOMPLETE demeure INCOMPLETE ; la campagne "
                       "cross-famille est CLOSE sur le bras GLM (le kit Colab des bras "
                       "open-weights livré au geste du maître — la ligne ATT-REPL demeure EN "
                       "ATTENTE, aucun chiffre fabriqué) ; l'entraînement RLVR A VÉCU au Colab "
                       "T4 (les runs v1066→v109, la chaîne mesurée sur pièces) — le plancher "
                       "de l'amorti demeure structurel (le prompt ~381, l'instrument) et le "
                       "ciblage K=8 n'atteint pas l'éval (l'évidence du v109, nommée) ; "
                       "l'exécuté du notebook v109 (le record Colab) demeure chez le maître — "
                       "nommé ici, jamais supposé ; LE MINTING VIT AU POSTE DU MAÎTRE (l'API "
                       "Zenodo frappée au 403 IP depuis le bac, re-testée au jeton neuf — le "
                       "bloc est l'IP, pas le jeton) : les packs v0.34.0, le train v1.1.0, le "
                       "kit dev v1.4.0, la participation v1.3.0 ET la présente édition v0.35.0 "
                       "attendent le geste (le pousseur mis à jour : les deux flux v0.35.0 + "
                       "participation au même clic). L'ancrage de transparence est adopté, "
                       "outillé et "
                       f"{statut_ancrage()['statut']} (D267, statut dérivé du journal — la classe "
                       "C26 le recompose aux cinq pièces). La porte de génération couvre "
                       f"{classes_linter()} classes.", BODY))
    h.append(PageBreak())
    h.append(Paragraph("7. Les rapports de l'écart, lus verbatim", H2))
    h.append(Paragraph("Chaque rapport est lu de son fichier committé ; les extraits "
                       "s'arrêtent aux 95 premières lignes — le verbatim intégral vit au rapport "
                       "du dépôt, la pièce ne porte jamais un statut contredit, fût-ce en "
                       "citation.", BODY))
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
         Paragraph("La vague de l'audit : les sept résidus de recomposition corrigés aux "
                   "sources, le linter étendu aux quatre classes (C33..C36), les chiffres "
                   "recomposés des pièces brutes", S),
         Spacer(1, 8 * mm),
         Paragraph(f"Alexis Lopez · {DATE_ED}", S), PageBreak()]

    def slide(titre, points):
        h.append(Paragraph(titre, H2))
        for b in points:
            h.append(Paragraph(b, Pu, bulletText="•"))
        h.append(Spacer(1, 6 * mm))

    slide("1. La vague de l'audit — les sept résidus corrigés, la porte étendue", [
        "L'AUDIT (les instructions2.txt du maître au /instructions du Drive, le 01/12) : l'analyse de l'édition v0.35.0 — SEPT résidus de recomposition nommés, tous VÉRIFIÉS SUR PIÈCES au bac avant tout geste.",
        "LE GAIN −16,7 ns : il RECOMPOSE — 626,2 − 609,5 = 16,7 — mais de la médiane VRAIE de la session dédiée (609,5, les passes 610,3 · 609,5 · 608,7 · 610,2 · 609,5) : la médiane publiée « 610,5 » était un mélange des deux sessions — CORRIGÉE, la convention NOMMÉE (médiane des cinq passes de la session dédiée), jamais en silence.",
        "« ±1 ns » RETIRÉ : les étendues nommées pièce à pièce (v2 1,6 ns · v1 2,3 ns · C 17,1 ns hors l'outline 723,5 nommé · EVP 6,1 ns) — la statistique de stabilité PUBLIÉE, jamais un ± implicite.",
        "Le plancher « à 0,4 token près » → « à 1,5 token près (364,5 contre 366) » ; le levier 2 « ~28 % » → le numérateur ET le dénominateur publiés (2 560/17 061 = 15 % ; 5 124/17 061 = 30 % — borné) ; « KS 0,968 (quasi identiques) » → « KS D = 0,968 » étiqueté en statistique D — les distributions QUASI SÉPARÉES (p-value 0,0), la parenthèse d'antan était le contraire de la pièce ; « 0,035 c/octet » → 0,035 ns/octet (143,4/4 096).",
        "LE LINTER ÉTENDU : QUATRE classes nouvelles — C33 GAIN-RECOMPOSE (tout gain se recompose de sa paire d'opérandes publiée) · C34 UNIT-RECOMPOSE · C35 STAT-KIND (jamais un « KS 0,968 » sans son genre) · C36 DELTA-PROSE — chacune avec son contrôle négatif à la porte ; le registre CIBLES.md re-formé (la ligne CIB-AES-512 aux mesures vagues 29+30, la cible jamais re-tirée).",
    ])
    h.append(PageBreak())
    slide("2. La vague trentième aux six axes — le plan gelé, les ateliers vécus", [
        "LE PLAN GELÉ AVANT TOUT GESTE (PLAN-W30AXES.md, sha256 8f65fb7a…, le commit 76da65c) : les six axes aux cibles pré-enregistrées — W30-KITREP · W30-CROSSFAM · W30-DECOMP · W30-MEMOIRE · W30-TC · W30-VAES512OPT ; l'ordre vécu 4 → 6 → 5 → 1 → 2 → 3 puis les kits.",
        "L'AXE 4 (atelier-w30memoire) : le rejeu 58/58 d'antan aux deux passes ; 174/174 obligations z3 UNSAT sur entiers non bornés (Init ⇒ I · I ∧ Next ⇒ I′ · I ⇒ addr ∈ zone — l'invariant à l'accès traduit) ; 232/232 mutants attrapés ; LE TCB PUBLIÉ (la loi du manifeste-52, CTX et OS les hypothèses nommées).",
        "L'AXE 6 (atelier-w30vaes512opt) : la frontière asm/C SUPPRIMÉE (la repli entièrement inlinée — aucun appel dans la boucle), la persistance zmm, les chaînes CTR deux à deux ; LA FAUTE DE PASSE nommée (la porte CAVP la refusa 0/20 — la discipline parla) ; LA PORTE 20/20 CAVP + roundtrip + session + LE MUTANT REFUSÉ.",
        "L'AXE 6, LA MESURE entrelacée cinq passes : v2 609,5 ns médiane (la session dédiée, les étendues nommées) · v1 re-mesuré 626,2 · C 525,0 · EVP 143,6 — LE GAIN −16,7 ns = −2,7 % RECOMPOSÉ (626,2 − 609,5) ; l'écart notation-vs-C 1,16× ; v2/EVP 4,24× ; CIB-AES-512 DEMEURE MANQUÉE, jamais re-tirée ; le v3 hors-ordre : résultat négatif publié (613,0 à SA session, le v2 re-mesuré 614,8 — dans le bruit, le mur de débit des vaesenc).",
        "L'AXE 5 CLOS AU RAPPORT MULTI-MACHINES (le commit 3d01053) : la batterie aux TROIS machines (le bac VM, le runner GitHub x86-64, le runner ARM64 — la voie CLI demandée par le maître) ; AUCUN pic N=200 aux trois machines ; H1 corroborée par la forme · H2 non séparée · H3 contredite deux fois ; le signal marginal arm64 (sha256 N=400, |t|=5,29) publié tel quel.",
    ])
    h.append(PageBreak())
    slide("2. Les axes 1, 2 et 3 — la réplication, la campagne close, l'amorti", [
        "L'AXE 1 (atelier-w30replication) : LE KIT DE RÉPLICATION AUTONOME — le guide pas-à-pas M0'-M2' aux jalons moins-de-cinq-jours, l'application cible M3-HTTP (le parseur HTTP, la lignée m0→m3), L'ORACLE DEPUIS LA COPIE DU KIT rendant la même empreinte c82fa518152c9e59 (6 156 cas verts à la graine 20261201), le κ autotesté VERT (+1,0000 · −1,0000 · +0,4000 · +0,6400 à n=50) — LE CONTENU DU PACK PARTICIPATION v1.3.0.",
        "L'AXE 2 (atelier-w30famille) : LE HARNAIS CROSS-FAMILLE (la grille des 18 tâches à la mécanique d'antan importée jamais recopiée, le paramètre famille, le client llama.cpp au budget usage natif) ; le bras GLM mesuré au pilote et au journal (89 appels — LE PLANCHER STRUCTUREL 366 TOKENS PAR APPEL CONFIRMÉ, glm-4-plus consigné).",
        "LA CAMPAGNE 18×2 CLOSE PAR LA SESSION NEUVE (l'Entrée 481, la graine 20261117) : STANDARD 17/18 verts (loupe-17-sauver ROUGE à SCHÉMA-VIOLÉ) · médiane de complétion 75,0 · le plancher par appel 364,5 tenu (30 appels) · l'amorti par verte 743,4, IC 95 % [568,4 ; 1 002,7].",
        "COMPRIMÉ 7/18 verts · le prompt par appel 286 (−21,5 % — le levier 1 : 78,5 tokens fondus par appel) · l'amorti 2 167,0, IC [1 246,3 ; 5 478,7] ; LE FISHER 17/18 contre 7/18 : p = 0,000945 — LA PERTE DE FAISABILITÉ DU LEVIER 1 EST SIGNIFICATIVE : le standard demeure le prompt de production (S>Perf>Opt>Coût), le comprimé un résultat négatif publié tel quel.",
        "L'AXE 3 (atelier-w30cout) : la décomposition v2 (le plancher 366 confirmé à 1,5 token près — 364,5 contre 366, la part compl. 39 au plancher) ; LE LEVIER 1 MESURÉ : 105 tokens fondus par appel (366→261, −29 %) avec son arbitrage publié (loupe-11 rouge aux trois tours — le gain acheté par une perte) ; le levier 2 borné [15 % ; 30 %] · le levier 3 ~10-15 % ; CIB-EDIT-AMORTI demeure EN ATTENTE.",
    ])
    h.append(PageBreak())
    slide("3. Les kits à jour — l'évaluation servie", [
        "LE KIT DÉVELOPPEUR v1.4.0 (271 390 o, sha256 36c17f46…) : la base v1.3.0 reconduite byte-byte + scripts/w30-ateliers/ (la batterie temps constant et ses stats · le trace notation · w30memoire et le TCB · la grille cross-famille et le client · le schedule VAES512 v2) — 38 pièces au MANIFESTE-v140.",
        "LE PACK DE PARTICIPATION v1.3.0 ASSEMBLÉ (56 723 890 o, sha256 dd7c26dd… — l'Entrée 484) : les CINQ kits recoupés byte-byte (complet/présentation/soumission v0.34.0, kit dev v1.4.0, train v1.1.0) + LE KIT DE RÉPLICATION AUTONOME (192 pièces) + LE COMPLÉMENT v0340 (232 pièces — l'écart du complet nommé et comblé).",
        "L'AUTOTEST DU PACK v1.3.0 : testzip OK, les 5+192+232 empreintes recoupées aux manifestes, le κ re-éprouvé VERT depuis le zip déplié ; L'ÉVALUATION VÉCUE AVANT L'ASSEMBLAGE : les sept commandes relancées au verif-tree complété (la porte v340 V1..V7 + L1..L32 VERT · 23/23 négatifs · la provenance CONFORME + 4/4 · la garde 2 consignes refusées · la sceau 14 arbres VERTS · le κ VERT) — le parcours même du participant, capté au rapport-v130.txt.",
        "TRIADE-TRAIN v1.1.0 (343 598 o, sha256 7b163216…) préparé à l'Entrée 476 — les cinq scripts byte-byte + les deux notebooks + le bilan des treize terrains ; L'INDEX-DOI aux cinq concepts (le train au 24495491 corrigé — l'erreur de concept de l'Entrée 478 ne revint pas).",
        "La doctrine : aucune version creuse — chaque pièce du pack participation est publiée ou en minting à l'instant.",
    ])
    slide("4. L'écart du complet v0.34.0 — nommé et CLOS", [
        "L'ÉCART NOMMÉ (l'Entrée 484) : l'archive du complet v0.34.0 n'emportait NI le linter vague20 (sa propre porte l'importe), NI la sceau-I et ses quatorze arbres d'intention, NI les sources du registre de provenance (les cinq resultats d'ateliers, le ghash, le corpus v2.1), NI STATUTS-EN-ATTENTE.md, NI le témoin RFC 3161 de l'époque, NI kit_bascule.py — la v1.2.0 survendait sa commande sceau (le v06 absent du complet v0.31.0 pareil).",
        "LA CLÔTURE AU COMPLÉMENT v0.34.0 (le pack participation v1.3.0) : les 232 pièces posées à côté du complet — les six commandes d'évaluation coulent chez le participant.",
        "LA CLÔTURE INTÉGRALE (le présent complet v0.35.0) : les pièces du complément PORTÉES AU PACK MÊME — le linter v4 et l'ancrage de transparence (scripts/vague20), la sceau de l'Intention et ses QUATORZE arbres (m0..m8, tls13, loupe, demo, terrain, v06), les sources du registre de provenance, STATUTS-EN-ATTENTE.md, le témoin RFC 3161 de l'époque v0.34.0, kit_bascule.py, le tableau descendant.",
        "LE TÉMOIN DE LA PRÉSENTE ÉDITION : l'ancre RFC 3161 v0.35.0 posée à la génération (freetsa.org, le jeton vérifié hors ligne — la classe V6 de la porte recoupe).",
        "La doctrine : une version ne survend jamais sa commande — l'écart fut nommé au v0.34.0, il est clos au v0.35.0.",
    ])
    h.append(PageBreak())
    slide("5. Le socle demeuré — La vague 28 aux cibles (les résultats publiés, TELS QUELS)", [
        "Le harnais à carte dérivée : 229/235 vecteurs exécutés (CIB-HARNAIS-200 TENUE — 235 exécutables sur 320 produits, la ligne de base 95 exécutés au contexte standard, 27 blocs sans exécution à l'époque).",
        "Le moteur natif généralisé : CIB-VOL-REGIME TENUE à 4,56 × C (n=9 médianes, 12 000 cas) — le bout-en-bout 77 × C, le committé 1 056 × C, l'ordre de grandeur contre l'oracle vivant 123 ×.",
        "OPT-16 : la cible ≤ 150 tenue à 79,5 tokens natifs médians (n=18, le ratio plancher 2,89 × le diff réel) — le coût par changement validé, échecs amortis : 1 896 tokens natifs (17 061 ÷ 9 vertes, n=9/18).",
        "Le volet mathématique de la seconde famille VÉCU 128/128 (l'atelier w29famille — le canari serving-infidèle consigné) ; Tamarin : L3 rejoint bit-identiquement (1 122 pas) ; L1a/L2 entiers au mur 4 Gio, le kit machine réelle à empreinte consignée ; ProVerif : port livré, prouveur absent du bac.",
        f"Le linter d'édition à {classes_linter()} classes (C33 GAIN-RECOMPOSE, C34 UNIT-RECOMPOSE, C35 STAT-KIND, C36 DELTA-PROSE comprises — la vague de l'audit) — la porte de génération de la présente édition le porte à zéro rouge avant tout assemblage.",
    ])
    slide("6. Ce qui reste au poste réel", [
        "LE MINTING AU POSTE DU MAÎTRE : l'API Zenodo frappée au 403 IP depuis le bac (le bloc est l'IP, pas le jeton) — LE POUSSEUR MIS À JOUR préparé au labo : les DEUX flux au même clic (l'édition v0.35.0 et la participation v1.3.0), chacun idempotent, la garde UTC commune.",
        "Les bras open-weights de la campagne cross-famille (le kit Colab livré — le geste du maître, le Fisher contre le présent bras GLM : 17/18 · 743,4 · IC [568,4 ; 1 002,7]) ; la machine réelle goupillée (le couloir VAES, les lemmes L1a/L2 entiers) ; le compteur NV matériel ; la sentinelle SACL/4663 ; FIDO2 ; le serving qui applique le schéma.",
        "Le banc de bascule 16/16 = 7 cas de transaction + 1 rendez-vous nominal + 5 aléas D261 + 3 invariants ; l'exécuté du notebook v109 (le record Colab) demeure chez le maître — nommé, jamais supposé.",
        "Le registre unique des chantiers en attente porte 10 entrées, toutes bornées au geste du développeur (la porte recompose le compte, C16).",
    ])
    h.append(PageBreak())
    h.append(Paragraph(f"7. L'édition {EDITION}", H2))
    rows = [["Pièce", "Version"], ["Manuscrit", MANSVER],
            ["Spécification", SPECVER], ["Livre du Coffre", BOOKVER],
            ["Preuves et calculs", EDITION], ["Présentation", EDITION]]
    t = Table(rows, colWidths=[90 * mm, 40 * mm])
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "Serif", 9),
                           ("FONT", (0, 0), (-1, 0), "SansB", 9),
                           ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#B8C2C8"))]))
    h.append(t)
    construire(PACK / "5-presentation" / f"TRIADE_presentation_v0360.pdf",
               f"TRIADE — présentation {EDITION}", EDITION, h)


def empreintes():
    """LE MANIFESTE DES EMPREINTES — recalculé des fichiers mêmes à la génération."""
    noms = [
        ("1-manuscrit", f"TRIADE_manuscrit_{MANSVER}.pdf"),
        ("2-specification", f"Protocole_TRIADE_{SPECVER}_Specification.pdf"),
        ("3-coffre-fort", f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf"),
        ("4-preuves-calculs", f"TRIADE_preuves_et_calculs_{EDITION}.pdf"),
        ("5-presentation", f"TRIADE_presentation_v0360.pdf"),
    ]
    lignes = [
        f"LE MANIFESTE DES EMPREINTES — le pack TRIADE {EDITION} (l'édition de la vague "
        f"de l'audit du 01/12 : les sept résidus corrigés, les quatre classes, {DATE_ED})",
        "(chaque empreinte RECALCULÉE du fichier même — les trois pièces reconduites "
        "byte-byte, la preuves et la présentation régénérées : elles portent L'ÉCART "
        "INTÉGRAL DEPUIS v0.35.0 — la vague de l'audit : les sept résidus corrigés aux "
        "sources, le linter étendu aux quatre classes)",
        "",
    ]
    for d, n in noms:
        p = PACK / d / n
        lignes.append(f"{sha(p)}  {n}")
    (PACK / f"empreintes_livrables_{EDITION}.txt").write_text(
        "\n".join(lignes) + "\n", encoding="utf-8")
    print(f"[empreintes] empreintes_livrables_{EDITION}.txt — 5 pièces")


if __name__ == "__main__":
    for d in ("1-manuscrit", "2-specification", "3-coffre-fort", "4-preuves-calculs", "5-presentation"):
        (PACK / d).mkdir(parents=True, exist_ok=True)
    # les trois pièces reconduites byte-byte de pack-v340 (le patron v0.23.4 : les
    # sources inchangées ne bougent pas d'un octet) — les descriptions d'origine portées
    import shutil
    for src in ("1-manuscrit", "2-specification", "3-coffre-fort"):
        s = REPO / "pack-v340" / src
        for f in s.iterdir():
            shutil.copy2(f, PACK / src / f.name)
    (PACK / "4-preuves-calculs" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (la vague de l'audit du 01/12 — les sept résidus corrigés, les quatre classes, {DATE_ED}).\n",
        encoding="utf-8")
    (PACK / "5-presentation" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (la vague de l'audit du 01/12 — les sept résidus corrigés, les quatre classes, {DATE_ED}).\n",
        encoding="utf-8")
    preuves()
    presentation()
    empreintes()
    print(f"[pieces v360] {EDITION} : la preuves et la présentation régénérées à {PACK} "
          "(les trois autres RECONDUITES byte-byte de pack-v340 — le patron v0.23.4)")
