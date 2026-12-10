#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L'ÉPREUVE DU MÉCANISME DE REPRISE v6 — au bac (le 07/12/2026, au soir).

LA LOI DU BAC : un autotest n'éprouve que le MÉCANISME, JAMAIS la
machine (torch CPU au bac ; l'arithmétique du T4 est l'affaire du
rerun du maître). Le remède v6 prescrit au message du maître du 07/12
au soir : « je viens de lancer le nouveau notebook RL et je me rends
compte qu'on aurait dû implémenter une sauvegarde drive automatique à
chaque pas car si l'environnement se déconnecte le bac est recyclé. et
vu que chaque pas dépasse les 300 secondes… ». LA FAUTE DE LA v5 : le
point TOUS LES 8 PAS (jusqu'à 7 pas jetés au recyclage) ET le Drive
jamais monté par le notebook même. LE REMÈDE v6 : le point À CHAQUE
PAS (SAUVEGARDE_TOUS=1), le Drive monté d'office (la cellule 4 — hors
Colab le repli), journal-rl.json À CHAQUE PAS, et les points v5 RELUS
(« version » in (5, 6)) : le run v5 EN COURS reprend à la v6.

LA PIÈCE JOUÉE : un Qwen2 miniature (2 couches, largeur 64,
vocabulaire 256 — construit au bac, JAMAIS téléchargé) + LoRA r16 α32
dropout 0,5 sur q,k,v,o (le dropout FORT éprouve le replay des
masques), un juge joué (la récompense = une fonction déterministe des
ids émis — VARIÉE pour que les avantages ne dorment pas tous), K=2,
PAS=6, la CADENCE v6 (1 : le point à CHAQUE pas ; la voie « cadence 3 »
porte la cadence v5 d'antan), 3 paires jouées (chaque paire visitée
DEUX fois — le cache de référence s'éprouve au second passage). La
boucle est la transposition EXACTE de la cellule 8 v6 (les mêmes noms,
les mêmes lignes : etat_rng/poser_rng aux QUATRE états, sauver_point
atomique version 6, la recharge aux versions 5 ET 6, journal-rl.json à
chaque pas, rng_debut/essai/le try, le cache ref, t_cumule, le lavage)
+ LES TÉMOINS (SAUVES : le pas de chaque point écrit ; DUMPS : le pas
de chaque écriture du journal ; VERSION_LUE : la version du point
rechargé).

LES ÉPREUVES :
  1. LE TÉMOIN DE REPRODUCTIBILITÉ — le run d'un seul tenant (6 pas)
     couru DEUX fois : IDENTIQUES (sans ce témoin, rien ne prouve rien) ;
  2. LE POINT À CHAQUE PAS (LE REMÈDE v6) — les témoins SAUVES ==
     [1, 2, 3, 4, 5, 6] : le point est écrit AU DÈS chaque pas fini —
     un recyclage du bac ne coûte PLUS JAMAIS qu'UN SEUL pas ; le point
     final porte pas_fait == 6 et version 6 ;
  3. LA REPRISE EXACTE — le run d'un seul tenant contre le run coupé
     (session 1 : 3 pas ; session 2 : NOUVEAU processus qui recharge
     le point et court 4-6) : journaux et poids finaux IDENTIQUES BIT
     POUR BIT ;
  4. LA COMPATIBILITÉ v5 → v6 (le run v5 en cours reprend à la v6) —
     la session 1 écrit ses points À LA v5 (version 5, cadence 3), la
     session 2 LES RELIT (VERSION_LUE == [5]) et court à la v6 : le
     journal == celui du run d'un seul tenant, BIT POUR BIT ;
  5. LA CADENCE SANS EFFET — la voie cadence 3 (la cadence v5 d'antan)
     contre la voie cadence 1 : journaux IDENTIQUES BIT POUR BIT (la
     cadence ne touche JAMAIS l'arithmétique — AUCUN chiffre de la loi
     touché par le remède) ;
  6. LE PAS REJOUÉ — un OOM SIMULÉ (« CUDA out of memory. Tried to
     allocate 654.00 MiB… », la lettre même du maître) injecté au pas 5
     essai 1 APRÈS les générations : le pas se rejoue, le journal ==
     le journal du run propre, BIT POUR BIT ;
  7. LE JOURNAL À CHAQUE PAS + LE FORMAT — les témoins DUMPS ==
     [1..6], journal-rl.json == le journal final ; tous les champs
     v3/v4 (pas, bloc, r-moy, r-max, niveaux, RL, DPO, t) + t_cumule ;
     t_cumule monotone et la session 2 démarre au cumul sauvé.

Usage (le juge orchestre les sous-processus) :
    python3 epreuve_reprise_v6.py juge
Modes unitaires (les mêmes que le juge lance) :
    python3 epreuve_reprise_v6.py <mode> <dossier>
    modes : continu | continu2 | session1 | session2 | v5session1 |
            session2v5 | injection | cadence3
"""
import hashlib
import json
import pathlib
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
GRAINE = 20261206
K = 2
PAS = 6
LR = 2e-5
BETA_DPO = 0.1
SAUVEGARDE_TOUS = 1          # LE REMÈDE v6 : le point À CHAQUE PAS
MAX_NOUVEAUX = 16

# les modes et leurs leviers (version_point : la version ÉCRITE aux
# points ; cadence : 1 = la loi v6, 3 = la cadence v5 d'antan)
MODES = {
    "continu":     dict(max_pas=PAS, injection=None, cache=True,  lavage=True,
                        version_point=6, cadence=1),
    "continu2":    dict(max_pas=PAS, injection=None, cache=True,  lavage=True,
                        version_point=6, cadence=1),
    "session1":    dict(max_pas=3,   injection=None, cache=True,  lavage=True,
                        version_point=6, cadence=1),
    "session2":    dict(max_pas=PAS, injection=None, cache=True,  lavage=True,
                        version_point=6, cadence=1),
    "v5session1":  dict(max_pas=3,   injection=None, cache=True,  lavage=True,
                        version_point=5, cadence=3),
    "session2v5":  dict(max_pas=PAS, injection=None, cache=True,  lavage=True,
                        version_point=6, cadence=1),
    "injection":   dict(max_pas=PAS, injection=5,   cache=True,  lavage=True,
                        version_point=6, cadence=1),
    "cadence3":    dict(max_pas=PAS, injection=None, cache=True,  lavage=True,
                        version_point=6, cadence=3),
}


def courir(mode, dossier):
    """Lance UN MODE dans SON PROPRE PROCESSUS (la reprise vit à un
    processus neuf, comme une session Colab neuve) et rend le dossier."""
    d = ICI / "epreuve-runs-v6" / dossier
    r = subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve()),
                        mode, str(d)], capture_output=True, text=True, timeout=1800)
    if r.returncode != 0:
        print(r.stdout[-3000:])
        print(r.stderr[-3000:])
        raise SystemExit(f"[épreuve] le mode {mode} MOURUT — voir ci-dessus")
    for ligne in r.stdout.strip().splitlines():
        print(f"    {ligne}")
    return d


def lire(dossier):
    j = json.loads((dossier / "journal.json").read_text(encoding="utf-8"))
    p = json.loads((dossier / "poids.json").read_text(encoding="utf-8"))
    return j, p


def temoins(dossier):
    s = json.loads((dossier / "sauvegardes.json").read_text(encoding="utf-8"))
    return s["sauves"], s["version_lue"], s["dumps"], s["version_ecrite"]


def champs_stables(entree):
    "les champs qui ne doivent JAMAIS bouger (ni t ni t_cumule ni pic)"
    return {c: entree[c] for c in ("pas", "bloc", "r_moy", "r_max",
                                   "niveaux_verts_max", "perte_rl", "perte_dpo")}


def main(mode, dossier=None):
    import gc
    import random

    import numpy as np
    import torch
    import torch.nn.functional as F
    from peft import (LoraConfig, get_peft_model, get_peft_model_state_dict,
                      set_peft_model_state_dict)
    from transformers import Qwen2Config, Qwen2ForCausalLM

    leviers = MODES[mode]
    dossier = pathlib.Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    REPRISE = dossier / "reprise-rl"
    cadence = leviers["cadence"]              # 1 = la loi v6 ; 3 = la v5 d'antan

    # LA GRAINE (comme la cellule 2 : posée AVANT la construction)
    random.seed(GRAINE)
    np.random.seed(GRAINE)
    torch.manual_seed(GRAINE)

    # LA PIÈCE JOUÉE : les contrats et les paires à un générateur DÉDIÉ
    # (figés entre toutes les voies, indépendants du RNG du run)
    g_fixe = torch.Generator().manual_seed(4242)
    BLOCS = ["joue-a", "joue-b"]
    PAIRES = []
    for i in range(3):
        PAIRES.append({
            "tache": f"tache-{i}",
            "contrat": torch.randint(5, 200, (1, 24), generator=g_fixe),
            "choisie": torch.randint(5, 200, (1, 12), generator=g_fixe),
            "rejetee": torch.randint(5, 200, (1, 12), generator=g_fixe)})

    def juge(bloc, gen):
        "LE JUGE JOUÉ : la récompense = f déterministe et VARIÉE des ids émis"
        h = int(hashlib.sha256(gen.cpu().numpy().tobytes()).hexdigest(), 16)
        return ((h + len(bloc)) % 9) / 2      # 0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4

    # LE MODÈLE JOUÉ : Qwen2 miniature + LoRA (dropout 0,5 — le replay
    # des masques s'éprouve FORT)
    cfg = Qwen2Config(vocab_size=256, hidden_size=64, intermediate_size=128,
                      num_hidden_layers=2, num_attention_heads=4,
                      num_key_value_heads=2)
    model = get_peft_model(
        Qwen2ForCausalLM(cfg),
        LoraConfig(r=16, lora_alpha=32, lora_dropout=0.5, bias="none",
                   task_type="CAUSAL_LM",
                   target_modules=["q_proj", "k_proj", "v_proj", "o_proj"]))
    corps = model.base_model.model.model
    tete = model.get_output_embeddings()
    periph = next(model.parameters()).device

    def generer(ids):
        "les émissions — échantillonnées (le multinomial TIRE du RNG)"
        model.eval()
        with torch.no_grad():
            out = model.generate(ids, do_sample=True, temperature=0.9,
                                 top_p=0.95, max_new_tokens=MAX_NOUVEAUX,
                                 pad_token_id=255)
        model.train()
        return out[:, ids.shape[1]:]

    def logprob_sequence(prompt_ids, rep_ids, morceau=8):
        "LA MÊME FONCTION que le notebook (le corps, puis la tête par morceaux)"
        prompt_ids = prompt_ids.to(periph)
        rep_ids = rep_ids.to(periph)
        P, G = prompt_ids.shape[1], rep_ids.shape[1]
        seq = torch.cat([prompt_ids, rep_ids], dim=1)
        out = corps(input_ids=seq, attention_mask=torch.ones_like(seq),
                    cache_position=torch.arange(seq.shape[1], device=periph),
                    use_cache=False)
        hs = out.last_hidden_state[:, P - 1:P + G - 1, :]
        total = torch.zeros((), dtype=torch.float32)
        for i in range(0, G, morceau):
            lp = torch.log_softmax(tete(hs[:, i:i + morceau, :]).float(), dim=-1)
            total = total + lp.gather(-1, rep_ids[:, i:i + morceau].unsqueeze(-1)).sum()
        return total

    # LE JUGE JOUÉ (les niveaux, pour le format du journal)
    def niveaux_de(gen):
        h = int(hashlib.sha256(gen.cpu().numpy().tobytes()).hexdigest(), 16)
        return h % 6

    # ==== la transposition de la cellule 8 v6 (les mêmes noms) ====
    def etat_rng():
        e = {"cpu": torch.get_rng_state(),
             "python": random.getstate(), "numpy": np.random.get_state()}
        if torch.cuda.is_available():
            e["cuda"] = torch.cuda.get_rng_state_all()
        return e

    def poser_rng(e):
        torch.set_rng_state(e["cpu"])
        random.setstate(e["python"])
        np.random.set_state(e["numpy"])
        if torch.cuda.is_available() and "cuda" in e:
            torch.cuda.set_rng_state_all(e["cuda"])

    INJECTEES = [0]      # le compteur des OOM simulés (l'épreuve 6)
    SAUVES = []          # LE TÉMOIN du point : le pas de CHAQUE écriture
    DUMPS = []           # LE TÉMOIN du journal : le pas de CHAQUE écriture
    VERSION_LUE = []     # LE TÉMOIN de la compatibilité : la version relue

    def sauver_point(pas_fait, t_cumule):
        etat = {"version": leviers["version_point"],
                "pas_fait": pas_fait, "t_cumule": t_cumule,
                "lora": get_peft_model_state_dict(model),
                "opt": opt.state_dict(), "journal": journal,
                "rng": etat_rng()}
        REPRISE.mkdir(parents=True, exist_ok=True)
        tmp = REPRISE / "etat.pt.tmp"
        torch.save(etat, tmp)
        import os
        os.replace(tmp, REPRISE / "etat.pt")
        SAUVES.append(pas_fait)

    _REF_CACHE = {}

    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=LR)
    journal = []
    depart, T_CUMULE = 0, 0.0
    if (REPRISE / "etat.pt").exists():
        ch = torch.load(REPRISE / "etat.pt", map_location="cpu",
                        weights_only=False)
        # LE REMÈDE v6 : les points v5 RELUS TELS QUELS — le run v5 en
        # cours reprend à la v6 au pas exact où il s'arrêta
        assert ch.get("version") in (5, 6), \
            "le point de reprise n'est ni de la v5 ni de la v6"
        VERSION_LUE.append(ch.get("version"))
        set_peft_model_state_dict(model, ch["lora"])
        opt.load_state_dict(ch["opt"])
        journal = ch["journal"]
        depart, T_CUMULE = ch["pas_fait"], ch["t_cumule"]
        poser_rng(ch["rng"])
        print(f"[reprise] le point du pas {depart}/{PAS} RECHARGÉ (version "
              f"{ch.get('version')}) — l'horloge cumulée {T_CUMULE:.1f} s")

    import time
    model.train()
    t0 = time.time()
    for pas_i in range(depart, leviers["max_pas"]):
        bloc = BLOCS[pas_i % len(BLOCS)]
        ids = PAIRES[pas_i % len(PAIRES)]["contrat"]

        rng_debut = etat_rng()
        for essai in (1, 2):
            try:
                # 1) l'épisode : K émissions échantillonnées + les récompenses
                gens, recos, niveaux = [], [], []
                for k in range(K):
                    gen = generer(ids)
                    recos.append(juge(bloc, gen))
                    niveaux.append(niveaux_de(gen))
                    gens.append(gen)
                base = sum(recos) / len(recos)

                # le backward par échantillon (v4)
                opt.zero_grad(set_to_none=True)
                perte_rl_val = 0.0
                for k in range(K):
                    avantage = (recos[k] - base) / K
                    if avantage == 0.0:
                        continue
                    lp = logprob_sequence(ids, gens[k])
                    terme = -avantage * lp
                    perte_rl_val += terme.item()
                    terme.backward()

                # 2) la DPO au coefficient des valeurs seules (+ le cache v5)
                paire_idx = pas_i % len(PAIRES)
                paire = PAIRES[paire_idx]
                ids_p, ids_ch, ids_rj = paire["contrat"], paire["choisie"], paire["rejetee"]
                _e = etat_rng()
                with torch.no_grad():
                    lp_ch_v = logprob_sequence(ids_p, ids_ch).item()
                    lp_rj_v = logprob_sequence(ids_p, ids_rj).item()
                if paire_idx in _REF_CACHE and leviers["cache"]:
                    lp_ch_ref, lp_rj_ref = _REF_CACHE[paire_idx]
                else:
                    with model.disable_adapter(), torch.no_grad():
                        lp_ch_ref = logprob_sequence(ids_p, ids_ch).item()
                        lp_rj_ref = logprob_sequence(ids_p, ids_rj).item()
                    _REF_CACHE[paire_idx] = (lp_ch_ref, lp_rj_ref)
                poser_rng(_e)
                delta = (lp_ch_v - lp_ch_ref) - (lp_rj_v - lp_rj_ref)
                _arg = torch.tensor(BETA_DPO * delta)
                perte_dpo_val = float(-F.logsigmoid(_arg))
                coefficient = float(-BETA_DPO * torch.sigmoid(-_arg))
                # L'INJECTION (l'épreuve 6) : la lettre même du maître, APRÈS
                # les générations — le rejeu doit re-tirer LES MÊMES tirages
                if (leviers["injection"] == pas_i + 1 and essai == 1
                        and INJECTEES[0] == 0):
                    INJECTEES[0] += 1
                    raise RuntimeError(
                        "CUDA out of memory. Tried to allocate 654.00 MiB. "
                        "GPU 0 has a total capacity of 14.56 GiB of which "
                        "135.81 MiB is free.")
                lp = logprob_sequence(ids_p, ids_ch)
                (coefficient * lp).backward()
                lp = logprob_sequence(ids_p, ids_rj)
                (-coefficient * lp).backward()
                break
            except RuntimeError as e:
                if "out of memory" not in str(e).lower() or essai == 2:
                    raise
                opt.zero_grad(set_to_none=True)
                poser_rng(rng_debut)
                gc.collect()
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
                print(f"[rejeu] OOM au pas {pas_i + 1} (essai {essai}/2) — "
                      f"le RNG REPOSÉ, le pas REJOUÉ À L'IDENTIQUE")

        # 3) le pas + l'horloge (la session + le cumul)
        torch.nn.utils.clip_grad_norm_(
            [p for p in model.parameters() if p.requires_grad], 1.0)
        opt.step()
        _t = time.time() - t0
        entree = {"pas": pas_i + 1, "bloc": bloc, "r_moy": round(base, 2),
                  "r_max": max(recos), "niveaux_verts_max": max(niveaux),
                  "perte_rl": round(perte_rl_val, 4),
                  "perte_dpo": round(perte_dpo_val, 4),
                  "t": round(_t, 1), "t_cumule": round(T_CUMULE + _t, 1)}
        journal.append(entree)
        # LE JOURNAL À CHAQUE PAS (le remède v6) : journal-rl.json suit
        # chaque pas — lisible sans ouvrir etat.pt
        json.dump(journal, open(dossier / "journal-rl.json", "w"),
                  ensure_ascii=False, indent=1)
        DUMPS.append(pas_i + 1)

        if leviers["lavage"]:
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()

        # LE POINT DE REPRISE : À CHAQUE PAS à la v6 (cadence 1), à la
        # cadence v5 d'antan (3) pour la voie du témoin de compatibilité
        if (pas_i + 1) % cadence == 0 or pas_i + 1 == leviers["max_pas"]:
            sauver_point(pas_i + 1, T_CUMULE + (time.time() - t0))

    # LES TÉMOINS ÉCRITS : le journal + l'empreinte des poids finaux
    (dossier / "journal.json").write_text(
        json.dumps(journal, ensure_ascii=False, indent=1), encoding="utf-8")
    empreintes = {}
    for cle in sorted(get_peft_model_state_dict(model)):
        t = get_peft_model_state_dict(model)[cle]
        empreintes[cle] = hashlib.sha256(t.detach().cpu().numpy().tobytes()).hexdigest()
    (dossier / "poids.json").write_text(
        json.dumps(empreintes, indent=1), encoding="utf-8")
    (dossier / "injections.json").write_text(
        json.dumps({"oom_simules": INJECTEES[0]}), encoding="utf-8")
    (dossier / "sauvegardes.json").write_text(
        json.dumps({"sauves": SAUVES, "version_lue": VERSION_LUE,
                    "dumps": DUMPS,
                    "version_ecrite": leviers["version_point"]}),
        encoding="utf-8")


def juge():
    print("[épreuve v6] LE MÉCANISME DE LA REPRISE À CHAQUE PAS — la loi du "
          "bac : le mécanisme seul, jamais la machine (torch CPU)")
    print()
    print("== la voie A : le run d'un seul tenant (6 pas, cadence 1) ==")
    A = courir("continu", "runA")
    print("== le témoin A2 : le MÊME run couru encore une fois ==")
    A2 = courir("continu2", "runA2")
    print("== la voie B : le run COUPÉ (session 1 : 3 pas, puis session 2 : "
          "un NOUVEAU processus) ==")
    B = courir("session1", "runB")
    B = courir("session2", "runB")
    print("== la voie C : le run v5 EN COURS (session 1 À LA v5 : version 5, "
          "cadence 3), repris à la v6 ==")
    C = courir("v5session1", "runC")
    C = courir("session2v5", "runC")
    print("== la voie D : l'OOM SIMULÉ au pas 5 (la lettre même du maître) ==")
    D = courir("injection", "runD")
    print("== la voie F : la cadence v5 d'antan (le point aux pas 3 et 6) ==")
    F = courir("cadence3", "runF")
    print()

    jA, pA = lire(A)
    jA2, pA2 = lire(A2)
    jB, pB = lire(B)
    jC, pC = lire(C)
    jD, pD = lire(D)
    jF, pF = lire(F)
    sA, vA, dA, veA = temoins(A)
    sA2, _, _, _ = temoins(A2)
    sB, vB, dB, _ = temoins(B)
    sC, vC, dC, _ = temoins(C)
    sD, vD, dD, _ = temoins(D)
    sF, vF, dF, _ = temoins(F)
    oom_vus = json.loads((D / "injections.json").read_text())["oom_simules"]
    pt_final = A / "reprise-rl" / "etat.pt"
    import torch as _t
    chF = _t.load(pt_final, map_location="cpu", weights_only=False)
    jrA = json.loads((A / "journal-rl.json").read_text(encoding="utf-8"))

    def ecart(a, b):
        return [(x["pas"], k, x[k], y[k]) for x, y in zip(a, b)
                for k in champs_stables(x) if x[k] != y[k]]

    def verdict(nom, ok, detail):
        print(f"  {'VERT' if ok else 'ROUGE'} — {nom} : {detail}")
        return ok

    def detail_ecart(a, b):
        e = ecart(a, b) or "NUL — les journaux IDENTIQUES bit pour bit"
        return f"écart {e}"

    tous = []
    print("ÉPREUVE 1 — LE TÉMOIN DE REPRODUCTIBILITÉ (le run d'un seul "
          "tenant, deux fois) :")
    tous.append(verdict("le témoin", len(jA) == PAS and not ecart(jA, jA2)
                        and pA == pA2,
                        f"{len(jA)} pas, {detail_ecart(jA, jA2)}, poids "
                        f"{'IDENTIQUES' if pA == pA2 else 'DIFFÉRENTS'}"))

    print("ÉPREUVE 2 — LE POINT À CHAQUE PAS (le remède v6 : un recyclage "
          "du bac ne coûte plus qu'UN pas) :")
    ok_s = (sA == list(range(1, PAS + 1)) and sA2 == sA
            and chF.get("pas_fait") == PAS and chF.get("version") == 6
            and veA == 6)
    tous.append(verdict("le point", ok_s,
                        f"les témoins SAUVES == {sA} (CHACUN des {PAS} pas) ; "
                        f"le point final : pas_fait {chF.get('pas_fait')}, "
                        f"version {chF.get('version')}"))

    print("ÉPREUVE 3 — LA REPRISE EXACTE (6 pas d'un tenant contre 3 + 3 "
          "aux DEUX sessions) :")
    ok_b = (len(jB) == PAS and not ecart(jA, jB) and pA == pB
            and sB == [4, 5, 6]
            and all(jB[i]["t_cumule"] >= jB[3]["t_cumule"] for i in range(4, 6)))
    tous.append(verdict("la reprise", ok_b,
                        f"les pas 4-6 repris — {detail_ecart(jA, jB)}, "
                        f"les poids finaux {'IDENTIQUES' if pA == pB else 'DIFFÉRENTS'} "
                        f"({len(pA)} tenseurs LoRA), le point du pas 3 RECHARGÉ puis "
                        f"les points de la session 2 : {sB}"))

    print("ÉPREUVE 4 — LA COMPATIBILITÉ v5 → v6 (le run v5 en cours repris "
          "à la v6) :")
    ok_c = (vC == [5] and len(jC) == PAS and not ecart(jA, jC) and pA == pC
            and sC == [4, 5, 6])
    tous.append(verdict("la compatibilité", ok_c,
                        f"le point version {vC[0] if vC else '?'} RELU par la "
                        f"v6 — {detail_ecart(jA, jC)}, poids "
                        f"{'IDENTIQUES' if pA == pC else 'DIFFÉRENTS'} — le "
                        f"run v5 en cours reprend AU PAS EXACT où il s'arrêta"))

    print("ÉPREUVE 5 — LA CADENCE SANS EFFET (cadence 1 contre cadence 3) :")
    ok_f = (not ecart(jA, jF) and pA == pF and sF == [3, 6])
    tous.append(verdict("la cadence", ok_f,
                        f"{detail_ecart(jA, jF)}, poids "
                        f"{'IDENTIQUES' if pA == pF else 'DIFFÉRENTS'} — la "
                        f"cadence ne touche JAMAIS l'arithmétique ; les "
                        f"points de la voie cadence 3 : {sF}"))

    print("ÉPREUVE 6 — LE PAS REJOUÉ (l'OOM simulé au pas 5, après les "
          "générations) :")
    tous.append(verdict("le rejeu", oom_vus == 1 and not ecart(jA, jD) and pA == pD,
                        f"{oom_vus} OOM simulé vu, le pas 5 rejoué — "
                        f"{detail_ecart(jA, jD)}, les générations ont "
                        f"re-tiré LES MÊMES tirages"))

    print("ÉPREUVE 7 — LE JOURNAL À CHAQUE PAS + LE FORMAT :")
    champs = ("pas", "bloc", "r_moy", "r_max", "niveaux_verts_max",
              "perte_rl", "perte_dpo", "t", "t_cumule")
    ok_f7 = all(all(c in e for c in champs) for e in jA + jB)
    mono = all(jA[i]["t_cumule"] <= jA[i + 1]["t_cumule"] for i in range(PAS - 1))
    reprise_ok = jB[3]["t_cumule"] > jB[2]["t_cumule"] and jB[3]["t_cumule"] > jB[2]["t"]
    ok_j = (dA == list(range(1, PAS + 1)) and dB == [4, 5, 6]
            and jrA == jA and ok_f7 and mono and reprise_ok)
    tous.append(verdict("le journal", ok_j,
                        f"les témoins DUMPS == {dA} (CHACQUE pas) ; "
                        f"journal-rl.json == le journal final ; les {len(champs)} "
                        f"champs v3/v4 + t_cumule présents aux {len(jA) + len(jB)} "
                        f"entrées ; t_cumule monotone {'OUI' if mono else 'NON'} ; "
                        f"la session 2 démarre au cumul sauvé "
                        f"({jB[3]['t_cumule']} s > {jB[2]['t']} s du pas 3 de "
                        f"la session 1)"))

    print()
    print(f"[épreuve v6] {'LES SEPT ÉPREUVES VERTES' if all(tous) else 'AU MOINS UNE ROUGE'} "
          f"— {sum(tous)}/{len(tous)}")
    return 0 if all(tous) else 1


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in list(MODES) + ["juge"]:
        print(__doc__)
        raise SystemExit(2)
    if sys.argv[1] == "juge":
        raise SystemExit(juge())
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else sys.argv[1])
