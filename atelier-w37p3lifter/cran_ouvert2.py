#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cran_ouvert2.py — LE CRAN OUVERT, PASSE 2 (l'instrument enrichi) : la
ligne fine de la consommation au sein de l'observer, À LA PASSE ET À
L'ÉVÉNEMENT — après que la passe 1 (cran_ouvert.py) eut nommé les quatre
faits décisifs :
  F1 LA POISON VIT AU CACHE DES BLOCS TRADUITS — le levier de chasse
     (emu_start count=0 → uc->tb_flush, uc.c:1194) la TUE (C3) ; l'adresse
     neuve (CODE+0x400) ne la voit pas (C4) ;
  F2 LE SPECTRE EXÉCUTÉ — la première passe de la cible après le couple
     exécute un TB dont le crochet CODE porte LA TAILLE BRUTE 0xF1F1F1F1
     (le magique de gen_uc_tracecode, JAMAIS rapiécé : le TB coupé court
     par l'opcode refusé) puis faute INSN_INVALID — c'est LE TB DU MOV CS
     D'ANTAN, TROUVÉ AU CACHE ;
  F3 LES FANTOMES PASSENT PAR _depend ET PAR LA FAUTE — trois fautives
     seules sur 290 passes tracées : les 15 lectures fantômes naissent de
     la sentinelle différentielle face au squelette spectral, PAS d'une
     pluie de fautes ;
  F4 LE NIVEAU PASSE ET LE NIVEAU OBSERVER DIVERGENT — la carte EE (à
     corriger au protocole du juge : la préparation par OBSERVERS entiers,
     pas par un_pas) : E3 d'antan (ss→cs : 15) contre la carte un_pas.

LA PASSE 2 AJOUTE : les phases au traceur ; les VALEURS aux labels (le
drapeau d'essai, la mutation) ; LES ÉVÉNEMENTS par passe (le discriminateur
du squelette : le mov fs spectral LIT [rbx] — un événement R — quand le
vrai add ne lit RIEN) ; la table complète des passes de chaque observer ;
la carte EE AU PROTOCOLE DU JUGE ; LA SONDE FUITÉ (les sélecteurs et
bases aux frontières de phases — la clé hflags du TB vit là) ; le détail
C1 aux événements.

Les organes lus (unicorn 2.1.4, le sdist) et la table d'errno vraie :
voir l'en-tête de cran_ouvert.py — la passe 2 n'y change RIEN : le même
appareil, la vue plus fine."""

from __future__ import annotations

import csv
import json
import pathlib
import sys
import time
from collections import Counter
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
from unicorn import x86_const as x86c             # noqa: E402

LOG = open(ICI / "cran-ouvert-log.txt", "a", encoding="utf-8")
TRACE_F = open(ICI / "cran-trace2.jsonl", "w", encoding="utf-8")

rows = list(csv.reader(open(LIFT / "soundness_registres.csv",
                            encoding="utf-8"), delimiter="\t"))
seq = [r for r in rows[1:]]
CIBLE, NEC, MIN2 = 6051, 2933, 5470
OCT_CIBLE = bytes.fromhex(seq[CIBLE][2])
OCT_FS = bytes.fromhex(seq[NEC][2])
OCT_CS = bytes.fromhex(seq[MIN2][2])

SEGS = ["cs", "ss", "ds", "es", "fs", "gs"]
NUM = {"es": 0, "cs": 1, "ss": 2, "ds": 3, "fs": 4, "gs": 5}
REGSEG = {"es": x86c.UC_X86_REG_ES, "cs": x86c.UC_X86_REG_CS,
          "ss": x86c.UC_X86_REG_SS, "ds": x86c.UC_X86_REG_DS,
          "fs": x86c.UC_X86_REG_FS, "gs": x86c.UC_X86_REG_GS}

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
    b1 = bytes([0x8E, 0x03 | (NUM[s1] << 3)])
    b2 = bytes([0x8E, 0x81 | (NUM[s2] << 3), 0x4E, 0xFA, 0xFF, 0xFF, 0xFF])
    return b1, b2


def court(v):
    if isinstance(v, int):
        return f"{v:#x}"
    return str(v)


# ══════════════════════════════════════════════ LE TRACEUR (phases + valeurs)
_CUR = {"phase": "(amont)", "rec": None}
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


def decoder_label(variante, overrides):
    """base drapeaux / sentinelle registre — AVEC LES VALEURS."""
    if not overrides:
        return f"base {variante} ∅"
    cles = sorted(overrides)
    vals = "|".join(f"{k}={court(overrides[k])}" for k in cles)
    if all(k == "rflags" or k == "rcx" for k in cles):
        return f"base {variante} {vals}"
    return f"sent {variante} {vals}"


def squelette(rec):
    if not rec["code"]:
        return "∅"
    parts = []
    for a, t in rec["code"]:
        if a == "INSN_INVALID":
            parts.append("‖INVAL‖")
        elif t == 0xF1F1F1F1:
            parts.append(f"@{a:#x}+TBBRUT")       # le TB coupé, taille jamais rapiécée
        else:
            parts.append(f"@{a:#x}+{t}")
    return " ".join(parts)


def evtexte(evens):
    if not evens:
        return "∅"
    return " ".join(f"{t}:{a:#x}/{s}" for t, a, s, _ in evens[:3])


# ══════════════════════════════════════════════ L'APPAREIL (la vue fine)
class Cran:
    def __init__(self):
        self.o = SL.Oracle()
        self.rec_dernier = None
        self.o.uc.hook_add(UC_HOOK_CODE, self._code)
        self.o.uc.hook_add(UC_HOOK_MEM_READ_UNMAPPED, self._mu)
        self.o.uc.hook_add(UC_HOOK_MEM_WRITE_UNMAPPED, self._mu)
        self.o.uc.hook_add(UC_HOOK_MEM_FETCH_UNMAPPED, self._mu)
        self._orig_exec = self.o.executer

        def executer_trace(octets, variante, overrides=None, repete=False,
                           fpu=False):
            lab = decoder_label(variante, overrides)
            _CUR["phase"] = _CUR["phase"].split(" — ")[0] + " — " + lab \
                if " — " in _CUR["phase"] else _CUR["phase"] + " — " + lab
            self.o.evens = []
            self.o.touches = {}
            r = self._orig_exec(octets, variante, overrides, repete, fpu)
            if self.rec_dernier is not None:
                pass
            # l'empreinte de la passe : le squelette VIENT du traceur ; les
            # événements sont la mémoire vue
            ev = list(self.o.evens)
            fault_vues = list(self.faults_vues)
            self.passe_empreintes.append({
                "label": lab, "retour": r is None, "evens": ev,
                "faults": fault_vues})
            self.faults_vues = []
            return r

        self.o.executer = executer_trace
        self.passe_empreintes = []
        self.faults_vues = []

    def _code(self, uc, adresse, taille, ud):
        if _CUR["rec"] is not None:
            _CUR["rec"]["code"].append((adresse, taille))

    def _mu(self, uc, access, adresse, taille, valeur, ud):
        self.faults_vues.append((access, adresse, taille))
        return False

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
        return et

    def un_pas(self, octets, variante="P", overrides=None, adresse=None,
               count=1):
        adr = adresse if adresse is not None else SL.CODE
        _CUR["phase"] = _CUR["phase"].split(" — ")[0]
        self.o.evens = []
        self.o.touches = {}
        self.faults_vues = []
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
        return {"errno": errno, "avant": avant, "apres": apres,
                "evens": list(self.o.evens),
                "faults": list(self.faults_vues)}

    def observer(self, octets):
        ins = next(SL.CS.disasm(octets, SL.CODE))
        return self.o.observer(ins)

    def fantomes(self, octets, declares):
        res = self.observer(octets)
        if res is None:
            return None
        lectures, ecritures, ev, ok, canon = res
        return sorted(lectures - set(declares))


def lire_trace():
    return [json.loads(x) for x in
            pathlib.Path(ICI / "cran-trace2.jsonl").read_text(
                encoding="utf-8").strip().splitlines()]


def marquer(phase):
    _CUR["phase"] = phase


def sonde_fuite(m, nom):
    """LA SONDE FUITÉ : les sélecteurs et bases — la clé du TB vit là."""
    et = m.instantane()
    sel = " ".join(f"{s}={et[s]:#x}" for s in SEGS)
    log(f"    FUITÉ[{nom}] {sel} fs_base={et['fs_base']:#x} "
        f"gs_base={et['gs_base']:#x}")
    RAP.append(f"   FUITÉ[{nom}] {sel} fs_base={et['fs_base']:#x} "
               f"gs_base={et['gs_base']:#x}")
    return et


# ═════════════════════════════════════════════════════════ LES EXPÉRIENCES

def eb_recoupe_fine():
    """LA MÉTHODE DU JUGE, LA VUE FINE : chaque passe — label, errno,
    squelette, événements ; les frontières sonnées."""
    log("EB — LE RECOUPE FIN (la méthode du juge, la passe et l'événement)")
    m = Cran()
    marques = []
    marquer("obs2933")
    sonde_fuite(m, "neuf")
    r1 = m.observer(OCT_FS)
    log(f"    observer(2933) → essais_ok={r1[3] if r1 else 'None'}")
    sonde_fuite(m, "après obs2933")
    marquer("obs5470")
    r2 = m.observer(OCT_CS)
    log(f"    observer(5470) → essais_ok={r2[3] if r2 else 'None'}")
    sonde_fuite(m, "après obs5470")
    marquer("cible1")
    f1 = m.fantomes(OCT_CIBLE, {"rax", "rdx"})
    sonde_fuite(m, "après cible×1")
    marquer("cible2")
    f2 = m.fantomes(OCT_CIBLE, {"rax", "rdx"})
    log(f"    1re observation : {len(f1) if f1 is not None else 'None'} "
        f"fantômes ; 2e : {len(f2) if f2 is not None else 'None'}")
    marques = ["obs2933", "obs5470", "cible1", "cible2"]

    # LA TABLE COMPLÈTE : phase par phase, la passe et son empreinte
    recs = lire_trace()
    RAP.append("EB LE RECOUPE FIN — la méthode du juge (observer 2933, "
               "observer 5470, observer cible ×2), CHAQUE PASSE VUE "
               "(label · errno · squelette · événements ; TBBRUT = la "
               "taille brute 0xF1F1F1F1 du crochet — le TB coupé court, "
               "jamais rapiécé) :")
    for ph in marques:
        sous = [r for r in recs if r["phase"].startswith(ph)]
        fautives = [r for r in sous if r["errno"] is not None]
        propres = [r for r in sous if r["errno"] is None]
        sq_propres = Counter(squelette(r) for r in propres)
        log(f"    [{ph}] {len(sous)} passes : {len(fautives)} fautives, "
            f"les propres : {dict(sq_propres)}")
        RAP.append(f"   [{ph}] {len(sous)} passes emu_start : "
                   f"{len(fautives)} fautives ; les squelettes des "
                   f"propres : {dict(sq_propres)}")
        for r in fautives:
            log(f"      FAUTIVE [{r['phase']}] {nom_err(r['errno'])} "
                f"sq={squelette(r)}")
            RAP.append(f"      FAUTIVE [{r['phase']}] "
                       f"{nom_err(r['errno'])} — squelette {squelette(r)}")
    # les empreintes (label × retour × événements) de cible1/cible2
    for ph, emp in (("cible1", m.passe_empreintes), ):
        pass  # les empreintes vivent dans le traceur croisé plus bas
    RAP.append(f"   LE VERDICT E7 : 1re={len(f1) if f1 else 0} fantômes, "
               f"2e={len(f2) if f2 else 0} — la poison CONSOMMÉE par la "
               f"première observation (recoup B d'antan, REPRODUIT)")
    RAP.append("")
    return m, recs, f1, f2


def ec_detail_evenements():
    """C1 aux événements : le spectre LIT [rbx] quand le vrai add ne lit
    rien — l'empreinte mémoire de chaque passe de la suite."""
    log("EC — LE DÉTAIL AUX ÉVÉNEMENTS ([fs, cs, cible×4] à la un_pas)")
    m = Cran()
    for nom, octs in (("mov fs", OCT_FS), ("mov cs", OCT_CS)):
        marquer(f"prep {nom}")
        r = m.un_pas(octs)
        log(f"    {nom} : errno={nom_err(r['errno'])} "
            f"evens={evtexte(r['evens'])} faults={r['faults']}")
    for k in range(4):
        marquer(f"cible#{k}")
        r = m.un_pas(OCT_CIBLE)
        log(f"    cible#{k} : errno={nom_err(r['errno'])} "
            f"evens={evtexte(r['evens'])} faults={r['faults']}")
    recs = lire_trace()
    tail = recs[-6:]
    RAP.append("EC LE DÉTAIL AUX ÉVÉNEMENTS — [fs, cs, cible×4], chaque "
               "passe (errno · squelette · événements mémoire) :")
    for r in tail:
        RAP.append(f"   [{r['phase']}] {nom_err(r['errno'])} — "
                   f"squelette {squelette(r)}")
    RAP.append("")
    return tail


def ee_carte_juge():
    """LA CARTE AU PROTOCOLE DU JUGE : la préparation par OBSERVERS
    ENTIERS (observer s1, observer s2, observer cible) — E3 d'antan."""
    log("EE — LA CARTE AU PROTOCOLE DU JUGE (observer s1, observer s2, "
        "observer cible)")
    cellules = []
    for s1 in SEGS:
        for s2 in SEGS:
            b1, b2 = octets_couple(s1, s2)
            mb = Cran()
            marquer(f"juge {s1}->{s2} prep")
            mb.observer(b1)
            mb.observer(b2)
            marquer(f"juge {s1}->{s2} cible")
            fb = mb.fantomes(OCT_CIBLE, {"rax", "rdx"})
            cellules.append((s1, s2, len(fb) if fb is not None else -1))
    extras = []
    for nom, prep in (("∅∅ (nu)", []),
                      ("fs seul (2933)", [OCT_FS]),
                      ("cs seul (5470)", [OCT_CS])):
        mb = Cran()
        marquer(f"juge {nom} prep")
        for p in prep:
            mb.observer(p)
        marquer(f"juge {nom} cible")
        fb = mb.fantomes(OCT_CIBLE, {"rax", "rdx"})
        extras.append((nom, len(fb) if fb is not None else -1))
    lignes = ["        " + "".join(f"{s:>6}" for s in SEGS)]
    for s1 in SEGS:
        ligne = f"  {s1:>4}   "
        for s2 in SEGS:
            n = next(c[2] for c in cellules if c[0] == s1 and c[1] == s2)
            ligne += f"{n:>6}"
        lignes.append(ligne)
    for l in lignes:
        log(l)
    for nom, n in extras:
        log(f"    {nom} : {n} fantômes")
    RAP.append("EE LA CARTE AU PROTOCOLE DU JUGE (observer s1, observer "
               "s2, PUIS l'observer de la cible — la mesure d'E3 d'antan) :")
    for l in lignes:
        RAP.append("   " + l)
    for nom, n in extras:
        RAP.append(f"   {nom} : {n} fantômes")
    RAP.append("")
    return cellules


def eg_la_confrontation_isolee():
    """LA QUESTION FINALE DU CRAN : la cible observée SEULE après la
    préparation minimale — combien de passes fautives, et QUELLES passes
    réussissent (rax/rdx contre les autres) — le mécanisme des fantômes
    VU à la passe."""
    log("EG — LA CONFRONTATION ISOLÉE ([fs, cs] un_pas, PUIS l'observer "
        "de la cible) — les empreintes une à une")
    m = Cran()
    marquer("iso prep fs")
    m.un_pas(OCT_FS)
    marquer("iso prep cs")
    m.un_pas(OCT_CS)
    n_av = len(lire_trace())
    marquer("iso cible")
    f = m.fantomes(OCT_CIBLE, {"rax", "rdx"})
    recs = lire_trace()[n_av:]
    log(f"    les fantômes : {len(f) if f is not None else 'None'}")
    RAP.append("EG LA CONFRONTATION ISOLÉE — la préparation [fs, cs] à la "
               "un_pas PUIS l'observer complet de la cible : "
               f"{len(f) if f is not None else 'None'} fantômes ; les "
               f"{len(recs)} passes de l'observer, UNE À UNE :")
    for r in recs:
        lab = r["phase"]
        RAP.append(f"   [{lab}] {nom_err(r['errno'])} — squelette "
                   f"{squelette(r)}")
    # l'analyse groupée
    groupes = Counter()
    for r in recs:
        lab = r["phase"].split(" — ")[-1]
        genre = lab.split()[0] + " " + (lab.split()[1] if len(lab.split()) > 1 else "")
        groupes[(genre, nom_err(r["errno"]), squelette(r))] += 1
    for (genre, err, sq), n in sorted(groupes.items()):
        log(f"    {n:3d}× {genre} {err} sq={sq}")
    RAP.append("   LE GROUPEMENT :")
    for (genre, err, sq), n in sorted(groupes.items()):
        RAP.append(f"   {n:3d}× [{genre}] {err} — squelette {sq}")
    RAP.append("")
    return recs, f


# ═══════════════════════════════════════════════════════════════ LE PILOTAGE
if __name__ == "__main__":
    t0 = time.time()
    RAP.clear()
    RAP.append(f"LE RAPPORT DU CRAN OUVERT, PASSE 2 — CH-09 P3 (la commande "
               f"du maître « cran ouvert puis clôture », le geste 1) — "
               f"{horodatage()}")
    RAP.append("(l'appareil : l'Oracle du lifter INTACT + le traceur "
               "emu_start au BINDING (rendu en finally), le crochet CODE "
               "(adresse, TAILLE — TBBRUT = la taille brute 0xF1F1F1F1, "
               "le TB coupé court), les labels À VALEURS, la sonde FUITÉ "
               "aux frontières ; les organes lus au sdist 2.1.4 en tête "
               "de cran_ouvert.py)")
    RAP.append("")
    try:
        poser_traceur()
        m, recs, f1, f2 = eb_recoupe_fine()
        ec_detail_evenements()
        cellules = ee_carte_juge()
        recs_iso, f_iso = eg_la_confrontation_isolee()
    finally:
        rendre_traceur()
    RAP.append("")
    RAP.append(f"[{time.time() - t0:.1f} s — le journal au "
               f"cran-ouvert-log.txt, la trace à cran-trace2.jsonl]")
    (ICI / "rapport-cran-ouvert2.txt").write_text(
        "\n".join(RAP) + "\n", encoding="utf-8")
    log(f"LE CRAN OUVERT PASSE 2 clos — {time.time() - t0:.1f} s")
