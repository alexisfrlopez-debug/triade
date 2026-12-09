#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verifie_hex8_loupe17.py — LE HEX8 DE LOUPE-17 VIT-IL AU SCÉNARIO DU
HARNAIS ? (la requalification P4 de loupe-17 @0x207 : la cible mutée
0x66d4 tombe au padding puis RE-POSE r9d=28 et r10=rax — la divergence
possible du témoin « N o écrits · 0xA..0xB »).

LE GESTE : le SAINT exécuté au scénario du rejeu, un hook comptant les
exécutions de .hex8 (0x66d8) et de .hex8_boucle (0x66e8) — si la voie ne
vit pas au scénario, le mutant @0x207 ne peut pas y diverger : le chemin
est NON EXERCÉ par le harnais."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import pathlib
import sys

REPO = pathlib.Path("/home/z/my-project/depot")
sys.path.insert(0, str(REPO / "scripts"))


def charger_module(nom, chemin):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nom] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    HE = charger_module("h_edition_p4hex8", REPO / "loupe" / "harnais_edition.py")
    HN = charger_module("h_noyau_p4hex8", REPO / "loupe" / "harnais_noyau.py")
    REJEU = charger_module("rej_v140_p4hex8", REPO / "scripts" / "rejeu_survivants_v140.py")

    TEM = b"temoin-rejeu.bin"
    os_v = HE.OSEdition()
    os_v.declarer(TEM, HE.FichierEditable(contenu=bytes(
        (i * 7 + 3) % 256 for i in range(2000))))
    emul = HE.EmulationEdition(
        os_v, (REPO / "tls13" / "proxy.exe").read_bytes(),
        (REPO / "m1" / "selftest.exe").read_bytes(),
        (REPO / "demo" / "demo.exe").read_bytes())

    HEX8, BOUCLE = 0x66d8, 0x66e8
    passages = {HEX8: 0, BOUCLE: 0}

    def hook(uc, addr, size, ud):
        if addr == HEX8:
            passages[HEX8] += 1
        elif addr == BOUCLE:
            passages[BOUCLE] += 1

    emul.uc.hook_add(1, hook)  # 1 = UC_HOOK_CODE
    with contextlib.redirect_stdout(io.StringIO()):
        r = emul.appeler_winmain(f"loupe.exe {TEM.decode()}",
                                 messages=REJEU.SCENARIO)
    print("le scénario du rejeu exécuté sur le SAINT")
    print(f"  exit_code={r.get('exit_code')}  crash={r.get('crash')}")
    print(f"  passages à .hex8 (0x66d8)      : {passages[HEX8]}")
    print(f"  passages à .hex8_boucle (0x66e8): {passages[BOUCLE]}")
    if passages[HEX8] == 0:
        print("\nLA VOIE NE VIT PAS au scénario du harnais — le mutant")
        print("@0x207 ne peut pas y diverger : le chemin hex8 est NON")
        print("EXERCÉ par le harnais (la sauvegarde non servie au scénario).")
    else:
        print("\nLA VOIE VIT au scénario — le mutant @0x207 y fut confronté")
        print("et ne diverga pas : la convergence d'antan tenait mécaniquement.")


if __name__ == "__main__":
    main()
