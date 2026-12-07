#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA CRÉATION DU DOSSIER DE REPRISE AU COFFRE — l'Entrée 560, PAR LE RELAIS OAUTH.

La première tentative (creer_reprise_560.py) buta : le compte de service ne
peut plus créer de gros fichiers (HttpError 403 « Service Accounts do not
have storage quota » — la limite nommée au livrer_oauth.py même) ET les
dossiers qu'il crée lui appartiennent — le maître ne pourrait pas les
GLISSER à la racine de son MyDrive (on ne déplace pas ce qu'on ne possède
pas). ICI : TOUT passe par le relais OAuth (le jeton du maître,
alexis.fr.lopez@gmail.com, le propriétaire du coffre) — le maître demeure
propriétaire de chaque pièce : le dossier, le point, le journal, le LISEZMOI.

Le recoup final se lit par le compte de service (la lecture ne connaît pas
de quota) : l'empreinte du point retéléchargé DOIT être celle de la pièce du
maître (8517bcb8…).
"""
import hashlib
import json
import sys
import urllib.parse

sys.path.insert(0, "/home/z/my-project/scripts")
import gdrive
import livrer_oauth

svc = gdrive.service()
COFFRE = gdrive.ROOT_ID                                    # « Triade » — par nom
POINT = "/home/z/my-project/work/_etat_maitre_livrables.pt"
ATTENDU = "8517bcb8fedf175cb63b35e64d23ed109d54bdea284eb46489617442398262c5"
API = "https://www.googleapis.com/drive/v3"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def oauth_mkdir(parent_id, nom):
    """crée (ou retrouve) un dossier AU NOM DU MAÎTRE par le relais OAuth."""
    tok = livrer_oauth.access_token()
    existants = [f for f in livrer_oauth.ls(parent_id, tok)
                 if f["name"] == nom]
    if existants:
        print(f"[mkdir] {nom} y vivait déjà : {existants[0]['id']}")
        return existants[0]["id"]
    corps = json.dumps({"name": nom,
                        "mimeType": "application/vnd.google-apps.folder",
                        "parents": [parent_id]}).encode()
    st, body, _ = livrer_oauth.http(
        f"{API}/files", data=corps, method="POST",
        headers={"Authorization": f"Bearer {tok}",
                 "Content-Type": "application/json"})
    assert st in (200, 201), f"mkdir {nom} échoué ({st}) : {body[:200]!r}"
    fid = json.loads(body)["id"]
    print(f"[mkdir] {nom} CRÉÉ au nom du maître : {fid}")
    return fid


# 0) LA PIÈCE DU MAÎTRE — l'empreinte attendue (défense en profondeur)
empreinte = sha(POINT)
assert empreinte == ATTENDU, f"la pièce du maître a changé sous la main : {empreinte}"
print(f"[pièce] etat.pt du maître : {empreinte[:16]}… — l'empreinte attendue")

# 1) LES REliquats du compte de service — ôtés (il en est le propriétaire :
#    le maître ne pourrait pas les déplacer ; l'état DOIT être au maître)
for f in gdrive.ls(COFFRE, svc):
    if f["name"] == "sorties-rl-v1" and f["mimeType"] == "application/vnd.google-apps.folder":
        enfants = gdrive.ls(f["id"], svc)
        noms = sorted(x["name"] for x in enfants)
        print(f"[nettoyage] le dossier SA « sorties-rl-v1 » ({f['id']}) porte : {noms} — ôté")
        assert noms == ["reprise-rl"] and gdrive.ls(
            [x for x in enfants if x["name"] == "reprise-rl"][0]["id"], svc) == [], \
            "le dossier SA porte autre chose que la structure vide — vérifier À LA MAIN"
        gdrive.delete(f["id"], svc)
        print("[nettoyage] le dossier du compte de service supprimé (vide, jamais porté)")

# 2) LES DOSSIERS — au nom du maître, par le relais OAuth
D_SORTIES = oauth_mkdir(COFFRE, "sorties-rl-v1")
D_REPRISE = oauth_mkdir(D_SORTIES, "reprise-rl")

# 3) LE POINT PORTÉ — etat.pt au reprise-rl, par le relais (le maître propriétaire)
livrer_oauth.upload(D_REPRISE, POINT, "etat.pt")

# 4) LE JOURNAL LU DU POINT — journal-rl.json, AU FORMAT DU NOTEBOOK MÊME
import torch
ch = torch.load(POINT, map_location="cpu", weights_only=False)
journal = ch["journal"]
chemin_journal = "/home/z/my-project/work/_journal-rl-560.json"
with open(chemin_journal, "w", encoding="utf-8") as fh:
    json.dump(journal, fh, ensure_ascii=False, indent=1)
livrer_oauth.upload(D_SORTIES, chemin_journal, "journal-rl.json")
print(f"[journal] les {len(journal)} pas vécus, lu du point même")

# 5) LE LISEZMOI DU GESTE UNIQUE
LISEZMOI = """LE LISEZMOI DU DOSSIER DE REPRISE — le run RL au notebook v6 (l'Entrée 560, le 07/12/2026)

CE DOSSIER : « sorties-rl-v1 » — LE DOSSIER DES SORTIES QUE CHERCHE LE NOTEBOOK v6
[Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v6.ipynb, 61 353 o, sha256 8b37de6d…,
au /livrables du coffre]. Au Colab le Drive monté, le notebook lit et écrit à :

    /content/drive/MyDrive/sorties-rl-v1

— LE DOSSIER DOIT DONC VIVRE À LA RACINE DU MYDRIVE (pas dans le coffre).

LE POINT : reprise-rl/etat.pt — la pièce du maître, téléversée au /livrables le
07/12 12:59 [121 393 979 o, sha256 8517bcb8fedf175cb63b35e64d23ed109d54bdea284eb46489617442398262c5],
LUE ET VÉRIFIÉE AU LABO : version 5 [le v6 RELIT les points 5 ET 6 — l'épreuve 4 de
l'Entrée 559 le prouve bit pour bit], pas_fait = 8 [LE RUN REPREND AU PAS 9/240],
l'horloge cumulée 6 518,7 s, le journal des 8 pas vécus [le pas 1 loupe-07-cumul …
le pas 8 loupe-17-sauver], le LoRA [224 tenseurs r16], l'optimiseur [224 états
AdamW], les QUATRE RNG [torch cpu + cuda + python + numpy] — LA REPRISE EXACTE.

LE GESTE UNIQUE AVANT DE LANCER LE v6 — porter ce dossier à la racine du MyDrive :

  à la main : ouvrir drive.google.com → naviguer jusqu'ici (le coffre « Triade »)
    → GLISSER le dossier « sorties-rl-v1 » sur « My Drive » (la racine, la barre
    de gauche) — c'est tout ;

  ou au Colab, UNE CELLULE avant le notebook :

    from google.colab import drive
    drive.mount("/content/drive")
    import pathlib, shutil
    M = pathlib.Path("/content/drive/MyDrive")
    CANDIDATS = (M / "z.ai" / "Triade" / "sorties-rl-v1",   # le coffre au z.ai
                 M / "Triade" / "sorties-rl-v1")             # le coffre au MyDrive même
    SRC = next((c for c in CANDIDATS
                if (c / "reprise-rl" / "etat.pt").exists()), None)
    assert SRC is not None, "sorties-rl-v1/reprise-rl/etat.pt introuvable au Drive"
    DST = M / "sorties-rl-v1"
    if SRC != DST:
        if DST.exists():
            shutil.rmtree(DST)          # le dossier éphémère d'antan, remplacé
        shutil.copytree(SRC, DST)
    print("le point en place :", DST / "reprise-rl" / "etat.pt")

PUIS lancer le notebook v6 : il MONTE le Drive d'office (la cellule 4), lit le
point, affiche « [RL/reprise] le point du pas 8/240 RECHARGÉ — le run REPRIS
(l'horloge cumulée 6 519 s) », court du pas 9 au pas 240 et sauvegarde désormais
À CHAQUE PAS [un recyclage du bac ne coûte plus qu'UN pas, ~10 min].

LES AUTRES PIÈCES DU DOSSIER :
  journal-rl.json — le journal LU DU POINT même [les 8 pas vécus], au format du
    notebook : il le réécrit à chaque pas ; lisible sans ouvrir etat.pt ;
  eval-avant.json — ABSENT : le notebook REJOUE l'éval avant sur le modèle de
    base [le MÊME juge, la MÊME grille, déterministe — ~30-45 min au T4] puis
    l'écrit ici. Rien ne se perd : l'état du run vit au point, pas à l'éval.
    SI l'eval-avant.json du run v5 vit encore quelque part [à /content ou au
    Drive], le POSER dans ce dossier : le notebook le RECHARGE au lieu de le
    rejouer (la cellule 6).

REPARTIR DE ZÉRO : effacer reprise-rl/etat.pt — le notebook part au pas 1.

L'ORIGINAL : la pièce du maître demeure AU /LIVRABLES du coffre, INTOUCHABLE
[le dossier de reprise en porte la copie vérifiée à l'empreinte].
"""
chemin_lisezmoi = "/home/z/my-project/work/_LISEZMOI-REPRISE-RL-560.txt"
open(chemin_lisezmoi, "w", encoding="utf-8").write(LISEZMOI)
livrer_oauth.upload(D_SORTIES, chemin_lisezmoi, "LISEZMOI-REPRISE-RL.txt")

# 6) LE RECOUP — le point RETÉLÉCHARGÉ du coffre : l'empreinte DOIT être la même
listing = {x["name"]: x for x in gdrive.ls(D_REPRISE, svc)}
assert "etat.pt" in listing, "le point n'est pas au reprise-rl !"
d, _ = gdrive.download(listing["etat.pt"]["id"], "/home/z/my-project/work/_recoup_etat_560.pt", svc)
recoup = sha(d)
assert recoup == ATTENDU, f"LE RECOUP ÉCHOUE : {recoup} != {ATTENDU}"
print(f"[recoup] le coffre porte le point : sha256 {recoup[:16]}… — IDENTIQUE à la pièce du maître")

# 7) LE TÉMOIN DE PROPRIÉTÉ — chaque pièce doit appartenir au maître (le geste du glisser)
tok = livrer_oauth.access_token()
for nom, fid in [("sorties-rl-v1", D_SORTIES), ("reprise-rl", D_REPRISE),
                 ("etat.pt", listing["etat.pt"]["id"])]:
    st, body, _ = livrer_oauth.http(
        f"{API}/files/{fid}?fields=name%2Cowners%28emailAddress%29",
        headers={"Authorization": f"Bearer {tok}"})
    proprietaire = json.loads(body)["owners"][0]["emailAddress"]
    print(f"[propriété] {nom} : {proprietaire}")
    assert proprietaire == "alexis.fr.lopez@gmail.com", f"{nom} n'appartient pas au maître !"

# 8) LA STRUCTURE FINALE, LUE DU COFFRE
print()
print("===== LA STRUCTURE AU COFFRE (Triade/sorties-rl-v1) =====")
for x in sorted(gdrive.ls(D_SORTIES, svc), key=lambda y: y["name"]):
    taille = f" ({x.get('size', '')} o)" if x.get("size") else "/"
    print(f"  sorties-rl-v1/{x['name']}{taille}")
for x in gdrive.ls(D_REPRISE, svc):
    print(f"  sorties-rl-v1/reprise-rl/{x['name']} ({x.get('size', '')} o)")

print()
print("la création du dossier de reprise à l'état 560 terminée — AU NOM DU MAÎTRE")
