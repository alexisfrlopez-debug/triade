#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""diviser_complet_miroir.py — L'AUTOMATE DE DIVISION DU COMPLET (v100)

Né à la commande du maître du 10/12/2026 : « divise l'archive du complet
en 2 puis choisis la suite prioritaire et automatise son traitement au
maximum » (S03). Règle d'or du projet honorée : le précédent vert précède
l'invention — la division v0.41.0 vécut ses gestes à la main (le 10/12),
l'automate les rejoue pour toute édition future dont le complet excéderait
le plafond GitHub des 100 Mo par fichier.

LE PIPELINE (7 étapes, chaque étape VERT/ROUGE, arrêt au premier ROUGE) :
  1. LIRE le manifeste de l'édition (octets/md5/sha256 attendus)
  2. TÉLÉCHARGER le complet du coffre Drive (compte de service, alt=media)
  3. VÉRIFIER taille + md5 + sha256 (aucune division sur empreinte fausse)
  4. DIVISER en 2 moitiés sous le plafond (coupe binaire pure, zéro octet
     ajouté/retiré) + empreintes des parties + épreuve de remontage
  5. GÉNÉRER le kit 1-clic (manifeste JSON + .sh + .bat + .py)
  6. POUSSER parties + kit au dépôt git (clone blobless — n'envoie que les
     nouveaux blobs ; le plafond des 100 Mo par fichier est respecté)
  7. UPLOADER parties + kit au coffre Drive /livrables (voie résumable)

Usage :
  python3 diviser_complet_miroir.py --edition v0.42.0 \\
      --manifeste depot-zenodo-v0420/MANIFESTE-PACKS-v0.42.0.json \\
      --drive-id <id_du_complet> \\
      --sa-key /chemin/physichong-xxxx.json \\
      --git-token /chemin/token_git.txt \\
      --repo alexisfrlopez-debug/triade --branche main

Pièges nommés (les leçons du 10/12) :
  - JAMAIS de split -b naïf : la coupe à taille fixe laisse un troisieme
    morceau d'un octet ; la division est head -c N / tail -c M avec
    N = (octets + 1) // 2, l'épreuve de remontage rend l'identité.
  - le zip ORIGINAL n'est jamais touché (il vit au coffre et à Zenodo).
  - les jetons ne quittent JAMAIS le bac ; la garde scan_secrets.py court
    à chaque commit du dépôt.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

PLAFOND_GITHUB = 100_000_000  # octets, le plafond dur par fichier


def log(etat, message):
    print("[%s] %s" % (etat, message))


def empreinte(chemin, algo):
    h = hashlib.new(algo)
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(bloc)
    return h.hexdigest()


def etape1_lire_manifeste(args):
    with open(args.manifeste, "r", encoding="utf-8") as f:
        manifeste = json.load(f)
    pack = manifeste["packs"]["TRIADE_complet_%s.zip" % args.edition]
    log("VERT", "manifeste lu : %s — %d o, md5 %s" %
        (args.edition, pack["bytes"], pack["md5"]))
    return pack


def etape2_telecharger(args, pack):
    os.makedirs(args.dossier_travail, exist_ok=True)
    cible = os.path.join(args.dossier_travail, "TRIADE_complet_%s.zip" % args.edition)
    if os.path.isfile(cible) and os.path.getsize(cible) == pack["bytes"]:
        log("INFO", "le complet vit déjà au bac — téléchargement évité")
        return cible
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    creds = service_account.Credentials.from_service_account_file(
        args.sa_key, scopes=["https://www.googleapis.com/auth/drive"])
    drive = build("drive", "v3", credentials=creds, cache_discovery=False)
    log("INFO", "téléchargement du coffre (id %s)…" % args.drive_id)
    req = drive.files().get_media(fileId=args.drive_id)
    with open(cible, "wb") as f:
        f.write(req.execute())
    log("VERT", "téléchargé : %d o" % os.path.getsize(cible))
    return cible


def etape3_verifier(cible, pack):
    taille = os.path.getsize(cible)
    if taille != pack["bytes"]:
        log("ROUGE", "taille %d != %d" % (taille, pack["bytes"]))
        sys.exit(1)
    md5 = empreinte(cible, "md5")
    if md5 != pack["md5"]:
        log("ROUGE", "md5 %s != %s — AUCUNE division sur pièce fausse" % (md5, pack["md5"]))
        sys.exit(1)
    sha = empreinte(cible, "sha256")
    if sha != pack["sha256"]:
        log("ROUGE", "sha256 %s != %s" % (sha, pack["sha256"]))
        sys.exit(1)
    log("VERT", "empreintes recoupées (md5 + sha256 + taille)")
    return md5, sha


def etape4_diviser(args, cible, pack):
    total = pack["bytes"]
    n = (total + 1) // 2  # la première moitié arrondie vers le haut
    m = total - n
    p1 = os.path.join(args.dossier_travail, "TRIADE_complet_%s.zip.part1" % args.edition)
    p2 = os.path.join(args.dossier_travail, "TRIADE_complet_%s.zip.part2" % args.edition)
    with open(cible, "rb") as src, open(p1, "wb") as d1:
        restant = n
        while restant:
            bloc = src.read(min(4 * 1024 * 1024, restant))
            d1.write(bloc)
            restant -= len(bloc)
    with open(cible, "rb") as src, open(p2, "wb") as d2:
        src.seek(n)
        shutil.copyfileobj(src, d2, 4 * 1024 * 1024)
    for chemin in (p1, p2):
        if os.path.getsize(chemin) >= args.limite_octets:
            log("ROUGE", "%s dépasse la limite — diviser en 3+" % chemin)
            sys.exit(1)
    # l'épreuve de remontage : la concaténation rend l'identité
    h = hashlib.md5()
    for chemin in (p1, p2):
        with open(chemin, "rb") as f:
            for bloc in iter(lambda: f.read(4 * 1024 * 1024), b""):
                h.update(bloc)
    if h.hexdigest() != pack["md5"]:
        log("ROUGE", "l'épreuve de remontage a échoué — LE CALCUL EST FAUX")
        sys.exit(1)
    parties = [
        {"fichier": os.path.basename(p1), "octets": n,
         "md5": empreinte(p1, "md5"), "sha256": empreinte(p1, "sha256")},
        {"fichier": os.path.basename(p2), "octets": m,
         "md5": empreinte(p2, "md5"), "sha256": empreinte(p2, "sha256")},
    ]
    log("VERT", "division : %d + %d o ; remontage == md5 source" % (n, m))
    return [p1, p2], parties


def etape5_generer_kit(args, parties, pack):
    dossier = os.path.join(args.dossier_travail, "division")
    os.makedirs(dossier, exist_ok=True)
    e = args.edition
    manifeste = {
        "edition": e,
        "division": {
            "cause": "le complet excede le plafond GitHub des 100 Mo par fichier",
            "source": {
                "fichier": "TRIADE_complet_%s.zip" % e,
                "octets": pack["bytes"], "md5": pack["md5"],
                "sha256": pack["sha256"], "drive_id": args.drive_id},
            "parties": parties,
            "remontage": {
                "unix": "cat TRIADE_complet_%s.zip.part1 TRIADE_complet_%s.zip.part2 > TRIADE_complet_%s.zip" % (e, e, e),
                "windows": "copy /b TRIADE_complet_%s.zip.part1+TRIADE_complet_%s.zip.part2 TRIADE_complet_%s.zip" % (e, e, e),
                "verification": "md5 = %s ; sha256 = %s" % (pack["md5"], pack["sha256"])},
        },
    }
    with open(os.path.join(dossier, "MANIFESTE-DIVISION-%s.json" % e), "w", encoding="utf-8") as f:
        json.dump(manifeste, f, ensure_ascii=False, indent=1)
        f.write("\n")
    # les trois remonteurs 1-clic
    sh = ("#!/bin/sh\nset -e\nMD5_ATTENDU=%(md5)s\n"
          "cat TRIADE_complet_%(e)s.zip.part1 TRIADE_complet_%(e)s.zip.part2 > TRIADE_complet_%(e)s.zip\n"
          "[ \"$(md5sum TRIADE_complet_%(e)s.zip | cut -d' ' -f1)\" = \"$MD5_ATTENDU\" ] && echo 'VERT : reconstruit octet pour octet' || exit 1\n"
          ) % {"e": e, "md5": pack["md5"]}
    bat = ("@echo off\n"
           "copy /b TRIADE_complet_%(e)s.zip.part1+TRIADE_complet_%(e)s.zip.part2 TRIADE_complet_%(e)s.zip >nul\n"
           "for /f \"delims=\" %%i in ('certutil -hashfile TRIADE_complet_%(e)s.zip MD5 ^| findstr /v /i \"hash certificat\"') do set H=%%i\n"
           "if \"%%H%%\"==\"%(md5)s\" (echo VERT : reconstruit octet pour octet) else (echo ROUGE : empreinte fausse)\n"
           ) % {"e": e, "md5": pack["md5"]}
    py = ("#!/usr/bin/env python3\n"
          "import hashlib, os, sys\n"
          "MD5, SHA, OCT = \"%(md5)s\", \"%(sha)s\", %(octets)d\n"
          "P = [(\"TRIADE_complet_%(e)s.zip.part1\", %(n1)d, \"%(m1)s\"), (\"TRIADE_complet_%(e)s.zip.part2\", %(n2)d, \"%(m2)s\")]\n"
          "def emp(c, a):\n"
          "    h = hashlib.new(a)\n"
          "    with open(c, \"rb\") as f:\n"
          "        for b in iter(lambda: f.read(4194304), b\"\"):\n"
          "            h.update(b)\n"
          "    return h.hexdigest()\n"
          "ok = all(os.path.getsize(n) == t and emp(n, \"md5\") == m for n, t, m in P)\n"
          "if not ok:\n"
          "    sys.exit(1)\n"
          "with open(\"TRIADE_complet_%(e)s.zip\", \"wb\") as o:\n"
          "    for nom, _, _ in P:\n"
          "        with open(nom, \"rb\") as f:\n"
          "            o.write(f.read())\n"
          "sys.exit(0 if emp(\"TRIADE_complet_%(e)s.zip\", \"md5\") == MD5 else 1)\n"
          ) % {"e": e, "md5": pack["md5"], "sha": pack["sha256"], "octets": pack["bytes"],
               "n1": parties[0]["octets"], "m1": parties[0]["md5"],
               "n2": parties[1]["octets"], "m2": parties[1]["md5"]}
    with open(os.path.join(dossier, "REASSEMBLER-1CLIC.sh"), "w") as f:
        f.write(sh)
    with open(os.path.join(dossier, "REASSEMBLER-1CLIC.bat"), "w") as f:
        f.write(bat)
    with open(os.path.join(dossier, "reconstruire_complet.py"), "w") as f:
        f.write(py)
    log("VERT", "kit 1-clic généré (manifeste + sh + bat + py)")
    return dossier


def etape6_push_git(args, chemins_parties, dossier_kit):
    token = open(args.git_token).read().strip()
    clone = os.path.join(args.dossier_travail, "miroir")
    if os.path.isdir(clone):
        shutil.rmtree(clone)
    url = "https://x-access-token:%s@github.com/%s.git" % (token, args.repo)
    log("INFO", "clone blobless (aucun blob du passant téléchargé)…")
    subprocess.run(["git", "clone", "--filter=blob:none", "--no-checkout",
                    url, clone], check=True)
    subprocess.run(["git", "-C", clone, "reset", "--mixed",
                   "origin/" + args.branche], check=True)
    # la convention du dépôt : depot-zenodo-v0420 porte l'édition v0.42.0
    suffixe = args.edition.replace("v0.", "").replace(".", "")
    depdir = os.path.join(clone, "depot-zenodo-v0%s" % suffixe)
    os.makedirs(depdir, exist_ok=True)
    for chemin in chemins_parties:
        shutil.copy2(chemin, depdir)
    kit_dest = os.path.join(depdir, "division")
    if os.path.isdir(kit_dest):
        shutil.rmtree(kit_dest)
    shutil.copytree(dossier_kit, kit_dest)
    env = dict(os.environ,
               GIT_AUTHOR_NAME="S03-automate", GIT_AUTHOR_EMAIL="s03@triade.local",
               GIT_COMMITTER_NAME="S03-automate", GIT_COMMITTER_EMAIL="s03@triade.local")
    subprocess.run(["git", "-C", clone, "add", "."], check=True, env=env)
    subprocess.run(["git", "-C", clone, "commit", "-m",
                    "division du complet %s en 2 parties - l'ecart du plafond GitHub referme" % args.edition],
                   check=True, env=env)
    log("INFO", "push (seuls les nouveaux blobs partent)…")
    subprocess.run(["git", "-C", clone, "push", "origin",
                    "HEAD:" + args.branche], check=True, env=env)
    log("VERT", "poussé au dépôt git (branche %s)" % args.branche)


def etape7_uploader_coffre(args, chemins_parties, dossier_kit):
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    creds = service_account.Credentials.from_service_account_file(
        args.sa_key, scopes=["https://www.googleapis.com/auth/drive"])
    drive = build("drive", "v3", credentials=creds, cache_discovery=False)
    res = drive.files().list(
        q="name = 'livrables' and mimeType = 'application/vnd.google-apps.folder' and trashed = false",
        fields="files(id,name)").execute()
    dossiers = res.get("files", [])
    if not dossiers:
        log("ROUGE", "le dossier /livrables introuvable au coffre")
        sys.exit(2)
    parent = dossiers[0]["id"]
    chemins = chemins_parties + [os.path.join(dossier_kit, n)
                                 for n in sorted(os.listdir(dossier_kit))]
    for chemin in chemins:
        media = MediaFileUpload(chemin, resumable=True, chunksize=8 * 1024 * 1024)
        meta = {"name": os.path.basename(chemin), "parents": [parent]}
        req = drive.files().create(body=meta, media_body=media, fields="id")
        reponse = None
        while reponse is None:
            statut, reponse = req.next_chunk()
            if statut:
                log("INFO", "upload %s : %d%%" % (os.path.basename(chemin), int(statut.progress() * 100)))
        log("VERT", "au coffre /livrables : %s" % os.path.basename(chemin))


def main():
    p = argparse.ArgumentParser(description="division du complet - l'automate v100")
    p.add_argument("--edition", required=True, help="ex. v0.42.0")
    p.add_argument("--manifeste", required=True)
    p.add_argument("--drive-id", required=True)
    p.add_argument("--sa-key", required=True)
    p.add_argument("--git-token", required=True)
    p.add_argument("--repo", default="alexisfrlopez-debug/triade")
    p.add_argument("--branche", default="main")
    p.add_argument("--limite-octets", type=int, default=PLAFOND_GITHUB - 1000)
    p.add_argument("--dossier-travail", default="/tmp/division-%d" % int(time.time()))
    args = p.parse_args()
    pack = etape1_lire_manifeste(args)
    cible = etape2_telecharger(args, pack)
    etape3_verifier(cible, pack)
    chemins, parties = etape4_diviser(args, cible, pack)
    kit = etape5_generer_kit(args, parties, pack)
    etape6_push_git(args, chemins, kit)
    etape7_uploader_coffre(args, chemins, kit)
    log("VERT", "PIPELINE ENTIER VERT - l'ecart du miroir referme pour %s" % args.edition)


if __name__ == "__main__":
    main()
