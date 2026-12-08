#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE GÉNÉRATEUR DU NOTEBOOK v12 — LA MÉMOIRE À MOITIÉ DE L'ATTENTION (les
paliers de requêtes).

Bâti à la manière du dépôt (batir_notebook_v11_memoiremoitie.py & co.) : la
v11 est chargée (sha256 recoupée), SIX cellules touchées (0, 15, 16, 17, 18,
24), les autres BYTE-IDENTIQUES ; chaque remplacement exige son ancre EXACTE
(comptée) ; la garde de syntaxe court sur les 12 cellules de code (ast.parse
+ compile + le motif AST « chaîne appelée » de la 557).

LE REMÈDE v12 : l'autopsie du décès du v11 au pas 9 (analyse_oom_v11.py)
nomma l'éléphant — au backward du corps, chaque couche RECALCULE
l'attention de TOUTE la séquence et le noyau math RETIENT ses probs
[28, L, L] (4,26 Gio au rejeté de 9 034 tokens) — INDÉPENDANT du morceau.
Ici l'attention court EN PALIERS de requêtes : l'avant ne retient QUE
q, k, v ; les probs [H, P, L] sont RECALCULÉES au backward, palier par
palier (P élastique), JAMAIS retenues. La valeur et le gradient EXACTS
(la formule du noyau math, PAR LIGNE de requête — l'ulpe nommé d'antan) ;
AUCUN tirage RNG (le dropout d'attention est 0,0 à la pièce — le quartet
INTACT, le rejeu identique)."""
import ast
import hashlib
import json
import sys

SRC = ("/home/z/my-project/depot/triade/atelier-w35p8rl/"
       "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v11.ipynb")
DST = ("/home/z/my-project/download/"
       "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v12.ipynb")

brut = open(SRC, "rb").read()
assert hashlib.sha256(brut).hexdigest().startswith("471392f4"), \
    "la pièce v11 n'est pas celle de la 568 (sha256 divergeant)"
nb = json.loads(brut.decode("utf-8"))
assert len(nb["cells"]) == 25, f"25 cellules attendues, {len(nb['cells'])} vues"
v11_sources = ["".join(c["source"]) for c in nb["cells"]]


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
    "# TRIADE — ENTRAÎNEMENT RL À RÉCOMPENSE TYPÉE (v1 CORRIGÉE v11 — la "
    "mémoire à moitié du morceau, le cliquet du morceau, le journal qui "
    "tranche : l'alloué et les longueurs consignés, le diagnostic LECTURE A/B)",
    "# TRIADE — ENTRAÎNEMENT RL À RÉCOMPENSE TYPÉE (v1 CORRIGÉE v12 — la "
    "mémoire à moitié de l'attention en paliers : l'éléphant [H, L, L] tué, "
    "la sonde des backends nomme l'assassin au chargement)",
)

remplacer(
    0,
    "> (PAS=240, K=4, lr=2e-5, beta=0,1, la graine 20261206, le budget 384).",
    "> (PAS=240, K=4, lr=2e-5, beta=0,1, la graine 20261206, le budget 384).\n"
    ">\n"
    "> **LE REMÈDE v12 (la capture du maître du 08/12 au soir : le v11\n"
    "> lui-même mourut au pas 9 — alloué 14,03 Gio, pic 14,29, le cliquet\n"
    "> 32 ; le choisi [5 061 tok] passa, le rejeté [9 034 tok] mourut)** :\n"
    "> **LA MÉMOIRE À MOITIÉ DE L'ATTENTION (les paliers)** — l'autopsie au\n"
    "> bac nomma l'éléphant : au backward du corps chaque couche RECALCULE\n"
    "> l'attention de TOUTE la séquence et le noyau math RETIENT ses probs\n"
    "> [28, L, L] — 4,26 Gio au seul rejeté (la T4 au bf16 refuse le flash\n"
    "> [sm80+] comme l'efficace-mémoire [sm75]) — INDÉPENDANT du morceau :\n"
    "> l'échelle morte-née ENCORE (la retenue des logits est INVARIANTE du\n"
    "> cliquet). Ici l'avant ne retient QUE q, k, v ; les probs [H, P, L]\n"
    "> sont RECALCULÉES au backward PALIER PAR PALIER (P élastique, le\n"
    "> cliquet du palier) — la valeur et le gradient EXACTS (la même\n"
    "> formule, PAR LIGNE de requête, l'ordre des additions d'un ulp —\n"
    "> nommé d'antan) ; AUCUN tirage RNG (le dropout d'attention est 0,0 —\n"
    "> le quartet INTACT, le rejeu identique) ; la sonde des backends NOMME\n"
    "> l'éléphant au chargement, la garde de câblage ÉPROUVE le dispatch\n"
    "> (fail-closed). **LE POINT VERSION 6 EST INTACT : le pas 8 repris\n"
    "> d'office — AUCUN chiffre de la loi touché.**",
)

# ================================================================ CELLULE 15 — le markdown des outils
remplacer(
    15,
    "RETENU — les passes suivantes démarrent là (le v10 re-marchait 256→…→32 à\n"
    "chaque passe : du temps et des allocations refusées pour rien).",
    "RETENU — les passes suivantes démarrent là (le v10 re-marchait 256→…→32 à\n"
    "chaque passe : du temps et des allocations refusées pour rien).\n"
    "\n"
    "**LE REMÈDE v12 (LA MÉMOIRE À MOITIÉ DE L'ATTENTION)** : l'éléphant de\n"
    "la capture du soir — au backward du corps chaque couche RECALCULE\n"
    "l'attention de toute la séquence, et le noyau math RETIENT ses probs\n"
    "[28, L, L] : 4,26 Gio au seul rejeté de 9 034 tokens (la T4 au bf16\n"
    "refuse flash [sm80+] et efficace-mémoire [sm75]) — l'échelle du morceau\n"
    "ne l'atteint JAMAIS (la retenue des logits [G, V] est INVARIANTE du\n"
    "cliquet : la somme des morceaux, le même total). La voie paliers :\n"
    "l'avant retient q, k, v SEULS, les probs [H, P, L] sont recalculées au\n"
    "backward palier par palier (P élastique, `LE_PALIER`), la valeur et le\n"
    "gradient EXACTS (la formule du noyau math, par ligne de requête ;\n"
    "l'ulpe nommé d'antan) ; AUCUN tirage RNG (dropout d'attention 0,0) —\n"
    "le rejeu reste identique. `MODE_EXACT_ATTENTION = True` : la voie\n"
    "littérale (sdpa entière) si le bit-à-bit est exigé. La sonde des\n"
    "backends s'imprime au chargement ; la garde de câblage ÉPROUVE le\n"
    "dispatch (fail-closed).",
)

# ================================================================ CELLULE 16 — le code des outils
_BLOC_V12 = '''# ============================ LE REMÈDE v12 — LA MÉMOIRE À MOITIÉ DE L'ATTENTION
# (les paliers de requêtes). La capture du maître du 08/12 au soir : LE v11
# LUI-MÊME MOURUT AU PAS 9 — alloué 14,03 Gio / 14,56 Gio, pic du pas
# 14,29 Gio, le cliquet du morceau 32, la paire 4271+790/4763 — le CHOISI
# (5 061 tok) passa, le REJETÉ (9 034 tok) mourut à SON backward. L'AUTOPSIE
# au bac (analyse_oom_v11.py) : la retenue des logits [G, V] est INVARIANTE
# du cliquet (la SOMME des morceaux — le même total à 256 comme à 32) et
# l'éléphant vit au BACKWARD du corps : chaque couche RECALCULE l'attention
# de TOUTE la séquence et le noyau math RETIENT ses probs [28, L, L] —
# 4,26 Gio au seul rejeté de 9 034 tokens (la T4 au bf16 refuse le flash
# [sm80+] comme l'efficace-mémoire [sm75]) — INDÉPENDANT du morceau :
# l'échelle morte-née ENCORE.
# LE REMÈDE : LA DOCTRINE DE LA v11 ÉTENDUE À L'ATTENTION — l'avant ne
# retient QUE q, k, v ; les probs [H, P, L] sont RECALCULÉES au backward
# PALIER PAR PALIER (P élastique, le cliquet du palier), jamais retenues.
# La valeur et le gradient EXACTS (la formule du noyau math, PAR LIGNE de
# requête — l'ordre des additions oscille d'un ulp, nommé d'antan) ; AUCUN
# tirage RNG (le dropout d'attention est 0,0 à la pièce — le quartet
# INTACT, le rejeu identique). La sonde des backends NOMME l'éléphant au
# chargement ; la garde de câblage ÉPROUVE le dispatch VIVANT (fail-closed).
# LE CONTRAT DE RETOUR : la 5.x attend [B, L, H, D] (l'interface transpose
# elle-même), la 4.x attend [B, H, L, D] (le module transpose) — la version
# LUE et la transposition CONDITIONNELLE (l'épreuve de la pose au bac
# 5.27 l'a nommée : sans elle, le module brouille têtes et positions).
MODE_EXACT_ATTENTION = False       # True : la voie littérale (sdpa entière — le secours)
LE_PALIER = [512]                  # le cliquet du palier (élastique, jamais remontant)
_APPELS_PALIERS = [0]              # la garde de câblage : le compteur du dispatch

assert float(getattr(model.config, "attention_dropout", 0.0) or 0.0) == 0.0, (
    "le dropout d'attention NON NUL — la voie paliers n'en tire AUCUN masque "
    "(la loi de la pièce : 0,0)")

try:
    _MAJOR_TF = int(str(__import__("transformers").__version__).split(".")[0])
except Exception:
    _MAJOR_TF = 5                   # l'échec de lecture dit 5.x (le Colab d'aujourd'hui)
_V12_TRANSPOSE = _MAJOR_TF >= 5   # la 5.x attend [B, L, H, D] ; la 4.x [B, H, L, D]


def _repeter_tetes(t, nh):
    "GQA : les têtes kv répétées aux têtes de requête (la voie du dépôt)"
    b, hkv, l, d = t.shape
    if hkv == nh:
        return t
    return t.unsqueeze(2).expand(b, hkv, nh // hkv, l, d).reshape(b, nh, l, d)


def _masque_palier(masque, a, m, L, Lq, periph_, dt):
    "le masque DU PALIER [B, 1, m, L] additif — la tranche du 4D reçu, ou la causalité construite (l'alignement à DROITE : les requêtes du cache)"
    if masque is not None:
        tranche = masque[..., a:a + m, :]
        if tranche.dtype == torch.bool:
            tranche = torch.zeros_like(tranche, dtype=dt).masked_fill_(
                ~tranche, torch.finfo(dt).min)
        return tranche
    decal = L - Lq
    lignes = torch.arange(a + decal, a + decal + m, device=periph_)
    cols = torch.arange(L, device=periph_)
    causal = lignes[:, None] >= cols[None, :]              # [m, L] bool
    add = torch.zeros(m, L, dtype=dt, device=periph_)
    add[~causal] = torch.finfo(dt).min
    return add.view(1, 1, m, L)


class _AttentionPaliers(torch.autograd.Function):
    """l'attention À MÉMOIRE À MOITIÉ : l'avant retient q, k, v SEULS — les
    probs [H, P, L] sont recalculées au backward, palier par palier, jamais
    retenues. La formule du noyau math, la valeur et le gradient EXACTS."""

    @staticmethod
    def forward(ctx, q, kr, vr, masque, palier, echelle):
        B, H, Lq, D = q.shape
        L = kr.shape[2]
        morceaux, a = [], 0
        while a < Lq:
            m = min(palier, Lq - a)
            try:
                sc = torch.matmul(q[..., a:a + m, :], kr.transpose(-1, -2)) * echelle
                sc = sc + _masque_palier(masque, a, m, L, Lq, q.device, q.dtype)
                pr = torch.softmax(sc, dim=-1)              # [B, H, m, L] TRANSITOIRE
                morceaux.append(torch.matmul(pr, vr))
                a += m
            except RuntimeError as e:
                if "out of memory" not in str(e).lower() or m <= 4:
                    raise
                gc.collect()
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
                palier = min(palier, m) // 2
                LE_PALIER[0] = palier                       # LE CLIQUET posé (v12)
                print(f"[RL/palier] OOM — le palier {m} DEMI à {palier}, le cache "
                      "LAVÉ — les paliers suivants démarrent là")
        ctx.save_for_backward(q, kr, vr, masque)            # q, k, v SEULS — JAMAIS les probs
        ctx.infos = (palier, echelle, L)
        return torch.cat(morceaux, dim=2) if len(morceaux) > 1 else morceaux[0]

    @staticmethod
    def backward(ctx, dout):
        q, kr, vr, masque = ctx.saved_tensors
        palier, echelle, L = ctx.infos
        B, H, Lq, D = q.shape
        dq = torch.zeros_like(q)
        dk, dv = torch.zeros_like(kr), torch.zeros_like(vr)
        a = 0
        while a < Lq:
            m = min(palier, Lq - a)
            try:
                sc = torch.matmul(q[..., a:a + m, :], kr.transpose(-1, -2)) * echelle
                sc = sc + _masque_palier(masque, a, m, L, Lq, q.device, q.dtype)
                pr = torch.softmax(sc, dim=-1)             # le RECALCUL, TRANSITOIRE
                do = dout[..., a:a + m, :]
                dpr = torch.matmul(do, vr.transpose(-1, -2))
                dsc = pr * (dpr - (dpr * pr).sum(dim=-1, keepdim=True)) * echelle
                dq[..., a:a + m, :] = torch.matmul(dsc, kr)
                dk += torch.matmul(dsc.transpose(-1, -2), q[..., a:a + m, :])
                dv += torch.matmul(pr.transpose(-1, -2), do)
                a += m
            except RuntimeError as e:
                if "out of memory" not in str(e).lower() or m <= 4:
                    raise
                gc.collect()
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
                palier = min(palier, m) // 2
                LE_PALIER[0] = palier
                print(f"[RL/palier] OOM au backward — le palier {m} DEMI à "
                      f"{palier} — les paliers suivants démarrent là")
        return dq, dk, dv, None, None, None


def _attention_paliers(module, query, key, value, attention_mask=None,
                      dropout=0.0, scaling=None, **kwargs):
    "la voie paliers : les probs [H, P, L] ne vivent JAMAIS toutes ensemble"
    _APPELS_PALIERS[0] += 1
    assert dropout == 0.0, (
        "le dropout d'attention NON NUL — la voie paliers n'en tire aucun "
        "masque (la loi de la pièce : 0,0)")
    H = query.shape[1]
    kr = _repeter_tetes(key, H)
    vr = _repeter_tetes(value, H)
    echelle = float(scaling) if scaling is not None else float(query.shape[-1] ** -0.5)
    if MODE_EXACT_ATTENTION:                               # la voie LITTÉRALE (le secours)
        causal = attention_mask is None and getattr(module, "is_causal", True)
        out = torch.nn.functional.scaled_dot_product_attention(
            query, kr, vr, attn_mask=attention_mask, is_causal=causal,
            dropout_p=0.0)
    else:
        out = _AttentionPaliers.apply(query, kr, vr, attention_mask,
                                      LE_PALIER[0], echelle)
    if _V12_TRANSPOSE:        # le contrat de la 5.x : [B, L, H, D] rendu
        out = out.transpose(1, 2).contiguous()
    return out, None


# LA POSE AU REGISTRE (v12) : l'implémentation lue à CHAQUE couche, la 4.x
# comme la 5.x — la configuration portée AU MODÈLE ET AUX MODULES ; la
# garde de câblage ÉPROUVE ensuite le dispatch VIVANT (le compteur vu au
# micro-forward) — fail-closed : un notebook sans son remède ne court JAMAIS
_REGISTRE = None
for _chemin in ("transformers.modeling_utils", "transformers"):
    try:
        _REGISTRE = getattr(__import__(_chemin, fromlist=["ALL_ATTENTION_FUNCTIONS"]),
                            "ALL_ATTENTION_FUNCTIONS")
        break
    except (ImportError, AttributeError):
        continue
if _REGISTRE is None:
    raise RuntimeError("LE REGISTRE DES ATTENTIONS INTROUVABLE — la pose des "
                       "paliers impossible : nommer l'écart au maître")
_REGISTRE["paliers_v12"] = _attention_paliers
model.config._attn_implementation = "paliers_v12"
for _m in model.modules():
    if hasattr(_m, "_attn_implementation"):
        _m._attn_implementation = "paliers_v12"

# LE CHARGEMENT (v12) : la sonde des backends NOMME l'assassin vivant ; la
# garde de câblage ÉPROUVE le dispatch ; l'auto-test éprouve la valeur ET
# les gradients contre la voie littérale — le quartet RNG rendu INTACT
_etat_v12 = quartet_rng()
_etait_v12 = model.training
model.eval()
try:
    try:
        from torch.nn.attention import SDPBackend, sdpa_kernel
        _q4 = torch.randn(1, 4, 64, 32, dtype=torch.bfloat16, device=periph)
        _k4 = torch.randn(1, 4, 64, 32, dtype=torch.bfloat16, device=periph)
        _v4 = torch.randn(1, 4, 64, 32, dtype=torch.bfloat16, device=periph)
        _pris = []
        for _nom, _bk in (("flash", SDPBackend.FLASH_ATTENTION),
                          ("efficace-mémoire", SDPBackend.EFFICIENT_ATTENTION),
                          ("math", SDPBackend.MATH)):
            try:
                with sdpa_kernel([_bk]):
                    torch.nn.functional.scaled_dot_product_attention(_q4, _k4, _v4)
                _pris.append(_nom)
                print(f"[palier/sonde] le backend sdpa {_nom} : PRIS")
            except Exception:
                print(f"[palier/sonde] le backend sdpa {_nom} : REFUSÉ")
        if "math" in _pris and "efficace-mémoire" not in _pris:
            print("[palier/sonde] L'ÉLÉPHANT NOMMÉ : seul le math demeure au "
                  "bf16 — il RETIENT ses probs [H, L, L] à la recalcule "
                  "(l'autopsie au bac)")
    except ImportError:
        print("[palier/sonde] torch sans sdpa_kernel — la sonde SAUTÉE")

    _APPELS_PALIERS[0] = 0
    _ids4 = torch.tensor([[1, 2, 3, 4]], device=periph)
    with torch.no_grad():
        corps(input_ids=_ids4, attention_mask=torch.ones_like(_ids4),
              cache_position=torch.arange(4, device=periph), use_cache=False)
    assert _APPELS_PALIERS[0] > 0, (
        "la voie paliers JAMAIS APPELÉE au dispatch — la pose diverge "
        "(nommer l'écart au maître)")
    print(f"[palier/pose] la voie paliers VÉRIFIÉE VIVANTE — {_APPELS_PALIERS[0]} "
          f"appels au micro-forward de la garde")

    torch.manual_seed(1)
    _qa = torch.randn(1, 4, 96, 32, device=periph, requires_grad=True)
    _ka = torch.randn(1, 4, 96, 32, device=periph, requires_grad=True)
    _va = torch.randn(1, 4, 96, 32, device=periph, requires_grad=True)
    _do = torch.randn(1, 4, 96, 32, device=periph)
    _lit = torch.nn.functional.scaled_dot_product_attention(_qa, _ka, _va,
                                                             is_causal=True)
    (_lit * _do).sum().backward()
    _gq, _gk, _gv = _qa.grad.clone(), _ka.grad.clone(), _va.grad.clone()
    _qa.grad = _ka.grad = _va.grad = None
    _P_avant = LE_PALIER[0]
    LE_PALIER[0] = 16
    _pal = _attention_paliers(None, _qa, _ka, _va)[0]      # 6 paliers de 16
    LE_PALIER[0] = _P_avant
    (_pal * _do).sum().backward()
    _ec_v = (_pal - _lit).abs().max().item()
    _ec_g = max((_qa.grad - _gq).abs().max().item(),
                (_ka.grad - _gk).abs().max().item(),
                (_va.grad - _gv).abs().max().item())
    print(f"[palier/auto-test] la valeur littérale {_lit.sum().item():.6f} vs "
          f"paliers {_pal.sum().item():.6f} (écart max {_ec_v:.2e}) ; les "
          f"gradients max {_ec_g:.2e} — la mémoire à moitié EXACTE")
    assert _ec_v < 1e-4 and _ec_g < 1e-4, (
        "l'auto-test des paliers ÉCHOUE — la valeur ou le gradient dévie")

    torch.manual_seed(2)
    _qb = torch.randn(1, 4, 96, 32, device=periph, dtype=torch.bfloat16,
                      requires_grad=True)
    _kb = torch.randn(1, 4, 96, 32, device=periph, dtype=torch.bfloat16,
                      requires_grad=True)
    _vb = torch.randn(1, 4, 96, 32, device=periph, dtype=torch.bfloat16,
                      requires_grad=True)
    _dob = torch.randn(1, 4, 96, 32, device=periph, dtype=torch.bfloat16)
    _litb = torch.nn.functional.scaled_dot_product_attention(_qb, _kb, _vb,
                                                             is_causal=True)
    (_litb * _dob).sum().backward()
    _gqb = _qb.grad.clone()
    _qb.grad = None
    LE_PALIER[0] = 16
    _palb = _attention_paliers(None, _qb, _kb, _vb)[0]
    LE_PALIER[0] = _P_avant
    (_palb * _dob).sum().backward()
    _ec_vb = (_palb - _litb).abs().max().item()
    _ec_gb = (_qb.grad - _gqb).abs().max().item()
    print(f"[palier/auto-test] le bf16 vécu : la valeur (écart max {_ec_vb:.2e}) ; "
          f"le gradient max {_ec_gb:.2e} (un quantum bf16 ≈ {2 ** -8:.2e} relatif)")
    assert _ec_vb < 5e-2 and _ec_gb < 5e-2, (
        "l'auto-test bf16 des paliers ÉCHOUE — la valeur ou le gradient dévie")
finally:
    model.train(_etait_v12)
poser_quartet_rng(_etat_v12)


'''

remplacer(16, "def logprob_sequence(prompt_ids, rep_ids, morceau=256):",
          _BLOC_V12 + "def logprob_sequence(prompt_ids, rep_ids, morceau=256):")

# ================================================================ CELLULE 17 — le markdown de la boucle
remplacer(
    17,
    "au run, les deux jamais un seul côté) ou **LECTURE B** (la fuite —\n"
    "l'alloué en tête de pas dérive : chercher le tenseur retenu). **LE POINT\n"
    "VERSION 6 EST INTACT** : le pas 8 du v10 REPREND D'OFFICE à la v11 —\n"
    "AUCUN chiffre de la loi touché (PAS=240, K=4, lr=2e-5, beta=0,1, la\n"
    "graine 20261206).",
    "au run, les deux jamais un seul côté) ou **LECTURE B** (la fuite —\n"
    "l'alloué en tête de pas dérive : chercher le tenseur retenu). **LE POINT\n"
    "VERSION 6 EST INTACT** : le pas 8 du v10 REPREND D'OFFICE à la v11 —\n"
    "AUCUN chiffre de la loi touché (PAS=240, K=4, lr=2e-5, beta=0,1, la\n"
    "graine 20261206).\n"
    "\n"
    "**LE REMÈDE v12 (l'attention en paliers)** : le décès OOM nomme\n"
    "DÉSORMAIS le palier de l'attention à côté du cliquet du morceau ; la\n"
    "sonde des backends sdpa s'imprime au chargement — l'éléphant [H, L, L]\n"
    "nommé vivant AVANT le premier pas ; la garde de câblage éprouve le\n"
    "dispatch (fail-closed). **LE POINT VERSION 6 EST INTACT** (le pas 8\n"
    "repris d'office, AUCUN chiffre de la loi touché).",
)

# ================================================================ CELLULE 18 — la boucle
remplacer(
    18,
    '                          f"le cliquet du morceau {LE_CLIQUET[0]}")',
    '                          f"le cliquet du morceau {LE_CLIQUET[0]} ; "\n'
    '                          f"le palier de l\'attention {LE_PALIER[0]}")',
)

# ================================================================ CELLULE 24 — le rapport
remplacer(
    24,
    '    "run": "RL-v1-recompense-typée (CORRIGÉE v11 — la mémoire à moitié du "\n'
    '           "morceau, le cliquet du morceau, le journal qui tranche : le "\n'
    '           "diagnostic LECTURE A/B ; le point À CHAQUE PAS, le Drive AU "\n'
    '           "JETON, la sortie de la cellule 7 sauvegardée)",',
    '    "run": "RL-v1-recompense-typée (CORRIGÉE v12 — la mémoire à moitié de "\n'
    '           "l\'attention en paliers : les probs [H, L, L] ne vivent plus ; "\n'
    '           "la sonde des backends au chargement, le palier nommé au décès ; "\n'
    '           "le point À CHAQUE PAS, le Drive AU JETON, la sortie de la "\n'
    '           "cellule 7 sauvegardée)",',
)

remplacer(
    24,
    '        "de boucle ; le point VERSION 6 INTACT — le pas 8 du v10 repris "\n'
    '        "d\'office",\n'
    '    ],',
    '        "de boucle ; le point VERSION 6 INTACT — le pas 8 du v10 repris "\n'
    '        "d\'office",\n'
    '        "la v12 : la mémoire à moitié de l\'ATTENTION (en paliers — les "\n'
    '        "probs [H, P, L] recalculées au backward, jamais retenues : "\n'
    '        "l\'éléphant [28, L, L] du noyau math de la T4 tué ; la valeur et "\n'
    '        "le gradient EXACTS par ligne de requête, l\'ulpe nommé d\'antan ; "\n'
    '        "AUCUN tirage RNG — le quartet intact ; la sonde des backends au "\n'
    '        "chargement, le palier nommé au décès ; le cliquet du palier "\n'
    '        "élastique, jamais remontant)",\n'
    '    ],',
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
                 if "".join(nb["cells"][i]["source"]) == v11_sources[i])
touchees = [i for i in range(25)
            if "".join(nb["cells"][i]["source"]) != v11_sources[i]]
octets = open(DST, "rb").read()
print("[v12] la pièce ÉCRITE :", DST)
print(f"[v12] {len(octets):,} octets — sha256 {hashlib.sha256(octets).hexdigest()[:16]}…")
print(f"[v12] la diff v11 → v12 : {len(touchees)} cellules touchées "
      f"({', '.join(map(str, touchees))}), {identiques}/25 BYTE-IDENTIQUES")
print("[v12] la garde de syntaxe VERTE : 12 cellules de code, "
      "ast.parse + compile + le motif « chaîne appelée » — 0 problème")
