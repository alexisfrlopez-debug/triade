#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""porte_ctr4mca.py — LES PORTES DE LA VARIANTE ctr4-mca AU BAC (W35P4VAES ;
la pièce portes-ctr4mca.json — chaque verdict REJOUÉ, aucun statut tapé).
Au métal, les portes SONT re-passées au silicium de la mesure (le lanceur)."""
import json, pathlib, subprocess, datetime
ICI = pathlib.Path(__file__).resolve().parent
D = ICI / "variante-ctr4-mca"
F = ["-O2", "-mavx512f", "-mavx512bw", "-mavx512dq", "-mavx512vl", "-mvaes", "-mvpclmulqdq", "-maes"]

def run(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=600)
    return p.returncode, (p.stdout + p.stderr).strip().splitlines()

porte = {"horodatage": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
         "variante": "ctr4-mca (PIPE-MCA, dérivée de ctr4-kar8-unroll1)", "portes": {}}
# la construction
rc, _ = run(["gcc", *F, "-o", "couloir", "couloir.c", "couloir.S", "-lcrypto"], D)
rcm, _ = run(["gcc", *F, "-o", "couloir_mut", "couloir.c", "couloir_mut.S", "-lcrypto"], D)
porte["portes"]["compilation"] = "VERT" if rc == 0 and rcm == 0 else "ROUGE"
# les quatre portes
for nom, cmd, attendu in [
    ("CAVP 20/20 (les vecteurs dorés NIST reconduits, octet pour octet, le tag compris)", ["./couloir", "--kat"], 0),
    ("ROUNDTRIP (chiffre → EVP déchiffré, l'identité + le tag)", ["./couloir", "--roundtrip"], 0),
    ("SESSION (la convention recoupée octet pour octet)", ["./couloir", "--session-vert"], 0),
]:
    rc, out = run(cmd, D)
    porte["portes"][nom] = {"verdict": "VERT" if rc == attendu else "ROUGE",
                            "derniere_ligne": out[-1] if out else ""}
rc, out = run(["./couloir_mut", "--negatif-mutant"], D)
porte["portes"]["MUTANT REFUSÉ (la mutation pointée off_b 0x040→0x048)"] = {
    "verdict": "VERT" if rc == 0 else "ROUGE", "derniere_ligne": out[-1] if out else ""}
# la parité FIPS 197 256/256
rc, out = run(["./parite_fips197"], ICI)
porte["portes"]["PARITÉ FIPS 197 (canonique C.3 + 256 clés vs OpenSSL)"] = {
    "verdict": "VERT" if rc == 0 else "ROUGE", "dernieres_lignes": out[-3:]}
# la borne du pli (la garde structurelle — l'écart nommé : le garde-fou rax=-2
# du plan se référait au couloir AVX2 D249 ; la garde effective VAES512 est la
# borne de boucle r15 < 8, vérifiée au désassemblage)
rc, out = run(["objdump", "-d", "-M", "intel", "couloir.S.o"], D) if (D / "couloir.S.o").exists() else (1, [])
import subprocess as sp
p = sp.run(["bash", "-c", "gcc " + " ".join(F) + " -c couloir.S -o /tmp/porte_ctr4mca.o && objdump -d -M intel /tmp/porte_ctr4mca.o | grep -c 'cmp    r15,0x8'"], cwd=D, capture_output=True, text=True)
borne = p.stdout.strip() == "1"
porte["portes"]["LA BORNE DU PLI (cmp r15,8 / jb — la garde structurelle conservée)"] = {
    "verdict": "VERT" if borne else "ROUGE",
    "note": "l'écart nommé : le garde-fou rax=-2 du plan vit au couloir AVX2 (D249) ; la garde VAES512 effective est la borne de boucle, vérifiée au désassemblage + le KAT comportemental"}
verts = sum(1 for v in porte["portes"].values() if (v if isinstance(v, str) else v.get("verdict")) == "VERT")
porte["resume"] = f"{verts}/{len(porte['portes'])} portes VERTES"
(ICI / "portes-ctr4mca.json").write_text(json.dumps(porte, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(porte, ensure_ascii=False, indent=1))
