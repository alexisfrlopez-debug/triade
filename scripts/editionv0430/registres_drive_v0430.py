#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE PORTEUR DES REGISTRES AU COFFRE DRIVE — la voie du jeton relais (la
relecture AVANT l'écriture : le contenu du bord téléchargé frais, comparé à
l'état attendu 615 ; l'écart ferme le geste — jamais d'écrasement aveugle).

Chaque registre : le contenu local (l'état 616 = l'état 615 + le bloc du
jour) PATCHÉ en place au bord (uploadType=media) aux DEUX maisons (racine du
coffre + Reprise/). Le tableau-vivant et le journal S02 suivent la même voie.
"""
import json
import pathlib
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parent.parent
WS = pathlib.Path("/home/z/my-project/workspace-v0430")
JETONS = pathlib.Path("/tmp/jetons")


def _curl(args, timeout=600, binaire=False):
    r = subprocess.run(["curl", "-s", "--max-time", str(timeout)] + args,
                       capture_output=True)
    return r.stdout if binaire else r.stdout.decode("utf-8", "replace")


def access_token():
    relais = json.loads((JETONS / "oauth_token_relais.json").read_text())
    corps = (f"client_id={relais['client_id']}"
             f"&client_secret={relais['client_secret']}"
             f"&refresh_token={relais['refresh_token']}"
             "&grant_type=refresh_token")
    rep = _curl(["-X", "POST", relais["token_uri"],
                 "-H", "Content-Type: application/x-www-form-urlencoded",
                 "-d", corps], timeout=60)
    tok = json.loads(rep).get("access_token")
    if not tok:
        raise SystemExit("[registres] l'échange du jeton ÉCHOUA")
    return tok


def lire_bord(tok, file_id):
    return _curl([f"https://www.googleapis.com/drive/v3/files/{file_id}?alt=media",
                  "-H", f"Authorization: Bearer {tok}"], binaire=True).decode("utf-8", "replace")


def patcher(tok, file_id, chemin_local, mimetype="text/markdown"):
    """le PATCH média en place (le contenu local entier — la relecture
    préalable faite par l'appelant)."""
    r = _curl([
        "-X", "PATCH",
        f"https://www.googleapis.com/upload/drive/v3/files/{file_id}?uploadType=media",
        "-H", f"Authorization: Bearer {tok}",
        "-H", f"Content-Type: {mimetype}",
        "--data-binary", f"@{chemin_local}",
    ], timeout=600)
    try:
        d = json.loads(r)
        return "id" in d
    except json.JSONDecodeError:
        print(f"[registres] PATCH échu : {r[:150]}")
        return False


def porte(tok, nom, ids, chemin_local, marque_ancienne, marque_neuve, mimetype="text/markdown"):
    """porte UN registre aux DEUX maisons : la relecture du bord (la marque
    615 présente, la 616 absente), puis le PATCH du contenu local."""
    local = pathlib.Path(chemin_local).read_text(encoding="utf-8")
    assert marque_neuve in local, f"[registres] {nom} : la marque neuve manque au local"
    for maison, fid in ids:
        bord = lire_bord(tok, fid)
        if marque_neuve in bord:
            print(f"   [{maison}] {nom} — la 616 y vit déjà (idempotent, sauté)")
            continue
        if marque_ancienne not in bord:
            raise SystemExit(f"[registres] ROUGE {nom} [{maison}] : l'état 615 attendu introuvable "
                             "au bord — la relecture ferme le geste (jamais d'écrasement)")
        # la garde : le bord (moins sa tête d'état) doit vivre dans le local
        if bord.strip() and bord not in local and local not in bord:
            # les registres à prepend : le bord doit être le SUFFIXE du local
            corps_bord = bord[bord.find(marque_ancienne):] if marque_ancienne in bord else bord
            if corps_bord not in local:
                raise SystemExit(f"[registres] ROUGE {nom} [{maison}] : le bord diverge du local "
                                 "— la relecture ferme le geste")
        ok = patcher(tok, fid, chemin_local, mimetype)
        print(f"   [{maison}] {nom} — {'PATCH VERT' if ok else 'PATCH ROUGE'}")
        if not ok:
            raise SystemExit(f"[registres] {nom} [{maison}] : le PATCH échoua")


def main():
    tok = access_token()
    print("[registres] le jeton relais échangé (jamais affiché)")

    porte(tok, "OU-TROUVER",
          [("racine", "1S6_07Ic3rt4tK_gvMGr1AiqvUMrYSCUN"),
           ("Reprise", "14IQhq7V1qlDn4uEiryQwjGKDopmRawW4")],
          REPO / "OU-TROUVER-LES-LIVRABLES.md",
          "## La mise à jour du 19/12/2026 au jour (la suite)",
          "## La mise à jour du 19/12/2026 au soir — LA PRODUCTION COMPLÈTE DE L'ÉDITION v0.43.0")

    porte(tok, "worklog",
          [("racine", "11X2mZlejhRHdTc019dzy1xB0Z7ikDFi-"),
           ("Reprise", "1xzimZP6yGHNZZfMiv5ThNI7rqEkld4V9")],
          REPO / "worklog.md",
          "## Entrée 615",
          "## Entrée 616",
          "text/markdown")

    porte(tok, "REPRISE_PROJET",
          [("racine", "1vg8RGdoJscpu7zOJL93SzWh40G8mtlcg"),
           ("Reprise", "1unlmueFuYkWMN8o5adQkTW7Fe4oYgEqY")],
          REPO / "REPRISE_PROJET.md",
          "L'ÉTAT PRÉSENT AU 19/12/2026 AU JOUR, LA SUITE, LES DEUX PORTES SUIVANTES SERVIES",
          "L'ÉTAT PRÉSENT AU 19/12/2026 AU SOIR, LA PRODUCTION COMPLÈTE")

    porte(tok, "CHANTIERS",
          [("racine", "1pC5GI5C4-aLHYNf4pgln4GiU9hVNQdkm"),
           ("Reprise", "1ZsqDbkMm9YQ2i-DSL0iZOKoPGJlfOvP2")],
          REPO / "CHANTIERS-EN-COURS.md",
          "au 19/12/2026 au jour, la suite — LES DEUX PORTES SUIVANTES SERVIES",
          "au 19/12/2026 au soir — LA PRODUCTION COMPLÈTE DE L'ÉDITION v0.43.0")

    porte(tok, "WORKLOG-SYNTHESE",
          [("racine", "1b8qOr3OoGjNgwxx7Kc2oijLVm8g9uQsi"),
           ("Reprise", "1pBrJTu7VHRB47PTBRgoNUXfpwqYY7ElN")],
          REPO / "WORKLOG-SYNTHESE.md",
          "**615 (19/12 au jour)**",
          "**616 (19/12 au soir)**")

    print("[registres] les cinq registres portés aux deux maisons")


if __name__ == "__main__":
    main()
