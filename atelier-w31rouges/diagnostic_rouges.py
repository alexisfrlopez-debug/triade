#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""diagnostic_rouges.py — LE PILOTE DE LECTURE DES ROUGES W31 (le plan gelé
PLAN-DIAGNOSTIC-ROUGES-W31.md § 4 : TROIS tâches rouges du bras GLM au bac,
la grille canonique INCHANGÉE, CHAQUE tour journalisé — la réponse brute ET
le refus nommé + détaillé, la pièce que le harnais v1 jette).

AUCUN verdict porté, AUCUNE cible touchée : la lecture seule. Les candidates
H1-H5 pré-enregistrées au plan AVANT la donnée.
"""
import json
import pathlib
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
R = ICI.parents[0]
# LA CONVENTION DU DÉPÔT (les ateliers frères au même niveau)
for _base in (R, ICI):
    for _sous in ("atelier-w28opt16", "atelier-w30famille"):
        _c = _base / _sous
        if _c.exists():
            sys.path.insert(0, str(_c))

import campagne_opt16 as C16                       # la mécanique d'antan, importée
from grille_crossfamille import prompt_comprime    # le levier 1 d'antan, importé

JOURNAL = ICI / "diagnostic-rouges.jsonl"
LISIBLE = ICI / "diagnostic-rouges-lisible.txt"

# Les trois tâches rouges du bras GLM (le plan § 4, nommées AVANT la donnée)
PILOTE = [
    ("loupe-17-sauver", "standard"),   # le rouge du standard GLM (w30famille)
    ("loupe-07-cumul", "comprime"),    # rouge comprimé GLM — la classe encodage équivalent
    ("loupe-03-fermer", "comprime"),   # rouge comprimé GLM ET rouge standard qwen7b (48→47)
]


def horodatage():
    import datetime as dt
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def une_tache_lecture(t, variante):
    """La grille d'antan INCHANGÉE — plus la pièce manquante : la réponse brute
    et le refus DÉTAILLÉ journalisés à CHAQUE tour (le colmatage du plan § 2)."""
    notation = (C16.NOTATIONS / f"{t['bloc']}.asm").read_text(encoding="utf-8")
    empreinte = C16.sha256f(C16.NOTATIONS / f"{t['bloc']}.asm")
    if variante == "standard":
        prompt = C16.prompt_tache(t, notation, empreinte)
    else:
        prompt = prompt_comprime(t, notation, empreinte)

    lignes_journal = []
    refus_dernier = None
    vert = False
    for tour in range(1, 4):
        texte, ligne = C16.appeler_et_compter(f"diagnostic-{variante}", t["bloc"], prompt)
        try:
            obj = C16.valider(texte, t, notation, empreinte)
            C16.expander(t, obj, notation)
            vert = True
            refus_dernier = None
            entree = {"tour": tour, "vert": True, "response_brute": texte,
                      "obj_emis": obj}
            lignes_journal.append(entree)
            with open(JOURNAL, "a", encoding="utf-8") as f:
                f.write(json.dumps({"horodatage": horodatage(), "tache": t["bloc"],
                                    "variante": variante, "tour": tour, "vert": True,
                                    "modele": ligne.get("modele", ""),
                                    "prompt_tokens": ligne["prompt_tokens"],
                                    "completion_tokens": ligne["completion_tokens"],
                                    "response_brute": texte,
                                    "obj_emis": obj}, ensure_ascii=False) + "\n")
            break
        except C16.Refus as r:
            refus_dernier = r
            with open(JOURNAL, "a", encoding="utf-8") as f:
                f.write(json.dumps({"horodatage": horodatage(), "tache": t["bloc"],
                                    "variante": variante, "tour": tour, "vert": False,
                                    "modele": ligne.get("modele", ""),
                                    "prompt_tokens": ligne["prompt_tokens"],
                                    "completion_tokens": ligne["completion_tokens"],
                                    "response_brute": texte,
                                    "refus_nom": r.nom, "refus_detail": r.detail},
                                   ensure_ascii=False) + "\n")
            lignes_journal.append({"tour": tour, "vert": False, "response_brute": texte,
                                   "refus_nom": r.nom, "refus_detail": r.detail})
            prompt = C16.tour_reparation(prompt, r)
        time.sleep(5)
    return {"bloc": t["bloc"], "variante": variante, "vert": vert,
            "refus_final": refus_dernier.nom if refus_dernier else None,
            "refus_detail_final": refus_dernier.detail if refus_dernier else None,
            "tours": lignes_journal}


def main():
    taches = json.loads((ICI / "atelier-opt05-pe6iv71fj" / "taches-edition.json")
                        .read_text(encoding="utf-8"))
    rapport = []
    with open(LISIBLE, "w", encoding="utf-8") as out:
        out.write("LE DIAGNOSTIC DES ROUGES W31 — le bras GLM au bac, la grille "
                  "d'antan inchangée, la réponse brute ET le refus détaillé à "
                  "chaque tour (le plan gelé § 4)\n")
        out.write("=" * 100 + "\n\n")
        for bloc, variante in PILOTE:
            t = next(x for x in taches if x["bloc"] == bloc)
            out.write(f"### {bloc} · {variante} · attendu : "
                      f"{t['nouvelle']!r}\n")
            res = une_tache_lecture(t, variante)
            rapport.append(res)
            for tr in res["tours"]:
                if tr["vert"]:
                    out.write(f"  TOUR {tr['tour']} : VERT — la réponse :\n"
                              f"    {tr['response_brute'][:400]!r}\n")
                else:
                    out.write(f"  TOUR {tr['tour']} : ROUGE {tr['refus_nom']} — "
                              f"{tr['refus_detail'][:300]}\n"
                              f"    la réponse brute :\n"
                              f"    {tr['response_brute'][:600]!r}\n")
            out.write(f"  VERDICT DU TOUR : {'VERT' if res['vert'] else 'ROUGE'}"
                      f" ({res['refus_final']})\n\n")
            time.sleep(15)                     # le dosage d'antan (le 429 du bord)
        out.write("\nLES CANDIDATES DU PLAN (§ 3) — la lecture aux pièces :\n")
        for r in rapport:
            out.write(f"  {r['bloc']} [{r['variante']}] : "
                      f"{'VERT' if r['vert'] else r['refus_final']}"
                      f" — {r['refus_detail_final'] or ''}\n")
    print((ICI / "diagnostic-rouges-lisible.txt").read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
