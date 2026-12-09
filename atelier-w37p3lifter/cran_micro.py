#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cran_micro.py — LES MICRO-TESTS DU CRAN (la passe 3) : les paradoxes
restants à THREE coups, chaque coup tracé (errno, squelette, événements).

  M1 mov fs ×5 CONSECUTIFS (même variante P, même drapeaux 0x202) — la
     séquence d'errno : la carte obs2933 montra [21, 21, ∅, ∅, ∅] sur les
     essais de drapeaux [0x202, 0x247, 0xA82, 0x602, 0x212] — si les cinq
     consécutifs à 0x202 donnent [21, 21, ∅, ∅, ∅], c'est L'ORDRE (un état
     qui s'accumule puis s'éteint) ; s'ils donnent [21×5], ce sont LES
     DRAPEAUX qui portent (0xA82/0x602/0x212 épargnent le #GP).
  M2 mov cs ×5 CONSECUTIFS — la carte obs5470 montra 88 passes TBBRUT
     TOUTES PROPRES : si le premier faute (10) et les suivants réussissent,
     LE PASSAGE À VIDE SUR LE TB ILLÉGAL est nommé (la seconde exécution
     du TB coupé ne faute plus — le mécanisme à préciser) ; si tous
     fautent, c'est l'état laissé par obs2933 qui épargne.
  M3 LE CYCLE COMPLET à la un_pas : [fs, cs, cs, cs] puis [cible×3] —
     l'interaction des deux.
  M4 L'INTERROGATION DU TB : après un mov cs fautif, on RÉÉCRIT les octets
     mov cs (mem_write IDENTIQUE) et on rejoue — la mémoire écrite au
     code SANS crochet guest : le cache TB réagit-il aux écritures du
     hôte ? (uc_mem_write ne tire pas tb_invalidate — l'organe dit ; le
     bac confirme.)
"""
import csv
import json
import pathlib
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

REPO = pathlib.Path("/home/z/my-project/depot")
LIFT = REPO / "atelier-lifter-hrbdfy6i4"
ICI = REPO / "atelier-w37p3lifter"
sys.path.insert(0, str(LIFT))

import soundness_lifter as SL                     # noqa: E402
from unicorn import UcError                       # noqa: E402
import unicorn                                    # noqa: E402
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ_UNMAPPED, \
    UC_HOOK_MEM_WRITE_UNMAPPED, UC_HOOK_MEM_FETCH_UNMAPPED  # noqa: E402

LOG = open(ICI / "cran-ouvert-log.txt", "a", encoding="utf-8")
TRACE_F = open(ICI / "cran-trace3.jsonl", "w", encoding="utf-8")

rows = list(csv.reader(open(LIFT / "soundness_registres.csv",
                            encoding="utf-8"), delimiter="\t"))
seq = [r for r in rows[1:]]
OCT_FS = bytes.fromhex(seq[2933][2])
OCT_CS = bytes.fromhex(seq[5470][2])
OCT_CIBLE = bytes.fromhex(seq[6051][2])

ERRNOMS = {}
for _n in ("UC_ERR_OK", "UC_ERR_READ_UNMAPPED", "UC_ERR_WRITE_UNMAPPED",
           "UC_ERR_FETCH_UNMAPPED", "UC_ERR_INSN_INVALID",
           "UC_ERR_READ_UNALIGNED", "UC_ERR_FETCH_UNALIGNED",
           "UC_ERR_EXCEPTION"):
    ERRNOMS[getattr(unicorn, _n)] = _n[len("UC_ERR_"):]

RAP = []


def log(*a):
    ligne = " ".join(str(x) for x in a)
    print(ligne, flush=True)
    LOG.write(ligne + "\n")
    LOG.flush()


def nom_err(e):
    return f"{e}({ERRNOMS.get(e, '?')})" if e is not None else "aucune"


_CUR = {"phase": "?", "rec": None}
_EMU_ORIG = None


def _emu_tracee(self, begin, until, timeout=0, count=0):
    rec = {"phase": _CUR["phase"], "begin": begin, "until": until,
           "count": count, "code": [], "errno": None}
    _CUR["rec"] = rec
    try:
        _EMU_ORIG(self, begin, until, timeout, count)
    except UcError as e:
        rec["errno"] = e.errno
        raise
    finally:
        _CUR["rec"] = None
        TRACE_F.write(json.dumps(rec) + "\n")
        TRACE_F.flush()


def poser_traceur():
    global _EMU_ORIG
    if _EMU_ORIG is None:
        _EMU_ORIG = unicorn.Uc.emu_start
        unicorn.Uc.emu_start = _emu_tracee


def rendre_traceur():
    global _EMU_ORIG
    if _EMU_ORIG is not None:
        unicorn.Uc.emu_start = _EMU_ORIG
        _EMU_ORIG = None


def squelette(rec):
    if not rec["code"]:
        return "∅"
    return " ".join(
        f"@{a:#x}+{'TBBRUT' if t == 0xF1F1F1F1 else t}" for a, t in rec["code"])


class Micro:
    def __init__(self):
        self.o = SL.Oracle()
        self.o.uc.hook_add(UC_HOOK_CODE, self._code)
        self.o.uc.hook_add(UC_HOOK_MEM_READ_UNMAPPED, self._mu)
        self.o.uc.hook_add(UC_HOOK_MEM_WRITE_UNMAPPED, self._mu)
        self.o.uc.hook_add(UC_HOOK_MEM_FETCH_UNMAPPED, self._mu)
        self.faults = []

    def _code(self, uc, adresse, taille, ud):
        if _CUR["rec"] is not None:
            _CUR["rec"]["code"].append((adresse, taille))

    def _mu(self, uc, access, adresse, taille, valeur, ud):
        self.faults.append((access, adresse, taille))
        return False

    def passe(self, octets, variante="P", overrides=None, reecrit=True):
        self.o.evens = []
        self.o.touches = {}
        self.faults = []
        if reecrit:
            self.o.uc.mem_write(SL.CODE, octets)
        self.o._poser(variante, overrides, False)
        errno = None
        try:
            self.o.uc.emu_start(SL.CODE, SL.CODE + len(octets), 50000, 1)
        except UcError as e:
            errno = e.errno
        finally:
            for a, b in self.o.touches.items():
                self.o.uc.mem_write(a, b)
        ev = [(t, hex(a), s) for t, a, s, _ in self.o.evens]
        return errno, ev, list(self.faults)


def serie(nom, octets, n=5, variante="P", overrides=None, reecrit=True):
    m = Micro()
    log(f"{nom} :")
    suite = []
    for k in range(n):
        _CUR["phase"] = f"{nom} #{k+1}"
        e, ev, fl = m.passe(octets, variante, overrides, reecrit)
        recs = [json.loads(x) for x in
                pathlib.Path(ICI / "cran-trace3.jsonl").read_text(
                    encoding="utf-8").strip().splitlines()]
        sq = squelette(recs[-1]) if recs else "?"
        suite.append(nom_err(e))
        log(f"    #{k+1} : errno={nom_err(e)} sq={sq} evens={ev} "
            f"faults={[(t, hex(a)) for t, a, s in fl]}")
    RAP.append(f"   {nom} : {' → '.join(suite)}")
    return suite


if __name__ == "__main__":
    RAP.clear()
    RAP.append(f"LES MICRO-TESTS DU CRAN — {datetime.now(ZoneInfo('Europe/Paris')).strftime('%d/%m/%Y %H:%M:%S')}")
    try:
        poser_traceur()
        serie("M1 mov fs ×5 (P, 0x202, réécrit)", OCT_FS)
        serie("M1b mov fs ×5 (P, flags d'essai variés)",
              OCT_FS, n=5,
              overrides={"rflags": 0x202})
        # les drapeaux d'essai un à un sur des oracles neufs
        for fi in (0x202, 0x247, 0xA82, 0x602, 0x212):
            m = Micro()
            _CUR["phase"] = f"M1c fs flags={fi:#x}"
            e, ev, fl = m.passe(OCT_FS, "P", {"rflags": fi})
            recs = [json.loads(x) for x in
                    pathlib.Path(ICI / "cran-trace3.jsonl").read_text(
                        encoding="utf-8").strip().splitlines()]
            log(f"    M1c fs flags={fi:#x} (oracle neuf) : "
                f"errno={nom_err(e)} sq={squelette(recs[-1])} evens={ev}")
            RAP.append(f"   M1c mov fs oracle neuf flags={fi:#x} : "
                       f"{nom_err(e)} — {ev}")
        serie("M2 mov cs ×5 (P, 0x202, réécrit)", OCT_CS)
        serie("M2b mov cs ×5 (SANS réécriture)", OCT_CS, n=5, reecrit=False)
        serie("M3 [fs, cs, cs, cs] puis cible×3 (un seul oracle)",
              OCT_FS, n=1)
        # M3 proprement : la série composée
        m = Micro()
        log("M3 [fs, cs, cs, cs] puis [cible×3] :")
        RAP.append("   M3 [fs, cs, cs, cs] puis [cible×3] :")
        for nom, octs in (("fs", OCT_FS), ("cs", OCT_CS), ("cs", OCT_CS),
                          ("cs", OCT_CS), ("cible", OCT_CIBLE),
                          ("cible", OCT_CIBLE), ("cible", OCT_CIBLE)):
            _CUR["phase"] = f"M3 {nom}"
            e, ev, fl = m.passe(octs)
            recs = [json.loads(x) for x in
                    pathlib.Path(ICI / "cran-trace3.jsonl").read_text(
                        encoding="utf-8").strip().splitlines()]
            log(f"    {nom} : errno={nom_err(e)} sq={squelette(recs[-1])} "
                f"evens={ev}")
            RAP.append(f"      {nom} : {nom_err(e)} — "
                       f"sq={squelette(recs[-1])} — {ev}")
        # M4 : le mov cs fautif puis la RÉÉCRITURE du même puis la cible
        m = Micro()
        log("M4 [cs, réécrit-cs, cible, cible] :")
        RAP.append("   M4 [cs, réécrit-cs, cible, cible] :")
        for nom, octs, ree in (("cs", OCT_CS, True),
                               ("cs encore", OCT_CS, True),
                               ("cible", OCT_CIBLE, True),
                               ("cible", OCT_CIBLE, True)):
            _CUR["phase"] = f"M4 {nom}"
            e, ev, fl = m.passe(octs, reecrit=ree)
            recs = [json.loads(x) for x in
                    pathlib.Path(ICI / "cran-trace3.jsonl").read_text(
                        encoding="utf-8").strip().splitlines()]
            log(f"    {nom} : errno={nom_err(e)} sq={squelette(recs[-1])} "
                f"evens={ev}")
            RAP.append(f"      {nom} : {nom_err(e)} — "
                       f"sq={squelette(recs[-1])} — {ev}")
    finally:
        rendre_traceur()
    (ICI / "rapport-cran-micro.txt").write_text("\n".join(RAP) + "\n",
                                                encoding="utf-8")
    log("LES MICRO-TESTS clos — le rapport au rapport-cran-micro.txt")
