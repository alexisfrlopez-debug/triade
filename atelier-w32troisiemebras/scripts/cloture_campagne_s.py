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
             "(cloture_campagne_s.py), zéro valeur tapée ; LA REPRISE AU "
             "COMMANDEMENT DU MAÎTRE (le prompt C de la vague 33, "
             "instructions3.txt) : les CINQ unités restantes courues à "
             "l'ordre stratifié de la suite (loupe-05-sha256 · loupe-02-lire ·"
             " loupe-08-ligne · loupe-01-ouvrir · application) au plan gelé "
             "inchangé (sha256 15352d74…), la même rig (glm-4-plus, le CLI "
             "z-ai, gcc -O2 -std=c11 -Wall -Wextra), les mêmes stop rules D207 "
             "— LA TABLE N=7 MESURÉE COMPLÈTE : S 1/7 (loupe-08-ligne VERT au "
             "critère mécanique pré-enregistré — la ligne finale des verts au "
             "code retour 0 — L'ÉCHAPPÉ NOMMÉ À LA PIÈCE DU TEST : la ligne "
             "finale « TOUS-LES-VECTEURS-VERTS » est INCONDITIONNELLE au "
             "harnais livré (ligne 168), imprimée sur QUATRE vecteurs ROUGES "
             "de son propre journal) ; les échappés des unités rouges NOMMÉS "
             "à la pièce du test (le juge D264 inactif au bras S par dessein)"),
    "unites": unites_mesurees,
    "stop_rule_d207": (
        "LA RÈGLE ATTEINTE AU TERME DE LA SUITE : le premier run (l'Entrée "
        "514) s'arrêta NOMMÉ après deux unités consécutives à la règle sans "
        "vert (loupe-13 : 5 correctifs épuisés, la pièce conforme au "
        "différentiel mais le doré du harnais faux ; loupe-16 idem, le "
        "modèle de référence du harnais ignore le protocole à deux chiffres "
        "du contrat Q1 — les correctifs 1-4 rendirent le fichier IDENTIQUE, "
        "la boucle enrayée) ; LA REPRISE (le prompt C) courut les cinq "
        "restantes : loupe-05 ROUGE SANS règle (le harnais TRONQUÉ à la "
        "limite de complétion 4 095 jetons, le bloc jamais fermé, le harnais "
        "jamais né), loupe-02 ROUGE à la règle (le harnais ne compile pas : "
        "les types POSIX du harnais en conflit avec le shim, correctifs 3-4 "
        "IDENTIQUES aux md5 égaux), loupe-08 VERT au critère mécanique (la "
        "ligne finale des verts INCONDITIONNELLE sur quatre vecteurs "
        "rouges — l'échappé nommé à la pièce), loupe-01 ROUGE à la règle "
        "(la pièce ne compile JAMAIS : les CINQ correctifs IDENTIQUES aux "
        "md5 égaux — la boucle entièrement enrayée), application ROUGE à "
        "la règle (la pièce ne compile jamais : #include <winerror.h> hors "
        "de la liste fermée du shim, cinq correctifs distincts sans "
        "réparation) — DEUX unités consécutives à la règle au TERME de la "
        "suite (loupe-01 puis application) : la règle atteinte SANS unité "
        "restante, la table n=7 complète"),
}
REGISTRE_S.write_text(json.dumps(doc, ensure_ascii=False, indent=1),
                      encoding="utf-8")
print("[cloture] le registre du bras S :")
for u in unites_mesurees:
    print(f"  {u['id']:20s} {'VERT' if u['vert'] else 'ROUGE'} · "
          f"{u['appels']} appels · {u['prompt_tokens']}p+"
          f"{u['completion_tokens']}c · {u['temps_s']}s")
print(f"[cloture] la stop rule : {doc['stop_rule_d207'][:120]}…")
