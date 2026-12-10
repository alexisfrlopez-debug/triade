#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE CORRECTIF DU NOTEBOOK BATTERIE v108 → v1081 (l'Entrée 474) : les
TROIS défauts nommés au run du 30/11 au matin, corrigés aux DEUX cellules qui
portent le tableau des trois lignes (LE RETOUR, cellule 27 · LE REPLI, cellule
29 — le même code, la même correction) :

  1 · LE PIÈGE D'APOSTROPHE — les clefs PRÉ/POST du dictionnaire LIGNES portent
      l'apostrophe DROITE (l'Entrée, U+0027) ; la ligne de la médiane les
      épelait à l'APOSTROPHE TYPOGRAPHIQUE (l’Entrée, U+2019) : KeyError, la
      cellule LE RETOUR À LA MAIN en mourut au run (la main du maître répara
      LE RETOUR même au Colab — le run survécut). Les clefs vivent désormais
      UNE SEULE FOIS en constantes CLE_PRE / CLE_POST : l'épellation double
      — la mère du piège — meurt.
  2 · LA LIGNE FAMILLE — le code lisait fa["identiques"] / fa["n_identiques"]
      (des clefs mortes : le registre v108 écrit identiques_128) : la ligne
      rendait « ? ». La clef vivante en premier, les mortes en repli.
  3 · L'AMORTI — le brut 426.72222222222223 s'affichait tel quel ; il
      s'affiche au français (426,7), la virgule au point.

Les markdown de tête (cellule 0) et de clôture (cellule 30) portent le nom du
correctif ; TOUT LE RESTE demeure BYTE-BYTE (les 27 autres cellules, les cinq
épingles, les métadonnées T4). LA PREUVE : le bloc 4 de chaque cellule
corrigée est EXÉCUTÉ au labo contre le VRAI registre du run v108 (tiré du zip
de preuves) — le tableau doit rendre 426,7 et le compte FAMILLE, jamais « ? »,
jamais de KeyError."""
import ast
import hashlib
import json
import pathlib
import tempfile

SOURCE = pathlib.Path("/home/z/my-project/download/Campagne-Colab-v108-BATTERIE-POST-MANUEL.ipynb")
CIBLE = pathlib.Path("/home/z/my-project/download/Campagne-Colab-v1081-BATTERIE-POST-MANUEL.ipynb")
REGISTRE_DU_RUN = pathlib.Path("/home/z/my-project/run-v108/preuves-campagne-20261130T102737Z.zip")

# --- les correctifs du code (appliqués AUX DEUX cellules 27 et 29) -----------
PATCHES = [
    # 1 · les clefs en constantes — le piège d'apostrophe ôté
    ('''# LES TROIS LIGNES CONSIGNÉES (jamais re-mesurées — la loi du plan gelé § 4)
LIGNES = {
    "PRE (la 105 close — l'Entrée 459)": {''',
     '''# LES TROIS LIGNES CONSIGNÉES (jamais re-mesurées — la loi du plan gelé § 4)
# v1081 (l'Entrée 474) — le piège d'apostrophe ôté : les clefs PRÉ/POST vivent
# UNE SEULE FOIS en constantes (l'apostrophe typographique l’Entrée U+2019
# contre la droite l'Entrée U+0027 tua la cellule au run v108 — KeyError ;
# l'épellation double, la mère du piège, meurt ici).
CLE_PRE = "PRE (la 105 close — l'Entrée 459)"
CLE_POST = "POST (le v1067 — l'Entrée 469)"
LIGNES = {
    CLE_PRE: {'''),
    ('''    "POST (le v1067 — l'Entrée 469)": {
        "editer_verts": 17, "editer_mediane": 42.5, "ajouter_verts": 14,''',
     '''    CLE_POST: {
        "editer_verts": 17, "editer_mediane": 42.5, "ajouter_verts": 14,'''),
    ('''    v0 = LIGNES["PRE (la 105 close — l'Entrée 459)"][cle]
    v1 = LIGNES["POST (le v1067 — l'Entrée 469)"][cle]''',
     '''    v0 = LIGNES[CLE_PRE][cle]
    v1 = LIGNES[CLE_POST][cle]'''),
    ('''lignes.append(f"{'  la médiane (jetons)':<22} {LIGNES['PRE (la 105 close — l’Entrée 459)']['editer_mediane']:>28} "
              f"{LIGNES['POST (le v1067 — l’Entrée 469)']['editer_mediane']:>28} "''',
     '''lignes.append(f"{'  la médiane (jetons)':<22} {LIGNES[CLE_PRE]['editer_mediane']:>28} "
              f"{LIGNES[CLE_POST]['editer_mediane']:>28} "'''),
    # 2 · la clef vivante de la ligne FAMILLE
    ('''f_ligne("FAMILLE identiques", "famille_identiques", fa.get("identiques", fa.get("n_identiques", "?")))''',
     '''famille_identiques = fa.get("identiques_128", fa.get("identiques", fa.get("n_identiques", "?")))
f_ligne("FAMILLE identiques", "famille_identiques", famille_identiques)'''),
    # 3 · l'amorti formaté au français
    ('''lignes.append(f"{'  l’amorti CIB-EDIT-AMORTI':<22} {'480,6 (la PRÉ)':>28} {'539,8':>28} "
              f"{str(ed.get('amorti_total_par_verte', '?')):>28}")''',
     '''amorti = ed.get('amorti_total_par_verte', '?')
amorti_txt = f"{amorti:.1f}".replace('.', ',') if isinstance(amorti, (int, float)) else str(amorti)
lignes.append(f"{'  l’amorti CIB-EDIT-AMORTI':<22} {'480,6 (la PRÉ)':>28} {'539,8':>28} "
              f"{amorti_txt:>28}")'''),
]

# --- les correctifs du markdown (la tête et la clôture) ----------------------
TITRE_VIEUX = "# TRIADE — LA BATTERIE POST-RLVR v108 À LA MAIN (le plan gelé § 6, chaîne 5)"
TITRE_NEUF = "# TRIADE — LA BATTERIE POST-RLVR v1081 À LA MAIN (le plan gelé § 6, chaîne 5)"

PARA_VIEUX = "La vague T4 du compte gratuit refusa l'allocation par API depuis 08:25Z (une vingtaine d'essais — le tireur logge chaque refus) ; la présente est **LA VOIE DU MAÎTRE** — la même chaîne que le pilote, courue à la main."
PARA_NEUF = PARA_VIEUX + """

**v1081 — le correctif du run v108 (l'Entrée 474).** Le run courut au matin du 30/11 : la mesure rendue, les pièces au /test du coffre — mais TROIS défauts nommés y vécurent, corrigés aux DEUX cellules qui portent le tableau (LE RETOUR · LE REPLI) : (1) **le piège d'apostrophe** — les clefs PRÉ/POST du dictionnaire portent l'apostrophe droite (`l'Entrée`, U+0027), la ligne de la médiane les épelait à la typographique (`l’Entrée`, U+2019) : `KeyError`, la cellule LE RETOUR À LA MAIN en mourut (la main du maître répara LE RETOUR même au Colab — le run survécut) — les clefs vivent désormais **UNE SEULE FOIS** en constantes `CLE_PRE`/`CLE_POST`, l'épellation double ne peut plus renaître ; (2) **la ligne FAMILLE** lisait une clef morte (`identiques`) — le registre écrit `identiques_128` : la ligne rendait « ? », elle rend le compte ; (3) **l'amorti** s'affichait brut (`426.72222222222223`) — il s'affiche au français (`426,7`). Le bloc 4 corrigé fut prouvé au labo contre le VRAI registre du run : le tableau rend le compte FAMILLE et l'amorti à la virgule."""

CLOTURE_VIEUX = "La consignation suit au labo : **l'Entrée 473** (le worklog, le push git, le miroir), puis la montée du modèle au repo HuggingFace (v2 — le continu) à la commande du maître."
CLOTURE_NEUF = "La consignation suit au labo : **l'Entrée 474** (le run v108 consigné — la mesure TELLE QUELLE, les cibles manquées nommées MANQUÉES ; le correctif v1081 livré au /livrables ; le worklog, le push git, le miroir), puis la montée du modèle au repo HuggingFace (v2 — le continu) à la commande du maître."


def applique(src, vieux, neuf):
    n = src.count(vieux)
    if n != 1:
        raise SystemExit(f"CORRECTIF-ROUGE : le vieux texte vit {n} fois (1 attendu) : {vieux[:70]!r}")
    return src.replace(vieux, neuf)


def source(cellule):
    s = "".join(cellule["source"])
    return s


def remonte(cellule, texte):
    cellule["source"] = texte.splitlines(keepends=True)


def main():
    nb = json.loads(SOURCE.read_text(encoding="utf-8"))

    # 1 · les correctifs du code aux cellules 27 (LE RETOUR) et 29 (LE REPLI)
    for i in (27, 29):
        s = source(nb["cells"][i])
        for vieux, neuf in PATCHES:
            s = applique(s, vieux, neuf)
        remonte(nb["cells"][i], s)
        print(f"[corrige] la cellule {i} : {len(PATCHES)} correctifs posés")

    # 2 · les markdown de tête et de clôture + LE NOM de la pièce aux métadonnées
    remonte(nb["cells"][0], applique(applique(source(nb["cells"][0]), TITRE_VIEUX, TITRE_NEUF), PARA_VIEUX, PARA_NEUF))
    remonte(nb["cells"][30], applique(source(nb["cells"][30]), CLOTURE_VIEUX, CLOTURE_NEUF))
    nom_vieux = nb["metadata"]["colab"]["name"]
    nb["metadata"]["colab"]["name"] = "Campagne-Colab-v1081-BATTERIE-POST-MANUEL.ipynb"
    print(f"[corrige] les markdown de tête (0) et de clôture (30) + le nom de la pièce ({nom_vieux} → v1081)")

    # 3 · les vérifications du bâti
    assert nb["metadata"]["colab"]["gpuType"] == "T4", "le gpuType doit demeurer T4"
    assert len(nb["cells"]) == 31, "31 cellules attendues"
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] != "code":
            continue
        s = source(c)
        if s.lstrip().startswith("%%writefile"):
            cible = s.lstrip().splitlines()[0].split()[-1]
            if cible.endswith(".sh"):
                continue                     # lanceur.sh : du bash, pas du python
            s = "\n".join(s.splitlines()[1:])
        try:
            ast.parse(s)
        except SyntaxError as e:
            raise SystemExit(f"BÂTI-ROUGE : la cellule {i} ne compile pas : {e}")
    print("[corrige] les 22 cellules code compilent (lanceur.sh excepté — du bash)")

    # 4 · le piège d'apostrophe mort : AUCUN accès LIGNES[ ne porte U+2019 ;
    #     la clefs vivent UNE FOIS (la constante, le dictionnaire la reprend)
    for i in (27, 29):
        s = source(nb["cells"][i])
        for ligne in s.splitlines():
            if "LIGNES[" in ligne and "’" in ligne:
                raise SystemExit(f"PIÈGE-VIVANT à la cellule {i} : {ligne[:90]!r}")
        if s.count('"PRE (la 105 close — ') != 1 or s.count('"POST (le v1067 — ') != 1:
            raise SystemExit(f"CLEF-MULTIPLE à la cellule {i} : l'épellation doit vivre UNE fois")
    print("[corrige] aucun accès LIGNES[ à l'apostrophe typographique ; les clefs épelées UNE fois par cellule")

    # 5 · LA PREUVE — le bloc 4 corrigé exécuté contre le VRAI registre du run
    import zipfile
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        with zipfile.ZipFile(REGISTRE_DU_RUN) as z:
            (td / "registre-campagne.json").write_bytes(z.read("registre-campagne.json"))
        for i in (27, 29):
            s = source(nb["cells"][i])
            fin_tete = s.index("def sha256f") if "def sha256f" in s else s.index("# 4 · LA COMPARAISON")
            tete = s[s.index("# LES TROIS LIGNES CONSIGNÉES"):fin_tete]
            marque = 'print("\\n" + texte)'
            bloc4 = s[s.index("# 4 · LA COMPARAISON"):s.index(marque) + len(marque)]
            comp = td / f"comparaison-cellule-{i}.txt"
            espace = {"json": json, "pathlib": pathlib, "DOS_KIT": td, "COMPARAISON": comp}
            exec(compile(tete + "\n\n" + bloc4, f"<cellule-{i}-bloc4>", "exec"), espace)
            rendu = comp.read_text(encoding="utf-8")
            if "426.72222222222223" in rendu or "?" in rendu.split("FAMILLE identiques")[-1][:100]:
                raise SystemExit(f"PREUVE-ROUGE (cellule {i}) : l'amorti brut ou le « ? » demeure")
            ligne_famille = [l for l in rendu.splitlines() if l.startswith("FAMILLE identiques")]
            ligne_amorti = [l for l in rendu.splitlines() if "l’amorti" in l]
            if not ligne_famille or not ligne_famille[0].rstrip().endswith("64"):
                raise SystemExit(f"PREUVE-ROUGE (cellule {i}) : la ligne FAMILLE ne rend pas 64 : {ligne_famille}")
            if not ligne_amorti or "426,7" not in ligne_amorti[0]:
                raise SystemExit(f"PREUVE-ROUGE (cellule {i}) : la ligne amorti ne rend pas 426,7 : {ligne_amorti}")
            print(f"[corrige] PREUVE (cellule {i}) : le tableau rend le compte FAMILLE 64 et l'amorti 426,7 — "
                  f"{' / '.join(l.strip() for l in rendu.splitlines() if l.startswith(('FAMILLE identiques', '  la médiane')))}")

    # 6 · TOUT LE RESTE BYTE-BYTE
    original = json.loads(SOURCE.read_text(encoding="utf-8"))
    changes = [i for i, (a, b) in enumerate(zip(original["cells"], nb["cells"]))
               if source(a) != source(b)]
    if changes != [0, 27, 29, 30]:
        raise SystemExit(f"ÉCART-ROUGE : les cellules changées {changes} ≠ [0, 27, 29, 30]")
    for i, (a, b) in enumerate(zip(original["cells"], nb["cells"])):
        if i not in changes:
            if source(a) != source(b):
                raise SystemExit(f"ÉCART-ROUGE : la cellule {i} diverge")
    meta_ref = json.loads(json.dumps(original["metadata"]))
    meta_ref["colab"]["name"] = "Campagne-Colab-v1081-BATTERIE-POST-MANUEL.ipynb"   # le nom : LE SEUL écart nommé
    if nb["metadata"] != meta_ref:
        raise SystemExit("ÉCART-ROUGE : les métadonnées divergent (outre le nom)")
    print(f"[corrige] TOUT LE RESTE byte-byte : seules les cellules {changes} changent, "
          "les métadonnées intactes (outre le nom v1081, nommé)")

    # 7 · la pièce posée (la mise en page du bâti d'origine : indent 1, UTF-8 cru)
    CIBLE.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    relu = CIBLE.read_bytes()
    json.loads(relu)                                        # un notebook JSON valide
    empreinte = hashlib.sha256(relu).hexdigest()
    print(f"[corrige] LA PIÈCE v1081 posée : {CIBLE.name} ({len(relu):,} o, sha256 {empreinte[:16]}…)")
    return empreinte, len(relu)


if __name__ == "__main__":
    main()
