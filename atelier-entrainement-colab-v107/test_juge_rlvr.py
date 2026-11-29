#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE TEST LOCAL DU JUGE RLVR — les fonctions VERBATIM du moteur_campagne.py
(les gabarits, les validateurs, le juge D264) éprouvées CONTRE LES VRAIES
PIÈCES du kit v102 : les attendus passent VERT, les violations REFUSÉES nommées.
(Aucun torch requis : le juge est pur — la génération/la marche vivront au bord.)"""
import json
import pathlib
import sys

KIT = pathlib.Path("/home/z/my-project/v107/kit-v102-extrait")
sys.path.insert(0, str(KIT))

import moteur_campagne as mc

verts, rouges = 0, 0


def check(nom, cond, detail=""):
    global verts, rouges
    if cond:
        verts += 1
        print(f"  VERT  {nom}")
    else:
        rouges += 1
        print(f"  ROUGE {nom} — {detail}")


# 0 · le manifeste du kit recoupé AU CHARGEMENT
print("=== LE MANIFESTE DU KIT (recoupé au chargement) ===")
mc.manifeste(verifier=True)
check("le manifeste des 25 pièces", True)

# 1 · LE JUGE D264 (l'empreinte consignée — JUGE-MODIFIÉ le refus)
print("=== LE JUGE D264 ===")
m = mc._juge()
check("le juge importé à l'empreinte 9fc325e2…", True)

# 2 · LES 18 ÉDITER (attendus VERT ; violations REFUSÉES)
print("=== LES 18 TÂCHES ÉDITER (le gabarit + la validation + l'expansion) ===")
taches = json.loads(mc.TACHES_FICHIER.read_text(encoding="utf-8"))
check("les 18 tâches", len(taches) == 18, f"{len(taches)}")
n_verts_ed = 0
for t in taches:
    notation = (mc.NOTATIONS / f"{t['bloc']}.asm").read_text(encoding="utf-8")
    emp = mc.sha256_texte(notation)
    prompt = mc.prompt_tache(t, notation, emp)
    attendu = json.dumps({"op": "substituer", "dst": t["bloc"],
                          "offset": t["ligne_index"], "src": t["nouvelle"]},
                         ensure_ascii=False)
    try:
        obj = mc.valider(attendu, t, notation, emp)
        mc.expander(t, obj, notation)
        n_verts_ed += 1
    except mc.Refus as r:
        check(f"l'attendu {t['bloc']}", False, f"{r.nom} : {r.detail[:80]}")
check("les attendus des 18 ÉDITER passent VERT (round-trip compris)",
      n_verts_ed == 18, f"{n_verts_ed}/18")
check("le prompt porte le consigne et le schéma",
      "OPÉRATION ÉDITER" in prompt and "substituer" in prompt)

# les violations (le canari du RLVR)
notation0 = (mc.NOTATIONS / f"{taches[0]['bloc']}.asm").read_text(encoding="utf-8")
emp0 = mc.sha256_texte(notation0)
v1 = json.dumps({"op": "modifier", "dst": taches[0]["bloc"], "offset": 1, "src": "x"})
v2 = json.dumps({"op": "substituer", "dst": taches[0]["bloc"], "offset": 99999, "src": "x"})
try:
    mc.valider(v1, taches[0], notation0, emp0)
    check("la violation op-hors-enum refusée", False, "passée")
except mc.Refus as r:
    check(f"la violation op-hors-enum refusée ({r.nom})", r.nom == "SCHÉMA-VIOLÉ")
try:
    mc.valider(v2, taches[0], notation0, emp0)
    check("la violation offset-hors-plage refusée", False, "passée")
except mc.Refus as r:
    check(f"la violation offset-hors-plage refusée ({r.nom})", r.nom == "SCHÉMA-VIOLÉ")

# 3 · LES 18 AJOUTER (le gabarit + le juge : les fixtures VERT, les mutants REFUSÉS)
print("=== LES 18 POINTEURS AJOUTER (le juge D264) ===")
honnetes, mutes = m.fixtures()
check("les 18 pointeurs", len(honnetes) == 18)
n_verts_aj = 0
for i, tache in enumerate(honnetes):
    ligne = m.expanse(tache, m.DICO)
    prompt = mc.prompt_ajouter(tache, ligne, m.DICO, 1, None)
    reponse = json.dumps(tache, ensure_ascii=False)
    try:
        p = mc.valider_schema_client(reponse)
        r = m.boucle_reparation(p, m.DICO)
        if r["verdict"] == "VERT":
            n_verts_aj += 1
    except mc.RefusPipeline as rp:
        check(f"la fixture {i+1}", False, rp.code)
check("les 18 fixtures passent VERT au juge", n_verts_aj == 18, f"{n_verts_aj}/18")
check("le prompt ajouter porte la ligne canonique et l'offset",
      "OPÉRATION AJOUTER" in prompt and "À L'OFFSET" in prompt)

# la réponse FAUTIVE DU RUN v1067 (l'imm en chaîne — la cause nommée des 4 refus)
fautif = json.dumps({"op": "add", "dst": {"type": "reg", "valeur": "eax"},
                     "offset": 260, "src": {"type": "imm", "valeur": "0x2a"}},
                    ensure_ascii=False)
try:
    p = mc.valider_schema_client(fautif)
    r = m.boucle_reparation(p, m.DICO)
    check("la réponse fautive du v1067 (imm en chaîne) REFUSÉE",
          r["verdict"] != "VERT", "passée VERT !")
    if r["verdict"] != "VERT":
        print(f"        → les classes : {r['classes_converties']}")
except mc.RefusPipeline as rp:
    check(f"la réponse fautive du v1067 REFUSÉE ({rp.code})", True)

# les mutants (le canari du RLVR — chacun REFUSÉ AU PREMIER TOUR, la classe
# nommée ; ID-INCONNU et EXPANSION-DIVERGENTE sont réparés ensuite par le
# protocole même — le refus du premier tour est le canari)
for classe, p in mutes.items():
    journal_reparation = []
    r = m.boucle_reparation(p, m.DICO, journal_reparation)
    premier = journal_reparation[0] if journal_reparation else None
    check(f"le mutant {classe} refusé au premier tour (la classe nommée)",
          bool(premier and classe in premier.get("verdict", "")),
          f"journal: {journal_reparation[:1]}")

# 4 · LA RÉPONSE EXACTE vs BIEN-FORMÉE-SEULE (les colonnes du journal RLVR)
print("=== LES COLONNES DU JOURNAL (exact vs bien-formé-seul) ===")
t1 = honnetes[0]
ligne1 = m.expanse(t1, m.DICO)
bien_seul = json.dumps({"op": "mov", "dst": {"type": "reg", "valeur": "ebx"},
                        "src": {"type": "cst", "valeur": "CST-001"},
                        "offset": t1["offset"]}, ensure_ascii=False)
p = mc.valider_schema_client(bien_seul)
r = m.boucle_reparation(p, m.DICO)
check("la réponse bien-formée-seule passe VERT (l'instrument le permet — nommé)",
      r["verdict"] == "VERT")
check("la colonne EXACT la nomme (texte != ligne canonique)",
      r["texte"] != ligne1, f"r['texte'] == {r['texte']!r} vs {ligne1!r}")

print()
print("=" * 60)
print(f"LE VERDICT : {verts} VERT · {rouges} ROUGE")
sys.exit(0 if rouges == 0 else 1)
