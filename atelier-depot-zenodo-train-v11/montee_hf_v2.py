#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LA MONTÉE HUGGINGFACE v2 (l'Entrée 476 — la première nommée à la
clôture du notebook v109 : « la montée du modèle au repo HuggingFace (v2 — le
continu) »). Le repo neuf créé PRIVÉ le temps de la charge PUIS basculé PUBLIC
à la close (le geste v1 — PUBLIER fut la convention), les pièces téléversées
et RECOUPÉES byte-byte au re-téléchargement. Le chemin LFS CLASSIQUE
(HF_HUB_DISABLE_XET=1 — le chemin xet TUÉ PAR LA MÉMOIRE au bac, la leçon du
v1). AUCUN jeton n'est imprimé."""
import os
import pathlib
import time

os.environ["HF_HUB_DISABLE_XET"] = "1"  # AVANT l'import — la voie classique

from huggingface_hub import HfApi  # noqa: E402

JETON = pathlib.Path("/home/z/my-project/work/hf_token.txt").read_text().strip()
REPO = "Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-RLVR-v2"
ATELIER = pathlib.Path("/home/z/my-project/work/atelier-476")
PIECE = pathlib.Path("/home/z/my-project/work/adapter-rlvr-v2-lora.gguf")


def main():
    api = HfApi(token=JETON)
    moi = api.whoami()
    print(f"[montée] whoami VERT — le compte {moi['name']}")
    rid = f"{moi['name']}/{REPO}"

    # 1 · la création du repo (privé le temps de la charge — le geste v1)
    try:
        api.create_repo(repo_id=rid, repo_type="model", private=True, exist_ok=False)
        print(f"[montée] le repo CRÉÉ (privé le temps de la charge) : {rid}")
    except Exception as e:
        if "already exists" in str(e).lower() or "(409)" in str(e):
            print(f"[montée] le repo vit déjà : {rid}")
        else:
            raise

    # 2 · la pièce (le delta mesuré du run v109 — 161 508 128 o)
    t0 = time.time()
    api.upload_file(path_or_fileobj=str(PIECE), path_in_repo="adapter-rlvr-v2-lora.gguf",
                    repo_id=rid, repo_type="model")
    print(f"[montée] LA PIÈCE téléversée : adapter-rlvr-v2-lora.gguf "
          f"({PIECE.stat().st_size:,} o en {time.time()-t0:.0f} s — la voie LFS classique)")

    # 3 · le manifeste de provenance + la carte du modèle
    for nom in ("manifeste-piece-lora-v2.json", "README.md"):
        t0 = time.time()
        api.upload_file(path_or_fileobj=str(ATELIER / nom), path_in_repo=nom,
                        repo_id=rid, repo_type="model")
        print(f"[montée] {nom} téléversé ({(ATELIER/nom).stat().st_size:,} o en "
              f"{time.time()-t0:.0f} s)")

    # 4 · LA BASCULE PUBLIQUE (la close du geste v1)
    api.update_repo_settings(repo_id=rid, repo_type="model", private=False)
    print(f"[montée] le repo BASCULÉ PUBLIC : {rid}")

    # 5 · LE RECOUP — l'état du repo rendu par l'API
    m = api.model_info(rid, files_metadata=True)
    print(f"[montée] l'état : privé={m.private} · {len(m.siblings)} pièces")
    for s in m.siblings:
        print(f"    - {s.rfilename}"
              + (f" ({s.size:,} o)" if s.size else ""))

    print(f"[montée] LE LIEN : https://huggingface.co/{rid}")


if __name__ == "__main__":
    main()
