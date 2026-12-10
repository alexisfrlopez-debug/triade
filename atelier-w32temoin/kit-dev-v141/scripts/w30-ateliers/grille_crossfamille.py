#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""grille_crossfamille.py — LE HARNAIS CROSS-FAMILLE (W30FAMILLE, l'Axe 2 de
l'évaluation, la vague 30 ; le plan gelé PLAN-W30AXES.md, cible W30-CROSSFAM).

LA GRILLE : les 18 tâches d'édition OPT-16 à la graine 20261117 reconduite,
l'ordre canonique JAMAIS re-tiré, le schéma fermé D264 étendu, la boucle ≤ 3
tours, le budget `usage` natif journalisé — LA MÊME MÉCANIQUE que la
campagne d'antan (atelier-w28opt16/campagne_opt16.py importée, jamais recopiée :
les quatre refus fail-closed et l'expansion client byte-byte reconduits).

LA FAMILLE : le paramètre. Le BRAS GLM vit au bac par le CLI z-ai (la famille
d'agent du projet — glm-4-plus d'antan, le modèle du bord consigné au journal) ;
les bras open-weights vivront au KIT COLAB du maître (le client llama.cpp au
dossier kit-colab/, la même grille, la même journalisation).

LE LEVIER 1 DE L'AXE 3 VÉCU DANS LA MÊME GRILLE : chaque tâche passe AUX DEUX
variantes du prompt — la STANDARD (celle d'antan) et la COMPRIMÉE (le préambule
réduit, le schéma raccourci : le levier « compression du prompt matériel ») —
la différence de prompt_tokens EST la donnée du levier, la différence de
faisabilité EST l'arbitrage (jamais une tenue silencieuse, la politique
lexicographique S>Perf>Opt>Coût).

Usage :
  python3 grille_crossfamille.py --famille glm            (les 18×2 passes)
  python3 grille_crossfamille.py --famille glm --taches 3 (le pilote court)
"""
import argparse
import time
import datetime as dt
import json
import pathlib
import statistics
import sys

ICI = pathlib.Path(__file__).resolve().parent
R = ICI.parents[0]
sys.path.insert(0, str(R / "atelier-w28opt16"))

import campagne_opt16 as C16          # la mécanique d'antan, importée jamais recopiée
import os

sys.path.insert(0, str(ICI / "kit-colab"))
try:
    from client_llamacpp import appeler_llamacpp
except ImportError:
    appeler_llamacpp = None

ENDPOINT = os.environ.get("CROSSFAM_ENDPOINT", "")

sys.path.insert(0, str(ICI / "kit-colab"))
try:
    from client_llamacpp import appeler_llamacpp
except ImportError:
    appeler_llamacpp = None

ENDPOINT = os.environ.get("CROSSFAM_ENDPOINT", "")

TACHES = json.loads((R / "atelier-opt05-pe6iv71fj" / "taches-edition.json").read_text(
    encoding="utf-8"))
RESULTATS = ICI / "resultats-crossfamille-glm.json"   # (renommé par --famille au main)

SCHEMA_COURT = '{"op":"substituer","dst":"<bloc>","offset":<i>,"src":"<ligne>"}'


def prompt_comprime(t, notation: str, empreinte: str) -> str:
    """LE LEVIER 1 : le prompt matériel comprimé (le préambule réduit, le
    schéma raccourci) — la consigne et le contrat intacts (l'information
    opérative inchangée, la cire seule fondue)."""
    return (
        "ÉDITION par diff structuré.\n"
        f"BLOC {t['bloc']} (sha256 {empreinte[:16]}…) · {len(notation.splitlines())} lignes (index 0).\n"
        f"CONSIGNE : {t['consigne']}\n"
        "Réponds UNIQUEMENT ce JSON exact : \n"
        f"{SCHEMA_COURT}\n"
        "(op=substituer ; offset=index de la ligne à réviser ; src=la ligne nouvelle exacte)")


def horodatage() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def une_tache(t, variante: str) -> dict:
    notation = (C16.NOTATIONS / f"{t['bloc']}.asm").read_text(encoding="utf-8")
    empreinte = C16.sha256f(C16.NOTATIONS / f"{t['bloc']}.asm")
    if variante == "standard":
        prompt = C16.prompt_tache(t, notation, empreinte)
    else:
        prompt = prompt_comprime(t, notation, empreinte)

    essaie = {"completion_tokens": 0, "prompt_tokens": 0, "tours": 0}
    refus_dernier = "—"
    for tour in range(1, 4):
        if ENDPOINT and appeler_llamacpp:
            texte, ligne = appeler_llamacpp(f"crossfamille-{variante}", t["bloc"], prompt)
        else:
            texte, ligne = C16.appeler_et_compter(f"crossfamille-{variante}", t["bloc"], prompt)
        essaie["completion_tokens"] += ligne["completion_tokens"]
        essaie["prompt_tokens"] += ligne["prompt_tokens"]
        essaie["tours"] = tour
        essaie["modele"] = ligne.get("modele", "")
        try:
            obj = C16.valider(texte, t, notation, empreinte)
            C16.expander(t, obj, notation)
            return {"bloc": t["bloc"], "variante": variante, "vert": True, **essaie}
        except C16.Refus as r:
            refus_dernier = r.nom
            prompt = C16.tour_reparation(prompt, r)
    return {"bloc": t["bloc"], "variante": variante, "vert": False, **essaie,
            "refus_final": refus_dernier}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--famille", default="glm", help="glm (le bac) ou le nom open-weights (au Colab, avec CROSSFAM_ENDPOINT)")
    ap.add_argument("--taches", type=int, default=0, help="le pilote court (n premières)")
    args = ap.parse_args()

    taches = TACHES if not args.taches else TACHES[: args.taches]
    res = {"famille": args.famille, "endpoint": ENDPOINT or "z-ai", "graine": C16.GRAINE, "n": len(taches),
           "horodatage_debut": horodatage(), "variantes": {}}

    for variante in ("standard", "comprime"):
        resultats = []
        for t in taches:
            time.sleep(15)             # LE DOSAGE RENFORCÉ : le 429 du bord nommé, quinze secondes entre tâches
            r = une_tache(t, variante)
            resultats.append(r)
            print(f"  [{variante}] {r['bloc']}: {'VERT' if r['vert'] else 'ROUGE'} "
                  f"({r['tours']} tours, {r['completion_tokens']} compl., "
                  f"{r['prompt_tokens']} prompt)", flush=True)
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
        print(f"[{variante}] {verts}/{len(resultats)} verts · médiane compl. "
              f"{med_completion} · médiane prompt {med_prompt} · amorti {amorti:.1f}")

    res["horodatage_fin"] = horodatage()
    RESULTATS.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[écrit] {RESULTATS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
