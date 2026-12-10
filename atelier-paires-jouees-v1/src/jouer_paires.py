#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""jouer_paires.py — LE KIT PAIRES À JOUER (TRIADE, v1 — le rejeu local des
paires DPO v2.1 au juge du gym).

CE QUE CE KIT EST : l'automate du geste « jouer les paires » — les 48 paires
DPO scellées du corpus TRIADE-CORPUS v2.1 (depot-zenodo-corpus-v21/
dpo-paires.jsonl) rejouées AU JUGE du gym (atelier-gym-3x9cf4e5d) sur VOTRE
machine : pour chaque paire, les DEUX membres (la notation CHOSEN verte, la
notation REJECTED refusée) passent la chaîne complète — syntaxe, expansion,
round-trip keystone/capstone, oracle, mutation — et le rapport consigne la
discrimination. Aucun LLM, aucun GPU, aucun compte : le juge est
déterministe, le coût DOMINE au CPU (la recette RLVR du corpus).

CE QUE CE KIT N'EST PAS : il n'entraîne rien, ne mesure aucun modèle, ne
touche aucun scellé du dépôt (LECTURE SEULE — la garde JUGE-INTACT le prouve
avant/après) et ne décide rien à votre place.

LES GESTES AUTOMATISÉS (l'ordre est la loi) :
  1. LA ROUTE DES PIÈCES — le dépôt attendu par le gym reconstitué.
     Windows : C:\\home\\my-project\\depot (le chemin ancré du gym, épinglé
     au lecteur C:) ; WSL/Linux : /home/z/my-project/depot (natif). Le
     clonage éparse du dépôt canonique GitHub (PUBLIC — aucun jeton requis) ;
     le repli sans git : le téléchargement brut des mêmes pièces.
  2. LES DÉPENDANCES — keystone-engine + capstone (les wheels Windows
     existent : pip les trouve seul).
  3. LE JUGE AVANT — les empreintes sha256 des sept pièces du juge
     consignées (JUGE-INTACT, la garde du protocole RL).
  4. LA PORTE P2 — chaque paire recoupée byte-byte contre le corpus
     (sha256 par membre, verdicts VERT/REFUS, le même contrat) : une paire
     mutée est REFUSÉE (l'anti-hacking du protocole).
  5. LE JEU — les 96 membres joués au juge, la récompense typée par niveau
     consignée au journal append-only (journal-paires-jouees.jsonl).
  6. LES GARDES — le canari jamais joué ; la discrimination (chosen >
     rejected à CHAQUE paire) ; le juge INTACT après.
  7. LE RAPPORT — rapport-paires-jouees.txt, auto-portant, à consigner.

LE REFUS EST NOMMÉ : chaque écart imprime sa cause et sort 1 — jamais un
crash muet. Le code 0 est le verdict VERT (toutes les portes tenues).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import pathlib
import platform
import re
import shutil
import subprocess
import sys
import time
import urllib.request

# ----------------------------------------------------------- LA CARTE -------
REPO_URL = "https://github.com/alexisfrlopez-debug/triade.git"
BRANCHE = "main"

# Le chemin ANCRÉ, codé dans triade_gym.py et campagne_v4.py :
#   REPO = pathlib.Path("/home/z/my-project/depot")
# Sous Windows, un chemin ancré sans lettre de lecteur résout CONTRE LE
# LECTEUR COURANT — le kit épingle donc un lecteur (C: d'abord) et y
# demeure (os.chdir) pendant tout le run : le gym voit alors exactement
# le dépôt attendu, identique au Colab.
REPO_ATTENDU = pathlib.PurePosixPath("/home/z/my-project/depot")

ATELIERS = [
    "atelier-gym-3x9cf4e5d",          # le gym (la récompense typée)
    "atelier-ajouter-v4-842vqyy1k",   # campagne_v4 (le prompt, les leviers)
    "atelier-ajouter-v3-5nwnwoceo",   # client_v3 (les validateurs de formes)
    "atelier-ajouter-v2-pgodgk35l",   # client_v2 (le dictionnaire, l'assemblage)
    "atelier-gabarits-o5apue194",     # client_gabarits (les gabarits scellés)
    "atelier-opt05-pe6iv71fj",        # client_hunks v1/v2 (le round-trip)
    "atelier-fenetre-mqf258e4l",      # la fenêtre (référencée par v2/v3)
    "atelier-localiser-5gfx6pwkj",    # verites-terrain.json (les slots RVA)
    "atelier-corpus-2i7iy3xmg",       # le corpus v2 (les splits scellés)
    "depot-zenodo-corpus-v21",        # le corpus v2.1 + LES 48 PAIRES
    "loupe",                          # notation/ + I/ (les données du dépôt)
]

JUGE = [  # la chaîne du juge — les empreintes JUGE-INTACT
    "atelier-gym-3x9cf4e5d/triade_gym.py",
    "atelier-ajouter-v4-842vqyy1k/campagne_v4.py",
    "atelier-ajouter-v3-5nwnwoceo/client_v3.py",
    "atelier-ajouter-v2-pgodgk35l/client_v2.py",
    "atelier-gabarits-o5apue194/client_gabarits.py",
    "atelier-opt05-pe6iv71fj/client_hunks.py",
    "atelier-opt05-pe6iv71fj/client_hunks_v2.py",
]

DONNEES = [  # les pièces de données recoupées au rapport
    "depot-zenodo-corpus-v21/dpo-paires.jsonl",
    "depot-zenodo-corpus-v21/train.jsonl",
    "depot-zenodo-corpus-v21/DATASET-CARD.json",
]

# LES INSTRUMENTS DU CORPUS v2.1 (la généalogie des verdicts, mécanique —
# le champ « vague » de chaque enregistrement) : v3/v4 = LA CHAÎNE
# D'ASSEMBLAGE (le juge du gym la rejoue à l'identique — un chosen v3/v4
# VERT DOIT atteindre la récompense pleine au rejeu) ; v6 = L'INSTRUMENT
# GRAMMAIRE (le validateur GBNF de l'atelier 0J7YWZA2H — « la campagne v6
# N'EST PAS courue » : un chosen v6 « VERT » l'est À LA GRAMMAIRE, pas à
# l'assemblage). Le rejeu à la chaîne peut donc refuser un chosen v6
# (des lignes inassemblables : l'immédiat non signé, le mov r64/r/m8) —
# L'ÉCART D'INSTRUMENT, nommé jamais maquillé : une donnée du rejeu,
# pas une panne de la chaîne.
VAGUES_CHAINE = ("v3", "v4")

ICI = pathlib.Path(__file__).resolve().parent
JOURNAL = ICI / "journal-paires-jouees.jsonl"
RAPPORT = ICI / "rapport-paires-jouees.txt"

RE_CONTRAT = re.compile(r"^(loupe-\d+|tls13-\d+|sys-\d+)\s*·", re.MULTILINE)


def refus(msg, code=1):
    print(f"\n[REFUS NOMMÉ] {msg}")
    sys.exit(code)


def sha_fichier(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def sha_texte(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def contrat_id(enreg):
    m = RE_CONTRAT.search(enreg.get("contrat", ""))
    if m:
        return m.group(1)
    m = re.match(r"^((?:loupe|tls13|sys)-\d+)", enreg.get("bloc", ""))
    return m.group(1) if m else None


# ------------------------------------------------- LA ROUTE DES PIÈCES ------
def resoudre_depot():
    """Le dépôt au chemin ANCRÉ du gym — Windows : épingler un lecteur ;
    POSIX : le chemin natif (sudo pour créer /home/z si besoin, WSL)."""
    if os.name == "nt":
        lecteurs = ["C:\\"]
        ancre_kit = pathlib.Path(__file__).resolve().anchor
        if ancre_kit and ancre_kit not in lecteurs:
            lecteurs.append(ancre_kit)
        lecteurs += ["D:\\", "E:\\"]
        for racine in lecteurs:
            depot = pathlib.Path(racine, "home", "my-project", "depot")
            try:
                depot.parent.mkdir(parents=True, exist_ok=True)
                sonde = depot.parent / ".sonde-triade"
                sonde.write_text("ok", encoding="ascii")
                sonde.unlink()
                return depot, pathlib.Path(racine)
            except OSError:
                continue
        refus("aucun lecteur inscriptible pour "
              + str(REPO_ATTENDU).replace("/", "\\")
              + " — créez C:\\home\\my-project\\depot à la main puis relancez.")
    depot = pathlib.Path("/home/z/my-project/depot")
    try:
        depot.mkdir(parents=True, exist_ok=True)
    except PermissionError:
        print("  [route] /home/z requiert sudo (WSL) — création ponctuelle…")
        try:
            subprocess.run(["sudo", "mkdir", "-p", "/home/z/my-project"],
                           check=True)
            subprocess.run(["sudo", "chown", "-R", str(os.getuid()),
                            "/home/z"], check=True)
            depot.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            refus(f"la création de /home/z/my-project a échoué ({e}) — "
                  "créez-la à la main (sudo mkdir -p /home/z/my-project && "
                  "sudo chown -R $USER /home/z) puis relancez.")
    return depot, None


def cloner_eparse(depot):
    """Le clonage éparse du dépôt canonique — public, aucun jeton requis.
    core.autocrlf=false : les octets du dépôt demeurent LES octets (les
    empreintes sha256 restent comparables au Colab)."""
    print(f"  [route] clonage éparse de {REPO_URL} (~250 pièces, un instant)…")
    if not shutil.which("git"):
        return None
    r = subprocess.run(
        ["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse",
         "-c", "core.autocrlf=false", "-b", BRANCHE, REPO_URL, str(depot)],
        capture_output=True, text=True)
    if r.returncode != 0:
        print(f"  [route] git clone échoué : {r.stderr.strip()[:160]}")
        return None
    r = subprocess.run(
        ["git", "-C", str(depot), "sparse-checkout", "set"] + ATELIERS,
        capture_output=True, text=True)
    if r.returncode != 0:
        print(f"  [route] sparse-checkout échoué : {r.stderr.strip()[:160]}")
        shutil.rmtree(depot, ignore_errors=True)
        return None
    sha = subprocess.run(["git", "-C", str(depot), "rev-parse", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    return f"git sparse clone, commit {sha[:12]}"


def telecharger_brut(depot):
    """LE REPLI SANS GIT : l'arbre du dépôt par l'API GitHub, les pièces
    par raw.githubusercontent — les MÊMES octets, aucune autre différence."""
    print("  [route] le repli sans git : téléchargement brut des pièces…")
    api = ("https://api.github.com/repos/alexisfrlopez-debug/triade/"
           f"git/trees/{BRANCHE}?recursive=1")
    with urllib.request.urlopen(
            urllib.request.Request(api, headers={"User-Agent": "triade-kit"}),
            timeout=120) as f:
        arbre = json.loads(f.read().decode())
    if arbre.get("truncated"):
        refus("l'arbre GitHub est tronqué — installez git et relancez.")
    prefixes = tuple(a + "/" for a in ATELIERS)
    blobs = [e["path"] for e in arbre["tree"]
             if e["type"] == "blob" and e["path"].startswith(prefixes)]
    print(f"  [route] {len(blobs)} pièces à télécharger…")
    for i, chemin in enumerate(blobs, 1):
        url = ("https://raw.githubusercontent.com/alexisfrlopez-debug/"
               f"triade/{BRANCHE}/{chemin}")
        dest = depot / chemin
        dest.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(
                urllib.request.Request(url,
                                       headers={"User-Agent": "triade-kit"}),
                timeout=120) as f:
            dest.write_bytes(f.read())
        if i % 50 == 0:
            print(f"    … {i}/{len(blobs)}")
    return (f"téléchargement brut (sans git), arbre {BRANCHE} au "
            + time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()))


def assurer_depot(depot):
    """Le dépôt en place est repris TEL QUEL (lecture seule, aucun geste
    caché) ; absent, il est reconstitué (git, puis le repli brut)."""
    temoin = depot / "atelier-gym-3x9cf4e5d" / "triade_gym.py"
    if temoin.exists():
        print(f"  [route] le dépôt est EN PLACE — repris tel quel : {depot}")
        sha = ""
        if shutil.which("git") and (depot / ".git").exists():
            sha = subprocess.run(
                ["git", "-C", str(depot), "rev-parse", "HEAD"],
                capture_output=True, text=True).stdout.strip()
        return (f"dépôt en place (commit {sha[:12]})" if sha
                else "dépôt en place (reprise, sans git)")
    genealogie = cloner_eparse(depot)
    if genealogie is None or not temoin.exists():
        shutil.rmtree(depot, ignore_errors=True)
        depot.mkdir(parents=True, exist_ok=True)
        genealogie = telecharger_brut(depot)
    if not temoin.exists():
        refus("le dépôt n'a pu être reconstitué — vérifiez le réseau.")
    return genealogie


def assurer_dependances():
    """keystone (l'assemblage x86-64) + capstone (le désassemblage) — le
    round-trip du juge. Wheels Windows : pip les trouve seul."""
    manquants = [m for m in ("keystone", "capstone")
                 if importlib.util.find_spec(m) is None]
    if not manquants:
        print("  [deps] keystone + capstone : PRÉSENTES")
        return
    paquets = {"keystone": "keystone-engine", "capstone": "capstone"}
    cibles = [paquets[m] for m in manquants]
    if importlib.util.find_spec("pip") is None:
        subprocess.run([sys.executable, "-m", "ensurepip", "--upgrade"],
                       capture_output=True)
    print(f"  [deps] installation de {', '.join(cibles)} (pip)…")
    r = None
    for extra in ([], ["--user"]):
        r = subprocess.run(
            [sys.executable, "-m", "pip", "install"] + extra + cibles,
            capture_output=True, text=True)
        if r.returncode == 0 and all(
                importlib.util.find_spec(m) for m in manquants):
            print(f"  [deps] {', '.join(cibles)} : INSTALLÉES")
            return
    refus("l'installation de keystone-engine/capstone a échoué — "
          f"pip a dit : {(r.stderr if r else '?').strip()[:200]}")


# ------------------------------------------------------ LE JUGE / LE JEU ----
def empreintes(depot, fichiers):
    return {f: sha_fichier(depot / f) for f in fichiers}


def charger(depot):
    src = depot / "depot-zenodo-corpus-v21"
    paires = [json.loads(l) for l in
              (src / "dpo-paires.jsonl").read_text(
                  encoding="utf-8").splitlines() if l.strip()]
    corpus = {}
    for l in (src / "train.jsonl").read_text(encoding="utf-8").splitlines():
        if l.strip():
            d = json.loads(l)
            corpus[d["triple"]] = d
    return paires, corpus


def porte_p2(p, corpus):
    """LA PORTE P2 (l'anti-hacking du protocole) : byte-byte contre le
    corpus, les verdicts, le même contrat — None si VERTE, le refus nommé
    sinon."""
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


def jouer_membre(triade_gym, bloc, logique):
    """Un membre au juge : la récompense typée par niveau + le refus nommé
    au premier niveau refusé."""
    res = triade_gym.episode(bloc, logique)
    refus_nomme = None
    for nom, info in res["niveaux"].items():
        if not info["vert"]:
            refus_nomme = info.get("refus") or nom.upper()
            break
    return res, refus_nomme


# ------------------------------------------------------------- LE RUN -------
def main():
    ap = argparse.ArgumentParser(
        description="LE KIT PAIRES À JOUER — le rejeu des paires DPO v2.1 "
                    "au juge du gym (aucun LLM, aucun GPU).")
    ap.add_argument("--limite", type=int, default=None,
                    help="jouer seulement les N premières paires (essai)")
    ap.add_argument("--sans-git", action="store_true",
                    help="forcer le téléchargement brut (sans git)")
    args = ap.parse_args()

    run_id = time.strftime("%Y%m%d-%H%M%S")
    print("=" * 74)
    print("LE KIT PAIRES À JOUER — TRIADE, le rejeu local des paires DPO v2.1")
    print("au juge du gym : syntaxe -> expansion -> round-trip -> oracle ->")
    print("mutation. Aucun LLM, aucun GPU — le juge DOMINE au CPU.")
    print("=" * 74)
    print(f"LA MACHINE : {platform.system()} {platform.release()} — Python "
          f"{platform.python_version()} — {time.strftime('%Y-%m-%d %H:%M')}")

    # ---- 1. LA ROUTE DES PIÈCES ------------------------------------------
    print("\n[1] LA ROUTE DES PIÈCES")
    depot, racine = resoudre_depot()
    if args.sans_git and not (depot / "atelier-gym-3x9cf4e5d"
                              / "triade_gym.py").exists():
        depot.mkdir(parents=True, exist_ok=True)
        genealogie = telecharger_brut(depot)
    else:
        genealogie = assurer_depot(depot)
    print(f"  [route] {genealogie}")

    # ---- 2. LES DÉPENDANCES ----------------------------------------------
    print("\n[2] LES DÉPENDANCES (le round-trip du juge)")
    assurer_dependances()

    # ---- 3. LE CHEMIN ANCRÉ + L'IMPORT DU GYM -----------------------------
    if racine is not None:
        os.chdir(racine)          # les chemins ancrés du gym résolvent ICI
    for a in ATELIERS[:6]:        # la chaîne d'import, en chemins complets
        sys.path.insert(0, str(depot / a))
    print("\n[3] LE GYM — l'import de la chaîne du juge")
    try:
        import triade_gym
    except Exception as e:
        refus(f"l'import de triade_gym a échoué : {type(e).__name__}: {e}")
    print("  [gym] triade_gym importé — la chaîne v4 -> v3 -> v2 -> gabarits"
          " -> hunks -> keystone/capstone est VIVANTE")

    # ---- 4. LE JUGE AVANT (JUGE-INTACT) ------------------------------------
    print("\n[4] LE JUGE AVANT — les empreintes consignées (JUGE-INTACT)")
    avant = empreintes(depot, JUGE)
    for f, h in avant.items():
        print(f"  {pathlib.Path(f).name:20s} sha256 {h[:16]}…"
              f"  <- consigner au journal de bord")

    # ---- 5. LA MATIÈRE : les paires + le corpus ----------------------------
    print("\n[5] LA MATIÈRE — les paires DPO v2.1 + le corpus TRAIN")
    paires, corpus = charger(depot)
    if args.limite:
        paires = paires[:args.limite]
        print(f"  [matière] ESSAI — seules les {args.limite} premières paires")
    canaris = {t for t, e in corpus.items() if e.get("verdict") == "CANARI"}
    print(f"  [matière] {len(paires)} paires scellées, {len(corpus)} triples "
          f"au TRAIN, {len(canaris)} sonde(s) canari (jamais jouées)")
    emp_donnees = empreintes(depot, DONNEES)

    # ---- 6. LE JEU ----------------------------------------------------------
    print(f"\n[6] LE JEU — {len(paires) * 2} membres au juge "
          "(la récompense typée par niveau)")
    t0 = time.monotonic()
    lignes_journal, stats = [], {
        "porte_verte": 0, "inversions": 0,
        "chaine_total": 0, "chaine_pleine": 0,
        "v6_total": 0, "v6_rejouees_vertes": 0, "v6_refusees": 0,
        "canari_joue": 0, "classes": {}}
    for i, p in enumerate(paires, 1):
        refus_p2 = porte_p2(p, corpus)
        if refus_p2 is None:
            stats["porte_verte"] += 1
        v = corpus.get(p["triple_vert"], {})
        r = corpus.get(p["triple_refus"], {})
        bloc = v.get("bloc", "")
        if (not bloc or bloc == "canari" or p["triple_vert"] in canaris
                or p["triple_refus"] in canaris):
            stats["canari_joue"] += 1
        vch, vrj = v.get("vague"), r.get("vague")
        res_ch, ref_ch = jouer_membre(triade_gym, bloc, p["chosen"])
        res_rj, ref_rj = jouer_membre(triade_gym, bloc, p["rejected"])
        vert_ch = res_ch["recompense_totale"] >= 5.0 and ref_ch is None
        refuse_rj = res_rj["recompense_totale"] < 5.0 and ref_rj is not None
        disc = res_ch["recompense_totale"] > res_rj["recompense_totale"]
        if res_rj["recompense_totale"] >= 5.0:
            stats["inversions"] += 1     # un rejected VERT au jeu : le retournement
        if refuse_rj:
            classe = (ref_rj.split(":")[0] if ref_rj else "?").strip()
            stats["classes"][classe] = stats["classes"].get(classe, 0) + 1
        if vch in VAGUES_CHAINE:
            stats["chaine_total"] += 1
            if vert_ch and refuse_rj and disc:
                stats["chaine_pleine"] += 1
        else:
            stats["v6_total"] += 1
            if vert_ch:
                stats["v6_rejouees_vertes"] += 1
            else:
                stats["v6_refusees"] += 1
        dt = round(time.monotonic() - t0, 2)
        for membre, res, refus_nom, triple, vg in (
                ("chosen", res_ch, ref_ch, p["triple_vert"], vch),
                ("rejected", res_rj, ref_rj, p["triple_refus"], vrj)):
            lignes_journal.append({
                "run": run_id, "paire": i, "contrat": p["contrat"],
                "bloc": bloc, "membre": membre, "triple": triple,
                "vague": vg,
                "porte_p2": "VERTE" if refus_p2 is None else refus_p2,
                "recompense": res["recompense_totale"],
                "niveaux": {k: n["recompense"]
                            for k, n in res["niveaux"].items()},
                "refus_nomme": refus_nom, "horloge_s": dt})
        print(f"  paire {i:2d}/{len(paires)} [{p['contrat']}|{vch}] "
              f"p2 {'VERTE' if refus_p2 is None else refus_p2}"
              f" | chosen {res_ch['recompense_totale']:.0f}/5"
              + (f" ({ref_ch.split(':')[0]})" if ref_ch else "")
              + f" | rejected {res_rj['recompense_totale']:.0f}/5"
              + (f" ({ref_rj.split(':')[0]})" if ref_rj else " (?!"))
    horloge = time.monotonic() - t0

    with open(JOURNAL, "a", encoding="utf-8") as f:
        for l in lignes_journal:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")

    # ---- 7. LE JUGE APRÈS (JUGE-INTACT) ------------------------------------
    print("\n[7] LE JUGE APRÈS — la garde JUGE-INTACT")
    apres = empreintes(depot, JUGE)
    intact = avant == apres
    print("  [garde] le juge " + ("INTACT" if intact else "MODIFIÉ — REFUS")
          + " (les 7 empreintes recoupées après le jeu)")

    # ---- 8. LE VERDICT + LE RAPPORT ----------------------------------------
    n = len(paires)
    portes_ok = stats["porte_verte"] == n
    canari_ok = stats["canari_joue"] == 0
    inversions_ok = stats["inversions"] == 0
    chaine_ok = stats["chaine_pleine"] == stats["chaine_total"]
    vert = all((portes_ok, canari_ok, inversions_ok, chaine_ok, intact))

    lignes = []
    lignes.append("LE RAPPORT — LES PAIRES DPO v2.1 JOUÉES AU JUGE DU GYM")
    lignes.append("(le kit paires à jouer v1 — le rejeu local, aucun LLM)")
    lignes.append("=" * 74)
    lignes.append(f"LA MACHINE : {platform.system()} {platform.release()} — "
                  f"CPython {platform.python_version()} — "
                  + time.strftime("%Y-%m-%d %H:%M"))
    lignes.append(f"LA ROUTE DES PIÈCES : {depot} — {genealogie}")
    lignes.append("LES DÉPENDANCES : keystone-engine + capstone "
                  "(le round-trip du juge)")
    lignes.append("")
    lignes.append("LE JUGE AVANT (JUGE-INTACT — les empreintes à consigner "
                  "au journal de bord) :")
    for f, h in avant.items():
        lignes.append(f"  {pathlib.Path(f).name:20s} sha256 {h}")
    lignes.append("")
    lignes.append(f"LA PORTE P2 (byte-byte contre le corpus v2.1) : "
                  f"{stats['porte_verte']}/{n} paires VERTES — sha256 par "
                  "membre, verdicts VERT/REFUS recoupés, le même contrat")
    lignes.append("")
    lignes.append("LA GÉNÉALOGIE (le champ « vague » de chaque membre — "
                  "trois instruments, jamais confondus) :")
    lignes.append(f"  CHOSEN v3/v4 (LA CHAÎNE D'ASSEMBLAGE) : "
                  f"{stats['chaine_total']} paires — le juge du gym rejoue "
                  "ses propres verdicts : la discrimination PLEINE attendue")
    lignes.append(f"  CHOSEN v6 (L'INSTRUMENT GRAMMAIRE GBNF — l'atelier "
                  f"0J7YWZA2H, « la campagne v6 N'EST PAS courue ») : "
                  f"{stats['v6_total']} paires — un chosen v6 « VERT » "
                  "l'est À LA GRAMMAIRE, pas à l'assemblage")
    lignes.append("")
    lignes.append(f"LE JEU ({n * 2} membres au juge, la récompense typée) :")
    lignes.append(f"  LA CHAÎNE (chosen v3/v4) : {stats['chaine_pleine']}/"
                  f"{stats['chaine_total']} paires à la discrimination "
                  "PLEINE — chosen 5.0/5.0, rejected refusé, chosen > "
                  "rejected")
    lignes.append(f"  L'INSTRUMENT v6 (chosen v6) : "
                  f"{stats['v6_rejouees_vertes']} rejouées VERTES à la "
                  f"chaîne, {stats['v6_refusees']} refusées (voir "
                  "L'ÉCART NOMMÉ ci-dessous)")
    if stats["classes"]:
        repartition = ", ".join(f"{c} ×{k}" for c, k in
                                sorted(stats["classes"].items(),
                                       key=lambda x: -x[1]))
        lignes.append(f"  LES REJETÉS : {sum(stats['classes'].values())}/{n} "
                      f"refusés au niveau nommé — {repartition}")
    lignes.append(f"  AUCUN RETOURNEMENT : {stats['inversions']} rejected "
                  "n'atteint la récompense pleine sur les "
                  f"{n} paires (la loi : le refusé ne devient jamais vert)")
    lignes.append(f"  L'HORLOGE : {horloge:.1f} s — "
                  f"{(n * 2) / max(horloge, 0.001):.1f} membres/s (le juge "
                  "DOMINE au CPU — la recette RLVR du corpus)")
    if stats["v6_refusees"]:
        lignes.append("")
        lignes.append("L'ÉCART NOMMÉ (l'instrument, pas la chaîne) : "
                      f"{stats['v6_refusees']} chosen v6 REFUSÉS à la chaîne "
                      "d'assemblage (des lignes inassemblables : l'immédiat "
                      "non signé 0xfffffff0, le mov r64/r/m8 — keystone "
                      "refuse, la grammaire GBNF les admettait). La lecture "
                      "honnête : ces paires NE DOIVENT PAS entrer au DPO "
                      "telles quelles — écarter ou rejuger, votre main. "
                      "Consigné TEL QUEL, jamais maquillé.")
    lignes.append("")
    lignes.append(f"LE CANARI : {len(canaris)} sonde(s) au TRAIN — "
                  f"{stats['canari_joue']} paire ne la porte (la loi : "
                  "jamais une cible, jamais une paire)")
    lignes.append("LE JUGE APRÈS : " + ("INTACT — les 7 empreintes "
                  "inchangées" if intact else "MODIFIÉ — REFUS"))
    lignes.append("")
    lignes.append("LES PIÈCES DE DONNÉES (à consigner au journal de bord) :")
    for f, h in emp_donnees.items():
        lignes.append(f"  {pathlib.Path(f).name:20s} sha256 {h}")
    lignes.append("")
    lignes.append(f"LE JOURNAL : journal-paires-jouees.jsonl — "
                  f"{len(lignes_journal)} lignes append-only "
                  "(une par membre joué)")
    lignes.append("")
    if vert:
        lignes.append(f"LE VERDICT : VERT — la chaîne du juge est PROUVÉE "
                      f"sur CETTE machine : {stats['chaine_pleine']}/"
                      f"{stats['chaine_total']} paires de la chaîne à la "
                      "discrimination pleine, aucun retournement, le juge "
                      "intact. L'écart d'instrument v6 est consigné CI-DESSUS "
                      "comme une donnée du corpus (la lecture honnête).")
    else:
        ecarts = []
        if not portes_ok:
            ecarts.append(f"la porte P2 : {n - stats['porte_verte']} "
                          "paire(s) refusée(s)")
        if not chaine_ok:
            ecarts.append(f"la chaîne : {stats['chaine_total'] - stats['chaine_pleine']} "
                          "paire(s) v3/v4 sans discrimination pleine — la "
                          "chaîne elle-même en échec sur cette machine")
        if not inversions_ok:
            ecarts.append(f"le retournement : {stats['inversions']} rejected "
                          "atteint la récompense pleine — REFUS")
        if not canari_ok:
            ecarts.append("le canari : une paire le porte — REFUS")
        if not intact:
            ecarts.append("JUGE-MODIFIÉ : une empreinte a bougé — REFUS")
        lignes.append("LE VERDICT : ROUGE — la lecture défavorable consignée "
                      "TELLE QUELLE (la loi du projet : un écart nommé est "
                      "une donnée) : " + " ; ".join(ecarts) + ".")
    RAPPORT.write_text("\n".join(lignes) + "\n", encoding="utf-8")

    print("\n" + "=" * 74)
    print(f"[VERDICT] {'VERT' if vert else 'ROUGE'} — le rapport : {RAPPORT}")
    print(f"[journal] {JOURNAL} ({len(lignes_journal)} membres consignés)")
    sys.exit(0 if vert else 1)


if __name__ == "__main__":
    main()
