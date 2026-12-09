#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verification_correction_d286.py — LA LOI 4 (vérification après modification).

La correction D286 (la colonne piece_sha256 des runs 4 et 7 rétablie aux
empreintes ASSERTÉES) éprouvée PAR LE MODULE MÊME : les DIX journaux archivés
des runs 3-12 rejoués avec le contrat empreinte pris À LA TABLE SEULE —
AUCUN override, AUCUNE EMPREINTES_RÉTABLIES. Si l'écart subsistait à la
table, le module refuserait nommément (EMPREINTE-ASSERTÉE-FAUSSE) : c'est
ainsi qu'il l'attrapa (D285). La correction se tient si et seulement si :

  1. les DIX rejeux PASSSENT (aucun refus) ;
  2. chaque verdict CONCORDE au rapport de rejeu d'antan (rapport-rejeu.json,
     le rejeu D285) : même vert/rouge, même mortalité à l'intervalle près,
     même échec nommé, mêmes étapes prouvées, même empreinte d'archive.

Sortie : constat-correction-d286.txt (le constat signé par le module).
Code de sortie : 0 = correction tenue, 1 = écart.
"""

from __future__ import annotations

import json
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(ICI.parent / "scripts"))

import noyau_terrain as nt               # le module (la boucle d'evidence)
import extraire_donnees_v100 as hist      # LA TABLE CORRIGÉE (D286)
from rejeu_12_runs import (PROFIL_WIN11_PE, SCENARIO_M10, RUNS_ARCHIVES)

ARCHIVES = ICI / "archives"


def main() -> int:
    table = {r[0]: r for r in hist.table_runs()}   # la table corrigée, lue PAR IMPORT
    rejeu_dantan = {e["run"]: e for e in
                    json.loads((ICI / "rapport-rejeu.json").read_text(encoding="utf-8"))
                    if "vert" in e}

    lignes = []
    lignes.append("LE CONSTAT DE VÉRIFICATION — LA CORRECTION D286 ÉPROUVÉE PAR LE MODULE MÊME")
    lignes.append("=" * 88)
    lignes.append("La table extraire_donnees_v100 CORRIGÉE (runs 4 et 7 aux empreintes assertées)")
    lignes.append("rejouée aux DIX journaux archivés des runs 3-12 : le contrat empreinte pris")
    lignes.append("À LA TABLE SEULE — AUCUN override, AUCUNE EMPREINTES_RÉTABLIES. Si l'écart")
    lignes.append("subsistait, le module refuserait nommément (EMPREINTE-ASSERTÉE-FAUSSE).")
    lignes.append("")

    ecarts = []
    for run, _kit, dossier in RUNS_ARCHIVES:      # les dix runs aux journaux archivés
        journal = ARCHIVES / dossier / "temoin-loupe.txt"
        _, kit_hist, sha_table, *_reste = table[run]
        empreinte = nt.empreinte_archive(journal)
        contrat = nt.ContratDEntree(
            binaire_cible=f"loupe.exe (kit {kit_hist})",
            empreinte_cible=sha_table,             # LA TABLE SEULE — le geste de D286
            modele_environnement=PROFIL_WIN11_PE,
            scenario=SCENARIO_M10,
            schema_temoin=nt.SchemaTemoin(),
            empreinte_journal=empreinte,
        )
        try:
            verdict = nt.verdict_depuis_journal(contrat, journal)
        except nt.RefusNomme as e:
            ecarts.append(f"run {run} : REFUS NOMMÉ [{e.code}] — la correction ne tient pas")
            lignes.append(f"RUN {run:2d} (kit {kit_hist:8s}) — REFUS [{e.code}] : {e.detail[:70]}")
            continue

        dantan = rejeu_dantan[run]
        concorde = (
            verdict.vert == dantan["vert"]
            and list(verdict.mort or []) == (dantan["mortalite"] or [])
            and (list(verdict.echec_nomme) if verdict.echec_nomme else None) == dantan["echec_au_journal"]
            and verdict.etapes_prouvees == dantan["etapes_prouvees"]
            and empreinte == dantan["empreinte_journal"]
        )
        if not concorde:
            ecarts.append(f"run {run} : le verdict diffère du rejeu d'antan (D285)")
        lignes.append(
            f"RUN {run:2d} (kit {kit_hist:8s}, pièce à la table {sha_table}) — "
            f"{'VERT' if verdict.vert else 'ROUGE'} REJOUÉ SANS OVERRIDE"
            + (" ; CONCORDE au rejeu d'antan" if concorde else " ; ÉCART AU REJEU D'ANTAN")
        )

    lignes.append("")
    lignes.append("=" * 88)
    lignes.append(
        f"LE BILAN : {10 - len([e for e in ecarts if 'REFUS' in e])}/10 rejeux passés SANS refus ; "
        f"{10 - len(ecarts)}/10 verdicts CONCORDENT au rapport de rejeu d'antan (D285) ; "
        f"les empreintes de la table (1f2da283 au run 4, 13a869a3 au run 7) sont celles-là "
        f"mêmes qu'assertent les témoins — L'ÉCART DE TABLE EST SOLDÉ À LA SOURCE."
        if not ecarts else f"LE BILAN : {len(ecarts)} écart(s) — LA CORRECTION NE TIENT PAS."
    )
    constat = ICI / "constat-correction-d286.txt"
    constat.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print("\n".join(lignes))
    print("\nLe constat écrit :", constat)
    return 1 if ecarts else 0


if __name__ == "__main__":
    sys.exit(main())
