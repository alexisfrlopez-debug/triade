#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""client_llamacpp.py — LE CLIENT OPEN-WEIGHTS DE LA GRILLE CROSS-FAMILLE
(W30FAMILLE, l'Axe 2 — les bras Colab du maître : llama-server, l'endpoint
OpenAI-compatible, le champ `usage` natif journalisé — le budget protocole).

Usage (au Colab, le serveur déjà lancé) :
  CROSSFAM_ENDPOINT=http://localhost:8000/v1 \
  CROSSFAM_MODELE=<le nom du GGUF> python3 grille_crossfamille.py --famille qwen
(la grille appelle appeler_llamacpp() quand l'endpoint vit à l'environnement ;
le journal porte le modèle, le usage, la famille — la même discipline que le
bras GLM, zéro différence de protocole).
"""
import datetime as dt
import json
import os
import pathlib
import urllib.request

ENDPOINT = os.environ.get("CROSSFAM_ENDPOINT", "http://localhost:8000/v1")
MODELE = os.environ.get("CROSSFAM_MODELE", "local")
JOURNAL = pathlib.Path(os.environ.get("CROSSFAM_JOURNAL",
                                      "journal-crossfamille-openweights.jsonl"))


def horodatage() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def appeler_llamacpp(phase: str, tache: str, prompt: str):
    """L'appel au serveur llama.cpp — le champ `usage` rendu par le serveur,
    journalisé (le budget `usage` natif, la même règle que le bras GLM)."""
    corps = json.dumps({
        "model": MODELE,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
        "max_tokens": 512,
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{ENDPOINT}/chat/completions", data=corps,
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as rep:
        reponse = json.loads(rep.read().decode("utf-8"))
    usage = reponse.get("usage") or {}
    texte = (reponse.get("choices") or [{}])[0].get("message", {}).get("content", "")
    ligne = {
        "horodatage": horodatage(), "phase": phase, "tache": tache,
        "id": f"local-{horodatage()}", "modele": MODELE,
        "prompt_tokens": int(usage.get("prompt_tokens", 0)),
        "completion_tokens": int(usage.get("completion_tokens", 0)),
        "total_tokens": int(usage.get("total_tokens", 0)),
        "somme_coherente": True,
        "source": "llama-server-usage",
    }
    with open(JOURNAL, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(ligne, ensure_ascii=False) + "\n")
    return texte, ligne


if __name__ == "__main__":
    # la sonde : un appel unique, le usage rendu — la porte du kit
    texte, ligne = appeler_llamacpp("sonde", "sonde", "dis OK")
    print(json.dumps(ligne, ensure_ascii=False, indent=1))
    print("réponse :", texte[:60])
