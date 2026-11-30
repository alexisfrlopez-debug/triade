#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pilote_crossfamille.py — LE DRIVER À REPRISE DE LA CAMPAGNE CROSS-FAMILLE
(W30FAMILLE, l'Axe 2 ; l'amendement nommé au rapport : le bac tue les processus
d'arrière-plan entre les appels — le driver relance la grille à point de reprise,
la mécanique importée byte-byte, l'ordre canonique JAMAIS re-tiré, le dosage
quinze secondes conservé, le journal-opt16.jsonl inchangé).

Le point de reprise : checkpoint-crossfamille-glm.json — chaque tâche terminée y
est consignée AU FUR ET À MESURE (jamais un résultat perdu au kill) ; le JSON
final resultats-crossfamille-glm.json est réécrit à CHAQUE tâche (le même
format que la grille d'origine).

Usage :
  python3 pilote_crossfamille.py --budget 480     (les tâches qui rentrent)
"""
import argparse
import datetime as dt
import json
import pathlib
import statistics
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))

from grille_crossfamille import une_tache, TACHES          # la mécanique importée
import campagne_opt16 as C16

CHECKPOINT = ICI / "checkpoint-crossfamille-glm.json"
RESULTATS = ICI / "resultats-crossfamille-glm.json"


def horodatage() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def aggregat(fait: dict) -> dict:
    res = {"famille": "glm", "endpoint": "z-ai", "graine": C16.GRAINE,
           "n": len(TACHES), "horodatage_debut": fait["debut"], "variantes": {}}
    for variante in ("standard", "comprime"):
        resultats = fait["variantes"][variante]
        verts = sum(1 for r in resultats if r["vert"])
        med_completion = (statistics.median([r["completion_tokens"] for r in resultats])
                          if resultats else 0)
        med_prompt = (statistics.median([r["prompt_tokens"] for r in resultats])
                      if resultats else 0)
        amorti = (sum(r["prompt_tokens"] + r["completion_tokens"] for r in resultats)
                  / max(verts, 1))
        res["variantes"][variante] = {
            "verts": verts, "n": len(resultats),
            "mediane_completion": med_completion, "mediane_prompt": med_prompt,
            "amorti_par_verte": round(amorti, 1), "resultats": resultats}
    res["horodatage_fin"] = horodatage()
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget", type=int, default=480,
                    help="secondes de marche avant arrêt propre")
    args = ap.parse_args()

    if CHECKPOINT.exists():
        fait = json.loads(CHECKPOINT.read_text(encoding="utf-8"))
    else:
        fait = {"debut": horodatage(), "variantes": {"standard": [], "comprime": []}}
        CHECKPOINT.write_text(json.dumps(fait, ensure_ascii=False), encoding="utf-8")

    fait_deja = {(v, r["bloc"]) for v in fait["variantes"] for r in fait["variantes"][v]}
    t0 = time.monotonic()
    termine = True

    for variante in ("standard", "comprime"):
        for t in TACHES:
            if (variante, t["bloc"]) in fait_deja:
                continue
            if time.monotonic() - t0 > args.budget:
                termine = False      # le budget : arrêt PROPRE avant le kill
                break
            time.sleep(15)            # LE DOSAGE RENFORCÉ conservé (le 429 d'antan)
            r = une_tache(t, variante)
            fait["variantes"][variante].append(r)
            CHECKPOINT.write_text(json.dumps(fait, ensure_ascii=False), encoding="utf-8")
            RESULTATS.write_text(json.dumps(aggregat(fait), ensure_ascii=False, indent=1),
                                 encoding="utf-8")
            print(f"  [{variante}] {r['bloc']}: {'VERT' if r['vert'] else 'ROUGE'} "
                  f"({r['tours']} tours, {r['completion_tokens']} compl., "
                  f"{r['prompt_tokens']} prompt)", flush=True)
        else:
            continue
        break

    n_fait = sum(len(fait["variantes"][v]) for v in fait["variantes"])
    print(f"[reprise] {n_fait}/36 passes faites · "
          f"{'CAMPAGNE COMPLÈTE' if termine and n_fait == 36 else 'à reprendre'}")
    return 0 if termine and n_fait == 36 else 3


if __name__ == "__main__":
    sys.exit(main())
