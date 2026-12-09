#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cran_gdtr.py — LA SONDE GDTR (la passe 5) : l'état système À CHAQUE
passe de la série M1 (mov fs ×5) — GDTR, IDTR, LDTR, TR, CR0 lus ENTRE
les passes — et les vecteurs captés au mode observation (le crochet INTR
— la conduite change, le mode le dit : sonde, pas mesure).
LA QUESTION : la passe 3-5 de M1 réussit (errno ∅, l'opérande LU) — si le
GDTR.limit devient non nul après les deux premières passes, LE #GP
DISPARAÎT PARCE QUE LA VÉRIFICATION PASSE — la fuite nommée."""
import csv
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
from unicorn import UC_HOOK_INTR, UC_HOOK_CODE    # noqa: E402
from unicorn import x86_const as x86c             # noqa: E402

LOG = open(ICI / "cran-ouvert-log.txt", "a", encoding="utf-8")
rows = list(csv.reader(open(LIFT / "soundness_registres.csv",
                            encoding="utf-8"), delimiter="\t"))
seq = [r for r in rows[1:]]
OCT_FS = bytes.fromhex(seq[2933][2])
OCT_CS = bytes.fromhex(seq[5470][2])

ERRNOMS = {}
for _n in ("UC_ERR_INSN_INVALID", "UC_ERR_EXCEPTION", "UC_ERR_READ_UNMAPPED"):
    ERRNOMS[getattr(unicorn, _n)] = _n[len("UC_ERR_"):]
RAP = []


def log(*a):
    ligne = " ".join(str(x) for x in a)
    print(ligne, flush=True)
    LOG.write(ligne + "\n")
    LOG.flush()


def nom_err(e):
    return f"{e}({ERRNOMS.get(e, '?')})" if e is not None else "aucune"


class Sonde:
    def __init__(self, intr=False):
        self.o = SL.Oracle()
        self.vecteurs = []
        self.hooks_vus = []
        if intr:
            self.o.uc.hook_add(UC_HOOK_INTR, self._intr)
        self.o.uc.hook_add(UC_HOOK_CODE, self._code)

    def _intr(self, uc, intno, ud):
        self.vecteurs.append(intno)

    def _code(self, uc, adresse, taille, ud):
        self.hooks_vus.append(taille)

    def sys_(self):
        uc = self.o.uc
        gdtr = uc.reg_read(x86c.UC_X86_REG_GDTR)
        idtr = uc.reg_read(x86c.UC_X86_REG_IDTR)
        cr0 = uc.reg_read(x86c.UC_X86_REG_CR0)
        return (f"gdtr(l={gdtr[0]:#x}, b={gdtr[1]:#x}) "
                f"idtr(l={idtr[0]:#x}, b={idtr[1]:#x}) cr0={cr0:#x}")

    def passe(self, octets, variante="P"):
        self.o.evens = []
        self.o.touches = {}
        self.vecteurs = []
        self.hooks_vus = []
        self.o.uc.mem_write(SL.CODE, octets)
        self.o._poser(variante, None, False)
        errno = None
        try:
            self.o.uc.emu_start(SL.CODE, SL.CODE + len(octets), 50000, 1)
        except UcError as e:
            errno = e.errno
        finally:
            for a, b in self.o.touches.items():
                self.o.uc.mem_write(a, b)
        return errno


if __name__ == "__main__":
    RAP.append(f"LA SONDE GDTR — "
               f"{datetime.now(ZoneInfo('Europe/Paris')).strftime('%d/%m/%Y %H:%M:%S')}")
    # (1) sans le crochet INTR (la conduite d'origine)
    m = Sonde(intr=False)
    log("SANS INTR — mov fs ×5, l'état système entre les passes :")
    for k in range(5):
        avant = m.sys_()
        e = m.passe(OCT_FS)
        log(f"    #{k+1} : errno={nom_err(e)} hooks={m.hooks_vus} "
            f"evens={[(t, hex(a)) for t, a, s, _ in m.o.evens]}")
        log(f"          avant : {avant}")
        log(f"          après : {m.sys_()}")
        RAP.append(f"   #{k+1} : {nom_err(e)} — avant [{avant}] — "
                   f"après [{m.sys_()}]")
    # (2) avec le crochet INTR (le mode observation — la sonde)
    m2 = Sonde(intr=True)
    log("AVEC INTR (mode observation) — mov fs ×5 :")
    for k in range(5):
        e = m2.passe(OCT_FS)
        log(f"    #{k+1} : errno={nom_err(e)} vecteurs={m2.vecteurs} "
            f"evens={[(t, hex(a)) for t, a, s, _ in m2.o.evens]}")
        RAP.append(f"   (INTR) #{k+1} : {nom_err(e)} — vecteurs "
                   f"{m2.vecteurs}")
    # (3) la même sonde sur mov cs ×5
    m3 = Sonde(intr=True)
    log("AVEC INTR — mov cs ×5 :")
    for k in range(5):
        e = m3.passe(OCT_CS)
        log(f"    #{k+1} : errno={nom_err(e)} vecteurs={m3.vecteurs} "
            f"hooks={m3.hooks_vus}")
        RAP.append(f"   (INTR cs) #{k+1} : {nom_err(e)} — vecteurs "
                   f"{m3.vecteurs} — hooks {m3.hooks_vus}")
    (ICI / "rapport-cran-gdtr.txt").write_text("\n".join(RAP) + "\n",
                                               encoding="utf-8")
    log("LA SONDE GDTR close — rapport-cran-gdtr.txt")
