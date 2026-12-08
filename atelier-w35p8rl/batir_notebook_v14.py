#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE GÉNÉRATEUR DU NOTEBOOK v14 — LE SEUIL D'ADMISSION + LA QUARANTAINE.

Bâti à la manière du dépôt (batir_notebook_v13.py & co.) : la v13 est
chargée (sha256 recoupée), QUATRE cellules touchées (0, 17, 18, 24), les
autres BYTE-IDENTIQUES ; chaque remplacement exige son ancre EXACTE
(comptée) ; la greffe du while de la quarantaine est MENÉE AU PROGRAMME
(le bloc essai extrait verbatim, retraité de +4 espaces, le handler
réécrit) — jamais une copie à la main du corps ; la garde de syntaxe
court sur les 12 cellules de code (ast.parse + compile + le motif AST
« chaîne appelée » de la 557).

LE FAIT (la capture du maître du 09/12 au soir) : le run v13 REPRIS [le
point du pas 8 rechargé, l'horloge cumulée 6 519 s] — l'OOM au pas 9
(essai 1/2 : le palier 512 DEMI à 256, le cache LAVÉ, le RNG REPOSÉ, le
pas REJOUÉ À L'IDENTIQUE) puis LE DÉCÈS (essai 2/2) : alloué 14,11 Gio /
14,56 Gio, le processus 14,52 Gio, réservé-non-alloué 284,25 Mo, libre
41,81 Mo, refus de 328,00 Mo ; la trace : (-coefficient * lp).backward()
de la branche REJETÉE → torch/utils/checkpoint.py unpack_hook (LA
RECALCULE) → modeling_qwen2.py MLP.forward → bitsandbytes
matmul_4bit → ops.py _dequant_linear_fallback (LE REPLI — le noyau
fusionné JAMAIS pris au poste) → F.linear : L'ALLOCATION REFUSÉE.
L'AUTOPSIE (rapport-analyse-oom-v13.txt) : (1) les remèdes v13 ONT FAIT
LEUR OFFICE — la mort traversa la tête et l'attention et mourut À LA
RECALCULE DU CHECKPOINT même, aux profondeurs du backward ; (2) le repli
bnb nommé — chaque linéaire 4 bits déquantise son poids ENTIER en bf16
(129,6 Mio par projection du MLP) au milieu d'une recalcule sans reste ;
(3) les 328 Mo DÉCODÉS : 9 034 × 18 944 × 2 o = 326,7 Mio —
l'intermédiaire [seq, 18944] DU MLP DE LA SÉQUENCE ENTIÈRE, à UNE couche
de la recalcule : LE PIC ÉCHELLE À LA SÉQUENCE, AUCUN PALIER NE LE
DIVISE. La droite des trois points (8 pas vécus ≤ 4 800 tok : pics
11,87-12,69 Gio ; les deux morts à 9 034 tok : ≥ 14,2 Gio) : ~0,44-0,50
Mio/tok — à 5 346 tok ~12,7-13,2 Gio : LA MARGE ; les 13 monstres du
dataset (≥ 7 708 tok, jusqu'à 11 397 — la 11 397 du pas 13 morte par
construction d'antan) ne passeront JAMAIS à la T4.

LE REMÈDE v14 — LE SEUIL D'ADMISSION + LA QUARANTAINE :
  (1) LE SEUIL D'ADMISSION — SEUIL_TOKS = 6000 (la séquence = contrat +
      réponse, LA BRANCHE LA PLUS LONGUE, mesurée AU RUN MÊME par le
      tokenizer du run au chargement) : 31 paires admises, 13 EN
      QUARANTAINE NOMMÉE dès le chargement (la liste imprimée — jamais
      une exclusion muette, fail-closed : la paire n'est JAMAIS
      entraînée) ; le vide nommé : AUCUNE paire entre 5 346 et 7 708 —
      le seuil coupe dans le vide ;
  (2) LA QUARANTAINE AU DÉCÈS — l'essai 2/2 tombé malgré le seuil :
      l'état NOMMÉ (le décès v11), la paire EXCLUE NOMMÉE au journal, le
      RNG REPOSÉ au début DU PAS (pas de la passe), le pas REPREND à la
      paire admissible suivante — les générations re-tirent À
      L'IDENTIQUE : le pas substitué est LE MÊME pas, le run ne meurt
      plus d'une paire ;
  (3) LE POINT VERSION 7 porte la quarantaine (la reprise la relit ;
      les points 5/6 restent lus tels quels) ; le cache de référence
      indexé à LA LIGNE (l'identité stable de la paire — le champ
      triple N'EST PAS unique : 9 valeurs sur 44).
La valeur et le gradient EXACTS ; AUCUN tirage RNG touché ; le rejeu
identique ; AUCUN chiffre de la loi touché (PAS=240, K=4, lr=2e-5,
beta=0,1, les cliquets 256/512, la graine). LA REMISE À ZÉRO : l'ordre
du maître — effacer reprise-rl/ AVANT de lancer (imprimé au markdown)."""
import ast
import hashlib
import json

SRC = ("/home/z/my-project/download/"
       "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v13.ipynb")
DST = ("/home/z/my-project/download/"
       "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v14.ipynb")

brut = open(SRC, "rb").read()
assert hashlib.sha256(brut).hexdigest().startswith("1df11a0c"), \
    "la pièce v13 n'est pas celle de la 571 (sha256 divergeant)"
nb = json.loads(brut.decode("utf-8"))
assert len(nb["cells"]) == 25, f"25 cellules attendues, {len(nb['cells'])} vues"
v13_sources = ["".join(c["source"]) for c in nb["cells"]]


def source(i):
    return "".join(nb["cells"][i]["source"])


def remplacer(i, ancien, nouveau):
    s = source(i)
    n = s.count(ancien)
    assert n == 1, f"cellule {i} : ancre vue {n} fois (1 attendu) : {ancien[:72]!r}"
    nb["cells"][i]["source"] = s.replace(ancien, nouveau).splitlines(keepends=True)


# ================================================================ CELLULE 0 — le titre
remplacer(
    0,
    "# TRIADE — ENTRAÎNEMENT RL À RÉCOMPENSE TYPÉE (v1 CORRIGÉE v13 — la "
    "mémoire à moitié GÉNÉRALISÉE : la tête recalculée ne retient que les "
    "cachés, l'attention sans empreinte retient son état au CPU)",
    "# TRIADE — ENTRAÎNEMENT RL À RÉCOMPENSE TYPÉE (v1 CORRIGÉE v14 — LE SEUIL "
    "D'ADMISSION : les paires au-delà de la carte EN QUARANTAINE NOMMÉE, le "
    "décès ne tue plus le run)",
)

remplacer(
    0,
    "> robuste au checkpointing du poste (libéré ou non — la mécanique du\n"
    "> point de contrôle est la garantie). **LE POINT VERSION 6 EST INTACT :\n"
    "> le pas 8 repris d'office — AUCUN chiffre de la loi touché.**",
    "> robuste au checkpointing du poste (libéré ou non — la mécanique du\n"
    "> point de contrôle est la garantie). **LE POINT VERSION 6 EST INTACT :\n"
    "> le pas 8 repris d'office — AUCUN chiffre de la loi touché.**\n"
    ">\n"
    "> **LE REMÈDE v14 (la capture du maître du 09/12 au soir : le run v13\n"
    "> REPRIS mourut au pas 9 DEUX FOIS — le palier 512 DEMI à 256, le pas\n"
    "> REJOUÉ À L'IDENTIQUE, la mort quand même : alloué 14,11 Gio, libre\n"
    "> 41,81 Mo ; la trace nomma LE SIÈGE — la recalcule du checkpoint même,\n"
    "> au MLP du rejeté de 9 034 tok : l'allocation refusée de 328 Mo EST\n"
    "> l'intermédiaire [seq, 18944] DE LA SÉQUENCE ENTIÈRE, et le repli bnb\n"
    "> (chaque linéaire 4 bits déquantise son poids entier en bf16 — le\n"
    "> noyau fusionné jamais pris au poste))** : **LE SEUIL D'ADMISSION** —\n"
    "> le pic ÉCHELLE à la séquence (les frontières du checkpoint [seq,\n"
    "> 3584] × 28 couches + les transitoires du MLP recalcule), AUCUN\n"
    "> palier ne le divise ; les 8 pas vécus (≤ 4 800 tok : pics\n"
    "> 11,87-12,69 Gio) contre les deux morts (9 034 tok : ≥ 14,2 Gio)\n"
    "> tracent la droite ~0,44-0,50 Mio/tok — à 5 346 tok ~12,7-13,2 Gio :\n"
    "> LA MARGE ; les 13 monstres du dataset (≥ 7 708 tok, jusqu'à 11 397)\n"
    "> EN QUARANTAINE NOMMÉE dès le chargement (la liste imprimée, jamais\n"
    "> une exclusion muette — fail-closed) ; **LA QUARANTAINE AU DÉCÈS** —\n"
    "> l'essai 2/2 tombé, la paire EXCLUE NOMMÉE au journal, le pas REPREND\n"
    "> à la paire admissible suivante : le run ne meurt plus d'une paire ;\n"
    "> le point version 7 porte la quarantaine. **LA REMISE À ZÉRO (l'ordre\n"
    "> du maître du 09/12) : effacer `reprise-rl/` des sorties AVANT de\n"
    "> lancer — le run part au pas 1/240.** AUCUN chiffre de la loi touché.",
)

# ================================================================ CELLULE 17 — le markdown de la boucle
remplacer(
    17,
    "La valeur et le gradient EXACTS, le\n"
    "rejeu identique ; au pire du dataset (11 397 tok) la passe tient\n"
    "~10,3 Gio. **LE POINT VERSION 6 EST INTACT** (le pas 8 repris\n"
    "d'office, AUCUN chiffre de la loi touché).",
    "La valeur et le gradient EXACTS, le\n"
    "rejeu identique ; au pire du dataset (11 397 tok) la passe tient\n"
    "~10,3 Gio. **LE POINT VERSION 6 EST INTACT** (le pas 8 repris\n"
    "d'office, AUCUN chiffre de la loi touché).\n"
    "\n"
    "**LE REMÈDE v14 (LE SEUIL D'ADMISSION + LA QUARANTAINE — la capture\n"
    "du maître du 09/12 au soir : le v13 REPRIS mourut au pas 9 DEUX FOIS,\n"
    "les cliquets 256/256 posés)** : l'autopsie (rapport-analyse-oom-v13)\n"
    "nomma le siège du pic — la mort traversa la tête et l'attention (les\n"
    "remèdes v13 ONT FAIT LEUR OFFICE) et mourut À LA RECALCULE DU\n"
    "CHECKPOINT, au MLP du rejeté de 9 034 tok : l'allocation refusée de\n"
    "328 Mo EST l'intermédiaire `[seq, 18944]` DE LA SÉQUENCE ENTIÈRE\n"
    "(9 034 × 18 944 × 2 o = 326,7 Mio) — LE PIC ÉCHELLE À LA SÉQUENCE,\n"
    "aucun palier ne le divise ; et LE REPLI BNB nommé dans la trace :\n"
    "`use_custom` faux au poste, chaque linéaire 4 bits déquantise son\n"
    "poids ENTIER en bf16 (129,6 Mio par projection du MLP) au milieu de\n"
    "la recalcule. LA DROITE DES TROIS POINTS : les 8 pas vécus (≤ 4 800\n"
    "tok : 11,87-12,69 Gio) et les deux morts (9 034 tok : ≥ 14,2 Gio) →\n"
    "~0,44-0,50 Mio/tok ; à 5 346 tok (la pire paire sous le seuil)\n"
    "~12,7-13,2 Gio : LA MARGE ≥ 1,3 Gio. **LE SEUIL D'ADMISSION**\n"
    "(`SEUIL_TOKS = 6000`, la séquence = contrat + réponse, la branche la\n"
    "plus longue, MESURÉE au tokenizer du run au chargement) : 31 paires\n"
    "admises, 13 EN QUARANTAINE NOMMÉE (les monstres ≥ 7 708 tok — la\n"
    "11 397 du pas 13 morte par construction d'antan) — la paire exclue\n"
    "n'est JAMAIS entraînée, jamais muette (fail-closed), et le vide\n"
    "nommé : AUCUNE paire entre 5 346 et 7 708 tok. **LA QUARANTAINE AU\n"
    "DÉCÈS** : l'essai 2/2 tombé malgré le seuil, l'état NOMMÉ (le décès\n"
    "v11), la paire EXCLUE NOMMÉE au journal, le RNG REPOSÉ au début du\n"
    "PAS, le pas REPREND à la paire admissible suivante — le pas substitué\n"
    "est LE MÊME pas, le run ne meurt plus d'une paire. Le point **VERSION\n"
    "7** porte la quarantaine (la reprise la relit ; les points 5/6\n"
    "restent lus tels quels) ; le cache de référence est indexé à LA LIGNE\n"
    "de la paire (l'identité stable — le champ triple n'est PAS unique :\n"
    "9 valeurs sur 44). **LA REMISE À ZÉRO (l'ordre du maître du 09/12) :\n"
    "effacer `reprise-rl/` du dossier des sorties AVANT de lancer — le run\n"
    "part au pas 1/240.** AUCUN chiffre de la loi touché (PAS=240, K=4,\n"
    "lr=2e-5, beta=0,1, les cliquets 256/512, la graine 20261206, le\n"
    "budget 384).",
)

# ================================================================ CELLULE 18 — le code de la boucle
# (1) l'identité stable des paires : LA LIGNE (le champ triple n'est pas unique)
remplacer(
    18,
    "    PAIRES, _prouvees = [], 0\n"
    "    for p in [json.loads(l) for l in _V23.read_text(encoding=\"utf-8\")\n"
    "              .splitlines() if l.strip()]:",
    "    PAIRES, _prouvees = [], 0\n"
    "    for _lign23, p in enumerate(json.loads(l) for l in\n"
    "                                _V23.read_text(encoding=\"utf-8\")\n"
    "                                .splitlines() if l.strip()):",
)
remplacer(
    18,
    "        PAIRES.append({\"tache\": p[\"triple_vert\"].rsplit(\"-t\", 1)[0],\n"
    "                       \"bloc\": _b, \"contrat\": p[\"prompt\"],\n"
    "                       \"choisie\": p[\"chosen\"], \"rejetee\": p[\"rejected\"]})",
    "        PAIRES.append({\"tache\": p[\"triple_vert\"].rsplit(\"-t\", 1)[0],\n"
    "                       \"bloc\": _b, \"contrat\": p[\"prompt\"],\n"
    "                       \"choisie\": p[\"chosen\"], \"rejetee\": p[\"rejected\"],\n"
    "                       \"_lign\": _lign23})    # (v14) l'identité stable : la ligne",
)
remplacer(
    18,
    "    PAIRES = PAIRES_GYM",
    "    PAIRES = [dict(p, _lign=i) for i, p in enumerate(PAIRES_GYM)]   # (v14)",
)

# (2) LE SEUIL D'ADMISSION — greffé après la garde 2/run
remplacer(
    18,
    "print(\"[garde 2/run] le canari et les contrats TEST absents des textes du run\")",
    "print(\"[garde 2/run] le canari et les contrats TEST absents des textes du run\")\n"
    "\n"
    "# LE SEUIL D'ADMISSION (v14 — le remède au second décès du pas 9, le\n"
    "# 09/12 : les cliquets 256/256 posés, le rejeté de 9 034 tok mourut à\n"
    "# 14,11 Gio alloués DANS LA RECALCULE DU CHECKPOINT — l'intermédiaire\n"
    "# du MLP [seq, 18944] de la séquence ENTIÈRE, 328 Mio refusés à\n"
    "# 41,8 Mio libres : LE PIC ÉCHELLE À LA SÉQUENCE, AUCUN PALIER NE LE\n"
    "# DIVISE) : les 8 pas vécus (≤ 4 800 tok : pics 11,87-12,69 Gio)\n"
    "# contre les deux morts (9 034 tok : ≥ 14,2 Gio) tracent la droite\n"
    "# ~0,44-0,50 Mio/tok — à 5 346 tok ~12,7-13,2 Gio : LA MARGE ; les 13\n"
    "# monstres du dataset (≥ 7 708 tok, jusqu'à 11 397 — morts par\n"
    "# construction) NE PASSERONT JAMAIS à la T4 : EN QUARANTAINE NOMMÉE\n"
    "# dès le chargement — la paire jamais entraînée, jamais muette\n"
    "# (fail-closed), la mesure refaite AU RUN MÊME par son tokenizer\n"
    "# (aucune confiance à un fichier : la mesure EST le run).\n"
    "SEUIL_TOKS = 6000    # la séquence (contrat + réponse) de la branche la plus longue\n"
    "QUARANTAINE = set()  # les lignes exclues (le seuil + les décès vécus)\n"
    "ADMISSIBLES, _exclues = [], []\n"
    "for _p in PAIRES:\n"
    "    _np = ids_du_prompt(_p[\"contrat\"])\n"
    "    _nch = int(_np.shape[1]) + int(tok(_p[\"choisie\"], add_special_tokens=False,\n"
    "                                       return_tensors=\"pt\").input_ids.shape[1])\n"
    "    _nrj = int(_np.shape[1]) + int(tok(_p[\"rejetee\"], add_special_tokens=False,\n"
    "                                       return_tensors=\"pt\").input_ids.shape[1])\n"
    "    _p[\"seq_ch\"], _p[\"seq_rj\"] = _nch, _nrj\n"
    "    if max(_nch, _nrj) <= SEUIL_TOKS:\n"
    "        ADMISSIBLES.append(_p)\n"
    "    else:\n"
    "        QUARANTAINE.add(_p[\"_lign\"])\n"
    "        _exclues.append((_p[\"_lign\"], max(_nch, _nrj)))\n"
    "assert ADMISSIBLES, \"LE SEUIL ROUGE : aucune paire admissible\"\n"
    "print(f\"[RL/seuil] {len(ADMISSIBLES)} paire(s) ADMISSIBLE(S) (séquence ≤ \"\n"
    "      f\"{SEUIL_TOKS} tok, la mesure au tokenizer du run) ; \"\n"
    "      f\"{len(_exclues)} EN QUARANTAINE NOMMÉE : \"\n"
    "      + \", \".join(f\"l{_l} ({_n:,} tok)\" for _l, _n in _exclues))",
)

# (3) la sélection de la paire : LES ADMISES SEULES
remplacer(
    18,
    "            paire_idx = pas_i % len(PAIRES)\n"
    "            paire = PAIRES[paire_idx]",
    "            paire_idx = pas_i % len(ADMISSIBLES)   # (v14) les admises seules\n"
    "            paire = ADMISSIBLES[paire_idx]",
)

# (4) le cache de référence : indexé à LA LIGNE (l'identité stable)
remplacer(
    18,
    "            if paire_idx in _REF_CACHE:\n"
    "                lp_ch_ref, lp_rj_ref = _REF_CACHE[paire_idx]\n"
    "            else:\n"
    "                with model.disable_adapter(), torch.no_grad():\n"
    "                    lp_ch_ref = logprob_sequence(ids_p, ids_ch).item()\n"
    "                    lp_rj_ref = logprob_sequence(ids_p, ids_rj).item()\n"
    "                _REF_CACHE[paire_idx] = (lp_ch_ref, lp_rj_ref)",
    "            if paire[\"_lign\"] in _REF_CACHE:\n"
    "                lp_ch_ref, lp_rj_ref = _REF_CACHE[paire[\"_lign\"]]\n"
    "            else:\n"
    "                with model.disable_adapter(), torch.no_grad():\n"
    "                    lp_ch_ref = logprob_sequence(ids_p, ids_ch).item()\n"
    "                    lp_rj_ref = logprob_sequence(ids_p, ids_rj).item()\n"
    "                _REF_CACHE[paire[\"_lign\"]] = (lp_ch_ref, lp_rj_ref)",
)

# (5) la paire lisible à la quarantaine
remplacer(
    18,
    "    ids_p = ids_ch = ids_rj = None            # (v11) lisibles au décès nommé\n"
    "    p_toks = g_ch_toks = g_rj_toks = None     # même à la mort précoce du pas",
    "    ids_p = ids_ch = ids_rj = None            # (v11) lisibles au décès nommé\n"
    "    p_toks = g_ch_toks = g_rj_toks = None     # même à la mort précoce du pas\n"
    "    paire = None                              # (v14) la quarantaine la nomme",
)

# (6) LE POINT VERSION 7 — la quarantaine voyage
remplacer(
    18,
    "    etat = {\"version\": 6, \"pas_fait\": pas_fait, \"t_cumule\": t_cumule,\n"
    "            \"lora\": get_peft_model_state_dict(model),\n"
    "            \"opt\": opt.state_dict(), \"journal\": journal,\n"
    "            \"rng\": etat_rng()}",
    "    etat = {\"version\": 7, \"pas_fait\": pas_fait, \"t_cumule\": t_cumule,\n"
    "            \"lora\": get_peft_model_state_dict(model),\n"
    "            \"opt\": opt.state_dict(), \"journal\": journal,\n"
    "            \"quarantaine\": sorted(QUARANTAINE),   # (v14) les exclues vécues\n"
    "            \"rng\": etat_rng()}",
)

# (7) la reprise : les points 5/6/7 lus + la quarantaine relue
remplacer(
    18,
    "    assert ch.get(\"version\") in (5, 6), \\\n"
    "        (\"le point de reprise n'est ni de la v5 ni de la v6 — effacer TOUT \"\n"
    "         \"le dossier des sorties pour repartir de zéro\")",
    "    assert ch.get(\"version\") in (5, 6, 7), \\\n"
    "        (\"le point de reprise n'est d'aucune version lue (5, 6, 7) — \"\n"
    "         \"effacer TOUT le dossier des sorties pour repartir de zéro\")",
)
remplacer(
    18,
    "    poser_rng(ch[\"rng\"])\n"
    "    print(f\"[RL/reprise] le point du pas {depart}/{PAS} RECHARGÉ — le run \"",
    "    poser_rng(ch[\"rng\"])\n"
    "    if ch.get(\"version\", 0) >= 7 and ch.get(\"quarantaine\"):\n"
    "        QUARANTAINE.update(ch[\"quarantaine\"])     # (v14) les exclues vécues\n"
    "        ADMISSIBLES = [p for p in PAIRES if p[\"_lign\"] not in QUARANTAINE]\n"
    "        print(f\"[RL/reprise] la quarantaine du point RELUE : \"\n"
    "              f\"{len(ch['quarantaine'])} paire(s) exclue(s) — \"\n"
    "              f\"{len(ADMISSIBLES)} admissibles\")\n"
    "    print(f\"[RL/reprise] le point du pas {depart}/{PAS} RECHARGÉ — le run \"",
)

# (8) LA GREFFE DU WHILE DE LA QUARANTAINE — menée AU PROGRAMME :
#     le bloc « for essai » extrait VERBATIM, le corps retraité de +4
#     espaces, le handler réécrit (le décès nommé v11 + la quarantaine)
s18 = source(18)
_d = s18.find("    for essai in (1, 2):\n")
_f = s18.find("\n    # 3) LE PAS : les gradients accumulés")
assert 0 <= _d < _f, "les bornes de la greffe divergent"
_bloc = s18[_d:_f]
_lignes = _bloc.splitlines(keepends=True)
assert _lignes[0].rstrip("\n") == "    for essai in (1, 2):", "la première ligne de la greffe diverge"
_corps = "".join(("    " + l if l.strip() else l) for l in _lignes[1:])
_marqueur = "            except RuntimeError as e:\n"
_i = _corps.find(_marqueur)
assert _i > 0, "le marqueur du handler introuvable (retraité)"
_corps = _corps[:_i]

_handler = (
    "            except RuntimeError as e:\n"
    "                _oom_vu = \"out of memory\" in str(e).lower()\n"
    "                if _oom_vu and essai == 2 and paire is not None and p_toks is not None:\n"
    "                    # LE DÉCÈS NOMMÉ (v11) + LA QUARANTAINE (v14) : l'état du\n"
    "                    # pas au moment de mourir, imprimé ET consigné au journal\n"
    "                    # ; la paire EXCLUE NOMMÉE (fail-closed : jamais\n"
    "                    # entraînée, jamais muette), le pas REPREND à la paire\n"
    "                    # admissible suivante DEPUIS LE RNG DU DÉBUT DU PAS — les\n"
    "                    # générations re-tirent À L'IDENTIQUE : le pas substitué\n"
    "                    # est LE MÊME pas, le run ne meurt plus d'une paire\n"
    "                    if periph.type == \"cuda\":\n"
    "                        print(f\"[RL/décès] le pas {pas_i + 1} meurt en OOM — L'ÉTAT \"\n"
    "                              f\"NOMMÉ : alloué \"\n"
    "                              f\"{torch.cuda.memory_allocated() / 2**30:.2f} Gio / \"\n"
    "                              f\"{torch.cuda.get_device_properties(0).total_memory / 2**30:.2f} Gio, \"\n"
    "                              f\"pic du pas {torch.cuda.max_memory_allocated() / 2**30:.2f} Gio, \"\n"
    "                              f\"réservé {torch.cuda.memory_reserved() / 2**30:.2f} Gio ; \"\n"
    "                              f\"la paire : contrat {p_toks} tok, \"\n"
    "                              f\"choisi {g_ch_toks} tok, \"\n"
    "                              f\"rejeté {g_rj_toks} tok ; \"\n"
    "                              f\"le cliquet du morceau {LE_CLIQUET[0]} ; \"\n"
    "                              f\"le palier de l'attention {LE_PALIER[0]}\")\n"
    "                    QUARANTAINE.add(paire[\"_lign\"])\n"
    "                    journal.append(\n"
    "                        {\"pas\": pas_i + 1, \"quarantaine\": paire[\"_lign\"],\n"
    "                         \"tache\": paire[\"tache\"],\n"
    "                         \"seq_rj\": p_toks + g_rj_toks,\n"
    "                         \"seq_ch\": p_toks + g_ch_toks, \"essais\": 2,\n"
    "                         \"cliquet\": LE_CLIQUET[0], \"palier\": LE_PALIER[0],\n"
    "                         \"alloue_gio\": (round(torch.cuda.memory_allocated()\n"
    "                                              / 2**30, 2)\n"
    "                                        if periph.type == \"cuda\" else None),\n"
    "                         \"pic_gio\": (round(torch.cuda.max_memory_allocated()\n"
    "                                           / 2**30, 2)\n"
    "                                     if periph.type == \"cuda\" else None)})\n"
    "                    print(f\"[RL/quarantaine] la paire _lign {paire['_lign']} \"\n"
    "                          f\"({paire['tache']}, séquence rejetée \"\n"
    "                          f\"{p_toks + g_rj_toks} tok) EXCLUE NOMMÉE — le pas \"\n"
    "                          f\"{pas_i + 1} REPREND à la paire admissible suivante\")\n"
    "                    opt.zero_grad(set_to_none=True)\n"
    "                    lp, terme = None, None\n"
    "                    gc.collect()\n"
    "                    if torch.cuda.is_available():\n"
    "                        torch.cuda.empty_cache()\n"
    "                    poser_rng(rng_debut)   # les générations re-tirent À L'IDENTIQUE\n"
    "                    assert len(ADMISSIBLES) > 1, (\"LA QUARANTAINE ROUGE : la \"\n"
    "                                                  \"dernière paire admissible\")\n"
    "                    ADMISSIBLES = [p for p in PAIRES\n"
    "                                   if p[\"_lign\"] not in QUARANTAINE]\n"
    "                    quarantaine_pas = True\n"
    "                    break\n"
    "                if not _oom_vu or essai == 2:\n"
    "                    # la mort SANS paire mesurée (avant la section DPO\n"
    "                    # même) : le tueur n'est pas la paire — le socle.\n"
    "                    # LA MORT VRAIE demeure (v11 : jamais un crash muet)\n"
    "                    if _oom_vu and periph.type == \"cuda\":\n"
    "                        print(f\"[RL/décès] le pas {pas_i + 1} meurt en OOM \"\n"
    "                              f\"AVANT la paire (le socle même) — alloué \"\n"
    "                              f\"{torch.cuda.memory_allocated() / 2**30:.2f} Gio\")\n"
    "                    raise\n"
    "                opt.zero_grad(set_to_none=True)\n"
    "                poser_rng(rng_debut)      # le pas rejoué re-tire LES MÊMES tirages\n"
    "                # LE GRAPHE RELÂCHÉ (v10 — la leçon lue sur la capture du v9) :\n"
    "                # les locaux de la CELLULE (lp, terme) TENAIENT le graphe de la\n"
    "                # passe manquée — des Gio d'états VIVANTS au gc, INATTEIGNABLES\n"
    "                # au lavage : le rejeu partait trop plein et l'émission du\n"
    "                # rejeu y mourut au prefill — RELÂCHÉS, le rejeu repart de la\n"
    "                # mémoire PROPRE\n"
    "                lp, terme = None, None\n"
    "                gc.collect()\n"
    "                if torch.cuda.is_available():\n"
    "                    torch.cuda.empty_cache()\n"
    "                print(f\"[RL] OOM au pas {pas_i + 1} (essai {essai}/2) — le cache \"\n"
    "                      f\"LAVÉ, le RNG REPOSÉ, le pas REJOUÉ À L'IDENTIQUE\")\n"
)

_greffe = (
    "    # (v14) LA QUARANTAINE AU DÉCÈS : l'essai 2/2 tombé, la paire EXCLUE\n"
    "    # NOMMÉE au journal, le pas REPREND à la paire admissible suivante\n"
    "    # DEPUIS LE RNG DU DÉBUT DU PAS (pris UNE FOIS par pas, avant la\n"
    "    # passe) — les générations re-tirent À L'IDENTIQUE : le pas\n"
    "    # substitué est LE MÊME pas, le run ne meurt plus d'une paire\n"
    "    while True:\n"
    "        quarantaine_pas = False\n"
    "        for essai in (1, 2):\n"
    + _corps + _handler +
    "        if not quarantaine_pas:\n"
    "            break        # (v14) le pas achevé — ou la mort vraie a propagé\n"
)
assert s18.count(_bloc) == 1, "le bloc essai vu plusieurs fois"
nb["cells"][18]["source"] = s18[:_d] + _greffe + s18[_f:].splitlines(keepends=True) \
    if False else (s18[:_d] + _greffe + s18[_f:]).splitlines(keepends=True)

# (9) le journal du pas : la paire NOMMÉE (sa ligne)
remplacer(
    18,
    "    entree[\"p_toks\"] = p_toks        # (v11) la LECTURE A : les longueurs",
    "    entree[\"paire_lign\"] = paire[\"_lign\"]   # (v14) la paire du pas, nommée\n"
    "    entree[\"p_toks\"] = p_toks        # (v11) la LECTURE A : les longueurs",
)

# (10) le diagnostic : les pas seuls (les entrées de quarantaine exclues)
remplacer(
    18,
    "_alloues = [e.get(\"alloue_gio\") for e in journal\n"
    "            if e.get(\"alloue_gio\") is not None]",
    "_pas_seuls = [e for e in journal if \"quarantaine\" not in e]   # (v14) les pas seuls\n"
    "_alloues = [e.get(\"alloue_gio\") for e in _pas_seuls\n"
    "            if e.get(\"alloue_gio\") is not None]",
)
remplacer(
    18,
    "    _i_pic = max(range(len(journal)),\n"
    "                 key=lambda k: journal[k].get(\"pic_gio\") or 0)\n"
    "    _i_long = max(range(len(journal)),\n"
    "                  key=lambda k: max(journal[k].get(\"g_ch_toks\") or 0,\n"
    "                                    journal[k].get(\"g_rj_toks\") or 0))\n"
    "    print(f\"[RL/diagnostic] l'alloué en tête de pas : min {min(_alloues)} Gio, \"\n"
    "          f\"max {max(_alloues)} Gio (dérive {_derive:.2f} Gio) ; le pic max au \"\n"
    "          f\"pas {journal[_i_pic]['pas']} ({journal[_i_pic].get('pic_gio')} Gio), \"\n"
    "          f\"la paire la plus longue au pas {journal[_i_long]['pas']} \"\n"
    "          f\"({journal[_i_long].get('p_toks')}+\"\n"
    "          f\"{max(journal[_i_long].get('g_ch_toks') or 0, journal[_i_long].get('g_rj_toks') or 0)} tok)\")",
    "    _i_pic = max(range(len(_pas_seuls)),\n"
    "                 key=lambda k: _pas_seuls[k].get(\"pic_gio\") or 0)\n"
    "    _i_long = max(range(len(_pas_seuls)),\n"
    "                  key=lambda k: max(_pas_seuls[k].get(\"g_ch_toks\") or 0,\n"
    "                                    _pas_seuls[k].get(\"g_rj_toks\") or 0))\n"
    "    print(f\"[RL/diagnostic] l'alloué en tête de pas : min {min(_alloues)} Gio, \"\n"
    "          f\"max {max(_alloues)} Gio (dérive {_derive:.2f} Gio) ; le pic max au \"\n"
    "          f\"pas {_pas_seuls[_i_pic]['pas']} ({_pas_seuls[_i_pic].get('pic_gio')} Gio), \"\n"
    "          f\"la paire la plus longue au pas {_pas_seuls[_i_long]['pas']} \"\n"
    "          f\"({_pas_seuls[_i_long].get('p_toks')}+\"\n"
    "          f\"{max(_pas_seuls[_i_long].get('g_ch_toks') or 0, _pas_seuls[_i_long].get('g_rj_toks') or 0)} tok)\")",
)
remplacer(
    18,
    "      f\"l'horloge consignée ({len(journal)} pas vécus au total, K={K}, \"\n"
    "      f\"beta={BETA_DPO}, lr={LR})\")",
    "      f\"l'horloge consignée ({len(_pas_seuls)} pas vécus au total, \"\n"
    "      f\"{len(QUARANTAINE)} paire(s) en quarantaine, K={K}, \"\n"
    "      f\"beta={BETA_DPO}, lr={LR})\")",
)

# ================================================================ CELLULE 24 — le rapport
remplacer(
    24,
    "    \"run\": \"RL-v1-recompense-typée (CORRIGÉE v13 — la mémoire à moitié \"\n"
    "           \"GÉNÉRALISÉE : la tête recalculée ne retient que les cachés \"\n"
    "           \"[m, 3584], l'attention sans empreinte retient son état au CPU ; \"\n"
    "           \"les probs [H, L, L] et les logits [G, V] ne vivent plus ; le \"\n"
    "           \"point À CHAQUE PAS, le Drive AU JETON, la sortie de la cellule 7 \"\n"
    "           \"sauvegardée)\",",
    "    \"run\": \"RL-v1-recompense-typée (CORRIGÉE v14 — LE SEUIL D'ADMISSION : \"\n"
    "           \"les paires dont la séquence (contrat + réponse) dépasse 6 000 \"\n"
    "           \"tok EN QUARANTAINE NOMMÉE (13 exclues, 31 admises), la \"\n"
    "           \"quarantaine au décès (l'essai 2/2 : la paire exclue nommée, le \"\n"
    "           \"pas repris à la suivante), le point version 7 porte la \"\n"
    "           \"quarantaine ; la mémoire à moitié généralisée de la v13 (la \"\n"
    "           \"tête recalculée, l'attention sans empreinte) demeure ; le \"\n"
    "           \"point À CHAQUE PAS, le Drive AU JETON, la sortie de la cellule 7 \"\n"
    "           \"sauvegardée)\",",
)

# ================================================================ LES GARDES
_identiques = sum(1 for i in range(25)
                  if "".join(nb["cells"][i]["source"]) == v13_sources[i])
print(f"[construction] {25 - _identiques} cellules touchées, "
      f"{_identiques} byte-identiques à la v13")
assert _identiques == 21, f"LE CÂBLAGE ROUGE : {_identiques} identiques (21 attendus)"

problemes = []
for i, c in enumerate(nb["cells"]):
    if c["cell_type"] != "code":
        continue
    src = "".join(c["source"])
    try:
        arbre = ast.parse(src)
        compile(src, f"cellule {i}", "exec")
    except SyntaxError as e:
        problemes.append(f"cellule {i} : SyntaxError {e}")
        continue
    for noeud in ast.walk(arbre):
        if (isinstance(noeud, ast.Call) and isinstance(noeud.func, ast.Constant)
                and isinstance(noeud.func.value, str)):
            problemes.append(f"cellule {i} ligne {noeud.lineno} : une chaîne appelée")
assert not problemes, "LA GARDE ROUGE : " + "; ".join(problemes)
print("[garde de syntaxe] les 12 cellules de code : ast.parse VERT, compile "
      "VERT, aucune chaîne appelée")

# (la loi : AUCUN chiffre touché — les constantes recoupées ; le point v7
#  est UN CHANGEMENT DE SCHÉMA (le champ quarantaine), pas de la loi)
_s16 = source(16)
for attendu in ("LE_CLIQUET = [256]", "LE_PALIER = [512]",
                "MODE_EXACT_LOGSOFTMAX = False", "MODE_EXACT_ATTENTION = False"):
    assert attendu in _s16, f"la constante perdue : {attendu}"
_s18 = source(18)
for attendu in ("K = 4", "LR = 2e-5", "BETA_DPO = 0.1",
                'PAS = 240 if MODE == "RUN" else 2', "SAUVEGARDE_TOUS = 1",
                "SEUIL_TOKS = 6000", '"version": 7'):
    assert attendu in _s18, f"la loi touchée : {attendu}"
# la greffe : les témoins du while de la quarantaine
for attendu in ("while True:", "quarantaine_pas = False",
                "QUARANTAINE.add(paire[\"_lign\"])",
                "ADMISSIBLES = [p for p in PAIRES",
                '"quarantaine": sorted(QUARANTAINE)'):
    assert attendu in _s18, f"la greffe absente : {attendu}"
# le while de la quarantaine : présent UNE fois (le seul while True de la 18)
assert _s18.count("while True:") == 1, "le while de la quarantaine vu plusieurs fois"
print("[garde de la loi] PAS=240 · K=4 · lr=2e-5 · beta=0,1 · le point "
      "version 7 · les cliquets 256/512 · LE SEUIL 6 000 — INTACTS ; la "
      "greffe du while de la quarantaine VERSE")

octets_v14 = json.dumps(nb, ensure_ascii=False, indent=1).encode("utf-8")
open(DST, "wb").write(octets_v14)
import hashlib as _h
print(f"[livraison] {DST}")
print(f"[livraison] {len(octets_v14):,} octets — sha256 "
      f"{_h.sha256(octets_v14).hexdigest()}")
