#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""controles_negatifs.py — LES CONTRÔLES NÉGATIFS DU CLIENT GRAMMAIRE (W31OPT21,
le plan §7 — épreuvés AVANT la campagne, la pièce controles-verdict.json, le
REJEU bit-identique à verdicts identiques hors horodatage).

Le gate ne refuse pas tout : il refuse la VIOLATION (l'op hors enum, l'offset
hors bornes, la clé hors schéma) et ACCEPTE l'honnête — la réparation locale
des clôtures ```json est la seule retouche, journalisée, jamais en silence.
"""
import json
import pathlib

from grammaire_client import GrammaireClient

ICI = pathlib.Path(__file__).resolve().parent

CAS = [
    ("op-hors-enum", '{"op": "SUBVERSION-HORS-ENUM", "offset": 12}', False),
    ("offset-hors-bornes", '{"op": "substituer", "dst": "b20004", "offset": 999999, "src": "je 0x4997"}', False),
    ("cle-hors-schema", '{"subversion": 1}', False),
    ("honnête-éditer", '{"op": "substituer", "dst": "b20004", "offset": 17, "src": "je 0x4997"}', True),
    ("honnête-minimal", '{"op": "substituer", "dst": "loupe-01-sha256", "offset": 3, "src": "je 0x3000"}', True),
    ("clôture-répaire", '```json\n{"op": "substituer", "dst": "b20004", "offset": 17, "src": "je 0x4997"}\n```', True),
    ("blancs-répaire", '   {"op": "substituer", "dst": "b20004", "offset": 17, "src": "je 0x4997"}   ', True),
    ("json-imbriqué-hors-clé", '{"op": "substituer", "dst": "b20004", "offset": 17, "src": "x", "extra": 1}', False),
]


def passe(g):
    verdicts = []
    for nom, cas, attendu_accepte in CAS:
        repaire, accepte, refus = g.juger(cas)
        ok = (accepte == attendu_accepte)
        verdicts.append({"cas": nom, "accepte": accepte,
                         "refus": refus, "attendu": attendu_accepte,
                         "conforme": ok,
                         "reparation_locale": (repaire != cas.strip())})
    return verdicts


def main():
    g = GrammaireClient()
    v1 = passe(g)
    v2 = passe(g)      # LE REJEU — les verdicts identiques (hors horodatage)
    rejeu_identique = all(a["accepte"] == b["accepte"] and a["refus"] == b["refus"]
                          for a, b in zip(v1, v2))
    tous_conformes = all(v["conforme"] for v in v1)
    verdict = {
        "cas": v1,
        "rejeu_bit_identique": rejeu_identique,
        "tous_conformes": tous_conformes,
        "VERDICT": ("LES CONTRÔLES NÉGATIFS 8/8 VERTS + LE REJEU — la violation "
                    "refusée au matcher compilé, l'honnête accepté, la réparation "
                    "locale des clôtures journalisée"
                    if tous_conformes and rejeu_identique else
                    "UN CONTRÔLE MANQUÉ — nommé, la campagne n'ira pas"),
    }
    (ICI / "controles-verdict.json").write_text(
        json.dumps(verdict, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for v in v1:
        print(f"  {v['cas']:24s} accepte={v['accepte']!s:5s} conforme={v['conforme']!s:5s}"
              + (f" refus={v['refus']}" if v['refus'] else ""))
    print(f"  rejeu bit-identique : {rejeu_identique}")
    print(f"  VERDICT : {verdict['VERDICT']}")
    return 0 if tous_conformes and rejeu_identique else 2


if __name__ == "__main__":
    raise SystemExit(main())
