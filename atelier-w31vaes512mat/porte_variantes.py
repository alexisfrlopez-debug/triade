#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""porte_variantes.py — LES QUATRE PORTES PAR VARIANTE (W31VAES512MAT, le
prompt 5 ; le plan gelé §3 : UNE VARIANTE SANS SES QUATRE PORTES VERTES NE SE
MESURE PAS).

Les portes (chaque variante à SON process frais, gcc -O2 -lcrypto) :
  1. CAVP 20/20 (--kat, les vecteurs dorés NIST, l'octet pour octet, le tag
     compris) ;
  2. ROUNDTRIP (--roundtrip, chiffre → EVP déchiffré, l'identité + le tag) ;
  3. SESSION (--session-vert, la convention recoupée) ;
  4. MUTANT REFUSÉ (--negatif-mutant au binaire muté : la mutation pointée
     DOIT être attrapée — une porte aveugle est une porte morte).

La pièce : portes-variantes.json (le verdict par variante × porte, recomposé,
aucun statut tapé).
"""
import json
import pathlib
import subprocess

ICI = pathlib.Path(__file__).resolve().parent
VARIANTES = ["ctr2-kar8-unroll1", "ctr4-kar8-unroll1", "ctr2-kar2-unroll1",
             "ctr2-kar4-unroll1", "ctr2-kar8-unroll2", "ctr2-kar8-unroll4"]


DRAPEAUX = ["-mavx512f", "-mavx512bw", "-mavx512vl", "-mvaes", "-mvpclmulqdq"]


def commande(cmd, dossier):
    p = subprocess.run(cmd, cwd=dossier, capture_output=True, text=True, timeout=300)
    return p.returncode, (p.stdout + p.stderr).strip().splitlines()


def portes_de(nom: str) -> dict:
    dossier = ICI / f"variante-{nom}"
    verdict = {"variante": nom, "portes": {}}

    # la construction : la variante ET son mutant, gcc -O2 -lcrypto aux drapeaux VAES512
    rc_build, _ = commande(["gcc", "-O2", *DRAPEAUX, "-o", "couloir", "couloir.c",
                            "couloir.S", "-lcrypto"], dossier)
    if rc_build != 0:
        verdict["portes"]["compilation"] = "ROUGE — la variante ne compile pas"
        return verdict
    verdict["portes"]["compilation"] = "VERT"
    rc_build_m, _ = commande(["gcc", "-O2", *DRAPEAUX, "-o", "couloir_mut", "couloir.c",
                               "couloir_mut.S", "-lcrypto"], dossier)
    if rc_build_m != 0:
        verdict["portes"]["compilation_mutant"] = "ROUGE — le mutant ne compile pas"
        return verdict
    verdict["portes"]["compilation_mutant"] = "VERT"

    for porte, mode in [("cavp_20_20", "--kat"), ("roundtrip", "--roundtrip"),
                        ("session", "--session-vert")]:
        rc, sortie = commande([f"./couloir", mode], dossier)
        verdict["portes"][porte] = {
            "code": rc,
            "sortie": sortie[-1] if sortie else "",
            "verdict": "VERT" if rc == 0 else "ROUGE",
        }

    rc_m, sortie_m = commande([f"./couloir_mut", "--negatif-mutant"], dossier)
    verdict["portes"]["mutant_refuse"] = {
        "code": rc_m,
        "sortie": sortie_m[-1] if sortie_m else "",
        "verdict": "VERT (REFUSÉ)" if rc_m == 0 else "ROUGE (le mutant PAS attrapé !)",
    }
    return verdict


def main():
    rapport = {"horodatage": __import__("datetime").datetime.now(
                   __import__("datetime").timezone.utc).isoformat(timespec="seconds"),
               "variantes": []}
    verts = 0
    for nom in VARIANTES:
        v = portes_de(nom)
        ok = all(p.get("verdict", "ROUGE").startswith("VERT")
                 for p in v["portes"].values() if isinstance(p, dict))
        ok = ok and v["portes"].get("compilation") == "VERT" \
             and v["portes"].get("compilation_mutant") == "VERT"
        v["quatre_portes"] = "VERTES — la variante se MESURE" if ok else "ROUGES — JAMAIS mesurée"
        verts += 1 if ok else 0
        rapport["variantes"].append(v)
        print(f"[{nom}] {'4/4 PORTES VERTES' if ok else 'UNE PORTE ROUGE — voir la pièce'}")

    rapport["total_vertes"] = verts
    rapport["total"] = len(VARIANTES)
    (ICI / "portes-variantes.json").write_text(
        json.dumps(rapport, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"[écrit] portes-variantes.json — {verts}/{len(VARIANTES)} variantes aux quatre portes vertes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
