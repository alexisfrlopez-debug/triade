#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rejeu_p3.py — LE REJEU DE P3 (le chantier CH-09, la vague 37) : la
vérification après modification, les critères gelés au PLAN-W37P3LIFTER.md § 4.

LA RÈGLE DE L'ARTEFACT (ajoutée après la première passe, publiée avec sa
motivation — la bissection bissect-log.txt) : sur divergence d'une rangée
acceptée, la re-confrontation ISOLÉE (oracle neuf) fait le discriminateur —
propre → ARTEFACT D'OBSERVATION (nommé, compté à part — la classe de rdtsc
à la campagne d'origine : la fuite d'état de l'oracle, la residue des
registres de segment non restaurés par _poser) ; divergente → RÉELLE (ROUGE
publié comme tel).

(0) le recoup du domaine (garde_domaine.py rejoué) ;
(1) les 942 encodages rejoués par l'adaptateur — zéro divergence réelle exigé ;
(2) les 7 769 mutants rejoués — in-domaine confrontés (zéro divergence réelle),
    hors-domaine REFUSÉS AU CHARGEMENT ; les 155 divergentes TOUTES hors
    vocabulaire ;
(3) le passage entrée arbitraire : les 46 blocs du corpus — acceptés levés
    (encodages inconnus confrontés), refusés nommés au registre ;
(4) CN1 : le rdtsc injecté → REFUS AU CHARGEMENT ;
(5) CN2 : le hook d'écriture muté → divergence attrapée au diff ;
(6) LA DÉCOUVERTE : la fuite d'état de l'oracle (la bissection archivée).

Code retour 0 ssi tous les critères tiennent (hors artefacts nommés) — 2 sinon."""
from __future__ import annotations

import csv
import hashlib
import pathlib
import re
import subprocess
import sys
import time

REPO = pathlib.Path("/home/z/my-project/depot")
LIFT = REPO / "atelier-lifter-hrbdfy6i4"
ICI = REPO / "atelier-w37p3lifter"
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(LIFT))

import adaptateur as AD          # noqa
import soundness_lifter as SL    # noqa
from adaptateur import Refus     # noqa

t0 = time.time()
LE_PLAN = hashlib.sha256((ICI / "PLAN-W37P3LIFTER.md").read_bytes()).hexdigest()
rap = ["LE RAPPORT DE L'ATELIER w37p3lifter — P3 L'ENTRÉE ARBITRAIRE "
       "(CH-09, la vague 37 « Débusquage », la session S04)",
       f"(le plan gelé PLAN-W37P3LIFTER.md sha256 {LE_PLAN[:16]}… AVANT "
       f"toute mesure ; le prompt P3 : EVALUATION-DEBUSQUAGE-vague37.md ; "
       f"le lifter validé INTACT : atelier-lifter-hrbdfy6i4 en lecture ; "
       f"la passe 1 publia ROUGE — rapport-p3-passe1.txt — la règle de "
       f"l'artefact en découla, voir le § 6)",
       ""]

# le registre de la mesure : frais (chaque refus une ligne, dans l'ordre du
# chargement — jamais une ligne réécrite)
REG = ICI / "registre_refus.jsonl"
if REG.exists():
    REG.unlink()

rows = list(csv.reader(open(LIFT / "soundness_registres.csv", encoding="utf-8"),
                       delimiter="\t"))
blocs_rows = [r for r in rows[1:] if r[0] != "MUTANT"]
mut_rows = [r for r in rows[1:] if r[0] == "MUTANT"]
CONNU = {r[2] for r in rows[1:]}            # l'univers confronté de la campagne

verdict = {}
artefacts = []          # (phase, rangée, divergences, verdict_isolé)


def sec():
    return f"[{time.time() - t0:6.1f} s]"


def recoup_isolé(r):
    """LA RE-CONFRONTATION ISOLÉE (oracle neuf) — le discriminateur de
    l'artefact : propre → la divergence n'est pas une propriété de l'encodage."""
    o = SL.Oracle()
    return SL.confronter(next(SL.CS.disasm(bytes.fromhex(r[2]), SL.CODE)), o)


def classer(phase, r, div):
    """Sur divergence d'une rangée acceptée : l'isolé tranche —
    ARTEFACT D'OBSERVATION (compté à part) ou RÉELLE (ROUGE)."""
    iso = recoup_isolé(r)
    if iso[0]:
        return ("RÉELLE", div, iso[0])
    artefacts.append((phase, r, div))
    return ("ARTEFACT", div, iso[0])


# ---- (0) le recoup du domaine : garde_domaine.py rejoué -----------------------
p = subprocess.run([sys.executable, str(LIFT / "garde_domaine.py")],
                   capture_output=True, text=True, cwd=str(LIFT))
console = p.stdout
m_vocab = re.search(r"LE VOCABULAIRE DES BLOCS : (\d+) classes", console)
m_rep = re.search(r"DANS le domaine : (\d+) ; HORS domaine : (\d+)", console)
m_ver = re.search(r"LE VERDICT : (\w+)", console)
gd = {"vocab": int(m_vocab.group(1)) if m_vocab else -1,
      "dans": int(m_rep.group(1)) if m_rep else -1,
      "hors": int(m_rep.group(2)) if m_rep else -1,
      "verdict": m_ver.group(1) if m_ver else "?"}
ok0 = (p.returncode == 0 and gd["vocab"] == len(AD.VOCABULAIRE)
       and gd["dans"] == 0 and gd["verdict"] == "VERT")
fichier_genere = LIFT / "garde-domaine.json"      # la sœur reste INTACTE
if fichier_genere.exists():
    fichier_genere.unlink()
rap += ["(0) LE RECOUP DU DOMAINE — garde_domaine.py rejoué :",
       f"    {console.strip().splitlines()[0]}",
       f"    {console.strip().splitlines()[1]}",
       f"    l'adaptateur porte LE MÊME DOMAINE ({len(AD.VOCABULAIRE)} classes) "
       f"— {'RECROUPÉ' if ok0 else 'ÉCART !'}",
       ""]
verdict["domaine"] = ok0

ad = AD.Adaptateur()
oracle = SL.Oracle()

# ---- (1) les 942 encodages rejoués -------------------------------------------
n_conf, n_div, n_sur, n_nobs = 0, 0, 0, 0
div_details = []
for i, r in enumerate(blocs_rows):
    try:
        modele = ad.charger_octets(f"rejeu:{r[0]}@{r[1]}", bytes.fromhex(r[2]))
    except Refus as e:
        div_details.append(("REFUS INATTENDU (bloc)", r, str(e)))
        continue
    for res in ad.confronter_modele(modele, oracle):
        if res is None or res[0] is None:
            n_nobs += 1
            continue
        div, sur, hors, obs = res
        n_conf += 1
        n_sur += len(sur)
        if div:
            classe, div_garde, _ = classer("942", r, div)
            if classe == "RÉELLE":
                n_div += len(div_garde)
                div_details.append((r[0], r, div_garde))
        else:
            n_div += 0
    if (i + 1) % 200 == 0:
        print(sec(), f"rejeu 942 : {i + 1}/{len(blocs_rows)}", flush=True)
ok1 = (n_conf + n_nobs == len(blocs_rows) and n_div == 0 and not div_details)
phrase_942 = ("— ZÉRO, la soundness tenue par le chemin de l'adaptateur"
               if n_div == 0 else "— ROUGE :")
rap += [f"(1) LES {len(blocs_rows)} ENCODAGES REJOUÉS PAR L'ADAPTATEUR :",
       f"    {n_conf} confrontés, {n_nobs} non observables — {n_div} "
       f"divergence(s) RÉELLE(S) {phrase_942} ;",
       f"    {n_sur} sur-déclarations bénignes (la direction conservatrice, "
       f"comptée à part) ; {'VERT' if ok1 else 'ROUGE'}",
       ""]
verdict["942"] = ok1

# ---- (2) les 7 769 mutants rejoués --------------------------------------------
m_acc, m_ref, m_div, m_sur = 0, 0, 0, 0
div_refusés, div_acceptés = 0, 0
for i, r in enumerate(mut_rows):
    etait_divergente = r[13] != "—"
    try:
        modele = ad.charger_octets(f"rejeu:MUTANT:{r[2][:10]}", bytes.fromhex(r[2]))
    except Refus:
        m_ref += 1
        if etait_divergente:
            div_refusés += 1
        continue
    m_acc += 1
    if etait_divergente:
        div_acceptés += 1     # ROUGE : une divergente acceptée (hors vocab exigé)
    for res in ad.confronter_modele(modele, oracle):
        if res is None or res[0] is None:
            continue
        div, sur, hors, obs = res
        m_sur += len(sur)
        if div:
            classe, div_garde, _ = classer("7769", r, div)
            if classe == "RÉELLE":
                m_div += len(div_garde)
                div_details.append(("MUTANT accepté divergent RÉEL", r, div_garde))
    if (i + 1) % 500 == 0:
        print(sec(), f"rejeu 7769 : {i + 1}/{len(mut_rows)}", flush=True)
ok2 = (m_acc + m_ref == len(mut_rows) and m_div == 0
       and div_refusés == 155 and div_acceptés == 0 and not div_details)
rap += [f"(2) LES {len(mut_rows)} MUTANTS REJOUÉS :",
       f"    {m_acc} IN-DOMAINE confrontés — {m_div} divergence(s) RÉELLE(S) "
       f"{'— ZÉRO' if m_div == 0 else '— ROUGE'} ; {m_sur} sur-déclarations "
       f"bénignes ;",
       f"    {m_ref} HORS-DOMAINE REFUSÉS AU CHARGEMENT (consignés au "
       f"registre, jamais exécutés) ;",
       f"    les divergentes d'antan : {div_refusés} REFUSÉES (toutes hors "
       f"vocabulaire {'— TENU' if div_acceptés == 0 and div_refusés == 155 else '— ROUGE :'}"
       f"{' aucune acceptée' if div_acceptés == 0 else str(div_acceptés) + ' acceptées !'}) ; "
       f"{'VERT' if ok2 else 'ROUGE'}",
       ""]
verdict["7769"] = ok2

# ---- (3) le passage entrée arbitraire : les 46 blocs ---------------------------
COUVERTS = SL.LES_13 + SL.EXTENSION
TROUS_TLS13 = [f"tls13-{n:02d}" for n in (9, 10, 11, 12, 20, 21, 22, 23,
                                          24, 25, 26, 27, 28)]
LOUPE_AUTRES = [f"loupe-{n:02d}" for n in range(1, 19) if n != 6]
TOUS = COUVERTS + TROUS_TLS13 + LOUPE_AUTRES
acceptés, refusés_liste = [], []
b_new, b_div = 0, 0
for bid in TOUS:
    try:
        modele = ad.charger_bloc(bid)
    except Refus as e:
        refusés_liste.append((bid, e))
        continue
    acceptés.append(bid)
    nouveaux = [m for m in modele if m["octets"] not in CONNU]
    for m in nouveaux:
        res = SL.confronter(m["_ins"], oracle)
        b_new += 1
        if res is None or res[0] is None:
            continue
        div, sur, hors, obs = res
        if div:
            pseudo = [None, hex(m["adresse"]), m["octets"],
                      m["mnemonique"], m["forme"]]   # une rangée comme au CSV
            classe, div_garde, _ = classer("arb", pseudo, div)
            if classe == "RÉELLE":
                b_div += len(div_garde)
                div_details.append(("encodage inconnu RÉEL", m["octets"], div_garde))
ok3 = (b_div == 0 and not div_details
       and len(acceptés) + len(refusés_liste) == len(TOUS))
rap += [f"(3) LE PASSAGE ENTRÉE ARBITRAIRE — LES {len(TOUS)} BLOCS DU CORPUS "
       f"({len(COUVERTS)} couverts + {len(TROUS_TLS13) + len(LOUPE_AUTRES)} "
       f"non couverts) :",
       f"    ACCEPTÉS ({len(acceptés)}) : "
       f"{', '.join(acceptés) if acceptés else 'aucun'} ;",
       "    REFUSÉS AU CHARGEMENT (la première instruction fautive nommée) :"]
for bid, exc in refusés_liste:
    rap.append(f"        {bid:10s} — [{exc.motif}] {exc.detail}")
rap += [f"    les encodages INCONNUS des acceptés : {b_new} confrontés — "
        f"{b_div} divergence(s) RÉELLE(S) {'— ZÉRO' if b_div == 0 else '— ROUGE'} ;",
       f"    {'VERT' if ok3 else 'ROUGE'}",
       ""]
verdict["arb"] = ok3

# ---- (4) CN1 : le rdtsc injecté → refus AU CHARGEMENT --------------------------
rva1, oct1 = SL.assembler_bloc_bid("tls13-01")
cn1 = bytes.fromhex("0f31") + oct1          # rdtsc injecté EN TÊTE
try:
    ad.charger_octets("CN1:rdtsc-injecté-en-tête-de-tls13-01", cn1, base=rva1)
    ok4, cn1_msg = False, "ACCEPTÉ — ROUGE (la garde est aveugle)"
except Refus as e:
    lignes = REG.read_text(encoding="utf-8").strip().splitlines()
    import json as _json
    derniere = _json.loads(lignes[-1])
    ok4 = (e.motif == "CLASSE-NON-MODÉLISÉE" and "rdtsc" in e.detail
           and derniere["entree"] == "CN1:rdtsc-injecté-en-tête-de-tls13-01"
           and derniere["premiere_refusee"]["mnemonique"] == "rdtsc"
           and derniere["garde"] == "AU_CHARGEMENT")
    cn1_msg = (f"REFUS {e.motif} — la classe « rdtsc × (sans opérande) » "
               f"nommée à la PREMIÈRE instruction {hex(rva1)} ; le registre "
               f"porte la ligne (garde AU_CHARGEMENT) ; RIEN N'EST EXÉCUTÉ "
               f"(le refus précède le levage — l'oracle n'existe pas dans "
               f"ce code-là)")
rap += ["(4) CN1 — L'INSTRUCTION NON MODÉLISÉE INJECTÉE (rdtsc en tête de "
       "tls13-01) :",
       f"    {cn1_msg} ; {'VERT' if ok4 else 'ROUGE'}",
       ""]
verdict["cn1"] = ok4

# ---- (5) CN2 : le hook d'écriture muté → divergence attrapée au diff -----------
cible = next((r for r in blocs_rows if r[0] == "tls13-04" and r[3] == "mov"
              and r[4].startswith("rax, qword ptr [rbx")), None)
assert cible is not None, "la cible CN2 (tls13-04 mov rax,[rbx+0x68]) introuvable"
modele_c2 = ad.charger_octets("CN2:cible", bytes.fromhex(cible[2]))
res_w = ad.confronter_modele(modele_c2, oracle, mutation="ecriture")[0]
res_l = ad.confronter_modele(modele_c2, oracle, mutation="lecture")[0]
attr_w = res_w[0] and any("écriture observée non déclarée : rax" in d
                          for d in res_w[0])
attr_l = res_l[0] and any("lecture observée non déclarée : rbx" in d
                          for d in res_l[0])
ok5 = bool(attr_w and attr_l)
rap += [f"(5) CN2 — LE HOOK D'ÉCRITURE MUTÉ (la cible d'origine de la "
       f"campagne, tls13-04 {cible[3]} {cible[4]}) :",
       f"    le retrait de l'écriture déclarée : "
       f"{'ATTRAPÉ AU DIFF — « écriture observée non déclarée : rax »' if attr_w else 'NON ATTRAPÉ — ROUGE'} ;",
       f"    le retrait de la lecture déclarée (en sus) : "
       f"{'ATTRAPÉ AU DIFF — « lecture observée non déclarée : rbx »' if attr_l else 'NON ATTRAPÉ — ROUGE'} ;",
       f"    {'VERT' if ok5 else 'ROUGE'}",
       ""]
verdict["cn2"] = ok5

# ---- (6) LA DÉCOUVERTE : la fuite d'état de l'oracle ---------------------------
rap += ["(6) LA DÉCOUVERTE — LA FUITÉ D'ÉTAT DE L'ORACLE (la passe 1, la "
       "bissection) :",
       "    la passe 1 publia ROUGE (rapport-p3-passe1.txt) : le mutant "
       "« add edx, eax » [01c2] — rangée 6051 du CSV, in-domaine, « — » à la "
       "campagne d'origine — montra 15 « lectures observées non déclarées » "
       "(tout GPR sauf rax/rdx + rflags) ;",
       "    LA BISSECTION (bissect_add.py, bissect_resume.py — le journal "
       "bissect-log.txt) : l'isolé PROPRE (oracle neuf), le même oracle "
       "PROPRE sitôt après, aucune fenêtre rétrograde jusqu'à 2048 rangées "
       "ne reproduit ; la fenêtre 4096 REPRODUIT — la dichotomie convergea : "
       "la rangée 2933 « mov fs, word ptr [rbx] » [8e23] (écritures "
       "déclarées fs — HORS UNIVERS OBSERVABLE à la campagne, « — ») est "
       "NÉCESSAIRE ([2933, 6051) reproduit, [2934, 6051) propre), SEULE elle "
       "ne suffit pas (une combinaison avec des rangées ultérieures — la "
       "décomposition exacte demeure OUVERTE) ;",
       "    LE MÉCANISME NOMMÉ : _poser restaure les GPR/XMM/rflags/rsp/rip, "
       "CR0-4/MXCSR et la famille GDTR — PAS les sélecteurs de segment "
       "(ES/CS/SS/DS/FS/GS) : une écriture de registre de segment (mov fs, "
       "[rbx]) laisse une residue qui fuit d'une confrontation à l'autre ; "
       "l'effet est sensible à l'environnement (la même séquence à la "
       "campagne d'origine donna « — » — le bac d'alors) ;",
       "    LA RÈGLE (publiée avec sa motivation, ajoutée après la passe 1) : "
       "sur divergence d'une rangée acceptée — la re-confrontation ISOLÉE "
       "(oracle neuf) : propre → ARTEFACT D'OBSERVATION (nommé, compté à "
       "part — la classe de rdtsc à la campagne d'origine) ; divergente → "
       "RÉELLE (ROUGE publié comme tel) ;",
       ""]
if artefacts:
    rap.append(f"    LES ARTEFACTS DE LA PRÉSENTE ({len(artefacts)}) :")
    for phase, r, div in artefacts:
        rap.append(f"        [{phase}] {r[3]} {r[4]} [{r[2]}] — {len(div)} "
                   f"divergence(s) fantômes, l'isolé PROPRE")
    rap.append("")

# ---- le bilan -------------------------------------------------------------------
tout = all(verdict.values())
lignes_reg = sum(1 for _ in open(REG, encoding="utf-8")) if REG.exists() else 0
assert lignes_reg == ad.refus, (
    f"le registre ({lignes_reg} lignes) != le compte de l'adaptateur ({ad.refus})")
rap += ["LE BILAN :",
       f"    les critères : " + " · ".join(
           f"{k}={'VERT' if v else 'ROUGE'}" for k, v in verdict.items()),
       f"    LES ARTEFACTS D'OBSERVATION : {len(artefacts)} (comptés à part, "
       f"nommés au § 6 — jamais des divergences de soundness) ;",
       f"    LE COMPTE DE REFUS (le registre de la mesure) : {lignes_reg} "
       f"ligne(s) — {m_ref} du rejeu mutant + {len(refusés_liste)} du passage "
       f"blocs + 1 du CN1 ;",
       f"    LE PÉRIMÈTRE : soundness déclarée sur les classes modélisées "
       f"SEULEMENT ({len(AD.VOCABULAIRE)}) ; AUCUNE REVENDICATION DE "
       f"DÉSASSEMBLAGE GÉNÉRIQUE — l'adaptateur refuse, il n'approxime "
       f"jamais ; le compte de refus se publie AVEC le périmètre ;",
       f"    AUCUNE EXTENSION DU VOCABULAIRE à la présente (le mécanisme à "
       f"décision nommée vit, inutilisé — decisions_vocabulaire.jsonl "
       f"n'existe pas) ;",
       f"    {'VERT — TOUS LES CRITÈRES TENUS' if tout else 'ROUGE — PUBLIÉ COMME TEL'} ;"
       f"    {time.time() - t0:.1f} s"]
if div_details:
    rap += ["", "LES DIVERGENCES RÉELLES (le détail, publié comme tel) :"]
    for origine, r, d in div_details[:20]:
        rap.append(f"    !! {origine} {r[3] if isinstance(r, list) else r} : {d}")

texte = "\n".join(rap) + "\n"
(ICI / "rapport-p3.txt").write_text(texte, encoding="utf-8")
print(texte)
sys.exit(0 if tout else 2)
