#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L'ÉPREUVE DU NOTEBOOK v14 (au bac) — LE SEUIL D'ADMISSION + LA
QUARANTAINE AU DÉCÈS, éprouvés DEPUIS la cellule 18 même de la pièce (le
bloc du seuil extrait VERBATIM, jamais une copie ; la boucle : la
transposition EXACTE des mêmes noms et des mêmes lignes — la manière de
l'épreuve reprise v6) :

  [S] LE SEUIL SUR LA MATIÈRE VRAIE : le bloc du seuil extrait VERBATIM
      de la cellule 18, couru sur les 44 paires RÉELLES du dataset v2.3
      (dpo-paires.jsonl) avec les mesures RÉELLES du tokenizer (les
      comptes de tokens-paires-v23.json — la paire du pas 9 y vaut
      4 271 + 4 763 = 9 034, l'égal de la capture du maître) : 31
      admises, 13 exclues — LES MONSTRES NOMMÉS ;
  [Q] LA QUARANTAINE AU DÉCÈS : la paire l2 meurt DEUX FOIS (la lettre
      même du maître, « CUDA out of memory… ») — l'état NOMMÉ au journal,
      la paire EXCLUE, le pas REPREND à la suivante : le run ACHÈVE ses
      6 pas ET est BIT POUR BIT l'égal du run où la paire était
      pré-exclue au seuil (journal + poids) — LE PAS SUBSTITUÉ EST LE
      MÊME PAS ;
  [R] LE POINT VERSION 7 : le point porte la quarantaine ; la session
      coupée la RELIT (version 7) et ne re-meut JAMAIS la paire exclue ;
      un point version 6 reste LU tel quel (la compatibilité) ;
  [M] LA MORT VRAIE DEMEURE : l'OOM AVANT la paire (le socle même, paire
      jamais mesurée) tue TOUJOURS le run — la quarantaine ne masque
      JAMAIS un décès du socle ;
  [G] le câblage : 21 cellules byte-identiques à la v13, la loi INTACTE
      (PAS=240, K=4, lr=2e-5, beta=0,1, la graine, le budget, les
      cliquets 256/512), LE SEUIL 6 000, le point version 7, la greffe
      du while de la quarantaine."""
import hashlib
import json
import pathlib
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
V14 = ("/home/z/my-project/download/"
       "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v14.ipynb")
V13 = ("/home/z/my-project/download/"
       "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v13.ipynb")
V23 = ("/home/z/my-project/depot/atelier-reparer-v61-q7f3mz8wk/"
       "dataset-v2.3")
MESURES = ("/home/z/my-project/depot/atelier-w35p8rl/"
           "tokens-paires-v23.json")
RAPPORT = "/home/z/my-project/download/rapport-epreuve-v14.txt"

GRAINE = 20261206
K = 2
PAS = 6
LR = 2e-5
BETA_DPO = 0.1
SAUVEGARDE_TOUS = 1
MAX_NOUVEAUX = 16
SEUIL_BAS = 40          # la voie pré-exclue : l2 (seq 44) seule exclue
SEUIL_HAUT = 100        # la voie quarantaine : les 5 admises

MODES = {
    "continu":     dict(max_pas=PAS, injection=None, seuil=SEUIL_HAUT,
                        version_point=7, max_pas_session=None),
    "continu2":    dict(max_pas=PAS, injection=None, seuil=SEUIL_HAUT,
                        version_point=7, max_pas_session=None),
    "quarantaine": dict(max_pas=PAS, injection=2, seuil=SEUIL_HAUT,
                        version_point=7, max_pas_session=None),
    "preexclue":   dict(max_pas=PAS, injection=None, seuil=SEUIL_BAS,
                        version_point=7, max_pas_session=None),
    "session1":    dict(max_pas=3, injection=2, seuil=SEUIL_HAUT,
                        version_point=7, max_pas_session=None),
    "session2":    dict(max_pas=PAS, injection=None, seuil=SEUIL_HAUT,
                        version_point=7, max_pas_session=None),
    "mortvraie":   dict(max_pas=PAS, injection="socle", seuil=SEUIL_HAUT,
                        version_point=7, max_pas_session=5),
}

RAP = []
def ligne(s=""):
    RAP.append(s)
    print(s, flush=True)


def courir(mode, dossier):
    d = ICI / "epreuve-runs-v14" / dossier
    r = subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve()),
                        mode, str(d)], capture_output=True, text=True, timeout=1800)
    if mode == "mortvraie":
        return d, r
    if r.returncode != 0:
        print(r.stdout[-3000:])
        print(r.stderr[-3000:])
        raise SystemExit(f"[épreuve] le mode {mode} MOURUT — voir ci-dessus")
    for l in r.stdout.strip().splitlines():
        print(f"    {l}")
    return d, r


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
                                   "niveaux_verts_max", "perte_rl",
                                   "perte_dpo", "paire_lign")}


def main(mode, dossier=None):
    import gc
    import random
    import time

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

    random.seed(GRAINE)
    np.random.seed(GRAINE)
    torch.manual_seed(GRAINE)

    # LA PIÈCE JOUÉE : les contrats et les paires à un générateur DÉDIÉ —
    # CINQ paires dont l2 LA PLUS LONGUE (rejetée de 20 tok : seq 44 —
    # exclue au seuil bas 40, admise au seuil haut 100) ; l'identité
    # stable : LA LIGNE (le champ tache n'est pas unique au run même)
    g_fixe = torch.Generator().manual_seed(4242)
    BLOCS = ["joue-a", "joue-b"]
    _LONGUEURS_REJET = [12, 12, 20, 12, 12]     # l2 : la longue
    PAIRES = []
    for i in range(5):
        PAIRES.append({
            "tache": f"tache-{i}", "_lign": i,
            "contrat": torch.randint(5, 200, (1, 24), generator=g_fixe),
            "choisie": torch.randint(5, 200, (1, 12), generator=g_fixe),
            "rejetee": torch.randint(5, 200, (1, _LONGUEURS_REJET[i]),
                                     generator=g_fixe)})

    def juge(bloc, gen):
        h = int(hashlib.sha256(gen.cpu().numpy().tobytes()).hexdigest(), 16)
        return ((h + len(bloc)) % 9) / 2

    def niveaux_de(gen):
        h = int(hashlib.sha256(gen.cpu().numpy().tobytes()).hexdigest(), 16)
        return h % 6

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
        model.eval()
        with torch.no_grad():
            out = model.generate(ids, do_sample=True, temperature=0.9,
                                 top_p=0.95, max_new_tokens=MAX_NOUVEAUX,
                                 pad_token_id=255)
        model.train()
        return out[:, ids.shape[1]:]

    def logprob_sequence(prompt_ids, rep_ids, morceau=8):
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

    # ==== la transposition de la cellule 8 v14 (les mêmes noms) ====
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

    # LE SEUIL D'ADMISSION (v14) : la transposition même — la mesure EST
    # la longueur des tenseurs joués, le seuil un levier du mode
    SEUIL_TOKS = leviers["seuil"]
    QUARANTAINE = set()
    ADMISSIBLES, _exclues = [], []
    for _p in PAIRES:
        _np = _p["contrat"]
        _nch = int(_np.shape[1]) + int(_p["choisie"].shape[1])
        _nrj = int(_np.shape[1]) + int(_p["rejetee"].shape[1])
        _p["seq_ch"], _p["seq_rj"] = _nch, _nrj
        if max(_nch, _nrj) <= SEUIL_TOKS:
            ADMISSIBLES.append(_p)
        else:
            QUARANTAINE.add(_p["_lign"])
            _exclues.append((_p["_lign"], max(_nch, _nrj)))
    assert ADMISSIBLES, "LE SEUIL ROUGE : aucune paire admissible"
    print(f"[seuil] {len(ADMISSIBLES)} paire(s) ADMISSIBLE(S) (séquence ≤ "
          f"{SEUIL_TOKS} tok) ; {len(_exclues)} EN QUARANTAINE NOMMÉE : "
          + ", ".join(f"l{_l} ({_n} tok)" for _l, _n in _exclues))

    INJECTEES = [0]
    SAUVES, DUMPS, VERSION_LUE = [], [], []

    def sauver_point(pas_fait, t_cumule):
        etat = {"version": leviers["version_point"],
                "pas_fait": pas_fait, "t_cumule": t_cumule,
                "lora": get_peft_model_state_dict(model),
                "opt": opt.state_dict(), "journal": journal,
                "quarantaine": sorted(QUARANTAINE),   # (v14) les exclues vécues
                "rng": etat_rng()}
        REPRISE.mkdir(parents=True, exist_ok=True)
        tmp = REPRISE / "etat.pt.tmp"
        torch.save(etat, tmp)
        import os
        os.replace(tmp, REPRISE / "etat.pt")
        SAUVES.append(pas_fait)

    _REF_CACHE = {}

    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad],
                            lr=LR)
    journal = []
    depart, T_CUMULE = 0, 0.0
    if (REPRISE / "etat.pt").exists():
        ch = torch.load(REPRISE / "etat.pt", map_location="cpu",
                        weights_only=False)
        assert ch.get("version") in (5, 6, 7), \
            "le point de reprise n'est d'aucune version lue (5, 6, 7)"
        VERSION_LUE.append(ch.get("version"))
        set_peft_model_state_dict(model, ch["lora"])
        opt.load_state_dict(ch["opt"])
        journal = ch["journal"]
        depart, T_CUMULE = ch["pas_fait"], ch["t_cumule"]
        poser_rng(ch["rng"])
        if ch.get("version", 0) >= 7 and ch.get("quarantaine"):
            QUARANTAINE.update(ch["quarantaine"])     # (v14) les exclues vécues
            ADMISSIBLES = [p for p in PAIRES if p["_lign"] not in QUARANTAINE]
            print(f"[reprise] la quarantaine du point RELUE : "
                  f"{len(ch['quarantaine'])} paire(s) exclue(s) — "
                  f"{len(ADMISSIBLES)} admissibles")
        print(f"[reprise] le point du pas {depart}/{PAS} RECHARGÉ (version "
              f"{ch.get('version')}) — l'horloge cumulée {T_CUMULE:.1f} s")

    model.train()
    t0 = time.time()
    for pas_i in range(depart, leviers["max_pas"]):
        bloc = BLOCS[pas_i % len(BLOCS)]
        ids = PAIRES[pas_i % len(PAIRES)]["contrat"]
        ids_p = ids_ch = ids_rj = None
        p_toks = g_ch_toks = g_rj_toks = None
        paire = None                              # (v14) la quarantaine la nomme

        rng_debut = etat_rng()
        # (v14) LA QUARANTAINE AU DÉCÈS : le RNG DU DÉBUT DU PAS, pris UNE
        # FOIS — le pas substitué est LE MÊME pas
        while True:
            quarantaine_pas = False
            for essai in (1, 2):
                try:
                    gens, recos, niveaux = [], [], []
                    for k in range(K):
                        gen = generer(ids)
                        recos.append(juge(bloc, gen))
                        niveaux.append(niveaux_de(gen))
                        gens.append(gen)
                    base = sum(recos) / len(recos)

                    # L'INJECTION AU SOCLE (l'épreuve M) : AVANT la paire —
                    # la mort vraie doit demeurer
                    if (leviers["injection"] == "socle"
                            and pas_i + 1 == leviers["max_pas_session"]
                            and INJECTEES[0] < 2):
                        INJECTEES[0] += 1
                        raise RuntimeError(
                            "CUDA out of memory. Tried to allocate 96.00 MiB. "
                            "GPU 0 has a total capacity of 14.56 GiB.")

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

                    paire_idx = pas_i % len(ADMISSIBLES)   # (v14) les admises seules
                    paire = ADMISSIBLES[paire_idx]
                    ids_p, ids_ch, ids_rj = (paire["contrat"], paire["choisie"],
                                             paire["rejetee"])
                    p_toks = int(ids_p.shape[1])
                    g_ch_toks, g_rj_toks = int(ids_ch.shape[1]), int(ids_rj.shape[1])
                    _e = etat_rng()
                    with torch.no_grad():
                        lp_ch_v = logprob_sequence(ids_p, ids_ch).item()
                        lp_rj_v = logprob_sequence(ids_p, ids_rj).item()
                    if paire["_lign"] in _REF_CACHE:
                        lp_ch_ref, lp_rj_ref = _REF_CACHE[paire["_lign"]]
                    else:
                        with model.disable_adapter(), torch.no_grad():
                            lp_ch_ref = logprob_sequence(ids_p, ids_ch).item()
                            lp_rj_ref = logprob_sequence(ids_p, ids_rj).item()
                        _REF_CACHE[paire["_lign"]] = (lp_ch_ref, lp_rj_ref)
                    poser_rng(_e)
                    delta = (lp_ch_v - lp_ch_ref) - (lp_rj_v - lp_rj_ref)
                    _arg = torch.tensor(BETA_DPO * delta)
                    perte_dpo_val = float(-F.logsigmoid(_arg))
                    coefficient = float(-BETA_DPO * torch.sigmoid(-_arg))
                    # L'INJECTION (l'épreuve Q) : la lettre même du maître,
                    # DEUX FOIS — la paire l2 meurt au pas 3
                    if (leviers["injection"] is not None
                            and leviers["injection"] == paire["_lign"]
                            and INJECTEES[0] < 2):
                        INJECTEES[0] += 1
                        raise RuntimeError(
                            "CUDA out of memory. Tried to allocate 328.00 MiB. "
                            "GPU 0 has a total capacity of 14.56 GiB of which "
                            "41.81 MiB is free.")
                    lp = logprob_sequence(ids_p, ids_ch)
                    (coefficient * lp).backward()
                    lp = logprob_sequence(ids_p, ids_rj)
                    (-coefficient * lp).backward()
                    break
                except RuntimeError as e:
                    _oom_vu = "out of memory" in str(e).lower()
                    if _oom_vu and essai == 2 and paire is not None and p_toks is not None:
                        # LE DÉCÈS NOMMÉ + LA QUARANTAINE (v14) — la
                        # transposition même du handler greffé
                        QUARANTAINE.add(paire["_lign"])
                        journal.append(
                            {"pas": pas_i + 1, "quarantaine": paire["_lign"],
                             "tache": paire["tache"],
                             "seq_rj": p_toks + g_rj_toks,
                             "seq_ch": p_toks + g_ch_toks, "essais": 2})
                        print(f"[quarantaine] la paire _lign {paire['_lign']} "
                              f"({paire['tache']}, séquence rejetée "
                              f"{p_toks + g_rj_toks} tok) EXCLUE NOMMÉE — le "
                              f"pas {pas_i + 1} REPREND à la paire admissible "
                              f"suivante")
                        opt.zero_grad(set_to_none=True)
                        lp, terme = None, None
                        gc.collect()
                        if torch.cuda.is_available():
                            torch.cuda.empty_cache()
                        poser_rng(rng_debut)   # re-tirent À L'IDENTIQUE
                        assert len(ADMISSIBLES) > 1, "LA QUARANTAINE ROUGE"
                        ADMISSIBLES = [p for p in PAIRES
                                       if p["_lign"] not in QUARANTAINE]
                        quarantaine_pas = True
                        break
                    if not _oom_vu or essai == 2:
                        raise
                    opt.zero_grad(set_to_none=True)
                    poser_rng(rng_debut)
                    lp, terme = None, None
                    gc.collect()
                    if torch.cuda.is_available():
                        torch.cuda.empty_cache()
                    print(f"[rejeu] OOM au pas {pas_i + 1} (essai {essai}/2) — "
                          f"le RNG REPOSÉ, le pas REJOUÉ À L'IDENTIQUE")
            if not quarantaine_pas:
                break        # (v14) le pas achevé — ou la mort vraie a propagé

        torch.nn.utils.clip_grad_norm_(
            [p for p in model.parameters() if p.requires_grad], 1.0)
        opt.step()
        _t = time.time() - t0
        entree = {"pas": pas_i + 1, "bloc": bloc, "r_moy": round(base, 2),
                  "r_max": max(recos), "niveaux_verts_max": max(niveaux),
                  "perte_rl": round(perte_rl_val, 4),
                  "perte_dpo": round(perte_dpo_val, 4),
                  "t": round(_t, 1), "t_cumule": round(T_CUMULE + _t, 1)}
        entree["paire_lign"] = paire["_lign"]     # (v14) la paire du pas, nommée
        journal.append(entree)
        json.dump(journal, open(dossier / "journal-rl.json", "w"),
                  ensure_ascii=False, indent=1)
        DUMPS.append(pas_i + 1)

        if (pas_i + 1) % SAUVEGARDE_TOUS == 0 or pas_i + 1 == leviers["max_pas"]:
            sauver_point(pas_i + 1, T_CUMULE + (time.time() - t0))

    _pas_seuls = [e for e in journal if "quarantaine" not in e]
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
                    "version_ecrite": leviers["version_point"],
                    "pas_seuls": len(_pas_seuls)}), encoding="utf-8")


def bloc_seuil_v14(chemin):
    "LE BLOC DU SEUIL extrait VERBATIM de la cellule 18 de la pièce"
    nb = json.loads(open(chemin, "rb").read().decode("utf-8"))
    c = "".join(nb["cells"][18]["source"])
    a = c.find("# LE SEUIL D'ADMISSION (v14")
    b = c.find("# L'ÉTAT DU GÉNÉRATEUR (le remède v4")
    assert 0 <= a < b, "les bornes du bloc du seuil divergent"
    return c[a:b], nb


def juge():
    import torch

    h14 = hashlib.sha256(open(V14, "rb").read()).hexdigest()
    h13 = hashlib.sha256(open(V13, "rb").read()).hexdigest()
    ligne("L'ÉPREUVE DU NOTEBOOK v14 — LE SEUIL D'ADMISSION + LA QUARANTAINE")
    ligne(f"la pièce : {h14[:16]}… ({len(open(V14,'rb').read()):,} octets) — "
          f"torch {torch.__version__} — transformers "
          f"{__import__('transformers').__version__}")
    ligne(f"la référence : la v13 {h13[:16]}… de la 571")
    ligne()

    # ================================================== [S] le seuil sur la matière vraie
    bloc, nb14 = bloc_seuil_v14(V14)
    mesures = json.loads(pathlib.Path(MESURES).read_text(encoding="utf-8"))
    lignes23 = [json.loads(l) for l in
                (pathlib.Path(V23) / "dpo-paires.jsonl")
                .read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(mesures) == len(lignes23) == 44, "la matière v2.3 diverge"

    class _Sortie:
        def __init__(self, n):
            self.input_ids = torch.zeros((1, n), dtype=torch.long)

    _TOK = {}
    for m, p in zip(mesures, lignes23):
        _TOK[p["prompt"]] = m["contrat"]
        _TOK[p["chosen"]] = m["choisi"]
        _TOK[p["rejected"]] = m["rejete"]

    def tok_joue(text, add_special_tokens=False, return_tensors="pt"):
        return _Sortie(_TOK[text])

    def ids_du_prompt_joue(contrat):
        return _Sortie(_TOK[contrat]).input_ids

    PAIRES = [{"tache": p["triple_vert"].rsplit("-t", 1)[0],
               "bloc": "", "contrat": p["prompt"],
               "choisie": p["chosen"], "rejetee": p["rejected"], "_lign": i}
              for i, p in enumerate(lignes23)]
    ns = {"PAIRES": PAIRES, "tok": tok_joue,
          "ids_du_prompt": ids_du_prompt_joue}
    exec(compile(bloc, "<seuil-v14>", "exec"), ns)
    admis, exclus = ns["ADMISSIBLES"], sorted(ns["QUARANTAINE"])
    attendus = [8] + list(range(12, 24))
    ligne(f"[S] LE SEUIL SUR LA MATIÈRE VRAIE (le bloc VERBATIM de la "
          f"cellule 18, les comptes réels du tokenizer) : "
          f"{len(admis)} admises / {len(exclus)} exclues")
    ligne(f"[S] les exclues NOMMÉES : {exclus}")
    ligne(f"[S] la tueuse du pas 9 (l8, 4 271 + 4 763 = 9 034 tok) "
          f"{'EXCLUE' if 8 in exclus else 'ADMISE'} ; la pire du dataset "
          f"(l12, 11 397 tok) {'EXCLUE' if 12 in exclus else 'ADMISE'}")
    _max_rj = max(p["seq_rj"] for p in admis)
    _max_ch = max(p["seq_ch"] for p in admis)
    ligne(f"[S] la pire admise : séquence rejetée {_max_rj} tok, choisie "
          f"{_max_ch} tok — la droite du pic y lit ~12,7-13,2 Gio (LA "
          f"MARGE ≥ 1,3 Gio sous 14,56)")
    ok_s = (len(admis) == 31 and exclus == attendus and 8 in exclus
            and 12 in exclus and _max_rj == 5346 and _max_ch == 5061)
    assert ok_s, "LE SEUIL ROUGE : la matière vraie diverge de la capture"
    ligne("[S] VERT — 31/13, l'égal des mesures vécues au run")

    # ================================================== [Q] la quarantaine au décès
    ligne()
    print("== la voie A : le run d'un seul tenant (6 pas, seuil haut) ==")
    A, _ = courir("continu", "runA")
    print("== le témoin A2 : le MÊME run couru encore une fois ==")
    A2, _ = courir("continu2", "runA2")
    print("== la voie D : la paire l2 meurt DEUX FOIS au pas 3 (la lettre "
          "même du maître) ==")
    D, _ = courir("quarantaine", "runD")
    print("== la voie E : la MÊME paire PRÉ-EXCLUE au seuil (le témoin du "
          "pas substitué) ==")
    E, _ = courir("preexclue", "runE")
    print("== la voie B : le run COUPÉ (session 1 : 3 pas dont la "
          "quarantaine, session 2 : un NOUVEAU processus) ==")
    B, _ = courir("session1", "runB")
    B, _ = courir("session2", "runB")
    print("== la voie M : la mort vraie au socle (AVANT la paire) ==")
    M, rM = courir("mortvraie", "runM")

    jA, pA = lire(A)
    jA2, pA2 = lire(A2)
    jD, pD = lire(D)
    jE, pE = lire(E)
    jB, pB = lire(B)
    sA, vA, dA, veA = temoins(A)
    sB, vB, dB, _ = temoins(B)
    oom_vus = json.loads((D / "injections.json").read_text())["oom_simules"]
    import torch as _t
    chD = _t.load(D / "reprise-rl" / "etat.pt", map_location="cpu",
                  weights_only=False)

    def ecart(a, b):
        return [(x["pas"], k, x[k], y[k]) for x, y in zip(a, b)
                for k in champs_stables(x) if x[k] != y[k]]

    def detail_ecart(a, b):
        e = ecart(a, b)
        return f"écart {e}" if e else "écart NUL — IDENTIQUES bit pour bit"

    def verdict(nom, ok, detail):
        print(f"  {'VERT' if ok else 'ROUGE'} — {nom} : {detail}")
        RAP.append(f"  {'VERT' if ok else 'ROUGE'} — {nom} : {detail}")
        return ok

    tous = [ok_s]
    quarantaines_D = [e for e in jD if "quarantaine" in e]
    pas_D = [e for e in jD if "quarantaine" not in e]

    print("ÉPREUVE Q.1 — LE TÉMOIN DE REPRODUCTIBILITÉ (le run d'un seul "
          "tenant, deux fois) :")
    tous.append(verdict("le témoin", len(jA) == PAS and not ecart(jA, jA2)
                        and pA == pA2,
                        f"{len(jA)} pas, {detail_ecart(jA, jA2)}, poids "
                        f"{'IDENTIQUES' if pA == pA2 else 'DIFFÉRENTS'}"))

    print("ÉPREUVE Q.2 — LA QUARANTAINE AU DÉCÈS (la paire l2 meurt deux "
          "fois au pas 3) :")
    ok_q = (oom_vus == 2 and len(quarantaines_D) == 1
            and quarantaines_D[0]["quarantaine"] == 2
            and quarantaines_D[0]["pas"] == 3
            and len(pas_D) == PAS
            and all(e["paire_lign"] != 2 for e in pas_D))
    tous.append(verdict("la quarantaine", ok_q,
                        f"{oom_vus} OOM simulés vus ; l'entrée de quarantaine "
                        f"au pas {quarantaines_D[0]['pas'] if quarantaines_D else '?'} "
                        f"(paire l{quarantaines_D[0]['quarantaine'] if quarantaines_D else '?'}) ; "
                        f"{len(pas_D)} pas achevés, la paire l2 JAMAIS "
                        f"entraînée après sa mort"))

    print("ÉPREUVE Q.3 — LE PAS SUBSTITUÉ EST LE MÊME PAS (le run "
          "quarantaine contre le run pré-exclu, BIT POUR BIT) :")
    ok_meme = (not ecart(pas_D, jE) and pD == pE)
    tous.append(verdict("le même pas", ok_meme,
                        f"les {len(pas_D)} pas : {detail_ecart(pas_D, jE)} ; "
                        f"les poids finaux "
                        f"{'IDENTIQUES' if pD == pE else 'DIFFÉRENTS'} "
                        f"({len(pD)} tenseurs LoRA) — le décès n'a dévié "
                        f"AUCUN chiffre de la loi"))

    print("ÉPREUVE R — LE POINT VERSION 7 PORTE LA QUARANTAINE (la "
          "reprise la relit) :")
    _pasB = [e for e in jB if "quarantaine" not in e]
    ok_r = (chD.get("version") == 7 and chD.get("quarantaine") == [2]
            and veA == 7 and vB == [7]
            and not ecart(_pasB, jE)
            and pB == pE and sB == [4, 5, 6])
    tous.append(verdict("le point v7", ok_r,
                        f"le point final : version {chD.get('version')}, "
                        f"quarantaine {chD.get('quarantaine')} ; la session 2 "
                        f"a relu la version {vB} et la quarantaine — les pas "
                        f"4-6 : {detail_ecart(_pasB, jE)}, "
                        f"poids {'IDENTIQUES' if pB == pE else 'DIFFÉRENTS'} "
                        f"au run pré-exclu — la paire morte JAMAIS re-meut"))

    print("ÉPREUVE M — LA MORT VRAIE DEMEURE (l'OOM au socle, AVANT la "
          "paire, tue le run) :")
    ok_m = (rM.returncode != 0 and "RuntimeError" in rM.stderr
            and "out of memory" in rM.stderr.lower())
    _oom_M = json.loads((M / "injections.json").read_text())["oom_simules"] \
        if (M / "injections.json").exists() else "?"
    tous.append(verdict("la mort vraie", ok_m,
                        f"le mode socle MOURUT (code {rM.returncode}) — la "
                        f"quarantaine ne masque JAMAIS un décès du socle "
                        f"(OOM vus : {_oom_M})"))

    # ================================================== [G] le câblage
    print("ÉPREUVE G — LE CÂBLAGE :")
    nb13 = json.loads(open(V13, "rb").read().decode("utf-8"))
    _ident = sum(1 for i in range(25)
                 if "".join(nb14["cells"][i]["source"])
                 == "".join(nb13["cells"][i]["source"]))
    _s18 = "".join(nb14["cells"][18]["source"])
    _s16 = "".join(nb14["cells"][16]["source"])
    ok_g = (_ident == 21
            and all(a in _s18 for a in ("K = 4", "LR = 2e-5", "BETA_DPO = 0.1",
                                        'PAS = 240 if MODE == "RUN" else 2',
                                        "SAUVEGARDE_TOUS = 1",
                                        "SEUIL_TOKS = 6000", '"version": 7',
                                        "while True:",
                                        'QUARANTAINE.add(paire["_lign"])',
                                        '"quarantaine": sorted(QUARANTAINE)'))
            and all(a in _s16 for a in ("LE_CLIQUET = [256]",
                                        "LE_PALIER = [512]",
                                        "MODE_EXACT_LOGSOFTMAX = False",
                                        "MODE_EXACT_ATTENTION = False"))
            and _s18.count("while True:") == 1)
    tous.append(verdict("le câblage", ok_g,
                        f"{_ident} cellules byte-identiques à la v13, "
                        f"{25 - _ident} touchées (0, 17, 18, 24) ; la loi "
                        f"INTACTE + LE SEUIL 6 000 + le point v7 + la greffe "
                        f"du while de la quarantaine ; les cliquets 256/512 "
                        f"inchangés"))

    ligne()
    ligne(f"[épreuve v14] {'TOUTES LES ÉPREUVES VERTES' if all(tous) else 'AU MOINS UNE ROUGE'} "
          f"— {sum(tous)}/{len(tous)}")

    open(RAPPORT, "w", encoding="utf-8").write("\n".join(RAP) + "\n")
    print(f"\nle rapport écrit : {RAPPORT}")
    return 0 if all(tous) else 1


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in list(MODES) + ["juge"]:
        print(__doc__)
        raise SystemExit(2)
    if sys.argv[1] == "juge":
        raise SystemExit(juge())
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else sys.argv[1])
