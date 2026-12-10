#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""derive_statuts.py — LE DÉRIVATEUR DES STATUTS (W31CLOTURE, le prompt 6 :
« PREUVES-STATUTS.json dérive les statuts des pièces… INCOMPLETE demeure
INCOMPLETE tant que la pièce n'existe pas »).

LA MÉCANIQUE : chaque run matériel du runbook (LISEZMOI-CLOTURE-MATERIELLE.md)
produit SA PIÈCE signée à pieces-runs/run<N>-*.json. Le dérivateur lit les
pièces PRÉSENTES et recompose les statuts : une pièce avec son témoin signé →
VÉCU ; la pièce absente → INCOMPLETE/EN ATTENTE — JAMAIS un statut tapé.
Le présent rapport : derive-statuts.json (la dérivation vécue, rejouable).
"""
import datetime as dt
import json
import pathlib

ICI = pathlib.Path(__file__).resolve().parent
PIECES = ICI / "pieces-runs"

RUNS = [
    ("run1-nv", "le compteur NV TPM/RPMB au poste réel",
     ["ANCRE-PERDUE", "SCELAGE-NON-ENREGISTRE",
      "RETOUR-EN-ARRIERE", "INCREMENT-NON-MONOTONE"]),
    ("run2-sacl", "la sentinelle Windows SACL/4663",
     ["Lecture non blanchie → 4663 consigné", "PV + destruction locale"]),
    ("run3-redteam", "la restauration cohérente binaire+état",
     ["CARTE-CONFORME", "GIT-CONFORME", "ANCRE-CONFORME"]),
    ("run4-tamarin", "Tamarin L1a/L2 entiers (machine > 4 Gio)", []),
    ("run4-proverif", "ProVerif aux six requêtes (machine > 4 Gio)", []),
    ("run5-fencei", "fence.i au silicium RISC-V", []),
    ("run5-machine3", "la troisième machine Loupe (T0–T7+S0)", []),
]


def statut_de(nom_piece: str) -> str:
    f = PIECES / f"{nom_piece}.json"
    if not f.exists():
        return "INCOMPLETE — la pièce n'existe pas"
    try:
        p = json.loads(f.read_text(encoding="utf-8"))
    except Exception as e:
        return f"REFUSÉ — la pièce illisible : {e.__class__.__name__}"
    if "temoin_signe" not in p:
        return "REFUSÉ — la pièce ne porte pas son témoin signé"
    return ("VÉCU — la pièce signée : " +
            str(p.get("horodatage", "?"))[:19])


def main():
    rapport = {"horodatage": dt.datetime.now(dt.timezone.utc).isoformat(
                   timespec="seconds"),
               "source": "les pièces pieces-runs/ — AUCUN statut tapé",
               "runs": {}}
    for nom, sujet, refus in RUNS:
        st = statut_de(nom)
        rapport["runs"][nom] = {"sujet": sujet, "statut": st,
                                "les_refus_attendus": refus}
        print(f"  {nom:16s} {st}")

    presents = sum(1 for r in rapport["runs"].values()
                   if r["statut"].startswith("VÉCU"))
    rapport["recapitulatif"] = (f"{presents}/{len(RUNS)} runs vécus — "
                                "INCOMPLETE demeure INCOMPLETE tant que la "
                                "pièce n'existe pas")
    (ICI / "derive-statuts.json").write_text(
        json.dumps(rapport, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(f"[écrit] derive-statuts.json — {rapport['recapitulatif']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
