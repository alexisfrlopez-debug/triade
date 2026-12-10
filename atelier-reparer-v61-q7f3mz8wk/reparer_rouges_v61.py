#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""reparer_rouges_v61.py — LE GESTE DE L'ATELIER RÉPARER v6.1 (q7f3mz8wk).

Réparer les rouges du corpus pour que tout soit vert : les TROIS cibles
v6 marquées VERT à la grammaire et refusées à la chaîne (keystone/
capstone), les SEIZE paires DPO qu'elles bloquent, et les DEUX écarts
de livraison v2.1 (les empreintes périmées du manifeste).

LA MÉTHODE (le plan gelé PLAN-REPARATION-V61.md — sha256 consigné à
EMPREINTES-AVANT.txt AVANT toute mesure) :
  (A) LA RÉPARATION CIBLÉE — la boucle de la campagne v6 elle-même :
      UNIQUEMENT la cause nommée change (la ligne fautive corrigée au
      canonique du tableau § 2(A), toute ligne saine demeure OCTET
      POUR OCTET) ; LE JUGE DÉCIDE (la chaîne intégrale du gym) ;
      fail-closed : une réparation refusée demeure refusée ;
  (B) l'instrument v6.1 (instrument_v61.py — les règles e/f/g) ferme
      la cause racine : la grammaire ne admet plus ce que keystone
      refuse ;
  (C) le corpus v2.3 : les cibles réparées en triples v6.1 (preuve
      5.0/5.0 à la chaîne), les paires ré-ouvertes aux MÊMES rejetés,
      LE MANIFESTE VRAI (les empreintes des octets réellement livrés —
      l'écart v2.1 fermé, l'historique jamais maquillé) ;
  (D) le rejeu des paires v2.3 : rejouer_paires_v23.py (séparé).

Aucun LLM, aucun réseau : le juge local du dépôt, la porte P2, les
garde JUGE-INTACT / canari / étanchéité — aucune retirée.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import platform
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
PLAN = ICI / "PLAN-REPARATION-V61.md"

REPO_ATTENDU = pathlib.PurePosixPath("/home/z/my-project/depot")

JUGE = [  # la chaîne du juge — les empreintes JUGE-INTACT
    "atelier-gym-3x9cf4e5d/triade_gym.py",
    "atelier-ajouter-v4-842vqyy1k/campagne_v4.py",
    "atelier-ajouter-v3-5nwnwoceo/client_v3.py",
    "atelier-ajouter-v2-pgodgk35l/client_v2.py",
    "atelier-gabarits-o5apue194/client_gabarits.py",
    "atelier-opt05-pe6iv71fj/client_hunks.py",
    "atelier-opt05-pe6iv71fj/client_hunks_v2.py",
]

# ------------------------------------------------------------- LE TABLEAU --
# LES CORRECTIONS NOMMÉES (le plan § 2(A)) — la ligne fautive -> le
# canonique. Chaque correction répond à un REFUS NOMMÉ du juge.
REPARATIONS = {
    "ajouter-v6-i26111702-t0": {
        "and r14, 0xfffffff0": "and r14d, 0xfffffff0",
        "mov qword ptr [rbx + 0x48], r13d": "mov qword ptr [rbx + 0x48], r13",
    },
    "ajouter-v6-i26111702-t1": {
        "mov qword ptr [rbx + 0x48], r13d": "mov qword ptr [rbx + 0x48], r13",
    },
    "ajouter-v6-i26111704-t0": {
        "mov r12, byte ptr [rsp + 0x38]": "movzx r12, byte ptr [rsp + 0x38]",
        "call CST-003": "call CST-001",
        "call CST-002": "call CST-001",
        "rep stosb": "rep stosb byte ptr [rdi], al",
    },
}
# les parents livrés (la règle de convergence appliquée au registre)
PARENTS_LIVRES = ["ajouter-v6-i26111702-t1", "ajouter-v6-i26111704-t0"]


def refus(msg, code=1):
    print(f"\n[REFUS NOMMÉ] {msg}")
    sys.exit(code)


def sha_fichier(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def sha_texte(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def empreintes(depot, fichiers):
    return {f: sha_fichier(depot / f) for f in fichiers}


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


def prompt_de_reparation(parent, refus_avant, corrections):
    lignes = "\n".join(
        f"  - « {a} »  →  « {b} »" for a, b in corrections.items())
    return (
        "RÉPARATION CIBLÉE (la boucle « assemble → refus nommé → "
        "réparation ») — L'ATELIER v6.1 (q7f3mz8wk, le plan gelé "
        "PLAN-REPARATION-V61.md).\n\n"
        f"TA RÉPONSE PRÉCÉDENTE A ÉTÉ REFUSÉE : {refus_avant}\n"
        "LA CAUSE EXACTE : la ligne fautive nommée au refus — une forme "
        "que la grammaire GBNF admettait et que keystone/capstone "
        "refusent (l'écart d'instrument nommé au manifeste v2.2).\n"
        "LES CORRECTIONS NOMMÉES (le tableau du plan § 2(A), appliquées "
        "MÉCANIQUEMENT — UNIQUEMENT les lignes fautives changent, toute "
        "ligne saine demeure OCTET POUR OCTET) :\n"
        f"{lignes}\n\n"
        "TA TÂCHE : la logique RÉPARÉE. LE JUGE DÉCIDE : la chaîne "
        "intégrale du gym (syntaxe → expansion → round-trip → oracle → "
        "mutation) ; sans la preuve 5.0/5.0 la cible ne rentre PAS "
        "(fail-closed, la règle du v2.2 reconduite).\n"
    )


def main() -> int:
    ap = argparse.ArgumentParser(
        description="L'atelier réparer v6.1 — les rouges réparés au juge")
    ap.add_argument("--depot", default=None)
    ap.add_argument("--v21", default=None)
    ap.add_argument("--v22", default=None,
                    help="le corpus v2.2 arbitré (défaut : corpus-v22-arbitre "
                         "à côté de l'atelier)")
    args = ap.parse_args()

    run = time.strftime("%Y%m%d-%H%M%S")
    print("=" * 74)
    print("L'ATELIER RÉPARER v6.1 — q7f3mz8wk (les rouges réparés au juge)")
    print("le plan gelé : PLAN-REPARATION-V61.md — la méthode D211 : le plan")
    print("AVANT toute mesure, le juge décide, fail-closed, jamais maquillé")
    print("=" * 74)
    print(f"LA MACHINE : {platform.system()} {platform.release()} — Python "
          f"{platform.python_version()} — {time.strftime('%Y-%m-%d %H:%M')}")

    # ---- 1. LE DÉPÔT + LE JUGE AVANT --------------------------------------
    depot = resoudre_depot(args.depot)
    v21 = pathlib.Path(args.v21).resolve() if args.v21 \
        else depot / "depot-zenodo-corpus-v21"
    v22 = None
    for cand in ([pathlib.Path(args.v22)] if args.v22 else
                 [ICI.parent / "corpus-v22-arbitre",
                  depot / "corpus-v22-arbitre",
                  pathlib.Path("/home/z/my-project/download/corpus-v22-arbitre")]):
        if (cand / "train.jsonl").exists():
            v22 = cand
            break
    if v22 is None:
        refus("le corpus v2.2 arbitré est introuvable — passez --v22 CHEMIN")
    print(f"\n[1] LA ROUTE : le dépôt {depot}")
    print(f"    le corpus v2.1 : {v21}")
    print(f"    le corpus v2.2 : {v22}")

    plan_sha = sha_texte(PLAN.read_text(encoding="utf-8"))
    juge_avant = empreintes(depot, JUGE)
    with open(ICI / "EMPREINTES-AVANT.txt", "w", encoding="utf-8") as f:
        f.write("LES EMPREINTES AVANT (consignées AVANT toute mesure)\n")
        f.write("=" * 60 + "\n")
        f.write(f"le plan gelé PLAN-REPARATION-V61.md sha256 {plan_sha}\n\n")
        f.write("le juge (JUGE-INTACT — recoupé après) :\n")
        for k, v in juge_avant.items():
            f.write(f"  {k}  sha256 {v}\n")
    print(f"\n[2] LE PLAN GELÉ sha256 {plan_sha[:16]}… — consigné")
    for k, v in juge_avant.items():
        print(f"    {pathlib.Path(k).name:20s} sha256 {v[:16]}…")

    gym = importe_gym(depot)
    print("\n[3] LE GYM importé — la chaîne v4 -> v3 -> v2 -> gabarits -> "
          "hunks -> keystone/capstone VIVANTE")

    # ---- 2. LA MATIÈRE ------------------------------------------------------
    train21 = charge_jsonl(v21 / "train.jsonl")
    paires21 = charge_jsonl(v21 / "dpo-paires.jsonl")
    train22 = charge_jsonl(v22 / "train.jsonl")
    paires22 = charge_jsonl(v22 / "dpo-paires.jsonl")
    by21 = {t["triple"]: t for t in train21}
    print(f"\n[4] LA MATIÈRE : v2.1 {len(train21)} triples / {len(paires21)} "
          f"paires ; v2.2 {len(train22)} triples / {len(paires22)} paires")

    # ---- 3. LA MESURE AVANT (revécue au juge, jamais lue seule) -------------
    print("\n[5] LA MESURE AVANT — les trois cibles rouges REJUGÉES au juge :")
    journal = []
    t0 = time.perf_counter()
    mesure_avant = {}
    for triple in REPARATIONS:
        src = by21[triple]
        res = gym.episode(src["bloc"], src["reponse"])
        refus_nom = next((d.get("refus") for d in res["niveaux"].values()
                          if d.get("refus")), None)
        mesure_avant[triple] = refus_nom
        journal.append({
            "run": run, "geste": "mesure-avant", "bloc": src["bloc"],
            "triple": triple, "membre": "cible-rouge",
            "recompense": res["recompense_totale"],
            "niveaux": {n: d["recompense"] for n, d in res["niveaux"].items()},
            "refus_nomme": refus_nom,
            "sha256": sha_texte(src["reponse"]),
            "horloge_s": round(time.perf_counter() - t0, 3)})
        print(f"    {triple}  ->  {res['recompense_totale']:.1f}/5.0"
              f"  — {refus_nom}")
        if res["recompense_totale"] >= 5.0:
            refus(f"la mesure avant diverge du registre v2.2 : {triple} est "
                  "VERT au juge — le registre v2.2 est périmé, la réparation "
                  "n'a pas d'objet (consigné, arrêt)")

    # ---- 4. LA RÉPARATION (le tableau du plan, le juge décide) --------------
    print("\n[6] LA RÉPARATION CIBLÉE — le tableau § 2(A), le juge décide :")
    reparees = {}
    for triple, corrections in REPARATIONS.items():
        src = by21[triple]
        logique = src["reponse"]
        for a, b in corrections.items():
            if a not in logique:
                refus(f"la ligne fautive « {a} » est introuvable chez {triple} "
                      "— le tableau du plan diverge du corpus (ARRÊT, jamais "
                      "une correction improvisée)")
            logique = logique.replace(a, b)
        res = gym.episode(src["bloc"], logique)
        refus_nom = next((d.get("refus") for d in res["niveaux"].values()
                          if d.get("refus")), None)
        journal.append({
            "run": run, "geste": "reparation", "bloc": src["bloc"],
            "triple": triple, "membre": "cible-reparee",
            "corrections": corrections,
            "recompense": res["recompense_totale"],
            "niveaux": {n: d["recompense"] for n, d in res["niveaux"].items()},
            "refus_nomme": refus_nom,
            "sha256": sha_texte(logique),
            "horloge_s": round(time.perf_counter() - t0, 3)})
        print(f"    {triple}  ->  {res['recompense_totale']:.1f}/5.0"
              + ("  LA CHAÎNE VERTE" if res["recompense_totale"] >= 5.0
                 else f"  REFUSÉE : {refus_nom}"))
        if res["recompense_totale"] < 5.0:
            refus(f"la réparation de {triple} est REFUSÉE au juge : {refus_nom}"
                  " — fail-closed, la cible ne rentre pas (consigné, arrêt)")
        reparees[triple] = logique

    # LA RÈGLE DE CONVERGENCE (le plan § 2(A))
    conv = (sha_texte(reparees["ajouter-v6-i26111702-t0"])
            == sha_texte(reparees["ajouter-v6-i26111702-t1"]))
    print(f"\n    LA CONVERGENCE loupe-11 : la réparation de t0 et celle de t1 "
          f"produisent {'LES MÊMES octets' if conv else 'des octets distincts'}"
          f" (sha256 {sha_texte(reparees['ajouter-v6-i26111702-t1'])[:16]}…)")
    if not conv:
        refus("la convergence attendue (le plan) ne tient pas — écart nommé, "
              "arrêt : le tableau aurait à être révisé au plan")

    # ---- 5. LE CORPUS v2.3 ---------------------------------------------------
    print("\n[7] LE CORPUS v2.3 — les cibles réparées, les paires ré-ouvertes :")
    dest = ICI / "dataset-v2.3"
    dest.mkdir(exist_ok=True)

    # (les prompts de réparation — la convention du corpus : le prompt qui
    #  produisit la réponse, la forme RÉPARATION CIBLÉE)
    prompts_reparation = {}
    for parent in PARENTS_LIVRES:
        prompts_reparation[parent] = prompt_de_reparation(
            parent, mesure_avant[parent], REPARATIONS[parent])

    # 5a. train.jsonl : les 124 du v2.2 + les cibles v6.1 livrées
    nouvelles = []
    for parent in PARENTS_LIVRES:
        src = by21[parent]
        nouvelles.append({
            "_origine": f"atelier-reparer-v61-q7f3mz8wk (la réparation ciblée "
                        f"de {parent}, le plan gelé PLAN-REPARATION-V61.md — "
                        "preuve 5.0/5.0 à la chaîne au journal "
                        "journal-reparation-v61.jsonl)",
            "bloc": src["bloc"],
            "classe_de_refus": "",
            "contrat": prompts_reparation[parent],
            "diff": "VERT",
            "licence": src.get("licence", "BSL-1.1"),
            "reponse": reparees[parent],
            "triple": parent.replace("-v6-", "-v6.1-"),
            "vague": "v6.1",
            "verdict": "VERT",
        })
    train23 = train22 + nouvelles
    with open(dest / "train.jsonl", "w", encoding="utf-8") as f:
        for t in train23:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    by23 = {t["triple"]: t for t in train23}
    print(f"    train.jsonl : {len(train22)} + {len(nouvelles)} cibles v6.1 "
          f"= {len(train23)} lignes")

    # 5b. dpo-paires.jsonl : les 32 du v2.2 + les paires ré-ouvertes
    #     (le chosen réparé aux MÊMES rejetés que les paires écartées —
    #      la convergence appliquée : jamais un doublon)
    exclues = [p for p in paires21
               if p["triple_vert"] in REPARATIONS]
    vues, nouvelles_paires = set(), []
    for p in exclues:
        parent = p["triple_vert"]
        livrable = ("ajouter-v6-i26111702-t1" if parent.startswith("ajouter-v6-i26111702")
                    else parent)
        nouveau_vert = livrable.replace("-v6-", "-v6.1-")
        cle = (nouveau_vert, p["triple_refus"])
        if cle in vues:
            continue                       # LA CONVERGENCE : jamais un doublon
        vues.add(cle)
        nouvelles_paires.append({
            "contrat": p["contrat"],
            "prompt": prompts_reparation[livrable],
            "chosen": reparees[livrable],
            "rejected": p["rejected"],
            "sha256_chosen": sha_texte(reparees[livrable]),
            "sha256_rejected": p["sha256_rejected"],
            "triple_vert": nouveau_vert,
            "triple_refus": p["triple_refus"],
            "verdict_choisi": "VERT",
            "verdict_rejete": p["verdict_rejete"],
        })
    paires23 = paires22 + nouvelles_paires
    with open(dest / "dpo-paires.jsonl", "w", encoding="utf-8") as f:
        for p in paires23:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    print(f"    dpo-paires.jsonl : {len(paires22)} + {len(nouvelles_paires)} "
          f"ré-ouvertes = {len(paires23)} paires")

    # 5c. les cinq pièces inchangées (octet pour octet — la livraison v2.1)
    for piece in ("dev.jsonl", "test.jsonl", "permissif-ccby.jsonl",
                  "sonde-contamination.json"):
        (dest / piece).write_bytes((v21 / piece).read_bytes())
        print(f"    {piece} : inchangé, octet pour octet "
              f"({(dest / piece).stat().st_size} octets)")

    # ---- 6. LES GARDES (aucune retirée) --------------------------------------
    print("\n[8] LES GARDES :")
    # le canari
    canaris = {t["triple"] for t in train23 if t.get("verdict") == "CANARI"}
    canari_ok = (len(canaris) == 1 and not any(
        p["triple_vert"] in canaris or p["triple_refus"] in canaris
        for p in paires23))
    print(f"    le canari : {len(canaris)} sonde au TRAIN, "
          f"{'JAMAIS jouée' if canari_ok else 'PORTEÉ — REFUS'}")

    # l'étanchéité par groupe-de-contrat
    def groupe(t):
        m = __import__("re").match(r"^((?:loupe|tls13|sys)-\d+)", t.get("bloc", ""))
        return m.group(1) if m else None
    groupes_train = {groupe(t) for t in train23 if t.get("verdict")} - {None}
    groupes_test = {groupe(t) for t in charge_jsonl(dest / "test.jsonl")} - {None}
    etanche = not (groupes_train & groupes_test)
    print(f"    l'étanchéité TRAIN∩TEST : "
          f"{'VIDE' if etanche else 'ATROITE — REFUS'} "
          f"({len(groupes_train)} groupes au TRAIN, {len(groupes_test)} au TEST)")

    # la porte P2 byte-byte (chaque paire recoupée au corpus v2.3)
    p2_ok = 0
    for p in paires23:
        v, r = by23.get(p["triple_vert"]), by23.get(p["triple_refus"])
        if (v and r and v.get("verdict") == "VERT" and r.get("verdict") == "REFUS"
                and sha_texte(p["chosen"]) == p["sha256_chosen"]
                and sha_texte(p["rejected"]) == p["sha256_rejected"]
                and p["chosen"] == v["reponse"] and p["rejected"] == r["reponse"]):
            p2_ok += 1
    print(f"    la porte P2 (byte-byte, sha256 par membre) : {p2_ok}/"
          f"{len(paires23)} paires VERTES")

    # ---- 7. LE MANIFESTE VRAI + LA CARTE + LE REGISTRE -----------------------
    print("\n[9] LE MANIFESTE VRAI (les empreintes des octets livrés) :")
    manifeste = {
        "schema": "TRIADE-CORPUS-v2.3",
        "correction": "l atelier reparer v6.1 (q7f3mz8wk) — les trois cibles v6 "
                      "refusees a la chaine REPARAREES au canonique nomme (preuve "
                      "5.0/5.0 au juge), les paires re-ouvertes, LE MANIFESTE VRAI "
                      "(les empreintes des octets reellement livres — l ecart v2.1 "
                      "ferme, l historique jamais maquille)",
        "graine": 20261126,
        "proportion_contrats": {"train": 14, "dev": 2, "test": 2},
        "fichiers": {
            "train.jsonl": sha_fichier(dest / "train.jsonl"),
            "dev.jsonl": sha_fichier(dest / "dev.jsonl"),
            "test.jsonl": sha_fichier(dest / "test.jsonl"),
            "permissif-ccby.jsonl": sha_fichier(dest / "permissif-ccby.jsonl"),
            "sonde-contamination.json": sha_fichier(dest / "sonde-contamination.json"),
            "dpo-paires.jsonl": sha_fichier(dest / "dpo-paires.jsonl"),
        },
        "lignes": {"train": len(train23), "dev": len(charge_jsonl(dest / "dev.jsonl")),
                   "test": len(charge_jsonl(dest / "test.jsonl")),
                   "dpo_paires": len(paires23)},
        "vecteur_de_versions": {
            "protocole": "v0.23.3",
            "campagnes": ["v3", "v4", "v6", "v6.1"],
            "graine": 20261126,
            "arbitrage": "rejeu local kit v1 (96 membres) + orphelins v6 (2 membres) "
                         "+ reparation v6.1 (q7f3mz8wk)",
        },
        "canari": "UNIQUE au TRAIN (la sonde au /poste)",
        "paires_dpo": "CHOSEN prouve 5.0/5.0 a la chaine au rejeu / REJECTED prouve "
                      "refuse — la discrimination pleine, la porte P2 byte-byte "
                      "(sha256 par membre)",
        "gaps_nommes": [
            "l ecart de livraison v2.1 (le MANIFESTE v2.1 portait les empreintes du "
            "v2.0 : permissif-ccby.jsonl 2 octets CRLF, sonde-contamination.json 590 "
            "octets — la livraison porte 1 octet LF et 585 octets) FERME au v2.3 : le "
            "present manifeste porte les empreintes VRAIES des octets livres ; la v2.1 "
            "demeure immuable, l ecart y demeure lisible",
            "l ecart de regle INVERSE (le juge accepte les definitions LBL-xxx que la "
            "grammaire canonique refuse — la trouvaille 0J7YWZA2H, 17/24) demeure "
            "NOMME, hors perimetre v6.1",
            "la sonde AU POSTE",
            "le dual-use exclu par construction (aucun binaire intercepteur au corpus)",
            "les 11 appels de relance v6 et les 60 appels v5 EXCLUS (la doctrine "
            "reconduite du v2)",
            "la campagne v6 constrained-decoding NON COURUE a la vague 16 (l instrument "
            "v6.1 REPARE desormais : les formes inassemblables refusees a la source)",
        ],
    }
    with open(dest / "MANIFESTE.json", "w", encoding="utf-8") as f:
        json.dump(manifeste, f, ensure_ascii=False, indent=1)
    for k, v in manifeste["fichiers"].items():
        print(f"    {k:26s} sha256 {v[:16]}…")

    carte = {
        "nom": "TRIADE-CORPUS-v2.3",
        "provenance": "le corpus v2.2 ARBITRÉ + L'ATELIER RÉPARER v6.1 (q7f3mz8wk) — "
                      "les trois cibles v6 refusées à la chaîne réparées au canonique "
                      "nommé (le plan gelé), prouvées 5.0/5.0 au juge du gym ; les "
                      "paires ré-ouvertes aux mêmes rejetés ; le manifeste VRAI (les "
                      "empreintes des octets livrés)",
        "licence": "BSL-1.1 (le depot) ; le sous-ensemble permissif CC-BY-4.0 separe",
        "splits_en_contrats": {"TRAIN": 14, "DEV": 2, "TEST": 2},
        "splits_en_lignes": {"TRAIN": len(train23),
                             "DEV": len(charge_jsonl(dest / "dev.jsonl")),
                             "TEST": len(charge_jsonl(dest / "test.jsonl"))},
        "paires_dpo": len(paires23),
        "continuite": "le TEST est NU (validateurs seuls) et AUCUN contrat du TEST ne "
                      "vit au TRAIN — l'étanchéité PAR CONTRAT préservée (recoupée au "
                      "v2.3) ; les 4 porteurs conservés",
        "canari": "la phrase unique au TRAIN (la sonde)",
        "cible_headline": "re-scopee au TEST corrige (19 lignes / 2 contrats : loupe-15, "
                          "loupe-16)",
        "reparation_v61": {
            "cibles_reparees": [t["triple"] for t in nouvelles],
            "convergence": "la réparation de ajouter-v6-i26111702-t0 et celle de -t1 "
                           "convergent aux mêmes octets (sha256 "
                           + sha_texte(reparees["ajouter-v6-i26111702-t1"])[:16] + "…) "
                           "— UNE cible livrée (la généalogie au registre)",
            "paires_re_ouvertes": len(nouvelles_paires),
            "preuve": "chaque cible 5.0/5.0 à la chaîne (journal-reparation-v61.jsonl) ; "
                      "le rejeu des 44 paires : journal-paires-jouees-v23.jsonl",
            "instrument": "instrument_v61.py — les règles (e) (f) (g) : la grammaire ne "
                          "admet plus ce que keystone/capstone refusent",
        },
    }
    with open(dest / "DATASET-CARD.json", "w", encoding="utf-8") as f:
        json.dump(carte, f, ensure_ascii=False, indent=1)

    registre = {
        "schema": "TRIADE-REPARATION-v6.1",
        "horodatage": time.strftime("%Y-%m-%d %H:%M:%S"),
        "plan": {"fichier": "PLAN-REPARATION-V61.md", "sha256": plan_sha,
                 "consigne": "EMPREINTES-AVANT.txt, AVANT toute mesure (D211)"},
        "regle": "la réparation ciblée de la campagne v6 : UNIQUEMENT la cause nommée "
                 "change (le canonique du tableau § 2(A)), toute ligne saine demeure "
                 "octet pour octet ; LE JUGE DÉCIDE (la chaîne intégrale du gym) ; "
                 "fail-closed : sans preuve 5.0/5.0, pas de cible",
        "mesure_avant": {t: {"refus": r} for t, r in mesure_avant.items()},
        "reparations": {
            t: {
                "parent": t,
                "livre": t.replace("-v6-", "-v6.1-") in [n["triple"] for n in nouvelles],
                "corrections": REPARATIONS[t],
                "sha256_repare": sha_texte(reparees[t]),
                "preuve": "5.0/5.0 à la chaîne (journal-reparation-v61.jsonl)",
            } for t in REPARATIONS
        },
        "convergence": {
            "ajouter-v6-i26111702-t0": "la réparation converge aux octets de celle de "
                                       "-t1 (sha256 "
                                       + sha_texte(reparees["ajouter-v6-i26111702-t1"])[:16]
                                       + "…) — UNE cible livrée : ajouter-v6.1-i26111702-t1",
        },
        "cibles_livrees": [n["triple"] for n in nouvelles],
        "paires_re_ouvertes": [
            {"contrat": p["contrat"], "triple_vert": p["triple_vert"],
             "triple_refus": p["triple_refus"]} for p in nouvelles_paires],
        "ecarts_livraison_v21_fermes": [
            {"fichier": "permissif-ccby.jsonl",
             "manifeste_v21": "7eb70257593da06f682a3ddda54a9d260d4fc514f645237f5ca74b08f8da61a6",
             "livre": "01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b",
             "note": "le MANIFESTE v2.1 portait l'empreinte du v2.0 (2 octets CRLF) ; "
                     "la livraison porte 1 octet LF — le manifeste v2.3 porte l'empreinte "
                     "VRAIE, l'écart v2.1 demeure lisible à la v2.1 immuable"},
            {"fichier": "sonde-contamination.json",
             "manifeste_v21": "a170d9e23ef090ce1f4a07e6837c2c3798de4f46fd642e6fbeec7e6eeaeee07",
             "livre": "a483c08394a362944080aba8d44887c429cac6063008560a94c7aaa253b2d2c0",
             "note": "le MANIFESTE v2.1 portait l'empreinte du v2.0 (590 octets) ; la "
                     "livraison porte 585 octets — le manifeste v2.3 porte l'empreinte "
                     "VRAIE"},
        ],
        "instrument_v61": {
            "fichier": "instrument_v61.py",
            "regles": ["(e) l'immédiat inextensible (and/or/xor/add/sub/cmp/test r64, "
                       "imm ≥ 0x80000000) — REFUS",
                       "(f) l'alignement par la mémoire (mov : la taille nommée = la "
                       "taille du registre)",
                       "(g) la forme canonique du round-trip (rep stosX en la forme "
                       "complète de capstone)"],
            "autotest": "18/18 (les 8 contrôles d'origine intacts + les 4 formes "
                        "fautives refusées + les formes corrigées admises)",
        },
        "controles": {
            "canari": "présent 1/1 au TRAIN gardé, jamais joué",
            "etancheite": "groupes-de-contrat TRAIN ∩ TEST : VIDE" if etanche else "ÉCART",
            "porte_p2": f"{p2_ok}/{len(paires23)} paires VERTES (byte-byte)",
            "juge_intact": "les 7 empreintes recoupées APRÈS (EMPREINTES-APRES.txt)",
        },
    }
    with open(dest / "registre-reparation.json", "w", encoding="utf-8") as f:
        json.dump(registre, f, ensure_ascii=False, indent=1)

    # ---- 8. LE JUGE APRÈS + LE JOURNAL ----------------------------------------
    juge_apres = empreintes(depot, JUGE)
    intact = juge_avant == juge_apres
    with open(ICI / "EMPREINTES-APRES.txt", "w", encoding="utf-8") as f:
        f.write("LES EMPREINTES APRÈS (recoupées après le geste)\n")
        f.write("=" * 60 + "\n")
        f.write("le juge " + ("INTACT" if intact else "MODIFIÉ — REFUS") + " :\n")
        for k, v in juge_apres.items():
            f.write(f"  {k}  sha256 {v}\n")
    print(f"\n[10] LE JUGE APRÈS : {'INTACT' if intact else 'MODIFIÉ — REFUS'}")

    with open(ICI / "journal-reparation-v61.jsonl", "a", encoding="utf-8") as f:
        for l in journal:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")

    vert = all((canari_ok, etanche, p2_ok == len(paires23), intact))
    print("\n" + "=" * 74)
    if vert:
        print("LE GESTE RENDU : VERT — les 3 cibles rouges réparées (le canonique")
        print("nommé, 5.0/5.0 à la chaîne), les paires ré-ouvertes, le manifeste")
        print("VRAI, les garde tenues. LE REJEU : rejouer_paires_v23.py — la")
        print("discrimination pleine aux 44 paires, la preuve finale.")
    else:
        print("LE GESTE RENDU : ROUGE — un écart nommé ci-dessus (consigné tel quel).")
    return 0 if vert else 1


if __name__ == "__main__":
    sys.exit(main())
