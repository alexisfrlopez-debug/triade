#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""La confrontation de la session de calibration F/L (N=2) — le recalcul.

Le rendu du réplicateur (upload/calibration_ann2.csv, PIÈCE INTACTE) confronté
au scellé du développeur original (la chaîne canonique révélée à l'ouverture).
Zéro valeur typée à la main : la table se recompose des deux pièces brutes.
"""
import csv
import hashlib
import io
import sys

RENDU = "/home/z/my-project/upload/calibration_ann2.csv"
LIGNE_SCELLEE = "849fc0a874c6949005e2fcff86e8d653e3bdc57b5cf97983c45f5acaff856535"
CHAINE_CANONIQUE = "C01=L1;C02=L1;C03=L2;C04=F5;C05=L3;C06=L3;C07=F4;C08=F3;C09=L1;C10=F4"

# 1. LA VÉRIFICATION DU SCELLÉ (l'empreinte, devant témoin)
emp = hashlib.sha256(CHAINE_CANONIQUE.encode("utf-8")).hexdigest()
print("== LE SCELLÉ ==")
print(f"chaîne révélée : {CHAINE_CANONIQUE}")
print(f"sha256 rendu   : {emp}")
print(f"ligne scellée  : {LIGNE_SCELLEE}")
print(f"VERDICT        : {'IDENTIQUE — le scellé tient' if emp == LIGNE_SCELLEE else 'ÉCART — À NOMMER'}")

# 2. LA LECTURE DU RENDU (la pièce intacte du réplicateur)
with open(RENDU, "rb") as f:
    octets = f.read()
print("\n== LE RENDU (pièce intacte) ==")
print(f"{len(octets)} octets, UTF-8, l'en-tête exacte « id,classe » : "
      f"{octets.split(b'\n')[0].decode() == 'id,classe'}")

maitre = dict(p.split("=") for p in CHAINE_CANONIQUE.split(";"))
replicateur = {}
with io.StringIO(octets.decode("utf-8")) as f:
    for row in csv.reader(f):
        if row and row[0] != "id":
            replicateur[row[0]] = row[1]

# 3. LES DIX PAIRES LUES UNE À UNE
noms = {
    "C01": "[CHEMIN-PUBLIÉ]", "C02": "[HORS-BORNÉ]", "C03": "[SLOT-DÉPASSÉ]",
    "C04": "[SESSION-COUPÉE]", "C05": "[SONDE-PYTHON]", "C06": "[T0-PÉRIMÉ]",
    "C07": "[CORBEILLE-VIDE]", "C08": "[SONDE-EXE]", "C09": "[ÉMISSION-REFUSÉE]",
    "C10": "[RÉCEPTION-COUPÉE]",
}
print("\n== LES DIX PAIRES ==")
print(f"{'cas':<5}{'nom':<20}{'scellé (maître)':<18}{'rendu (réplicateur)':<22}verdict")
accords, desaccords = [], []
for cid in [f"C{i:02d}" for i in range(1, 11)]:
    m, r = maitre[cid], replicateur.get(cid, "ABSENT")
    ok = (m == r)
    (accords if ok else desaccords).append(cid)
    print(f"{cid:<5}{noms[cid]:<20}{m:<18}{r:<22}{'ACCORD' if ok else 'DÉSACCORD'}")

print(f"\naccords     : {len(accords)}/10 -> {', '.join(accords)}")
print(f"désaccords  : {len(desaccords)}/10 -> {', '.join(desaccords)}")
print(f"accord brut : {len(accords)}/10 = {len(accords)/10:.0%}")
print(f"κ           : JAMAIS calculé — n = 10 < 50 (la garde du calculateur le "
      f"refuse par construction ; la session n'est pas un examen)")
