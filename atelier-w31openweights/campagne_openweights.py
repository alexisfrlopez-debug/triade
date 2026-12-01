#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""campagne_openweights.py — LE DRIVER DE LA CAMPAGNE OPEN-WEIGHTS (W31, le
prompt 4 : les bras Colab au geste du maître — le kit W30FAMILLE reconduit +
LE TIRAGE STRATIFIÉ (le contraste H7 garanti par construction) + LE CANARY DE
DRIFT (trois tâches témoins rejouées en début et fin, l'écart consigné comme
donnée du bord) + LES EMPREINTES au manifeste (checkpoint/tokenizer/config)).

LA STRUCTURE DE LA CAMPAGNE PAR FAMILLE (l'ordre des runs, gelé ici) :
  (0) LE MANIFESTE D'ABORD : les empreintes du GGUF + tokenizer.json +
      config.json consignées AVANT le premier appel (la pièce) ;
  (1) LE CANARY DE DÉBUT : les trois témoins (un par famille — loupe-01-ouvrir
      [contrat] · loupe-05-sha256 [crypto] · loupe-07-cumul [notation]) ;
  (2) LA GRILLE CANONIQUE : standard × 18 (l'ordre canonique, jamais re-tiré) ;
  (3) LA GRILLE CANONIQUE : comprimé × 18 ;
  (4) LA JAMBE H7 : standard × 18 À L'ORDRE STRATIFIÉ (le contraste d'ordre
      garanti par construction — l'effet d'ordre MESURÉ, jamais supposé) ;
  (5) LE CANARY DE FIN : les trois témoins re-joués — L'ÉCART consigné (le
      drift du bord : une donnée, jamais un échec de la méthode) ;
  (6) LE RAPPORT : le journal au /test du Drive, le bac recompose (le taux,
      les médianes, les tours, l'IC bootstrap, le Fisher contre le bras GLM
      17/18 · 743,4 · IC [568,4 ; 1 002,7] — la pièce w30famille).

Usage (au Colab, le serveur déjà lancé — voir LISEZMOI-KIT-OPENWEIGHTS.md) :
  CROSSFAM_ENDPOINT=http://localhost:8000/v1 python3 campagne_openweights.py \
      --famille qwen7b
"""
import argparse
import datetime as dt
import json
import pathlib
import statistics
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
R = ICI.parents[0]
sys.path.insert(0, str(R / "atelier-w30famille"))

from grille_crossfamille import une_tache, TACHES   # la mécanique importée
import campagne_opt16 as C16

TEMOINS_CANARY = ["loupe-01-ouvrir", "loupe-05-sha256", "loupe-07-cumul"]
ORDRE_STRATIFIE = json.loads((ICI / "ordre-stratifie.json").read_text(
    encoding="utf-8"))["ordre"]


def horodatage() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def manifeste_empreintes(famille: str, chemin_gguf: str):
    """LES EMPREINTES AVANT LE PREMIER APPEL — checkpoint/tokenizer/config
    (l'exigence de l'évaluation : le checkpoint EXPOSÉ pour les open-weights)."""
    import hashlib
    empreintes = {"famille": famille, "horodatage": horodatage(),
                  "gguf": {"chemin": chemin_gguf}}
    for piece in [chemin_gguf]:
        p = pathlib.Path(piece)
        if p.exists():
            empreintes["gguf"]["sha256"] = hashlib.sha256(
                p.read_bytes()).hexdigest()
            empreintes["gguf"]["octets"] = p.stat().st_size
    for nom in ("tokenizer.json", "config.json"):
        p = pathlib.Path(nom)
        if p.exists():
            empreintes[nom] = {"sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    (ICI / f"manifeste-{famille}.json").write_text(
        json.dumps(empreintes, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(f"[manifeste] {famille} : {empreintes.get('gguf', {}).get('sha256', 'ABSENT')}")
    return empreintes


def canary(variante="standard"):
    """LES TROIS TÉMOINS — un par famille, l'écart de drift consigné."""
    resultats = []
    for bloc in TEMOINS_CANARY:
        t = next(x for x in TACHES if x["bloc"] == bloc)
        r = une_tache(t, variante)
        resultats.append(r)
        print(f"  [canary] {bloc}: {'VERT' if r['vert'] else 'ROUGE'} "
              f"({r['prompt_tokens']}+{r['completion_tokens']})", flush=True)
    return resultats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--famille", required=True, help="qwen7b · qwen14b · tierce")
    ap.add_argument("--gguf", default="", help="le chemin du GGUF monté")
    ap.add_argument("--jambe-h7", action="store_true", default=True)
    args = ap.parse_args()

    manifeste_empreintes(args.famille, args.gguf or "ABSENT")

    campagne = {"famille": args.famille, "horodatage_debut": horodatage(),
                "canary_debut": canary(), "variantes": {}}

    for variante in ("standard", "comprime"):
        resultats = []
        for t in TACHES:
            time.sleep(5)
            r = une_tache(t, variante)
            resultats.append(r)
            print(f"  [{variante}] {r['bloc']}: {'VERT' if r['vert'] else 'ROUGE'}",
                  flush=True)
        campagne["variantes"][variante] = resultats

    # LA JAMBE H7 — le contraste d'ordre garanti par construction
    campagne["jambe_h7_stratifie"] = []
    for bloc in ORDRE_STRATIFIE:
        t = next(x for x in TACHES if x["bloc"] == bloc)
        time.sleep(5)
        r = une_tache(t, "standard")
        campagne["jambe_h7_stratifie"].append(r)
        print(f"  [h7-stratifié] {r['bloc']}: {'VERT' if r['vert'] else 'ROUGE'}",
              flush=True)

    campagne["canary_fin"] = canary()
    campagne["horodatage_fin"] = horodatage()

    # LE DRIFT CONSIGNÉ (l'écart début/fin — la donnée du bord)
    drift = []
    for a, b in zip(campagne["canary_debut"], campagne["canary_fin"]):
        drift.append({"bloc": a["bloc"],
                      "cout_debut": a["prompt_tokens"] + a["completion_tokens"],
                      "cout_fin": b["prompt_tokens"] + b["completion_tokens"],
                      "vert_debut": a["vert"], "vert_fin": b["vert"]})
    campagne["drift_canary"] = drift

    # L'AGRÉGAT
    for variante in ("standard", "comprime"):
        res = campagne["variantes"][variante]
        verts = sum(1 for r in res if r["vert"])
        campagne[f"agregat_{variante}"] = {
            "verts": verts, "n": len(res),
            "mediane_completion": statistics.median(
                [r["completion_tokens"] for r in res]) if res else 0,
            "mediane_prompt": statistics.median(
                [r["prompt_tokens"] for r in res]) if res else 0,
            "amorti_par_verte": round(sum(r["prompt_tokens"] + r["completion_tokens"]
                                          for r in res) / max(verts, 1), 1)}
    h7 = campagne["jambe_h7_stratifie"]
    campagne["agregat_h7"] = {"verts": sum(1 for r in h7 if r["vert"]), "n": len(h7)}

    (ICI / f"resultats-{args.famille}.json").write_text(
        json.dumps(campagne, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[écrit] resultats-{args.famille}.json — rapporter au /test du Drive")
    return 0


if __name__ == "__main__":
    sys.exit(main())
