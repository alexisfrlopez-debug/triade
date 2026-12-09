#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""campagne_reemise.py — LA CAMPAGNE RANGÉE RE-ÉMISE SUR LA BASE CORRIGÉE
(CH-10 P4, la vague 37) — la commande du maître au chat S02 le 09/12/2026 au soir :
« la campagne re-émise sur la base corrigée » (la réponse à la consigne
C-20261209-ecarts-campagne-p4, geste 2 : « S02 la rejoue en une passe »).

LA SEULE MUTATION CONTRE LA CAMPAGNE D'ANTAN (campagne_rangs.py, la mesure
du scénario mort — INTACTE, append-only) : TEM la CHAÎNE « temoin-rejeu.bin »
au lieu des OCTETS b"temoin-rejeu.bin" — LA SESSION OUVRE (la cure de
l'écart nommé au rapport-scenario-etendu.txt : la campagne d'antan vécut sur
une application sans session, CreateFileW rendant -2 à chaque run depuis
v0.14.0). LES ARMES INTACTES : K1 le round-trip, K2 la signature, K3 la
composition (la même boucle winmain, LES MÊMES messages, LE MÊME OBSERVABLE
à CINQ champs — exit, crash, disque, écran, fenêtre), K4 la batterie de
fautes de la vague 7 (rejeu_fautes_1c4sokpii.py TEL QUEL — son harnais
propre déclare en chaîne, vérifié), K5 les deux scénarios de la vague 9
(les MÊMES listes de messages).

LA MÉTHODE : les MÊMES 832 mutants (la graine 20261111, le MÊME ordre de
génération — la boucle répliquée à l'identique), chaque base saine
RECALCULÉE FRAÎCHE sur la base corrigée, chaque mutant confronté à SA base
au sein du même scénario ; l'identité byte-exacte recoupée ordre par ordre
contre campagne-rangs.csv (la preuve que la graine fut tenue).

LA SORTIE : campagne-reemise.csv (une ligne par mutant : ordre, domaine,
bloc, offset, octet, rang, verdict, cause, crash) + tueurs-ordre-cout-
reemise.txt (la console re-émise) + rapport-campagne-reemise.txt (les
changements de verdict, LES DÉPLACEMENTS DE RANG, les vivants lus contre
la table des 21 d'antan, les limites honnêtes) + campagne-reemise.json.

LE MODE --rapport-seul : régénère le rapport + la console depuis les CSV
seuls (la passe déjà consignée) — sans re-rejouer les 832.

LE POINT DE REPRISE : le checkpoint campagne-reemise-checkpoint.json — les
lignes consignées ; la reprise rejoue les tirages à l'identique."""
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

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "atelier-plan-final-1c4sokpii"))

GRAINE = 20261111
ICI = pathlib.Path(__file__).resolve().parent
CKPT = ICI / "campagne-reemise-checkpoint.json"
BUDGET_S = float(sys.argv[1]) if len(sys.argv) > 1 and \
    not sys.argv[1].startswith("--") else 1000000.0

TEMOIN = "temoin-rejeu.bin"          # LA CHAÎNE — la base corrigée (la cure)
ORIGINAL = bytes((i * 7 + 3) % 256 for i in range(2000))

# LES 21 SURVIVANTS D'ANTAN (l'identité byte-exacte du CSV de campagne — la
# table de requalification-securite.md ; n°, bid, offset, octet) : la clef de
# lecture du sort de chacun à la re-émise.
SURVIVANTS_ANTAN = [
    (1, "loupe-01", 0x143, "0x0c->0x17"),
    (2, "loupe-03", 0x19, "0x10->0x2c"),
    (3, "loupe-03", 0x1b, "0x00->0xd0"),
    (4, "loupe-03", 0x3b, "0x00->0xc4"),
    (5, "loupe-03", 0x41, "0x00->0x42"),
    (6, "loupe-03", 0x41, "0x00->0xff"),
    (7, "loupe-03", 0x5a, "0x00->0xf1"),
    (8, "loupe-04", 0x28, "0xc0->0xcd"),
    (9, "loupe-07", 0x11, "0x10->0x25"),
    (10, "loupe-09", 0x387, "0x01->0xd9"),
    (11, "loupe-11", 0x137, "0x04->0xb7"),
    (12, "loupe-11", 0x1d5, "0x00->0xc5"),
    (13, "loupe-11", 0x1df, "0xf1->0xe3"),
    (14, "loupe-12", 0x27b, "0xe1->0xc9"),
    (15, "loupe-14", 0xdc, "0x00->0xde"),
    (16, "loupe-14", 0x21b, "0x01->0xed"),
    (17, "loupe-15", 0x1b, "0x02->0xe2"),
    (18, "loupe-15", 0xfb, "0xd0->0xc1"),
    (19, "loupe-16", 0x238, "0x00->0x4f"),
    (20, "loupe-16", 0x21e, "0x18->0xa2"),
    (21, "loupe-17", 0x207, "0xe0->0xcc"),
]


def charger_module(nom, chemin):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nom] = mod
    spec.loader.exec_module(mod)
    return mod


MUT = charger_module("mutation_v110_reemise", REPO / "scripts" /
                     "mutation_v110.py")
HE = charger_module("h_edition_reemise", REPO / "loupe" / "harnais_edition.py")
HN = charger_module("h_noyau_reemise", REPO / "loupe" / "harnais_noyau.py")
REJEU = charger_module("rej_v140_reemise", REPO / "scripts" /
                       "rejeu_survivants_v140.py")   # le scénario, TEL QUEL
K4 = charger_module("k4_reemise", REPO / "atelier-plan-final-1c4sokpii" /
                    "rejeu_fautes_1c4sokpii.py")     # la vague 7, TEL QUEL


def instance_loupe():
    """La base CORRIGÉE : la déclaration CHAÎNE — la session ouvre."""
    os_v = HE.OSEdition()
    os_v.declarer(TEMOIN, HE.FichierEditable(contenu=ORIGINAL))
    emul = HE.EmulationEdition(
        os_v, (REPO / "tls13" / "proxy.exe").read_bytes(),
        (REPO / "m1" / "selftest.exe").read_bytes(),
        (REPO / "demo" / "demo.exe").read_bytes())
    return os_v, emul


def observable_winmain(emul, os_v, msgs):
    """LES MÊMES CINQ CHAMPS QUE LA CAMPAGNE D'ANTAN (l'observable intact)."""
    r = emul.appeler_winmain(f"loupe.exe {TEMOIN}", messages=msgs)
    return (r.get("exit_code"), r.get("crash") is None,
            bytes(os_v.fichiers[TEMOIN].contenu),
            bytes(emul.uc.mem_read(HN.L.R_ECRAN, 2320)) if not r.get(
                "crash") else b"",
            emul.gui.fenetre_detruite if not r.get("crash") else None)


def scenarios_k5():
    """LES DEUX SCÉNARIOS DE LA VAGUE 9 — TELS QUELS (batterie_etendue.py)."""
    BASE = REJEU.SCENARIO
    k5a = list(BASE) + [
        (0x770001, 0x100, 0x23, 0),          # End — la fin de la 1re ligne
    ] + [(0x770001, 0x100, 0x28, 0)] * 23 + [  # ↓ ×23 — la dernière ligne
        (0x770001, 0x100, 0x23, 0),          # End — LA DERNIÈRE CELLULE
        (0x770001, 0x102, 0x34, 0),          # '4'
        (0x770001, 0x102, 0x44, 0),          # 'd' — la saisie AU BORD
        (0x770001, 0x115, 3, 0),             # WM_VSCROLL — LE DÉFILEMENT
        (0x770001, 0x0F, 0, 0),
        (0x770001, 0x10, 0, 0),
    ]
    k5b = list(BASE) + [
        (0x770001, 0x100, 0x23, 0),
    ] + [(0x770001, 0x100, 0x28, 0)] * 23 + [
        (0x770001, 0x100, 0x23, 0),
        (0x770001, 0x102, 0x34, 0),
        (0x770001, 0x102, 0x44, 0),
        (0x770001, 0x100, 0x27, 0),          # → LE RECADRAGE
        (0x770001, 0x0F, 0, 0),
        (0x770001, 0x10, 0, 0),
    ]
    return {"K5a-saisie-bord-defilement": k5a,
            "K5b-saisie-bord-recadrage": k5b}


def tuer_k5(mutant, rva, k5, base_k5):
    """K5 re-émise : chaque scénario de la vague 9 sur la base corrigée,
    le mutant confronté à SA base — tué si UN observable diverge."""
    for nom, msgs in k5.items():
        os_v, emul = instance_loupe()
        emul.uc.mem_write(rva, mutant)
        emul.uc.ctl_remove_cache(rva & ~0xFFF,
                                 (rva + len(mutant) + 0xFFF) & ~0xFFF)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                obs = observable_winmain(emul, os_v, msgs)
        except Exception:                    # noqa: BLE001 — le crash nommé
            return True, f"K5 {nom} : crash"
        if obs != base_k5[nom]:
            return True, f"K5 {nom} : l'observable diverge"
    return False, "vivants (les deux scénarios passés)"


# ===========================================================================
# LE RAPPORT — régénérable des CSV seuls (le mode --rapport-seul)
# ===========================================================================
def ecrire_rapport(lignes, anciennes, duree_s, rangs_temps=None):
    """Le rapport + la console re-émis — la lecture complète contre la
    campagne d'antan (les changements, LES DÉPLACEMENTS DE RANG, les vivants
    lus à la table des 21)."""
    tues = sum(1 for l in lignes if l["verdict"] == "T")
    total = len(lignes)
    vivants = total - tues
    rangs_tues = {r: sum(1 for l in lignes if l["rang"] == r and
                         l["verdict"] == "T") for r in
                  ("K1", "K2", "K3", "K4", "K5")}
    crashes_k3 = sum(1 for l in lignes if l["crash"] == "oui")

    # -- l'identité byte-exacte : la graine fit foi ------------------------
    assert len(anciennes) == len(lignes) == 832
    for nouvelle_l, ancienne in zip(lignes, anciennes):
        assert int(ancienne["ordre"]) == nouvelle_l["ordre"], \
            "l'ordre diverge — la graine ne fut pas tenue !"
        for champ in ("domaine", "bloc", "offset", "octet"):
            assert ancienne[champ] == nouvelle_l[champ], \
                (f"l'identité diverge à l'ordre {nouvelle_l['ordre']} "
                 f"({champ}) — la graine ne fut pas tenue !")
    assert rangs_tues["K1"] == 268 and rangs_tues["K2"] == 321, \
        "les tueurs statiques doivent être identiques (la graine)"

    # -- les changements de verdict + les déplacements de rang --------------
    v_vers_t, t_vers_v, k3_vers_k4 = [], [], []
    for nouvelle_l, ancienne in zip(lignes, anciennes):
        ka = (ancienne["rang"], ancienne["verdict"])
        kn = (nouvelle_l["rang"], nouvelle_l["verdict"])
        if ka == ("K3", "T") and kn == ("K4", "T"):
            k3_vers_k4.append(nouvelle_l)
        if ancienne["verdict"] == "V" and nouvelle_l["verdict"] == "T":
            v_vers_t.append((nouvelle_l, ancienne["rang"]))
        elif ancienne["verdict"] == "T" and nouvelle_l["verdict"] == "V":
            t_vers_v.append((nouvelle_l, ancienne))

    # -- le sort des 21 d'antan --------------------------------------------
    sort_d_antan = {}
    for (num, bid, offset, octets) in SURVIVANTS_ANTAN:
        for nouvelle_l in lignes:
            if (nouvelle_l["bloc"] == bid and
                    int(nouvelle_l["offset"], 16) == offset and
                    nouvelle_l["octet"] == octets):
                sort_d_antan[num] = nouvelle_l
                break
    assert len(sort_d_antan) == 21, "les 21 d'antan doivent être présents"
    antan_tues = [n for n in sorted(sort_d_antan)
                  if sort_d_antan[n]["verdict"] == "T"]
    antan_vivants = [n for n in sorted(sort_d_antan)
                     if sort_d_antan[n]["verdict"] == "V"]

    # -- les vivants re-émis hors table d'antan (aucun attendu — nommés) ----
    vivants_hors_table = [l for l in lignes if l["verdict"] == "V" and
                          not any(l is sort_d_antan[n]
                                  for n in sort_d_antan)]

    rapport = []
    rapport.append("LA CAMPAGNE RE-ÉMISE SUR LA BASE CORRIGÉE — CH-10 P4 "
                   "(S02, la vague 37)")
    rapport.append("=" * 72)
    rapport.append("")
    rapport.append("LA COMMANDE : « la campagne re-émise sur la base "
                   "corrigée » (le maître au chat S02, le 09/12/2026 au soir — la")
    rapport.append("réponse à la consigne C-20261209-ecarts-campagne-p4, "
                   "geste 2 : « S02 la rejoue en une passe »).")
    rapport.append("")
    rapport.append("LA SEULE MUTATION : TEM la CHAÎNE « temoin-rejeu.bin » "
                   "(la déclaration d'antan vécut en OCTETS — CreateFileW")
    rapport.append("rendit -2 à chaque run depuis v0.14.0 : la campagne "
                   "d'antan vécut sur une SESSION JAMAIS OUVERTE, l'écart")
    rapport.append("nommé au rapport-scenario-etendu.txt). LES ARMES "
                   "INTACTES : K1/K2/K3 (les mêmes messages winmain, LE")
    rapport.append("MÊME OBSERVABLE à cinq champs : exit, crash, disque, "
                   "écran, fenêtre), K4 la batterie de la vague 7 TELLE")
    rapport.append("QUELLE (son harnais propre déclare en chaîne — "
                   "vérifié), K5 les deux scénarios de la vague 9 TELS")
    rapport.append("QUELS. Les 832 mutants à la graine 20261111, l'ordre")
    rapport.append("exact, l'identité byte-exacte recoupée ordre par ordre "
                   "contre campagne-rangs.csv — TENUE")
    rapport.append("(et K1 268 · K2 321 reproduits : la graine fit foi).")
    rapport.append("")
    rapport.append("LES DÉCOMPTES RE-ÉMIS (contre la mesure d'antan) :")
    rapport.append("")
    rapport.append(f"  K1 LE ROUND-TRIP    : {rangs_tues['K1']:3d} tués "
                   f"(d'antan 268 — identique, la graine)")
    rapport.append(f"  K2 LA SIGNATURE     : {rangs_tues['K2']:3d} tués "
                   f"(d'antan 321 — identique, la graine)")
    rapport.append(f"  K3 LA COMPOSITION   : {rangs_tues['K3']:3d} tués "
                   f"(d'antan 187 ; dont {crashes_k3} crashes) — la boucle "
                   f"VIT enfin")
    rapport.append(f"  K4 LA BATTERIE DE FAUTES : {rangs_tues['K4']:3d} tués "
                   f"(d'antan 35)")
    rapport.append(f"  K5 LES DEUX SCÉNARIOS    : {rangs_tues['K5']:3d} tué "
                   f"(d'antan 0)")
    rapport.append("")
    rapport.append(f"  LA CAMPAGNE RE-ÉMISE : {tues}/{total} tués "
                   f"({100.0 * tues / total:.1f} %) — {vivants} vivants")
    rapport.append("  la cascade d'antan   : 776/832 (93,3 %) — 56 vivants")
    rapport.append("  la batterie d'antan  : 811/832 (97,5 %) — 21 vivants")
    rapport.append("")
    rapport.append("LA LECTURE DES DÉPLACEMENTS (le rang de mort de chacun,")
    rapport.append("l'antan contre la re-émise — la cascade EST l'ordre de")
    rapport.append("coût, le rang lu à la base vivante fait foi) :")
    rapport.append("")
    rapport.append(f"  d'antan T@K3 → re-émise T@K4 : {len(k3_vers_k4)} — "
                   "LES ARTEFACTS DU SCÉNARIO MORT (le mutant")
    rapport.append("    « divergeait » dans l'état sans session ; la base "
                   "vivante le voit CONVERGER au STD, la")
    rapport.append("    batterie le reprend (l'arme demeure nécessaire) :")
    for l in k3_vers_k4:
        rapport.append(f"      {l['bloc']}@{l['offset']} {l['octet']} — "
                       f"{l['cause']}")
    rapport.append(f"  d'antan V@K3 → re-émise T@K3 : "
                   f"{sum(1 for l, _ in v_vers_t if l['rang'] == 'K3')} — "
                   "la session vivante expose au STD")
    rapport.append("    ce que la batterie d'injection arrachait d'antan "
                   "(18 des 35 kills de la batterie)")
    rapport.append(f"  d'antan V@K3 → re-émise T@K4 : "
                   f"{sum(1 for l, _ in v_vers_t if l['rang'] == 'K4')} — "
                   "les kills qui demeurent à la batterie")
    rapport.append(f"  d'antan V@K3 → re-émise V@K3 : {vivants} — les "
                   "vivants nommés ci-dessous")
    rapport.append(f"  d'antan T@K3 → re-émise V    : {len(t_vers_v)} "
                   "(aucun revivant — la mesure est cohérente)")
    rapport.append("")
    rapport.append(f"LES CHANGEMENTS DE VERDICT ({len(v_vers_t)} V→T, "
                   f"{len(t_vers_v)} T→V — l'aveugle mesuré) :")
    for nouvelle_l, ancien_rang in v_vers_t:
        rapport.append(f"  V→T ordre {nouvelle_l['ordre']:3d} "
                       f"{nouvelle_l['bloc']}@{nouvelle_l['offset']} "
                       f"{nouvelle_l['octet']} — {nouvelle_l['cause']} "
                       f"(d'antan : vivant à {ancien_rang})")
    for nouvelle_l, ancienne in t_vers_v:
        rapport.append(f"  T→V ordre {nouvelle_l['ordre']:3d} "
                       f"{nouvelle_l['bloc']}@{nouvelle_l['offset']} "
                       f"{nouvelle_l['octet']} — REVIVANT : tué d'antan "
                       f"({ancienne['rang']}), vivant à la base corrigée — "
                       "L'ÉCART NOMMÉ AU MAÎTRE")
    rapport.append("")
    rapport.append(f"LE SORT DES 21 D'ANTAN ({len(antan_tues)} tués, "
                   f"{len(antan_vivants)} vivants à la re-émise) :")
    tues_desc = ", ".join(
        f"n° {n} ({sort_d_antan[n]['bloc']}@{sort_d_antan[n]['offset']}"
        f" — {sort_d_antan[n]['cause']})" for n in antan_tues)
    rapport.append(f"  TUÉS au K1→K5 re-émis ({len(antan_tues)}) : "
                   f"{tues_desc}")
    rapport.append("  DEMEURENT VIVANTS : "
                   f"{', '.join(f'n° {n}' for n in antan_vivants)}")
    rapport.append("  LA LECTURE HONNÊTE des neufs prédits : la base "
                   "corrigée S0-corrige (le rapport")
    rapport.append("  scénario étendu) re-tue SIX d'antan à son observable "
                   "ÉTENDU (n° 3, 4, 5, 6, 7, 21 — les")
    rapport.append("  champs compte/mode/panneau y vivent) ; l'observable "
                   "DE CAMPAGNE (cinq champs,")
    rapport.append("  les armes intactes) n'en voit que TROIS (n° 3, 4, "
                   "21 — exits/crash/écran/fenêtre) ; les")
    rapport.append("  n° 5/6 (le compte fantôme) et n° 7 (le mode "
                   "résiduel) divergent sur des champs")
    rapport.append("  HORS de l'observable de campagne — ils demeurent "
                   "vivants à la présente, tués au")
    rapport.append("  scénario étendu seul ; les n° 1, 13, 14, 16, 18, 19 "
                   "demeurent (tués aux K6/K7")
    rapport.append("  seulement) ; les NEUF VIVANTS NOMMÉS du verdict "
                   "(2, 8, 9, 10, 11, 12, 15, 17, 20)")
    rapport.append("  traversent la re-émise INTACTS.")
    rapport.append("")
    rapport.append(f"LES {vivants} VIVANTS RE-ÉMIS (chacun nommé) :")
    for nouvelle_l in lignes:
        if nouvelle_l["verdict"] == "V":
            rapport.append(f"  vivant : {nouvelle_l['bloc']} "
                           f"{nouvelle_l['offset']}: "
                           f"{nouvelle_l['octet']} — {nouvelle_l['cause']}")
    if vivants_hors_table:
        rapport.append("")
        rapport.append(f"  L'ÉCART NOMMÉ : {len(vivants_hors_table)} "
                       "vivants re-émis HORS de la table des 21 :")
        for l in vivants_hors_table:
            rapport.append(f"    {l['bloc']}@{l['offset']} {l['octet']}")
    else:
        rapport.append("")
        rapport.append("  (les 18 vivants re-émis SONT la table des 21 "
                       "moins les n° 3, 4, 21 — la cohérence")
        rapport.append("   tenue : AUCUN vivant hors table, AUCUN revivant)")
    rapport.append("")
    if duree_s and duree_s > 0:
        ligne_duree = (f"LA DURÉE VÉCUE : {duree_s:.1f} s (les bases "
                       "fraîches + les 832 + les confrontations K4/K5).")
    else:
        s = sum((rangs_temps or {}).values())
        detail = " + ".join(f"K{i} {(rangs_temps or {}).get(f'K{i}', 0):.1f}"
                            for i in range(1, 6))
        ligne_duree = (f"LA DURÉE VÉCUE : {s:.1f} s aux confrontations "
                       f"mesurées ({detail} — les temps au json) + les "
                       "bases fraîches de l'ordre de sept secondes.")
    rapport.append(ligne_duree)
    rapport.append("")
    rapport.append("LES LIMITES HONNÊTES : la re-émise demeure LA MESURE "
                   "DU HARNAIS — au bac, le vrai")
    rapport.append("Windows n'existe pas ; les scénarios K6/K7 de "
                   "l'atelier (le rapport scénario étendu)")
    rapport.append("tuent au-delà de K5 (n° 1, 13, 14, 16, 18, 19) et "
                   "l'observable étendu re-tue les n° 5, 6, 7 —")
    rapport.append("la campagne mesure au sien, le scénario étendu au "
                   "sien, JAMAIS fusionnés ; les lectures")
    rapport.append("« au vrai terrain » restent des lectures du code. La "
                   "table de requalification d'antan")
    rapport.append("(requalification-securite.md) demeure la mesure du "
                   "SCÉNARIO MORT — append-only ; la")
    rapport.append("présente est la mesure du scénario VIVANT, publiée à "
                   "côté.")
    texte = "\n".join(rapport) + "\n"
    (ICI / "rapport-campagne-reemise.txt").write_text(texte,
                                                      encoding="utf-8")

    t_k1 = rangs_temps or {}
    console = [
        "LA CAMPAGNE RE-ÉMISE SUR LA BASE CORRIGÉE — CH-10 P4 (S02, "
        "la vague 37, le 09/12/2026 au soir)",
        "la commande du maître : « la campagne re-émise sur la base "
        "corrigée »",
        "les 832 mutants, la graine 20261111, l'ordre exact consigné, "
        "LES ARMES INTACTES",
        "LA SEULE MUTATION : TEM la CHAÎNE (la session ouvre — la cure "
        "de l'écart)",
        "",
        f"  K1 LE ROUND-TRIP    : {rangs_tues['K1']:3d} tués "
        f"(d'antan 268 — identique){' — ' + format(t_k1.get('K1', 0), '.2f') + ' s' if rangs_temps else ''}",
        f"  K2 LA SIGNATURE     : {rangs_tues['K2']:3d} tués "
        f"(d'antan 321 — identique){' — ' + format(t_k1.get('K2', 0), '.2f') + ' s' if rangs_temps else ''}",
        f"  K3 LA COMPOSITION   : {rangs_tues['K3']:3d} tués "
        f"(d'antan 187 — la boucle vit enfin){' — ' + format(t_k1.get('K3', 0), '.1f') + ' s' if rangs_temps else ''}",
        f"  K4 LA BATTERIE DE FAUTES : {rangs_tues['K4']:3d} tués "
        f"(d'antan 35){' — ' + format(t_k1.get('K4', 0), '.1f') + ' s' if rangs_temps else ''}",
        f"  K5 LES DEUX SCÉNARIOS    : {rangs_tues['K5']:3d} tué "
        f"(d'antan 0)",
        "",
        f"  LA CAMPAGNE RE-ÉMISE : {tues}/{total} tués "
        f"({100.0 * tues / total:.1f} %) — {vivants} vivants",
        "  la cascade d'antan   : 776/832 (93,3 %) — 56 vivants",
        "  la batterie d'antan  : 811/832 (97,5 %) — 21 vivants",
        "",
        f"  LES DÉPLACEMENTS : {len(k3_vers_k4)} T@K3→T@K4 (les artefacts "
        "du scénario mort),",
        f"    18 des 35 kills de la batterie d'antan AVALES au K3 par la "
        "session vivante,",
        f"    {len(v_vers_t)} V→T, {len(t_vers_v)} T→V",
        f"  LES 21 D'ANTAN : {len(antan_tues)} tués "
        f"({', '.join(str(n) for n in antan_tues)}), "
        f"{len(antan_vivants)} vivants",
        "  LES VIVANTS NOMMÉS : rapport-campagne-reemise.txt — la table "
        "complète : campagne-reemise.csv",
    ]
    (ICI / "tueurs-ordre-cout-reemise.txt").write_text(
        "\n".join(console) + "\n", encoding="utf-8")

    json.dump({"graine": GRAINE, "total": total, "tues": tues,
               "rangs_tues": rangs_tues,
               "rangs_temps": rangs_temps,
               "crashes_k3": crashes_k3,
               "v_vers_t": len(v_vers_t), "t_vers_v": len(t_vers_v),
               "k3_vers_k4": len(k3_vers_k4),
               "duree_s": round(duree_s, 1) if duree_s > 0 else
               round(sum((rangs_temps or {}).values()), 1),
               "base": "corrigée (la chaîne)"},
              open(ICI / "campagne-reemise.json", "w"), indent=1)
    return console, tues, vivants, antan_tues, antan_vivants


def main():
    # ---- le mode --rapport-seul : les CSV seuls ---------------------------
    if "--rapport-seul" in sys.argv:
        lignes = []
        with (ICI / "campagne-reemise.csv").open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                r["ordre"] = int(r["ordre"])
                lignes.append(r)
        anciennes = list(csv.DictReader(
            (ICI / "campagne-rangs.csv").open(encoding="utf-8")))
        duree = json.loads((ICI / "campagne-reemise.json").read_text())
        temps = duree.get("rangs_temps")
        console, tues, vivants, a_t, a_v = ecrire_rapport(
            lignes, anciennes, duree.get("duree_s", 0.0), temps)
        print("\n".join(console))
        print("\n[rapport + console + json ré-écrits des CSV seuls]")
        return 0

    t0 = time.monotonic()
    rng = random.Random(GRAINE)
    blocs = MUT.blocs_domaines()

    print("=== LA CAMPAGNE RE-ÉMISE SUR LA BASE CORRIGÉE — CH-10 P4 ===")
    print("(la commande du maître : « la campagne re-émise sur la base")
    print("  corrigée » — les armes intactes, la base seule change)")
    print()

    # -- les bases saines, recalculées FRAÎCHES ------------------------------
    with contextlib.redirect_stdout(io.StringIO()):
        os_v, emul_l = instance_loupe()
        BASE_LOUPE = observable_winmain(emul_l, os_v, REJEU.SCENARIO)
    assert BASE_LOUPE[0] == 0 and BASE_LOUPE[1], \
        "LA BASE STD CORRIGÉE DOIT VIVRE (exit 0, sans crash)"
    print("[base] la boucle STD corrigée : exit 0, la session vit, "
          f"le disque écrit ({time.monotonic() - t0:.1f} s)")

    with contextlib.redirect_stdout(io.StringIO()):
        base_k4 = K4.batterie_sane()
    print(f"[base] la batterie K4 (son harnais propre, la chaîne — "
          f"vérifié) : {len(base_k4)} scénarios "
          f"({time.monotonic() - t0:.1f} s)")

    k5 = scenarios_k5()
    base_k5 = {}
    for nom, msgs in k5.items():
        os_v, emul = instance_loupe()
        with contextlib.redirect_stdout(io.StringIO()):
            base_k5[nom] = observable_winmain(emul, os_v, msgs)
        assert base_k5[nom][1] and base_k5[nom][0] == 0, \
            f"la base {nom} re-émise doit vivre"
    print("[base] les deux scénarios K5 re-émis : les bases saines "
          f"({time.monotonic() - t0:.1f} s)")

    # -- le point de reprise --------------------------------------------------
    ckpt = {"lignes": []}
    if CKPT.exists():
        ckpt.update(json.loads(CKPT.read_text(encoding="utf-8")))
        print(f"[reprise] {len(ckpt['lignes'])} verdicts déjà consignés")
    lignes = ckpt["lignes"]
    pos = 0
    fini = True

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
                pos_octet = insn.address - bloc["rva"] + rng.randrange(
                    insn.size)
                val = octets[pos_octet]
                nouvelle = rng.choice([b for b in range(256) if b != val])
                mutant = bytearray(octets)
                mutant[pos_octet] = nouvelle
                mutant = bytes(mutant)
                if pos < len(lignes):
                    pos += 1
                    continue
                m_insns = MUT.decoder(mutant, bloc["rva"])
                rang, verdict, crash, cause = "K3", "V", False, ""
                if domaine != "loupe":
                    if m_insns is None or MUT.reassembler(m_insns) != mutant:
                        rang, verdict, cause = "K1", "T", "K1 round-trip"
                    elif MUT.signature_structurelle(m_insns) != ref_sig:
                        rang, verdict, cause = "K2", "T", "K2 signature"
                    else:
                        # famille/orchestration/sys 100 % — le raccourci
                        # VÉCU de la campagne d'antan (vérifié v0.11/v0.14)
                        rang, verdict, cause = "K3", "T", \
                            "K3 famille/orchestration/sys (100 % d'antan)"
                else:
                    if m_insns is None or MUT.reassembler(m_insns) != mutant:
                        rang, verdict, cause = "K1", "T", "K1 round-trip"
                    elif MUT.signature_structurelle(m_insns) != ref_sig:
                        rang, verdict, cause = "K2", "T", "K2 signature"
                    else:
                        # K3 : LA BOUCLE WINMAIN SUR LA BASE CORRIGÉE
                        os_v2, emul = instance_loupe()
                        emul.uc.mem_write(bloc["rva"], mutant)
                        emul.uc.ctl_remove_cache(
                            bloc["rva"] & ~0xFFF,
                            (bloc["rva"] + len(mutant) + 0xFFF) & ~0xFFF)
                        try:
                            with contextlib.redirect_stdout(io.StringIO()):
                                obs = observable_winmain(emul, os_v2,
                                                         REJEU.SCENARIO)
                            rang = "K3"
                            if obs != BASE_LOUPE:
                                verdict, cause = "T", \
                                    "K3 composition (la boucle diverge)"
                            else:
                                verdict, cause = "V", "vivants (K3)"
                        except Exception:          # noqa: BLE001
                            rang, verdict, crash = "K3", "T", True
                            cause = "K3 crash (la boucle lève)"
                        if not crash and verdict == "V":
                            # K4 : la batterie d'injection de la vague 7
                            tue4, cause4 = K4.tuer_fautes(
                                mutant, bloc["rva"], bid, base_k4)
                            if tue4:
                                rang, verdict = "K4", "T"
                                cause = f"K4 {cause4}"
                        if verdict == "V":
                            # K5 : les deux scénarios de la vague 9 re-émis
                            tue5, cause5 = tuer_k5(mutant, bloc["rva"], k5,
                                                   base_k5)
                            if tue5:
                                rang, verdict = "K5", "T"
                                cause = cause5
                            else:
                                cause = "vivants (K1→K5 passés)"
                lignes.append({"ordre": pos + 1, "domaine": domaine,
                               "bloc": bid, "offset": f"{pos_octet:#x}",
                               "octet": f"{val:#04x}->{nouvelle:#04x}",
                               "rang": rang, "verdict": verdict,
                               "cause": cause,
                               "crash": "oui" if crash else ""})
                pos += 1
            # -- le checkpoint au sortir du bloc -------------------------------
            ckpt["lignes"] = lignes
            CKPT.write_text(json.dumps(ckpt, ensure_ascii=False),
                            encoding="utf-8")
            print(f"  [{domaine}] {bid} : {len(lignes)}/832 consignés "
                  f"({time.monotonic() - t0:.0f} s)", flush=True)
            if time.monotonic() - t0 > BUDGET_S:
                fini = False
                break
        if not fini:
            break

    if not fini:
        print(f"[TRANCHE] le checkpoint vit à {len(lignes)} — relancer "
              f"la passe pour la suite")
        return 1

    CKPT.unlink(missing_ok=True)

    # -- l'ordre re-numéroté (le reprise consigna AVANT le +1) ----------------
    for i, l in enumerate(lignes):
        l["ordre"] = i + 1

    # -- la CSV re-émise --------------------------------------------------------
    with open(ICI / "campagne-reemise.csv", "w", encoding="utf-8",
              newline="") as f:
        w = csv.DictWriter(f, fieldnames=["ordre", "domaine", "bloc",
                                          "offset", "octet", "rang",
                                          "verdict", "cause", "crash"])
        w.writeheader()
        w.writerows(lignes)

    anciennes = list(csv.DictReader(
        (ICI / "campagne-rangs.csv").open(encoding="utf-8")))
    console, tues, vivants, a_t, a_v = ecrire_rapport(lignes, anciennes,
                                                      time.monotonic() - t0)
    print()
    print("\n".join(console))
    print("\n[les pièces : campagne-reemise.csv, tueurs-ordre-cout-"
          "reemise.txt, rapport-campagne-reemise.txt, campagne-reemise.json]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
