#!/usr/bin/env python3
import hashlib, os, sys
MD5, SHA, OCT = "f4ffd7c4e864360fb77fdcfe910b9e06", "8f9c926b2ce165e77db14c8e723f9cb1a7a62251d9bac0ee84599351a80afebe", 169683026
P = [("TRIADE_complet_v0.42.0.zip.part1", 84841513, "a1262e87a20c1f67e57e171015460e82"), ("TRIADE_complet_v0.42.0.zip.part2", 84841513, "307be765a99213528431a961d762909b")]
def emp(c, a):
    h = hashlib.new(a)
    with open(c, "rb") as f:
        for b in iter(lambda: f.read(4194304), b""):
            h.update(b)
    return h.hexdigest()
ok = all(os.path.getsize(n) == t and emp(n, "md5") == m for n, t, m in P)
if not ok:
    sys.exit(1)
with open("TRIADE_complet_v0.42.0.zip", "wb") as o:
    for nom, _, _ in P:
        with open(nom, "rb") as f:
            o.write(f.read())
sys.exit(0 if emp("TRIADE_complet_v0.42.0.zip", "md5") == MD5 else 1)
