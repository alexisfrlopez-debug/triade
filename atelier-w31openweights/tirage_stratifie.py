#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tirage_stratifie.py — LE TIRAGE STRATIFIÉ DE L'ORDRE DES BRAS PAR FAMILLE DE
BLOCS (W31OPENWEIGHTS, le prompt 4 : « tirage stratifié de l'ordre des bras par
famille de blocs : les deux ordres garantis par construction, graine consignée
avant le premier appel, tirage jamais re-défait »).

LES FAMILLES de la grille (les 18 tâches d'édition, la graine 20261117) :
  - CRYPTO : loupe-05-sha256 · loupe-06-md5 (les blocs de primitifs) ;
  - NOTATION : loupe-07-cumul (la révision d'encodage) ;
  - CONTRAT : les QUINZE révisions de contrat R2.

LES DEUX ORDRES GARANTIS PAR CONSTRUCTION (le contraste H7, l'effet d'ordre) :
  - L'ORDRE CANONIQUE (le fichier taches-edition.json, JAMAIS re-tiré) : les
    deux crypto aux positions tardives (12 · 16), la notation en tête (0) ;
  - L'ORDRE STRATIFIÉ (le présent tirage) : UNE crypto à la première moitié,
    UNE à la seconde, la notation à la première moitié — les familles
    RÉPARTIES par construction, l'ordre tiré à la GRAINE consignée ci-dessous.

LA GRAINE (consignée AVANT le premier appel, le tirage JAMAIS re-défait) :
  GRAINE = 20261201 (l'ordre tiré vit au présent fichier — la sortie vérifiée,
  rejouable bit-identique ; le manifeste du kit le consigne).

Usage : python3 tirage_stratifie.py           (l'ordre imprimé + vérifié)
"""
import json
import pathlib
import random
import sys

ICI = pathlib.Path(__file__).resolve().parent
R = ICI.parents[0]
TACHES = json.loads((R / "atelier-opt05-pe6iv71fj" / "taches-edition.json")
                    .read_text(encoding="utf-8"))

GRAINE = 20261201

FAMILLES = {
    "crypto": ["loupe-05-sha256", "loupe-06-md5"],
    "notation": ["loupe-07-cumul"],
    "contrat": [t["bloc"] for t in TACHES
                if t["bloc"] not in ("loupe-05-sha256", "loupe-06-md5",
                                     "loupe-07-cumul")],
}


def tirer():
    """Le tirage stratifié — les positions des familles CONTRAINTES par
    construction (une crypto par moitié, la notation à la première moitié),
    le brassage au sein des familles à la graine, les contrats au reste."""
    rng = random.Random(GRAINE)
    ordre = [None] * 18
    crypto = list(FAMILLES["crypto"])
    rng.shuffle(crypto)
    c1 = rng.randrange(0, 9)            # LA PREMIÈRE crypto — première moitié
    c2 = rng.randrange(9, 18)           # LA SECONDE crypto — seconde moitié
    ordre[c1], ordre[c2] = crypto
    libres_premiere = [i for i in range(9) if ordre[i] is None]
    ordre[rng.choice(libres_premiere)] = FAMILLES["notation"][0]
    contrats = list(FAMILLES["contrat"])
    rng.shuffle(contrats)
    it = iter(contrats)
    for i in range(18):
        if ordre[i] is None:
            ordre[i] = next(it)
    return ordre


def verifier(ordre):
    """LES GARANTIES PAR CONSTRUCTION — vérifiées, jamais supposées."""
    pos = {b: i for i, b in enumerate(ordre)}
    crypto = [pos["loupe-05-sha256"], pos["loupe-06-md5"]]
    notation = pos["loupe-07-cumul"]
    garanties = {
        "une_crypto_première_moitie": min(crypto) < 9,
        "une_crypto_seconde_moitie": max(crypto) >= 9,
        "la_notation_première_moitie": notation < 9,
        "les_dix_huit_présents": sorted(ordre) == sorted(
            [t["bloc"] for t in TACHES]),
    }
    return garanties


def main():
    ordre = tirer()
    garanties = verifier(ordre)
    print("L'ORDRE STRATIFIÉ (la graine", GRAINE, "— jamais re-défait) :")
    for i, b in enumerate(ordre):
        fam = next(f for f, blocs in FAMILLES.items() if b in blocs)
        print(f"  {i:2d}. {b:22s} [{fam}]")
    print("LES GARANTIES PAR CONSTRUCTION :")
    for k, v in garanties.items():
        print(f"  {k:32s} {'VÉRIFIÉE' if v else 'VIOLÉE (!)'}")
    if not all(garanties.values()):
        print("[REFUS] une garantie violée — le tirage ne sera pas livré")
        return 2
    (ICI / "ordre-stratifie.json").write_text(
        json.dumps({"graine": GRAINE, "ordre": ordre, "garanties": garanties,
                    "l_ordre_canonique": [t["bloc"] for t in TACHES]},
                   ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("[écrit] ordre-stratifie.json — le tirage consigné, rejouable "
          "bit-identique à la graine")
    return 0


if __name__ == "__main__":
    sys.exit(main())
