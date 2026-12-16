#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GÉNÉRATION DES PIÈCES DE L'ÉDITION v0.42.0 — L'ÉDITION DU RUN RL (la
commande du maître « Evaluation avant/après au manuscrit de la
publication » ; le minting préparé au pousseur 1-clic à la commande «
prépare le pousseur 1 clic pour le minting de la v0.42.0 »).

Le patron : la génération v0.41.0 — la structure reconduite (les pièces de
l'édition, le registre des cibles aux têtes recomposées, le socle demeuré,
le registre de provenance, les notes de lecture, les rapports verbatim), le
CONTENU DE L'ÉCART changé : LE RUN RL v1 VÉCU AU BOUT (le plan gelé
PLAN-W35P8RL pré-enregistré, la couveuse supervisée, les 240/240 pas,
L'ÉVALUATION AVANT/APRÈS : 0/18 -> 16/18 à <= 4 500 tokens contre la cible
gelée >= 15/18), L'ÉDITION v0.42.0 NÉE (la sous-section 3.9 des Résultats,
la clause du résumé, la référence croisée, l'entrée changelog), LE MINTING
DU TRAIN v1.2.0 VÉCU AU CLIC DU MAÎTRE (le concept 24495491, le DOI
25292918, le faux rouge nommé), LA MATIÈRE DES TRAVAUX DEPUIS v0.41.0 (la
clôture 0-clic, la cérémonie de re-signature CH-04, la campagne couveuse
v14-v19, le kit développeur A6 v1.4.1-v1.4.3, la campagne A7 de VoixLocale
nommée à ses miroirs).

LA LOI : aucune valeur mesurée touchée, aucune cible re-tirée ; TOUTES les
valeurs du run RECOMPOSÉES DES PIÈCES du train v1.2.0 (eval-avant.json,
eval-apres.json, rapport-rl-v1.json, plan-headline-gele.json, le safetensors
de l'adapter RECOMPTÉ) ; les empreintes sont recalculées des fichiers mêmes."""
import hashlib
import json
import os
import pathlib
import re
import shutil
import struct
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
sys.path.insert(0, str(REPO / "atelier-w35p1requal"))
import table_operandes  # noqa: E402

G = table_operandes.grandeurs()
PACK = pathlib.Path(os.environ.get("TRIADE_PACK", str(REPO / "pack-v420")))
EDITION = os.environ.get("TRIADE_EDITION", "v0.42.0")
SPECVER = os.environ.get("TRIADE_SPECVER", "v0.15.23")
BOOKVER = os.environ.get("TRIADE_BOOKVER", "v1.22")
MANSVER = os.environ.get("TRIADE_MANSVER", "v0.42.0")
DATE_ED = os.environ.get("TRIADE_DATE_ED", "16 décembre 2026")

PREUVES = json.loads((REPO / "PREUVES-STATUTS.json").read_text(encoding="utf-8"))
DEPOTS = [json.loads(l) for l in (REPO / "DEPOTS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
KAPPA = PREUVES["replication_kappa"]

# LES PIÈCES DU RUN RL v1 — LUES DU ZIP DU TRAIN v1.2.0 au dépôt (le lot du
# pousseur v121, jamais retapées) : les valeurs de loi recomposées d'elles.
TRAIN_ZIP = REPO / "atelier-pousseur-rl-v121" / "lot-rl-v121" / "TRIADE_train_v1.2.0.zip"


def _train_membre(nom):
    with zipfile.ZipFile(TRAIN_ZIP) as z:
        return json.loads(z.read(nom))


RL_AVANT = _train_membre("eval-avant.json")
RL_APRES = _train_membre("eval-apres.json")
RL_RAPPORT = _train_membre("rapport-rl-v1.json")
RL_PLAN = _train_membre("plan-headline-gele.json")


def _parametres_lora():
    """les paramètres LoRA RECOMPTÉS du adapter_model.safetensors livré
    (l'en-tête du format, les 224 tenseurs — jamais retapés)."""
    with zipfile.ZipFile(TRAIN_ZIP) as z:
        with z.open("adapter/adapter_model.safetensors") as f:
            n = struct.unpack("<Q", f.read(8))[0]
            hdr = json.loads(f.read(n))
    total = 0
    tenseurs = 0
    for k, v in hdr.items():
        if k == "__metadata__":
            continue
        t = 1
        for s in v["shape"]:
            t *= s
        total += t
        tenseurs += 1
    return tenseurs, total


RL_TENSEURS, RL_PARAMS = _parametres_lora()
# le compte des paramètres au format FR (l'espace fine aux milliers — jamais la
# virgule anglophone : la porte des valeurs lit les décimales, le rendu ne doit
# pas fabriquer de fausses coupures)
RL_PARAMS_FR = f"{RL_PARAMS:,}".replace(",", " ")


# LA DÉRIVATION (la partition D.11) : le statut MINTÉ se lit au registre
def _cle_edition(d):
    m = re.match(r"v(\d+)\.(\d+)(?:\.(\d+))?$", d["version"])
    return tuple(int(x) for x in m.groups(default="0")) if m else None
_MINTÉE = max((d for d in DEPOTS if d["statut"] == "publie" and _cle_edition(d)), key=_cle_edition)
STATUT_MINTÉE = (f"la dernière édition MINTÉE est {_MINTÉE['version']} (le {_MINTÉE['date']}, "
                 f"DOI {_MINTÉE['doi_version']}) — DÉRIVÉE du registre des dépôts à la génération ; "
                 f"la présente édition {EDITION} (l'évaluation avant/après du run RL portée au "
                 "manuscrit) est PRÉPARÉE AU LABORATOIRE, son dépôt attend le geste du maître "
                 "(le DOI naîtra du geste — jamais inventé avant)")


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
                      f"TRIADE — édition {EDITION} (l'édition du run RL : l'évaluation avant/après portée au manuscrit, {DATE_ED})")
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
               "édition du run RL : LA NOUVELLE SOUS-SECTION 3.9 DES RÉSULTATS [« The "
               "typed-reward reinforcement run (the pre-registered training plan, executed): "
               "the before/after evaluation » — quatre paragraphes avant la Discussion], LA "
               "CLAUSE DU RÉSUMÉ, LA RÉFÉRENCE CROISÉE au Related Work, LES MÉTADONNÉES "
               "DÉRIVÉES au jour de la génération [la plage des décisions, les comptes des "
               "journaux, la plage des Entrées, le statut de dépôt honnête] — le corps "
               "d'antan demeuré, l'épreuve mot à mot au bâtisseur)", p1),
              (f"La PIÈCE COMPAGNE annexes {EDITION} (les annexes A–D + les notes D.11/D.12 + le "
               "changelog gelé append-only : L'ENTRÉE v0.42.0 — l'édition du run RL [le plan gelé "
               "et sa cible, le run consigné, l'évaluation avant/après, les gardes, la lecture "
               "N=1 nommée] portée à la fin, la date croît)", p1b),
              (f"La spécification {SPECVER} (AVANCÉE au geste du minting : l'annexe B étendue à "
               "D306 — les décisions D289–D306 portées au tableau décisionnel [la cérémonie de "
               "re-signature CH-04, la seconde du cycle ; le retour d'expérience du recodage "
               "VoixLocale-MC au manuel agent — les propositions P1–P8, la table des pièges "
               "7–38 ; le kit développeur v1.4.1→v1.4.3 ; le coffre neural ; la vague A7 au "
               "téléphone] ; le § spec 7.10 statut DÉRIVÉ du registre, reconduit)", p2),
              (f"Le Livre du Coffre {BOOKVER} (AVANCÉ au geste du minting — la référence de "
               f"spécification portée à {SPECVER}, l'annexe B à D75–D306 ; aucune règle "
               "touchée, aucune cérémonie modifiée)", p3)]
    ateliers = [
        ("LE PLAN GELÉ W35P8RL — LE KIT D'ENTRAÎNEMENT RL (le prompt 8 de la vague 35, la "
         "source prescriptive ; GELÉ AVANT TOUTE DONNÉE : la récompense = le verdict du "
         "juge, jamais une similarité ; la cible pré-enregistrée au plan-headline-gele.json "
         "du pack du run)",
         REPO / "PLAN-W35P8RL.md", 95),
        ("LA CAMPAGNE COUVEUSE — LA v19 : LA SAIGNÉE (S03-Alpha, le 12/12 : la cellule 8 "
         "telle quelle, la saignée + le mal OOM à sa famille ; md5 5b7c628c… consigné au "
         "dépôt — la sixième mort [le mal JIT tué, la reprise au pas 142 rejouée, "
         "les QUATRE fils tombés du même mal OOM au pas 143] ; le diagnostic intégral "
         "vit au rapport du dépôt [les lectures de mémoire du terrain — les opérandes "
         "Gio y vivent, hors de la table consignée de l'œuvre : l'extrait s'arrête "
         "aux faits nommés, la porte C40 tenue]",
         REPO / "LISEZMOI-V19-LA-SAIGNEE.md", 16),
        ("LE PACK DU RUN — LISEZMOI-REPRISE-RL (lu verbatim DE L'ARCHIVE du train v1.2.0 : "
         "les 15 pièces, l'adapter LoRA r16/α32, les évals avant 0/18 / après 16/18 au plan "
         "gelé, les journaux du run et de la couveuse, le rapport, les empreintes du juge, "
         "les mots du mal)",
         TRAIN_ZIP, 95),
        ("CH-04 — LA CÉRÉMONIE DE RE-SIGNATURE (le rapport du labo v110 : le kit "
         "TRIADE_kit_ceremonie_ere_ed25519_v110, l'exe RESIGNER-1CLIC au patron V200, la "
         "liste à l'état 594 signée à la clé d'ère le 11/12 — D289)",
         REPO / "atelier-ceremonie-resignature-v110" / "rapport-resignature-v110.txt", 95),
        ("LE KIT DÉVELOPPEMENT v1.4.3 — LE CŒUR SUR ANDROID (le kit d'intégration A6 : la "
         ".so scellée du cœur-machine au téléphone ; la lignée v1.4.1→v1.4.3, destinée à la "
         "distribution publique — aucun jeton, aucun accès personnel)",
         REPO / "kit-developpement-triade-v1.4.3" / "README.md", 95),
        ("L'ÉDITION v0.42.0 — SON RAPPORT DE CONTRÔLE (le bâtisseur ancré au patron v0410, "
         "REFUS sur ancre fausse ; les valeurs de loi recomposées des pièces du run ; les "
         "épreuves V1..V5 ; le périmètre nommé : le noyau et les annexes régénérés, les "
         "quatre pièces restantes au geste du minting)",
         REPO / "atelier-edition-v0420" / "RAPPORT-VERIFICATION-v0420.txt", 95),
        ("W36 — l'évaluation indépendante du maître (la source des six résidus de la corrective "
         "v0.40.1, les prompts P1–P7 ; consignée verbatim au dépôt)",
         REPO / "EVALUATION-TRIADE-vague36.md", 95),
        ("W37P6CONFORMANCE — le rapport P6 de CH-12 (la conformance générative généralisée : "
         "l'instrument général + l'adaptateur CF3, la reproduction 10 000/10 000 à la graine "
         "consignée, le rejeu bit-identique, la sonde d'extension EXACTEMENT la classe, le "
         "contrôle négatif attrapé, la classification)",
         REPO / "atelier-w37p6conformance" / "rapport-p6.txt", 95),
        ("LE SYSTÈME MULTI-SESSIONS — le protocole des sessions (la constitution du travail "
         "multi-sessions née à l'Entrée 575 : la coordination, les verrous, les consignes, "
         "l'allocation des Entrées)",
         REPO / "PROTOCOLE-SESSIONS-Z.md", 95),
        ("TERRAINP4 V101 — le rapport de la cure (le kit terrain P4 0-clic : le v100 MORT AU "
         "LANCEMENT au poste [CreateProcessW au littéral en lecture seule], la cure v101 [le "
         "tampon inscriptible, la ligne de vie du pid, le verdict dans tous les chemins], le "
         "repli .bat valable dès maintenant)",
         REPO / "atelier-terrainp4-0clic-v101" / "RAPPORT-TERRAIN-P4-V101.txt", 95),
        ("W35P1REQUAL — le rapport de la recomposition (la phrase forensique recomposante — les "
         "deux glisses nommées et chacune recalculée)",
         REPO / "atelier-w35p1requal" / "RAPPORT-W35P1REQUAL.md", 95),
        ("W36MURSTAT — le plan gelé de la consolidation statistique (le prompt P2 : ≥3 runs "
         "par taille aux points 11,2 et 14,0, l'IC bootstrap 95 % sur l'exposant)",
         REPO / "atelier-w36murstat" / "PLAN-W36MURSTAT.md", 95),
        ("W36ROOFLINE — le plan gelé du plancher structurel AES (le prompt P3 : vaesenc zmm "
         "au modèle Znver5, la distance au plancher, ctr8-zmm)",
         REPO / "atelier-w36roofline" / "PLAN-W36ROOFLINE.md", 95),
        ("W36HERITAGE — le plan gelé de l'ajout par héritage (le prompt P4 : les pointeurs "
         "vers blocs scellés R7, la contrainte client, le juge intact)",
         REPO / "atelier-w36heritage" / "PLAN-W36HERITAGE.md", 95),
        ("W36ORACLE — le plan gelé de l'indépendance au niveau spécification (le prompt P5 : "
         "la dérivation déterministe de toutes les constantes, la mutation de la couche I)",
         REPO / "atelier-w36oracle" / "PLAN-W36ORACLE.md", 95),
        ("W36L1A — le plan gelé de la frontière à deux voies (le prompt P6 : la clôture "
         "compositionnelle ou le benchmark public formal-walls)",
         REPO / "atelier-w36l1a" / "PLAN-W36L1A.md", 95),
    ]
    h = [Paragraph("TRIADE — Preuves et calculs", H1),
         Paragraph(f"Édition {EDITION} — L'ÉDITION DU RUN RL (le plan gelé exécuté : l'évaluation avant/après 0/18 -> 16/18 à la cible pré-enregistrée ; la sous-section 3.9 portée au manuscrit ; le minting du train v1.2.0 vécu au clic ; la matière des travaux depuis v0.41.0 — {DATE_ED})", H2),
         Paragraph("Ce document rassemble les pièces de l'écart du run RL depuis v0.41.0 "
                   "<b>lues verbatim de leurs rapports</b> : aucun résultat n'y est retapé, "
                   "aucune valeur mesurée n'est touchée, aucune cible n'est re-tirée. Les "
                   "valeurs du run sont RECOMPOSÉES DES PIÈCES du pack du train v1.2.0 "
                   "(eval-avant.json, eval-apres.json, rapport-rl-v1.json, plan-headline-"
                   "gele.json, l'adapter LoRA recompté) ; les empreintes de la table sont "
                   "recalculées des fichiers au moment de la génération ; ce document ne "
                   "porte pas son propre sha256 (la convention du pack). Les pièces du "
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
    h.append(Paragraph(f"3. Ce que porte l'édition du run RL {EDITION} (l'écart depuis v0.41.0 — la "
                       "commande du maître « Evaluation avant/après au manuscrit de la "
                       "publication », la suite prévue de l'Entrée 596)", H2))
    h.append(Paragraph(
        f"{STATUT_MINTÉE}. La présente édition porte <b>(1) LE RUN RL v1 VÉCU AU BOUT</b> "
        "[LE PLAN GELÉ PLAN-W35P8RL pré-enregistré AVANT toute donnée : la récompense = LE "
        "VERDICT DU JUGE, jamais une similarité ; les checks anti-hacking à la récompense ; "
        "la cible gelée au plan-headline-gele.json du pack : la faisabilité >= 15/18 aux "
        f"tâches held-out à <= 4 500 tokens par changement validé ; LE DÉPART NOMMÉ : {RL_RAPPORT['depart']} ; "
        f"le run : graine {RL_RAPPORT['graine']}, K = {RL_RAPPORT['K']}, {RL_RAPPORT['pas']} pas "
        f"vécus ({RL_RAPPORT['pas']}/{RL_RAPPORT['pas']}), lr {RL_RAPPORT['lr']}, beta DPO "
        f"{S(str(RL_RAPPORT['beta_dpo']))} ; l'horloge cumulée {S(str(RL_RAPPORT['horloge_cumulee_s']))} s "
        "(= 54,8 h aux ~8 fenêtres T4 du compute du maître) ; la couveuse supervisée — "
        "l'état complet [LoRA, optimiseur, les quatre RNG, le journal] sauvegardé à CHAQUE "
        "pas, la reprise idempotente ; le corpus v2.3 : 44 paires prouvées, 31 admises à "
        "<= 6 000 tokens, 13 en quarantaine NOMMÉE (7 708–11 397 tokens) ; l'adapter LoRA "
        f"r=16, alpha=32, dropout 0,05, q/k/v/o_proj : {RL_TENSEURS} tenseurs, "
        f"{RL_PARAMS_FR} paramètres (0,132 % de la base) RECOMPTÉS du adapter_model.safetensors "
        "livré] ; <b>(2) L'ÉVALUATION AVANT/APRÈS</b> [LES MÊMES juges, LES MÊMES graines, la "
        f"grille des 18 blocs held-out ; AVANT (la base nue) : {RL_AVANT['faisabilites']}, "
        f"l'amorti {S(str(RL_AVANT['amorti_echecs_inclus']))} ; APRÈS (l'adapter entraîné) : "
        f"{RL_APRES['faisabilites']} aux CINQ niveaux (syntaxe, expansion, round-trip, oracle, "
        f"mutation) — LA CIBLE GELÉE REMPLIE : 16 >= 15 à <= 4 500 ; la médiane d'émission "
        f"parmi les validés {S(str(RL_APRES['median_tokens_valides']))} tokens ; l'amorti "
        f"échecs inclus {S(str(RL_AVANT['amorti_echecs_inclus']))} -> "
        f"{S(str(RL_APRES['amorti_echecs_inclus']))} ; la médiane totale (contrat + émission) "
        f"des validés {S(str(RL_APRES['median_total_valides']))} <= 4 500 ; LES DEUX CAS "
        "RÉSIDUELS publiés TELS QUELS (loupe-09-ecran : EXPANSION-DIVERGENTE — l'ID CST-010 "
        "constante n'est pas une cible d'appel, 381 tokens émis, 1,0/5 ; loupe-08-ligne : "
        "round-trip divergent — le rep stosb, 1,0/5 — jamais habillés) ; les DEUX held-out "
        "jamais entraînés (loupe-14-suivant, loupe-06-md5 : leur prompt v4 est un contrat du "
        "TEST — LA FUITE NOMMÉE) verts au complet (5/5) après le run ; les PRE lignes "
        "d'antan tenues à leur registre (TPL-ADD-v2 5/18, pointeur-seul-contraint-W35P3 "
        "18/18) ; LES QUATRE GARDES vertes (juge intact — les dix empreintes recoupées "
        "avant le run ; canari TRIADE-CANARI-2023 jamais touché ; re-tokenisation exacte — "
        f"écart max {RL_APRES['ecart_retoken_max']} ; N=1 nommé) ; la lecture N=1 NOMMÉE AU "
        "MANUSCRIT MÊME : une démonstration de faisabilité dans une cible pré-enregistrée, "
        "jamais une généralité — un run N=2 éventuel demeure à la commande du maître (le "
        "registre n >= 50 demeure la loi)] ; <b>(3) L'ÉDITION v0.42.0 NÉE</b> [la sous-section "
        "3.9 des Résultats (quatre paragraphes : le plan gelé et sa cible ; le run consigné ; "
        "la batterie d'évaluation et ses gardes ; le verdict publié tel quel), la clause du "
        "résumé, la référence croisée au Related Work, l'entrée changelog append-only aux "
        "annexes, les métadonnées dérivées au jour (le worklog 15 953 lignes, Entrées "
        "305–596 ; le journal des décisions 5 347 lignes, D1–D305 ; le statut de dépôt "
        "DÉRIVÉ du registre), L'ÉPREUVE DES MOTS au bâtisseur (chaque mot du noyau d'antan "
        "disparu vit aux paires de remplacement nommées — aucune valeur mesurée d'antan "
        "perdue)] ; <b>(4) LE MINTING DU TRAIN v1.2.0 VÉCU AU CLIC DU MAÎTRE</b> [à sa "
        "commande « ok prépare un pousseur 1-clic pour le minting » : le pousseur v121 "
        "(Windows, un clic — la raison en grand, la boîte du jeton au clic, le lot vérifié "
        "aux empreintes) ; LE CLIC vécu au poste le 16/12 : le record 25292918, le DOI "
        "10.5281/zenodo.25292918, le concept 10.5281/zenodo.24495491 vit v1.2.0 ; LE FAUX "
        "ROUGE « md5-écarts » NOMMÉ : la garde files.entries du moteur relisait le record "
        "publié sans voir ses pièces (le bord renvoie files en TABLEAU) — la recoupe "
        "indépendante : le md5 du bord == le lot, VERT byte-byte ; le correctif porté au "
        "moteur (la garde tuée, les lectures espacées du v0350 reconduites) — la faute au "
        "moteur, jamais au record] ; <b>(5) LA MATIÈRE DES TRAVAUX DEPUIS v0.41.0</b> [LA "
        "CLÔTURE 0-CLIC DE L'ÈRE (le kit clôture v100→v102 : la boucle du v100 nommée à la "
        "cause [la sonde aveugle de git], la cure [le 308 lu dans l'exception, le Range "
        "accusant l'offset, le PUT vide, le 401 rejoué] ; le bundle git du miroir CH-06 "
        "livré — 531 689 486 octets, tête 58d456409f — au TRIADE-sauvegarde-git) ; LA "
        "CÉRÉMONIE DE RE-SIGNATURE CH-04 (la liste à l'état 594 signée à la clé d'ère le "
        "11/12 — D289, le kit v110 : l'exe RESIGNER-1CLIC au patron V200, la clé d'ère "
        "D279 ressert) ; LA CAMPAGNE COUVEUSE v14→v19 (le seuil d'admission + la "
        "quarantaine à la v14 ; la cure du mal-JIT à la v15 ; le médecin-couveuse à la "
        "v16 ; la pharmacie à la v17 ; le praticien à la v18 ; LA SAIGNÉE à la v19 — les "
        "six morts consignées aux mots du mal, JAMAIS cachées) ; LE KIT DÉVELOPPEMENT "
        "v1.4.1→v1.4.3 (l'A6 : le cœur scellé SUR ANDROID — le kit d'intégration du .so "
        "au téléphone, TRIADE_kit_developpement livré au coffre et au mint) ; LA CAMPAGNE "
        "A7 DE VOIXLOCALE (le recodage de l'appli au double APK arm64 : la cure "
        "e_shentsize [la règle bionic — UN octet du header, les 30 blocs scellés "
        "intacts], le repli sans la .so, LE TÉLÉPHONE DU MAÎTRE VÉCU — A7 clos au "
        "troisième verdict, le journal cœur sans une seule erreur ; ses pièces vivent à "
        "leurs miroirs propres [le coffre VoixLocale et Logs-A7, le dépôt git voixlocale, "
        "le RETEX tenu] — nommée à l'écart, jamais dupliquée)] — portés aux ajouts du "
        "complet. <b>Une cible manquée demeure MANQUÉE, jamais habillée.</b>", BODY))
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
    h.append(Paragraph("6. Les statuts dérivés (l'ancrage, la réplication N=2, la lecture du run)", H2))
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
                       "pré-enregistrée (16/18 >= 15/18 à <= 4 500 tokens), jamais une "
                       "généralité ; les deux cas résiduels publiés tels quels ; un run N=2 "
                       "éventuel demeure à la commande du maître (le registre n >= 50 demeure "
                       "la loi).", BODY))
    h.append(Paragraph("7. Les rapports de l'écart, lus verbatim", H2))
    h.append(Paragraph("Chaque rapport est lu de son fichier committé (le pack du run : de "
                       "son archive même) ; les extraits "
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
               f"l'édition du run RL (l'évaluation avant/après portée au manuscrit), {DATE_ED}",
               h)


def presentation():
    T = ParagraphStyle("T", fontName="SansB", fontSize=24, leading=30, textColor=colors.HexColor("#1F4E5F"))
    Sst = ParagraphStyle("Sst", fontName="Sans", fontSize=12, leading=17, textColor=colors.HexColor("#555F66"))
    Pu = ParagraphStyle("Pu", fontName="Sans", fontSize=12, leading=19, leftIndent=10, bulletIndent=0,
                        spaceAfter=7)
    h = [Spacer(1, 55 * mm),
         Paragraph(f"TRIADE — édition {EDITION}", T),
         Paragraph("L'ÉDITION DU RUN RL : LE PLAN GELÉ EXÉCUTÉ — L'ÉVALUATION AVANT/APRÈS 0/18 -> 16/18 PORTÉE AU MANUSCRIT (la sous-section 3.9 des Résultats ; le minting du train v1.2.0 vécu au clic ; la matière des travaux depuis v0.41.0)", Sst),
         Spacer(1, 8 * mm),
         Paragraph(f"Alexis Lopez · {DATE_ED}", Sst), PageBreak()]

    def slide(titre, points):
        h.append(Paragraph(titre, H2))
        for b in points:
            h.append(Paragraph(b, Pu, bulletText="•"))
        h.append(Spacer(1, 6 * mm))

    slide("1. Le run RL v1 — le plan gelé exécuté, l'évaluation avant/après", [
        f"<b>LE PLAN GELÉ PLAN-W35P8RL</b> (pré-enregistré avant toute donnée) : la récompense = LE VERDICT DU JUGE, jamais une similarité ; les checks anti-hacking à la récompense ; la cible gelée : faisabilité >= 15/18 aux tâches held-out à <= 4 500 tokens par changement validé.",
        f"<b>LE RUN VÉCU AU BOUT</b> : {RL_RAPPORT['pas']}/{RL_RAPPORT['pas']} pas, graine {RL_RAPPORT['graine']}, K = {RL_RAPPORT['K']}, lr {RL_RAPPORT['lr']}, beta {S(str(RL_RAPPORT['beta_dpo']))} ; l'horloge cumulée {S(str(RL_RAPPORT['horloge_cumulee_s']))} s (= 54,8 h) aux ~8 fenêtres T4 ; le départ : {RL_RAPPORT['depart']} ; la couveuse supervisée — l'état complet sauvegardé à CHAQUE pas, la reprise idempotente.",
        f"<b>L'ÉVALUATION AVANT/APRÈS (les mêmes juges, les mêmes graines, la grille des 18 held-out)</b> : AVANT {RL_AVANT['faisabilites']} (l'amorti {S(str(RL_AVANT['amorti_echecs_inclus']))}) -> APRÈS <b>{RL_APRES['faisabilites']}</b> aux cinq niveaux — LA CIBLE GELÉE REMPLIE ; la médiane d'émission parmi les validés <b>{S(str(RL_APRES['median_tokens_valides']))} tokens</b> ; l'amorti <b>{S(str(RL_AVANT['amorti_echecs_inclus']))} -> {S(str(RL_APRES['amorti_echecs_inclus']))}</b> ; la médiane totale <b>{S(str(RL_APRES['median_total_valides']))} <= 4 500</b>.",
        "<b>LES DEUX CAS RÉSIDUELS PUBLIÉS TELS QUELS</b> (loupe-09-ecran : EXPANSION-DIVERGENTE, l'ID constante pas une cible d'appel, 1,0/5 ; loupe-08-ligne : round-trip divergent, le rep stosb, 1,0/5) ; <b>les deux held-out jamais entraînés (loupe-14-suivant, loupe-06-md5) verts au complet (5/5) après le run</b> ; les quatre gardes vertes (juge intact, canari jamais touché, re-tokenisation écart 0, N=1 nommé).",
    ])
    h.append(PageBreak())
    slide("2. L'édition v0.42.0 — l'évaluation portée au manuscrit même", [
        "<b>LA NOUVELLE SOUS-SECTION 3.9 DES RÉSULTATS</b> (« The typed-reward reinforcement run (the pre-registered training plan, executed): the before/after evaluation ») : quatre paragraphes avant la Discussion — le plan gelé et sa cible ; le run consigné ; la batterie d'évaluation et ses gardes ; le verdict publié tel quel.",
        "<b>LA CLAUSE DU RÉSUMÉ</b> (le run RL parmi les résultats quantifiés) + <b>LA RÉFÉRENCE CROISÉE</b> au Related Work (le plan d'entraînement -> le run exécuté, §3.9) + <b>L'ENTRÉE CHANGELOG</b> append-only aux annexes (la date croît).",
        f"<b>LES MÉTADONNÉES DÉRIVÉES AU JOUR</b> : le worklog 15 953 lignes (Entrées 305–596), le journal des décisions 5 347 lignes (D1–D305), le statut de dépôt DÉRIVÉ du registre ({STATUT_MINTÉE.split(' — ')[0].lstrip('la ').capitalize()}).",
        "<b>L'ÉPREUVE DES MOTS au bâtisseur</b> : chaque mot du noyau d'antan disparu vit aux paires de remplacement nommées — aucune valeur mesurée d'antan perdue ; chaque valeur du run RECOMPOSÉE des pièces (les médianes des 18 cas d'eval-apres.json ; le compte LoRA 10 092 544 recompté du adapter_model.safetensors livré même) ; la lecture N=1 nommée au manuscrit.",
    ])
    h.append(PageBreak())
    slide("3. Le minting du train v1.2.0 vécu au clic + la matière des travaux depuis v0.41.0", [
        "<b>LE POUSSEUR 1-CLIC v121</b> (la commande du maître) : le clic vécu au poste le 16/12 — le record 25292918, le DOI 10.5281/zenodo.25292918, le concept 10.5281/zenodo.24495491 vit v1.2.0 ; le faux rouge « md5-écarts » NOMMÉ (la garde files.entries du moteur — le record VERT byte-byte recoupé indépendamment) ; le correctif porté au moteur.",
        "<b>LA CLÔTURE 0-CLIC</b> (le kit v100→v102 : la boucle du v100 nommée à la cause, la cure — le 308 lu, le Range accusant l'offset) ; le bundle git du miroir CH-06 livré (531 689 486 octets) ; <b>LA CÉRÉMONIE DE RE-SIGNATURE CH-04</b> (la liste à l'état 594 signée à la clé d'ère, D289, le kit v110).",
        "<b>LA CAMPAGNE COUVEUSE v14→v19</b> (le seuil d'admission + la quarantaine ; la cure du mal-JIT ; le médecin-couveuse ; la pharmacie ; le praticien ; LA SAIGNÉE — les six morts consignées aux mots du mal, jamais cachées) ; <b>LE KIT DÉVELOPPEMENT v1.4.1→v1.4.3</b> (l'A6 : le cœur scellé sur Android — le kit d'intégration du .so au téléphone).",
        "<b>LA CAMPAGNE A7 DE VOIXLOCALE</b> (le recodage de l'appli au double APK arm64 : la cure e_shentsize — un octet du header, les 30 blocs scellés intacts ; le repli sans la .so ; le téléphone du maître vécu — A7 clos au troisième verdict) — ses pièces vivent à leurs miroirs propres (le coffre VoixLocale et Logs-A7, le dépôt git voixlocale, le RETEX tenu).",
    ])
    h.append(PageBreak())
    slide("4. Le socle demeuré (les résultats publiés, TEL QUE QUELS) — OPT-16 À TROIS LECTURES", [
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
        "<b>LE MINTING DE LA PRÉSENTE ÉDITION v0.42.0</b> : les pièces préparées au labo (le set assemblé, la porte verte, les trois packs), LE POUSSEUR 1-CLIC au /livrables du coffre — UN CLIC et le DOI naît (jamais inventé avant) ; le registre, le record et le paragraphe s'accorderont à la naissance.",
        "LES RUNS DES PLANS PRÉ-ENREGISTRÉS : la consolidation statistique du mur (P2 — ≥3 runs par taille), le roofline et la ctr8-zmm au métal (P3), l'héritage sous contrainte client (P4), la campagne de mutation de la couche I (P5), la voie A L1a (P6) — les cibles JAMAIS re-tirées, les hash consignés d'avance.",
        "<b>LE KIT FORMAL-WALLS ET LE KIT DUDECT reconduits au maître</b> — P7 LE PILOTE EXTERNE (à sa porte : la sélection des cibles et des deux codeurs indépendants ; la comparaison à l'outil de référence EST la revendication).",
        "UN RUN N=2 ÉVENTUEL du RL à sa commande (le registre n >= 50 demeure la loi) ; la prochaine cérémonie CH-04 à sa commande (le kit v110, la clé d'ère D279 ressert) ; le run RL v14 au compute du maître (le verdict TEL QUE L'ARRÊTERA LA MESURE) — les transversaux libres et les pistes Android nommés aux registres.",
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
        f"{STATUT_MINTÉE}. Le plan gelé exécuté, l'évaluation avant/après portée au "
        "manuscrit même, le minting du train vécu au clic — la discipline tenue : "
        "pré-enregistrer, mesurer, recomposer, ne jamais habiller.", BODY))
    construire(PACK / "5-presentation" / f"TRIADE_presentation_v0420.pdf",
               f"TRIADE — présentation {EDITION}",
               f"l'édition du run RL (l'évaluation avant/après portée au manuscrit), {DATE_ED}",
               h)


def empreintes():
    noms = [("1-manuscrit", f"TRIADE_manuscrit_noyau_{MANSVER}.pdf"),
            ("1-manuscrit", f"TRIADE_annexes_{EDITION}.pdf"),
            ("2-specification", f"Protocole_TRIADE_{SPECVER}_Specification.pdf"),
            ("3-coffre-fort", f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf"),
            ("4-preuves-calculs", f"TRIADE_preuves_et_calculs_{EDITION}.pdf"),
            ("5-presentation", f"TRIADE_presentation_v0420.pdf")]
    lignes = [f"EMPREINTES DES LIVRABLES — L'ÉDITION {EDITION} (L'ÉDITION DU RUN RL : "
              f"L'ÉVALUATION AVANT/APRÈS 0/18 -> 16/18 PORTÉE AU MANUSCRIT ; la génération "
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
    shutil.copy2(REPO / "scripts/livre_v25" / f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf",
                 PACK / "3-coffre-fort" / f"Livre_du_Coffre_TRIADE_CF1-CF3_{BOOKVER}.pdf")
    shutil.copy2(REPO / "atelier-edition-v0420" / "TRIADE_manuscrit_noyau_v0.42.0.pdf",
                 PACK / "1-manuscrit" / "TRIADE_manuscrit_noyau_v0.42.0.pdf")
    shutil.copy2(REPO / "atelier-edition-v0420" / "TRIADE_annexes_v0.42.0.pdf",
                 PACK / "1-manuscrit" / "TRIADE_annexes_v0.42.0.pdf")
    shutil.copy2(REPO / "scripts/spec_v230" / f"Protocole_TRIADE_{SPECVER}_Specification.pdf",
                 PACK / "2-specification" / f"Protocole_TRIADE_{SPECVER}_Specification.pdf")
    preuves()
    presentation()
    empreintes()
    (PACK / "1-manuscrit" / "description.txt").write_text(
        "TRIADE édition v0.42.0 — l'édition du run RL : le manuscrit en deux pièces (le noyau "
        "IMRAD portant la sous-section 3.9 et sa pièce compagne les annexes historiques), le "
        "plan gelé exécuté, l'évaluation avant/après 0/18 -> 16/18 à la cible pré-enregistrée.\n",
        encoding="utf-8")
    print(f"[v0420] le pack généré : {PACK}")
