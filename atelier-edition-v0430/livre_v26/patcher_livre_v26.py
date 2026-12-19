#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patcher_livre_v26.py — le Livre du Coffre v1.23 (né de v1.22 par copie) :
LA MATIÈRE DE LA PROCHAINE ÉDITION (la commande du maître du 19/12/2026
« minting participation ok, go pour la suite + edition et corpus » — la
voie ÉDITION de l'inventaire : « la spécification v0.15.24, le Livre
v1.23, l'annexe B à D310 »). La référence à la spécification accompagnée
PORTÉE à v0.15.24 (l'annexe B à D75–D310 — les décisions D307–D310 : la
cérémonie de re-signature la troisième du cycle, le RETEX servant Triade
[la mère v0.4.13 aux propositions P30–P38], D309 l'arbitrage du chemin
d'implémentation, D310 le niveau de sécurité du coffre-fort au démarrage) ;
l'en-tête, le running header, le pdftitle, la couverture et les
métadonnées portés à v1.23. Chaque remplacement EST ANCRÉ."""
import pathlib
import shutil
import subprocess

ICI = pathlib.Path(__file__).resolve().parent
SRC = ICI.parent / "livre_v25"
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
        raise SystemExit(f"[v1.23] ANCRE INTROUVABLE — {nom}")
    if txt.count(ancien) != 1:
        raise SystemExit(f"[v1.23] ANCRE NON UNIQUE ({txt.count(ancien)}x) — {nom}")
    FAITS.append(nom)
    return txt.replace(ancien, nouveau)


M = remplace(M, "%  LE LIVRE DU COFFRE — TRIADE CF1 -> CF2 -> CF3 (v1.22, EDITIONV0420)",
             "%  LE LIVRE DU COFFRE — TRIADE CF1 -> CF2 -> CF3 (v1.23, EDITIONV0430)",
             "l'en-tête (v1.23)")
M = remplace(M, "%  v1.22 : l'édition du run RL portée (la référence à la spécification v0.15.23 —\n%  l'annexe B à D75–D306, les décisions D289–D306 de la cérémonie et du recodage ;\n%  AUCUNE règle touchée, aucune cérémonie modifiée)",
             "%  v1.23 : les deux portes du démarrage portées (la référence à la spécification v0.15.24 —\n%  l'annexe B à D75–D310, les décisions D307–D310 : la cérémonie la troisième du cycle,\n%  le RETEX servant Triade, D309 l'arbitrage du chemin d'implémentation, D310 le niveau\n%  de sécurité du coffre-fort ; AUCUNE règle touchée, aucune cérémonie modifiée)",
             "la ligne de version (v1.23)")
M = remplace(M, r"\fancyhead[L]{\small\itshape Le Livre du Coffre — TRIADE CF1 → CF3 (v1.22)}",
             r"\fancyhead[L]{\small\itshape Le Livre du Coffre — TRIADE CF1 → CF3 (v1.23)}",
             "le running header (v1.23)")
M = remplace(M, "pdftitle={Le Livre du Coffre — TRIADE CF1 → CF2 → CF3 (v1.22)},",
             "pdftitle={Le Livre du Coffre — TRIADE CF1 → CF2 → CF3 (v1.23)},",
             "le pdftitle (v1.23)")
S1 = remplace(S1, "spécification (v1.22 : l'édition courante est la v0.15.23)",
              "spécification (v1.23 : l'édition courante est la v0.15.24)",
              "le §1 (v1.23, l'édition courante)")
S5 = remplace(S5, "sha-256 des modules, alignée sur l'annexe A de la spécification v0.15.23",
              "sha-256 des modules, alignée sur l'annexe A de la spécification v0.15.24",
              "le §5 (l'annexe A, 1re occurrence)")
S5 = remplace(S5, "l'annexe A de la spécification v0.15.23 (contenu canonique LF du dépôt).}",
              "l'annexe A de la spécification v0.15.24 (contenu canonique LF du dépôt).}",
              "le §5 (l'annexe A, 2e occurrence)")
COUV = remplace(COUV, '<div class="label">Document compl&eacute;mentaire &middot; Version 1.22</div>',
                '<div class="label">Document compl&eacute;mentaire &middot; Version 1.23</div>',
                "la couverture (Version 1.23)")
COUV = remplace(COUV, "(l'&eacute;dition courante v0.15.23)&nbsp;:",
                "(l'&eacute;dition courante v0.15.24)&nbsp;:",
                "la couverture (édition courante)")
COUV = remplace(COUV, "R&eacute;vision v1.22 (EDITIONV0420)&nbsp;: la r&eacute;f&eacute;rence &agrave; la sp&eacute;cification v0.15.23 (l'annexe B des d&eacute;cisions &eacute;tendue &agrave; D75&ndash;D306 &mdash; les d&eacute;cisions D289&ndash;D306 port&eacute;es : la c&eacute;r&eacute;monie de re-signature la seconde du cycle, le retour d'exp&eacute;rience du recodage VoixLocale-MC au manuel agent [les propositions P1&ndash;P8, la table des pi&egrave;ges 7&ndash;38], le kit d&eacute;veloppeur v1.4.1 &agrave; v1.4.3, le livret du coffre neural, la vague A7 au t&eacute;l&eacute;phone) ;",
                "R&eacute;vision v1.23 (EDITIONV0430)&nbsp;: la r&eacute;f&eacute;rence &agrave; la sp&eacute;cification v0.15.24 (l'annexe B des d&eacute;cisions &eacute;tendue &agrave; D75&ndash;D310 &mdash; les d&eacute;cisions D307&ndash;D310 port&eacute;es : la c&eacute;r&eacute;monie de re-signature la troisi&egrave;me du cycle, le RETEX servant Triade [la m&egrave;re v0.4.13 aux propositions P30&ndash;P38], D309 l'arbitrage du chemin d'impl&eacute;mentation [langage machine ou autre, d&eacute;cid&eacute; contre la fonction objectif, l'agent propose et justifie, le d&eacute;veloppeur d&eacute;cide], D310 le niveau de s&eacute;curit&eacute; du coffre-fort au d&eacute;marrage [trois niveaux sugg&eacute;rables, le d&eacute;veloppeur d&eacute;cide toujours]) ;",
                "la couverture (révision v1.23)")
COUV = remplace(COUV, "<span>S&eacute;rie TRIADE &middot; r&eacute;vision v1.22</span>",
                "<span>S&eacute;rie TRIADE &middot; r&eacute;vision v1.23</span>",
                "la couverture (pied v1.23)")
FUSION = remplace(FUSION, '"/Title": "Le Livre du Coffre — TRIADE CF1 → CF2 → CF3 (v1.22)",',
                  '"/Title": "Le Livre du Coffre — TRIADE CF1 → CF2 → CF3 (v1.23)",',
                  "les métadonnées de fusion (v1.23)")

(ICI / "main.tex").write_text(M, encoding="utf-8")
(ICI / "sec-1.tex").write_text(S1, encoding="utf-8")
(ICI / "sec-5.tex").write_text(S5, encoding="utf-8")
(ICI / "cover.html").write_text(COUV, encoding="utf-8")
(ICI / "merge_cover.py").write_text(FUSION, encoding="utf-8")
print(f"[v1.23] {len(FAITS)} remplacements ancrés :")
for f in FAITS:
    print("  -", f)

# ---------------------------------------------------------------------------
# LA CHAÎNE : le corps (tectonic) + la couverture (weasyprint) + la fusion
# ---------------------------------------------------------------------------
r = subprocess.run(["tectonic", "-X", "compile", "main.tex"], cwd=ICI,
                   capture_output=True, text=True, timeout=900)
if r.returncode != 0:
    print(r.stdout[-2000:], r.stderr[-2000:])
    raise SystemExit("[v1.23] la compilation du corps ÉCHOUA")
r = subprocess.run(["/home/z/.venv/bin/weasyprint", "cover.html", "cover.pdf"], cwd=ICI,
                   capture_output=True, text=True, timeout=300)
if r.returncode != 0:
    print(r.stdout[-1500:], r.stderr[-1500:])
    raise SystemExit("[v1.23] la couverture ÉCHOUA")
r = subprocess.run(["python3", "merge_cover.py"], cwd=ICI,
                   capture_output=True, text=True, timeout=300)
if r.returncode != 0:
    print(r.stdout[-1500:], r.stderr[-1500:])
    raise SystemExit("[v1.23] la fusion ÉCHOUA")
dst = ICI / "Livre_du_Coffre_TRIADE_CF1-CF3_v1.23.pdf"
shutil.copy2(ICI / "final.pdf", dst)
print(f"[v1.23] la pièce : {dst.name} {dst.stat().st_size} o")
