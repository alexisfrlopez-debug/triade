#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""jambes_opt21.py — LES JAMBES OPT-21 AU SERVING (le plan gelé PLAN-OPT21.md §5,
la pièce du kit W31 : la mesure que le bac NE PEUT PAS porter — SERVING-ABSENT +
CACHED-TOKENS-ABSENT au bord z-ai — vécue au llama-server du Colab). LES QUATRE
BRAS à la même session, le même serving, la même graine d'édition :

  (a) STANDARD — le prompt canonique (C16.prompt_tache), la boucle ≤ 3 tours ;
  (b) GRAMMAIRE AU SERVING — le MÊME prompt + response_format json_schema (le
      schéma fermé D264 : op/dst/offset/src) : la contrainte AU DÉCODAGE, la
      voie CIB-EDIT-FAISAB ;
  (c) CACHE DE PRÉFIXE PAR BLOC — le MÊME prompt re-servi aux tours de
      réparation (le préfixe du bloc déjà servi) : le champ cached_tokens du
      usage lu (le discount de préfixe), LE COÛT MARGINAL À CACHE-HIT mesuré
      séparé du nominal — la voie CIB-EDIT-AMORTI ≤ 150 ;
  (d) GRAMMAIRE ET CACHE — la contrainte ET le discount, la jambe combinée.

LE GATE D'ABORD (fail-closed, les écarts NOMMÉS jamais maquillés) :
  · la sonde SCHEMA — une requête à response_format json_schema : refusée →
    JAMBE-B SCHEMA-ABSENT (les bras b/d nommés dégénérés, la campagne a/c court) ;
  · la sonde CACHED — une re-lecture du usage sur un MÊME prompt re-servi :
    cached_tokens absent → JAMBE-C CACHED-TOKENS-ABSENT (le coût marginal
    inmesurable, la jambe c publiée au nominal, l'écart nommé).
LA MESURE (§6) : le budget usage JOURNALISÉ par appel (prompt/completion/
cached), le taux aux 18, l'amorti/verte NOMINAL et EFFECTIF (le cache déduit),
l'IC bootstrap 95 % (graine 20261201), le Fisher exact (a) vs (c) et (b) vs (d).

Usage (au Colab, le serveur lancé au --cache-reuse — voir le LISEZMOI) :
  CROSSFAM_ENDPOINT=http://localhost:8000/v1 python3 jambes_opt21.py \
      --famille <famille> --gguf <chemin-du-gguf>
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import statistics
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
R = ICI.parents[0]
sys.path.insert(0, str(R / "atelier-w30famille"))
sys.path.insert(0, str(R / "atelier-w28opt16"))

from grille_crossfamille import TACHES          # la grille canonique, importée
import campagne_opt16 as C16                    # le harnais d'antan, importé

ENDPOINT = os.environ.get("CROSSFAM_ENDPOINT", "http://localhost:8000/v1")
MODELE = os.environ.get("CROSSFAM_MODELE", "local")
JOURNAL = pathlib.Path(os.environ.get("JAMBES_JOURNAL",
                                     "journal-jambes-%s.jsonl" % MODELE))
GRAINE_BOOT = 20261201

# LE SCHÉMA FERMÉ D264 (la contrainte au décodage, la forme du plan §5)
SCHEMA_D264 = {
    "type": "object",
    "properties": {
        "op": {"type": "string", "enum": ["substituer"]},
        "dst": {"type": "string"},
        "offset": {"type": "integer"},
        "src": {"type": "string"},
    },
    "required": ["op", "dst", "offset", "src"],
    "additionalProperties": False,
}


def horodatage() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def appeler_jambe(bras: str, tache: str, prompt: str, contrainte: bool):
    """L'appel au serving — le champ usage JOURNALISÉ (prompt/completion/
    cached_tokens, les deux graphies du bord lues)."""
    import urllib.request
    corps = {"model": MODELE,
             "messages": [{"role": "user", "content": prompt}],
             "temperature": 0, "max_tokens": 512}
    if contrainte:
        corps["response_format"] = {"type": "json_schema",
                                    "json_schema": {"name": "d264",
                                                    "schema": SCHEMA_D264}}
    req = urllib.request.Request(f"{ENDPOINT}/chat/completions",
                                 data=json.dumps(corps).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as rep:
        reponse = json.loads(rep.read().decode("utf-8"))
    usage = reponse.get("usage") or {}
    details = usage.get("prompt_tokens_details") or {}
    cached = int(details.get("cached_tokens", usage.get("cached_tokens", 0)) or 0)
    texte = ((reponse.get("choices") or [{}])[0].get("message", {})
             .get("content", ""))
    ligne = {"horodatage": horodatage(), "bras": bras, "tache": tache,
             "modele": MODELE,
             "prompt_tokens": int(usage.get("prompt_tokens", 0)),
             "completion_tokens": int(usage.get("completion_tokens", 0)),
             "cached_tokens": cached,
             "somme_coherente": (int(usage.get("prompt_tokens", 0))
                                 + int(usage.get("completion_tokens", 0))
                                 == int(usage.get("total_tokens", 0)))}
    with open(JOURNAL, "a", encoding="utf-8") as f:
        f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
    return texte, ligne


def sonde_schema() -> bool:
    """LA SONDE SCHEMA — la contrainte acceptée au décodage ?"""
    try:
        appeler_jambe("sonde", "sonde-schema", "Réponds STRICTEMENT ce JSON : "
                      '{"op":"substituer","dst":"x","offset":0,"src":"y"}',
                      contrainte=True)
        return True
    except Exception as e:
        print(f"[gate] la sonde SCHEMA a manqué ({e.__class__.__name__}) : "
              "JAMBE-B SCHEMA-ABSENT — les bras b/d nommés dégénérés, "
              "la campagne a/c court néanmoins (l'écart publié comme écart).")
        return False


def sonde_cached() -> bool:
    """LA SONDE CACHED — un MÊME prompt re-servi rend-il cached_tokens ?"""
    prompt = "Réponds STRICTEMENT par ce mot : VERT"
    _, l1 = appeler_jambe("sonde", "sonde-cached-1", prompt, contrainte=False)
    _, l2 = appeler_jambe("sonde", "sonde-cached-2", prompt, contrainte=False)
    if l2["cached_tokens"] > 0 or l1["cached_tokens"] > 0:
        print(f"[gate] la sonde CACHED : VERT — cached_tokens "
              f"{l1['cached_tokens']}→{l2['cached_tokens']} (le discount vit)")
        return True
    print("[gate] la sonde CACHED : cached_tokens 0→0 — JAMBE-C "
          "CACHED-TOKENS-ABSENT au présent serving : le coût marginal à "
          "cache-hit est INMESURABLE, la jambe c publiée au NOMINAL, l'écart "
          "nommé (jamais maquillé).")
    return False


def un_bras(bras: str, contrainte: bool) -> list:
    """UN BRAS : les 18 tâches, la boucle ≤ 3 tours (la grille canonique),
    le préfixe du bloc re-servi aux tours (le cache par bloc, §5)."""
    resultats = []
    for t in TACHES:
        time.sleep(3)
        notation = (C16.NOTATIONS / f"{t['bloc']}.asm").read_text(encoding="utf-8")
        empreinte = C16.sha256f(C16.NOTATIONS / f"{t['bloc']}.asm")
        prompt = C16.prompt_tache(t, notation, empreinte)
        essaie = {"completion_tokens": 0, "prompt_tokens": 0,
                  "cached_tokens": 0, "tours": 0}
        refus_dernier = "—"
        for tour in range(1, 4):
            texte, ligne = appeler_jambe(bras, t["bloc"], prompt, contrainte)
            essaie["completion_tokens"] += ligne["completion_tokens"]
            essaie["prompt_tokens"] += ligne["prompt_tokens"]
            essaie["cached_tokens"] += ligne["cached_tokens"]
            essaie["tours"] = tour
            try:
                obj = C16.valider(texte, t, notation, empreinte)
                C16.expander(t, obj, notation)
                resultats.append({"bloc": t["bloc"], "bras": bras, "vert": True,
                                  **essaie})
                print(f"  [{bras}] {t['bloc']}: VERT "
                      f"({ligne['prompt_tokens']}p/{ligne['cached_tokens']}c"
                      f"+{ligne['completion_tokens']})", flush=True)
                break
            except C16.Refus as r:
                refus_dernier = r.nom
                # LE PRÉFIXE DU BLOC RE-SERVI : la réparation garde le préfixe
                # intact (le cache par bloc, §5) — l'append seul le rallonge.
                prompt = C16.tour_reparation(prompt, r)
        else:
            resultats.append({"bloc": t["bloc"], "bras": bras, "vert": False,
                              **essaie, "refus_final": refus_dernier})
            print(f"  [{bras}] {t['bloc']}: ROUGE ({refus_dernier})", flush=True)
    return resultats


def fisher_exact(a, b, c, d):
    import math
    n, k, p1 = a + b + c + d, a + b, a + c

    def prob(x):
        return math.comb(p1, x) * math.comb(n - p1, k - x) / math.comb(n, k)
    tot = sum(prob(x) for x in range(max(0, k - (n - p1)), min(k, p1) + 1))
    return sum(prob(x) for x in range(max(0, k - (n - p1)), min(k, p1) + 1)
               if prob(x) <= prob(a) * (1 + 1e-9)) / tot


def ic_bootstrap(resultats, champ="total", tirages=10000):
    import random
    rng = random.Random(GRAINE_BOOT)
    vals = [r["prompt_tokens"] + r["completion_tokens"]
            - (r.get("cached_tokens", 0) if champ == "effectif" else 0)
            for r in resultats]
    verts = [r["vert"] for r in resultats]
    stats_ = []
    for _ in range(tirages):
        idx = [rng.randrange(len(vals)) for _ in range(len(vals))]
        v = sum(1 for i in idx if verts[i])
        if v == 0:
            continue
        stats_.append(sum(vals[i] for i in idx) / v)
    if not stats_:
        # L'AMENDEMENT IC-ROUGE (02/12/2026, l'Entrée 493 — le run tierce v1
        # le nomma sur pièces : un bras 0/18 est une MESURE légitime, jamais
        # un crash. L'IC bootstrap n'a pas d'échantillon (aucun tirage ne
        # contient de verte) : la pièce rend [null, null] et la campagne
        # achève son agrégat — ses résultats montent comme toute mesure,
        # l'échec d'une famille est une donnée (la frontière du kit).
        return [None, None]
    stats_.sort()
    return [round(stats_[int(0.025 * len(stats_))], 1),
            round(stats_[int(0.975 * len(stats_))], 1)]


def agrege(bras, resultats):
    verts = sum(1 for r in resultats if r["vert"])
    nominal = sum(r["prompt_tokens"] + r["completion_tokens"] for r in resultats)
    effectif = sum(r["prompt_tokens"] + r["completion_tokens"]
                   - r.get("cached_tokens", 0) for r in resultats)
    return {"bras": bras, "verts": verts, "n": len(resultats),
            "amorti_nominal": round(nominal / max(verts, 1), 1),
            "amorti_effectif": round(effectif / max(verts, 1), 1),
            "mediane_completion": statistics.median(
                [r["completion_tokens"] for r in resultats]) if resultats else 0,
            "mediane_prompt": statistics.median(
                [r["prompt_tokens"] for r in resultats]) if resultats else 0,
            "cached_total": sum(r.get("cached_tokens", 0) for r in resultats)}


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--famille", required=True)
    ap.add_argument("--gguf", default="")
    args = ap.parse_args()
    global JOURNAL
    JOURNAL = pathlib.Path(os.environ.get("JAMBES_JOURNAL",
                                          f"journal-jambes-{args.famille}.jsonl"))
    print(f"[jambes] LE GATE DU SERVING ({ENDPOINT}) — les deux sondes d'abord")
    schema_ok = sonde_schema()
    cached_ok = sonde_cached()
    gate = {"schema_ok": schema_ok, "cached_ok": cached_ok,
            "jambe_b": "VIVANTE" if schema_ok else "SCHEMA-ABSENT",
            "jambe_c": "VIVANTE" if cached_ok else "CACHED-TOKENS-ABSENT",
            "horodatage": horodatage()}
    (ICI / f"gate-jambes-{args.famille}.json").write_text(
        json.dumps(gate, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"[jambes] le gate : b={gate['jambe_b']} · c={gate['jambe_c']}")

    campagne = {"famille": args.famille, "gguf": args.gguf,
                 "endpoint": ENDPOINT, "gate": gate,
                 "horodatage_debut": horodatage(), "bras": {}}
    # (a) STANDARD — mesuré FRAIS à la même session (la voie reine du Fisher)
    campagne["bras"]["a_standard"] = un_bras("a-standard", contrainte=False)
    # (c) CACHE DE PRÉFIXE PAR BLOC — le même serving (le --cache-reuse du bord)
    campagne["bras"]["c_cache"] = un_bras("c-cache", contrainte=False)
    # (b) GRAMMAIRE AU SERVING — si la sonde l'a permis
    if schema_ok:
        campagne["bras"]["b_grammaire"] = un_bras("b-grammaire", contrainte=True)
    # (d) GRAMMAIRE ET CACHE — la jambe combinée
    if schema_ok:
        campagne["bras"]["d_grammaire_cache"] = un_bras("d-grammaire-cache",
                                                       contrainte=True)
    campagne["horodatage_fin"] = horodatage()

    # LES AGRÉGATS + LES FISHER (a) vs (c) et (b) vs (d)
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

    (ICI / f"resultats-jambes-{args.famille}.json").write_text(
        json.dumps(campagne, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for k, v in campagne.items():
        if k.startswith("agregat_"):
            print(f"[jambes] {k[8:]}: {v['verts']}/18 · nominal {v['amorti_nominal']}"
                  f" · effectif {v['amorti_effectif']}")
    print(f"[jambes] Fisher a vs c : {campagne.get('fisher_a_vs_c')}"
          f" · b vs d : {campagne.get('fisher_b_vs_d', '—')}")
    print(f"[écrit] resultats-jambes-{args.famille}.json — rapporter au /test du Drive")
    return 0


if __name__ == "__main__":
    sys.exit(main())
