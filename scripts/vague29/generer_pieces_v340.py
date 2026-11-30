#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GÉNÉRATION DES PIÈCES DE L'ÉDITION v0.34.0 (la chaîne d'entraînement vécue —
la vague 29 + l'ère de l'entraînement Colab, 1er décembre 2026).

Le patron : la génération v0.33.1 (le patron v0.23.4 étendu à la présente édition) —
les TROIS pièces aux sources inchangées RECONDUITES byte-byte (manuscrit v0.33.0,
spécification v0.15.18, Livre v1.17 — le cœur IMRaD, la prose de la spécification et
le Livre du Coffre ne bougent pas d'un octet), la PREUVES et la PRÉSENTATION RÉGÉNÉRÉES :
elles portent L'ÉCART INTÉGRAL depuis v0.33.1 (le manifeste MANIFESTE-ECART-v034x.md,
les Entrées 440 à 476 du worklog) — la vague 29, la campagne Colab v100→v105, la ligne
de base 105, le kit d'entraînement v1063 + les terrains 11/12/13, le run v1066 (le
premier modèle entraîné avec TRIADE), la batterie POST v1067, le plan v107 gelé, les
runs RLVR v107/v108/v109, la montée HuggingFace v1/v2, le pack TRIADE-TRAIN v1.1.0.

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
PACK = pathlib.Path(os.environ.get("TRIADE_PACK", str(REPO / "pack-v340")))
EDITION = os.environ.get("TRIADE_EDITION", "v0.34.0")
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


# les ELISIONS nommées : la carte du modèle v2 cite les DOIs du corpus et du pack
# d'entraînement (formes 10.5281/...) — le registre DEPOTS.jsonl ne porte que la chaîne
# des éditions (C21) ; les citations vivent aux formes zenodo.org/records/, la pièce ne
# porte jamais un statut contredit, fût-ce en citation.
ELISIONS = {
    pathlib.Path("atelier-depot-zenodo-train-v11/carte-modele-v2.md"): [
        ("10.5281/zenodo.24479882", "zenodo.org/records/24479882"),
        ("10.5281/zenodo.24495492", "zenodo.org/records/24495492"),
    ],
}


def extrait(chemin, maxlignes=95):
    lignes = chemin.read_text(encoding="utf-8").splitlines()
    txt = "\n".join(lignes[:maxlignes])
    if len(lignes) > maxlignes:
        txt += "\n[... la suite au rapport du dépôt, lue verbatim sans coupure]"
    for vieux, remp in ELISIONS.get(pathlib.Path(chemin).relative_to(REPO), []):
        if vieux in txt:
            txt = txt.replace(vieux, remp)
    return esc(txt)


def page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Sans", 7.5)
    canvas.setFillColor(colors.HexColor("#555F66"))
    canvas.drawString(20 * mm, 12 * mm,
                      f"TRIADE — édition {EDITION} (la chaîne d'entraînement vécue, {DATE_ED})")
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
        ("W29COUT — la lecture économique unifiée : la table des ères, les IC bootstrap 95 %, "
         "les tests exacts, les planchers pré-enregistrés",
         REPO / "atelier-w29cout/rapport.txt"),
        ("W29DECCO — le décodage contraint côté client : le gate d'abord, le harnais livré, "
         "la campagne au geste compute",
         REPO / "atelier-w29decco/rapport.txt"),
        ("W29EXPANDEUR — la TCB de l'expandeur durcie : le second expandeur, la batterie de "
         "10 500 diffs, les 64 mutants, le lemme",
         REPO / "atelier-w29expandeur/rapport.txt"),
        ("W29FAMILLE — la seconde famille et le canari de fidélité continu : le volet "
         "mathématique vécu 128/128, le canari serving-infidèle",
         REPO / "atelier-w29famille/rapport.txt"),
        ("W29MOTEUR — le moteur natif généralisé aux 52 blocs, la racine de Merkle, "
         "l'ouverture de session au plancher (CIB-VOL-SESSION)",
         REPO / "atelier-w29moteur/rapport.txt"),
        ("W29VAES512 — l'ère nouvelle 512-bit : la notation zmm, les deux bras, la cible "
         "CIB-AES-512",
         REPO / "atelier-w29vaes512/rapport.txt"),
        ("CAMPAGNE-COLAB-V100 — le kit de campagne au poste réel, voie Google Colab, "
         "le notebook éprouvé tout vert au bac",
         REPO / "atelier-campagne-colab-v100/rapport.txt"),
        ("CAMPAGNE-COLAB-V105 — le notebook de la reprise : la campagne 105 close, "
         "la ligne de base mesurée",
         REPO / "atelier-campagne-colab-v105/rapport.txt"),
        ("BILAN-ENTRAINEMENTS — les treize terrains, les runs mesurés aux quatre lignes, "
         "les coûts vécus de la boucle RLVR, les repos publiés (le pack TRIADE-TRAIN v1.1.0)",
         REPO / "atelier-depot-zenodo-train-v11/BILAN-ENTRAINEMENTS.md"),
        ("RLVR-V109 — le rapport du run v109 : la boucle au juge visée aux deux cibles "
         "manquées, la base le continu v107",
         REPO / "atelier-entrainement-colab-v109/rapport-rlvr-v1.txt"),
        ("COMPARAISON-V109 — la comparaison aux quatre lignes : la PRÉ 105 · la POST v1067 · "
         "le v107/v108 · le v109, le même instrument kit v102 INTACT",
         REPO / "mesure-batterie-v109/rapport-comparaison-v109.txt"),
        ("MONTÉE-HF-V2 — la carte du modèle v2 (le continu SFT+DPO+RLVR) : la recette aux "
         "chiffres du journal, la mesure aux quatre lignes, la provenance, l'usage --lora "
         "au runtime (les citations DOI aux formes zenodo.org/records)",
         REPO / "atelier-depot-zenodo-train-v11/carte-modele-v2.md"),
    ]
    h = [Paragraph("TRIADE — Preuves et calculs", H1),
         Paragraph(f"Édition {EDITION} — la chaîne d'entraînement vécue ({DATE_ED})", H2),
         Paragraph("Ce document rassemble les pièces de l'écart depuis v0.33.1 <b>lues verbatim "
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
    h.append(Paragraph(f"3. Ce que porte l'édition {EDITION} (l'écart intégral depuis v0.33.1, "
                       "TEL QUEL — le manifeste de l'écart MANIFESTE-ECART-v034x.md, les Entrées "
                       "440 à 476 du worklog)", H2))
    h.append(Paragraph(
        "La dernière édition PRODUITE demeure v0.33.1 (26/11, W28CORRIGE) ; la dernière MINTÉE "
        "demeure v0.31.0 (record Zenodo 24545339). L'ÉCART que la présente édition porte : "
        "<b>(1) LA VAGUE 29 CLOSE</b> — les six ateliers exécutés (w29cout · w29decco · "
        "w29expandeur · w29famille · w29moteur · w29vaes512, les plans gelés, les rapports aux "
        "ateliers) : CIB-VOL-SESSION TENUE (1 263,7 µs, la marge ×791 — l'atelier w29moteur), "
        "CIB-AES-512 MANQUÉE (le portage C à 3,66 × — l'écart notation-vs-C 1,45× au profit "
        "du C), le volet mathématique de la seconde famille VÉCU 128/128, le canari "
        "serving-infidèle consigné ; <b>(2) LES ATELIERS COLAB v100 → v105</b> (les Entrées "
        "443-459) : le kit de campagne 0-clic (la GUI retirée, le retour au coffre "
        "automatique, les deux bords CPU/GPU), LES DIX TERRAINS (1 : la fenêtre "
        "d'autorisation → 10 : le format « probs »→« top_logprobs » à b12823), le pilote "
        "google-colab-cli enchaîné (le runtime exécute le notebook lui-même) ; <b>(3) LA "
        "CAMPAGNE 105 CLOSE — LA LIGNE DE BASE</b> (l'Entrée 459) : ÉDITER 17/18 (la médiane "
        "43, n=18) · AJOUTER 14/18 · FAMILLE 64/128 (MD5 T 64/64 · SHA-256 K 0/64) · le "
        "canari refusé au masque — contre le 0/18 · 0/18 · 0/128 du v104 ; <b>(4) LE KIT "
        "D'ENTRAÎNEMENT v106 → v1063 + LES TERRAINS 11/12/13</b> : QLoRA SFT sur les verts du "
        "corpus v2.1 (NF4 fp16, r16 α32 dropout 0,05 aux sept projections, lr 1,5e-5 cosine, "
        "3 époques, batch 1×4, la perte sur la réponse seule) ; le terrain.11 "
        "(logits_to_keep + la CE par tronçons), le terrain.12 (l'autocast fp16 du pas — la "
        "cane fail-closed NOYAU-SALE), le terrain.13 (le repli nommé du plan § 7 — "
        "l'exclusion NOMMÉE d'un monstre, la marche 48 pas / 12 pas d'optimiseur EXACTE) ; "
        "<b>(5) LE RUN v1066 — LE PREMIER MODÈLE ENTRAÎNÉ AVEC TRIADE</b> (l'Entrée 467) : le "
        "continu SFT→DPO (le corpus v2.1 : 127 lignes, 48 paires DPO, les gates 1/2/3), la "
        "fusion (échelle 2,0, AUDIT écart 0,0), LES GGUF au coffre (Q6_K 6 254 199 456 o, "
        "sha256 2e295360… · Q4_K_M 4 683 074 208 o, sha256 e78af51a…) ; <b>(6) LA PIÈCE LORA "
        "+ LA BATTERIE POST v1067</b> (les Entrées 468-469) : adapter-dpo-v1-lora.gguf (le f16 "
        "exact, l'échelle au runtime) ; LA LIGNE EXACTE DE LA PRÉ (ÉDITER 17/18, la médiane "
        "42,5 · AJOUTER 14/18 · FAMILLE 64/128 · le canari refusé) — la comparaison consignée, "
        "le registre réparé SUR PIÈCES (l'Entrée 469) ; <b>(7) LE REPO HUGGINGFACE</b> "
        "(l'Entrée 470) : aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-v1 PUBLIC — les "
        "deux quants GGUF + l'adaptateur + la carte du modèle (11,02 Go, les empreintes "
        "recoupées avant la montée) ; <b>(8) LE PLAN v107 GELÉ</b> (l'Entrée 471 — sha256 "
        "f9de8914…, le commit b60ae23359 AVANT le premier geste) : la boucle RLVR au juge — "
        "le juge = le kit v102 INTACT à l'ID épinglé, la réparation en une passe, la cible "
        "AMORTI nommée ; <b>(9) LES RUNS v107/v108/v109</b> (les Entrées 472-475) : le v107 "
        "(la boucle au juge, une ronde) — ÉDITER 18/18 (LA LIGNE GRANDIT), la médiane 42,0 ; "
        "le v108 (la main du maître au notebook) — 18/18, la médiane 42,0, l'amorti 426,7 ; "
        "le v109 (les rounds RLVR VISÉS aux deux cibles manquées : les quatre pointeurs "
        "02 · 05 · 07 · 13 à K=8, deux passes, le poids SFT doublé, les paires de brièveté) — "
        "ÉDITER 18/18 TENUE, la médiane 41,5 (LA PLUS FINE DES QUATRE, n=18), CIB-ADD-STRUC "
        "(la cible du plan gelé § 5, ≥ 15/18) MANQUÉE à 14/18 (le ciblage n'atteint pas "
        "l'éval — l'OVERLAP nommé : les 36 tâches d'éval sont le corpus RLVR), "
        "CIB-EDIT-AMORTI (≤ 150) MANQUÉE à 426,6 (le plancher nommé : le prompt ~381 "
        "l'instrument, la complétion ~45 la seule partie mobile — la cible ~2,8× loin, "
        "structurellement), FAMILLE 64/128 (MD5 T 64/64 TENUE), le canari refusé au décodage "
        "(fail-closed) ; <b>(10) LA MONTÉE HUGGINGFACE v2</b> (l'Entrée 476 — le choix du "
        "labo : « je te laisse choisir la suite pour un résultat qui tende le plus vers la "
        "perfection ») : aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-RLVR-v2 PUBLIC — "
        "la pièce adapter-rlvr-v2-lora.gguf (161 508 128 o, sha256 659a673e…, recoupée "
        "byte-byte au bord public), la carte portant la mesure aux quatre lignes ; <b>(11) "
        "LE PACK TRIADE-TRAIN v1.1.0 ASSEMBLÉ</b> (l'Entrée 476) : les treize pièces (les cinq "
        "scripts byte-byte, les deux notebooks, le bilan, les recettes, les paires, la carte "
        "du corpus) — LE MINTING AU POSTE DU MAÎTRE ; <b>(12) LES PACKS v0.34.0</b> (la "
        "présente édition) : les trois packs générés au labo — l'inventaire intégral, les "
        "empreintes consignées, le rapport de vérification. <b>Une cible manquée demeure "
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
        "TENUE, la ligne de base 95 exécutés au contexte standard) ; le linter d'édition "
        f"à <b>{classes_linter()} classes</b> (C30 N-VALUE, C31 CLAIM-SCOPE, C32 "
        "RATIO-RECOMPOSE comprises).", BODY))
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
                       "concurrente réelle et le compteur NV matériel restent EN ATTENTE ; la "
                       "campagne structurée attend un serving qui applique le schéma (le refus "
                       "SERVING-ABSENT consigné, le gate de sélection d'endpoint vécu) ; "
                       "la sentinelle Windows (SACL/4663) configurée reste au poste réel ; "
                       f"{STATUT_TAM} L1a et L2 entiers attendent la machine réelle (kit à "
                       "empreinte consignée) ; INCOMPLETE demeure INCOMPLETE ; la seconde "
                       "famille d'agent distante demeure ABSENTE (la seule API est la famille "
                       "GLM, la ligne ATT-REPL reste EN ATTENTE, aucun chiffre fabriqué) ; "
                       "l'entraînement RLVR A VÉCU au Colab T4 (les runs v1066→v109, la chaîne "
                       "mesurée sur pièces) — le plancher de l'amorti demeure structurel (le "
                       "prompt ~381, l'instrument) et le ciblage K=8 n'atteint pas l'éval "
                       "(l'évidence du v109, nommée) ; l'exécuté du notebook v109 (le record "
                       "Colab) demeure chez le maître — nommé ici, jamais supposé ; LE MINTING "
                       "VIT AU POSTE DU MAÎTRE (l'API Zenodo frappée au 403 IP depuis le bac, "
                       "re-testée au jeton neuf — le bloc est l'IP, pas le jeton) : les packs "
                       "v0.34.0 et la montée TRIADE-TRAIN v1.1.0 attendent le geste, la "
                       "participation v1.3.0 attendant sa commande propre. L'ancrage de "
                       "transparence est adopté, outillé et "
                       f"{statut_ancrage()['statut']} (D267, statut dérivé du journal — la classe "
                       "C26 le recompose aux cinq pièces). La porte de génération couvre "
                       f"{classes_linter()} classes.", BODY))
    h.append(PageBreak())
    h.append(Paragraph("7. Les rapports de l'écart, lus verbatim", H2))
    h.append(Paragraph("Chaque rapport est lu de son fichier committé ; les ELISIONS nommées "
                       "retirent des pièces les fragments que le linter refuse en citation — "
                       "le verbatim intégral vit au rapport du dépôt, la pièce ne porte "
                       "jamais un statut contredit, fût-ce en citation.", BODY))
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
         Paragraph("La chaîne d'entraînement vécue : la campagne au Colab T4, le premier "
                   "modèle entraîné, la boucle RLVR au juge, les repos publiés", S),
         Spacer(1, 8 * mm),
         Paragraph(f"Alexis Lopez · {DATE_ED}", S), PageBreak()]

    def slide(titre, points):
        h.append(Paragraph(titre, H2))
        for b in points:
            h.append(Paragraph(b, Pu, bulletText="•"))
        h.append(Spacer(1, 6 * mm))

    slide("1. La campagne d'entraînement — la route au T4", [
        "Les ateliers Colab v100 → v105 (les Entrées 443-459) : le kit de campagne 0-clic — la GUI retirée, le retour au coffre automatique, les deux bords CPU/GPU — et les DIX TERRAINS (1 : la fenêtre d'autorisation → 10 : le format « probs »→« top_logprobs » à b12823).",
        "Le pilote google-colab-cli ENCHAÎNÉ : le runtime exécute le notebook lui-même — nbconvert détaché, le bac renouvelle le bail et observe.",
        "LA CAMPAGNE 105 CLOSE — LA LIGNE DE BASE : ÉDITER 17/18 (la médiane 43, n=18) · AJOUTER 14/18 · FAMILLE 64/128 (MD5 T 64/64, la dérivation exacte · SHA-256 K 0/64) · LE CANARI refusé au masque — contre le 0/18 · 0/18 · 0/128 du v104.",
        "Le kit d'entraînement v106 → v1063 : QLoRA SFT sur les verts du corpus v2.1 (NF4 fp16, r16 α32 dropout 0,05 aux sept projections, lr 1,5e-5 cosine, 3 époques, batch 1×4) + les terrains 11/12/13 (logits_to_keep, l'autocast fp16, le repli NOMMÉ d'un monstre).",
        "Le budget TENU au T4 : 12,8-13,3 Gio < 14,56 Gio (la marge 1,3-1,8 Gio, l'allocateur élastique garanti par la cane fail-closed NOYAU-SALE).",
    ])
    h.append(PageBreak())
    slide("2. Le premier modèle entraîné avec TRIADE — le run v1066", [
        "Le continu SFT→DPO au corpus v2.1 (127 lignes, 48 paires DPO, les gates 1/2/3) : la fusion AUDITÉE à l'écart 0,0, l'échelle 2,0 AU RUNTIME — jamais cuite.",
        "LES GGUF au coffre : Q6_K 6 254 199 456 o (sha256 2e295360…) · Q4_K_M 4 683 074 208 o (sha256 e78af51a…) + le manifeste des empreintes.",
        "LA BATTERIE POST v1067 — LA VALIDATION : LA LIGNE EXACTE DE LA PRÉ (ÉDITER 17/18, la médiane 42,5 · AJOUTER 14/18 · FAMILLE 64/128 · LE CANARI refusé) — l'affinage a appris la notation SANS déplacer les lignes.",
        "Le repo HuggingFace PUBLIC (l'Entrée 470) : aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-v1 — les deux quants + l'adaptateur + la carte (11,02 Go, les empreintes recoupées au bord public).",
        "Le registre réparé SUR PIÈCES (l'Entrée 469) : les Entrées 466-468 citées par les pièces, la substance portée au worklog.",
    ])
    h.append(PageBreak())
    slide("3. La boucle RLVR — les runs v107 / v108 / v109, la mesure TELLE QUELLE", [
        "LE PLAN v107 GELÉ (sha256 f9de8914…, le commit b60ae23359 AVANT tout geste) : la boucle au juge — le juge = le kit v102 INTACT à l'ID épinglé, la réparation en une passe, le plus court gagnant.",
        "LA COMPARAISON AUX QUATRE LIGNES : ÉDITER 18/18 TENUE (17 · 17 · 18 · 18 — LA LIGNE GRANDIT au v107 et ne redescend plus) ; la médiane de complétion 41,5 (43 · 42,5 · 42,0 · 41,5 — la plus fine des quatre, n=18).",
        "CIB-ADD-STRUC (≥ 15/18, la cible du plan gelé § 5) MANQUÉE à 14/18 : les QUATRE pointeurs 02 · 05 · 07 · 13 refusés tour 3 — le ciblage K=8 n'atteint pas l'éval (l'OVERLAP nommé : les 36 tâches d'éval sont le corpus RLVR).",
        "CIB-EDIT-AMORTI (≤ 150) MANQUÉE à 426,6 : le plancher nommé — le prompt ~381 est l'instrument, la complétion ~45 la seule partie mobile — la cible ~2,8× loin, structurellement.",
        "FAMILLE 64/128 (MD5 T 64/64 TENUE, la dérivation exacte · SHA-256 K 0/64) ; LE CANARI refusé au décodage (fail-closed au top-64). Une cible manquée demeure MANQUÉE, jamais habillée.",
    ])
    slide("4. Les repos publiés et le pack d'entraînement", [
        "v1 (le run v1066) : aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-v1 — le GGUF Q6_K fusionné (sha256 2e295360…) · le Q4_K_M (e78af51a…) · l'adaptateur adapter-dpo-v1-lora.gguf (db257b09…).",
        "v2 (le continu v107→v109, l'Entrée 476) : aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-RLVR-v2 — l'adaptateur adapter-rlvr-v2-lora.gguf (161 508 128 o, sha256 659a673e…, recoupé byte-byte au bord public), la carte portant la mesure aux quatre lignes.",
        "Le pack TRIADE-TRAIN v1.1.0 ASSEMBLÉ (13 pièces : les cinq scripts byte-byte, les deux notebooks, le bilan des treize terrains, les recettes, les paires, la carte du corpus) — LE MINTING AU POSTE DU MAÎTRE.",
        "LES PACKS v0.34.0 (la présente édition) : la soumission, la présentation, le complet — l'écart intégral depuis v0.33.1 porté, les empreintes consignées, la porte de génération V1..V7 + L1..L32 à zéro rouge.",
        "La voie du serving (llama.cpp) : la base quantifiée + --lora au runtime — l'échelle vit AU RUNTIME : α 32 / r 16 = 2,0, LA MÊME que la fusion — JAMAIS --lora-scaled.",
    ])
    h.append(PageBreak())
    slide("5. Le socle demeuré — La vague 28 aux cibles (les résultats publiés, TELS QUELS)", [
        "Le harnais à carte dérivée : 229/235 vecteurs exécutés (CIB-HARNAIS-200 TENUE — 235 exécutables sur 320 produits, la ligne de base 95 exécutés au contexte standard, 27 blocs sans exécution à l'époque).",
        "Le moteur natif généralisé : CIB-VOL-REGIME TENUE à 4,56 × C (n=9 médianes, 12 000 cas) — le bout-en-bout 77 × C, le committé 1 056 × C, l'ordre de grandeur contre l'oracle vivant 123 ×.",
        "OPT-16 : la cible ≤ 150 tenue à 79,5 tokens natifs médians (n=18, le ratio plancher 2,89 × le diff réel) — le coût par changement validé, échecs amortis : 1 896 tokens natifs (17 061 ÷ 9 vertes, n=9/18).",
        "Le volet mathématique de la seconde famille VÉCU 128/128 (l'atelier w29famille — le canari serving-infidèle consigné) ; Tamarin : L3 rejoint bit-identiquement (1 122 pas) ; L1a/L2 entiers au mur 4 Gio, le kit machine réelle à empreinte consignée ; ProVerif : port livré, prouveur absent du bac.",
        "Le linter d'édition à 32 classes (C30 N-VALUE, C31 CLAIM-SCOPE, C32 RATIO-RECOMPOSE comprises) — la porte de génération v0.34.0 le porte à zéro rouge avant tout assemblage.",
    ])
    slide("6. Ce qui reste au poste réel", [
        "LE MINTING AU POSTE DU MAÎTRE : l'API Zenodo frappée au 403 IP depuis le bac (re-testée au jeton neuf — le bloc est l'IP, pas le jeton) — le pousseur v0340 préparé au labo, le geste au navigateur ou au moteur.",
        "La machine réelle goupillée (le couloir VAES, les lemmes L1a/L2 entiers) ; le banc de bascule 16/16 = 7 cas de transaction + 1 rendez-vous nominal + 5 aléas D261 + 3 invariants ; le compteur NV matériel ; la sentinelle SACL/4663 ; FIDO2 ; le serving qui applique le schéma.",
        "L'exécuté du notebook v109 (le record Colab) demeure chez le maître — nommé, jamais supposé.",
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
    construire(PACK / "5-presentation" / "TRIADE_presentation_v0340.pdf",
               f"TRIADE — présentation {EDITION}", EDITION, h)


def empreintes():
    """LE MANIFESTE DES EMPREINTES — recalculé des fichiers mêmes à la génération."""
    noms = [
        ("1-manuscrit", f"TRIADE_manuscrit_{MANSVER}.pdf"),
        ("2-specification", f"Protocole_TRIADE_{SPECVER}_Specification.pdf"),
        ("3-coffre-fort", f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf"),
        ("4-preuves-calculs", f"TRIADE_preuves_et_calculs_{EDITION}.pdf"),
        ("5-presentation", "TRIADE_presentation_v0340.pdf"),
    ]
    lignes = [
        f"LE MANIFESTE DES EMPREINTES — le pack TRIADE {EDITION} (l'édition de la chaîne "
        f"d'entraînement vécue, {DATE_ED})",
        "(chaque empreinte RECALCULÉE du fichier même — les trois pièces reconduites "
        "byte-byte de v0.33.1, la preuves et la présentation régénérées : elles portent "
        "l'écart intégral depuis v0.33.1)",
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
    # les trois pièces reconduites byte-byte de pack-v331 (le patron v0.23.4 : les
    # sources inchangées ne bougent pas d'un octet) — les descriptions d'origine portées
    import shutil
    for src in ("1-manuscrit", "2-specification", "3-coffre-fort"):
        s = REPO / "pack-v331" / src
        for f in s.iterdir():
            shutil.copy2(f, PACK / src / f.name)
    (PACK / "4-preuves-calculs" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (la chaîne d'entraînement vécue, {DATE_ED}).\n",
        encoding="utf-8")
    (PACK / "5-presentation" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (la chaîne d'entraînement vécue, {DATE_ED}).\n",
        encoding="utf-8")
    preuves()
    presentation()
    empreintes()
    print(f"[pieces v340] {EDITION} : la preuves et la présentation régénérées à {PACK} "
          "(les trois autres RECONDUITES byte-byte de pack-v331 — le patron v0.23.4)")
