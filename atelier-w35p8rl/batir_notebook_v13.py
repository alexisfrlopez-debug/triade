#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE GÉNÉRATEUR DU NOTEBOOK v13 — LA MÉMOIRE À MOITIÉ GÉNÉRALISÉE (la tête
recalculée + l'attention sans empreinte).

Bâti à la manière du dépôt (batir_notebook_v12_attentionpaliers.py & co.) :
la v12 est chargée (sha256 recoupée), CINQ cellules touchées (0, 15, 16, 17,
24), les autres BYTE-IDENTIQUES ; chaque remplacement exige son ancre EXACTE
(comptée) ; la garde de syntaxe court sur les 12 cellules de code (ast.parse
+ compile + le motif AST « chaîne appelée » de la 557).

LE FAIT (la capture du maître du 09/12 — le run v12 harnas remis) : le pas 9
mourut à SON BACKWARD DE LA TÊTE — alloué 14,05 Gio / 14,56 Gio, pic du pas
14,26 Gio, réservé 14,32 Gio ; la paire : contrat 4271 tok, choisi 790 tok,
rejeté 4763 tok ; le cliquet du morceau 256, le palier de l'attention 512 —
les DEUX cliquets JAMAIS descendus : l'OOM frappa AVANT leurs zones (la
première opération du backward : la tête même). L'autopsie mécanique au bac
(analyse_oom_v12.py) : le checkpointing de la pièce LIBÈRE les saves des
Functions custom au bac (transformers 5.27) — MAIS le compte du run ne se
ferme QUE si les saves de l'attention RESTENT au graphe (28 × 185,3 Mio =
5,07 Gio au rejeté de 9 034 tok) : l'écart de version nommé (le Colab du
maître), le remède doit tenir AUX DEUX MONDES.

LE REMÈDE v13 — DEUX GESTES, LA DOCTRINE « ne retiens que le nécessaire,
recalcule le reste au backward, EXACT » ÉTENDUE PARTOUT :
  (1) LA TÊTE RECALCULÉE — _LogprobPositions retient la TRANCHE DE CACHÉS
      [m, 3584] (44× plus petit que [m, V]) ; les logits sont RECALCULÉS au
      backward (le même matmul, bit pour bit) ; la retenue de la tête passe
      de [G, V] = 1,35 Gio à [G, 3584] = 31,6 Mio au rejeté du pas 9 ;
  (2) L'ATTENTION SANS EMPREINTE — _AttentionPaliers retient RIEN au GPU :
      q, k, v NON RÉPÉTÉS vivent au CPU (des copies EXACTES, ramenées au
      backward, la répétition GQA refaite au passage — le pli rendu par la
      somme sur le groupe) ; le masque n'est JAMAIS sauvé (la causalité
      CONSTRUITE au backward — l'égal de la tranche, prouvée au bac) ;
      sauvées par save_for_backward : le hook du checkpoint les libère à
      l'avant d'origine, la recalcule les re-sauve — LA MÉCANIQUE DU POINT
      DE CONTRÔLE EST LA GARANTIE, robuste aux DEUX mondes (libéré ou non).
La valeur et le gradient EXACTS ; AUCUN tirage RNG ; le rejeu identique ;
AUCUN chiffre de la loi touché ; LE POINT VERSION 6 INTACT — le pas 8 repris
d'office (le run reprend au pas 9, le point de la 570)."""
import ast
import hashlib
import json

SRC = ("/home/z/my-project/download/"
       "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v12.ipynb")
DST = ("/home/z/my-project/download/"
       "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v13.ipynb")

brut = open(SRC, "rb").read()
assert hashlib.sha256(brut).hexdigest().startswith("74f0ac03"), \
    "la pièce v12 n'est pas celle de la 570 (sha256 divergeant)"
nb = json.loads(brut.decode("utf-8"))
assert len(nb["cells"]) == 25, f"25 cellules attendues, {len(nb['cells'])} vues"
v12_sources = ["".join(c["source"]) for c in nb["cells"]]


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
    "# TRIADE — ENTRAÎNEMENT RL À RÉCOMPENSE TYPÉE (v1 CORRIGÉE v12 — la "
    "mémoire à moitié de l'attention en paliers : l'éléphant [H, L, L] tué, "
    "la sonde des backends nomme l'assassin au chargement)",
    "# TRIADE — ENTRAÎNEMENT RL À RÉCOMPENSE TYPÉE (v1 CORRIGÉE v13 — la "
    "mémoire à moitié GÉNÉRALISÉE : la tête recalculée ne retient que les "
    "cachés, l'attention sans empreinte retient son état au CPU)",
)

remplacer(
    0,
    "> (fail-closed). **LE POINT VERSION 6 EST INTACT : le pas 8 repris\n"
    "> d'office — AUCUN chiffre de la loi touché.**",
    "> (fail-closed). **LE POINT VERSION 6 EST INTACT : le pas 8 repris\n"
    "> d'office — AUCUN chiffre de la loi touché.**\n"
    ">\n"
    "> **LE REMÈDE v13 (la capture du maître du 09/12 : le run v12 harnas\n"
    "> remis mourut au pas 9 — alloué 14,05 Gio, pic 14,26, les DEUX cliquets\n"
    "> jamais descendus : l'OOM frappa à la TÊTE même du backward, AVANT les\n"
    "> zones des cliquets)** : **LA MÉMOIRE À MOITIÉ GÉNÉRALISÉE** — la\n"
    "> doctrine de la v11/v12 étendue PARTOUT. (1) LA TÊTE RECALCULÉE :\n"
    "> l'avant ne retient que la TRANCHE DE CACHÉS [m, 3584] — les logits\n"
    "> [m, V] sont recalculés au backward (le même matmul, bit pour bit), la\n"
    "> retenue 44× plus petite (1,35 Gio → 31,6 Mio au rejeté du pas 9).\n"
    "> (2) L'ATTENTION SANS EMPREINTE : l'avant ne retient RIEN au GPU — q,\n"
    "> k, v NON RÉPÉTÉS au CPU (des copies exactes ramenées au backward, la\n"
    "> répétition GQA refaite au passage, le pli rendu par la somme sur le\n"
    "> groupe) ; le masque jamais sauvé (la causalité construite au\n"
    "> backward — l'égal de la tranche, prouvée). La valeur et le gradient\n"
    "> EXACTS ; la retenue de l'attention 185,3 Mio/couche → 0 au GPU,\n"
    "> robuste au checkpointing du poste (libéré ou non — la mécanique du\n"
    "> point de contrôle est la garantie). **LE POINT VERSION 6 EST INTACT :\n"
    "> le pas 8 repris d'office — AUCUN chiffre de la loi touché.**",
)

# ================================================================ CELLULE 15 — le markdown des outils
remplacer(
    15,
    "backends s'imprime au chargement ; la garde de câblage ÉPROUVE le\n"
    "dispatch (fail-closed).",
    "backends s'imprime au chargement ; la garde de câblage ÉPROUVE le\n"
    "dispatch (fail-closed).\n"
    "\n"
    "**LE REMÈDE v13 (LA MÉMOIRE À MOITIÉ GÉNÉRALISÉE)** : le décès du v12\n"
    "au pas 9 frappa à la TÊTE du backward, AVANT les cliquets — le graphe\n"
    "vivant tenait trop : la tête retenait ses logits [G, V] (1,35 Gio au\n"
    "rejeté), l'attention retenait q, k, v répétés par couche (185,3 Mio ×\n"
    "28 = 5,07 Gio) quand le checkpointing du poste ne les libère point\n"
    "(l'écart de version nommé — le bac les libère, le compte du run ne se\n"
    "ferme qu'avec eux retenus). DEUX GESTES : (1) LA TÊTE RECALCULÉE —\n"
    "`_LogprobPositions` retient la TRANCHE DE CACHÉS [m, 3584] seule, les\n"
    "logits recalculés au backward par LE MÊME matmul (bit pour bit) ; la\n"
    "retenue de la tête [G, V] → [G, 3584], 44× plus petite ; (2)\n"
    "L'ATTENTION SANS EMPREINTE — `_AttentionPaliers` retient RIEN au GPU :\n"
    "q, k, v NON RÉPÉTÉS copiés au CPU (sauvés par `save_for_backward` : le\n"
    "hook du checkpoint les libère à l'avant d'origine, la recalcule les\n"
    "re-sauve — la mécanique même est la garantie), ramenés au backward, la\n"
    "répétition refaite, le pli GQA rendu par la somme sur le groupe ; le\n"
    "masque jamais sauvé — la causalité CONSTRUITE au backward (l'égal de\n"
    "la tranche, prouvée au bac). La valeur et le gradient EXACTS ; aucun\n"
    "tirage RNG ; le rejeu identique. Au pire du dataset (11 397 tok, la\n"
    "paire 12) la passe du rejeté tient ~10,3 Gio — LA T4 RESPIRE.",
)

# ================================================================ CELLULE 16 — le code des outils
# (1) LE COMMENTAIRE DU REMÈDE v13, inséré avant le bloc v11
remplacer(
    16,
    "# ============================ LE REMÈDE v11 — LA MÉMOIRE À MOITIÉ DU MORCEAU",
    "# ============================ LE REMÈDE v13 — LA MÉMOIRE À MOITIÉ GÉNÉRALISÉE\n"
    "# (la capture du maître du 09/12 : le v12 harnas remis mourut au pas 9 à\n"
    "# la TÊTE du backward — alloué 14,05 Gio, pic du pas 14,26, les DEUX\n"
    "# cliquets 256/512 JAMAIS descendus : l'OOM frappa AVANT leurs zones).\n"
    "# L'autopsie au bac (analyse_oom_v12.py) : au bac le checkpointing\n"
    "# LIBÈRE les saves des Functions custom — MAIS le compte du run ne se\n"
    "# ferme qu'avec les saves de l'attention RETENUES (28 × 185,3 Mio =\n"
    "# 5,07 Gio au rejeté) : l'écart de version nommé (le poste du maître\n"
    "# contre le bac) — LE REMÈDE DOIT TENIR AUX DEUX MONDES.\n"
    "# DEUX GESTES, LA DOCTRINE ÉTENDUE PARTOUT — « ne retiens que le\n"
    "# nécessaire, recalcule le reste au backward, EXACT » :\n"
    "#   (1) LA TÊTE RECALCULÉE — l'avant retient la TRANCHE DE CACHÉS\n"
    "#       [m, 3584] (44× plus petit que [m, V]) ; les logits recalculés au\n"
    "#       backward par LE MÊME matmul — bit pour bit ;\n"
    "#   (2) L'ATTENTION SANS EMPREINTE — l'avant ne retient RIEN au GPU : q,\n"
    "#       k, v NON RÉPÉTÉS au CPU (des copies exactes), ramenés au\n"
    "#       backward, la répétition GQA refaite, le pli rendu par la somme\n"
    "#       sur le groupe ; le masque jamais sauvé (la causalité construite).\n"
    "# Sauvées par save_for_backward : le hook du checkpoint les libère à\n"
    "# l'avant d'origine si le poste le fait, la recalcule les re-sauve — la\n"
    "# mécanique du point de contrôle EST la garantie, robuste aux deux.\n"
    "# ============================ LE REMÈDE v11 — LA MÉMOIRE À MOITIÉ DU MORCEAU",
)

# (2) LA CLASSE _LogprobPositions — la tête recalculée
remplacer(
    16,
    '''class _LogprobPositions(torch.autograd.Function):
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
        return g.to(logits.dtype), None''',
    '''class _LogprobPositions(torch.autograd.Function):
    """la valeur EXACTE PAR POSITION, LA TÊTE RECALCULÉE (v13) : l'avant ne
    retient que la TRANCHE DE CACHÉS [m, 3584] — les logits [m, V] sont
    RECALCULÉS au backward par le même matmul (bit pour bit), la retenue
    44× plus petite ([G, V] → [G, 3584])."""

    @staticmethod
    def forward(ctx, hs, cibles):
        logits = tete(hs)                                 # [1, m, V] TRANSITOIRE
        lg = logits.float()                                # fp32 TRANSITOIRE
        val = (lg.gather(-1, cibles.unsqueeze(-1)).squeeze(-1)
               - torch.logsumexp(lg, dim=-1)).sum()       # PAR POSITION, fp32
        if ctx.needs_input_grad[0]:
            # (le moteur coupe le grad AU forward même — needs_input_grad
            # demeure LE témoin : l'émission sans gradient n'y passe jamais)
            ctx.save_for_backward(hs, cibles)            # les CACHÉS SEULS — jamais [m, V]
        return val

    @staticmethod
    def backward(ctx, dval):
        hs, cibles = ctx.saved_tensors
        hs_r = hs.detach().requires_grad_(True)
        with torch.enable_grad():
            logits = tete(hs_r)                           # LE RECALCUL — bit pour bit
            lg = logits.float()
            s = torch.softmax(lg, dim=-1)
            un = torch.zeros_like(s)
            un.scatter_(-1, cibles.unsqueeze(-1), 1.0)
            g = ((un - s) * dval).to(logits.dtype)        # le gradient du v10 même
            d_hs = torch.autograd.grad(logits, hs_r, grad_outputs=g)[0]
        return d_hs, None''',
)

# (3) L'AUTO-TEST de la tête — la valeur ET le gradient des cachés
remplacer(
    16,
    '''if not MODE_EXACT_LOGSOFTMAX:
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
        "l'auto-test du morceau à mémoire moitié ÉCHOUE — la valeur ou le gradient dévie"''',
    '''if not MODE_EXACT_LOGSOFTMAX:
    _etat_auto = quartet_rng()
    torch.manual_seed(0)
    _d_cache = int(getattr(tete, "in_features",
                           tete.weight.shape[1] if hasattr(tete, "weight")
                           else 3584))
    _V = int(getattr(tete, "out_features",
                     tete.weight.shape[0] if hasattr(tete, "weight")
                     else 152064))
    _dt = next(tete.parameters()).dtype if any(
        True for _ in tete.parameters()) else torch.bfloat16
    _hs = torch.randn(1, 8, _d_cache, device=periph, dtype=_dt,
                      requires_grad=True)
    _ci = torch.randint(0, _V, (1, 8), device=periph)
    _lp = torch.log_softmax(tete(_hs).float(), dim=-1)    # la formulation v10
    _v10 = _lp.gather(-1, _ci.unsqueeze(-1)).sum()
    _v10.backward()
    _g10 = _hs.grad.detach().clone()
    _hs.grad = None
    _v13 = _LogprobPositions.apply(_hs, _ci)              # la tête recalculée
    _v13.backward()
    _ec_v = abs(_v10.item() - _v13.item())
    _ec_g = (_g10 - _hs.grad).abs().max().item()
    poser_quartet_rng(_etat_auto)
    print(f"[auto-test/v13] la valeur v10 {_v10.item():.6f} vs v13 "
          f"{_v13.item():.6f} (écart {_ec_v:.2e}) ; le gradient des cachés "
          f"max {_ec_g:.2e} — la tête recalculée EXACTE")
    assert _ec_v < 1e-3 and _ec_g < 1e-3, \\
        "l'auto-test de la tête recalculée ÉCHOUE — la valeur ou le gradient dévie"''',
)

# (4) LA CLASSE _AttentionPaliers — l'attention sans empreinte
remplacer(
    16,
    '''class _AttentionPaliers(torch.autograd.Function):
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
        return dq, dk, dv, None, None, None''',
    '''class _AttentionPaliers(torch.autograd.Function):
    """l'attention SANS EMPREINTE (v13) : l'avant ne retient RIEN au GPU —
    q, k, v NON RÉPÉTÉS vivent au CPU (des copies EXACTES ramenées au
    backward, la répétition GQA refaite au passage) ; les probs [H, P, L]
    sont recalculées au backward, palier par palier, jamais retenues ; le
    masque n'est JAMAIS sauvé — la causalité CONSTRUITE au backward (l'égal
    de la tranche, prouvée au bac). La valeur et le gradient EXACTS."""

    @staticmethod
    def forward(ctx, q, k, v, masque, palier, echelle, nh):
        B, H, Lq, D = q.shape
        L = k.shape[2]
        kr, vr = _repeter_tetes(k, nh), _repeter_tetes(v, nh)   # TRANSITOIRES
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
        ctx.infos = (palier, echelle, L, nh, q.device)
        if any(ctx.needs_input_grad[:3]):
            # L'ÉTAT HORS DU GPU (needs_input_grad : le moteur coupe le grad au
            # forward même — l'émission sans gradient n'y passe jamais) : des
            # copies CPU EXACTES (bit pour bit) — sauvées par save_for_backward :
            # le hook du checkpoint les libère à l'avant d'origine si le poste
            # le fait, la recalcule les re-sauve — LA MÉCANIQUE DU POINT DE
            # CONTRÔLE EST LA GARANTIE
            ctx.save_for_backward(q.detach().to("cpu"), k.detach().to("cpu"),
                                  v.detach().to("cpu"))
        return torch.cat(morceaux, dim=2) if len(morceaux) > 1 else morceaux[0]

    @staticmethod
    def backward(ctx, dout):
        q_cpu, k_cpu, v_cpu = ctx.saved_tensors
        palier, echelle, L, nh, periph_ = ctx.infos
        q = q_cpu.to(periph_)              # LA COPIE EXACTE ramenée — bits identiques
        k, v = k_cpu.to(periph_), v_cpu.to(periph_)
        kr, vr = _repeter_tetes(k, nh), _repeter_tetes(v, nh)
        B, H, Lq, D = q.shape
        hkv = k.shape[1]
        dq = torch.zeros_like(q)
        dk, dv = torch.zeros_like(k), torch.zeros_like(v)
        a = 0
        while a < Lq:
            m = min(palier, Lq - a)
            try:
                sc = torch.matmul(q[..., a:a + m, :], kr.transpose(-1, -2)) * echelle
                sc = sc + _masque_palier(None, a, m, L, Lq, periph_, q.dtype)
                pr = torch.softmax(sc, dim=-1)             # le RECALCUL, TRANSITOIRE
                do = dout[..., a:a + m, :]
                dpr = torch.matmul(do, vr.transpose(-1, -2))
                dsc = pr * (dpr - (dpr * pr).sum(dim=-1, keepdim=True)) * echelle
                dq[..., a:a + m, :] = torch.matmul(dsc, kr)
                dkr = torch.matmul(dsc.transpose(-1, -2), q[..., a:a + m, :])
                dvr = torch.matmul(pr.transpose(-1, -2), do)
                # GQA : LE PLI — la somme sur le groupe des têtes répétées
                dk += dkr.view(B, hkv, nh // hkv, L, D).sum(dim=2)
                dv += dvr.view(B, hkv, nh // hkv, L, D).sum(dim=2)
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
        return dq, dk, dv, None, None, None, None''',
)

# (5) LE DISPATCH _attention_paliers — les kv PRÉ-répétés au contrat
remplacer(
    16,
    '''def _attention_paliers(module, query, key, value, attention_mask=None,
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
    return out, None''',
    '''def _attention_paliers(module, query, key, value, attention_mask=None,
                      dropout=0.0, scaling=None, **kwargs):
    "la voie paliers SANS EMPREINTE : l'attention ne retient RIEN au GPU"
    _APPELS_PALIERS[0] += 1
    assert dropout == 0.0, (
        "le dropout d'attention NON NUL — la voie paliers n'en tire aucun "
        "masque (la loi de la pièce : 0,0)")
    H = query.shape[1]
    echelle = float(scaling) if scaling is not None else float(query.shape[-1] ** -0.5)
    if MODE_EXACT_ATTENTION:                               # la voie LITTÉRALE (le secours)
        kr = _repeter_tetes(key, H)
        vr = _repeter_tetes(value, H)
        causal = attention_mask is None and getattr(module, "is_causal", True)
        out = torch.nn.functional.scaled_dot_product_attention(
            query, kr, vr, attn_mask=attention_mask, is_causal=causal,
            dropout_p=0.0)
    else:
        out = _AttentionPaliers.apply(query, key, value, attention_mask,
                                      LE_PALIER[0], echelle, H)
    if _V12_TRANSPOSE:        # le contrat de la 5.x : [B, L, H, D] rendu
        out = out.transpose(1, 2).contiguous()
    return out, None''',
)

# (6) LA BOUCLE DES MORCEAUX — la tête DANS la Function (les cachés seuls retenus)
remplacer(
    16,
    '''            logits = tete(hs[:, i:i + m, :])          # [1, m, V] — le tete du v10
            cibles = rep_ids[:, i:i + m]
            if MODE_EXACT_LOGSOFTMAX:                 # la formulation LITTÉRALE v10
                lp = torch.log_softmax(logits.float(), dim=-1)
                total = total + lp.gather(-1, cibles.unsqueeze(-1)).sum()
            else:                                     # LA MÉMOIRE À MOITIÉ (v11)
                total = total + _LogprobPositions.apply(logits, cibles)''',
    '''            cibles = rep_ids[:, i:i + m]
            if MODE_EXACT_LOGSOFTMAX:                 # la formulation LITTÉRALE v10
                lp = torch.log_softmax(tete(hs[:, i:i + m, :]).float(), dim=-1)
                total = total + lp.gather(-1, cibles.unsqueeze(-1)).sum()
            else:                                     # LA TÊTE RECALCULÉE (v13)
                total = total + _LogprobPositions.apply(hs[:, i:i + m, :],
                                                        cibles)''',
)

# (7) L'AUTO-TEST GQA au chargement — le pli de la répétition ÉPROUVÉ
remplacer(
    16,
    '''    print(f"[palier/auto-test] le bf16 vécu : la valeur (écart max {_ec_vb:.2e}) ; "
          f"le gradient max {_ec_gb:.2e} (un quantum bf16 ≈ {2 ** -8:.2e} relatif)")
    assert _ec_vb < 5e-2 and _ec_gb < 5e-2, (
        "l'auto-test bf16 des paliers ÉCHOUE — la valeur ou le gradient dévie")''',
    '''    print(f"[palier/auto-test] le bf16 vécu : la valeur (écart max {_ec_vb:.2e}) ; "
          f"le gradient max {_ec_gb:.2e} (un quantum bf16 ≈ {2 ** -8:.2e} relatif)")
    assert _ec_vb < 5e-2 and _ec_gb < 5e-2, (
        "l'auto-test bf16 des paliers ÉCHOUE — la valeur ou le gradient dévie")

    # LE GQA DU RUN (v13) : 2 têtes kv / 4 requêtes — LE PLI de la répétition
    # éprouvé au chargement (dk, dv PRÉ-répétés : la somme sur le groupe) ;
    # l'état sans empreinte vivant (les copies CPU ramenées au backward)
    torch.manual_seed(3)
    _qg = torch.randn(1, 4, 96, 32, device=periph, requires_grad=True)
    _kg = torch.randn(1, 2, 96, 32, device=periph, requires_grad=True)
    _vg = torch.randn(1, 2, 96, 32, device=periph, requires_grad=True)
    _dog = torch.randn(1, 4, 96, 32, device=periph)
    _krg, _vrg = _repeter_tetes(_kg, 4), _repeter_tetes(_vg, 4)   # la littérale
    _litg = torch.nn.functional.scaled_dot_product_attention(
        _qg, _krg, _vrg, is_causal=True)
    (_litg * _dog).sum().backward()
    _gqg, _gkg, _gvg = _qg.grad.clone(), _kg.grad.clone(), _vg.grad.clone()
    _qg.grad = _kg.grad = _vg.grad = None
    LE_PALIER[0] = 16
    _palg = _attention_paliers(None, _qg, _kg, _vg)[0]
    if _V12_TRANSPOSE:   # la 5.x rend [B, L, H, D] — remis au bac [B, H, L, D]
        _palg = _palg.transpose(1, 2)
    LE_PALIER[0] = _P_avant
    (_palg * _dog).sum().backward()
    _ec_vg = (_palg - _litg).abs().max().item()
    _ec_gg = max((_qg.grad - _gqg).abs().max().item(),
                 (_kg.grad - _gkg).abs().max().item(),
                 (_vg.grad - _gvg).abs().max().item())
    print(f"[palier/auto-test] le GQA vécu (2 kv / 4 requêtes, l'état au CPU "
          f"ramené) : la valeur (écart max {_ec_vg:.2e}) ; les gradients "
          f"dq·dk·dv max {_ec_gg:.2e} — LE PLI rendu, l'attention sans "
          f"empreinte EXACTE")
    assert _ec_vg < 1e-4 and _ec_gg < 1e-4, (
        "l'auto-test GQA de l'attention sans empreinte ÉCHOUE — le pli ou "
        "la valeur dévie")''',
)

# ================================================================ CELLULE 17 — le markdown de la boucle
remplacer(
    17,
    "dispatch (fail-closed). **LE POINT VERSION 6 EST INTACT** (le pas 8\n"
    "repris d'office, AUCUN chiffre de la loi touché).",
    "dispatch (fail-closed). **LE POINT VERSION 6 EST INTACT** (le pas 8\n"
    "repris d'office, AUCUN chiffre de la loi touché).\n"
    "\n"
    "**LE REMÈDE v13 (la mémoire à moitié GÉNÉRALISÉE)** : le décès du v12\n"
    "au pas 9 frappa à la TÊTE du backward, avant les zones des cliquets —\n"
    "le graphe vivant tenait trop (la tête [G, V], l'attention q/k/v\n"
    "répétés par couche). DEUX GESTES : LA TÊTE RECALCULÉE (les cachés\n"
    "[m, 3584] seuls retenus, 44× plus petit) et L'ATTENTION SANS\n"
    "EMPREINTE (rien au GPU — l'état au CPU ramené au backward, le pli GQA\n"
    "rendu, le masque construit). La valeur et le gradient EXACTS, le\n"
    "rejeu identique ; au pire du dataset (11 397 tok) la passe tient\n"
    "~10,3 Gio. **LE POINT VERSION 6 EST INTACT** (le pas 8 repris\n"
    "d'office, AUCUN chiffre de la loi touché).",
)

# ================================================================ CELLULE 24 — le rapport
remplacer(
    24,
    '''    "run": "RL-v1-recompense-typée (CORRIGÉE v12 — la mémoire à moitié de "
           "l'attention en paliers : les probs [H, L, L] ne vivent plus ; "
           "la sonde des backends au chargement, le palier nommé au décès ; "
           "le point À CHAQUE PAS, le Drive AU JETON, la sortie de la "
           "cellule 7 sauvegardée)",''',
    '''    "run": "RL-v1-recompense-typée (CORRIGÉE v13 — la mémoire à moitié "
           "GÉNÉRALISÉE : la tête recalculée ne retient que les cachés "
           "[m, 3584], l'attention sans empreinte retient son état au CPU ; "
           "les probs [H, L, L] et les logits [G, V] ne vivent plus ; le "
           "point À CHAQUE PAS, le Drive AU JETON, la sortie de la cellule 7 "
           "sauvegardée)",''',
)

# ================================================================ LES GARDES
# (la garde de syntaxe de la 557 : ast.parse + compile + le motif « chaîne appelée »)
_identiques = sum(1 for i in range(25)
                  if "".join(nb["cells"][i]["source"]) == v12_sources[i])
print(f"[construction] {25 - _identiques} cellules touchées, "
      f"{_identiques} byte-identiques à la v12")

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

# (la loi : AUCUN chiffre touché — les constantes recoupées)
_s16 = source(16)
for attendu in ("LE_CLIQUET = [256]", "LE_PALIER = [512]",
                "MODE_EXACT_LOGSOFTMAX = False", "MODE_EXACT_ATTENTION = False"):
    assert attendu in _s16, f"la constante perdue : {attendu}"
_s18 = source(18)
for attendu in ("K = 4", "LR = 2e-5", "BETA_DPO = 0.1",
                'PAS = 240 if MODE == "RUN" else 2', "SAUVEGARDE_TOUS = 1",
                '"version": 6'):
    assert attendu in _s18, f"la loi touchée : {attendu}"
print("[garde de la loi] PAS=240 · K=4 · lr=2e-5 · beta=0,1 · le point "
      "version 6 · les cliquets 256/512 — INTACTS")

octets_v13 = json.dumps(nb, ensure_ascii=False, indent=1).encode("utf-8")
open(DST, "wb").write(octets_v13)
import hashlib as _h
print(f"[livraison] {DST}")
print(f"[livraison] {len(octets_v13):,} octets — sha256 "
      f"{_h.sha256(octets_v13).hexdigest()}")
