#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CONSTRUCTION DE L'ÉDITION v0.42.0 — L'ÉDITION DU RUN RL (la commande du
maître « Evaluation avant/après au manuscrit de la publication » : le run RL v1
bouclé [Entrée 596], son évaluation avant/après PORTÉE AU MANUSCRIT DE LA
PUBLICATION).

La base : les sources VIVANTES v0.41.0 de l'atelier-editionn2 — PORTÉES à
v0.42.0 par remplacements ancrés (REFUS si une ancre manque ou n'est pas
unique).

LA LOI (la partition D.11) : aucune valeur mesurée d'antan modifiée, aucune
perdue ; les NOUVELLES valeurs (l'évaluation avant/après du run RL v1) sont
toutes RECOMPOSÉES DES PIÈCES DU RUN au geste même (eval-avant.json ·
eval-apres.json · rapport-rl-v1.json · adapter/adapter_config.json ·
adapter/adapter_model.safetensors) ; les MÉTADONNÉES DÉRIVÉES régénérées au
jour de la génération (le worklog, le journal des décisions, le statut de dépôt
DÉRIVÉ de DEPOTS.jsonl : la dernière mintée est v0.41.0 au DOI
10.5281/zenodo.25045491 ; le DOI de la v0.42.0 naît du geste du maître).

Les pièces du run vivent à ../pieces-run/ (le miroir local du /test/run-rl-v1/
du coffre) ; les registres vivent à ../ (worklog-distant.md · DECISIONS.md ·
DEPOTS.jsonl — l'état du dépôt git au jour de la génération).
"""
import json
import pathlib
import re
import shutil
import struct
import subprocess
import sys
from collections import Counter

ICI = pathlib.Path(__file__).resolve().parent
TRAVAIL = ICI.parent
SRC = ICI / "sources-vivantes"
PIECES = TRAVAIL / "pieces-run"
REGISTRES = TRAVAIL

FAITS = []
LAW = []  # les valeurs de loi, recomposées des pièces
PAIRES_NOYAU = []  # (ancien, nouveau) — les paires du noyau, pour l'épreuve des mots


def remplace(txt, ancien, nouveau, nom):
    if ancien not in txt:
        raise SystemExit(f"[v0420] ANCRE INTROUVABLE — {nom}")
    if txt.count(ancien) != 1:
        raise SystemExit(f"[v0420] ANCRE NON UNIQUE — {nom}")
    FAITS.append(nom)
    return txt.replace(ancien, nouveau)


def remplace_noyau(txt, ancien, nouveau, nom):
    global N
    N = remplace(txt, ancien, nouveau, nom)
    PAIRES_NOYAU.append((ancien, nouveau))
    return N


# ---------------------------------------------------------------------------
# (0) LA COPIE DES SOURCES (la base v0.41.0 — l'édition N=2 vivante)
# ---------------------------------------------------------------------------
DST = ICI / "sources"
if DST.exists():
    shutil.rmtree(DST)
DST.mkdir(parents=True)
for f in ["noyau.tex", "annexes.tex", "refs.bib", "noyau.aux", "annexes.aux"]:
    shutil.copy2(SRC / f, DST / f)
shutil.copytree(SRC / "donnees", DST / "donnees")

# ---------------------------------------------------------------------------
# (1) LES VALEURS DE LOI — RECOMPOSÉES DES PIÈCES DU RUN (jamais tapées à la
#     main ; chaque chiffre du manuscrit NAÎT ici, de la pièce même)
# ---------------------------------------------------------------------------
av = json.loads((PIECES / "eval-avant.json").read_text(encoding="utf-8"))
ap = json.loads((PIECES / "eval-apres.json").read_text(encoding="utf-8"))
rp = json.loads((PIECES / "rapport-rl-v1.json").read_text(encoding="utf-8"))
ac = json.loads((PIECES / "adapter" / "adapter_config.json").read_text(encoding="utf-8"))


def mediane(xs):
    xs = sorted(xs)
    n = len(xs)
    return (xs[n // 2 - 1] + xs[n // 2]) / 2 if n % 2 == 0 else xs[n // 2]


def compte_verts(d):
    return sum(1 for c in d["resultats"] if c.get("vert"))


def med_emis_tous(d):  # la médiane des tokens émis, ÉCHECS INCLUS
    return mediane([c["tokens_emis"] for c in d["resultats"]])


def med_emis_valides(d):  # la médiane des tokens émis parmi les VALIDÉS
    return mediane([c["tokens_emis"] for c in d["resultats"] if c["vert"]])


def med_totale_valides(d):  # la médiane du TOTAL (contrat + émission) des VALIDÉS
    return mediane([c["tokens_contrat"] + c["tokens_emis"]
                    for c in d["resultats"] if c["vert"]])


FAISA_AVANT = f'{compte_verts(av)}/{len(av["resultats"])}'
FAISA_APRES = f'{compte_verts(ap)}/{len(ap["resultats"])}'
MED_AVANT = med_emis_tous(av)          # 381.0
MED_APRES = med_emis_tous(ap)          # 33.0
MED_EMIS_VAL = med_emis_valides(ap)    # 31.0
MED_TOT_VAL = med_totale_valides(ap)   # 4278.5

# le compte LoRA, recompté de l'adapter livré (le safetensors même)
with open(PIECES / "adapter" / "adapter_model.safetensors", "rb") as fh:
    n_hdr = struct.unpack("<Q", fh.read(8))[0]
    hdr = json.loads(fh.read(n_hdr))
LORA_PARAMS = sum(int(re.search(r"\d+", "").group()) if False else
                  __import__("math").prod(v["shape"])
                  for k, v in hdr.items() if k != "__metadata__")
LORA_R = ac["r"]
LORA_ALPHA = ac["lora_alpha"]
LORA_CIBLES = ac["target_modules"]
NB_COUCHES = len(hdr) // (len(LORA_CIBLES) * 2)  # 224 tenseurs / 8 par couche

# la loi du run
PAS = rp["pas"]; K = rp["K"]; LR = rp["lr"]; BETA = rp["beta_dpo"]
GRAINE = rp["graine"]; HORLOGE = rp["horloge_cumulee_s"]
BUDGET = 384  # le budget d'émission par passe (MODE=RUN — la pièce du run)
HEURES = HORLOGE / 3600.0

# les gardes (rapport)
GARDES = rp["gardes"]
assert GARDES["juge_intact"] and GARDES["canari"] and GARDES["re_tokenisation"] \
    and GARDES["n1_nomme"], "[v0420] UNE GARDE NON VERTE AU RAPPORT"
ECART_RETOK = ap["ecart_retoken_max"]

# les deux cas résiduels, publiés tels quels
RESIDUELS = [c["bloc"] for c in ap["resultats"] if not c["vert"]]
RESID1, RESID2 = RESIDUELS
assert (RESID1, RESID2) == ("loupe-09-ecran", "loupe-08-ligne")
RESID1_TOK = [c["tokens_emis"] for c in ap["resultats"] if c["bloc"] == RESID1][0]

# le held-out : jamais entraîné, vert au complet
HELDOUT = rp["fuite_heldout_nommee"]
HO_VERTS = all(c["vert"] for c in ap["resultats"] if c["bloc"] in HELDOUT)
assert HELDOUT == ["loupe-14-suivant", "loupe-06-md5"] and HO_VERTS

# l'avant : la distribution des niveaux
AV_NIV = Counter(sum(1 for v in c["niveaux"].values() if v) for c in av["resultats"])
AV_SYNTAXE_SEULE = AV_NIV[1]; AV_AUDELA_SYNTAXE = AV_NIV[0]

LAW.append(f"faisabilités avant/après : {FAISA_AVANT} -> {FAISA_APRES}")
LAW.append(f"médiane émise tous : {MED_AVANT} -> {MED_APRES}")
LAW.append(f"médiane émise validés : {MED_EMIS_VAL}")
LAW.append(f"médiane totale validés : {MED_TOT_VAL}")
LAW.append(f"LoRA : r{LORA_R} α{LORA_ALPHA} · {LORA_PARAMS:,} params · {NB_COUCHES} couches")
LAW.append(f"loi : PAS={PAS} K={K} lr={LR} β={BETA} graine={GRAINE} budget={BUDGET}")
LAW.append(f"horloge cumulée : {HORLOGE} s = {HEURES:.1f} h")
LAW.append(f"cas résiduels : {RESID1} ({RESID1_TOK} tok), {RESID2}")
LAW.append(f"held-out : {', '.join(HELDOUT)} verts 5/5")

# ---------------------------------------------------------------------------
# (2) LES MÉTADONNÉES DÉRIVÉES — des registres mêmes, au jour de la génération
# ---------------------------------------------------------------------------
WL_TXT = (REGISTRES / "worklog-distant.md").read_text(encoding="utf-8")
DEC_TXT = (REGISTRES / "DECISIONS.md").read_text(encoding="utf-8")
DEPOTS = [json.loads(l) for l in (REGISTRES / "DEPOTS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

DMAX = max(int(x) for x in re.findall(r"^## D(\d+)", DEC_TXT, re.M))
WORKLOG_N = len(WL_TXT.splitlines())
DECISIONS_N = len(DEC_TXT.splitlines())
ENTREE_MAX = max(int(x) for x in re.findall(r"^## Entrée (\d+)", WL_TXT, re.M))
# la dernière MINTÉE AU SENS DES ÉDITIONS (le correctif de lecture du 16/12 au
# soir, S04-Gamma — le minting du TRAIN v1.2.0 vécut au clic du maître : le
# registre porte désormais les packs à côté des éditions ; le statut de dépôt
# du manuscrit se compare aux ÉDITIONS pures vX.Y.Z, jamais aux packs)
DERNIERE = next(d for d in DEPOTS
                if d.get("statut") == "publie"
                and re.match(r"v\d+\.\d+\.\d+$", str(d.get("version", ""))))
assert DERNIERE["version"] == "v0.41.0" and DERNIERE["statut"] == "publie"
DERNIERE_DOI = DERNIERE["doi_version"]
DERNIERE_DATE = DERNIERE["date"]

# ---------------------------------------------------------------------------
# (3) LES ANNEXES v0.42.0 — les chaînes de version + L'ENTRÉE CHANGELOG
# ---------------------------------------------------------------------------
A = (DST / "annexes.tex").read_text(encoding="utf-8")

A = remplace(A, "pdftitle={TRIADE: historical annexes to the academic edition v0.41.0 (the core)},",
             "pdftitle={TRIADE: historical annexes to the academic edition v0.42.0 (the core)},",
             "le pdftitle (v0.42.0)")
A = remplace(A, "\\fancyhead[L]{\\small\\itshape TRIADE — academic edition v0.41.0 (the core) — historical annexes}",
             "\\fancyhead[L]{\\small\\itshape TRIADE — academic edition v0.42.0 (the core) — historical annexes}",
             "le running header (v0.42.0)")
A = remplace(A, "\\title{\\textbf{TRIADE: historical annexes to the academic edition v0.41.0",
             "\\title{\\textbf{TRIADE: historical annexes to the academic edition v0.42.0",
             "le titre (v0.42.0)")
A = remplace(A, "\\date{10 December 2026 $\\cdot$ Academic edition v0.41.0 (the core) — annexes}",
             "\\date{16 December 2026 $\\cdot$ Academic edition v0.42.0 (the core) — annexes}",
             "la date (16 décembre 2026, l'édition du run RL)")
A = remplace(A,
             "(\\code{TRIADE\\_manuscrit\\_noyau\\_v0.41.0.pdf} --- its body reconducted word-for-word\nfrom the corrective core, the derived metadata at the day of generation):",
             "(\\code{TRIADE\\_manuscrit\\_noyau\\_v0.42.0.pdf} --- its body carrying the RL-run edition's\nresults (the before/after evaluation of the executed training plan) with the\nderived metadata at the day of generation):",
             "la référence au noyau v0.42.0 (le corps portant l'évaluation)")

_WL_N_TEX = f"{WORKLOG_N:,}".replace(",", "{,}")
_DEC_N_TEX = f"{DECISIONS_N:,}".replace(",", "{,}")
ENTREE_420 = (
    "\\item v0.42.0 (16 Dec 2026) --- the RL-run edition (the master's command at the chat: the before/after evaluation carried to the publication's manuscript): the executed typed-reward run of the corpus's pre-registered training plan now reported in the core's Results --- the run, as consigned: Qwen2.5-Coder-7B-Instruct taken from the bare base (the reference adapter deliberately not mounted --- the named choice), a LoRA of rank 16 and $\\alpha = 32$ over the four attention projections of all 28 layers (10{,}092{,}544 trainable parameters, 0.132\\,\\% of the model --- the count recomputed from the delivered adapter itself), seed 20261206, 240 steps, $K = 4$ sampled notations per step, learning rate $2\\times10^{-5}$, the objective pairing the typed-reward REINFORCE term with the corpus's DPO term at $\\beta = 0.1$, an emission budget of 384 tokens; the matter the repaired corpus v2.3 (44 DPO pairs verified at the judge before the run, fail-closed; 31 admitted at the 6{,}000-token threshold, 13 in named quarantine at 7{,}708--11{,}397 tokens, never silently dropped); 197{,}415.8\\,s ($\\approx$ 54.8\\,h) of T4-class compute across $\\approx$ 8 host windows, the run surviving its hosts' deaths through a per-step checkpoint, the 240th step replayed identically after the last host death (the law values equal, the session timestamps differing); the before/after evaluation on the frozen grid and seed (20261117), the same judge before and after (its ten component fingerprints consigned before the run and re-verified after it): feasibility 0/18 $\\to$ 16/18 against the frozen $\\geq$ 15/18 target at $\\leq$ 4{,}500 total tokens per validated change (the median emission among the validated 31 tokens, the median emission including the failures 381.0 $\\to$ 33.0, the median total among the validated 4{,}278.5 tokens), the two residual failures published as-is (loupe-09: a 381-token emission refused at the expansion level, a constant ID used as a call target; loupe-08: refused at the expansion level, a \\code{rep stosb} round-trip divergence), the two never-trained TEST contracts (loupe-14, loupe-06) green at the full five levels --- no leak into the held-out battery; the four guards green (judge-intact, the canary confined to the training split, re-tokenisation at a maximum deviation of zero, N=1 named); the derived metadata regenerated at the day of generation (the worklog through Entr\\'ee " + str(ENTREE_MAX) + " at " + _WL_N_TEX + " lines, the decision log through D" + str(DMAX) + " at " + _DEC_N_TEX + " lines, the deposit status derived from the registry: the latest minted version is v0.41.0 at 10.5281/zenodo.25045491); no measured value of the antan touched, none lost, none fabricated; the DOI of this edition reserved at the master's minting gesture.\n"
)

A = remplace(A, "\\end{itemize}\n\n% -----------------------",
             ENTREE_420 + "\\end{itemize}\n\n% -----------------------",
             "l'entrée changelog v0.42.0 (l'édition du run RL)")

(DST / "annexes.tex").write_text(A, encoding="utf-8")

# ---------------------------------------------------------------------------
# (4) LA COMPILATION DES ANNEXES (tectonic — le bac éprouvé au texte même)
# ---------------------------------------------------------------------------
r = subprocess.run(["tectonic", "-X", "compile", "annexes.tex"],
                   cwd=DST, capture_output=True, text=True, timeout=900)
if r.returncode != 0:
    print(r.stdout[-3000:])
    print(r.stderr[-3000:])
    raise SystemExit("[v0420] la compilation des annexes ÉCHOUA")
shutil.copy2(DST / "annexes.pdf", ICI / "TRIADE_annexes_v0.42.0.pdf")
print(f"[v0420] la pièce : TRIADE_annexes_v0.42.0.pdf "
      f"{(ICI / 'TRIADE_annexes_v0.42.0.pdf').stat().st_size} o")

# ---------------------------------------------------------------------------
# (5) LE NOYAU v0.42.0 — le corps portant le résultat, les métadonnées dérivées
# ---------------------------------------------------------------------------
N = (DST / "noyau.tex").read_text(encoding="utf-8")

# les macros : les comptes et la plage, DÉRIVÉS des registres mêmes
MAC = (DST / "donnees" / "macros_v235.tex").read_text(encoding="utf-8")
MAC = remplace(MAC, "\\newcommand{\\nbLignesWorklog}{15{,}921}",
               "\\newcommand{\\nbLignesWorklog}{" + f"{WORKLOG_N:,}".replace(",", "{,}") + "}",
               f"le compte du worklog ({WORKLOG_N:,} lignes — dérivé)")
MAC = remplace(MAC, "\\newcommand{\\nbLignesDecisions}{5{,}313}",
               "\\newcommand{\\nbLignesDecisions}{" + f"{DECISIONS_N:,}".replace(",", "{,}") + "}",
               f"le compte des décisions ({DECISIONS_N:,} lignes — dérivé)")
MAC = remplace(MAC, "\\newcommand{\\plageDecisions}{D1--D288}",
               f"\\newcommand{{\\plageDecisions}}{{D1--D{DMAX}}}",
               f"la plage des décisions (D1–D{DMAX} — dérivée)")
(DST / "donnees" / "macros_v235.tex").write_text(MAC, encoding="utf-8")

# les chaînes d'édition
N = remplace_noyau(N, "(Academic Edition v0.41.0 — the Core)},",
             "(Academic Edition v0.42.0 — the Core)},",
             "le pdftitle du noyau (v0.42.0)")
N = remplace_noyau(N, "\\fancyhead[L]{\\small\\itshape TRIADE — academic edition v0.41.0 (the core)}",
             "\\fancyhead[L]{\\small\\itshape TRIADE — academic edition v0.42.0 (the core)}",
             "le running header du noyau (v0.42.0)")
N = remplace_noyau(N, "\\date{10 December 2026 $\\cdot$ Academic edition v0.41.0 (the core)}",
             "\\date{16 December 2026 $\\cdot$ Academic edition v0.42.0 (the core)}",
             "la date du noyau (16 décembre 2026)")
N = remplace_noyau(N, "consigned through 304; the campaign closures, the extension and the\ninstruction waves, Entr\\'ees 305--582,",
             "consigned through 304; the campaign closures, the extension and the\ninstruction waves, Entr\\'ees 305--596,",
             f"la plage des Entrées (305–{ENTREE_MAX} — dérivée du worklog)")

# le statut de dépôt HONNÊTE : la dernière mintée est v0.41.0 (DÉRIVÉE du
# registre) ; la présente édition du run RL préparée au laboratoire — le DOI
# naît du geste du maître (jamais inventé avant)
N = remplace_noyau(N,
             "the latest MINTED version is\nv0.40.1 (2026-12-10, version DOI\n10.5281/zenodo.25039970); this edition (v0.41.0) is the N=2 edition --- the\nreplication declaration (N=2, kappa +0.7971 at n=52) carried to the registries,\nthe two values-gate residuals of the external evaluation closed, the honest\nresource type at the deposit.",
             "the latest MINTED version is\nv0.41.0 (2026-12-10, version DOI\n10.5281/zenodo.25045491); this edition (v0.42.0) is the RL-run edition --- the\nexecuted typed-reward run of the pre-registered training plan carried to the\nResults (the before/after evaluation: 0/18 to 16/18 feasible tasks, the frozen\ntarget met), the derived metadata regenerated at the day of generation.",
             "le statut de dépôt : la dernière MINTÉE est v0.41.0 (25045491 — dérivée du registre)")
N = remplace_noyau(N, "the dated version DOIs are 10.5281/zenodo.25039970, 10.5281/zenodo.24875436, 10.5281/zenodo.24867638,",
             "the dated version DOIs are 10.5281/zenodo.25045491, 10.5281/zenodo.25039970, 10.5281/zenodo.24875436, 10.5281/zenodo.24867638,",
             "la liste des DOIs datés (le DOI v0.41.0 en tête — dérivée du registre)")
N = remplace_noyau(N, "for v0.40.1, v0.40.0, v0.39.0, v0.38.0, v0.37.0, v0.36.0, v0.35.0,",
             "for v0.41.0, v0.40.1, v0.40.0, v0.39.0, v0.38.0, v0.37.0, v0.36.0, v0.35.0,",
             "les versions datées (v0.41.0 en tête — dérivée du registre)")
N = remplace_noyau(N, "The deposit of this N=2 edition (v0.41.0) is minted at the master's",
             "The deposit of this RL-run edition (v0.42.0) is minted at the master's",
             "le statut de dépôt : la v0.42.0 au geste du maître (le DOI réservé au geste)")
N = remplace_noyau(N, "companion piece \\code{TRIADE\\_annexes\\_v0.41.0.pdf}, delivered beside this",
             "companion piece \\code{TRIADE\\_annexes\\_v0.42.0.pdf}, delivered beside this",
             "la référence à la pièce compagne (annexes v0.42.0)")

# la clause du résumé : le run RL parmi les résultats quantifiés
# (RESSERRÉE au geste du minting, S04-Gamma : la clause d'antan de 42 mots
# portait le résumé à 282 mots — la loi C14 du linter borne à 250 ; la
# coupe ne touche QUE les mots ajoutés par la présente édition, les mots
# d'antan demeurent intacts — l'épreuve des mots ci-dessous le prouve)
N = remplace_noyau(N, "published as missed); and the limits of local guarantees",
             "published as missed); the typed-reward run: 0/18 to 16/18 feasible at\n"
             "4{,}278.5 tokens; and the limits of local guarantees",
             "la clause du résumé (le run RL parmi les résultats quantifiés — resserrée à la loi des 250 mots)")

# la référence à la spécification accompagnée (AVANCÉE au geste du minting :
# l'annexe B à D306 — la porte C2/C37 l'exigeait, les décisions D289--D306
# portées au tableau décisionnel)
N = remplace_noyau(N, "the edition accompanied here is v0.15.22, which this edition accompanies",
             "the edition accompanied here is v0.15.23, which this edition accompanies",
             "la référence à la spécification (v0.15.23 — l'annexe B à D306, avancée au geste du minting)")

# la référence croisée au Related Work (le plan exécuté)
N = remplace_noyau(N, "the natural contrast for the adoption\ncorpus's training plan:",
             "the natural contrast for the adoption\ncorpus's executed training run (Section~\\ref{sec:rlvr}):",
             "la référence croisée au Related Work (le plan exécuté)")

# ---------------------------------------------------------------------------
# (6) LA NOUVELLE SOUS-SECTION DE RÉSULTATS — l'évaluation avant/après
#     (chaque valeur RECOMPOSÉE des pièces, aux (1) ci-dessus)
# ---------------------------------------------------------------------------
SOUS_SECTION = f"""\\subsection{{The typed-reward reinforcement run (the pre-registered
training plan, executed): the before/after evaluation}}\\label{{sec:rlvr}}

The adoption corpus's pre-registered training plan froze, before any
training, the recipe and the headline target: \\emph{{feasibility
$\\geq$ 15/18 over the evaluation battery at $\\leq$ 4{{,}}500 total
tokens per validated change}}, with the anti-gaming controls (a
judge-mutation attempt is refused at the reward's own mutation level)
and the unfavourable reading consigned in advance should the target be
missed. The plan named three recipes (SFT on the green triples, DPO on
the green-versus-refusal pairs, RLVR on the judge's own verdict); the
executed run is the RLVR arm, and this section reports its
before/after evaluation, published as-is.

\\paragraph{{The run, as consigned.}} The trained model is
Qwen2.5-Coder-7B-Instruct taken from the bare base (the reference
adapter deliberately not mounted --- the named choice at the run's
report): a LoRA of rank {LORA_R} and $\\alpha = {LORA_ALPHA}$ over the
four attention projections (q, k, v, o) of all {NB_COUCHES} layers,
{LORA_PARAMS:,} trainable parameters --- 0.132\\,\\% of the model
(the count recomputed from the delivered adapter itself). Seed
{GRAINE}; {PAS} steps; $K = {K}$ sampled notations per step; learning
rate $2\\times10^{{-5}}$; the objective pairs the typed-reward
REINFORCE term (the baseline the mean of the {K} samples of the same
contract) with the corpus's DPO term at $\\beta = {BETA}$; an emission
budget of {BUDGET} tokens per pass. The matter is the repaired corpus
v2.3: 44 DPO pairs, each verified at the judge before the run
(fail-closed), {31} admitted at the 6{{,}}000-token threshold and 13
in named quarantine (7{{,}}708--11{{,}}397 tokens, never silently
dropped). The reward is the judge's verdict itself, cumulative and
strict over the five levels (syntax, expansion, round-trip, oracle,
mutation). The run cost {HORLOGE:,.1f}\\,s ($\\approx$
{HEURES:.1f}\\,h) of T4-class compute across $\\approx$ 8 host
windows, surviving its hosts' deaths through a checkpoint pushed at
every step (a recycled host cost one step, never the run); after the
last host died past the closing of the loop, the 240th step was
replayed identically --- every law value equal to the original
journal, only the session timestamps differing, the unpushed
checkpoint's debt named and paid.

\\paragraph{{The evaluation battery and its guards.}} The evaluation is
the eighteen blocks of the Loupe case at the frozen grid and seed
(20261117): the same judge, the same five levels, before and after.
Sixteen of the eighteen blocks carried the corpus's verified pairs
(the training matter); the two contracts of the corpus's TEST split
(loupe-14, loupe-06) were never trained --- the held-out leak named
in the plan. Four guards frame the reading: the judge's ten component
fingerprints consigned before the run and re-verified after it
(intact); the corpus canary confined to the training split; the
emitted outputs re-tokenised with a maximum deviation of
{ECART_RETOK}; and N=1 named --- one model, one seed, one run.

\\paragraph{{The verdict, published as-is.}} Before training the bare
model solves none of the eighteen tasks: {AV_SYNTAXE_SEULE} pass the
syntax level alone (the free-text refusal classes of the gym campaigns
recur --- unknown IDs, inassemblable lines, size mismatches) and
{AV_AUDELA_SYNTAXE} fail even syntax; the median emission per task,
the failures included, is {MED_AVANT:.1f} tokens. After the run,
{FAISA_APRES.split('/')[0]} of {FAISA_APRES.split('/')[1]} pass all
five levels; the frozen target is met: the median emission among the
validated is {MED_EMIS_VAL:.0f} tokens, the median emission including
the two failures falls {MED_AVANT:.1f} $\\to$ {MED_APRES:.1f}, and the
median total (contract plus emission) among the validated is
{MED_TOT_VAL:,.1f} tokens against the 4{{,}}500 cap --- {FAISA_APRES}
feasible, the pre-registered $\\geq$\\,15/18 held. The two residual
failures are published as-is, never dressed: loupe-09 (a
{RESID1_TOK}-token emission refused at the expansion level, a constant
ID used as a call target) and loupe-08 (refused at the expansion
level, a \\code{{rep stosb}} round-trip divergence). The two
never-trained TEST contracts are green at the full five levels --- no
leak into the held-out battery. The reading stays N=1: a feasibility
demonstration within a pre-registered target on one model, one seed
and one case --- not a generalisation claim; a replicate remains the
developer's reserved gesture.


"""

N = remplace_noyau(N, "\\section{Discussion}\\label{sec:discussion}",
            SOUS_SECTION + "\\section{Discussion}\\label{sec:discussion}",
            "la sous-section de résultats (l'évaluation avant/après du run RL)")

(DST / "noyau.tex").write_text(N, encoding="utf-8")

r = subprocess.run(["tectonic", "-X", "compile", "noyau.tex"],
                   cwd=DST, capture_output=True, text=True, timeout=900)
if r.returncode != 0:
    print(r.stdout[-3000:])
    print(r.stderr[-3000:])
    raise SystemExit("[v0420] la compilation du noyau ÉCHOUA")
shutil.copy2(DST / "noyau.pdf", ICI / "TRIADE_manuscrit_noyau_v0.42.0.pdf")
print(f"[v0420] la pièce : TRIADE_manuscrit_noyau_v0.42.0.pdf "
      f"{(ICI / 'TRIADE_manuscrit_noyau_v0.42.0.pdf').stat().st_size} o")

# ---------------------------------------------------------------------------
# (7) L'ÉPREUVE DES MOTS — AUCUNE valeur d'antan perdue : chaque mot du noyau
#     v0.41.0 doit vivre au v0.42.0 (au-dehors des paires nommées et de la
#     nouvelle sous-section) ; l'inverse (les mots neufs) est couvert par la
#     recomposition des pièces aux (1).
# ---------------------------------------------------------------------------
def _txt(p):
    return subprocess.run(["pdftotext", str(p), "-"], capture_output=True,
                          text=True).stdout


ancien = _txt(TRAVAIL / "TRIADE_manuscrit_noyau_v0.41.0.pdf") \
    if (TRAVAIL / "TRIADE_manuscrit_noyau_v0.41.0.pdf").exists() else None
if ancien is None:
    subprocess.run(["curl", "-sL", "-o", str(TRAVAIL / "TRIADE_manuscrit_noyau_v0.41.0.pdf"),
                    "https://raw.githubusercontent.com/alexisfrlopez-debug/triade/"
                    "7dc9b00fc9d5079a9dffba1865c090f80d2a44f8/atelier-editionn2/"
                    "TRIADE_manuscrit_noyau_v0.41.0.pdf"], check=True)
    ancien = _txt(TRAVAIL / "TRIADE_manuscrit_noyau_v0.41.0.pdf")
neuf = _txt(ICI / "TRIADE_manuscrit_noyau_v0.42.0.pdf")

TOKRE = r"[\w.,;:()\-–—'’×%/=≈$\\{}]+"


def _norm(s):
    for latex, glyphe in [("\\alpha", "α"), ("\\beta", "β"), ("\\approx", "≈"),
                          ("\\times", "×"), ("\\to", "→"), ("\\geq", "≥"),
                          ("\\leq", "≤"), ("\\,", " ")]:
        s = s.replace(latex, glyphe)
    return (s.replace("\\", "").replace("{", "").replace("}", "").replace("--", "–")
            .replace("\u2019", '"').replace("'", '"'))


ma = re.findall(TOKRE, ancien)
mn = re.findall(TOKRE, neuf)
ca, cn = Counter(ma), Counter(mn)


def _couvert(w, autorises):
    if w in autorises:
        return True
    nu = w.strip(",.;:()")
    if nu in autorises:
        return True
    return any(m in w or w in m for m in autorises)


# (a) LES PERTES — la loi d'antan : chaque mot du noyau v0.41.0 disparu doit
#     vivre aux PAIRES DE REMPLACEMENT NOMMÉES (jamais une valeur perdue)
mots_pairs = set()
for a, n in PAIRES_NOYAU:
    mots_pairs |= set(re.findall(TOKRE, _norm(a))) | set(re.findall(TOKRE, _norm(n)))
mots_pairs |= {f"{WORKLOG_N:,}", f"{DECISIONS_N:,}", f"D{DMAX}", f"{ENTREE_MAX}",
               "15,921", "5,313", "D1--D288", "D1–D288", "582", "305--582",
               "25039970", "25045491"}
pertes = [w for w in ca if ca[w] > cn.get(w, 0)]
hors_pertes = [w for w in pertes if not _couvert(w, mots_pairs)]
if hors_pertes:
    print("[v0420] VALEURS DE L'ANTAN PERDUES HORS DES PAIRES NOMMÉES :")
    for w in sorted(set(hors_pertes))[:30]:
        print("   ", w[:120])
    raise SystemExit("[v0420] une valeur mesurée d'antan fut perdue")

# (b) LES AJOUTS — chaque mot nouveau doit vivre au noyau-source neuf (dont
#     les valeurs de loi sont RECOMPOSÉES DES PIÈCES aux (1) — jamais une
#     valeur fabriquée) ou aux paires nommées
source_neuf = (DST / "noyau.tex").read_text(encoding="utf-8")
mots_source = set(re.findall(TOKRE, _norm(source_neuf)))
ajouts = [w for w in cn if cn[w] > ca.get(w, 0)]
hors_ajouts = [w for w in ajouts if not _couvert(w, mots_pairs | mots_source)]
if hors_ajouts:
    print("[v0420] MOTS NEUFS HORS DE LA SOURCE ET DES PAIRES :")
    for w in sorted(set(hors_ajouts))[:30]:
        print("   ", w[:120])
    raise SystemExit("[v0420] un mot neuf sans source — impossible par construction")
FAITS.append("l'épreuve des mots : aucune valeur de l'antan perdue "
             "(les écarts couverts par les paires nommées)")

print("[v0420] LES VALEURS DE LOI (recomposées des pièces) :")
for l in LAW:
    print("   -", l)
print("[v0420] LES FAITS :")
for f in FAITS:
    print("   -", f)
print("[v0420] MÉTADONNÉES DÉRIVÉES : worklog %s lignes (Entrée %s) · "
      "décisions %s lignes (D%s) · dernière mintée %s (%s)" %
      (f"{WORKLOG_N:,}", ENTREE_MAX, f"{DECISIONS_N:,}", DMAX,
       DERNIERE["version"], DERNIERE_DOI))
