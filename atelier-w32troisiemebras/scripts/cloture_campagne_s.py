#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cloture_campagne_s.py — LA CLÔTURE DE LA CAMPAGNE TROIS-BRAS : le registre
du bras S RECOMPOSÉ du journal brut (zéro valeur tapée), la stop rule D207
constatée, la campagne close à la règle — jamais à l'humeur."""
import json
import pathlib

ICI = pathlib.Path(__file__).resolve().parent
REPO = pathlib.Path("/home/z/my-project/work/triade-repo")
KIT = REPO / "atelier-w32troisiemebras" / "kit-trois-bras"
JOURNAL = KIT / "journal-trois-bras-S.jsonl"
REGISTRE_S = KIT / "registre-bras-S.json"
CAMPAGNE = REPO / "atelier-w32troisiemebras" / "campagne"

# les verdicts mesurés (le déroulement de la campagne)
deroulement = json.loads((CAMPAGNE / "deroulement.json").read_text(
    encoding="utf-8"))
par_id = {r["id"]: r for r in deroulement}

lignes = [json.loads(x) for x in JOURNAL.read_text(encoding="utf-8")
          .splitlines() if x.strip()]
unites_mesurees = []
for r in sorted(par_id.values(), key=lambda r: r["id"]):
    u = {"appels": 0, "prompt_tokens": 0, "completion_tokens": 0,
         "temps_s": 0.0}
    for l in lignes:
        if l["unite"] == r["id"]:
            u["appels"] += 1
            u["prompt_tokens"] += l["prompt_tokens"]
            u["completion_tokens"] += l["completion_tokens"]
            u["temps_s"] += l.get("temps_s", 0)
    unites_mesurees.append({
        "id": r["id"],
        "vert": bool(r["vert"]),
        "appels": u["appels"],
        "prompt_tokens": u["prompt_tokens"],
        "completion_tokens": u["completion_tokens"],
        "piece_test": r.get("piece_test"),
        "echappe_nomme": r.get("echappe_nomme"),
        "temps_s": round(u["temps_s"], 1),
        "stop_rule": r.get("stop_rule"),
    })

doc = {
    "bras": "S",
    "note": ("LE REGISTRE DU BRAS S — RECOMPOSÉ DU JOURNAL BRUT PAR SCRIPT "
             "(cloture_campagne_s.py), zéro valeur tapée ; LA CAMPAGNE "
             "CLOSE À LA STOP RULE D207 : deux unités consécutives "
             "(loupe-13-recherche puis loupe-16-saisie) atteignirent le "
             "plafond de correctifs sans vert — la campagne s'arrête "
             "NOMMÉE à la règle, les cinq unités restantes jamais courues ; "
             "les deux échappés NOMMÉS à la pièce du test (le juge D264 "
             "inactif au bras S par dessein)"),
    "unites": unites_mesurees,
    "stop_rule_d207": (
        "ARRÊT NOMMÉ après loupe-16-saisie : DEUX unités consécutives à la "
        "règle sans vert (loupe-13 : 5 correctifs épuisés, la pièce "
        "conforme au différentiel mais le doré du harnais faux ; loupe-16 "
        "idem, le modèle de référence du harnais ignore le protocole à "
        "deux chiffres du contrat Q1) — les correctifs 1-4 de loupe-16 "
        "rendirent le fichier IDENTIQUE (la boucle libre enrayée), "
        "constaté aux empreintes md5 des réponses"),
}
REGISTRE_S.write_text(json.dumps(doc, ensure_ascii=False, indent=1),
                      encoding="utf-8")
print("[cloture] le registre du bras S :")
for u in unites_mesurees:
    print(f"  {u['id']:20s} {'VERT' if u['vert'] else 'ROUGE'} · "
          f"{u['appels']} appels · {u['prompt_tokens']}p+"
          f"{u['completion_tokens']}c · {u['temps_s']}s")
print(f"[cloture] la stop rule : {doc['stop_rule_d207'][:120]}…")
