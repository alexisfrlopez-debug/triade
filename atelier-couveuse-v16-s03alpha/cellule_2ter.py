import importlib.metadata as _md_couveuse
import json, os, pathlib, subprocess, sys, time

# (v16) LE MÉDECIN DE GARDE + LA COUVEUSE — la question du maître du
# 12/12 au matin : « tu peux pas faire une v16 qui change l'image ou fait
# les corrections toute seule en fonction des résultats des sondes de
# boot ? » — LA RÉPONSE EN DEUX GESTES. (1) LE MÉDECIN DE GARDE : les
# corrections TOUTES SEULES selon les verdicts des sondes (la cure que la
# v15 nommait « la racine à la main » est POSÉE D'OFFICE, puis éprouvée
# par la re-sonde). (2) LA COUVEUSE : la boucle RL court en FILS
# SUPERVISÉ — la QUATRIÈME mort (08:36:19) survint SOUS LA PARADE v15 :
# les sondes du boot furent VERTES aux quatre morts, le mal frappe AU
# CŒUR DU PAS repris ; un abort natif ne peut plus tuer que LE FILS — le
# noyau CAPTE la ligne du mal au tuyau, pose le barreau suivant de
# l'escalier, RELANCE le fils, qui REPREND au point du pas sauvé.
# L'IMAGE ELLE-MÊME ne se change PAS en Python (le geste vit à l'UI :
# Exécution → Modifier le type d'environnement) : le médecin en ÉMULE la
# couche utile — les paquets guéris par pip, l'image d'avant par les
# épingles que le maître NOMME (CURE_PIN_IMAGE) ; le geste UI demeure
# NOMMÉ au fail-closed, jamais muet.

# --------------------------------------------------------- LES RÉGLAGES
COUVEUSE_ACTIVEE = True      # False : la v15 pure (la boucle au noyau même)
COUVEUSE_MAX_ESSAIS = 4      # les lancements du fils avant le fail-closed
COUVEUSE_SILENCE_S = 7200    # le chien de garde : 2 h de silence total
_COUVEUSE_TICK_S = 20        # le battement de la surveillance (s)
CURE_PIN_IMAGE = None        # l'image d'avant ÉMULÉE : la liste des
                             # épingles pip (p. ex. ["triton==…"]) — le
                             # maître la NOMME, le médecin la pose au
                             # DERNIER barreau de l'escalier

# L'ÉTAT DU MÉDECIN — tout geste consigné, poussé au miroir (journal-couveuse.json)
MEDECIN = {"cures": [], "lancements": [], "ligne_du_mal": None,
           "verdicts_boot": {"A": _A, "B": _B, "C": _C, "D": _D}}

# ============================ LE MÉDECIN DE GARDE (le boot) =================
_SONDE_B = '''import torch
f = torch.compile(lambda a: (a * 2).relu())
print("B", float(f(torch.randn(1024, device="cuda")).sum()))'''
_SONDE_C = '''from numba import njit
f = njit(lambda x: x + 1)
print("C", f(1))'''


def _pip(*args):
    """LA CURE PAR PIP — le geste que la sonde NOMMAIT d'antan (« la
    racine à la main ») : ici posé TOUT SEUL ; le fils relancé lira les
    paquets guéris (le noyau, lui, garde ses modules vivotants : il ne
    calcule plus, SEUL le fils compte)."""
    print(f"[médecin: cure] pip install {' '.join(args)}…")
    p = subprocess.run([sys.executable, "-m", "pip", "install", *args],
                       capture_output=True, text=True)
    queue = ((p.stdout or "") + "\n" + (p.stderr or "")).strip().splitlines()
    for l in queue[-3:]:
        if l.strip():
            print(f"    | {l}")
    if p.returncode != 0:
        print(f"[médecin: cure] ÉCHEC — code {p.returncode} (nommé, jamais muet)")
    return p.returncode == 0


def _epingle(nom_pere, nom_enfant):
    """L'ÉPINGLE DU PÈRE — la version EXACTE que le père (torch, numba)
    exige de son enfant (triton, llvmlite), relue de ses métadonnées :
    l'image neuve peut avoir DÉRIVÉ de l'épingle. None : rien lu."""
    try:
        for r in (_md_couveuse.requires(nom_pere) or []):
            r = r.split(";")[0].strip()
            if r.startswith(nom_enfant + "=="):
                return r
    except Exception:
        pass
    return None


def medecin_de_garde():
    """LES CORRECTIONS TOUTES SEULES selon les sondes de boot : B ROUGE ->
    la cure triton (l'escalier : -U puis l'épingle du père), C ROUGE -> la
    cure llvmlite/numba (même escalier) ; A ou D ROUGE -> déjà fail-closed
    à la 2bis même (la loi demeure : jamais un run sur un socle mourant).
    La re-sonde éprouve la guérison AVANT que le run ne parte."""
    if _B is False:
        MEDECIN["cures"].append(
            {"essai": "boot", "cure": "pip install -U triton (la sonde B)",
             "ok": _pip("-U", "triton")})
        if sonde("B — éprouvée après cure", _SONDE_B, timeout=420) is False:
            ep = _epingle("torch", "triton")
            if ep:
                MEDECIN["cures"].append(
                    {"essai": "boot",
                     "cure": f"pip install {ep} (l'épingle du père)",
                     "ok": _pip(ep)})
                sonde("B — éprouvée après l'épingle", _SONDE_B, timeout=420)
    if _C is False:
        MEDECIN["cures"].append(
            {"essai": "boot",
             "cure": "pip install -U llvmlite numba (la sonde C)",
             "ok": _pip("-U", "llvmlite", "numba")})
        if sonde("C — éprouvée après cure", _SONDE_C, timeout=120) is False:
            ep = _epingle("numba", "llvmlite")
            if ep:
                MEDECIN["cures"].append(
                    {"essai": "boot",
                     "cure": f"pip install {ep} (l'épingle du père)",
                     "ok": _pip(ep)})
                sonde("C — éprouvée après l'épingle", _SONDE_C, timeout=120)
    if MEDECIN["cures"]:
        print("[médecin] LES CURES POSÉES selon les sondes de boot — "
              "consignées au journal du médecin (journal-couveuse.json)")
    else:
        print("[médecin] RIEN À SOIGNER au boot — les sondes vertes ou "
              "muettes ; la couveuse veille au décès du fils tout de même")


medecin_de_garde()

# ============================ LA COUVEUSE (le fils supervisé) ================
# LE PRINCIPE : la boucle RL court en FILS — un python neuf qui rejoue les
# cellules 0→8 TELLES QUELLES, les sources VÉCUES de l'historique même du
# noyau (la cellule 0 au jeton-fichier, jamais au sélecteur). Le NOYAU
# devient L'HÔPITAL : il surveille le tuyau du fils — un abort natif
# PARLE AU TUYAU du fils (jamais au noyau d'antan) : LA LIGNE DU MAL est
# CAPTÉE, mot pour mot — et au décès : L'ESCALIER DES CURES, puis la
# RELANCE ; le fils REPREND au point du pas sauvé (AU PLUS UN pas perdu :
# la loi du point à chaque pas). Au terme des essais : FAIL-CLOSED nommé.

_LIGNES_CELLULES = [
    ("cellule 0 — le Drive au jeton",
     "import json, os, pathlib, sys, threading, time"),
    ("cellule 1 — la route des pièces",
     "# LA ROUTE CORRIGÉE : l'URL API de Zenodo rend du JSON (BadZipFile) et le"),
    ("cellule 2 — l'environnement", "import os"),
    ("cellule 2bis — la santé du runtime",
     "import os, subprocess, sys, platform"),
    ("cellule 2ter — le médecin de garde",
     "import importlib.metadata as _md_couveuse"),
    ("cellule 3 — le canari", "import json, re"),
    ("cellule 4 — le juge", "import hashlib, json, os"),
    ("cellule 5 — le gym", "import hashlib, json, sys"),
    ("cellule 6 — le modèle", "import torch"),
    ("cellule 7 — la grille gelée + l'éval avant",
     "import gc, random, statistics, time"),
    ("cellule 8 — la boucle RL",
     "# (v16) LA COUVEUSE — le noyau NE COURT PAS la boucle : il la lance en FILS"),
]

_COUVEUSE_SOURCES = {}


def _sources_vécues():
    """LES SOURCES DU FILS — tirées de l'historique même du noyau (In) :
    la couveuse rejoue TEL QUEL ce que le maître exécuta ; In[-1] EST la
    cellule en cours (la cellule 8 y vit déjà, tête et boucle) ; la
    DERNIÈRE exécution gagne ; une source introuvable = l'échec nommé."""
    vues = []
    for nom, premiere in _LIGNES_CELLULES:
        src = None
        for candidat in reversed(list(In)):
            if candidat and candidat.splitlines()[0].strip() == premiere:
                src = candidat
                break
        if src is None:
            raise RuntimeError(
                f"[couveuse] la source de la « {nom} » INTROUVABLE à "
                "l'historique du noyau — exécuter TOUTES les cellules dans "
                "l'ordre (0 → 8) avant la cellule 8 ; la première ligne "
                f"attendue : « {premiere[:64]}… »")
        vues.append((nom, src))
    return vues


def _sauver_jeton_couveuse():
    """LE JETON EN FICHIER — le fils ne parle JAMAIS au sélecteur de
    fichiers (aucune main ne peut cliquer dans un tuyau) : le jeton résolu
    par le noyau (la cellule 0) vit en fichier local au bac ; None : la
    voie v6 (le montage du compte Colab) court au fils telle quelle."""
    dossier = (pathlib.Path("/content/couveuse") if os.path.isdir("/content")
               else pathlib.Path("couveuse"))
    dossier.mkdir(parents=True, exist_ok=True)
    if _SOURCE_JETON is not None:
        p = dossier / "jeton.json"
        p.write_text(json.dumps(_SOURCE_JETON, ensure_ascii=False),
                     encoding="utf-8")
        return p
    return None


def _patcher_cellule_0(src, chemin_jeton):
    "la cellule 0 du fils : le jeton au FICHIER (ou None), jamais UPLOAD"
    ligne = 'JETON_DRIVE = "UPLOAD"'
    assert ligne in src, ("la ligne du jeton INTROUVABLE à la cellule 0 — "
                          "la v16 l'exige telle quelle")
    remplacement = (f"JETON_DRIVE = {str(chemin_jeton)!r}"
                    if chemin_jeton is not None else "JETON_DRIVE = None")
    return src.replace(ligne, remplacement, 1)


def _ecrire_bootstrap(sources, dossier):
    """LE FILS — un python neuf qui rejoue les cellules TELLES QUELLES
    dans UN SEUL espace de noms (comme le notebook) ; COUVEUSE=1 dit à la
    tête de la cellule 8 que la boucle court ICI ; un SystemExit du fils
    est un arrêt NOMMÉ (code 3), jamais un succès muet."""
    chemin_cellules = dossier / "cellules.json"
    chemin_cellules.write_text(json.dumps(sources, ensure_ascii=False, indent=1),
                               encoding="utf-8")
    bootstrap = dossier / "couveuse-run.py"
    bootstrap.write_text(
        "import json, os, pathlib, sys\n"
        "os.environ['COUVEUSE'] = '1'\n"
        "CELLULES = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'))\n"
        "g = {'__name__': '__couveuse__'}\n"
        "try:\n"
        "    for nom, source in CELLULES:\n"
        "        print(f'\\n[couveuse] ===== {nom} =====', flush=True)\n"
        "        exec(compile(source, f'<{nom}>', 'exec'), g)\n"
        "except SystemExit:\n"
        "    print('[couveuse] le fils arrêté par SystemExit — INACHEVÉ (code 3)', flush=True)\n"
        "    sys.exit(3)\n"
        "print('\\n[couveuse] LA COUVEUSE CLOSE — le run achevé', flush=True)\n",
        encoding="utf-8")
    return bootstrap, chemin_cellules


def _liberer_le_gpu():
    """LE NOYAU REND LE GPU AU FILS — la couveuse porte TOUTE la mémoire
    de calcul ; le noyau garde son contexte CUDA (~0,5-0,8 Gio, l'écart
    nommé : un processus vivant ne le rend jamais) — les pics de la loi
    (≤ 13,2 Gio au seuil 6000) y tiennent ; le modèle REVIENT au noyau au
    terme (le point final reposé par _reposer_point_au_noyau)."""
    import gc as _gc
    libérés = []
    for nom in ("model", "opt", "corps", "tete"):
        if nom in globals():
            globals()[nom] = None
            libérés.append(nom)
    _gc.collect()
    try:
        import torch as _torch
        if _torch.cuda.is_available():
            _torch.cuda.empty_cache()
            print(f"[couveuse] le GPU RENDU au fils — libérés du noyau : "
                  f"{', '.join(libérés) if libérés else 'rien'} ; "
                  f"{_torch.cuda.memory_allocated() / 2**30:.2f} Gio encore "
                  f"détenus par le contexte du noyau (l'écart nommé)")
    except Exception as e:
        print(f"[couveuse: écart] la libération : {e}")


def _courir_le_fils(bootstrap, chemin_cellules, essai):
    """LE TUYAU — chaque ligne du fils imprimée au notebook (le journal du
    run vit au notebook comme toujours) ; l'abort natif PARLE AU TUYAU :
    LA LIGNE DU MAL capturée, mot pour mot — ce que le noyau d'antan ne
    voyait JAMAIS. Le chien de garde : COUVEUSE_SILENCE_S de silence total
    (un pas vit ~15 min : deux heures = le fils pendu, tué et remplacé)."""
    import queue as _queue, threading as _threading
    from collections import deque as _deque
    env = dict(os.environ)
    env["COUVEUSE"] = "1"
    env["PYTHONUNBUFFERED"] = "1"
    p = subprocess.Popen([sys.executable, str(bootstrap), str(chemin_cellules)],
                         env=env, cwd=os.getcwd(), stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, bufsize=1)
    tuyau = _queue.Queue()

    def _lire():
        try:
            for ligne in p.stdout:
                tuyau.put(ligne)
        finally:
            tuyau.put(None)

    _threading.Thread(target=_lire, daemon=True).start()
    mal, dernier_t, garde_tue = None, time.time(), False
    queue_finale = _deque(maxlen=30)
    try:
        while True:
            try:
                ligne = tuyau.get(timeout=_COUVEUSE_TICK_S)
            except _queue.Empty:
                if p.poll() is not None:
                    break
                if time.time() - dernier_t > COUVEUSE_SILENCE_S:
                    print(f"[couveuse: garde] LE SILENCE DE "
                          f"{COUVEUSE_SILENCE_S // 60} min — le chien de "
                          "garde TUE le fils (un pas vit ~15 min : deux "
                          "heures = le fils pendu) ; le point du pas sauvé "
                          "demeure, la relance suit")
                    p.kill()
                    garde_tue = True
                continue
            if ligne is None:
                break
            dernier_t = time.time()
            ligne = ligne.rstrip("\n")
            queue_finale.append(ligne)
            if "LLVM ERROR" in ligne:
                mal = ligne.strip()
                print(f"[couveuse: mal] LA LIGNE CAPTURÉE AU TUYAU : « {mal} »")
            print(ligne)
    except KeyboardInterrupt:
        print("[couveuse] ARRÊT DEMANDÉ (le bouton d'arrêt) — le fils TUÉ, "
              "le point du pas sauvé demeure ; TOUT REPRENDRE relance tout")
        p.kill()
        raise
    code = p.wait()
    if garde_tue:
        print(f"[couveuse: garde] le fils tué par le chien de garde "
              f"(code {code}) — la relance suit")
    return code, mal, list(queue_finale)


def _escalier_des_cures(essai, mal, code):
    """L'ESCALIER — chaque barreau NOMMÉ, posé AVANT la relance ; le fils
    relancé re-sonde LUI-MÊME à son boot (la 2bis court au fils) : les
    cures tranchent au boot du fils qui suit."""
    if essai == 1:
        print("[couveuse: cure 1] AUCUNE — la relance TELLE QUELLE (un "
              "abort peut être transitoire ; le point du pas sauvé demeure)")
        return
    if essai == 2:
        print("[couveuse: cure 2] LA CURE TRITON — pip install -U triton "
              "(la racine nommée par la sonde B d'antan)")
        MEDECIN["cures"].append(
            {"essai": essai, "cure": "pip install -U triton",
             "ok": _pip("-U", "triton")})
        return
    if essai == 3:
        ep = _epingle("torch", "triton") or "triton"
        print(f"[couveuse: cure 3] L'ÉPINGLE DU PÈRE — pip install {ep} "
              "(la version exacte que torch exige de triton : l'image peut "
              "avoir dérivé de l'épingle)")
        MEDECIN["cures"].append({"essai": essai, "cure": f"pip install {ep}",
                                  "ok": _pip(ep)})
        ep2 = _epingle("numba", "llvmlite")
        if ep2:
            print(f"[couveuse: cure 3bis] la sonde C couverte aussi — "
                  f"pip install {ep2} (l'épingle de numba)")
            MEDECIN["cures"].append(
                {"essai": essai, "cure": f"pip install {ep2}", "ok": _pip(ep2)})
        return
    # essai 4 — LE DERNIER BARREAU : l'image d'avant ÉMULÉE par les épingles
    if CURE_PIN_IMAGE:
        print("[couveuse: cure 4] L'IMAGE D'AVANT ÉMULÉE — pip install "
              + " ".join(CURE_PIN_IMAGE))
        MEDECIN["cures"].append(
            {"essai": essai,
             "cure": "l'image d'avant : pip install " + " ".join(CURE_PIN_IMAGE),
             "ok": _pip(*CURE_PIN_IMAGE)})
    else:
        print("[couveuse: cure 4] AUCUNE épingle d'image nommée "
              "(CURE_PIN_IMAGE = None) — le geste qui reste est L'IMAGE "
              "MÊME, à l'UI : Exécution → Modifier le type d'environnement "
              "(ou Redémarrer l'environnement) puis TOUT REPRENDRE — le "
              "point vit au Drive, RIEN ne se perd")


def _consigner():
    "LE JOURNAL DE LA COUVEUSE — lisible au bac comme au Drive (miroir)"
    MEDECIN["instant"] = time.strftime("%Y-%m-%d %H:%M:%S")
    try:
        (SORTIES / "journal-couveuse.json").write_text(
            json.dumps(MEDECIN, ensure_ascii=False, indent=1),
            encoding="utf-8")
        drive_pousser_si_actif("journal-couveuse.json")
    except Exception as e:
        print(f"[couveuse: écart] la consignation : {e}")


def _couveuse_superviser():
    """L'HÔPITAL — le fils court la boucle, le noyau veille ; au décès du
    fils : la ligne du mal lue au tuyau, le barreau suivant de l'escalier,
    la RELANCE — le fils reprend au point du pas sauvé (AU PLUS UN pas
    perdu) ; au terme des essais : FAIL-CLOSED nommé (l'image à l'UI, le
    point au Drive, RIEN ne se perd)."""
    sources = _sources_vécues()
    _COUVEUSE_SOURCES.update(dict(sources))
    chemin_jeton = _sauver_jeton_couveuse()
    sources = [(nom, _patcher_cellule_0(src, chemin_jeton)
                if nom.startswith("cellule 0") else src)
               for nom, src in sources]
    dossier = chemin_jeton.parent if chemin_jeton is not None \
        else (pathlib.Path("/content/couveuse") if os.path.isdir("/content")
              else pathlib.Path("couveuse"))
    dossier.mkdir(parents=True, exist_ok=True)
    bootstrap, chemin_cellules = _ecrire_bootstrap(sources, dossier)
    _liberer_le_gpu()
    print(f"[couveuse] LE FILS PRÊT : {bootstrap} — {len(sources)} cellules "
          "rejouées TELLES QUELLES (la 0 au jeton-fichier) ; le lancement suit")
    essai = 0
    while True:
        essai += 1
        print(f"\n[couveuse] ===== LANCEMENT {essai}/{COUVEUSE_MAX_ESSAIS} "
              "===== le fils court la boucle RL =====")
        t0 = time.time()
        code, mal, queue_fin = _courir_le_fils(bootstrap, chemin_cellules, essai)
        MEDECIN["lancements"].append(
            {"essai": essai, "code": code, "ligne_du_mal": mal,
             "duree_s": round(time.time() - t0), "queue": queue_fin[-8:]})
        if mal and MEDECIN["ligne_du_mal"] is None:
            MEDECIN["ligne_du_mal"] = mal
        _consigner()
        if code == 0:
            print(f"\n[couveuse] LE FILS ACHÈVE LE RUN — code 0 en "
                  f"{time.time() - t0:.0f} s ; le point final REPOSÉ au "
                  "noyau suit (la cellule 6 rejouée, les cellules 9→11 "
                  "prêtes)")
            return
        if essai >= COUVEUSE_MAX_ESSAIS:
            raise RuntimeError(
                "[couveuse] FAIL-CLOSED — le fils mourut à chacun des "
                f"{COUVEUSE_MAX_ESSAIS} lancements ; LA LIGNE DU MAL : « "
                + (MEDECIN["ligne_du_mal"]
                   or "muette — lire les journaux du serveur")
                + " » ; LES CURES POSÉES : "
                + (" ; ".join(f"{c['cure']} -> {'ok' if c['ok'] else 'ÉCHEC'}"
                              for c in MEDECIN["cures"]) or "aucune")
                + ". LE GESTE QUI RESTE : L'IMAGE MÊME, à l'UI — Exécution "
                  "→ Modifier le type d'environnement (ou Redémarrer "
                  "l'environnement d'exécution) puis TOUT REPRENDRE depuis "
                  "la cellule 0 ; le point vit au Drive (reprise-rl/etat.pt), "
                  "RIEN ne se perd.")
        _escalier_des_cures(essai, mal, code)


def _reposer_point_au_noyau():
    """LE RETOUR AU NOYAU — la cellule 6 REJOUÉE TELLE QUELLE (le modèle
    rebâti, ~2-3 min), puis le point final REPOSÉ : LoRA, optimiseur,
    RNG, journal, horloge — les cellules 9→11 courent au noyau comme
    toujours."""
    import torch as _torch
    src6 = _COUVEUSE_SOURCES["cellule 6 — le modèle"]
    print("[couveuse] la cellule 6 REJOUÉE au noyau — le modèle revient…")
    exec(compile(src6, "<cellule 6 — le modèle>", "exec"), globals())
    chemin_point = SORTIES / "reprise-rl" / "etat.pt"
    assert chemin_point.exists(), ("le point final INTROUVABLE — la "
                                    "couveuse ne reposera rien (l'écart nommé)")
    ch = _torch.load(chemin_point, map_location="cpu", weights_only=False)
    from peft import set_peft_model_state_dict
    set_peft_model_state_dict(model, ch["lora"])
    global opt, journal, depart, T_CUMULE
    journal = ch["journal"]
    depart, T_CUMULE = ch["pas_fait"], ch["t_cumule"]
    poser_quartet_rng(ch["rng"])
    opt = _torch.optim.AdamW(
        [p for p in model.parameters() if p.requires_grad], lr=LR)
    opt.load_state_dict(ch["opt"])
    print(f"[couveuse] le point du pas {depart}/{PAS} REPOSÉ au noyau — "
          f"l'horloge cumulée {T_CUMULE:.0f} s ; les cellules 9→11 PRÊTES")


print(f"[couveuse] ARMÉE — la cellule 8 lancera la boucle en FILS supervisé "
      f"({COUVEUSE_MAX_ESSAIS} lancements max, l'escalier des cures selon "
      f"les sondes, le chien de garde à {COUVEUSE_SILENCE_S // 60} min de "
      "silence) ; COUVEUSE_ACTIVEE = False la désactive (la v15 pure)")
