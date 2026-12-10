#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patcher_livre_v22.py — le Livre du Coffre v1.19 (né de v1.18 par copie) :
LA VAGUE 35 LA SUITE (l'édition de la requalification v0.40.0). La référence
à la spécification accompagnée PORTÉE à v0.15.20 (l'annexe B à D75–D278, la
requalification d'échelle D278) ; l'en-tête, le running header, le pdftitle,
la couverture et les métadonnées portés à v1.19. Chaque remplacement EST
ANCRÉ."""
import pathlib
import shutil

ICI = pathlib.Path(__file__).resolve().parent
SRC = ICI.parent / "livre_v21"
for f in [SRC / "main.tex", *SRC.glob("sec-*.tex"), SRC / "cover.html",
          SRC / "merge_cover.py", SRC / "chaine_cf.html", SRC / "chaine_cf.png"]:
    if f.exists():
        shutil.copy2(f, ICI / f.name)

M = (ICI / "main.tex").read_text(encoding="utf-8")
S1 = (ICI / "sec-1.tex").read_text(encoding="utf-8")
S5 = (ICI / "sec-5.tex").read_text(encoding="utf-8")
COUV = (ICI / "cover.html").read_text(encoding="utf-8")
FUSION = (ICI / "merge_cover.py").read_text(encoding="utf-8")
FAITS = []


def remplace(txt, ancien, nouveau, nom):
    if ancien not in txt:
        raise SystemExit(f"[v1.19] ANCRE INTROUVABLE — {nom}")
    if txt.count(ancien) != 1:
        raise SystemExit(f"[v1.19] ANCRE NON UNIQUE ({txt.count(ancien)}x) — {nom}")
    FAITS.append(nom)
    return txt.replace(ancien, nouveau)


M = remplace(M, "%  LE LIVRE DU COFFRE — TRIADE CF1 -> CF2 -> CF3 (v1.18, W35FRONTIERE)",
             "%  LE LIVRE DU COFFRE — TRIADE CF1 -> CF2 -> CF3 (v1.19, W35P1REQUAL)",
             "l'en-tête (v1.19)")
M = remplace(M, "%  v1.18 : la vague 35 portée (la référence à la spécification v0.15.19 —\n%  l'annexe B à D75–D276, la partition valeurs/statuts ; AUCUNE règle\n%  touchée, aucune cérémonie modifiée)",
             "%  v1.19 : la vague 35 la suite portée (la référence à la spécification\n%  v0.15.20 — l'annexe B à D75–D278, la requalification d'échelle D278 ;\n%  AUCUNE règle touchée, aucune cérémonie modifiée)",
             "la ligne de version (v1.19)")
M = remplace(M, "\\fancyhead[L]{\\small\\itshape Le Livre du Coffre — TRIADE CF1 → CF3 (v1.18)}",
             "\\fancyhead[L]{\\small\\itshape Le Livre du Coffre — TRIADE CF1 → CF3 (v1.19)}",
             "le running header (v1.19)")
M = remplace(M, "pdftitle={Le Livre du Coffre — TRIADE CF1 → CF2 → CF3 (v1.18)},",
             "pdftitle={Le Livre du Coffre — TRIADE CF1 → CF2 → CF3 (v1.19)},",
             "le pdftitle (v1.19)")
S1 = remplace(S1, "spécification (v1.18 : l'édition courante est la v0.15.19)",
              "spécification (v1.19 : l'édition courante est la v0.15.20)",
              "le §1 (v1.19, l'édition courante)")
S5 = remplace(S5, "sha-256 des modules, alignée sur l'annexe A de la spécification v0.15.19",
              "sha-256 des modules, alignée sur l'annexe A de la spécification v0.15.20",
              "le §5 (l'annexe A, 1re occurrence)")
S5 = remplace(S5, "l'annexe A de la spécification v0.15.19 (contenu canonique LF du dépôt).}",
              "l'annexe A de la spécification v0.15.20 (contenu canonique LF du dépôt).}",
              "le §5 (l'annexe A, 2e occurrence)")
COUV = remplace(COUV, '<div class="label">Document compl&eacute;mentaire &middot; Version 1.18</div>',
                '<div class="label">Document compl&eacute;mentaire &middot; Version 1.19</div>',
                "la couverture (Version 1.19)")
COUV = remplace(COUV, "(l'&eacute;dition courante v0.15.19)&nbsp;:",
                "(l'&eacute;dition courante v0.15.20)&nbsp;:",
                "la couverture (édition courante)")
COUV = remplace(COUV, "R&eacute;vision v1.18 (W35FRONTIERE)&nbsp;: la r&eacute;f&eacute;rence &agrave; la sp&eacute;cification v0.15.19 (l'annexe B des d&eacute;cisions &eacute;tendue &agrave; D75–D276, la partition valeurs/statuts, l'ordre des blocs r&eacute;par&eacute;) ; aucune r&egrave;gle touch&eacute;e, aucune c&eacute;r&eacute;monie modifi&eacute;e ; le s&eacute;questre 5/3 la garde active, la phrase hors d&eacute;p&ocirc;t (D223)",
                "R&eacute;vision v1.19 (W35P1REQUAL)&nbsp;: la r&eacute;f&eacute;rence &agrave; la sp&eacute;cification v0.15.20 (l'annexe B des d&eacute;cisions &eacute;tendue &agrave; D75–D278, la requalification d'&eacute;chelle D278 &mdash; la courbe du mur aux op&eacute;randes exacts, la classe C40) ; aucune r&egrave;gle touch&eacute;e, aucune c&eacute;r&eacute;monie modifi&eacute;e ; le s&eacute;questre 5/3 la garde active, la phrase hors d&eacute;p&ocirc;t (D223)",
                "la couverture (révision v1.19)")
COUV = remplace(COUV, "<span>S&eacute;rie TRIADE &middot; r&eacute;vision v1.18</span>",
                "<span>S&eacute;rie TRIADE &middot; r&eacute;vision v1.19</span>",
                "la couverture (pied v1.19)")
FUSION = remplace(FUSION, '"/Title": "Le Livre du Coffre — TRIADE CF1 → CF2 → CF3 (v1.18)",',
                  '"/Title": "Le Livre du Coffre — TRIADE CF1 → CF2 → CF3 (v1.19)",',
                  "les métadonnées de fusion (v1.19)")

(ICI / "main.tex").write_text(M, encoding="utf-8")
(ICI / "sec-1.tex").write_text(S1, encoding="utf-8")
(ICI / "sec-5.tex").write_text(S5, encoding="utf-8")
(ICI / "cover.html").write_text(COUV, encoding="utf-8")
(ICI / "merge_cover.py").write_text(FUSION, encoding="utf-8")
print(f"[v1.19] {len(FAITS)} remplacements ancrés :")
for f in FAITS:
    print(f"  - {f}")
