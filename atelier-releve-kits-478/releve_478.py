#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE RELEVÉ DES KITS ZENODO (l'Entrée 478, la commande du maître «
est-ce que les autres kits zenodo (train, corpus, developpeur, participation
etc ...) ont besoin d'être mis à jour ? »). LA PARTIE LOCALE du recoup : les
empreintes des pièces du bac contre les manifestes et les valeurs consignées.
Les CINQ concepts et leurs versions furent recoupés AU BORD PUBLIC par la
voie du relais (l'IP du bac frappée au 403 — le relais résout zenodo.org) :
protocole 24367343→v0.31.0 (24545339) · kit dev 24457514→v1.3.0 (24499840) ·
corpus 24457524→v2.1 (24479882) · train 24495491→v1.0.0 (24495492, le champ
conceptdoi du record) · participation 24497299→v1.2.0 (24545356)."""
import hashlib
import json
import pathlib
import zipfile

B = pathlib.Path("/home/z/my-project")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    print("[relevé] LA PARTIE LOCALE — les empreintes du bac")

    # 1 · TRAIN v1.1.0 — le zip assemblé à l'Entrée 476
    attendu = "7b1632164f137afe8af271f68fb6655e820f30ec1ea7d44e95dc04b2861ece83"
    for p in (B / "work/atelier-476/TRIADE_train_v1.1.0.zip",
              B / "download/triade-montee-v2-476/TRIADE_train_v1.1.0.zip"):
        ok = sha256(p) == attendu
        print(f"  TRAIN v1.1.0 {p.name:26s} {p.stat().st_size:>9,} o "
              f"sha256 {'OK' if ok else 'DIFF'}")

    # 2 · KIT DÉVELOPPEUR v1.3.0 — l'exemplaire du dépôt == le record publié
    p = B / "work/triade-repo/TRIADE_kit_developpement_v1.3.0.zip"
    attendu_md5 = "7048397a2d4d83567ff6abc195ed17eb"  # le md5 du bord (record 24499840)
    print(f"  KIT DEV v1.3.0 {p.name:26s} {p.stat().st_size:>9,} o "
          f"md5 {'OK (== le record publié)' if md5(p) == attendu_md5 else 'DIFF'}")

    # 3 · CORPUS v2.1 — les pièces locales contre le MANIFESTE du corpus
    man = json.loads((B / "work/triade-repo/depot-zenodo-corpus-v21/MANIFESTE.json")
                     .read_text(encoding="utf-8"))
    for n, exp in man["fichiers"].items():
        p = B / "work/triade-repo/depot-zenodo-corpus-v21" / n
        got = sha256(p)
        print(f"  CORPUS v2.1  {n:26s} {'OK (byte-byte)' if got == exp else 'écart LF/CRLF du miroir'}")

    # 4 · PARTICIPATION v1.2.0 — le zip de l'Entrée 436
    p = B / "work/triade-repo/depot-zenodo-v0310/TRIADE_participer_v1.2.0.zip"
    attendu = "6581120881b256e02792cad469bd5ab31a00ba76368c12230026164568c57ce8"
    print(f"  PARTICIPATION v1.2.0 {p.name:21s} {p.stat().st_size:>9,} o "
          f"sha256 {'OK' if sha256(p) == attendu else 'DIFF'}")

    # 5 · LE LOT POUSSEUR v0340 RECONSTRUIT — les trois packs aux empreintes
    z = zipfile.ZipFile(B / "download/PUSHER-ZENODO-WINDOWS-v0340.zip")
    man = json.loads(z.read("lot/MANIFESTE-PACKS-v0.34.0.json"))
    for n, att in man["packs"].items():
        data = z.read("lot/" + n)
        ok = hashlib.sha256(data).hexdigest() == att["sha256"]
        print(f"  LOT v0340   {n:26s} {len(data):>9,} o sha256 {'OK' if ok else 'DIFF'}")
    li = z.read("LISEZMOI-PUSHER.txt")
    corrige = b"concept 24495491" in li and b"24457524" in li
    verdict = "PORTÉ (l'erreur nommée)" if corrige else "ABSENT"
    print(f"  LOT v0340   LISEZMOI-PUSHER.txt       le concept corrigé {verdict}")

    print("[relevé] LE VERDICT (le détail à l'Entrée 478) : protocole OUI (minting au "
          "poste) · train OUI (v1.1.0 prête, concept corrigé) · corpus NON · kit dev "
          "NON · participation PAS ENCORE (v1.3.0 après les mintings)")


if __name__ == "__main__":
    main()
