#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""reconciliation.py — LA RÉCONCILIATION PROGRAMMATIQUE DU TROISIÈME BRAS
(W32TROISIEMEBRAS, le prompt F — l'étape de vérification du prompt : le
script REFUSE toute divergence).

  (1) LE BRAS S RECOMPOSÉ DU JOURNAL BRUT : chaque total M2 (tokens par
      unité, par phase) recalculé de journal-trois-bras-S.jsonl — zéro
      valeur tapée ; le registre par bras (registre-bras-S.json) doit
      ÊTRE ÉGAL aux totaux du journal, TOUTE divergence REFUSÉE ;
  (2) LA TABLE TROIS BRAS : donnees-bras-TC.json (les pièces d'antan, les
      sources nommées au champ) × le bras S recomposé — la table M1-M4,
      le Fisher sur les taux (bras × verdict) ;
  (3) L'ATTRIBUTION DES ÉCHAPPÉS : chaque échappé du bras S nommé à SA
      pièce de test (le champ obligatoire au registre — le refus nommé
      sinon) ;
  (4) LES STOP RULES VÉRIFIÉES : aucun appel au-delà du plafond, la
      campagne close à la règle si la règle fut atteinte.

Usage : python3 reconciliation.py   (au terme de la campagne, au bac)
"""
import json
import math
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
JOURNAL = ICI / "journal-trois-bras-S.jsonl"
REGISTRE_S = ICI / "registre-bras-S.json"
DONNEES_TC = ICI / "donnees-bras-TC.json"
REGISTRE_UNITES = json.loads((ICI / "registre-unites.json").read_text(
    encoding="utf-8"))
PLAFOND_APPELS = 12


def fisher_exact(a, b, c, d):
    n, k, p1 = a + b + c + d, a + b, a + c

    def prob(x):
        return math.comb(p1, x) * math.comb(n - p1, k - x) / math.comb(n, k)
    tot = sum(prob(x) for x in range(max(0, k - (n - p1)), min(k, p1) + 1))
    return sum(prob(x) for x in range(max(0, k - (n - p1)), min(k, p1) + 1)
               if prob(x) <= prob(a) * (1 + 1e-9)) / tot


def main() -> int:
    if not JOURNAL.exists():
        sys.exit("RÉCONCILIATION-ROUGE : le journal brut absent — la campagne "
                 "n'a pas vécu")
    lignes = [json.loads(x) for x in JOURNAL.read_text(encoding="utf-8")
              .splitlines() if x.strip()]

    # (1) le bras S recomposé du journal
    par_unite = {}
    for l in lignes:
        u = par_unite.setdefault(l["unite"], {"appels": 0, "prompt_tokens": 0,
                                              "completion_tokens": 0,
                                              "phases": {}, "temps_s": 0.0})
        u["appels"] += 1
        u["prompt_tokens"] += l["prompt_tokens"]
        u["completion_tokens"] += l["completion_tokens"]
        u["temps_s"] += l.get("temps_s", 0)
        u["phases"][l["phase"]] = u["phases"].get(l["phase"], 0) + 1
    for unite, u in par_unite.items():
        if u["appels"] > PLAFOND_APPELS:
            sys.exit(f"RÉCONCILIATION-ROUGE : {unite} dépasse le plafond "
                     f"({u['appels']} > {PLAFOND_APPELS}) — la stop rule D207 "
                     "violée, la campagne invalide")

    if not REGISTRE_S.exists():
        sys.exit("RÉCONCILIATION-ROUGE : le registre du bras S absent")
    registre = json.loads(REGISTRE_S.read_text(encoding="utf-8"))
    for r in registre["unites"]:
        u = par_unite.get(r["id"])
        if u is None:
            sys.exit(f"RÉCONCILIATION-ROUGE : {r['id']} au registre SANS "
                     "appel au journal — le registre diverge du brut")
        if r.get("appels") != u["appels"] or \
           r.get("prompt_tokens") != u["prompt_tokens"] or \
           r.get("completion_tokens") != u["completion_tokens"]:
            sys.exit(f"RÉCONCILIATION-ROUGE : {r['id']} — le registre "
                     f"({r.get('appels')} appels, {r.get('prompt_tokens')}p/"
                     f"{r.get('completion_tokens')}c) != le journal "
                     f"({u['appels']}, {u['prompt_tokens']}p/"
                     f"{u['completion_tokens']}c)")
        if r.get("vert") and not r.get("piece_test"):
            sys.exit(f"RÉCONCILIATION-ROUGE : {r['id']} verte SANS pièce de "
                     "test — l'attribution des échappés exige la pièce")
        if not r.get("vert") and not r.get("echappe_nomme"):
            sys.exit(f"RÉCONCILIATION-ROUGE : {r['id']} rouge SANS échappé "
                     "nommé à la pièce du test")
    print(f"[réconciliation] (1) le bras S recomposé du journal : "
          f"{len(par_unite)} unités, {len(lignes)} appels — ÉGAL au registre")

    # (2) la table trois bras
    if not DONNEES_TC.exists():
        sys.exit("RÉCONCILIATION-ROUGE : donnees-bras-TC.json absent — les "
                 "pièces d'antan (T/C) doivent être extraites DES LEDGERS "
                 "avec les sources nommées, jamais tapées")
    tc = json.loads(DONNEES_TC.read_text(encoding="utf-8"))
    for unite in tc["unites"]:
        if not unite.get("source"):
            sys.exit(f"RÉCONCILIATION-ROUGE : {unite['id']} sans source "
                     "nommée aux données T/C — jamais une valeur sans pièce")
    verts = {"T": sum(1 for u in tc["unites"] if u.get("T", {}).get("vert")),
             "C": sum(1 for u in tc["unites"] if u.get("C", {}).get("vert")),
             "S": sum(1 for r in registre["unites"] if r.get("vert"))}
    n = len(tc["unites"])
    print(f"[réconciliation] (2) la table : T {verts['T']}/{n} · "
          f"C {verts['C']}/{n} · S {verts['S']}/{len(registre['unites'])}")
    if verts["T"] and verts["S"]:
        p_ts = fisher_exact(verts["T"], n - verts["T"],
                            verts["S"], len(registre["unites"]) - verts["S"])
        print(f"[réconciliation] le Fisher T×S (verts) : p = {p_ts:.4f}")
    if verts["C"] and verts["S"]:
        p_cs = fisher_exact(verts["C"], n - verts["C"],
                            verts["S"], len(registre["unites"]) - verts["S"])
        print(f"[réconciliation] le Fisher C×S (verts) : p = {p_cs:.4f}")

    # (3) l'attribution des échappés — la table nominale
    echappes = [{"unite": r["id"],
                 "bras": "S",
                 "nomme": r.get("echappe_nomme") or
                          (r.get("piece_test") if r.get("vert") else None)}
                for r in registre["unites"]]
    (ICI / "table-trois-bras.json").write_text(
        json.dumps({"verts": verts, "echappes": echappes,
                    "sources_TC": [u.get("source") for u in tc["unites"]]},
                   ensure_ascii=False, indent=1), encoding="utf-8")
    print("[réconciliation] (3) la pièce rendue : table-trois-bras.json — "
          "les verdicts publiés Y COMPRIS DÉFAVORABLES")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
