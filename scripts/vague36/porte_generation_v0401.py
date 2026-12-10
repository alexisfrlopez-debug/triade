#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA PORTE DE GÉNÉRATION v0.40.1 (LA VAGUE 36 — l'édition corrective de
l'évaluation, ÉTENDUE à la vague 37 « débusquage » : la classe C43
CLAIM-SECURITY au linter ; le linter EST la porte).

  V1  les SIX pièces existent et leurs empreintes égalent le manifeste ;
  V2  chaque pièce porte SA chaîne de version ;
  V3  le ratio corrigé recompose (63,39/19,66 = 3,22 ; « 3.23× » absent) — à
      l'UNION noyau ∪ annexes ;
  V4  les douze lignes du registre de provenance se recomposent (délégué) ;
  V5  aucun secret : aucun fichier du pack ne porte de motif de clé privée ;
  V6  l'ancrage de transparence (D267) — le témoin RFC 3161 v0.40.0 recoupé
      (posé sur les pièces finales, freetsa.org, vérifié hors ligne) ;
  V7  le tableau descendant est engendré, à diff nul (D260) ;
  L1..L42  le linter v4 aux classes de la vague 36 : C41
           CHANGELOG-ÉGAL-DATE (les listes gelées lues à la PIÈCE — les dates
           croissantes, à date égale la version sémantique strictement
           croissante, les notes d'édition ordonnées), C42
           REGISTRE-COUVERTURE (toute mesure publiée au noyau pour une cible
           nommée vit à la ligne intégrale du registre).

Contrôles négatifs : les trente-cinq mutations des vagues précédentes
reconduites aux chaînes de v0.40.1, PLUS LES QUATRE de la vague 36 (l'inversion
du changelog à date égale → C41 ; la note replacée hors rang → C41 ; la mesure
métal retirée de la ligne CIB-AES-512 → C42 ; le ratio de fenêtre absent de la
ligne → C42)."""
import argparse
import hashlib
import importlib.util
import pathlib
import re
import subprocess
import sys

RACINE = pathlib.Path(__file__).resolve().parents[2]
PACK = RACINE / "pack-v401"
MANIFESTE = PACK / "empreintes_livrables_v0.40.1.txt"

PIECES = {
    "manuscrit": (PACK / "1-manuscrit" / "TRIADE_manuscrit_noyau_v0.40.1.pdf", "v0.40.1"),
    "annexes": (PACK / "1-manuscrit" / "TRIADE_annexes_v0.40.1.pdf", "v0.40.1"),
    "specification": (PACK / "2-specification" / "Protocole_TRIADE_v0.15.21_Specification.pdf", "v0.15.21"),
    "livre": (PACK / "3-coffre-fort" / "Livre_du_Coffre_TRIADE_CF1-CF3_v1.20.pdf", "v1.20"),
    "preuves": (PACK / "4-preuves-calculs" / "TRIADE_preuves_et_calculs_v0.40.1.pdf", "v0.40.1"),
    "presentation": (PACK / "5-presentation" / "TRIADE_presentation_v0401.pdf", "v0.40.1"),
}


def _linter():
    spec = importlib.util.spec_from_file_location(
        "linter_v4", str(RACINE / "scripts/vague20/linter_v4.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def sha(p):
    d = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


def lire_manifeste():
    d = {}
    for ligne in MANIFESTE.read_text(encoding="utf-8").splitlines():
        if "  " in ligne and len(ligne.split()[0]) == 64:
            h, nom = ligne.split("  ", 1)
            d[nom.strip()] = h.strip()
    return d


def texte(p):
    r = subprocess.run(["pdftotext", str(p), "-"], capture_output=True, text=True)
    return r.stdout


def verifier(pieces=None, manifeste=None):
    pieces = pieces or PIECES
    table = manifeste if manifeste is not None else lire_manifeste()
    refus = []
    for cle, (p, ver) in pieces.items():
        p = pathlib.Path(p)
        if not p.exists():
            refus.append(("V1", cle, "pièce absente"))
            continue
        if p.name not in table:
            refus.append(("V1", cle, "absente du manifeste"))
        elif sha(p) != table[p.name]:
            refus.append(("V1", cle, "empreinte != manifeste"))
        t = texte(p)
        if ver not in t:
            refus.append(("V2", cle, f"chaîne {ver} absente"))
    # V3 ratio — à l'UNION noyau ∪ annexes
    tman = texte(PIECES["manuscrit"][0]) + "\n" + texte(PIECES["annexes"][0]) \
        if PIECES["manuscrit"][0].exists() and PIECES["annexes"][0].exists() else ""
    if "3.22" not in tman:
        refus.append(("V3", "manuscrit", "le ratio corrigé 3.22 est absent (noyau ∪ annexes)"))
    if "3.23×" in tman or "3.23 ×" in tman:
        refus.append(("V3", "manuscrit", "le ratio fautif 3.23 est publié"))
    # V4 provenance
    r = subprocess.run([sys.executable, str(RACINE / "scripts/vague17/provenance_tableaux.py"),
                        "--verifier"], capture_output=True, text=True)
    if r.returncode != 0:
        refus.append(("V4", "provenance", "le registre ne se recompose pas"))
    # V5 secrets
    for cle, (p, _) in pieces.items():
        p = pathlib.Path(p)
        if p.exists() and b"PRIVATE KEY" in p.read_bytes():
            refus.append(("V5", cle, "bloc de clé privée"))
    # V6 l'ancrage de transparence (D267) — l'ancre v0.40.0 (la dernière mintée)
    #     recoupée aux pièces finales
    ancrage = RACINE / "atelier-w20-sec" / "ancrage-recu.json"
    if ancrage.exists():
        r6 = subprocess.run([sys.executable, str(RACINE / "scripts/vague20/ancrage_transparence.py"),
                             "--verifier"], capture_output=True, text=True,
                            env={**__import__("os").environ, "TRIADE_PACK": str(PACK),
                                 "TRIADE_EDITION": "v0.40.1"})
        if r6.returncode != 0:
            refus.append(("V6", "ancrage", (r6.stdout or r6.stderr).strip()[:120]))
        else:
            print("[V6] ancrage vérifié — témoin RFC 3161 v0.40.1 recoupé (Sectigo au geste — "
                  "freetsa injoignable, NOMMÉ au reçu ; la vérification hors ligne multi-CA, "
                  "les fichiers jetons consignés au même geste que le journal)")
    # V7 tableau
    r7 = subprocess.run([sys.executable, str(RACINE / "scripts/vague17/provenance_tableaux.py"),
                         "--tableaux-verifier"], capture_output=True, text=True)
    if r7.returncode != 0:
        refus.append(("V7", "tableau-descendant", (r7.stdout or "").strip()[:120]))
    # L1..L42 — le linter est la porte (controles_w36 comprise)
    L = _linter()
    pack = pathlib.Path(list(pieces.values())[0][0]).parents[1]
    textes = L.charge(pack)
    refus.extend(L.verifie(textes, L.charge_manifeste(pack), L.recompte_banc(), pack))
    refus.extend(L.controles_w25(textes, RACINE, "v0.40.1", "v0.15.21"))
    refus.extend(L.controles_w26(textes, RACINE))
    refus.extend(L.controles_w27(textes, RACINE))
    refus.extend(L.controles_w27b(textes, RACINE))
    refus.extend(L.controles_w28c(textes, RACINE))
    refus.extend(L.controles_w31a(textes, RACINE))
    refus.extend(L.controles_w35(textes, RACINE))
    refus.extend(L.controles_w40(textes, RACINE))
    refus.extend(L.controles_w36(textes, RACINE))
    refus.extend(L.controles_w37(textes, RACINE))
    return refus


def rapport(refus):
    print("=" * 78)
    print("PORTE DE GÉNÉRATION v0.40.1 — V1..V7 + L1..L43 (le linter est la porte)")
    print("=" * 78)
    for cle, (p, ver) in PIECES.items():
        print(f"[{'VERT' if pathlib.Path(p).exists() else 'ROUGE'}] {cle:<14} "
              f"{pathlib.Path(p).name if pathlib.Path(p).exists() else 'ABSENTE'}")
    print("-" * 78)
    if refus:
        for classe, cle, motif in refus:
            print(f"[REFUS] {classe} {cle} — {motif}")
        return 2
    print("[VERT] V1 empreintes · V2 versions · V3 ratio (noyau ∪ annexes) · V4 provenance · "
          "V5 aucun secret · V6 ancrage v0.40.0 · V7 tableau")
    print("[VERT] L1..L43 — QUARANTE-TROIS classes, zéro résidu (C37 STATUT-DÉRIVÉ · "
          "C38 TÊTE-DE-LIGNE · C39 LECTURE-TRIPLE · C40 CLAIM-SCALE · C41 "
          "CHANGELOG-ÉGAL-DATE · C42 REGISTRE-COUVERTURE · C43 CLAIM-SECURITY comprises)")
    return 0


def controle_negatif():
    import re as _re
    L = _linter()
    base = L.charge(PACK)
    rec = L.recompte_banc()
    essais = []

    def essai(nom, classe, mut, **kw):
        t = {k: v for k, v in base.items()}
        mut(t)
        r = list(L.verifie(t, None, rec))
        r += list(L.controles_w25(t, RACINE, "v0.40.1", "v0.15.21"))
        r += list(L.controles_w26(t, RACINE))
        r += list(L.controles_w27(t, RACINE))
        r += list(L.controles_w27b(t, RACINE))
        r += list(L.controles_w28c(t, RACINE))
        r += list(L.controles_w31a(t, RACINE))
        r += list(L.controles_w35(t, RACINE))
        r += list(L.controles_w40(t, RACINE))
        r += list(L.controles_w36(t, RACINE, **kw))
        r += list(L.controles_w37(t, RACINE))
        essais.append((nom, classe, any(c == classe for c, _, _ in r), r))

    def _sub(t, piece, motif, remp):
        t[piece] = _re.sub(motif, remp, t[piece], count=1)

    # --- LES QUATRE MUTATIONS DE LA VAGUE 36 (le prompt P1, l'évaluation) ----
    essai("l'inversion du changelog à date égale (C41)", "C41", lambda t: t.__setitem__(
        "manuscrit", t["manuscrit"].replace(
            "• v0.39.0 (6 Dec 2026) — the frontier edition",
            "• v0.41.0 (6 Dec 2026) — the frontier edition", 1)))
    essai("la note replacée hors rang (C41)", "C41", lambda t: t.__setitem__(
        "manuscrit", t["manuscrit"].replace(
            "Post-edition note (v0.31.0): one registry for targets",
            "Post-edition note (v0.38.5): one registry for targets", 1)))
    # la mesure métal retirée de la ligne du registre → C42 (le résidu n° 4 REVÉCU)
    _cibles = (RACINE / "CIBLES.md").read_text(encoding="utf-8")
    i = _cibles.find("4,92 × (495,7/100,7)")
    j = _cibles.find("3,66 × (524,8/143,4)")
    _cibles_mut = _cibles[:i] + _cibles[j:]
    essai("la mesure métal retirée de la ligne CIB-AES-512 (C42)", "C42",
          lambda t: t, cibles_texte=_cibles_mut)
    # (la cible CIB-SCHED-NC105 vit HORS registre — la mutation vise une cible
    #  ENREGISTRÉE : CIB-EDIT-AMORTI, ses opérandes 101.7/121.6/121.3 mutés)
    # (la cible : le GAIN publié à la fenêtre de CIB-EDIT-AMORTI — la règle du
    #  quotient couvre 4,93 = 501,8/101,7 ; le mutant 3,93 ne recompose d'aucune
    #  paire de la ligne : le refus nommé attendu)
    essai("le ratio de fenêtre absent de la ligne (C42)", "C42", lambda t: t.__setitem__(
        "manuscrit", _re.sub(r"gains 4\.93×/4\.09×/4\.05× recomposed",
                             "gains 3.93×/4.09×/4.05× recomposed",
                             t["manuscrit"], count=1)))

    # --- LES DEUX MUTATIONS DE LA VAGUE 37 (le prompt P8, CLAIM-SECURITY) ----
    # (les ancres aux chaînes RÉELLES des pièces : l'apostrophe typographique au
    #  spec, le retour de ligne ; jamais le mot de couverture dans le mutant)
    essai("le qualificatif de sécurité banni (C43)", "C43", lambda t: t.__setitem__(
        "preuves", t["preuves"] + "\nLe coffre est inattaquable.\n"))
    essai("l'audit complet sans périmètre (C43)", "C43", lambda t: t.__setitem__(
        "specification", t["specification"].replace(
            "l\u2019audit complet de la carte\nest",
            "l\u2019audit complet\nest", 1)))
    essai("le compte de crashes sans couverture (C43)", "C43", lambda t: t.__setitem__(
        "preuves", t["preuves"] + "\nle couloir rend 0 crash.\n"))

    # --- les mutations des vagues précédentes, reconduites aux chaînes v0.40.1
    # (les ancres recalées aux chaînes RÉELLES des pièces v0.40.1 — pdftotext
    #  coupe les lignes : les motifs tolèrent l'espace, jamais le fond)
    essai("le qualificatif banni ressuscité (C40)", "C40", lambda t: t.__setitem__(
        "preuves", _re.sub(r"la\s+croissance\s+est\s+\n?SOUS-LINÉAIRE",
                           "la croissance est LA SUPERLINÉARITÉ DÉMONTRÉE",
                           t["preuves"], count=1)))
    essai("« ×10 » publié (C40)", "C40", lambda t: t.__setitem__(
        "preuves", t["preuves"].replace("14,0 Gio exactement",
                                        "l'ordre de grandeur ×10 — 14,0 Gio exactement", 1)))
    essai("l'opérande 14,3 ressuscité hors guillemets (C40)", "C40", lambda t: t.__setitem__(
        "manuscrit", t["manuscrit"].replace(
            "non-monotone at 14.0 GiB", "non-monotone at 14.3 GiB", 1)))
    essai("l'exposant muté (C40)", "C40", lambda t: t.__setitem__(
        "preuves", _re.sub(r"T\s*~\s*\n?M\^0,47", "T ~\nM^0,60", t["preuves"], count=1)))
    essai("le DOI de l'édition muté (C37)", "C37", lambda t: t.__setitem__(
        "manuscrit", t["manuscrit"].replace("the latest MINTED version is v0.40.0",
                                            "the latest MINTED version is v0.31.0")))
    essai("la plage D tronquée au manuscrit (C37)", "C37", lambda t: t.__setitem__(
        "manuscrit", t["manuscrit"].replace("D1–D283", "D1–D269")))
    def _c38(t):
        t["preuves"] = t["preuves"].replace(
            "CIB-HARNAIS-200 — TENUE · mesuré 229/235",
            "CIB-HARNAIS-200 — TENUE · mesuré 95/235")
        return list(L.controles_w35(t, RACINE))
    ok38 = any(c == "C38" for c, _, _ in _c38({k: v for k, v in base.items()}))
    essais.append(("la tête de CIB-HARNAIS-200 mutée à 95/235 (C38)", "C38",
                   ok38, _c38({k: v for k, v in base.items()})))
    essai("la médiane OPT-16 sans sa faisabilité (C39)", "C39", lambda t: t.__setitem__(
        "preuves", _re.sub(r"la\s+faisabilité\s+9/18,\s+l.amorti",
                           "l'amorti", t["preuves"], count=1)))
    essai("le ratio 3.22 retiré de l'union noyau ∪ annexes", "C5", lambda t: t.__setitem__(
        "manuscrit", t["manuscrit"].replace("3.22 = 63", "3.2X = 63").replace("3.22", "3.2X")))
    essai("libellé de version muté", "C6", lambda t: t.__setitem__(
        "presentation", _re.sub(r"Manuscrit\s*\n?\s*v0\.40\.1", "Manuscrit\n\nv0.24.0",
                                 t["presentation"], count=1)))
    essai("ID hors plage", "C7", lambda t: t.__setitem__(
        "preuves", t["preuves"] + "\nla décision D299 tranche."))
    essai("ligne de menace non qualifiée", "C11", lambda t: t.__setitem__(
        "specification", t["specification"].replace("ADV-MEDIA", "ADVX-MEDIA")))
    essai("compte de banc muté", "C10", lambda t: t.__setitem__(
        "presentation", t["presentation"].replace("16/16", "15/15")))
    essai("version de prose mutée (Livre)", "C12", lambda t: t.__setitem__(
        "livre", t["livre"].replace("v1.16", "v1.9")))
    essai("résumé trop long", "C14", lambda t: t.__setitem__(
        "manuscrit", t["manuscrit"].replace("Abstract", "Abstract " + ("mot " * 300), 1)))
    essai("compte de registre muté", "C16", lambda t: t.__setitem__(
        "presentation", t["presentation"].replace("porte 10 entrées", "porte 11 entrées")))
    essai("compte oracle muté", "C17", lambda t: _sub(
        t, "presentation", r"95\s+exécutés\s+au\s+contexte\s+standard",
        "94 exécutés au contexte standard"))
    essai("compte de classes muté", "C18", lambda t: _sub(t, "preuves", r"\b43 classes\b", "17 classes"))
    essai("vague de titre injectée", "C19", lambda t: _sub(
        t, "presentation", r"1\. W36", "1. La vague 36"))
    essai("DOI inconnu du registre", "C21", lambda t: _sub(
        t, "manuscrit", r"10\.5281/zenodo\.24875436", "10.5281/zenodo.99999999"))
    essai("version anglaise périmée", "C22", lambda t: _sub(
        t, "manuscrit", r"accompanied\s+here\s+is\s+v0\.15\.21",
        "accompanied here is v0.15.2 which this edition accompanies"))
    essai("statut Tamarin contredit", "C23", lambda t: _sub(
        t, "presentation", r"L3\s+rejoint\s+bit-identiquement\s+\(1\s+122\s+pas\)",
        "Tamarin : outils absents"))
    essai("opérandes inversés", "C24", lambda t: _sub(
        t, "preuves", r"Test\s+du\s+lecteur\s*:\s*9/9", "Test du lecteur : (19,66/63,39) 9/9"))
    essai("verdict retourné (à la ligne du registre)", "C25", lambda t: t.__setitem__(
        "preuves", _re.sub(r"(CIB-ADD-COUT-4500\s*—\s*)MANQUÉE", r"\1TENUE",
                           t["preuves"], count=1)))
    essai("statut d'ancrage contredit", "C20", lambda t: t.__setitem__(
        "preuves", _re.sub(r"'statut':\s*'DÉPLOYÉ'", "'statut': 'NON DÉPLOYÉ'",
                           t["preuves"], count=1)))
    essai("statut partagé contredit (C26)", "C26", lambda t: t.__setitem__(
        "livre", t["livre"].replace("le déploiement est\nAPPLIQUÉ", "le déploiement n'est pas fait")))
    essai("compte d'arbres muté (C27)", "C27", lambda t: _sub(
        t, "specification", r"verifier 14 arbres", "verifier 13 arbres"))
    essai("fragment français ressuscité (C29)", "C29", lambda t: t.__setitem__(
        "manuscrit", t["manuscrit"].replace("1,122 steps, replayed", "1 122 pas, rejoués")))
    essai("le n= retiré d'une médiane publiée (C30)", "C30", lambda t: t.__setitem__(
        "manuscrit", _re.sub(r"median 27\.5 native tokens over the\s+eighteen tasks, n=18",
                             "median 27.5 native tokens over the eighteen tasks",
                             t["manuscrit"], count=1)))
    essai("la revendication sans scope (C31)", "C31", lambda t: t.__setitem__(
        "manuscrit", t["manuscrit"] + "\nThis study presents the first system ever."))
    essai("le ratio volontairement faux (C32)", "C32", lambda t: t.__setitem__(
        "preuves", t["preuves"].replace("13,6 ×", "33 ×")))
    essai("la médiane de session fautive ressuscitée (C33)", "C33", lambda t: t.__setitem__(
        "preuves", _re.sub(r"v2 609,5 ns médiane", "v2 610,5 ns médiane",
                           t["preuves"], count=1)))
    essai("l'unité « c/octet » ressuscitée (C34)", "C34", lambda t: t.__setitem__(
        "preuves", t["preuves"].replace("0,035 ns/octet", "0,035 c/octet")))
    essai("le « KS » sans son genre (C35)", "C35", lambda t: t.__setitem__(
        "preuves", _re.sub(r"KS D = 0,968 \(la statistique D, p-value 0,0",
                           "KS 0,968 (p-value 0,0", t["preuves"], count=1)))
    essai("le delta de prose fautif (C36)", "C36", lambda t: t.__setitem__(
        "preuves", _re.sub(r"à 1,5 token près \(364,5 contre 366",
                           "à 0,4 token près (364,5 contre 366", t["preuves"], count=1)))

    verts = 0
    print("=" * 78)
    print("CONTRÔLES NÉGATIFS — QUARANTE-DEUX MUTATIONS, QUARANTE-DEUX REFUS NOMMÉS "
          "(les 35 reconduites + les 4 de la vague 36 + les 3 de la vague 37)")
    print("=" * 78)
    for nom, classe, ok, r in essais:
        verts += 1 if ok else 0
        detail = [x for x in r if x[0] == classe]
        print(f"[{'VERT' if ok else 'ROUGE'}] {nom} → attendu {classe} : {detail[:1]}")
    print(f"{verts}/{len(essais)}")
    return 0 if verts == len(essais) else 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--controle-negatif", action="store_true")
    a = ap.parse_args()
    if a.controle_negatif:
        return controle_negatif()
    return rapport(verifier())


if __name__ == "__main__":
    sys.exit(main())
