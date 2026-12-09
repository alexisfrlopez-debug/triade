#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""decompo_combinaison.py — LA DÉCOMPOSITION de la combinaison empoisonneuse
(le reste nommé du rapport-p3.txt § 6, à la commande du maître « ok continue »).

Les faits d'antan (bissect-log.txt) :
  la cible = l'index 6051 (add edx, eax [01c2]) — la première divergence du
  rejeu ; la rangée 2933 (mov fs, word ptr [rbx] [8e23]) est NÉCESSAIRE
  ([2933, 6051) reproduit, [2934, 6051) propre), SEULE elle ne suffit pas ;
  le recoup (B) d'antan : le même oracle re-confronté est PROPRE — la
  confrontation de la cible CONSOMME la poison.

Les phases (l'argument) :
  A — LA BORNE HAUTE : le plus petit Y tel que [2933, Y) reproduit
      (dichotomie ; P2(6051)=VRAI et P2(2934)=FAUX prouvés d'antan) ;
  B — L'ÉLAGAGE de la fenêtre minimale [2933, Y) : ddmin par compléments
      (granularité 2 → 4 → … → len(S)) jusqu'à la combinaison 1-minimale —
      retirer TOUT membre tue la reproduction — puis LA VÉRIFICATION
      EXPLICITE (la combinaison seule REPRODUIT ; chaque retrait PROPRE) ;
  C — L'INSPECTION DE L'ÉTAT : les sélecteurs et les bases de l'oracle —
      neuf (jamais servi) / après {2933} seul / après la combinaison
      minimale / après la confrontation de la cible — le DIFF nomme ce que
      la combinaison ajoute au-delà de la rangée nécessaire.

Chaque évaluation est consignée au journal decompo-log.txt ; l'état
inter-phases vit à decompo-etat.json. L'ordre du rejeu : les indices
croissants du CSV (la sémantique de la bissection d'antan demeure — chaque
évaluation rejoue sur oracle NEUF, la poison étant consommée par la
confrontation de la cible)."""
from __future__ import annotations

import csv
import gc
import json
import pathlib
import sys
import time
from datetime import datetime
from zoneinfo import ZoneInfo

REPO = pathlib.Path("/home/z/my-project/depot")
LIFT = REPO / "atelier-lifter-hrbdfy6i4"
ICI = REPO / "atelier-w37p3lifter"
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(LIFT))

import adaptateur as AD          # noqa
import soundness_lifter as SL    # noqa
from adaptateur import Refus     # noqa
from unicorn import x86_const as x86c   # noqa

LOG = open(ICI / "decompo-log.txt", "a", encoding="utf-8")
ETAT = ICI / "decompo-etat.json"

CIBLE = 6051      # add edx, eax [01c2] — index seq (le journal d'antan)
NEC = 2933        # mov fs, word ptr [rbx] [8e23] — nécessaire, seule insuffisante


def log(*a):
    ligne = " ".join(str(x) for x in a)
    print(ligne, flush=True)
    LOG.write(ligne + "\n")
    LOG.flush()


def horodatage():
    return datetime.now(ZoneInfo('Europe/Paris')).strftime('%d/%m/%Y %H:%M:%S')


rows = list(csv.reader(open(LIFT / "soundness_registres.csv", encoding="utf-8"),
                       delimiter="\t"))
seq = [r for r in rows[1:]]

ad = AD.Adaptateur(registre="/tmp/decompo-registre.jsonl")


def charger(r2):
    return AD.Adaptateur.charger_octets(ad, f"rejeu:{r2[0]}@{r2[1]}",
                                        bytes.fromhex(r2[2]))


N_EVAL = 0


def evaluer(indices, note=""):
    """Rejoue seq[i] pour i dans indices (croissants, l'ordre du CSV) sur un
    oracle NEUF — les refus sautés comme au rejeu — puis confronte la cible.
    Toute divergence compte. Retourne (reproduit, divergences)."""
    global N_EVAL
    N_EVAL += 1
    t1 = time.time()
    indices = sorted(indices)
    o = SL.Oracle()
    n_rejouees = 0
    for i in indices:
        r2 = seq[i]
        try:
            m = charger(r2)
        except Refus:
            continue
        AD.Adaptateur.confronter_modele(ad, m, o)
        n_rejouees += 1
    res = SL.confronter(next(SL.CS.disasm(bytes.fromhex(seq[CIBLE][2]), SL.CODE)), o)
    rep = bool(res[0])
    gc.collect()          # le bac tua le père deux fois — la mémoire rendue à chaque évaluation
    log(f"    éval #{N_EVAL} [{indices[0]}, {indices[-1]}] n={len(indices)} "
        f"({n_rejouees} rejouées) — {time.time() - t1:.1f} s — "
        f"{'REPRODUIT' if rep else 'propre'}"
        f" ({len(res[0])} div.){(' — ' + note) if note else ''}")
    return rep, res[0]


# ---------------------------------------------------------------- phase A ----
def boucle_dichotomie(lo, hi):
    """La dichotomie commune : lo FAUX, hi VRAI — retourne le plus petit Y
    de la région VRAI adjacente à hi."""
    while hi - lo > 1:
        mid = (lo + hi) // 2
        rep, _ = evaluer(range(NEC, mid))
        if rep:
            hi = mid
        else:
            lo = mid
        log(f"        → lo={lo} (FAUX), hi={hi} (VRAI)")
    return hi


def fin_phase_a(Y):
    log(f"    LA BORNE HAUTE : Y={Y} — la fenêtre minimale par la borne basse "
        f"[{NEC}, {Y}) de {Y - NEC} rangée(s)")
    log(f"    (la dichotomie trouve le plus petit Y de la région VRAIE "
        "adjacente à 6051 ; la monotonie de P2 n'est pas prouvée — la "
        "réserve consignée, la phase B vérifiera l'invariant par évaluation "
        "de contrôle)")
    ETAT.write_text(json.dumps({"Y": Y, "cible": CIBLE, "nec": NEC}, indent=1))
    log(f"    decompo-etat.json écrit : Y={Y}")


def phase_a():
    log("=" * 72)
    log(f"LA PHASE A — LA BORNE HAUTE — le plus petit Y tel que [{NEC}, Y) "
        f"reproduit — {horodatage()}")
    log(f"    P2({CIBLE})=VRAI et P2({NEC + 1})=FAUX — prouvés à la bissection "
        "d'antan (la rangée 2933 seule ne suffit pas)")
    # les contrôles d'entrée : recouper les deux faits d'antan sur CE bac
    rep_ref, div_ref = evaluer(range(NEC, CIBLE), "le contrôle d'entrée : la fenêtre d'antan")
    assert rep_ref, "le contrôle d'entrée ÉCHOUE — [2933, 6051) ne reproduit pas : à la main"
    Y = boucle_dichotomie(NEC + 1, CIBLE)   # lo FAUX (2934), hi VRAI (6051)
    fin_phase_a(Y)


def phase_ar():
    """La reprise (le script père fut tué par le bac au milieu de la
    dichotomie, comme d'antan) : usage Ar <lo FAUX> <hi VRAI>."""
    lo, hi = int(sys.argv[2]), int(sys.argv[3])
    log("=" * 72)
    log(f"LA PHASE A (REPRISE) — lo={lo} (FAUX), hi={hi} (VRAI) — {horodatage()}")
    Y = boucle_dichotomie(lo, hi)
    fin_phase_a(Y)


# ---------------------------------------------------------------- phase B ----
def ddmin(S):
    """Le ddmin par compléments : S (trié) REPRODUIT (invariant) ; cherche un
    S' 1-minimal ⊆ S. Granularité 2 → 4 → … → len(S) ; à n=len(S) on teste
    chaque S\\{{x}} : aucun ne reproduit → 1-minimal."""
    n = 2
    while True:
        # partition en n blocs contigus (l'ordre du CSV préservé)
        blocs = []
        taille = (len(S) + n - 1) // n
        for k in range(n):
            b = S[k * taille:(k + 1) * taille]
            if b:
                blocs.append(b)
        log(f"    ddmin : |S|={len(S)}, granularité n={len(blocs)}")
        réduit = False
        for b in blocs:
            bset = set(b)
            complement = [x for x in S if x not in bset]
            if not complement:
                continue
            rep, _ = evaluer(complement, f"sans le bloc [{b[0]}..{b[-1]}]")
            if rep:
                log(f"        le bloc [{b[0]}..{b[-1]}] est INUTILE — "
                    f"S réduit à {len(complement)}")
                S = complement
                n = max(2, len(blocs) - 1)
                réduit = True
                break
        if réduit:
            continue
        if len(blocs) >= len(S):
            break                     # 1-minimal : chaque S\{x} testé, propre
        n = min(2 * len(blocs), len(S))
    return S


def phase_br():
    """La reprise de la phase B (le bac tua le père au milieu du ddmin, sans
    traceback — comme d'antan) : usage Br <blocs> où blocs = la liste des
    morceaux de S, p.ex. 2933:3249,4838:5470 — le journal fait foi."""
    blocs = []
    for m in sys.argv[2].split(","):
        a, b = m.split(":")
        blocs.extend(range(int(a), int(b) + 1))
    S = sorted(blocs)
    log("=" * 72)
    log(f"LA PHASE B (REPRISE) — S reconstruit du journal : {len(S)} rangée(s) "
        f"({sys.argv[2]}) — {horodatage()}")
    rep, _ = evaluer(S, "l'invariant de reprise : S reproduit")
    assert rep, ("l'invariant de reprise ÉCHOUE — S ne reproduit pas : "
                 "à la main")
    S = ddmin(S)
    fin_phase_b(S)


def fin_phase_b(S):
    log(f"    LA COMBINAISON CANDIDATE (1-minimale au sens ddmin) : {S}")
    for i in S:
        r = seq[i]
        log(f"        l'index {i} : {r[0]}@{r[1]} octets={r[2]} "
            f"mné={r[3]} forme={r[4]} lectures_decl={r[5]} "
            f"écritures_decl={r[7]} verdict_d'antan={r[13]!r}")
    # LA VÉRIFICATION EXPLICITE : la combinaison seule REPRODUIT ; chaque
    # retrait PROPRE (le contrôle négatif de la loi 8)
    rep, div = evaluer(S, "LA VÉRIFICATION : la combinaison seule")
    assert rep, ("la combinaison seule ne reproduit pas — l'invariant ddmin "
                 "violerait : à la main")
    log(f"        la combinaison seule : REPRODUIT ({len(div)} divergences)")
    for m in S:
        sans = [x for x in S if x != m]
        rep_m, _ = evaluer(sans, f"le contrôle négatif : sans l'index {m}")
        assert not rep_m, f"retirer {m} ne tue pas la reproduction — pas " \
                          "1-minimal : à la main"
        log(f"        sans {m} : propre — {m} est NÉCESSAIRE")
    ETAT.write_text(json.dumps({**etat, "combinaison": S}, indent=1))
    log(f"    decompo-etat.json écrit : la combinaison {S}")


# ---------------------------------------------------------------- phase C ----
SEGS = [("ES", x86c.UC_X86_REG_ES), ("CS", x86c.UC_X86_REG_CS),
        ("SS", x86c.UC_X86_REG_SS), ("DS", x86c.UC_X86_REG_DS),
        ("FS", x86c.UC_X86_REG_FS), ("GS", x86c.UC_X86_REG_GS)]
BASES = [("FS_BASE", x86c.UC_X86_REG_FS_BASE),
         ("GS_BASE", x86c.UC_X86_REG_GS_BASE)]
SYSES = [("GDTR", x86c.UC_X86_REG_GDTR), ("IDTR", x86c.UC_X86_REG_IDTR),
         ("LDTR", x86c.UC_X86_REG_LDTR), ("TR", x86c.UC_X86_REG_TR)]


def inspecter(o, nom):
    champs = {}
    for nomc, rid in SEGS + BASES + SYSES:
        try:
            champs[nomc] = o.uc.reg_read(rid)
        except Exception:
            champs[nomc] = "(illisible)"
    for nomc, rid in [("CR0", x86c.UC_X86_REG_CR0), ("CR3", x86c.UC_X86_REG_CR3),
                      ("CR4", x86c.UC_X86_REG_CR4)]:
        try:
            champs[nomc] = o.uc.reg_read(rid)
        except Exception:
            champs[nomc] = "(illisible)"
    log(f"    {nom} : " + "  ".join(f"{k}={v}" for k, v in champs.items()))
    return champs


def phase_c():
    etat = json.loads(ETAT.read_text())
    S = etat["combinaison"]
    log("=" * 72)
    log(f"LA PHASE C — L'INSPECTION DE L'ÉTAT — la combinaison {S} — "
        f"{horodatage()}")
    # (0) l'oracle neuf jamais servi
    o0 = SL.Oracle()
    e0 = inspecter(o0, "ÉTAT 0 — l'oracle NEUF jamais servi")
    # (A) après {2933} SEUL — la rangée nécessaire seule (la cible y est propre)
    oA = SL.Oracle()
    for i in [NEC]:
        try:
            m = charger(seq[i])
        except Refus:
            continue
        AD.Adaptateur.confronter_modele(ad, m, oA)
    eA = inspecter(oA, f"ÉTAT A — après {{{NEC}}} seul (la cible y est PROPRE)")
    # (B) après la combinaison minimale — l'état au moment de la divergence
    oB = SL.Oracle()
    for i in S:
        try:
            m = charger(seq[i])
        except Refus:
            continue
        AD.Adaptateur.confronter_modele(ad, m, oB)
    eB = inspecter(oB, "ÉTAT B — après la COMBINAISON (la cible y DIVERGE)")
    # (C) la confrontation de la cible dans l'état B — puis re-inspection :
    # la poison est-elle consommée ? (le recoup B d'antan : PROPRE)
    res = SL.confronter(next(SL.CS.disasm(bytes.fromhex(seq[CIBLE][2]), SL.CODE)), oB)
    log(f"    la confrontation de la cible dans l'état B : "
        f"{len(res[0])} divergence(s)")
    eC = inspecter(oB, "ÉTAT C — APRÈS la confrontation de la cible (la poison consommée ?)")
    # la re-confrontation immédiate (le recoup B d'antan)
    res2 = SL.confronter(next(SL.CS.disasm(bytes.fromhex(seq[CIBLE][2]), SL.CODE)), oB)
    log(f"    la RE-CONFRONTATION immédiate au même oracle : "
        f"{len(res2[0])} divergence(s) — l'attendu : 0 (la poison consommée)")
    # LES DIFFS
    log("    LES DIFFS :")
    for (nomX, eX, nomY, eY) in [("0", e0, "A", eA), ("A", eA, "B", eB),
                                 ("B", eB, "C", eC)]:
        deltas = {k: (eX[k], eY[k]) for k in eX if eX[k] != eY[k]}
        log(f"        {nomX} → {nomY} : "
            + (f"{deltas}" if deltas else "(rien ne bouge)"))


def phase_b():
    etat = json.loads(ETAT.read_text())
    Y = etat["Y"]
    log("=" * 72)
    log(f"LA PHASE B — L'ÉLAGAGE de [{NEC}, {Y}) — {horodatage()}")
    S0 = list(range(NEC, Y))
    rep, _ = evaluer(S0, "l'invariant de départ : la fenêtre minimale")
    assert rep, ("l'invariant ÉCHOUE — [2933, Y) ne reproduit pas (trou de la "
                  "dichotomie ?) : à la main")
    S = ddmin(S0)
    fin_phase_b(S)


if __name__ == "__main__":
    phase = sys.argv[1] if len(sys.argv) > 1 else "A"
    log(f"\ndecompo_combinaison.py — phase {phase} — lancé à {horodatage()}")
    {"A": phase_a, "Ar": phase_ar, "B": phase_b, "Br": phase_br,
     "C": phase_c}[phase]()
    log(f"— fin de la phase {phase} — {horodatage()} — {N_EVAL} évaluation(s)")
