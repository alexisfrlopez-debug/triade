#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""conformance_generative.py — L'INSTRUMENT DE CONFORMANCE GÉNÉRATIVE
(l'atelier w37p6conformance, le chantier CH-12 P6 de la vague 37 — la
généralisation de la campagne qui trouva 660 écarts là où le jeu dirigé de
34 pas ne croissait rien).

LE MANIFESTE — LE CONTRAT D'ENTRÉE (ce que l'instrument EXIGE, rien d'autre) :

  UNE CIBLE (le module --cible) réalisant le contrat :
    charger_modele(chemin)     → la machine à états ABSTRAITE : un module
                                 exposant etat_initial() et appliquer(s, action,
                                 genre) → s2 ou None (le REFUS du modèle) ;
    actions_offertes(s)        → [(action, poids)] — les tirages pondérés ;
    genre(action)              → 'protocole' | 'adversaire' ;
    instance_neuve(base, idx)  → l'INSTANCE DE TEST (jamais l'artefact réel,
                                 jamais un secret réel) ;
    pas(action, s, s2, inst, rng, journal) → (conforme, détail, fin) — le
                                 geste concret + LA CONFRONTATION des verdicts ;
    sig_écart(action, s, s2)  → la signature de classe d'un écart ;
    cle_classe(signature)      → la cle de regroupement des classes.

  L'INSTRUMENT (la présente) fournit le RESTE — générique, indépendant de la
  cible : la campagne générative (n traces à graine consignée, tirages
  pondérés sur les actions offertes, le journal de génération), le pilotage
  en parallèle modèle ↔ implémentation avec confrontation PAS À PAS, la
  contre-vérification de rejeu (condensés bit-identiques), la réduction
  ddmin (glouton, le précédent v150) de chaque divergence, les comptes de
  couverture par règle LUS DES JOURNAUX de génération, et la recoupe des
  campagnes (rejeu, sonde d'extension, contrôle négatif).

LES GESTES P6 COUVERTS : (1) l'entrée = machine abstraite + implémentation +
instance ; (2) la campagne n traces, graine consignée, tirages pondérés,
chaque règle et chaque chemin de refus couvert (comptes lus des journaux) ;
(3) le pilotage parallèle et la confrontation pas à pas ; (4) la réduction
ddmin + l'archive du minimum PAR TRACE ; (5) la classification (la sonde
d'extension et le contrôle négatif — la classification assemble) ;
(6) le rejeu à graine identique → condensés bit-identiques.

LA LIMITE NOMMÉE : une divergence est un ÉCART, pas nécessairement une
faille — l'analyse se refait PAR CIBLE, jamais elle ne s'hérite.

Sorties : CSV de traces (trace, pas, digest, écarts, fin — le format v150),
journal de génération JSONL (les comptes s'y lisent), CSV des écarts bruts,
JSON des minimaux, les rapports de commande.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import multiprocessing
import pathlib
import random
import shutil
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent

# la cible + le modèle vivent en variables globales de processus — chargés
# AVANT le pool fork (les workers héritent, chaque trace reste déterministe :
# son rng ne dépend QUE de (GRAIN, idx))
_CIBLE = None
_GRAINE = 20261112
_BASE = None


def charger_cible(nom: str, chemin_modele: str):
    p = (ICI / f"{nom}.py").resolve()
    spec = importlib.util.spec_from_file_location(nom, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.CIBLE(chemin_modele)


# ---------------------------------------------------------------------------
# LE MOTEUR DE TRACE (générique : la cible fait tout ce qui est cible)
# ---------------------------------------------------------------------------

def jouer_trace(idx: int, actions_forcees=None):
    """Joue la trace idx : le modèle et l'implémentation pilotés EN
    PARALLÈLE, chaque verdict CONFRONTÉ. Retourne le dossier complet."""
    rng = random.Random(f"{_GRAINE}:{idx}")
    c = _CIBLE.instance_neuve(_BASE, f"t{idx}")
    try:
        c.instant()
    except Exception as exc:  # noqa: BLE001
        journal = [f"init ÉCHEC {exc}"]
        return {"trace": idx, "journal": journal,
                "écarts": [{"pas": 0, "action": "init", "signature": "init",
                            "détail": str(exc)}],
                "fin": "échec-init", "couverture": {}, "actions": ["init"]}
    s = _CIBLE.modele.etat_initial()
    journal: list[str] = []
    écarts = []
    couverture: dict = {}
    pas_notés: list[dict] = []
    fin = "longueur"
    actions_jouees = []
    try:
        n_pas = rng.randint(3, 8) if actions_forcees is None \
            else len(actions_forcees)
        for i in range(n_pas):
            if actions_forcees is None:
                offres = _CIBLE.actions_offertes(s)
                actions = [a for a, _ in offres]
                poids = [p for _, p in offres]
                action = rng.choices(actions, weights=poids, k=1)[0]
            else:
                if i >= len(actions_forcees):
                    break
                action = actions_forcees[i]
            actions_jouees.append(action)
            s_avant = s
            s2 = _CIBLE.modele.appliquer(s, action, _CIBLE.genre(action))
            pas_notés.append({"action": action, "accepté": s2 is not None})
            conforme, detail, fini = _CIBLE.pas(action, s, s2, c, rng, journal)
            couverture.setdefault(action, {"tirés": 0, "acceptés": 0,
                                           "refusés": 0})
            couverture[action]["tirés"] += 1
            if s2 is None:
                couverture[action]["refusés"] += 1
            else:
                couverture[action]["acceptés"] += 1
            if not conforme:
                écarts.append({"pas": i, "action": action,
                               "signature": _CIBLE.sig_écart(action, s_avant,
                                                              s2),
                               "détail": detail})
            if fini:
                fin = "destruction"
                break
            if s2 is not None:
                s = s2
    finally:
        shutil.rmtree(c.dossier, ignore_errors=True)
    return {"trace": idx, "journal": journal, "écarts": écarts, "fin": fin,
            "couverture": couverture, "actions": actions_jouees,
            "pas_notés": pas_notés}


def _tache_trace(idx):
    """Le wrapper du pool — le dossier complet de la trace idx."""
    d = jouer_trace(idx)
    d["digest"] = hashlib.sha256(
        "|".join(d["journal"]).encode("utf-8")).hexdigest()
    d["pas"] = len(d["journal"])
    return d


def _tache_shrink(args):
    """La réduction d'une trace à écarts (le ddmin glouton du v150)."""
    idx, actions, cle = args
    def classe_presente(lst):
        d = jouer_trace(idx, actions_forcees=lst)
        return any(_CIBLE.cle_classe(e["signature"]) == cle
                   for e in d["écarts"])
    courante = list(actions)
    if not classe_presente(courante):
        return {"trace": idx, "classe": cle, "minimale": courante,
                "réduite": False}
    i = 0
    while i < len(courante):
        essai = courante[:i] + courante[i + 1:]
        if essai and classe_presente(essai):
            courante = essai
        else:
            i += 1
    return {"trace": idx, "classe": cle, "minimale": courante, "réduite": True}


# ---------------------------------------------------------------------------
# LES COMMANDES
# ---------------------------------------------------------------------------

def cmd_campagne(a):
    global _CIBLE, _GRAINE, _BASE
    _CIBLE = charger_cible(a.cible, a.modele)
    _GRAINE = a.graine
    _BASE = pathlib.Path(a.zone)
    _BASE.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    idxs = list(range(a.debut, a.fin))
    if a.parallel > 1:
        ctx = multiprocessing.get_context("fork")
        with ctx.Pool(a.parallel) as pool:
            dossiers = pool.map(_tache_trace, idxs, chunksize=8)
    else:
        dossiers = [_tache_trace(i) for i in idxs]
    # le CSV (l'ordre des traces — l'append en tranche suit l'ordre)
    existe = pathlib.Path(a.sortie).is_file()
    with open(a.sortie, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["trace", "pas", "digest", "écarts",
                                          "fin"])
        if not existe:
            w.writeheader()
        for d in dossiers:
            w.writerow({"trace": d["trace"], "pas": d["pas"],
                        "digest": d["digest"], "écarts": len(d["écarts"]),
                        "fin": d["fin"]})
    # le journal de génération (les comptes s'y lisent — jamais tapés)
    with open(a.journal, "a", encoding="utf-8") as f:
        for d in dossiers:
            f.write(json.dumps({
                "trace": d["trace"], "actions": d["actions"],
                "pas": d["pas_notés"],
                "journal": d["journal"], "fin": d["fin"],
                "signatures": [e["signature"] for e in d["écarts"]],
            }, ensure_ascii=False) + "\n")
    # les écarts bruts
    n_ec = sum(len(d["écarts"]) for d in dossiers)
    if n_ec:
        ec_path = pathlib.Path(a.ecarts)
        existe_ec = ec_path.is_file()
        with open(ec_path, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["trace", "pas", "action",
                                              "signature", "détail"])
            if not existe_ec:
                w.writeheader()
            for d in dossiers:
                for e in d["écarts"]:
                    w.writerow({"trace": d["trace"], "pas": e["pas"],
                                "action": e["action"],
                                "signature": e["signature"],
                                "détail": e["détail"]})
    couv: dict = {}
    for d in dossiers:
        for act, dd in d["couverture"].items():
            g = couv.setdefault(act, {"tirés": 0, "acceptés": 0, "refusés": 0})
            for k in g:
                g[k] += dd[k]
    duree = time.time() - t0
    print(f"[campagne {a.cible} graine {a.graine}] traces {a.debut}..{a.fin - 1}"
          f" : {len(dossiers)} en {duree:.1f} s"
          f" ({duree / max(1, len(dossiers)) * 1000:.0f} ms/trace),"
          f" {n_ec} écart(s)")
    for act in sorted(couv):
        d = couv[act]
        print(f"  {act:26s} tirés={d['tirés']:>6} acceptés={d['acceptés']:>6}"
              f" refusés={d['refusés']:>6}")
    return 0


def _lire_csv(chemin):
    return {int(r["trace"]): r for r in csv.DictReader(
        open(chemin, encoding="utf-8"))}


def cmd_comparer(a):
    """Le rejeu contre la campagne consignée (ou contre la mienne)."""
    mine = _lire_csv(a.mineur)
    consigne = {}
    for r in csv.DictReader(open(a.consigne, encoding="utf-8")):
        t = int(r["trace"])
        if t not in consigne:        # la première occurrence fait foi
            consigne[t] = r
    stables = divergents = 0
    manquants = 0
    for t, r in sorted(mine.items()):
        o = consigne.get(t)
        if o is None:
            manquants += 1
            continue
        if o["digest"] == r["digest"] and o["fin"] == r["fin"]:
            stables += 1
        else:
            divergents += 1
            if a.verbose:
                print(f"  DIVERGENCE trace {t}")
    print(f"[comparer] {stables} stables, {divergents} divergentes"
          f" (sur {len(mine)}), {manquants} absentes du consigné")
    return 0 if divergents == 0 and manquants == 0 else 1


def cmd_diff_extension(a):
    """La sonde d'extension : le diff AVANT/APRÈS doit être EXACTEMENT la
    classe divergente et rien d'autre."""
    avant = _lire_csv(a.avant)
    apres = _lire_csv(a.apres)
    identiques = divergees = 0
    ensemble_div = set()
    for t in sorted(avant):
        if t not in apres:
            print(f"  trace {t} absente de l'après")
            continue
        if avant[t]["digest"] == apres[t]["digest"]:
            identiques += 1
        else:
            divergees += 1
            ensemble_div.add(t)
    traces_ecarts = set()
    if a.ecarts:
        for r in csv.DictReader(open(a.ecarts, encoding="utf-8")):
            traces_ecarts.add(int(r["trace"]))
    concorde = ensemble_div == traces_ecarts if traces_ecarts else None
    print(f"[diff-extension] {identiques} identiques, {divergees} divergées"
          f" — l'ensemble divergé == les traces à écarts d'avant :"
          f" {'OUI' if concorde else ('NON' if concorde is False else 'n/a')}")
    return 0 if (divergees > 0 and concorde) else (1 if divergees else 0)


def cmd_shrink(a):
    """La réduction ddmin (glouton) de chaque trace à écarts — le minimum
    archivé PAR TRACE."""
    global _CIBLE, _GRAINE, _BASE
    _CIBLE = charger_cible(a.cible, a.modele)
    _GRAINE = a.graine
    _BASE = pathlib.Path(a.zone)
    _BASE.mkdir(parents=True, exist_ok=True)
    # les actions et signatures lues du JOURNAL de génération
    journal = {}
    for ligne in open(a.journal, encoding="utf-8").read().splitlines():
        if ligne:
            rec = json.loads(ligne)
            if rec["signatures"]:
                journal[rec["trace"]] = rec
    taches = []
    vus = set()
    for t, rec in sorted(journal.items()):
        cle = tuple(rec["signatures"])
        if (t, cle) in vus:
            continue
        vus.add((t, cle))
        taches.append((t, rec["actions"],
                       _CIBLE.cle_classe(rec["signatures"][0])))
    print(f"[shrink] {len(taches)} trace(s) à écarts à réduire")
    if a.parallel > 1:
        ctx = multiprocessing.get_context("fork")
        with ctx.Pool(a.parallel) as pool:
            resultats = pool.map(_tache_shrink, taches, chunksize=4)
    else:
        resultats = [_tache_shrink(t) for t in taches]
    with open(a.sortie, "w", encoding="utf-8") as f:
        json.dump(resultats, f, ensure_ascii=False, indent=1)
    n_red = sum(1 for r in resultats if r["réduite"])
    from collections import Counter
    c = Counter(tuple(r["minimale"]) for r in resultats)
    print(f"[shrink] {n_red}/{len(resultats)} réduites → {a.sortie}")
    for k, v in c.most_common(8):
        print(f"  {v:>4} × {list(k)}")
    return 0


def cmd_couverture(a):
    """Les comptes de couverture LUS DES JOURNAUX de génération — chaque
    règle, acceptée ET refusée, et les chemins de refus nommés."""
    couv: dict = {}
    chemins: dict = {}
    fins = {}
    n = 0
    for ligne in open(a.journal, encoding="utf-8").read().splitlines():
        if not ligne:
            continue
        rec = json.loads(ligne)
        n += 1
        fins[rec["fin"]] = fins.get(rec["fin"], 0) + 1
        for p in rec["pas"]:
            g = couv.setdefault(p["action"],
                                {"tirés": 0, "acceptés": 0, "refusés": 0})
            g["tirés"] += 1
            g["acceptés" if p["accepté"] else "refusés"] += 1
        for l in rec["journal"]:
            act, _, verdict = l.partition(":")
            chemins[f"{act}:{verdict}"] = chemins.get(f"{act}:{verdict}", 0) + 1
    print(f"[couverture] {n} traces lues du journal {a.journal}")
    print("  fins:", fins)
    for act in sorted(couv):
        d = couv[act]
        print(f"  {act:26s} tirés={d['tirés']:>6} acceptés={d['acceptés']:>6}"
              f" refusés={d['refusés']:>6}")
    print("  LA DISTRIBUTION DES VERDICTS (les chemins de refus compris) :")
    for k in sorted(chemins):
        print(f"    {k:46s} × {chemins[k]}")
    return 0


def cmd_condense(a):
    """Le condensé global (sha256 des condensés, l'ordre des traces)."""
    h = hashlib.sha256()
    n = 0
    for r in csv.DictReader(open(a.csv, encoding="utf-8")):
        h.update(r["digest"].encode())
        n += 1
    print(f"[condense] {a.csv} : {n} traces, sha256 {h.hexdigest()}")
    return 0


def cmd_rejouer(a):
    """Le rejeu à graine identique : condensés bit-identiques (le geste 6)."""
    return cmd_comparer(a)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("campagne")
    p.add_argument("--cible", default="cible_cf3")
    p.add_argument("--modele", required=True,
                   help="le chemin du module de machine abstraite")
    p.add_argument("--graine", type=int, default=20261112)
    p.add_argument("--debut", type=int, default=0)
    p.add_argument("--fin", type=int, default=10000)
    p.add_argument("--sortie", required=True)
    p.add_argument("--journal", required=True)
    p.add_argument("--ecarts", required=True)
    p.add_argument("--zone", default=str(ICI / "pbt_zone"))
    p.add_argument("--parallel", type=int, default=1)
    p.set_defaults(fn=cmd_campagne)

    p = sub.add_parser("comparer")
    p.add_argument("--mineur", required=True)
    p.add_argument("--consigne", required=True)
    p.add_argument("--verbose", action="store_true")
    p.set_defaults(fn=cmd_comparer)

    p = sub.add_parser("diff-extension")
    p.add_argument("--avant", required=True)
    p.add_argument("--apres", required=True)
    p.add_argument("--ecarts", default="")
    p.set_defaults(fn=cmd_diff_extension)

    p = sub.add_parser("shrink")
    p.add_argument("--cible", default="cible_cf3")
    p.add_argument("--modele", required=True)
    p.add_argument("--graine", type=int, default=20261112)
    p.add_argument("--journal", required=True)
    p.add_argument("--sortie", required=True)
    p.add_argument("--zone", default=str(ICI / "pbt_zone"))
    p.add_argument("--parallel", type=int, default=1)
    p.set_defaults(fn=cmd_shrink)

    p = sub.add_parser("couverture")
    p.add_argument("--journal", required=True)
    p.set_defaults(fn=cmd_couverture)

    p = sub.add_parser("condense")
    p.add_argument("--csv", required=True)
    p.set_defaults(fn=cmd_condense)

    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
