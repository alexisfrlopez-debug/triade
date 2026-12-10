#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pilote_bras_colab.py — LE PILOTE DES BRAS COLAB W31, PAR TRANCHES (la
commande du maître « go pour les bras colab, en CLI via ta sandbox si
possible »). LA LEÇON DU BAC : les processus d'arrière-plan meurent au labo —
le run ne vit donc PAS d'un trait local : le runtime Colab (assigné au nbh
PERSISTANT) vit ENTRE les tranches, la campagne court DÉTACHÉE AU BORD
(l'enveloppeur veille à sa fin), et chaque verbe du pilote fait UN geste
borné (≤ ~9 min) :

  lancer   — la vague T4 tentée (bornée) + le notebook porté + les cellules
             1-3 (le poste, les deps, le kit au coffre) ;
  servir   — les cellules 4-5 (le GGUF, le serving, la porte de parole) ;
  campagne — la cellule 6 (LE LANCEUR DÉTACHÉ) — secondes ;
  poller   — lit le journal de la campagne (le fichier lu au bord), attend
             jusqu'à --minutes, rend le verdict (ENCOURS/FINI/ROUGE) ;
  clore    — les cellules 7-8 (le retour au /test + le bilan) + LE RAPATRIE
             au labo (recops byte-byte) + LA DÉSASSIGNATION ;
  nettoyer — la désassignation seule (l'hygiène, même si le run a refusé).

Chaque verbe RÉ-ASSIGNE AU MÊME nbh (le réconciliateur du CLI rend le MÊME
runtime avec un jeton de proxy NEUF). Les cellules du notebook sont
AUTONOMES (fichiers d'état au /content) — la preuve des tranches."""
import argparse
import hashlib
import json
import pathlib
import sys
import time
import uuid

LABO = pathlib.Path("/home/z/my-project")
DOS = LABO / "work" / "bras-colab-w31"
sys.path.insert(0, str(LABO / "depot" / "atelier-pilote-campagne-v105"))

import pilote_campagne_v105 as P                    # le patron, importé TEL QUEL
from pilote_campagne_v105 import (                  # noqa: E402
    charge_jeton_colab, PorteFichiers)


def journal_de(famille: str):
    """Le journal du pilote RÉDIRIGÉ au dossier du bras — les événements du
    patron (cellule-début/fin, sorties) et les nôtres n'en font QU'UN."""
    P.DOS_RUN = DOS
    P.JOURNAL = DOS / f"journal-pilote-{famille}.jsonl"
    return P.journal


def sha256f(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for m in iter(lambda: f.read(1 << 20), b""):
            h.update(m)
    return h.hexdigest()


# ─────────── l'assignation : la vague bornée, le nbh persistant ────────────
def charge_nbh(famille: str) -> uuid.UUID:
    chemin = DOS / f"nbh-{famille}.txt"
    if chemin.exists():
        return uuid.UUID(chemin.read_text().strip())
    nbh = uuid.uuid4()
    chemin.write_text(str(nbh) + "\n")
    return nbh


def assigne(creds, famille: str, minutes: float):
    """L'assignation AU MÊME nbh (le réconciliateur : le MÊME runtime, un jeton
    de proxy NEUF) ; la vague T4 tentée DANS LA TRANCHE (chaque refus nommé),
    jamais au-delà — la tranche suivante reprendra."""
    nbh = charge_nbh(famille)
    borne = time.monotonic() + minutes * 60
    tentative = 0
    while True:
        tentative += 1
        try:
            client, res = P.demande_runtime(creds, gpu=True, nbh=nbh)
            P.journal("runtime-assigné", famille=famille, tentative=tentative,
                      endpoint=res.endpoint)
            if tentative > 1:
                P.journal("vague-passée", tentative=tentative)
            return client, res
        except SystemExit as e:                     # REFUS-412 (TooManyAssignments)
            P.journal("refus-412", tentative=tentative, message=str(e)[:160])
        except Exception as e:                      # Service Unavailable et ses sœurs
            P.journal("refus-assignation", tentative=tentative,
                      erreur=e.__class__.__name__, message=str(e)[:160])
        if time.monotonic() >= borne:
            raise SystemExit(f"VAGUE-T4 : la tranche close sans assignation "
                             f"({tentative} refus nommés au journal) — relance la "
                             f"tranche « lancer », la vague reprendra.")
        time.sleep(45)


# ─────────── l'exécution des cellules choisies d'un notebook ────────────
def execute_cellules(url_proxy, token, notebook: pathlib.Path, indices, muets_min: float):
    """Les cellules de code CHOISIES du notebook, d'un trait, dans l'ordre (le
    patron du v105 : les sorties diffusées au journal TELLES QUELLES, un ROUGE
    nommé CELLULE-i-ROUGE, le kernel tué enfin)."""
    nb = json.loads(notebook.read_text(encoding="utf-8"))
    cellules = [(i, "".join(c["source"])) for i, c in enumerate(nb["cells"])
                if c["cell_type"] == "code"]
    P.journal("cellules-ouvertes", notebook=notebook.name,
              sha256=sha256f(notebook), cellules=[f"{i}:{j}" for i, j in indices],
              muets_min=muets_min)
    from colab_cli.runtime import ColabRuntime
    runtime = ColabRuntime(url_proxy, token)
    try:
        P.journal("kernel-vivant", kernel_id=runtime.kernel_id)
        for i, j in indices:
            source = next(s for k, s in cellules if k == i)
            P.journal("cellule-début", cellule=i, tranche=j, caracteres=len(source))
            t0 = time.monotonic()

            def flux(msg, _i=i):
                t = msg.get("output_type")
                if t == "stream":
                    texte = "".join(msg.get("text", []))
                    if texte.strip():
                        P.journal("cellule-sortie", cellule=_i, sortie=texte[-3000:])
                elif t in ("error",):
                    P.journal("cellule-erreur", cellule=_i,
                              nom=msg.get("ename"), valeur=str(msg.get("evalue"))[:300])
                elif t == "execute_result":
                    texte = str(msg.get("data", {}).get("text/plain", ""))[:3000]
                    if texte.strip():
                        P.journal("cellule-résultat", cellule=_i, sortie=texte)

            sorties = runtime.execute_code(source, output_hook=flux,
                                           timeout=muets_min * 60)
            erreurs = [o for o in sorties if o.get("output_type") == "error"]
            P.journal("cellule-fin", cellule=i, duree_s=round(time.monotonic() - t0, 1),
                      erreurs=len(erreurs))
            if erreurs:
                for e in erreurs:
                    print(f"[pilote] CELLULE {i} ROUGE : {e.get('ename')} : "
                          f"{str(e.get('evalue'))[:300]}")
                raise SystemExit(f"CELLULE-{i}-ROUGE : le notebook a refusé à la cellule "
                                 f"{i} — le journal du pilote porte la trace TELLE QUELLE.")
    finally:
        try:
            runtime.stop(shutdown_kernel=True)
            P.journal("kernel-tu")
        except Exception as e:
            P.journal("kernel-tu-manqué", erreur=e.__class__.__name__)


# ───────────────────────── les verbes du pilote ─────────────────────────
VERBES = {}


def verbe(nom):
    def deco(f):
        VERBES[nom] = f
        return f
    return deco


@verbe("lancer")
def cmd_lancer(args):
    """LA VAGUE (bornée) + le notebook porté + les cellules 1-3."""
    journal_de(args.famille)
    notebook = DOS / f"Campagne-BrasColab-W31-{args.famille}-VIVANTE.ipynb"
    if not notebook.exists():
        raise SystemExit(f"NOTEBOOK-ABSENT : {notebook}")
    P.journal("tranche-début", verbe="lancer", famille=args.famille,
              notebook=notebook.name, sha256=sha256f(notebook))
    creds = charge_jeton_colab()
    client, res = assigne(creds, args.famille, args.minutes)
    try:
        porte = PorteFichiers(res.runtime_proxy_info.url, res.runtime_proxy_info.token)
        porte.depot("/content/" + notebook.name, notebook.read_bytes())
        P.journal("notebook-porté", chemin="/content/" + notebook.name,
                  sha256=sha256f(notebook))
        nb = json.loads(notebook.read_text())
        indices_codes = [(i, j) for j, (i, c) in enumerate(
            [(i, c) for i, c in enumerate(nb["cells"]) if c["cell_type"] == "code"])]
        execute_cellules(res.runtime_proxy_info.url, res.runtime_proxy_info.token,
                         notebook, indices_codes[:3], args.muets_min)
        P.journal("tranche-fin", verbe="lancer")
        return 0
    finally:
        pass      # JAMAIS de désassignation ici : le runtime vit entre les tranches


@verbe("servir")
def cmd_servir(args):
    """Les cellules 4-5 : le GGUF + le serving + la porte de parole.
    LA GARDE RUNTIME-FRAIS (la faute d'antan 10:09, nommée) : le runtime MORT
    rend un /content VIDE — parametres.json absent, la cellule fautive morte
    au premier geste. Le SOCLE (cellules 1-4) est REJOUÉ D'ABORD, le journal
    nomme le geste — le run ne meurt plus au bord."""
    journal_de(args.famille)
    notebook = DOS / f"Campagne-BrasColab-W31-{args.famille}-VIVANTE.ipynb"
    P.journal("tranche-début", verbe="servir", famille=args.famille)
    creds = charge_jeton_colab()
    client, res = assigne(creds, args.famille, args.minutes)
    try:
        nb = json.loads(notebook.read_text())
        indices_codes = [(i, j) for j, (i, c) in enumerate(
            [(i, c) for i, c in enumerate(nb["cells"]) if c["cell_type"] == "code"])]
        porte = PorteFichiers(res.runtime_proxy_info.url, res.runtime_proxy_info.token)
        indices = indices_codes[3:5]
        try:
            porte.lit("/content/parametres.json")
        except Exception as e:
            P.journal("runtime-frais", erreur=e.__class__.__name__,
                      detail="parametres.json absent — le SOCLE (cellules 1-4) "
                             "rejoué d'abord, la faute d'antan 10:09 nommée")
            indices = indices_codes[:5]
        execute_cellules(res.runtime_proxy_info.url, res.runtime_proxy_info.token,
                         notebook, indices, args.muets_min)
        P.journal("tranche-fin", verbe="servir")
        return 0
    finally:
        pass


@verbe("campagne")
def cmd_campagne(args):
    """La cellule 6 : LE LANCEUR DÉTACHÉ (la campagne au bord, secondes).
    LA MÊME GARDE RUNTIME-FRAIS : un bord vide (le runtime mort d'antan)
    se reconstruit d'un trait — socle + serving + lanceur."""
    journal_de(args.famille)
    notebook = DOS / f"Campagne-BrasColab-W31-{args.famille}-VIVANTE.ipynb"
    P.journal("tranche-début", verbe="campagne", famille=args.famille)
    creds = charge_jeton_colab()
    client, res = assigne(creds, args.famille, args.minutes)
    try:
        nb = json.loads(notebook.read_text())
        indices_codes = [(i, j) for j, (i, c) in enumerate(
            [(i, c) for i, c in enumerate(nb["cells"]) if c["cell_type"] == "code"])]
        porte = PorteFichiers(res.runtime_proxy_info.url, res.runtime_proxy_info.token)
        indices = [indices_codes[5]]
        try:
            porte.lit("/content/parametres.json")
        except Exception as e:
            P.journal("runtime-frais", erreur=e.__class__.__name__,
                      detail="parametres.json absent — socle + serving + lanceur "
                             "rejoués d'un trait, la faute d'antan 10:09 nommée")
            indices = indices_codes[:6]
        execute_cellules(res.runtime_proxy_info.url, res.runtime_proxy_info.token,
                         notebook, indices, args.muets_min)
        P.journal("tranche-fin", verbe="campagne")
        return 0
    finally:
        pass


@verbe("poller")
def cmd_poller(args):
    """Le journal de la campagne lu au bord, l'attente bornée, le verdict :
    ENCOURS · FINI (code 0) · ROUGE (code != 0)."""
    journal_de(args.famille)
    creds = charge_jeton_colab()
    client, res = assigne(creds, args.famille, args.minutes)
    porte = PorteFichiers(res.runtime_proxy_info.url, res.runtime_proxy_info.token)
    try:
        borne = time.monotonic() + args.minutes * 60
        while True:
            etat = etat_campagne(porte)
            P.journal("poll", famille=args.famille,
                      lignes=etat["lignes"][-1:] and etat["lignes"][-1][:120],
                      finie=etat["finie"], code=etat["code"])
            if etat["finie"]:
                if etat["code"] == "0":
                    P.journal("campagne-close", code=0)
                    print("[poller] FINI — la campagne a rendu ses pièces (code 0)")
                    return 0
                P.journal("campagne-rouge", code=etat["code"])
                print(f"[poller] ROUGE — la campagne a refusé (code {etat['code']})")
                return 3
            if time.monotonic() >= borne:
                print(f"[poller] ENCOURS — {etat['lignes'][-1][:120] if etat['lignes'] else '(journal muet)'}")
                return 1
            time.sleep(min(30, max(5, args.minutes * 60 / 20)))
    finally:
        pass


def etat_campagne(porte: PorteFichiers):
    lignes, finie, code = [], False, None
    try:
        journal = porte.lit("/content/journal-campagne.txt").decode("utf-8",
                                                                    errors="replace")
        lignes = [l for l in journal.splitlines() if l.strip()]
    except Exception as e:
        P.journal("journal-campagne-illisible", erreur=e.__class__.__name__)
    try:
        porte.lit("/content/campagne-code.txt")
        finie, code = True, porte.lit("/content/campagne-code.txt").decode().strip()
    except Exception:
        pass
    return {"lignes": lignes, "finie": finie, "code": code}


@verbe("clore")
def cmd_clore(args):
    """Les cellules 7-8 (le retour au /test + le bilan) + LE RAPATRIE + LA
    DÉSASSIGNATION (l'hygiène : le poste rendu propre, même si le run a refusé).
    La cellule 6 BIS (L'ATTENTE — la cellule du run à la main) est SAUTÉE :
    le pilote poll par tranches (le verbe poller)."""
    journal_de(args.famille)
    notebook = DOS / f"Campagne-BrasColab-W31-{args.famille}-VIVANTE.ipynb"
    P.journal("tranche-début", verbe="clore", famille=args.famille)
    creds = charge_jeton_colab()
    client, res = assigne(creds, args.famille, args.minutes)
    try:
        nb = json.loads(notebook.read_text())
        indices_codes = [(i, j) for j, (i, c) in enumerate(
            [(i, c) for i, c in enumerate(nb["cells"]) if c["cell_type"] == "code"])]
        execute_cellules(res.runtime_proxy_info.url, res.runtime_proxy_info.token,
                         notebook, indices_codes[7:9], args.muets_min)
        porte = PorteFichiers(res.runtime_proxy_info.url, res.runtime_proxy_info.token)
        pieces = rapatrie_les_preuves(porte, args.famille)
        P.journal("tranche-fin", verbe="clore", pieces=[p.name for p in pieces])
        print(f"\n[pilote] LE BRAS {args.famille} EST CLOSE — pièces au labo :")
        for p in pieces:
            print("   ", p)
        return 0
    finally:
        try:
            client.unassign(res.endpoint)
            P.journal("runtime-désassigné", endpoint=res.endpoint)
        except Exception as e:
            P.journal("runtime-désassigné-manqué", erreur=e.__class__.__name__)


@verbe("nettoyer")
def cmd_nettoyer(args):
    """La désassignation seule (l'hygiène d'abord — même si le run a refusé)."""
    journal_de(args.famille)
    creds = charge_jeton_colab()
    client, res = assigne(creds, args.famille, args.minutes)
    try:
        print(f"[nettoyer] le runtime {res.endpoint} désassigné — le poste rendu propre")
        return 0
    finally:
        try:
            client.unassign(res.endpoint)
            P.journal("runtime-désassigné", endpoint=res.endpoint)
        except Exception as e:
            P.journal("runtime-désassigné-manqué", erreur=e.__class__.__name__)


def rapatrie_les_preuves(porte: PorteFichiers, famille: str):
    """Le zip de preuves du bras + le rapport du poste, tirés du bord,
    recoupés au sha256 DEUX fois (la pièce relue)."""
    DOS.mkdir(parents=True, exist_ok=True)
    try:
        kit = porte.liste("/content/kit")
        noms_zip = [f["name"] for f in kit.get("content", [])
                    if f["type"] == "file"
                    and f["name"].startswith(f"preuves-openweights-{famille}-")]
    except Exception as e:
        raise SystemExit(f"KIT-ILLISIBLE : la liste du /content/kit a manqué "
                         f"({e.__class__.__name__}) — le journal porte la trace.")
    if not noms_zip:
        raise SystemExit(f"ZIP-ABSENT : aucun preuves-openweights-{famille}-*.zip au "
                         "/content/kit — la cellule 7 n'a pas rendu sa pièce.")
    nom_zip = sorted(noms_zip)[-1]
    blob = porte.lit(f"/content/kit/{nom_zip}")
    relu = porte.lit(f"/content/kit/{nom_zip}")
    if hashlib.sha256(blob).hexdigest() != hashlib.sha256(relu).hexdigest():
        raise SystemExit("RECOP-ROUGE : le zip relu du bord diverge — reprends.")
    dest_zip = DOS / nom_zip
    dest_zip.write_bytes(blob)
    P.journal("pièce-rapatriée", piece=nom_zip, octets=len(blob),
              sha256=hashlib.sha256(blob).hexdigest()[:16] + "…")
    pieces = [dest_zip]
    try:
        rapport = porte.lit("/content/rapport-poste.txt")
    except Exception:
        rapport = None
    if rapport:
        ts = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
        dest_rapport = DOS / f"rapport-poste-w31-{famille}-{ts}.txt"
        dest_rapport.write_bytes(rapport)
        pieces.append(dest_rapport)
        P.journal("pièce-rapatriée", piece=dest_rapport.name, octets=len(rapport))
    return pieces


def main():
    ap = argparse.ArgumentParser(description="le pilote des bras Colab W31, PAR TRANCHES")
    sub = ap.add_subparsers(dest="verbe", required=True)
    for nom in ("lancer", "servir", "campagne", "poller", "clore", "nettoyer"):
        s = sub.add_parser(nom)
        s.add_argument("--famille", required=True,
                       choices=["qwen7b", "qwen14b", "tierce", "sftdpo"])
        s.add_argument("--minutes", type=float, default=8.0,
                       help="la borne de la tranche (défaut 8 min)")
        s.add_argument("--muets-min", type=float, default=25.0)
    args = ap.parse_args()
    return VERBES[args.verbe](args)


if __name__ == "__main__":
    sys.exit(main())
