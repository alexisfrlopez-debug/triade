#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bissect_add.py — LA BISSECTION DU ROUGE DU REJEU (la sonde du chantier) :
la divergence du mutant « add » accepté est DÉPENDANTE DE L'ORDRE (prouvé à
la sonde isolée). La présente :
  (A) REJOUE la séquence du rejeu (blocs puis mutants, l'ordre du CSV) jusqu'à
      la PREMIÈRE divergence — imprime la rangée fautive ENTIÈRE ;
  (B) RECOUPE sur place : la même rangée à un oracle NEUF (attendu : propre) et
      au même oracle empoisonné (attendu : divergente) ;
  (C) BISSECTE : fenêtres rétrogrades [i-W, i) rejouées sur oracle neuf —
      la première W qui reproduit, puis dichotomie — pour NOMMER la rangée
      qui empoisonne l'état de l'oracle.
Sortie : bissect-log.txt (le journal de la sonde)."""
from __future__ import annotations

import csv
import pathlib
import sys
import time

REPO = pathlib.Path("/home/z/my-project/depot")
LIFT = REPO / "atelier-lifter-hrbdfy6i4"
ICI = REPO / "atelier-w37p3lifter"
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(LIFT))

import adaptateur as AD     # noqa
import soundness_lifter as SL   # noqa
from adaptateur import Refus    # noqa

LOG = open(ICI / "bissect-log.txt", "w", encoding="utf-8")


def log(*a):
    ligne = " ".join(str(x) for x in a)
    print(ligne, flush=True)
    LOG.write(ligne + "\n")
    LOG.flush()


rows = list(csv.reader(open(LIFT / "soundness_registres.csv", encoding="utf-8"),
                       delimiter="\t"))
seq = [r for r in rows[1:]]          # blocs (942) puis mutants (7769) — l'ordre du CSV


def charger(r):
    nom = f"rejeu:{r[0]}@{r[1]}"
    return AD.Adaptateur.charger_octets(ad, nom, bytes.fromhex(r[2]))


ad = AD.Adaptateur(registre="/tmp/bissect-registre.jsonl")

# ---- (A) la séquence jusqu'à la première divergence ---------------------------
t0 = time.time()
oracle = SL.Oracle()
cible = None
for idx, r in enumerate(seq):
    try:
        modele = charger(r)
    except Refus:
        continue
    for res in ad.confronter_modele(modele, oracle):
        if res is None or res[0] is None:
            continue
        if res[0]:
            cible = (idx, r, res[0], res[1])
            break
    if cible:
        break
    if (idx + 1) % 1000 == 0:
        log(f"[{time.time() - t0:6.1f} s] {idx + 1}/{len(seq)}")
assert cible is not None, "aucune divergence au rejoué — la sonde échoue"
idx, r, div, sur = cible
log("=" * 72)
log(f"(A) LA DIVERGENCE à l'index {idx}/{len(seq)} :")
log(f"    bloc={r[0]!r} adresse={r[1]!r} octets={r[2]!r}")
log(f"    mnémonique={r[3]!r} forme={r[4]!r}")
log(f"    lectures déclarées={r[5]!r} observées={r[6]!r}")
log(f"    écritures déclarées={r[7]!r} observées={r[8]!r}")
log(f"    divergences neuves : {div}")
log(f"    surdéclarations : {sur}")
log(f"    le verdict d'antan (r[13]) : {r[13]!r}")
log(f"    {time.time() - t0:.1f} s")

# ---- (B) le recoup sur place ---------------------------------------------------
o_neuf = SL.Oracle()
res_neuf = SL.confronter(next(SL.CS.disasm(bytes.fromhex(r[2]), SL.CODE)), o_neuf)
log("(B) LE RECOUP :")
log(f"    à l'oracle NEUF : divergences={res_neuf[0]!r} (attendu : [] — propre)")
res_poison = SL.confronter(next(SL.CS.disasm(bytes.fromhex(r[2]), SL.CODE)), oracle)
log(f"    au MÊME oracle (empoisonné) : divergences={res_poison[0]!r} "
    f"(attendu : {div!r} — la dépendance à l'état reproduite)")


# ---- (C) la bissection des fenêtres rétrogrades --------------------------------
def fenetre_reproduit(a, b, cible_r):
    """Rejoue seq[a:b] sur un oracle neuf (les refus sautés comme au rejeu),
    puis confronte la rangée cible — TOUTE divergence compte (la signature
    exacte peut varier avec l'état ; le juge reste l'observé)."""
    o = SL.Oracle()
    for r2 in seq[a:b]:
        try:
            m = charger(r2)
        except Refus:
            continue
        ad.confronter_modele(m, o)
    res = SL.confronter(next(SL.CS.disasm(bytes.fromhex(cible_r[2]), SL.CODE)), o)
    return bool(res[0])


log("(C) LA BISSECTION :")
W = 1
trouvée = None
while W <= idx:
    a = idx - W
    t1 = time.time()
    rep = fenetre_reproduit(a, idx, r)
    log(f"    fenêtre [{a}, {idx}) de {W} rangée(s) — {time.time() - t1:.1f} s — "
        f"{'REPRODUIT' if rep else 'propre'}")
    if rep:
        trouvée = W
        break
    W *= 2
if trouvée is None:
    log("    AUCUNE fenêtre ne reproduit — la dépendance exige l'état du préfixe "
        "entier (ou la divergence ne se reproduit pas) : à la main")
    sys.exit(3)

# ---- le recoup de l'isolé : P(idx) = FAUX par construction ---------------------
if res_neuf[0]:
    log("    ANOMALIE : l'isolé neuf DIVERGE aussi — la divergence serait "
        "intrinsèque (contredit la sonde_add) : à la main")
    sys.exit(4)

# dichotomie CORRECTE : P(a) = « [a, idx) reproduit » — VRAI en a=idx-trouvée,
# FAUX en a=idx (l'isolé propre, prouvé à l'instant) ; lo point VRAI, hi point FAUX
lo, hi = idx - trouvée, idx
while hi - lo > 1:
    mid = (lo + hi) // 2
    t1 = time.time()
    rep = fenetre_reproduit(mid, idx, r)
    log(f"    dichotomie [{mid}, {idx}) — {time.time() - t1:.1f} s — "
        f"{'REPRODUIT' if rep else 'propre'}")
    if rep:
        lo = mid       # mid est un point VRAI
    else:
        hi = mid       # mid est un point FAUX

# à la sortie : P(lo)=VRAI, P(lo+1)=FAUX — la rangée lo est NÉCESSAIRE ;
# l'éprouver SEULE — la suffisance fait le nom
p = seq[lo]
solo = fenetre_reproduit(lo, lo + 1, r)
log(f"    la rangée {lo} est NÉCESSAIRE ([{lo}, {idx}) reproduit, "
    f"[{lo + 1}, {idx}) propre) ; SEULE elle "
    f"{'REPRODUIT' if solo else 'NE REPRODUIT PAS'} la divergence")
if solo:
    log(f"    LA RANGÉE EMPOISONNEUSE (nécessaire ET suffisante) : index {lo}")
else:
    log("    la poison exige une COMBINAISON — les rangées de la fenêtre "
        f"minimale [{lo}, {idx}) :")
    for r2 in seq[lo:idx]:
        log(f"        {r2[0]} {r2[1]} {r2[2]} {r2[3]} {r2[4]}")
log(f"    LA RANGÉE candidate : bloc={p[0]!r} adresse={p[1]!r} "
    f"octets={p[2]!r}")
log(f"        mnémonique={p[3]!r} forme={p[4]!r}")
log(f"        lectures déclarées={p[5]!r} ; écritures déclarées={p[7]!r} ; "
    f"mem_R={p[9]!r} mem_W={p[10]!r} ; essais={p[12]!r}")
log(f"        divergences d'antan={p[13]!r} ; surdéclarations={p[14]!r}")
LOG.close()
