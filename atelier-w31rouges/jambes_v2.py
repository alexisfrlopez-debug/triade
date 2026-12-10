#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""jambes_v2.py — LES JAMBES OPT-21 AU HARNAIS V2 (W31ROUGES — la re-mesure
de la cible CIB-EDIT-AMORTI ≤ 150 avec les levers L1-L4, le plan
PLAN-HARNAIS-V2.md gelé avant la mesure).

LA MÉCANIQUE D'ANTAN IMPORTÉE, JAMAIS RECOPIÉE (atelier-w31openweights/
jambes_opt21.py) : le gate aux deux sondes (schema_ok · cached_ok), le Fisher
exact, l'IC bootstrap (graine 20261201), les agrégats nominal/effectif. LES
DEUX CHANGEMENTS NOMMÉS : (1) LE PROMPT V2 (la plage au gabarit, le gabarit
instancié — grille_v2.prompt_v2) ; (2) LA RÉPARATION V2 (la cause nommée) ET
LA JOURNALISATION COMPLÈTE (la réponse brute + le refus détaillé à chaque
tour — la pièce que la v1 jette).

LE VERDICT PUBLIÉ CÔTÉ À CÔTÉ : la v1 (les pièces W31 au /test) demeure ; la
re-mesure v2 publie à côté, jamais à la place. La cible ≤ 150 JAMAIS re-tirée
— l'amorti NOMINAL et l'amorti EFFECTIF (le cached_tokens déduit) tous deux
publiés, la lecture à la porte cibles.

Usage (au Colab, le serveur au --cache-reuse) :
  CROSSFAM_ENDPOINT=http://localhost:8000/v1 python3 jambes_v2.py --famille qwen7b
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
R = ICI.parents[0]
for _base in (R, ICI):
    for _sous in ("atelier-w28opt16", "atelier-w30famille",
                  "atelier-w31openweights"):
        _c = _base / _sous
        if _c.exists():
            sys.path.insert(0, str(_c))

import campagne_opt16 as C16          # LE JUGE inchangé
from grille_crossfamille import TACHES
import grille_v2 as G2                # les prompts v2 + la réparation v2
from jambes_opt21 import (appeler_jambe, fisher_exact, ic_bootstrap, agrege,
                          sonde_schema, sonde_cached)

MODELE = os.environ.get("CROSSFAM_MODELE", "local")


def horodatage() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def un_bras_v2(bras: str, contrainte: bool, journal: pathlib.Path) -> list:
    """UN BRAS à la v2 : le prompt v2, la réparation v2, la pièce complète."""
    resultats = []
    for t in TACHES:
        time.sleep(3)
        notation = (C16.NOTATIONS / f"{t['bloc']}.asm").read_text(encoding="utf-8")
        empreinte = C16.sha256f(C16.NOTATIONS / f"{t['bloc']}.asm")
        n = len(notation.splitlines())
        prompt = G2.prompt_v2(t, notation, empreinte, "standard")
        essaie = {"completion_tokens": 0, "prompt_tokens": 0,
                  "cached_tokens": 0, "tours": 0}
        refus_dernier = "—"
        for tour in range(1, 4):
            texte, ligne = appeler_jambe(bras, t["bloc"], prompt, contrainte)
            essaie["completion_tokens"] += ligne["completion_tokens"]
            essaie["prompt_tokens"] += ligne["prompt_tokens"]
            essaie["cached_tokens"] += ligne["cached_tokens"]
            essaie["tours"] = tour
            piece = {"horodatage": horodatage(), "harnais": "v2", "bras": bras,
                     "tache": t["bloc"], "tour": tour,
                     "prompt_tokens": ligne["prompt_tokens"],
                     "completion_tokens": ligne["completion_tokens"],
                     "cached_tokens": ligne["cached_tokens"],
                     "response_brute": texte}
            try:
                obj = C16.valider(texte, t, notation, empreinte)   # LE JUGE inchangé
                C16.expander(t, obj, notation)                     # LE JUGE inchangé
                piece["vert"] = True
                piece["obj_emis"] = obj
                with open(journal, "a", encoding="utf-8") as f:
                    f.write(json.dumps(piece, ensure_ascii=False) + "\n")
                resultats.append({"bloc": t["bloc"], "bras": bras, "vert": True,
                                  **essaie})
                print(f"  [{bras}] {t['bloc']}: VERT "
                      f"({ligne['prompt_tokens']}p/{ligne['cached_tokens']}c"
                      f"+{ligne['completion_tokens']})", flush=True)
                break
            except C16.Refus as r:
                refus_dernier = r.nom
                piece["vert"] = False
                piece["refus_nom"] = r.nom
                piece["refus_detail"] = r.detail
                with open(journal, "a", encoding="utf-8") as f:
                    f.write(json.dumps(piece, ensure_ascii=False) + "\n")
                # le préfixe du bloc re-servi (le cache par bloc, §5 d'antan)
                prompt = G2.tour_reparation_v2(prompt, r, t, n)
        else:
            resultats.append({"bloc": t["bloc"], "bras": bras, "vert": False,
                              **essaie, "refus_final": refus_dernier})
            print(f"  [{bras}] {t['bloc']}: ROUGE ({refus_dernier})", flush=True)
    return resultats


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--famille", required=True)
    ap.add_argument("--gguf", default="")
    args = ap.parse_args()
    journal = ICI / f"journal-jambes-v2-{args.famille}.jsonl"

    print("[jambes-v2] LE GATE DU SERVING — les deux sondes d'abord")
    schema_ok = sonde_schema()
    cached_ok = sonde_cached()
    gate = {"schema_ok": schema_ok, "cached_ok": cached_ok,
            "jambe_b": "VIVANTE" if schema_ok else "SCHEMA-ABSENT",
            "jambe_c": "VIVANTE" if cached_ok else "CACHED-TOKENS-ABSENT",
            "horodatage": horodatage()}
    (ICI / f"gate-jambes-v2-{args.famille}.json").write_text(
        json.dumps(gate, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"[jambes-v2] le gate : b={gate['jambe_b']} · c={gate['jambe_c']}")

    campagne = {"famille": args.famille, "harnais": "v2", "gguf": args.gguf,
                "gate": gate, "horodatage_debut": horodatage(), "bras": {}}
    campagne["bras"]["a_standard"] = un_bras_v2("a-standard", False, journal)
    campagne["bras"]["c_cache"] = un_bras_v2("c-cache", False, journal)
    if schema_ok:
        campagne["bras"]["b_grammaire"] = un_bras_v2("b-grammaire", True, journal)
        campagne["bras"]["d_grammaire_cache"] = un_bras_v2("d-grammaire-cache",
                                                          True, journal)
    campagne["horodatage_fin"] = horodatage()

    for nom_bras, res in campagne["bras"].items():
        campagne[f"agregat_{nom_bras}"] = agrege(nom_bras, res)
        campagne[f"agregat_{nom_bras}"]["ic_nominal"] = ic_bootstrap(res, "nominal")
        campagne[f"agregat_{nom_bras}"]["ic_effectif"] = ic_bootstrap(res, "effectif")
    a = campagne["agregat_a_standard"]["verts"]
    c = campagne["agregat_c_cache"]["verts"]
    campagne["fisher_a_vs_c"] = round(fisher_exact(a, c, 18 - a, 18 - c), 6)
    if "b_grammaire" in campagne["bras"]:
        b = campagne["agregat_b_grammaire"]["verts"]
        d = campagne["agregat_d_grammaire_cache"]["verts"]
        campagne["fisher_b_vs_d"] = round(fisher_exact(b, d, 18 - b, 18 - d), 6)

    (ICI / f"resultats-jambes-v2-{args.famille}.json").write_text(
        json.dumps(campagne, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for k, v in campagne.items():
        if k.startswith("agregat_"):
            print(f"[jambes-v2] {k[8:]}: {v['verts']}/18 · nominal "
                  f"{v['amorti_nominal']} · effectif {v['amorti_effectif']}")
    print(f"[écrit] resultats-jambes-v2-{args.famille}.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
