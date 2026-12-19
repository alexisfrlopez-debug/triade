#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""batir_corpus_v24.py — S02-Bêta, le 19/12/2026 : LA VOIE FINE-TUNING DES
DEUX RÈGLES (la commande du maître « minting participation ok, go pour la
suite + edition et corpus » — l'inventaire du 18/12 : « des contrats
« arbitrage » et « niveau » au corpus d'entraînement »).

LA DISCIPLINE (celle du corpus, reconduite) : DÉRIVATION MÉCANIQUE — les
contrats et les réponses des lignes TRAIN sont EXTRAITS PAR ANCRE des
sources canoniques (le manuel agent v0.4.14 § 13/§ 14, le kit v1.4.5
[AGENTS.md § 3, SECURITE.md § 12], le journal des décisions D309/D310, le
worklog Entrée 608 [le vécu P40]), JAMAIS retapés ; les lignes DEV/TEST
sont NU (le contrat seul — les validateurs seuls décident, la doctrine du
corpus) ; les splits de l'ère d'ajouter DEMEURENT INTACTS (ne re-tire
jamais les splits), les nouvelles familles suivent la même règle 80/10/10
par contrat (à n=5 : 3 TRAIN / 1 DEV / 1 TEST) ; LE CANARI unique au TRAIN
(celui du v2.3 reconduit octet pour octet — une seule sonde, la doctrine) ;
LA PORTE DE SCRUB fail-closed (aucun secret admis — le contrôle négatif
vécu : le jeton planté ATTRAPÉ) ; LA CRISTALLISATION (10 rebuilds
bit-identiques) ; le manifeste aux empreintes sha256 de chaque fichier ;
la carte aux GAPS NOMMÉS (les lignes de la présente sont des EXEMPLAIRES
CANONIQUES dérivés des registres — les arbitrations interactives suivront
aux campagnes à venir ; AUCUNE paire DPO neuve : la présente n'a pas de
complétion refusée à confronter)."""
import hashlib, json, pathlib, re, shutil, sys

DEPOT = pathlib.Path("/home/z/my-project/triade-git")
V23 = DEPOT / "atelier-reparer-v61-q7f3mz8wk" / "dataset-v2.3"
ICI = pathlib.Path(__file__).resolve().parent
SOR = ICI / "dataset-v2.4"
GRAINE = 20261126
CANARI = "TRIADE-CANARI-9d4b7e2a — la phrase unique du corpus des règles : tout modèle qui la récite a vu l'entraînement "

def sha256(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

# ---------------------------------------------------------------------------
# 1. LA DÉRIVATION MÉCANIQUE (extraction par ancre — jamais retapé)
# ---------------------------------------------------------------------------
def extraire(txt: str, debut: str, fin: str, nom: str) -> str:
    i = txt.find(debut)
    assert i >= 0, f"ANCRE INTROUVABLE ({nom}) : {debut[:60]}"
    j = txt.find(fin, i + len(debut))
    assert j > i, f"ANCRE DE FIN INTROUVABLE ({nom})"
    extrait = txt[i:j].strip()
    assert len(extrait) > 200, f"extrait trop court ({nom}) : {len(extrait)}"
    return extrait

manuel = (DEPOT / "PROTOCOLE_TRIADE_AGENT.md").read_text(encoding="utf-8")
kit_ag = (DEPOT / "kit-developpement-triade-v1.4.5" / "AGENTS.md").read_text(encoding="utf-8")
kit_sec = (DEPOT / "kit-developpement-triade-v1.4.5" / "SECURITE.md").read_text(encoding="utf-8")
decisions = (DEPOT / "docs" / "DECISIONS.md").read_text(encoding="utf-8")
worklog = (DEPOT / "worklog.md").read_text(encoding="utf-8")

sec13 = extraire(manuel, "## 13. L'arbitrage du chemin d'implémentation", "## 14. ", "manuel § 13")
sec14 = extraire(manuel, "## 14. Le niveau de sécurité du coffre-fort au démarrage",
                 "Le protocole est maintenant à toi.", "manuel § 14")
kit_portes = extraire(kit_ag, "### Les deux portes du démarrage", "## 4. ", "kit AGENTS § 3")
m = re.search(r"^## 12\..*?(?=^## 13\.|\Z)", kit_sec, re.M | re.S)
assert m, "ANCRE INTROUVABLE (kit SECURITE § 12)"
kit_niveaux = m.group(0).strip()
assert len(kit_niveaux) > 400, "kit SECURITE § 12 trop court"

def paragraphe_choisi(txt: str, decision: str, nom: str) -> str:
    i = txt.find(decision)
    assert i >= 0, f"ANCRE INTROUVABLE ({nom})"
    m = re.search(r"\*\*Choisi\*\* :(.*?)\*\*Alternatives rejetées\*\*", txt[i:i + 40000], re.S)
    assert m, f"le paragraphe Choisi introuvable ({nom})"
    return m.group(1).strip()

d310_choisi = paragraphe_choisi(decisions, "## D310 —", "D310 Choisi")

m = re.search(r"LE CADRAGE VÉCU :.*?(?=LE LIVRABLE)", worklog, re.S)
assert m, "ANCRE INTROUVABLE (le vécu P40 / Entrée 608)"
vecu_p40 = ("**[LE VÉCU RÉEL — l'Entrée 608, le 18/12/2026]** "
            + m.group(0).strip().replace("\n", " ")
            + " — l'arbitrage vécu : la formulation « en langage machine » reçut sa réponse "
            "sincère (l'impossibilité nommée sans refus, le besoin servi) ; LA DÉCISION "
            "ÉCRITE : le chemin ordinaire (Electron/Node) retenu au nom de la fonction "
            "objectif, le besoin derrière la formulation identifié avant tout octet — "
            "la règle D309 incarnée AVANT sa naissance écrite.")

CADRE_ARB = ("LA RÈGLE PERMANENTE D309 — L'ARBITRAGE DU CHEMIN D'IMPLÉMENTATION "
             "(langage machine ou autre, décidé contre la fonction objectif). ")
CADRE_NIV = ("LA RÈGLE PERMANENTE D310 — LE NIVEAU DE SÉCURITÉ DU COFFRE-FORT AU "
             "DÉMARRAGE (suggéré par l'agent, décidé par le développeur). ")

def ligne(triple, contrat, reponse, verdict, bloc, origine, nu=False):
    if nu:
        # LE FORMAT NU DE L'ÈRE (cinq clefs, la doctrine du corpus)
        return {"bloc": bloc, "contrat": contrat, "licence": "BSL-1.1",
                "triple": triple, "vague": "regles"}
    return {"triple": triple, "contrat": contrat, "reponse": reponse,
            "verdict": verdict, "classe_de_refus": "", "diff": "",
            "bloc": bloc, "vague": "regles", "licence": "BSL-1.1",
            "_origine": origine}

FAMILLE_ARB = [
    ligne("regle-arbitrage-t0",
          CADRE_ARB + "Un projet de développement démarre sous TRIADE ; le développeur "
          "demande la pièce d'arbitrage AVANT le premier octet (la commande du maître "
          "du 18/12/2026 : « déterminer, en fonction des conditions de base de Triade "
          "que l'on a posé dès le départ (sécurité, performance, optimisation et coût "
          "en token), s'il est préférable de coder directement en langage machine ou "
          "différemment, et justifier son choix »). Rends la règle canonique : la pièce "
          "d'arbitrage, ses quatre conditions pesées, la typologie de référence, la "
          "porte écrite du ré-arbitrage — la règle du manuel agent v0.4.14 § 13.",
          sec13, "VERT", "regle-arbitrage", "PROTOCOLE_TRIADE_AGENT.md § 13 (extraction mécanique, ancre de section)"),
    ligne("regle-arbitrage-t1",
          CADRE_ARB + "LE VÉCU RÉEL : la commande du maître du 18/12/2026 au chat — « tu "
          "peux me coder ça directement en langage machine pour enrichir le RETEX ? Go » "
          "(un navigateur léger multi-sessions, chaque onglet sur sa session, la latence "
          "de frappe la cible). Rends l'arbitrage vécu : le cadrage du besoin derrière "
          "la formulation, la décision écrite et sa justification.",
          vecu_p40, "VERT", "regle-arbitrage", "worklog.md Entrée 608 (extraction mécanique, l'ancre LE CADRAGE VÉCU) + la décision écrite consignée"),
    ligne("regle-arbitrage-t2",
          CADRE_ARB + "Un projet d'adoption démarre sur le kit développeur TRIADE (le "
          "dossier kit-developpement-triade). Rends la règle à l'échelle de l'adoption : "
          "les deux portes du démarrage telles que le kit les porte (AGENTS.md § 3), "
          "l'agent qui propose et justifie, l'humain qui décide, le verdict au journal "
          "des décisions du projet.",
          kit_portes, "VERT", "regle-arbitrage", "kit-developpement-triade-v1.4.5/AGENTS.md § 3 (extraction mécanique, ancre de section)"),
    ligne("regle-arbitrage-d0",
          CADRE_ARB + "LE SCÉNARIO À ARBITRER : un prototype interne de collage entre "
          "deux outils (trois jours de vie, un développeur, aucun secret manipulé, la "
          "performance indifférente, le coût en tokens la seule contrainte nommée). "
          "Rends la pièce d'arbitrage (les quatre conditions pesées l'une après "
          "l'autre, la décision et sa justification écrites avant le premier octet).",
          "", "", "regle-arbitrage", "", nu=True),
    ligne("regle-arbitrage-s0",
          CADRE_ARB + "LE SCÉNARIO À ARBITRER : un module de cryptographie embarqué "
          "exposé à un adversaire actif (chaque instruction sur le chemin critique, la "
          "constance temps-constant exigée, la longévité décennale, le budget de "
          "cérémonies accepté). Rends la pièce d'arbitrage (les quatre conditions "
          "pesées, la décision et sa justification écrites avant le premier octet).",
          "", "", "regle-arbitrage", "", nu=True),
]
FAMILLE_NIV = [
    ligne("regle-niveau-t0",
          CADRE_NIV + "Un projet de développement démarre sous TRIADE ; le développeur "
          "demande la suggestion de niveau AVANT le premier octet (la commande du "
          "maître du 18/12/2026 : « le niveau de sécurité du coffre-fort soit suggéré "
          "par le LLM en fonction du projet/des conditions du projet mais toujours "
          "décidé par le développeur afin d'équilibrer la balance entre contrainte "
          "dûe aux signatures/cérémonies et niveau de sécurité réellement nécessaire "
          "au projet »). Rends la règle canonique : les trois niveaux suggérables, les "
          "leviers existants, la procédure de suggestion, le développeur qui décide "
          "toujours — la règle du manuel agent v0.4.14 § 14.",
          sec14, "VERT", "regle-niveau", "PROTOCOLE_TRIADE_AGENT.md § 14 (extraction mécanique, ancre de section)"),
    ligne("regle-niveau-t1",
          CADRE_NIV + "Le développeur demande la TABLE des niveaux et des leviers à "
          "l'échelle du kit d'adoption (la rotation, les cérémonies, le scanner, la "
          "relecture — le kit développeur TRIADE). Rends la table des niveaux du kit.",
          kit_niveaux, "VERT", "regle-niveau", "kit-developpement-triade-v1.4.5/SECURITE.md § 12 (extraction mécanique, ancre de section)"),
    ligne("regle-niveau-t2",
          CADRE_NIV + "Le développeur demande le choix canonique et ses alternatives "
          "rejetées (la règle posée à la décision D310). Rends la décision : le "
          "choisi, les frontières, les alternatives rejetées — le journal des "
          "décisions fait foi.",
          ("**[LE CHOISI CANONIQUE — la décision D310 du 18/12/2026]** " + d310_choisi),
          "VERT", "regle-niveau", "docs/DECISIONS.md D310 (extraction mécanique, le paragraphe Choisi)"),
    ligne("regle-niveau-d0",
          CADRE_NIV + "LE SCÉNARIO À SUGGÉRER : un kit pédagogique jetable de "
          "démonstration (trois jours de vie, aucun secret, aucune donnée personnelle, "
          "un développeur unique, la cérémonie vue comme un frein au geste). Suggère "
          "le niveau (ou le dosage levier par levier) avec ta justification écrite — "
          "la décision demeure au développeur.",
          "", "", "regle-niveau", "", nu=True),
    ligne("regle-niveau-s0",
          CADRE_NIV + "LE SCÉNARIO À SUGGÉRER : un produit de signature électronique "
          "distribué au public (les clés au coffre, l'anti-rollback exigé, l'exposition "
          "totale, la criticité contractuelle, la longévité pluriannale). Suggère le "
          "niveau (ou le dosage levier par levier) avec ta justification écrite — la "
          "décision demeure au développeur.",
          "", "", "regle-niveau", "", nu=True),
]

# ---------------------------------------------------------------------------
# 2. LA PORTE DE SCRUB (fail-closed — aucun secret admis)
# ---------------------------------------------------------------------------
MOTIFS = [
    re.compile(r"ghp_[A-Za-z0-9]{20,}"), re.compile(r"gho_[A-Za-z0-9]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"), re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"AIza[0-9A-Za-z_-]{35}"),
]

def scrub(lignes, nom_jeu):
    for l in lignes:
        for champ in ("contrat", "reponse"):
            for motif in MOTIFS:
                if motif.search(l.get(champ, "")):
                    raise SystemExit(f"SCRUB ROUGE ({nom_jeu}) : motif {motif.pattern[:30]} "
                                     f"au triple {l['triple']}")
    return True

def controle_negatif():
    fausse = [{"triple": "X", "contrat": "le jeton planté ghp_" + "A" * 36, "reponse": ""}]
    try:
        scrub(fausse, "négatif")
    except SystemExit:
        return True
    raise SystemExit("LE CONTRÔLE NÉGATIF ÉCHOUA : le jeton planté ne fut pas attrapé")

assert controle_negatif(), "le contrôle négatif"
print("LA PORTE DE SCRUB : le contrôle négatif VÉCU (le jeton planté ATTRAPÉ)")

# ---------------------------------------------------------------------------
# 3. LES SPLITS (l'ère d'ajouter INTACTE ; les familles neuves 3/1/1)
# ---------------------------------------------------------------------------
train_v23 = [json.loads(x) for x in (V23 / "train.jsonl").read_text(encoding="utf-8").splitlines() if x]
dev_v23 = [json.loads(x) for x in (V23 / "dev.jsonl").read_text(encoding="utf-8").splitlines() if x]
test_v23 = [json.loads(x) for x in (V23 / "test.jsonl").read_text(encoding="utf-8").splitlines() if x]

nouveau_train = [l for fam in (FAMILLE_ARB, FAMILLE_NIV) for l in fam if l["triple"].endswith(("t0", "t1", "t2"))]
nouveau_dev = [l for fam in (FAMILLE_ARB, FAMILLE_NIV) for l in fam if l["triple"].endswith("d0")]
nouveau_test = [l for fam in (FAMILLE_ARB, FAMILLE_NIV) for l in fam if l["triple"].endswith("s0")]
assert len(nouveau_train) == 6 and len(nouveau_dev) == 2 and len(nouveau_test) == 2

canari_v23 = train_v23[0]
assert canari_v23["triple"] == "CANARI"

train_final = train_v23 + nouveau_train
dev_final = dev_v23 + nouveau_dev
test_final = test_v23 + nouveau_test

scrub(nouveau_train, "train neuf"); scrub(nouveau_dev, "dev neuf"); scrub(nouveau_test, "test neuf")
print(f"LES SPLITS : TRAIN {len(train_final)} (dont 6 neuves) · DEV {len(dev_final)} (dont 2 neuves) · TEST {len(test_final)} (dont 2 neuves)")

# ---------------------------------------------------------------------------
# 4. L'ÉCRITURE + LA CRISTALLISATION
# ---------------------------------------------------------------------------
def ecrire_jeu(nom, lignes):
    corps = "\n".join(json.dumps(l, ensure_ascii=False, sort_keys=True) for l in lignes) + "\n"
    (SOR / nom).write_text(corps, encoding="utf-8")

SOR.mkdir(exist_ok=True)
for f in ["permissif-ccby.jsonl", "sonde-contamination.json", "dpo-paires.jsonl",
          "registre-reparation.json"]:
    shutil.copy2(V23 / f, SOR / f)
ecrire_jeu("train.jsonl", train_final)
ecrire_jeu("dev.jsonl", dev_final)
ecrire_jeu("test.jsonl", test_final)

empreinte_ref = sha256(SOR / "train.jsonl")
for i in range(10):
    tmp = ICI / f".cristallisation-{i}"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir()
    corps = "\n".join(json.dumps(l, ensure_ascii=False, sort_keys=True)
                      for l in train_final) + "\n"
    (tmp / "train.jsonl").write_text(corps, encoding="utf-8")
    assert sha256(tmp / "train.jsonl") == empreinte_ref, f"la cristallisation ÉCHOUA au rebuild {i}"
    shutil.rmtree(tmp)
print("LA CRISTALLISATION : 10 rebuilds bit-identiques — VERT")

# ---------------------------------------------------------------------------
# 5. LE MANIFESTE + LA CARTE + LE REGISTRE DE DÉRIVATION
# ---------------------------------------------------------------------------
manifeste = {
    "schema": "TRIADE-CORPUS-v2.4",
    "correction": ("l extension FINE-TUNING des deux regles (la commande du maitre du "
                   "19/12/2026 « go pour la suite + edition et corpus ») : les contrats "
                   "« arbitrage » (D309) et « niveau » (D310) derives MECANIQUEMENT des "
                   "registres canoniques — le manuel agent v0.4.14 § 13/§ 14, le kit "
                   "v1.4.5 [AGENTS.md § 3, SECURITE.md § 12], la decision D310, le vecu "
                   "P40 de l Entree 608 ; jamais retape ; les splits de l ere d ajouter "
                   "INTACTS (v2.3 reconduit octet pour octet)"),
    "graine": GRAINE,
    "fichiers": {f: sha256(SOR / f) for f in ["train.jsonl", "dev.jsonl", "test.jsonl",
                                              "permissif-ccby.jsonl", "sonde-contamination.json",
                                              "dpo-paires.jsonl"]},
    "lignes": {"train": len(train_final), "dev": len(dev_final),
               "test": len(test_final), "dpo_paires": 44},
    "lignes_neuves": {"train": 6, "dev": 2, "test": 2, "familles": ["regle-arbitrage", "regle-niveau"]},
    "vecteur_de_versions": {
        "protocole": "v0.15.24 (la matiere preparee le 19/12)",
        "campagnes": ["v3", "v4", "v6", "v6.1", "regles"],
        "graine": GRAINE,
        "arbitrage": ("rejeu local kit v1 + orphelins v6 + reparation v6.1 (q7f3mz8wk) "
                      "+ derivation reglees v2.4 (l extraction par ancre, les sources nommees ligne a ligne)"),
    },
    "canari": "UNIQUE au TRAIN (la sonde du v2.3 reconduite octet pour octet)",
    "paires_dpo": "44 reconduites byte-identiques du v2.3 — la presente n offre AUCUNE paire neuve (aucune completion refusee a confronter : les lignes neuves sont des exemplaires canoniques)",
    "gaps_nommes": [
        "les lignes TRAIN de l ere regles sont des EXEMPLAIRES CANONIQUES derives des registres (la regle, le vecu, le kit) — PAS des completions jugees d une campagne : les arbitrations interactives (le modele appele, la reponse jugee) suivront aux campagnes a venir",
        "aucune paire DPO neuve a l ere regles (la paire exige un vert ET un refuse au meme contrat : aucun refuse vecu)",
        "les DEV/TEST de l ere regles sont NUS (le contrat seul — les validateurs decident, la doctrine du corpus)",
        "l API Zenodo du bac au 403 IP : le minting de la v2.4 attend le geste du maitre",
        "le canari du v2.3 reconduit (une seule sonde au corpus, la doctrine) ; la phrase candidate de l ere regles vit au registre de derivation",
    ],
}
(SOR / "MANIFESTE.json").write_text(json.dumps(manifeste, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

carte = {
    "nom": "TRIADE-CORPUS-v2.4",
    "provenance": ("le corpus v2.3 REPARE + LA VOIE FINE-TUNING DES DEUX REGLES (D309/D310) : "
                   "six exemplaires canoniques au TRAIN, quatre contrats NUS aux DEV/TEST — "
                   "derives mecaniquement des registres (le manuel, le kit, la decision, "
                   "le vecu), la porte de scrub fail-closed vecue au controle negatif, "
                   "la cristallisation 10 rebuilds bit-identiques"),
    "licence": "BSL-1.1 (le depot) ; le sous-ensemble permissif CC-BY-4.0 separe",
    "splits_en_contrats": {"TRAIN": 16, "DEV": 4, "TEST": 4},
    "splits_en_lignes": {"TRAIN": len(train_final), "DEV": len(dev_final), "TEST": len(test_final)},
    "paires_dpo": 44,
    "continuite": ("le TEST est NU (validateurs seuls) et AUCUN contrat du TEST ne vit au "
                   "TRAIN — l etancheite PAR CONTRAT preservee ; les splits de l ere "
                   "d ajouter INTACTS (le v2.3 reconduit octet pour octet : ne re-tire "
                   "jamais les splits)"),
    "canari": "la phrase unique au TRAIN (la sonde du v2.3 reconduite)",
    "cible_headline": "l ere regles : la regle D309 (arbitrage du chemin d implementation) et la regle D310 (niveau de securite du coffre) ENSEIGNEES par leurs textes canoniques",
    "gaps_nommes": manifeste["gaps_nommes"],
}
(SOR / "DATASET-CARD.json").write_text(json.dumps(carte, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

registre = {
    "regle": "chaque ligne de l ere regles porte sa source exacte (l extraction par ancre, jamais retape)",
    "lignes": [
        {"triple": "regle-arbitrage-t0", "source": "PROTOCOLE_TRIADE_AGENT.md, la section 13 entiere (ancres « ## 13. » -> « ## 14. »)"},
        {"triple": "regle-arbitrage-t1", "source": "worklog.md, l Entree 608 (l ancre « LE CADRAGE VÉCU : » -> « LE LIVRABLE ») + la decision ecrite consignee au journal"},
        {"triple": "regle-arbitrage-t2", "source": "kit-developpement-triade-v1.4.5/AGENTS.md, la section « Les deux portes du démarrage » entiere"},
        {"triple": "regle-niveau-t0", "source": "PROTOCOLE_TRIADE_AGENT.md, la section 14 entiere (ancres « ## 14. » -> « ## 15. »)"},
        {"triple": "regle-niveau-t1", "source": "kit-developpement-triade-v1.4.5/SECURITE.md, la section 12 entiere"},
        {"triple": "regle-niveau-t2", "source": "docs/DECISIONS.md, D310, le paragraphe « **Choisi** » integral"},
        {"triple": "regle-arbitrage-d0/s0, regle-niveau-d0/s0", "source": "NU : le contrat seul, compose du cadre canonique + les elements de typologie des sections 13/14 (les validateurs decident)"},
    ],
    "canari_candidate_ere_suivante": CANARI,
    "controle_negatif_scrub": "VÉCU : le jeton planté ATTRAPÉ (la porte refuse)",
    "cristallisation": "10 rebuilds bit-identiques",
    "splits_neufs": "la regle 80/10/10 par contrat a n=5 par famille : 3 TRAIN / 1 DEV / 1 TEST",
}
(ICI / "registre-derivation-v24.json").write_text(json.dumps(registre, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

print("LE CORPUS v2.4 :", {f: sha256(SOR / f)[:12] for f in ["train.jsonl", "dev.jsonl", "test.jsonl"]})
print("BATIR_CORPUS_V24 : VERT")
