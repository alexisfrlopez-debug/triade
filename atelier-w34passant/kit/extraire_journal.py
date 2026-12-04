#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""extraire_journal.py — L'EXTRACTION PROGRAMMATIQUE DU JOURNAL DE RÉPLICATION
(W30REPLICATION, l'Axe 1 — la règle du dépôt original reconduite : les tableaux
se recomposent du journal append-only, ZÉRO valeur tapée à la main).

Le journal (une ligne JSON par événement, jamais rétrodaté) :
  {"t": "evenement", ...} avec les types :
  - installation   {machine, python, unicorn, keystone}
  - oracle         {graine, volume, total_cas, empreinte, blocs}
  - notation      {module, round_trip, verdict}
  - cout           {tache, budget_usage, tours, vert}
  - annotation     {items, kappa, n}
  - note           {texte}

La sortie : les TABLEAUX du rapport de réplication (markdown), recomposés
exclusivement des lignes du journal — la même discipline que la provenance
du dépôt (provenance_tableaux.py : chaque ligne se recompose de sa source).
"""
import json
import sys
from collections import Counter


def extraire(chemin):
    lignes = []
    with open(chemin, encoding="utf-8") as fh:
        for n, brut in enumerate(fh, 1):
            brut = brut.strip()
            if not brut:
                continue
            try:
                lignes.append(json.loads(brut))
            except json.JSONDecodeError as e:
                print(f"AVERTISSEMENT : ligne {n} mal formée — {e} (nommée, jamais jetée)")
    return lignes


def tableaux(lignes):
    out = ["# LES TABLEAUX DU RAPPORT DE RÉPLICATION — recomposés du journal (zéro main)", ""]

    installations = [l for l in lignes if l.get("t") == "installation"]
    if installations:
        out.append("## L'installation (M0')")
        out.append("| machine | python | unicorn | keystone |")
        out.append("|---|---|---|---|")
        for i in installations:
            out.append(f"| {i.get('machine','—')} | {i.get('python','—')} | "
                        f"{i.get('unicorn','—')} | {i.get('keystone','—')} |")
        out.append("")

    oracles = [l for l in lignes if l.get("t") == "oracle"]
    if oracles:
        out.append("## LES COURSES DE L'ORACLE (les graines AVANT, les empreintes APRÈS)")
        out.append("| graine | volume | total_cas | empreinte |")
        out.append("|---|---|---|---|")
        for o in oracles:
            out.append(f"| {o.get('graine')} | {o.get('volume')} | "
                        f"{o.get('total_cas')} | {o.get('empreinte')} |")
        out.append("")

    notations = [l for l in lignes if l.get("t") == "notation"]
    if notations:
        out.append("## LES NOTATIONS (M1') — le round-trip et le verdict au juge")
        out.append("| module | round-trip | verdict |")
        out.append("|---|---|---|")
        for n in notations:
            out.append(f"| {n.get('module')} | {n.get('round_trip')} | {n.get('verdict')} |")
        verts = sum(1 for n in notations if str(n.get("verdict", "")).upper().startswith("VERT"))
        out.append(f"\n**{verts}/{len(notations)} modules verts au juge.**")
        out.append("")

    couts = [l for l in lignes if l.get("t") == "cout"]
    if couts:
        vals = sorted(c.get("budget_usage", 0) for c in couts)
        med = vals[len(vals) // 2] if vals else 0
        verts = sum(1 for c in couts if c.get("vert"))
        out.append("## LES COÛTS EN TOKENS (M2') — le budget `usage` natif")
        out.append(f"- n = {len(couts)} tâches · vertes {verts}/{len(couts)} · "
                   f"la médiane {med} tokens")
        out.append(f"- les budgets publiés du manuscrit (la comparaison) : localiser 627 · "
                   f"éditer 674 · ajouter 2 200 — TON écart est la donnée de réplication")
        out.append("")

    annotations = [l for l in lignes if l.get("t") == "annotation"]
    if annotations:
        out.append("## LA DOUBLE ANNOTATION (la grille F/L)")
        for a in annotations:
            verdict = ("ACCEPTÉE" if a.get("kappa", 0) >= 0.61 and a.get("n", 0) >= 50
                       else "SOUS LE SEUIL — re-forme, re-note")
            out.append(f"- n = {a.get('n')} items · κ = {a.get('kappa')} → {verdict} "
                       f"(l'acceptation pré-enregistrée : κ ≥ 0,61 SUR n ≥ 50)")
        out.append("")

    notes = [l for l in lignes if l.get("t") == "note"]
    if notes:
        out.append("## LES NOTES DE PARCOURS (jamais rétrodatées)")
        for nt in notes:
            out.append(f"- {nt.get('texte')}")
        out.append("")

    compteur = Counter(l.get("t") for l in lignes)
    out.append(f"**LE JOURNAL : {len(lignes)} événements — " +
              " · ".join(f"{k} {v}" for k, v in sorted(compteur.items())) + "**")
    return "\n".join(out)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    lignes = extraire(sys.argv[1])
    print(tableaux(lignes))
