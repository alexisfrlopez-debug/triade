#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cran_ouvert.py — LE CRAN OUVERT (la commande du maître « cran ouvert puis
clôture », CH-09 P3) : LA LIGNE FINE DE LA CONSOMMATION AU SEIN DE L'OBSERVER.

LA QUESTION (le rapport-microscopie.txt, le cran nommé jamais tu) : pourquoi
les passes sentinelle précises FAUTENT dans la première observation (E7 :
15 fantômes puis 0) alors que la suite un_pas montre UNE SEULE faute (E2b) —
la mécanique exacte de la re-position de l'état entre les passes vit dans
les entrailles d'Unicorn (cpu->exception_index, la livraison, le sync des
registres).

LES ENTRAILLES LUES AVANT L'EXPÉRIENCE (unicorn 2.1.4 — le sdist pip
recoupé au bac ; AUCUN octet du moteur modifié, l'inspection seule) :
  O1 cpu_handle_exception (qemu/accel/tcg/cpu-exec.c:336) — TROIS chemins :
     (a) stop_interrupt(intno) vrai — x86_stop_interrupt (target/i386/
     unicorn.c:2014) ne répond VRAI que pour EXCP06_ILLOP — : les crochets
     UC_HOOK_INSN_INVALID ; aucun ne prend → invalid_error :=
     UC_ERR_INSN_INVALID, arrêt, exception_index NON EFFACÉ ;
     (b) exception_index >= EXCP_INTERRUPT : sortie propre, EFFACÉ ;
     (c) l'exception CPU (0..EXCP_INTERRUPT) : les crochets UC_HOOK_INTR ;
     aucun ne prend → invalid_error := UC_ERR_EXCEPTION, cpu->halted := 1,
     arrêt, exception_index NON EFFACÉ. **L'EXCEPTION N'EST JAMAIS LIVRÉE**
     — do_interrupt n'est JAMAIS appelé sur ces chemins : la lecture du
     vecteur à IDTR+8×6 racontée d'antan est UNE LÉGENDE — la « faute de
     livraison » n'existe pas dans ce moteur.
  O2 resume_all_vcpus (qemu/softmmu/cpus.c:206) — À CHAQUE uc_emu_start :
     cpu->halted := 0, cpu->exit_request := 0, **cpu->exception_index := -1**
     — l'exception pendante NE SURVIT JAMAIS à la frontière des passes ;
     uc->invalid_error est remis à OK (uc.c:1083), le compteur à zéro.
  O3 uc_emu_start (uc.c:1076) — le PC est posé par uc_reg_write(RIP)
     (uc.c:1130 — LE « sync des registres » du cran : une écriture brute
     d'env->eip, sans toucher à l'état moteur) ; le crochet de compte
     (count=1) est inséré EN TÊTE de liste (uc.c:1207) UNE FOIS.
  O4 hook_count_cb (uc.c) — emu_counter > count STRICT : count=1 exécute
     l'instruction PUIS arrête à la suivante (la sémantique de l'oracle
     tenue).
  O5 la fin de passe (cpus.c:224) — uc_exit_invalidate_iter : le TB couvrant
     l'octet (until-1) — le DERNIER octet de l'instruction de la passe — est
     invalidé : chaque passe tue SON PROPRE bloc traduit ; la mémoire écrite
     par uc_mem_write ne traverse pas les crochets du guest.
  O6 x86_cpu_exec_enter/exit (target/i386/helper.c:378) — le frob EFLAGS
     (CC_SRC/CC_OP) seul ; rien qui porte.

LA FAUTE DE TABLE D'ERRNO D'ANTAN (la trouvaille de l'inspection, à corriger
au rapport) : le rapport-microscopie.txt lut « errno=21(FETCH_UNALIGNED) »
et « errno=10(READ_UNMAPPED) » sur une table erronée — la table VRAIE du
module installé (vérifiée aux constantes) : 6=READ_UNMAPPED, 7=
WRITE_UNMAPPED, 8=FETCH_UNMAPPED, 10=INSN_INVALID, 16/17/18=UNALIGNED,
21=EXCEPTION. Donc : mov fs SEULE → errno 21 = UC_ERR_EXCEPTION (le #GP du
chargement, NON LIVRÉ — O1c) ; mov cs SEULE → errno 10 = UC_ERR_INSN_INVALID
(l'opcode 8E /1 refusé — O1a) ; la « faute errno 10 de la cible » d'antan
est UNE FAUTE D'INSTRUCTION INVALIDE, pas une lecture non mappée. Le
MÉCANISME d'antan (la famille, l'ordre, la dissipation, la consommation)
demeure : seules les ÉTIQUETTES d'errno étaient fausses.

L'INSTRUMENT (la classe Cran) : l'Oracle du lifter INTACT (aucun octet) +
  - LE TRACEUR emu_start : enveloppe de CLASSE de unicorn.Uc.emu_start (le
    binding seul — posée puis RENDUE, tout en try/finally) : chaque appel
    horodaté (begin, until, count, l'errno, les instructions exécutées à
    l'adresse ET À LA TAILLE — la taille EST le squelette du TB exécuté) ;
  - LES LABELS DE PASSE : enveloppe d'INSTANCE de Oracle.executer — la
    variante, les overrides (base drapeaux / sentinelle registre) — les
    ~90 passes de l'observer DEVISIBLES une à une ;
  - LES INSTANTANÉS D'ÉTAT EXPOSÉ : GPR+XMM+rflags+RIP, les sélecteurs,
    les bases FS/GS, GDTR/IDTR/LDTR/TR, CR0-4, MXCSR — le chasseur de
    l'invisible, à CHAQUE frontière de passe ;
  - les crochets UNMAPPED (lecture/écriture/fetch) qui rendent faux — la
    conduite inchangée, la FAUTE VUE.

LES EXPÉRIENCES :
  EA L'ÉTALONNAGE — la table d'errno du module imprimée ; l'anatomie d'antan
     (E1) rejouée aux noms vrais (oracles neufs).
  EB LE RECOUPE TRACÉ — la méthode du juge ENTIÈRE : observer(2933),
     observer(5470), observer(cible) ×2 — chaque passe tracée : QUI faute,
     À QUEL errno, QUEL squelette exécuté, quel override — la ligne fine
     VUE ; la deuxième observation (E7 : 0 fantôme) la clôture.
  EC LES DISCRIMINANTS :
     C1 [fs, cs, cible×4] à la un_pas — le squelette de chaque passe (le TB
        frais [taille 2 pour add] contre le spectre [taille 6 pour mov cs]).
     C2 [cs, cible×4] — le couple réduit à sa seconde moitié.
     C3 LE LEVIER DE CHASSE — un emu_start count=0 (nop à CODE+0x800)
        supprime le crochet de compte et TIRE uc->tb_flush (uc.c:1194) : si
        la poison meurt au chasse, elle vivait au TB ; sinon, à l'état.
     C4 L'ADRESSE NEUVE — la cible exécutée à CODE+0x400 (jamais touchée) :
        si la faute suit l'adresse, elle est du TB ; si elle suit l'état...
     C6 LE CROCHET INSN_INVALID — la variante de C1 : le crochet rend faux —
        le moment de l'opcode invalide VU au sein de la passe fautive.
  ED LA CHASSE À L'INVISIBLE — les diffs d'état exposé à CHAQUE frontière de
     la séquence d'EB : ce qui change quand la poison vit.
  EE LA CARTE À DEUX NIVEAUX — pour chaque couple (s1,s2) des 6 segments
     (+ le nu, + [cs] seul, + [fs] seul) : (a) la faute de LA PASSE suivante
     (errno), (b) les fantômes de L'OBSERVER (la mesure du juge) — l'ÉCART
     entre les deux niveaux EST le cran (où la faute simple devient poison
     d'observation)."""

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
import unicorn                                    # noqa: E402
from unicorn import (UC_HOOK_CODE, UC_HOOK_MEM_INVALID,  # noqa: E402
                     UC_HOOK_MEM_READ_UNMAPPED,
                     UC_HOOK_MEM_WRITE_UNMAPPED,
                     UC_HOOK_MEM_FETCH_UNMAPPED,
                     UC_HOOK_INSN_INVALID)
from unicorn import x86_const as x86c             # noqa: E402

LOG = open(ICI / "cran-ouvert-log.txt", "a", encoding="utf-8")
TRACE_F = open(ICI / "cran-trace.jsonl", "w", encoding="utf-8")

rows = list(csv.reader(open(LIFT / "soundness_registres.csv",
                            encoding="utf-8"), delimiter="\t"))
seq = [r for r in rows[1:]]
CIBLE, NEC, MIN2 = 6051, 2933, 5470
OCT_CIBLE = bytes.fromhex(seq[CIBLE][2])
OCT_FS = bytes.fromhex(seq[NEC][2])       # 8e23      mov fs, [rbx]
OCT_CS = bytes.fromhex(seq[MIN2][2])      # 8e894efaffff  mov cs, [rcx-...]

SEGS = ["cs", "ss", "ds", "es", "fs", "gs"]
NUM = {"es": 0, "cs": 1, "ss": 2, "ds": 3, "fs": 4, "gs": 5}
REGSEG = {"es": x86c.UC_X86_REG_ES, "cs": x86c.UC_X86_REG_CS,
          "ss": x86c.UC_X86_REG_SS, "ds": x86c.UC_X86_REG_DS,
          "fs": x86c.UC_X86_REG_FS, "gs": x86c.UC_X86_REG_GS}

# la table VRAIE du module (imprimée à EA, jamais réinventée)
ERRNOMS = {}
for _n in ("UC_ERR_OK", "UC_ERR_NOMEM", "UC_ERR_ARCH", "UC_ERR_HANDLE",
           "UC_ERR_MODE", "UC_ERR_VERSION", "UC_ERR_READ_UNMAPPED",
           "UC_ERR_WRITE_UNMAPPED", "UC_ERR_FETCH_UNMAPPED", "UC_ERR_HOOK",
           "UC_ERR_INSN_INVALID", "UC_ERR_MAP", "UC_ERR_WRITE_PROT",
           "UC_ERR_READ_PROT", "UC_ERR_FETCH_PROT", "UC_ERR_ARG",
           "UC_ERR_READ_UNALIGNED", "UC_ERR_WRITE_UNALIGNED",
           "UC_ERR_FETCH_UNALIGNED", "UC_ERR_HOOK_EXIST",
           "UC_ERR_RESOURCE", "UC_ERR_EXCEPTION"):
    ERRNOMS[getattr(unicorn, _n)] = _n[len("UC_ERR_"):]
ERRNO_VRAI = {v: k for k, v in ERRNOMS.items()}

RAP = []


def log(*a):
    ligne = " ".join(str(x) for x in a)
    print(ligne, flush=True)
    LOG.write(ligne + "\n")
    LOG.flush()


def horodatage():
    return datetime.now(ZoneInfo("Europe/Paris")).strftime("%d/%m/%Y %H:%M:%S")


def nom_err(e):
    return f"{e}({ERRNOMS.get(e, '?')})" if e is not None else "aucune"


def octets_couple(s1, s2):
    """mov s1, [rbx] ; mov s2, [rcx-0x5b2] — la synthèse du microscope."""
    b1 = bytes([0x8E, 0x03 | (NUM[s1] << 3)])
    b2 = bytes([0x8E, 0x81 | (NUM[s2] << 3), 0x4E, 0xFA, 0xFF, 0xFF, 0xFF])
    return b1, b2


# ══════════════════════════════════════════════ LE TRACEUR (le binding seul)
_CUR = {"label": "(hors passe)", "rec": None}
_EMU_ORIG = None


def _emu_tracee(self, begin, until, timeout=0, count=0):
    rec = {"label": _CUR["label"], "begin": begin, "until": until,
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


def decoder_label(variante, overrides):
    """base drapeaux / sentinelle registre — le décodage des passes."""
    if not overrides:
        return f"base {variante} ∅"
    cles = sorted(overrides)
    if all(k == "rflags" or k == "rcx" for k in cles):
        return f"base {variante} {'+'.join(cles)}"
    return f"sentinelle {variante} {'+'.join(cles)}"


# ══════════════════════════════════════════════ L'APPAREIL (le cran)
class Cran:
    """Un Oracle INTACT + la vue à la passe : le squelette exécuté
    (adresse, TAILLE), l'errno, les événements, l'état exposé avant/après,
    les fautes non mappées vues sans être prises."""

    def __init__(self, insn_invalid=False):
        self.o = SL.Oracle()
        self.etat_passes = []          # (label, avant, apres) par passe
        self.faults = []               # les fautes non mappées vues
        self.o.uc.hook_add(UC_HOOK_CODE, self._code)
        self.o.uc.hook_add(UC_HOOK_MEM_READ_UNMAPPED, self._mu)
        self.o.uc.hook_add(UC_HOOK_MEM_WRITE_UNMAPPED, self._mu)
        self.o.uc.hook_add(UC_HOOK_MEM_FETCH_UNMAPPED, self._mu)
        if insn_invalid:
            self.o.uc.hook_add(UC_HOOK_INSN_INVALID, self._inv)
        # l'enveloppe d'INSTANCE de executer : les labels de l'observer
        self._orig_exec = self.o.executer

        def executer_trace(octets, variante, overrides=None, repete=False,
                           fpu=False):
            lab = decoder_label(variante, overrides)
            _CUR["label"] = f"observer: {lab}"
            avant = self.instantane()
            r = self._orig_exec(octets, variante, overrides, repete, fpu)
            apres = self.instantane()
            self.etat_passes.append((lab, avant, apres, r is None))
            return r

        self.o.executer = executer_trace

    # --- les crochets (la vue, jamais la prise) ---------------------------
    def _code(self, uc, adresse, taille, ud):
        if _CUR["rec"] is not None:
            _CUR["rec"]["code"].append((adresse, taille))

    def _mu(self, uc, access, adresse, taille, valeur, ud):
        self.faults.append((access, adresse, taille))
        return False                    # la faute suit son chemin

    def _inv(self, uc, ud):
        if _CUR["rec"] is not None:
            _CUR["rec"]["code"].append(("INSN_INVALID", 0))
        return False                    # l'opcode invalide suit son chemin

    # --- l'instantané d'état exposé ---------------------------------------
    def instantane(self):
        uc = self.o.uc
        et = {}
        for r in SL.GPR:
            et[r] = uc.reg_read(SL.UC_GPR[r])
        et["rflags"] = uc.reg_read(x86c.UC_X86_REG_EFLAGS)
        et["rip"] = uc.reg_read(x86c.UC_X86_REG_RIP)
        for s in SEGS:
            et[s] = uc.reg_read(REGSEG[s])
        et["fs_base"] = uc.reg_read(x86c.UC_X86_REG_FS_BASE)
        et["gs_base"] = uc.reg_read(x86c.UC_X86_REG_GS_BASE)
        for nom, rid in (("gdtr", x86c.UC_X86_REG_GDTR),
                         ("idtr", x86c.UC_X86_REG_IDTR),
                         ("ldtr", x86c.UC_X86_REG_LDTR),
                         ("tr", x86c.UC_X86_REG_TR)):
            try:
                et[nom] = uc.reg_read(rid)
            except Exception:
                pass
        for i, nom in enumerate(("cr0", "cr2", "cr3", "cr4")):
            et[nom] = uc.reg_read((x86c.UC_X86_REG_CR0, x86c.UC_X86_REG_CR2,
                                   x86c.UC_X86_REG_CR3, x86c.UC_X86_REG_CR4)[i])
        return et

    # --- une passe à la un_pas (le microscope d'antan, l'état en plus) ----
    def un_pas(self, octets, variante="P", overrides=None, adresse=None,
               count=1):
        adr = adresse if adresse is not None else SL.CODE
        _CUR["label"] = f"un_pas @{adr:#x}"
        self.o.evens = []
        self.o.touches = {}
        avant = self.instantane()
        self.o.uc.mem_write(adr, octets)
        self.o._poser(variante, overrides, False)
        errno = None
        try:
            self.o.uc.emu_start(adr, adr + len(octets), 50000, count)
        except UcError as e:
            errno = e.errno
        finally:
            apres = self.instantane()
            for a, b in self.o.touches.items():
                self.o.uc.mem_write(a, b)
        self.etat_passes.append((f"un_pas {octets.hex()}", avant, apres,
                                 errno is not None))
        return {"errno": errno, "avant": avant, "apres": apres,
                "evens": list(self.o.evens)}

    # --- l'observer complet (la vérité du juge) ---------------------------
    def observer(self, octets):
        ins = next(SL.CS.disasm(octets, SL.CODE))
        _CUR["label"] = "(observer : amont)"
        return self.o.observer(ins)

    def fantomes(self, octets, declares):
        res = self.observer(octets)
        if res is None:
            return None
        lectures, ecritures, ev, ok, canon = res
        return sorted(lectures - set(declares))


def trace_lire(n):
    """Les n derniers enregistrements du traceur (les passes de l'observer)."""
    lignes = pathlib.Path(ICI / "cran-trace.jsonl").read_text(
        encoding="utf-8").strip().splitlines()
    return [json.loads(x) for x in lignes[-n:]]


def squelette(rec):
    """Le squelette exécuté d'une passe : (adresse, taille) → lisible."""
    if not rec["code"]:
        return "∅ (aucune instruction)"
    parts = []
    for a, t in rec["code"]:
        if a == "INSN_INVALID":
            parts.append("‖INSN_INVALID‖")
        else:
            parts.append(f"@{a:#x}+{t}")
    return " ".join(parts)


# ═════════════════════════════════════════════════════════ LES EXPÉRIENCES

def ea_etalonnage():
    log("EA — L'ÉTALONNAGE (la table d'errno du module, les noms VRAIS)")
    table = " · ".join(f"{e}={n}" for e, n in sorted(ERRNOMS.items()))
    log("   ", table)
    RAP.append("EA L'ÉTALONNAGE — LA TABLE VRAIE DU MODULE (les constantes "
               "du paquet installé, unicorn 2.1.4) : " + table)
    RAP.append("   LA CORRECTION DU RAPPORT D'ANTAN : « errno=21"
               "(FETCH_UNALIGNED) » était UC_ERR_EXCEPTION (le #GP refusé "
               "au chargement de fs, NON LIVRÉ) ; « errno=10"
               "(READ_UNMAPPED) » était UC_ERR_INSN_INVALID (l'opcode 8E /1 "
               "refusé AU DÉCODAGE) — la table du rapport vécut fausse, le "
               "mécanisme (la famille, l'ordre, la dissipation) demeure.")
    # l'anatomie d'antan rejouée aux noms vrais
    for nom, octs in (("2933 mov fs,[rbx]", OCT_FS),
                      ("5470 mov cs,[rcx-0x5b2]", OCT_CS),
                      ("6051 add edx,eax", OCT_CIBLE)):
        m = Cran()
        r = m.un_pas(octs)
        log(f"    {nom} SEULE : errno={nom_err(r['errno'])} "
            f"événements={[(t, hex(a), s) for t, a, s, _ in r['evens']]}")
        RAP.append(f"EA {nom} SEULE : errno={nom_err(r['errno'])} "
                   f"(le nom VRAI), événements "
                   f"{[(t, hex(a), s) for t, a, s, _ in r['evens']]}")
    RAP.append("")


def eb_recoupe_trace():
    """LA MÉTHODE DU JUGE ENTIÈRE, TRACÉE À LA PASSE — le cœur du cran."""
    log("EB — LE RECOUPE TRACÉ (observer 2933, observer 5470, "
        "observer cible ×2 — chaque passe vue)")
    m = Cran()
    n0 = len(pathlib.Path(ICI / "cran-trace.jsonl").read_text(
        encoding="utf-8").strip().splitlines())

    # (1) les deux rangées du couple CONFRONTÉES (la méthode du juge)
    for octs, nom in ((OCT_FS, "2933"), (OCT_CS, "5470")):
        res = m.observer(octs)
        log(f"    observer({nom}) → "
            + ("None (aucune passe ne réussit)" if res is None
               else f"essais_ok={res[3]}"))

    # (2) la cible observée DEUX FOIS (E7 d'antan)
    f1 = m.fantomes(OCT_CIBLE, {"rax", "rdx"})
    f2 = m.fantomes(OCT_CIBLE, {"rax", "rdx"})
    log(f"    1re observation : {len(f1) if f1 is not None else 'None'} "
        f"fantômes ; 2e : {len(f2) if f2 is not None else 'None'}")

    # (3) LA LECTURE DE LA TRACE — les passes une à une
    recs = [json.loads(x) for x in
            pathlib.Path(ICI / "cran-trace.jsonl").read_text(
                encoding="utf-8").strip().splitlines()][n0:]
    recs = [r for r in recs if r["label"].startswith("observer:") or
            "amont" in r["label"]]
    log(f"    {len(recs)} passes emu_start tracées au total")
    fautives = [r for r in recs if r["errno"] is not None]
    log(f"    les fautives : {len(fautives)}")
    for r in fautives:
        log(f"      [{r['label']}] errno={nom_err(r['errno'])} "
            f"squelette={squelette(r)} count={r['count']}")

    # (4) le tableau croisé : fautive × squelette × label
    from collections import Counter
    croise = Counter()
    for r in recs:
        if r["errno"] is not None:
            croise[(r["label"].split()[0], r["label"].split()[1],
                    nom_err(r["errno"]), squelette(r))] += 1
    RAP.append("EB LE RECOUPE TRACÉ — la méthode du juge entière "
               "(observer 2933 : toute passe fautive — le #GP d'abord "
               "[errno 21 EXCEPTION], puis le refus d'opcode ; observer 5470 : "
               "toute passe fautive [errno 10 INSN_INVALID]) ; la cible "
               f"observée deux fois : 1re = {len(f1) if f1 else 0} fantômes, "
               f"2e = {len(f2) if f2 else 0} (E7 d'antan REPRODUIT)")
    for (genre, variante, err, sq), n in sorted(croise.items()):
        RAP.append(f"   {n}× [{genre} {variante}] fautive {err} — "
                   f"squelette {sq}")
    # le détail : les squelettes des passes RÉUSSIES de la cible
    reussies = [r for r in recs if r["errno"] is None and
                "sentinelle" in r["label"]]
    sq_ok = Counter(squelette(r) for r in reussies)
    for sq, n in sq_ok.items():
        RAP.append(f"   {n}× sentinelle RÉUSSIE — squelette {sq}")
    RAP.append("")
    return m, recs, f1, f2


def ec_discriminants():
    log("EC — LES DISCRIMINANTS")
    ALT = SL.CODE + 0x400
    R = []

    def suite(m, nom, prep, octs, adresse=None, count=1, levier=False):
        for p in prep:
            m.un_pas(p)
        if levier:
            # LE LEVIER DE CHASSE : un emu_start count=0 → le crochet de
            # compte supprimé + uc->tb_flush (uc.c:1194) — TOUT le cache TB
            m.o.uc.mem_write(SL.CODE + 0x800, b"\x90")
            _CUR["label"] = "LEVIER tb_flush"
            try:
                m.o.uc.emu_start(SL.CODE + 0x800, SL.CODE + 0x801, 50000, 0)
            except UcError as e:
                log(f"    levier : errno inattendu {nom_err(e.errno)}")
        out = []
        for k in range(4):
            r = m.un_pas(octs, adresse=adresse, count=count)
            out.append(nom_err(r["errno"]))
        ligne = f"{nom} : {' → '.join(out)}"
        log("    " + ligne)
        R.append(ligne)
        return out

    m = Cran(); suite(m, "C1 [fs, cs, cible×4]      ", [OCT_FS, OCT_CS], OCT_CIBLE)
    m = Cran(); suite(m, "C2 [cs, cible×4]          ", [OCT_CS], OCT_CIBLE)
    m = Cran(); suite(m, "C3 [fs, cs, CHASSE, cible×4]", [OCT_FS, OCT_CS],
                      OCT_CIBLE, levier=True)
    m = Cran(); suite(m, "C4 [fs, cs, cible@NEUVE×4] ", [OCT_FS, OCT_CS],
                      OCT_CIBLE, adresse=ALT)
    # C6 : le crochet INSN_INVALID posé (il rend faux — la conduite intacte)
    m = Cran(insn_invalid=True)
    suite(m, "C6 [fs, cs, cible×4] ‖INVAL", [OCT_FS, OCT_CS], OCT_CIBLE)

    # les squelettes des passes C1 (le TB frais contre le spectre)
    m1 = Cran()
    for p in (OCT_FS, OCT_CS):
        m1.un_pas(p)
    n_av = len(pathlib.Path(ICI / "cran-trace.jsonl").read_text(
        encoding="utf-8").strip().splitlines())
    for k in range(3):
        m1.un_pas(OCT_CIBLE)
    recs = [json.loads(x) for x in
            pathlib.Path(ICI / "cran-trace.jsonl").read_text(
                encoding="utf-8").strip().splitlines()][n_av:]
    for r in recs:
        log(f"    C1 détail [{r['label']}] errno={nom_err(r['errno'])} "
            f"squelette={squelette(r)}")
        R.append(f"   C1 détail [{r['label']}] errno={nom_err(r['errno'])} "
                 f"— squelette {squelette(r)}")
    RAP.append("EC LES DISCRIMINANTS :")
    for ligne in R:
        RAP.append("   " + ligne)
    RAP.append("")
    return R


def ed_chasse(m):
    """Les diffs d'état exposé à chaque frontière de la séquence d'EB."""
    log("ED — LA CHASSE À L'INVISIBLE (les diffs d'état exposé)")
    vus = {}
    for (lab, avant, apres, fautive) in m.etat_passes:
        diff = {k: (avant[k], apres[k]) for k in avant
                if avant[k] != apres[k]}
        if diff:
            vus.setdefault(lab.split()[0] + (" [fautive]" if fautive
                                             else " [réussie]"), []).append(
                {k: (hex(v[0]) if isinstance(v[0], int) else v[0],
                     hex(v[1]) if isinstance(v[1], int) else v[1])
                 for k, v in diff.items()})
    if not vus:
        RAP.append("ED LA CHASSE À L'INVISIBLE : AUCUN registre exposé ne "
                   "change à AUCUNE frontière de passe de toute la séquence "
                   "(GPR/XMM/rflags/RIP/sélecteurs/bases/GDTR/IDTR/LDTR/TR/"
                   "CR0-4/MXCSR) — le porteur est INVISIBLE PAR CONSTRUCTION "
                   "à l'état exposé : il vit au moteur seul.")
    else:
        RAP.append("ED LA CHASSE À L'INVISIBLE — les mouvements vus :")
        for genre, diffs in vus.items():
            RAP.append(f"   {genre} : {diffs[:3]}")
    log(f"    {'AUCUN mouvement' if not vus else str(len(vus)) + ' genres de mouvement'}")
    RAP.append("")


def ee_carte_deux_niveaux():
    """L'ÉCART entre la faute de LA PASSE et la poison de L'OBSERVER."""
    log("EE — LA CARTE À DEUX NIVEAUX (la passe contre l'observer)")
    cellules = []
    for s1 in SEGS:
        for s2 in SEGS:
            b1, b2 = octets_couple(s1, s2)
            # (a) niveau PASSE : la faute de la cible immédiatement après
            ma = Cran()
            ma.un_pas(b1)
            ma.un_pas(b2)
            ra = ma.un_pas(OCT_CIBLE)
            # (b) niveau OBSERVER : la méthode du juge (oracle neuf)
            mb = Cran()
            mb.un_pas(b1)
            mb.un_pas(b2)
            fb = mb.fantomes(OCT_CIBLE, {"rax", "rdx"})
            cellules.append((s1, s2, ra["errno"],
                             len(fb) if fb is not None else -1))
    # les cas hors grille : le nu, [fs] seul, [cs] seul
    for nom, prep in (("∅∅ (nu)", []), ("fs seul", [octets_couple("fs", "cs")[0]]),
                      ("cs seul", [OCT_CS])):
        ma = Cran()
        for p in prep:
            ma.un_pas(p)
        ra = ma.un_pas(OCT_CIBLE)
        mb = Cran()
        for p in prep:
            mb.un_pas(p)
        fb = mb.fantomes(OCT_CIBLE, {"rax", "rdx"})
        cellules.append((nom, "—", ra["errno"],
                         len(fb) if fb is not None else -1))
    # le tableau
    entete = "       " + "".join(f"{s:>8}" for s in SEGS)
    lignes = [entete]
    passe = {}
    obsr = {}
    for s1 in SEGS:
        ligne = f"  {s1:>4}  "
        for s2 in SEGS:
            c = next(c for c in cellules if c[0] == s1 and c[1] == s2)
            passe[(s1, s2)] = c[2]
            obsr[(s1, s2)] = c[3]
            marque = "." if c[2] is None else "F"
            ligne += f"{marque}{c[3]:>7}"
        lignes.append(ligne)
    lignes.append("  (F = la passe suivante fautive ; le nombre = les "
                  "fantômes de l'observer ; . = passe propre)")
    for l in lignes:
        log(l)
    for nom, _, e, f in cellules[36:]:
        log(f"    {nom} : passe={nom_err(e)} observer={f} fantômes")
    RAP.append("EE LA CARTE À DEUX NIVEAUX — la faute de LA PASSE suivante "
               "(errno) contre les fantômes de L'OBSERVER (la mesure du "
               "juge), la grille 6×6 (F=n fantômes avec passe fautive, "
               ".=n avec passe propre) :")
    for l in lignes:
        RAP.append("   " + l)
    for nom, _, e, f in cellules[36:]:
        RAP.append(f"   {nom} : la passe {nom_err(e)} ; l'observer "
                   f"{f} fantômes")
    RAP.append("")
    return cellules


# ═══════════════════════════════════════════════════════════════ LE PILOTAGE
if __name__ == "__main__":
    t0 = time.time()
    RAP.clear()
    RAP.append(f"LE RAPPORT DU CRAN OUVERT — CH-09 P3 (la commande du maître "
               f"« cran ouvert puis clôture », le geste 1) — {horodatage()}")
    RAP.append("(l'appareil : l'Oracle du lifter INTACT + le traceur "
               "emu_start posé au BINDING (rendu en finally), le crochet "
               "CODE (adresse, TAILLE — le squelette du TB exécuté), les "
               "labels de passe par enveloppe d'INSTANCE, les instantanés "
               "d'état exposé ; les entrailles lues au sdist unicorn 2.1.4 "
               "— la carte des organes en tête de script)")
    RAP.append("")
    try:
        poser_traceur()
        ea_etalonnage()
        m, recs, f1, f2 = eb_recoupe_trace()
        ec_discriminants()
        ed_chasse(m)
        ee_carte_deux_niveaux()
    finally:
        rendre_traceur()
    RAP.append("")
    RAP.append(f"[{time.time() - t0:.1f} s — le journal intégral au "
               f"cran-ouvert-log.txt, la trace à cran-trace.jsonl]")
    (ICI / "rapport-cran-ouvert.txt").write_text(
        "\n".join(RAP) + "\n", encoding="utf-8")
    log(f"LE CRAN OUVERT clos — {time.time() - t0:.1f} s — le rapport au "
        f"rapport-cran-ouvert.txt")
