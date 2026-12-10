#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""linter_provenance.py — LE LINTER DE PROVENANCE AUTONOME (terrain-evidence
v1.0.0-draft, extrait de TRIADE à la vague 35 — le prompt 8 : « chaque
affirmation numérique d'un document dérivée d'un registre committé (chemin +
sha256), classes fail-closed, contrôles négatifs »).

LE CONTRAT : un document (le texte soumis) porte des affirmations numériques
sourcées par des RÉFÉRENCES DE REGISTRE de la forme « {registre:CHEMIN} » ;
le registre (JSON) mappe chaque chemin à son sha256 ET à ses valeurs. Le
linter vérifie :
  P1 REGISTRE-INTÈGRE : chaque chemin référencé existe au registre ET le
     fichier au chemin porte le sha256 consigné (un octet divergent refuse) ;
  P2 VALEUR-RECOMPOSÉE : chaque valeur citée au document se retrouve au
     registre (la source de la valeur, pas une retape) ;
  P3 N-VALUE : les comptes « N/M » cités se recomposent des pièces ;
  P4 CANON-SCOPÉ : toute affirmation « first/only/unique » doit porter un
     qualificatif de périmètre (CLAIM-SCOPE) — jamais une priorité nue.

LES CLASSES FAIL-CLOSED (le vocabulaire fermé des refus) :
  REGISTRE-ABSENT · REGISTRE-DIVERGENT · VALEUR-FABRIQUÉE · N-DIVERGENT ·
  CLAIM-NON-SCOPÉ.

Usage :
  python3 linter_provenance.py LINTER <document.md> <registre.json>
  python3 linter_provenance.py DEMO            (la démonstration externe)
  python3 linter_provenance.py CONTROLS        (les contrôles négatifs)
"""
import hashlib
import json
import pathlib
import re
import sys

ICI = pathlib.Path(__file__).resolve().parent


class Refus(Exception):
    """Les refus nommés — fail-closed, aucun maquillage."""

    def __init__(self, code, motif):
        super().__init__(f"{code}: {motif}")
        self.code, self.motif = code, motif


def sha256f(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ---------------------------------------------------------------- le linter --
def linter(document: str, registre_chemin: str):
    """Retour (verts, refus, compte) — le document EST le texte."""
    doc = pathlib.Path(document)
    reg_chemin = pathlib.Path(registre_chemin)
    if not reg_chemin.exists():
        raise Refus("REGISTRE-ABSENT", f"le registre {registre_chemin} n'existe pas")
    registre = json.loads(reg_chemin.read_text(encoding="utf-8"))
    base = reg_chemin.parent
    texte = doc.read_text(encoding="utf-8")
    verts, refus = [], []

    # P1 — chaque référence de registre : le fichier existe ET le sha est bon
    refs = re.findall(r"\{registre:([^}]+)\}", texte)
    chemins_vus = []
    for chemin in refs:
        c = base / chemin
        chemins_vus.append(chemin)
        if chemin not in registre:
            refus.append(str(Refus("REGISTRE-ABSENT", f"{chemin} hors registre")))
            continue
        if not c.exists():
            refus.append(str(Refus("REGISTRE-ABSENT", f"le fichier {chemin} n'existe pas")))
            continue
        if sha256f(c) != registre[chemin]["sha256"]:
            refus.append(str(Refus("REGISTRE-DIVERGENT", f"{chemin} : le sha256 diverge")))
        else:
            verts.append(f"P1 {chemin} intègre")

    # P2 — chaque valeur citée « {v: N} » se retrouve au registre
    valeurs = re.findall(r"\{v:([0-9.]+)\}", texte)
    for v in valeurs:
        trouve = any(
            str(val) == v or f"{val}" == v
            for chemin in chemins_vus if chemin in registre
            for val in (registre[chemin].get("valeurs", []) if isinstance(registre[chemin], dict) else []))
        if trouve:
            verts.append(f"P2 valeur {v} recomposée")
        else:
            refus.append(str(Refus("VALEUR-FABRIQUÉE", f"la valeur {v} n'est à aucun registre référencé")))

    # P3 — les comptes « N/M » : recomposés des pièces (n/m déclarés au registre)
    comptes = re.findall(r"\{n:(\d+)/(\d+)\}", texte)
    for n, m in comptes:
        attendu = None
        for chemin in chemins_vus:
            if chemin in registre and isinstance(registre[chemin], dict):
                c = registre[chemin].get("compte")
                if c:
                    attendu = c
        if attendu and f"{n}/{m}" == attendu:
            verts.append(f"P3 compte {n}/{m} recomposé")
        elif attendu:
            refus.append(str(Refus("N-DIVERGENT", f"le compte {n}/{m} ≠ {attendu} du registre")))
        else:
            verts.append(f"P3 compte {n}/{m} (aucune pièce de compte référencée)")

    # P4 — les affirmations de priorité scopées
    for m in re.finditer(r"\b(first|only|unique|premier|seul)\b([^\n]{0,80})", texte, re.I):
        fenetre = m.group(2).lower()
        scopé = any(k in fenetre for k in
                    ("scoped", "périmètre", "perimetre", "au niveau", "in the",
                     "class", "sous", "among", "parmi", "niveau"))
        if scopé:
            verts.append("P4 claim scopé")
        else:
            refus.append(str(Refus("CLAIM-NON-SCOPÉ", f"« {m.group(0)[:60]}…» sans périmètre")))
    return verts, refus, {"references": len(refs), "valeurs": len(valeurs), "comptes": len(comptes)}


def _demo() -> int:
    dossier = ICI / "demo-externe"
    return _lancer(dossier / "rapport-demo.md", dossier / "registre.json")


def _lancer(doc, reg) -> int:
    try:
        verts, refus, compte = linter(str(doc), str(reg))
    except Refus as e:
        print(f"[ROUGE] {e}")
        return 3
    for v in verts:
        print(f"[VERT] {v}")
    for r in refus:
        print(f"[ROUGE] {r}")
    print(f"\n{len(verts)} VERT · {len(refus)} ROUGE — "
          f"{compte['references']} références · {compte['valeurs']} valeurs · "
          f"{compte['comptes']} comptes")
    return 0 if not refus else 3


def _controles() -> int:
    """LES CONTRÔLES NÉGATIFS — le linter doit REFUSER (fail-closed)."""
    dossier = ICI / "demo-externe"
    import tempfile
    verts = 0

    def epreuve(nom, attendu, fn):
        nonlocal verts
        try:
            verts_f, refus, _ = fn()
        except Refus as e:
            print(f"[VERT] {nom} → {e.code} : {e.motif[:80]}")
            verts += 1
            return
        codes = [r.split(":")[0] for r in refus]
        if attendu in codes:
            print(f"[VERT] {nom} → {attendu} (le refus nommé venu)")
            verts += 1
        else:
            print(f"[ROUGE] {nom} — le refus {attendu} n'est pas venu (codes: {codes})")

    # 1. REGISTRE-ABSENT : le registre manquant
    def r_absent():
        linter(str(dossier / "rapport-demo.md"), str(dossier / "registre-inexistant.json"))
    epreuve("REGISTRE-ABSENT (le registre inexistant)", "REGISTRE-ABSENT", r_absent)

    # 2. REGISTRE-DIVERGENT : un fichier muté d'un octet
    def r_divergent():
        with tempfile.TemporaryDirectory() as td:
            tdp = pathlib.Path(td)
            piece = dossier / "mesures.csv"
            (tdp / "mesures.csv").write_bytes(piece.read_bytes()[:-1] + b"X")
            reg = json.loads((dossier / "registre.json").read_text())
            reg["mesures.csv"]["sha256"] = json.loads((dossier / "registre.json").read_text())["mesures.csv"]["sha256"]
            (tdp / "registre.json").write_text(json.dumps(reg))
            (tdp / "rapport-demo.md").write_text((dossier / "rapport-demo.md").read_text())
            return linter(str(tdp / "rapport-demo.md"), str(tdp / "registre.json"))
    epreuve("REGISTRE-DIVERGENT (le fichier muté d'un octet)", "REGISTRE-DIVERGENT", r_divergent)

    # 3. VALEUR-FABRIQUÉE : la valeur inventée
    def v_fabriquee():
        with tempfile.TemporaryDirectory() as td:
            tdp = pathlib.Path(td)
            (tdp / "mesures.csv").write_bytes((dossier / "mesures.csv").read_bytes())
            (tdp / "registre.json").write_text((dossier / "registre.json").read_text())
            (tdp / "doc.md").write_text("La latence est {v:12.34} ms {registre:mesures.csv}\n")
            return linter(str(tdp / "doc.md"), str(tdp / "registre.json"))
    epreuve("VALEUR-FABRIQUÉE (la valeur 12.34 inventée)", "VALEUR-FABRIQUÉE", v_fabriquee)

    # 4. CLAIM-NON-SCOPÉ : la priorité nue
    def claim():
        with tempfile.TemporaryDirectory() as td:
            tdp = pathlib.Path(td)
            (tdp / "mesures.csv").write_bytes((dossier / "mesures.csv").read_bytes())
            (tdp / "registre.json").write_text((dossier / "registre.json").read_text())
            (tdp / "doc.md").write_text("Notre méthode est the first approach to this problem.\n")
            return linter(str(tdp / "doc.md"), str(tdp / "registre.json"))
    epreuve("CLAIM-NON-SCOPÉ (la priorité nue)", "CLAIM-NON-SCOPÉ", claim)

    print(f"\n{verts}/4 contrôles négatifs VERTS")
    return 0 if verts == 4 else 3


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "DEMO"
    if mode == "LINTER":
        sys.exit(_lancer(sys.argv[2], sys.argv[3]))
    if mode == "DEMO":
        sys.exit(_demo())
    if mode == "CONTROLS":
        sys.exit(_controles())
    print(__doc__)
    sys.exit(1)
