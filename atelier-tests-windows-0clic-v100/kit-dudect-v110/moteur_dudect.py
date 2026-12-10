#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
TRIADE — LE MOTEUR 0 CLIC DE LA BATTERIE DUDECT (v110)
================================================================================
LA COMMANDE DU MAÎTRE (le 09/12/2026 au soir) : « pour les tests windows, fais
des .exe GUI 0 clic ». Le présent moteur porte LE RUNBOOK du kit DUDECT V193
(à la commande « le kit vérifié à la 36 » — RAPPORT-VERIFICATION-KIT-DUDECT-
W36.txt) : les SEPT gestes manuels rendus AUTONOMES au WSL du poste du maître.

LE MOTEUR EST AUTONOME : aucun clic, aucune question, aucun sudo, aucun
jeton. Les pièces SCELLÉES demeurent BYTE-BYTE (dudect_v150.c le mesureur
INTACT, agregateur_dudect.py l'agrégateur INTACT — JAMAIS appelé avant les
DEUX machines, JAMAIS contourné). Le retour au coffre /test demeure LE GESTE
DU MAÎTRE.

LE PROTOCOLE PORTÉ (le LISEZMOI-KIT-DUDECT-V193.txt § 4, la lettre) :
  [constat]  le MANIFESTE-KIT.txt recoupé pièce à pièce (fail-closed) ;
  [machine]  la machine nommée à son empreinte (m<6 hex> du modèle CPU et
             du nom d'hôte — DEUX machines distinctes exigées, jamais
             fusionnées : une maille complète vue DEUX fois = l'écart nommé) ;
  [compiler] dudect_v150 bâti DEPUIS LA SOURCE (gcc -O2 -lm — la vérité),
             l'empreinte du binaire consignée (si gcc manque : le remède
             `sudo apt install build-essential` UNE FOIS, nommé, jamais outré) ;
  [cpu]      L'EMPREINTE CPU ET LA FRÉQUENCE consignées AVANT tout run (le
             champ exigé par le témoin) — au WSL : model name + cpu MHz de
             /proc/cpuinfo ; le gouverneur/turbo INDISPONIBLES au WSL, NOMMÉS
             (l'état du turbo au BIOS reste À LA MAIN du maître au témoin) ;
  [runs]     n = 10 runs × N ∈ {60, 200, 400} — le mesureur court LES QUATRE
             cibles à chaque invocation (`dudect_v150 <cibles> N`, l'affinité
             posée PAR LE MESUREUR au cœur 0) ; le journal multi-cibles est
             SPLITTÉ PAR CIBLE aux lignes VERBATIM (aucun octet fabriqué)
             vers runs/machine-<ID>/<cible>/N<N>/run<NN>/journal-dudect-*.csv
             (L'ARBORESCENCE EXIGÉE PAR L'AGRÉGATEUR — § 6) ;
  [scellé]   temoin-machine-<ID>.txt + synthese-dudect.json + empreintes +
             runs/ entier → preuves-dudect-<horodatage>.zip AU DOSSIER DU KIT ;
  [retour]   l'agrégation et la SIGNATURE restent AU RETOUR (la règle du
             kit : ≥ 2 machines, jamais d'agrégat partiel). SI les DEUX
             mailles vivent déjà au runs/ de la copie : l'agrégateur scellé
             est invoqué tel quel (jamais contourné), sa sortie consignée.

LES VERDICTS : AUCUN. Le t de Welch affiché au journal est L'AFFICHAGE du
mesureur, JAMAIS un verdict — l'agrégateur seul juge au retour, des cycles
des journaux. |t| > 5 se consigne TEL QUEL ; « temps constant prouvé » est
un BANNI (C43).

Commandes : --auto (le 0 clic, l'exe l'appelle) · --constater (le manifeste
seul) · --smoke (l'autotest du labo : compile + UN run N=60 + le split —
LE MÉCANISME SEUL, jamais un verdict).
================================================================================
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import os
import pathlib
import platform
import re
import shutil
import subprocess
import sys
import time
import zipfile

ICI = pathlib.Path(__file__).resolve().parent
MANIFESTE = ICI / "MANIFESTE-KIT.txt"
MESUREUR_SRC = ICI / "dudect_v150.c"
MESUREUR_BIN = ICI / "dudect_v150"
CIBLES_DIR = ICI / "cibles"
AGREGATEUR = ICI / "agregateur_dudect.py"
RUNS = ICI / "runs"

LARGEUR = 78
CIBLES = ["tls13-02", "tls13-13", "tls13-16", "tls13-17"]
NS = [60, 200, 400]
N_RUNS = 10
SMOKE_N = 60
SMOKE_RUNS = 1


def sha(p: pathlib.Path) -> str:
    d = hashlib.sha256()
    with open(p, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            d.update(bloc)
    return d.hexdigest()


def court(h: str, n: int = 8) -> str:
    return h[:n] + "…"


def maintenant_utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Journal:
    """le journal append-only du geste — chaque ligne horodatée, rien d'effacé."""

    def __init__(self, chemin: pathlib.Path):
        self.chemin = chemin
        self.lignes: list[str] = []

    def note(self, msg: str) -> None:
        ligne = f"[{maintenant_utc()}] {msg}"
        self.lignes.append(ligne)
        print(msg, flush=True)
        with open(self.chemin, "a", encoding="utf-8") as f:
            f.write(ligne + "\n")


# ───────────────────────────────────────────────────────────── le manifeste
def lire_manifeste() -> dict[str, str]:
    pieces: dict[str, str] = {}
    for ligne in MANIFESTE.read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#") or ligne.startswith("LE MANIFESTE") or ligne.startswith("("):
            continue
        morceaux = ligne.split("  ")
        if len(morceaux) != 3:
            continue
        pieces[morceaux[2].strip()] = morceaux[0].strip()
    return pieces


def constater(journal: Journal | None = None) -> int:
    if not MANIFESTE.is_file():
        print("  [ROUGE] MANIFESTE-KIT.txt absent — le kit est incomplet.")
        return 5
    pieces = lire_manifeste()
    verts, rouges = 0, []
    for chemin, empreinte in sorted(pieces.items()):
        cible = ICI / chemin
        if not cible.is_file():
            rouges.append(f"{chemin} — ABSENT")
            continue
        if sha(cible) != empreinte:
            rouges.append(f"{chemin} — empreinte divergente ({court(sha(cible))} ≠ {court(empreinte)})")
        else:
            verts += 1
    print(f"  {verts} pièce(s) VERTE(S) byte-byte ; {len(rouges)} écart(s).")
    for r in rouges:
        print(f"  [ROUGE] {r}")
    if rouges:
        print("  Le kit REFUSE de courir : la source fut modifiée en route —")
        print("  l'écart sera nommé, jamais habillé. Retélécharge le zip intact.")
        return 5
    if journal:
        journal.note(f"[VERT] le kit recoupé — {verts} pièces byte-byte au MANIFESTE.")
    return 0


# ──────────────────────────────────────────────────── l'empreinte de machine
def empreinte_machine() -> tuple[str, str, str, str]:
    """(id, modele_cpu, mhz, texte_constat) — la machine nommée à son
    empreinte : m<6hex> du (modèle CPU | nom d'hôte). DEUX machines distinctes
    exigées ; le moteur ne FUSIONNE jamais deux mailles au même nom."""
    modele, mhz, lignes_mhz = "", "", []
    try:
        for l in (pathlib.Path("/proc/cpuinfo")).read_text().splitlines():
            if l.startswith("model name") and not modele:
                modele = l.split(":", 1)[1].strip()
            if l.startswith("cpu MHz"):
                lignes_mhz.append(l.split(":", 1)[1].strip())
    except OSError:
        modele = platform.platform()
    if lignes_mhz:
        mhz = " / ".join(lignes_mhz[:4])
    hote = platform.node() or "sans-nom"
    base = (modele + " | " + hote).encode("utf-8", errors="replace")
    ident = "m" + hashlib.sha256(base).hexdigest()[:6]
    constat = (f"l'empreinte CPU : {modele} · l'hôte : {hote} · la machine "
               f"nommée {ident}")
    return ident, modele, mhz, constat


def maille_complete(machine_dir: pathlib.Path) -> bool:
    """la maille 4 cibles × 3 N × 10 runs, chacun UN journal complet."""
    for c in CIBLES:
        for n in NS:
            dn = machine_dir / c / f"N{n}"
            if not dn.is_dir():
                return False
            vus = set()
            for run in sorted(dn.iterdir()):
                if run.is_dir() and re.match(r"^run\d+$", run.name):
                    j = list(run.glob("journal-dudect-*.csv"))
                    if len(j) == 1:
                        vus.add(run.name)
            if len(vus) < N_RUNS:
                return False
    return True


def lire_cpu_wsl() -> dict:
    """le constat CPU au WSL : ce qui vit, ce qui manque — NOMMÉ, jamais habillé."""
    d = {"modele": "", "mhz": "", "gouverneur": "INDISPONIBLE au WSL "
         "(l'entrée /sys des cpufreq absente — l'écart nommé)", "turbo": ""}
    try:
        for l in pathlib.Path("/proc/cpuinfo").read_text().splitlines():
            if l.startswith("model name") and not d["modele"]:
                d["modele"] = l.split(":", 1)[1].strip()
            if l.startswith("cpu MHz") and not d["mhz"]:
                d["mhz"] = l.split(":", 1)[1].strip() + " MHz (cpu MHz de /proc/cpuinfo)"
    except OSError:
        d["modele"] = platform.platform()
    d["turbo"] = ("À LA MAIN DU MAÎTRE : l'état du turbo au BIOS ne se lit "
                  "pas du WSL — écris-le ici au retour (le champ exigé)")
    return d


# ─────────────────────────────────────────────── le split par cible (verbatim)
def splitter_par_cible(csv_source: pathlib.Path, cible_racine: pathlib.Path,
                       stamp: str) -> dict[str, pathlib.Path]:
    """le journal multi-cibles du mesureur, SPLITTÉ PAR CIBLE aux lignes
    VERBATIM (aucun octet fabriqué, l'en-tête porté à chaque journal) —
    L'ARBORESCENCE EXIGÉE PAR L'AGRÉGATEUR (§ 6 du LISEZMOI)."""
    ecrits: dict[str, pathlib.Path] = {}
    lignes_par: dict[str, list[str]] = {}
    entete = None
    with open(csv_source, newline="", encoding="utf-8") as f:
        lecteur = csv.reader(f)
        for i, ligne in enumerate(lecteur):
            if i == 0:
                entete = ",".join(ligne)
                continue
            if not ligne:
                continue
            lignes_par.setdefault(ligne[0], []).append(",".join(ligne))
    for cible, lignes in lignes_par.items():
        chemin = cible_racine / ("split-" + cible + "-" + stamp + ".csv")
        with open(chemin, "w", encoding="utf-8", newline="") as f:
            f.write(entete + "\n")
            for l in lignes:
                f.write(l + "\n")
        ecrits[cible] = chemin
    return ecrits


# ──────────────────────────────────────────────────────────────── le geste même
def cmd_auto(args) -> int:
    horodatage = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    travail = pathlib.Path.home() / f"triade-dudect-{horodatage}"
    travail.mkdir(parents=True, exist_ok=True)
    preuves = travail / f"preuves-dudect-{horodatage}"
    preuves.mkdir(parents=True, exist_ok=True)
    journal = Journal(travail / "journal.txt")
    smoke = bool(getattr(args, "smoke", False))
    n_liste = [SMOKE_N] if smoke else NS
    k_max = SMOKE_RUNS if smoke else N_RUNS

    print("─" * LARGEUR)
    print("LE MOTEUR 0 CLIC DE LA BATTERIE DUDECT (v110)" + (" — MODE SMOKE" if smoke else ""))
    print("─" * LARGEUR)
    journal.note("LE MOTEUR 0 CLIC DE LA BATTERIE DUDECT (v110)"
                 + (" — MODE SMOKE (le mécanisme seul, JAMAIS un verdict)" if smoke else ""))
    if smoke:
        journal.note("[SMOKE] le seuil d'antan ne s'applique pas au labo : "
                     "le bac éprouve le mécanisme, jamais la machine du maître.")

    # [constat]
    if constater(journal) != 0:
        return 5

    # [machine]
    ident, modele, mhz, constat_machine = empreinte_machine()
    journal.note(f"[machine] {constat_machine}")
    if smoke:
        journal.note("[SMOKE] la maille du SMOKE vit à part — "
                     "runs-smoke/machine-SMOKE/ (jamais confondue avec la maille réelle).")
        machine_dir = ICI / "runs-smoke" / "machine-SMOKE"
        racine_runs = ICI / "runs-smoke"
    else:
        machine_dir = RUNS / f"machine-{ident}"
        racine_runs = RUNS
    machine_dir.mkdir(parents=True, exist_ok=True)
    if not smoke and maille_complete(machine_dir):
        journal.note(f"[ÉCART NOMMÉ] la maille machine-{ident} est DÉJÀ COMPLÈTE sur "
                     f"cette copie du kit — deux machines DISTINCTES sont exigées ; "
                     f"le moteur ne fusionne JAMAIS. Si cette copie vit sur l'AUTRE "
                     f"machine, change son nom d'hôte ou prends un kit neuf.")
        journal.note("[idempotent] le moteur re-vérifie la maille existante et re-scelle.")

    # [compiler] — la source EST la vérité (le runbook § 4.2)
    gcc = shutil.which("gcc")
    if not gcc:
        journal.note("[ROUGE] gcc INTROUVABLE au WSL — le remède nommé (UNE fois, "
                     "au WSL) : sudo apt install build-essential — puis relance "
                     "l'exe (le moteur ne sudo JAMAIS).")
        return 6
    journal.note("[compiler] gcc trouvé : " + gcc)
    version_gcc = subprocess.run([gcc, "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    journal.note("[compiler] " + version_gcc)
    cmd = [gcc, "-O2", "-o", str(MESUREUR_BIN), str(MESUREUR_SRC), "-lm"]
    journal.note("[compiler] " + " ".join(cmd))
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        journal.note("[ROUGE] la compilation refusa (exit "
                     f"{p.returncode}) — le mesureur scellé compile pourtant au "
                     "bac : la sortie nomme l'écart.")
        (travail / "compilation-erreur.txt").write_text(p.stdout + "\n" + p.stderr, encoding="utf-8")
        journal.note("[pièce] compilation-erreur.txt")
        return 6
    bin_sha = sha(MESUREUR_BIN)
    journal.note(f"[VERT] dudect_v150 bâti — l'empreinte du binaire {court(bin_sha)} "
                 f"(la source INTACTE {court(sha(MESUREUR_SRC))})")

    # [cpu] — L'EMPREINTE ET LA FRÉQUENCE AVANT TOUT RUN (le champ exigé)
    cpu = lire_cpu_wsl()
    journal.note(f"[cpu] l'empreinte CPU : {cpu['modele']}")
    journal.note(f"[cpu] la fréquence : {cpu['mhz']}")
    journal.note(f"[cpu] le gouverneur : {cpu['gouverneur']}")
    journal.note(f"[cpu] le turbo : {cpu['turbo']}")

    # [runs]
    grattoir = travail / "grattoir"
    grattoir.mkdir(exist_ok=True)
    for vieux in grattoir.glob("journal-dudect-*.csv"):
        vieux.unlink()          # un débris d'un run tué ne se lira JAMAIS comme une pièce
    total = len(n_liste) * k_max
    fait = 0
    t_welch_affiches = 0
    for n in n_liste:
        for k in range(1, k_max + 1):
            run_nom = f"run{k:02d}"
            fait += 1
            cible_dir = machine_dir
            dest_ok = True
            for c in CIBLES:
                rd = cible_dir / c / f"N{n}" / run_nom
                if rd.is_dir() and len(list(rd.glob("journal-dudect-*.csv"))) >= 1:
                    dest_ok = False   # déjà vécu — la reprise saute (nommé)
            if not dest_ok:
                journal.note(f"[reprise] {run_nom}@N{n} déjà scellé — sauté.")
                continue
            journal.note(f"[run {fait}/{total}] N={n} · {run_nom} — le mesureur "
                         f"court LES QUATRE cibles (l'affinité au cœur 0 PAR LE "
                         f"mesureur même)")
            t0 = time.time()
            stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + f"-{n}-{k:02d}"
            try:
                p = subprocess.run([str(MESUREUR_BIN), str(CIBLES_DIR), str(n)],
                                  capture_output=True, text=True, cwd=str(grattoir),
                                  timeout=7200)
            except subprocess.TimeoutExpired as e:
                journal.note(f"[ROUGE] le mesureur excéda 7200 s à {run_nom}@N{n} — "
                             f"l'écart nommé, le run mort, jamais habillé.")
                continue
            duree = round(time.time() - t0, 3)
            sortie = p.stdout + ("\n--- STDERR ---\n" + p.stderr if p.stderr else "")
            if p.returncode != 0:
                journal.note(f"[ROUGE] le mesureur rendit exit {p.returncode} à "
                             f"{run_nom}@N{n} — la sortie nomme l'écart (un refus "
                             f"de plage = le kit vérolé, jamais outré).")
                (travail / f"mesureur-erreur-{stamp}.txt").write_text(sortie, encoding="utf-8")
                return 7
            # l'affichage du mesureur : les t PAR AFFICHAGE, jamais des verdicts
            cible_courante = None
            for l in sortie.splitlines():
                m = re.match(r"^\[(tls13-\d+)\]", l)
                if m:
                    cible_courante = m.group(1)
                    continue
                m2 = re.search(r"t de Welch = (-?\d+\.\d+) ->", l)
                if m2 and cible_courante:
                    journal.note(f"  {cible_courante} : t = {m2.group(1)} — L'AFFICHAGE "
                                 f"du mesureur (l'agrégateur seul juge au retour, "
                                 f"des cycles des journaux)")
                    t_welch_affiches += 1
                    cible_courante = None
            # le journal multi-cibles du grattoir → le split par cible (verbatim)
            journals = sorted(grattoir.glob("journal-dudect-*.csv"))
            if not journals:
                journal.note("[ROUGE] le mesureur n'écrivit aucun journal — l'écart nommé.")
                return 7
            src_csv = journals[-1]
            for c in CIBLES:
                dest = cible_dir / c / f"N{n}" / run_nom
                dest.mkdir(parents=True, exist_ok=True)
            ecrits = splitter_par_cible(src_csv, machine_dir, stamp)
            manquantes = [c for c in CIBLES if c not in ecrits]
            if manquantes:
                journal.note(f"[ROUGE] le journal n'a pas les cibles {manquantes} — "
                             f"le mesureur scellé les eût portées : l'écart nommé.")
                return 7
            for c in CIBLES:
                dest = cible_dir / c / f"N{n}" / run_nom
                (dest / "sortie-run.txt").write_text(sortie, encoding="utf-8")
                chemin_journal = dest / ("journal-dudect-" + stamp + ".csv")
                shutil.move(str(ecrits[c]), str(chemin_journal))
            src_csv.unlink()
            journal.note(f"[vert] {run_nom}@N{n} : QUATRE journaux splittés verbatim "
                         f"à l'arborescence de l'agrégateur ({duree} s)")

    # [le témoin de machine]
    temoin = racine_runs / f"temoin-machine-{'SMOKE' if smoke else ident}.txt"
    lignes_t = [
        "LE TÉMOIN DE MACHINE — LA BATTERIE DUDECT (kit v110, le V193 reconduit)",
        f"machine : {ident} (nommée à l'empreinte CPU + l'hôte — jamais fusionnée)",
        f"empreinte CPU : {cpu['modele']}",
        f"fréquence : {cpu['mhz']}",
        f"gouverneur : {cpu['gouverneur']}",
        f"turbo au BIOS : {cpu['turbo']}",
        f"OS : {platform.platform()} · noyau {platform.release()}",
        f"compilateur : {version_gcc}",
        "backend du binaire : POSIX au WSL (CLOCK_MONOTONIC · sched_setaffinity · "
        "/dev/urandom) — le backend _WIN32 natif (QueryPerformanceCounter · "
        "SetThreadAffinityMask · rand_s) demeure la voie manuelle de qui la "
        "veut : L'ÉCART NOMMÉ, jamais habillé ; l'agrégateur lit les cycles "
        "des journaux, indifférent au backend",
        f"sha256 dudect_v150.c (AVANT compilation) : {sha(MESUREUR_SRC)}",
        f"sha256 dudect_v150 (le binaire bâti) : {bin_sha}",
        f"sha256 cibles/proxy-image.bin : {sha(CIBLES_DIR / 'proxy-image.bin')}",
        f"sha256 cibles/manifeste-c.txt : {sha(CIBLES_DIR / 'manifeste-c.txt')}",
        f"le geste : {'SMOKE (le mécanisme au bac — JAMAIS un verdict de machine)' if smoke else 'la maille n = 10 × N {60, 200, 400} × les QUATRE cibles'}",
        f"le run : {horodatage} (UTC) · {t_welch_affiches} t de Welch affichés au journal (l'affichage, jamais le verdict)",
        "la signature : À LA MAIN DU MAÎTRE ci-dessous, au retour (le rite des témoins)",
        "",
        "Faite le ____ / ____ / 2026 — signature :",
        "",
    ]
    temoin.write_text("\n".join(lignes_t), encoding="utf-8")
    journal.note(f"[témoin] {temoin.name} posé — l'empreinte CPU ET la fréquence y vivent.")

    # [la synthèse — aucun verdict, jamais]
    synthese = {
        "moteur": "moteur_dudect.py v110",
        "horodatage": horodatage,
        "machine": ident,
        "cpu": cpu,
        "compilateur": version_gcc,
        "sha_source": sha(MESUREUR_SRC),
        "sha_binaire": bin_sha,
        "mode": "SMOKE" if smoke else "REEL",
        "maille": {},
        "t_affiches": t_welch_affiches,
        "la_loi": "AUCUN VERDICT ICI — l'agrégateur scellé seul juge au retour, "
                  "des cycles des journaux ; |t| > 5 se consigne TEL QUEL ; "
                  "« temps constant prouvé » est un BANNI (C43).",
    }
    for c in CIBLES:
        synthese["maille"][c] = {}
        for n in n_liste:
            dn = machine_dir / c / f"N{n}"
            vus = sorted(r.name for r in dn.iterdir()
                         if r.is_dir() and re.match(r"^run\d+$", r.name)
                         and len(list(r.glob("journal-dudect-*.csv"))) == 1) if dn.is_dir() else []
            synthese["maille"][c][f"N{n}"] = len(vus)

    # [l'agrégateur — au retour des DEUX machines seulement]
    if not smoke:
        machines = sorted(d for d in racine_runs.iterdir()
                          if d.is_dir() and d.name.startswith("machine-"))
        completes = [d for d in machines if maille_complete(d)]
        if len(completes) >= 2:
            journal.note(f"[agrégation] {len(completes)} mailles complètes au runs/ — "
                         f"L'AGRÉGATEUR SCELLÉ invoqué tel quel (jamais contourné).")
            p = subprocess.run([sys.executable, str(AGREGATEUR), str(racine_runs)],
                              capture_output=True, text=True)
            (travail / "agregat-sortie.txt").write_text(
                f"exit={p.returncode}\n\n" + p.stdout + "\n" + p.stderr, encoding="utf-8")
            journal.note(f"[agrégation] l'agrégateur rendit exit {p.returncode} — "
                         f"sa sortie consignée VERBATIM à agregat-sortie.txt.")
        else:
            journal.note(f"[agrégation] {len(completes)} maille(s) complète(s) au runs/ "
                         f"de cette copie — le protocole exige DEUX machines : "
                         f"l'agrégation attend l'AUTRE machine (le zip de l'autre "
                         f"copie joint à celui-ci au coffre, le labo fusionnera).")

    # [le scellé]
    journal.note("LE SCELLÉ : le journal + le témoin + la synthèse + les "
                 "empreintes + runs/ entier.")
    empreintes = ["# LES EMPREINTES sha256 DU SCELLÉ (les pièces AU MOMENT DU scellé)",
                  f"# le run {horodatage} — la machine {ident}"]
    def ajouter_emp(p: pathlib.Path):
        empreintes.append(f"{sha(p)}  {p.stat().st_size:>9}  {str(p.relative_to(racine_runs))}")
    ajouter_emp(racine_runs / temoin.name)
    for c in CIBLES:
        for n in n_liste:
            for rd in sorted((machine_dir / c / f"N{n}").iterdir()) if (machine_dir / c / f"N{n}").is_dir() else []:
                if rd.is_dir():
                    for j in sorted(rd.glob("journal-dudect-*.csv")):
                        ajouter_emp(j)
    (preuves / "empreintes.txt").write_text("\n".join(empreintes) + "\n", encoding="utf-8")
    shutil.copy2(travail / "journal.txt", preuves / "journal.txt")
    shutil.copy2(temoin, preuves / temoin.name)
    (preuves / "synthese-dudect.json").write_text(
        json.dumps(synthese, ensure_ascii=False, indent=2), encoding="utf-8")
    # runs/ entier — les journaux SONT la pièce (l'agrégateur ne croit aucune console)
    if not smoke:
        shutil.copytree(racine_runs, preuves / "runs", dirs_exist_ok=True)
    else:
        shutil.copytree(racine_runs, preuves / "runs-smoke", dirs_exist_ok=True)
    if (travail / "agregat-sortie.txt").is_file():
        shutil.copy2(travail / "agregat-sortie.txt", preuves / "agregat-sortie.txt")

    # [le zip]
    journal.note("[zip] le scellé se ferme — le zip naît au dossier du kit.")
    zip_travail = travail / f"preuves-dudect-{horodatage}.zip"
    with zipfile.ZipFile(zip_travail, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(preuves.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(preuves))
    shutil.copy2(zip_travail, ICI / zip_travail.name)
    journal.note(f"[VERT] {zip_travail.name} posé AU DOSSIER DU KIT "
                 f"({zip_travail.stat().st_size} o).")
    journal.note("LE RETOUR : dépose preuves-dudect-" + horodatage + ".zip AU COFFRE "
                 "/test — l'agrégation et la signature vivent au retour des DEUX "
                 "machines (le maître signe le témoin ; le labo lit les pièces).")
    return 0


def cmd_constater() -> int:
    print("─" * LARGEUR)
    print("LE CONSTAT DU KIT (le MANIFESTE recoupé pièce à pièce)")
    print("─" * LARGEUR)
    return constater()


def main() -> int:
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--auto", action="store_true", help="le 0 clic (l'exe l'appelle)")
    ap.add_argument("--constater", action="store_true", help="le manifeste seul")
    ap.add_argument("--smoke", action="store_true", help="l'autotest du labo (le mécanisme seul)")
    a = ap.parse_args()
    if a.constater:
        return cmd_constater()
    if a.auto or a.smoke:
        return cmd_auto(a)
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
