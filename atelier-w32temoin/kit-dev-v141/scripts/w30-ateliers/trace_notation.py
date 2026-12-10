#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""trace_notation.py — LE BRAS NOTATION DE LA BATTERIE TEMPS CONSTANT (W30).

LES TRACES D'INSTRUCTIONS BIT-IDENTIQUES entre classes de secrets : chaque
unité de la notation (les .asm du plan) exécutée sous émulation exacte, la
séquence d'(adresse, taille) des instructions exécutées HACHÉE (sha256, le
hash complet par run — l'exigence de l'évaluation), DEUX classes de secret de
longueur égale, le condensé de sortie DISTINCT (la réalité du secret) et la
trace IDENTIQUE (le temps constant structurel) → VERT. Une branche de
données serait un hash différent → ROUGE, nommé.

Les unités éprouvées : la famille SHA (tls13-01..04 — le pic N=200 vivait à
tls13-02), la famille X25519 (tls13-09..14 — le pic N=200 vivait à tls13-13),
la famille AEAD (tls13-15..19 — AES-128-GCM), la famille HKDF (tls13-06..08).
L'ÉMULATION EST EXACTE : indifférente au silicium, la trace est la VÉRITÉ
d'instructions — le bras A tranche du micro-architectural, ce bras-ci de la
structure.
"""
import hashlib
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
TLS13 = os.path.join(os.path.dirname(ICI), "tls13")
sys.path.insert(0, TLS13)

VERDICTS = []


def instrumenter(emul_cls):
    """La sous-classe à trace hachée : le hook unique reconduit + le hash."""

    class EmulTrace(emul_cls):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self.trace = hashlib.sha256()
            self.trace_on = False
            self.compteur_trace = 0

        def _instrument(self, uc, adresse, taille, donnees):
            if self.trace_on:
                self.trace.update(int(adresse).to_bytes(6, "little")
                                  + int(taille).to_bytes(1, "little"))
                self.compteur_trace += 1
            if getattr(self, "compteur_actif", False):
                self.compteur = getattr(self, "compteur", 0) + 1

    return EmulTrace


def verdict(nom, sorte, classeA, classeB):
    """sorte = fonction(emul, secret) → la sortie ; la trace via l'emul."""
    ok_sortie = classeA[0] != classeB[0]          # le secret réel agit
    ok_trace = classeA[1] == classeB[1]            # la trace identique
    ok = ok_sortie and ok_trace
    VERDICTS.append((nom, ok, ok_sortie, ok_trace))
    print(f"  {nom:28s} sorties distinctes {ok_sortie} · traces bit-identiques "
          f"{'OUI' if ok_trace else 'NON'} · {classeA[1][:16]}… · {'VERT' if ok else 'ROUGE'}")


def bras_sha():
    import harnais_sha as H
    EmulTrace = instrumenter(H.Emulation)
    e = EmulTrace()

    def un_run(message):
        e.trace = hashlib.sha256()
        e.trace_on = True
        e.compteur_trace = 0
        condense, _ = H.hacher(e, message)
        e.trace_on = False
        return condense, e.trace.hexdigest()

    A = un_run(bytes(range(64)))                       # la classe A
    B = un_run(bytes([255 - i for i in range(64)]))    # la classe B
    verdict("SHA-256 (tls13-01..04)", "sha", A, B)
    # le pic N=200 d'ANTAN vivait à tls13-02 : la compression y vit à CHAQUE
    # message — la trace couvre le pipeline entier qui l'appelle.


def bras_x25519():
    import harnais_x25519 as X
    EmulTrace = instrumenter(X.Emulation)
    e = EmulTrace()

    def un_run(privee):
        e.trace = hashlib.sha256()
        e.trace_on = True
        e.compteur_trace = 0
        pub, _ = X.cle_publique(e, privee)
        e.trace_on = False
        return pub, e.trace.hexdigest()

    kA = bytes((i * 13 + 5) & 0xff for i in range(32))
    kB = bytes((i * 3 + 97) & 0xff for i in range(32))
    A = un_run(kA)
    B = un_run(kB)
    verdict("X25519 (tls13-13/14)", "x25519", A, B)


def bras_aead():
    import harnais_aead as A
    EmulTrace = instrumenter(A.Emulation)
    e = EmulTrace()

    def un_run(cle):
        e.trace = hashlib.sha256()
        e.trace_on = True
        e.compteur_trace = 0
        nonce = bytes((i * 7) & 0xff for i in range(12))
        aad = b"trace-constant-w30"
        clair = bytes((i * 17) & 0xff for i in range(256))
        chiffre, _tag, _r = A.sceller(e, cle, nonce, aad, clair)
        e.trace_on = False
        return chiffre, e.trace.hexdigest()

    cA = bytes((i * 11 + 3) & 0xff for i in range(16))
    cB = bytes((i * 5 + 71) & 0xff for i in range(16))
    rA = un_run(cA)
    rB = un_run(cB)
    verdict("AES-128-GCM (tls13-15..19)", "aead", rA, rB)


def bras_hkdf():
    import harnais_hkdf as K
    EmulTrace = instrumenter(K.Emulation)
    e = EmulTrace()

    def un_run(ikm):
        e.trace = hashlib.sha256()
        e.trace_on = True
        e.compteur_trace = 0
        prk, _ = K.hkdf_extraire(e, b"sel-w30-trace", ikm)
        okm, _ = K.hkdf_etendre(e, prk, b"info-w30", 32)
        e.trace_on = False
        return okm, e.trace.hexdigest()

    iA = bytes((i * 19 + 7) & 0xff for i in range(32))
    iB = bytes((i * 29 + 41) & 0xff for i in range(32))
    A = un_run(iA)
    B = un_run(iB)
    verdict("HKDF (tls13-06..08)", "hkdf", A, B)


def main():
    print("LE BRAS NOTATION — les traces d'instructions bit-identiques entre classes de secrets")
    bras_sha()
    bras_x25519()
    bras_aead()
    bras_hkdf()
    verts = sum(1 for _, ok, _, _ in VERDICTS if ok)
    print(f"\nBRAS NOTATION : {verts}/{len(VERDICTS)} VERT — "
          f"{'les traces bit-identiques, le temps constant structurel tenu' if verts == len(VERDICTS) else 'UN ÉCART — nommé au rapport'}")
    with open("traces-notation-verdicts.txt", "w", encoding="utf-8") as fh:
        for nom, ok, so, tr in VERDICTS:
            fh.write(f"{nom}: sorties_distinctes={so} trace_identique={tr} "
                     f"{'VERT' if ok else 'ROUGE'}\n")
    return 0 if verts == len(VERDICTS) else 1


if __name__ == "__main__":
    sys.exit(main())
