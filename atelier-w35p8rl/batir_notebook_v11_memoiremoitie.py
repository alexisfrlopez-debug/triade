#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE GÉNÉRATEUR DU NOTEBOOK v11 — LA MÉMOIRE À MOITIÉ DU MORCEAU.

Bâti à la manière du dépôt (batir_notebook_v6_reprise.py & co.) : la v10 est
chargée, SIX cellules touchées (0, 15, 16, 17, 18, 24), les autres
BYTE-IDENTIQUES ; chaque remplacement exige son ancre EXACTE (comptée) ;
la garde de syntaxe court sur les 13 cellules de code (ast.parse + compile +
le motif AST « chaîne appelée » de la 557).
"""
import ast
import hashlib
import json
import sys

SRC = "/tmp/v10.ipynb"
DST = ("/home/z/my-project/download/"
       "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v11.ipynb")

# ------------------------------------------------------------------ la source
brut = open(SRC, "rb").read()
assert hashlib.sha256(brut).hexdigest().startswith("3057ee6b"), \
    "la pièce v10 n'est pas celle de la 567 (sha256 divergeant)"
nb = json.loads(brut.decode("utf-8"))
assert len(nb["cells"]) == 25, f"25 cellules attendues, {len(nb['cells'])} vues"
v10_sources = ["".join(c["source"]) for c in nb["cells"]]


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
    "# TRIADE — ENTRAÎNEMENT RL À RÉCOMPENSE TYPÉE (v1 CORRIGÉE v10 — le Drive "
    "AU JETON TÉLVERSÉ, la sortie de la cellule 7 SAUVÉE, l'élastique "
    "PARTOUT : le morceau, l'émission, le corps, le graphe relâché)",
    "# TRIADE — ENTRAÎNEMENT RL À RÉCOMPENSE TYPÉE (v1 CORRIGÉE v11 — la "
    "mémoire à moitié du morceau, le cliquet du morceau, le journal qui "
    "tranche : l'alloué et les longueurs consignés, le diagnostic LECTURE A/B)",
)

remplacer(
    0,
    "> Graine : 20261206. Tout écart au protocole : NOMMÉ au journal de bord,\n"
    "> jamais corrigé après coup.",
    "> Graine : 20261206. Tout écart au protocole : NOMMÉ au journal de bord,\n"
    "> jamais corrigé après coup.\n"
    ">\n"
    "> **LE REMÈDE v11 (la capture du maître du 08/12 : le v10 lui-même mourut\n"
    "> au pas 9 — 14,22 Gio de tenseurs VIVANTS, 199 Mo SEULS lavables\n"
    "> [1,4 % de ce qui est détenu], le morceau 32 refusé à 20 Mo près avec\n"
    "> 11,81 Mo libres : l'échelle 256→128→64→32 était morte-née à chaque\n"
    "> palier — le SOCLE tenait tout)** : **LA MÉMOIRE À MOITIÉ DU MORCEAU**\n"
    "> (le log_softmax fp32 `[m, V]` n'est plus RETENU au graphe — les logits\n"
    "> bf16 seuls y demeurent, le softmax est RECALCULÉ au backward ; la valeur\n"
    "> et le gradient EXACTS PAR POSITION, l'écart d'ordre des additions d'un\n"
    "> ulp — nommé d'antan) · **LE CLIQUET DU MORCEAU** (le plus petit morceau\n"
    "> ayant survécu est RETENU : les passes suivantes démarrent là — le v10\n"
    "> re-marchait 256→…→32 à chaque passe) · **LE JOURNAL QUI TRANCHE**\n"
    "> (l'alloué en tête de pas, le pic et les longueurs de la paire consignés\n"
    "> à CHAQUE pas ; au décès OOM l'état est NOMMÉ ; en fin de boucle le\n"
    "> DIAGNOSTIC LECTURE A/B : le déclencheur [la paire longue] ou la fuite\n"
    "> [la dérive de l'alloué]). **LE POINT VERSION 6 EST INTACT : le pas 8 du\n"
    "> v10 REPREND D'OFFICE à la v11 — AUCUN chiffre de la loi touché**\n"
    "> (PAS=240, K=4, lr=2e-5, beta=0,1, la graine 20261206, le budget 384).",
)

# ================================================================ CELLULE 15 — le markdown des outils
remplacer(
    15,
    "sorties ; le remède v7 le tient AU JETON, quel que soit le compte du run).",
    "sorties ; le remède v7 le tient AU JETON, quel que soit le compte du run).\n"
    "\n"
    "**LE REMÈDE v11 (LA MÉMOIRE À MOITIÉ DU MORCEAU)** : en v10, chaque\n"
    "morceau RETENAIT au graphe son log_softmax fp32 `[m, V]` (19,5 Mio au\n"
    "morceau 32 — l'allocation même qui refusa au pas 9) : ~1,5 Gio retenus à\n"
    "la seule passe du rejeté de 7 816 caractères. Ici l'avant ne retient que\n"
    "LES LOGITS bf16 (LA MOITIÉ), le softmax est RECALCULÉ au backward — la\n"
    "valeur et le gradient EXACTS PAR POSITION (le même fp32, la même formule ;\n"
    "l'écart d'ordre des additions d'un ulp, nommé d'antan) — et L'AUTO-TEST au\n"
    "chargement éprouve la valeur ET le gradient contre la formulation\n"
    "littérale du v10. `MODE_EXACT_LOGSOFTMAX = True` : la formulation\n"
    "LITTÉRALE v10 (le log_softmax fp32 materialisé) si le bit-à-bit est\n"
    "exigé. **LE CLIQUET DU MORCEAU** : le plus petit morceau ayant survécu est\n"
    "RETENU — les passes suivantes démarrent là (le v10 re-marchait 256→…→32 à\n"
    "chaque passe : du temps et des allocations refusées pour rien).",
)

# ================================================================ CELLULE 16 — le code des outils
_BLOC_V11 = '''# ============================ LE REMÈDE v11 — LA MÉMOIRE À MOITIÉ DU MORCEAU
# La leçon de la capture du 08/12 (le v10 mourut au pas 9) : 14,22 Gio de
# tenseurs VIVANTS détenus, 199 Mo SEULS lavables (1,4 % de ce qui est
# détenu), le morceau 32 refusé à 20 Mo près avec 11,81 Mo libres —
# l'échelle 256→128→64→32 était morte-née à CHAQUE palier : le SOCLE
# tenait tout. Le poste nommé : chaque morceau RETENAIT au graphe son
# log_softmax fp32 [m, V] (19,5 Mio au morceau 32 — l'allocation même qui
# refusa) : ~1,5 Gio retenus à la passe du rejeté de 7 816 caractères.
# LE REMÈDE : l'avant ne retient que LES LOGITS bf16 (LA MOITIÉ) — le
# softmax est RECALCULÉ au backward (deux [m, V] fp32 transitoires au pire,
# bornés par l'élastique du morceau) ; la valeur et le gradient EXACTS PAR
# POSITION (le même fp32, la même formule ; seule l'ordre des additions
# peut osciller d'un ulp — nommé d'antan). MODE_EXACT_LOGSOFTMAX = True :
# la formulation LITTÉRALE du v10 (le log_softmax fp32 materialisé).
MODE_EXACT_LOGSOFTMAX = False


class _LogprobPositions(torch.autograd.Function):
    """la valeur EXACTE PAR POSITION, la mémoire À MOITIÉ : l'avant ne
    retient que les logits (bf16) — le log_softmax fp32 [m, V] du v10 est
    recalculé au backward, jamais retenu."""

    @staticmethod
    def forward(ctx, logits, cibles):
        lg = logits.float()                              # [*, V] fp32 TRANSITOIRE
        val = (lg.gather(-1, cibles.unsqueeze(-1)).squeeze(-1)
               - torch.logsumexp(lg, dim=-1)).sum()      # PAR POSITION, fp32
        ctx.save_for_backward(logits, cibles)            # les logits bf16 SEULS
        return val

    @staticmethod
    def backward(ctx, dval):
        logits, cibles = ctx.saved_tensors
        lg = logits.float()                              # le recalcul, TRANSITOIRE
        s = torch.softmax(lg, dim=-1)
        un = torch.zeros_like(s)
        un.scatter_(-1, cibles.unsqueeze(-1), 1.0)
        g = (un - s) * dval                              # le gradient du v10 même
        return g.to(logits.dtype), None


# LE CLIQUET DU MORCEAU (v11) : le plus petit morceau ayant survécu — les
# passes SUIVANTES démarrent là (le v10 re-marchait 256→…→32 à chaque
# passe : du temps et des allocations refusées pour rien)
LE_CLIQUET = [256]

# L'AUTO-TEST (v11) : la valeur ET le gradient de la mémoire-à-moitié contre
# la formulation LITTÉRALE du v10 — ÉPROUVÉ au chargement, jamais déclaré ;
# le quartet RNG rendu INTACT (le flux du générateur ne dévie d'un rien)
if not MODE_EXACT_LOGSOFTMAX:
    _etat_auto = quartet_rng()
    torch.manual_seed(0)
    _lg = torch.randn(2, 5, 37, device=periph, requires_grad=True)
    _ci = torch.randint(0, 37, (2, 5), device=periph)
    _lp = torch.log_softmax(_lg.float(), dim=-1)          # la formulation v10
    _v10 = _lp.gather(-1, _ci.unsqueeze(-1)).sum()
    _v10.backward()
    _g10 = _lg.grad.detach().clone()
    _lg.grad = None
    _v11 = _LogprobPositions.apply(_lg, _ci)              # la mémoire à moitié
    _v11.backward()
    _ec_v = abs(_v10.item() - _v11.item())
    _ec_g = (_g10 - _lg.grad).abs().max().item()
    poser_quartet_rng(_etat_auto)
    print(f"[auto-test/v11] la valeur v10 {_v10.item():.6f} vs v11 "
          f"{_v11.item():.6f} (écart {_ec_v:.2e}) ; le gradient max "
          f"{_ec_g:.2e} — la mémoire à moitié EXACTE")
    assert _ec_v < 1e-3 and _ec_g < 1e-3, \\
        "l'auto-test du morceau à mémoire moitié ÉCHOUE — la valeur ou le gradient dévie"


'''

remplacer(16, "def logprob_sequence(prompt_ids, rep_ids, morceau=256):",
          _BLOC_V11 + "def logprob_sequence(prompt_ids, rep_ids, morceau=256):")

remplacer(
    16,
    "    m, i = morceau, 0\n"
    "    while i < G:\n"
    "        try:\n"
    "            lp = torch.log_softmax(tete(hs[:, i:i + m, :]).float(), dim=-1)\n"
    "            total = total + lp.gather(-1, rep_ids[:, i:i + m].unsqueeze(-1)).sum()\n"
    "            i += m\n"
    "        except RuntimeError as e:\n"
    "            if \"out of memory\" not in str(e).lower() or m <= 32:\n"
    "                raise\n"
    "            gc.collect()\n"
    "            if torch.cuda.is_available():\n"
    "                torch.cuda.empty_cache()\n"
    "            m = m // 2\n"
    "            print(f\"[RL/morceau] OOM — le morceau {m * 2} DEMI à {m}, le cache \"\n"
    "                  \"LAVÉ, la valeur EXACTE (le log_softmax est PAR POSITION)\")\n"
    "    return total",
    "    # LE CLIQUET (v11) : la passe démarre au plus petit morceau ayant\n"
    "    # survécu — le rejeu du v10 re-marchait 256→128→64→32 à CHAQUE passe\n"
    "    # (du temps et des allocations refusées pour rien) ; le cliquet ne\n"
    "    # remonte JAMAIS au cours du run\n"
    "    m, i = min(morceau, LE_CLIQUET[0]), 0\n"
    "    while i < G:\n"
    "        try:\n"
    "            logits = tete(hs[:, i:i + m, :])          # [1, m, V] — le tete du v10\n"
    "            cibles = rep_ids[:, i:i + m]\n"
    "            if MODE_EXACT_LOGSOFTMAX:                 # la formulation LITTÉRALE v10\n"
    "                lp = torch.log_softmax(logits.float(), dim=-1)\n"
    "                total = total + lp.gather(-1, cibles.unsqueeze(-1)).sum()\n"
    "            else:                                     # LA MÉMOIRE À MOITIÉ (v11)\n"
    "                total = total + _LogprobPositions.apply(logits, cibles)\n"
    "            i += m\n"
    "        except RuntimeError as e:\n"
    "            if \"out of memory\" not in str(e).lower() or m <= 32:\n"
    "                raise\n"
    "            gc.collect()\n"
    "            if torch.cuda.is_available():\n"
    "                torch.cuda.empty_cache()\n"
    "            m = m // 2\n"
    "            LE_CLIQUET[0] = m                         # LE CLIQUET posé (v11)\n"
    "            print(f\"[RL/morceau] OOM — le morceau {m * 2} DEMI à {m}, le cache \"\n"
    "                  \"LAVÉ, la valeur EXACTE (le log_softmax est PAR POSITION) ; \"\n"
    "                  f\"LE CLIQUET posé à {m} — les passes suivantes démarrent là\")\n"
    "    return total",
)

# ================================================================ CELLULE 17 — le markdown de la boucle
remplacer(
    17,
    "REJOUÉ, la valeur EXACTE). AUCUN\nchiffre de la loi touché.",
    "REJOUÉ, la valeur EXACTE). AUCUN\n"
    "chiffre de la loi touché.\n"
    "\n"
    "**LE REMÈDE v11 (LE JOURNAL QUI TRANCHE)** : chaque pas consigne\n"
    "DÉSORMAIS l'ALLOCUÉ en tête de pas, le pic, et LES LONGUEURS de la paire\n"
    "DPO du pas (contrat / choisi / rejeté, en tokens) ; au DÉCÈS OOM l'état\n"
    "est NOMMÉ (alloué, pic, réservé, longueurs, cliquet — plus jamais un\n"
    "crash muet) ; en fin de boucle LE DIAGNOSTIC LECTURE A/B tranche :\n"
    "**LECTURE A** (le déclencheur — le pic coïncide à la paire la plus\n"
    "longue : resserrer la borne de longueur au contrat du juge ET la garde\n"
    "au run, les deux jamais un seul côté) ou **LECTURE B** (la fuite —\n"
    "l'alloué en tête de pas dérive : chercher le tenseur retenu). **LE POINT\n"
    "VERSION 6 EST INTACT** : le pas 8 du v10 REPREND D'OFFICE à la v11 —\n"
    "AUCUN chiffre de la loi touché (PAS=240, K=4, lr=2e-5, beta=0,1, la\n"
    "graine 20261206).",
)

# ================================================================ CELLULE 18 — la boucle
remplacer(
    18,
    "    bloc = BLOCS_ENTRAINEMENT[pas_i % len(BLOCS_ENTRAINEMENT)]\n"
    "    ids = ids_du_prompt(CONTRATS_RL[bloc])",
    "    bloc = BLOCS_ENTRAINEMENT[pas_i % len(BLOCS_ENTRAINEMENT)]\n"
    "    ids = ids_du_prompt(CONTRATS_RL[bloc])\n"
    "    ids_p = ids_ch = ids_rj = None            # (v11) lisibles au décès nommé\n"
    "    p_toks = g_ch_toks = g_rj_toks = None     # même à la mort précoce du pas",
)

remplacer(
    18,
    "    rng_debut = etat_rng()\n"
    "    for essai in (1, 2):",
    "    rng_debut = etat_rng()\n"
    "    a_debut = (torch.cuda.memory_allocated() / 2**30      # (v11) la tête\n"
    "               if periph.type == \"cuda\" else None)        # de pas — LECTURE B\n"
    "    for essai in (1, 2):",
)

remplacer(
    18,
    "            _e = etat_rng()",
    "            p_toks, g_ch_toks, g_rj_toks = (int(ids_p.shape[1]),   # (v11)\n"
    "                                            int(ids_ch.shape[1]),  # la paire\n"
    "                                            int(ids_rj.shape[1]))  # LECTURE A\n"
    "            _e = etat_rng()",
)

remplacer(
    18,
    "        except RuntimeError as e:\n"
    "            if \"out of memory\" not in str(e).lower() or essai == 2:\n"
    "                raise\n"
    "            opt.zero_grad(set_to_none=True)",
    "        except RuntimeError as e:\n"
    "            if \"out of memory\" not in str(e).lower() or essai == 2:\n"
    "                # LE DÉCÈS NOMMÉ (v11) : plus jamais un crash muet — l'état\n"
    "                # du pas au moment de mourir, lisible au journal de bord\n"
    "                if \"out of memory\" in str(e).lower() and periph.type == \"cuda\":\n"
    "                    print(f\"[RL/décès] le pas {pas_i + 1} meurt en OOM — L'ÉTAT \"\n"
    "                          f\"NOMMÉ : alloué \"\n"
    "                          f\"{torch.cuda.memory_allocated() / 2**30:.2f} Gio / \"\n"
    "                          f\"{torch.cuda.get_device_properties(0).total_memory / 2**30:.2f} Gio, \"\n"
    "                          f\"pic du pas {torch.cuda.max_memory_allocated() / 2**30:.2f} Gio, \"\n"
    "                          f\"réservé {torch.cuda.memory_reserved() / 2**30:.2f} Gio ; \"\n"
    "                          f\"la paire : contrat {p_toks if p_toks is not None else '?'} tok, \"\n"
    "                          f\"choisi {g_ch_toks if g_ch_toks is not None else '?'} tok, \"\n"
    "                          f\"rejeté {g_rj_toks if g_rj_toks is not None else '?'} tok ; \"\n"
    "                          f\"le cliquet du morceau {LE_CLIQUET[0]}\")\n"
    "                raise\n"
    "            opt.zero_grad(set_to_none=True)",
)

remplacer(
    18,
    "    if periph.type == \"cuda\":\n"
    "        entree[\"pic_gio\"] = round(torch.cuda.max_memory_allocated() / 2**30, 2)",
    "    if periph.type == \"cuda\":\n"
    "        entree[\"pic_gio\"] = round(torch.cuda.max_memory_allocated() / 2**30, 2)\n"
    "        if a_debut is not None:\n"
    "            entree[\"alloue_gio\"] = round(a_debut, 2)   # (v11) la LECTURE B\n"
    "    entree[\"p_toks\"] = p_toks        # (v11) la LECTURE A : les longueurs\n"
    "    entree[\"g_ch_toks\"] = g_ch_toks  # de la paire du pas, consignées\n"
    "    entree[\"g_rj_toks\"] = g_rj_toks",
)

remplacer(
    18,
    "          + (f\" · pic {entree['pic_gio']} Gio\" if \"pic_gio\" in entree else \"\"))",
    "          + (f\" · pic {entree['pic_gio']} Gio\" if \"pic_gio\" in entree else \"\")\n"
    "          + (f\" · alloué {entree['alloue_gio']} Gio\"\n"
    "             if \"alloue_gio\" in entree else \"\")\n"
    "          + f\" · paire {p_toks}+{g_ch_toks}/{g_rj_toks} tok\")",
)

remplacer(
    18,
    "drive_pousser_si_actif(\"journal-rl.json\")     # la poussée finale, SYNCHRONE",
    "drive_pousser_si_actif(\"journal-rl.json\")     # la poussée finale, SYNCHRONE\n"
    "\n"
    "# LE DIAGNOSTIC LECTURE A/B (v11 — le journal tranche, plus jamais\n"
    "# d'aveuglement) : LECTURE A = le DÉCLENCHEUR (le pic coïncide à la\n"
    "# paire la plus longue) ; LECTURE B = la FUITE (l'alloué en tête de pas\n"
    "# dérive) ; ni l'un ni l'autre = le SOCLE même (réduire le modèle ou la\n"
    "# séquence) — les pas v5/v10 repris portent les champs en option (get)\n"
    "_alloues = [e.get(\"alloue_gio\") for e in journal\n"
    "            if e.get(\"alloue_gio\") is not None]\n"
    "if len(_alloues) >= 2:\n"
    "    _derive = max(_alloues) - min(_alloues)\n"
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
    "          f\"{max(journal[_i_long].get('g_ch_toks') or 0, "
    "journal[_i_long].get('g_rj_toks') or 0)} tok)\")\n"
    "    if _derive > 0.5:\n"
    "        print(\"[RL/diagnostic] LECTURE B probable (LA FUITE) : l'alloué en \"\n"
    "              \"tête de pas dérive — chercher le tenseur retenu (un historique, \"\n"
    "              \"un point de reprise détenu, une double instance)\")\n"
    "    elif _i_pic == _i_long:\n"
    "        print(\"[RL/diagnostic] LECTURE A probable (LE DÉCLENCHEUR) : le pic \"\n"
    "              \"coïncide à la paire la plus longue — resserrer la borne de \"\n"
    "              \"longueur au contrat du juge ET la garde au run (les deux, \"\n"
    "              \"jamais un seul côté)\")\n"
    "    else:\n"
    "        print(\"[RL/diagnostic] NI L'UN NI L'AUTRE : le socle même est trop \"\n"
    "              \"gros — réduire (le repli LoRA plus étroit, la séquence bornée)\")",
)

# ================================================================ CELLULE 24 — le rapport
remplacer(
    24,
    "    \"run\": \"RL-v1-recompense-typée (CORRIGÉE v7 — le point À CHAQUE PAS, \"\n"
    "           \"le Drive AU JETON, la sortie de la cellule 7 sauvegardée)\",",
    "    \"run\": \"RL-v1-recompense-typée (CORRIGÉE v11 — la mémoire à moitié du \"\n"
    "           \"morceau, le cliquet du morceau, le journal qui tranche : le \"\n"
    "           \"diagnostic LECTURE A/B ; le point À CHAQUE PAS, le Drive AU \"\n"
    "           \"JETON, la sortie de la cellule 7 sauvegardée)\",",
)

remplacer(
    24,
    "        \"qu'UN pas) ; AUCUN chiffre de la loi touché (PAS=240, K=4, \"\n"
    "        \"lr=2e-5, beta=0,1, la graine 20261206)\",\n"
    "    ],",
    "        \"qu'UN pas) ; AUCUN chiffre de la loi touché (PAS=240, K=4, \"\n"
    "        \"lr=2e-5, beta=0,1, la graine 20261206)\",\n"
    "        \"la v11 : la mémoire à moitié du morceau (le log_softmax fp32 \"\n"
    "        \"[m, V] n'est plus retenu au graphe — les logits bf16 seuls, le \"\n"
    "        \"softmax recalculé au backward : la valeur et le gradient EXACTS \"\n"
    "        \"PAR POSITION, l'écart d'ordre des additions d'un ulp ; \"\n"
    "        \"MODE_EXACT_LOGSOFTMAX=True rend la formulation littérale v10) ; \"\n"
    "        \"LE CLIQUET du morceau (le plus petit survivant — les passes \"\n"
    "        \"démarrent là) ; le journal porte p_toks/g_ch_toks/g_rj_toks/\"\n"
    "        \"alloue_gio, le décès OOM nommé, le diagnostic LECTURE A/B en fin \"\n"
    "        \"de boucle ; le point VERSION 6 INTACT — le pas 8 du v10 repris \"\n"
    "        \"d'office\",\n"
    "    ],",
)

# ================================================================ LA GARDE DE SYNTAXE
code_cells = [(i, source(i)) for i, c in enumerate(nb["cells"])
              if c["cell_type"] == "code"]
assert len(code_cells) == 12, f"12 cellules de code attendues, {len(code_cells)}"
problemes = []
for i, s in code_cells:
    try:
        arbre = ast.parse(s)
        compile(s, f"<cellule {i}>", "exec")
    except SyntaxError as e:
        open(f"/tmp/cellule_{i}_faute.py", "w", encoding="utf-8").write(s)
        lignes = s.splitlines()
        print(f"[garde] cellule {i} ligne {e.lineno}: {e.msg}")
        for k in range(max(0, (e.lineno or 1) - 4), min(len(lignes), (e.lineno or 1) + 2)):
            print(f"  {k+1:4d}| {lignes[k]}")
        problemes.append(f"cellule {i} : {e}")
        continue
    for noeud in ast.walk(arbre):
        if (isinstance(noeud, ast.Call)
                and isinstance(noeud.func, ast.Constant)
                and isinstance(noeud.func.value, str)):
            problemes.append(f"cellule {i} : la chaîne APPELÉE (la pêche de la 557)")
assert not problemes, "LA GARDE ROUGE : " + "; ".join(problemes)

# ================================================================ L'ÉCRITURE + LE RECOUP
with open(DST, "w", encoding="utf-8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)

identiques = sum(1 for i in range(25)
                 if "".join(nb["cells"][i]["source"]) == v10_sources[i])
touchees = [i for i in range(25)
            if "".join(nb["cells"][i]["source"]) != v10_sources[i]]
octets = open(DST, "rb").read()
print("[v11] la pièce ÉCRITE :", DST)
print(f"[v11] {len(octets):,} octets — sha256 {hashlib.sha256(octets).hexdigest()[:16]}…")
print(f"[v11] la diff v10 → v11 : {len(touchees)} cellules touchées "
      f"({', '.join(map(str, touchees))}), {identiques}/25 BYTE-IDENTIQUES")
print("[v11] la garde de syntaxe VERTE : 12 cellules de code, "
      "ast.parse + compile + le motif « chaîne appelée » — 0 problème")
