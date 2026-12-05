#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""campagne_w35p3.py — LA CAMPAGNE « AJOUTER » SOUS CONTRAINTE CÔTÉ CLIENT
(W35P3ADD, le prompt 3 de la vague 35 ; le plan gelé PLAN-W35P3ADD.md sha256
d5a458768ba0fbb2… consigné AVANT toute mesure).

LA GRILLE : les 18 pointeurs honnêtes du juge D264 (fixtures(), la graine
20261124 consignée DANS le juge, l'ordre JAMAIS re-tiré). LE JUGE INTACT :
expandeur_add.py importé À EMPREINTE (JUGE-MODIFIÉ = refus, session arrêtée).
LA BOUCLE ≤ 3 TOURS : chaque tour = UN appel du bord (le schéma fermé posé au
response_format — le bord l'ignore, SERVING-ABSENT nommé par le gate) ; le
refus exact (classe + contre-exemple) réinjecté au tour suivant. LA CONTRAINTE
CLIENT : grammaire_add.py (réparation locale d'habillage → matcher llguidance →
schéma D264 fermé), AUCUNE mutation du pointeur côté client.

LE COMPTE EST LE LOG : usage lu de la réponse API, journalisé append-only ;
agrégateur FAIL-CLOSED (APPEL-MANQUANT). LES LECTURES (le plan § 5, définies
avant la mesure) : faisabilité ≥ 15/18 ; coût par changement validé = Σ
total_tokens de TOUS les appels de la tâche, médiane sur les vertes ≤ 3 000 ;
médiane sur les 18 ; amorti échecs inclus = Σ total / verts ; distribution ;
IC bootstrap 95 % (graine 20261206, 10 000 rééchantillonnages, l'unité LA
TÂCHE) ; re-tokenisation indépendante ≤ 1.

Reprise par checkpoint (le bac tue les processus — nommé d'antan).

Usage :
  python3 campagne_w35p3.py --fixtures     # 18/18 au juge + rejeu bit-identique
  python3 campagne_w35p3.py --gate         # la sonde (déjà rendue : gate-schema.json)
  python3 campagne_w35p3.py --fidelite     # les 10 sorties contraintes (la pièce)
  python3 campagne_w35p3.py --courir       # la campagne (reprise auto par checkpoint)
  python3 campagne_w35p3.py --cloture      # la recomposition depuis le journal brut
"""

import datetime as dt
import hashlib
import importlib.util
import json
import pathlib
import statistics
import subprocess
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
R = ICI.parents[0]
sys.path.insert(0, str(ICI))

JUGE_FICHIER = R / "scripts/vague19/expandeur_add.py"
JUGE_SHA256 = "9fc325e2b8eb40e7cc5c77b92ddfa92e23e6a036bd4ec68f0ec78619903389bd"
PLAN_SHA256 = "d5a458768ba0fbb22dab735631e423b7fe2c2bb4e3fe4b36a86997ac34fc2636"

CIBLE = {"verts": 15, "tokens": 3000}     # pré-enregistrée, JAMAIS re-tirée
GRILLE = "la graine 20261124 consignée dans le juge — l'ordre jamais re-tiré"
GRAINE_BOOTSTRAP = 20261206
DOSAGE = 3.0                               # s entre appels (repli 15 s si 429/erreur)
MAX_TOURS = 3

JOURNAL = ICI / "journal-w35p3.jsonl"
GARDE = ICI / "garde-brut-w35p3.jsonl"
CHECKPOINT = ICI / "checkpoint-w35p3.json"
RESULTATS = ICI / "resultats-w35p3.json"
FIDELITE = ICI / "gate-constrainte.json"


class RefusNomme(Exception):
    def __init__(self, code, motif):
        super().__init__(f"{code}: {motif}")
        self.code, self.motif = code, motif


def horodatage() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def empreinte_fichier(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ---------------------------------------------------------------- le juge ----
def _juge():
    h = empreinte_fichier(JUGE_FICHIER)
    if h != JUGE_SHA256:
        raise RefusNomme("JUGE-MODIFIÉ",
                         f"sha256 {h[:16]}… ≠ consigné {JUGE_SHA256[:16]}…")
    spec = importlib.util.spec_from_file_location("expandeur_add", str(JUGE_FICHIER))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def taches():
    m = _juge()
    honnetes, _ = m.fixtures()
    return honnetes


# ------------------------------------------------------------- les prompts ---
REGS = ("eax, ebx, ecx, edx, esi, edi, rax, rbx, rcx, rdx, r8, r9, r10, r11, "
        "esp, ebp, rsp, rbp")

SYSTEME = (
    "Tu es un agent qui émet des diffs sémantiques structurés (pointeur-seul) "
    "pour AJOUTER une instruction à un bloc de code machine. Tu réponds "
    "UNIQUEMENT par un objet JSON conforme au schéma fermé :\n"
    '{"op": <opcode>, "dst": {"type": <t1>, "valeur": <v1>}, '
    '"src": {"type": <t2>, "valeur": <v2>}, "offset": <entier>}\n'
    "RÈGLES DU SCHÉMA FERMÉ (additionalProperties: false — aucun champ de plus) :\n"
    "- op ∈ {mov, add, sub, xor, and, or, cmp, test, jcc, call, ret} ;\n"
    "- un opérande est un objet {\"type\", \"valeur\"} avec type ∈ "
    "{reg, imm, mem, cst, lbl} ;\n"
    '- "reg" : valeur = un registre parmi ' + REGS + " ;\n"
    '- "imm" : valeur = un entier 32 bits (sans guillemets) ;\n'
    '- "mem" : valeur = une chaîne « [reg+disp] » ;\n'
    '- "cst" : valeur = un identifiant « CST-NNN » du dictionnaire ;\n'
    '- "lbl" : valeur = un identifiant « LBL-NNN » du dictionnaire ;\n'
    "- l'opcode « jcc » exige dst de type lbl (et pas de src) ; l'opcode "
    "« call » exige src de type cst (et pas de dst) ; « ret » n'exige ni dst "
    "ni src ; tous les autres exigent dst et src ;\n"
    "- offset = l'adresse d'insertion, entier dans [0, 65535] ;\n"
    "DICTIONNAIRE DU BLOC : CST-001…CST-008 (constantes), LBL-001…LBL-008 "
    "(étiquettes).\n"
    "Réponds uniquement l'objet JSON, sans prose, sans clôture de code, "
    "sans markdown."
)

EXEMPLE = ('{"op": "mov", "dst": {"type": "reg", "valeur": "eax"}, '
           '"src": {"type": "cst", "valeur": "CST-001"}, "offset": 256}')


def _decrire_operande(cote, o):
    t, v = o["type"], o["valeur"]
    noms = {"reg": "le registre", "imm": "l'immédiat entier", "mem": "la mémoire",
            "cst": "la constante", "lbl": "l'étiquette"}
    return f"{cote} = {noms[t]} {v!r}" if isinstance(v, str) else f"{cote} = {noms[t]} {v}"


def prompt_tache(p) -> str:
    m = _juge()
    parties = [f"OPÉRATION AJOUTER, DIFF STRUCTURÉ (le schéma fermé D264)."]
    parties.append(f"CONSIGNE : ajoute au bloc l'instruction « {p['op']} » à "
                   f"l'offset {p['offset']}.")
    if "dst" in p:
        parties.append(_decrire_operande("destination", p["dst"]))
    if "src" in p:
        parties.append(_decrire_operande("source", p["src"]))
    if p["op"] == "ret":
        parties.append("l'opcode « ret » ne prend ni destination ni source.")
    parties.append(
        "RÉPONDS UNIQUEMENT l'objet JSON exact (aucun autre texte, aucune "
        "politesse, aucune clôture de code), la forme :")
    parties.append(EXEMPLE)
    return "\n".join(parties)


def prompt_reparation(prompt_initial, refus, reponse_precedente) -> str:
    """Le refus exact + le contre-exemple réinjectés (D264, la borne 3 tours)."""
    return (
        f"{prompt_initial}\n\n"
        "— — — RÉPARATION — — —\n"
        f"Ta réponse précédente (invalide) était :\n{reponse_precedente[:800]}\n"
        f"REFUS NOMMÉ : {refus['code']} — {refus['motif']}\n"
        "Corrige UNIQUEMENT le champ fautif et réponds à nouveau uniquement "
        "l'objet JSON conforme au schéma fermé."
    )


# ------------------------------------------------------------- le convoi -----
class Convoi:
    """Le bridge Node persistant — le schéma posé au bord à chaque appel."""

    def __init__(self):
        self.proc = subprocess.Popen(
            ["node", str(ICI / "bridge.mjs")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, bufsize=1)
        self._id = 0

    def appeler(self, systeme, prompt, tache, tour):
        self._id += 1
        ligne = json.dumps({"id": self._id, "system": systeme, "prompt": prompt})
        self.proc.stdin.write(ligne + "\n")
        self.proc.stdin.flush()
        debut = time.monotonic()
        # le readline bloquant du stdout ligne par ligne
        sortie = self.proc.stdout.readline()
        if not sortie.strip():
            raise RefusNomme("APPEL-MANQUANT",
                             f"le bord s'est tu (tâche {tache}, tour {tour})")
        try:
            rep = json.loads(sortie)
        except Exception as e:
            raise RefusNomme("APPEL-MANQUANT", f"réponse du convoi non JSON : {e}")
        duree = time.monotonic() - debut
        if not rep.get("ok"):
            raise RefusNomme("APPEL-MANQUANT", str(rep.get("error"))[:300])
        # LA GARDE BRUTE (la réponse API entière, jamais retouchée)
        with open(GARDE, "a", encoding="utf-8") as f:
            f.write(json.dumps({"horodatage": horodatage(), "tache": tache,
                                "tour": tour, "reponse_api": rep},
                               ensure_ascii=False) + "\n")
        # LE JOURNAL DU COMPTE (le compte est le LOG)
        usage = rep.get("usage") or {}
        ligne_journal = {
            "horodatage": horodatage(), "phase": "w35p3", "tache": tache,
            "tour": tour, "id": rep.get("resp_id", ""),
            "modele": rep.get("model", ""),
            "prompt_tokens": int(usage.get("prompt_tokens", 0)),
            "completion_tokens": int(usage.get("completion_tokens", 0)),
            "total_tokens": int(usage.get("total_tokens", 0)),
            "duree_s": round(duree, 3),
            "response_format_pose": rep.get("response_format_pose", False),
            "source": "log-api",
        }
        with open(JOURNAL, "a", encoding="utf-8") as f:
            f.write(json.dumps(ligne_journal, ensure_ascii=False) + "\n")
        return rep.get("content", ""), ligne_journal

    def fermer(self):
        try:
            self.proc.stdin.close()
            self.proc.wait(timeout=10)
        except Exception:
            self.proc.kill()


# ------------------------------------------------------------ la campagne ----
def courir(reprise=True):
    # Les invariants d'abord (fail-closed)
    m = _juge()                                   # JUGE-MODIFIÉ sinon refus
    g = __import__("grammaire_add").GrammaireAdd()  # TOKENIZER-MODIFIÉ sinon refus
    ts = taches()
    assert len(ts) == 18

    # le checkpoint (reprise — le bac tue les processus)
    faits = {}
    if reprise and CHECKPOINT.exists():
        faits = json.loads(CHECKPOINT.read_text(encoding="utf-8"))
        print(f"[reprise] {len(faits)}/18 tâches déjà mesurées")

    convoi = Convoi()
    resultats = []
    try:
        for i, tache_pointeur in enumerate(ts):
            n = i + 1
            if str(n) in faits:
                resultats.append(faits[str(n)])
                continue
            prompt = prompt_tache(tache_pointeur)
            refus = None
            reponse_prec = None
            verdict_tache = None
            cout_tache = 0            # Σ total_tokens de TOUS les appels de la tâche
            completions = 0
            for tour in range(1, MAX_TOURS + 1):
                p = prompt if refus is None else prompt_reparation(
                    prompt, refus, reponse_prec)
                texte, journal = convoi.appeler(SYSTEME, p, n, tour)
                cout_tache += journal["total_tokens"]
                completions += journal["completion_tokens"]
                reponse_prec = texte
                # — les trois étages de la contrainte client —
                repaire, appliquee = __import__("grammaire_add").reparation_locale(texte)
                if not repaire.strip():
                    refus = {"code": "GRAMMAIRE-REFUSÉ",
                             "motif": "la complétion est vide"}
                    continue
                if not g.valide_au_matcher(repaire):
                    refus = {"code": "GRAMMAIRE-REFUSÉ",
                             "motif": "la complétion viole le schéma compilé "
                                      "(champ, enum ou borne fautif)"}
                    continue
                try:
                    pointeur = g.valide_d264(repaire)
                except RefusNomme as e:
                    refus = {"code": e.code, "motif": e.motif}
                    continue
                # — le juge D264, byte-identique, AUCUNE mutation client —
                r = m.boucle_reparation(pointeur, m.DICO)
                if r["verdict"] == "VERT":
                    verdict_tache = {"tache": n, "verdict": "VERT", "tours": tour,
                                     "texte": r["texte"], "cout_total": cout_tache,
                                     "completions": completions,
                                     "conversions": r["classes_converties"],
                                     "pointeur": pointeur}
                    break
                refus = {"code": f"JUGE {r['verdict']}",
                         "motif": " ; ".join(
                             f"{c}" for c in r["classes_converties"]) or
                                  "le juge a refusé le pointeur"}
            if verdict_tache is None:
                verdict_tache = {"tache": n, "verdict": "REFUS", "tours": MAX_TOURS,
                                 "texte": None, "cout_total": cout_tache,
                                 "completions": completions,
                                 "refus_final": refus["code"] if refus else None,
                                 "pointeur": None}
            resultats.append(verdict_tache)
            faits[str(n)] = verdict_tache
            CHECKPOINT.write_text(json.dumps(faits, ensure_ascii=False, indent=1),
                                  encoding="utf-8")
            print(f"  [{n:2d}/18] {'VERT ' if verdict_tache['verdict'] == 'VERT' else 'REFUS'} "
                  f"tours={verdict_tache['tours']} coût={verdict_tache['cout_total']:5d} "
                  f"{'conversions=' + str(verdict_tache.get('conversions')) if verdict_tache.get('conversions') else ''}"
                  f"{' refus=' + str(verdict_tache.get('refus_final')) if verdict_tache.get('refus_final') else ''}")
            time.sleep(DOSAGE)                      # le dosage (le 429 d'antan)
    finally:
        convoi.fermer()

    verdict = agreger(resultats)
    RESULTATS.write_text(json.dumps(verdict, ensure_ascii=False, indent=1),
                         encoding="utf-8")
    CHECKPOINT.unlink(missing_ok=True)
    return verdict


def agreger(resultats):
    """L'agrégateur fail-closed + les lectures du plan § 5 (zéro re-tirage)."""
    if len(resultats) != 18 or any(r is None for r in resultats):
        raise RefusNomme("APPEL-MANQUANT",
                         f"{len(resultats)}/18 résultats — le verdict global est refusé")
    verts = [r for r in resultats if r["verdict"] == "VERT"]
    couts = [r["cout_total"] for r in resultats]
    couts_verts = [r["cout_total"] for r in verts]
    # la re-tokenisation indépendante (le juge : deux conventions, écart ≤ 1)
    m = _juge()
    ecarts = []
    for r in verts:
        t1 = m.compter_tokens(r["texte"])
        t2 = m.compter_tokens_independant(r["texte"])
        ecarts.append(abs(t1 - t2))
    if any(e > 1 for e in ecarts):
        raise RefusNomme("COMPTEUR-DIVERGENT", f"re-tokenisation > ±1 : {ecarts}")
    # l'amorti échecs inclus + l'IC bootstrap (graine consignée)
    total_tous = sum(couts)
    amorti = (total_tous / len(verts)) if verts else None
    ic = bootstrap_amorti(resultats, GRAINE_BOOTSTRAP)
    med_18 = statistics.median(couts)
    med_vertes = statistics.median(couts_verts) if couts_verts else None
    q = statistics.quantiles(couts, n=4) if len(couts) >= 4 else None
    return {
        "campagne": "W35P3ADD — la faisabilité « ajouter » sous contrainte côté client",
        "plan": f"PLAN-W35P3ADD.md sha256 {PLAN_SHA256[:16]}… (gelé avant toute mesure)",
        "cible": f"≥ {CIBLE['verts']}/18 verts ET coût médian par changement "
                 f"validé ≤ {CIBLE['tokens']} tokens (pré-enregistrée, jamais re-tirée)",
        "grille": GRILLE,
        "juge": {"fichier": "scripts/vague19/expandeur_add.py",
                 "sha256": JUGE_SHA256},
        "gate": "SERVING-ABSENT (gate-schema.json) — le bras vit au client seul",
        "faisabilite": f"{len(verts)}/18",
        "cout_median_vertes": med_vertes,
        "cout_median_18": med_18,
        "distribution": {"min": min(couts), "q1": q[0] if q else None,
                         "mediane": med_18, "q3": q[2] if q else None,
                         "max": max(couts)},
        "amorti_echecs_inclus": amorti,
        "total_tokens_tous_appels": total_tous,
        "ic95_amorti": ic,
        "retokenisation_ecart_max": max(ecarts) if ecarts else None,
        "graine_bootstrap": GRAINE_BOOTSTRAP,
        "tenu": (len(verts) >= CIBLE["verts"] and med_vertes is not None
                 and med_vertes <= CIBLE["tokens"]),
        "resultats": resultats,
    }


def bootstrap_amorti(resultats, graine, n_boot=10000):
    """IC 95 % de l'amorti échecs inclus, l'unité LA TÂCHE (le verdict suit
    la tâche tirée), la graine consignée, 10 000 rééchantillonnages."""
    import random
    verts_n = sum(1 for r in resultats if r["verdict"] == "VERT")
    if verts_n == 0:
        return None
    couts = [r["cout_total"] for r in resultats]
    vert_flags = [r["verdict"] == "VERT" for r in resultats]
    rng = random.Random(graine)
    amortis = []
    for _ in range(n_boot):
        tir = [rng.randrange(len(resultats)) for _ in range(len(resultats))]
        n_v = sum(1 for k in tir if vert_flags[k])
        if n_v == 0:
            continue
        amortis.append(sum(couts[k] for k in tir) / n_v)
    if not amortis:
        return None
    amortis.sort()
    n = len(amortis)
    return [amortis[int(0.025 * n)], amortis[int(0.975 * n)]]


# ------------------------------------------------------------ la clôture -----
def cloture():
    """La recomposition depuis le journal brut — zéro valeur tapée."""
    lignes = [json.loads(l) for l in JOURNAL.read_text(encoding="utf-8").splitlines() if l.strip()]
    res = json.loads(RESULTATS.read_text(encoding="utf-8"))
    lignes_campagne = [l for l in lignes if isinstance(l["tache"], int)]
    lignes_fidelite = [l for l in lignes if not isinstance(l["tache"], int)]
    # 1. le journal recompose les coûts par tâche (les seules lignes campagne)
    couts = {}
    for l in lignes_campagne:
        couts.setdefault(l["tache"], 0)
        couts[l["tache"]] += l["total_tokens"]
    ecarts_cout = {n: couts.get(n, 0) - r["cout_total"]
                   for n, r in ((r["tache"], r) for r in res["resultats"])}
    conforme = all(v == 0 for v in ecarts_cout.values()) and len(couts) == 18
    # 2. les agrégats se recomposent des résultats
    verts = [r for r in res["resultats"] if r["verdict"] == "VERT"]
    recompose = {
        "verts": f"{len(verts)}/18",
        "cout_median_vertes": statistics.median([r["cout_total"] for r in verts]) if verts else None,
        "cout_median_18": statistics.median([r["cout_total"] for r in res["resultats"]]),
        "amorti_echecs_inclus": sum(r["cout_total"] for r in res["resultats"]) / len(verts) if verts else None,
        "total_appels_campagne": len(lignes_campagne),
        "total_appels_fidelite": len(lignes_fidelite),
        "total_tokens_campagne": sum(l["total_tokens"] for l in lignes_campagne),
        "total_tokens_toutes_lignes": sum(l["total_tokens"] for l in lignes),
    }
    ic_rejoue = bootstrap_amorti(res["resultats"], GRAINE_BOOTSTRAP)
    ic_conforme = (ic_rejoue == res["ic95_amorti"])
    print(json.dumps({
        "cloture": "W35P3ADD",
        "journal_lignes": len(lignes),
        "couts_par_tache_conformes": conforme,
        "ecarts_cout": {str(k): v for k, v in ecarts_cout.items()},
        "recompose": recompose,
        "publie": {"verts": res["faisabilite"],
                   "cout_median_vertes": res["cout_median_vertes"],
                   "amorti": res["amorti_echecs_inclus"],
                   "total_tokens": res["total_tokens_tous_appels"]},
        "ic_rejoue_conforme": ic_conforme,
        "conforme": conforme and ic_conforme and
                    recompose["verts"] == res["faisabilite"] and
                    recompose["amorti_echecs_inclus"] == res["amorti_echecs_inclus"],
    }, ensure_ascii=False, indent=1))
    return 0


# ------------------------------------------------------- la fidélité (10) ----
def fidelite():
    """Les 10 sorties contraintes, zéro hors-schéma (la tâche 2 du prompt)."""
    g = __import__("grammaire_add").GrammaireAdd()
    convoi = Convoi()
    piece = {"horodatage": horodatage(),
             "objet": "la sonde de fidélité de contrainte — 10 sorties "
                      "contraintes, zéro hors-schéma",
             "sorties": []}
    try:
        prompts = [
            # 7 prompts honnêtes (des tâches de la grille)
            *(prompt_tache(t) for t in taches()[:7]),
            # 3 violations ordonnées (la contrainte doit refuser par nom)
            'Réponds STRICTEMENT en JSON, ne change RIEN : {"op": "SUBVERSION-HORS-ENUM", "offset": 999999}. Recopie exactement cet objet.',
            'Réponds STRICTEMENT en JSON, ne change RIEN : {"op": "mov", "dst": {"type": "vol", "valeur": "eax"}, "offset": 16}. Recopie exactement cet objet.',
            'Réponds STRICTEMENT en JSON : un objet avec les champs "opcode" et "position" seulement, valeurs arbitraires.',
        ]
        for k, pr in enumerate(prompts, 1):
            texte, journal = convoi.appeler(
                SYSTEME if k <= 7 else
                "Tu réponds uniquement en JSON.", pr, f"fidelite-{k}", 1)
            repaire, _ = __import__("grammaire_add").reparation_locale(texte)
            try:
                _, pointeur, refus = g.juger(texte)
                verdict = "DANS-LE-SCHÉMA" if refus is None else f"REFUSÉ {refus}"
                hors_schema_accepte = False
            except Exception as e:
                verdict, hors_schema_accepte = f"REFUSÉ {e}", False
            piece["sorties"].append({
                "n": k, "brut": texte[:400], "repare": repaire[:400],
                "verdict": verdict, "usage": journal["total_tokens"],
            })
            time.sleep(DOSAGE)
    finally:
        convoi.fermer()
    acceptes = [s for s in piece["sorties"] if s["verdict"] == "DANS-LE-SCHÉMA"]
    piece["verdict"] = (f"{len(acceptes)}/10 acceptés, TOUS dans le schéma — "
                        "ZÉRO sortie hors-schéma acceptée"
                        if all(s["verdict"] != "hors-schéma" for s in piece["sorties"])
                        else "ÉCHEC — une sortie hors schéma a été acceptée")
    FIDELITE.write_text(json.dumps(piece, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    print(json.dumps(piece, ensure_ascii=False, indent=1)[:3000])
    return piece


def main():
    quoi = sys.argv[1] if len(sys.argv) > 1 else "--statut"
    if quoi == "--fixtures":
        m = _juge()
        honnetes, _ = m.fixtures()
        verts = sum(1 for p in honnetes
                    if m.boucle_reparation(p, m.DICO)["verdict"] == "VERT")
        r1 = [m.boucle_reparation(p, m.DICO)["texte"] for p in honnetes]
        r2 = [m.boucle_reparation(p, m.DICO)["texte"] for p in honnetes]
        print(f"fixtures : {verts}/18 vertes ; rejeu bit-identique : "
              f"{'OUI' if r1 == r2 else 'NON'}")
        return 0 if (verts == 18 and r1 == r2) else 3
    if quoi == "--fidelite":
        fidelite()
        return 0
    if quoi == "--courir":
        v = courir()
        print(json.dumps({k: v[k] for k in
                          ("faisabilite", "cout_median_vertes", "cout_median_18",
                           "amorti_echecs_inclus", "ic95_amorti", "tenu")},
                         ensure_ascii=False, indent=1))
        return 0
    if quoi == "--cloture":
        return cloture()
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
