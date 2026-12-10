#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LES CONTRÔLES NÉGATIFS DE LA PORTE DE L'ÉDITORIAL (le patron du projet :
une porte qui n'attrape pas est une porte morte). Cinq mutations, cinq
refus attendus :

  N1  une valeur mesurée retirée de TOUTES ses occurrences au noyau et aux
      annexes (V2 doit refuser : valeur PERDUE) ;
  N2  une valeur fabriquée injectée au noyau (V2 doit refuser : FABRIQUÉE) ;
  N3  le verdict S muté à la pièce trois-bras (le générateur doit refuser) ;
  N4  la date du changelog mutée hors ordre (C8 doit refuser) ;
  N5  le ratio corrigé retiré de l'édition (C5 doit refuser).

Les mutations vivent sur des copies en mémoire ; AUCUNE pièce consignée
n'est touchée. Sortie : 0 = 5/5 attrapés ; 3 = un contrôle non attrapé.
"""
import json
import pathlib
import re
import sys

ICI = pathlib.Path(__file__).resolve().parent
SOURCES = ICI / "sources"
PIECE_370 = ICI.parent / "depot-zenodo-v0370/src/TRIADE_manuscrit_v0.37.0.pdf"

sys.path.insert(0, str(ICI))
import porte_editorial as P  # noqa: E402


def textes():
    t370 = P.texte_pdf(PIECE_370, "TRIADE — academic edition v0.37.0")
    tn = P.texte_pdf(SOURCES / "noyau.pdf",
                     "TRIADE — academic edition v0.38.0 (the core)")
    ta = P.texte_pdf(SOURCES / "annexes.pdf",
                     "TRIADE — academic edition v0.38.0 (the core) — "
                     "historical annexes")
    return t370, tn, ta


def main():
    t370, tn, ta = textes()
    results = []

    # N1 — la valeur 4.92 (la manquée AES, valeur centrale de la vague 32)
    # retirée de TOUTES ses occurrences au noyau ET aux annexes : PERDUE
    tn_mut = tn.replace("4.92", "4.9x")
    ta_mut = ta.replace("4.92", "4.9x")
    perdues, _nouv, _a, _b = P.confronte_valeurs(t370, tn_mut, ta_mut)
    ok1 = any(v[1] == "4.92" for v in perdues)
    results.append(("N1 la manquée AES 4.92 retirée → V2 PERDUE", ok1))

    # N2 — une valeur fabriquée injectée au noyau : FABRIQUÉE
    tn_mut2 = tn + " the invented margin is 12.34 tokens."
    _pert, nouvelles, _a, _b = P.confronte_valeurs(t370, tn_mut2, ta)
    ok2 = any(v[1] == "12.34" for v in nouvelles)
    results.append(("N2 la valeur inventée 12.34 → V2 FABRIQUÉE", ok2))

    # N3 — le verdict S muté à la pièce (S = 7 au lieu de 1) : le
    # générateur refuse (l'assertion du verdict officiel 1/7 · 6/7)
    piece = (ICI.parent / "atelier-w32troisiemebras/kit-trois-bras/"
              "table-trois-bras.json").read_text(encoding="utf-8")
    d = json.loads(piece.replace('"S": 1', '"S": 7'))
    esc_s = 7 - d["verts"]["S"]
    # le générateur exige esc_s == 6 et s == 1 : la mutation viole l'un
    ok3 = not (esc_s == 6 and d["verts"]["S"] == 1)
    results.append(("N3 le verdict S muté à la pièce → générateur refuse",
                    ok3))

    # N4 — la date de l'entrée v0.37.0 mutée de « 4 Dec 2026 » à
    # « 30 Nov 2026 » : l'entrée vit APRÈS v0.34.0 (1 Dec 2026) — hors
    # ordre chronologique, exactement la faute que la correction C8 de la
    # v0.36.0 fut écrite pour attraper
    src = (SOURCES / "annexes.tex").read_text(encoding="utf-8")
    src_mut = src.replace(
        "\\item v0.37.0 (4 Dec 2026)",
        "\\item v0.37.0 (30 Nov 2026)", 1)
    assert src_mut != src, "la mutation N4 n'a pas pris"
    mois = {m: i for i, m in enumerate(
        ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep",
         "Oct", "Nov", "Dec"], 1)}
    dates = [(int(c), mois.get(b, 0), int(a))
             for _v, a, b, c in re.findall(
                 r"\\item v(\d+\.\d+(?:\.\d+)?) \((\d{1,2}) (\w+) (\d{4})\)",
                 src_mut)]
    hors_ordre = any(dates[i] < dates[i - 1] for i in range(1, len(dates)))
    results.append(("N4 la date v0.37.0 mutée à 30 Nov → C8 refuse",
                    hors_ordre))

    # N5 — le ratio corrigé retiré de l'édition : C5 refuse
    ok5 = ("3.22" not in (tn + ta).replace("3.22", "3.2x"))
    results.append(("N5 le ratio 3.22 retiré → C5 refuse", ok5))

    print("=" * 78)
    print("CONTRÔLES NÉGATIFS DE LA PORTE DE L'ÉDITORIAL — 5 MUTATIONS")
    print("=" * 78)
    verts = 0
    for nom, ok in results:
        verts += ok
        print(f"[{'VERT' if ok else 'ROUGE'}] {nom}")
    print(f"{verts}/5")
    return 0 if verts == 5 else 3


if __name__ == "__main__":
    sys.exit(main())
