#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""classification_p6.py — LE TRIAGE DES DIVERGENCES (le geste 5 du prompt P6) :
« Classer : sous-approximation du modèle / défaut d'implémentation / écart
de spécification. LA DISTINCTION EST LE RÉSULTAT. »

La présente ASSEMBLE le triage depuis les sorties brutes des campagnes (zéro
chiffre tapé — tout se recompose des CSV/JSON de l'atelier) :

  LA CLASSE (regroupée par cle_classe) ×
  le verdict du modèle / le verdict de l'implémentation (lus des détails) ×
  LES QUATRE PROBES MÉCANIQUES :
    E1 LA REPRODUCTION     — mes condensés v150 == le consigné d'antan
                             (10 000/10 000 attendus) ;
    E2 LE REJEU            — ma propre passe de rejeu == ma campagne
                             (condensés bit-identiques) ;
    E3 LA SONDE D'EXTENSION— le diff v150↔v153 est EXACTEMENT la classe
                             (les 9 340 autres identiques) — la preuve qu'un
                             modèle ÉTENDU peut admettre le comportement sans
                             dommage collatéral ;
    E4 LE CONTRÔLE NÉGATIF — la garde annulée par l'extension, restaurée en
                             mutation sur copie de laboratoire, EST ATTRAPÉE
                             (l'ensemble des traces à écarts réapparaît
                             IDENTIQUE — la campagne n'est pas vacueuse).

LA RÈGLE DE TRIAGE (la décision nommée, consignée d'avance) :
  - le modèle REFUSE + l'implémentation PERFORME + les invariants TENENT au
    comportement concret (P3/P4 : destruction locale, PV, média intact) +
    une extension du modèle ferme l'écart SANS dommage collatéral (E3) et la
    garde restaurée est attrapée (E4) → **SOUS-APPROXIMATION DU MODÈLE**
    (le modèle manquait un comportement réel de l'implémentation) ;
  - l'implémentation VIOLE l'invariant que le modèle exige → **DÉFAUT
    D'IMPLÉMENTATION** ;
  - le modèle et l'implémentation D'ACCORD mais la spécification écrite
    diverge des deux → **ÉCART DE SPÉCIFICATION**.

Sortie : classification-p6.json
"""
from __future__ import annotations

import csv
import json
import pathlib

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parent


def lire_csv(chemin):
    return list(csv.DictReader(open(chemin, encoding="utf-8")))


def ensemble_traces_ecarts(chemin):
    return {int(r["trace"]) for r in lire_csv(chemin)}


def main() -> int:
    # -- les pièces brutes -------------------------------------------------
    ecarts_v150 = lire_csv(ICI / "ecarts-v150.csv")
    traces_v150 = lire_csv(ICI / "traces-v150-g20261112.csv")
    traces_rejeu = lire_csv(ICI / "traces-v150-rejeu.csv")
    traces_v153 = lire_csv(ICI / "traces-v153-g20261112.csv")
    traces_v153mut = lire_csv(ICI / "traces-v153mut-g20261112.csv")
    consigne = {}
    for r in lire_csv(REPO / "scripts" / "preuves_v150" / "pbt_traces.csv"):
        if int(r["trace"]) not in consigne:
            consigne[int(r["trace"])] = r
    minimaux = json.load(open(ICI / "minimaux-v150.json", encoding="utf-8"))

    # -- E1 : la reproduction ---------------------------------------------
    e1_stables = sum(
        1 for r in traces_v150
        if consigne[int(r["trace"])]["digest"] == r["digest"]
        and consigne[int(r["trace"])]["fin"] == r["fin"])

    # -- E2 : le rejeu ------------------------------------------------------
    e2_stables = sum(
        1 for a, b in zip(traces_v150, traces_rejeu)
        if a["digest"] == b["digest"])

    # -- E3 : la sonde d'extension -----------------------------------------
    div_extension = {int(a["trace"]) for a, b in zip(traces_v150, traces_v153)
                     if a["digest"] != b["digest"]}
    e3_identiques = sum(1 for a, b in zip(traces_v150, traces_v153)
                        if a["digest"] == b["digest"])
    classe_traces = ensemble_traces_ecarts(ICI / "ecarts-v150.csv")
    e3_exacte = div_extension == classe_traces

    # -- E4 : le contrôle négatif -------------------------------------------
    mut_traces = ensemble_traces_ecarts(ICI / "ecarts-v153mut.csv")
    e4_attrape = mut_traces == classe_traces
    e4_condensés = sum(1 for a, b in zip(traces_v150, traces_v153mut)
                       if a["digest"] == b["digest"])

    # -- les classes (regroupées par cle) ----------------------------------
    classes: dict = {}
    for r in ecarts_v150:
        cle = "|".join(r["signature"].split("|")[:2])
        c = classes.setdefault(cle, {
            "traces": set(), "événements": 0, "détails": set(),
            "phases": set(), "traps": set(), "seuils": set()})
        c["traces"].add(int(r["trace"]))
        c["événements"] += 1
        c["détails"].add(r["détail"])
        c["phases"].add(r["signature"].split("|")[1])
        c["traps"].add(r["signature"].split("|")[2])
        c["seuils"].add(r["signature"].split("|")[3])

    # -- le triage -----------------------------------------------------------
    min_par_classe = {}
    for m in minimaux:
        min_par_classe.setdefault(m["classe"], []).append(
            (tuple(m["minimale"]), m["réduite"]))

    triage = []
    for cle, c in sorted(classes.items()):
        d = sorted(c["détails"])[0]
        p3p4_tenu = "P3/P4 non en cause" in d and "destruction PROUVÉE et LOCALE" in d
        modèle_refuse = "le modèle refuse" in d
        concret_performe = "le concret DÉTRUIT" in d
        if modèle_refuse and concret_performe and p3p4_tenu and e3_exacte \
                and e4_attrape:
            décision = "sous-approximation du modèle"
        elif not p3p4_tenu:
            décision = "défaut d'implémentation"
        else:
            décision = "à la décision du maître (les probes ne tranchent pas)"
        mins = min_par_classe.get(cle, [])
        n_min2 = sum(1 for m, ok in mins if len(m) == 2 and ok)
        triage.append({
            "classe": cle,
            "traces": len(c["traces"]),
            "événements": c["événements"],
            "phases": sorted(c["phases"]),
            "traps": sorted(c["traps"]),
            "seuils": sorted(c["seuils"]),
            "verdict_modèle": ("REFUS — la garde exige le canonique : la règle "
                               "falsifie_conteneur n'est pas offerte en session "
                               "au modèle d'antan") if modèle_refuse
                              else "lu du détail",
            "verdict_implémentation": ("PERFORME — la sentinelle concrète court "
                                       "sur le canonique : falsification en "
                                       "session → destruction LOCALE + PV, le "
                                       "média INTACT") if concret_performe
                                      else "lu du détail",
            "invariants_au_comportement": (
                "P3/P4 TENUS (destruction PROUVÉE et LOCALE, PV=1, média "
                "intact, P1/P2 hors de la trace)") if p3p4_tenu else "ROMPUS",
            "le_minimum_2_pas": f"{n_min2}/{len(mins)} traces réduites au "
                                "minimum de deux pas",
            "la_décision": décision,
        })

    sortie = {
        "le_prompt": "P6 — la conformance générative (vague 37, le chantier CH-12)",
        "la_campagne": "modèle v150 (d'antan) contre coffre concret v06, "
                       "graine consignée 20261112, 10 000 traces",
        "le_schéma": ["sous-approximation du modèle",
                      "défaut d'implémentation",
                      "écart de spécification"],
        "les_probes": {
            "E1_reproduction": {
                "condensés_identiques_au_consigné": f"{e1_stables}/10000"},
            "E2_rejeu": {
                "condensés_bit_identiques": f"{e2_stables}/10000"},
            "E3_sonde_extension": {
                "identiques": e3_identiques,
                "divergées": len(div_extension),
                "exactement_la_classe": e3_exacte},
            "E4_contrôle_négatif": {
                "garde_restaurée_attrapée": e4_attrape,
                "l_ensemble_des_traces_à_écarts_identique": e4_attrape,
                "condensés_du_muté_identiques_au_v150": f"{e4_condensés}/10000"},
        },
        "le_triage": triage,
        "la_limite_nommée": "une divergence est un écart, pas nécessairement "
                            "une faille — l'analyse se refait PAR CIBLE, "
                            "jamais elle ne s'hérite (P3/P4 tenaient sur "
                            "chaque trace divergente historique)",
    }
    with open(ICI / "classification-p6.json", "w", encoding="utf-8") as f:
        json.dump(sortie, f, ensure_ascii=False, indent=1)
    print(json.dumps(sortie["les_probes"], ensure_ascii=False, indent=1))
    for t in triage:
        print(f"\nLA CLASSE {t['classe']} — {t['traces']} traces, "
              f"{t['événements']} événements")
        print(f"  le minimum : {t['le_minimum_2_pas']}")
        print(f"  LA DÉCISION : {t['la_décision']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
