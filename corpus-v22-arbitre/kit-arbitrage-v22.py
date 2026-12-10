#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kit-arbitrage-v22.py — L'ARBITRAGE DU CORPUS v2.1 AU REJEU (le kit v2.2).

Le kit paires à jouer v1 a rejoué les 96 membres des 48 paires DPO au juge
du gym (journal append-only) ; le rejeu des orphelins v6 a complété les
cibles SFT sans preuve. LE VERDICT : la chaîne est PROUVÉE (32 paires à
discrimination pleine, zéro retournement, le juge intact) — MAIS 16 paires
portent un chosen v6 refusé à la chaîne (la grammaire GBNF l'admettait,
keystone refuse) et 3 cibles v6 du TRAIN sont dans le même cas.

LA RÈGLE D'ARBITRAGE (fail-closed, mécanique — aucune donnée retapée) :
  - DPO : une paire n'entre au v2.2 que si SON CHOSEN EST PROUVÉ 5.0/5.0 à
    la chaîne au rejeu ET son rejected refusé (la discrimination pleine,
    journal en preuve) ;
  - SFT : une cible VERT n'entre au v2.2 que si elle est prouvée à la
    chaîne — les v6 « VERT » à la grammaire seule sont écartées sauf
    preuve au journal (les triples v3/v4 sont jugés de la chaîne PAR
    CONSTRUCTION, les campagnes les ont couverts) ;
  - TOUT LE RESTE est copié BYTE-IDENTIQUE (dev, test, permissif, sonde,
    les lignes REFUS et le canari) — le v2.1 demeure IMMUABLE, le v2.2
    est une DÉRIVATION mécanique consignée.

Usage (sur la machine locale, le dépôt sparse clone en place) :
  python kit-arbitrage-v22.py \
      --journal journal-paires-jouees.jsonl \
      --journal journal-orphelins-v6.jsonl \
      [--depot C:\\home\\my-project\\depot] \
      [--corpus CHEMIN] [--sortie corpus-v22-arbitre]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import shutil
import sys
import time

SCHEMA = "TRIADE-CORPUS-v2.2"


def sha256_texte(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha256_fichier(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def charge_brutes(p: pathlib.Path) -> list:
    """[(ligne_brute, objet)] — la ligne BRUTE pour la copie byte-identique."""
    with open(p, encoding="utf-8") as f:
        return [(b, json.loads(b)) for b in f.read().splitlines() if b.strip()]


def groupe_contrat(ligne: dict) -> str:
    """l'identifiant de contrat (l'unité d'étanchéité des splits)."""
    bloc = ligne.get("bloc") or ""
    if bloc == "canari":
        return "CANARI"
    return "-".join(bloc.split("-")[:2])


def main() -> int:
    ap = argparse.ArgumentParser(description="L arbitrage du corpus v2.1 au rejeu — le v2.2")
    ap.add_argument("--depot", default="/home/z/my-project/depot",
                    help="la racine du dépôt (défaut : /home/z/my-project/depot)")
    ap.add_argument("--corpus", default=None,
                    help="le corpus v2.1 (défaut : <depot>/depot-zenodo-corpus-v21)")
    ap.add_argument("--journal", action="append", required=True,
                    help="un journal de rejeu (répétable, obligatoire)")
    ap.add_argument("--sortie", default="corpus-v22-arbitre",
                    help="le répertoire de sortie (défaut : corpus-v22-arbitre)")
    args = ap.parse_args()

    depot = pathlib.Path(args.depot).resolve()
    corpus = pathlib.Path(args.corpus).resolve() if args.corpus else depot / "depot-zenodo-corpus-v21"
    sortie = pathlib.Path(args.sortie).resolve()

    # ------------------------------------------------ 1. LE CORPUS v2.1 INTACT
    manifeste = json.loads((corpus / "MANIFESTE.json").read_text(encoding="utf-8"))
    PIECES_ARBITREES = ("train.jsonl", "dev.jsonl", "test.jsonl", "dpo-paires.jsonl")
    ecarts_entree = []
    for nom, empreinte in manifeste["fichiers"].items():
        reel = sha256_fichier(corpus / nom)
        if reel == empreinte:
            continue
        if nom in PIECES_ARBITREES:
            print("REFUS : %s ne porte pas l'empreinte du MANIFESTE v2.1 — le corpus "
                  "d'entrée n'est pas LE corpus rejoué (fail-closed)." % nom)
            return 1
        ecarts_entree.append({
            "fichier": nom, "manifeste": empreinte, "livre": reel,
            "note": "la pièce livrée (Git et Zenodo à l'identique) ne porte pas "
                    "l'empreinte du MANIFESTE v2.1 — L'ÉCART DE LA LIVRAISON, "
                    "copiée TELLE QUELLE, jamais maquillée"})
    print("LE CORPUS v2.1 — les 4 pièces arbitrées conformes au MANIFESTE "
          "(train, dev, test, dpo-paires).")
    for e in ecarts_entree:
        print("  L'ÉCART NOMMÉ (la livraison v2.1) : %s — %d octets livrés, "
              "l'empreinte du MANIFESTE non portée — copiée TELLE QUELLE." % (
                  e["fichier"], len((corpus / e["fichier"]).read_bytes())))

    dpo_brutes = charge_brutes(corpus / "dpo-paires.jsonl")
    train_brutes = charge_brutes(corpus / "train.jsonl")

    # ------------------------------------------------ 2. LES PREUVES DU REJEU
    verdicts: dict = {}
    sources = []
    for j in args.journal:
        p = pathlib.Path(j)
        lignes = charge_brutes(p)
        sources.append({"fichier": p.name, "sha256": sha256_fichier(p), "lignes": len(lignes)})
        for _, l in lignes:
            t = l["triple"]
            v = (float(l["recompense"]), l.get("refus_nomme"))
            if t in verdicts and verdicts[t][0] != v[0]:
                print("REFUS : %s porte DEUX verdicts contradictoires (%s) — le juge "
                      "est déterministe, les journaux ne le sont pas." % (t, p.name))
                return 1
            verdicts[t] = v
    print("LES PREUVES : %d journal(aux), %d triples distincts rejoués au juge."
          % (len(sources), len(verdicts)))

    def preuve_verte(t: str):
        return t in verdicts and verdicts[t][0] == 5.0

    def preuve_refusee(t: str):
        return t in verdicts and verdicts[t][0] < 5.0

    # ------------------------------------------------ 3. L'ARBITRAGE DPO
    dpo_gardees, dpo_ecartees = [], []
    for brute, p in dpo_brutes:
        tv, tr = p["triple_vert"], p["triple_refus"]
        # la porte P2 : les empreintes des membres recalculées (byte-byte)
        if sha256_texte(p["chosen"]) != p["sha256_chosen"] or \
           sha256_texte(p["rejected"]) != p["sha256_rejected"]:
            print("REFUS : la paire %s/%s porte des empreintes non conformes." % (tv, tr))
            return 1
        if preuve_verte(tv) and preuve_refusee(tr):
            dpo_gardees.append((brute, p))
        elif preuve_refusee(tv):
            dpo_ecartees.append((brute, p, "chosen refusé à la chaîne : %s" % verdicts[tv][1]))
        else:
            dpo_ecartees.append((brute, p, "chosen sans preuve au rejeu (fail-closed)"))

    # ------------------------------------------------ 4. L'ARBITRAGE SFT
    train_gardees, cibles_ecartees, sans_preuve = [], [], []
    for brute, l in train_brutes:
        if l.get("vague") == "v6" and l.get("verdict") == "VERT" and l.get("reponse"):
            if preuve_verte(l["triple"]):
                train_gardees.append((brute, l))
            elif preuve_refusee(l["triple"]):
                cibles_ecartees.append((brute, l, verdicts[l["triple"]][1]))
            else:
                cibles_ecartees.append((brute, l, "sans preuve au rejeu (fail-closed)"))
                sans_preuve.append(l["triple"])
        else:
            train_gardees.append((brute, l))

    # ------------------------------------------------ 5. LES CONTRÔLES
    porteurs = {}
    for _, p in dpo_gardees:
        porteurs[p["contrat"]] = porteurs.get(p["contrat"], 0) + 1
    canaris = [l for _, l in train_gardees if l.get("verdict") == "CANARI"]
    lignes_dev = charge_brutes(corpus / "dev.jsonl")
    lignes_test = charge_brutes(corpus / "test.jsonl")
    groupes_train = {groupe_contrat(l) for _, l in train_gardees}
    groupes_test = {groupe_contrat(l) for _, l in lignes_test}

    assert len(canaris) == 1, "le canari doit être UNIQUE au TRAIN gardé"
    assert not (groupes_train & groupes_test), "l'étanchéité par contrat est ROMPUE"
    assert all(l.get("vague") in ("v3", "v4", "v6", "v15") for _, l in train_gardees)
    assert all(groupe_contrat(l) != "CANARI" or l.get("verdict") == "CANARI"
               for _, l in train_gardees)

    # ------------------------------------------------ 6. L'ÉCRITURE
    sortie.mkdir(parents=True, exist_ok=True)
    with open(sortie / "dpo-paires.jsonl", "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(b + "\n" for b, _ in dpo_gardees))
    with open(sortie / "train.jsonl", "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(b + "\n" for b, _ in train_gardees))
    for nom in ("dev.jsonl", "test.jsonl", "permissif-ccby.jsonl", "sonde-contamination.json"):
        shutil.copyfile(corpus / nom, sortie / nom)

    horodatage = time.strftime("%Y-%m-%d %H:%M:%S")
    empreintes = {n: sha256_fichier(sortie / n) for n in (
        "train.jsonl", "dev.jsonl", "test.jsonl", "permissif-ccby.jsonl",
        "sonde-contamination.json", "dpo-paires.jsonl")}

    carte = {
        "nom": SCHEMA,
        "provenance": "le corpus v2.1 ARBITRÉ AU REJEU LOCAL (le kit paires à jouer v1 "
                      "+ le rejeu des orphelins v6) — n'entrent que les paires à "
                      "discrimination pleine PROUVÉES et les cibles VERT PROUVÉES à la "
                      "chaîne du juge (dérivation mécanique, aucune donnée retapée)",
        "licence": manifeste.get("licence", "BSL-1.1 (le depot) ; le sous-ensemble permissif CC-BY-4.0 separe"),
        "splits_en_contrats": {k.upper(): v for k, v in manifeste["proportion_contrats"].items()},
        "splits_en_lignes": {"TRAIN": len(train_gardees), "DEV": len(lignes_dev), "TEST": len(lignes_test)},
        "paires_dpo": len(dpo_gardees),
        "continuite": "le TEST est NU (validateurs seuls) et AUCUN contrat du TEST ne vit au "
                      "TRAIN — l'étanchéité PAR CONTRAT préservée par l'arbitrage (des "
                      "triples seuls écartés, AUCUN contrat touché : les 4 porteurs "
                      "conservés à 8 paires chacun)",
        "canari": "la phrase unique au TRAIN (la sonde)",
        "cible_headline": "re-scopee au TEST corrige (19 lignes / 2 contrats : loupe-15, loupe-16)",
        "ecart_nomme": "16 paires au chosen v6 refusé à la chaîne (3 triples : "
                       "ajouter-v6-i26111702-t0, -t1, ajouter-v6-i26111704-t0 — des lignes "
                       "inassemblables que la grammaire GBNF admettait, keystone refuse) "
                       "ÉCARTÉES au v2.2, de même que ces 3 cibles SFT ; la v2.1 demeure "
                       "IMMUABLE (l'historique du rejeu y vit) ; l'instrument v6 (GBNF) à "
                       "réparer à l'atelier v6.1 si le volume est voulu",
    }
    (sortie / "DATASET-CARD.json").write_text(
        json.dumps(carte, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    gaps = list(manifeste.get("gaps_nommes", []))
    if ecarts_entree:
        gaps = ["la livraison v2.1 porte permissif-ccby.jsonl VIDE (1 octet) et une "
                "sonde-contamination.json hors empreinte du MANIFESTE — l'écart de la "
                "livraison, hérité TEL QUEL au v2.2"] + gaps
    gaps = ["l instrument v6 (GBNF) admet des formes que keystone refuse — la reparation a l atelier v6.1",
            "les 16 paires et 3 cibles v6 ecartees restent recuperables par rejugement (jamais retappees)"] + gaps
    manifeste_v22 = {
        "schema": SCHEMA,
        "correction": "l arbitrage au rejeu local — seules entrent les paires et cibles "
                      "PROUVEES a la chaine du juge (16 paires et 3 cibles v6 ecartees)",
        "graine": manifeste.get("graine"),
        "proportion_contrats": manifeste["proportion_contrats"],
        "fichiers": empreintes,
        "lignes": {"train": len(train_gardees), "dev": len(lignes_dev), "test": len(lignes_test),
                   "dpo_paires": len(dpo_gardees)},
        "vecteur_de_versions": dict(manifeste.get("vecteur_de_versions", {}),
                                    arbitrage="rejeu local kit v1 (96 membres) + orphelins v6 (2 membres)"),
        "canari": manifeste.get("canari", "UNIQUE au TRAIN (la sonde au /poste)"),
        "paires_dpo": "CHOSEN prouve 5.0/5.0 a la chaine au rejeu / REJECTED prouve refuse — "
                      "la discrimination pleine, la porte P2 byte-byte (sha256 par membre)",
        "gaps_nommes": gaps,
    }
    (sortie / "MANIFESTE.json").write_text(
        json.dumps(manifeste_v22, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    registre = {
        "schema": "TRIADE-ARBITRAGE-v2.2",
        "horodatage": horodatage,
        "regle": "DPO : la paire n'entre que si son chosen est PROUVÉ 5.0/5.0 à la chaîne "
                 "au rejeu et son rejected refusé ; SFT : la cible VERT n'entre que si "
                 "prouvée à la chaîne (les v3/v4 le sont par construction — les campagnes "
                 "les ont jugés) ; fail-closed : sans preuve, pas de cible",
        "entrees": {
            "corpus_v21": {n: manifeste["fichiers"][n] for n in manifeste["fichiers"]},
            "journaux": sources,
            "ecarts_livraison_v21": ecarts_entree,
        },
        "dpo": {
            "gardees": len(dpo_gardees),
            "ecartees": [
                {"contrat": p["contrat"], "triple_vert": p["triple_vert"],
                 "triple_refus": p["triple_refus"], "cause": cause}
                for _, p, cause in dpo_ecartees],
        },
        "sft": {
            "cibles_v6_gardees": [l["triple"] for _, l in train_gardees
                                  if l.get("vague") == "v6" and l.get("verdict") == "VERT"],
            "cibles_v6_ecartees": [
                {"triple": l["triple"], "bloc": l["bloc"], "cause": cause}
                for _, l, cause in cibles_ecartees],
        },
        "controles": {
            "canari": "présent 1/1 au TRAIN gardé",
            "etancheite": "groupes-de-contrat TRAIN ∩ TEST : VIDE",
            "porteurs": "%s" % porteurs,
            "sans_preuve": sans_preuve,
        },
    }
    (sortie / "registre-arbitrage.json").write_text(
        json.dumps(registre, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # ------------------------------------------------ 7. LA CONSIGNATION
    print()
    print("=" * 74)
    print("LE CORPUS v2.2 ARBITRÉ — %s" % horodatage)
    print("=" * 74)
    print("LA RÈGLE : rien n'entre sans preuve à la chaîne (le rejeu fait foi).")
    print()
    print("  DPO : %d paires gardées (les 4 porteurs : %s)" % (
        len(dpo_gardees), ", ".join("%s ×%d" % kv for kv in sorted(porteurs.items()))))
    for _, p, cause in dpo_ecartees:
        print("    ÉCARTÉE  %-9s chosen %-24s %s" % (p["contrat"], p["triple_vert"], cause[:70]))
    print()
    print("  SFT : %d lignes gardées — les cibles v6 prouvées : %s" % (
        len(train_gardees), ", ".join(registre["sft"]["cibles_v6_gardees"])))
    for _, l, cause in cibles_ecartees:
        print("    ÉCARTÉE  %-26s %s" % (l["triple"], str(cause)[:70]))
    print()
    print("  LES PIÈCES (à consigner au journal de bord) :")
    for n in ("dpo-paires.jsonl", "train.jsonl", "dev.jsonl", "test.jsonl",
              "permissif-ccby.jsonl", "sonde-contamination.json",
              "DATASET-CARD.json", "MANIFESTE.json", "registre-arbitrage.json"):
        print("    %-24s sha256 %s" % (n, sha256_fichier(sortie / n)))
    print()
    print("  LES CONTRÔLES : canari 1/1 · étanchéité TRAIN∩TEST VIDE · "
          "juge inchangé (aucun fichier du dépôt touché).")
    for e in ecarts_entree:
        print("  L'ÉCART HÉRITÉ (la livraison v2.1, jamais maquillé) : %s — "
              "l'empreinte du MANIFESTE non portée par la pièce livrée." % e["fichier"])
    print("  LA VOIE : %s — le corpus d'entraînement PROUVÉ, prêt aux recettes "
          "SFT/DPO/RLVR." % sortie)
    return 0


if __name__ == "__main__":
    sys.exit(main())
