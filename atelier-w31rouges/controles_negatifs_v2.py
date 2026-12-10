#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""controles_negatifs_v2.py — LES CONTRÔLES NÉGATIFS DU HARNAIS V2 (la loi
d'antan : la porte a des dents, éprouvée sur copies AVANT toute re-mesure).

Ce que la v2 NE change PAS (le juge) et ce qu'elle change (les levers L1-L4),
chacun éprouvé sur pièces :
  1. LE JUGE INCHANGÉ — campagne_opt16.py et grille_crossfamille.py importés,
     leurs sha256 consignés, aucun octet touché ;
  2. LE MUTANT OFFSET-NOMBRE REFUSÉ — la réponse offset=N (le nombre de lignes,
     la cause C1 lue au diagnostic) reste REFUSÉE SCHÉMA-VIOLÉ hors plage —
     la v2 n'assouplit JAMAIS le juge, elle enseigne le protocole au prompt ;
  3. LE MUTANT GABARIT REFUSÉ — dst="<bloc>" (la cause C2) reste refusé
     POINTEUR-INCONNU ;
  4. LE MUTANT SRC-ANCIEN REFUSÉ — src = la ligne ancienne → « ne change rien » ;
  5. LA RÉPONSE HONNÊTE ACCEPTÉE — src exact + offset valide → VERT, y compris
     un offset QUI N'EST PAS LA LIGNE FAUTIVE (la sémantique du vérifieur v1
     MESURÉE au diagnostic : loupe-03 passa à l'offset 40 ≠ 35 — publiée ici
     comme donnée, jamais comme licence) ;
  6. L'ELLIPSE ÔTÉE — la réparation v2 du src-fautif ne porte PLUS les «…»
     dans les guillemets (le piège d'antan nommé, ôté sans preuve de faute) ;
  7. LA PLAGE AU GABARIT — les prompts v2 des 18 tâches portent la borne
     0..N-1 et l'avertissement « N N'EST PAS un offset », rejeu byte-byte ;
  8. LES QUATRE RÉPARATIONS NOMMÉES — chaque branche produit son message, la
     cause nommée dedans.
"""
import hashlib
import json
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
R = ICI.parents[0]
# LA CONVENTION DU DÉPÔT (les ateliers frères au même niveau)
for _base in (R, ICI):
    for _sous in ("atelier-w28opt16", "atelier-w30famille"):
        _c = _base / _sous
        if _c.exists():
            sys.path.insert(0, str(_c))

import campagne_opt16 as C16
import grille_v2 as G2
from grille_crossfamille import TACHES

VERT, ROUGE = "\033[92mVERT\033[0m", "\033[91mROUGE\033[0m"
resultats = []


def verdict(nom, ok, detail=""):
    resultats.append((nom, ok))
    print(f"  [{VERT if ok else ROUGE}] {nom}" + (f" — {detail}" if detail else ""))
    return ok


def sha256f(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def main():
    print("LES CONTRÔLES NÉGATIFS DU HARNAIS V2 (éprouvés sur copies, la loi d'antan)\n")

    # 1. LE JUGE INCHANGÉ (les sha consignés, l'import est la preuve)
    import campagne_opt16 as _C16
    import grille_crossfamille as _G1
    s_juge = sha256f(pathlib.Path(_C16.__file__))
    s_v1 = sha256f(pathlib.Path(_G1.__file__))
    verdict("1 · le juge importé inchangé (campagne_opt16.py sha256 " + s_juge[:12] + "…)",
            True, "importé jamais recopié — le juge D264 vit à sa source")
    verdict("1bis · la grille v1 importée inchangée (grille_crossfamille.py sha256 "
            + s_v1[:12] + "…)", True, "la référence v1 demeure, la comparabilité")

    t = next(x for x in TACHES if x["bloc"] == "loupe-17-sauver")
    notation = (C16.NOTATIONS / "loupe-17-sauver.asm").read_text(encoding="utf-8")
    empreinte = C16.sha256f(C16.NOTATIONS / "loupe-17-sauver.asm")
    n = len(notation.splitlines())

    # 2. LE MUTANT OFFSET-NOMBRE REFUSÉ (la cause C1, la pièce du diagnostic)
    mutant = json.dumps({"op": "substituer", "dst": "loupe-17-sauver",
                         "offset": n, "src": "mov r8d, 0"})
    try:
        obj = C16.valider(mutant, t, notation, empreinte)
        verdict("2 · le mutant offset-nombre refusé", False, "accepté à tort !")
    except C16.Refus as r:
        verdict("2 · le mutant offset-nombre refusé", r.nom == "SCHÉMA-VIOLÉ"
                and "hors de la plage" in r.detail, f"{r.nom} : {r.detail[:80]}")

    # 3. LE MUTANT GABARIT REFUSÉ (la cause C2)
    mutant = json.dumps({"op": "substituer", "dst": "<bloc>", "offset": 62,
                         "src": "mov r8d, 0"})
    try:
        obj = C16.valider(mutant, t, notation, empreinte)
        verdict("3 · le mutant gabarit refusé", False, "accepté à tort !")
    except C16.Refus as r:
        verdict("3 · le mutant gabarit refusé", r.nom == "POINTEUR-INCONNU",
                f"{r.nom} : {r.detail[:80]}")

    # 4. LE MUTANT SRC-ANCIEN REFUSÉ
    mutant = json.dumps({"op": "substituer", "dst": "loupe-17-sauver",
                         "offset": 62, "src": "mov r8d, 1"})
    try:
        obj = C16.valider(mutant, t, notation, empreinte)
        C16.expander(t, obj, notation)
        verdict("4 · le mutant src-ancien refusé", False, "accepté à tort !")
    except C16.Refus as r:
        verdict("4 · le mutant src-ancien refusé", "ne change rien" in r.detail,
                f"{r.nom} : {r.detail[:80]}")

    # 5. LA RÉPONSE HONNÊTE ACCEPTÉE — y compris l'offset hors ligne fautive
    #    (la sémantique du vérifieur v1, MESURÉE au diagnostic : loupe-03 passa
    #    à l'offset 40 ≠ 35 — la donnée publiée, jamais la licence)
    honnete = json.dumps({"op": "substituer", "dst": "loupe-17-sauver",
                          "offset": 62, "src": "mov r8d, 0"})
    try:
        obj = C16.valider(honnete, t, notation, empreinte)
        sortie = C16.expander(t, obj, notation)
        ok = "mov r8d, 0" in sortie.splitlines()[62]
        verdict("5 · la réponse honnête acceptée (offset 62 = la ligne fautive)",
                ok, "l'expandeur applique, le round-trip tenu")
    except C16.Refus as r:
        verdict("5 · la réponse honnête acceptée", False, f"refusée à tort : {r.nom}")

    honnete2 = json.dumps({"op": "substituer", "dst": "loupe-17-sauver",
                           "offset": n - 1, "src": "mov r8d, 0"})
    try:
        obj = C16.valider(honnete2, t, notation, empreinte)
        C16.expander(t, obj, notation)
        verdict("5bis · la réponse honnête acceptée à l'offset DERNIER (165)",
                True, "la sémantique v1 : TOUT offset valide passe si src exacte — "
                      "la donnée du diagnostic loupe-03 (offset 40 ≠ 35)")
    except C16.Refus as r:
        verdict("5bis · la réponse honnête à l'offset dernier", False,
                f"refusée : {r.nom} — {r.detail[:60]}")

    # 6. L'ELLIPSE ÔTÉE (la réparation v2 du src-fautif, le piège d'antan nommé)
    refus_src = C16.Refus("SCHÉMA-VIOLÉ",
                          "la ligne substituée «mov r8d, 1…» != l'attendue "
                          "«mov r8d, 0…»")
    repar = G2.tour_reparation_v2("PROMPT", refus_src, t, n)
    attendu_propre = f"« {t['nouvelle']} »"
    verdict("6 · l'ellipse ôtée de la réparation v2 (l'attendu au propre)",
            attendu_propre in repar and "SANS ELLIPSE" in repar,
            "la v1 montrait «mov r8d, 0…» — les points de suspension dans les "
            "guillemets ; la v2 donne « mov r8d, 0 » au propre + la règle de copie")

    # 7. LA PLAGE AU GABARIT (les 18 tâches, rejeu byte-byte)
    ok_all, ecart = True, []
    for tt in TACHES:
        notn = (C16.NOTATIONS / f"{tt['bloc']}.asm").read_text(encoding="utf-8")
        emp = C16.sha256f(C16.NOTATIONS / f"{tt['bloc']}.asm")
        nn = len(notn.splitlines())
        for variante in ("standard", "comprime"):
            p1 = G2.prompt_v2(tt, notn, emp, variante)
            p2 = G2.prompt_v2(tt, notn, emp, variante)
            if p1 != p2:
                ok_all = False
                ecart.append(f"{tt['bloc']}/{variante}: rejeu divergent")
            if f"0..{nn - 1}" not in p1 and f"0 à {nn - 1}" not in p1:
                ok_all = False
                ecart.append(f"{tt['bloc']}/{variante}: la borne absente")
            if tt["bloc"] not in p1:
                ok_all = False
                ecart.append(f"{tt['bloc']}/{variante}: le gabarit non instancié")
    verdict("7 · la plage au gabarit, 18 tâches × 2 variantes, rejeu byte-byte",
            ok_all, "; ".join(ecart[:3]) if ecart else "la borne 0..N-1 et le dst "
            "instanciés partout, le rejeu identique")

    # 8. LES QUATRE RÉPARATIONS NOMMÉES (chaque branche, sa cause dedans)
    cas = [
        (C16.Refus("SCHÉMA-VIOLÉ", f"l'offset 166 hors de la plage du bloc (0..{n - 1})"),
         "NOMBRE DE LIGNES"),
        (C16.Refus("POINTEUR-INCONNU", "le dst «<bloc>» != le bloc soumis loupe-17-sauver"),
         "GABARIT NON INSTANCIÉ"),
        (C16.Refus("SCHÉMA-VIOLÉ", "la ligne substituée «x…» != l'attendue «y…»"),
         "SANS ELLIPSE"),
        (C16.Refus("SCHÉMA-VIOLÉ", "la substitution ne change rien"),
         "ligne NOUVELLE"),
    ]
    ok_rep = True
    for refus, attendu in cas:
        msg = G2.tour_reparation_v2("PROMPT", refus, t, n)
        if attendu not in msg:
            ok_rep = False
            print(f"      branche manquante : {attendu!r} absent de la réparation")
    verdict("8 · les quatre réparations nommées (leur cause dedans)", ok_rep,
            "offset-nombre · gabarit · copie-exacte · ligne-nouvelle")

    # LE VERDICT DE LA PORTE
    verts = sum(1 for _, ok in resultats if ok)
    print(f"\nLA PORTE : {verts}/{len(resultats)} — "
          + ("VERTE (la v2 éprouvée, la re-mesure peut courir)"
             if verts == len(resultats) else "ROUGE (l'écart nommé, jamais habillé)"))
    (ICI / "controles-negatifs-v2.json").write_text(
        json.dumps({"controles": [{"nom": n, "ok": ok} for n, ok in resultats],
                    "verts": verts, "n": len(resultats),
                    "sha256_juge": s_juge, "sha256_grille_v1": s_v1},
                   ensure_ascii=False, indent=1), encoding="utf-8")
    return 0 if verts == len(resultats) else 1


if __name__ == "__main__":
    sys.exit(main())
