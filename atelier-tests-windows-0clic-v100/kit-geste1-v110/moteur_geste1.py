#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
TRIADE — LE MOTEUR 0 CLIC DU GESTE MACHINE (v100)
================================================================================
LA COMMANDE DU MAÎTRE (le 06/12/2026) : « un exe 0 clic autonome pour le
geste machine sur la mienne ». LE GESTE 1 du kit atelier-w35p5murs : les DIX
PAIRES CF3-v3e-paire-12..45 (lemme l1e_paire_<ij>) puis, si les dix
vérifient, LA COMPOSITION L1a (l1a_connaissance_par_reconstitution) au
CF3-v3d.spthy — la machine 25,5 Go du maître.

LE MOTEUR EST AUTONOME : aucun clic, aucune question, aucun sudo, aucun
jeton. La chaîne (tamarin-prover 1.12.0 statique, sha256 épinglé + maude en
cascade) se bâtit EN ESPACE UTILISATEUR — la procédure du bac (§ 3.5 du
REPRISE). Les verdicts sont LUS DES SORTIES BRUTES, jamais tapés. Le retour
au coffre /archive/test demeure LE GESTE DU MAÎTRE (aucun jeton ne vit ici).

LA LOI (PLAN-GESTE1-0CLIC.md, gelé) : le seuil 11 Gio (sinon REFUS nommé
avant tout geste — le bac 4 Go buta à la paire 12, un run sous le seuil
produirait un mur faux) ; l'écart WSL/hôte NOMMÉ (le moteur ne configure
jamais la machine du maître) ; les paires 600 s chacune, la composition
14 400 s, ulimit -v = RAM − 1,5 Gio (le mur virtuel posé par le run même —
la jauge physique n'atteint pas 100 %, c'est voulu).

Commandes : --auto (le 0 clic, l'exe l'appelle) · --constater (le manifeste
seul) · --budget-paire S · --budget-compose S (les gelés par défaut)
· --sans-composition · --smoke (l'autotest du labo : budget 30 s, le
mécanisme seul, jamais un verdict).
================================================================================
"""

from __future__ import annotations

import argparse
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
import tarfile
import time
import urllib.request
import zipfile

ICI = pathlib.Path(__file__).resolve().parent
MANIFESTE = ICI / "MANIFESTE-KIT.txt"
MODELE = ICI / "modele"
OUTILS = ICI / "outils"          # la chaîne bâtie ici (espace utilisateur)

PAIRES = ["12", "13", "14", "15", "23", "24", "25", "34", "35", "45"]
LEMME_COMPOSITION = "l1a_connaissance_par_reconstitution"   # le nom exact du modèle
MODELE_COMPOSITION = "CF3-v3d.spthy"
LEMME_PAIRE = "l1e_paire_{ij}"
FICHIER_PAIRE = "CF3-v3e-paire-{ij}.spthy"

# ── Les gelés du plan ────────────────────────────────────────────────────────
SEUIL_GIO = 11.0            # sous 11 Gio visibles : REFUS nommé avant tout
BUDGET_PAIRE = 600          # le CONSIGNE-MAITRE.txt (byte-byte au kit)
BUDGET_COMPOSE = 14400      # le budget mur-L1a du notebook W33
RESERVE_GIO = 1.5           # ulimit -v = RAM − 1,5 Gio
BUDGET_TELECHARGE = 1800

# ── La chaîne, épinglée ─────────────────────────────────────────────────────
TAMARIN_URL = ("https://github.com/tamarin-prover/tamarin-prover/releases/"
               "download/1.12.0/tamarin-prover-1.12.0-linux64-ubuntu.tar.gz")
TAMARIN_SHA = "201be06f469e47cff554df6ca93db8366fc2c69d70c61fcbd1370a1074b469c6"
# la cascade maude : (a) les paquets du Ubuntu courant (apt-get download,
# zéro root) ; (b) les debs Debian trixie 3.4 épinglés (glibc >= 2.38) ;
# (c) l'échec nommé fail-closed. Les empreintes des debs Debian sont
# recoupées au téléchargement (la cascade du notebook 0-clic W33).
DEBS_DEBIAN = {
    "maude_3.4-1_amd64.deb":
        "https://deb.debian.org/debian/pool/main/m/maude/maude_3.4-1_amd64.deb",
    "libbdd0c2_2.4+dfsg-2_amd64.deb":
        "https://deb.debian.org/debian/pool/main/libb/libbdd/libbdd0c2_2.4+dfsg-2_amd64.deb",
    "libtecla1t64_1.6.3-3.1_amd64.deb":
        "https://deb.debian.org/debian/pool/main/libt/libtecla/libtecla1t64_1.6.3-3.1_amd64.deb",
    "libsigsegv2_2.14-1+b2_amd64.deb":
        "https://deb.debian.org/debian/pool/main/libs/libsigsegv/libsigsegv2_2.14-1+b2_amd64.deb",
}
# empreintes sha256 des debs Debian — MESURÉES AU BAC le 06/12/2026 (le
# téléchargement du moteur les RECOUPE : un écart = REFUS nommé)
DEBS_SHA = {
    "maude_3.4-1_amd64.deb": "76b8001abc2b81a3ad8f1a9b63450f5889802905d46f9db80fa034027bc67f07",
    "libbdd0c2_2.4+dfsg-2_amd64.deb": "891cfae3be3e8ba306e2964836ec2a360058613289d434586ec262d97a12324e",
    "libtecla1t64_1.6.3-3.1_amd64.deb": "6bbd1612b7652ad42a9e6ca59126c5b3c8fb9db06cfc835cd48df32eaf4b4967",
    "libsigsegv2_2.14-1+b2_amd64.deb": "bac603b965f303ea88dc39cd723b3d88cd86e3be9c948783f0d5e0d00e971302",
}
APT_PAQUETS = ["maude", "libbdd0c2", "libtecla1t64", "libtecla1", "libsigsegv2", "libgmp10"]

LARGEUR = 78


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
        print(msg)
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


def cmd_constater() -> int:
    print("─" * LARGEUR)
    print("LE CONSTAT DU KIT (le MANIFESTE recoupé pièce à pièce)")
    print("─" * LARGEUR)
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
    print("  [VERT] le kit est intègre — les modèles sont ceux du dépôt.")
    return 0


# ──────────────────────────────────────────────────────────────── l'emprise
def lire_memtotal_kio() -> int:
    with open("/proc/meminfo", encoding="utf-8") as f:
        for ligne in f:
            if ligne.startswith("MemTotal:"):
                return int(ligne.split()[1])
    raise RuntimeError("MemTotal illisible — /proc/meminfo absent (pas Linux ?)")


def ram_hote_windows() -> str:
    """la RAM de l'hôte Windows par interop — au mieux, NOMMÉE si muette."""
    try:
        r = subprocess.run(
            ["cmd.exe", "/c", "wmic ComputerSystem get TotalPhysicalMemory"],
            capture_output=True, text=True, timeout=30,
            cwd=str(pathlib.Path("/mnt/c")) if pathlib.Path("/mnt/c").is_dir() else None,
        )
        nombres = re.findall(r"(\d{6,})", r.stdout)
        if nombres:
            gib = int(nombres[0]) / 1e9
            return f"{gib:.1f} Go"
    except Exception:
        pass
    return "MUETTE (l'interop WSL/Windows indisponible — nommé, jamais habillé)"


# ──────────────────────────────────────────────────── la chaîne (zéro root)
def glibc_version() -> str:
    r = subprocess.run(["ldd", "--version"], capture_output=True, text=True)
    m = re.search(r"(\d+\.\d+)", r.stdout + r.stderr)
    return m.group(1) if m else "?"


def telecharger(url: str, dest: pathlib.Path, journal: Journal) -> bool:
    journal.note(f"télécharge : {url}")
    try:
        with urllib.request.urlopen(url, timeout=BUDGET_TELECHARGE) as rep, open(dest, "wb") as f:
            shutil.copyfileobj(rep, f)
        return True
    except Exception as e:
        journal.note(f"  [ÉCART] le téléchargement échoue : {e}")
        return False


def extraire_deb(deb: pathlib.Path, racine: pathlib.Path, journal: Journal) -> bool:
    r = subprocess.run(["dpkg-deb", "-x", str(deb), str(racine)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        journal.note(f"  [ÉCART] dpkg-deb -x {deb.name} : {r.stderr.strip()[:120]}")
        return False
    journal.note(f"  extrait : {deb.name} ({deb.stat().st_size:,} o, sha256 {court(sha(deb))}) → {racine}")
    return True


def batir_chaine(journal: Journal) -> tuple[pathlib.Path, dict] | None:
    """tamarin + maude en espace utilisateur — zéro sudo, zéro interaction.
    Retour (chemin_tamarin, env) ou None (l'échec est NOMMÉ au journal)."""
    OUTILS.mkdir(exist_ok=True)
    env = dict(os.environ)

    # ── 1. tamarin-prover 1.12.0 : le statique officiel, empreinte épinglée
    tamarin = OUTILS / "tamarin-prover"
    if not tamarin.is_file():
        tar = OUTILS / "tamarin.tar.gz"
        if not telecharger(TAMARIN_URL, tar, journal):
            return None
        h = sha(tar)
        if h != TAMARIN_SHA:
            journal.note(f"  [ROUGE] SHA256 TAMARIN ÉCART : {h} contre l'épinglé {court(TAMARIN_SHA)} — REFUS.")
            return None
        journal.note(f"  tamarin 1.12.0 : tarball officiel {tar.stat().st_size:,} o, sha256 {court(h)} CONFORME.")
        with tarfile.open(tar) as t:
            try:
                t.extractall(OUTILS, filter="data")       # Python 3.12+ (le filtre)
            except TypeError:
                t.extractall(OUTILS)                       # les antérieurs
        os.chmod(tamarin, 0o755)
    r = subprocess.run([str(tamarin), "--version"], capture_output=True, text=True)
    journal.note(f"  tamarin au poste : {(r.stdout or r.stderr).strip()[:70]}")

    # ── 2. maude : la cascade (a) apt-get download du Ubuntu courant,
    #       (b) les debs Debian 3.4 épinglés, (c) l'échec nommé.
    maude_root = OUTILS / "maude-root"
    bin_maude = maude_root / "usr" / "bin" / "maude"
    if not bin_maude.is_file():
        maude_root.mkdir(exist_ok=True)
        debs_dir = OUTILS / "debs"
        debs_dir.mkdir(exist_ok=True)
        # (a) les paquets du Ubuntu courant — téléchargés SANS root, extraits
        #     dans maude-root ; le premier 3.x gagne.
        ok_apt = False
        for paquet in APT_PAQUETS:
            r = subprocess.run(["apt-get", "download", paquet],
                               capture_output=True, text=True, cwd=str(debs_dir))
            if r.returncode == 0:
                ok_apt = True
        if ok_apt:
            for deb in sorted(debs_dir.glob("*.deb")):
                extraire_deb(deb, maude_root, journal)
            candidat = maude_root / "usr" / "bin" / "maude"
            if candidat.is_file():
                v = subprocess.run([str(candidat), "--version"], capture_output=True, text=True,
                                   env={**env, "LD_LIBRARY_PATH": str(maude_root / "usr" / "lib" / "x86_64-linux-gnu")})
                version = (v.stdout or v.stderr).strip()
                journal.note(f"  maude (apt du poste) : {version[:60]}")
                if version.startswith("3."):
                    bin_maude = candidat
        # (b) les debs Debian trixie 3.4 — si le apt n'a rien donné de 3.x
        if not (bin_maude.is_file() and bin_maude.exists() and _maude_est_3(bin_maude, maude_root, env)):
            glibc = glibc_version()
            if tuple(int(x) for x in glibc.split(".")[:2]) < (2, 38):
                journal.note(f"  [ÉCART] glibc {glibc} < 2.38 : les debs Debian 3.4 refuseraient — nommé.")
            else:
                journal.note("  la cascade continue : les debs Debian trixie 3.4 épinglés…")
                debs_dir2 = OUTILS / "debs-debian"
                debs_dir2.mkdir(exist_ok=True)
                tous = True
                for nom, url in DEBS_DEBIAN.items():
                    dest = debs_dir2 / nom
                    if not dest.is_file():
                        if not telecharger(url, dest, journal):
                            tous = False
                            break
                    h = sha(dest)
                    if h != DEBS_SHA[nom]:
                        journal.note(f"  [ROUGE] SHA256 {nom} ÉCART : {court(h)} — REFUS (l'épinglé {court(DEBS_SHA[nom])}).")
                        tous = False
                        break
                if tous:
                    for nom in DEBS_DEBIAN:
                        extraire_deb(debs_dir2 / nom, maude_root, journal)
                    bin_maude = maude_root / "usr" / "bin" / "maude"
        # (c) l'échec nommé
        if not bin_maude.is_file():
            journal.note("  [ROUGE] maude INTROUVABLE par aucune voie — le geste refuse (fail-closed).")
            journal.note("  le remède nommé : `sudo apt install maude` au WSL UNE FOIS (le paquet 3.x),")
            journal.note("  puis relancer — le moteur le trouvera au PATH du système.")
            return None
    # le PATH système peut porter un maude 3.x (remède nommé ci-dessus)
    env["PATH"] = f"{maude_root}/usr/bin:{OUTILS}:{env.get('PATH', '')}"
    env["LD_LIBRARY_PATH"] = ":".join(filter(None, [
        str(maude_root / "usr" / "lib" / "x86_64-linux-gnu"),
        str(maude_root / "usr" / "lib"),
        env.get("LD_LIBRARY_PATH", ""),
    ]))
    env["MAUDE_LIB"] = str(maude_root / "usr" / "share" / "maude")
    v = subprocess.run([str(bin_maude), "--version"], capture_output=True, text=True, env=env)
    journal.note(f"  maude au poste : {(v.stdout or v.stderr).strip()[:60]}")
    return tamarin, env


def _maude_est_3(bin_maude: pathlib.Path, racine: pathlib.Path, env: dict) -> bool:
    try:
        e = {**env, "LD_LIBRARY_PATH": f"{racine}/usr/lib/x86_64-linux-gnu:{env.get('LD_LIBRARY_PATH','')}"}
        r = subprocess.run([str(bin_maude), "--version"], capture_output=True, text=True, env=e, timeout=30)
        return (r.stdout or r.stderr).strip().startswith("3.")
    except Exception:
        return False


# ─────────────────────────────────────────── le lecteur de verdicts (W33)
def lire_verdict(sortie: str, ulimit_kio: int | None) -> str:
    """le lecteur du notebook 0-clic W33, éprouvé au A100 — byte-byte l'esprit."""
    if re.search(r"\bverified\b", sortie, re.I):
        return "VERIFIED"
    if re.search(r"falsified - found trace", sortie, re.I):
        return "FALSIFIED (trace trouvée)"
    if "Maude is not installed" in sortie or "does not exist (No such file" in sortie:
        return "ÉCHEC D'OUTIL (maude absent au PATH)"
    if re.search(r"out of memory|heap overflow|allocateMemory", sortie, re.I):
        if ulimit_kio:
            return (f"INCOMPLETE — MUR MÉMOIRE VIRTUELLE {ulimit_kio/1048576:.1f} Gio "
                    "(ulimit -v = RAM − 1,5 Gio : la jauge physique reste < 100 %, "
                    "le mur tranche avant le plafond, par construction)")
        return "INCOMPLETE — MUR MÉMOIRE (échec d'allocation)"
    if re.search(r"failed to create OS thread[: ]", sortie, re.I):
        # la signature seconde du mur, DÉCOUVERTE AU BAC le 06/12/2026 (l'ulimit
        # bas tranche à la création du fil — jamais vue au A100, nommée au rapport)
        if ulimit_kio:
            return (f"INCOMPLETE — MUR MÉMOIRE VIRTUELLE {ulimit_kio/1048576:.1f} Gio "
                    "(le mur trancha à la création d'un fil OS — la même cause, "
                    "la signature seconde, découverte au bac)")
        return "INCOMPLETE — MUR MÉMOIRE (fil OS refusé)"
    if "processing error" in sortie.lower():
        return "processing error"
    if re.search(r"do(es)? not correspond to a specified lemma", sortie):
        # (la correction nommée : le lecteur W33 portait « do\(es\) » — un motif
        # qui ne TIRE JAMAIS sur le message réel « does not correspond » ; la
        # faute latente découverte à l'épreuve du bac, corrigée ici)
        return "ERREUR — LEMME INTROUVABLE (nom erroné dans --lemma=)"
    return "INCOMPLETE (sans verdict)"


# ─────────────────────────────────────────────────────── le run d'une pièce
def courir(nom: str, argv: list[str], env: dict, cwd: pathlib.Path,
           budget: int, ulimit_kio: int, journal: Journal) -> dict:
    horodatage = maintenant_utc()
    pre = ["bash", "-c", f"ulimit -v {ulimit_kio} && exec \"$@\"", "--"]
    argv_complet = [str(a) for a in pre + argv]
    journal.note(f"[RUN] {nom} — budget {budget}s — mur virtuel {ulimit_kio/1048576:.1f} Gio")
    t0 = time.time()
    try:
        p = subprocess.run(argv_complet, capture_output=True, text=True,
                           timeout=budget, env=env, cwd=str(cwd))
        sortie = p.stdout + "\n--- STDERR ---\n" + p.stderr
        code = p.returncode
    except subprocess.TimeoutExpired as e:
        brut = e.stdout or b""
        sortie = (brut.decode(errors="replace") if isinstance(brut, bytes) else str(brut)) + "\n--- TIMEOUT ---\n"
        code = "TIMEOUT"
    duree = round(time.time() - t0, 3)
    entete = (f"=== RUN {nom} DEBUT {horodatage} duree_s={duree} exit={code} "
              f"budget_s={budget} ulimit_v_kio={ulimit_kio} ===\n")
    return {"nom": nom, "argv": [str(a) for a in argv], "debut": horodatage,
            "duree_s": duree, "exit": code, "sortie": entete + sortie}


# ──────────────────────────────────────────────────────────── le geste même
def cmd_auto(args) -> int:
    horodatage = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    travail = pathlib.Path.home() / f"triade-geste1-{horodatage}"
    travail.mkdir(parents=True, exist_ok=True)
    preuves = travail / f"preuves-geste1-{horodatage}"
    preuves.mkdir(exist_ok=True)
    journal = Journal(preuves / "journal.txt")

    print("═" * LARGEUR)
    print(f"TRIADE — LE GESTE MACHINE 0 CLIC (v100) — {maintenant_utc()}")
    print("les DIX PAIRES puis la composition L1a — le CONSIGNE-MAITRE.txt")
    print("═" * LARGEUR)

    # ── 0. le constat (fail-closed)
    journal.note("LE CONSTAT D'ABORD (fail-closed — jamais courir un kit vérolé).")
    if cmd_constater() != 0:
        journal.note("[ROUGE] le kit vérolé — LE GESTE REFUSE avant tout geste.")
        return 5
    journal.note("[VERT] le kit recoupé — les modèles sont ceux du dépôt.")

    # ── 1. l'emprise
    mem_kio = lire_memtotal_kio()
    mem_gio = mem_kio / 1048576
    hote = ram_hote_windows()
    journal.note(f"L'EMPRISE : {mem_gio:.1f} Gio visibles au WSL · l'hôte Windows : {hote} · "
                 f"{platform.system()} {platform.release()} · glibc {glibc_version()}.")
    if mem_gio < SEUIL_GIO:
        if args.smoke:
            journal.note(f"[SMOKE] LE SEUIL OUTREPASSÉ AU BAC : {mem_gio:.1f} Gio < {SEUIL_GIO} Gio — "
                         "l'autotest du mécanisme SEUL court (jamais un verdict de machine, "
                         "le mur du bac sera NOMMÉ — le précédent w35p5 : exit 251 à la paire 12).")
        else:
            journal.note(f"[ROUGE] LE SEUIL : {mem_gio:.1f} Gio visibles < {SEUIL_GIO} Gio — LE GESTE REFUSE")
            journal.note("  AVANT TOUT (le bac 4 Go buta à la paire 12 : un run sous le seuil")
            journal.note("  produirait un mur FAUX, jamais un verdict). LE REMÈDE NOMMÉ :")
            journal.note("  au Windows (fichier %UserProfile%\\.wslconfig) :")
            journal.note("      [wsl2]")
            journal.note("      memory=24GB")
            journal.note("  puis au PowerShell : wsl --shutdown ; rouvrir le WSL ; relancer l'exe.")
            return 4
    ecart_hote = ""
    try:
        nb = re.findall(r"([\d.]+)", hote)
        if nb and float(nb[0]) - mem_gio > 2.0:
            ecart_hote = (f"l'hôte porte {nb[0]} Go, le WSL n'en voit que {mem_gio:.1f} Gio — "
                          "le .wslconfig [wsl2] memory=24GB lèverait le mur de composition à ~24 Gio")
            journal.note(f"[ÉCART NOMMÉ] {ecart_hote}.")
            journal.note("  le moteur COURT QUAND MÊME (les paires sont valides à tout budget ≥ 11 Gio)")
            journal.note("  — la machine du maître ne se configure pas seule, le remède est ci-dessus.")
    except ValueError:
        pass
    ulimit_kio = int((mem_gio - RESERVE_GIO) * 1024 * 1024)
    journal.note(f"LE MUR VIRTUEL : ulimit -v = {ulimit_kio} Kio ({ulimit_kio/1048576:.1f} Gio = "
                 f"{mem_gio:.1f} − {RESERVE_GIO}) — la jauge physique n'atteindra PAS 100 %, c'est voulu.")

    # ── 2. la chaîne
    journal.note("LA CHAÎNE (espace utilisateur, zéro sudo — la procédure du bac § 3.5).")
    chaine = batir_chaine(journal)
    if chaine is None:
        journal.note("[ROUGE] la chaîne ne se bâtit pas — le geste refuse (fail-closed, l'écart nommé ci-dessus).")
        return 6
    tamarin, env = chaine

    # ── 3. les modèles recopiés au travail (l'ext4 natif, jamais /mnt/c lent)
    modele_local = travail / "modele"
    modele_local.mkdir(exist_ok=True)
    shutil.copy2(MODELE / MODELE_COMPOSITION, modele_local / MODELE_COMPOSITION)
    doss = modele_local / "paires"
    doss.mkdir(exist_ok=True)
    for ij in PAIRES:
        shutil.copy2(MODELE / "paires" / FICHIER_PAIRE.format(ij=ij), doss / FICHIER_PAIRE.format(ij=ij))
    journal.note(f"les modèles recopiés au travail ({modele_local}) — empreintes au scellé.")

    # ── 4. LES DIX PAIRES (au SMOKE : LA PAIRE 12 SEULE — le précédent du bac,
    #       le mécanisme seul, jamais un verdict de machine)
    budget_paire = 30 if args.smoke else args.budget_paire
    paires_courues = ["12"] if args.smoke else PAIRES
    journal.note(f"LES DIX PAIRES — budget {budget_paire}s chacune (l'ordre du CONSIGNE)"
                 + (" — MODE SMOKE : LA PAIRE 12 SEULE" if args.smoke else ""))
    runs: dict[str, dict] = {}
    for ij in paires_courues:
        piece = courir(
            f"paire-{ij}",
            [str(tamarin), "--prove", f"--lemma={LEMME_PAIRE.format(ij=ij)}",
             FICHIER_PAIRE.format(ij=ij)],
            env, doss, budget_paire, ulimit_kio, journal)
        piece["verdict"] = lire_verdict(piece["sortie"], ulimit_kio)
        (preuves / f"run-paire-{ij}.txt").write_text(piece["sortie"], encoding="utf-8")
        runs[f"paire-{ij}"] = piece
        journal.note(f"  paire {ij} : {piece['verdict']} (exit {piece['exit']}, {piece['duree_s']}s)")

    verifiees = sum(1 for ij in paires_courues if runs[f"paire-{ij}"]["verdict"] == "VERIFIED")

    # ── 5. LA COMPOSITION (si les dix vérifient — JAMAIS au SMOKE)
    piece_composition = None
    if args.smoke:
        journal.note("LA COMPOSITION : OMISE AU SMOKE (le mécanisme seul — jamais un verdict de machine).")
    elif args.sans_composition:
        journal.note("LA COMPOSITION : omise à la commande (--sans-composition) — nommé, jamais cacheté.")
    elif verifiees == len(PAIRES):
        budget_c = 30 if args.smoke else args.budget_compose
        journal.note(f"LES DIX ONT VÉRIFIÉ ({verifiees}/10) — LA COMPOSITION court "
                     f"({LEMME_COMPOSITION} au {MODELE_COMPOSITION}, budget {budget_c}s).")
        piece_composition = courir(
            "composition-L1a",
            [str(tamarin), "--prove", f"--lemma={LEMME_COMPOSITION}", MODELE_COMPOSITION],
            env, modele_local, budget_c, ulimit_kio, journal)
        piece_composition["verdict"] = lire_verdict(piece_composition["sortie"], ulimit_kio)
        (preuves / "run-composition-L1a.txt").write_text(piece_composition["sortie"], encoding="utf-8")
        journal.note(f"  composition : {piece_composition['verdict']} "
                     f"(exit {piece_composition['exit']}, {piece_composition['duree_s']}s)")
    else:
        journal.note(f"LES DIX N'ONT PAS TOUTES VÉRIFIÉ ({verifiees}/10) — LA COMPOSITION NE COURT PAS :")
        journal.note("  la frontière gagne son point — publié tel quel (la doctrine v0.39.0).")

    # ── 6. LE SCELLÉ
    journal.note("LE SCELLÉ : les sorties brutes + le journal + les empreintes + la synthèse.")
    synthese = {
        "geste": "GESTE 1 — la machine (les dix paires + la composition L1a)",
        "kit": "TRIADE_kit_geste1_machine_0clic_v100",
        "horodatage": horodatage,
        "machine": {"ram_visible_gio": round(mem_gio, 2), "ram_hote_windows": hote,
                    "ecart_wsl_hote": ecart_hote or None,
                    "os": f"{platform.system()} {platform.release()}",
                    "glibc": glibc_version(), "python": platform.python_version(),
                    "mur_virtuel_kio": ulimit_kio},
        "budgets": {"paire_s": budget_paire, "composition_s": None if args.sans_composition
                    else (30 if args.smoke else args.budget_compose)},
        "mode": "SMOKE (le mécanisme seul, jamais un verdict)" if args.smoke else "LE RUN",
        "paires": {ij: {"verdict": runs[f"paire-{ij}"]["verdict"],
                        "exit": runs[f"paire-{ij}"]["exit"],
                        "duree_s": runs[f"paire-{ij}"]["duree_s"]} for ij in paires_courues},
        "composition": (None if piece_composition is None else
                        {"verdict": piece_composition["verdict"],
                         "exit": piece_composition["exit"],
                         "duree_s": piece_composition["duree_s"]}),
    }
    (preuves / "synthese-geste1.json").write_text(
        json.dumps(synthese, ensure_ascii=False, indent=1), encoding="utf-8")

    empreintes = ["# LES EMPREINTES sha256 DU SCELLÉ (les pièces AU MOMENT DU scellé)",
                  f"# généré le {maintenant_utc()} par moteur_geste1.py v100"]
    for p in sorted(preuves.rglob("*")):
        if p.is_file():
            empreintes.append(f"{sha(p)}  {p.stat().st_size:>9}  {p.relative_to(preuves)}")
    (preuves / "empreintes.txt").write_text("\n".join(empreintes) + "\n", encoding="utf-8")

    lignes_rapport = [
        "=" * LARGEUR,
        f"LE RAPPORT DU GESTE MACHINE 0 CLIC — {horodatage}",
        "=" * LARGEUR,
        "",
        f"LA MACHINE : {mem_gio:.1f} Gio visibles au WSL · hôte Windows {hote} · "
        f"glibc {glibc_version()}",
        f"LE MUR VIRTUEL : ulimit -v {ulimit_kio/1048576:.1f} Gio (RAM − 1,5 Gio — "
        "la jauge physique reste < 100 %, c'est voulu)",
    ]
    if ecart_hote:
        lignes_rapport += ["", f"L'ÉCART NOMMÉ : {ecart_hote}."]
    lignes_rapport += ["", f"LES PAIRES COURUES (lemme l1e_paire_<ij>, budget "
                     f"{budget_paire}s chacune) :"]
    for ij in paires_courues:
        r = runs[f"paire-{ij}"]
        lignes_rapport.append(f"  paire {ij} : {r['verdict']}  (exit {r['exit']}, {r['duree_s']}s)")
    if args.smoke:
        lignes_rapport.append("  (MODE SMOKE : la paire 12 seule — le mécanisme, jamais un verdict)")
    lignes_rapport.append("")
    if piece_composition is not None:
        lignes_rapport.append(
            f"LA COMPOSITION ({LEMME_COMPOSITION} au {MODELE_COMPOSITION}) : "
            f"{piece_composition['verdict']} (exit {piece_composition['exit']}, "
            f"{piece_composition['duree_s']}s)")
        if piece_composition["verdict"] == "VERIFIED":
            lignes_rapport.append("  → L1a est DÉCOMPOSÉ-PROUVÉ : la ligne du registre le portera.")
        elif piece_composition["verdict"].startswith("INCOMPLETE"):
            lignes_rapport.append("  → le mur tient : la composition demeure L'ARGUMENT consigné")
            lignes_rapport.append("     + les dix sous-preuves (publiée telle quelle, l'écart nommé).")
    elif not args.sans_composition and not args.smoke and verifiees < len(paires_courues):
        lignes_rapport.append("LA COMPOSITION : ELLE N'A PAS COURU — une paire au moins a buté ;")
        lignes_rapport.append("  la frontière gagne son point, publié tel quel (la doctrine v0.39.0).")
    lignes_rapport += [
        "",
        "LES VERDICTS SONT LUS DES SORTIES BRUTES (run-paire-*.txt, run-composition-L1a.txt),",
        "JAMAIS TAPÉS. PREUVES-STATUTS.json se dérivera de ces pièces au labo.",
        "",
        "LE RETOUR : dépose preuves-geste1-" + horodatage + ".zip AU COFFRE /archive/test",
        "(la route du 06/12/2026) — le labo lira les pièces et consignera l'Entrée.",
        "=" * LARGEUR,
    ]
    (preuves / "rapport.txt").write_text("\n".join(lignes_rapport) + "\n", encoding="utf-8")

    # ── 7. le zip (au travail ET recopié au dossier du kit s'il est accessible)
    zip_travail = travail / f"preuves-geste1-{horodatage}.zip"
    with zipfile.ZipFile(zip_travail, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(preuves.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(travail))
    retour = ""
    try:
        zip_kit = ICI / zip_travail.name
        shutil.copy2(zip_travail, zip_kit)
        retour = str(zip_kit)
    except Exception as e:
        journal.note(f"[ÉCART] la copie au dossier du kit échoue ({e}) — le zip demeure au travail.")
    if not retour:
        retour = str(zip_travail)

    journal.note(f"LE ZIP DU RETOUR : {retour} ({zip_travail.stat().st_size:,} o).")
    print()
    print("═" * LARGEUR)
    print("LE BILAN")
    print("─" * LARGEUR)
    print(f"  machine : {mem_gio:.1f} Gio au WSL · hôte {hote} · mur {ulimit_kio/1048576:.1f} Gio")
    for ij in paires_courues:
        r = runs[f"paire-{ij}"]
        print(f"  paire {ij:2s} : {r['verdict'][:70]}")
    if piece_composition is not None:
        print(f"  composition : {piece_composition['verdict'][:70]}")
    elif not args.sans_composition and not args.smoke and verifiees < len(paires_courues):
        print("  composition : pas courue — la frontière gagne son point")
    print("─" * LARGEUR)
    print(f"  LE ZIP DU RETOUR : {retour}")
    print("  Dépose-le AU COFFRE /archive/test — le labo lira les pièces.")
    print("═" * LARGEUR)
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="TRIADE — le moteur 0 clic du geste machine (v100)")
    p.add_argument("--auto", action="store_true", help="le 0 clic (l'exe l'appelle)")
    p.add_argument("--constater", action="store_true", help="le manifeste seul")
    p.add_argument("--budget-paire", type=int, default=BUDGET_PAIRE)
    p.add_argument("--budget-compose", type=int, default=BUDGET_COMPOSE)
    p.add_argument("--sans-composition", action="store_true")
    p.add_argument("--smoke", action="store_true",
                   help="l'autotest du labo : budget 30s, le mécanisme seul, jamais un verdict")
    args = p.parse_args()
    if args.constater:
        return cmd_constater()
    return cmd_auto(args)


if __name__ == "__main__":
    sys.exit(main())
