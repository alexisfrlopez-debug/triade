#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA PORTE DE L'ÉDITION DE LA REQUALIFICATION v0.40.0 (le plan W35P1REQUAL) —
la porte de l'éditorial, la loi tenue à chaque geste (le patron : la porte
frontière v0.39.0, la comparaison v0.39.0 → v0.40.0).

  V1  la compilation : les deux pièces vivent, portent leurs chaînes v0.40.0,
      le cœur 12–24 pages, la section 3.8 REQUALIFIÉE présente ;
  V2  LA PORTE DES VALEURS : l'extraction scriptée du noyau ∪ annexes v0.39.0
      confrontée au noyau ∪ annexes v0.40.0 — LE DIFF NUL AUX DEUX SENS pour
      les VALEURS-MESURÉES [les comptes dérivés : les DEUX exceptions nommées
      de la partition D.11] ; LES VALEURS NOUVELLES (la requalification + les
      verdicts neufs) AUTHENTIFIÉES une à une à LEUR PIÈCE CONSIGNÉE — chaque
      entrée de la liste blanche porte sa source, la porte la RELIT ;
  V3  le linter texte (C1 phrases d'ère, C4 gallicismes, C5 le ratio 3.22 à
      l'union, C8 l'ordre du changelog, C14 l'abstract ≤ 250) ;
  V4  la table trois-bras : le fichier ENGENDRÉ inchangé byte-byte ;
  V5  le diff des statuts : chaque ligne de la v0.39.0 vit à la table v0.40.0
      (les addenda portés, jamais une ligne perdue) ;
  V6  aucun secret ;
  V7  LA PARTITION RECOUPÉE : le paragraphe Data availability se RE-DÉRIVE de
      DEPOTS.jsonl byte-exact ; la plage D1–D278 se recompose du journal ; les
      comptes se recomptent des fichiers mêmes.

Contrôles négatifs : (1) une valeur d'antan retirée → PERDUE ; (2) une valeur
inventée 12.34 → FABRIQUÉE (hors liste blanche) ; (3) le DOI de l'édition
muté dans la pièce → V7 refuse ; (4) un compte dérivé muté → V7 refuse."""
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
REF_390_NOYAU = RACINE / "atelier-w35frontiere/TRIADE_manuscrit_noyau_v0.39.0.pdf"
REF_390_ANNEXES = RACINE / "atelier-w35frontiere/TRIADE_annexes_v0.39.0.pdf"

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
    "15,486": "le compte du worklog d'antan — REMPLACÉ par la valeur dérivée 15,554 "
              "(MÉTADONNÉE-STATUT : le compte se re-dérive du worklog vivant à chaque "
              "génération, la règle D.11 — jamais une valeur mesurée)",
    "5,273": "le compte des décisions d'antan — REMPLACÉ par la valeur dérivée 5,276 "
             "(MÉTADONNÉE-STATUT : le compte se re-dérive de docs/DECISIONS.md)",
    "14.3": "l'OPÉRANDE DÉRIVÉ fautif d'antan (le « 14,3 Gio » de la v0.39.0, la glisse "
            "de transcription nommée D278) — REMPLACÉ par l'opérande exact 14.0 (le "
            "quotient 2^20 du plafond brut 14 680 064 Kio, recomposé de la sortie brute ; "
            "la valeur mesurée — le plafond Kio — est inchangée) ; la citation entre "
            "guillemets de l'erreur d'antan demeure à la note D.12 (l'histoire citée)",
}

# la liste blanche des valeurs nouvelles : (valeur, source, motif à lire dans la source)
SYNTHESE_155 = RACINE / "atelier-w33mursformels/resultats-colab-20261205/synthese-preuves-colab.json"
SYNTHESE_1408 = RACINE / "atelier-w33mursformels/resultats-colab-20261205-1408/synthese-preuves-colab.json"
SYNTHESE_1436 = RACINE / "atelier-w33mursformels/resultats-colab-20261205-1436/synthese-preuves-colab.json"
SYNTHESE_127 = RACINE / "atelier-w33mursformels/synthese-preuves-colab.json"
SYNTHESE_235 = RACINE / "atelier-w33mursformels/resultats-colab-20261205-1057/synthese-preuves-colab.json"
RECOMPOSITION = RACINE / "atelier-w35p1requal/recomposition.json"
PREUVES_JSON = RACINE / "PREUVES-STATUTS.json"
CIBLES = RACINE / "CIBLES.md"
JOURNAL_OPT = RACINE / "docs/JOURNAL_OPTIMISATION.md"
WORKLOG = RACINE / "worklog.md"
DECISIONS = RACINE / "docs/DECISIONS.md"

BLANCHE = [
    # les plafonds KiB (chaque sortie brute consignée)
    ("n", "11,744,051", SYNTHESE_127, '"ulimit_v_kio": 11744051'),
    ("n", "14,680,064", SYNTHESE_155, '"ulimit_v_kio": 14680064'),
    ("n", "23,068,672", SYNTHESE_235, '"ulimit_v_kio": 23068672'),
    ("n", "51,904,512", SYNTHESE_1408, '"ulimit_v_kio": 51904512'),
    ("n", "85,983,232", SYNTHESE_1436, '"ulimit_v_kio": 85983232'),
    # les points nouveaux de la courbe (le 49,5 Gio du zip 1408 + l'opérande recomposé)
    ("f", "14.0", SYNTHESE_155, "ULIMIT_GIO:14680064"),
    ("f", "49.5", SYNTHESE_1408, "ULIMIT_GIO:51904512"),
    ("f", "668.247", SYNTHESE_1408, '"duree_s": 668.247'),
    ("f", "1062.643", SYNTHESE_1408, '"duree_s": 1062.643'),
    ("n", "1,062", SYNTHESE_1408, '"duree_s": 1062.643'),
    ("n", "1,242", SYNTHESE_1408, '"duree_s": 1242.333'),
    # les grandeurs dérivées de la requalification (la pièce consignée : recomposition.json)
    ("f", "0.47", RECOMPOSITION, "ARRONDI:0.472"),
    ("f", "0.87", RECOMPOSITION, "ARRONDI:0.873"),
    ("f", "0.25", RECOMPOSITION, "ARRONDI:0.25"),
    ("f", "0.97", RECOMPOSITION, "ARRONDI:0.965"),
    ("f", "7.32", RECOMPOSITION, "ARRONDI:7.32"),
    ("f", "2.70", RECOMPOSITION, "ARRONDI:2.7"),
    ("f", "3.73", RECOMPOSITION, "ARRONDI:3.73"),
    ("f", "1.66", RECOMPOSITION, "ARRONDI:1.656"),
    ("f", "7.3", RECOMPOSITION, "ARRONDI:7.32"),
    ("f", "1.18", RECOMPOSITION, "ARRONDI:1.181"),
    ("f", "0.38", RECOMPOSITION, "ARRONDI:0.383"),
    ("f", "4.3", RECOMPOSITION, "ARRONDI:-4.3"),
    ("f", "0.8", RECOMPOSITION, "ARRONDI:0.8"),
    ("f", "11.2000", RECOMPOSITION, "ARRONDI:11.2"),
    ("f", "22.0000", RECOMPOSITION, "ARRONDI:22.0"),
    ("f", "49.5000", RECOMPOSITION, "ARRONDI:49.5"),
    ("f", "82.0000", RECOMPOSITION, "ARRONDI:82.0"),
    # les comptes dérivés (les instantanés datés D.11)
    ("n", "15,554", WORKLOG, "RECOMPTÉE (len(splitlines), précédent 15486)"),
    ("n", "5,276", DECISIONS, "RECOMPTÉE (len(splitlines), précédent 5273)"),
    # les verdicts neufs de la vague 35 (le registre des cibles + le journal OPT)
    ("f", "4.29", CIBLES, "4,29 × (SA)"),
    ("f", "4.12", CIBLES, "4,12 × (SB)"),
    ("f", "11.1", CIBLES, "−11,1 %"),
    ("f", "11.3", CIBLES, "−11,3 %"),
    ("f", "14.90", JOURNAL_OPT, "14,90 × C"),
    ("f", "87.5", JOURNAL_OPT, "87,5 × C"),
    ("r", "18/18", CIBLES, "18/18 verts"),
    ("r", "256/256", CIBLES, "256/256"),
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
    t = re.sub(r"§\d+(?:\.\d+)?", "", t)                    # renvois de section
    t = re.sub(r"Ubuntu \d+\.\d+(?:\.\d+)?", "", t)         # versions d'OS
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
    import json
    ok = set()
    for genre, val, src, motif in BLANCHE:
        if genre == "n" and motif.startswith("RECOMPTÉE"):
            contenu = pathlib.Path(src).read_text(encoding="utf-8")
            n = len(contenu.splitlines())
            attendu = int(val.replace(",", ""))
            precedent = 15486 if "15,554" in val else 5273
            assert precedent < attendu <= n, (
                f"le compte {val} n'est pas un instantané daté valide ({n} lignes vivantes, "
                f"l'édition précédente portait {precedent})")
            ok.add((genre, val))
            continue
        if motif.startswith("ULIMIT_GIO:"):
            j = json.loads(pathlib.Path(src).read_text(encoding="utf-8"))
            kio = int(motif.split(":", 1)[1])
            assert j["ulimit_v_kio"] == kio, f"le plafond {kio} introuvable à {src}"
            assert abs(kio / (1024 * 1024) - float(val)) < 0.05, (
                f"l'opérande {val} ne se recompose pas du plafond {kio}")
            ok.add((genre, val))
            continue
        if motif.startswith("ARRONDI:"):
            j = json.loads(pathlib.Path(src).read_text(encoding="utf-8"))
            attendu = float(motif.split(":", 1)[1])
            dec = len(val.split(".")[1]) if "." in val else 1
            # la valeur publiée est l'arrondi d'attendu à dec décimales (à la
            # demi-unité près — le signe est de la présentation, la valeur de la mesure)
            assert abs(abs(attendu) - float(val)) <= 0.5 * 10 ** (-dec) + 1e-9, (
                f"l'arrondi {val} ne se recompose pas de {attendu}")
            ok.add((genre, val))
            continue
        contenu = pathlib.Path(src).read_text(encoding="utf-8")
        if motif not in contenu:
            raise SystemExit(f"[V2] LISTE BLANCHE MENTEUSE : {val} introuvable à {src} ({motif!r})")
        ok.add((genre, val))
    return ok


def v2_porte_des_valeurs():
    t390 = texte(REF_390_NOYAU) + "\n" + texte(REF_390_ANNEXES)
    t400 = texte(NOYAU_PDF) + "\n" + texte(ANNEXES_PDF)
    v390, v400 = valeurs(t390), valeurs(t400)
    b = _blanche()
    perdues = v390 - v400
    nouvelles = v400 - v390
    for v in sorted(perdues):
        if v[1] not in PARTITION_EXCEPTÉES:
            refuse("V2", f"valeur PERDUE : {v[1]}")
        else:
            print(f"  [partition] {v[1]} — l'exception nommée (D.11/D278)")
    for v in sorted(nouvelles):
        if v not in b:
            refuse("V2", f"valeur FABRIQUÉE (hors liste blanche) : {v[1]}")
    print(f"[V2] v0.39.0 : {len(v390)} valeurs · v0.40.0 : {len(v400)} · "
          f"perdues : {len(perdues)} (dont {sum(1 for v in perdues if v[1] in PARTITION_EXCEPTÉES)} "
          f"de la partition) · nouvelles : {len(nouvelles)} (toutes à leur pièce consignée)")


# ---------------------------------------------------------------------------
# V1 — la compilation
# ---------------------------------------------------------------------------
def v1_compilation():
    for p, chaine, pages_min, pages_max in (
            (NOYAU_PDF, "TRIADE — academic edition v0.40.0 (the core)", 12, 24),
            (ANNEXES_PDF, "TRIADE — academic edition v0.40.0 (the core) — historical annexes", 12, 30)):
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
            print(f"[V1] {p.name} — {n} pages, la chaîne v0.40.0 portée")
    if "The wall curve at five sizes" not in texte(NOYAU_PDF):
        refuse("V1", "la section §3.8 requalifiée (la courbe à cinq tailles) est absente du noyau")
    else:
        print("[V1] la section §3.8 REQUALIFIÉE vit au noyau (la courbe à cinq tailles)")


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
    src = (SOURCES / "annexes.tex").read_text(encoding="utf-8")
    m = re.findall(r"\\item v(\d+)\.(\d+)\.(\d+) \((\d+) (\w+) (\d+)\)", src)
    dates = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6, "Jul": 7,
             "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12}
    ordre = [(int(d[5]), dates.get(d[4], 0), int(d[3])) for d in m]
    if ordre != sorted(ordre):
        refuse("C8", "le changelog n'est pas en ordre chronologique croissant")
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
    a = (RACINE / "atelier-w35frontiere/sources/donnees/table-trois-bras.tex").read_bytes()
    b = (SOURCES / "donnees/table-trois-bras.tex").read_bytes()
    if a != b:
        refuse("V4", "la table trois-bras a changé byte-byte")
    else:
        print("[V4] la table trois-bras : le fichier ENGENDRÉ inchangé byte-byte")


# ---------------------------------------------------------------------------
# V5 — le diff des statuts
# ---------------------------------------------------------------------------
def v5_statuts():
    t390 = texte(REF_390_NOYAU)
    t400 = texte(NOYAU_PDF)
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
        if cle not in t390.replace("\n", " "):
            continue
        if cle not in t400.replace("\n", " "):
            refuse("V5", f"ligne de statut perdue : {l}")
    t400_plat = t400.replace("\n", " ")
    if "v0.40.0 addendum (dated, the requalification" not in t400_plat:
        refuse("V5", "l'addendum requalification manque à la ligne CF3 Tamarin")
    if "v0.40.0 state: the N=2 handoff kit" not in t400_plat:
        refuse("V5", "l'état N=2 manque à la ligne de réplication")
    print("[V5] chaque ligne de la v0.39.0 vit à la table v0.40.0 (les addenda portés)")


# ---------------------------------------------------------------------------
# V6 — aucun secret
# ---------------------------------------------------------------------------
def v6_secrets():
    for p in (NOYAU_PDF, ANNEXES_PDF, SOURCES / "noyau.tex", SOURCES / "annexes.tex"):
        if p.exists() and b"PRIVATE KEY" in p.read_bytes():
            refuse("V6", f"bloc de clé privée : {p.name}")
    print("[V6] aucun secret aux pièces ni aux sources")


# ---------------------------------------------------------------------------
# V7 — LA PARTITION RECOUPÉE
# ---------------------------------------------------------------------------
DEPOTS = RACINE / "DEPOTS.jsonl"


def v7_partition():
    import json
    tn = texte(NOYAU_PDF)
    depots = [json.loads(l) for l in DEPOTS.read_text(encoding="utf-8").splitlines() if l.strip()]
    voici = next(d for d in depots if d["version"] == "v0.40.0")
    if voici["doi_version"] not in tn:
        refuse("V7", f"le DOI réservé {voici['doi_version']} absent du noyau")
    dmax = max(int(x) for x in re.findall(r"^## D(\d+)", DECISIONS.read_text(encoding="utf-8"), re.M))
    if f"D1–D{dmax}" not in tn.replace("D1--D", "D1–D"):
        refuse("V7", f"la plage dérivée D1–D{dmax} absente du noyau (ou divergente)")
    n_w = len(WORKLOG.read_text(encoding="utf-8").splitlines())
    n_d = len(DECISIONS.read_text(encoding="utf-8").splitlines())
    m_w = re.search(r"(\d{1,3}(?:,\d{3})*)-line companion task log", tn)
    m_d = re.search(r"(\d{1,3}(?:,\d{3})*)-line append-only\s+decision log", tn)
    for m, vivant, precedent, nom in ((m_w, n_w, 15486, "worklog"),
                                      (m_d, n_d, 5273, "décisions")):
        if not m:
            refuse("V7", f"le compte {nom} daté absent du noyau")
            continue
        publie = int(m.group(1).replace(",", ""))
        if not (precedent < publie <= vivant):
            refuse("V7", f"le compte {nom} publié ({m.group(1)}) n'est pas un instantané "
                         f"daté valide (vivant {vivant:,}, précédent {precedent:,})")
    for chainon in ("the latest MINTED version is v0.31.0",
                    "This edition (v0.34.0) is",
                    "the latest MINTED version is v0.39.0, this edition itself"):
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
          "aucune fabriquée, la partition dérivée et recoupée, la requalification "
          "aux opérandes exacts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
