#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — L'ASSEMBLAGE DU PACK v1.1.0 (l'Entrée 476) : le manifeste sha256
gravé, le zip TRIADE_train_v1.1.0.zip bâti (les cinq scripts byte-byte les
épingles du notebook v109, les deux notebooks de run, le bilan des
entraînements, les pièces du v1.0.0 inchangées), les recoups rendus."""
import hashlib
import json
import pathlib
import zipfile

PACK = pathlib.Path("/home/z/my-project/work/atelier-476/pack-v110")
ZIP = pathlib.Path("/home/z/my-project/work/atelier-476/TRIADE_train_v1.1.0.zip")

# les épingles de consigne (le worklog — jamais re-inventées)
EPINGLES = {
    "scripts/triade_train.py": "9693580ad795b061bc873e816b93051e9e87cfedf707c308b665a64f6a933ea5",
    "scripts/triade_fusion_gguf.py": "349b0d9509b26b27faea00e85d22d71428771dbb81328458c5eb53d38ad4e42b",
    "scripts/triade_coffre.py": "f02b3d325eed822f2a616770ebdd25ee78f443b387b39e98ad3360a28587eca1",
    "scripts/lanceur.sh": "7658c9e6cee5e75816b274aaa6214fe3e73f575591f889ca4d7b1feac2ec1b72",
    "scripts/triade_rlvr.py": "ec934ba5eab945955289298bb29e842715e0a720b0345fb0506f9103ffe39c73",
}
# les pièces du v1.0.0 inchangées (le manifeste v1.0.0 — la loi de la chaîne)
PORTES_V100 = {
    "RECETTES-SFT-DPO-RLVR.md": "71c6d6d5e74628922fd5f04a56088293727aacfb2b88389f7f3bee6e5a20553b",
    "dpo-paires.jsonl": "15ac6408a7822d0935feaa93865aed0d3c4ee06c83cf2c5c7bb2135fdf3eba2a",
    "DATASET-CARD.json": "b4263997f74d1ff4bfa12970da7989faf15bbd8dfaefbeed9b55fa34dbea3025",
}


def sha256f(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for m in iter(lambda: f.read(1 << 20), b""):
            h.update(m)
    return h.hexdigest()


def main():
    entrees = []
    for chemin in sorted(PACK.rglob("*")):
        if chemin.is_file() and chemin.name != "MANIFESTE.json":
            rel = chemin.relative_to(PACK).as_posix()
            entrees.append((rel, chemin))

    # 1 · LES RECOUPS DES ÉPINGLES
    rouges = []
    for rel, chemin in entrees:
        sha = sha256f(chemin)
        if rel in EPINGLES and sha != EPINGLES[rel]:
            rouges.append(f"ÉPINGLE ROUGE : {rel}")
        if rel in PORTES_V100 and sha != PORTES_V100[rel]:
            rouges.append(f"PIÈCE v1.0.0 MUE : {rel}")
    if rouges:
        raise SystemExit("RECOUP ROUGE :\n" + "\n".join(rouges))
    print(f"[pack] les recoups VERTS : 5 épingles du notebook v109 + "
          f"{len(PORTES_V100)} pièces du v1.0.0 inchangées")

    # 2 · LE NOTEBOOK v109 — la taille et l'empreinte consignées
    nb109 = PACK / "notebooks/Entrainement-Colab-v109-RLVR-CIBLES-VIVANTE.ipynb"
    assert nb109.stat().st_size == 243712, "la taille du notebook v109 diverge"
    print(f"[pack] le notebook v109 : {nb109.stat().st_size:,} o (la taille consignée — Entrée 475)")

    # 3 · LE MANIFESTE
    fichiers = [{"name": rel, "sha256": sha256f(c), "bytes": c.stat().st_size}
                 for rel, c in entrees]
    manifeste = {
        "pack": "TRIADE-TRAIN-v1.1.0",
        "date": "2026-12-01",
        "corpus_concept_doi": "10.5281/zenodo.24457524",
        "corpus_version_doi": "10.5281/zenodo.24479882",
        "train_v100_version_doi": "10.5281/zenodo.24495492",
        "modeles_publies": [
            "https://huggingface.co/aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-v1",
            "https://huggingface.co/aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-RLVR-v2",
        ],
        "files": fichiers,
    }
    (PACK / "MANIFESTE.json").write_text(
        json.dumps(manifeste, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[pack] le MANIFESTE gravé : {len(fichiers)} pièces")

    # 4 · LE ZIP (déterministe : l'ordre trié, les dates neutres)
    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for chemin in sorted(PACK.rglob("*")):
            if chemin.is_file():
                info = zipfile.ZipInfo(chemin.relative_to(PACK).as_posix(),
                                       date_time=(2026, 12, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, chemin.read_bytes())
    sha_zip = sha256f(ZIP)
    print(f"[pack] TRIADE_train_v1.1.0.zip : {ZIP.stat().st_size:,} o · "
          f"sha256 {sha_zip}")

    # 5 · LE RECOUP DU ZIP (la lecture intégrale, l'épreuve des pièces)
    with zipfile.ZipFile(ZIP) as z:
        noms = z.namelist()
        for n in noms:
            data = z.read(n)
            fich = next(f for f in fichiers + [{"name": "MANIFESTE.json",
                         "sha256": sha256f(PACK / "MANIFESTE.json"),
                         "bytes": (PACK / "MANIFESTE.json").stat().st_size}]
                        if f["name"] == n)
            assert hashlib.sha256(data).hexdigest() == fich["sha256"], n
        print(f"[pack] le zip RECOUPÉ : {len(noms)} pièces, chaque sha256 vérifié à la lecture")


if __name__ == "__main__":
    main()
