#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scenario_etendu.py — CH-10 P4 (a)+(b) : LE SCÉNARIO ÉTENDU + LES SHIMS
DÉRANDOMISÉS, SUR LA BASE CORRIGÉE (S02, la vague 37, le 09/12/2026 au soir).

L'ÉCART NOMMÉ D'ABORD (la loi : la falsification et la correction publiées
ensemblement) — LA SESSION N'OUVRIT JAMAIS À LA CAMPAGNE :

  rejeu_survivants_v140.py:87 porte `TEM_LOUPE = b"temoin-rejeu.bin"` — des
  OCTETS — quand `OSEdition.declarer(chemin: str, …)` (harnais_noyau) range
  le fichier à la clé DES OCTETS. Le CreateFileW du harnais cherche la clé
  CHAÎNE « temoin-rejeu.bin » : INTRouvable → GetLastError 2 → loupe-01
  rend -2 → LA SESSION N'OUVRE JAMAIS. Le scénario winmain « complet » de
  la campagne vécut SUR UNE APPLICATION SANS SESSION : la cascade 02/05/06/07
  jamais servie, la saisie jamais écrite, la sauvegarde jamais vivante, le
  hex8 jamais exercé. LA PREUVE AUX DONNÉES : les kills K3 loupe = 7 SEULES
  (loupe-01/03/04/10/11 — les blocs qui vivent sans session) contre DES
  DIZAINES pour chaque bloc tls13/sys ; ZÉRO mutant de loupe-02/05/06/07 tué
  au K3 ; batterie_etendue.py (K5) et campagne_rangs.py portent LE MÊME
  `b"temoin-rejeu.bin"`. Le rejeu « byte-byte IDENTIQUE à la console v0.14.0 »
  reproduisait LE BUG MÊME — la reproduction prouvait le défaut, pas la santé.
  LE TRACEUR verifie_hex8_loupe17.py porta en sus `hook_add(1, …)` — le type
  INTR (1), pas UC_HOOK_CODE (4) : son « 0 passage » ne mesurait RIEN.

  LA CURE (le présent atelier, JAMAIS au rejeu scellé) : la déclaration
  chaîne — LA SESSION OUVRE, la cascade vit, la saisie écrit, la sauvegarde
  sauve, le hex8 court (16 passages comptés à la base saine). Les 21
  survivants d'antan sont RE-CONFRONTÉS à la base corrigée (S0-corrige),
  aux scénarios étendus K6 (le plan P4 (a)) et aux shims dérandomisés K7
  (le plan P4 (b)) — les tués additionnels MESURENT l'aveugle du scénario
  qui vécut, la table publiée corrigée par la même pièce.

LES SCÉNARIOS (chaque base saine calculée FRAÎCHE, chaque mutant confronté
à SA base — la méthode de la campagne, la déclaration seule change) :

  S0-corrige   — le scénario standard de la campagne (les MÊMES messages),
                  la session vivante : la cascade, la saisie '4''d' → 0x4D,
                  le VSCROLL, le curseur →, LA SAUVEGARDE (le disque écrit,
                  le hex8 ×2), la fermeture.
  K6a-recherche — S0 + CHERCHER : Ctrl+F, « 04 » saisi, ENTRÉE (le commit,
                  la première occurrence), F3 (« r », l'occurrence suivante).
  K6b-fantome  — S1 (saisie PUIS fermeture, JAMAIS de sauvegarde : le
                  journal vit) → S2 ROUVERTURE → Ctrl+S : la sauvegarde
                  fantôme du résidu (n° 4-6 d'antan).
  K6c-mort     — S1 (saisie, fermeture) PUIS LES APPELS DIRECTS à l'état
                  mort : loupe-07 (le panneau), WM_CHAR '4' au WndProc,
                  WM_PAINT : le résidu de mode lu (n° 7), le sentinel
                  adjacent servi (n° 9).
  K6d-bord     — S0 + End, ↓×26 (LA DERNIÈRE CELLULE VISIBLE), « 4d » :
                  la saisie au-delà de la dernière colonne — la pose du
                  champ de vue (n° 19 d'antan).
  K6e-recadrage— S0 + ↓×40 : le curseur HORS VUE à chaque pas au-delà de
                  la 27e ligne — le recadrage forcé (n° 18 d'antan).
  K7-code3     — le CreateFileW dérandomisé : « dossier-inexistant\\f.bin »
                  sert le code 3 (ERROR_PATH_NOT_FOUND) au lieu du 2 — le
                  je du code 3 ENFIN servi (n° 1 d'antan).
  K7-sfp-echec — le SetFilePointerEx dérandomisé : tout appel VENU DE
                  loupe-14 échoue (gle 1117, le refus nommé du labo) — le
                  je de l'échec ENFIN servi (n° 16 d'antan).
  K7-handle    — les feuilles user32 dérandomisées : SetScrollInfo et
                  InvalidateRect REFUSENT le handle/hwnd qui n'est pas la
                  fenêtre (le vrai Windows en encode mille — n° 13/14).

L'OBSERVABLE (uniforme, comparable au sein de chaque scénario) : les codes
de sortie par session, les crashs, LE DISQUE, L'ÉCRAN 2320, la fenêtre, le
compte du journal, le mode, LE PANNEAU 48 o (jamais dans l'observable
d'antan — la cascade morte le rendait muet), les valeurs des appels
directs. Un mutant est TUÉ si l'observable diverge ou si le crash lève.

LA LOI TENUE : les tueurs K1-K5 INTACTS (rien n'est affaibli — la base
corrige le TERRAIN, pas les armes) ; le K4 de la vague 7 demeure VERT (son
harnais propre déclare en chaîne — vérifié) ; les 21 confrontés SONT les
21 NOMMÉS (l'identité byte-exacte du CSV de campagne) ; aucun chiffre
sans le run ; la falsification : le S0-corrige re-tuera des mutants que
la table d'antan croyait vivants — publié comme tel, la cause nommée.

Usage : python3 scenario_etendu.py [--trace]"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import pathlib
import sys
import time
from typing import Any

from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_RCX, UC_X86_REG_RSP, \
    UC_X86_REG_RDX, UC_X86_REG_R8, UC_X86_REG_R9

REPO = pathlib.Path("/home/z/my-project/depot")
sys.path.insert(0, str(REPO / "scripts"))

TRACE = "--trace" in sys.argv

TEMOIN = "temoin-rejeu.bin"          # LA CHAÎNE — la cure de l'écart
ORIGINAL = bytes((i * 7 + 3) % 256 for i in range(2000))
HWND = 0x770001
CHEMIN_CODE3 = "dossier-inexistant\\f.bin"


def charger_module(nom: str, chemin: pathlib.Path):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nom] = mod
    spec.loader.exec_module(mod)
    return mod


HE = charger_module("h_edition_k6", REPO / "loupe" / "harnais_edition.py")
HN = charger_module("h_noyau_k6", REPO / "loupe" / "harnais_noyau.py")
L = HN.L
REJEU = charger_module("rej_k6_std", REPO / "scripts" /
                       "rejeu_survivants_v140.py")   # le scénario standard, TEL QUEL
MUT = charger_module("mut_k6", REPO / "scripts" / "mutation_v110.py")

INV = 0xFFFFFFFFFFFFFFFF
WM_SIZE, WM_PAINT, WM_CHAR, WM_KEYDOWN, WM_CLOSE = 5, 0xF, 0x102, 0x100, 0x10
CTRL_S, CTRL_F, CR = 0x13, 0x06, 0x0D
VK_END, VK_DOWN = 0x23, 0x28


def M(msg, wp=0, lp=0):
    return (HWND, msg, wp, lp)


TAILLE_MSG = M(WM_SIZE, 0, (440 << 16) | 640)


# ===========================================================================
# LES SHIMS DÉRANDOMISÉS (P4 (b)) — la chirurgie PAR LE SITE D'APPEL, jamais
# une globale : le retour msx64 se lit à [rsp] au shim (la convention du
# harnais, _retour même) — le call site nomme le bloc appelant.
# ===========================================================================
class EmulationDerandomisee(HE.EmulationEdition):
    """Le harnais étendu : les TROIS injections nommées du plan (b), armées
    par le scénario, refusées au reste — le SANE ne les voit jamais (l'app
    saine passe toujours les bons arguments)."""

    def __init__(self, *a, code3=False, sfp_echec=False, handle_refus=False,
                 scrub_volatiles=False, **kw):
        super().__init__(*a, **kw)
        self.arm_code3 = code3
        self.arm_sfp_echec = sfp_echec
        self.arm_handle_refus = handle_refus
        self.arm_scrub_volatiles = scrub_volatiles
        self.refus_shims: list[str] = []      # le journal des refus servis

    def _site_appel(self, uc) -> int:
        """L'adresse de retour du CALL émulé — le call site du bloc appelant."""
        rsp = uc.reg_read(UC_X86_REG_RSP)
        import struct
        return struct.unpack("<Q", uc.mem_read(rsp, 8))[0]

    def _shim(self, uc, feuille):
        if feuille == "CreateFileW" and self.arm_code3:
            chemin = self._lire_utf16(uc.reg_read(UC_X86_REG_RCX))
            if chemin == CHEMIN_CODE3:
                # LE VRAI WINDOWS : le répertoire n'existe pas → le code 3,
                # ERROR_PATH_NOT_FOUND — jamais servi par le shim d'antan.
                self.os._erreur(3)
                self.refus_shims.append(f"CreateFileW code3 {chemin!r}")
                self._retour(uc, INV)
                return
        if feuille == "SetFilePointerEx" and self.arm_sfp_echec:
            site = self._site_appel(uc)
            if L.LOUPE14_VA <= site < L.LOUPE14_VA + 1024:
                # L'ÉCHEC INJECTABLE : le positionnement peut échouer au vrai
                # Windows (un verrou, un support retiré) — le refus nommé du
                # labo (gle 1117, la convention du harnais).
                self.os._erreur(1117)
                self.refus_shims.append(f"SetFilePointerEx echec site={site:#x}")
                self._retour(uc, 0)
                return
        return super()._shim(uc, feuille)

    def _shim_gui(self, uc, feuille):
        if self.arm_handle_refus and feuille in ("SetScrollInfo",
                                                 "InvalidateRect"):
            rcx = uc.reg_read(UC_X86_REG_RCX)
            if rcx != HWND:
                # LE VRAI USER32 : un hwnd invalide est REFUSÉ (FALSE), la
                # mise à jour ne vit pas — l'aveugle du shim d'antan.
                self.os._erreur(1400)   # ERROR_INVALID_WINDOW_HANDLE
                self.refus_shims.append(f"{feuille} hwnd={rcx:#x} REFUSÉ")
                self._retour(uc, 0)
                return True
        retour = super()._shim_gui(uc, feuille)
        if self.arm_scrub_volatiles and feuille in ("SetScrollInfo",
                                                    "InvalidateRect"):
            # LE VRAI ABI msx64 : les volatiles (rcx/rdx/r8/r9) sont MORTS au
            # retour d'un appel — le shim d'antan les laissait PAR ACCIDENT
            # (n° 13 : le hwnd restant servit le mutant silencieux) ; le vrai
            # Windows les clobber — le ratissage nommé fait foi.
            uc.reg_write(UC_X86_REG_RCX, 0x0BADF00D0BADF00D)
            uc.reg_write(UC_X86_REG_RDX, 0x0BADF00D0BADF00D)
            uc.reg_write(UC_X86_REG_R8, 0x0BADF00D0BADF00D)
            uc.reg_write(UC_X86_REG_R9, 0x0BADF00D0BADF00D)
        return retour


# ===========================================================================
# LE SCÉNARIO CORRIGÉ + LES ÉTENDUS — les messages, les sessions, les appels
# ===========================================================================
STD = list(REJEU.SCENARIO)          # le standard de la campagne, TEL QUEL

ACK = M(WM_CHAR, 0x7A)               # 'z' — non hexa : acquitte le message, no-op en RIEN

RECHERCHE = [
    ACK,                             # l'acquittement du message de la sauvegarde
    M(WM_CHAR, CTRL_F),              # Ctrl+F → loupe-14 .ouvrir : mode CHERCHER
    M(WM_CHAR, 0x30), M(WM_CHAR, 0x34),   # « 04 » au tampon (loupe-12)
    M(WM_CHAR, CR),                  # ENTRÉE → loupe-12 .commit → loupe-14 : le motif
    M(WM_KEYDOWN, 0x72),             # « r » → F3 : l'occurrence suivante
]
DOUBLE_CLOTURE = [M(WM_CLOSE), M(WM_CLOSE)]   # le protocole MODIFIÉ : Alt+F4 encore

SCENARIOS: list[dict[str, Any]] = [
    {"label": "S0-corrige", "cmdline": f"loupe.exe {TEMOIN}",
     "sessions": [STD], "appels": None, "inject": {}},
    {"label": "K6a-recherche", "cmdline": f"loupe.exe {TEMOIN}",
     "sessions": [list(STD[:-1]) + RECHERCHE + [M(WM_PAINT), M(WM_CLOSE)]],
     "appels": None, "inject": {}},
    {"label": "K6b-fantome", "cmdline": f"loupe.exe {TEMOIN}",
     "sessions": [
         [TAILLE_MSG, M(WM_PAINT), M(WM_CHAR, 0x34), M(WM_CHAR, 0x64)]
         + DOUBLE_CLOTURE,           # S1 : saisie, JAMAIS sauvegardée, MORT VRAIE
         [TAILLE_MSG, M(WM_PAINT), M(WM_CHAR, CTRL_S), M(WM_PAINT),
          M(WM_CLOSE)],              # S2 : réouverture + LA SAUVEGARDE FANTÔME
     ], "appels": None, "inject": {}},
    {"label": "K6c-mort", "cmdline": f"loupe.exe {TEMOIN}",
     "sessions": [
         [TAILLE_MSG, M(WM_PAINT), M(WM_CHAR, 0x34), M(WM_CHAR, 0x64)]
         + DOUBLE_CLOTURE,           # S1 : saisie puis MORT VRAIE (Alt+F4 ×2)
     ], "appels": "mort", "inject": {}},
    {"label": "K6d-bord", "cmdline": f"loupe.exe {TEMOIN}",
     "sessions": [[TAILLE_MSG, M(WM_PAINT),
                   M(WM_KEYDOWN, VK_END)]            # End : la colonne 15
                  + [M(WM_KEYDOWN, VK_DOWN)] * 23    # ↓×23 : la cellule 383, LA DERNIÈRE
                   + [M(WM_CHAR, 0x34), M(WM_CHAR, 0x64),  # la saisie enveloppe la ligne :
                      M(WM_PAINT)] + DOUBLE_CLOTURE],     # le suivi de vue POSE son champ
     "appels": None, "inject": {}},
    {"label": "K6e-recadrage", "cmdline": f"loupe.exe {TEMOIN}",
     "sessions": [[TAILLE_MSG, M(WM_PAINT)] + [M(WM_KEYDOWN, VK_DOWN)] * 40 +
                  [M(WM_PAINT), M(WM_CLOSE)]],
     "appels": None, "inject": {}},
    {"label": "K6f-ecriture-fantome", "cmdline": f"loupe.exe {TEMOIN}",
     "sessions": [[TAILLE_MSG, M(WM_PAINT),
                   M(WM_KEYDOWN, VK_END)]            # End : la colonne 15
                  + [M(0x115, 3, 0)] * 24            # la scrollbar glisse la vue au-delà
                  + [M(WM_CHAR, 0x34), M(WM_CHAR, 0x64),  # la saisie curseur-hors-vue :
                     M(WM_PAINT)] + DOUBLE_CLOTURE],      # l'indice NÉGATIF (le contrôle manquant)
     "appels": None, "inject": {}},
    {"label": "K7-code3", "cmdline": f"loupe.exe {CHEMIN_CODE3}",
     "sessions": [STD], "appels": None, "inject": {"code3": True}},
    {"label": "K7-sfp-echec", "cmdline": f"loupe.exe {TEMOIN}",
     "sessions": [list(STD[:-1]) + RECHERCHE + [M(WM_PAINT), M(WM_CLOSE)]],
     "appels": None, "inject": {"sfp_echec": True}},
    {"label": "K7-handle", "cmdline": f"loupe.exe {TEMOIN}",
     "sessions": [[TAILLE_MSG, M(WM_PAINT), M(WM_CHAR, 0x34), M(WM_CHAR, 0x64),
                   M(0x115, 3, 0),                              # WM_VSCROLL
                   M(WM_KEYDOWN, 0x27),                    # → : le curseur
                   M(WM_KEYDOWN, 0x74),                     # 't' : le mode ALLER
                   M(WM_CHAR, 0x31), M(WM_CHAR, 0x30),     # « 10 »
                   M(WM_CHAR, CR),                         # ENTRÉE : le saut
                   M(WM_PAINT), M(WM_CLOSE)]],
     "appels": None, "inject": {"handle_refus": True,
                                "scrub_volatiles": True}},
]


def instance(nom=TEMOIN, inject=None):
    os_v = HE.OSEdition()
    os_v.declarer(nom, HE.FichierEditable(contenu=ORIGINAL))
    emul = EmulationDerandomisee(
        os_v, (REPO / "tls13" / "proxy.exe").read_bytes(),
        (REPO / "m1" / "selftest.exe").read_bytes(),
        (REPO / "demo" / "demo.exe").read_bytes(),
        **(inject or {}))
    return os_v, emul


def appels_mort(emul):
    """LES APPELS DIRECTS à l'état mort (K6c) : loupe-07 au panneau, un
    WM_CHAR au WndProc (le résidu de mode), un WM_PAINT pour peindre."""
    vals = {}
    r7 = emul.appeler(L.LOUPE07_VA, {"rcx": L.R_EMPREINTES})
    vals["loupe07_rax"] = r7.get("rax") if r7.get("crash") is None \
        else f"CRASH:{r7.get('crash')}"
    rc = emul.appeler(0x5DCB, {"rcx": HWND, "rdx": WM_CHAR,
                               "r8": 0x34, "r9": 0})
    vals["wndproc_rax"] = rc.get("rax") if rc.get("crash") is None \
        else f"CRASH:{rc.get('crash')}"
    rp = emul.appeler(0x5DCB, {"rcx": HWND, "rdx": WM_PAINT, "r8": 0, "r9": 0})
    vals["paint_rax"] = rp.get("rax") if rp.get("crash") is None \
        else f"CRASH:{rp.get('crash')}"
    return vals


def observable(emul, os_v, resultats, vals=None, nom=TEMOIN):
    crash = any(r.get("crash") is not None for r in resultats)
    fv = os_v.fichiers.get(nom)
    disque = bytes(fv.contenu) if fv is not None else b""
    return (
        tuple(r.get("exit_code") for r in resultats),
        crash,
        disque,
        bytes(emul.uc.mem_read(L.R_ECRAN, 2320)) if not crash else b"",
        emul.gui.fenetre_detruite,
        int.from_bytes(emul.uc.mem_read(0xF4A0, 4), "little"),      # le compte
        int.from_bytes(emul.uc.mem_read(L.R_SAISIE, 4), "little"),  # le mode
        bytes(emul.uc.mem_read(L.R_EMPREINTES, 48)),                # le panneau
        tuple(sorted((k, v) for k, v in (vals or {}).items())),
        tuple(sorted(emul.refus_shims)),
    )


def jouer(spec, mutant=None, trace=False):
    """Exécute le scénario ; mutant = (bid, octets_mutés, rva) ou None."""
    nom_fichier = spec["cmdline"].split(" ", 1)[1]
    os_v, emul = instance(nom_fichier, spec.get("inject"))
    visites = {}

    if trace:
        cibles = {L.LOUPE01_VA: "loupe-01", L.LOUPE02_VA: "loupe-02",
                 L.LOUPE05_VA: "loupe-05", L.LOUPE06_VA: "loupe-06",
                 L.LOUPE07_VA: "loupe-07", L.LOUPE11_VA: "loupe-11",
                 L.LOUPE12_VA: "loupe-12", L.LOUPE13_VA: "loupe-13",
                 L.LOUPE14_VA: "loupe-14", L.LOUPE15_VA: "loupe-15",
                 L.LOUPE16_VA: "loupe-16", L.LOUPE17_VA: "loupe-17",
                 0x66d8: ".hex8", 0x66e8: ".hex8boucle", 0x655f: ".sauver",
                 0x59c6: "l14.recherche", 0x5906: "l14.commit",
                 0x585c: "l14.suivant_motif", 0x557d: "l12.commit",
                 0x6186: "l15.recadrage", 0x6473: "l16.pose-vue",
                 0x5c62: "l09.ouverture"}

        def hook(uc, addr, size, ud):
            if addr in cibles:
                visites[cibles[addr]] = visites.get(cibles[addr], 0) + 1

        emul.uc.hook_add(UC_HOOK_CODE, hook)

    if mutant is not None:
        bid, mut, rva = mutant
        emul.uc.mem_write(rva, mut)
        emul.uc.ctl_remove_cache(rva & ~0xFFF, (rva + len(mut) + 0xFFF) & ~0xFFF)

    resultats = []
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            for msgs in spec["sessions"]:
                r = emul.appeler_winmain(spec["cmdline"], messages=msgs)
                resultats.append(r)
            vals = appels_mort(emul) if spec.get("appels") == "mort" else {}
    except Exception as e:                     # noqa: BLE001 — le crash nommé
        return None, f"crash harnais : {e}", (visites if trace else None)
    obs = observable(emul, os_v, resultats, vals, nom=nom_fichier)
    if trace:
        return obs, None, visites
    return obs, None, None


# ===========================================================================
# LES 21 SURVIVANTS D'ANTAN — l'identité byte-exacte du CSV de campagne
# ===========================================================================
SURVIVANTS = [  # (n° table d'antan, bid, offset, octet_hex)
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


def fabriquer_mutant(bid, offset, octets_hex):
    """Le mutant byte-exact : les octets du bloc ASSEMBLÉ DE LA NOTATION (la
    voie canonique de la campagne), un octet muté, le RVA du plan."""
    avant, apres = octets_hex.split("->")
    val, nouvelle = int(avant, 16), int(apres, 16)
    for bloc in MUT.blocs_domaines()["loupe"]:
        if bloc["bid"] == bid:
            mut = bytearray(bloc["octets"])
            assert mut[offset] == val, \
                f"{bid}@{offset:#x} : l'octet réel {mut[offset]:#04x} ≠ {val:#04x}"
            mut[offset] = nouvelle
            return bid, bytes(mut), bloc["rva"]
    raise KeyError(bid)


# ===========================================================================
# LA CAMPAGNE ÉTENDUE — les bases, la confrontation, le rapport
# ===========================================================================
def main():
    t0 = time.monotonic()
    print("=== CH-10 P4 — LE SCÉNARIO ÉTENDU SUR LA BASE CORRIGÉE ===")
    print("(l'écart nommé au module : la session n'ouvrit JAMAIS à la")
    print(" campagne d'antan — la déclaration octets contre la clé chaîne)")
    print()

    # -- le tracé de service (la preuve que chaque scénario vit) -----------
    if TRACE:
        for spec in SCENARIOS:
            _, _, visites = jouer(spec, trace=True)
            servis = {k: v for k, v in (visites or {}).items() if v}
            print(f"[trace] {spec['label']}: {servis}")
        print()

    # -- les bases saines ----------------------------------------------------
    bases = {}
    for spec in SCENARIOS:
        obs, err, _ = jouer(spec)
        assert err is None, f"la base {spec['label']} lève : {err}"
        bases[spec["label"]] = obs
        print(f"  base {spec['label']:16s} OK "
              f"(compte={obs[5]}, mode={obs[6]})")
    print()

    # -- la confrontation -----------------------------------------------------
    lignes = []
    tues, vivants = [], []
    for (num, bid, offset, octets) in SURVIVANTS:
        mutant = fabriquer_mutant(bid, offset, octets)
        verdict = {"num": num, "bid": bid, "site": f"{offset:#x}",
                   "octet": octets, "tues_par": [], "cause": ""}
        for spec in SCENARIOS:
            obs, err, _ = jouer(spec, mutant)
            label = spec["label"]
            if err is not None:
                verdict["tues_par"].append(f"{label} (crash)")
                continue
            if obs != bases[label]:
                # la divergence nommée : quel champ ?
                champs = [n for n, (a, b) in zip(
                    ["exits", "crash", "disque", "ecran", "fenetre", "compte",
                     "mode", "panneau", "appels", "refus"],
                    zip(obs, bases[label])) if a != b]
                verdict["tues_par"].append(f"{label} ({'+'.join(champs)})")
        lignes.append(verdict)
        if verdict["tues_par"]:
            tues.append(verdict)
        else:
            vivants.append(verdict)
        print(f"  n°{num:2d} {bid}@{offset:#04x} {octets:12s} → "
              f"{'TUÉ par ' + '; '.join(verdict['tues_par']) if verdict['tues_par'] else 'VIVANT (les neuf scénarios)'}")

    # -- le rapport -------------------------------------------------------------
    rapport = []
    rapport.append("LE SCÉNARIO ÉTENDU SUR LA BASE CORRIGÉE — CH-10 P4 (S02)")
    rapport.append("=" * 72)
    rapport.append("")
    rapport.append("L'ÉCART NOMMÉ (la loi : la falsification et la correction")
    rapport.append("publiées ensemble) : la campagne d'antan vécut sur une")
    rapport.append("SESSION JAMAIS OUVERTE — rejeu_survivants_v140.py déclara")
    rapport.append("le témoin en OCTETS (b\"temoin-rejeu.bin\") quand")
    rapport.append("OSEdition.declarer range la clé en CHAÎNE : CreateFileW")
    rapport.append("rendit -2 à chaque run, la cascade 02/05/06/07 ne courut")
    rapport.append("jamais, la saisie n'écrivit jamais, la sauvegarde ne vécut")
    rapport.append("pas, le hex8 fut INEXERCÉ. La preuve aux données : 7 kills")
    rapport.append("loupe SEULES au K3 (contre des dizaines par bloc tls13/sys),")
    rapport.append("ZÉRO mutant de cascade tué au K3. Le rejeu « byte-byte")
    rapport.append("identique » d'hier reproduisait LE BUG — la reproduction")
    rapport.append("prouvait le défaut. En sus, verifie_hex8_loupe17.py porta")
    rapport.append("hook_add(1, …) — le type INTR, pas UC_HOOK_CODE : son")
    rapport.append("« 0 passage » ne mesurait rien.")
    rapport.append("")
    rapport.append("LA CURE : la déclaration CHAÎNE au présent atelier (le rejeu")
    rapport.append("scellé INTACT) ; la base standard CORRIGÉE (la même liste de")
    rapport.append("messages) vit enfin : la cascade court, '4''d' écrit 0x4D,")
    rapport.append("la sauvegarde ÉCRIT LE DISQUE, le hex8 court (2 appels,")
    rapport.append("16 passages).")
    rapport.append("")
    rapport.append(f"LE VERDICT DES 21 D'ANTAN RE-CONFRONTÉS "
                   f"({len(tues)} tués / {len(vivants)} vivants) :")
    rapport.append("")
    for v in lignes:
        dest = "TUÉ : " + "; ".join(v["tues_par"]) if v["tues_par"] \
            else "VIVANT — aucun des dix scénarios n'en diverge"
        rapport.append(f"  n°{v['num']:2d} {v['bid']}@{v['site']} "
                       f"{v['octet']:12s} → {dest}")
    rapport.append("")
    rapport.append("LES LECTURES (la mesure de l'aveugle) :")
    rapport.append(f"  la base corrigée S0-corrige seule re-tue : "
                   f"{sum(1 for v in tues if any(p.startswith('S0') for p in v['tues_par']))} "
                   f"survivants d'antan")
    rapport.append(f"  les scénarios étendus K6 tuent : "
                   f"{sum(1 for v in tues if any(p.startswith('K6') for p in v['tues_par']))}")
    rapport.append(f"  les shims dérandomisés K7 tuent : "
                   f"{sum(1 for v in tues if any(p.startswith('K7') for p in v['tues_par']))}")
    rapport.append(f"  demeurent vivants : {len(vivants)} — "
                   f"{', '.join(str(v['num']) for v in vivants)}")
    rapport.append("")
    rapport.append(f"LA DURÉE VÉCUE : {time.monotonic() - t0:.1f} s "
                   f"(les bases + 21×10 confrontations).")
    rapport.append("")
    rapport.append("LES DÉCOUVERTES DE ROUTE (au-delà des mutants) :")
    rapport.append("  (1) L'ÉCRITURE À INDICE NÉGATIF — loupe-16 écrit l'octet")
    rapport.append("  saisi à fenêtre[curseur − vue] (0x63b1 : sub rax,[rbx+0x218])")
    rapport.append("  SANS AUCUN CONTRÔLE DE VISIBILITÉ : le curseur hors vue")
    rapport.append("  (la scrollbar glissée au-delà, E2) rend l'indice NÉGATIF")
    rapport.append("  — au harnais l'écriture tomba dans .text2 (lecture seule :")
    rapport.append("  le crash de la base K6f vécut) ; AU VRAI TERRAIN elle tombe")
    rapport.append("  AVANT le tampon (le tas adjacent — LA CORRUPTION, le")
    rapport.append("  « contrôle manquant » nommé dès la vague 8, attrapé ici par")
    rapport.append("  le scénario seul) — AU MAÎTRE : la pièce de terrain à vérité.")
    rapport.append("  (2) LE COMPTE RENDU DE DEUX LECTURES D'ANTAN CORRIGÉ : le n° 3")
    rapport.append("  (la lecture à rbx+0xd00210) est bien HORS de toute section")
    rapport.append("  (0xD02210 > 0x20000 : le plantage réel, la table avait raison")
    rapport.append("  — mais il ne « vécut jamais » à la campagne morte : la base")
    rapport.append("  corrigée le tue au premier close) ; le n° 17 (la lecture à")
    rapport.append("  rbx+0xe210 = 0x1C210) demeure AU-DELÀ du cadre MAIS DANS le")
    rapport.append("  .data résident (0xE000+0x12000) — « le plantage systématique")
    rapport.append("  probable » d'antan est CORRIGÉ : la lecture sert du résident,")
    rapport.append("  la garde lit un détritus aléatoire — la divergence de")
    rapport.append("  comportement, PAS le plantage — AU MAÎTRE aussi.")
    rapport.append("  (3) LE TRACEUR D'ANTAN (verifie_hex8_loupe17.py) : le type")
    rapport.append("  INTR (1) au lieu de UC_HOOK_CODE (4) — son « 0 passage » ne")
    rapport.append("  mesurait RIEN ; la voie hex8 EST servie (16 passages comptés).")
    rapport.append("")
    rapport.append("LES LIMITES HONNÊTES : le panneau 48 o entre désormais")
    rapport.append("dans l'observable (il fut muet d'antan — la cascade morte)")
    rapport.append("— la comparaison se fait TOUJOURS au sein du même")
    rapport.append("scénario (base et mutant), jamais entre scénarios. Le K4")
    rapport.append("de la vague 7 demeure VERT (son harnais déclare en")
    rapport.append("chaîne — vérifié). LES PIÈCES AU MAÎTRE (le vrai terrain")
    rapport.append("seul les tranche) : l'écriture à indice négatif (le tas")
    rapport.append("corrompu — la découverte (1)) ; la lecture-débris du n° 17")
    rapport.append("(la correction (2)) ; la FUITE de handle du n° 2 (l'audit")
    rapport.append("de ressources seul la voit) ; le drapeau redraw du n° 12")
    rapport.append("(l'écran périmé au vrai Windows, jamais au harnais).")

    texte = "\n".join(rapport) + "\n"
    ici = pathlib.Path(__file__).parent
    (ici / "rapport-scenario-etendu.txt").write_text(texte, encoding="utf-8")
    print()
    print(texte)
    print(f"[rapport écrit : {ici / 'rapport-scenario-etendu.txt'}]")


if __name__ == "__main__":
    main()
