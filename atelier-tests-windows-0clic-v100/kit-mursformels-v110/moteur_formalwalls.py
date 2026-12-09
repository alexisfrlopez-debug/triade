#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
TRIADE — LE MOTEUR 0 CLIC DES MURS FORMELS (v110)
================================================================================
LA COMMANDE DU MAÎTRE (le 09/12/2026 au soir) : « pour les tests windows, fais
des .exe GUI 0 clic ». Le présent moteur porte LE RUNBOOK du kit FORMAL-WALLS
v100 (la vague 36 P2 — TRIADE_kit_formal_walls_v100.zip, sha256 0f952ca5…) :
les CINQ gestes manuels rendus AUTONOMES au WSL du poste du maître.

LE MOTEUR EST AUTONOME : aucun clic, aucune question, aucun sudo, aucun
jeton. Les pièces du kit v100 demeurent BYTE-BYTE (les DIX paires
CF3-v3e-paire-12..45 aux empreintes scellées, le RUNBOOK, la COURBE,
l'analyseur bootstrap). Les pièces AJOUTÉES par le v110 pour l'autonomie :
CF3-v3d.spthy (la composition L1a — byte-byte du kit geste1, l'empreinte
consignée), CF3-v3.spthy (le rejeu L3 — byte-byte du kit W33),
table_operandes.py (le module qu'exige l'analyseur — byte-byte de
l'atelier-w35p1requal, posé au chemin que l'analyseur attend) — TOUTES
consignées au MANIFESTE v110.

LE RUNBOOK PORTÉ (RUNBOOK-FORMAL-WALLS.txt, la lettre) :
  [constat]  le MANIFESTE-KIT.txt recoupé pièce à pièce (fail-closed) ;
  [chaîne]   tamarin-prover 1.12.0 (le tarball officiel, sha256 ÉPINGLÉ) +
             maude 3.x EN CASCADE — la procédure geste1 reconduite à
             l'identique (zéro sudo, l'espace utilisateur) ;
  [paires]   LES DIX PAIRES (lemme l1e_paire_<ij>), budget 600 s chacune —
             la prescription du runbook, INCOMPLETE publié INCOMPLETE ;
  [compose]  LA COMPOSITION L1a (l1a_connaissance_par_reconstitution au
             CF3-v3d.spthy) aux CINQ TAILLES prescrites — ulimit -v aux
             quotients 2²⁰ consignés (11 744 051 · 14 680 064 · 23 068 672 ·
             51 904 512 · 85 983 232 Kio = 11,2 · 14,0 · 22,0 · 49,5 ·
             82,0 Gio) : le rejeu des cinq tailles CONSIGNE LES TEMPS AU
             MUR. Les tailles AU-DELÀ de la RAM visible sont NOMMÉES (le mur
             atteint est le mur PHYSIQUE, jamais le plafond prescrit —
             l'écart nommé, jamais habillé) ;
  [l3]       LE REJEU L3 (absence_de_destruction_par_corruption au CF3-v3.spthy
             — « L3 » au runbook ; le témoin d'antan : VERIFIED, 1 122 pas) ;
  [analyse]  le runs-JSON (les temps au mur par taille) scellé ; l'analyseur
             bootstrap invoqué DEUX FOIS tel quel : au runs-json neuf (VOS
             runs) et à la série d'antan (le témoin de l'outil) — la fusion
             à la série du labo vivra AU RETOUR (la classe C40 recompose).

LES VERDICTS : LUS DES SORTIES BRUTES, jamais tapés (le lecteur W33
reconduit byte-byte l'esprit — ses six voies éprouvées à la 552). La
frontière EST le résultat honnête (la doctrine v0.39.0) : INCOMPLETE au
mur publié TEL QUEL.

Commandes : --auto (le 0 clic, l'exe l'appelle) · --constater (le manifeste
seul) · --smoke (l'autotest du labo : la chaîne + UNE paire au budget 30 s +
le rejeu L3 — LE MÉCANISME SEUL, jamais un verdict de machine).
================================================================================
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import pathlib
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
KIT_V100 = ICI / "TRIADE_kit_formal_walls_v100"
MODELES = KIT_V100 / "modeles"
OUTILS = ICI / "outils"                 # la chaîne bâtie ici (espace utilisateur)
MODELE_COMPOSITION = ICI / "CF3-v3d.spthy"
MODELE_L3 = ICI / "CF3-v3.spthy"
ANALYSEUR = KIT_V100 / "analyseur_bootstrap_w36.py"

PAIRES = ["12", "13", "14", "15", "23", "24", "25", "34", "35", "45"]
LEMME_PAIRE = "l1e_paire_{ij}"
LEMME_COMPOSITION = "l1a_connaissance_par_reconstitution"
LEMME_L3 = "absence_de_destruction_par_corruption"   # « L3 » au runbook

BUDGET_PAIRE = 600          # le runbook § 2
BUDGET_COMPOSE = 14400      # le budget mur-L1a du notebook W33 (la 552)
BUDGET_L3 = 1800            # le témoin d'antan : ~31 s
BUDGET_TELECHARGE = 1800
RESERVE_GIO = 1.5

# les CINQ TAILLES prescrites (le runbook § 3 — les quotients 2²⁰ consignés)
TAILLES_MUR_KIO = [11_744_051, 14_680_064, 23_068_672, 51_904_512, 85_983_232]
GIO_PAR_TAILLE = {11_744_051: 11.2, 14_680_064: 14.0, 23_068_672: 22.0,
                  51_904_512: 49.5, 85_983_232: 82.0}

# ── La chaîne, épinglée (reconduite byte-byte du moteur geste1 — éprouvée au
#    poste du maître à l'Entrée 553) ─────────────────────────────────────────
TAMARIN_URL = ("https://github.com/tamarin-prover/tamarin-prover/releases/"
               "download/1.12.0/tamarin-prover-1.12.0-linux64-ubuntu.tar.gz")
TAMARIN_SHA = "201be06f469e47cff554df6ca93db8366fc2c69d70c61fcbd1370a1074b469c6"
DEBS_DEBIAN = {
    "maude_3.4-1_amd64.deb":
        "https://deb.debian.org/debian/pool/main/m/maude/maude_3.4-1_amd64.deb",
    "libbdd0c2_2.4+dfsg-2_amd64.deb":
        "https://deb.debian.org/debian/pool/main/libb/libbdd/libbdd0c2_2.4+dfsg-2_amd64.deb",
    "libtecla1t64_1.6.3-3.1_amd64.deb":
        "https://deb.debian.org/debian/pool/main/t/libtecla/libtecla1t64_1.6.3-3.1_amd64.deb",
    "libsigsegv2_2.14-1+b2_amd64.deb":
        "https://deb.debian.org/debian/pool/main/libs/libsigsegv/libsigsegv2_2.14-1+b2_amd64.deb",
}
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
# — reconduite byte-byte du moteur geste1 (éprouvée au poste, l'Entrée 553)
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
    """tamarin + maude en espace utilisateur — zéro sudo, zéro interaction."""
    OUTILS.mkdir(exist_ok=True)
    env = dict(os.environ)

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
                t.extractall(OUTILS, filter="data")
            except TypeError:
                t.extractall(OUTILS)
        os.chmod(tamarin, 0o755)
    r = subprocess.run([str(tamarin), "--version"], capture_output=True, text=True)
    journal.note(f"  tamarin au poste : {(r.stdout or r.stderr).strip()[:70]}")

    maude_root = OUTILS / "maude-root"
    bin_maude = maude_root / "usr" / "bin" / "maude"
    if not bin_maude.is_file():
        maude_root.mkdir(exist_ok=True)
        debs_dir = OUTILS / "debs"
        debs_dir.mkdir(exist_ok=True)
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
        if not bin_maude.is_file():
            journal.note("  [ROUGE] maude INTROUVABLE par aucune voie — le geste refuse (fail-closed).")
            journal.note("  le remède nommé : `sudo apt install maude` au WSL UNE FOIS (le paquet 3.x),")
            journal.note("  puis relancer — le moteur le trouvera au PATH du système.")
            return None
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
    """le lecteur du notebook 0-clic W33 — reconduit byte-byte l'esprit (la 552)."""
    if re.search(r"\bverified\b", sortie, re.I):
        return "VERIFIED"
    if re.search(r"falsified - found trace", sortie, re.I):
        return "FALSIFIED (trace trouvée)"
    if "Maude is not installed" in sortie or "does not exist (No such file" in sortie:
        return "ÉCHEC D'OUTIL (maude absent au PATH)"
    if re.search(r"out of memory|heap overflow|allocateMemory", sortie, re.I):
        if ulimit_kio:
            return (f"INCOMPLETE — MUR MÉMOIRE VIRTUELLE {ulimit_kio/1048576:.1f} Gio "
                    "(le mur virtuel posé par le run même — la jauge physique reste < 100 %, "
                    "le mur tranche avant le plafond, par construction)")
        return "INCOMPLETE — MUR MÉMOIRE (échec d'allocation)"
    if re.search(r"failed to create OS thread[: ]", sortie, re.I):
        if ulimit_kio:
            return (f"INCOMPLETE — MUR MÉMOIRE VIRTUELLE {ulimit_kio/1048576:.1f} Gio "
                    "(le mur trancha à la création d'un fil OS — la même cause, "
                    "la signature seconde, découverte au bac)")
        return "INCOMPLETE — MUR MÉMOIRE (fil OS refusé)"
    if "processing error" in sortie.lower():
        return "processing error"
    if re.search(r"do(es)? not correspond to a specified lemma", sortie):
        return "ERREUR — LEMME INTROUVABLE (nom erroné dans --lemma=)"
    return "INCOMPLETE (sans verdict)"


def courir(nom: str, argv: list[str], env: dict, cwd: pathlib.Path,
           budget: int, ulimit_kio: int | None, journal: Journal) -> dict:
    horodatage = maintenant_utc()
    if ulimit_kio is not None:
        pre = ["bash", "-c", f"ulimit -v {ulimit_kio} && exec \"$@\"", "--"]
    else:
        pre = ["bash", "-c", "exec \"$@\"", "--"]
    argv_complet = [str(a) for a in pre + argv]
    journal.note(f"[RUN] {nom} — budget {budget}s"
                 + (f" — mur virtuel {ulimit_kio/1048576:.1f} Gio" if ulimit_kio else ""))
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


# ──────────────────────────────────────────────────────────────── le geste même
def cmd_auto(args) -> int:
    horodatage = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    travail = pathlib.Path.home() / f"triade-mursformels-{horodatage}"
    travail.mkdir(parents=True, exist_ok=True)
    preuves = travail / f"preuves-mursformels-{horodatage}"
    preuves.mkdir(parents=True, exist_ok=True)
    journal = Journal(travail / "journal.txt")
    smoke = bool(getattr(args, "smoke", False))

    print("─" * LARGEUR)
    print("LE MOTEUR 0 CLIC DES MURS FORMELS (v110)" + (" — MODE SMOKE" if smoke else ""))
    print("─" * LARGEUR)
    journal.note("LE MOTEUR 0 CLIC DES MURS FORMELS (v110)"
                 + (" — MODE SMOKE (le mécanisme seul, JAMAIS un verdict de machine)" if smoke else ""))

    # [constat]
    if constater(journal) != 0:
        return 5

    # [emprise]
    try:
        memo_kio = lire_memtotal_kio()
        gio = memo_kio / 1048576
        journal.note(f"[emprise] la RAM visible au WSL : {gio:.1f} Gio "
                      f"({memo_kio:,} Kio) · l'hôte Windows : {ram_hote_windows()}")
        if gio < 11.0:
            if smoke:
                journal.note(f"[SMOKE] LE SEUIL OUTREPASSÉ NOMMÉ : le bac porte {gio:.1f} Gio "
                             "< le seuil 11 Gio — le SMOKE éprouve LE MÉCANISME SEUL, "
                             "JAMAIS un verdict de machine (la loi de la 552 reconduite ; "
                             "au poste du maître le seuil REFUSE avant tout geste).")
            else:
                journal.note(f"[ROUGE] LE SEUIL : le WSL voit {gio:.1f} Gio < 11 Gio — un run sous le "
                             "seil produirait un mur FAUX (le bac 4 Go buta à la paire 12 — la 552). "
                             "Le remède nommé : %UserProfile%\\.wslconfig → [wsl2] memory=24GB, "
                             "puis wsl --shutdown, rouvrir, relancer. Le moteur ne configure "
                             "JAMAIS la machine du maître.")
                return 4
    except RuntimeError as e:
        journal.note(f"[ROUGE] {e} — le moteur ne court qu'au WSL/Linux.")
        return 4

    # [chaîne]
    journal.note("[chaîne] la chaîne se bâtit en espace utilisateur (zéro sudo)…")
    chaine = batir_chaine(journal)
    if chaine is None:
        return 6
    tamarin, env = chaine

    resultats: dict[str, dict] = {}
    sorties_dir = preuves / "sorties-brutes"
    sorties_dir.mkdir(exist_ok=True)

    # [paires] — les DIX (le runbook § 2) ; au SMOKE : LA PAIRE 12 seule au budget 30 s
    paires = ["12"] if smoke else PAIRES
    budget_paire = 30 if smoke else BUDGET_PAIRE
    journal.note(f"[paires] LES {'PAIRE 12 SEULE (SMOKE, budget 30 s)' if smoke else 'DIX PAIRES'} — "
                 f"lemme l1e_paire_<ij>, budget {budget_paire} s chacune (la prescription)")
    for ij in paires:
        nom = f"paire-{ij}"
        modele = MODELES / f"CF3-v3e-paire-{ij}.spthy"
        if not modele.is_file():
            journal.note(f"[ROUGE] {modele.name} ABSENT — le kit vérolé, jamais couru.")
            return 5
        r = courir(nom, [str(tamarin), "--prove", f"--lemma={LEMME_PAIRE.format(ij=ij)}", str(modele)],
                  env, preuves, budget_paire, None, journal)
        verdict = lire_verdict(r["sortie"], None)
        journal.note(f"  {nom} → {verdict} ({r['duree_s']} s, exit {r['exit']})")
        (sorties_dir / f"run-{nom}.txt").write_text(r["sortie"], encoding="utf-8")
        resultats[nom] = {"verdict": verdict, "duree_s": r["duree_s"], "exit": r["exit"]}

    # [compose] — LA COMPOSITION aux CINQ TAILLES prescrites (le runbook § 3)
    if smoke:
        journal.note("[SMOKE] la composition OMISE au SMOKE (le plan : le mécanisme "
                     "seul — la composition appartient au poste du maître, jamais un "
                     "verdict du bac).")
    else:
        journal.note("[compose] LA COMPOSITION L1a aux CINQ TAILLES prescrites — "
                     "ulimit -v aux quotients 2²⁰ consignés ; les temps AU MUR se "
                     "consignent, la frontière est le résultat honnête.")
        memo_kio_visible = lire_memtotal_kio()
        mur_temps: dict[str, list] = {}
        for kio in TAILLES_MUR_KIO:
            gio_taille = GIO_PAR_TAILLE[kio]
            nom = f"composition-{gio_taille:g}Gio"
            if kio > memo_kio_visible:
                journal.note(f"  [ÉCART NOMMÉ] le plafond {gio_taille} Gio DÉPASSE la RAM "
                             f"visible {memo_kio_visible/1048576:.1f} Gio — le mur atteint "
                             f"sera le MUR PHYSIQUE, PAS le plafond prescrit ; le datum "
                             f"se consigne AVEC son écart (la machine {gio_taille} Gio "
                             f"— l'A100 — mesura son plafond à elle).")
            r = courir(nom, [str(tamarin), "--prove", f"--lemma={LEMME_COMPOSITION}",
                             str(MODELE_COMPOSITION)],
                      env, preuves, BUDGET_COMPOSE, kio, journal)
            verdict = lire_verdict(r["sortie"], kio)
            journal.note(f"  {nom} → {verdict} ({r['duree_s']} s au mur, exit {r['exit']})")
            (sorties_dir / f"run-{nom}.txt").write_text(r["sortie"], encoding="utf-8")
            resultats[nom] = {"verdict": verdict, "duree_s": r["duree_s"], "exit": r["exit"],
                              "ulimit_kio": kio, "mur_physique": kio > memo_kio_visible}
            if verdict.startswith("INCOMPLETE — MUR"):
                mur_temps[f"{gio_taille}"] = [r["duree_s"]]
            elif verdict == "VERIFIED":
                journal.note(f"  [DOCTRINE] la composition VÉRIFIA au plafond {gio_taille} Gio — "
                             "L1a DÉCOMPOSÉ-PROUVÉ à cette taille : l'ÉVÉNEMENT nommé, "
                             "publié tel quel (le mur ne trança pas).")

    # [l3] — LE REJEU L3 (le runbook § 4 ; le témoin d'antan : VERIFIED 1 122 pas)
    journal.note(f"[l3] LE REJEU L3 ({LEMME_L3} — « L3 » au runbook ; le témoin "
                 "d'antan : VERIFIED, 1 122 pas)")
    r = courir("rejeu-L3", [str(tamarin), "--prove", f"--lemma={LEMME_L3}", str(MODELE_L3)],
               env, preuves, BUDGET_L3, None, journal)
    verdict_l3 = lire_verdict(r["sortie"], None)
    pas = re.search(r"verified \((\d+) steps?\)", r["sortie"], re.I)
    journal.note(f"  rejeu-L3 → {verdict_l3}"
                 + (f", {pas.group(1)} pas" if pas else "")
                 + f" ({r['duree_s']} s)")
    (sorties_dir / "run-rejeu-L3.txt").write_text(r["sortie"], encoding="utf-8")
    resultats["rejeu-L3"] = {"verdict": verdict_l3, "duree_s": r["duree_s"], "exit": r["exit"],
                             "pas": int(pas.group(1)) if pas else None}

    # [analyse] — le runs-json scellé + l'analyseur invoqué DEUX FOIS tel quel
    runs_json = preuves / f"runs-formalwalls-{horodatage}.json"
    runs_data = {}
    if not smoke:
        for nom, d in resultats.items():
            if nom.startswith("composition-") and d.get("verdict", "").startswith("INCOMPLETE — MUR"):
                runs_data[nom.replace("composition-", "").replace("Gio", "")] = [d["duree_s"]]
    runs_json.write_text(json.dumps(runs_data, indent=2), encoding="utf-8")
    journal.note(f"[analyse] le runs-json scellé ({len(runs_data)} taille(s) au mur).")
    if not smoke and runs_data:
        for etiquette, extra in (("les runs neufs", ["--runs-json", str(runs_json)]),):
            journal.note(f"[analyse] l'analyseur bootstrap invoqué ({etiquette}) — TEL QUEL, jamais contourné.")
            p = subprocess.run([sys.executable, str(ANALYSEUR)] + extra,
                               capture_output=True, text=True, cwd=str(travail))
            (preuves / f"analyseur-{etiquette.replace(' ', '-')}.txt").write_text(
                f"exit={p.returncode}\n\n{p.stdout}\n{p.stderr}", encoding="utf-8")
            journal.note(f"[analyse] l'analyseur rendit exit {p.returncode} — sa sortie consignée verbatim.")
    journal.note("[analyse] l'analyseur au TÉMOIN D'ANTAN (la série consignée, sans runs neufs) "
                 "— l'épreuve de l'outil même.")
    p = subprocess.run([sys.executable, str(ANALYSEUR)], capture_output=True, text=True, cwd=str(travail))
    (preuves / "analyseur-temoin-antan.txt").write_text(
        f"exit={p.returncode}\n\n{p.stdout}\n{p.stderr}", encoding="utf-8")
    journal.note(f"[analyse] l'analyseur au témoin : exit {p.returncode} — consigné verbatim.")

    # [le scellé]
    journal.note("LE SCELLÉ : les sorties brutes + le journal + les empreintes + la synthèse.")
    synthese = {
        "moteur": "moteur_formalwalls.py v110",
        "horodatage": horodatage,
        "mode": "SMOKE" if smoke else "REEL",
        "ram_visible_kio": lire_memtotal_kio() if not smoke else None,
        "ram_hote_windows": None if smoke else ram_hote_windows(),
        "resultats": resultats,
        "runs_json": runs_data,
        "la_loi": "les verdicts LUS des sorties brutes, jamais tapés ; INCOMPLETE au mur "
                  "publié TEL QUEL (la doctrine v0.39.0 — la frontière est le résultat "
                  "honnête) ; la fusion à la série du labo vit AU RETOUR (la classe C40).",
    }
    (preuves / "synthese-mursformels.json").write_text(
        json.dumps(synthese, ensure_ascii=False, indent=2), encoding="utf-8")
    empreintes = ["# LES EMPREINTES sha256 DU SCELLÉ (les pièces AU MOMENT DU scellé)",
                  f"# le run {horodatage}"]
    for p in sorted(preuves.rglob("*")):
        if p.is_file():
            empreintes.append(f"{sha(p)}  {p.stat().st_size:>9}  {p.relative_to(preuves)}")
    (preuves / "empreintes.txt").write_text("\n".join(empreintes) + "\n", encoding="utf-8")
    shutil.copy2(travail / "journal.txt", preuves / "journal.txt")

    # [le zip]
    zip_travail = travail / f"preuves-mursformels-{horodatage}.zip"
    with zipfile.ZipFile(zip_travail, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(preuves.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(preuves))
    shutil.copy2(zip_travail, ICI / zip_travail.name)
    journal.note(f"[VERT] {zip_travail.name} posé AU DOSSIER DU KIT "
                 f"({zip_travail.stat().st_size} o).")
    journal.note("LE RETOUR : dépose preuves-mursformels-" + horodatage + ".zip AU COFFRE "
                 "/test — le labo lira les pièces, dérivera PREUVES-STATUTS.json, "
                 "consignera l'Entrée.")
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
