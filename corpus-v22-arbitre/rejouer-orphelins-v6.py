#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rejouer-orphelins-v6.py — LE REJEU DES V6 VERTS SANS PREUVE (le complément
du kit paires à jouer v1).

La porte P2 a rejoué les 96 membres des 48 paires DPO. Mais le TRAIN porte
des triples v6 marqués VERT PAR LA GRAMMAIRE GBNF qui ne vivent dans AUCUNE
paire : leur statut à la chaîne d'assemblage est INCONNU. Ce script les
rejoue au même juge (triade_gym.episode — la chaîne v2 intégralement) et
consigne chaque membre au journal, MÊME SCHÉMA que journal-paires-jouees.jsonl
(membre « orphelin », paire null).

La règle : aucun LLM, aucun réseau — le rejeu local, le juge du dépôt.

LE GESTE (Windows, le dépôt du kit v1 en place — C:\\home\\my-project\\depot) :
  py -3 rejouer-orphelins-v6.py --journal journal-paires-jouees.jsonl
LE GESTE (WSL / Linux) :
  python3 rejouer-orphelins-v6.py --journal journal-paires-jouees.jsonl
Usage :
  rejouer-orphelins-v6.py [--depot CHEMIN] [--corpus CHEMIN]
      [--journal journal-paires-jouees.jsonl ...] [--sortie journal-orphelins-v6.jsonl]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import sys
import time


# --------------------------------------------- LE DÉPÔT AU CHEMIN ANCRÉ ----
def resoudre_depot(explicite: str | None) -> pathlib.Path:
    """Le dépôt au chemin ANCRÉ du gym (la mécanique du kit paires à jouer
    v1) : sous Windows un chemin ancré sans lettre de lecteur résout CONTRE
    LE LECTEUR COURANT — on épingle donc le lecteur du dépôt (C: d'abord)
    et on y DEMEURE (os.chdir) : le gym voit exactement le dépôt attendu."""
    if os.name == "nt":
        if explicite:
            depot = pathlib.Path(explicite).resolve()
            racine = pathlib.Path(depot.anchor)
        else:
            depot = None
            racines = ["C:\\", pathlib.Path(__file__).resolve().anchor, "D:\\", "E:\\"]
            for r in racines:
                cand = pathlib.Path(r, "home", "my-project", "depot")
                if (cand / "atelier-gym-3x9cf4e5d" / "triade_gym.py").exists():
                    depot, racine = cand, pathlib.Path(r)
                    break
            if depot is None:
                raise SystemExit("INTROUVABLE : C:\\home\\my-project\\depot (le dépôt du kit "
                                 "paires à jouer v1) — relancez d'abord COMMENCER-PAIRES.bat, "
                                 "ou passez --depot CHEMIN.")
        os.chdir(str(racine))
        return depot
    return pathlib.Path(explicite or "/home/z/my-project/depot").resolve()


def importe_gym(depot: pathlib.Path):
    """Import triade_gym PROPREMENT (le dépôt local, les modules purgés)."""
    for m in list(sys.modules):
        if m.startswith(("triade_gym", "campagne_v4", "client_")):
            del sys.modules[m]
    gym_dir = depot / "atelier-gym-3x9cf4e5d"
    if not (gym_dir / "triade_gym.py").exists():
        raise SystemExit("INTROUVABLE : %s — le dépôt sparse clone est-il en place ?" % gym_dir)
    sys.path.insert(0, str(gym_dir))
    import triade_gym  # noqa
    return triade_gym


def charge_jsonl(chemin: pathlib.Path) -> list:
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def main() -> int:
    ap = argparse.ArgumentParser(description="Le rejeu des v6 VERTS sans preuve a la chaine")
    ap.add_argument("--depot", default=None,
                    help="la racine du dépôt (défaut : C:\\home\\my-project\\depot sous Windows, "
                         "/home/z/my-project/depot ailleurs)")
    ap.add_argument("--corpus", default=None,
                    help="le corpus v2.1 (défaut : <depot>/depot-zenodo-corpus-v21)")
    ap.add_argument("--journal", action="append", default=[],
                    help="un journal de rejeu déjà joué (répétable) — les triples y figurant ne sont PAS rejoués")
    ap.add_argument("--sortie", default="journal-orphelins-v6.jsonl",
                    help="le journal append-only de sortie")
    args = ap.parse_args()

    # les chemins UTILISATEUR résolus AVANT l'épinglage de lecteur (chdir)
    journaux = [pathlib.Path(j).resolve() for j in args.journal]
    sortie = pathlib.Path(args.sortie).resolve()

    depot = resoudre_depot(args.depot)
    corpus = pathlib.Path(args.corpus).resolve() if args.corpus else depot / "depot-zenodo-corpus-v21"
    train = charge_jsonl(corpus / "train.jsonl")

    # Les triples DÉJÀ rejoués (preuve existante) — on ne rejoue jamais deux fois
    deja = set()
    for j in journaux:
        deja |= {l["triple"] for l in charge_jsonl(j)}

    # Les cibles v6 « VERT » (le filtre SFT de la recette) sans rejeu
    orphelins = [l for l in train
                 if l.get("vague") == "v6" and l.get("verdict") == "VERT"
                 and l.get("reponse") and l["triple"] not in deja]
    if not orphelins:
        print("AUCUN orphelin — tous les v6 VERT du TRAIN ont déjà leur preuve à la chaîne.")
        return 0

    print("LE REJEU DES ORPHELINS v6 — %d triple(s) sans preuve :" % len(orphelins))
    for l in orphelins:
        print("   %s  (%s)" % (l["triple"], l["bloc"]))

    gym = importe_gym(depot)
    run = time.strftime("%Y%m%d-%H%M%S")
    lignes, t0 = [], time.perf_counter()
    for l in orphelins:
        t1 = time.perf_counter()
        res = gym.episode(l["bloc"], l["reponse"])
        horloge = time.perf_counter() - t1
        refus = next((d.get("refus") for d in res["niveaux"].values() if d.get("refus")), None)
        lignes.append({
            "run": run,
            "paire": None,
            "contrat": "-".join(l["bloc"].split("-")[:2]),
            "bloc": l["bloc"],
            "membre": "orphelin",
            "triple": l["triple"],
            "vague": "v6",
            "porte_p2": "VERTE",
            "recompense": res["recompense_totale"],
            "niveaux": {n: d["recompense"] for n, d in res["niveaux"].items()},
            "refus_nomme": refus,
            "horloge_s": round(horloge, 3),
            "sha256": hashlib.sha256(l["reponse"].encode("utf-8")).hexdigest(),
        })
        print("   %s  ->  %.1f/5.0  %s" % (
            l["triple"], res["recompense_totale"], ("— " + refus) if refus else "(la chaîne VERTE)"))

    avec = sortie.exists()
    with open(sortie, "a", encoding="utf-8") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
    print("\nOK — %d ligne(s) %s au journal %s (run %s, %.2f s au juge)" % (
        len(lignes), "APPENDÉES" if avec else "ÉCRITES", sortie, run,
        time.perf_counter() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
