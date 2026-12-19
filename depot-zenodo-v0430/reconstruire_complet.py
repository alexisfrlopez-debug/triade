#!/usr/bin/env python3
import hashlib, os, sys
MD5, SHA, OCT = "407c15300be4888c07ea951d92d457f1", "b59ca1eff1451b4b139f685b12fa49ecd97977ceb863e2951ef49f69551ac815", 393902588
P = [["TRIADE_complet_v0.43.0.zip.part1", 98475647, "65a794814d8a8ff95889306a8f89ee89"], ["TRIADE_complet_v0.43.0.zip.part2", 98475647, "c04a5dd57ff1d8d54880cdf733516370"], ["TRIADE_complet_v0.43.0.zip.part3", 98475647, "876b3101d5268f0adb6e9a908bf2bbb7"], ["TRIADE_complet_v0.43.0.zip.part4", 98475647, "a367be920494504f08d03ffe3a1ce8a7"]]
def emp(c, a):
    h = hashlib.new(a)
    with open(c, "rb") as f:
        for b in iter(lambda: f.read(4194304), b""):
            h.update(b)
    return h.hexdigest()
ok = all(os.path.getsize(n) == t and emp(n, "md5") == m for n, t, m in P)
if not ok:
    sys.exit(1)
with open("TRIADE_complet_v0.43.0.zip", "wb") as o:
    for nom, _, _ in P:
        with open(nom, "rb") as f:
            o.write(f.read())
sys.exit(0 if emp("TRIADE_complet_v0.43.0.zip", "md5") == MD5 else 1)
