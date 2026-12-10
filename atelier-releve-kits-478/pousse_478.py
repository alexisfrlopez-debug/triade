#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LA POUSSE DE L'ENTRÉE 478 (l'API Git Data : blobs → arbre →
commit → réf). UN commit portant : worklog.md, REPRISE_PROJET.md (les registres
portés à l'Entrée 478) + LE CORRECTIF DE CONCEPT AVANT MINTING (le
LISEZMOI-MINTING-v11 et les métadonnées v1.1.0 du dossier du pack, le
LISEZMOI-MINTING-v0340 à la racine, le LISEZMOI-PUSHER du lot) + les scripts
de la session au dossier atelier-releve-kits-478. Le message vit à
scripts/message-478.txt — AUCUN chiffre inventé."""
import base64
import json
import pathlib
import time
import urllib.error
import urllib.request

TOKEN = pathlib.Path("/home/z/my-project/upload/token_git.txt").read_text().strip()
OWNER, REPO = "alexisfrlopez-debug", "triade"
API = f"https://api.github.com/repos/{OWNER}/{REPO}"

FICHIERS = [
    # les registres consignés
    ("worklog.md", "/home/z/my-project/coffre/worklog.md"),
    ("REPRISE_PROJET.md", "/home/z/my-project/coffre/REPRISE_PROJET.md"),
    # le correctif de concept — le dossier du pack v1.1.0
    ("atelier-depot-zenodo-train-v11/LISEZMOI-MINTING-v11.txt",
     "/home/z/my-project/work/atelier-476/LISEZMOI-MINTING-v11.txt"),
    ("atelier-depot-zenodo-train-v11/zenodo-metadata-train-v1.1.0.json",
     "/home/z/my-project/work/atelier-476/zenodo-metadata-train-v1.1.0.json"),
    # le correctif — les LISEZMOI du minting v0340 (la racine du dépôt)
    ("LISEZMOI-MINTING-v0340.txt",
     "/home/z/my-project/work/triade-repo/LISEZMOI-MINTING-v0340.txt"),
    # le correctif — le LISEZMOI-PUSHER du lot v0340
    ("atelier-pousseur-zenodo-v0340/LISEZMOI-PUSHER.txt",
     "/home/z/my-project/work/triade-repo/atelier-pousseur-zenodo-v0340/LISEZMOI-PUSHER.txt"),
    # les scripts de la session — le dossier du relevé
    ("atelier-releve-kits-478/releve_478.py",
     "/home/z/my-project/scripts/releve_478.py"),
    ("atelier-releve-kits-478/consigne_478.py",
     "/home/z/my-project/scripts/consigne_478.py"),
    ("atelier-releve-kits-478/pousse_478.py",
     "/home/z/my-project/scripts/pousse_478.py"),
    ("atelier-releve-kits-478/miroir_478.py",
     "/home/z/my-project/scripts/miroir_478.py"),
    ("atelier-releve-kits-478/message-478.txt",
     "/home/z/my-project/scripts/message-478.txt"),
]


def api(chemin, donnees=None, methode=None, essais=4):
    url = chemin if chemin.startswith("http") else API + chemin
    corps = json.dumps(donnees).encode() if donnees is not None else None
    req = urllib.request.Request(url, data=corps,
                                  method=methode or ("POST" if corps else "GET"))
    req.add_header("Authorization", f"token {TOKEN}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "triade-bac")
    for t in range(essais):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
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
    message = pathlib.Path("/home/z/my-project/scripts/message-478.txt").read_text(encoding="utf-8")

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
        print(f"[git] blob {nom.split('/')[-1]} : {blob['sha'][:10]} ({p.stat().st_size:,} o)")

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
