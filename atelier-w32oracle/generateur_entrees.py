#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""generateur_entrees.py — LES ENTRÉES ÉPINGLÉES du kit oracle W32 (le bac).

Génère entrees-epinglees.json : les entrées des vecteurs d'oracle PAR BLOC
(les sorties JAMAIS — le modèle les prédit, la confrontation vit au labo).

LA GRAINE : 20261202 (consignée au présent, AVANT toute mesure — la règle
du plan gelé PLAN-W32ORACLE.md). Les vecteurs dorés (les vecteurs RFC 1321
de loupe-06, le premier bourrement SHA-256 de tls13-02, l'état « abc » de
tls13-04) sont CONNUS DU PUBLIC — les aléatoires seedés complètent.

Le présent vit AU BAC (la génération des entrées) ; la pièce épinglée au
kit est le JSON produit — les entrées, RIEN QUE les entrées.
"""
import hashlib
import json
import random

GRAINE = 20261202
rng = random.Random(GRAINE)

H0 = None  # jamais importé d'aucune table : les entrées TLS partent de
           # l'état du contrat tls13-01 (les HUIT constantes y vivent —
           # le kit les donne au modèle, elles sont PUBLIQUES au contrat)


def hexl(b: bytes) -> str:
    return b.hex()


def u32_alea():
    return rng.randrange(2 ** 32)


# ---- tls13-02 : (H, bloc) → H' — V1 le bourrement de « abc » (public),
#      V2-V4 seedés (H aléatoire, bloc aléatoire)
entrees = {"graine": GRAINE, "blocs": {}}

# l'état initial public du contrat tls13-01 (les valeurs du contrat)
H0_CONTRAT = [1779033703, 3144134277, 1013904242, 2773480762,
              1359893119, 2600822924, 528734635, 1541459225]

# V1 : le bloc de bourrement FIPS de « abc » (56 zéros implicites) :
# « abc » + 0x80 + zéros + la longueur 24 bits (3 octets → 0x18) — LE
# vecteur public de la § 6.3.1, l'entrée que tout manuel connaît.
bloc_abc = b"abc" + b"\x80" + b"\x00" * 52 + (24).to_bytes(8, "big")
entrees["blocs"]["tls13-02"] = {
    "schema_sortie": {"H": "8 entiers u32"},
    "vecteurs": [
        {"id": "V1-bourrement-abc", "H": H0_CONTRAT, "bloc_hex": hexl(bloc_abc)},
        {"id": "V2-seede", "H": [u32_alea() for _ in range(8)],
         "bloc_hex": hexl(rng.randbytes(64))},
        {"id": "V3-seede", "H": [u32_alea() for _ in range(8)],
         "bloc_hex": hexl(rng.randbytes(64))},
        {"id": "V4-seede", "H": [u32_alea() for _ in range(8)],
         "bloc_hex": hexl(rng.randbytes(64))},
    ]}

# ---- tls13-01 : l'init — V1 le contexte vierge (la sortie vit au contrat)
entrees["blocs"]["tls13-01"] = {
    "schema_sortie": {"H": "8 entiers u32"},
    "vecteurs": [{"id": "V1-init", "contexte": "vierge (112 o accessibles)"}]}

# ---- tls13-03 : (H, tampon, remplissage, total, message) →
#      (H', remplissage', total') — V1 « abc »×25 (75 o : UN bloc plein
#      absorbé, 11 au tampon)
msg_v1 = b"abc" * 25


def vecteur_absorption(h, message):
    remplissage = rng.randrange(0, 56)          # un état partiel plausible
    tampon = rng.randbytes(remplissage)
    return {"H": h, "tampon_hex": hexl(tampon), "remplissage": remplissage,
            "total": rng.randrange(2 ** 32), "message_hex": hexl(message)}


entrees["blocs"]["tls13-03"] = {
    "schema_sortie": {"H": "8 entiers u32", "remplissage": "entier",
                      "total": "entier u64"},
    "vecteurs": [
        {"id": "V1-abc-x25", "H": H0_CONTRAT, "tampon_hex": "",
         "remplissage": 0, "total": 0, "message_hex": hexl(msg_v1)},
        {"id": "V2-seede", **vecteur_absorption([u32_alea() for _ in range(8)],
                                                rng.randbytes(200))},
        {"id": "V3-seede", **vecteur_absorption([u32_alea() for _ in range(8)],
                                                rng.randbytes(331))},
    ]}

# ---- tls13-04 : (H, tampon, remplissage, total) → le condensé final
#      V1 l'état « abc » (le vecteur public de la § 6.3.1)
entrees["blocs"]["tls13-04"] = {
    "schema_sortie": {"condense": "hex 64 caractères (32 octets)"},
    "vecteurs": [
        {"id": "V1-abc", "H": H0_CONTRAT, "tampon_hex": hexl(b"abc"),
         "remplissage": 3, "total": 3},
        {"id": "V2-seede", "H": [u32_alea() for _ in range(8)],
         "tampon_hex": hexl(rng.randbytes(rng.randrange(1, 64))),
         "remplissage": 0, "total": rng.randrange(2 ** 40)},
        {"id": "V3-seede", "H": [u32_alea() for _ in range(8)],
         "tampon_hex": hexl(rng.randbytes(rng.randrange(1, 64))),
         "remplissage": 0, "total": rng.randrange(2 ** 40)},
    ]}

# ---- loupe-06 : LES SEPT VECTEURS RFC 1321 ( publics — le contrat V1)
rfc1321 = ["", "a", "abc", "message digest",
           "abcdefghijklmnopqrstuvwxyz",
           "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789",
           "1234567890" * 8]
entrees["blocs"]["loupe-06"] = {
    "schema_sortie": {"condense": "hex 32 caractères (16 octets)"},
    "vecteurs": [{"id": f"V{i+1}-rfc1321", "message": m} for i, m in
                 enumerate(rfc1321)]}

with open("entrees-epinglees.json", "w", encoding="utf-8") as f:
    json.dump(entrees, f, indent=1, ensure_ascii=False)
print(f"[entrees] graine {GRAINE} — {sum(len(b['vecteurs']) for b in entrees['blocs'].values())} "
      f"vecteurs épinglés aux 5 blocs (les sorties JAMAIS)")
