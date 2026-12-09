#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""contrats_corpus.py — LES CONTRATS DES 27 CIBLES DU PASSAGE ARBITRAIRE (le
port des cinq sondes, CH-09, la commande du maître « a et b » — le geste (a)).

Chaque cible acceptée par l'adaptateur (le § 3 du rapport-p3.txt) reçoit SON
CONTRAT : le levé (l'adaptateur — la même source) + la DÉCLARATION DE SON
DOMAINE — IMPORTÉE, jamais retapée :

  les cibles LOUPE (loupe-03/04/05/06/15) — le contrat du domaine loupe :
    les zones .data (loupe/layout.py : R_CADRE, R_JOURNAL, R_ECRAN, …), la
    table des feuilles (les 18 blocs à leurs VA + les héritages M1 scellés
    [R_LIBC01 le memcpy, le memset libc-07] + l'IAT relogée à 0x3100 en
    TROIS plages — les noms dans l'ordre des tuples du layout), les champs
    du CADRE (CHEMIN utf16[260] · TAILLE_F · POIGNÉE · VUE — les constantes
    du layout), LE .DATA INITIAL LU À LA PIÈCE (loupe.exe, la section .data
    — lecture seule, le parse minimal des sections : la poignée
    INVALID_HANDLE_VALUE @+528 y vit, l'initialiseur du build — la retouche
    du run 3) et LES DEUX CANAUX (le JOURNAL — la zone + le schéma de témoin
    du noyau P1 — et L'ÉCRAN — la zone + le témoin vitrine à la clôture) ;

  les cibles TLS13 (les 22 acceptées) — le contrat du domaine tls13 :
    les CONSTANTES DÉCLARÉES (tls13/layout.py : la table K[64] FIPS @R_K,
    les libellés R_LIB_*, R_U9, R_EXP_INV, R_HRR — lecture seule) et les
    feuilles inter-blocs (les entrées des blocs du corpus à leurs RVA —
    SLOTS_TLS13 par soundness_lifter). AUCUN .data initial, AUCUN canal :
    le témoin de la campagne tls13 vit au HARNAIS, pas à la cible — le
    contrat le dit par son ABSENCE, l'instrument X3 la nommera (le résultat
    générateur du port : ces cibles ne se branchent pas au noyau P1 sans
    déclarer leurs canaux — le refus CANAL-ABSENT est SON travail).

LA MÉTHODE (celle de S03, tenue) : zéro valeur retapée — tout vient du
layout importé, de la pièce lue, de l'adaptateur ; le contrat ne devine
rien, l'absence se nomme."""

from __future__ import annotations

import struct
import sys
from pathlib import Path

REPO = Path("/home/z/my-project/depot")
ICI = REPO / "atelier-w37p3lifter"
sys.path.insert(0, str(ICI))

import adaptateur as AD                              # noqa: E402
from port_sondes import (ARGS_PILE, SCHÉMA_DÉFAUT,   # noqa: E402
                         CanalTemoin, Champ, ContratCible, Zone)

# les 27 acceptés du passage arbitraire (rapport-p3.txt § 3)
LES_27 = ["tls13-01", "tls13-02", "tls13-03", "tls13-05", "tls13-06",
          "tls13-07", "tls13-13", "tls13-14", "tls13-15", "tls13-16",
          "tls13-18", "tls13-19", "loupe-06", "tls13-04", "tls13-08",
          "tls13-17", "tls13-09", "tls13-20", "tls13-21", "tls13-22",
          "tls13-24", "tls13-25", "tls13-26", "loupe-03", "loupe-04",
          "loupe-05", "loupe-15"]

LL = AD.SL.LAY          # tls13/layout.py (chargé par soundness_lifter)


# ------------------------------------------------------- le layout loupe (isolation)
def _layout_loupe():
    """loupe/layout.py EN ISOLATION (le nom « layout » est pris par le tls13
    au moment du nôtre — la même zone protégée que pour ARGS_PILE)."""
    import importlib
    garde = sys.modules.pop("layout", None)
    chemin = str(REPO / "loupe")
    sys.path.insert(0, chemin)
    try:
        return importlib.import_module("layout")
    finally:
        sys.path.remove(chemin)
        sys.modules.pop("layout", None)
        if garde is not None:
            sys.modules["layout"] = garde


LOUPE = _layout_loupe()


# ------------------------------------------------- le .data initial lu à la pièce
def _data_initial_loupe():
    """La section .data de loupe.exe LA PIÈCE SCELLÉE (lecture seule) — le
    parse minimal des sections (RVA → raw), le CADRE [R_CADRE, R_EMPREINTES)
    lu OCTET PAR OCTET : l'image d'initialisation que le build posa (le
    miroir exact de la chaîne des tailles — la retouche du run 3 : la
    poignée INVALID_HANDLE_VALUE vit @+528)."""
    data = (REPO / "loupe" / "loupe.exe").read_bytes()
    e = struct.unpack_from("<I", data, 0x3C)[0]
    n = struct.unpack_from("<H", data, e + 6)[0]
    opt = struct.unpack_from("<H", data, e + 20)[0]
    for i in range(n):
        o = e + 24 + opt + i * 40
        nom = data[o:o + 8].rstrip(b"\x00").decode()
        va = struct.unpack_from("<I", data, o + 12)[0]
        ra = struct.unpack_from("<I", data, o + 20)[0]
        if nom == ".data":
            deb = ra + (LOUPE.R_CADRE - va)
            return bytes(data[deb:deb + (LOUPE.R_EMPREINTES - LOUPE.R_CADRE)])
    raise RuntimeError("la section .data introuvable à la pièce")


# ------------------------------------------------------- le contrat du domaine loupe
def contrat_domaine_loupe():
    """Les zones, l'IAT, les feuilles, les champs, l'image initiale et les
    canaux du domaine loupe — TOUT IMPORTÉ du layout, de la pièce et de la
    table ARGS_PILE de l'audit v2."""
    zones = [
        Zone("CADRE", LOUPE.R_CADRE, LOUPE.R_EMPREINTES - LOUPE.R_CADRE),
        Zone("EMPREINTES", LOUPE.R_EMPREINTES, LOUPE.R_SAISIE - LOUPE.R_EMPREINTES),
        Zone("SAISIE", LOUPE.R_SAISIE, LOUPE.R_MOTIF - LOUPE.R_SAISIE),
        Zone("MOTIF", LOUPE.R_MOTIF, LOUPE.R_JOURNAL - LOUPE.R_MOTIF),
        Zone("JOURNAL", LOUPE.R_JOURNAL, LOUPE.ZONE_JOURNAL),
        Zone("ÉCRAN", LOUPE.R_ECRAN, LOUPE.ZONE_ECRAN),
        Zone("HWND", LOUPE.R_HWND, 8),
        Zone("MÉTRIQUES", LOUPE.R_METRIQUES, LOUPE.ZONE_METRIQUES),
        Zone("CUMUL", LOUPE.R_CUMUL, LOUPE.ZONE_CUMUL),
        # l'IAT relogée : la zone des pointeurs RÉSOLUS par le chargeur (le
        # code la LIT — call [rip±d] — jamais ne l'écrit ; lecture seule)
        Zone("IAT", LOUPE.R_IAT_K32, LOUPE.R_IAT_GDI + 8 * len(LOUPE.IAT_GDI32)
             - LOUPE.R_IAT_K32, write=False),
    ]
    # l'IAT relogée : les TROIS plages, les noms dans l'ordre des tuples
    plages, feuilles, args_pile = [], {}, {}
    for debut, noms, famille in (
            (LOUPE.R_IAT_K32, LOUPE.IAT_KERNEL32, "kernel32"),
            (LOUPE.R_IAT_U32, LOUPE.IAT_USER32, "user32"),
            (LOUPE.R_IAT_GDI, LOUPE.IAT_GDI32, "gdi32")):
        plages.append((debut, debut + 8 * len(noms), f"IAT {famille}"))
        for i, nom in enumerate(noms):
            feuilles[debut + 8 * i] = nom
            args_pile[nom] = ARGS_PILE[famille].get(nom, 0)
    # les feuilles du domaine : les 18 blocs à leurs VA + les héritages M1
    for nn in range(1, 19):
        va = getattr(LOUPE, f"LOUPE{nn:02d}_VA")
        feuilles[va] = f"loupe-{nn:02d}"
    feuilles[LOUPE.R_LIBC01] = "libc-01 memcpy (l'héritage M1 scellé)"
    feuilles[getattr(LOUPE, "R_LIBC07", 0x13C0)] = \
        "libc-07 memset (l'héritage M1 scellé)"
    for nom in feuilles.values():
        args_pile.setdefault(nom, 0)       # la convention interne : aucun
    # les champs du CADRE (les constantes du layout — la chaîne des tailles)
    champs = [
        Champ("CHEMIN", 0, LOUPE.CADRE_CHEMIN, "utf16[260]", "CADRE"),
        Champ("TAILLE_F", LOUPE.CADRE_CHEMIN, LOUPE.CADRE_TAILLE_F, "u64", "CADRE"),
        Champ("POIGNÉE", LOUPE.CADRE_CHEMIN + LOUPE.CADRE_TAILLE_F,
              LOUPE.CADRE_POIGNEE, "u64", "CADRE"),
        Champ("VUE", LOUPE.CADRE_CHEMIN + LOUPE.CADRE_TAILLE_F + LOUPE.CADRE_POIGNEE,
              LOUPE.CADRE_VUE, "u64", "CADRE"),
    ]
    # les deux canaux (X3) : le journal au schéma du noyau P1, l'écran vitrine
    canaux = {
        "journal": {
            "zone": "JOURNAL",
            "entete": SCHÉMA_DÉFAUT.entete,
            "ligne_empreinte": SCHÉMA_DÉFAUT.ligne_empreinte,
            "ligne_echec": SCHÉMA_DÉFAUT.ligne_echec,
            "ligne_verdict_vert": SCHÉMA_DÉFAUT.ligne_verdict_vert,
            "ligne_sonde": SCHÉMA_DÉFAUT.ligne_sonde,
            "capture": "le journal d'exécution — ligne par ligne au fil de "
                       "l'eau (la lecture asymétrique du noyau P1)",
        },
        "ecran": {
            "zone": "ÉCRAN",
            "capture": "le témoin vitrine — la capture de la zone ÉCRAN à "
                       "la clôture (le jumeau du journal, D37)",
        },
    }
    return {"zones": zones, "plages_iat": plages, "feuilles": feuilles,
            "args_pile": args_pile, "champs": champs,
            "data_initial": {"CADRE": _data_initial_loupe()},
            "canaux": canaux,
            "note": "le contrat du domaine loupe — loupe/layout.py importé, "
                    "la pièce loupe.exe lue (le .data initial), la table "
                    "ARGS_PILE de l'audit v2, le schéma de témoin du noyau P1"}


# ------------------------------------------------------ le contrat du domaine tls13
def contrat_domaine_tls13():
    """Les constantes déclarées et les feuilles inter-blocs du domaine
    tls13 — tls13/layout.py importé (par soundness_lifter), les entrées des
    blocs du corpus à leurs RVA. AUCUN .data initial, AUCUN canal : le
    témoin de la campagne vit au harnais, pas à la cible — l'absence se
    nomme (l'instrument X3 la refuse : CANAL-ABSENT)."""
    zones = [
        Zone("TABLE-K", LL.R_K, 256, write=False),          # K[64] FIPS 180-4
        Zone("LIBELLÉS", LL.R_LIB_DERIVED,
             LL.R_LIB_FINISHED + 8 - LL.R_LIB_DERIVED, write=False),
        Zone("U9", LL.R_U9, 32, write=False),
        Zone("EXP-INV", LL.R_EXP_INV, 32, write=False),
        Zone("HRR", LL.R_HRR, 32, write=False),
    ]
    feuilles, args_pile = {}, {}
    for cle, (rva, _slot) in LL.SLOTS_TLS13.items():
        num = cle.replace("h", "").lstrip("0") or "0"
        nom = f"tls13-{int(num):02d}"
        feuilles[rva] = nom
        args_pile[nom] = 0     # la convention interne : les données par
        #                        registres et zones, aucun argument pile
    return {"zones": zones, "plages_iat": [], "feuilles": feuilles,
            "args_pile": args_pile, "champs": [], "data_initial": {},
            "canaux": {},
            "note": "le contrat du domaine tls13 — tls13/layout.py importé "
                    "(les constantes FIPS), les entrées des blocs du corpus ; "
                    "AUCUN canal déclaré : le témoin de la campagne vit au "
                    "harnais, pas à la cible (l'instrument X3 nommera "
                    "l'absence — CANAL-ABSENT, son travail)"}


# --------------------------------------------------------------- la construction
_ADAPTATEUR = None


def construire(bid: str) -> ContratCible:
    """Le contrat complet d'une cible du corpus : le levé (l'adaptateur,
    la même source que le rejeu P3) + la déclaration de son domaine."""
    global _ADAPTATEUR
    if _ADAPTATEUR is None:
        _ADAPTATEUR = AD.Adaptateur(
            registre=str(Path("/tmp") / "_registre_port_corpus.jsonl"))
    dom = (contrat_domaine_loupe() if bid.startswith("loupe")
           else contrat_domaine_tls13())
    rva, octets = AD.SL.assembler_bloc_bid(bid)
    modele = _ADAPTATEUR.charger_octets(f"bloc:{bid}", octets, base=rva)
    return ContratCible(
        nom=bid, octets=octets, base=rva, modele=modele,
        zones=dom["zones"], data_initial=dom["data_initial"],
        champs_data=dom["champs"], canaux=dom["canaux"],
        feuilles=dom["feuilles"], args_pile=dom["args_pile"],
        plages_iat=dom["plages_iat"], note_source=dom["note"])


if __name__ == "__main__":
    d = contrat_domaine_loupe()
    print(f"LE DOMAINE LOUPE : {len(d['zones'])} zones, "
          f"{len(d['plages_iat'])} plages IAT, {len(d['feuilles'])} feuilles, "
          f"{len(d['champs'])} champs du CADRE, l'image initiale "
          f"{sum(len(v) for v in d['data_initial'].values())} o, "
          f"{len(d['canaux'])} canaux")
    t = contrat_domaine_tls13()
    print(f"LE DOMAINE TLS13 : {len(t['zones'])} zones constantes, "
          f"{len(t['feuilles'])} feuilles inter-blocs, "
          f"{len(t['canaux'])} canal(aux) (l'absence nommée)")
    for bid in ("loupe-05", "tls13-05"):
        c = construire(bid)
        print(f"  {bid} : base {c.base:#x}, {len(c.modele)} instructions, "
              f"contrat « {c.note_source[:60]}… »")
