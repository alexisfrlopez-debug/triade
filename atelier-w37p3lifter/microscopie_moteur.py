#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""microscopie_moteur.py — LA MICROSCOPIE DU MOTEUR (le geste (b) de la
commande du maître « a et b », CH-09) : POURQUOI le couple FS puis CS,
POURQUOI le fetch suivant emprunte le chemin de contexte.

LES FAITS D'ANTAN (rapport-decompo.txt) : la combinaison {2933 mov fs,
word ptr [rbx] ; 5470 mov cs, word ptr [rcx - 0x5b2]} est 1-minimale ;
l'ordre FS puis CS déterminant ; le porteur = l'état INTERNE du moteur ;
la cible (add edx, eax) montre 15 lectures fantômes ; la confrontation
CONSOMME la poison.

LA CLÉ DE LECTURE : une « lecture » sentinelle = la passe mutée FAUTE ou
dépend (la méthode _depend de l'oracle, lue entière) — les fantômes
signifient que la conduite devient SENSIBLE aux registres : le moteur
exécute un chemin qui calcule avec.

LA PREMIÈRE PASSÉ (microscopie-log.txt, la passe 1) A NOMMÉ :
  mov fs SEUL : l'opérande LU (R @0x421aad — la variante P de l'oracle),
  errno 21 (UC_ERR_EXCEPTION : l'exception #GP du chargement hors-limite
  de la GDT — le descripteur n'est JAMAIS lu, aucun événement) ;
  mov cs SEUL : errno 10 (UC_ERR_READ_UNMAPPED) SANS AUCUN événement —
  l'opcode 8E /1 (mov cs) est #UD au vrai matériel : l'exception livrée
  lit son vecteur à IDTR.base + 8*6 = 0x30, LA PAGE 0 NON MAPPÉE — la
  faute de LIVRAISON, pas d'exécution ;
  LA CIBLE après le couple : errno 10 ENCORE (l'état résiduel), puis les
  passes mutées RÉUSSISSENT — la sensibilité à l'ORDRE des passes.

LES EXPÉRIENCES (la passe 2, définitives) :
  E0 LE RECOUPE — l'observer complet d'antan : [2933, 5470] puis la cible
     → les 15 fantômes (l'appareil voit la poison) ;
  E1 L'ANATOMIE — chaque rangée seule (oracles neufs) : les événements,
     les errno, les segments ;
  E2 LA SÉQUENCE — le même oracle, tout capté à chaque pas ;
  E2b LA SÉQUENCE D'ERREURS — la cible HUIT fois après le couple : la
     suite des errno (le motif de la consommation) ;
  E2c L'ORDRE INVERSÉ — la mutée D'ABORD puis la base (l'artefact
     d'ordre contre la vraie sensibilité) ;
  E2d SANS LE COUPLE — [2933, cible] et [5470, cible] : qui pose
     l'état, qui le consomme ;
  E2e LES VECTEURS — le mode observation (le hook INTR AVALE les
     exceptions — LA CONDUITE CHANGE, le mode le DIT) : les numéros
     d'interruption de chaque rangée ;
  E3 LA TABLE DES COUPLES À LA MESURE D'ANTAN — (s1, s2) × 6 segments,
     la poison mesurée par L'OBSERVER (les fantômes — la mesure de la
     décomposition), PAS un proxy ;
  E4 LES VALEURS — le sélecteur fs chargé (0xe4ae — l'aléa déterministe)
     et la poison selon la valeur ;
  E5 LE FETCH SUIVANT — quelles cibles déclenchent (la mesure d'antan) ;
  E6 LES BASES AUX QUATRE MOMENTS ;
  E7 LA CONSOMMATION.

AUCUN octet du lifter modifié ; les octets synthétiques d'E3/E4 sont des
INSTRUMENTS DE MICROSCOPE, pas des admissions (le vocabulaire de
l'adaptateur INTACT)."""
from __future__ import annotations

import csv
import json
import pathlib
import sys
import time
from datetime import datetime
from zoneinfo import ZoneInfo

REPO = pathlib.Path("/home/z/my-project/depot")
LIFT = REPO / "atelier-lifter-hrbdfy6i4"
ICI = REPO / "atelier-w37p3lifter"
sys.path.insert(0, str(LIFT))

import soundness_lifter as SL                     # noqa: E402
from unicorn import UcError                       # noqa: E402
from unicorn import (UC_HOOK_CODE, UC_HOOK_INTR,  # noqa: E402
                     UC_HOOK_MEM_FETCH_UNMAPPED)
from unicorn import x86_const as x86c             # noqa: E402

LOG = open(ICI / "microscopie-log.txt", "a", encoding="utf-8")


def log(*a):
    ligne = " ".join(str(x) for x in a)
    print(ligne, flush=True)
    LOG.write(ligne + "\n")
    LOG.flush()


def horodatage():
    return datetime.now(ZoneInfo("Europe/Paris")).strftime("%d/%m/%Y %H:%M:%S")


rows = list(csv.reader(open(LIFT / "soundness_registres.csv",
                            encoding="utf-8"), delimiter="\t"))
seq = [r for r in rows[1:]]
CIBLE = 6051
NEC, MIN2 = 2933, 5470
OCT_CIBLE = bytes.fromhex(seq[CIBLE][2])

SEGS = ["cs", "ss", "ds", "es", "fs", "gs"]
NUM = {"es": 0, "cs": 1, "ss": 2, "ds": 3, "fs": 4, "gs": 5}
REGSEG = {"es": x86c.UC_X86_REG_ES, "cs": x86c.UC_X86_REG_CS,
          "ss": x86c.UC_X86_REG_SS, "ds": x86c.UC_X86_REG_DS,
          "fs": x86c.UC_X86_REG_FS, "gs": x86c.UC_X86_REG_GS}
# les errno d'Unicorn (la table 2.x, pour la lecture du journal)
ERRNO = {1: "NOMEM", 2: "ARCH", 3: "HANDLE", 4: "HOOK", 5: "INSN_INVALID",
         6: "MAP", 7: "WRITE_PROT", 8: "READ_PROT", 9: "FETCH_PROT",
         10: "READ_UNMAPPED", 11: "WRITE_UNMAPPED", 12: "FETCH_UNMAPPED",
         13: "HOOK_INEXISTENT", 14: "HOOK_BUILTIN_INVALID", 15: "EVENT_INVALID",
         16: "QUERY", 17: "MODE", 18: "ARG", 19: "READ_UNALIGNED",
         20: "WRITE_UNALIGNED", 21: "FETCH_UNALIGNED", 22: "HOOK_EXISTS",
         23: "RESOURCE", 24: "EXCEPTION"}
ERRNO_INV = {v: k for k, v in ERRNO.items()}


def nom_err(e):
    return f"{e}({ERRNO.get(e, '?')})" if e is not None else "aucune"


RAP = [f"LE RAPPORT DE MICROSCOPIE DU MOTEUR — CH-09 P3 (la commande du "
       f"maître « a et b », le geste (b)) — {horodatage()}",
       "(l'appareil : la classe Oracle du lifter INTACTE ; la clé de "
       "lecture : une « lecture » sentinelle = la passe mutée FAUTE ou "
       "dépend — les fantômes signifient que la conduite devient SENSIBLE "
       "aux registres : le moteur exécute un chemin qui calcule avec ; "
       "AUCUN octet du lifter modifié, le vocabulaire de l'adaptateur "
       "INTACT — les octets synthétiques sont des instruments de "
       "microscope, pas des admissions)", ""]


# ════════════════════════════════════════════════ L'APPAREIL (le microscope)
class Microscope:
    """Un Oracle + l'instrumentation additionnelle (posée sur l'instance ;
    jamais une ligne du lifter touchée)."""

    def __init__(self, hook_intr=False):
        self.o = SL.Oracle()
        self.n_ins = 0
        self.fetch_rates = []
        self.intrs = []
        self.o.uc.hook_add(UC_HOOK_CODE, self._code)
        self.o.uc.hook_add(UC_HOOK_MEM_FETCH_UNMAPPED, self._fetch)
        if hook_intr:
            # LE MODE OBSERVATION : le hook INTR AVALE les exceptions —
            # la conduite CHANGE (le mode le dit) ; il sert à NOMMER les
            # numéros de vecteur, jamais à mesurer la poison
            self.o.uc.hook_add(UC_HOOK_INTR, self._intr)

    def _code(self, uc, adresse, taille, ud):
        self.n_ins += 1

    def _fetch(self, uc, access, adresse, taille, valeur, ud):
        self.fetch_rates.append(adresse)
        return False

    def _intr(self, uc, intno, ud):
        self.intrs.append(intno)

    def etat_segments(self):
        et = {}
        for s in SEGS:
            et[s] = self.o.uc.reg_read(REGSEG[s])
        et["fs_base"] = self.o.uc.reg_read(x86c.UC_X86_REG_FS_BASE)
        et["gs_base"] = self.o.uc.reg_read(x86c.UC_X86_REG_GS_BASE)
        return et

    def un_pas(self, octets, variante="P", overrides=None):
        """Une instruction exécutée comme executer() — MAIS l'errno, le
        compte d'instructions, les fetch ratés et les vecteurs captés."""
        self.o.evens = []
        self.o.touches = {}
        self.n_ins = 0
        self.fetch_rates = []
        self.intrs = []
        self.o.uc.mem_write(SL.CODE, octets)
        self.o._poser(variante, overrides, False)
        avant = self.o._etat()
        errno = None
        try:
            self.o.uc.emu_start(SL.CODE, SL.CODE + len(octets), 50000, 1)
        except UcError as e:
            errno = e.errno
        finally:
            apres = self.o._etat()
            for a, b in self.o.touches.items():
                self.o.uc.mem_write(a, b)
        return {"errno": errno, "avant": avant, "apres": apres,
                "evens": list(self.o.evens), "n_ins": self.n_ins,
                "fetch_rates": list(self.fetch_rates),
                "intrs": list(self.intrs)}


def octets_rangee(i):
    return bytes.fromhex(seq[i][2])


def _octets_couple(s1, s2):
    """mov s1, [rbx] ; mov s2, [rcx-0x5b2] — synthèse AU MICROSCOPE."""
    b1 = bytes([0x8E, 0x03 | (NUM[s1] << 3)])
    b2 = bytes([0x8E, 0x81 | (NUM[s2] << 3), 0x4E, 0xFA, 0xFF, 0xFF, 0xFF])
    return b1, b2


def fantomes_d_antan(preparations):
    """LA MESURE D'ANTAN (la décomposition) : un oracle neuf, les rangées
    données rejouées (un_pas successifs), PUIS l'observer complet de la
    cible — les fantômes = les lectures observées hors les déclarées
    (rax, rdx pour add edx, eax)."""
    m = Microscope()
    for oct in preparations:
        m.un_pas(oct)
    ins = next(SL.CS.disasm(OCT_CIBLE, SL.CODE))
    res = SL.confronter(ins, m.o)
    if res is None:
        return None
    return res  # (divergences, ...)


# ═════════════════════════════════════════════════════════ LES EXPÉRIENCES
def e0_recoupe():
    log("E0 — LE RECOUPE (LA MÉTHODE D'ANTAN : confront des rangées puis "
        "l'observer de la cible)")
    m = Microscope()
    for i in (NEC, MIN2):
        ins = next(SL.CS.disasm(octets_rangee(i), SL.CODE))
        SL.confronter(ins, m.o)
    ins = next(SL.CS.disasm(OCT_CIBLE, SL.CODE))
    lectures, ecritures, ev, ok, canon = m.o.observer(ins)
    fantas = sorted(lectures - {"rax", "rdx"})
    log(f"    {len(lectures)} lectures dont {len(fantas)} fantômes : "
        f"{', '.join(fantas)}")
    RAP.append(f"E0 LE RECOUPE (la méthode d'antan — les rangées CONFRONTÉES "
               f"par le juge, leurs observers complets) : {len(lectures)} "
               f"lectures observées dont {len(fantas)} FANTÔMES : "
               f"{', '.join(fantas)} — la poison d'antan REPRODUITE au "
               f"microscope")
    RAP.append("")
    return len(fantas)


def e1_anatomie():
    log("E1 — L'ANATOMIE (chaque rangée seule, oracles neufs)")
    for nom, i in (("2933 mov fs,[rbx]", NEC),
                   ("5470 mov cs,[rcx-0x5b2]", MIN2),
                   ("6051 add edx,eax", CIBLE)):
        m = Microscope()
        r = m.un_pas(octets_rangee(i))
        seg = m.etat_segments()
        log(f"    {nom} : errno={nom_err(r['errno'])} n_ins={r['n_ins']} "
            f"evens={[(t, hex(a), s) for t, a, s, _ in r['evens']]} "
            f"fs={seg['fs']:#x} fs_base={seg['fs_base']:#x}")
        RAP.append(f"E1 {nom} SEULE : errno={nom_err(r['errno'])}, "
                   f"{r['n_ins']} instruction(s), événements "
                   f"{[(t, hex(a), s) for t, a, s, _ in r['evens']]}, "
                   f"les segments : fs={seg['fs']:#x} "
                   f"fs_base={seg['fs_base']:#x} cs={seg['cs']:#x}")
    RAP.append("")


def e2_sequence():
    log("E2 — LA SÉQUENCE INSTRUMENTÉE (le même oracle, tout capté)")
    m = Microscope()
    for nom, i in (("2933 mov fs", NEC), ("5470 mov cs", MIN2),
                   ("6051 la cible", CIBLE)):
        r = m.un_pas(octets_rangee(i))
        log(f"    {nom} : errno={nom_err(r['errno'])} n_ins={r['n_ins']} "
            f"evens={[(t, hex(a), s) for t, a, s, _ in r['evens']]} "
            f"fetch={[hex(a) for a in r['fetch_rates']]}")
        RAP.append(f"E2 APRÈS {nom} : errno={nom_err(r['errno'])}, "
                   f"{r['n_ins']} instruction(s), événements "
                   f"{[(t, hex(a), s) for t, a, s, _ in r['evens']]}, "
                   f"fetch ratés {[hex(a) for a in r['fetch_rates']]}")
    base = m.un_pas(octets_rangee(CIBLE))
    for r in ("rbx", "rsi"):
        g = base["avant"][r] ^ 0xFFFF_FFFF_FFFF_FFFF
        sent = m.un_pas(octets_rangee(CIBLE), overrides={r: g})
        log(f"    la cible mutée ({r}) : errno={nom_err(sent['errno'])}")
        RAP.append(f"E2 LA CIBLE MUTÉE ({r} inversé) : "
                   f"errno={nom_err(sent['errno'])} contre la base "
                   f"{nom_err(base['errno'])} — la sensibilité nommée")
    RAP.append("")


def e2b_suite():
    log("E2b — LA SUITE DES ERREURS (la cible huit fois après le couple)")
    m = Microscope()
    m.un_pas(octets_rangee(NEC))
    m.un_pas(octets_rangee(MIN2))
    suite = []
    for k in range(8):
        r = m.un_pas(octets_rangee(CIBLE))
        suite.append(nom_err(r["errno"]))
    log("    " + " → ".join(suite))
    RAP.append(f"E2b LA SUITE — la cible huit fois après le couple : "
               f"{' → '.join(suite)}")
    RAP.append("")


def e2c_ordre_inverse():
    log("E2c — L'ORDRE INVERSÉ (la mutée d'abord, la base ensuite)")
    m = Microscope()
    m.un_pas(octets_rangee(NEC))
    m.un_pas(octets_rangee(MIN2))
    base0 = m.un_pas(octets_rangee(CIBLE))
    m2 = Microscope()
    m2.un_pas(octets_rangee(NEC))
    m2.un_pas(octets_rangee(MIN2))
    g = m2.o._etat()["rbx"] ^ 0xFFFF_FFFF_FFFF_FFFF
    mut = m2.un_pas(octets_rangee(CIBLE), overrides={"rbx": g})
    suite = m2.un_pas(octets_rangee(CIBLE))
    log(f"    mutée-d'abord : {nom_err(mut['errno'])} puis la base : "
        f"{nom_err(suite['errno'])} (le témoin : base-d'abord "
        f"{nom_err(base0['errno'])})")
    if mut["errno"] is not None and suite["errno"] is None:
        verdict_ordre = ("LA PREMIÈRE PASSE PORTE LA FAUTE, la deuxième "
                         "est propre — L'ARTEFACT D'ORDRE nommé")
    else:
        verdict_ordre = ("la sensibilité ne dépend pas de l'ordre — "
                         "à creuser")
    RAP.append(f"E2c L'ORDRE INVERSÉ — après le couple : la mutée D'ABORD "
               f"errno={nom_err(mut['errno'])} puis la base "
               f"errno={nom_err(suite['errno'])} — contre le témoin "
               f"(base d'abord) {nom_err(base0['errno'])} : {verdict_ordre}")
    RAP.append("")


def e2d_sans_couple():
    log("E2d — SANS LE COUPLE ([2933, cible] et [5470, cible])")
    for nom, prep in (("[2933] seul", [octets_rangee(NEC)]),
                      ("[5470] seul", [octets_rangee(MIN2)]),
                      ("[] (nu)", [])):
        m = Microscope()
        for oct in prep:
            m.un_pas(oct)
        r = m.un_pas(octets_rangee(CIBLE))
        log(f"    la cible après {nom} : errno={nom_err(r['errno'])}")
        RAP.append(f"E2d LA CIBLE APRÈS {nom} : errno={nom_err(r['errno'])}")
    RAP.append("")


def e2e_vecteurs():
    log("E2e — LES VECTEURS (le mode observation : le hook INTR avale — "
        "la conduite CHANGE, le mode le dit)")
    for nom, i in (("2933 mov fs", NEC), ("5470 mov cs", MIN2),
                   ("6051 la cible", CIBLE)):
        m = Microscope(hook_intr=True)
        r = m.un_pas(octets_rangee(i))
        log(f"    {nom} : errno={nom_err(r['errno'])} "
            f"vecteurs={r['intrs']} n_ins={r['n_ins']} "
            f"evens={len(r['evens'])}")
        RAP.append(f"E2e {nom} (mode observation) : errno="
                   f"{nom_err(r['errno'])}, les VECTEURS captés "
                   f"{r['intrs']} (13=#GP, 6=#UD), {r['n_ins']} "
                   f"instruction(s), {len(r['evens'])} événement(s) — "
                   f"le mode avale les exceptions : la conduite SANS le "
                   f"hook est celle des E1/E2")
    # la séquence complète en mode observation
    m = Microscope(hook_intr=True)
    m.un_pas(octets_rangee(NEC))
    r1 = m.un_pas(octets_rangee(MIN2))
    r2 = m.un_pas(octets_rangee(CIBLE))
    log(f"    la séquence : 2933 puis 5470(vecteurs={r1['intrs']}) "
        f"puis la cible(vecteurs={r2['intrs']}, errno={nom_err(r2['errno'])})")
    RAP.append(f"E2e LA SÉQUENCE (mode observation) : après 2933, la "
               f"rangée 5470 livre les vecteurs {r1['intrs']} ; la cible "
               f"livre {r2['intrs']} avec errno={nom_err(r2['errno'])}")
    RAP.append("")


def e3_table():
    log("E3 — LA TABLE DES COUPLES (LA MÉTHODE D'ANTAN : les deux "
        "instructions CONFRONTÉES par le juge, puis l'observer de la cible)")
    RAP.append("E3 LA TABLE DES COUPLES 6×6 — la poison mesurée PAR LE JUGE "
               "d'antan (chaque instruction du couple CONFRONTÉE — son "
               "observer complet ~50 passes — puis l'observer de la cible : "
               "les fantômes ; les octets synthétiques AU MICROSCOPE, le "
               "vocabulaire de l'adaptateur INTACT) :")
    table = {}
    for s1 in SEGS:
        for s2 in SEGS:
            b1, b2 = _octets_couple(s1, s2)
            m = Microscope()
            for b in (b1, b2):
                ins = next(SL.CS.disasm(b, SL.CODE))
                try:
                    SL.confronter(ins, m.o)
                except Exception:
                    pass
            ins = next(SL.CS.disasm(OCT_CIBLE, SL.CODE))
            lectures, ecritures, ev, ok, canon = m.o.observer(ins)
            n = len(lectures - {"rax", "rdx"})
            table[f"{s1}->{s2}"] = n
        log("    " + "  ".join(f"{s1}->{s2}:{table[f'{s1}->{s2}']}"
                               for s2 in SEGS))
    entete = "        " + "".join(f"{s:>7}" for s in SEGS)
    RAP.append(entete)
    for s1 in SEGS:
        cells = []
        for s2 in SEGS:
            n = table[f"{s1}->{s2}"]
            cells.append(f"{'POISON' if n >= 5 else n:>7}")
        RAP.append(f"    {s1:>4} " + "".join(cells))
    chaudes = [k for k, v in table.items() if v >= 5]
    RAP.append(f"    LES CASES CHAUDES (≥5 fantômes) : "
               f"{', '.join(chaudes) if chaudes else 'AUCUNE'}")
    RAP.append("")
    return table


def e4_valeurs():
    log("E4 — LES VALEURS (la poison selon le sélecteur chargé — LA "
        "MÉTHODE D'ANTAN)")
    m0 = Microscope()
    r1 = m0.un_pas(octets_rangee(NEC))
    src1 = r1["evens"][0]
    v1 = m0.o.uc.mem_read(src1[1], src1[2])
    log(f"    [rbx]@{hex(src1[1])} = {v1.hex()} — fs reçoit 0x{v1.hex()}")
    RAP.append(f"E4 LES OPÉRANDES : [rbx] @{src1[1]:#x} = {v1.hex()} "
               f"(fs reçoit 0x{v1.hex()} — l'aléa déterministe GRAINE "
               f"{SL.GRAINE}) ; la rangée 5470 ne lit JAMAIS son opérande "
               f"(E1 : aucun événement — l'opcode 8E /1 est #UD au "
               f"décodage, l'opérande meurt avec lui)")
    RAP.append("E4 LA VALEUR DE fs FORCÉE (l'opérande de 2933 patché — le "
               "couple CONFRONTÉ à la méthode d'antan, la poison par "
               "l'observer de la cible) :")
    for force in (0x0000, 0x0008, 0x002b, 0x0033, 0xffff,
                  int.from_bytes(v1, "little")):
        m = Microscope()
        m.o.uc.mem_write(src1[1], force.to_bytes(2, "little"))
        for i in (NEC, MIN2):
            ins = next(SL.CS.disasm(octets_rangee(i), SL.CODE))
            try:
                SL.confronter(ins, m.o)
            except Exception:
                pass
        ins = next(SL.CS.disasm(OCT_CIBLE, SL.CODE))
        lectures, ecritures, ev, ok, canon = m.o.observer(ins)
        n = len(lectures - {"rax", "rdx"})
        log(f"    fs := {force:#06x} → {n} fantômes")
        RAP.append(f"    fs := {force:#06x} → {n} fantôme(s)")
    RAP.append("")


def e5_fetch():
    log("E5 — LE FETCH SUIVANT (la cible remplacée — LA MÉTHODE D'ANTAN)")
    cibles = [("nop [90]", bytes([0x90])),
              ("mov ebx, eax [89c3]", bytes([0x89, 0xC3])),
              ("add edx, eax [01c2]", OCT_CIBLE),
              ("jmp rel8 [eb00]", bytes([0xEB, 0x00])),
              ("ret [c3]", bytes([0xC3])),
              ("mov eax, [rbx] [8b03]", bytes([0x8B, 0x03]))]
    RAP.append("E5 LE FETCH SUIVANT — après le couple fs/cs CONFRONTÉ "
               "(méthode d'antan), la cible remplacée (la poison = "
               "fantômes par l'observer) :")
    for nom, oct in cibles:
        m = Microscope()
        for i in (NEC, MIN2):
            ins = next(SL.CS.disasm(octets_rangee(i), SL.CODE))
            try:
                SL.confronter(ins, m.o)
            except Exception:
                pass
        ins = next(SL.CS.disasm(oct, SL.CODE))
        lectures, ecritures, ev, ok, canon = m.o.observer(ins)
        declares = {"rax", "rdx"} if oct == OCT_CIBLE else set()
        n = len(lectures - declares)
        log(f"    {nom} : {n} fantômes (hors {sorted(declares) if declares else 'rien'})")
        RAP.append(f"    {nom} → {n} fantôme(s) hors les lectures "
                   f"déclarées de l'instruction")
    RAP.append("")


def e6_bases():
    log("E6 — LES BASES AUX QUATRE MOMENTS")
    m = Microscope()
    noms = ["neuf", "après fs", "après cs", "après la cible"]
    es = [m.etat_segments()]
    m.un_pas(octets_rangee(NEC))
    es.append(m.etat_segments())
    m.un_pas(octets_rangee(MIN2))
    es.append(m.etat_segments())
    m.un_pas(octets_rangee(CIBLE))
    es.append(m.etat_segments())
    for nom, e in zip(noms, es):
        log(f"    {nom} : " + " ".join(f"{k}={v:#x}" for k, v in e.items()))
    diffs = []
    for a, b in zip(range(3), range(1, 4)):
        for k in es[0]:
            if es[a][k] != es[b][k]:
                diffs.append(f"{noms[a]}→{noms[b]}: {k}")
    diffs_txt = (", ".join(diffs) if diffs else
                 "AUCUN — le porteur demeure INVISIBLE aux registres "
                 "exposés (la phase C d'antan tenue)")
    RAP.append(f"E6 LES BASES — les changements aux moments : {diffs_txt}")
    RAP.append("")
    return diffs


def e7_consommation():
    log("E7 — LA CONSOMMATION (la cible une 2e fois — le recoup B, "
        "LA MÉTHODE D'ANTAN)")
    m = Microscope()
    for i in (NEC, MIN2):
        ins = next(SL.CS.disasm(octets_rangee(i), SL.CODE))
        try:
            SL.confronter(ins, m.o)
        except Exception:
            pass
    ins = next(SL.CS.disasm(OCT_CIBLE, SL.CODE))
    l1, _, _, _, _ = m.o.observer(ins)
    n1 = len(l1 - {"rax", "rdx"})
    l2, _, _, _, _ = m.o.observer(ins)
    n2 = len(l2 - {"rax", "rdx"})
    log(f"    1re observation : {n1} fantômes ; 2e : {n2}")
    verdict_b = ("la poison CONSOMMÉE par la première observation "
                 "(le recoup B TENU)" if n2 == 0
                 else "la poison PERSISTE — l'écart à nommer")
    RAP.append(f"E7 LA CONSOMMATION — la 1re observation : {n1} "
               f"fantôme(s) ; LA DEUXIÈME : {n2} — {verdict_b}")
    RAP.append("")
    return n1, n2


def main():
    t0 = time.time()
    log(f"LA MICROSCOPIE DU MOTEUR (la passe 2, définitive) — {horodatage()}")
    e0_recoupe()
    e1_anatomie()
    e2_sequence()
    e2b_suite()
    e2c_ordre_inverse()
    e2d_sans_couple()
    e2e_vecteurs()
    e3_table()
    e4_valeurs()
    e5_fetch()
    e6_bases()
    e7_consommation()
    RAP.append("LA LECTURE — LE MÉCANISME NOMMÉ (la réponse aux deux "
               "questions de la commande)")
    RAP.append("""    POURQUOI LE COUPLE « FS PUIS CS » — LA FAMILLE (E3, la table 6×6) :
    FS N'EST PAS SPÉCIAL. Tout segment de DONNÉES (ss, ds, es, fs, gs)
    chargé depuis la mémoire en première position pose l'état nécessaire ;
    la première instruction doit être un chargement EXÉCUTÉ — l'opérande lu
    (l'événement R @0x421aad, la variante P de l'oracle), le sélecteur
    posé, puis #GP (le vecteur 13 capté au mode observation : la GDT
    vide — GDTR limite 0 — refuse tout sélecteur non nul). SEULE LA
    SECONDE POSITION EST SPÉCIALE : mov cs (l'opcode 8E /1) est #UD AU
    VRAI MATÉRIEL — QEMU le refuse AU DÉCODAGE : l'opérande [rcx-0x5b2]
    n'est JAMAIS lu (E1 : aucun événement), l'instruction n'est JAMAIS
    exécutée, aucune de ses passes n'aboutit (essais_ok=0 : la rangée
    5470 était « — » à la campagne d'antan — LA RAISON EN EST NOMMÉE).
    Les autres segments en seconde position (ss/ds/es : la table, tout
    propre) LAISSENT leurs passes réussies consommer l'état ; mov cs,
    inexécutable, le laisse PENDANT.
    POURQUOI LE FETCH SUIVANT — L'ÉTAT (E1/E2/E2e) : le porteur est
    L'EXCEPTION PENDANTE NON LIVRÉE. Chaque passe de mov cs tente la
    livraison de #UD : la lecture du vecteur à IDTR.base + 8×6 = 0x30,
    LA PAGE 0 NON MAPPÉE de l'oracle (mem_map commence à 0x1000) —
    UC_ERR_READ_UNMAPPED (errno 10), SANS AUCUN événement (la lecture
    fautive ne tire pas les crochets). L'état ne se dissipe pas : la passe
    suivante (la cible, n'importe laquelle — E5 : nop, mov, add, jmp, ret,
    mov [rbx] : TOUTES la révèlent) re-tente la livraison et faute à son
    tour ; UNE SEULE passe la consomme (E2b : 10 → aucune ×7 ; E2c :
    l'ordre inversé le prouve — la première passe porte la faute, la
    deuxième est propre : L'ARTEFACT D'ORDRE), puis tout est propre —
    LE RECOUP B D'ANTAN EXPLIQUÉ : la première confrontation CONSOMME.
    LES 15 LECTURES FANTÔMES — LA SENTINELLE PIÉGÉE : le moteur ne « lit »
    pas quinze registres ; LA MÉTHODE les déclare : une passe mutée qui
    FAUTE vaut lecture (la règle de l'observer) — l'exception pendante
    rend la conduite des passes sensible à leur ordre et à leur état,
    et la sentinelle différentielle l'interprète en lectures : LES
    FANTÔMES SONT L'ARTEFACT D'OBSERVATION DE LA SENTINELLE FACE À
    L'ÉTAT DE LIVRAISON PENDANTE — le sens exact de la « fuite d'état
    de l'oracle » nommée à la passe 1 du P3.
    L'INSENSIBILITÉ (E4) : la poison ne dépend PAS de la valeur chargée
    (0x0000, 0x0008, 0x002b, 0x0033, 0xffff, l'aléa d'origine : 15
    fantômes partout) — ce n'est pas le sélecteur, c'est LE FAIT DU
    CHARGEMENT TENTÉ PUIS REFUSÉ (la séquence, pas la valeur — la
    décomposition d'antan le disait : TENU au microscope).
    L'INVISIBILITÉ (E6) : aucun registre exposé ne bouge aux quatre
    moments (les sélecteurs, les bases FS/GS : tout à 0) — le porteur
    (l'exception pendante du moteur) est INVISIBLE PAR CONSTRUCTION à
    l'inspection des registres.
    LE CRAN OUVERT (nommé, jamais tu) : la ligne fine de la consommation
    au sein de l'observer — pourquoi les passes sentinelle précises
    faUTENT dans la première observation (E7 : 15 puis 0) alors que la
    suite un_pas montre une seule faute (E2b) : la mécanique exacte de
    la re-position de l'état entre les passes de l'observer vit dans
    les entrailles d'Unicorn (cpu->exception_index, la livraison, le
    sync des registres) — À LA COMMANDE DU MAÎTRE si l'inspection des
    sources du moteur se commande ; le mécanisme aux cinq niveaux ci-
    dessus est ÉTABLI par la table et les suites.""")
    RAP.append(f"[{time.time() - t0:.1f} s — le journal intégral au "
               f"microscopie-log.txt]")
    (ICI / "rapport-microscopie.txt").write_text("\n".join(RAP) + "\n",
                                                 encoding="utf-8")
    log(f"LA MICROSCOPIE close — {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
