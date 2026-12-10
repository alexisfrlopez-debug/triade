#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE BATISSEUR DU KIT v1071 (TRIADE_kit_entrainement_v1071.zip) :
les ONZE pièces du kit v1063 BYTE-BYTE + LE PLAN GELÉ (PLAN-V107-RLVR.md) +
L'AMENDEMENT (AMENDEMENT-V107-RLVR.md) + L'AMENDEMENT DU RUN VIVANT
(AMENDEMENT-V1071-RLVR-RUNTIME.md — les réparations d'implémentation du premier
run, le plan gelé inchangé) + LE MANIFESTE (l'inventaire intégral avec
l'empreinte des scripts embarqués au notebook)."""
import hashlib
import json
import pathlib
import zipfile

ICI = pathlib.Path("/home/z/my-project/v107")
SRC = ICI / "kit-v1063-extrait"
DEST = ICI / "kit-v1071"
DEST.mkdir(parents=True, exist_ok=True)


def sha256f(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for m in iter(lambda: f.read(1 << 20), b""):
            h.update(m)
    return h.hexdigest()


# 1 · les ONZE pièces du v1063 BYTE-BYTE
pieces = []
for p in sorted(SRC.rglob("*")):
    if p.is_file() and p.name != "MANIFESTE-KIT-ENTRAINEMENT.json":
        rel = p.relative_to(SRC)
        dest = DEST / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(p.read_bytes())
        pieces.append({"chemin": str(rel), "octets": p.stat().st_size,
                       "sha256": sha256f(p), "origine": "kit v1063 byte-byte"})
        print(f"  [kit] {rel} — byte-byte ({p.stat().st_size} o)")

# 2 · LE PLAN GELÉ + LES DEUX AMENDEMENTS
for nom in ("PLAN-V107-RLVR.md", "AMENDEMENT-V107-RLVR.md", "AMENDEMENT-V1071-RLVR-RUNTIME.md"):
    src = ICI / nom
    (DEST / nom).write_bytes(src.read_bytes())
    pieces.append({"chemin": nom, "octets": src.stat().st_size,
                  "sha256": sha256f(src), "origine": "v107 — le gel du plan (le commit b60ae23359 d'abord)"
                  if nom.startswith("PLAN") else
                  ("v107 — l'étape RLVR ajoutée" if nom.endswith("RLVR.md") else
                   "v1071 — les leçons du premier run vivant (les réparations d'implémentation, le gel inchangé)")})
    print(f"  [kit] {nom} — {src.stat().st_size} o · sha {sha256f(src)[:16]}…")

# 3 · l'inventaire des scripts EMBARQUÉS AU NOTEBOOK (vérifiables au bord)
def sha_sans_wf(p):
    lignes = pathlib.Path(p).read_text(encoding="utf-8").split("\n")
    if lignes and lignes[0].startswith("%%writefile"):
        lignes = lignes[1:]
    return hashlib.sha256("\n".join(lignes).encode("utf-8")).hexdigest()

scripts = {
    "triade_train.py": {"sha256": sha256f(ICI / "triade_train_v1066.py"),
                        "statut": "byte-byte le v1063/v1066 — LA MACHINERIE importée"},
    "triade_fusion_gguf.py": {"sha256": "349b0d9509b26b27faea00e85d22d71428771dbb81328458c5eb53d38ad4e42b",
                              "statut": "byte-byte — ABSENTE du run v107 (la commande du maître)"},
    "triade_coffre.py": {"sha256": "c2c405b1d42ea4757ab76c7abb81e7aeb10fc996287f781d5fc88489cdb46033",
                         "statut": "byte-byte — le retour au coffre (ETAPE-2B et ETAPE-4)"},
    "triade_rlvr.py": {"sha256": sha256f(ICI / "triade_rlvr.py"),
                       "statut": "L'ÉTAPE AJOUTÉE (l'amendement § 1) — RÉPARÉE v1071 (l'amendement V1071 § 1 : la clé runtime, le défaut de dispositifs, le canari enveloppé)"},
    "lanceur.sh": {"sha256": sha_sans_wf(ICI / "lanceur_v107.sh"),
                   "statut": "LE SÉQUENCEUR ÉVOLUÉ (l'amendement § 3)"},
    "veilleur.py": {"sha256": sha256f(ICI / "stage" / "veilleur.py"),
                    "statut": "v1066 PORTÉ v1071 — LA PIÈCE VIDE (l'amendement V1071 § 4 : la session resumable close sans corps, Content-Range: bytes */0 — les marqueurs atteignent le dossier)"},
}
print(f"  [kit] l'inventaire des scripts : {len(scripts)}")

manifeste = {
    "kit": "TRIADE_kit_entrainement_v1071",
    "sha_plan": sha256f(ICI / "PLAN-V107-RLVR.md"),
    "plan": "PLAN-V107-RLVR.md — GELÉ le 29/11/2026 sur la commande du maître "
            "(« ok pour la suite ») ; le corps §1-§7 byte-byte le projeté de l'Entrée 470 ; "
            "le commit git b60ae23359 AVANT toute mesure (la loi du plan gelé)",
    "amendements": [
        "terrain.11 (AMENDEMENT-V106-TERRAIN11.md — le T4 ne porte pas les logits du prompt ; "
        "la perte sur la réponse seule demeure, conduite à logits_to_keep + tronçons de 1024)",
        "terrain.12 (AMENDEMENT-V1063-TERRAIN12.md — le chemin fp32 de peft mesuré au second "
        "refus (les 912 MiB à bnb.py:549) et l'allocateur né sans segments extensibles sur le "
        "noyau recyclé ; la cane NOYAU-SALE + l'autocast fp16 du pas + l'hygiène)",
        "terrain.13 (AMENDEMENT-V1064-TERRAIN13.md — le monstre nommé refusé à SA SECONDE "
        "VISITE ; LE REPLI NOMMÉ DU PLAN § 7 : l'exclusion de ajouter-v3-i26111705-t1 seul)",
        "rlvr (AMENDEMENT-V107-RLVR.md — L'ÉTAPE RLVR AJOUTÉE : la boucle au juge au bord, la "
        "généalogie de la base, le séquenceur évolué nommé, les gardes reconduites)",
        "rlvr-runtime (AMENDEMENT-V1071-RLVR-RUNTIME.md — LES LEÇONS DU PREMIER RUN VIVANT : la clé runtime au nom d'adaptateur, le défaut croisé de dispositifs, le canari à la tâche enveloppée, la cellule généalogie porte gguf, la dérive de dépôt au saut final (la racine à l'extracteur), la pièce vide du veilleur — le plan gelé INCHANGÉ)",
    ],
    "scripts_embarques_au_notebook": scripts,
    "pieces": pieces,
    "verts_attendus": 17,
    "note": "les onze pièces du v1063 sont byte-byte (le plan v106, les trois amendements "
            "terrain, le LISEZMOI, les recettes GYM, le dataset v2.1) ; l'étape RLVR s'ajoute "
            "(l'amendement) ; la base est le CONTINU adapter-dpo-v1 porté par la généalogie "
            "GGUF F16 → PEFT (la cellule du notebook, numpy pur) — JAMAIS la base nue",
}
(DEST / "MANIFESTE-KIT-ENTRAINEMENT.json").write_text(
    json.dumps(manifeste, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  [kit] le manifeste posé ({len(pieces)} pièces + {len(scripts)} scripts)")

# 4 · LE ZIP
nom_zip = ICI / "TRIADE_kit_entrainement_v1071.zip"
with zipfile.ZipFile(nom_zip, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(DEST.rglob("*")):
        if p.is_file():
            z.write(p, str(p.relative_to(DEST)))
print(f"  [kit] LE ZIP posé : {nom_zip.name} ({nom_zip.stat().st_size} o) · "
      f"sha256 {sha256f(nom_zip)}")
