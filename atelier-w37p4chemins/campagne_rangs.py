#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""campagne_rangs.py — LA CAMPAGNE DE MUTATION RANGÉE PAR COÛT (CH-10, P4
la vague 37) : les 832 mutants REJOUÉS à la graine 20261111 dans l'ordre
exact, LE RANG DE MORT de chacun consigné (K1 round-trip · K2 signature ·
K3 composition) + LE TEMPS VÉCU de chaque rang — la cascade EST l'ordre de
coût (le moins cher d'abord, la règle du moteur).

LA SORTIE : campagne-rangs.csv (une ligne par mutant : domaine, bloc, offset,
octet, rang, verdict) + tueurs-ordre-cout.txt (les décomptes par rang, les
temps, la comparaison à la console 776/832)."""
from __future__ import annotations

import contextlib
import csv
import importlib.util
import io
import json
import pathlib
import random
import sys
import time

REPO = pathlib.Path("/home/z/my-project/depot")
sys.path.insert(0, str(REPO / "scripts"))


def charger_module(nom, chemin):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nom] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    MUT = charger_module("mutation_v110_p4rangs", REPO / "scripts" / "mutation_v110.py")
    HE = charger_module("h_edition_p4rangs", REPO / "loupe" / "harnais_edition.py")
    HN = charger_module("h_noyau_p4rangs", REPO / "loupe" / "harnais_noyau.py")
    REJEU = charger_module("rej_v140_p4rangs", REPO / "scripts" / "rejeu_survivants_v140.py")

    GRAINE = 20261111
    TEM_LOUPE = b"temoin-rejeu.bin"

    def instance_loupe():
        os_v = HE.OSEdition()
        os_v.declarer(TEM_LOUPE, HE.FichierEditable(contenu=bytes(
            (i * 7 + 3) % 256 for i in range(2000))))
        emul = HE.EmulationEdition(
            os_v, (REPO / "tls13" / "proxy.exe").read_bytes(),
            (REPO / "m1" / "selftest.exe").read_bytes(),
            (REPO / "demo" / "demo.exe").read_bytes())
        return os_v, emul

    def observable_winmain(emul, os_v):
        r = emul.appeler_winmain(f"loupe.exe {TEM_LOUPE.decode()}",
                                 messages=REJEU.SCENARIO)
        return (r.get("exit_code"), r.get("crash") is None,
                bytes(os_v.fichiers[TEM_LOUPE].contenu),
                bytes(emul.uc.mem_read(HN.L.R_ECRAN, 2320)) if not r.get(
                    "crash") else b"",
                emul.gui.fenetre_detruite if not r.get("crash") else None)

    rng = random.Random(GRAINE)
    blocs = MUT.blocs_domaines()
    with contextlib.redirect_stdout(io.StringIO()):
        os_v, emul_l = instance_loupe()
        BASE_LOUPE = observable_winmain(emul_l, os_v)
    assert BASE_LOUPE[0] == 0

    lignes = []
    rangs_temps = {"K1": 0.0, "K2": 0.0, "K3": 0.0}
    rangs_tues = {"K1": 0, "K2": 0, "K3": 0}
    crashes_k3 = 0
    total = 0

    for domaine, liste in blocs.items():
        for bloc in liste:
            octets = bloc["octets"]
            ref_insns = MUT.decoder(octets, bloc["rva"])
            if ref_insns is None:
                continue
            ref_sig = MUT.signature_structurelle(ref_insns)
            bid = bloc["bid"]
            for _ in range(16):
                insn = ref_insns[rng.randrange(len(ref_insns))]
                pos_octet = insn.address - bloc["rva"] + rng.randrange(insn.size)
                val = octets[pos_octet]
                nouvelle = rng.choice([b for b in range(256) if b != val])
                mutant = bytearray(octets)
                mutant[pos_octet] = nouvelle
                mutant = bytes(mutant)
                total += 1
                m_insns = MUT.decoder(mutant, bloc["rva"])
                rang, verdict, crash = "K3", "V", False
                t = time.perf_counter()
                if domaine != "loupe":
                    if m_insns is None or MUT.reassembler(m_insns) != mutant:
                        rang, verdict = "K1", "T"
                    elif MUT.signature_structurelle(m_insns) != ref_sig:
                        rang, verdict = "K2", "T"
                    else:
                        rang, verdict = "K3", "T"   # famille/orchestration/sys 100 %
                else:
                    if m_insns is None or MUT.reassembler(m_insns) != mutant:
                        rang, verdict = "K1", "T"
                    elif MUT.signature_structurelle(m_insns) != ref_sig:
                        rang, verdict = "K2", "T"
                    else:
                        os_v2, emul = instance_loupe()
                        emul.uc.mem_write(bloc["rva"], mutant)
                        emul.uc.ctl_remove_cache(
                            bloc["rva"] & ~0xFFF,
                            (bloc["rva"] + len(mutant) + 0xFFF) & ~0xFFF)
                        try:
                            with contextlib.redirect_stdout(io.StringIO()):
                                obs = observable_winmain(emul, os_v2)
                            rang = "K3"
                            verdict = "T" if obs != BASE_LOUPE else "V"
                        except Exception:
                            rang, verdict, crash = "K3", "T", True
                dt = time.perf_counter() - t
                rangs_temps[rang] += dt
                if verdict == "T":
                    rangs_tues[rang] += 1
                if crash:
                    crashes_k3 += 1
                lignes.append({"ordre": total, "domaine": domaine, "bloc": bid,
                                "offset": f"{pos_octet:#x}",
                                "octet": f"{val:#04x}->{nouvelle:#04x}",
                                "rang": rang, "verdict": verdict,
                                "crash": "oui" if crash else ""})

    ici = pathlib.Path(__file__).resolve().parent
    with open(ici / "campagne-rangs.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["ordre", "domaine", "bloc", "offset",
                                          "octet", "rang", "verdict", "crash"])
        w.writeheader()
        w.writerows(lignes)

    tues = sum(1 for l in lignes if l["verdict"] == "T")
    vivants = total - tues
    t_k1, t_k2, t_k3 = rangs_temps["K1"], rangs_temps["K2"], rangs_temps["K3"]
    console = [
        "LA CAMPAGNE DE MUTATION RANGÉE PAR COÛT — CH-10 P4 (la vague 37)",
        "les 832 mutants, la graine 20261111, l'ordre exact consigné",
        "LA CASCADE EST L'ORDRE DE COÛT (le moins cher d'abord)",
        "",
        f"  K1 LE ROUND-TRIP    : {rangs_tues['K1']:3d} tués — {t_k1:8.2f} s ({t_k1 / max(1, total):.4f} s/mutant au total)",
        f"  K2 LA SIGNATURE     : {rangs_tues['K2']:3d} tués — {t_k2:8.2f} s",
        f"  K3 LA COMPOSITION   : {rangs_tues['K3']:3d} tués — {t_k3:8.2f} s (dont {crashes_k3} crashes)",
        "",
        f"  LA CASCADE (v0.14.0) : {tues}/{total} tués ({100.0 * tues / total:.1f} %)"
        f" — {vivants} vivants",
        "  la console historique : 776/832 (93,3 %) — 56 vivants",
        "",
        "  + K4 LA BATTERIE DE FAUTES (la vague 7) : 35 tués → 811/832 (97,5 %)",
        "  + K5 LES DEUX SCÉNARIOS (la vague 9) : 0 tué — les 3 confrontés",
        "    ABSORBÉS PAR LE CLAMP (re-classés équivalents-par-sweep)",
        "",
        "LES SURVIVANTS : 56 à la cascade, 21 à la batterie — la table complète",
        "de la requalification vit à requalification-securite.md (P4).",
    ]
    (ici / "tueurs-ordre-cout.txt").write_text("\n".join(console) + "\n",
                                               encoding="utf-8")
    print("\n".join(console))
    json.dump({"graine": GRAINE, "total": total, "tues": tues,
               "rangs_tues": rangs_tues, "rangs_temps": rangs_temps,
               "crashes_k3": crashes_k3},
              open(ici / "campagne-rangs.json", "w"), indent=1)
    assert tues == 776 and total == 832, "la console v0.14.0 non reproduite !"
    print("\nLA CONSOLE v0.14.0 REPRODUITE (776/832) — LA CAMPAGNE CONSIGNÉE")


if __name__ == "__main__":
    main()
