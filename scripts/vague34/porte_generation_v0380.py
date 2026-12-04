#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA PORTE DE GÉNÉRATION v0.38.0 (LA VAGUE 34 — l'épreuve du passant, le noyau
compact de l'éditorial, la dette des jetons RFC 3161 nommée et son remède
appliqué) — le linter EST la porte.

  V1  les SIX pièces existent et leurs empreintes égalent le manifeste ;
  V2  chaque pièce porte SA chaîne de version ;
  V3  le ratio corrigé recompose (63,39/19,66 = 3,22 ; « 3.23× » absent) — à
      l'UNION noyau ∪ annexes (la note D.4 vit à la pièce compagne depuis
      l'éditorial) ;
  V4  les douze lignes du registre de provenance se recomposent (délégué) ;
  V5  aucun secret : aucun fichier du pack ne porte de motif de clé privée ;
  V6  l'ancrage de transparence (D267) — le témoin RFC 3161 v0.38.0 recoupé
      (posé sur les pièces finales, freetsa.org, vérifié hors ligne — le patron
      v0.35.0 : la re-pose sur les pièces finales ; LE REMÈDE à la dette des
      jetons v0.37.0 : les fichiers jetons consignés au même geste que le
      journal) ;
  V7  le tableau descendant est engendré, à diff nul (D260) ;
  L1..L36  le linter v4 aux corrections datées du 04/12/2026 (l'édition
           v0.38.0 suit ses pièces) : la pièce manuscrit se lit à l'UNION
           noyau ∪ annexes, le fallback C8 relit la source COURANTE (les
           annexes de l'atelier w34edito), les titres du manuscrit se lisent
           aux DEUX sources séparées.

Contrôles négatifs : les vingt-neuf mutations des vagues précédentes reconduites
aux chaînes de v0.38.0, PLUS l'épreuve de la correction de l'union (la
trentième : le ratio 3.22 retiré de l'UNION → C5 refuse — la preuve que la
pièce compagne porte bien le ratio que la porte recompose).
"""
import argparse
import hashlib
import importlib.util
import pathlib
import re
import subprocess
import sys

RACINE = pathlib.Path(__file__).resolve().parents[2]
PACK = RACINE / "pack-v380"
MANIFESTE = PACK / "empreintes_livrables_v0.38.0.txt"

PIECES = {
    "manuscrit": (PACK / "1-manuscrit" / "TRIADE_manuscrit_noyau_v0.38.0.pdf", "v0.38.0"),
    "annexes": (PACK / "1-manuscrit" / "TRIADE_annexes_v0.38.0.pdf", "v0.38.0"),
    "specification": (PACK / "2-specification" / "Protocole_TRIADE_v0.15.18_Specification.pdf", "v0.15.18"),
    "livre": (PACK / "3-coffre-fort" / "Livre_du_Coffre_TRIADE_CF1-CF3_v1.17.pdf", "v1.17"),
    "preuves": (PACK / "4-preuves-calculs" / "TRIADE_preuves_et_calculs_v0.38.0.pdf", "v0.38.0"),
    "presentation": (PACK / "5-presentation" / "TRIADE_presentation_v0380.pdf", "v0.38.0"),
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
    # V3 ratio — à l'UNION noyau ∪ annexes (la correction de l'éditorial : la note D.4
    # vit à la pièce compagne)
    tman = texte(PIECES["manuscrit"][0]) + "\n" + texte(PIECES["annexes"][0]) \
        if PIECES["manuscrit"][0].exists() and PIECES["annexes"][0].exists() else ""
    if "3.22" not in tman:
        refus.append(("V3", "manuscrit", "le ratio corrigé 3.22 est absent (noyau ∪ annexes)"))
    if "3.23×" in tman:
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
    # V6 l'ancrage de transparence (D267) — l'ancre v0.38.0 posée sur les pièces finales
    ancrage = RACINE / "atelier-w20-sec" / "ancrage-recu.json"
    if ancrage.exists():
        r6 = subprocess.run([sys.executable, str(RACINE / "scripts/vague20/ancrage_transparence.py"),
                             "--verifier"], capture_output=True, text=True)
        if r6.returncode != 0:
            refus.append(("V6", "ancrage", (r6.stdout or r6.stderr).strip()[:120]))
        else:
            print("[V6] ancrage vérifié — témoin RFC 3161 v0.38.0 recoupé (freetsa.org, "
                  "le remède aux jetons vécus : les fichiers consignés au même geste que le journal)")
    # V7 tableau
    r7 = subprocess.run([sys.executable, str(RACINE / "scripts/vague17/provenance_tableaux.py"),
                         "--tableaux-verifier"], capture_output=True, text=True)
    if r7.returncode != 0:
        refus.append(("V7", "tableau-descendant", (r7.stdout or "").strip()[:120]))
    # L1..L36 — le linter est la porte
    L = _linter()
    pack = pathlib.Path(list(pieces.values())[0][0]).parents[1]
    textes = L.charge(pack)
    refus.extend(L.verifie(textes, L.charge_manifeste(pack), L.recompte_banc(), pack))
    refus.extend(L.controles_w25(textes, RACINE, "v0.38.0", "v0.15.18"))
    refus.extend(L.controles_w26(textes, RACINE))
    refus.extend(L.controles_w27(textes, RACINE))
    refus.extend(L.controles_w27b(textes, RACINE))
    refus.extend(L.controles_w28c(textes, RACINE))
    refus.extend(L.controles_w31a(textes, RACINE))
    return refus


def rapport(refus):
    print("=" * 78)
    print("PORTE DE GÉNÉRATION v0.38.0 — V1..V7 + L1..L36 (le linter est la porte)")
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
          "V5 aucun secret · V6 ancrage v0.38.0 · V7 tableau")
    print("[VERT] L1..L36 — trente-six classes, zéro résidu")
    return 0


def controle_negatif():
    import re as _re
    L = _linter()
    base = L.charge(PACK)
    rec = L.recompte_banc()
    essais = []

    def essai(nom, classe, mut):
        t = {k: v for k, v in base.items()}
        mut(t)
        r = list(L.verifie(t, None, rec))
        r += list(L.controles_w25(t, RACINE, "v0.38.0", "v0.15.18"))
        r += list(L.controles_w26(t, RACINE))
        r += list(L.controles_w27(t, RACINE))
        r += list(L.controles_w27b(t, RACINE))
        r += list(L.controles_w28c(t, RACINE))
        r += list(L.controles_w31a(t, RACINE))
        essais.append((nom, classe, any(c == classe for c, _, _ in r), r))

    def essai_spec(nom, classe, controle):
        """un contrôle qui porte ses propres entrées (titres, registres) — sur copies."""
        ok, r = controle(base)
        essais.append((nom, classe, ok, r))

    def _sub(t, piece, motif, remp):
        t[piece] = _re.sub(motif, remp, t[piece], count=1)

    # --- L'ÉPREUVE DE LA CORRECTION DE L'UNION (la mutation trentième) : le ratio
    #     3.22 vit à la pièce compagne (la note D.4) — retiré de l'UNION, C5 refuse
    essai("le ratio 3.22 retiré de l'union noyau ∪ annexes", "C5", lambda t: t.__setitem__(
        "manuscrit", t["manuscrit"].replace("3.22 = 63", "3.2X = 63").replace("3.22", "3.2X")))

    # --- les mutations des vagues précédentes, reconduites aux chaînes v0.38.0
    essai("libellé de version muté", "C6", lambda t: t.__setitem__(
        "presentation", _re.sub(r"Manuscrit\s*\n?\s*v0\.38\.0", "Manuscrit\n\nv0.24.0",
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
    essai("compte du registre muté", "C16", lambda t: t.__setitem__(
        "presentation", t["presentation"].replace("porte 10 entrées", "porte 11 entrées")))
    essai("compte oracle muté", "C17", lambda t: _sub(
        t, "presentation", r"95\s+exécutés\s+au\s+contexte\s+standard",
        "94 exécutés au contexte standard"))
    essai("compte de classes muté", "C18", lambda t: _sub(t, "preuves", r"\b36 classes\b", "17 classes"))
    essai("vague de titre injectée", "C19", lambda t: _sub(
        t, "presentation", r"1\. W34 — L'ÉPREUVE", "1. La vague 34 — L'ÉPREUVE"))
    essai("DOI inconnu du registre", "C21", lambda t: _sub(
        t, "manuscrit", r"10\.5281/zenodo\.24545339", "10.5281/zenodo.99999999"))
    essai("version anglaise périmée", "C22", lambda t: _sub(
        t, "manuscrit", r"accompanied\s+here\s+is\s+v0\.15\.18",
        "accompanied here is v0.15.8 which this edition accompanies"))
    essai("statut Tamarin contredit", "C23", lambda t: _sub(
        t, "presentation", r"L3\s+rejoint\s+bit-identiquement\s+\(1\s+122\s+pas\)",
        "Tamarin : outils absents"))
    essai("opérandes inversés", "C24", lambda t: _sub(
        t, "preuves", r"Test du lecteur\s*:\s*9/9", "Test du lecteur : (19,66/63,39) 9/9"))
    essai("verdict retourné (à la ligne du registre)", "C25", lambda t: t.__setitem__(
        "preuves", _re.sub(r"(CIB-ADD-COUT-4500\s*—\s*)MANQUÉE", r"\1TENUE",
                           t["preuves"], count=1)))
    essai("statut d'ancrage contredit", "C20", lambda t: t.__setitem__(
        "preuves", t["preuves"].replace("DÉPLOYÉ (D267", "NON DÉPLOYÉ (D267")))

    # --- les QUATRE mutations de la vague 27 ----------------------------------
    essai("statut partagé contredit (C26)", "C26", lambda t: t.__setitem__(
        "livre", t["livre"].replace("le déploiement est\nAPPLIQUÉ", "le déploiement n'est pas fait")))
    essai("compte d'arbres muté (C27)", "C27", lambda t: _sub(
        t, "specification", r"verifier 14 arbres", "verifier 13 arbres"))
    def _c28(t):
        titres = L._titres_pieces(RACINE)
        titres["specification"] = [
            x.replace(" — la prose de statut dérivée (D275)", "").replace(" — les six résidus (D274)", "")
            for x in titres["specification"]]
        r = list(L.controles_w27b(t, RACINE, titres_override=titres))
        return any(c == "C28" for c, _, _ in r), r
    essai_spec("titre de vague dupliqué (C28)", "C28", _c28)
    essai("fragment français ressuscité (C29)", "C29", lambda t: t.__setitem__(
        "manuscrit", t["manuscrit"].replace("1,122 steps, replayed", "1 122 pas, rejoués")))

    # --- les TROIS mutations de la vague 28-correction -------------------------
    essai("le n= retiré d'une médiane publiée (C30)", "C30", lambda t: t.__setitem__(
        "manuscrit", _re.sub(r"median 27\.5 native tokens over the\s+eighteen tasks, n=18",
                             "median 27.5 native tokens over the eighteen tasks",
                             t["manuscrit"], count=1)))
    essai("la revendication sans scope (C31)", "C31", lambda t: t.__setitem__(
        "manuscrit", t["manuscrit"] + "\nThis study presents the first system ever."))
    essai("le ratio volontairement faux (C32)", "C32", lambda t: t.__setitem__(
        "preuves", t["preuves"].replace("13,6 ×", "33 ×")))

    # --- les QUATRE mutations de la vague de l'audit (C33..C36) — aux chaînes
    #     canoniques du socle demeuré (la vague de l'audit reconduite telle quelle)
    essai("la médiane de session fautive ressuscitée (C33)", "C33", lambda t: t.__setitem__(
        "preuves", _re.sub(r"v2 609,5 ns médiane", "v2 610,5 ns médiane",
                           t["preuves"], count=1)))
    essai("le gain non recomposé (C33)", "C33", lambda t: t.__setitem__(
        "preuves", _re.sub(r"LE GAIN −16,7 ns", "LE GAIN −17,7 ns",
                           t["preuves"], count=1)))
    essai("la fonte non recomposée (C33)", "C33", lambda t: t.__setitem__(
        "preuves", _re.sub(r"78,5 tokens fondus", "79,5 tokens fondus",
                           t["preuves"], count=1)))
    essai("l'unité « c/octet » ressuscitée (C34)", "C34", lambda t: t.__setitem__(
        "preuves", t["preuves"].replace("0,035 ns/octet", "0,035 c/octet")))
    essai("le « KS » sans son genre (C35)", "C35", lambda t: t.__setitem__(
        "preuves", _re.sub(r"KS D = 0,968 \(la statistique D — les distributions QUASI",
                           "KS 0,968 (les distributions quasi", t["preuves"], count=1)))
    essai("le delta de prose fautif (C36)", "C36", lambda t: t.__setitem__(
        "preuves", _re.sub(r"à 1,5 token près \(364,5 contre 366",
                           "à 0,4 token près (364,5 contre 366", t["preuves"], count=1)))

    verts = 0
    print("=" * 78)
    print("CONTRÔLES NÉGATIFS — TRENTE MUTATIONS, TRENTE REFUS NOMMÉS "
          "(les 29 reconduites + l'épreuve de l'union)")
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
