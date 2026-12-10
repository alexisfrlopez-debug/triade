#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""minting_kitdev_v141.py — LE MINTING DU KIT DÉVELOPPEUR v1.4.1 AU CONCEPT
24457514, par la voie des patrons (brouillon → bucket → métadonnées →
PUBLISH), la même voie que les mintings d'antan, exécutée au bac de record
depuis la commande du maître. Le jeton lu au fichier, JAMAIS affiché ni
consigné. Chaque étape recoupée avant la suivante ; le md5 du bord ==
le md5 local AVANT le PUBLISH."""
import hashlib
import json
import pathlib
import sys
import urllib.request

ICI = pathlib.Path("/home/z/my-project/work/triade-repo/atelier-w32temoin")
ZIP = ICI / "TRIADE_kit_developpement_v1.4.1.zip"
RECORD_V140 = 24701233
NOTE = ("the v1.4.1 carries the constant-time battery with the uneliminable "
        "dudect witness (volatile accumulation + consumed value + sink "
        "published to the stream — the three tenons of the W31 re-battery; "
        "the witness is caught at |t|>5 on all three machines: bac VM, "
        "x86-64 runner, arm64 runner) — the single divergent piece from "
        "v1.4.0, every other piece carried byte-byte")

jeton = pathlib.Path(
    "/home/z/my-project/upload/zenodo.txt").read_text().strip()


def api(chemin, donnees=None, methode="GET", binaire=None, ctype="application/json"):
    url = f"https://zenodo.org/api{chemin}"
    sep = "&" if "?" in chemin else "?"
    url = f"{url}{sep}access_token={jeton}"
    data = None
    headers = {}
    if donnees is not None:
        data = json.dumps(donnees).encode()
        headers["Content-Type"] = "application/json"
    if binaire is not None:
        data = binaire
        headers["Content-Type"] = ctype
    req = urllib.request.Request(url, data=data, method=methode,
                                 headers=headers)
    with urllib.request.urlopen(req) as rep:
        corps = rep.read()
        return json.loads(corps) if corps else {}


def main():
    md5_local = hashlib.md5(ZIP.read_bytes()).hexdigest()
    print(f"[1] la pièce locale : {ZIP.name} · {ZIP.stat().st_size} o · "
          f"md5 {md5_local}")

    # (0) un brouillon du concept déjà né (la reprise idempotente) ?
    drafts = api("/deposit/depositions?size=20&status=draft")
    draft_id = None
    for d in (drafts if isinstance(drafts, list) else drafts.get("hits", [])):
        if d.get("conceptrecid") == "24457514":
            draft_id = d["id"]
            print(f"[0] le brouillon du concept déjà né repris : {draft_id}")
            break
    if draft_id is not None:
        nv = api(f"/deposit/depositions/{draft_id}")

    # (1) le brouillon de nouvelle version né du record v1.4.0
    if draft_id is None:
        nv = api(f"/deposit/depositions/{RECORD_V140}/actions/newversion",
                 methode="POST")
        draft_id = nv["id"]
        print(f"[2] le brouillon né du record v1.4.0 : dépôt {draft_id} "
              f"(concept {nv['conceptdoi']})")

    # (2) le brouillon porte l'ancien fichier : le retirer, charger le neuf
    ancien = nv.get("files", [])
    for f in ancien:
        api(f"/deposit/depositions/{draft_id}/files/{f['id']}",
            methode="DELETE")
        print(f"[3] l'ancien fichier retiré : {f['filename']}")
    bucket = nv["links"]["bucket"]
    with urllib.request.urlopen(urllib.request.Request(
            f"{bucket}/{ZIP.name}?access_token={jeton}",
            data=ZIP.read_bytes(), method="PUT",
            headers={"Content-Type": "application/zip"})) as rep:
        json.loads(rep.read())
    print(f"[4] le neuf chargé au bucket : {ZIP.name}")

    # (3) les métadonnées : la version v1.4.1 + la note, le reste CONDUIT
    meta = dict(nv["metadata"])
    meta["version"] = "v1.4.1"
    meta["notes"] = NOTE
    meta["title"] = meta["title"].replace("v1.4.0", "v1.4.1")
    maj = api(f"/deposit/depositions/{draft_id}",
              donnees={"metadata": meta}, methode="PUT")
    print(f"[5] les métadonnées portées : version {maj['metadata']['version']}")

    # (4) le recoup AVANT le publish : le md5 du bord == le md5 local
    fichiers = api(f"/deposit/depositions/{draft_id}/files")
    bon = False
    for f in fichiers:
        if f["filename"] == ZIP.name:
            bord = f["checksum"].replace("md5:", "")
            bon = bord == md5_local
            print(f"[6] le recoup du bord : {f['filename']} · md5 {bord} "
                  f"{'== local VERT' if bon else '!= local ROUGE'}")
    if not bon:
        sys.exit("ROUGE : le md5 du bord diverge — le PUBLISH REFUSÉ")

    # (5) PUBLISH
    pub = api(f"/deposit/depositions/{draft_id}/actions/publish",
              methode="POST")
    print(f"[7] PUBLIÉ : le record {pub['id']} · DOI {pub['doi']} · "
          f"concept {pub['conceptdoi']} — la version {pub['metadata']['version']}")
    pathlib.Path("/tmp/minting_v141.json").write_text(
        json.dumps({"record": pub["id"], "doi": pub["doi"],
                    "conceptdoi": pub["conceptdoi"],
                    "version": pub["metadata"]["version"]}, indent=1))


if __name__ == "__main__":
    main()
