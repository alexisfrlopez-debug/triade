#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LA POUSSE DE L'ENTRÉE 475 (l'API Git Data : blobs → arbre →
commit → réf). UN commit portant : worklog.md, REPRISE_PROJET.md (les
registres) + l'atelier-entrainement-colab-v109 (la consigne, le miroir, la
pousse, le message, LE NOTEBOOK v109, le journal-rlvr, le lanceur.log, les
configs, le manifeste du coffre, la génalogie, le rapport RLVR) + LA MESURE
DU RUN (mesure-batterie-v109 : les rapports du poste et de la comparaison
TELLE QUELS, le registre de campagne, le journal de campagne, le zip de
preuves). Le message vit à scripts/message-475.txt — AUCUN chiffre inventé :
la mesure rend ses chiffres, le message les porte."""
import base64
import json
import pathlib
import time
import urllib.error
import urllib.request

TOKEN = pathlib.Path("/home/z/my-project/upload/token_git.txt").read_text().strip()
OWNER, REPO = "alexisfrlopez-debug", "triade"
API = f"https://api.github.com/repos/{OWNER}/{REPO}"

BASE = "/home/z/my-project/download/triade-rlvr-v109"
FICHIERS = [
    ("worklog.md", "/home/z/my-project/coffre/worklog.md"),
    ("REPRISE_PROJET.md", "/home/z/my-project/coffre/REPRISE_PROJET.md"),
    ("atelier-entrainement-colab-v109/consigne_475.py",
     "/home/z/my-project/scripts/consigne_475.py"),
    ("atelier-entrainement-colab-v109/miroir_475.py",
     "/home/z/my-project/scripts/miroir_475.py"),
    ("atelier-entrainement-colab-v109/pousse_475.py",
     "/home/z/my-project/scripts/pousse_475.py"),
    ("atelier-entrainement-colab-v109/message-475.txt",
     "/home/z/my-project/scripts/message-475.txt"),
    ("atelier-entrainement-colab-v109/Entrainement-Colab-v109-RLVR-CIBLES-VIVANTE.ipynb",
     f"{BASE}/atelier/Entrainement-Colab-v109-RLVR-CIBLES-VIVANTE.ipynb"),
    ("atelier-entrainement-colab-v109/journal-rlvr-v1.json",
     f"{BASE}/atelier/journal-rlvr-v1.json"),
    ("atelier-entrainement-colab-v109/lanceur.log",
     f"{BASE}/atelier/lanceur.log"),
    ("atelier-entrainement-colab-v109/config-entrainement-1656.json",
     f"{BASE}/atelier/config-entrainement-1656.json"),
    ("atelier-entrainement-colab-v109/config-entrainement-1723.json",
     f"{BASE}/atelier/config-entrainement-1723.json"),
    ("atelier-entrainement-colab-v109/coffre-manifeste-gguf-v1.json",
     f"{BASE}/atelier/coffre-manifeste-gguf-v1.json"),
    ("atelier-entrainement-colab-v109/genealogie-v1.json",
     f"{BASE}/atelier/genealogie-v1.json"),
    ("atelier-entrainement-colab-v109/rapport-rlvr-v1.txt",
     f"{BASE}/atelier/rapport-rlvr-v1.txt"),
    # LA MESURE DU RUN — les pièces nées du run, poussées (la consigne 475)
    ("mesure-batterie-v109/rapport-poste-v109.txt",
     f"{BASE}/mesure/rapport-poste-v109.txt"),
    ("mesure-batterie-v109/rapport-comparaison-v109.txt",
     f"{BASE}/mesure/rapport-comparaison-v109.txt"),
    ("mesure-batterie-v109/registre-campagne.json",
     f"{BASE}/mesure/registre-campagne.json"),
    ("mesure-batterie-v109/journal-campagne.jsonl",
     f"{BASE}/mesure/journal-campagne.jsonl"),
    ("mesure-batterie-v109/preuves-campagne-20261130T174505Z.zip",
     f"{BASE}/mesure/preuves-campagne-20261130T174505Z.zip"),
]


def api(chemin, donnees=None, methode=None, essais=4):
    url = chemin if chemin.startswith("http") else API + chemin
    corps = json.dumps(donnees).encode() if donnees is not None else None
    req = urllib.request.Request(url, data=corps, method=methode or ("POST" if corps else "GET"))
    req.add_header("Authorization", f"token {TOKEN}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "triade-bac")
    for t in range(essais):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.status, json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code in (403, 429, 500, 502, 503) and t < essais - 1:
                time.sleep(10 * (t + 1))
                continue
            corps_err = e.read().decode()[:500]
            raise SystemExit(f"API-ROUGE {e.code} sur {url} : {corps_err}")
        except Exception:
            if t < essais - 1:
                time.sleep(10)
                continue
            raise


def main():
    message = pathlib.Path("/home/z/my-project/scripts/message-475.txt").read_text(encoding="utf-8")

    st, ref = api("/git/ref/heads/main")
    parent_sha = ref["object"]["sha"]
    st, commit = api(f"/git/commits/{parent_sha}")
    base_tree = commit["tree"]["sha"]
    print(f"[git] main = {parent_sha[:10]} (l'arbre {base_tree[:10]})")

    entrees = []
    for nom, chemin in FICHIERS:
        p = pathlib.Path(chemin)
        if not p.exists():
            raise SystemExit(f"PIÈCE-ABSENTE : {chemin}")
        b64 = base64.b64encode(p.read_bytes()).decode()
        st, blob = api("/git/blobs", {"content": b64, "encoding": "base64"})
        entrees.append({"path": nom, "mode": "100644", "type": "blob", "sha": blob["sha"]})
        print(f"[git] blob {nom.split('/')[-1]} : {blob['sha'][:10]} "
              f"({p.stat().st_size:,} o)")

    st, arbre = api("/git/trees", {"base_tree": base_tree, "tree": entrees})
    print(f"[git] l'arbre neuf : {arbre['sha'][:10]}")

    st, nc = api("/git/commits", {
        "message": message, "tree": arbre["sha"], "parents": [parent_sha],
        "author": {"name": "Z User", "email": "z@container",
                   "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}})
    print(f"[git] le commit : {nc['sha'][:10]}")

    st, maj = api("/git/refs/heads/main", {"sha": nc["sha"], "force": False}, methode="PATCH")
    print(f"[git] main POUSSÉ → {maj['object']['sha'][:10]}")
    print(f"[git] {nc['html_url']}")


if __name__ == "__main__":
    main()
