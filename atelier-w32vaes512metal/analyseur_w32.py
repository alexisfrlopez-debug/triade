#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyseur_w32.py — LES MÉDIANES, LES ÉTENDUES ET LES RATIOS RECOMPOSÉS de la
campagne métal W32 (le plan gelé §5 : zéro valeur tapée, tout sort des
mesures-brutes ; les ratios recomposés des médianes publiées — la classe C33 ;
les unités nommées ns et ns/octet — la classe C34).

Usage : python3 analyseur_w32.py [mesures-brutes-metal.txt]
La pièce : analyse-metal.json (les deux sessions, les médianes, les étendues,
les ratios par session, la confrontation des deux sessions — le rejet du plan
§5 : les médianes doivent tenir DANS les étendues publiées).
"""
import json
import re
import statistics
import sys
import pathlib

ICI = pathlib.Path(__file__).resolve().parent
LOG = ICI / (sys.argv[1] if len(sys.argv) > 1 else "mesures-brutes-metal.txt")

# les étiquettes du lanceur → (pièce, métrique)
PIECES = [
    ("SCHED-V2", "sched512v2"),
    ("SCHED-V1", "sched512v1"),
    ("PORTAGE-C", "portage-c"),
    ("EVP", "evp"),
    ("VARIANTE-CTR4", "variante-ctr4-kar8-unroll1"),
    ("VARIANTE-UNROLL2", "variante-ctr2-kar8-unroll2"),
    ("VARIANTE-UNROLL4", "variante-ctr2-kar8-unroll4"),
]
LIGNE_MESURE = re.compile(
    r"MESURE-(SCHED-V2|SCHED|C|EVP)(?:-V2)? (?:par-appel|contexte-posé)"
)
RE_NS = re.compile(r"([\d.]+) ns")


def parse():
    """les sessions → passes → pièce → {par_appel, contexte_pose} (ns) —
    l'ordre strict du lanceur : l'annonce de pièce PUIS sa ligne de mesure."""
    sessions = {"A": [], "B": []}
    session = None
    cur_passe = None
    cur_piece = None
    for ligne in LOG.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"=+ LA SESSION (A|B) ", ligne)
        if m:
            session = m.group(1)
            cur_passe, cur_piece = None, None
            continue
        m = re.match(r"-{3,} la passe (\d+) ", ligne)
        if m and session:
            cur_passe = {"passe": int(m.group(1)), "mesures": {}}
            sessions[session].append(cur_passe)
            cur_piece = None
            continue
        m = re.match(r"-{3,} (\S+) passe \d+", ligne)
        if m:
            cur_piece = m.group(1)
            continue
        if cur_passe and cur_piece and "MESURE-" in ligne:
            vals = RE_NS.findall(ligne)
            if not vals:
                continue
            entree = cur_passe["mesures"].setdefault(cur_piece, {})
            if ligne.startswith("MESURE-EVP"):
                # deux lignes : par-appel PUIS contexte-posé — le lanceur les
                # imprime en DEUX printf séparés : par-appel d'abord
                if "par-appel" in ligne and "par_appel" not in entree:
                    entree["par_appel"] = float(vals[0])
                elif "contexte-posé" in ligne:
                    entree["contexte_pose"] = float(vals[-1])
            else:
                # une ligne : par-appel X ns · contexte-posé Y ns
                if "par-appel" in ligne:
                    entree["par_appel"] = float(vals[0])
                if "contexte-posé" in ligne:
                    entree["contexte_pose"] = float(vals[-1])
    return sessions


def mediane_etendue(valeurs):
    return {"mediane": round(statistics.median(valeurs), 1),
            "etendue": round(max(valeurs) - min(valeurs), 1),
            "passes": [round(v, 1) for v in valeurs],
            "min": round(min(valeurs), 1), "max": round(max(valeurs), 1)}


def main():
    sessions = parse()
    rapport = {"source": LOG.name, "sessions": {}}
    for s, passes in sessions.items():
        if not passes:
            continue
        sess = {"passes": len(passes), "pieces": {}}
        for etiquette, nom in PIECES:
            for metrique in ("par_appel", "contexte_pose"):
                vals = [p["mesures"][etiquette][metrique] for p in passes
                        if etiquette in p["mesures"] and metrique in p["mesures"][etiquette]]
                if vals:
                    sess["pieces"].setdefault(nom, {})[metrique] = mediane_etendue(vals)
        rapport["sessions"][s] = sess
    # LES RATIOS RECOMPOSÉS (la classe C33) — de la session A puis de la B,
    # la lecture de la cible : le contexte-posé
    for s in ("A", "B"):
        sess = rapport["sessions"].get(s, {})
        pieces = sess.get("pieces", {})
        try:
            v2 = pieces["sched512v2"]["contexte_pose"]["mediane"]
            c = pieces["portage-c"]["contexte_pose"]["mediane"]
            evp = pieces["evp"]["contexte_pose"]["mediane"]
            v1 = pieces["sched512v1"]["contexte_pose"]["mediane"]
            sess["ratios_recomposes"] = {
                "v2/C": round(v2 / c, 2), "v2/EVP": round(v2 / evp, 2),
                "C/EVP": round(c / evp, 2), "v1/EVP": round(v1 / evp, 2),
                "unité": "ns à contexte posé (4 096 octets — 0,011 ns/octet × …)",
            }
            for nom in ("variante-ctr4-kar8-unroll1", "variante-ctr2-kar8-unroll2",
                        "variante-ctr2-kar8-unroll4"):
                if nom in pieces:
                    x = pieces[nom]["contexte_pose"]["mediane"]
                    sess.setdefault("variantes_recomposées", {})[nom] = {
                        "x/C": round(x / c, 2), "x/EVP": round(x / evp, 2),
                        "x/v2": round(x / v2, 3)}
        except KeyError as e:
            sess["ratios_recomposes"] = f"INCOMPLET — la pièce {e} manque"
    # LA CONFRONTATION DES DEUX SESSIONS (le rejet du plan §5)
    confront = {}
    try:
        for nom in rapport["sessions"]["A"]["pieces"]:
            a = rapport["sessions"]["A"]["pieces"][nom]["contexte_pose"]
            b = rapport["sessions"]["B"]["pieces"][nom]["contexte_pose"]
            tient = (a["min"] <= b["mediane"] <= a["max"]) and (b["min"] <= a["mediane"] <= b["max"])
            confront[nom] = {"A": a["mediane"], "B": b["mediane"],
                             "les_médianes_tiennent_aux_étendues": "OUI" if tient else "NON — NOMMÉ"}
    except (KeyError, TypeError):
        pass
    rapport["confrontation_sessions"] = confront
    sortie = ICI / "analyse-metal.json"
    sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(rapport, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
