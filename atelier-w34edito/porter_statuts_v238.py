#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PORTE DES STATUTS v0.38.0 : la table des statuts portée à l'état v0.37.0.

La table des statuts du noyau est la table v0.34.0 (statuts_v230.tex — la
dernière vivante au source) PORTÉE à l'état v0.37.0 : les TROIS lignes
nouvelles (three-arm baseline · bare-metal AES-512 · oracle independence)
et l'ADDENDUM daté ProVerif à la ligne CF3 Tamarin — les textes extraits
de la pièce PDF v0.37.0 (TRIADE_manuscrit_v0.37.0.pdf, la pièce consacrée).

Le contrôle V5 de la porte confronte les lignes rendues aux attendus :
aucune ligne perdue, aucune ligne habillée.
"""
import pathlib
import re
import sys

SRC = pathlib.Path(__file__).resolve().parents[1] / \
    "edition-v0230/donnees/statuts_v230.tex"
DST = pathlib.Path(__file__).resolve().parent / "sources/donnees/statuts_v238.tex"

ADDENDUM_TAMARIN = (
    " --- v0.37.0 addendum (dated, the stale line kept): the port RAN at the "
    "wave-33 bench (proverif 2.05 built from the official source, ten named "
    "syntax repairs): two of three queries true (the key-usage "
    "$\\Rightarrow$ phrase-alive correspondence --- an independent prover "
    "confirming L2a's mirror --- and the destruction-after-falsification "
    "correspondence), one false at the named trivial witness (the attacker "
    "forges its own typed phrase: the port's own scoping gap, not a protocol "
    "attack); L3 re-verified at replay, L1a/L2 still at the 4\\,GiB wall with "
    "the $\\geq$8\\,GiB run delivered as a one-click notebook; "
    "\\code{PREUVES-STATUTS.json} carries it"
)

LIGNES_NOUVELLES = [
    ("Three-arm baseline vs.\\ the standard workflow (wave 32)", "measured ($n{=}7$, pre-registered)",
     "T 7/7 $\\cdot$ C 7/7 $\\cdot$ S 1/7 (the table recomposed by script "
     "from \\code{table-trois-bras.json}); six named S escapes at their own "
     "verification (false golden, out-of-protocol reference model, truncated "
     "harness, non-compiling harness, two non-compiling pieces) and one "
     "self-declared green (the unconditional all-green line over four red "
     "vectors); D207 stop rule fired at both runs; S cost "
     "3.6$\\times$--4.6$\\times$ the C arm at the three full-loop units, "
     "294{,}376 tokens / 46 calls total; Fisher $p = 0.0047$ (power 0.935, "
     "the self-declared-green reserve named)"),
    ("Bare-metal AES-512 vs.\\ EVP (CIB-AES-512)", "measured, target MISSED",
     "AMD EPYC 9V45 (Zen 5) bare-metal runner, six pieces at four green "
     "gates, mutants refused: sealed v2 495.7/490.8\\,ns vs.\\ EVP "
     "100.7/100.2\\,ns $=$ 4.92$\\times$/4.90$\\times$ (target "
     "$\\leq$1.05$\\times$) --- the wall is the vaesenc throughput, never "
     "dressed; CIB-SCHED-NC105 held by the ctr4 variant at "
     "1.03$\\times$/1.04$\\times$; the llvm-mca structural prediction "
     "confirmed both ways (port-5 38.70\\%, port-0 23.08\\%, 130.0-cycle "
     "ceiling, the CTR interleave depth the lever)"),
    ("Oracle inter-family independence (wave 32)", "measured, hypothesis REFUTED",
     "the two open-weights families (qwen14b principal, qwen7b verification "
     "replay at the second serving): 0/128 cryptographic constants "
     "regenerate; oracle vectors 6/18 and 4/18; the recited material is the "
     "memorised public RFC digests and the IV --- falsified at replay, "
     "published as a clean negative; the cost target CIB-EDIT-AMORTI closed "
     "the same wave (101.7/121.6/121.3 at account v3 $\\leq$ 150, the "
     "refactured reading and the earlier miss 501.8/496.9/491.6 published "
     "beside, gains 4.93$\\times$/4.09$\\times$/4.05$\\times$ recomposed)"),
]


def porter():
    src = SRC.read_text(encoding="utf-8")
    # 1) l'addendum à la ligne CF3 Tamarin : après « no verdict fabricated »
    ancre = "the ProVerif port delivered and not yet run; no verdict fabricated"
    assert ancre in src, "l'ancre Tamarin de la v0.34.0 est introuvable"
    src = src.replace(ancre, ancre + ADDENDUM_TAMARIN)
    # 2) les trois lignes nouvelles : avant \end{longtable}
    fin = "\\end{longtable}"
    assert fin in src, "la fin de la table est introuvable"
    bloc = "\n".join(
        f"{claim} & {statut} & {ev} \\\\" for claim, statut, ev in LIGNES_NOUVELLES)
    src = src.replace(fin, bloc + "\n" + fin)
    # 3) l'entête commentée : la version portée
    src = src.replace(
        "% Table des statuts systématiques — v0.19.0 :",
        "% Table des statuts systématiques — v0.19.0, portée à l'état v0.37.0 "
        "(les trois lignes de la vague 32 + l'addendum daté ProVerif à la "
        "ligne Tamarin — extraits de la pièce v0.37.0) :")
    DST.write_text(src, encoding="utf-8")
    return src


if __name__ == "__main__":
    porter()
    # les contrôles : les lignes attendues rendues
    rendu = DST.read_text(encoding="utf-8")
    attendus = [
        "Three-arm baseline", "Bare-metal AES-512", "Oracle inter-family",
        "v0.37.0 addendum", "Fisher $p = 0.0047$", "0/128",
        "4.92$\\times$", "no verdict fabricated",
    ]
    manquants = [a for a in attendus if a not in rendu]
    nb_lignes_data = len(re.findall(r"\\\\\s*$", rendu, re.M))
    print("Lignes de data rendues :", nb_lignes_data)
    if manquants:
        print("MANQUANTS :", manquants)
        sys.exit(1)
    print("La table des statuts v0.38.0 est portée :", DST)
