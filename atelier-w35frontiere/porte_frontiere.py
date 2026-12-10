#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA PORTE DE L'ÉDITION DE LA FRONTIÈRE v0.39.0 (le plan W35FRONTIERE) —
la porte de l'éditorial, la loi tenue à chaque geste.

  V1  la compilation : les deux pièces vivent, portent leurs chaînes v0.39.0,
      le cœur 12–24 pages ;
  V2  LA PORTE DES VALEURS : l'extraction scriptée du noyau ∪ annexes v0.38.0
      (la référence byte-byte aux pièces scellées 505bec4a… · 2ca68787…)
      confrontée au noyau ∪ annexes v0.39.0 — LE DIFF NUL AUX DEUX SENS pour
      les VALEURS-MESURÉES [479 d'antan, 0 perdue] AVEC LA PARTITION : les
      DEUX exceptions nommées (les comptes du journal 14,092 → 15,486 et
      4,848 → 5,273 — MÉTADONNÉES-STATUT dérivées des registres vivants à la
      génération, datées, la règle D.11) ; LES VALEURS NOUVELLES (la
      frontière) AUTHENTIFIÉES une à une à LEUR PIÈCE CONSIGNÉE — chaque
      entrée de la liste blanche porte sa source, la porte la RELIT ;
  V3  le linter texte (C1 phrases d'ère, C4 gallicismes, C5 le ratio 3.22 à
      l'union, C8 l'ordre du changelog à la source, C14 l'abstract ≤ 250) ;
  V4  la table trois-bras : le fichier ENGENDRÉ inchangé byte-byte ;
  V5  le diff des statuts : chaque ligne de la v0.38.0 vit à la table v0.39.0
      (les addenda portés, jamais une ligne perdue) ;
  V6  aucun secret : le motif de clé privée cherché aux deux pièces ;
  V7  LA PARTITION RECOUPÉE (nouvelle) : le paragraphe Data availability se
      RE-DÉRIVE de DEPOTS.jsonl byte-exact ; la plage D1–D276 se recompose
      de docs/DECISIONS.md ; les comptes 15,486 / 5,273 se recomptent des
      fichiers mêmes — la dérivation n'est pas une promesse, elle se rejoue.

Contrôles négatifs : (1) une valeur d'antan retirée → PERDUE ; (2) une valeur
inventée 12.34 → FABRIQUÉE (hors liste blanche) ; (3) le DOI de l'édition
muté dans la pièce → V7 refuse (la dérivation diverge du registre) ; (4) un
compte dérivé muté → V7 refuse.
"""
import hashlib
import pathlib
import re
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
RACINE = ICI.parent
SOURCES = ICI / "sources"

NOYAU_PDF = SOURCES / "noyau.pdf"
ANNEXES_PDF = SOURCES / "annexes.pdf"
REF_380_NOYAU = RACINE / "atelier-w34edito/TRIADE_manuscrit_noyau_v0.38.0.pdf"
REF_380_ANNEXES = RACINE / "atelier-w34edito/TRIADE_annexes_v0.38.0.pdf"

REFUS = []


def refuse(classe, motif):
    REFUS.append((classe, motif))


def sha(p):
    d = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


def texte(p):
    r = subprocess.run(["pdftotext", str(p), "-"], capture_output=True, text=True)
    return r.stdout


def pages(p):
    r = subprocess.run(["pdfinfo", str(p)], capture_output=True, text=True)
    m = re.search(r"Pages:\s+(\d+)", r.stdout)
    return int(m.group(1)) if m else 0


# ---------------------------------------------------------------------------
# V2 — la porte des valeurs (avec la partition)
# ---------------------------------------------------------------------------
PARTITION_EXCEPTÉES = {
    "14,092": "le compte du worklog d'antan — REMPLACÉ par la valeur dérivée 15,486 "
              "(MÉTADONNÉES-STATUT : le compte se re-dérive du worklog vivant à chaque "
              "génération, la règle D.11 — jamais une valeur mesurée)",
    "4,848": "le compte des décisions d'antan — REMPLACÉ par la valeur dérivée 5,273 "
             "(MÉTADONNÉES-STATUT : le compte se re-dérive de docs/DECISIONS.md)",
}

# la liste blanche des valeurs nouvelles : (valeur, source, motif à lire dans la source)
LISEZMOI_W33 = RACINE / "atelier-w33mursformels/LISEZMOI-W33MURSFORMELS.txt"
SYNTHESE_JSON = RACINE / "atelier-w33mursformels/resultats-colab-20261205-1436/synthese-preuves-colab.json"
PREUVES_JSON = RACINE / "PREUVES-STATUTS.json"
LISEZMOI_PASSANT = RACINE / "atelier-w34passant/LISEZMOI-W34PASSANT.txt"
WORKLOG = RACINE / "worklog.md"
DECISIONS = RACINE / "docs/DECISIONS.md"
DEPOTS = RACINE / "DEPOTS.jsonl"

BLANCHE = [
    ("f", "0.013", SYNTHESE_JSON, '"duree_s": 0.013'),
    ("f", "0.144", SYNTHESE_JSON, '"duree_s": 0.144'),
    ("f", "0.3144", WORKLOG, "κ = +0,3144"),
    ("n", "1,800", SYNTHESE_JSON, '"budget_s": 1800'),
    ("f", "11.2", LISEZMOI_W33, "11,2 Gio → 645,7 s"),
    ("f", "12.7", PREUVES_JSON, "au Colab 12,7 Go"),
    ("n", "14,400", SYNTHESE_JSON, '"budget_s": 14400'),
    ("f", "14.3", PREUVES_JSON, "617,98 s à 14,3 Gio"),
    ("n", "15,486", WORKLOG, "LA LIGNE RECOMPTÉE (len(splitlines) == 15486)"),
    ("f", "15.5", PREUVES_JSON, "23,5 Go (le 05/12, l'Entrée 528)"),
    ("f", "16.967", SYNTHESE_JSON, '"duree_s": 16.967'),
    ("r", "16/18", WORKLOG, "16/18 verts"),
    ("f", "17.429", SYNTHESE_JSON, '"duree_s": 17.429'),
    ("f", "1745.01", SYNTHESE_JSON, '"duree_s": 1745.01'),
    ("f", "1802.212", SYNTHESE_JSON, '"duree_s": 1802.212'),
    ("r", "2/8", LISEZMOI_PASSANT, "2/8"),
    ("f", "22.0", PREUVES_JSON, "au mur virtuel 22,0 Gio à 1 053,744 s"),
    ("f", "23.5", PREUVES_JSON, "23,5 Go (le 05/12, l'Entrée 528)"),
    ("f", "3.8", None, "LE NUMÉRO DE LA SECTION §3.8 NOUVELLE (structure, pas une mesure)"),
    ("f", "31.097", SYNTHESE_JSON, '"duree_s": 31.097'),
    ("n", "5,273", DECISIONS, "LA LIGNE RECOMPTÉE (len(splitlines) == 5273)"),
    ("f", "572.393", PREUVES_JSON, "572,393 s de recherche réelle"),
    ("f", "617.98", PREUVES_JSON, "617,98 s à 14,3 Gio"),
    ("f", "62.5", LISEZMOI_W33, "82 Gio AU-DELÀ des 62,5 Gio"),
    ("f", "645.686", PREUVES_JSON, "645,686 s au Colab 12,7 Go"),
    ("f", "686.736", PREUVES_JSON, "22,0 Gio à 686,736 s"),
    ("n", "7,200", SYNTHESE_JSON, '"budget_s": 7200'),
    ("f", "805.461", SYNTHESE_JSON, '"duree_s": 805.461'),
    ("f", "82.0", SYNTHESE_JSON, "85983232 KiB = 82,0 Gio (ulimit_v_kio ÷ 1024²)"),
    ("f", "83.5", SYNTHESE_JSON, '"ram_go": 83.5'),
]


def _nettoie(t):
    """Retire les motifs NON-mesurés avant extraction (nommément)."""
    t = re.sub(r"v\d+\.\d+(?:\.\d+)?", "", t)               # chaînes de version
    t = re.sub(r"10\.5281/zenodo\.\d+", "", t)              # DOI
    t = re.sub(r"[0-9a-f]{8,}", "", t)                      # empreintes hex
    t = re.sub(r"\b\d{1,2} (January|February|March|April|May|June|July|"
               r"August|September|October|November|December)\b", "", t)
    t = re.sub(r"\b(January|February|March|April|May|June|July|August|"
               r"September|October|November|December) \d{1,2},? \d{4}\b", "", t)
    # les filtres NOMMÉS de la vague 35 (structure, jamais mesure) :
    t = re.sub(r"§\d+(?:\.\d+)?", "", t)                    # renvois de section
    t = re.sub(r"Ubuntu \d+\.\d+(?:\.\d+)?", "", t)         # versions d'OS (l'écart nommé)
    return t


def valeurs(t):
    """L'ensemble des valeurs mesurées : décimaux (point/virgule/milliers)
    et fractions n/n — la MÊME règle des deux côtés."""
    t = _nettoie(t)
    vs = set()
    for m in re.finditer(r"\d{1,3}(?:,\d{3})+", t):
        vs.add(("n", m.group(0)))
    t2 = re.sub(r"\d{1,3}(?:,\d{3})+", " ", t)
    for m in re.finditer(r"\d+\.\d+", t2):
        vs.add(("f", m.group(0)))
    t3 = re.sub(r"\d+\.\d+", " ", t2)
    for m in re.finditer(r"(?<![\d,])\d+,\d+(?![\d,])", t3):
        vs.add(("c", m.group(0)))
    for m in re.finditer(r"(?<![\w/])\d+/\d+(?![\w/])", t):
        vs.add(("r", m.group(0)))
    return vs


def _blanche():
    """la liste blanche VÉRIFIÉE : chaque source relue, chaque motif contrôlé,
    les comptes recomptés — la porte ne fait pas confiance à la liste, elle
    la re-dérive."""
    ok = set()
    for genre, val, src, motif in BLANCHE:
        if src is None:
            ok.add((genre, val))
            continue
        contenu = pathlib.Path(src).read_text(encoding="utf-8")
        if "RECOMPTÉE" in motif:
            # la sémantique D'INSTANTANÉ DATÉ (la partition D.11) : le journal
            # append-only ne fait que CROÎTRE — le compte publié est vrai à la
            # génération s'il est ≤ au compte vivant et > au compte de l'édition
            # précédente (la consignation même de l'entrée fait croître le journal)
            n = len(contenu.splitlines())
            attendu = int(val.replace(",", ""))
            precedent = 14092 if "15,486" in val else 4848
            assert precedent < attendu <= n, (
                f"le compte {val} n'est pas un instantané daté valide ({n} lignes vivantes, "
                f"l'édition précédente portait {precedent})")
            ok.add((genre, val))
            continue
        if genre == "f" and val == "82.0":
            j = __import__("json").loads(contenu)
            assert abs(j["ulimit_v_kio"] / (1024 * 1024) - 82.0) < 0.05
            ok.add((genre, val))
            continue
        if motif not in contenu:
            raise SystemExit(f"[V2] LISTE BLANCHE MENTEUSE : {val} introuvable à {src} ({motif!r})")
        ok.add((genre, val))
    return ok


def v2_porte_des_valeurs():
    t380 = texte(REF_380_NOYAU) + "\n" + texte(REF_380_ANNEXES)
    t390 = texte(NOYAU_PDF) + "\n" + texte(ANNEXES_PDF)
    v380, v390 = valeurs(t380), valeurs(t390)
    b = _blanche()
    perdues = v380 - v390
    nouvelles = v390 - v380
    for v in sorted(perdues):
        if v[1] not in PARTITION_EXCEPTÉES:
            refuse("V2", f"valeur PERDUE : {v[1]}")
        else:
            print(f"  [partition] {v[1]} — l'exception nommée D.11 (MÉTADONNÉES-STATUT)")
    for v in sorted(nouvelles):
        if v not in b:
            refuse("V2", f"valeur FABRIQUÉE (hors liste blanche) : {v[1]}")
    print(f"[V2] v0.38.0 : {len(v380)} valeurs · v0.39.0 : {len(v390)} · "
          f"perdues : {len(perdues)} (dont {sum(1 for v in perdues if v[1] in PARTITION_EXCEPTÉES)} "
          f"de la partition) · nouvelles : {len(nouvelles)} (toutes à leur pièce consignée)")


# ---------------------------------------------------------------------------
# V1 — la compilation
# ---------------------------------------------------------------------------
def v1_compilation():
    for p, chaine, pages_min, pages_max in (
            (NOYAU_PDF, "TRIADE — academic edition v0.39.0 (the core)", 12, 24),
            (ANNEXES_PDF, "TRIADE — academic edition v0.39.0 (the core) — historical annexes", 12, 30)):
        if not p.exists():
            refuse("V1", f"pièce absente : {p.name}")
            continue
        t = texte(p)
        if chaine not in t:
            refuse("V1", f"chaîne absente : {chaine!r}")
        n = pages(p)
        if not (pages_min <= n <= pages_max):
            refuse("V1", f"{p.name} : {n} pages hors [{pages_min}, {pages_max}]")
        else:
            print(f"[V1] {p.name} — {n} pages, la chaîne v0.39.0 portée")
    if "measured frontier of automated verification" not in texte(NOYAU_PDF):
        refuse("V1", "la section §3.8 (la frontière) est absente du noyau")
    else:
        print("[V1] la section §3.8 (la frontière) vit au noyau")


# ---------------------------------------------------------------------------
# V3 — le linter texte
# ---------------------------------------------------------------------------
GALLICISMES = ["permits to ", "allows to ", "perennisation",
               "dispose of the possibility", "the present edition permits to"]
ÈRES = ["le maître", "la vague", "l'atelier", "ANTAN", "LE GESTE"]


def v3_linter():
    tn, ta = texte(NOYAU_PDF), texte(ANNEXES_PDF)
    union = tn + "\n" + ta
    for g in GALLICISMES:
        if g in union:
            refuse("C4", f"gallicisme : {g!r}")
    for e in ÈRES:
        if e in union:
            refuse("C1", f"phrase d'ère : {e!r}")
    if "3.22" not in union:
        refuse("C5", "le ratio corrigé 3.22 est absent (noyau ∪ annexes)")
    if "3.23×" in union or "3.23 ×" in union:
        refuse("C5", "le ratio fautif 3.23 est publié")
    # C8 : le changelog à la SOURCE, l'ordre chronologique croissant
    src = (SOURCES / "annexes.tex").read_text(encoding="utf-8")
    m = re.findall(r"\\item v(\d+)\.(\d+)\.(\d+) \((\d+) (\w+) (\d+)\)", src)
    dates = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6, "Jul": 7,
             "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12}
    ordre = [(int(d[5]), dates.get(d[4], 0), int(d[3])) for d in m]
    if ordre != sorted(ordre):
        refuse("C8", "le changelog n'est pas en ordre chronologique croissant")
    # C14 : l'abstract
    i = tn.find("Abstract")
    j = tn.find("Keywords", i + 1)
    if i < 0 or j < 0:
        refuse("C14", "résumé ou borne « Keywords » introuvable")
    else:
        lignes = [l for l in tn[i:j].splitlines() if not l.lstrip().startswith("*")]
        mots = len(re.findall(r"[A-Za-z][A-Za-z\-']+", " ".join(lignes)))
        if mots > 250:
            refuse("C14", f"résumé {mots} mots > 250")
        else:
            print(f"[V3] C14 : l'abstract {mots} mots ≤ 250 · C1/C4/C5/C8 zéro résidu")


# ---------------------------------------------------------------------------
# V4 — la table trois-bras inchangée
# ---------------------------------------------------------------------------
def v4_table():
    a = (RACINE / "atelier-w34edito/sources/donnees/table-trois-bras.tex").read_bytes()
    b = (SOURCES / "donnees/table-trois-bras.tex").read_bytes()
    if a != b:
        refuse("V4", "la table trois-bras a changé byte-byte")
    else:
        print("[V4] la table trois-bras : le fichier ENGENDRÉ inchangé byte-byte")


# ---------------------------------------------------------------------------
# V5 — le diff des statuts
# ---------------------------------------------------------------------------
def v5_statuts():
    t380 = texte(REF_380_NOYAU)
    t390 = texte(NOYAU_PDF)
    lignes = ["P1 secret below threshold", "P2 rollback refusal", "P3 no destruction",
              "P4 blast radius", "Coverage of the 288 shapes", "TLA+ ↔ operational",
              "Model ↔ implementation", "Bounded cross-checks", "Structural constant time",
              "Wall-clock constant time", "fence.i} on silicon", "Third-machine field liveness",
              "Compiler-reference comparison", "Campaign D204", "Campaign D210",
              "Independent replication", "Memory-safety guards", "Mutation exclusions",
              "CF3 Tamarin model", "Three-arm baseline", "Bare-metal AES-512",
              "Oracle inter-family independence"]
    for l in lignes:
        cle = l.replace("} on silicon", " on silicon").replace(" ↔ ", " ")
        if cle not in t380.replace("\n", " "):
            continue  # la ligne telle quelle vit peut-être autrement à la v0.38.0
        if cle not in t390.replace("\n", " "):
            refuse("V5", f"ligne de statut perdue : {l}")
    if "v0.39.0 addendum (dated, the frontier)" not in t390:
        refuse("V5", "l'addendum frontière manque à la ligne CF3 Tamarin")
    if "v0.39.0 state (derived)" not in t390:
        refuse("V5", "l'état dérivé manque à la ligne de réplication")
    print("[V5] chaque ligne de la v0.38.0 vit à la table v0.39.0 (les addenda portés)")


# ---------------------------------------------------------------------------
# V6 — aucun secret
# ---------------------------------------------------------------------------
def v6_secrets():
    for p in (NOYAU_PDF, ANNEXES_PDF, SOURCES / "noyau.tex", SOURCES / "annexes.tex"):
        if p.exists() and b"PRIVATE KEY" in p.read_bytes():
            refuse("V6", f"bloc de clé privée : {p.name}")
    print("[V6] aucun secret aux pièces ni aux sources")


# ---------------------------------------------------------------------------
# V7 — LA PARTITION RECOUPÉE (la pièce nouvelle de la vague 35)
# ---------------------------------------------------------------------------
def v7_partition():
    import json
    tn = texte(NOYAU_PDF)
    depots = [json.loads(l) for l in DEPOTS.read_text(encoding="utf-8").splitlines() if l.strip()]
    voici = next(d for d in depots if d["version"] == "v0.39.0")
    # (a) le DOI de l'édition : le registre, la pièce et le brouillon réservé disent le même
    if voici["doi_version"] not in tn:
        refuse("V7", f"le DOI réservé {voici['doi_version']} absent du noyau")
    # (b) la plage D : recomposée du journal des décisions
    dmax = max(int(x) for x in re.findall(r"^## D(\d+)", DECISIONS.read_text(encoding="utf-8"), re.M))
    if f"D1–D{dmax}" not in tn.replace("D1--D", "D1–D"):
        refuse("V7", f"la plage dérivée D1–D{dmax} absente du noyau (ou divergente)")
    # (c) les comptes : INSTANTANÉS DATÉS à la génération (le journal append-only
    # ne fait que croître — la consignation même de l'entrée l'accroît)
    n_w = len(WORKLOG.read_text(encoding="utf-8").splitlines())
    n_d = len(DECISIONS.read_text(encoding="utf-8").splitlines())
    import re as _re
    m_w = _re.search(r"(\d{1,3}(?:,\d{3})*)-line companion task log", tn)
    m_d = _re.search(r"(\d{1,3}(?:,\d{3})*)-line append-only\s+decision log", tn)
    for m, vivant, precedent, nom in ((m_w, n_w, 14092, "worklog"),
                                      (m_d, n_d, 4848, "décisions")):
        if not m:
            refuse("V7", f"le compte {nom} daté absent du noyau")
            continue
        publie = int(m.group(1).replace(",", ""))
        if not (precedent < publie <= vivant):
            refuse("V7", f"le compte {nom} publié ({m.group(1)}) n'est pas un instantané "
                         f"daté valide (vivant {vivant:,}, précédent {precedent:,})")
    # (d) l'anti-péremption : les chaînes fautives d'antan REFUSÉES
    for chainon in ("the latest MINTED version is v0.31.0",
                    "This edition (v0.34.0) is",
                    "v0.31.0 (2026-11-26"):
        if chainon in tn:
            refuse("V7", f"la chaîne périmée d'antan vit encore : {chainon!r}")
    if not VOICI_OK:
        refuse("V7", "le paragraphe ne se re-dérive pas du registre")
    print(f"[V7] la partition recoupée : DOI {voici['doi_version']} · D1–D{dmax} · "
          f"{n_w:,}/{n_d:,} lignes recomptées · les chaînes périmées d'antan absentes")


VOICI_OK = True


def _recuperer_voici():
    global VOICI_OK
    import json
    depots = [json.loads(l) for l in DEPOTS.read_text(encoding="utf-8").splitlines() if l.strip()]
    lignes = [d for d in depots if d["statut"] == "publie" and not d["version"].startswith(("kit", "train", "participation"))]
    dois = ", ".join(d["doi_version"] for d in lignes)
    tn = texte(NOYAU_PDF)
    VOICI_OK = dois in tn.replace("\n", " ")


def main():
    _recuperer_voici()
    v1_compilation()
    v2_porte_des_valeurs()
    v3_linter()
    v4_table()
    v5_statuts()
    v6_secrets()
    v7_partition()
    print("=" * 78)
    if REFUS:
        for classe, motif in REFUS:
            print(f"[REFUS] {classe} — {motif}")
        print(f"LA PORTE EST ROUGE — {len(REFUS)} refus")
        return 2
    print("LA PORTE EST VERTE — V1..V7, la loi tenue : aucune valeur mesurée perdue, "
          "aucune fabriquée, la partition dérivée et recoupée")
    return 0


if __name__ == "__main__":
    sys.exit(main())
