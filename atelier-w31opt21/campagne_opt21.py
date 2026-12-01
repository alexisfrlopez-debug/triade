#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""campagne_opt21.py — LA CAMPAGNE OPT-21 (W31OPT21, le prompt 3 ; le plan gelé
PLAN-OPT21.md sha256 9a5fbf3c… consigné AVANT toute mesure, le commit poussé ;
le gate du jour gate-opt21.json : SERVING-ABSENT + CACHED-TOKENS-ABSENT — les
bras mesurés au bac : (a) STANDARD et (b) GRAMMAIRE CLIENT SEUL ; les jambes
(c) cache et (d) combinées vivent au kit Colab, protocole gelé §5).

LA MÉCANIQUE D'ANTAN IMPORTÉE (atelier-w28opt16/campagne_opt16.py — jamais
recopiée : les quatre refus fail-closed, l'expandeur d264, le journal usage
natif) ; la grille : 18 tâches d'édition, graine 20261117, l'ordre canonique
JAMAIS re-tiré.

BRAS (a) STANDARD — le flux d'antan : la boucle ≤ 3 tours, le tour de
réparation AU BORD (le prompt réinjectant le refus exact).
BRAS (b) GRAMMAIRE CLIENT — UN appel du bord par tâche, la validation au
matcher compilé (llguidance + tokenizer Qwen), la réparation LOCALE des
clôtures et blancs, JAMAIS un tour du bord ; GRAMMAIRE-REFUSÉ nommé sinon.

Usage : python3 campagne_opt21.py --budget 2400        (reprise par checkpoint)
        python3 campagne_opt21.py --budget 2400 --bras b   (le bras seul)
"""
import argparse
import datetime as dt
import json
import pathlib
import statistics
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
R = ICI.parents[0]
sys.path.insert(0, str(R / "atelier-w28opt16"))

import campagne_opt16 as C16

from grammaire_client import GrammaireClient

TACHES = json.loads(
    (R / "atelier-opt05-pe6iv71fj" / "taches-edition.json").read_text(encoding="utf-8"))
JOURNAL = ICI / "journal-opt21.jsonl"
CHECKPOINT = ICI / "checkpoint-opt21.json"
RESULTATS = ICI / "resultats-opt21.json"
GRAINE_BOOTSTRAP = 20261201
DOSAGE = 15          # le dosage reconduit (le 429 d'antan)


def horodatage() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def bras_standard(t, notation, empreinte):
    """BRAS (a) — le flux d'antan reconduit (la boucle ≤ 3 tours au bord)."""
    prompt = C16.prompt_tache(t, notation, empreinte)
    essaie = {"completion_tokens": 0, "prompt_tokens": 0, "tours": 0, "appels": 0}
    refus_dernier = "—"
    for tour in range(1, 4):
        texte, ligne = C16.appeler_et_compter("opt21-standard", t["bloc"], prompt)
        essaie["completion_tokens"] += ligne["completion_tokens"]
        essaie["prompt_tokens"] += ligne["prompt_tokens"]
        essaie["tours"] = tour
        essaie["appels"] += 1
        essaie["modele"] = ligne.get("modele", "")
        try:
            obj = C16.valider(texte, t, notation, empreinte)
            C16.expander(t, obj, notation)
            return {"bloc": t["bloc"], "bras": "standard", "vert": True, **essaie}
        except C16.Refus as r:
            refus_dernier = r.nom
            prompt = C16.tour_reparation(prompt, r)
    return {"bloc": t["bloc"], "bras": "standard", "vert": False, **essaie,
            "refus_final": refus_dernier}


def bras_grammaire(t, notation, empreinte, g: GrammaireClient):
    """BRAS (b) — UN appel, la validation au matcher compilé, la réparation
    LOCALE (clôtures/blancs), JAMAIS un tour du bord."""
    prompt = C16.prompt_tache(t, notation, empreinte)
    essaie = {"completion_tokens": 0, "prompt_tokens": 0, "tours": 1, "appels": 1}
    texte, ligne = C16.appeler_et_compter("opt21-grammaire", t["bloc"], prompt)
    essaie["completion_tokens"] = ligne["completion_tokens"]
    essaie["prompt_tokens"] = ligne["prompt_tokens"]
    essaie["modele"] = ligne.get("modele", "")
    repaire, accepte, refus_grammaire = g.juger(texte)
    essaie["reparation_locale"] = (repaire != texte.strip())
    if not accepte:
        return {"bloc": t["bloc"], "bras": "grammaire", "vert": False,
                **essaie, "refus_final": refus_grammaire}
    try:
        obj = C16.valider(repaire, t, notation, empreinte)
        C16.expander(t, obj, notation)
        return {"bloc": t["bloc"], "bras": "grammaire", "vert": True, **essaie}
    except C16.Refus as r:
        return {"bloc": t["bloc"], "bras": "grammaire", "vert": False,
                **essaie, "refus_final": r.nom}


def ic_bootstrap(costs, verts, n=2000, graine=GRAINE_BOOTSTRAP):
    """L'IC 95 % de l'amorti — l'unité de rééchantillonnage LA TÂCHE (le plan §6)."""
    import random
    if not verts:
        return None
    rng = random.Random(graine)
    n_t = len(costs)
    amortis = []
    for _ in range(n):
        tirage = [costs[rng.randrange(n_t)] for _ in range(n_t)]
        v = sum(1 for c in tirage if c >= 0)   # coûts marqués : positif = vert
        s = sum(abs(c) for c in tirage)
        amortis.append(s / v if v else float("inf"))
    amortis.sort()
    return [round(amortis[int(0.025 * n)], 1), round(amortis[int(0.975 * n)], 1)]


def fisher_exact(v1, n1, v2, n2):
    """Le Fisher exact sur la faisabilité (le même test que w30famille) —
    vérifié contre les canons : 17/18 vs 7/18 → p = 0,000945 ; 9/18 vs
    18/18 → p = 0,001033."""
    from math import comb
    c1 = v1 + v2
    total = n1 + n2

    def proba_table(a):
        b = n1 - a
        c = c1 - a
        d = n2 - c
        if b < 0 or c < 0 or d < 0:
            return 0.0
        return comb(n1, a) * comb(n2, c) / comb(total, c1)

    p_obs = proba_table(v1)
    p = sum(proba_table(a) for a in range(min(n1, c1) + 1)
            if proba_table(a) <= p_obs * (1 + 1e-9))
    return round(p, 6)


def aggregat(fait):
    res = {"campagne": "OPT-21", "plan": "PLAN-OPT21.md (sha256 9a5fbf3c…)",
           "grille": "18 tâches d'édition, graine 20261117, ordre canonique",
           "gate": json.loads((ICI / "gate-opt21.json").read_text(encoding="utf-8"))["VERDICT"],
           "horodatage_debut": fait["debut"], "bras": {}}
    for bras in ("standard", "grammaire"):
        resultats = fait["bras"][bras]
        verts = sum(1 for r in resultats if r["vert"])
        med_c = statistics.median([r["completion_tokens"] for r in resultats]) if resultats else 0
        med_p = statistics.median([r["prompt_tokens"] for r in resultats]) if resultats else 0
        amorti = sum(r["prompt_tokens"] + r["completion_tokens"]
                    for r in resultats) / max(verts, 1)
        couts_marques = [ (r["prompt_tokens"] + r["completion_tokens"]) * (1 if r["vert"] else -1)
                         for r in resultats ]
        ic = ic_bootstrap(couts_marques, verts) if resultats else None
        res["bras"][bras] = {
            "verts": verts, "n": len(resultats),
            "mediane_completion": med_c, "mediane_prompt": med_p,
            "amorti_par_verte": round(amorti, 1), "ic95_amorti": ic,
            "resultats": resultats}
    if res["bras"]["standard"]["n"] and res["bras"]["grammaire"]["n"]:
        res["fisher_faisabilite"] = fisher_exact(
            res["bras"]["standard"]["verts"], res["bras"]["standard"]["n"],
            res["bras"]["grammaire"]["verts"], res["bras"]["grammaire"]["n"])
    res["horodatage_fin"] = horodatage()
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget", type=int, default=2400, help="secondes avant arrêt propre")
    ap.add_argument("--bras", default="", help="standard | grammaire (vide = les deux)")
    args = ap.parse_args()
    bras_liste = [b for b in ("standard", "grammaire") if not args.bras or b == args.bras]

    g = GrammaireClient()
    if CHECKPOINT.exists():
        fait = json.loads(CHECKPOINT.read_text(encoding="utf-8"))
    else:
        fait = {"debut": horodatage(), "bras": {"standard": [], "grammaire": []}}
        CHECKPOINT.write_text(json.dumps(fait, ensure_ascii=False), encoding="utf-8")

    fait_deja = {(b, r["bloc"]) for b in fait["bras"] for r in fait["bras"][b]}
    t0 = time.monotonic()
    termine = True

    for bras in bras_liste:
        for t in TACHES:
            if (bras, t["bloc"]) in fait_deja:
                continue
            if time.monotonic() - t0 > args.budget:
                termine = False
                break
            time.sleep(DOSAGE)
            notation = (C16.NOTATIONS / f"{t['bloc']}.asm").read_text(encoding="utf-8")
            empreinte = C16.sha256f(C16.NOTATIONS / f"{t['bloc']}.asm")
            r = None
            for tentative in range(1, 4):
                try:
                    if bras == "standard":
                        r = bras_standard(t, notation, empreinte)
                    else:
                        r = bras_grammaire(t, notation, empreinte, g)
                    break
                except RuntimeError as err:
                    # L'APPEL DU BORD ÉCHOUÉ (le quota 429, la route) — la
                    # reprise nommée : dormir, RETENTER la tâche, jamais sautée
                    print(f"  [{bras}] {t['bloc']}: l'appel échoué "
                          f"(tentative {tentative}) — {str(err)[:80]}", flush=True)
                    time.sleep(120 * tentative)
            if r is None:
                print(f"  [{bras}] {t['bloc']}: TROIS tentatives échouées — "
                      f"la tâche demeurera à reprendre", flush=True)
                termine = False
                continue
            fait["bras"][bras].append(r)
            CHECKPOINT.write_text(json.dumps(fait, ensure_ascii=False), encoding="utf-8")
            RESULTATS.write_text(json.dumps(aggregat(fait), ensure_ascii=False, indent=1),
                                 encoding="utf-8")
            print(f"  [{bras}] {r['bloc']}: {'VERT' if r['vert'] else 'ROUGE'} "
                  f"({r['tours']} tour, {r['completion_tokens']} compl., "
                  f"{r['prompt_tokens']} prompt"
                  + (f", rep. locale" if r.get("reparation_locale") else "") + ")", flush=True)
        else:
            continue
        break

    n_fait = sum(len(fait["bras"][b]) for b in fait["bras"])
    cible = sum(len(TACHES) for b in bras_liste)
    print(f"[reprise] {n_fait} passes faites · "
          f"{'CAMPAGNE COMPLÈTE' if termine and n_fait >= 36 else 'à reprendre'}")
    return 0 if termine and n_fait >= 36 else 3


if __name__ == "__main__":
    sys.exit(main())
