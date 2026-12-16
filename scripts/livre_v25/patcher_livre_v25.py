#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patcher_livre_v25.py — le Livre du Coffre v1.22 (né de v1.21 par copie) :
L'ÉDITION DU RUN RL v0.42.0. La référence à la spécification accompagnée
PORTÉE à v0.15.23 (l'annexe B à D75–D306 — les décisions D289–D306 : la
cérémonie de re-signature, le retour d'expérience du recodage au manuel
agent, le kit développeur v1.4.1→v1.4.3, le coffre neural, la vague A7 au
téléphone) ; l'en-tête, le running header, le pdftitle, la couverture et
les métadonnées portés à v1.22. Chaque remplacement EST ANCRÉ."""
import pathlib
import shutil
import subprocess

ICI = pathlib.Path(__file__).resolve().parent
SRC = ICI.parent / "livre_v24"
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
        raise SystemExit(f"[v1.22] ANCRE INTROUVABLE — {nom}")
    if txt.count(ancien) != 1:
        raise SystemExit(f"[v1.22] ANCRE NON UNIQUE ({txt.count(ancien)}x) — {nom}")
    FAITS.append(nom)
    return txt.replace(ancien, nouveau)


M = remplace(M, "%  LE LIVRE DU COFFRE — TRIADE CF1 -> CF2 -> CF3 (v1.21, EDITIONN2)",
             "%  LE LIVRE DU COFFRE — TRIADE CF1 -> CF2 -> CF3 (v1.22, EDITIONV0420)",
             "l'en-tête (v1.22)")
M = remplace(M, "%  v1.21 : l'édition N=2 portée (la référence à la spécification v0.15.22 —\n%  l'annexe B à D75–D288, les décisions D284–D288 de la reprise multi-sessions ;\n%  AUCUNE règle touchée, aucune cérémonie modifiée)",
             "%  v1.22 : l'édition du run RL portée (la référence à la spécification v0.15.23 —\n%  l'annexe B à D75–D306, les décisions D289–D306 de la cérémonie et du recodage ;\n%  AUCUNE règle touchée, aucune cérémonie modifiée)",
             "la ligne de version (v1.22)")
M = remplace(M, r"\fancyhead[L]{\small\itshape Le Livre du Coffre — TRIADE CF1 → CF3 (v1.21)}",
             r"\fancyhead[L]{\small\itshape Le Livre du Coffre — TRIADE CF1 → CF3 (v1.22)}",
             "le running header (v1.22)")
M = remplace(M, "pdftitle={Le Livre du Coffre — TRIADE CF1 → CF2 → CF3 (v1.21)},",
             "pdftitle={Le Livre du Coffre — TRIADE CF1 → CF2 → CF3 (v1.22)},",
             "le pdftitle (v1.22)")
S1 = remplace(S1, "spécification (v1.21 : l'édition courante est la v0.15.22)",
              "spécification (v1.22 : l'édition courante est la v0.15.23)",
              "le §1 (v1.22, l'édition courante)")
S5 = remplace(S5, "sha-256 des modules, alignée sur l'annexe A de la spécification v0.15.22",
              "sha-256 des modules, alignée sur l'annexe A de la spécification v0.15.23",
              "le §5 (l'annexe A, 1re occurrence)")
S5 = remplace(S5, "l'annexe A de la spécification v0.15.22 (contenu canonique LF du dépôt).}",
              "l'annexe A de la spécification v0.15.23 (contenu canonique LF du dépôt).}",
              "le §5 (l'annexe A, 2e occurrence)")
COUV = remplace(COUV, '<div class="label">Document compl&eacute;mentaire &middot; Version 1.21</div>',
                '<div class="label">Document compl&eacute;mentaire &middot; Version 1.22</div>',
                "la couverture (Version 1.22)")
COUV = remplace(COUV, "(l'&eacute;dition courante v0.15.22)&nbsp;:",
                "(l'&eacute;dition courante v0.15.23)&nbsp;:",
                "la couverture (édition courante)")
COUV = remplace(COUV, "R&eacute;vision v1.21 (EDITIONN2)&nbsp;: la r&eacute;f&eacute;rence &agrave; la sp&eacute;cification v0.15.22 (l'annexe B des d&eacute;cisions &eacute;tendue &agrave; D75&ndash;D288 &mdash; les d&eacute;cisions D284&ndash;D288 de la reprise multi-sessions port&eacute;es : la vague 37 d&eacute;busquage et la classe C43, le noyau transf&eacute;rable, la table corrig&eacute;e, la taxonomie g&eacute;n&eacute;rative, l'adjudication temps constant) ; aucune r&egrave;gle touch&eacute;e, aucune c&eacute;r&eacute;monie modifi&eacute;e ; le s&eacute;questre 5/3 la garde active, la phrase hors d&eacute;p&ocirc;t (D223)",
                "R&eacute;vision v1.22 (EDITIONV0420)&nbsp;: la r&eacute;f&eacute;rence &agrave; la sp&eacute;cification v0.15.23 (l'annexe B des d&eacute;cisions &eacute;tendue &agrave; D75&ndash;D306 &mdash; les d&eacute;cisions D289&ndash;D306 port&eacute;es : la c&eacute;r&eacute;monie de re-signature la seconde du cycle, le retour d'exp&eacute;rience du recodage VoixLocale-MC au manuel agent [les propositions P1&ndash;P8, la table des pi&egrave;ges 7&ndash;38], le kit d&eacute;veloppeur v1.4.1 &agrave; v1.4.3, le livret du coffre neural, la vague A7 au t&eacute;l&eacute;phone) ; aucune r&egrave;gle touch&eacute;e, aucune c&eacute;r&eacute;monie modifi&eacute;e ; le s&eacute;questre 5/3 la garde active, la phrase hors d&eacute;p&ocirc;t (D223)",
                "la couverture (révision v1.22)")
COUV = remplace(COUV, "<span>S&eacute;rie TRIADE &middot; r&eacute;vision v1.21</span>",
                "<span>S&eacute;rie TRIADE &middot; r&eacute;vision v1.22</span>",
                "la couverture (pied v1.22)")
FUSION = remplace(FUSION, '"/Title": "Le Livre du Coffre — TRIADE CF1 → CF2 → CF3 (v1.21)",',
                  '"/Title": "Le Livre du Coffre — TRIADE CF1 → CF2 → CF3 (v1.22)",',
                  "les métadonnées de fusion (v1.22)")

(ICI / "main.tex").write_text(M, encoding="utf-8")
(ICI / "sec-1.tex").write_text(S1, encoding="utf-8")
(ICI / "sec-5.tex").write_text(S5, encoding="utf-8")
(ICI / "cover.html").write_text(COUV, encoding="utf-8")
(ICI / "merge_cover.py").write_text(FUSION, encoding="utf-8")
print(f"[v1.22] {len(FAITS)} remplacements ancrés :")
for f in FAITS:
    print(f"  - {f}")

# ---------------------------------------------------------------------------
# LA CHAÎNE : le corps (tectonic) + la couverture (weasyprint) + la fusion
# ---------------------------------------------------------------------------
r = subprocess.run(["tectonic", "-X", "compile", "main.tex"], cwd=ICI,
                   capture_output=True, text=True, timeout=900)
if r.returncode != 0:
    print(r.stdout[-2000:], r.stderr[-2000:])
    raise SystemExit("[v1.22] la compilation du corps ÉCHOUA")
r = subprocess.run(["/home/z/.venv/bin/weasyprint", "cover.html", "cover.pdf"], cwd=ICI,
                   capture_output=True, text=True, timeout=300)
if r.returncode != 0:
    print(r.stdout[-1500:], r.stderr[-1500:])
    raise SystemExit("[v1.22] la couverture ÉCHOUA")
r = subprocess.run(["python3", "merge_cover.py"], cwd=ICI,
                   capture_output=True, text=True, timeout=300)
if r.returncode != 0:
    print(r.stdout[-1500:], r.stderr[-1500:])
    raise SystemExit("[v1.22] la fusion ÉCHOUA")
dst = ICI / "Livre_du_Coffre_TRIADE_CF1-CF3_v1.22.pdf"
shutil.copy2(ICI / "final.pdf", dst)
print(f"[v1.22] la pièce : {dst.name} {dst.stat().st_size} o")
