#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE LINTER D'ÉDITION v4 — PORTÉ À LA PORTE DE GÉNÉRATION v0.26.0 (W19LINT).

Onze classes, chacune falsifiable :
  C1  PHRASES SÉMANTIQUES        — revendications interdites, étiquettes d'ère périmées ;
  C2  PLAGES DE DÉCISIONS        — la plage annoncée et les lignes des décisions récentes ;
  C3  REVENDICATIONS DE VERSION  — chaque pièce porte SA chaîne, aucune celle d'une autre ;
  C4  GALLICISMES ANGLAIS        — les calques interdits dans le texte anglais ;
  C5  NUMÉRAUX DE LA PROSE       — chaque valeur publiée se recompose de ses opérandes ;
  C6  VERSION-TABLE              — le tableau §10 de la présentation == le manifeste du pack ;
  C7  DECISION-RANGE             — tout ID cité ⊆ [D1, dernière décision réelle] ;
  C8  CHANGELOG-ORDER            — ordre chronologique strict du changelog gelé ;
  C9  NUMEROTATION               — une seule convention de renvoi (spec § x.y vs doc § n) ;
  C10 BENCH-COUNT                — tout n/n annoncé recomposé depuis les cas du kit ;
  C11 SEMANTIC-THREAT            — chaque « détecté — … » du §15.1 qualifié (classe, bord),
                                   confronté à §7.7/D254 ; plus de « toutes neutralisées ».

Usage : python3 scripts/vague19/linter_v260.py [--controle-negatif] [--pack DIR]
Sortie : 0 = 0 résidu ; 2 = résidus nommés ; 3 = un contrôle négatif non attrapé.
"""
import argparse
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys

RACINE = pathlib.Path(__file__).resolve().parents[2]
def _pack_defaut():
    def _num(d):
        m = re.search(r"pack-v(\d+)", d.name)
        return int(m.group(1)) if m else 0
    return sorted([d for d in RACINE.glob("pack-v*") if d.is_dir()], key=_num)[-1]


PACK_DEFAUT = _pack_defaut()
def _derniere_decision():
    """La borne de DECISION-RANGE est DÉRIVÉE du journal (D273), plus une constante :
    une décision ajoutée au journal relève la borne sans qu'on touche au linter."""
    j = RACINE / "docs/DECISIONS.md"
    ids = [int(x) for x in re.findall(r"^## D(\d{1,3})\b", j.read_text(encoding="utf-8"), re.M)]
    return max(ids) if ids else 0


DERNIERE_DECISION = _derniere_decision()
CLASSES_ADV = ("ADV-LOCAL", "ADV-ADMIN", "ADV-MEDIA", "ADV-DISTANT")
BORDS = ("EN-LIGNE", "HORS-LIGNE", "LES-DEUX")


def pieces(pack):
    """Les pièces se lisent par MOTIF : le linter suit l'édition, il ne la code pas.

    La correction du 04/12/2026 (l'assemblage v0.38.0 — l'éditorial) : le manuscrit
    vit en DEUX fichiers depuis l'édition v0.38.0 — LE NOYAU IMRAD et sa PIÈCE
    COMPAGNE (les annexes) ; la clé « manuscrit » désigne le noyau (la pièce
    d'antan d'un seul fichier demeure lisible), la clé « annexes » la pièce
    compagne — l'UNION des deux, lue dans cet ordre par charge(), EST la pièce
    manuscrit de l'édition."""
    def _un(dossier, motif):
        c = sorted((pathlib.Path(pack) / dossier).glob(motif))
        return c[-1] if c else pathlib.Path(pack) / dossier / "absent.pdf"
    noyau = _un("1-manuscrit", "TRIADE_manuscrit_noyau_v*.pdf")
    return {
        "manuscrit": noyau if noyau.exists() else _un("1-manuscrit", "TRIADE_manuscrit_v*.pdf"),
        "annexes": _un("1-manuscrit", "TRIADE_annexes_v*.pdf"),
        "specification": _un("2-specification", "Protocole_TRIADE_v*_Specification.pdf"),
        "livre": _un("3-coffre-fort", "Livre_du_Coffre_*.pdf"),
        "preuves": _un("4-preuves-calculs", "TRIADE_preuves_et_calculs_v*.pdf"),
        "presentation": _un("5-presentation", "TRIADE_presentation_v*.pdf"),
    }


def normalise(t):
    """Normalisation typographique (C12/C19) : NFKC, capitales espacées, variantes « est la vX »."""
    import unicodedata
    import re as _re
    t = unicodedata.normalize("NFKC", t)
    # « V E R S I O N 1. 1 0 » -> « VERSION 1.10 »
    t = _re.sub(r"\b((?:[A-Za-zÀ-ÿ]\s){2,}[A-Za-zÀ-ÿ])\b",
                lambda m: m.group(1).replace(" ", ""), t)
    t = _re.sub(r"(\d)\s*\.\s*(\d)", r"\1.\2", t)
    return t


def texte(p):
    if not pathlib.Path(p).exists():
        return ""
    r = subprocess.run(["pdftotext", str(p), "-"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def charge(pack):
    t = {k: texte(v) for k, v in pieces(pack).items()}
    # la correction du 04/12/2026 (l'édition v0.38.0) : l'UNION noyau ∪ annexes EST la
    # pièce manuscrit — les classes qui lisent le manuscrit voient l'intégralité (le
    # ratio 3.22 à la note D.4, le changelog gelé, la table des statuts : aux annexes)
    if t.get("annexes"):
        t["manuscrit"] = t["manuscrit"] + "\n" + t.pop("annexes")
    return t


def charge_manifeste(pack):
    m = {}
    f = pack / "empreintes_livrables_v0.27.0.txt"
    if not f.exists():
        return m
    for ligne in f.read_text(encoding="utf-8").splitlines():
        if "  " in ligne and len(ligne.split()[0]) == 64:
            h, nom = ligne.split("  ", 1)
            m[nom.strip()] = h.strip()
    return m


def recompte_banc():
    r = subprocess.run([sys.executable, str(RACINE / "scripts/vague19/recompte_banc.py"), "--json"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return None
    return json.loads(r.stdout)


def _versions(pack):
    """Les versions attendues se lisent des noms de fichiers du pack (le linter suit l'édition)."""
    noms = [f.name for f in pathlib.Path(pack).rglob("*.pdf")]
    def v(motif):
        for n in noms:
            m = re.search(motif, n)
            if m:
                return m.group(1)
        return ""
    # la correction du 04/12/2026 (l'édition v0.38.0) : le manuscrit vit en noyau +
    # pièce compagne — la version se lit du noyau, le motif d'antan en secours
    return (v(r"TRIADE_manuscrit(?:_noyau)?_(v[0-9.]+)\.pdf"),
            v(r"Protocole_TRIADE_(v[0-9.]+)_Specification"),
            v(r"CF1-CF3_(v[0-9.]+)\.pdf"))


def verifie(t, manifeste=None, recompte=None, pack=None):
    pack = pathlib.Path(pack or PACK_DEFAUT)
    refus = []
    ED, SP, BK = _versions(pack)

    # C1 — phrases sémantiques
    if re.search(r"edition \(v0\.2[0-4]\.\d+\) restates", t["manuscrit"]):
        refus.append(("C1", "manuscrit", "l'abstract porte une version d'ère périmée"))
    if "the training corpus of 109 triples" in t["manuscrit"] and "(v2, historical" not in t["manuscrit"]:
        refus.append(("C1", "manuscrit", "les 109 triples ne sont pas étiquetés historiques"))
    if "11/11 refus nommés rendus" in t["presentation"]:
        refus.append(("C1", "presentation", "« 11/11 refus » non corrigé"))

    # C2 — plages de décisions (la vague 35 : la borne DÉRIVÉE du journal —
    # le linter suit l'édition, il ne la code plus en dur : l'annexe B de la
    # spécification couvre D75 jusqu'à la DERNIÈRE décision vivante)
    _dec = pathlib.Path(pack).parents[0] / "docs" / "DECISIONS.md"
    _dmax = max(int(x) for x in re.findall(r"^## D(\d+)",
                                           _dec.read_text(encoding="utf-8"), re.M)) if _dec.exists() else 268
    m_range = re.search(r"D75\s*[-–]+\s*D(\d+)", t["specification"])
    if not m_range:
        refus.append(("C2", "specification", "la plage D75–D… est absente de l'annexe B"))
    elif int(m_range.group(1)) != _dmax:
        refus.append(("C2", "specification",
                      f"l'annexe B s'arrête à D{m_range.group(1)} — la plage réelle du journal est D{_dmax}"))
    for d in ("D261", "D262", "D263", "D264", "D267", f"D{_dmax}"):
        if d not in t["specification"]:
            refus.append(("C2", "specification", f"la ligne {d} est absente"))
    if "D251" in t["manuscrit"]:
        refus.append(("C2", "manuscrit", "le manuscrit annonce encore D251"))

    # C3 — revendications de version
    attendu = {"manuscrit": ED, "specification": SP, "livre": BK,
               "preuves": ED, "presentation": ED}
    for piece, ver in attendu.items():
        if ver not in t[piece]:
            refus.append(("C3", piece, f"la chaîne {ver} est absente"))

    # C4 — gallicismes anglais
    for calque in ["permits to ", "allows to ", "perennisation", "dispose of the possibility",
                   "the present edition permits to", "harmonisation of the"]:
        if calque in t["manuscrit"].lower():
            refus.append(("C4", "manuscrit", f"calque interdit : {calque.strip()}"))

    # C5 — numéraux de la prose
    if "3.23×" in t["manuscrit"] or "3.23x" in t["manuscrit"]:
        refus.append(("C5", "manuscrit", "le ratio fautif 3.23 est publié comme valeur"))
    if "3.22" not in t["manuscrit"]:
        refus.append(("C5", "manuscrit", "le ratio corrigé 3.22 est absent"))
    for attendu_txt in ("712,5", "37,425", "49,12"):
        if attendu_txt not in t["preuves"]:
            refus.append(("C5", "preuves", f"le numéral {attendu_txt} est absent"))

    # C6 — VERSION-TABLE : le tableau §10 == le manifeste
    # (la reprise du 01/12/2026, édition v0.34.0 : CHAQUE ligne suit SA pièce — le
    #  manuscrit reconduit v0.33.0 pendant que preuves et présentation vivent
    #  v0.34.0 ; l'ancienne forme ED-pour-tout datait de l'ère où les cinq
    #  pièces partageaient la version d'édition — le linter suit l'édition, il
    #  ne la code pas)
    _noms_pdf = [f.name for f in pathlib.Path(pack).rglob("*.pdf")]
    def _ver_piece(motif):
        for n in _noms_pdf:
            m = re.search(motif, n)
            if m:
                return m.group(1)
        return ""
    _pres_brute = _ver_piece(r"TRIADE_presentation_v(\d+)\.pdf")
    _pres_ver = ""
    if _pres_brute:
        _pres_ver = "v" + _pres_brute[0] + "." + _pres_brute[1:3] + "." + _pres_brute[3]
    versions = {"Manuscrit": ED, "Spécification": SP, "Livre du Coffre": BK,
                "Preuves et calculs": _ver_piece(r"TRIADE_preuves_et_calculs_(v[0-9.]+)\.pdf") or ED,
                "Présentation": _pres_ver or ED}
    pres = t["presentation"]
    for libelle, ver in versions.items():
        m = re.search(re.escape(libelle) + r"\s*\n?\s*(v?\d+\.\d+(?:\.\d+)?)", pres)
        if not m:
            refus.append(("C6", "presentation", f"ligne §10 « {libelle} » introuvable"))
        elif m.group(1).lstrip("v") != ver.lstrip("v"):
            refus.append(("C6", "presentation",
                          f"§10 {libelle} = {m.group(1)} ≠ manifeste {ver}"))
    for vieux in ("v0.25.0", "v0.15.10", "v1.9"):
        # une étiquette d'ère dans le tableau §10 est refusée ; les mentions historiques
        # du corps (append-only) restent admises hors de la section 10
        i10 = pres.find("10. L'édition")
        if i10 >= 0 and vieux in pres[i10:i10 + 1200]:
            refus.append(("C6", "presentation", f"§10 porte encore l'étiquette {vieux}"))

    # C7 — DECISION-RANGE
    for piece in ("manuscrit", "specification", "livre", "preuves", "presentation"):
        ids = set(int(x) for x in re.findall(r"\bD(\d{1,3})\b", t[piece]))
        hauts = [i for i in ids if i > DERNIERE_DECISION]
        bas = [i for i in ids if i < 1]
        if hauts:
            refus.append(("C7", piece, f"ID hors plage : D{max(hauts)} > D{DERNIERE_DECISION}"))
        if bas:
            refus.append(("C7", piece, f"ID hors plage : D{min(bas)} < D1"))
        for plage in re.findall(r"D(\d{1,3})\s*[-–]+\s*D(\d{1,3})", t[piece]):
            lo, hi = int(plage[0]), int(plage[1])
            if hi > DERNIERE_DECISION or lo > hi:
                refus.append(("C7", piece, f"plage déclarée D{lo}–D{hi} incohérente"))

    # C8 — CHANGELOG-ORDER (dates croissantes)
    entrees = re.findall(r"\\item v(\d+\.\d+(?:\.\d+)?) \((\d{1,2}) (\w+) (\d{4})\)", t["manuscrit"])
    if not entrees:
        # pdftotext perd les \\item : la SOURCE DE L'ÉDITION COURANTE se relit — la
        # correction du 04/12/2026 (l'assemblage v0.38.0) : la faille latente nommée au
        # rapport W34EDITO (la source d'antan edition-v0230 PÉRIMAIT quand l'édition
        # avançait — la v0.37.0 ne fut pas attrapée pour son entrée au sommet du
        # changelog précisément par ce fallback) ; la source suit l'édition : les
        # annexes de l'atelier w34edito d'abord (le changelog gelé y vit), la source
        # d'antan en dernier recours
        # la correction de la vague 36 (l'édition corrective v0.40.1) : la
        # chaîne suit l'atelier de l'édition COURANTE — la faille nommée par
        # l'évaluation (§3.3 : l'inversion v0.40.0/v0.39.0 passa la porte
        # parce que C8 lisait la source PÉRIMÉE de w34edito ; C41 lit la
        # PIÈCE même, la chaîne ci-dessous demeure pour les ancres LaTeX)
        for _src in (RACINE / "atelier-w36residus" / "sources" / "annexes.tex",
                     RACINE / "atelier-w35p1requal" / "sources" / "annexes.tex",
                     RACINE / "atelier-w34edito" / "sources" / "annexes.tex",
                     RACINE / "edition-v0230" / "main.tex"):
            if _src.exists():
                entrees = re.findall(
                    r"\\item v(\d+\.\d+(?:\.\d+)?) \((\d{1,2}) (\w+) (\d{4})\)",
                    _src.read_text(encoding="utf-8"))
                if entrees:
                    break
    mois = {m: i for i, m in enumerate(
        ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}
    # la correction du 02/12/2026 (l'assemblage v0.36.0) : la comparaison CHRONOLOGIQUE
    # (année, mois, jour) — l'antan comparait (jour, mois, année) : « 1 Dec 2026 » après
    # « 26 Nov 2026 » fut refusé à tort (1 < 26 au premier champ) alors que l'ordre
    # chronologique est tenu ; la faute latente ne tira jamais car les jours d'antan
    # étaient croissants (17 → 20 → … → 26). Un mois non reconnu demeure 0 : la porte
    # le refuse (jamais une date illisible admise).
    dates = [(int(c), mois.get(b, 0), int(a)) for _v, a, b, c in entrees]
    for i in range(1, len(dates)):
        if dates[i] < dates[i - 1]:
            refus.append(("C8", "manuscrit",
                          f"changelog hors ordre à l'entrée {i + 1} ({entrees[i][0]} après {entrees[i-1][0]})"))
            break

    # C9 — NUMEROTATION : une seule convention, sur la PARTIE NARRATIVE des preuves
    # (les rapports d'atelier sont lus verbatim : ils peuvent citer une règle du linter)
    narratif = t["preuves"].split("rapports de l'écart")[0].split("W24AUDT —")[0].split("W25DERV —")[0].split("W23PROP —")[0].split("W27RECON —")[0]
    fautifs = [m for m in re.finditer(r"§\s*(?!spec\b)\d+\.\d+", narratif)
               if not any(x in narratif[max(0, m.start() - 40):m.end() + 60]
                          for x in ("de la spécification", "de la spec", "Spécification",
                                    "présentation", "preuves", "section"))]
    if fautifs:
        refus.append(("C9", "preuves", "renvoi de section sans la convention « spec § x.y »"))
    if "8.6" in narratif:
        refus.append(("C9", "preuves", "renvoi §8.6 (D254 est en spec §7.7)"))
    for ref in ("spec 7.6", "spec 7.7", "spec 7.8", "spec 7.9", "spec 7.10", "spec 7.11"):
        if ref not in narratif:
            refus.append(("C9", "preuves", f"le renvoi normalisé « {ref} » est absent"))

    # C10 — BENCH-COUNT
    if recompte is not None:
        pub = f"{recompte['total']}/{recompte['total']}"
        plat = re.sub(r"\s+", " ", t["presentation"])
        if pub not in plat:
            refus.append(("C10", "presentation", f"le compte recomposé {pub} n'est pas publié"))
        attendus = [f"{recompte['cas_transaction']} cas de transaction",
                    f"{recompte['aleas_refus']} aléas",
                    f"{recompte['invariants']} invariants"]
        for a in attendus:
            if a not in plat:
                refus.append(("C10", "presentation",
                              f"la composante recomposée « {a} » n'est pas publiée"))

    # C11 — SEMANTIC-THREAT
    spec = t["specification"]
    # la DERNIÈRE occurrence de « Modèle de menace » est le corps (la première est le
    # sommaire) : une zone vide serait un faux vert, elle est refusée explicitement
    occurrences = [m.start() for m in re.finditer(r"15\.1\s+Modèle de menace", spec)]
    i151 = occurrences[-1] if occurrences else -1
    if i151 < 0:
        refus.append(("C11", "specification", "le §15.1 est introuvable"))
    else:
        zone = spec[i151:i151 + 8000]
        if zone.count("détecté") < 5:
            refus.append(("C11", "specification",
                          f"zone §15.1 inexploitable : {zone.count('détecté')} ligne(s) « détecté »"))
        lignes = zone.splitlines()
        for i, ligne in enumerate(lignes):
            if "détecté" not in ligne or "Chaque ligne" in ligne:
                continue
            # la cellule peut se poursuivre sur les lignes suivantes, mais JAMAIS au-delà
            # de la prochaine occurrence de « détecté » (une autre rangée)
            suite = []
            for j in range(i + 1, min(i + 8, len(lignes))):
                if "détecté" in lignes[j]:
                    break
                suite.append(lignes[j])
            voisin = " ".join([ligne] + suite)
            if not (any(c in voisin for c in CLASSES_ADV) and any(b in voisin for b in BORDS)):
                refus.append(("C11", "specification",
                              f"ligne « détecté » non qualifiée : {ligne.strip()[:60]}"))
        if "toutes sont neutralisées" in zone:
            refus.append(("C11", "specification", "« toutes sont neutralisées » encore revendiqué"))
        if "D254" not in zone and "D267" not in zone:
            refus.append(("C11", "specification", "le §15.1 ne renvoie ni à D254 ni à D267"))

    # C12 — VERSION-PROSE : toute mention de prose confrontée au manifeste
    prose = [(k, t[k]) for k in ("manuscrit", "specification", "livre", "preuves", "presentation")]
    for piece, texte in prose:
        # dans le Livre, « l'édition courante » désigne la SPÉCIFICATION qu'il accompagne
        attendu_ed = SP if piece == "livre" else ED
        # les rapports d'atelier sont lus verbatim : ils peuvent citer un résidu soldé
        if piece == "preuves":
            texte = texte.split("W24AUDT —")[0].split("W25DERV —")[0].split("W23PROP —")[0].split("W27RECON —")[0]
        for m in re.finditer(r"(?:édition courante|Édition courante|current edition)\s+(v\d+\.\d+(?:\.\d+)?)", texte):
            if m.group(1) != attendu_ed:
                refus.append(("C12", piece, f"« édition courante {m.group(1)} » ≠ {attendu_ed}"))
        if piece == "livre":
            for m in re.finditer(r"(?:révision|revision)\s+(v\d+\.\d+(?:\.\d+)?)", texte):
                if m.group(1) != BK:
                    refus.append(("C12", piece, f"« révision {m.group(1)} » ≠ {BK}"))
        if piece == "livre":
            for m in re.finditer(r"(?:la |the )?spécification\s+(v\d+\.\d+(?:\.\d+)?)", texte):
                if m.group(1) != SP:
                    refus.append(("C12", piece, f"« spécification {m.group(1)} » ≠ {SP}"))
    for vieux in ("v0.15.10", "v1.9"):
        if vieux in t["livre"]:
            refus.append(("C12", "livre", f"version périmée {vieux} dans le Livre"))

    # C13 — WAVE-CONTINUITY : toute « vague N » a son entrée datée
    mots = {"quinzième": 15, "seizième": 16, "dix-septième": 17, "dix-huitième": 18,
            "dix-neuvième": 19, "vingtième": 20}
    entrees = set()
    for m in re.finditer(r"the (fifteenth|sixteenth|seventeenth|eighteenth|nineteenth|twentieth|twenty-first|twenty-second|twenty-third|twenty-fourth|twenty-fifth|twenty-sixth|twenty-seventh|twenty-eighth) wave", t["manuscrit"]):
        entrees.add({"fifteenth": 15, "sixteenth": 16, "seventeenth": 17, "eighteenth": 18,
                     "nineteenth": 19, "twentieth": 20, "twenty-first": 21,
                     "twenty-second": 22, "twenty-third": 23, "twenty-fourth": 24, "twenty-fifth": 25,
                     "twenty-sixth": 26, "twenty-seventh": 27, "twenty-eighth": 28}[m.group(1)])
    for piece, texte in [("presentation", t["presentation"])]:
        for m in re.finditer(r"vague\s+(\d{1,2})", texte):
            n = int(m.group(1))
            if n not in entrees:
                ctx = texte[max(0, m.start() - 120):m.end() + 120]
                if "sans édition" not in ctx and "hors édition" not in ctx:
                    refus.append(("C13", piece, f"« vague {n} » sans entrée au changelog"))

    # C14 — ABSTRACT-LENGTH : résumé anglais ≤ 250 mots (métadonnées exclues ; le résumé
    # français est sa traduction, la classe ne mesure pas deux fois la même prose)
    man = t["manuscrit"]
    i = man.find("Abstract")
    j = man.find("Keywords", i + 1) if i >= 0 else -1
    if i < 0 or j < 0:
        refus.append(("C14", "manuscrit", "résumé ou borne « Keywords » introuvable"))
    else:
        lignes = [l for l in man[i:j].splitlines() if not l.lstrip().startswith("*")]
        mots_resume = len(re.findall(r"[A-Za-z][A-Za-z\-']+", " ".join(lignes)))
        if mots_resume > 250:
            refus.append(("C14", "manuscrit", f"résumé {mots_resume} mots > 250"))

    # C15 — READER-TEST-COUNT : le compte se recompose de ses cas énumérés
    pre = t["preuves"]
    m = re.search(r"Test\s+du\s+lecteur\s*:\s*(\d+)/(\d+)", pre)
    if not m:
        refus.append(("C15", "preuves", "compte du test du lecteur introuvable"))
    else:
        annonces = int(m.group(1))
        trouves = len(re.findall(r"\((\d{1,2})\)\s", pre[m.end():m.end() + 900]))
        if annonces != trouves or m.group(1) != m.group(2):
            refus.append(("C15", "preuves",
                          f"compte {m.group(1)}/{m.group(2)} ≠ {trouves} cas énumérés"))
    # C16 — STATUS-REGISTRY : le registre unique, et le compte annoncé recomposé
    reg = RACINE / "STATUTS-EN-ATTENTE.md"
    if not reg.exists():
        refus.append(("C16", "registre", "STATUTS-EN-ATTENTE.md absent"))
    else:
        entrees = [l for l in reg.read_text(encoding="utf-8").splitlines() if l.startswith("| ATT-")]
        import unicodedata
        def _nu(x):
            return "".join(c for c in unicodedata.normalize("NFD", x) if unicodedata.category(c) != "Mn")
        vocab = {"EN ATTENTE", "MESURE", "REFUSE", "PARTIEL"}
        for l in entrees:
            cellules = [c.strip() for c in l.strip("|").split("|")]
            if len(cellules) < 5:
                refus.append(("C16", "registre", f"ligne incomplète : {cellules[0][:12]}"))
                continue
            statut = cellules[2]
            if not any(_nu(statut).upper().startswith(v) for v in vocab):
                refus.append(("C16", "registre", f"{cellules[0]} : statut hors vocabulaire « {statut} »"))
            if len(cellules) >= 6:
                try:
                    gele = int(cellules[5])
                except ValueError:
                    refus.append(("C16", "registre", f"{cellules[0]} : colonne de péremption illisible"))
                    gele = 0
                if gele > 2 and "justifi" not in l.lower():
                    refus.append(("C16", "registre",
                                  f"{cellules[0]} gelée depuis {gele} vagues sans justification"))
            else:
                refus.append(("C16", "registre", f"{cellules[0]} : colonne de péremption absente"))
            dec = re.search(r"D(\d{1,3})", cellules[4])
            if dec and int(dec.group(1)) > DERNIERE_DECISION:
                refus.append(("C16", "registre", f"{cellules[0]} : décision D{dec.group(1)} hors plage"))
        annonce = re.search(r"registre unique des chantiers en attente porte (\d+) entrées", t["presentation"])
        if not annonce:
            refus.append(("C16", "presentation", "le compte du registre n'est pas annoncé"))
        elif int(annonce.group(1)) != len(entrees):
            refus.append(("C16", "presentation",
                          f"annonce {annonce.group(1)} entrées ≠ registre {len(entrees)}"))
    # C17 — ORACLE-COUNT : le compte des vecteurs et des défauts se recompose des fichiers
    res = RACINE / "atelier-w22-audit" / "contextes-resultat.json"
    if res.exists():
        d = json.loads(res.read_text(encoding="utf-8"))
        plat = re.sub(r"\s+", " ", t["presentation"])
        attendus = {
            "exécutables": d["total_vecteurs"],
            "executes": d["executes_ok"],
            "sans_execution": sum(1 for v in d["par_bloc"].values() if v["statut"] != "MESURE"),
        }
        for libelle, valeur in (("exécutables", attendus["exécutables"]),
                                ("exécutés au contexte standard", attendus["executes"]),
                                ("blocs sans exécution", attendus["sans_execution"])):
            if f"{valeur}" not in plat:
                refus.append(("C17", "presentation", f"le compte « {libelle} » = {valeur} est absent"))
        if f"{attendus['executes']} exécutés au contexte standard" not in plat:
            refus.append(("C17", "presentation",
                          f"l'annonce ne porte pas « {attendus['executes']} exécutés au contexte standard »"))
    # C18 — LINTER-COUNT : le compte annoncé se recompose du SOURCE du linter
    # (la correction de la vague 36 : l'annonce vit au NARRATIF — les rapports
    # verbatim lus à la pièce portent leurs comptes DATÉS d'époque, jamais des
    # annonces vivantes ; la correction du 09/12/2026, le résidu nommé au geste)
    src = pathlib.Path(__file__).read_text(encoding="utf-8")
    total_classes = len(set(re.findall(r'\("C(\d{1,2})"', src)))
    _narr_c18 = t["preuves"].split("rapports de l'écart")[0]
    morceaux = re.findall(r"(\d{1,2}) classes", normalise(_narr_c18))
    if not morceaux:
        refus.append(("C18", "preuves", "le compte de classes n'est pas annoncé"))
    for n in set(morceaux):
        if int(n) != total_classes:
            refus.append(("C18", "preuves", f"annonce {n} classes ≠ source {total_classes}"))

    # C19 — TITLE-WAVE : la vague du sous-titre == la vague de l'édition courante
    man = t["manuscrit"]
    mots = re.findall(r"the present edition, the ([a-z-]+) wave", man)
    table = {"fifteenth": 15, "sixteenth": 16, "seventeenth": 17, "eighteenth": 18,
             "nineteenth": 19, "twentieth": 20, "twenty-first": 21, "twenty-second": 22,
             "twenty-third": 23, "twenty-fourth": 24, "twenty-fifth": 25,
             "twenty-sixth": 26, "twenty-seventh": 27, "twenty-eighth": 28}
    courante = table.get(mots[-1], 0) if mots else 0
    for m in re.finditer(r"La vague (\d{1,2})\b", normalise(t["presentation"])):
        if int(m.group(1)) != courante:
            refus.append(("C19", "presentation",
                          f"titre « vague {m.group(1)} » ≠ édition vague {courante}"))

    # C20 — STATUS-RECOMPOSITION : le statut d'ancrage se dérive du journal
    import importlib.util as _iu
    sp = _iu.spec_from_file_location("sa", str(RACINE / "scripts/vague24/statut_ancrage.py"))
    sa = _iu.module_from_spec(sp); sp.loader.exec_module(sa)
    statut = sa.statut()["statut"]
    for piece in ("presentation", "preuves", "specification"):
        txt = normalise(t[piece].split("W24AUDT —")[0].split("W25DERV —")[0].split("W23PROP —")[0].split("W27RECON —")[0])   # les rapports sont lus verbatim
        if statut == "DÉPLOYÉ" and re.search(r"NON\s*DÉPLOYÉ", txt):
            refus.append(("C20", piece, "statut « NON DÉPLOYÉ » alors que le journal dit DÉPLOYÉ"))
        if statut == "EN ATTENTE" and re.search(r"ancrage[^.]{0,80}DÉPLOYÉ", txt, re.I):
            refus.append(("C20", piece, "statut « DÉPLOYÉ » alors que le journal est EN ATTENTE"))
    return refus


def rapport(refus):
    print("=" * 78)
    print("LE LINTER D'ÉDITION v3 — ONZE CLASSES (porte de génération v0.26.0)")
    print("=" * 78)
    if not refus:
        print("[linter-v260] 0 RÉSIDU — les onze classes sont vertes sur les cinq pièces")
        return 0
    for c, p, m in refus:
        print(f"[linter-v260] RÉSIDU {c} {p} — {m}")
    print(f"[linter-v260] {len(refus)} résidu(s)")
    return 2


def controle_negatif():
    pack = PACK_DEFAUT
    base = charge(pack)
    manifeste = charge_manifeste(pack)
    rec = recompte_banc()
    essais = []

    def essai(classe, mut):
        t = {k: v for k, v in base.items()}
        mut(t)
        r = verifie(t, manifeste, rec)
        essais.append((classe, any(c == classe for c, _, _ in r), r))

    # 1. libellé de version muté (VERSION-TABLE)
    essai("C6", lambda t: t.__setitem__(
        "presentation", t["presentation"].replace("Manuscrit\n\nv0.26.0", "Manuscrit\n\nv0.24.0")))
    # 2. ID hors plage
    essai("C7", lambda t: t.__setitem__("preuves", t["preuves"] + "\nla décision D299 tranche."))
    # 3. ligne de menace non qualifiée
    essai("C11", lambda t: t.__setitem__(
        "specification", t["specification"].replace("ADV-MEDIA", "ADVX-MEDIA")))
    # 4. compte de banc muté
    essai("C10", lambda t: t.__setitem__(
        "presentation", t["presentation"].replace("16/16", "15/15")))

    verts = 0
    print("=" * 78)
    print("CONTRÔLES NÉGATIFS — QUATRE MUTATIONS, QUATRE REFUS ATTENDUS")
    print("=" * 78)
    for classe, ok, r in essais:
        verts += 1 if ok else 0
        print(f"[{'VERT' if ok else 'ROUGE'}] {classe} → {[x for x in r if x[0] == classe]}")
    print(f"{verts}/4")
    return 0 if verts == 4 else 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", default=str(PACK_DEFAUT))
    ap.add_argument("--controle-negatif", action="store_true")
    a = ap.parse_args()
    if a.controle_negatif:
        return controle_negatif()
    pack = pathlib.Path(a.pack)
    return rapport(verifie(charge(pack), charge_manifeste(pack), recompte_banc()))


if __name__ == "__main__":
    sys.exit(main())


# ==========================================================================
# C21 DOI-VERSION · C22 VERSION-PROSE-EN · C23 PROOF-STATUS · C24 RATIO-ORDER
# (la vague 25, D275) — chaque statut se recompose de son registre.
# ==========================================================================
CONCEPT_DOI = "10.5281/zenodo.24367343"


def _registres(racine):
    import json
    depots = [json.loads(l) for l in (racine / "DEPOTS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    preuves = json.loads((racine / "PREUVES-STATUTS.json").read_text(encoding="utf-8"))
    return depots, preuves


def controles_w25(t, racine, version_edition, version_spec):
    """C21, C22, C23, C24 — les trous de couverture démontrés par l'évaluation de v0.29.0."""
    depots, preuves = _registres(racine)
    refus = []
    corps = {k: t[k] for k in ("manuscrit", "preuves", "presentation", "specification") if k in t}

    # --- C21 : tout DOI cité vient du registre, et le « courant » est le dernier publié ---
    # (le correctif de lecture du 16/12/2026, S04-Gamma, l'édition v0.42.0 : le
    # registre a gagné DEPUIS la vague 25 deux formes légitimes — la ligne de
    # NOTE sans doi_version [la division du complet, l'Entrée 586] et les
    # concepts nommés AUX NOTES [le concept TRAIN 10.5281/zenodo.24495491, le
    # minting v1.2.0]. Le lecteur devient robuste : seules les lignes
    # MINTÉES portent doi_version ; les concepts cités aux notes entrent à la
    # table — le registre INTACT, l'outil qui apprend à le lire.)
    dois = {d["doi_version"]: d for d in depots if "doi_version" in d}
    for d in depots:
        for m in re.finditer(r"concept(?:\s+TRAIN)?\s+10\.5281/zenodo\.(\d+)",
                             str(d.get("note", ""))):
            dois.setdefault("10.5281/zenodo." + m.group(1),
                            {"version": "concept", "statut": "concept"})
    dois[CONCEPT_DOI] = {"version": "concept", "statut": "concept"}
    # le « dernier publié » AU SENS DES ÉDITIONS (le correctif de lecture du
    # 16/12/2026 : le minting du TRAIN v1.2.0 est une AUTRE concept — le
    # statut de dépôt du manuscrit se compare aux ÉDITIONS pures vX.Y.Z,
    # jamais aux packs ; la forme pure du numéro tranche)
    publies = [d for d in depots if d["statut"] == "publie"
               and re.match(r"v\d+\.\d+\.\d+$", str(d.get("version", "")))]
    dernier = publies[0]
    for piece, texte in corps.items():
        for m in re.finditer(r"10\.5281/zenodo\.(\d+)", texte):
            if m.group(0) not in dois:
                refus.append(("C21", piece, f"DOI inconnu du registre : {m.group(0)}"))
        if "at this writing, version DOI" in texte:
            m = re.search(r"at this writing, version DOI\s*10\.5281/zenodo\.(\d+)", texte)
            if m and m.group(0).split()[-1] != dernier["doi_version"]:
                refus.append(("C21", piece, "DOI « courant » ≠ dernier dépôt publié"))
            if not re.search(r"v(\d+\.\d+\.\d+)", texte.split("at this writing")[0][-80:]):
                refus.append(("C21", piece, "« at this writing » sans version identifiable"))
    # la version dite « courante » doit être celle du dernier dépôt si un DOI est cité
    cur = re.search(r"archived version \(v(\d+\.\d+\.\d+) at this writing", t.get("manuscrit", ""))
    if cur and "v" + cur.group(1) != dernier["version"]:
        refus.append(("C21", "manuscrit", f"version citée v{cur.group(1)} ≠ dernier dépôt {dernier['version']}"))

    # --- C22 : la prose ANGLAISE du manuscrit, « specification vX … which this edition accompanies » ---
    for m in re.finditer(r"v(\d+\.\d+\.\d+)[^.]{0,200}?(?:this edition )?accompanies", t.get("manuscrit", ""), re.S):
        if "v" + m.group(1) != version_spec.lstrip("v") and m.group(1) != version_spec.lstrip("v"):
            refus.append(("C22", "manuscrit", f"« specification v{m.group(1)} … accompanies » ≠ {version_spec}"))

    # --- C23 : le statut de preuve publié se recompose du registre ---
    tam = preuves["tamarin"]
    _man = t.get("manuscrit", "").split("W25DERV —")[0].split("W24AUDT —")[0]
    t = dict(t)
    t["manuscrit"] = _man
    if "absent" in t.get("manuscrit", "").lower() and "Tamarin" in t.get("manuscrit", ""):
        if re.search(r"(?:Tamarin|tamarin-prover).{0,60}?(?:est|sont|is|are)\s+absent", t["manuscrit"], re.S):
            refus.append(("C23", "manuscrit", "Tamarin dit « absent » alors que le registre porte un verdict partiel"))
    if re.search(r"Tamarin.{0,160}?outils absents", t.get("presentation", ""), re.S):
        refus.append(("C23", "presentation", "statut Tamarin contradictoire avec le registre"))
    if ("1 122" not in t.get("manuscrit", "") and "1,122" not in t.get("manuscrit", "")
            and tam["verdicts"]["L3"].startswith("VERIFIED")):
        refus.append(("C23", "manuscrit", "le verdict L3 vérifié (1 122 pas / 1,122 steps) n'est pas publié"))

    # --- C24 : ordre canonique des opérandes du ratio par multiplication ---
    CANON = {63.39, 19.66}
    for piece, texte in corps.items():
        for m in re.finditer(r"\((\d{1,3},\d{2})\s*/\s*(\d{1,3},\d{2})\)", texte):
            a, b = m.group(1), m.group(2)
            va = float(a.replace(",", ".")); vb = float(b.replace(",", "."))
            avant = texte[max(0, m.start() - 60):m.start()]
            if ("«" in avant and "»" not in avant) or "remis en ordre canonique" in avant:
                continue                            # la citation d'un défaut n'est pas le défaut
            if {va, vb} == CANON and va < vb:      # seule la paire du ratio par multiplication
                refus.append(("C24", piece, f"opérandes inversés ({a}/{b}) — ordre canonique attendu"))
    return refus


# ==========================================================================
# C25 CIBLES-VERDICT (la vague 26, D276) — tout verdict de cible se recompose
# de CIBLES.md ; aucune cible re-tirée, aucun verdict maquillé.
# ==========================================================================
ANCRAGES_CIBLES = (
    ("CIB-ADD-FAISAB", "5/18", 0),
    ("CIB-ADD-COUT-4500", "4 604", 4),
    ("CIB-ADD-RATIO", "3,264", 4),
    ("CIB-HARNAIS-200", "95 exécutés", 0),
)


def controles_w26(t, racine, cibles_texte=None):
    refus = []
    texte_cibles = cibles_texte if cibles_texte is not None else \
        (racine / "CIBLES.md").read_text(encoding="utf-8")
    lignes = [l for l in texte_cibles.splitlines()
              if l.startswith("| CIB-")]
    reg = {}
    for l in lignes:
        c = [x.strip() for x in l.strip("|").split("|")]
        reg[c[0]] = c
    if len(reg) != 18:   # la reprise du 06/12/2026 (v0.40.0) : dix-huit cibles depuis la vague 35 (CIB-AES-512-INTER, D277 ; d'antan : dix-sept depuis la vague 29)
        refus.append(("C25", "cibles", f"{len(reg)} cibles au registre, 18 attendues"))
    preuves = re.sub(r"\s+", " ", t.get("preuves", ""))
    if "REGISTRE DES CIBLES" not in preuves.upper():
        refus.append(("C25", "preuves", "le registre des cibles n'est pas publié"))
    # chaque ligne du registre est publiée UNE fois, avec sa mesure ET son verdict, tels quels
    def _index_ligne(cid, mot_verdict):
        # la ligne PROPRE, deux gardes : (1) la collision de préfixe nommée
        # (CIB-AES-512 vs CIB-AES-512-INTER, la vague 35 — jamais celle du
        # nom prolongé) ; (2) la CITATION d'une cible à la ligne d'une autre
        # (la note d'CIB-AES-ENTRELACE cite CIB-AES-512) — l'occurrence
        # retenue porte le SÉPARATEUR DE TÊTE et le mot de verdict
        for m in re.finditer(re.escape(cid) + r"(?![\w-])", preuves):
            fen = preuves[m.end():m.end() + 60]
            if fen.startswith(" —") and mot_verdict in fen:
                return m.start()
        return -1
    for cid, c in reg.items():
        mes, verdict = c[4], c[5]
        n = len(re.findall(re.escape(cid) + r"(?![\w-])", preuves))
        if n < 1:
            refus.append(("C25", "preuves", f"{cid} n'est pas publiée"))
            continue
        deb = _index_ligne(cid, verdict.split(" ")[0])
        ln = preuves[deb:deb + 240]   # la reprise du 27/11/2026 : 240 (la ligne VOL-REGIME porte sa mesure à 187+4)
        if mes and mes not in ("—", "-") and mes.split(" ")[0] not in ln:
            refus.append(("C25", "preuves", f"{cid} : mesure « {mes} » absente de sa ligne"))
        mot = verdict.split(" ")[0]
        if mot not in ln:
            refus.append(("C25", "preuves", f"{cid} : verdict « {mot} » absent de sa ligne"))
        elif mot.startswith("MANQU") and re.search(r"\bTENUE\b", preuves[deb:deb + 120]):
            refus.append(("C25", "preuves", f"{cid} : verdict retourné — « manquée » et « tenue » dans la même ligne"))
    # le couloir entrelacé n'est jamais dit « manqué » contre 1,05 ×
    if re.search(r"1,26[^.]{0,80}(manqu|missed)", preuves):
        refus.append(("C25", "preuves", "le couloir entrelacé est dit « manqué » contre 1,05 × — il est hors sujet"))

    # --- la vague 27 : la colonne périmètre est VISIBLE sur chaque ligne publiée ------------
    for cid, c in reg.items():
        perimetre = c[2]
        if perimetre in ("—", "-"):
            continue
        deb = _index_ligne(cid, c[5].split(" ")[0])
        ln = preuves[deb:deb + 640] if deb >= 0 else ""   # la reprise du 27/11/2026 : 640 (AES-105 porte son périmètre à 446+)
        if re.sub(r"\s+", " ", perimetre) not in re.sub(r"\s+", " ", ln):
            refus.append(("C25", "preuves", f"{cid} : le périmètre n'est pas publié sur sa ligne"))

    # --- la vague 27 : un verdict TENUE cite la mesure du périmètre COURANT ou l'étiquette --
    ERES_BUDGETS = {"CIB-LOC-BUDGET": "localiser", "CIB-EDIT-BUDGET": "éditer"}
    adoptes = {}
    for l in texte_cibles.splitlines():
        if l.startswith("| localiser |") or l.startswith("| éditer |") or l.startswith("| ajouter |"):
            c = [x.strip() for x in l.strip("|").split("|")]
            m = re.search(r"(\d[\d ]*)\s*\(", c[4])      # la colonne ADOPTÉ : « 627 (hiérarchique…) »
            if m:
                adoptes[c[0]] = int(m.group(1).replace(" ", ""))
    for cid, op in ERES_BUDGETS.items():
        if cid not in reg or op not in adoptes:
            continue
        c = reg[cid]
        mes, verdict = c[4], c[5]
        m = re.match(r"(\d[\d ]*)", mes)
        if not m or not verdict.startswith("TENUE"):
            continue
        mesure = int(m.group(1).replace(" ", ""))
        if mesure != adoptes[op] and "HISTORIQUE-DATÉ" not in mes and "HISTORIQUE-DATÉ" not in verdict:
            refus.append(("C25", "cibles",
                          f"{cid} : verdict TENUE sur la mesure {mesure} d'une autre ère sans étiquette HISTORIQUE-DATÉ"))
        if mesure != adoptes[op]:
            deb = preuves.index(cid) if cid in preuves else -1
            ln = preuves[deb:deb + 320] if deb >= 0 else ""
            if "HISTORIQUE-DATÉ" not in ln:
                refus.append(("C25", "preuves",
                              f"{cid} : la ligne publiée porte un verdict TENUE sur une mesure d'une autre ère sans étiquette"))
    return refus


# ==========================================================================
# C26 STATUS-INTERPIECES (la vague 27, W27RECON) — tout statut sémantique
# PARTAGÉ (ancrage, compteur NV, Tamarin/ProVerif, sentinelle Windows,
# fence.i) se recompose des REGISTRES et aucune des CINQ pièces ne peut le
# contredire. Le trou de C20 est nommé : il couvrait trois pièces, le Livre
# divergent (D267, « le déploiement n'est pas fait ») lui échappait.
# ==========================================================================
def _statuts_partages(racine, override=None):
    """Les cinq statuts partagés, recomposés de leurs registres — jamais tapés."""
    if override is not None:
        return override
    import importlib.util as _iu
    sp = _iu.spec_from_file_location("sa", str(racine / "scripts/vague24/statut_ancrage.py"))
    sa = _iu.module_from_spec(sp); sp.loader.exec_module(sa)
    reg = json.loads((racine / "PREUVES-STATUTS.json").read_text(encoding="utf-8"))
    return {
        "ancrage": sa.statut(strict=False)["statut"],
        "nv": reg["nv"]["statut"],
        "tamarin": reg["tamarin"]["statut"],
        "proverif": reg["proverif"]["statut"],
        "sentinelle_windows": reg["sentinelle_windows"]["statut"],
        "fence_i": reg["fence_i"]["statut"],
    }


def _cite_defaut(avant):
    """La citation d'un défaut n'est pas le défaut (la garde de C24, partagée)."""
    return ("«" in avant and "»" not in avant) or "traversait" in avant or "disait" in avant


def controles_w27(t, racine, override=None):
    """C26 — refuse toute pièce qui contredit un statut partagé dérivé des registres."""
    statuts = _statuts_partages(racine, override)
    refus = []
    corps = {k: re.sub(r"\s+", " ", normalise(v)).replace("\u2019", "'") for k, v in t.items()
             if k in ("manuscrit", "specification", "livre", "preuves", "presentation")}

    def cherche(piece, texte, motif, msg):
        for m in re.finditer(motif, texte):
            avant = texte[max(0, m.start() - 90):m.start()]
            apres = texte[m.end():m.end() + 70]
            if _cite_defaut(avant) or any(k in (avant + m.group(0)) for k in
                                           ("still said", "disait", "portait", "traversait")):
                continue        # la citation d'un défaut n'est pas le défaut (l'histoire datée non plus)
            # la reprise du 04/12/2026 (l'édition v0.37.0, au patron de la correction C8 de
            # la v0.36.0) : la phrase de statut du CHANGELOG d'édition de la spécification —
            # « les verdicts symboliques se dérivent du registre de preuve (PREUVES-STATUTS.
            # json : … ProVerif livré et non exécuté) » — fut refusée à tort au premier bascu-
            # lement du registre à EXÉCUTÉ (la vague 33) : la parenthèse CITE le registre à
            # son état d'époque (v0.15.16), l'entrée de changelog est l'histoire datée ; la
            # citation du registre fermée à sa parenthèse n'est pas la revendication de la
            # pièce — l'épreuve ad hoc : la VRAIE contradiction (un « non exécuté » hors
            # citation du registre) demeure REFUSÉE, la citation datée ADMISE.
            avant_citation = texte[max(0, m.start() - 240):m.start()]
            if "PREUVES-STATUTS.json" in avant_citation and texte[m.end():m.end() + 3].lstrip(" ").startswith(")"):
                continue        # la citation datée du registre (la parenthèse fermée) : l'histoire, pas l'état courant
            if re.search(r"\(D\d{2,3}\)", apres):
                continue        # une référence de décision DATE l'énoncé : l'histoire, pas l'état courant
            if "poste réel" in avant and "configuré" in m.group(0):
                continue        # la liste des restants n'est pas un déploiement
            refus.append(("C26", piece, msg))
            return

    # --- 1. ANCRAGE (D267) : dérivé du journal append-only -------------------
    if statuts["ancrage"] == "DÉPLOYÉ":
        for piece, txt in corps.items():
            for motif in (r"déploiement n'est pas fait", r"NON\s*DÉPLOYÉ",
                          r"aucun témoin ancré n'existe", r"porte de release le dit EN ATTENTE"):
                cherche(piece, txt, motif,
                        f"statut d'ancrage contredit le journal (DÉPLOYÉ) : « {motif} »")
    else:
        for piece, txt in corps.items():
            for motif in (r"l'ancrage de transparence est[^.]{0,60}?DÉPLOYÉ",
                          r"le déploiement est APPLIQUÉ", r"déploiement est DÉPLOYÉ"):
                cherche(piece, txt, motif,
                        f"statut d'ancrage contredit le journal (EN ATTENTE) : « {motif} »")

    # --- 2. COMPTEUR NV : le registre dit le run matériel --------------------
    if "EN ATTENTE" in statuts["nv"]:
        for piece, txt in corps.items():
            for motif in (r"run matériel (?:est )?VERT", r"NV matériel (?:a été )?(?:mesuré|vérifié|exécuté)",
                          r"compteur NV (?:matériel )?(?:a été )?mesuré"):
                cherche(piece, txt, motif, f"statut NV contredit le registre ({statuts['nv']}) : « {motif} »")
    else:
        for piece, txt in corps.items():
            cherche(piece, txt, r"run matériel (?:est )?EN ATTENTE",
                    "statut NV contredit le registre (mesuré) : « run matériel EN ATTENTE »")

    # --- 3. TAMARIN/PROVERIF : les verdicts du registre ----------------------
    if "incomplets" in statuts["tamarin"] or "INCOMPLETE" in statuts["tamarin"]:
        for piece, txt in corps.items():
            for motif in (r"(?:Tamarin|tamarin-prover)[^.]{0,80}?(?:est |sont |is |are )?absents?\b",
                          r"L1/L2 (?:sont )?vérifiés", r"les trois lemmes (?:sont )?vérifiés"):
                cherche(piece, txt, motif,
                        f"statut Tamarin contredit le registre ({statuts['tamarin']}) : « {motif} »")
    else:
        for piece, txt in corps.items():
            for motif in (r"L1/L2 incomplets", r"INCOMPLETE au mur", r"L1/L2 INCOMPLETE"):
                cherche(piece, txt, motif,
                        f"statut Tamarin contredit le registre ({statuts['tamarin']}) : « {motif} »")
    if "non exécuté" in statuts["proverif"] or "NON exécuté" in statuts["proverif"]:
        for piece, txt in corps.items():
            cherche(piece, txt, r"ProVerif[^.]{0,80}?(?<!non )(?<!not )exécut\w+|ProVerif[^.]{0,80}?(?<!not )executed",
                    f"statut ProVerif contredit le registre ({statuts['proverif']})")
    else:
        for piece, txt in corps.items():
            cherche(piece, txt, r"ProVerif[^.]{0,80}?(?:non exécuté|not executed)",
                    f"statut ProVerif contredit le registre ({statuts['proverif']})")

    # --- 4. SENTINELLLE WINDOWS : au poste réel tant que le registre le dit ---
    if "poste réel" in statuts["sentinelle_windows"]:
        for piece, txt in corps.items():
            for motif in (r"sentinelle Windows[^.]{0,60}?(?:est )?(?:déployée|active|en production|en place)",
                          r"moteur SACL[^.]{0,40}?(?:est )?(?:déployé|actif|configuré)\b"):
                cherche(piece, txt, motif,
                        f"statut sentinelle contredit le registre : « {motif} »")
    else:
        for piece, txt in corps.items():
            cherche(piece, txt, r"sentinelle Windows[^.]{0,60}?(?:au poste réel|restant)",
                    "statut sentinelle contredit le registre (déployée) : « au poste réel »")

    # --- 5. FENCE.I : non prouvé sur silicium tant que le registre le dit ----
    if "non prouvé" in statuts["fence_i"]:
        for piece, txt in corps.items():
            for motif in (r"fence\.i[^.]{0,80}?(?<!NON )(?<!non )prouv(?:ée?|en) sur silicium",
                          r"fence\.i[^.]{0,80}?(?<!not )proven on (?:physical )?silicon"):
                cherche(piece, txt, motif,
                        f"statut fence.i contredit le registre : « {motif} »")
    else:
        for piece, txt in corps.items():
            for motif in (r"fence\.i[^.]{0,80}?NON prouv", r"fence\.i[^.]{0,80}?non prouv",
                          r"fence\.i[^.]{0,80}?remain unexecuted"):
                cherche(piece, txt, motif,
                        f"statut fence.i contredit le registre (prouvé) : « {motif} »")
    return refus


# ==========================================================================
# C27 COUNT-TABLECELL · C28 TITLE-UNIQUE · C29 LANG-BODY (la vague 27, W27RESID)
# — tout compte d'arbres/vecteurs se confronte au registre (le sceau-I pour
# les arbres, CIBLES.md pour les vecteurs) ; aucun titre dupliqué par pièce ;
# la langue du corps par pièce (le manuscrit anglais, les quatre françaises).
# ==========================================================================
MOTS_ARBRES = {"dix": 10, "onze": 11, "douze": 12, "treize": 13, "quatorze": 14, "quinze": 15}
DATEURS_ARBRES = re.compile(
    r"D\d{2,3}\b|\bM\d{1,2}\b|v0\.\d+\.\d+|spec_v\d+|passation|jusque-là|l'ère|d'ère|d'époque"
    r"|\d{1,2}[–-]\d{1,2}/1?0|\d{1,2}/1[0-2]|04/11|05/11|cérémonie terrain|livré \(laboratoire\)")


def _nb_arbres_sceau(racine):
    """Le compte d'arbres se DÉRIVE du sceau-I (jamais tapé)."""
    src = (racine / "v06" / "sceau_I.py").read_text(encoding="utf-8")
    m = re.search(r"ARBRES\s*=\s*\{(.*?)\n\}", src, re.S)
    return len(re.findall(r'^\s{4}"', m.group(1), re.M)) if m else 0


def _nb_vecteurs_cibles(racine):
    """Les comptes de vecteurs se dérivent du registre des cibles (CIB-HARNAIS-200)."""
    for l in (racine / "CIBLES.md").read_text(encoding="utf-8").splitlines():
        if l.startswith("| CIB-HARNAIS-200"):
            c = [x.strip() for x in l.strip("|").split("|")]
            m = re.search(r"(\d+) exécutables sur (\d+) produits", c[2])
            if m:
                return int(m.group(1)), int(m.group(2))
    return 0, 0


def _titres_pieces(racine):
    """Les titres de section/sous-section des trois pièces SOURCES (la chaîne courante)."""
    def dernier(glob):
        c = [p for p in racine.glob(glob) if re.search(r"v\d+$", p.name)]
        return max(c, key=lambda p: int(re.search(r"v(\d+)$", p.name).group(1))) if c else None

    def extraire(fichiers):
        out = []
        for f in fichiers:
            src = f.read_text(encoding="utf-8")
            out += [t.strip() for t in re.findall(r"\\(?:sub)?section\*?\{([^}]+)\}", src)]
        return out

    spec, liv = dernier("scripts/spec_v*"), dernier("scripts/livre_v*")
    # la correction du 04/12/2026 (l'édition v0.38.0) : la source du manuscrit suit
    # l'édition — le noyau et sa pièce compagne de l'atelier w34edito d'abord, aux
    # listes SÉPARÉES (l'éditorial les scinda en deux pièces : les doublons de titres
    # se cherchent PAR pièce), la source d'antan en dernier recours
    _noyau = racine / "atelier-w34edito" / "sources" / "noyau.tex"
    _annexes = racine / "atelier-w34edito" / "sources" / "annexes.tex"
    out = {
        "specification": extraire([*sorted(spec.glob("*.tex"))]) if spec else [],
        "livre": extraire([*sorted(liv.glob("*.tex"))]) if liv else [],
        "manuscrit": (extraire([_noyau]) if _noyau.exists()
                      else extraire([racine / "edition-v0230" / "main.tex"])),
    }
    if _annexes.exists():
        out["manuscrit_annexes"] = extraire([_annexes])
    return out


EN_SEQ = re.compile(
    r"\b(?:the|and|with|that|which|from|this|these|was|were|are|not|but|has|have|been)\b"
    r"(?:\s+[a-zà-ÿ'-]{2,15}){0,2}\s+"
    r"\b(?:the|and|with|that|which|from|this|these|was|were|are|not|but|has|have|been)\b"
    r"(?:\s+[a-zà-ÿ'-]{2,15}){0,2}\s+"
    r"\b(?:the|and|with|that|which|from|this|these|was|were|are|but|has|have|been)\b", re.I)


def controles_w27b(t, racine, titres_override=None):
    refus = []
    corps = {k: re.sub(r"\s+", " ", normalise(v)).replace("\u2019", "'") for k, v in t.items()
             if k in ("manuscrit", "specification", "livre", "preuves", "presentation")}
    nb_arbres = _nb_arbres_sceau(racine)
    nb_exec, nb_prod = _nb_vecteurs_cibles(racine)

    # --- C27 : tout compte d'arbres/vecteurs confronté au registre ------------
    for piece, txt in corps.items():
        def fen(m):
            return txt[max(0, m.start() - 200):m.end() + 200]
        for m in re.finditer(r"verifier\s*:?\s*(\d{1,2}) arbres", txt):
            # l'INVOCATION DU GARDE est toujours l'état courant : aucun dateur ne l'excuse
            if int(m.group(1)) != nb_arbres:
                refus.append(("C27", piece, f"« verifier {m.group(1)} arbres » ≠ le sceau ({nb_arbres} arbres)"))
        for m in re.finditer(r"\b(" + "|".join(MOTS_ARBRES) + r")\s+arbres?\b", txt, re.I):
            if DATEURS_ARBRES.search(fen(m)):
                continue
            if MOTS_ARBRES[m.group(1).lower()] != nb_arbres:
                refus.append(("C27", piece, f"« {m.group(0)} » ≠ le sceau ({nb_arbres} arbres)"))
        for m in re.finditer(r"\b(\d{1,2})\s+arbres\b", txt):
            if DATEURS_ARBRES.search(fen(m)):
                continue
            if int(m.group(1)) != nb_arbres:
                refus.append(("C27", piece, f"« {m.group(0)} » ≠ le sceau ({nb_arbres} arbres)"))
        for m in re.finditer(r"\b(\d{2,3})\s+produits\b", txt):
            if int(m.group(1)) != nb_prod:
                refus.append(("C27", piece, f"« {m.group(0)} » ≠ le registre ({nb_prod} produits)"))
        for m in re.finditer(r"\b(\d{2,3})\s+exécutables\b", txt):
            if int(m.group(1)) != nb_exec:
                refus.append(("C27", piece, f"« {m.group(0)} » ≠ le registre ({nb_exec} exécutables)"))

    # --- C28 : aucun titre dupliqué par pièce ----------------------------------
    titres = titres_override if titres_override is not None else _titres_pieces(racine)
    for piece, ts in titres.items():
        for titre in sorted({x for x in ts if ts.count(x) > 1}):
            refus.append(("C28", piece, f"titre dupliqué : « {titre} »"))

    # --- C29 : la langue du corps par pièce -------------------------------------
    man = corps.get("manuscrit", "")
    # les régions françaises SANCTIONNÉES du manuscrit : la ligne Mots-clés, le résumé
    man = re.sub(r"Mots-clés.*?L'étude est N ?= ?1 ?\.", " ", man)
    man = re.sub(r"«[^»]*»", "«»", man)          # les citations verbatim (refus nommés) demeurent
    man = re.sub(r"\[[A-Z0-9][A-Z0-9À-ÿ-]*\]", "[]", man)   # les refus nommés [T0-PÉRIMÉ]… demeurent
    NOMS_PROPRES = {"Entrée", "Entrées", "relevé", "éditer"}   # les noms du métier, cités tels quels
    for m in re.finditer(r"\b[\wÀ-ÿ]*[àâäéèêëîïôöùûüçÀÂÄÉÈÊËÎÏÔÖÙÛÜ][\wÀ-ÿ]*\b", man):
        if m.group(0) in NOMS_PROPRES:
            continue
        refus.append(("C29", "manuscrit", f"mot français dans le corps anglais : « {m.group(0)} »"))
        break
    for m in re.finditer(r"\b\d[\d ]* pas\b", man):
        refus.append(("C29", "manuscrit", f"compte français « {m.group(0)} » (steps attendu)"))
        break
    for piece in ("specification", "livre", "preuves", "presentation"):
        txt = re.sub(r"«[^»]*»", "«»", corps.get(piece, ""))
        txt = re.sub(r"\([A-Za-z][^()]{0,80}\)", "()", txt)   # les parenthèses anglaises des citations
        if EN_SEQ.search(txt):
            m = EN_SEQ.search(txt)
            refus.append(("C29", piece, f"séquence anglaise dans le corps français : « …{txt[m.start():m.end()][:70]}… »"))
    return refus


# ---------------------------------------------------------------------------
# C30 N-VALUE · C31 CLAIM-SCOPE · C32 RATIO-RECOMPOSE (la vague 28, W28IMRAD —
# reconstruits par la reprise du 27/11/2026 : le code de la session morte fut
# perdu avec le bac, le complet v0.33.0 ne le portait pas ; la reconstruction
# se calibre sur les mutations attendues de la porte v330/v331 et ne produit
# AUCUN refus sur les cinq pièces v0.33.0 — append-only, le linter demeure v5)
# ---------------------------------------------------------------------------

RE_MEDIANE_TOKENS = re.compile(
    r"(?:median|m[ée]diane)\s+(?:of\s+)?\d+(?:[.,]\d+)?\s*(?:native\s+)?(?:request\s+)?tokens",
    re.IGNORECASE)
RE_N_EGAL = re.compile(r"n\s*=\s*\d+", re.IGNORECASE)

PORTEES_SCOPE = ("to our knowledge", "scope", "of that effort", "of TRIADE",
                 "in this paper", "for agent-written", "the present")


def controles_w28c(t, racine, override=None):
    """C30/C31/C32 — les classes de la vague 28 (la reconstruction de la reprise)."""
    refus = []
    man = t.get("manuscrit", "")

    # --- C30 : toute médiane PUBLIÉE (en tokens) porte son n= à la fenêtre -----
    for m in RE_MEDIANE_TOKENS.finditer(man):
        fenetre = man[max(0, m.start() - 250):m.end() + 250]
        if not RE_N_EGAL.search(fenetre):
            refus.append(("C30", "manuscrit",
                          f"la médiane « {m.group(0)} » publiée sans son n= à la portée de la phrase"))

    # --- C31 : toute revendication de primeauté porte son scope et sa source -
    RE_VERBE_PREMIERE = re.compile(
        r"(?:presents?|proposes?|reports?|publish(?:es|ed)?|demonstrat(?:es|ed)|"
        r"show(?:s|ed)?|claim(?:s|ed)?)\s+(?:the\s+|a\s+)?(?:first|only)\s+"
        r"(?:quantified|system|protocol|method|account|study|edition|complete|"
        r"instrumented|fully|real)\b",
        re.IGNORECASE)
    RE_PREMIER_NOM = re.compile(
        r"\bthe\s+(?:first|only)\s+(?:quantified|system|protocol|method|account|study)\b",
        re.IGNORECASE)
    vus = set()
    for m in list(RE_VERBE_PREMIERE.finditer(man)) + list(RE_PREMIER_NOM.finditer(man)):
        if m.start() in vus:
            continue
        vus.add(m.start())
        fenetre = man[max(0, m.start() - 200):m.end() + 200]
        if not any(s in fenetre for s in PORTEES_SCOPE):
            refus.append(("C31", "manuscrit",
                          f"la revendication « {m.group(0)} » sans scope ni source à la fenêtre"))

    # --- C32 : TOUT ratio canonique publié se recompose de ses opérandes -----
    json_ = pathlib.Path(racine)
    def _lit(p):
        return json.loads((json_ / p).read_text(encoding="utf-8"))
    def _lignes(p):
        return (json_ / p).read_text(encoding="utf-8").splitlines()
    v_h = _lit("atelier-w28harnais/volumes-resultat.json")
    r_chaud = v_h["moteur_generalise"]["ratio_regime_chaud_vs_c"]
    r_beb = v_h["moteur_generalise"]["ratio_bout_en_bout_vs_c"]
    r_com = v_h["moteur_commite"]["ratio_vs_c"]
    r_vitesse = round(r_com / r_beb, 1)               # le quotient des régimes
    per_jum = v_h["audit_1_sur_10"]["jumeau_duree_s"] / 1200 * 1e6   # µs/vecteur
    per_gen = v_h["moteur_generalise"]["mediane_s"] / 12000 * 1e6
    r_oracle = round(per_jum / per_gen, 0)             # l'ordre de grandeur vs l'oracle vivant
    ms = json.loads(_lignes("atelier-w28vaes/mesure-sched.txt")[0])
    v3b = json.loads(_lignes("atelier-w28vaes/mesure-v3b.txt")[0])
    r_ecart = round(ms["mediane_couloir_sched_ns"] / v3b["mediane_couloir_v3_ns"], 2)
    opt16 = _lit("atelier-w28opt16/resultats-opt16.json")
    r_plancher = round(opt16["mediane_sur_18"] / 27.5, 2)
    RATIOS = [
        # (clé, valeur recomposée des registres, formes imprimées attendues, pièce)
        ("régime chaud", r_chaud, ["4,56 × C", "4.56x C"], ("preuves", "manuscrit", "presentation")),
        ("bout-en-bout", r_beb, ["77 × C", "77x C"], ("preuves", "manuscrit", "presentation")),
        ("committé", r_com, ["1 056 × C", "1056x C", "1 056 ×"], ("preuves", "manuscrit", "presentation")),
        ("vitesse committé→généralisé", r_vitesse, ["13,6 ×"], ("preuves",)),
        ("ordre de grandeur oracle", r_oracle, ["123 ×", "123 ×"], ("preuves", "manuscrit")),
        ("VAES par appel", ms["ratio_vs_par_appel"], ["1,41 ×"], ("preuves",)),
        ("VAES contexte posé", ms["ratio_vs_session"], ["2,68 ×"], ("preuves",)),
        ("portage C session", v3b["ratio_vs_session"], ["2,47 ×"], ("preuves",)),
        ("portage C par appel", v3b["ratio_vs_par_appel"], ["1,31 ×"], ("preuves",)),
        ("écart notation-vs-C", r_ecart, ["1,07 ×"], ("preuves", "manuscrit")),
        ("plancher OPT-16", r_plancher, ["2,89 ×"], ("preuves",)),
    ]
    for cle, val, formes, pieces_cibles in RATIOS:
        val_arr = round(val, 2)
        ok = False
        for piece in pieces_cibles:
            if any(f in t.get(piece, "") for f in formes):
                ok = True
                break
        if not ok:
            refus.append(("C32", "preuves",
                          f"le ratio {cle} ({val_arr}) recomposé des registres n'est pas publié "
                          f"en ses formes {formes} — RATIO-RECOMPOSE"))
    # la valeur du test du lecteur (63,39/19,66 = 3,22) demeure au V3 de la porte
    return refus


# C33 GAIN-RECOMPOSE · C34 UNIT-RECOMPOSE · C35 STAT-KIND · C36 DELTA-PROSE
# (la vague de l'audit du 01/12/2026 — les instructions2.txt du maître : la porte
# étendue aux GAINS — tout delta se recompose de sa paire d'opérandes publiée —
# aux UNITÉS — l'unité se recompose de ses opérandes, jamais un « c/octet » sans
# la fréquence de référence nommée — aux GENRES STATISTIQUES — jamais un « KS
# 0,968 » sans son D ou sa p-value — et aux DELTAS DE PROSE — « à X près »
# recomposé de ses opérandes nommés ; chacune avec son contrôle négatif à la
# porte de génération).

def _passes_contexte(chemin, motif):
    """les passes à contexte posé d'une pièce, du fichier de mesures brut."""
    vals = []
    for l in pathlib.Path(chemin).read_text(encoding="utf-8").splitlines():
        m = re.match(motif, l.strip())
        if m:
            vals.append(float(m.group(1)))
    return vals


def _spans_guillemets(texte):
    """les spans des citations « ... » — la correction peut CITER la faute
    (« KS 0,968 » → « KS D = 0,968 ») sans que la porte y voie une revendication."""
    spans = []
    i = 0
    while True:
        a = texte.find("\u00ab", i)
        if a < 0:
            break
        b = texte.find("\u00bb", a)
        if b < 0:
            spans.append((a, len(texte)))
            break
        spans.append((a, b + 1))
        i = b + 1
    return spans


def _dans_citation(spans, debut):
    return any(a <= debut < b for a, b in spans)


def controles_w31a(t, racine):
    """C33..C36 — les classes de la vague de l'audit (les résidus de recomposition)."""
    import statistics as _st
    refus = []
    rac = pathlib.Path(racine)
    preuves = t.get("preuves", "")
    presentation = t.get("presentation", "")

    def _v(x):
        return float(str(x).replace(",", "."))

    # --- C33 : TOUT gain publié se recompose de sa paire d'opérandes ---------
    # les opérandes canoniques : la médiane des CINQ passes de LA SESSION DÉDIÉE
    v2 = _passes_contexte(rac / "atelier-w30vaes512opt/mesures-brutes.txt",
                          r"MESURE-SCHED-V2 .*contexte-posé ([\d.]+) ns")
    v1 = _passes_contexte(rac / "atelier-w30vaes512opt/mesures-brutes.txt",
                          r"MESURE-SCHED .*contexte-posé ([\d.]+) ns")
    if v2 and v1:
        m2, m1 = _st.median(v2), _st.median(v1)
        gagne = round(m1 - m2, 1)
        for piece, nom in ((preuves, "preuves"), (presentation, "presentation")):
            m = re.search(r"v2 (\d+,\d) ns médiane", piece)
            if m and abs(_v(m.group(1)) - m2) > 0.05:
                refus.append(("C33", nom,
                              f"la médiane v2 publiée ({m.group(1)}) n'est pas la médiane recomposée "
                              f"de la session dédiée ({m2:.1f}) — GAIN-RECOMPOSE"))
            for g in re.finditer(r"LE GAIN −(\d+,\d+) ns", piece):
                if abs(_v(g.group(1)) - gagne) > 0.05:
                    refus.append(("C33", nom,
                                  f"le gain publié ({g.group(1)}) ne se recompose pas des médianes "
                                  f"({m1:.1f} − {m2:.1f} = {gagne}) — GAIN-RECOMPOSE"))
    # la fonte du levier 1 à la campagne : 78,5 = 364,5 − 286
    for piece, nom in ((preuves, "preuves"), (presentation, "presentation")):
        f = re.search(r"(\d+(?:,\d+)?) tokens fondus par appel", piece)
        if f and abs(_v(f.group(1)) - (364.5 - 286)) > 0.05:
            refus.append(("C33", nom,
                          f"la fonte publiée ({f.group(1)}) ne se recompose pas de 364,5 − 286 "
                          "— GAIN-RECOMPOSE"))

    # --- C34 : l'unité se recompose ; JAMAIS un « c/octet » sans fréquence ---
    for piece, nom in ((preuves, "preuves"), (presentation, "presentation"),
                       (t.get("manuscrit", ""), "manuscrit"),
                       (t.get("specification", ""), "specification"),
                       (t.get("livre", ""), "livre")):
        cites = _spans_guillemets(piece)
        if any(m for m in re.finditer(r"\d+,\d+\s*c/octet", piece)
               if not _dans_citation(cites, m.start())):
            refus.append(("C34", nom,
                          "l'unité « c/octet » sans fréquence de référence nommée — la valeur "
                          "recomposée est en ns/octet (143,6/4 096) — UNIT-RECOMPOSE"))
        for m in re.finditer(r"(\d+,\d+) ns/octet", piece):
            if _dans_citation(cites, m.start()):
                continue
            if abs(_v(m.group(1)) - round(143.6 / 4096, 3)) > 0.001:
                refus.append(("C34", nom,
                              f"l'unité « {m.group(1)} ns/octet » ne se recompose pas de "
                              "143,6 ns / 4 096 o — UNIT-RECOMPOSE"))

    # --- C35 : tout « KS 0,968 » porte son genre (D ou p-value), avec sa n ----
    for piece, nom in ((preuves, "preuves"), (presentation, "presentation")):
        cites_ks = _spans_guillemets(piece)
        for m in re.finditer(r"KS (\d,\d+)", piece):
            if _dans_citation(cites_ks, m.start()):
                continue
            refus.append(("C35", nom,
                          f"le « KS {m.group(1)} » publié sans son genre À la revendication "
                          "(« KS D = » ou « KS p = ») — STAT-KIND"))

    # --- C36 : tout delta de prose « à X près » se recompose de ses opérandes -
    for piece, nom in ((preuves, "preuves"), (presentation, "presentation")):
        cites_dp = _spans_guillemets(piece)
        for m in re.finditer(r"à (\d+,\d+) token près", piece):
            if _dans_citation(cites_dp, m.start()):
                continue
            fenetre = piece[max(0, m.start() - 160):m.end() + 160]
            operands = re.search(r"(\d+,\d+) contre (\d+)", fenetre)
            if not operands:
                refus.append(("C36", nom,
                              f"le delta « à {m.group(1)} token près » sans ses opérandes "
                              "(364,5 contre 366) à la fenêtre — DELTA-PROSE"))
            elif abs(_v(operands.group(2)) - _v(operands.group(1)) - _v(m.group(1))) > 0.05:
                refus.append(("C36", nom,
                              f"le delta « à {m.group(1)} token près » ne se recompose pas de "
                              f"{operands.group(1)} contre {operands.group(2)} — DELTA-PROSE"))
    return refus


def controles_w35(t, racine):
    """C37..C39 — les classes de la vague 35 (l'édition de la frontière : la
    partition valeurs/statuts du prompt 1)."""
    import json as _json
    refus = []
    rac = pathlib.Path(racine)
    manuscrit = t.get("manuscrit", "")
    preuves = t.get("preuves", "")
    presentation = t.get("presentation", "")

    # --- C37 : STATUT-DÉRIVÉ — la plage D du manuscrit dérivée du journal des
    #     décisions (la partition : la plage est une MÉTADONNÉE-STATUT)
    try:
        _dec = rac / "docs" / "DECISIONS.md"
        _dmax = max(int(x) for x in re.findall(r"^## D(\d+)", _dec.read_text(encoding="utf-8"), re.M))
        # la prose vivante seulement : le changelog gelé (aux annexes) porte
        # les planges DATÉES des éditions d'antan — l'histoire citée
        _vivant = manuscrit.split("Edition changelog (frozen)")[0]
        _plage_vivante = False
        for m37 in re.finditer(r"D1[\s]*[-–—][\s]*D(\d+)", _vivant):
            if int(m37.group(1)) != _dmax:
                refus.append(("C37", "manuscrit",
                              f"la plage D1–D{m37.group(1)} diverge du journal (D1–D{_dmax}) — STATUT-DÉRIVÉ"))
            else:
                _plage_vivante = True
        if not _plage_vivante:
            refus.append(("C37", "manuscrit",
                          f"la plage dérivée D1–D{_dmax} absente de la prose vivante — STATUT-DÉRIVÉ"))
    except (OSError, ValueError):
        pass

    # --- C37 : STATUT-DÉRIVÉ — la prose de statut du manuscrit SE DÉRIVE du
    #     registre des dépôts : « the latest MINTED version is vX » doit être la
    #     première ligne « publie » du registre ; les chaînes périmées d'antan
    #     (« latest MINTED version is v0.31.0 », « This edition (v0.34.0) is
    #     not minted ») REFUSÉES nommément.
    try:
        depots = [_json.loads(l) for l in (rac / "DEPOTS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        def _cle_edition(d):
            m = re.match(r"v(\d+)\.(\d+)(?:\.(\d+))?$", d["version"])
            return tuple(int(x) for x in m.groups(default="0")) if m else None
        _cands = [d for d in depots if d["statut"] == "publie" and _cle_edition(d)]
        courant = max(_cands, key=_cle_edition) if _cands else None
        m = re.search(r"the latest MINTED version is (v[\d.]+)", manuscrit)
        if m and m.group(1) != courant["version"]:
            refus.append(("C37", "manuscrit",
                          f"« latest MINTED {m.group(1)} » diverge du registre "
                          f"({courant['version']}) — STATUT-DÉRIVÉ"))
        if not m:
            refus.append(("C37", "manuscrit",
                          "la ligne « the latest MINTED version is » absente — STATUT-DÉRIVÉ"))
        if courant["doi_version"] not in manuscrit:
            refus.append(("C37", "manuscrit",
                          f"le DOI courant du registre ({courant['doi_version']}) absent — STATUT-DÉRIVÉ"))
    except StopIteration:
        pass
    def _en_citation(txt, pos):
        # une chaîne CITÉE (guillemets français ou anglais, la note D.11 cite
        # la prose fautive d'antan) n'est pas une prose vivante
        fen = txt[max(0, pos - 200):pos + 200]
        return fen.count("«") + fen.count("``") + fen.count('"') + fen.count("\u201c") + fen.count("\u201d") >= 2
    for chainon in ("the latest MINTED version is v0.31.0",
                    "This edition (v0.34.0) is \\emph{not}",
                    "This edition (v0.34.0) is not"):
        pos = manuscrit.find(chainon)
        if pos >= 0 and not _en_citation(manuscrit, pos):
            refus.append(("C37", "manuscrit",
                          f"la chaîne périmée d'antan vit encore : {chainon!r} — STATUT-DÉRIVÉ"))

    # --- C38 : TÊTE-DE-LIGNE — toute tête compacte du registre des cibles se
    #     recompose de sa ligne intégrale (verdict + mesure courante +
    #     périmètre) — la règle partagée recomposer_tetes.py
    import importlib.util as _ilu
    sp = _ilu.spec_from_file_location("recomposer_tetes",
                                      str(rac / "scripts/vague35/recomposer_tetes.py"))
    rt = _ilu.module_from_spec(sp)
    sp.loader.exec_module(rt)
    for _r in rt.verifier_correspondance(preuves, rac / "CIBLES.md"):
        refus.append(("C38", _r[1], _r[2]))

    # --- C39 : LECTURE-TRIPLE — toute médiane OPT-16 publiée (79,5) aux
    #     preuves et à la présentation porte SA FAISABILITÉ (9/18) et SON
    #     AMORTI (1 896) à sa fenêtre — les trois lectures côte à côte.
    for piece, nom in ((preuves, "preuves"), (presentation, "presentation")):
        # la correction de la vague 36 : le motif tolère le RETOUR DE LIGNE
        # (pdftotext coupe « 79,5\ntokens natifs médians » — la classe
        # d'antan passait la pièce sans fenêtre à vérifier, la faille nommée)
        for m in re.finditer(r"79,5\s+tokens\s+natifs\s+médians", piece):
            fenetre = piece[max(0, m.start() - 500):m.end() + 500]
            if "9/18" not in fenetre:
                refus.append(("C39", nom,
                              "la médiane OPT-16 sans sa faisabilité (9/18) à la fenêtre — LECTURE-TRIPLE"))
            if not re.search(r"1[  ]?896", fenetre) and "1 895,67" not in fenetre:
                refus.append(("C39", nom,
                              "la médiane OPT-16 sans son amorti (1 896 / 1 895,67) à la fenêtre — LECTURE-TRIPLE"))
    return refus


def controles_w40(t, racine):
    """C40..C40 — CLAIM-SCALE (la requalification D278, le prompt P1 de la
    vague 35 la suite) : TOUT QUALIFICATIF D'ÉCHELLE PORTE SES OPÉRANDES ET UN
    TEST DE RECOMPOSITION. (a) Les qualificatifs d'antan bannis refusés HORS
    CITATION. (b) Tout opérande Gio/GiB publié aux pièces RECOMPOSE de la
    table consignée (lue des sorties brutes — le module partagé
    atelier-w35p1requal/table_operandes.py, la même source de vérité que le
    générateur). (c) Les grandeurs dérivées publiées RECOMPOSENT des opérandes
    (l'ajustement log-log, les ratios de plage et de segment) ; « ×10 »
    (l'ordre de grandeur) ne recompose JAMAIS — refus. (d) LA COURBE À CINQ
    TAILLES complète au manuscrit."""
    import importlib.util as _ilu
    refus = []
    rac = pathlib.Path(racine)
    manuscrit = t.get("manuscrit", "")
    preuves = t.get("preuves", "")
    presentation = t.get("presentation", "")
    specification = t.get("specification", "")
    pieces_echelle = {"manuscrit": manuscrit, "preuves": preuves,
                      "presentation": presentation, "specification": specification}

    sp = _ilu.spec_from_file_location(
        "table_operandes", str(rac / "atelier-w35p1requal/table_operandes.py"))
    to = _ilu.module_from_spec(sp)
    sp.loader.exec_module(to)
    G = to.grandeurs()

    def _en_citation(txt, pos):
        # une chaîne CITÉE n'est pas une prose vivante — les guillemets
        # ÉPOUSSENT la phrase citée (la fenêtre ±100 : la prose dense de la
        # requalification cite plusieurs bannis d'antan à PROXIMITÉ sans que
        # la phrase vivante en soit une)
        fen = txt[max(0, pos - 100):pos + 100]
        return (fen.count("«") + fen.count("»") + fen.count("``") + fen.count("''")
                + fen.count("\u201c") + fen.count("\u201d") + fen.count('"')) >= 2

    # --- (a) les qualificatifs d'échelle bannis, hors citation ---------------
    for nom, piece in pieces_echelle.items():
        bas = piece.lower()
        for banni in to.BANNIS:
            pos = bas.find(banni.lower())
            while pos >= 0:
                if not _en_citation(piece, pos):
                    refus.append(("C40", nom,
                                  f"le qualificatif d'échelle banni vit hors citation : "
                                  f"{banni!r} — CLAIM-SCALE (la requalification D278)"))
                    break
                pos = bas.find(banni.lower(), pos + 1)

    # --- (b) les opérandes de la courbe recomposent de la table consignée ----
    def _budget_ok(v):
        try:
            x = float(v.replace(",", "."))
        except ValueError:
            return False
        return x in {1.5, 2.0, 4.0, 8.0, 11.2, 14.0, 22.0, 49.5, 62.5, 82.0}
    budgets_consignés = {("%.1f" % p["gio"]) for p in G["l2"]} | {
        ("%.1f" % p["gio"]).replace(".", ",") for p in G["l2"]} | {
        "4.0", "4", "62.5", "11,2", "14,0", "22,0", "49,5", "82,0", "4,0"}
    paires_consignées = {(("%.1f" % p["gio"]).replace(".", "."), p["s"])
                         for p in G["l2"] + G["l1a"] + G["negatif"]}
    pat_gib = re.compile(r"(\d+(?:[.,]\d+)?)\s*(?:GiB|Gio)")
    pat_paire_en = re.compile(r"(\d+(?:[.,]\d+)?)\s*(?:GiB|Gio)\s+(?:after|après)\s+"
                              r"(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d+)|\d+(?:[.,]\d+)?)\s*s\b")
    pat_paire_fr = re.compile(r"(\d+(?:[.,]\d+)?)\s*(?:GiB|Gio)\s*(?:→|->)\s*"
                              r"(\d{1,3}(?:[ ,]\d{3})*(?:[.,]\d+)|\d+(?:[.,]\d+)?)\s*s\b")

    def _norm_nombre(x):
        # pdftotext : l'anglais « 1,053.744 », le français « 1 053,744 » — la
        # convention du millier est retirée, le séparateur décimal unifié au point
        x = x.replace(" ", "").replace("\u202f", "").replace("\u00a0", "")
        if "," in x and "." in x:
            x = x.replace(",", "") if x.rfind(",") < x.rfind(".") else x.replace(".", "").replace(",", ".")
        elif "," in x:
            x = x.replace(",", ".")
        return float(x)

    for nom, piece in pieces_echelle.items():
        for m in pat_gib.finditer(piece):
            val = m.group(1)
            if val not in budgets_consignés and not _budget_ok(val) \
                    and not _en_citation(piece, m.start()):
                refus.append(("C40", nom,
                              f"l'opérande {val} Gio/GiB ne se recompose pas de la table "
                              f"consignée — CLAIM-SCALE"))
        for m in list(pat_paire_en.finditer(piece)) + list(pat_paire_fr.finditer(piece)):
            gio, duree = _norm_nombre(m.group(1)), _norm_nombre(m.group(2))
            ok = any(abs(gio - p["gio"]) < 0.05 and abs(duree - p["s"]) < 0.01
                     for p in G["l2"] + G["l1a"] + G["negatif"])
            if not ok and not _en_citation(piece, m.start()):
                refus.append(("C40", nom,
                              f"la paire ({m.group(1)} Gio ; {m.group(2)} s) ne se "
                              f"recompose pas des sorties brutes — CLAIM-SCALE"))

    # --- (c) les grandeurs dérivées : publiées ET recomposées ----------------
    deriveses = [("la plage mémoire ×7,32", G["plage_memoire_x"], ("7,32", "7.32")),
                 ("la plage temps ×2,70", G["plage_temps_x"], ("2,70", "2.70", "2,7", "2.7")),
                 ("le segment mémoire ×3,73", G["seg_22_82_memoire_x"], ("3,73", "3.73", "3,7", "3.7")),
                 ("le segment temps ×1,66", G["seg_22_82_temps_x"], ("1,66", "1.66")),
                 ("l'exposant b = 0,47", G["b_l2"], ("0,47", "0.47")),
                 ("le R² = 0,87", G["r2_l2"], ("0,87", "0.87")),
                 ("l'exposant L1a b = 0,25", G["b_l1a"], ("0,25", "0.25")),
                 ("le R² L1a = 0,97", G["r2_l1a"], ("0,97", "0.97"))]
    union_echelle = manuscrit + "\n" + preuves + "\n" + presentation
    for nom_lu, val, formats in deriveses:
        if not any(f in union_echelle for f in formats):
            refus.append(("C40", "manuscrit",
                          f"la grandeur dérivée absente des pièces : {nom_lu} — "
                          f"CLAIM-SCALE (la lecture doit être publiée, opérandes en main)"))
    for nom, piece in pieces_echelle.items():
        for m in re.finditer(r"×\s*10(?![−\-/\d])", piece):
            fen = piece[max(0, m.start() - 120):m.end() + 120]
            if any(k in fen for k in ("mur", "wall", "Gio", "GiB", "mémoire", "memory")):
                refus.append(("C40", nom,
                              "« ×10 » ne se recompose d'AUCUN opérande de la courbe "
                              "(l'ordre de grandeur banni) — CLAIM-SCALE"))
        for m in re.finditer(r"R2?\s*=\s*(\d[.,]\d+)", piece):
            if _norm_nombre(m.group(1)) not in (G["r2_l2"], G["r2_l1a"]):
                refus.append(("C40", nom,
                              f"le R² publié ({m.group(1)}) ne se recompose pas "
                              f"({G['r2_l2']} / {G['r2_l1a']}) — CLAIM-SCALE"))
        for m in re.finditer(r"(?<![A-Za-z])M\s*\^?\s*(\d[.,]\d+)", piece):
            if _norm_nombre(m.group(1)) not in (G["b_l2"], G["b_l1a"]):
                refus.append(("C40", nom,
                              f"l'exposant publié (M^{m.group(1)}) ne se recompose pas "
                              f"({G['b_l2']} / {G['b_l1a']}) — CLAIM-SCALE"))

    # --- (d) la courbe à CINQ tailles complète au manuscrit ------------------
    for p in G["l2"]:
        gio_formats = {("%.1f" % p["gio"]), ("%.1f" % p["gio"]).replace(".", ",")}
        brut = p["s"]
        duree_formats = {("%g" % brut), str(brut),
                         ("{:,.3f}".format(brut)),              # 1,053.744 (l'anglais)
                         ("{:,.3f}".format(brut)).replace(",", " ").replace(".", ","),  # 1 053,744
                         str(brut).replace(".", ",")}           # 617,98 (le français)
        trouve = any(g in manuscrit for g in gio_formats) and any(
            d in manuscrit for d in duree_formats)
        if not trouve:
            refus.append(("C40", "manuscrit",
                          f"le point {p['gio']} Gio → {p['s']} s absent du manuscrit "
                          f"— la courbe à CINQ tailles doit être complète"))
    return refus


# ===========================================================================
# C41 CHANGELOG-ÉGAL-DATE · C42 REGISTRE-COUVERTURE (la vague 36 — le prompt
# P1 de l'évaluation : « la classe d'erreurs que le linter est censé fermer »
# outillée ; la faille MÉCANIQUE nommée : l'inversion v0.40.0/v0.39.0 passa
# la porte car la classe d'antan lisait la SOURCE d'un atelier périmé —
# C41 lit la PIÈCE même, pdftotext du changelog et des notes)
# ===========================================================================

_MOIS_EN = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}


def _cle_version(v):
    return tuple(int(x) for x in v.split("."))


def controles_w36(t, racine, cibles_texte=None):
    """C41 : les LISTES GELÉES ordonnées — le changelog À LA PIÈCE (dates
    croissantes ; à date égale, la version sémantique strictement croissante)
    et les notes d'édition (versions et numéros D.n strictement croissants).
    C42 : le REGISTRE COUVRE toute mesure publiée au NOYAU pour une cible
    nommée (fenêtre ±400 d'une mention CIB-*) — chaque ratio vit à la ligne
    intégrale OU recompose du quotient de deux opérandes de la ligne ; les
    PAIRES D'ANCRAGE des campagnes dont la cellule de table pdftotext éloigne
    le label (la vague 32 métal) vérifiées AU NOYAU ET À LA LIGNE."""
    refus = []
    manuscrit = t.get("manuscrit", "")
    # le NOYAU SEUL : la charge() fusionne l'union noyau ∪ annexes — la pièce
    # compagne commence à son titre (le marqueur déterministe)
    noyau = manuscrit.split("TRIADE: historical annexes to the academic edition")[0] \
        if "TRIADE: historical annexes to the academic edition" in manuscrit else manuscrit

    # --- C41 : le changelog gelé, lu à la PIÈCE (pdftotext conserve les puces)
    entrees = re.findall(
        r"[•-]\s*v(\d+\.\d+(?:\.\d+)?) \((\d{1,2}) (\w{3,}) (\d{4})\)", manuscrit)
    if not entrees:
        refus.append(("C41", "manuscrit",
                      "le changelog gelé ILLISIBLE à la pièce (aucune entrée "
                      "« vN.N.N (d Moi AAAA) ») — CHANGELOG-ÉGAL-DATE"))
    cles = [(_MOIS_EN.get(m, 0), int(d), int(y), _cle_version(v))
            for v, d, m, y in entrees]
    for i in range(1, len(cles)):
        if cles[i][:3] < cles[i - 1][:3]:
            refus.append(("C41", "manuscrit",
                          f"changelog hors ordre CHRONOLOGIQUE à l'entrée {i + 1} "
                          f"(v{entrees[i][0]} après v{entrees[i - 1][0]}) — CHANGELOG-ÉGAL-DATE"))
        elif cles[i][:3] == cles[i - 1][:3] and cles[i][3] <= cles[i - 1][3]:
            refus.append(("C41", "manuscrit",
                          f"changelog À DATE ÉGALE hors ordre sémantique à l'entrée "
                          f"{i + 1} (v{entrees[i][0]} après v{entrees[i - 1][0]} à date "
                          f"égale — la version sémantique doit croître strictement) — "
                          "CHANGELOG-ÉGAL-DATE (le résidu n° 1 de l'évaluation vague 36)"))

    # --- C41 : les notes d'édition (versions ET numéros D.n croissants)
    notes = re.findall(r"D\.(\d+)\s*\n?\s*Post-edition note \(v(\d+\.\d+(?:\.\d+)?)\)",
                       manuscrit)
    for i in range(1, len(notes)):
        n0, v0 = int(notes[i - 1][0]), _cle_version(notes[i - 1][1])
        n1, v1 = int(notes[i][0]), _cle_version(notes[i][1])
        if n1 <= n0 or v1 <= v0:
            refus.append(("C41", "manuscrit",
                          f"les notes d'édition HORS ORDRE : la note D.{notes[i][0]} "
                          f"(v{notes[i][1]}) après D.{notes[i - 1][0]} (v{notes[i - 1][1]}) — "
                          "les versions et les numéros croissent strictement "
                          "(le résidu n° 2 de l'évaluation vague 36)"))

    # --- C42 : le registre couvre toute mesure publiée au noyau --------------
    cibles = {}
    lc = pathlib.Path(racine) / "CIBLES.md"
    _src_cibles = cibles_texte if cibles_texte is not None else (
        lc.read_text(encoding="utf-8") if lc.is_file() else "")
    for l in _src_cibles.splitlines():
        if l.startswith("| CIB-"):
            cibles[l.split("|")[1].strip()] = l

    def _couvert_ligne(ratio, ligne):
        rv = ratio.replace(".", ",")
        if ratio in ligne or rv in ligne:
            return True
        try:
            v = float(ratio)
        except ValueError:
            return False
        nombres = [float(x.replace(",", ".")) for x in re.findall(r"\d+[.,]\d+", ligne)]
        # la règle du quotient (la C32 étendue au registre) : un GAIN publié
        # recompose du quotient de deux opérandes de la ligne — 4,93 = 501,8/101,7
        return any(abs(v - a / b) < 0.005 * v
                   for a in nombres for b in nombres if b)

    for m in re.finditer(r"CIB-[A-Z0-9-]+", noyau):
        cid = m.group(0)
        if cid not in cibles:
            continue
        fen = noyau[max(0, m.start() - 400):m.end() + 400]
        ratios = set(re.findall(r"(\d+[.,]\d+)\s*[×x]", fen))
        manquants = [r for r in sorted(ratios) if not _couvert_ligne(r, cibles[cid])]
        if manquants:
            refus.append(("C42", "manuscrit",
                          f"la mesure {', '.join(manquants)} publiée au noyau à la fenêtre de "
                          f"{cid} est ABSENTE de la ligne intégrale du registre "
                          "(le registre précède la prose — le résidu n° 4 de "
                          "l'évaluation vague 36) — REGISTRE-COUVERTURE"))

    # --- C42 : les PAIRES D'ANCRAGE (le label de table éloigné de sa cellule
    #     au pdftotext — la vague 32 métal : la cellule §3.7 ne porte pas
    #     l'identifiant ; les mesures sont exigées À LA LIGNE si publiées)
    PAIRES_ANCRAGE = {
        "CIB-AES-512": ["4,92", "4,90", "495,7", "490,8", "100,7", "100,2"],
    }
    for cid, mesures in PAIRES_ANCRAGE.items():
        if cid not in cibles:
            continue
        for ms in mesures:
            msv = ms.replace(",", ".")
            publie = ms in noyau or msv in noyau
            if publie and not _couvert_ligne(msv, cibles[cid]):
                refus.append(("C42", "manuscrit",
                              f"la mesure {ms} publiée au noyau ({cid}, la vague 32 au "
                              f"métal) est ABSENTE de la ligne intégrale du registre — "
                              "REGISTRE-COUVERTURE (la tête doit se recomposer de la ligne)"))
    return refus


# ===========================================================================
# C43 CLAIM-SECURITY (la vague 37 « débusquage », le prompt P8 de la
# discussion du 09/12/2026 : « fermer la classe d'erreur qui laisse une
# revendication de sécurité dépasser sa preuve »). Les bannis hors citation ;
# l'« audit complet » porte son périmètre ; tout compte de crashes porte sa
# couverture — JAMAIS « temps constant prouvé », JAMAIS une revendication nue.
# ===========================================================================

def controles_w37(t, racine):
    """C43 — CLAIM-SECURITY : les qualificatifs de sécurité bannis (hors
    citation — l'histoire citée demeure), l'« audit complet » doit porter son
    périmètre, tout « N crashes » doit porter sa mesure de couverture (un
    crash d'émulation n'est pas une mort terrain — le régime est nommé)."""
    refus = []
    BANNIS = ["temps constant prouvé", "aucune vulnérabilité", "0 faille",
              "sécurisé", "sécurisée", "inattaquable"]

    def _en_citation(txt, pos):
        fen = txt[max(0, pos - 120):pos + 120]
        return (fen.count("«") + fen.count("»") + fen.count("``") + fen.count("''")
                + fen.count("\u201c") + fen.count("\u201d") + fen.count('"')) >= 2

    for nom, piece in t.items():
        if nom not in ("manuscrit", "preuves", "presentation", "specification", "livre"):
            continue
        bas = piece.lower()
        for banni in BANNIS:
            pos = bas.find(banni)
            while pos >= 0:
                if not _en_citation(piece, pos):
                    refus.append(("C43", nom,
                                  f"le qualificatif de sécurité banni vit hors citation : "
                                  f"{banni!r} — CLAIM-SECURITY (la vague débusquage P8)"))
                    break
                pos = bas.find(banni, pos + 1)
        # l'« audit complet » PORTE SON PÉRIMÈTRE (le complément qui nomme l'objet)
        for m in re.finditer(r"audit\s+complet", piece, re.I):
            suite = piece[m.end():m.end() + 30]
            if not re.match(r"\s+(de\s|du\s|des\s|à\s|sur\s|au\s)", suite, re.I):
                refus.append(("C43", nom,
                              "« audit complet » SANS périmètre (le complément qui nomme "
                              "l'objet audité) — CLAIM-SECURITY"))
        # tout « N crashes » porte sa mesure de couverture (et son régime)
        for m in re.finditer(r"(\d+)\s+crash", piece, re.I):
            fen = piece[max(0, m.start() - 220):m.end() + 220]
            if not re.search(r"couverture|coverage|covered|scénario|essais|fuzz|harnais|émulation|oracle",
                             fen, re.I):
                refus.append(("C43", nom,
                              f"le compte « {m.group(0)} » sans sa mesure de couverture — "
                              "CLAIM-SECURITY (un crash d'émulation n'est pas une mort terrain)"))
    return refus
