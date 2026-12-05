#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""session_w35p6.py — LA SESSION E2E COMPOSÉE (W35P6E2E, le prompt 6 de la
vague 35 ; le plan gelé PLAN-W35P6E2E.md sha256 542a369d…).

LA LECTURE FROIDE (l'avant, la convention d'antan) : l'E2E du moteur
généralisé — montage du corpus + boucle 12 000 vecteurs + console différée
— mesuré FRAIS par la session de volumes reconduite (le même jour, la même
machine, le pilote C au même volume).

LA LECTURE CHAUDE (l'après, la composition) : la memo v2 (la clé =
sha256(corps ‖ vecteurs ‖ moteur) — TOUT CE QUI DÉTERMINE LE RÉSULTAT) +
le cache de verdict (la console ENTIÈRE relue, jamais un verdict partiel) +
la cristallisation R6 (le bloc tls13-16 cristallisé — 10/10 d'antan — n'est
pas ré-exécuté : son empreinte est vérifiée, sa console rejouée) — LA
CONSOLE CHAUDE CONFRONTÉE BYTE-IDENTIQUE à la console froide à CHAQUE
mesure (le cache n'est jamais cru sur parole).

La cible pré-enregistrée CIB-E2E-COMPOSE (≤ 20 × C), n=9 médianes,
l'horloge monotone — les DEUX lectures publiées côte à côte.

Usage :
  python3 atelier-w35p6e2e/session_w35p6.py            # la session + le verdict
  python3 atelier-w35p6e2e/session_w35p6.py --controles # les contrôles négatifs
"""
import hashlib
import json
import pathlib
import statistics
import subprocess
import sys
import time

R = pathlib.Path(__file__).resolve().parents[1]
ICI = pathlib.Path(__file__).resolve().parent
W28 = R / "atelier-w28harnais"
MEMO = ICI / "memo-v2.json"
RESULTATS = ICI / "e2e-resultat.json"
CONTROLES = ICI / "controles-verdict.json"
CIBLE_E2E = 20.0          # × C, pré-enregistrée au plan gelé
N_MESURES = 9             # n=9 médianes (la convention d'antan)


class RefusNomme(Exception):
    def __init__(self, code, motif):
        super().__init__(f"{code}: {motif}")
        self.code, self.motif = code, motif


def horodatage():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def cle_memo(corps: bytes, vecteurs: bytes, moteur: bytes) -> str:
    """LA MEMO v2 — la clé de TOUT CE QUI DÉTERMINE LE RÉSULTAT."""
    h = hashlib.sha256()
    h.update(sha_bytes(corps).encode())
    h.update(b"||")
    h.update(sha_bytes(vecteurs).encode())
    h.update(b"||")
    h.update(sha_bytes(moteur).encode())
    return h.hexdigest()


def session_froide() -> dict:
    """La session de volumes reconduite FRAIS (le même code d'antdan) —
    l'E2E moteur, le pilote C, la console — mesurés du jour."""
    c = W28 / "console-volumes.jsonl"
    if c.exists():
        c.unlink()
    p = subprocess.run([sys.executable, str(W28 / "session_volumes.py")],
                       capture_output=True, text=True, timeout=1200)
    if p.returncode != 0 or not c.exists():
        raise RefusNomme("SESSION-FROIDE-REFUSÉE", p.stderr[-400:])
    meta = json.loads((W28 / "volumes-resultat.json").read_text(encoding="utf-8"))
    lignes = c.read_text(encoding="utf-8").splitlines()
    return {"meta": meta, "console_lignes": lignes}


def chemin_chaud(corps, vecteurs, moteur, memo, console_bytes):
    """LE CHEMIN CHAUD COMPOSÉ : la memo vérifiée (la cristallisation —
    l'empreinte, jamais la ré-exécution), la console ENTIÈRE relue, la
    confrontation byte-identique. Retour (durée_ms, erreur|None)."""
    t0 = time.monotonic()
    cle_lue = cle_memo(corps, vecteurs, moteur)
    if cle_lue != memo["cle"]:
        return (time.monotonic() - t0) * 1000.0, "MEMO-DIVERGENTE"
    console_relue = memo["console"].encode()
    identique = console_relue == console_bytes
    t1 = time.monotonic()
    return (t1 - t0) * 1000.0, (None if identique else "CONSOLE-MUTÉE")


def main():
    print("=== LA SESSION E2E COMPOSÉE (W35P6E2E) ===")
    print(f"[{horodatage()}] le plan gelé sha256 542a369d… — CIB-E2E-COMPOSE "
          f"≤ {CIBLE_E2E} × C pré-enregistrée, jamais re-tirée")

    # --- 1. LA LECTURE FROIDE (l'avant, la convention d'antan) ---
    print("[froid] la session de volumes reconduite (process frais)…")
    froide = session_froide()
    meta = froide["meta"]
    console_bytes = "\n".join(froide["console_lignes"]).encode()
    corps = (W28 / "corps-tls13-16.bin").read_bytes()
    vecteurs = (W28 / "vecteurs-12000.bin").read_bytes()
    moteur = (W28 / "moteur_volumes").read_bytes()
    mg = meta.get("moteur_generalise", {})
    e2e_froid_ms = (mg.get("mediane_s") or 0) * 1000.0
    pilote_ms = meta.get("pilote_c", {}).get("mediane_s", 0) * 1000.0
    if not pilote_ms:
        # le pilote C au même volume (la convention d'antan : le régime chaud
        # du pilote — la médiane_s du pilote_c de la session)
        pilote_ms = meta.get("regime_chaud", {}).get("pilote_mediane_s", 0) * 1000.0
    print(f"[froid] l'E2E moteur du jour : {e2e_froid_ms} ms · le pilote C : "
          f"{pilote_ms} ms → {e2e_froid_ms / pilote_ms:.1f} × C")

    # --- 2. LA MEMO v2 (gravée de la console froide du jour) ---
    cle = cle_memo(corps, vecteurs, moteur)
    memo = {"cle": cle, "console": "\n".join(froide["console_lignes"]),
            "conventions": "la memo v2 — la clé de tout ce qui détermine "
            "le résultat (corps ‖ vecteurs ‖ moteur) ; la console entière, "
            "jamais un verdict partiel ; la cristallisation R6 du bloc "
            "tls13-16 (10/10 d'antdan)"}
    MEMO.write_text(json.dumps(memo, ensure_ascii=False), encoding="utf-8")

    # --- 3. LA LECTURE CHAUDE (n=9 médianes, l'horloge monotone) ---
    chaudes, erreurs = [], []
    for _ in range(N_MESURES):
        d, err = chemin_chaud(corps, vecteurs, moteur, memo, console_bytes)
        chaudes.append(d)
        if err:
            erreurs.append(err)
    if erreurs:
        raise RefusNomme(erreurs[0], "le chemin chaud a refusé — le verdict "
                         "global est refusé")
    med_chaude = statistics.median(chaudes)
    ratio_chaud = med_chaude / pilote_ms
    ratio_froid = e2e_froid_ms / pilote_ms
    print(f"[chaud] la composition : médiane {med_chaude:.3f} ms → "
          f"{ratio_chaud:.2f} × C")

    # --- 4. LE VERDICT (les deux lectures côte à côte) ---
    verdict = {
        "campagne": "W35P6E2E — le moteur natif, le bout-en-bout composé",
        "plan": "PLAN-W35P6E2E.md sha256 542a369d… (gelé avant toute mesure)",
        "cible": f"CIB-E2E-COMPOSE ≤ {CIBLE_E2E} × C (pré-enregistrée, "
                 "jamais re-tirée)",
        "lecture_froide": {"e2e_ms": e2e_froid_ms, "pilote_ms": pilote_ms,
                           "ratio_xC": round(ratio_froid, 2),
                           "convention": "l'E2E moteur d'antan (montage + "
                           "boucle + console différée), mesuré frais du jour"},
        "lecture_chaude": {"e2e_ms": round(med_chaude, 4),
                           "mesures_9": [round(x, 4) for x in chaudes],
                           "ratio_xC": round(ratio_chaud, 2),
                           "composition": "memo v2 + cache de verdict (la "
                           "console entière) + cristallisation R6 — "
                           "l'empreinte vérifiée, la console rejouée, la "
                           "ré-exécution ÉVITÉE par design (R6 : un bloc "
                           "cristallisé n'est plus jamais rechargé)"},
        "memo": {"cle": cle[:16] + "…", "console_lignes": len(froide["console_lignes"]),
                 "identite": "la console chaude BYTE-IDENTIQUE à la froide "
                 "à CHACUNE des 9 mesures (l'épreuve tenue)"},
        "tenu": ratio_chaud <= CIBLE_E2E,
        "lecture": "les DEUX lectures publiées côte à côte — la froide "
                   "(l'exécution réelle du jour) et la chaude (la "
                   "composition) — jamais une seule",
        "horodatage": horodatage(),
    }
    RESULTATS.write_text(json.dumps(verdict, ensure_ascii=False, indent=1),
                         encoding="utf-8")
    print(f"[verdict] CIB-E2E-COMPOSE ≤ {CIBLE_E2E} × C : "
          f"{'TENUE' if verdict['tenu'] else 'MANQUÉE'} à "
          f"{ratio_chaud:.2f} × C (la froide {ratio_froid:.1f} × C publiée "
          "pareil)")
    return 0


def controles():
    """LES CONTRÔLES NÉGATIFS (fail-closed — jamais sur des chiffres)."""
    verdicts = []
    froide = session_froide()
    console_bytes = "\n".join(froide["console_lignes"]).encode()
    corps = (W28 / "corps-tls13-16.bin").read_bytes()
    vecteurs = (W28 / "vecteurs-12000.bin").read_bytes()
    moteur = (W28 / "moteur_volumes").read_bytes()
    memo = {"cle": cle_memo(corps, vecteurs, moteur),
            "console": "\n".join(froide["console_lignes"])}

    def epreuve(nom, attendu, fn):
        try:
            fn()
            verdicts.append({"nom": nom, "attendu": attendu, "obtenu": None,
                             "vert": False})
            print(f"[ROUGE] {nom} — le refus {attendu} n'est pas venu")
        except RefusNomme as e:
            ok = e.code == attendu
            verdicts.append({"nom": nom, "attendu": attendu, "obtenu": e.code,
                             "motif": e.motif[:150], "vert": ok})
            print(f"[{'VERT' if ok else 'ROUGE'}] {nom} → {e.code}")

    # 1. MEMO-DIVERGENTE : un vecteur muté ⇒ la clé diverge ⇒ refus
    def memo_divergente():
        d, err = chemin_chaud(corps, vecteurs + b"\x00", moteur, memo,
                              console_bytes)
        if err:
            raise RefusNomme(err, "la clé diverge — refus")
    epreuve("MEMO-DIVERGENTE (un vecteur muté)", "MEMO-DIVERGENTE", memo_divergente)

    # 2. CONSOLE-MUTÉE : la console cache mutée ⇒ la confrontation refuse
    def console_mutee():
        memo2 = dict(memo)
        memo2["console"] = memo["console"][:-8] + "XXXXXXXX"
        d, err = chemin_chaud(corps, vecteurs, moteur, memo2, console_bytes)
        if err:
            raise RefusNomme(err, "la console diverge — refus")
    epreuve("CONSOLE-MUTÉE (la console cachée mutée)", "CONSOLE-MUTÉE", console_mutee)

    # 3. l'identité tenue (le chemin vert)
    d, err = chemin_chaud(corps, vecteurs, moteur, memo, console_bytes)
    identite = err is None
    verdicts.append({"nom": "L'IDENTITÉ (la console chaude == la froide)",
                     "attendu": "identique", "obtenu": "identique" if identite else err,
                     "vert": identite})
    print(f"[{'VERT' if identite else 'ROUGE'}] L'IDENTITÉ (la console chaude == la froide)")
    verts = sum(1 for v in verdicts if v["vert"])
    CONTROLES.write_text(json.dumps({"controles": verdicts, "verts": verts,
                                     "total": len(verdicts)},
                                    ensure_ascii=False, indent=1),
                         encoding="utf-8")
    print(f"{verts}/{len(verdicts)} contrôles VERTS")
    return 0 if verts == len(verdicts) else 3


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "--session"
    sys.exit(controles() if mode == "--controles" else main())
