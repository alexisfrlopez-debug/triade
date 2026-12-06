#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L'ÉPREUVE DU MÉCANISME v4 — le remède mémoire du notebook RL, au bac.

QUATRE ÉPREUVES (la loi du bac : un autotest n'éprouve que le mécanisme,
jamais la machine) :

  1. L'IDENTITÉ DES GRADIENTS (dropout ACTIF) : la voie v3 (les K=4
     log-probs aux graphes vivants, la perte sommée, UN backward) contre
     la voie v4 (le backward PAR ÉCHANTILLON + la DPO au coefficient des
     valeurs seules) — les MÊMES masques de dropout aux mêmes positions
     (le générateur snappé/reposé) : les gradients IDENTIQUES à l'ordre
     de sommation près ;
  2. LE REPLAY DES MASQUES (dropout ACTIF) : la valeur de la passe de
     gradient == la valeur de la passe de valeur, BIT POUR BIT — le
     coefficient correspond EXACTEMENT au graphe qui rend le gradient ;
  3. LE SAUT DE L'AVANTAGE NUL (dropout ÉTEINT — les réalisations ne
     s'y mêlent pas) : r_k == base rend une contribution NULLE au
     gradient comme à la valeur — la passe sautée est EXACTE ; le cas
     dégénéré (les K récompenses égales) rend la partie RL nulle ;
  4. LA MÉMOIRE (le même modèle, les mêmes séquences, deux processus
     séparés) : la voie v3 garde les QUATRE graphes vivants jusqu'à la
     perte, la voie v4 n'en garde QU'UN — le pic mémoire mesuré
     (ru_maxrss) fait foi.

Exécution : python3 epreuve_mecanique_v4.py           (épreuves 1-3)
            python3 epreuve_mecanique_v4.py memoire A   (épreuve 4, voie v3)
            python3 epreuve_mecanique_v4.py memoire B   (épreuve 4, voie v4)
"""
import sys

import torch
import torch.nn as nn
import torch.nn.functional as F

GRAINE = 20261206
V, D, LONG = 97, 64, 12          # le vocabulaire, la largeur, la longueur d'émission
BETA = 0.1                       # la recette v107


class MiniLM(nn.Module):
    """La miniature : un corps avec DROPOUT (les masques bien visibles) et
    une tête — logprob différentiable à la manière de la cellule 7."""
    def __init__(self, p_dropout=0.5):
        super().__init__()
        self.emb = nn.Embedding(V, D)
        self.drop = nn.Dropout(p_dropout)
        self.corps = nn.Linear(D, D)
        self.tete = nn.Linear(D, V)

    def forward(self, ids):
        h = self.drop(self.emb(ids))            # le dropout du corps
        return self.tete(torch.tanh(self.corps(h)))

    def logprob(self, prompt, rep):
        """la pleine séquence, la tête en log_softmax, la somme cueillie —
        différentiable (REINFORCE et DPO), jamais une [G, V] conservée."""
        seq = torch.cat([prompt, rep], dim=1)
        logits = self(seq)[:, prompt.shape[1] - 1:-1, :]
        return F.log_softmax(logits.float(), dim=-1).gather(
            -1, rep.unsqueeze(-1)).sum()


def etat_rng():
    e = {"cpu": torch.get_rng_state()}
    if torch.cuda.is_available():
        e["cuda"] = torch.cuda.get_rng_state_all()
    return e


def poser_rng(e):
    torch.set_rng_state(e["cpu"])
    if torch.cuda.is_available() and "cuda" in e:
        torch.cuda.set_rng_state_all(e["cuda"])


def preparer():
    """la graine, les K émissions FIXES (les mêmes réalisations aux deux
    voies), le prompt et la paire DPO — l'état du générateur au départ."""
    torch.manual_seed(GRAINE)
    prompt = torch.randint(1, V, (1, LONG))
    gens = [torch.randint(1, V, (1, LONG)) for _ in range(4)]
    ids_ch = torch.randint(1, V, (1, LONG))
    ids_rj = torch.randint(1, V, (1, LONG))
    return prompt, gens, ids_ch, ids_rj


def voie_v3(model, base, gens, recos, prompt, ids_ch, ids_rj):
    """LA VOIE v3 : les K graphes vivants jusqu'à la perte, UN backward."""
    model.zero_grad(set_to_none=True)
    K = len(gens)
    lps = [model.logprob(prompt, g) for g in gens]      # K graphes vivants
    b = sum(recos) / K
    perte_rl = -sum((r - b) * lp for r, lp in zip(recos, lps)) / K
    lp_ch = model.logprob(prompt, ids_ch)               # 2 graphes de plus
    lp_rj = model.logprob(prompt, ids_rj)
    with torch.no_grad():
        lp_ch_ref = base.logprob(prompt, ids_ch)
        lp_rj_ref = base.logprob(prompt, ids_rj)
    perte_dpo = -F.logsigmoid(BETA * ((lp_ch - lp_ch_ref) - (lp_rj - lp_rj_ref)))
    (perte_rl + perte_dpo).backward()
    return ({n: p.grad.clone() for n, p in model.named_parameters()},
            perte_rl.item(), perte_dpo.item())


def voie_v4(model, base, gens, recos, prompt, ids_ch, ids_rj, temoin_replay=None):
    """LA VOIE v4 : le backward PAR ÉCHANTILLON, la DPO au coefficient des
    valeurs seules — UN SEUL forward vivant à la fois."""
    model.zero_grad(set_to_none=True)
    K = len(gens)
    b = sum(recos) / K
    perte_rl_val = 0.0
    for k in range(K):
        avantage = (recos[k] - b) / K
        if avantage == 0.0:
            continue                                     # contribution NULLE
        lp = model.logprob(prompt, gens[k])             # LE forward vivant
        terme = -avantage * lp
        perte_rl_val += terme.item()
        terme.backward()                                 # accumule À L'IDENTIQUE
    _e = etat_rng()
    with torch.no_grad():
        lp_ch_v = model.logprob(prompt, ids_ch).item()
        lp_rj_v = model.logprob(prompt, ids_rj).item()
    with torch.no_grad():
        lp_ch_ref = base.logprob(prompt, ids_ch).item()
        lp_rj_ref = base.logprob(prompt, ids_rj).item()
    poser_rng(_e)             # les passes de gradient re-tirent LES MÊMES masques
    delta = (lp_ch_v - lp_ch_ref) - (lp_rj_v - lp_rj_ref)
    _arg = torch.tensor(BETA * delta)
    perte_dpo_val = float(-F.logsigmoid(_arg))
    coefficient = float(-BETA * torch.sigmoid(-_arg))
    lp = model.logprob(prompt, ids_ch)                   # LE forward vivant
    if temoin_replay is not None:
        temoin_replay.append(("ch", lp.item(), lp_ch_v))  # BIT POUR BIT attendu
    (coefficient * lp).backward()
    lp = model.logprob(prompt, ids_rj)                   # LE forward vivant
    if temoin_replay is not None:
        temoin_replay.append(("rj", lp.item(), lp_rj_v))
    (-coefficient * lp).backward()
    return ({n: p.grad.clone() for n, p in model.named_parameters()},
            perte_rl_val, perte_dpo_val)


def comparer(gA, gB, etiquette, tol_relatif=1e-5, tol_absolu=1e-6):
    """l'identité des gradients, maillon par maillon, l'écart maximal nommé"""
    ecart_max = 0.0
    for n in gA:
        d = (gA[n] - gB[n]).abs().max().item()
        ecart_max = max(ecart_max, d)
        assert torch.allclose(gA[n], gB[n], rtol=tol_relatif, atol=tol_absolu), \
            f"{etiquette} : le maillon {n} dévie (écart max {d:.3e})"
    print(f"  [{etiquette}] IDENTIQUES — écart max {ecart_max:.3e} "
          f"(tolérance {tol_absolu:g})")
    return ecart_max


def epreuve_identite_et_replay():
    print("ÉPREUVE 1+2 — L'IDENTITÉ DES GRADIENTS + LE REPLAY DES MASQUES "
          "(dropout 0,5 ACTIF, K=4, beta=0,1)")
    resultats = []
    for recos in ([1.0, 3.0, 5.0, 2.0],               # le cas générique
                  [5.0, 0.0, 4.0, 1.0]):              # un autre tirage de récompenses
        model, base = MiniLM(0.5), None
        base = MiniLM(0.5).eval()                     # la référence : sans adapter,
        for p in base.parameters():                   # sans dropout — figée
            p.requires_grad_(False)
        prompt, gens, ids_ch, ids_rj = preparer()
        etat_depart = etat_rng()          # les DEUX voies partent du MÊME état
        gA, rl_A, dpo_A = voie_v3(model, base, gens, recos, prompt, ids_ch, ids_rj)
        poser_rng(etat_depart)             # la voie v4 re-tire LES MÊMES masques
        model.zero_grad(set_to_none=True)
        temoin = []
        gB, rl_B, dpo_B = voie_v4(model, base, gens, recos, prompt, ids_ch, ids_rj,
                                  temoin_replay=temoin)
        print(f"  [récompenses {recos}] base = {sum(recos)/4:.2f}")
        comparer(gA, gB, "gradients")
        for qui, lp_grad, lp_val in temoin:           # LE REPLAY, bit pour bit
            assert lp_grad == lp_val, \
                f"le replay de {qui} A ÉCHOUÉ : {lp_grad!r} != {lp_val!r}"
            print(f"  [replay {qui}] la passe de gradient == la passe de valeur, "
                  f"BIT POUR BIT ({lp_grad:.6f})")
        assert abs(rl_A - rl_B) < 1e-5, f"la valeur RL dévie : {rl_A} vs {rl_B}"
        assert abs(dpo_A - dpo_B) < 1e-5, f"la valeur DPO dévie : {dpo_A} vs {dpo_B}"
        print(f"  [valeurs] RL {rl_A:.6f} == {rl_B:.6f} · DPO {dpo_A:.6f} == "
              f"{dpo_B:.6f} (au 1e-5)")
        resultats.append(True)
    print("  => L'ÉPREUVE 1+2 VERTE : les gradients s'accumulent À L'IDENTIQUE, "
          "le coefficient correspond exactement au graphe\n")
    return all(resultats)


def epreuve_saut_et_degenere():
    print("ÉPREUVE 3 — LE SAUT DE L'AVANTAGE NUL + LE CAS DÉGÉNÉRÉ "
          "(dropout ÉTEINT : les réalisations ne s'y mêlent pas)")
    # 3a : un avantage nul au milieu (r_k == base) — la passe sautée EXACTE
    recos = [3.0, 5.0, 3.0, 1.0]                      # base = 3,0 : k=0 et k=2 nuls
    model, base = MiniLM(0.0), MiniLM(0.0).eval()
    for p in base.parameters():
        p.requires_grad_(False)
    prompt, gens, ids_ch, ids_rj = preparer()
    gA, rl_A, dpo_A = voie_v3(model, base, gens, recos, prompt, ids_ch, ids_rj)
    model.zero_grad(set_to_none=True)
    gB, rl_B, dpo_B = voie_v4(model, base, gens, recos, prompt, ids_ch, ids_rj)
    print(f"  [avantage nul ×2, base = 3,0] deux passes sautées sur quatre")
    comparer(gA, gB, "gradients (saut)")
    assert abs(rl_A - rl_B) < 1e-6 and abs(dpo_A - dpo_B) < 1e-6
    print(f"  [valeurs] RL {rl_A:.6f} == {rl_B:.6f} · DPO {dpo_A:.6f} == {dpo_B:.6f}")
    # 3b : le cas dégénéré — les K récompenses ÉGALES, la partie RL NULLE
    recos = [2.0, 2.0, 2.0, 2.0]
    model.zero_grad(set_to_none=True)
    gA, rl_A, dpo_A = voie_v3(model, base, gens, recos, prompt, ids_ch, ids_rj)
    model.zero_grad(set_to_none=True)
    gB, rl_B, dpo_B = voie_v4(model, base, gens, recos, prompt, ids_ch, ids_rj)
    print(f"  [dégénéré : 4×2,0] les quatre passes sautées, RL nul")
    comparer(gA, gB, "gradients (dégénéré)")
    assert rl_B == 0.0, "la partie RL du cas dégénéré doit être NULLE"
    print(f"  [valeurs] RL {rl_A:.6f} == {rl_B:.6f} (nul) · DPO {dpo_A:.6f} == {dpo_B:.6f}")
    print("  => L'ÉPREUVE 3 VERTE : le saut est EXACT, jamais une approximation\n")
    return True


def epreuve_memoire(voie):
    """LA MÉMOIRE : le même modèle GRAS aux séquences longues, les QUATRE
    graphes vivants (v3) contre UN SEUL (v4) — ru_maxrss fait foi, chaque
    voie en son PROPRE processus (l'épreuve ne compare que le mécanisme)."""
    import resource
    torch.manual_seed(GRAINE)
    Dg, Lg = 4096, 4096              # la largeur 4 096, l'émission 4 096 tokens
    model = MiniLM(0.0)              # dropout ÉTEINT : la mémoire seule à l'œuvre
    model.emb = nn.Embedding(V, Dg)
    model.corps = nn.Linear(Dg, Dg)
    model.tete = nn.Linear(Dg, V)
    prompt = torch.randint(1, V, (1, 64))
    gens = [torch.randint(1, V, (1, Lg)) for _ in range(4)]
    recos = [1.0, 3.0, 5.0, 2.0]
    if voie == "A":                   # les QUATRE graphes vivants jusqu'à la perte
        _voie_v3_memoire(model, gens, recos, prompt)
    else:                             # UN SEUL forward vivant à la fois
        b = sum(recos) / 4
        model.zero_grad(set_to_none=True)
        for k in range(4):
            avantage = (recos[k] - b) / 4
            if avantage == 0.0:
                continue
            lp = model.logprob(prompt, gens[k])
            terme = -avantage * lp
            terme.backward()
    pic = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    # ru_maxrss est en KIB sous Linux — l'écart B contre A fait foi
    print(f"[memoire/{voie}] pic RSS {pic / 2**10:.0f} Mio — "
          f"{'QUATRE graphes vivants jusqu\u2019à la perte' if voie == 'A' else 'UN SEUL forward vivant à la fois'}")
    return pic


def _voie_v3_memoire(model, gens, recos, prompt):
    """la voie v3 à la mémoire seule : les quatre log-probs bâtis, la perte
    sommée, LE backward (la DPO n'y change rien — c'est le mur RL qui tua)"""
    lps = [model.logprob(prompt, g) for g in gens]
    b = sum(recos) / 4
    perte = -sum((r - b) * lp for r, lp in zip(recos, lps)) / 4
    perte.backward()
    return None, None, None


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "memoire":
        epreuve_memoire(sys.argv[2])
        sys.exit(0)
    ok = epreuve_identite_et_replay() and epreuve_saut_et_degenere()
    print("LES ÉPREUVES 1-3 :", "VERTES" if ok else "ROUGES")
    sys.exit(0 if ok else 1)
