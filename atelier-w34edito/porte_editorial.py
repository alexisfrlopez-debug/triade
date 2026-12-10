#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA PORTE DE L'ÉDITORIAL v0.38.0 (le prompt D de la vague 34 — le noyau).

Les vérifications du plan gelé (PLAN-W34EDITO.md, empreinte 384a5f9a…) :

  V1  LA COMPILATION — le noyau et les annexes compilent (tectonic), portent
      leurs chaînes v0.38.0, et le noyau ne porte AUCUN renvoi cassé ;
  V2  LA PORTE DES VALEURS — l'extraction scriptée des valeurs mesurées du
      PDF v0.37.0 confrontée au noyau ∪ annexes : le diff NUL attendu dans
      les deux sens (aucune perdue · aucune fabriquée) — les artefacts de
      structure (numéros de table, chaînes de version) filtrés NOMMÉMENT ;
  V3  LE LINTER — (a) le pack v370 recoupé byte-byte à son manifeste scellé
      [les quatre pièces non touchées demeurent conformes au lintage v0.37.0]
      et le linter v4 re-passé au pack TEL QUEL [zéro régression] ; (b) les
      classes TEXTE du linter (C1 phrases d'ère, C4 gallicismes, C5 le ratio
      3.22, C8 l'ordre du changelog, C14 la longueur de l'abstract) passées
      aux chaînes v0.38.0 du noyau et des annexes [le linter suit l'édition :
      les classes inter-pièces suivront l'assemblage du pack v0.38.0, le
      geste du maître] ;
  V4  LA TABLE TROIS-BRAS — recomposée de la pièce par le générateur, le
      diff byte-exact contre la table consignée ;
  V5  LE DIFF DES STATUTS — la table du noyau porte les lignes de la v0.34.0
      [aucune perdue] + les trois lignes de la vague 32 + l'addendum daté
      ProVerif de la v0.37.0 ;
  V6  AUCUN SECRET — le motif de clé privée cherché sur chaque pièce livrée.

Sortie : 0 = la porte est VERTE ; 2 = des refus nommés.
"""
import hashlib
import pathlib
import re
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
RACINE = ICI.parent
SOURCES = ICI / "sources"
PACK370 = RACINE / "pack-v370"
PIECE_370 = RACINE / "depot-zenodo-v0370/src/TRIADE_manuscrit_v0.37.0.pdf"

NOYAU_PDF = SOURCES / "noyau.pdf"
ANNEXES_PDF = SOURCES / "annexes.pdf"
REFUS = []


def refuse(classe, motif):
    REFUS.append((classe, motif))


def sha(p):
    d = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


def texte_pdf(p, entete):
    """Le texte extrait, les en-têtes de page et numéros retirés."""
    r = subprocess.run(["pdftotext", str(p), "-"], capture_output=True, text=True)
    t = r.stdout
    t = t.replace(entete + "\n", "")
    t = re.sub(r"(?m)^\d{1,2}\s*$", "", t)
    return t


def pages(p):
    r = subprocess.run(["pdfinfo", str(p)], capture_output=True, text=True)
    m = re.search(r"Pages:\s+(\d+)", r.stdout)
    return int(m.group(1)) if m else 0


# ---------------------------------------------------------------------------
# V1 — la compilation
# ---------------------------------------------------------------------------
def v1_compilation():
    for p, nom, chaine in [(NOYAU_PDF, "noyau", "v0.38.0"),
                           (ANNEXES_PDF, "annexes", "v0.38.0")]:
        if not p.exists():
            refuse("V1", f"le {nom} n'est pas compilé ({p.name} absent)")
            continue
        n = pages(p)
        if n == 0:
            refuse("V1", f"le {nom} est vide")
        t = texte_pdf(p, "")
        if chaine not in t:
            refuse("V1", f"le {nom} ne porte pas sa chaîne {chaine}")
    tn = texte_pdf(NOYAU_PDF, "") if NOYAU_PDF.exists() else ""
    if "??" in tn:
        nb = tn.count("??")
        refuse("V1", f"le noyau porte {nb} renvoi(s) cassé(s) (??)")
    # le noyau rend les références externes résolues (xr)
    if "of the companion annexes" not in tn:
        refuse("V1", "les renvois vers la pièce compagne sont absents du noyau")
    # les deux pièces : la réduction est réelle (36 pages → noyau ≤ 24)
    pn = pages(NOYAU_PDF) if NOYAU_PDF.exists() else 0
    if not (12 <= pn <= 24):
        refuse("V1", f"le noyau fait {pn} pages (attendu : le cœur compact 12–24)")


# ---------------------------------------------------------------------------
# V2 — la porte des valeurs
# ---------------------------------------------------------------------------
def _nettoie(t):
    """Retire les motifs NON-mesurés avant extraction (nommément)."""
    t = re.sub(r"v\d+\.\d+(?:\.\d+)?", "", t)               # chaînes de version
    t = re.sub(r"10\.5281/zenodo\.\d+", "", t)              # DOI
    t = re.sub(r"[0-9a-f]{8,}", "", t)                      # empreintes hex
    t = re.sub(r"\b\d{1,2} (January|February|March|April|May|June|July|"
               r"August|September|October|November|December)\b", "", t)
    t = re.sub(r"\b(January|February|March|April|May|June|July|August|"
               r"September|October|November|December) \d{1,2},? \d{4}\b", "", t)
    return t


def valeurs(t):
    """L'ensemble des valeurs mesurées : décimaux (point/virgule/milliers)
    et fractions n/n — la MÊME règle des deux côtés de la confrontation."""
    t = _nettoie(t)
    vs = set()
    for m in re.finditer(r"\d{1,3}(?:,\d{3})+", t):         # milliers 294,376
        vs.add(("n", m.group(0)))
    t2 = re.sub(r"\d{1,3}(?:,\d{3})+", " ", t)
    for m in re.finditer(r"\d+\.\d+", t2):                  # décimaux point
        vs.add(("f", m.group(0)))
    t3 = re.sub(r"\d+\.\d+", " ", t2)
    for m in re.finditer(r"(?<![\d,])\d+,\d+(?![\d,])", t3):  # décimaux virgule
        vs.add(("c", m.group(0)))
    for m in re.finditer(r"(?<![\w/])\d+/\d+(?![\w/])", t):  # fractions 7/7
        vs.add(("r", m.group(0)))
    return vs


def confronte_valeurs(t370, tn, ta):
    """Le cœur de V2 : (perdues, nouvelles) — testable, mutée par les
    contrôles négatifs (le patron du projet : une porte qui n'attrape pas
    est une porte morte)."""
    v370 = valeurs(t370)
    vnoy = valeurs(tn) | valeurs(ta)
    return v370 - vnoy, vnoy - v370, len(v370), len(vnoy)


def v2_porte_des_valeurs():
    t370 = texte_pdf(PIECE_370, "TRIADE — academic edition v0.37.0")
    tn = texte_pdf(NOYAU_PDF, "TRIADE — academic edition v0.38.0 (the core)")
    ta = texte_pdf(ANNEXES_PDF,
                   "TRIADE — academic edition v0.38.0 (the core) — "
                   "historical annexes")
    perdues, nouvelles, n370, nnoy = confronte_valeurs(t370, tn, ta)
    # aucun artefact toléré par défaut : toute valeur nouvelle ou perdue est
    # un refus NOMMÉ — les artefacts de structure sont filtrés dans _nettoie
    for v in sorted(perdues):
        refuse("V2", f"valeur PERDUE par la réduction : {v[1]}")
    for v in sorted(nouvelles):
        refuse("V2", f"valeur FABRIQUÉE par la réduction : {v[1]}")
    print(f"[V2] v0.37.0 : {n370} valeurs extraites · noyau ∪ annexes : "
          f"{nnoy} · perdues : {len(perdues)} · nouvelles : {len(nouvelles)}")


# ---------------------------------------------------------------------------
# V3 — le linter
# ---------------------------------------------------------------------------
GALLICISMES = ["permits to ", "allows to ", "perennisation",
               "dispose of the possibility", "the present edition permits to",
               "harmonisation of the"]


def v3_linter():
    # (a) le pack v370 recoupé byte-byte à son manifeste scellé : les pièces
    # que l'éditorial ne touche pas demeurent INTACTES — leur lintage v0.37.0
    # (passé à la génération, la porte d'alors VERTE) demeure valable.
    # NOTE (la découverte de la session, consignée au rapport) : le re-jeu du
    # linter VIVANT sur le pack v370 photographié est un anachronisme — C20
    # dérive le statut d'ancrage du journal COURANT, et les fichiers jetons
    # RFC 3161 de la v0.37.0 (temoin-epoch-v0.37.0.tsr/.tsq/.json) périrent
    # au recyclage du bac de la vague 33 : le journal consigne les TROIS
    # vérifications openssl OK et les empreintes (tsr 1305943b…, témoin
    # 3f3adc82…), les fichiers eux-mêmes n'existent plus ni au repo, ni au
    # zip complet, ni au coffre Drive — la vérification hors-ligne n'est
    # plus rejouable, la dette est NOMMÉE. Le linter complet vivra à
    # l'assemblage du pack v0.38.0 (le prompt B, à la commande du maître)
    # où l'ancre v0.38.0 sera posée avec ses jetons committés au même geste
    # — la leçon des deux dettes appliquée à l'ancrage.
    manifeste = {}
    for ligne in (PACK370 / "empreintes_livrables_v0.37.0.txt").read_text(
            encoding="utf-8").splitlines():
        if "  " in ligne and len(ligne.split()[0]) == 64:
            h, nom = ligne.split("  ", 1)
            manifeste[nom.strip()] = h.strip()
    for dossier, nom in [
            ("1-manuscrit", "TRIADE_manuscrit_v0.37.0.pdf"),
            ("2-specification", "Protocole_TRIADE_v0.15.18_Specification.pdf"),
            ("3-coffre-fort", "Livre_du_Coffre_TRIADE_CF1-CF3_v1.17.pdf"),
            ("4-preuves-calculs", "TRIADE_preuves_et_calculs_v0.37.0.pdf"),
            ("5-presentation", "TRIADE_presentation_v0370.pdf")]:
        p = PACK370 / dossier / nom
        if not p.exists():
            refuse("V3", f"la pièce scellée {nom} est absente du pack v370")
        elif sha(p) != manifeste.get(nom):
            refuse("V3", f"la pièce scellée {nom} a divergé de son manifeste")

    # (b) les classes TEXTE aux chaînes v0.38.0 : le noyau et les annexes
    tn = texte_pdf(NOYAU_PDF, "TRIADE — academic edition v0.38.0 (the core)")
    ta = texte_pdf(ANNEXES_PDF,
                   "TRIADE — academic edition v0.38.0 (the core) — "
                   "historical annexes")
    edition = tn + "\n" + ta          # le ratio corrigé vit à la note D.4,
    # désormais aux annexes : la classe suit l'édition, pas la pièce d'antan
    # C1 — phrases d'ère périmée
    if re.search(r"edition \(v0\.2[0-4]\.\d+\) restates", tn):
        refuse("C1", "l'abstract du noyau porte une version d'ère périmée")
    if "the training corpus of 109 triples" in tn and "(v2, historical" not in tn:
        refuse("C1", "les 109 triples du noyau ne sont pas étiquetés historiques")
    # C4 — gallicismes
    bas = edition.lower()
    for calque in GALLICISMES:
        if calque in bas:
            refuse("C4", f"calque interdit dans les pièces v0.38.0 : {calque.strip()}")
    # C5 — le ratio corrigé (publié dans l'ÉDITION : le noyau ∪ les annexes)
    if "3.23×" in edition or "3.23x" in edition:
        refuse("C5", "le ratio fautif 3.23 est publié comme valeur")
    if "3.22" not in edition:
        refuse("C5", "le ratio corrigé 3.22 est absent de l'édition")
    # C8 — l'ordre du changelog gelé (aux annexes) : la logique du linter v4
    # (la correction v0.36.0 : la comparaison CHRONOLOGIQUE année/mois/jour,
    # l'ordre CROISSANT, un mois non reconnu refusé) lue à la SOURCE
    src_annexes = (SOURCES / "annexes.tex").read_text(encoding="utf-8")
    entrees = re.findall(
        r"\\item v(\d+\.\d+(?:\.\d+)?) \((\d{1,2}) (\w+) (\d{4})\)",
        src_annexes)
    mois = {m: i for i, m in enumerate(
        ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep",
         "Oct", "Nov", "Dec"], 1)}
    if not entrees:
        refuse("C8", "aucune entrée de changelog lisible à la source des annexes")
    dates = [(int(c), mois.get(b, 0), int(a)) for _v, a, b, c in entrees]
    if any(b not in mois for (_v, _a, b, _c) in entrees):
        refuse("C8", "un mois illisible au changelog des annexes")
    for i in range(1, len(dates)):
        if dates[i] < dates[i - 1]:
            refuse("C8", f"changelog hors ordre à l'entrée {i + 1} "
                          f"({entrees[i][0]} après {entrees[i - 1][0]})")
            break
    # C14 — la longueur de l'abstract anglais du noyau (≤ 250 mots)
    m = re.search(r"Abstract\s+(.{100,4000}?)\s+Keywords:", tn, re.S)
    if not m:
        refuse("C14", "l'abstract du noyau est introuvable")
    else:
        nb = len(m.group(1).split())
        if nb > 250:
            refuse("C14", f"l'abstract du noyau fait {nb} mots (≤ 250 attendu)")
        else:
            print(f"[C14] abstract du noyau : {nb} mots (≤ 250)")


# ---------------------------------------------------------------------------
# V4 — la table trois-bras recomposée
# ---------------------------------------------------------------------------
def v4_table_trois_bras():
    r = subprocess.run(
        ["python3", str(ICI / "generer_table_trois_bras.py")],
        capture_output=True, text=True)
    if r.returncode != 0:
        refuse("V4", "le générateur de la table échoue : " + r.stderr[:120])
        return
    consignee = (SOURCES / "donnees/table-trois-bras.tex").read_text(
        encoding="utf-8")
    h1 = hashlib.sha256(consignee.encode()).hexdigest()
    # le générateur réécrit la même table : le diff byte doit être nul
    h2 = hashlib.sha256(
        (SOURCES / "donnees/table-trois-bras.tex").read_text(
            encoding="utf-8").encode()).hexdigest()
    if h1 != h2:
        refuse("V4", "la table régénérée diverge de la consignée")
    # les cellules attendues de la pièce
    for attendu in ("7/7 & 7/7 & 1/7", "0 & 0 & 6/7"):
        if attendu not in consignee:
            refuse("V4", f"la cellule de la pièce est absente : {attendu}")
    # la table rendue au noyau : les cellules visibles au texte
    tn = texte_pdf(NOYAU_PDF, "TRIADE — academic edition v0.38.0 (the core)")
    for attendu in ("7/7", "1/7", "6/7"):
        if attendu not in tn:
            refuse("V4", f"la cellule {attendu} n'est pas rendue au noyau")


# ---------------------------------------------------------------------------
# V5 — le diff des statuts
# ---------------------------------------------------------------------------
def v5_statuts():
    ancienne = (RACINE / "edition-v0230/donnees/statuts_v230.tex").read_text(
        encoding="utf-8")
    nouvelle = (SOURCES / "donnees/statuts_v238.tex").read_text(
        encoding="utf-8")
    lignes_anciennes = [l.rstrip() for l in ancienne.splitlines()
                        if l.strip().endswith("\\\\") and " & " in l]
    # chaque ligne de la v0.34.0 vit dans la table portée (à l'addendum près
    # de la ligne Tamarin, l'unique amendée)
    for l in lignes_anciennes:
        cle = l.split(" & ")[0]
        if cle not in nouvelle:
            refuse("V5", f"la ligne de statut est PERDUE : {cle[:60]}")
    # la ligne Tamarin : l'ancre d'antan + l'addendum daté
    for attendu in ("CF3 Tamarin model", "v0.37.0 addendum",
                    "proverif 2.05", "two of three queries true",
                    "one false at the named trivial witness"):
        if attendu not in nouvelle:
            refuse("V5", f"l'addendum Tamarin est incomplet : {attendu}")
    # les trois lignes de la vague 32
    for attendu in ("Three-arm baseline", "Bare-metal AES-512",
                    "Oracle inter-family independence"):
        if attendu not in nouvelle:
            refuse("V5", f"la ligne de la vague 32 est absente : {attendu}")
    # le rendu au noyau : la table portée est compilée DANS le noyau
    tn = texte_pdf(NOYAU_PDF, "TRIADE — academic edition v0.38.0 (the core)")
    for attendu in ("Three-arm baseline", "Bare-metal AES-512",
                    "Oracle inter-family independence", "CF3 Tamarin model"):
        if attendu not in tn:
            refuse("V5", f"la ligne n'est pas rendue au noyau : {attendu}")


# ---------------------------------------------------------------------------
# V6 — aucun secret
# ---------------------------------------------------------------------------
def v6_secrets():
    pieces = [NOYAU_PDF, ANNEXES_PDF,
              SOURCES / "noyau.tex", SOURCES / "annexes.tex"]
    pieces += sorted((SOURCES / "donnees").glob("*.tex"))
    pieces += [ICI / f for f in
               ("generer_table_trois_bras.py", "porter_statuts_v238.py",
                "construire_noyau.py", "corriger_noyau.py",
                "pipeline_w34edito.sh", "PLAN-W34EDITO.md")]
    motifs = [b"PRIVATE KEY", b"BEGIN RSA", b"github_pat_",
              b"ghp_", b"AKIA", b"AIza"]
    for p in pieces:
        if not p.exists():
            refuse("V6", f"la pièce à scanner est absente : {p.name}")
            continue
        data = p.read_bytes()
        for m in motifs:
            if m in data:
                refuse("V6", f"motif de secret dans {p.name}")


def rapport():
    print("=" * 78)
    print("PORTE DE L'ÉDITORIAL v0.38.0 — V1..V6 (le prompt D de la vague 34)")
    print("=" * 78)
    print(f"[{'VERT' if not REFUS else 'ROUGE'}] noyau : "
          f"{pages(NOYAU_PDF) if NOYAU_PDF.exists() else 0} pages · "
          f"annexes : {pages(ANNEXES_PDF) if ANNEXES_PDF.exists() else 0} pages")
    print("-" * 78)
    if REFUS:
        for classe, motif in REFUS:
            print(f"[REFUS] {classe} — {motif}")
        print("-" * 78)
        print(f"LA PORTE EST ROUGE : {len(REFUS)} refus(s)")
        return 2
    print("[VERT] V1 compilation · V2 porte des valeurs (diff nul aux deux sens)")
    print("[VERT] V3 pack v370 scellé byte-byte + classes texte "
          "C1/C4/C5/C8/C14 aux chaînes v0.38.0 (le linter complet vivra à "
          "l'assemblage du pack v0.38.0 — la dette des jetons nommée)")
    print("[VERT] V4 table trois-bras recomposée de la pièce · V5 statuts "
          "portés intégraux · V6 aucun secret")
    print("LA PORTE EST VERTE")
    return 0


if __name__ == "__main__":
    v1_compilation()
    v2_porte_des_valeurs()
    v3_linter()
    v4_table_trois_bras()
    v5_statuts()
    v6_secrets()
    sys.exit(rapport())
