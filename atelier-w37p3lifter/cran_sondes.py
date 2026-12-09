#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cran_sondes.py — LES SONDES FINALES DU CRAN (la passe 4) :
  S1 LES REGISTRES SYSTÈME de l'oracle neuf (GDTR/IDTR/LDTR/TR, CR0-4,
     EFER si lisible) — le terrain exact où vit le #GP.
  S2 LES CACHES DE SEGMENT à CHAQUE PASSE de la série M1 (mov fs ×5) :
     sélecteur + base AVANT/APRÈS chaque passe — qui bouge, quand.
  S3 LA MATRICE D'INVALIDATION : [mov cs fautif] puis une instruction
     PROPRE de K octets (until = CODE+K → l'invalidation de l'octet
     CODE+K-1 à la fin de SA passe) puis la cible — la loi EXACTE de
     quelle borne d'octet tue le TB spectral (K = 1, 2, 3, 4, 6).
  S4 LE RECOUPE DE LA MATRICE À L'ENVERS : [mov cs fautif] puis la cible
     ×2 — K=2 tue-t-il ? (M3/M4 le dirent ; le recoupe ici.)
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
from unicorn import UC_HOOK_CODE                  # noqa: E402
from unicorn import x86_const as x86c             # noqa: E402

LOG = open(ICI / "cran-ouvert-log.txt", "a", encoding="utf-8")
TRACE_F = open(ICI / "cran-trace4.jsonl", "w", encoding="utf-8")

rows = list(csv.reader(open(LIFT / "soundness_registres.csv",
                            encoding="utf-8"), delimiter="\t"))
seq = [r for r in rows[1:]]
OCT_FS = bytes.fromhex(seq[2933][2])
OCT_CS = bytes.fromhex(seq[5470][2])
OCT_CIBLE = bytes.fromhex(seq[6051][2])

ERRNOMS = {}
for _n in ("UC_ERR_READ_UNMAPPED", "UC_ERR_FETCH_UNMAPPED",
           "UC_ERR_INSN_INVALID", "UC_ERR_EXCEPTION"):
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


class Micro:
    def __init__(self):
        self.o = SL.Oracle()
        self.o.uc.hook_add(UC_HOOK_CODE, self._code)

    def _code(self, uc, adresse, taille, ud):
        if _CUR["rec"] is not None:
            _CUR["rec"]["code"].append((adresse, taille))

    def segs(self):
        uc = self.o.uc
        return {s: (uc.reg_read(getattr(x86c, "UC_X86_REG_" + s.upper())),
                    uc.reg_read(getattr(x86c, "UC_X86_REG_" + s.upper()
                                       + "_BASE"))
                    if s in ("fs", "gs") else None)
                for s in ("cs", "ss", "ds", "es", "fs", "gs")}

    def sysregs(self):
        uc = self.o.uc
        out = {}
        for nom, rid in (("gdtr", x86c.UC_X86_REG_GDTR),
                         ("idtr", x86c.UC_X86_REG_IDTR),
                         ("ldtr", x86c.UC_X86_REG_LDTR),
                         ("tr", x86c.UC_X86_REG_TR)):
            try:
                out[nom] = uc.reg_read(rid)
            except Exception as e:
                out[nom] = f"illisible ({e.__class__.__name__})"
        for i, nom in enumerate(("cr0", "cr2", "cr3", "cr4")):
            out[nom] = hex(uc.reg_read(
                (x86c.UC_X86_REG_CR0, x86c.UC_X86_REG_CR2,
                 x86c.UC_X86_REG_CR3, x86c.UC_X86_REG_CR4)[i]))
        try:
            out["efer"] = hex(uc.reg_read(x86c.UC_X86_REG_EFER))
        except Exception:
            out["efer"] = "illisible"
        return out

    def passe(self, octets, variante="P"):
        self.o.evens = []
        self.o.touches = {}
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


def sq_dernier():
    recs = pathlib.Path(ICI / "cran-trace4.jsonl").read_text(
        encoding="utf-8").strip().splitlines()
    if not recs:
        return "?"
    r = json.loads(recs[-1])
    if not r["code"]:
        return "∅"
    return " ".join(f"@{a:#x}+{'TBBRUT' if t == 0xF1F1F1F1 else t}"
                    for a, t in r["code"])


if __name__ == "__main__":
    try:
        _EMU_ORIG = unicorn.Uc.emu_start
        unicorn.Uc.emu_start = _emu_tracee

        RAP.append(f"LES SONDES FINALES DU CRAN — "
                   f"{datetime.now(ZoneInfo('Europe/Paris')).strftime('%d/%m/%Y %H:%M:%S')}")

        # S1 : les registres système de l'oracle neuf
        m = Micro()
        log("S1 — L'ORACLE NEUF, LES REGISTRES SYSTÈME :")
        for k, v in m.sysregs().items():
            log(f"    {k} = {v}")
        RAP.append("S1 L'ORACLE NEUF : " +
                   " ; ".join(f"{k}={v}" for k, v in m.sysregs().items()))
        log(f"    les segments neufs : {m.segs()}")

        # S2 : les caches de segment à chaque passe de M1 (mov fs ×5)
        m2 = Micro()
        log("S2 — MOV FS ×5, LES SEGMENTS À CHAQUE PASSE :")
        RAP.append("S2 MOV FS ×5 (P, 0x202), sélecteurs avant/après chaque "
                   "passe :")
        for k in range(5):
            _CUR["phase"] = f"S2 fs#{k+1}"
            av = m2.segs()
            e = m2.passe(OCT_FS)
            ap = m2.segs()
            log(f"    #{k+1} : errno={nom_err(e)} sq={sq_dernier()} "
                f"fs: {av['fs'][0]:#x}→{ap['fs'][0]:#x}")
            RAP.append(f"   #{k+1} : errno={nom_err(e)} — fs "
                       f"{av['fs'][0]:#x}→{ap['fs'][0]:#x}")

        # S3 : la matrice d'invalidation
        log("S3 — LA MATRICE D'INVALIDATION ([cs fautif] + K-octets propres "
            "+ cible) :")
        RAP.append("S3 LA MATRICE D'INVALIDATION — après le mov cs fautif, "
                   "une instruction PROPRE de K octets (son until invalide "
                   "l'octet CODE+K-1 à SA fin de passe), puis la cible : "
                   "la cible fautive (10/TBBRUT) = le TB spectral a SURVÉCU "
                   "à l'invalidation de l'octet CODE+K-1 ; la cible propre "
                   "= il est MORT :")
        propres = {
            1: b"\x90",                                    # nop
            2: b"\x89\xc3",                                # mov ebx, eax
            3: b"\x0f\x1f\x00",                            # nop dword [rax]
            4: b"\x0f\x1f\x40\x00",                        # nop dword [rax+0]
            6: b"\x0f\x1f\x44\x00\x00\x00",                # nop [rax+rax*1]
        }
        for K in (1, 2, 3, 4, 6):
            m3 = Micro()
            _CUR["phase"] = f"S3 cs"
            e1 = m3.passe(OCT_CS)
            _CUR["phase"] = f"S3 propre K={K}"
            e2 = m3.passe(propres[K])
            _CUR["phase"] = f"S3 cible après K={K}"
            e3 = m3.passe(OCT_CIBLE)
            survécu = e3 == 10
            log(f"    K={K} : cs={nom_err(e1)} ; propre={nom_err(e2)} ; "
                f"cible={nom_err(e3)} ({sq_dernier()}) → le TB spectral "
                f"{'A SURVÉCU' if survécu else 'est MORT'}")
            RAP.append(f"   K={K} octets propres (until=CODE+{K}, "
                       f"invalidation de l'octet CODE+{K-1}) : la cible "
                       f"{nom_err(e3)} — le TB spectral "
                       f"{'A SURVÉCU' if survécu else 'est MORT'}")

        # S4 : le recoupe [cs, cible, cible] (K=2 implicite)
        m4 = Micro()
        log("S4 — LE RECOUPE [cs, cible×2] :")
        _CUR["phase"] = "S4 cs"
        e1 = m4.passe(OCT_CS)
        _CUR["phase"] = "S4 cible1"
        e2 = m4.passe(OCT_CIBLE)
        _CUR["phase"] = "S4 cible2"
        e3 = m4.passe(OCT_CIBLE)
        log(f"    cs={nom_err(e1)} ; cible1={nom_err(e2)} "
            f"({sq_dernier()}) ; cible2={nom_err(e3)} ({sq_dernier()})")
        RAP.append(f"S4 LE RECOUPE [cs, cible×2] : {nom_err(e1)} → "
                   f"{nom_err(e2)} ({sq_dernier()}) → {nom_err(e3)} "
                   f"({sq_dernier()})")
    finally:
        unicorn.Uc.emu_start = _EMU_ORIG
        _EMU_ORIG = None
    (ICI / "rapport-cran-sondes.txt").write_text("\n".join(RAP) + "\n",
                                                 encoding="utf-8")
    log("LES SONDES clos — le rapport au rapport-cran-sondes.txt")
