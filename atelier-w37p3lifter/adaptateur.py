#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""adaptateur.py — L'ADAPTATEUR D'ENTRÉE ARBITRAIRE (P3, le chantier CH-09,
la vague 37 « Débusquage » ; le plan gelé PLAN-W37P3LIFTER.md).

LE LIFTER VALIDÉ SANS LE TOUCHER : soundness_lifter.py (l'atelier hrbdfy6i4)
importé en lecture — ensembles_declares (capstone + la table d'augmentation
A1–A17), l'Oracle Unicorn, confronter (le juge). Aucune ligne du lifter n'est
modifiée par la présente.

LA GARDE AU CHARGEMENT (fail-closed, la lettre du prompt P3) :
charger_octets décode l'entrée (capstone) ; la PREMIÈRE instruction dont la
classe (mnémonique × forme normalisée — la même clé que garde_domaine.py) est
HORS DOMAINE VALIDÉ → REFUS CLASSE-NON-MODÉLISÉE : l'entrée entière est
refusée, RIEN n'est exécuté (aucun oracle ne vit dans ce code-là — le refus
précède le levage, structuralement : « pas à l'exécution ») ; un trou de
décodage → REFUS DÉCODAGE-IMPOSSIBLE. JAMAIS une approximation silencieuse.

LE REGISTRE DES REFUS (registre_refus.jsonl) : une ligne par refus, dans
l'ordre du chargement — jamais une ligne réécrite ; le compte se publie AVEC
le périmètre.

LE VOCABULAIRE ne s'étend QUE PAR DÉCISION NOMMÉE (etendre) portant une
confrontation à zéro divergence — AUCUNE EXTENSION N'EST FAITE par la présente
(le mécanisme vit, inutilisé ; le domaine demeure les classes des blocs)."""
from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

REPO = pathlib.Path("/home/z/my-project/depot")
LIFT = REPO / "atelier-lifter-hrbdfy6i4"
ICI = REPO / "atelier-w37p3lifter"
sys.path.insert(0, str(LIFT))

import capstone  # noqa: E402
import soundness_lifter as SL            # le lifter validé, EN LECTURE     # noqa: E402
from garde_domaine import forme_normale  # la même normalisation            # noqa: E402

CS = SL.CS          # capstone détaillé, le même moteur que la campagne
CODE = SL.CODE      # 0x400000 — l'adresse de chargement arbitraire


# --------------------------------------------------------------- LE DOMAINE
def domaine_validé():
    """Les classes (mnémonique × forme normalisée) des lignes de BLOCS de
    soundness_registres.csv — le domaine sur lequel la campagne établit zéro
    divergence (garde_domaine.py : dans=0). LA MÊME SOURCE, LA MÊME CLÉ."""
    vocab = set()
    rows = list(csv.reader(open(LIFT / "soundness_registres.csv",
                                encoding="utf-8"), delimiter="\t"))
    for r in rows[1:]:
        if r[0] != "MUTANT":
            vocab.add((r[3], forme_normale(r[4])))
    return vocab


VOCABULAIRE = domaine_validé()


class Refus(Exception):
    """Le refus NOMMÉ — jamais une approximation silencieuse."""

    def __init__(self, motif, detail):
        self.motif = motif          # CLASSE-NON-MODÉLISÉE | DÉCODAGE-IMPOSSIBLE | EXTENSION-REFUSÉE
        self.detail = detail        # le nom complet : l'instruction, la classe, l'entrée
        super().__init__(f"{motif} : {detail}")


class Adaptateur:
    """L'adaptateur d'entrée arbitraire : charger (la garde) → le modèle levé
    (les ensembles déclarés par instruction) ; confronter (le juge, la phase
    SÉPARÉE — jamais au chargement)."""

    def __init__(self, registre=None):
        self.registre = pathlib.Path(registre or (ICI / "registre_refus.jsonl"))
        self.registre.parent.mkdir(parents=True, exist_ok=True)
        self.refus = 0            # le compte de la session de chargement

    # ------------------------------------------------------------- le registre
    def _consigner(self, entree, octets, premiere, motif):
        ligne = {
            "horodatage": datetime.now(ZoneInfo("Europe/Paris")).isoformat(
                timespec="seconds"),
            "entree": entree,
            "sha256": hashlib.sha256(octets).hexdigest(),
            "premiere_refusee": premiere,
            "motif": motif,
            "garde": "AU_CHARGEMENT",
        }
        with open(self.registre, "a", encoding="utf-8") as f:
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
        self.refus += 1

    # ------------------------------------------------------------ la garde
    def charger_octets(self, nom, octets, base=CODE):
        """Charge une entrée ARBITRAIRE (octets x86-64). Retourne le modèle
        levé (liste, une entrée par instruction) ; lève Refus nommé sinon —
        AU CHARGEMENT, rien n'est exécuté."""
        instructions, consomme = [], 0
        for ins in CS.disasm(bytes(octets), base):
            instructions.append(ins)
            consomme += ins.size
        if consomme != len(octets) or not instructions:
            trou = len(octets) - consomme
            premiere = {"adresse": hex(base + consomme),
                        "octets_non_décodés": trou,
                        "mnemonique": None, "forme": None, "classe": None}
            self._consigner(nom, octets, premiere, "DÉCODAGE-IMPOSSIBLE")
            raise Refus("DÉCODAGE-IMPOSSIBLE",
                        f"{nom} : {trou} octet(s) non décodés à "
                        f"{base + consomme:#x} — l'entrée entière refusée")
        for ins in instructions:
            classe = (ins.mnemonic, forme_normale(ins.op_str))
            if classe not in VOCABULAIRE:
                premiere = {"adresse": hex(ins.address),
                            "octets": bytes(ins.bytes).hex(),
                            "mnemonique": ins.mnemonic,
                            "forme": ins.op_str,
                            "classe": f"{classe[0]} × {classe[1]}"}
                self._consigner(nom, octets, premiere, "CLASSE-NON-MODÉLISÉE")
                raise Refus(
                    "CLASSE-NON-MODÉLISÉE",
                    f"{nom} : {ins.mnemonic} {ins.op_str} "
                    f"[{bytes(ins.bytes).hex()}] à {ins.address:#x} — la "
                    f"classe « {classe[0]} × {classe[1]} » n'est pas "
                    f"modélisée ; l'entrée entière refusée AU CHARGEMENT, "
                    f"rien n'est exécuté")
        # l'entrée acceptée : LE MODÈLE LEVÉ (les ensembles déclarés)
        modele = []
        for ins in instructions:
            lectures, ecritures, memops = SL.ensembles_declares(ins)
            modele.append({
                "_ins": ins,
                "adresse": ins.address, "octets": bytes(ins.bytes).hex(),
                "mnemonique": ins.mnemonic, "forme": ins.op_str,
                "classe": f"{ins.mnemonic} × {forme_normale(ins.op_str)}",
                "lectures": sorted(lectures), "ecritures": sorted(ecritures),
                "memops": [list(m) for m in memops],
            })
        return modele

    def charger_bloc(self, bid):
        """Charge un bloc du corpus (la notation assemblée par keystone —
        la machinerie d'origine, la même adresse/rva que la campagne)."""
        rva, octets = SL.assembler_bloc_bid(bid)
        return self.charger_octets(f"bloc:{bid}", octets, base=rva)

    # ------------------------------------------------- la phase SÉPARÉE : le juge
    def confronter_modele(self, modele, oracle, mutation=None, cible=0):
        """Confronte le modèle levé (phase SÉPARÉE du chargement — le juge de
        la campagne, SL.confronter). La mutation altère le modèle déclaré
        d'UNE instruction (le contrôle négatif CN2)."""
        resultats = []
        for i, m in enumerate(modele):
            mut = mutation if i == cible else None
            resultats.append(SL.confronter(m["_ins"], oracle, mutation=mut))
        return resultats

    # --------------------------------------- l'extension par décision nommée
    def etendre(self, mnemonique, forme, motive, divergences=None):
        """L'unique porte d'extension du domaine — REFUSÉ sans décision nommée
        portant une confrontation à ZÉRO divergence. INUTILISÉ à la présente
        (le mécanisme vit ; le domaine demeure les classes des blocs)."""
        if divergences != 0 or not motive:
            raise Refus("EXTENSION-REFUSÉE",
                        f"« {mnemonique} × {forme} » : l'admission exige une "
                        f"décision nommée portant une confrontation à zéro "
                        f"divergence (divergences={divergences!r}) — jamais "
                        f"admission silencieuse")
        classe = (mnemonique, forme)
        ligne = {"horodatage": datetime.now(ZoneInfo("Europe/Paris")).isoformat(
                    timespec="seconds"),
                 "classe": f"{mnemonique} × {forme}", "motif": motive,
                 "divergences": 0}
        with open(ICI / "decisions_vocabulaire.jsonl", "a",
                  encoding="utf-8") as f:
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
        VOCABULAIRE.add(classe)


if __name__ == "__main__":
    print(f"LE DOMAINE VALIDÉ : {len(VOCABULAIRE)} classes "
          f"(mnémonique × forme normalisée) — la source : "
          f"soundness_registres.csv, lignes de blocs (garde_domaine.py)")
