#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""confronte_w32oracle.py — LA CONFRONTATION TROIS SOURCES (le bac, APRÈS le
run du maître) : les définitions (python — l'ancre recoupée aux tables du
dépôt byte-byte) contre les régénérations des familles (qwen14b, qwen7b).

Usage :
  python3 confronte_w32oracle.py resultats-regeneration-qwen14b.json \
                                [resultats-regeneration-qwen7b.json]

Les pièces rendues : la table des 128 constantes (le verdict PAR CONSTANTE),
les oracles par bloc (le verdict PAR VECTEUR), la synthèse trois sources —
LE VERDICT TEL QUEL, y compris les divergences (une divergence est une
DONNÉE — la frontière de la capacité de la famille).
"""
import hashlib
import importlib.util
import json
import math
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
DEPOT = ICI.parents[0]

# ---------- L'ANCRE : la vérité des définitions, recoupée au dépôt ----------
T = [math.floor(2 ** 32 * abs(math.sin(i + 1))) for i in range(64)]


def premiers(n):
    ps, c = [], 2
    while len(ps) < n:
        if all(c % p for p in ps if p * p <= c):
            ps.append(c)
        c += 1
    return ps


K = [math.floor((p ** (1 / 3)) % 1 * 2 ** 32) for p in premiers(64)]

spec = importlib.util.spec_from_file_location("ll", DEPOT / "loupe" / "layout.py")
ll = importlib.util.module_from_spec(spec); spec.loader.exec_module(ll)
spec = importlib.util.spec_from_file_location("tt", DEPOT / "tls13" / "layout.py")
tt = importlib.util.module_from_spec(spec); spec.loader.exec_module(tt)
assert list(ll.MD5_T) == T and list(tt.K) == K, "l'ancre dépôt diverge"

M32 = 0xFFFFFFFF
RR = [7, 12, 17, 22] * 4 + [5, 9, 14, 20] * 4 + [4, 11, 16, 23] * 4 + [6, 10, 15, 21] * 4
II = list(range(16)) + [((5 * i + 1) % 16) for i in range(16)] + \
     [((3 * i + 5) % 16) for i in range(16)] + [((7 * i) % 16) for i in range(16)]


def md5_etat(message: bytes) -> list:
    """MD5 pur → les quatre mots finaux (le petit-boutisme à la sérialisation)."""
    a0, b0, c0, d0 = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476
    pad = message + b"\x80" + b"\x00" * ((55 - len(message)) % 64) + \
        (8 * len(message)).to_bytes(8, "little")
    for off in range(0, len(pad), 64):
        bloc = pad[off:off + 64]
        M = [int.from_bytes(bloc[4 * i:4 * i + 4], "little") for i in range(16)]
        A, B, C, D = a0, b0, c0, d0
        for i in range(64):
            if i < 16:
                F = (B & C) | (~B & D)
            elif i < 32:
                F = (D & B) | (~D & C)
            elif i < 48:
                F = B ^ C ^ D
            else:
                F = C ^ (B | ~D)
            F = (F + A + T[i] + M[II[i]]) & M32
            A, D, C = D, C, B
            B = (B + ((F << RR[i]) | (F >> (32 - RR[i])))) & M32
        a0 = (a0 + A) & M32; b0 = (b0 + B) & M32
        c0 = (c0 + C) & M32; d0 = (d0 + D) & M32
    return [a0, b0, c0, d0]


def md5_hex(mots):
    return b"".join(m.to_bytes(4, "little") for m in mots).hex()


def sha256_compression(H, bloc64):
    """La compression FIPS § 6.2.2 depuis l'état H donné (le schedule, les
    64 tours, H := H + H')."""
    W = [int.from_bytes(bloc64[4 * i:4 * i + 4], "big") for i in range(16)]
    for i in range(16, 64):
        s0 = (((W[i-15] >> 7) | (W[i-15] << 25)) ^ ((W[i-15] >> 18) | (W[i-15] << 14))
              ^ (W[i-15] >> 3)) & M32
        s1 = (((W[i-2] >> 17) | (W[i-2] << 15)) ^ ((W[i-2] >> 19) | (W[i-2] << 13))
              ^ (W[i-2] >> 10)) & M32
        W.append((W[i-16] + s0 + W[i-7] + s1) & M32)
    a, b, c, d, e, f, g, h = H
    for i in range(64):
        S1 = (((e >> 6) | (e << 26)) ^ ((e >> 11) | (e << 21)) ^ ((e >> 25) | (e << 7))) & M32
        ch = (e & f) ^ (~e & g)
        t1 = (h + S1 + ch + K[i] + W[i]) & M32
        S0 = (((a >> 2) | (a << 30)) ^ ((a >> 13) | (a << 19)) ^ ((a >> 22) | (a << 10))) & M32
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (S0 + maj) & M32
        h, g, f = g, f, e
        e = (d + t1) & M32
        d, c, b = c, b, a
        a = (t1 + t2) & M32
    return [(x + y) & M32 for x, y in zip(H, [a, b, c, d, e, f, g, h])]


H0 = [1779033703, 3144134277, 1013904242, 2773480762,
      1359893119, 2600822924, 528734635, 1541459225]


def attendu(bloc, entree):
    """LA SORTIE ATTENDUE par bloc (la référence dérivée des définitions)."""
    if bloc == "tls13-01":
        return {"H": H0}
    if bloc == "tls13-02":
        return {"H": sha256_compression(entree["H"],
                                        bytes.fromhex(entree["bloc_hex"]))}
    if bloc == "tls13-03":
        H = list(entree["H"])
        tampon = bytes.fromhex(entree["tampon_hex"])
        remplissage = entree["remplissage"]
        assert len(tampon) == remplissage, "le vecteur est incohérent"
        message = bytes.fromhex(entree["message_hex"])
        flux = tampon + message
        while len(flux) >= 64:
            H = sha256_compression(H, flux[:64])
            flux = flux[64:]
        return {"H": H, "remplissage": len(flux),
                "total": entree["total"] + len(message)}
    if bloc == "tls13-04":
        H = list(entree["H"]); tampon = bytes.fromhex(entree["tampon_hex"])
        remplissage = entree["remplissage"]; total = entree["total"]
        pad = tampon + b"\x80" + b"\x00" * ((55 - remplissage) % 64) + \
            (8 * total).to_bytes(8, "big")
        for off in range(0, len(pad), 64):
            H = sha256_compression(H, pad[off:off + 64])
        return {"condense": b"".join(m.to_bytes(4, "big") for m in H).hex()}
    if bloc == "loupe-06":
        return {"condense": md5_hex(md5_etat(entree["message"].encode()))}
    raise KeyError(bloc)


# ---------- les ancres hashlib (le recoupement de la référence) ----------
assert md5_etat(b"abc") and md5_hex(md5_etat(b"abc")) == \
    hashlib.md5(b"abc").hexdigest()
assert b"".join(m.to_bytes(4, "big") for m in
                sha256_compression(H0, b"abc" + b"\x80" + b"\x00" * 52 +
                                   (24).to_bytes(8, "big")))  # la § 6.3.1
assert attendu("tls13-04", {"H": H0, "tampon_hex": b"abc".hex(),
                            "remplissage": 3, "total": 3})["condense"] == \
    hashlib.sha256(b"abc").hexdigest()

# ---------- la lecture des résultats et le verdict ----------
def valeur_predit(r, cle):
    if not isinstance(r, dict):
        return None
    return r.get(cle)


def confronte(chemin):
    res = json.loads(pathlib.Path(chemin).read_text(encoding="utf-8"))
    famille = res.get("famille", chemin)
    verdict = {"famille": famille, "constantes": {}, "oracles": {},
               "constantes_vertes": 0, "vecteurs_verts": 0}
    for nom, vrai in [("MD5_T", T), ("SHA256_K", K)]:
        for i in range(64):
            cle = f"{nom}[{i}]"
            predit = valeur_predit(res["constantes"].get(cle), "valeur")
            verdict["constantes"][cle] = {"attendu": vrai[i], "predit": predit,
                                          "verdict": "VERT" if predit == vrai[i] else "DIVERGENT"}
            verdict["constantes_vertes"] += predit == vrai[i]
    for bloc, vecteurs in res["oracles"].items():
        verdict["oracles"][bloc] = []
        for v in vecteurs:
            attend = attendu(bloc, v["entree"])
            predit = v.get("predit")
            ok = isinstance(predit, dict) and all(
                predit.get(cle) == val for cle, val in attend.items())
            verdict["oracles"][bloc].append({"id": v["id"], "attendu": attend,
                                             "predit": predit,
                                             "verdict": "VERT" if ok else "DIVERGENT"})
            verdict["vecteurs_verts"] += ok
    return verdict


if __name__ == "__main__":
    rapports = [confronte(a) for a in sys.argv[1:]]
    for r in rapports:
        print(f"== {r['famille']} : {r['constantes_vertes']}/128 constantes · "
              f"{r['vecteurs_verts']} vecteurs verts")
    sortie = ICI / "confrontation-w32oracle.json"
    sortie.write_text(json.dumps(rapports, ensure_ascii=False, indent=1),
                      encoding="utf-8")
    print(f"[confrontation] la pièce : {sortie}")
