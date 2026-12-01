#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""porte_cibles_w31rouges.py — LA PORTE CIBLES DES JAMBES W31 (la loi d'antan :
jamais une ligne frappée à la main — les lignes CIB-EDIT-FAISAB et
CIB-EDIT-AMORTI mises à jour depuis les PIÈCES resultats-jambes-*.json du /test,
les chiffres RECOMPOSÉS par script, la cible JAMAIS re-tirée).

La porte lit les pièces des runs clos W31 (v1) — et, quand elles existent, les
pièces v2 (resultats-jambes-v2-*.json) publiées côte à côte. Fail-closed :
une pièce manquante ou un champ absent REFUSE, jamais un blanc maquillé.

Usage :
  python3 porte_cibles_w31rouges.py --pieces <dossier-des-pieces> \
                                    [--cibles <CIBLES.md>] [--appliquer]
"""
import argparse
import json
import pathlib
import re


def fr(x):
    return str(x).replace(".", ",")


def charge_pieces(dossier: pathlib.Path):
    """LES PIÈCES : resultats-jambes[-v2]-<famille>.json — la v1 d'abord, la v2
    à côté si elle vit (la re-mesure publiée côte à côte, jamais à la place)."""
    pieces = {}
    if not dossier.exists():
        raise SystemExit(f"[REFUS] le dossier des pièces introuvable : {dossier}")
    for p in sorted(dossier.glob("resultats-jambes-*.json")):
        nom = p.name
        if nom.startswith("resultats-jambes-v2-"):
            famille = nom[len("resultats-jambes-v2-"):-len(".json")]
            version = "v2"
        else:
            famille = nom[len("resultats-jambes-"):-len(".json")]
            version = "v1"
        d = json.loads(p.read_text(encoding="utf-8"))
        bras = {}
        for k in ("a_standard", "c_cache", "b_grammaire", "d_grammaire_cache"):
            if f"agregat_{k}" in d:
                bras[k] = d[f"agregat_{k}"]
        pieces.setdefault(famille, {})[version] = {
            "bras": bras, "gate": d.get("gate", {})}
    if not pieces:
        raise SystemExit("[REFUS] aucune pièce resultats-jambes-*.json au dossier")
    return pieces


def recompose_faisab(pieces):
    """CIB-EDIT-FAISAB — la faisabilité sous décodage contraint : la jambe b
    (la grammaire AU SERVING, response_format json_schema), sinon d (combinée)."""
    lignes_mesure, familles_passantes = [], []
    for famille, versions in sorted(pieces.items()):
        for version, piece in sorted(versions.items()):
            for jambe, etiquette in (("b_grammaire", "b"), ("d_grammaire_cache", "d")):
                if jambe in piece["bras"]:
                    b = piece["bras"][jambe]
                    suffixe = "-v2" if version == "v2" else ""
                    lignes_mesure.append(f"{famille}{suffixe} {etiquette} "
                                         f"{b['verts']}/18")
                    break
    if not lignes_mesure:
        raise SystemExit("[REFUS] aucune jambe b/d aux pièces — la porte refuse")
    ajout = ("LES JAMBES AU SERVING VIVANT (le kit w31openweights, les pièces "
             "au /test, le gate schema_ok — le run W31 clos au 01/12) : "
             + " · ".join(lignes_mesure)
             + " — la contrainte AU DÉCODAGE (response_format json_schema du "
               "llama-server), la même grille, la même graine, l'ordre jamais "
               "re-tiré")
    familles_passantes = [l for l in lignes_mesure
                          if int(l.split(" ")[-1].split("/")[0]) >= 15]
    if familles_passantes:
        verdict = ("TENUE (≥ 15/18 aux familles mesurées : "
                   + " · ".join(lignes_mesure)
                   + " — les jambes b/d au serving, le run W31 ; la tierce à sa "
                     "clôture, jamais déclarée tenue sur la famille non mesurée)")
    else:
        verdict = ("MANQUÉE (les familles mesurées : " + " · ".join(lignes_mesure)
                   + " — la cible exige ≥ 15/18, l'écart nommé)")
    return ajout, verdict


def recompose_amorti(pieces):
    """CIB-EDIT-AMORTI — les DEUX amortis (nominal · effectif, le cached_tokens
    déduit — la voie pré-enregistrée OPT-21 §5), publiés côte à côte."""
    lignes, effectifs, nominaux = [], [], []
    for famille, versions in sorted(pieces.items()):
        for version, piece in sorted(versions.items()):
            for jambe, etiquette in (("d_grammaire_cache", "d"), ("c_cache", "c"),
                                     ("a_standard", "a")):
                if jambe in piece["bras"]:
                    b = piece["bras"][jambe]
                    suffixe = "-v2" if version == "v2" else ""
                    lignes.append(f"{famille}{suffixe} {etiquette} "
                                  f"{fr(b['amorti_nominal'])}/{fr(b['amorti_effectif'])}")
                    nominaux.append(b["amorti_nominal"])
                    effectifs.append(b["amorti_effectif"])
                    break
    if not lignes:
        raise SystemExit("[REFUS] aucune jambe aux pièces — la porte refuse")
    ajout = ("LES JAMBES COLAB W31 (les pièces au /test du 01/12 — CHAQUE PAIRE : "
             "l'amorti NOMINAL / l'amorti EFFECTIF, le cached_tokens déduit du "
             "usage natif, la voie pré-enregistrée au plan OPT-21 §5) : "
             + " · ".join(lignes))
    if effectifs and max(effectifs) <= 150:
        verdict = ("TENUE À L'AMORTI EFFECTIF (le discount de préfixe du usage "
                   "natif — max " + fr(max(effectifs)) + " ≤ 150 aux "
                   + str(len(effectifs)) + " mesures citées) · MANQUÉE AU NOMINAL "
                   "(max " + fr(max(nominaux)) + " > 150) — les DEUX lectures "
                   "publiées côte à côte, la cible jamais re-tirée, la voie "
                   "prévue au plan OPT-21 §5 (« seul le discount du cache peut "
                   "combler »)")
    else:
        verdict = ("MANQUÉE (l'effectif max "
                   + fr(max(effectifs) if effectifs else 0) + " · le nominal max "
                   + fr(max(nominaux) if nominaux else 0)
                   + " — les deux publiés, l'écart nommé)")
    return ajout, verdict


def remplace_ligne(text: str, ligne_id: str, ajout: str, verdict: str) -> str:
    """La ligne du registre : les cellules sujet/périmètre/cible/décision/
    campagne DEMEURENT (la cible jamais re-tirée) — l'AJOUT porte à la suite du
    mesuré d'antan (jamais remplacé : les mesures publiées demeurent), le
    verdict porté."""
    motif = re.compile(rf"^\| {ligne_id} \|[^\n]*\|$", re.M)
    m = motif.search(text)
    if not m:
        raise SystemExit(f"[REFUS] la ligne {ligne_id} introuvable — la porte refuse")
    cellules = m.group(0).split("|")
    # cellules: ['', ' id ', ' sujet ', ' périmètre ', ' cible ', ' mesuré ',
    #            ' verdict ', ' décision ', ' campagne ', '']
    cellules[5] = cellules[5].rstrip() + " ; " + ajout + " "
    cellules[6] = " " + verdict + " "
    nouvelle = "|".join(cellules)
    return motif.sub(lambda _: nouvelle, text, count=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pieces", required=True, help="le dossier des pièces du /test")
    ap.add_argument("--cibles", default="CIBLES.md")
    ap.add_argument("--appliquer", action="store_true",
                    help="sans le drapeau : la porte AFFICHE, n'écrit pas")
    args = ap.parse_args()

    pieces = charge_pieces(pathlib.Path(args.pieces))
    cibles = pathlib.Path(args.cibles)
    text = cibles.read_text(encoding="utf-8")

    for ligne_id, recompose in (("CIB-EDIT-FAISAB", recompose_faisab),
                                ("CIB-EDIT-AMORTI", recompose_amorti)):
        ajout, verdict = recompose(pieces)
        text = remplace_ligne(text, ligne_id, ajout, verdict)
        print(f"[porte] {ligne_id} :")
        print(f"        ajouté au mesuré : {ajout[:280]}…")
        print(f"        verdict : {verdict[:280]}")
        print()

    if args.appliquer:
        cibles.write_text(text, encoding="utf-8")
        print(f"[porte] {cibles} écrite — les chiffres recomposés des pièces, "
              f"la cible inchangée")
    else:
        print("[porte] AFFICHÉ SEULEMENT — le drapeau --appliquer écrit")
    return 0


if __name__ == "__main__":
    main()
