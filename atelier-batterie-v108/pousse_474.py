#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LA POUSSE DE L'ENTRÉE 474 (l'API Git Data : blobs → arbre → commit →
réf). UN commit portant : worklog.md, REPRISE_PROJET.md (les registres) +
l'atelier-batterie-v108 (le correctif du notebook v1081, le patch du média, la
consigne, la pousse, le miroir, le message) + LE NOTEBOOK v1081 CORRIGÉ +
LA MESURE DU RUN (mesure-batterie-v108 : les rapports du poste et de la
comparaison TELLE QUELS, le registre, le journal de campagne, le zip de
preuves, le notebook exécuté par la main du maître — le record). Le message
vit à scripts/message-474.txt — AUCUN chiffre inventé : la mesure rend ses
chiffres, le message les porte."""
import base64
import json
import pathlib
import time
import urllib.error
import urllib.request

TOKEN = pathlib.Path("/home/z/my-project/upload/token_git.txt").read_text().strip()
OWNER, REPO = "alexisfrlopez-debug", "triade"
API = f"https://api.github.com/repos/{OWNER}/{REPO}"

MESURE = "/home/z/my-project/download/triade-batterie-v108"
FICHIERS = [
    ("worklog.md", "/home/z/my-project/coffre/worklog.md"),
    ("REPRISE_PROJET.md", "/home/z/my-project/coffre/REPRISE_PROJET.md"),
    ("atelier-batterie-v108/corrige_notebook_v1081.py",
     "/home/z/my-project/scripts/corrige_notebook_v1081.py"),
    ("atelier-batterie-v108/patch_notebook_v1081.py",
     "/home/z/my-project/scripts/patch_notebook_v1081.py"),
    ("atelier-batterie-v108/consigne_474.py",
     "/home/z/my-project/scripts/consigne_474.py"),
    ("atelier-batterie-v108/pousse_474.py",
     "/home/z/my-project/scripts/pousse_474.py"),
    ("atelier-batterie-v108/miroir_474.py",
     "/home/z/my-project/scripts/miroir_474.py"),
    ("atelier-batterie-v108/message-474.txt",
     "/home/z/my-project/scripts/message-474.txt"),
    ("atelier-batterie-v108/Campagne-Colab-v1081-BATTERIE-POST-MANUEL.ipynb",
     "/home/z/my-project/download/Campagne-Colab-v1081-BATTERIE-POST-MANUEL.ipynb"),
    # LA MESURE DU RUN — les pièces nées du run, poussées cette fois (l'Entrée
    # 473 les attendait : « les pièces naîtront du run, le push suivant les
    # portera » — le voici)
    ("mesure-batterie-v108/rapport-poste-v108.txt",
     f"{MESURE}/rapport-poste-v108.txt"),
    ("mesure-batterie-v108/rapport-comparaison-v108.txt",
     f"{MESURE}/rapport-comparaison-v108.txt"),
    ("mesure-batterie-v108/registre-campagne.json",
     f"{MESURE}/registre-campagne.json"),
    ("mesure-batterie-v108/journal-campagne.jsonl",
     f"{MESURE}/journal-campagne.jsonl"),
    ("mesure-batterie-v108/preuves-campagne-20261130T102737Z.zip",
     f"{MESURE}/preuves-campagne-20261130T102737Z.zip"),
    ("mesure-batterie-v108/Campagne-Colab-v108-EXECUTE-PAR-LE-MAITRE.ipynb",
     f"{MESURE}/Campagne-Colab-v108-EXECUTE-PAR-LE-MAITRE.ipynb"),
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
    message = pathlib.Path("/home/z/my-project/scripts/message-474.txt").read_text(encoding="utf-8")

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
