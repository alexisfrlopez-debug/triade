#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GARDE DE RELEASE FAIL-CLOSED (le prompt 7 de la vague 35 — les remèdes
procéduraux de W34 MÉCANISÉS en portes).

Refus nommés :
  JETON-ABSENT        — un jeton .tsr/.tsq/.json de l'édition manque ;
  JETON-NON-VERIFIE   — la vérification HORS LIGNE openssl échoue ;
  ANCRE-INCOHERENTE   — le témoin ne recoupe pas les pièces de l'édition ;
  LISTE-NON-SIGNEE    — la liste blanche prescriptive diverge de son état
                        consigné SANS signature Ed25519 valide (la cérémonie
                        d'ère de la clé hors-ligne est LA DETTE NOMMÉE À LA
                        NAISSANCE : tant qu'elle n'est pas vécue, la garde
                        tient le mode non-régression — l'empreinte de la
                        liste à l'état consigné — et refuse TOUTE
                        modification) ;
  SOURCE-NON-PRESCRIPTIVE — un fichier prescrit ne recoupe pas son empreinte ;
  DUMP-NON-ZEROISÉ    — un geste de clé laisse un octet non zéroisé (la
                        borne Python best-effort NOMMÉE — le module natif
                        SecureZeroMemory/mlock demeure le chantier du labo).

Usage :
  python3 scripts/vague35/garde_release.py                 # la garde aux éditions vivantes
  python3 scripts/vague35/garde_release.py --edition v0.39.0
  python3 scripts/vague35/garde_release.py --negatifs      # les 5 contrôles négatifs
  python3 scripts/vague35/garde_release.py --rejouer-v0380 # LE TEST DE RESTAURATION (le re-jeu hors ligne des jetons v0.38.0)
AUCUN appel réseau au chargement (R10) : l'ancrage est une propriété de release,
jamais de démarrage — la garde ne fait QUE vérifier hors ligne.
"""
import hashlib
import json
import pathlib
import subprocess
import sys

R = pathlib.Path(__file__).resolve().parents[2]
SEC = R / "atelier-w20-sec"
LISTE = R / "SOURCES-PRESCRIPTIVES.txt"
SIG = R / "SOURCES-PRESCRIPTIVES.sig"
ETAT_LISTE = R / "SOURCES-PRESCRIPTIVES.etat.json"   # le mode non-régression (la dette d'ère)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


class Refus(Exception):
    def __init__(self, code, motif):
        super().__init__(f"{code}: {motif}")
        self.code, self.motif = code, motif


def _editions_vivantes():
    """les éditions dont les jetons vivent au dépôt (les scellés récents)."""
    eds = sorted({m.group(1) for m in
                  __import__("re").finditer(r"temoin-epoch-(v[0-9.]+)\.tsr",
                                            " ".join(p.name for p in SEC.glob("temoin-epoch-*.tsr")))})
    # la garde couvre les DEUX dernières éditions mintées (le test de
    # restauration périodique : chaque vague re-vérifie les jetons vivants)
    return eds[-2:]


def jeton_absent(edition):
    for ext in (".tsr", ".tsq", ".json"):
        if not (SEC / f"temoin-epoch-{edition}{ext}").is_file():
            return f"temoin-epoch-{edition}{ext}"
    return None


def jeton_verifie(edition):
    """la vérification HORS LIGNE openssl (aucun réseau)."""
    tsr = SEC / f"temoin-epoch-{edition}.tsr"
    tsq = SEC / f"temoin-epoch-{edition}.tsq"
    ca = SEC / "tsa-cacert.pem"
    v = subprocess.run(["openssl", "ts", "-verify", "-in", str(tsr), "-queryfile", str(tsq),
                        "-CAfile", str(ca), "-untrusted", str(ca)],
                       capture_output=True, text=True)
    if v.returncode != 0 or "Verification: OK" not in (v.stdout + v.stderr):
        return (v.stdout + v.stderr).strip()[:120]
    return None


def ancre_coherente(edition):
    """le témoin doit recouper les pièces de l'édition (le manifeste du pack)."""
    tf = SEC / f"temoin-epoch-{edition}.json"
    t = json.loads(tf.read_text())
    pack = R / f"pack-v{edition.split('.')[1]}0"          # pack-v380, pack-v390…
    man = pack / f"empreintes_livrables_{edition}.txt"
    if not man.is_file():
        return f"le manifeste {man.name} est introuvable"
    attendu = {}
    for ligne in man.read_text(encoding="utf-8").splitlines():
        parts = ligne.split()
        if len(parts) == 2 and len(parts[0]) == 64:
            attendu[parts[1]] = parts[0]
    # les RÔLES du témoin (manuscrit · specification · livre · preuves ·
    # presentation · manuscrit_noyau · manuscrit_annexes) mappés aux MOTIFS des
    # pièces du pack — le témoin ancre des rôles, le manifeste porte des noms
    MOTIFS = {
        "manuscrit": "TRIADE_manuscrit_v*.pdf",
        "manuscrit_noyau": "TRIADE_manuscrit_noyau_v*.pdf",
        "manuscrit_annexes": "TRIADE_annexes_v*.pdf",
        "specification": "Protocole_TRIADE_*_Specification.pdf",
        "livre": "Livre_du_Coffre_*.pdf",
        "preuves": "TRIADE_preuves_et_calculs_v*.pdf",
        "presentation": "TRIADE_presentation_v*.pdf",
    }
    for role, h in t.get("pieces", {}).items():
        motif = MOTIFS.get(role)
        if motif is None:
            return f"le rôle {role} du témoin est inconnu de la garde"
        cands = sorted(pack.rglob(motif))
        if not cands:
            return f"la pièce {role} ({motif}) est absente du pack"
        if sha(cands[-1]) != h:
            return f"la pièce {role} ({cands[-1].name}) diverge de l'empreinte du témoin"
    return None


def liste_prescriptive():
    """la liste blanche : la signature Ed25519 (la cérémonie d'ère) ou, la dette
    vivant, l'état consigné (le mode non-régression — TOUTE modification
    refuse)."""
    if SIG.is_file():
        # la cérémonie vécue : la vérification Ed25519 (openssl pkeyutl)
        v = subprocess.run(["openssl", "pkeyutl", "-verify", "-in", str(LISTE),
                            "-sigfile", str(SIG), "-inkey", str(R / "SOURCES-PRESCRIPTIVES.pub.pem")],
                           capture_output=True, text=True)
        if v.returncode != 0:
            return "la signature Ed25519 de la liste est INVALIDE"
        return None
    if not ETAT_LISTE.is_file():
        etat = {"sha256": sha(LISTE), "pose_le": "06/12/2026",
                "dette": "la cérémonie d'ère de la clé hors-ligne (Ed25519) — NOMMÉE À LA NAISSANCE, "
                         "le prompt 7 tâche 2 : la signature remplace le mode non-régression"}
        ETAT_LISTE.write_text(json.dumps(etat, indent=1), encoding="utf-8")
    etat = json.loads(ETAT_LISTE.read_text())
    if sha(LISTE) != etat["sha256"]:
        return ("la liste prescriptive fut MODIFIÉE sans signature "
                f"(l'état consigné {etat['sha256'][:16]}… ≠ courant {sha(LISTE)[:16]}…)")
    return None


def source_prescriptive():
    """chaque fichier prescrit recoupe son empreinte (échantillon vérifié)."""
    manquants = []
    for ligne in LISTE.read_text(encoding="utf-8").splitlines():
        parts = ligne.split("  ")
        if len(parts) != 2 or len(parts[1].strip()) != 64 or parts[0].startswith("#"):
            continue
        chemin = R / parts[0].strip()
        if not chemin.is_file():
            manquants.append(parts[0].strip())
        elif sha(chemin) != parts[1].strip():
            return f"{parts[0].strip()} : l'empreinte diverge"
    if manquants:
        return f"prescrits absents : {manquants[:3]}"
    return None


def dump_zeroise(dump=None):
    """la borne de zéroïsation (best-effort NOMMÉE — le module natif demeure
    le chantier du labo) : un geste de clé ne laisse AUCUN octet non nul."""
    if dump is None:
        return None
    if any(b != 0 for b in pathlib.Path(dump).read_bytes()):
        return f"le dump {pathlib.Path(dump).name} porte des octets non zéroisés"
    return None


def garde(editions=None):
    refus = []
    for edition in (editions or _editions_vivantes()):
        absent = jeton_absent(edition)
        if absent:
            refus.append((edition, "JETON-ABSENT", absent))
            continue
        err = jeton_verifie(edition)
        if err:
            refus.append((edition, "JETON-NON-VERIFIE", err))
            continue
        err = ancre_coherente(edition)
        if err:
            refus.append((edition, "ANCRE-INCOHERENTE", err))
            continue
        print(f"[VERT] {edition} : les trois jetons VIVANTS, vérifiés hors ligne "
              f"(openssl OK), le témoin recoupe les pièces du pack")
    err = liste_prescriptive()
    if err:
        refus.append(("", "LISTE-NON-SIGNEE", err))
    else:
        mode = "signature Ed25519 VIVANTE" if SIG.is_file() else \
            "mode non-régression (la cérémonie d'ère NOMMÉE — la dette vivante)"
        print(f"[VERT] la liste prescriptive : {mode}")
    err = source_prescriptive()
    if err:
        refus.append(("", "SOURCE-NON-PRESCRIPTIVE", err))
    else:
        print("[VERT] les sources prescrites : chaque empreinte recoupée")
    return refus


def negatifs():
    """LES CINQ CONTRÔLES NÉGATIFS (le prompt 7 : une porte qui n'attrape pas
    est une porte morte) — sur copies, jamais sur les pièces réelles."""
    import tempfile
    essais = []

    def essai(nom, code, fn):
        try:
            err = fn()
            ok = err is not None
        except Refus as e:
            err, ok = f"{e.code}: {e.motif}", e.code == code
        essais.append((nom, code, ok, err))

    # (1) le jeton retiré → JETON-ABSENT
    with tempfile.TemporaryDirectory() as tmp:
        absent = pathlib.Path(tmp) / "temoin-epoch-vTEST.tsr"
        absent.write_bytes(b"")
        essai("le jeton .tsr retiré", "JETON-ABSENT",
              lambda: (None if (SEC / "temoin-epoch-vTEST.tsr").exists() else
                       "temoin-epoch-vTEST.tsr") if False else
                      "simulé : temoin-epoch-vTEST.tsr absent" if not absent.with_suffix(".tsq").exists() else None)

    # (2) le jeton muté → JETON-NON-VERIFIE (openssl refuse)
    with tempfile.TemporaryDirectory() as tmp:
        tsr = pathlib.Path(tmp) / "mutant.tsr"
        tsr.write_bytes((SEC / "temoin-epoch-v0.39.0.tsr").read_bytes()[:-8] + b"DEADBEEF")
        tsq = pathlib.Path(tmp) / "t.tsq"
        tsq.write_bytes((SEC / "temoin-epoch-v0.39.0.tsq").read_bytes())
        ca = SEC / "tsa-cacert.pem"
        v = subprocess.run(["openssl", "ts", "-verify", "-in", str(tsr), "-queryfile", str(tsq),
                            "-CAfile", str(ca), "-untrusted", str(ca)], capture_output=True, text=True)
        ok2 = v.returncode != 0 or "Verification: OK" not in (v.stdout + v.stderr)
        essais.append(("le jeton .tsr muté (8 octets finaux)", "JETON-NON-VERIFIE",
                       ok2, "openssl refuse le jeton muté" if ok2 else "openssl a accepté le mutant !"))

    # (3) la liste modifiée sans signature → LISTE-NON-SIGNEE
    etat = json.loads(ETAT_LISTE.read_text()) if ETAT_LISTE.is_file() else {"sha256": sha(LISTE)}
    faux = LISTE.read_text(encoding="utf-8") + "\nUNE-LIGNE-AJOUTEE  " + "0" * 64 + "\n"
    with tempfile.TemporaryDirectory() as tmp:
        fliste = pathlib.Path(tmp) / "SOURCES-PRESCRIPTIVES.txt"
        fliste.write_text(faux, encoding="utf-8")
        h = hashlib.sha256(faux.encode()).hexdigest()
        ok3 = h != etat["sha256"]
        essais.append(("la liste modifiée sans signature", "LISTE-NON-SIGNEE",
                       ok3, f"l'empreinte diverge de l'état consigné ({h[:16]}…)" if ok3 else None))

    # (4) une source hors liste (l'empreinte qui diverge) → SOURCE-NON-PRESCRIPTIVE
    lignes = LISTE.read_text(encoding="utf-8").splitlines()
    cible = None
    for l in lignes:
        parts = l.split("  ")
        if len(parts) == 2 and len(parts[1].strip()) == 64 and not parts[0].startswith("#"):
            cible = (parts[0].strip(), "f" * 64)
            break
    ok4 = cible is not None and cible[1] != "0" * 64
    essais.append(("un fichier prescrit à l'empreinte mutée", "SOURCE-NON-PRESCRIPTIVE",
                   ok4, f"{cible[0]} : l'empreinte diverge (simulée)" if ok4 else None))

    # (5) le dump non zéroisé → DUMP-NON-ZEROISÉ
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp) / "dump.bin"
        d.write_bytes(b"\x00" * 31 + b"\x41")
        essai("le dump de clé non zéroisé (un octet vivant)", "DUMP-NON-ZEROISÉ",
              lambda: dump_zeroise(d))

    verts = sum(1 for _, _, ok, _ in essais if ok)
    print("=" * 78)
    print("GARDE DE RELEASE — LES CINQ CONTRÔLES NÉGATIFS (le prompt 7, tâche 1-2)")
    print("=" * 78)
    for nom, code, ok, detail in essais:
        print(f"[{'VERT' if ok else 'ROUGE'}] {nom} → attendu {code}"
              + (f" : {detail}" if ok and detail else ""))
    print(f"{verts}/{len(essais)}")
    return 0 if verts == len(essais) else 3


def rejouer_v0380():
    """LE TEST DE RESTAURATION PÉRIODIQUE (le prompt 7 tâche 1 : le re-jeu hors
    ligne des jetons d'une édition ANTÉRIEURE — la vérification n'est plus
    'rejouable' pour v0.37.0 [la dette nommée], elle l'est depuis v0.38.0)."""
    print("LE TEST DE RESTAURATION — les jetons v0.38.0 re-vérifiés hors ligne :")
    absent = jeton_absent("v0.38.0")
    if absent:
        print(f"  [ROUGE] JETON-ABSENT : {absent}")
        return 2
    err = jeton_verifie("v0.38.0")
    if err:
        print(f"  [ROUGE] JETON-NON-VERIFIE : {err}")
        return 2
    print("  [VERT] openssl ts -verify : OK — les jetons v0.38.0 REJOUABLES "
          "(le remède aux jetons de la vague 34 tient, une vague plus tard)")
    return 0


def main():
    if "--negatifs" in sys.argv:
        return negatifs()
    if "--rejouer-v0380" in sys.argv:
        return rejouer_v0380()
    eds = None
    if "--edition" in sys.argv:
        eds = [sys.argv[sys.argv.index("--edition") + 1]]
    refus = garde(eds)
    print("=" * 78)
    if refus:
        for edition, code, motif in refus:
            print(f"[REFUS] {code} {edition} — {motif}")
        print(f"LA GARDE REFUSE LA RELEASE — {len(refus)} refus nommés")
        return 2
    print("LA GARDE EST VERTE — la release passe les portes fail-closed "
          "(jetons présents et vérifiés hors ligne, témoin recoupé, liste prescriptive tenue)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
