#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""falsifications_port.py — LA BATTERIE DU PORT (la loi 8 : TOUT GARDE NEUF
FALSIFIÉ avant d'être déclaré tenant ; la méthode de S03 — douze défauts
historiques réintroduits sur copies de laboratoire, douze attrapés).

LA COPIE DE LABORATOIRE DU P3 : l'entrée arbitraire est LE MODÈLE LEVÉ (les
ensembles déclarés par instruction) — la copie mutée est le modèle avec
l'instruction insérée ou la forme déviée, LES ADRESSES INTACTES (la méthode
des rustines MÊME LONGUEUR de S03, portée au niveau du levé : jamais
l'artefact n'est touché — le corpus et la pièce demeurent INTACTS au git).

LES DÉFAUTS RÉINTRODUITS (les classes historiques de la table P2) :

  FP1  ABI-ALIGNEMENT   la classe du run 4 (loupe-10 .peindre pile ≡ 8) :
      un push semé avant le call IAT → rsp ≡ 8 (mod 16) au point d'appel ;
  FP2  ABI-ARGS-PILE    la classe du run 4 (loupe-01 R4) : un call
      CreateFileW (3 arguments au-delà du 4e) semé SANS écriture
      [rsp+0x20]+ — l'argument part au hasard de la pile ;
  FP3  C4-CHARGEUR      la classe D35/run 9 ([OFT-QWORD]) : le rip-relatif
      du call DÉVIÉ vers 0x2400 — l'IAT d'antan, HORS les plages déclarées
      (le slot hors résolution reste NULL : call 0) ;
  FP4  P4-ENVELOPPE     la classe du run 2 (le BSS hors enveloppe) : le
      lea rip-relatif DÉVIÉ au-delà de toute zone déclarée — la référence
      fauttera au terrain, jamais au labo ;
  FP5  X4-RÈGLE-DURE    la classe D38 (les dimensions dans r11) : un
      syscall semé puis r11 relu — la destruction GARANTIE PAR
      SPÉCIFICATION ;
  FP6  X8/E1-ÉTAT       la classe D42 (l'initialiseur retiré du m2) : le
      lea du CADRE DÉVIÉ vers un offset sans écrivain ni initialisation —
      l'état hérité du néant ;
  FP7  X8/E2-FANTÔME    l'orchestrateur fantôme : un lea + une écriture
      semés HORS toute zone déclarée ;
  FP8  X2-CHEVAUCHEMENT la classe D36 (RECT.top lu comme largeur) : le
      contrat de labo porte deux champs au même recouvrement ;
  FP9  X2-ENVELOPPE     la classe du run 3 ([CADRE-NÉ]) : le champ POIGNÉE
      déclaré au-delà de l'image initiale que le build pose ;
  FP10 X2-COHÉRENCE     l'écart de TYPE du run 3 (la sentinelle à +8 lue
      comme la TAILLE à +8) : le champ déclaré u32 à la taille 8 ;
  FP11 X3-ABSENT        la classe D37 (le jumeau silencieux) : le contrat
      du domaine SANS le canal écran ;
  FP12 X3-INCOMPLET     le schéma de témoin AMOINDRI : le canal journal
      déclaré sans ses cinq motifs (la ligne de sonde retirée).

ET LES RÉFÉRENCES : les contrats sains du corpus (les 27) courus aux sept
instruments par rejeu_port.py — les faux positifs y seraient nommés (le
bilan du rapport). Sortie 0 ssi TOUT ATTRAPÉ, 1 sinon."""

from __future__ import annotations

import copy
import sys
from pathlib import Path

ICI = Path(__file__).parent
sys.path.insert(0, str(ICI))

from contrats_corpus import LOUPE, construire       # noqa: E402
from port_sondes import (Champ, ContratCible,       # noqa: E402
                         instrument_x2, instrument_x3, sonder_abi,
                         sonder_chargeur, sonder_etat, sonder_protections,
                         sonder_volatils)


# ------------------------------------------------------------- les helpers
def _trouver(modele, mn=None, forme_part=None, adresse=None):
    for m in modele:
        if adresse is not None and m["adresse"] == adresse:
            return m
        if mn and m["mnemonique"] == mn and (
                forme_part is None or forme_part in m["forme"]):
            return m
    return None


def _copie(contrat, modele2):
    """Le contrat sur la copie mutée du modèle (les octets inchangés — la
    mutation vit au levé, la copie de laboratoire du P3)."""
    return ContratCible(
        nom=contrat.nom + "-LABO", octets=contrat.octets, base=contrat.base,
        modele=modele2, zones=contrat.zones, data_initial=contrat.data_initial,
        champs_data=contrat.champs_data, canaux=contrat.canaux,
        feuilles=contrat.feuilles, args_pile=contrat.args_pile,
        plages_iat=contrat.plages_iat,
        note_source="COPIE DE LABORATOIRE — le modèle muté, les adresses "
                    "intactes, jamais l'artefact")


def _inserer_apres(modele, ancre, ins):
    """Insère l'instruction `ins` après celle à l'adresse `ancre` (l'adresse
    de la copie : celle de l'ancre + sa taille — le document de labo)."""
    m2 = []
    for m in modele:
        m2.append(dict(m))
        if m["adresse"] == ancre:
            d = dict(ins)
            d["adresse"] = m["adresse"] + len(m["octets"]) // 2
            m2.append(d)
    return m2


def _devier_rip(modele, adresse, nouvelle_eff):
    """Dévie la forme rip-relative de l'instruction à `adresse` pour qu'elle
    résolve à `nouvelle_eff` (la forme ET le memops — les deux sources de la
    résolution au simulateur)."""
    m2 = []
    for m in modele:
        d = dict(m)
        if m["adresse"] == adresse:
            taille = len(m["octets"]) // 2
            disp = nouvelle_eff - (m["adresse"] + taille)
            signe = "+" if disp >= 0 else "-"
            d["forme"] = (f"qword ptr [rip {signe} {abs(disp):#x}]"
                          if m["mnemonique"] == "call"
                          else f"{m['forme'].split(',')[0]}, "
                               f"[rip {signe} {abs(disp):#x}]")
            d["memops"] = [[t, ta, b, i, disp if b == "rip" else dd, s, r]
                           for (t, ta, b, i, dd, s, r) in
                           [list(x) for x in m["memops"]]]
        m2.append(d)
    return m2


LES_RÉSULTATS = []


def _épreuve(nom, attendu, constats, filtre=None):
    """Une épreuve : le défaut `attendu` (sonde/axe) est-il ATTRAPÉ ?"""
    attrapes = [k for k in constats
                if k.verdict == "DÉFAUT" and (filtre is None or filtre(k))]
    ok = bool(attrapes)
    LES_RÉSULTATS.append((nom, attendu, ok, attrapes))
    print(f"  {nom} — {'ATTRAPÉ' if ok else 'MANQUÉ'} ({attendu})")
    for k in attrapes[:2]:
        print(f"      [{k.sonde}/{k.axe}] {k.detail[:118]}")
    return ok


# ------------------------------------------------------------- la batterie
def main():
    print("LA BATTERIE DU PORT — la loi 8 : chaque garde portée falsifiée "
          "sur copie de laboratoire (jamais l'artefact)")
    base05 = construire("loupe-05")
    base01 = construire("tls13-01")
    base02 = construire("tls13-02")

    # FP1 — ABI-ALIGNEMENT : le push semé JUSTE AVANT le premier call (run 4)
    calls = [i for i, m in enumerate(base05.modele) if m["mnemonique"] == "call"]
    ancre = base05.modele[calls[0] - 1]["adresse"]
    m2 = _inserer_apres(base05.modele, ancre, {
        "octets": "50", "mnemonique": "push", "forme": "rax",
        "classe": "push × reg", "lectures": ["rax"], "ecritures": ["rsp"],
        "memops": []})
    c2 = _copie(base05, m2)
    _épreuve("FP1 ABI-ALIGNEMENT (le push semé, pile ≡ 8 au call)",
             "abi/ALIGNEMENT", sonder_abi(c2),
             lambda k: k.axe == "ALIGNEMENT")

    # FP2 — ABI-ARGS-PILE : le call CreateFileW sans [rsp+0x20]+ (run 4)
    #     (inséré en tête de bloc, adresse fictive AVANT le bloc : aucun
    #     argument posé avant lui — les adresses d'origine intactes)
    slot_cfw = (LOUPE.R_IAT_K32
                + 8 * LOUPE.IAT_KERNEL32.index("CreateFileW"))
    adr_f = base05.base - 6
    disp = slot_cfw - (adr_f + 6)
    ins = {"adresse": adr_f,
           "octets": "ff15" + abs(disp).to_bytes(4, "little").hex(),
           "mnemonique": "call",
           "forme": f"qword ptr [rip {'+' if disp >= 0 else '-'} {abs(disp):#x}]",
           "classe": "call × mem", "lectures": [], "ecritures": [],
           "memops": [["R", 8, "rip", None, disp, 1, None]]}
    m2 = [ins] + [dict(m) for m in base05.modele]
    c2 = _copie(base05, m2)
    _épreuve("FP2 ABI-ARGS-PILE (CreateFileW sans [rsp+0x20]+)",
             "abi/ARGUMENTS-PILE", sonder_abi(c2),
             lambda k: k.axe == "ARGUMENTS-PILE")

    # FP3 — C4 : le call dévié vers 0x2400 (l'IAT d'antan, D35/run 9)
    call = _trouver(base05.modele, mn="call", forme_part="rip")
    m2 = _devier_rip(base05.modele, call["adresse"], 0x2400)
    c2 = _copie(base05, m2)
    _épreuve("FP3 C4-CHARGEUR (le call dévié vers l'IAT d'antan 0x2400)",
             "chargeur/C4", sonder_chargeur(c2))

    # FP4 — P4 : le lea du CADRE dévié hors toute zone (le BSS du run 2)
    #     (les accès [rbx±d] qui suivent — base constante, sans index —
    #     résolvent à l'adresse déviée : la référence hors enveloppe)
    lea_c = _trouver(base05.modele, mn="lea", forme_part="[rip")
    m2 = _devier_rip(base05.modele, lea_c["adresse"], 0x21000)
    c2 = _copie(base05, m2)
    _épreuve("FP4 P4-ENVELOPPE (le lea dévié à 0x21000, hors zones)",
             "protections/P4", sonder_protections(c2),
             lambda k: k.axe == "P4")

    # FP5 — X4 RÈGLE DURE : le syscall semé puis r11 relu (D38)
    m2 = _inserer_apres(base01.modele, base01.modele[0]["adresse"], {
        "octets": "0f05", "mnemonique": "syscall", "forme": "",
        "classe": "syscall × (sans opérande)", "lectures": ["rax"],
        "ecritures": ["r11", "rcx"], "memops": []})
    # puis la lecture de r11 : mov rax, r11 inséré après le syscall
    m2 = _inserer_apres(m2, m2[1]["adresse"], {
        "octets": "4c89d8", "mnemonique": "mov", "forme": "rax, r11",
        "classe": "mov × reg × reg", "lectures": ["r11"], "ecritures": ["rax"],
        "memops": []})
    c2 = _copie(base01, m2)
    _épreuve("FP5 X4-RÈGLE-DURE (le syscall semé, r11 relu)",
             "volatils/RÈGLE-DURE", sonder_volatils(c2),
             lambda k: k.axe == "RÈGLE-DURE")

    # FP6 — X8/E1 : le lea du CADRE dévié vers +600 (sans écrivain ni init)
    m2 = _devier_rip(base05.modele, lea_c["adresse"], LOUPE.R_CADRE + 600)
    c2 = _copie(base05, m2)
    _épreuve("FP6 X8/E1-ÉTAT (le lea dévié à CADRE+600, l'orphelin)",
             "etat/E1", sonder_etat(c2), lambda k: k.axe == "E1")

    # FP7 — X8/E2 : le lea + l'écriture semés hors toute zone (le fantôme)
    adr_f = base01.base - 16
    disp = 0x21000 - (adr_f + 7)
    ins_lea = {"adresse": adr_f, "octets": "488d0d00000000",
               "mnemonique": "lea",
               "forme": f"rcx, [rip {'+' if disp >= 0 else '-'} {abs(disp):#x}]",
               "classe": "lea × reg × mem", "lectures": [],
               "ecritures": ["rcx"], "memops": []}
    ins_mov = {"adresse": adr_f + 7, "octets": "488901",
               "mnemonique": "mov", "forme": "qword ptr [rcx], rax",
               "classe": "mov × mem × reg", "lectures": ["rcx", "rax"],
               "ecritures": [],
               "memops": [["W", 8, "rcx", None, 0, 1, None]]}
    m2 = [ins_lea, ins_mov] + [dict(m) for m in base01.modele]
    c2 = _copie(base01, m2)
    _épreuve("FP7 X8/E2-FANTÔME (l'écriture semée hors zone déclarée)",
             "etat/E2", sonder_etat(c2), lambda k: k.axe == "E2")

    # FP8/9/10 — X2 : le contrat de labo du CADRE (D36, le run 3)
    labo = ContratCible(
        nom="CADRE-LABO", octets=b"", base=0, modele=[],
        zones=base05.zones,
        data_initial={"CADRE": base05.data_initial["CADRE"]},
        champs_data=[
            Champ("RECT.top", LOUPE.CADRE_CHEMIN, 4, "u32", "CADRE"),
            Champ("RECT.left", LOUPE.CADRE_CHEMIN + 2, 8, "u64", "CADRE"),
            Champ("POIGNÉE", 960, 8, "u64", "CADRE"),
            Champ("SENTINELLE", 0, 8, "u32", "CADRE"),
        ],
        note_source="COPIE DE LABORATOIRE X2 — le CADRE aux champs fautifs")
    cs = instrument_x2(labo)
    _épreuve("FP8 X2-CHEVAUCHEMENT (RECT.top/RECT.left de D36)",
             "x2/CHEVAUCHEMENT", cs, lambda k: k.axe == "CHEVAUCHEMENT")
    _épreuve("FP9 X2-ENVELOPPE (la POIGNÉE à +960, [CADRE-NÉ])",
             "x2/ENVELOPPE", cs, lambda k: k.axe == "ENVELOPPE")
    _épreuve("FP10 X2-COHÉRENCE (la SENTINELLE u32 déclarée 8)",
             "x2/COHÉRENCE", cs, lambda k: k.axe == "COHÉRENCE")

    # FP11 — X3 : le contrat sans le canal écran (D37, le jumeau silencieux)
    sans_ecran = dict(base05.canaux)
    sans_ecran.pop("ecran")
    c2 = _copie(base05, [dict(m) for m in base05.modele])
    c2.canaux = sans_ecran
    _épreuve("FP11 X3-ABSENT (le canal écran retiré — D37)",
             "x3/CANAL-ABSENT", instrument_x3(c2),
             lambda k: k.axe == "CANAL-ABSENT" and "ÉCRAN" in k.detail)

    # FP12 — X3 : le journal amputé de sa ligne de sonde
    boiteux = dict(base05.canaux)
    j = dict(boiteux["journal"])
    j.pop("ligne_sonde")
    boiteux["journal"] = j
    c2 = _copie(base05, [dict(m) for m in base05.modele])
    c2.canaux = boiteux
    _épreuve("FP12 X3-INCOMPLET (le journal sans sa ligne de sonde)",
             "x3/CANAL-INCOMPLET", instrument_x3(c2),
             lambda k: k.axe == "CANAL-INCOMPLET")

    # LE BILAN
    manques = [n for n, _, ok, _ in LES_RÉSULTATS if not ok]
    print()
    print(f"LE BILAN : {len(LES_RÉSULTATS) - len(manques)}/{len(LES_RÉSULTATS)} "
          f"ATTRAPÉS" + (f" — MANQUÉS : {', '.join(manques)}"
                         if manques else " — LA RÉFÉRENCE TENUE"))
    return 1 if manques else 0


if __name__ == "__main__":
    sys.exit(main())
