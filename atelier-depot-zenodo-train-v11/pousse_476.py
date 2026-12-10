#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LA POUSSE DE L'ENTRÉE 476 (l'API Git Data : blobs → arbre →
commit → réf). UN commit portant : worklog.md, REPRISE_PROJET.md (les registres
consignés à l'Entrée 476) + l'atelier-depot-zenodo-train-v11 (LE ZIP
TRIADE_train_v1.1.0.zip recoupé, les métadonnées Zenodo, le LISEZMOI du
minting, la carte et le manifeste de la montée HuggingFace v2, les scripts de
la session, le message). Le message vit à scripts/message-476.txt — AUCUN
chiffre inventé : la mesure rend ses chiffres, le message les porte."""
import base64
import json
import pathlib
import time
import urllib.error
import urllib.request

TOKEN = pathlib.Path("/home/z/my-project/upload/token_git.txt").read_text().strip()
OWNER, REPO = "alexisfrlopez-debug", "triade"
API = f"https://api.github.com/repos/{OWNER}/{REPO}"

ATELIER = "/home/z/my-project/work/atelier-476"
FICHIERS = [
    ("worklog.md", "/home/z/my-project/coffre/worklog.md"),
    ("REPRISE_PROJET.md", "/home/z/my-project/coffre/REPRISE_PROJET.md"),
    # l'atelier du dépôt — le pack v1.1.0 préparé
    ("atelier-depot-zenodo-train-v11/TRIADE_train_v1.1.0.zip",
     f"{ATELIER}/TRIADE_train_v1.1.0.zip"),
    ("atelier-depot-zenodo-train-v11/zenodo-metadata-train-v1.1.0.json",
     f"{ATELIER}/zenodo-metadata-train-v1.1.0.json"),
    ("atelier-depot-zenodo-train-v11/LISEZMOI-MINTING-v11.txt",
     f"{ATELIER}/LISEZMOI-MINTING-v11.txt"),
    ("atelier-depot-zenodo-train-v11/BILAN-ENTRAINEMENTS.md",
     f"{ATELIER}/BILAN-ENTRAINEMENTS.md"),
    # la montée HuggingFace v2 — la carte et le manifeste publiés
    ("atelier-depot-zenodo-train-v11/carte-modele-v2.md",
     f"{ATELIER}/carte-modele-v2.md"),
    ("atelier-depot-zenodo-train-v11/manifeste-piece-lora-v2.json",
     f"{ATELIER}/manifeste-piece-lora-v2.json"),
    # les scripts de la session
    ("atelier-depot-zenodo-train-v11/recon_476.py",
     "/home/z/my-project/scripts/recon_476.py"),
    ("atelier-depot-zenodo-train-v11/sonde_ecriture_476.py",
     "/home/z/my-project/scripts/sonde_ecriture_476.py"),
    ("atelier-depot-zenodo-train-v11/montee_hf_v2.py",
     "/home/z/my-project/scripts/montee_hf_v2.py"),
    ("atelier-depot-zenodo-train-v11/assembler_pack_v110.py",
     "/home/z/my-project/scripts/assembler_pack_v110.py"),
    ("atelier-depot-zenodo-train-v11/consigne_476.py",
     "/home/z/my-project/scripts/consigne_476.py"),
    ("atelier-depot-zenodo-train-v11/miroir_476.py",
     "/home/z/my-project/scripts/miroir_476.py"),
    ("atelier-depot-zenodo-train-v11/pousse_476.py",
     "/home/z/my-project/scripts/pousse_476.py"),
    ("atelier-depot-zenodo-train-v11/message-476.txt",
     "/home/z/my-project/scripts/message-476.txt"),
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
    message = pathlib.Path("/home/z/my-project/scripts/message-476.txt").read_text(encoding="utf-8")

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
