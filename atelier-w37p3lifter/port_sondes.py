#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""port_sondes.py — LE PORT DES CINQ SONDES AUX CIBLES ARBITRAIRES + LES
INSTRUMENTS X2/X3 (P3, CH-09, la vague 37 « Débusquage » ; la commande du
maître « a et b » — le geste (a), l'héritage P2 de S03 reçu à la relais-ch08).

LA SOURCE (JAMAIS loupe/audit_msx64.py à la 207 — le piège nommé) : l'atelier
w37p2sondes/ du dépôt — audit_msx64_v2 (le modèle matériel de la guérison
218 : l'entrée ≡ 8, les cadres suivis, les sauts suivis, les appels
internes/externes, les TROIS AXES), sonde_chargeur (C1-C4), sonde_protections
(P1-P4), sonde_volatils (la règle dure syscall + l'inventaire), sonde_etat
(E1/E2). Les RÈGLES sont portées au CONTRAT DE CIBLE près ; la table
ARGS_PILE et le schéma de témoin du noyau P1 sont IMPORTÉS (jamais recopiés).

LA MATIÈRE PREMIÈRE change : au P2 les sondes lisaient LA PIÈCE SCELLÉE
(loupe.exe) et LA NOTATION ; au P3 la cible est ARBITRAIRE — ce que
l'adaptateur ACCEPTE : les octets, la base, LE MODÈLE LEVÉ (les ensembles
déclarés par instruction : lectures/écritures/memops). Le désassemblage
capstone (le même moteur que la campagne) EST la source ; la preuve de
round-trip (R7) vit au build du corpus, pas à l'entrée arbitraire — LE
PÉRIMÈTRE NOMMÉ du port.

LE CONTRAT DE CIBLE — l'extension naturelle du CONTRAT D'ENTRÉE du noyau P1
(atelier-w37p1noyau/noyau_terrain.py, importé pour le schéma de témoin) :
une cible arbitraire ne se lit pas SEULE — elle déclare ses zones (le
layout), son .data initial (X2 : l'image que le lifter livre), ses champs,
ses canaux de témoin (X3 : écran + journal), ses feuilles appelables et ses
plages IAT (C4). CE QUI N'EST PAS DÉCLARÉ N'EXISTE PAS pour les sondes —
et l'absence se NOMME (le refus/périmètre), jamais un silence.

LES CINQ SONDES PORTÉES (une fonction par sonde, des Constats normalisés) :
  sonder_abi         — ALIGNEMENT · ZONE-D'ACCUEIL · ARGUMENTS-PILE (la
                       simulation au modèle matériel de la 218 sur le levé) ;
  sonder_chargeur    — C4 les slots appelés vs déclarés ; C1-C3 au périmètre
                       nommé (l'entrée arbitraire du P3 est l'OCTET, pas le
                       PE — les axes demandent le format) ;
  sonder_protections — P1 W^X · P2 le fetch dans l'EXEC · P3 l'écriture dans
                       le WRITE · P4 l'enveloppe ;
  sonde_volatils     — LA RÈGLE DURE (r11/rcx après syscall : le défaut X4
                       AVANT le terrain) + L'INVENTAIRE (les expositions à
                       travers les feuilles : la surface X4 de la cible) ;
  sonder_etat        — E1 chaque lecture résolue a son écrivain (le bloc,
                       ou l'initialisation déclarée) ; E2 chaque écriture
                       résolue vit dans une zone déclarée.

LES INSTRUMENTS (la frontière de la table différentielle, portée au P3) :
  instrument_x2 — LA LECTURE DE STRUCTURE (D36) : la confrontation des
                  octets initiaux de .data aux champs déclarés du layout ;
  instrument_x3 — LE CANAL DE VÉRITÉ (D37) : l'exigence MÉCANIQUE des deux
                  canaux (écran + journal) au contrat de toute cible.

LES CONSTATS : (sonde, axe, verdict, detail) — le verdict parmi VERT (l'axe
couru, aucun défaut), DÉFAUT (nommé, à l'adresse exacte), PÉRIMÈTRE (l'axe
sans support sur la cible — nommé, jamais un silence, jamais un faux vert),
INVENTAIRE (la surface nommée, pas un défaut)."""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path("/home/z/my-project/depot")
ICI = REPO / "atelier-w37p3lifter"
P2 = REPO / "atelier-w37p2sondes"
P1 = REPO / "atelier-w37p1noyau"
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(P2))
sys.path.insert(0, str(P1))

# LA TABLE DE VÉRITÉ DU DOMAINE (la convention MSDN — importée de l'audit v2,
# JAMAIS recopiée) : les feuilles IAT et leurs arguments au-delà du 4e.
# L'IMPORT EST ISOLÉ : audit_msx64_v2 charge loupe/layout.py sous le nom
# « layout » — un nom que soundness_lifter (le tls13) a déjà pris au moment
# du nôtre ; le module est donc chargé en zone protégée, ARGS_PILE saisi,
# et le référentiel restauré (les deux layouts coexistent, chacun pour
# son domaine — le nôtre, le port, ne casse le lit d'aucun).


def _importer_args_pile():
    import importlib
    garde = sys.modules.pop("layout", None)
    chemin_loupe = str(REPO / "loupe")
    sys.path.insert(0, chemin_loupe)
    try:
        aud = importlib.import_module("audit_msx64_v2")
        return aud.ARGS_PILE
    finally:
        sys.path.remove(chemin_loupe)
        sys.modules.pop("layout", None)
        if garde is not None:
            sys.modules["layout"] = garde


ARGS_PILE = _importer_args_pile()

# LE SCHÉMA DE TÉMOIN DU NOYAU P1 (importé — les cinq motifs du journal).
from noyau_terrain import SchemaTemoin         # noqa: E402

SCHÉMA_DÉFAUT = SchemaTemoin()

VOLATILS_MSX64 = {"rax", "rcx", "rdx", "r8", "r9", "r10", "r11"}


# ═════════════════════════════════════════════════ LE CONTRAT DE CIBLE
@dataclass
class Zone:
    """Une zone mémoire déclarée au contrat : nom, début, taille, droits."""
    nom: str
    debut: int
    taille: int
    write: bool = True          # l'inscriptible (le DEP : jamais exec+write)
    exec_: bool = False         # l'exécutable


@dataclass
class Champ:
    """Un champ du .data initial déclaré au layout de la cible (X2)."""
    nom: str
    offset: int                 # DANS la zone portée par `zone`
    taille: int
    type_: str                  # u8/u32/u64/utf16[N]/… — la taille attendue
    zone: str = ""              # le nom de la zone où vit le champ


@dataclass
class CanalTemoin:
    """Un canal de vérité de la cible (X3) : écran ou journal."""
    genre: str                  # 'ecran' | 'journal'
    zone: str = ""              # le nom de la zone mémoire (l'écran) — le
                                # journal vit au fichier, pas à une zone
    capture: str = ""           # la déclaration de la capture à la clôture


@dataclass
class ContratCible:
    """LE CONTRAT DE CIBLE — ce que la cible arbitraire déclare d'elle-même.

    Rien n'est deviné : les zones, le .data initial, les champs, les canaux,
    les feuilles et les plages IAT viennent de la DÉCLARATION (le contrat du
    domaine pour les cibles du corpus ; la déclaration du branchement pour
    toute cible neuve). L'absence se nomme, jamais un silence."""
    nom: str
    octets: bytes
    base: int
    modele: list                                    # le levé de l'adaptateur
    zones: list = field(default_factory=list)       # les zones déclarées
    data_initial: dict = field(default_factory=dict)  # X2 : zone → l'image
                                                    # initiale que le lifter
                                                    # livre de la zone
    champs_data: list = field(default_factory=list)  # X2 : les champs déclarés
    canaux: dict = field(default_factory=dict)      # X3 : écran + journal
    feuilles: dict = field(default_factory=dict)    # adresse d'appel → nom
    args_pile: dict = field(default_factory=dict)   # feuille → args > 4e
    plages_iat: list = field(default_factory=list)  # (début, fin, nom)
    note_source: str = ""                           # la provenance du contrat

    # -- l'enveloppe du code (la fenêtre mappée par l'adaptateur) -----------
    @property
    def fin_code(self):
        return self.base + len(self.octets)

    def zone_de(self, adresse):
        """La zone déclarée qui contient l'adresse (ou None)."""
        for z in self.zones:
            if z.debut <= adresse < z.debut + z.taille:
                return z
        return None


@dataclass
class Constat:
    sonde: str
    axe: str
    verdict: str            # VERT | DÉFAUT | PÉRIMÈTRE | INVENTAIRE
    detail: str


# ═════════════════════════════ LA SIMULATION (le modèle matériel de la 218)
# Le BFS des voies : (index, rsp_off, rbp_off, consts) — l'entrée du bloc à
# rsp ≡ 8 (mod 16) (l'ABI msx64 : l'adresse de retour poussée par l'appelant
# aligné), les cadres suivis (push/pop, sub/add rsp, mov rbp,rsp · lea
# rsp,[rbp]), les sauts suivis à leur cible ET la chute (les deux voies du
# jcc), les APPELS INTERNES (la cible dans l'enveloppe : poussent 8, suivis
# jusqu'au ret — la voie reprend nette), les APPELS EXTERNES (les axes ABI
# au point d'appel). Les constantes simples se propagent (mov imm, lea
# rip-relatif, xor self, mov reg→reg) — les memops à base résolue reçoivent
# leur adresse effective ; les autres sont nommés (l'inventaire).

PUSH_POP = re.compile(r"^(push|pop)\b")
RE_SUBADD = re.compile(r"^(sub|add)\s+rsp,\s*(0x[0-9a-f]+|\d+)$")
RE_CALLIMM = re.compile(r"^call\s+(0x[0-9a-f]+|\d+)$")
RE_CALLIAT = re.compile(r"^call\s+qword\s+ptr\s+\[rip\s*([+-])\s*(0x[0-9a-f]+|\d+)\]$")
RE_CALLREG = re.compile(r"^call\s+([a-z0-9]+)$")
RE_JMPIMM = re.compile(r"^(jmp|ljmp)\s+(0x[0-9a-f]+|\d+)$")
RE_JCC = re.compile(r"^j[a-z]+\s+(0x[0-9a-f]+|\d+)$")
RE_MOVIMM = re.compile(r"^mov\s+([a-z0-9]+),\s*(0x[0-9a-f]+|\d+)$")
RE_MOVREG = re.compile(r"^mov\s+([a-z0-9]+),\s*([a-z0-9]+)$")
RE_LEARIP = re.compile(r"^lea\s+([a-z0-9]+),\s*\[rip\s*([+-])\s*(0x[0-9a-f]+|\d+)\]$")
RE_XORSELF = re.compile(r"^xor\s+([a-z0-9]+),\s*([a-z0-9]+)$")


def _num(t):
    return int(t, 0 if t.startswith("0x") else 10)


def simuler(contrat):
    """La simulation du bloc : rend (voies, appels, memops_résolus,
    lectures_par_voie). Les voies : liste des états visités ; les appels :
    (adresse_ins, feuille_ou_None, rsp_absolu, allocation, args_pile,
    slot_ou_None, forme) ; les memops résolus : (adresse_ins, typ, adresse,
    taille, base)."""
    mod = contrat.modele
    idx_de_addr = {m["adresse"]: i for i, m in enumerate(mod)}
    appels, memops_res, lectures_reg = [], [], {}
    voies = []                       # (idx, rsp_off, rbp_off, consts, detruits)
    vus = set()                      # (idx, rsp_off) — la coupe des boucles
    pile = [(0, 0, 0, {}, frozenset())]   # l'entrée : rsp ≡ 8, offset 0
    while pile:
        idx, rsp, rbp, consts, detr = pile.pop()
        if idx >= len(mod) or (idx, rsp) in vus:
            continue
        vus.add((idx, rsp))
        m = mod[idx]
        mn, forme, adr = m["mnemonique"], m["forme"], m["adresse"]
        taille_ins = len(m["octets"]) // 2
        voies.append((idx, rsp))
        # ---- les lectures de registres (l'inventaire X4 / la règle dure) ----
        for r in m["lectures"]:
            lectures_reg.setdefault((idx, r), []).append(detr)
        # ---- les memops : la résolution aux constantes près ----------------
        for typ, taille, base, index, disp, scale, _ in m["memops"]:
            if base == "rip":
                eff = adr + taille_ins + disp
                memops_res.append((adr, typ, eff, taille, "rip"))
            elif base in consts and (index is None or index in consts):
                eff = consts[base] + disp
                if index is not None:
                    eff += consts[index] * scale
                memops_res.append((adr, typ, eff, taille, base))
        # ---- les mouvements de pile et de constantes ------------------------
        if mn == "push":
            rsp -= 8
        elif mn == "pop":
            rsp += 8
        elif mn in ("sub", "add") and forme.startswith(("rsp,", "rsp ,")):
            mm = RE_SUBADD.match(f"{mn} {forme}")
            if mm:
                v = _num(mm.group(2))
                rsp += -v if mn == "sub" else v
        elif mn == "mov" and re.match(r"^rbp,\s*rsp$", forme):
            rbp = rsp
        elif mn == "lea" and re.match(r"^rsp,\s*\[rbp", forme):
            mm = re.match(r"^rsp,\s*\[rbp\s*([+-])\s*(0x[0-9a-f]+|\d*)\]$", forme)
            d = _num(mm.group(2)) if mm and mm.group(2) else 0
            if mm and mm.group(1) == "-":
                d = -d
            rsp = rbp + d
        elif mn == "leave":
            rsp, rbp = rbp, 0
        elif mn == "mov":
            mm = RE_MOVIMM.match(f"{mn} {forme}")
            if mm:
                consts = {**consts, mm.group(1): _num(mm.group(2))}
            else:
                mm = RE_MOVREG.match(f"{mn} {forme}")
                if mm and mm.group(2) in consts:
                    consts = {**consts, mm.group(1): consts[mm.group(2)]}
                elif mm:
                    consts = {k: v for k, v in consts.items() if k != mm.group(1)}
        elif mn == "lea":
            mm = RE_LEARIP.match(f"{mn} {forme}")
            if mm:
                d = _num(mm.group(3))
                eff = adr + taille_ins + (d if mm.group(2) == "+" else -d)
                consts = {**consts, mm.group(1): eff}
        elif mn == "xor":
            mm = RE_XORSELF.match(f"{mn} {forme}")
            if mm and mm.group(1) == mm.group(2):
                consts = {**consts, mm.group(1): 0}
        # ---- les appels ------------------------------------------------------
        elif mn == "call":
            mm = RE_CALLIMM.match(f"call {forme}")
            cible = _num(mm.group(1)) if mm else None
            mm2 = RE_CALLIAT.match(f"call {forme}")
            slot = None
            if mm2:
                d = _num(mm2.group(2))
                slot = adr + taille_ins + (d if mm2.group(1) == "+" else -d)
            interne = (cible is not None and contrat.base <= cible < contrat.fin_code
                       and cible in idx_de_addr)
            feuille = None
            if cible is not None and not interne:
                feuille = contrat.feuilles.get(cible)
            elif slot is not None:
                feuille = contrat.feuilles.get(slot)
            if interne:
                # l'appel interne : le sous-programme entré à rsp-8 (l'adresse
                # de retour posée), sa voie suivie à part ; LA REPRISE est une
                # voie PROPRE — l'appel interne net zéro (le call pousse 8,
                # le ret dépile 8 : la guérison de la 218)
                pile.append((idx_de_addr[cible], rsp - 8, rbp, dict(consts),
                             frozenset(detr)))
                # la reprise : les volatils possiblement détruits par le
                # sous-programme (le conservateur honnête — la convention
                # interne du projet : l'appelé ne garantit rien)
                detr = frozenset(VOLATILS_MSX64)
            else:
                ap = contrat.args_pile.get(feuille, 0) if feuille else None
                appels.append({
                    "adresse": adr, "feuille": feuille, "rsp": rsp,
                    "alloc": -rsp, "args_pile": ap, "slot": slot,
                    "forme": forme})
                detr = frozenset(VOLATILS_MSX64)   # l'appel externe détruit
        elif mn == "syscall":
            # LA FAMILLE SYSCALL : r11 (RFLAGS) et rcx (l'adresse de retour
            # utilisateur) détruits PAR L'ABI MÊME — la marque SYSCALL la
            # distingue de la destruction possible de l'appel externe
            detr = frozenset(set(detr) | {"SYSCALL", "rax", "r11", "rcx"})
        elif mn == "ret":
            continue                    # la voie finit (le retour)
        # toute ÉCRITURE de registre réinitialise son état (le volatile
        # réécrit n'est plus détruit) — les lectures de CETTE instruction
        # ont vu l'état d'avant (collectées plus haut)
        if m["ecritures"]:
            detr = frozenset(set(detr) - set(m["ecritures"]))
        # ---- les sauts -------------------------------------------------------
        if RE_JMPIMM.match(f"{mn} {forme}"):
            c = _num(RE_JMPIMM.match(f"{mn} {forme}").group(2))
            if c in idx_de_addr:
                pile.append((idx_de_addr[c], rsp, rbp, dict(consts), detr))
            continue
        mm = RE_JCC.match(f"{mn} {forme}")
        if mm:
            c = _num(mm.group(1))
            if c in idx_de_addr:        # la voie du saut ET la chute
                pile.append((idx_de_addr[c], rsp, rbp, dict(consts), detr))
        pile.append((idx + 1, rsp, rbp, dict(consts), detr))
    return voies, appels, memops_res, lectures_reg


# ═══════════════════════════════════════════ LES CINQ SONDES PORTÉES
def sonder_abi(c: ContratCible):
    """ALIGNEMENT · ZONE-D'ACCUEIL · ARGUMENTS-PILE — la simulation au modèle
    matériel de la 218 (l'entrée ≡ 8, les cadres, les appels internes suivis,
    les deux voies du jcc)."""
    constats = []
    _, appels, _, _ = simuler(c)
    if not appels:
        return [Constat("abi", "ALIGNEMENT/ZDA/ARGS", "PÉRIMÈTRE",
                        f"{c.nom} : aucun appel externe au levé — la sonde "
                        f"est armée, verte par vacuité (la règle de "
                        f"sonde_volatils au domaine loupe)")]
    for a in appels:
        nom = a["feuille"] or "FEUILLE-NON-DÉCLARÉE"
        # (1) L'ALIGNEMENT : rsp ≡ 0 (mod 16) au point d'appel (l'entrée ≡ 8)
        if (8 + a["rsp"]) % 16 != 0:
            constats.append(Constat(
                "abi", "ALIGNEMENT", "DÉFAUT",
                f"{c.nom} : le call {a['forme']} à {a['adresse']:#x} — "
                f"rsp ≡ {(8 + a['rsp']) % 16} (mod 16) au point d'appel : "
                f"le VRAI kernel32/user32 (movaps SSE) peut fautter là où "
                f"le harnais passe (la classe du run 4, loupe-10 .peindre)"))
        # (2) LA ZONE-D'ACCUEIL : l'allocation courante, DURE à zéro
        if a["alloc"] > 0:
            borne = ("NOMMÉE sous 0x28 (l'appelé-déversant écrira dans le "
                     "cadre de l'appelant — LE PÉRIMÈTRE, pas un défaut)"
                     if a["alloc"] < 0x28 else "≥ 0x28")
            constats.append(Constat(
                "abi", "ZONE-D'ACCUEIL", "PÉRIMÈTRE",
                f"{c.nom} : le call à {a['adresse']:#x} — l'allocation "
                f"courante {a['alloc']} o, {borne}"))
        # (3) LES ARGUMENTS PILE : la feuille à args>4e exige [rsp+0x20]+
        if a["args_pile"]:
            # une écriture [rsp+0x20..] précède-t-elle le call ? (le test
            # conservateur : AUCUNE écriture rsp+0x20+ avant l'appel dans
            # le bloc → l'argument part AU HASARD — le défaut certain)
            poses = any(
                typ == "W" and base == "rsp" and disp >= 0x20
                for m in c.modele[:[i for i, mm in enumerate(c.modele)
                                   if mm["adresse"] == a["adresse"]][0]]
                for typ, taille, base, index, disp, scale, _ in m["memops"])
            if not poses:
                constats.append(Constat(
                    "abi", "ARGUMENTS-PILE", "DÉFAUT",
                    f"{c.nom} : le call {nom} à {a['adresse']:#x} — la "
                    f"feuille prend {a['args_pile']} argument(s) au-delà du "
                    f"4e SANS écriture à [rsp+0x20]+ avant l'appel : "
                    f"l'argument part au hasard de la pile (la classe du "
                    f"run 4, loupe-01 R4)"))
    if not constats:
        constats.append(Constat("abi", "ALIGNEMENT/ZDA/ARGS", "VERT",
                                f"{c.nom} : {len(appels)} appel(s) externe(s) "
                                f"— les trois axes courus, aucun défaut"))
    return constats


def sonder_chargeur(c: ContratCible):
    """C4 : chaque slot IAT appelé vit DANS une plage déclarée (le slot hors
    résolution reste NULL au chargement : call 0 — la faille du premier appel
    réseau d'antan). C1-C3 : le périmètre nommé — l'entrée arbitraire du P3
    est l'OCTET, pas le PE (les axes BASERELOC/OFT/séparateurs demandent le
    format ; le port les nomme, il ne les invente pas)."""
    constats = [Constat(
        "chargeur", "C1-C3", "PÉRIMÈTRE",
        f"{c.nom} : l'entrée arbitraire du P3 est l'OCTET (charger_octets), "
        f"pas le PE — les axes C1 BASERELOC · C2 la marche OFT · C3 les "
        f"séparateurs FT demandent le format ; ils se portent au geste "
        f"d'entrée d'un binaire complet (nommé, jamais inventé)")]
    _, appels, _, _ = simuler(c)
    iatcalls = [a for a in appels if a["slot"] is not None]
    if not iatcalls:
        constats.append(Constat(
            "chargeur", "C4", "PÉRIMÈTRE",
            f"{c.nom} : aucun appel IAT au levé — l'axe est armé (le slot "
            f"appelé hors plages déclarées sera nommé)"))
        return constats
    for a in iatcalls:
        dans = any(d <= a["slot"] < f for d, f, _ in c.plages_iat)
        if not dans:
            constats.append(Constat(
                "chargeur", "C4", "DÉFAUT",
                f"{c.nom} : le call {a['forme']} à {a['adresse']:#x} vise le "
                f"slot {a['slot']:#x} HORS toute plage IAT déclarée — le "
                f"chargeur réel y laisse NULL : call 0 au premier appel "
                f"(la faille D35 du premier appel réseau, [OFT-QWORD] run 9)"))
    if not [x for x in constats if x.verdict == "DÉFAUT"]:
        constats.append(Constat(
            "chargeur", "C4", "VERT",
            f"{c.nom} : {len(iatcalls)} appel(s) IAT — chaque slot vit dans "
            f"une plage déclarée ({len(c.plages_iat)} plage(s))"))
    return constats


def sonder_protections(c: ContratCible):
    """P1 W^X (le DEP : aucune zone exec+write) · P2 le fetch dans l'EXEC ·
    P3 l'écriture dans l'inscriptible · P4 l'enveloppe (chaque accès résolu
    vit dans le code ou une zone déclarée — le BSS hors enveloppe du run 2)."""
    constats = []
    for z in c.zones:
        if z.exec_ and z.write:
            constats.append(Constat(
                "protections", "P1", "DÉFAUT",
                f"{c.nom} : la zone {z.nom} [{z.debut:#x}, +{z.taille:#x}) "
                f"déclarée EXEC et WRITE — le DEP permanent x64 refuse "
                f"(la classe X5, D39 : le fetch suivant faute)"))
    if not any(z.exec_ for z in c.zones) and not c.zones:
        pass
    _, _, memops_res, _ = simuler(c)
    # P2 : chaque adresse d'instruction vit dans l'enveloppe exécutable
    hors = [m["adresse"] for m in c.modele
            if not (c.base <= m["adresse"] < c.fin_code)]
    if hors:
        constats.append(Constat(
            "protections", "P2", "DÉFAUT",
            f"{c.nom} : {len(hors)} instruction(s) hors de l'enveloppe "
            f"exécutable [{c.base:#x}, {c.fin_code:#x}) — le fetch fauttera "
            f"(0xC0000005, la mort du run 9)"))
    for adr, typ, eff, taille, base in memops_res:
        z = c.zone_de(eff)
        dans_code = c.base <= eff < c.fin_code
        if typ == "W":
            if z is None and not dans_code:
                constats.append(Constat(
                    "protections", "P4", "DÉFAUT",
                    f"{c.nom} : l'écriture [{base}] à {adr:#x} vise "
                    f"{eff:#x} HORS toute zone déclarée et hors enveloppe — "
                    f"le BSS hors enveloppe du run 2 : la faute au terrain, "
                    f"jamais au labo"))
            elif z is not None and not z.write:
                constats.append(Constat(
                    "protections", "P3", "DÉFAUT",
                    f"{c.nom} : l'écriture [{base}] à {adr:#x} vise "
                    f"{eff:#x} dans {z.nom} NON-INSCRIPTIBLE — l'écriture "
                    f"dans le WRITE refuse"))
        else:
            if z is None and not dans_code:
                constats.append(Constat(
                    "protections", "P4", "DÉFAUT",
                    f"{c.nom} : la lecture [{base}] à {adr:#x} vise "
                    f"{eff:#x} HORS toute zone déclarée — l'enveloppe du "
                    f"run 2 : la référence fauttera au terrain"))
    nonres = sum(1 for m in c.modele for _ in m["memops"]
                 if m["memops"] and _[2] not in ("rip",))
    if not [x for x in constats if x.verdict == "DÉFAUT"]:
        constats.append(Constat(
            "protections", "P1-P4", "VERT",
            f"{c.nom} : les accès résolus ({len(memops_res)}) vivent dans "
            f"le code ou les zones déclarées ({len(c.zones)} zone(s)) ; "
            f"aucune zone W^X violée"))
    return constats


def sonder_volatils(c: ContratCible):
    """LA RÈGLE DURE : la lecture de r11/rcx après un syscall — la
    destruction GARANTIE PAR SPÉCIFICATION (la famille syscall écrit r11
    = RFLAGS et rcx = l'adresse de retour PAR L'ABI MÊME) : le défaut X4
    AVANT le terrain. L'INVENTAIRE : chaque lecture d'un volatile à travers
    un appel externe (la feuille PEUT préserver) : NOMMÉE, jamais un défaut
    — la surface X4 de la cible, site par site."""
    constats = []
    _, _, _, lectures_reg = simuler(c)
    durs, inventaire = [], []
    for (idx, reg), detrs in lectures_reg.items():
        m = c.modele[idx]
        for detr in detrs:
            if reg in ("r11", "rcx") and "SYSCALL" in detr:
                # la destruction GARANTIE PAR SPÉCIFICATION (la famille
                # syscall) — le défaut X4 AVANT le terrain
                durs.append((m["adresse"], reg, m["mnemonique"], m["forme"]))
            elif reg in detr:
                inventaire.append((m["adresse"], reg, m["mnemonique"]))
    for adr, reg, mn, forme in durs:
        constats.append(Constat(
            "volatils", "RÈGLE-DURE", "DÉFAUT",
            f"{c.nom} : {mn} {forme} lit {reg} après un appel de la famille "
            f"SYSCALL à {adr:#x} — la destruction est GARANTIE PAR "
            f"SPÉCIFICATION (r11 = RFLAGS, rcx = l'adresse de retour : la "
            f"classe X4, D38, les dimensions du m2 d'antan écrasées)"))
    for adr, reg, mn in sorted(set(inventaire)):
        constats.append(Constat(
            "volatils", "INVENTAIRE", "INVENTAIRE",
            f"{c.nom} : {mn} à {adr:#x} lit le volatile {reg} à travers un "
            f"appel externe — la survie dépend de la feuille (l'inventaire "
            f"du périmètre, jamais un défaut : la pièce scellée lit r11 à "
            f"travers SetScrollInfo et vit)"))
    if not durs and not inventaire:
        constats.append(Constat(
            "volatils", "RÈGLE-DURE/INVENTAIRE", "PÉRIMÈTRE",
            f"{c.nom} : aucune lecture de volatile à travers un appel au "
            f"levé — la règle est armée, verte par vacuité"))
    elif not durs:
        constats.append(Constat(
            "volatils", "RÈGLE-DURE", "VERT",
            f"{c.nom} : aucune lecture garantie-détruite — {len(set(inventaire))} "
            f"exposition(s) nommée(s) à l'inventaire"))
    return constats


def sonder_etat(c: ContratCible):
    """E1 : chaque lecture résolue hors du code vise une zone déclarée ET a
    son écrivain — une écriture de la cible à la même adresse, OU l'octet
    vit dans l'initialisation déclarée (les champs de data_initial) ; la
    zone LECTURE-SEULE déclarée est LA CONSTANTE DÉCLARÉE (le contrat en
    répond — la génération de la carte, la gouvernance du brancheur : la
    leçon du noyau P1) ; la lecture d'une zone inscriptible sans écrivain
    ni initialisation est L'ÉTAT HÉRITÉ DU NÉANT (le X8, D42 : la section
    critique de l'initialiseur retiré du m2). E2 : chaque écriture résolue
    vit dans une zone déclarée inscriptible — l'écrivain hors contrat est
    l'orchestrateur fantôme."""
    constats = []
    _, _, memops_res, _ = simuler(c)
    lectures = [(adr, eff) for adr, typ, eff, _, _ in memops_res if typ == "R"]
    ecrits = {eff for adr, typ, eff, _, _ in memops_res if typ == "W"}
    for adr, eff in lectures:
        if c.base <= eff < c.fin_code:
            continue                    # le code se lit lui-même
        z = c.zone_de(eff)
        if z is None:
            continue                    # (le P4 de protections le nomme)
        if not z.write:
            continue                    # la constante déclarée — admise
        if eff in ecrits:
            continue                    # l'écrivain vit à la cible
        off = eff - z.debut
        if any(ch.offset <= off < ch.offset + ch.taille
               for ch in c.champs_data if z.nom == ch.zone):
            continue                    # l'initialisation déclarée couvre
        constats.append(Constat(
            "etat", "E1", "DÉFAUT",
            f"{c.nom} : la lecture à {adr:#x} vise {eff:#x} dans {z.nom} "
            f"({z.nom}+{off:#x}) SANS écrivain au levé et hors "
            f"initialisation déclarée — l'état hérité du néant (le X8, "
            f"D42 : l'initialiseur retiré du m2 ; à la cible isolée, la "
            f"lecture suppose l'orchestrateur du domaine — la dépendance "
            f"se déclare au contrat, elle ne se devine pas)"))
    for adr, typ, eff, _, _ in memops_res:
        if typ != "W" or c.base <= eff < c.fin_code:
            continue
        z = c.zone_de(eff)
        if z is None or not z.write:
            ou = ("hors toute zone déclarée — l'écrivain hors contrat "
                  "(l'orchestrateur fantôme du m2)" if z is None else
                  f"dans {z.nom} NON-INSCRIPTIBLE")
            constats.append(Constat(
                "etat", "E2", "DÉFAUT",
                f"{c.nom} : l'écriture à {adr:#x} vise {eff:#x} {ou}"))
    if not [x for x in constats if x.verdict == "DÉFAUT"]:
        constats.append(Constat(
            "etat", "E1/E2", "VERT",
            f"{c.nom} : chaque lecture résolue hors du code a son écrivain "
            f"ou vit dans l'initialisation déclarée ; chaque écriture vit "
            f"au contrat"))
    return constats


# ═════════════════════════════════════════ LES INSTRUMENTS X2/X3
def instrument_x2(c: ContratCible):
    """X2 — LA LECTURE DE STRUCTURE (D36 : « RECT.top lu comme largeur :
    spécification juste, octets faux »). Le lifter livre le .data initial de
    TOUT binaire : l'instrument confronte LES OCTETS INITIAUX de chaque
    zone à SES CHAMPS DÉCLARÉS : X2a l'enveloppe (le champ vit dans
    l'image) · X2b le chevauchement (deux champs au même recouvrement — le
    RECT.top/width de D36) · X2c la cohérence taille/type (la sentinelle à
    +8 contre la TAILLE à +8 : le défaut du run 3 lu comme un écart de
    TYPE)."""
    constats = []
    if not c.champs_data:
        return [Constat("x2", "STRUCTURE", "PÉRIMÈTRE",
                        f"{c.nom} : aucun champ de .data déclaré au contrat "
                        f"— rien à confronter (la cible code seul ; "
                        f"l'instrument est armé, la falsification le prouve)")]
    zones_a_champs = {}
    for ch in c.champs_data:
        zones_a_champs.setdefault(ch.zone, []).append(ch)
    for zn, champs in zones_a_champs.items():
        img = c.data_initial.get(zn, b"")
        n = len(img)
        if n == 0:
            constats.append(Constat(
                "x2", "STRUCTURE", "DÉFAUT",
                f"{c.nom} : {len(champs)} champ(s) déclarés pour {zn} mais "
                f"AUCUN .data initial livré par le contrat — la pièce vit au "
                f"build (la leçon de la table P2 : l'image d'initialisation "
                f"ne se devine pas)"))
            continue
        for ch in champs:
            if ch.offset + ch.taille > n:
                constats.append(Constat(
                    "x2", "ENVELOPPE", "DÉFAUT",
                    f"{c.nom} : le champ {ch.nom} de {zn} @{ch.offset:#x} "
                    f"(+{ch.taille}) DÉBORDE l'image initiale ({n} o) — le "
                    f"[CADRE-NÉ] du run 3 : le champ lu au-delà de ce que le "
                    f"build pose"))
            attendu = {"u8": 1, "u16": 2, "u32": 4, "u64": 8}.get(ch.type_)
            if attendu and ch.taille != attendu:
                constats.append(Constat(
                    "x2", "COHÉRENCE", "DÉFAUT",
                    f"{c.nom} : le champ {ch.nom} de {zn} déclaré {ch.type_} "
                    f"({attendu} o) mais taille {ch.taille} — l'écart de "
                    f"TYPE du run 3 (la sentinelle à +8 lue comme la TAILLE "
                    f"à +8)"))
        tri = sorted(champs, key=lambda ch: (ch.offset, ch.nom))
        for a, b in zip(tri, tri[1:]):
            if a.offset + a.taille > b.offset:
                constats.append(Constat(
                    "x2", "CHEVAUCHEMENT", "DÉFAUT",
                    f"{c.nom} : les champs {a.nom} @{a.offset:#x}+{a.taille} "
                    f"et {b.nom} @{b.offset:#x} de {zn} se chevauchent — le "
                    f"RECT.top lu comme largeur de D36 : spécification "
                    f"juste, octets faux"))
    if not [x for x in constats if x.verdict == "DÉFAUT"]:
        total = sum(len(v) for v in zones_a_champs.values())
        img = sum(len(v) for v in c.data_initial.values())
        constats.append(Constat(
            "x2", "STRUCTURE", "VERT",
            f"{c.nom} : {total} champ(s) confrontés aux images initiales "
            f"({img} o, {len(zones_a_champs)} zone(s)) — l'enveloppe tenue, "
            f"aucun chevauchement, les tailles cohérentes aux types"))
    return constats


def instrument_x3(c: ContratCible):
    """X3 — LE CANAL DE VÉRITÉ (D37 : « le jumeau silencieux : le journal
    fichier vivait, l'écran restait vide — le défaut vivait dans la
    spécification elle-même »). L'instrument EXIGE MÉCANIQUEMENT les DEUX
    canaux au contrat de TOUTE cible : le canal journal (le schéma de témoin
    du noyau P1 : les cinq motifs) et le canal écran (la zone déclarée + la
    capture à la clôture). Le canal absent = REFUS NOMMÉ CANAL-ABSENT —
    jamais une admission silencieuse du jumeau muet."""
    constats = []
    j = c.canaux.get("journal")
    e = c.canaux.get("ecran")
    if j is None:
        constats.append(Constat(
            "x3", "CANAL-ABSENT", "DÉFAUT",
            f"{c.nom} : le canal JOURNAL non déclaré au contrat — la cible "
            f"entre au refus nommé : sans journal, la preuve n'existe pas "
            f"(la lecture asymétrique du noyau P1 n'a rien à lire)"))
    else:
        motifs = [j.get("entete"), j.get("ligne_empreinte"),
                  j.get("ligne_echec"), j.get("ligne_verdict_vert"),
                  j.get("ligne_sonde")]
        manquants = [n for n, m in zip(
            ["entête", "empreinte", "échec", "verdict", "sonde"], motifs)
            if not m]
        if manquants:
            constats.append(Constat(
                "x3", "CANAL-INCOMPLET", "DÉFAUT",
                f"{c.nom} : le canal journal déclaré SANS ses motifs "
                f"({', '.join(manquants)}) — le schéma de témoin du noyau "
                f"P1 exige les cinq (l'entête, l'empreinte, l'échec nommé, "
                f"le verdict, la sonde)"))
        else:
            constats.append(Constat(
                "x3", "CANAL-JOURNAL", "VERT",
                f"{c.nom} : le canal journal déclaré au schéma complet du "
                f"noyau P1 (les cinq motifs)"))
    if e is None:
        constats.append(Constat(
            "x3", "CANAL-ABSENT", "DÉFAUT",
            f"{c.nom} : le canal ÉCRAN non déclaré au contrat — le jumeau "
            f"silencieux de D37 : le journal vivrait, l'écran resterait "
            f"vide ; le défaut vivait dans la spécification elle-même, "
            f"l'instrument l'exige AVANT le terrain"))
    else:
        zones_ok = any(z.nom == e.get("zone") for z in c.zones)
        if not zones_ok:
            constats.append(Constat(
                "x3", "CANAL-INCOMPLET", "DÉFAUT",
                f"{c.nom} : le canal écran déclaré sans zone mémoire au "
                f"contrat ({e.get('zone')!r}) — la capture vitrine exige "
                f"sa zone déclarée"))
        elif not e.get("capture"):
            constats.append(Constat(
                "x3", "CANAL-INCOMPLET", "DÉFAUT",
                f"{c.nom} : le canal écran déclaré sans la CAPTURE à la "
                f"clôture — le témoin vitrine se déclare, il ne se devine "
                f"pas"))
        else:
            constats.append(Constat(
                "x3", "CANAL-ÉCRAN", "VERT",
                f"{c.nom} : le canal écran déclaré (la zone "
                f"{e.get('zone')}, la capture « {e.get('capture')} »)"))
    return constats


# ═════════════════════════════════════ LE VERDICT DU PORT (une cible)
LES_SONDES = [("abi", sonder_abi), ("chargeur", sonder_chargeur),
              ("protections", sonder_protections), ("volatils", sonder_volatils),
              ("etat", sonder_etat), ("x2", instrument_x2),
              ("x3", instrument_x3)]


def sonder_cible(c: ContratCible):
    """Les sept instruments courus sur UNE cible — la liste des Constats."""
    out = []
    for nom, fn in LES_SONDES:
        out.extend(fn(c))
    return out


if __name__ == "__main__":
    print("LE PORT DES CINQ SONDES — la bibliothèque (importer "
          "contrats_corpus pour les cibles du corpus, falsifications_port "
          "pour la batterie de la loi 8)")
    print(f"les instruments : {', '.join(n for n, _ in LES_SONDES)}")
    print(f"la table ARGS_PILE importée de w37p2sondes/audit_msx64_v2 : "
          f"{sum(len(v) for v in ARGS_PILE.values())} feuilles")
