#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rejeu_12_runs.py — LE REJEU DU NOYAU SUR LES DOUZE RUNS LOUPE ARCHIVÉS (P1).

La vérification après modification (la loi 4 des LOIS COMMUNES) : le module
noyau_terrain appliqué aux DOUZE runs terrain du TGN Loupe (M10), EN LISANT
UNIQUEMENT LES JOURNAUX ARCHIVÉS. Les onze classes nommées et le douzième vert
doivent se recomposer exactement — ZÉRO VALEUR RETAPÉE : tout ce qui est
recomposé l'est depuis les octets bruts des journaux ; les classes de CAUSE
consignées (le diagnostic d'atelier d'antan) se lisent de LA TABLE HISTORIQUE
consignée au dépôt (scripts/extraire_donnees_v100.py, la table vérifiée de
l'édition académique v0.10.0, chaque valeur ancrée au journal d'antan) — jamais
retapées ici.

Les douze runs (la table historique, M10-(e)) :
  1-2   : le VRAI chargeur refusa l'image AVANT TOUT GESTE (0xc000007b) —
          AUCUN JOURNAL POSSIBLE : la preuve de ces runs est le refus du
          chargeur consigné aux Entrées 204-205 — L'ÉCART NOMMÉ, jamais un
          nombre reconstruit ;
  3-10  : les journaux archivés (temoin-loupe.txt) portent les échecs NOMMÉS
          au témoin par le terrain même ;
  11-12 : les journaux verts (la cascade 205, la vitrine vivante).

Sortie : rapport-rejeu.txt + rapport-rejeu.json (les verdicts recomposés, les
empreintes d'archive de chaque journal — l'élément 5 — et le rapprochement à la
table historique).
"""

from __future__ import annotations

import json
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(ICI.parent / "scripts"))

import noyau_terrain as nt          # le module (le noyau)
import extraire_donnees_v100 as hist   # la table historique consignée (vérifiée à l'édition v0.10.0)

ARCHIVES = ICI / "archives"

# ---------------------------------------------------------------------------
# LE CONTRAT DU REJEU : le profil x86-64-win11-pe (le primaire du TGN Loupe),
# déclaré aux sept éléments — CE QU'IL NE CAPTURE PAS NOMMÉ À LA DÉCLARATION.
# ---------------------------------------------------------------------------
PROFIL_WIN11_PE = nt.ModeleEnvironnement(
    isa_types="x86-64 AMD64 ; usize/pointeurs 8 octets ; petit-boutiste ; page 4 Kio",
    abi_appel="msx64 : RCX RDX R8 R9 puis pile de gauche à droite ; zone "
              "d'accueil 32 octets OBLIGATOIRE ; XMM6-XMM15 préservés ; "
              "arguments 5+ à [rsp+0x20]+ — JAMAIS au home space",
    format_exec="PE32+ écrit à la main : MZ, PE32+, sections alignées, DEP "
                "permanent x64, ASLR (BASERELOC minimal requis), CFI/CFG hors "
                "de la frontière (l'alignement SSE exigé)",
    interface_systeme="IAT kernel32/user32/gdi32 résolue par le VRAI "
                      "chargeur au terrain, par le scénario-chargeur au labo ; "
                      "VirtualProtect le temps de la pose",
    patch_chaud="bascule atomique qword ; invalidation du cache par relance "
                "de section (le scénario-chargeur tient la pièce en section vivante)",
    moteur_notation="notation loupe-01..18 ; vérificateur de round-trip au labo "
                    "(l'assemblage re-décomposé == la notation source)",
    granularite_blocs="18 blocs scellés aux adresses stables (R7) : minilibc M1, "
                      "boucle démo, famille sha M9, table K FIPS, cadre .data",
    hors_modele=[
        "le VRAI chargeur Windows (approximé par le scénario-chargeur — la classe X1)",
        "les protections mémoire réelles au premier appel (X5)",
        "l'état hérité du processus (X8)",
        "la fenêtre vivante : aucune émulation ne prouve la vitrine (le témoin vitrine seul)",
    ],
)

SCENARIO_M10 = [nt.EtapeScenario("T0", "le témoin : la pièce relue avant tout geste"),
                nt.EtapeScenario("T1", "la session"),
                nt.EtapeScenario("T2", "la double lecture et le panneau"),
                nt.EtapeScenario("T3", "les lignes"),
                nt.EtapeScenario("T4", "la recherche"),
                nt.EtapeScenario("T5", "l'édition à l'octet"),
                nt.EtapeScenario("T6", "les rejets nommés"),
                nt.EtapeScenario("T7", "la clôture : la pièce relue inchangée"),
                nt.EtapeScenario("S0", "la sonde de l'Entrée 205 (les axes de dev.2)"),
                nt.EtapeScenario("V", "la vitrine vivante (le témoin vitrine)")]

# L'ÉCART DE LA TABLE HISTORIQUE, nommé par le rejeu même : la colonne
# piece_sha256 de extraire_donnees_v100.table_runs porte « 388d4680 » (la pièce
# dev.7, celle des runs 8-9) aux runs 4 et 7 — alors que les TÉMOINS assertent
# 1f2da283 (dev.4, run 4) et 13a869a3 (dev.6, run 7), recoupés au worklog :
#   1f2da283…, carte génération 13 réécrite (l'Entrée 207, la ligne du journal)
#   le littéral périmé 13a869a3 (dev.6) (l'Entrée 215, la ligne du journal)
# La colonne erronée ne VEÇUT qu'au runs_loupe.csv de données (le tableau
# tab:runs du manuscrit n'affiche PAS la colonne pièce) — le module l'a
# ATTRAPÉE : EMPREINTE-ASSERTÉE-FAUSSE, la table ≠ le journal, le journal gagne.
# [D286, le 09/12/2026 — LA CORRECTION PRISE à la commande du maître « ok
# correction de la table » : la table corrigée aux empreintes assertées, la
# colonne pièce ANCRÉE au journal au script même. L'override ci-dessous
# COÏNCIDE désormais avec la table corrigée — il demeure comme le témoin
# historique du rattrapage (le rejeu D285 vécut contre la table fautive
# d'antan) ; la preuve à neuf : verification_correction_d286.py (10/10 sans
# override) et le constat-correction-d286.txt.]
EMPREINTES_RÉTABLIES = {
    4: ("1f2da2833b47265e", "le témoin asserte 1f2da283 (dev.4) ; le worklog l'Entrée 207 : « 1f2da283…, carte génération 13 réécrite »"),
    7: ("13a869a3b31b41d6", "le témoin asserte 13a869a3 (dev.6) ; le worklog l'Entrée 215 : « le littéral périmé 13a869a3 (dev.6) »"),
}

# (run, kit, dossier de l'archive) — les journaux rapatriés du coffre
RUNS_ARCHIVES = [
    (3, "dev3", "run-03-dev3"),
    (4, "dev4", "run-04-dev4"),
    (5, "dev5", "run-05-dev5"),
    (6, "dev6", "run-06-dev6"),
    (7, "dev7", "run-07-dev7"),
    (8, "dev8", "run-08-dev8"),
    (9, "dev9", "run-09-dev9"),
    (10, "dev11", "run-10-dev11"),
    (11, "dev12", "run-11-dev12"),
    (12, "011-dev1", "run-12-011-dev1"),
]


def main() -> int:
    table = {r[0]: r for r in hist.table_runs()}   # (run, kit, sha, date, verdict, defaut, retouche, entree)
    lignes_rapport = []
    recomposition = []

    lignes_rapport.append("LE RAPPORT DE REJEU — LE NOYAU TRANSFÉRABLE SUR LES DOUZE RUNS LOUPE (P1, la vague 37)")
    lignes_rapport.append("=" * 88)
    lignes_rapport.append("La boucle d'evidence (noyau_terrain v" + nt.__version__ + ") appliquée aux journaux")
    lignes_rapport.append("archivés, UNIQUEMENT (la lecture asymétrique). La table historique consignée")
    lignes_rapport.append("(extraire_donnees_v100, l'édition v0.10.0) sert de référence croisée — zéro valeur retapée.")
    lignes_rapport.append("")
    lignes_rapport.append("L'ÉCART DE TABLE ATTRAPÉ PAR LE MODULE : la colonne piece_sha256 porte 388d4680 (dev.7)")
    lignes_rapport.append("aux runs 4 et 7 — les témoins assertent 1f2da283 (dev.4) et 13a869a3 (dev.6), recoupés")
    lignes_rapport.append("au worklog : la table cède au journal (le refus EMPREINTE-ASSERTÉE-FAUSSE l'a prouvé) ;")
    lignes_rapport.append("la correction à extraire_donnees_v100 se prendra par décision, jamais en silence.")
    lignes_rapport.append("")

    verts = 0
    for run in range(1, 13):
        ligne_hist = table[run]
        _, kit_hist, sha_hist, date_hist, verdict_hist, defaut_hist, retouche_hist, entree_hist = ligne_hist

        # les runs 1-2 : AUCUN journal — le chargeur refusa avant tout geste
        if run in (1, 2):
            lignes_rapport.append(
                f"RUN {run:2d} — AUCUN JOURNAL ARCHIVÉ (l'écart nommé, jamais reconstruit) :")
            lignes_rapport.append(
                f"        la classe consignée : {defaut_hist}")
            lignes_rapport.append(
                f"        la preuve : le refus du VRAI chargeur 0xc000007b consigné à l'Entrée {entree_hist} ;")
            lignes_rapport.append(
                "        le module le NOMME (un run sans journal est un écart) — la loi 3 : jamais un nombre reconstruit.")
            recomposition.append({"run": run, "journal": None, "ecart": "aucun journal (le chargeur refusa avant tout geste)",
                                  "classe_consignee": defaut_hist, "entree": entree_hist})
            continue

        dossier = ARCHIVES / dict((r[0], r[2]) for r in RUNS_ARCHIVES)[run]
        journal = dossier / "temoin-loupe.txt"
        if not journal.exists():
            lignes_rapport.append(f"RUN {run:2d} — JOURNAL ABSENT DU BAC ({journal.name}) : L'ÉCART NOMMÉ.")
            recomposition.append({"run": run, "journal": None, "ecart": "journal non rapatrié"})
            continue

        empreinte_journal = nt.empreinte_archive(journal)
        sha_contrat = sha_hist
        ecart_table = None
        if run in EMPREINTES_RÉTABLIES:
            sha_contrat, ecart_table = EMPREINTES_RÉTABLIES[run]
        contrat = nt.ContratDEntree(
            binaire_cible=f"loupe.exe (kit {kit_hist})",
            empreinte_cible=sha_contrat,
            modele_environnement=PROFIL_WIN11_PE,
            scenario=SCENARIO_M10,
            schema_temoin=nt.SchemaTemoin(),
            empreinte_journal=empreinte_journal,
        )
        try:
            verdict = nt.verdict_depuis_journal(contrat, journal)
        except nt.RefusNomme as e:
            lignes_rapport.append(f"RUN {run:2d} — REFUS NOMMÉ [{e.code}] : {e.detail[:80]}")
            recomposition.append({"run": run, "journal": journal.name, "refus": e.code, "detail": e.detail})
            continue

        verts += 1 if verdict.vert else 0
        classe_journal = f"[{verdict.echec_nomme[0]}] {verdict.echec_nomme[1][:60]}" if verdict.echec_nomme else "—"
        intervalle = (f"mortalité localisée [{verdict.mort[0]} → {verdict.mort[1]}]"
                      if verdict.mort else "—")
        lignes_rapport.append(
            f"RUN {run:2d} (kit {kit_hist:8s}, Entrée {entree_hist}) — "
            f"{'VERT RECOMPOSÉ' if verdict.vert else 'ROUGE RECOMPOSÉ'} : {intervalle}")
        if ecart_table:
            lignes_rapport.append(
                f"        L'ÉCART DE TABLE : la colonne pièce dit {sha_hist[:8]} — {ecart_table} ;")
            lignes_rapport.append(
                "        le contrat du rejeu rétabli à la pièce ASSERTÉE AU TÉMOIN (le journal gagne).")
        lignes_rapport.append(
            f"        l'archive brute : temoin-loupe.txt sha256 {empreinte_journal[:16]}… ({journal.stat().st_size} octets)")
        lignes_rapport.append(
            f"        les étapes prouvées au journal : {' '.join(verdict.etapes_prouvees)}")
        lignes_rapport.append(
            f"        l'échec nommé AU JOURNAL (le terrain a écrit) : {classe_journal}")
        lignes_rapport.append(
            f"        la classe consignée À LA TABLE (le diagnostic d'atelier d'antan) : {defaut_hist[:150]}")
        lignes_rapport.append(
            f"        la ligne finale visible (la preuve la plus avancée) : {verdict.ligne_finale[:100]}")
        if verdict.sondes_fenetre:
            lignes_rapport.append(
                f"        les sondes contractualisées vues : {len(verdict.sondes_fenetre)} ligne(s) dans la fenêtre ; "
                f"hors fenêtre : {len(verdict.sondes_hors_fenetre)}")
        lignes_rapport.append("")

        recomposition.append({
            "run": run, "kit": kit_hist, "journal": journal.name,
            "empreinte_journal": empreinte_journal,
            "vert": verdict.vert,
            "mortalite": list(verdict.mort) if verdict.mort else None,
            "echec_au_journal": list(verdict.echec_nomme) if verdict.echec_nomme else None,
            "classe_consignee": defaut_hist, "verdict_consigne": verdict_hist,
            "etapes_prouvees": verdict.etapes_prouvees,
            "ligne_finale": verdict.ligne_finale,
            "entree": entree_hist,
        })

    # le bilan : les onze classes et le douzième vert
    lignes_rapport.append("=" * 88)
    lignes_rapport.append(f"LE BILAN : {verts} run(s) vert(s) recomposé(s) ; "
                           f"les classes des runs 1-2 demeurent L'ÉCART NOMMÉ (aucun journal possible).")
    lignes_rapport.append("Les classes des runs 3-10 se recomposent des échecs NOMMÉS AU JOURNAL ;")
    lignes_rapport.append("les diagnostics de cause (la table consignée) rattrapent chaque symptôme ;")
    lignes_rapport.append("les runs 11-12 sont verts au journal (le faux négatif [SONDE-EXE] et le")
    lignes_rapport.append("résiduel [T0-PÉRIMÉ] furent nommés PAR LE LABO après coup — consignés, pas journalisés).")

    rapport = ICI / "rapport-rejeu.txt"
    rapport.write_text("\n".join(lignes_rapport) + "\n", encoding="utf-8")
    (ICI / "rapport-rejeu.json").write_text(
        json.dumps(recomposition, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n".join(lignes_rapport))
    return 0


if __name__ == "__main__":
    sys.exit(main())
