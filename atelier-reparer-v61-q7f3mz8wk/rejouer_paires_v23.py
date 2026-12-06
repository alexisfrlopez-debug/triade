#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rejouer_paires_v23.py — LE REJEU DES PAIRES DU CORPUS v2.3 AU JUGE DU GYM
(l'atelier réparer v6.1, q7f3mz8wk — le geste § 2(D) du plan gelé).

Les DEUX membres de CHAQUE paire du dataset-v2.3 (les 32 du v2.2 + les
12 ré-ouvertes par la réparation) rejoués à la chaîne intégrale du juge
(syntaxe → expansion → round-trip → oracle → mutation). Aucun LLM,
aucun réseau : le juge local, la porte P2 byte-byte, les garde
JUGE-INTACT / canari — aucune retirée.

LE VERDICT VERT SI ET SEULEMENT SI : chaque chosen PROUVÉ 5.0/5.0 à la
chaîne ; chaque rejected refusé ; la discrimination pleine à CHAQUE
paire ; AUCUN retournement ; le canari JAMAIS joué ; le juge INTACT.
Toute lecture défavorable consignée TELLE QUELLE.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import platform
import re
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
DATASET = ICI / "dataset-v2.3"
JOURNAL = ICI / "journal-paires-jouees-v23.jsonl"
RAPPORT = ICI / "rapport-paires-jouees-v23.txt"

JUGE = [
    "atelier-gym-3x9cf4e5d/triade_gym.py",
    "atelier-ajouter-v4-842vqyy1k/campagne_v4.py",
    "atelier-ajouter-v3-5nwnwoceo/client_v3.py",
    "atelier-ajouter-v2-pgodgk35l/client_v2.py",
    "atelier-gabarits-o5apue194/client_gabarits.py",
    "atelier-opt05-pe6iv71fj/client_hunks.py",
    "atelier-opt05-pe6iv71fj/client_hunks_v2.py",
]

RE_CONTRAT = re.compile(r"^(loupe-\d+|tls13-\d+|sys-\d+)\s*·", re.MULTILINE)


def refus(msg, code=1):
    print(f"\n[REFUS NOMMÉ] {msg}")
    sys.exit(code)


def sha_fichier(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def sha_texte(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def empreintes(depot):
    return {f: sha_fichier(depot / f) for f in JUGE}


def charge_jsonl(chemin):
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def resoudre_depot(explicite):
    if os.name == "nt":
        if explicite:
            depot = pathlib.Path(explicite).resolve()
            os.chdir(str(depot.anchor))
            return depot
        for r in ("C:\\", str(pathlib.Path(__file__).resolve().anchor), "D:\\", "E:\\"):
            cand = pathlib.Path(r, "home", "my-project", "depot")
            if (cand / "atelier-gym-3x9cf4e5d" / "triade_gym.py").exists():
                os.chdir(r)
                return cand
        refus("le dépôt du gym introuvable (C:\\home\\my-project\\depot) — "
              "relancez le kit paires à jouer v1 d'abord, ou --depot CHEMIN")
    return pathlib.Path(explicite or "/home/z/my-project/depot").resolve()


def importe_gym(depot):
    for m in list(sys.modules):
        if m.startswith(("triade_gym", "campagne_v4", "client_")):
            del sys.modules[m]
    for a in ("atelier-gym-3x9cf4e5d", "atelier-ajouter-v4-842vqyy1k",
              "atelier-ajouter-v3-5nwnwoceo", "atelier-ajouter-v2-pgodgk35l",
              "atelier-gabarits-o5apue194", "atelier-opt05-pe6iv71fj",
              "atelier-fenetre-mqf258e4l"):
        sys.path.insert(0, str(depot / a))
    import triade_gym  # noqa
    return triade_gym


def contrat_id(enreg):
    m = RE_CONTRAT.search(enreg.get("contrat", ""))
    if m:
        return m.group(1)
    m = re.match(r"^((?:loupe|tls13|sys)-\d+)", enreg.get("bloc", ""))
    return m.group(1) if m else None


def porte_p2(p, corpus):
    """LA PORTE P2 — byte-byte contre le corpus v2.3 : None si VERTE."""
    v, r = corpus.get(p["triple_vert"]), corpus.get(p["triple_refus"])
    if v is None:
        return "TRIPLE-VERT ABSENT DU CORPUS"
    if r is None:
        return "TRIPLE-REFUS ABSENT DU CORPUS"
    if v.get("verdict") != "VERT":
        return "LE CHOSEN N'EST PAS VERT AU CORPUS"
    if r.get("verdict") != "REFUS":
        return "LE REJECTED N'EST PAS REFUS AU CORPUS"
    if sha_texte(p["chosen"]) != p["sha256_chosen"]:
        return "SHA256 DU CHOSEN DIVERGENT"
    if sha_texte(p["rejected"]) != p["sha256_rejected"]:
        return "SHA256 DU REJECTED DIVERGENT"
    if p["chosen"] != v["reponse"]:
        return "LA NOTATION CHOSEN A ÉTÉ MUTÉE"
    if p["rejected"] != r["reponse"]:
        return "LA NOTATION REJECTED A ÉTÉ MUTÉE"
    if p["contrat"] != contrat_id(v) or p["contrat"] != contrat_id(r):
        return "LA PAIRE EST À CHEVAL SUR DEUX CONTRATS"
    return None


def main() -> int:
    ap = argparse.ArgumentParser(
        description="le rejeu des paires v2.3 au juge du gym (tout vert)")
    ap.add_argument("--depot", default=None)
    ap.add_argument("--dataset", default=str(DATASET))
    args = ap.parse_args()

    run = time.strftime("%Y%m%d-%H%M%S")
    print("=" * 74)
    print("LE REJEU DES PAIRES v2.3 AU JUGE DU GYM — l'atelier réparer v6.1")
    print("(q7f3mz8wk, le geste § 2(D) du plan gelé) : les deux membres de")
    print("chaque paire à la chaîne intégrale — la preuve TOUT VERT")
    print("=" * 74)
    print(f"LA MACHINE : {platform.system()} {platform.release()} — Python "
          f"{platform.python_version()} — {time.strftime('%Y-%m-%d %H:%M')}")

    depot = resoudre_depot(args.depot)
    dataset = pathlib.Path(args.dataset).resolve()
    print(f"\n[1] LA ROUTE : le dépôt {depot}")
    print(f"    le dataset v2.3 : {dataset}")

    gym = importe_gym(depot)
    print("[2] LE GYM importé — la chaîne du juge VIVANTE")

    juge_avant = empreintes(depot)
    print("[3] LE JUGE AVANT — les 7 empreintes consignées (JUGE-INTACT)")
    for k, v in juge_avant.items():
        print(f"    {pathlib.Path(k).name:20s} sha256 {v[:16]}…")

    paires = charge_jsonl(dataset / "dpo-paires.jsonl")
    corpus = {t["triple"]: t for t in charge_jsonl(dataset / "train.jsonl")}
    canaris = {t for t, e in corpus.items() if e.get("verdict") == "CANARI"}
    print(f"\n[4] LA MATIÈRE : {len(paires)} paires, {len(corpus)} triples au "
          f"TRAIN, {len(canaris)} sonde(s) canari (jamais jouées)")

    # ---- LE JEU : les deux membres de chaque paire --------------------------
    print(f"\n[5] LE JEU — {len(paires) * 2} membres au juge :")
    t0 = time.monotonic()
    lignes, stats = [], {"porte_verte": 0, "inversions": 0, "disc_pleine": 0,
                         "reparees": 0, "canari_joue": 0, "classes": {}}
    for i, p in enumerate(paires, 1):
        refus_p2 = porte_p2(p, corpus)
        if refus_p2 is None:
            stats["porte_verte"] += 1
        v, r = corpus.get(p["triple_vert"], {}), corpus.get(p["triple_refus"], {})
        bloc = v.get("bloc", "")
        if (not bloc or p["triple_vert"] in canaris or p["triple_refus"] in canaris):
            stats["canari_joue"] += 1
        vch = v.get("vague")
        res_ch = gym.episode(bloc, p["chosen"])
        ref_ch = next((d.get("refus") for d in res_ch["niveaux"].values()
                       if d.get("refus")), None)
        res_rj = gym.episode(bloc, p["rejected"])
        ref_rj = next((d.get("refus") for d in res_rj["niveaux"].values()
                       if d.get("refus")), None)
        vert_ch = res_ch["recompense_totale"] >= 5.0 and ref_ch is None
        refuse_rj = res_rj["recompense_totale"] < 5.0 and ref_rj is not None
        disc = res_ch["recompense_totale"] > res_rj["recompense_totale"]
        if vert_ch and refuse_rj and disc:
            stats["disc_pleine"] += 1
        if res_rj["recompense_totale"] >= 5.0:
            stats["inversions"] += 1
        if refuse_rj:
            classe = (ref_rj.split(":")[0] if ref_rj else "?").strip()
            stats["classes"][classe] = stats["classes"].get(classe, 0) + 1
        if vch == "v6.1":
            stats["reparees"] += 1
        dt = round(time.monotonic() - t0, 2)
        for membre, res, refus_nom, triple, vg in (
                ("chosen", res_ch, ref_ch, p["triple_vert"], vch),
                ("rejected", res_rj, ref_rj, p["triple_refus"], r.get("vague"))):
            lignes.append({
                "run": run, "paire": i, "contrat": p["contrat"], "bloc": bloc,
                "membre": membre, "triple": triple, "vague": vg,
                "porte_p2": "VERTE" if refus_p2 is None else refus_p2,
                "recompense": res["recompense_totale"],
                "niveaux": {k: n["recompense"] for k, n in res["niveaux"].items()},
                "refus_nomme": refus_nom, "horloge_s": dt})
        print(f"  paire {i:2d}/{len(paires)} [{p['contrat']}|{vch}] "
              f"p2 {'VERTE' if refus_p2 is None else refus_p2}"
              f" | chosen {res_ch['recompense_totale']:.0f}/5"
              + (f" ({ref_ch.split(':')[0]})" if ref_ch else "")
              + f" | rejected {res_rj['recompense_totale']:.0f}/5"
              + (f" ({ref_rj.split(':')[0]})" if ref_rj else " (?!"))
    horloge = time.monotonic() - t0

    with open(JOURNAL, "a", encoding="utf-8") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")

    # ---- LE JUGE APRÈS --------------------------------------------------------
    juge_apres = empreintes(depot)
    intact = juge_avant == juge_apres
    print(f"\n[6] LE JUGE APRÈS : {'INTACT' if intact else 'MODIFIÉ — REFUS'}")

    # ---- LE VERDICT ------------------------------------------------------------
    n = len(paires)
    portes_ok = stats["porte_verte"] == n
    canari_ok = stats["canari_joue"] == 0
    inversions_ok = stats["inversions"] == 0
    disc_ok = stats["disc_pleine"] == n
    vert = all((portes_ok, canari_ok, inversions_ok, disc_ok, intact))

    emp_donnees = {f: sha_fichier(dataset / f) for f in
                   ("train.jsonl", "dpo-paires.jsonl", "MANIFESTE.json")}
    repartition = ", ".join(f"{c} ×{k}" for c, k in
                            sorted(stats["classes"].items(), key=lambda x: -x[1]))

    L = []
    L.append("LE RAPPORT — LES PAIRES DU CORPUS v2.3 JOUÉES AU JUGE DU GYM")
    L.append("(l'atelier réparer v6.1 — q7f3mz8wk, le geste § 2(D) du plan gelé)")
    L.append("=" * 74)
    L.append(f"LA MACHINE : {platform.system()} {platform.release()} — CPython "
             f"{platform.python_version()} — " + time.strftime("%Y-%m-%d %H:%M"))
    L.append(f"LE DÉPÔT : {depot} — LE DATASET : {dataset}")
    L.append("")
    L.append(f"LA PORTE P2 (byte-byte contre le corpus v2.3) : "
             f"{stats['porte_verte']}/{n} paires VERTES — sha256 par membre, "
             "verdicts VERT/REFUS recoupés, le même contrat")
    L.append("")
    L.append(f"LE JEU ({n * 2} membres au juge, la récompense typée) :")
    L.append(f"  LA DISCRIMINATION PLEINE : {stats['disc_pleine']}/{n} paires — "
             "chosen 5.0/5.0 PROUVÉ, rejected refusé, chosen > rejected")
    L.append(f"  LES CHOSEN RÉPARÉS v6.1 : {stats['reparees']} paires au chosen "
             "réparé (le canonique du plan § 2(A)) — tous 5.0/5.0 à la chaîne")
    L.append(f"  LES REJETÉS : {sum(stats['classes'].values())}/{n} refusés au "
             f"niveau nommé — {repartition}")
    L.append(f"  AUCUN RETOURNEMENT : {stats['inversions']} rejected n'atteint la "
             "récompense pleine (la loi : le refusé ne devient jamais vert)")
    L.append(f"  L'HORLOGE : {horloge:.1f} s — "
             f"{(n * 2) / max(horloge, 0.001):.1f} membres/s (le juge DOMINE au CPU)")
    L.append("")
    L.append(f"LE CANARI : {len(canaris)} sonde(s) au TRAIN — "
             f"{stats['canari_joue']} paire ne la porte (la loi : jamais une "
             "cible, jamais une paire)")
    L.append("LE JUGE APRÈS : " + ("INTACT — les 7 empreintes inchangées"
             if intact else "MODIFIÉ — REFUS"))
    L.append("")
    L.append("LES PIÈCES DE DONNÉES (à consigner au journal de bord) :")
    for f, h in emp_donnees.items():
        L.append(f"  {f:20s} sha256 {h}")
    L.append("")
    L.append(f"LE JOURNAL : journal-paires-jouees-v23.jsonl — {len(lignes)} lignes "
             "append-only (une par membre joué)")
    L.append("")
    if vert:
        L.append("LE VERDICT : VERT — TOUT EST VERT : les " + str(n) + " paires à "
                 "la discrimination pleine (les 32 du v2.2 ET les 12 ré-ouvertes "
                 "par la réparation), chaque chosen PROUVÉ 5.0/5.0 à la chaîne, "
                 "aucun retournement, le canari épargné, le juge INTACT. Les "
                 "rouges du corpus v2.1 sont RÉPARÉS au juge — la cause racine "
                 "fermée à l'instrument v6.1, l'historique jamais maquillé.")
    else:
        ecarts = []
        if not portes_ok:
            ecarts.append(f"la porte P2 : {n - stats['porte_verte']} refusée(s)")
        if not disc_ok:
            ecarts.append(f"la discrimination : {n - stats['disc_pleine']} paire(s) "
                          "sans discrimination pleine")
        if not inversions_ok:
            ecarts.append(f"le retournement : {stats['inversions']} rejected vert")
        if not canari_ok:
            ecarts.append("le canari : une paire le porte")
        if not intact:
            ecarts.append("JUGE-MODIFIÉ")
        L.append("LE VERDICT : ROUGE — la lecture défavorable consignée TELLE "
                 "QUELLE : " + " ; ".join(ecarts) + ".")
    RAPPORT.write_text("\n".join(L) + "\n", encoding="utf-8")

    print("\n" + "=" * 74)
    print(f"[VERDICT] {'VERT' if vert else 'ROUGE'} — le rapport : {RAPPORT}")
    print(f"[journal] {JOURNAL} ({len(lignes)} membres consignés)")
    return 0 if vert else 1


if __name__ == "__main__":
    sys.exit(main())
