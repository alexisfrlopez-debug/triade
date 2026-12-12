import importlib.metadata as _md_couveuse
import json, os, pathlib, platform, subprocess, sys, time

# (v17) LA PHARMACIE AUTOMATIQUE — la question du maître du 12/12 à midi :
# « fais une v17 qui automatise les cures ». La v16 (vécue au compute par le
# maître le 12/12 au matin) posait déjà les cures TOUTES SEULES — mais AVEUGLE :
# l'escalier montait d'un barreau à CHAQUE décès, re-cheminant des barreaux
# ÉPUISÉS à chaque session neuve, et l'image d'avant exigeait des épingles que
# le maître devait NOMER (CURE_PIN_IMAGE — « sans munitions », dit le journal).
# LES QUATRE FILS tombèrent de la même ligne à ~292 s : le mal est
# DÉTERMINISTE — brûler quatre lancements pour redire ce que le journal savait
# déjà, c'est ce que la v17 ne fait plus. TROIS GESTES NOUVEAUX :
# (1) LE DIAGNOSTICIEN — la ligne du mal, le code de sortie et la queue du
# tuyau sont lus aux DRAPEAUX D'AVEU de LA PHARMACOPÉE : le mal est NOMMÉ
# (JIT, transitoire, mémoire épuisée, fils muet, inconnu) et la FAMILLE DE
# CURES qui lui répond est la sienne — le mal transitoire ne verra JAMAIS une
# pip de triton (le mal d'hier, lui, voit l'escalier JIT).
# (2) LA MÉMOIRE DES CURES — journal-couveuse.json (le miroir au Drive) est
# LU au boot : les cures ÉCHOUÉES d'un mal ne se REPOSENT JAMAIS, la session
# neuve CONTINUE l'escalier où la morte l'a laissé (même les journaux v16 en
# forme ancienne sont dérivés : leurs gestes pip relus et jugés). Au décès,
# LE JUGEMENT : le mal revient → les cures posées pour lui sont ÉCHOUÉES ; le
# run vit → GUÉRIES.
# (3) L'IMAGE QUI GUÉRIT — chaque lancement CONSIGNÉ avec SON SOCLE (les
# versions vécues de torch/triton/llvmlite/numba, la machine, le GPU) ; le
# socle du lancement qui vécut (le run achevé, ou plus d'un pas vécu) devient
# L'IMAGE QUI GUÉRIT — posée TOUTE SEULE au dernier barreau, plus RIEN à
# nommer. L'ÉPINGLE DU MAÎTRE (CURE_PIN_IMAGE) GAGNE TOUJOURS si nommée.
# L'IMAGE ELLE-MÊME ne se change toujours PAS en Python (le geste vit à
# l'UI) : quand la pharmacie est ÉPUISÉE pour un mal, le FAIL-CLOSED tombe
# D'OFFICE, NOMMÉ, sans brûler les lancements qui restent.

# --------------------------------------------------------- LES RÉGLAGES
COUVEUSE_ACTIVEE = True      # False : la v15 pure (la boucle au noyau même)
COUVEUSE_MAX_ESSAIS = 4      # les lancements du fils avant le fail-closed
COUVEUSE_SILENCE_S = 7200    # le chien de garde : 2 h de silence total
_COUVEUSE_TICK_S = 20        # le battement de la surveillance (s)
CURE_PIN_IMAGE = None        # L'ÉPINGLE DU MAÎTRE — si nommée (p. ex.
                             # ["triton==3.x.y"]), ELLE GAGNE au dernier
                             # barreau ; None : L'IMAGE QUI GUÉRIT de la
                             # mémoire (plus RIEN à nommer)
PHARMACIE_MEMOIRE = True     # False : la pharmacie SANS mémoire (le
                             # diagnostic seul — les cures repartent du
                             # premier barreau à chaque session)

# L'ÉTAT DU MÉDECIN — tout geste consigné, poussé au miroir (journal-couveuse.json)
MEDECIN = {"cures": [], "lancements": [], "ligne_du_mal": None,
           "verdicts_boot": {"A": _A, "B": _B, "C": _C, "D": _D},
           "memoire": {"cures_echouees": {}, "image_guérie": [],
                       "mal_dernier": None},
           "memoire_source": "aucune"}

# ======================= LA PHARMACOPÉE (les drapeaux d'aveu) ================
# CHAQUE mal nommé porte SES drapeaux (les lignes que la mort avoue au tuyau)
# et SA FAMILLE de cures. Les familles DÉTERMINISTES montent l'escalier ;
# les familles TRANSITOIRES n'ont QUE la relance nue — la transience est
# leur nature (la pièce se re-télécharge, le GPU se rend au décès même).
_PHARMACOPEE = [
    ("LE MAL JIT (LLVM)",
     ["LLVM ERROR", "REX-prefixed", "Cannot encode high byte register"],
     "le codegen JIT qui avorte — l'escalier triton/llvmlite"),
    ("LE MAL TRANSITOIRE (la pièce, le réseau)",
     ["BadZipFile", "Connection reset", "RemoteDisconnected", "timed out",
      "Timeout", "URLError", "HTTPError", "HTTP 5", "Checksum",
      "md5 diverge", "temporary failure"],
     "transitoire par nature — la relance nue re-télécharge, re-vérifie"),
    ("LA MÉMOIRE ÉPUISÉE (OOM)",
     ["CUDA out of memory", "OutOfMemoryError", "CUDA error: out of memory"],
     "la mort rend le GPU — la relance nue reprend au point du pas"),
]
_LE_FILS_MUET = "LE FILS MUET (la garde)"
_LE_MAL_INCONNU = "LE MAL INCONNU (sans drapeau d'aveu)"
_FAMILLES_DETERMINISTES = ["la relance nue", "la cure triton",
                           "les épingles du père", "l'image qui guérit"]
_FAMILLES_TRANSITOIRES = ["la relance nue"]   # posable sans fin : la transience est leur nature


def _famille_de(mal_nommé):
    "la famille de cures qui répond au mal nommé"
    if mal_nommé == _LE_FILS_MUET or any(
            mal_nommé == nom for nom, _, _ in _PHARMACOPEE[1:]):
        return _FAMILLES_TRANSITOIRES
    return _FAMILLES_DETERMINISTES


# ============================ LE MÉDECIN DE GARDE (le boot) =================
_SONDE_B = '''import torch
f = torch.compile(lambda a: (a * 2).relu())
print("B", float(f(torch.randn(1024, device="cuda")).sum()))'''
_SONDE_C = '''from numba import njit
f = njit(lambda x: x + 1)
print("C", f(1))'''

# LE SOCLE — les versions VÉCUES (l'arme de l'image qui guérit : le journal
# du maître v16 ne portait que des empreintes, AUCUNE munition ; ici chaque
# lancement consigne ses munitions lui-même)
_SOCLE_PAQUETS = ("torch", "triton", "llvmlite", "numba")


def _état_du_socle():
    """L'ÉTAT DU SOCLE — les versions vécues des paquets du codegen (celui
    qui manque vit à None : le barreau de l'image ne le posera pas), la
    machine et le GPU — le témoignage qui arme L'IMAGE QUI GUÉRIT."""
    socle = {"machine": platform.node(), "gpu": None, "paquets": {}}
    for p in _SOCLE_PAQUETS:
        try:
            socle["paquets"][p] = _md_couveuse.version(p)
        except Exception:
            socle["paquets"][p] = None
    try:
        import torch as _torch
        if _torch.cuda.is_available():
            socle["gpu"] = _torch.cuda.get_device_name(0)
    except Exception:
        pass
    return socle


def _socle_en_épingles(socle):
    "le socle en spécifications pip posables (les absents sautés)"
    return [f"{p}=={v}" for p, v in (socle or {}).get("paquets", {}).items()
            if v]


if "_pip" not in globals():          # (le bac peut poser SA pip factice)
    def _pip(*args):
        """LA CURE PAR PIP — le geste que la sonde NOMMAIT d'antan (« la
        racine à la main ») : ici posé TOUT SEUL ; le fils relancé lira les
        paquets guéris (le noyau, lui, garde ses modules vivotants : il ne
        calcule plus, SEUL le fils compte)."""
        print(f"[pharmacie: cure] pip install {' '.join(args)}…")
        p = subprocess.run([sys.executable, "-m", "pip", "install", *args],
                           capture_output=True, text=True)
        queue = ((p.stdout or "") + "\n" + (p.stderr or "")).strip().splitlines()
        for l in queue[-3:]:
            if l.strip():
                print(f"    | {l}")
        if p.returncode != 0:
            print(f"[pharmacie: cure] ÉCHEC — code {p.returncode} (nommé, jamais muet)")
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
            {"essai": "boot", "mal": "LE MAL JIT (LLVM)",
             "cure": "la cure triton", "geste": "pip install -U triton",
             "ok": _pip("-U", "triton")})
        if sonde("B — éprouvée après cure", _SONDE_B, timeout=420) is False:
            ep = _epingle("torch", "triton")
            if ep:
                MEDECIN["cures"].append(
                    {"essai": "boot", "mal": "LE MAL JIT (LLVM)",
                     "cure": "les épingles du père", "geste": f"pip install {ep}",
                     "ok": _pip(ep)})
                sonde("B — éprouvée après l'épingle", _SONDE_B, timeout=420)
    if _C is False:
        MEDECIN["cures"].append(
            {"essai": "boot", "mal": "LE MAL JIT (LLVM)",
             "cure": "la cure llvmlite/numba",
             "geste": "pip install -U llvmlite numba",
             "ok": _pip("-U", "llvmlite", "numba")})
        if sonde("C — éprouvée après cure", _SONDE_C, timeout=120) is False:
            ep = _epingle("numba", "llvmlite")
            if ep:
                MEDECIN["cures"].append(
                    {"essai": "boot", "mal": "LE MAL JIT (LLVM)",
                     "cure": "les épingles du père", "geste": f"pip install {ep}",
                     "ok": _pip(ep)})
                sonde("C — éprouvée après l'épingle", _SONDE_C, timeout=120)
    if any(c["essai"] == "boot" for c in MEDECIN["cures"]):
        print("[médecin] LES CURES POSÉES selon les sondes de boot — "
              "consignées au journal de la pharmacie (journal-couveuse.json)")
    else:
        print("[médecin] RIEN À SOIGNER au boot — les sondes vertes ou "
              "muettes ; le diagnosticien veille au décès du fils tout de même")


medecin_de_garde()

# ===================== LA MÉMOIRE DES CURES (lue au boot du noyau) ==========
# Le journal survit aux sessions (le miroir au Drive) : la session neuve
# CONTINUE l'escalier où la morte l'a laissé — JAMAIS remis à zéro. Au FILS
# (COUVEUSE=1) la mémoire ne se lit pas : le noyau l'a lue, les cures sont
# déjà posées (le fils re-sonde, lui, à la 2bis — la loi de la v16 demeure).


def _diagnostiquer(mal, code, queue):
    """LE DIAGNOSTICIEN — les drapeaux d'aveu lus sur la ligne du mal, le
    code de sortie et la queue du tuyau : le mal NOMMÉ, la famille de cures
    qui lui répond. Le run achevé (code 0) n'a AUCUN mal à nommer ; le fils
    tué par le chien de garde (-9) est LE FILS MUET ; sans drapeau : LE MAL
    INCONNU (l'escalier générique demeure son repli)."""
    if code == 0:
        return None
    if code == -9:
        return _LE_FILS_MUET
    texte = "\n".join([l for l in (queue or []) if l]) + "\n" + (mal or "")
    for nom, drapeaux, _ in _PHARMACOPEE:
        if any(d in texte for d in drapeaux):
            return nom
    return _LE_MAL_INCONNU


def _barreau_du_geste(geste):
    """le geste pip d'antan (les journaux v16 portent les COMMANDES, pas les
    barreaux) relu en barreau de la pharmacie — la mémoire v16 dérivée"""
    g = geste or ""
    if "épingle" in g or ("==" in g and "triton" in g) or ("==" in g and "llvmlite" in g):
        return "les épingles du père"
    if "-U triton" in g or ("triton" in g and "-U" in g):
        return "la cure triton"
    if "-U" in g and ("llvmlite" in g or "numba" in g):
        return "la cure triton"     # la cure C d'antan : la même famille JIT
    return None


def _mémoire_du_journal_v16(j):
    """LA MÉMOIRE DÉRIVÉE d'un journal v16 (la forme ancienne : les cures y
    vivent en gestes pip, les lancements sans mal nommé) — les QUATRE morts
    du run vécu du maître relues : la cure posée à l'essai N est ÉCHOUÉE si
    le lancement N+1 mourut du MÊME mal ; le mal du dernier lancement est
    LE MAL DERNIER de la session."""
    lancements = j.get("lancements", [])
    mal_essai = {}
    for l in lancements:
        mal_essai[l.get("essai")] = _diagnostiquer(
            l.get("ligne_du_mal"), l.get("code"), l.get("queue") or [])
    echouees, mal_dernier = {}, None
    if lancements and lancements[-1].get("code") != 0:
        mal_dernier = mal_essai.get(lancements[-1].get("essai"))
    for c in j.get("cures", []):
        e, geste = c.get("essai"), c.get("cure", "")
        if not isinstance(e, int):
            continue                    # les cures de boot : les sondes les re-posent
        b = _barreau_du_geste(geste)
        if b and e in mal_essai and mal_essai[e] is not None \
                and mal_essai.get(e + 1) == mal_essai[e]:
            # la cure posée à l'essai E (après la mort E) est ÉPROUVÉE par le
            # lancement E+1 : même mal → ÉCHOUÉE ; pas de lancement E+1 →
            # jamais éprouvée (aucun verdict)
            file_ = echouees.setdefault(mal_essai[e], [])
            if b not in file_:
                file_.append(b)
    return {"cures_echouees": echouees, "image_guérie": [],
            "mal_dernier": mal_dernier}


def _lire_la_mémoire():
    """LE BOOT DU NOYAU lit la mémoire — le journal local d'abord (la
    session d'avant sur le même bac), sinon TIRÉ du Drive au jeton (le
    miroir survit aux recyclages) ; la forme v17 (le champ « memoire »)
    continue la chaîne, la forme v16 est DÉRIVÉE de ses propres gestes."""
    chemin = SORTIES / "journal-couveuse.json"
    j, source = None, "aucune"
    if chemin.exists():
        try:
            j = json.loads(chemin.read_text(encoding="utf-8"))
            source = "locale"
        except Exception as e:
            print(f"[pharmacie: écart] le journal local illisible : {e}")
    if j is None:
        try:
            if "miroir_actif" in globals() and miroir_actif() \
                    and "drive_tirer" in globals() \
                    and drive_tirer("journal-couveuse.json"):
                j = json.loads(chemin.read_text(encoding="utf-8"))
                source = "drive"
        except Exception as e:
            print(f"[pharmacie: écart] le tirage du Drive : {e}")
    if not j or not j.get("lancements"):
        print("[pharmacie] AUCUNE MÉMOIRE — la première session : les cures "
              "partiront du premier barreau (la mémoire naîtra au premier décès)")
        return
    m = j.get("memoire") or _mémoire_du_journal_v16(j)
    MEDECIN["memoire"] = m
    MEDECIN["memoire_source"] = source
    echouees = "; ".join(f"{mal} : {', '.join(b)}" for mal, b in
                         m["cures_echouees"].items()) or "aucune"
    print(f"[pharmacie] LA MÉMOIRE LUE ({source}) — le mal du dernier décès : "
          f"{m['mal_dernier'] or 'aucun'} ; LES CURES ÉCHOUÉES (jamais "
          f"reposées) : {echouees} ; L'IMAGE QUI GUÉRIT : "
          + (" ".join(m["image_guérie"]) if m["image_guérie"]
             else "pas encore vécue"))


def _préposer_la_cure_au_boot():
    """L'ESCALIER CONTINUÉ — si la mémoire nomme LE MAL DERNIER et qu'il
    reste un barreau pip NON ÉPUISÉ à sa famille, la session neuve le pose
    D'OFFICE AU BOOT (la v16 le re-cheminait mort après mort : quatre fils
    brûlés pour redire ce que le journal savait). Les familles
    transitoires ne se pré-posent pas : leur médecine EST la relance.
    L'image sans munitions ne se pose pas — le geste UI est nommé au
    fail-closed, jamais muet."""
    m = MEDECIN["memoire"]
    mal = m.get("mal_dernier")
    if not mal:
        return
    if _famille_de(mal) is _FAMILLES_TRANSITOIRES:
        print(f"[pharmacie: boot] le mal dernier « {mal} » est transitoire : "
              "SA médecine est la relance nue — rien à pré-poser")
        return
    echouees = set(m.get("cures_echouees", {}).get(mal, []))
    for barreau in _FAMILLES_DETERMINISTES[1:]:     # la relance nue n'est pas une pip
        if barreau in echouees:
            continue
        if barreau == "l'image qui guérit":
            if CURE_PIN_IMAGE:
                print(f"[pharmacie: boot] L'ÉPINGLE DU MAÎTRE posée d'office : "
                      f"pip install {' '.join(CURE_PIN_IMAGE)}")
                MEDECIN["cures"].append(
                    {"essai": "boot", "mal": mal, "cure": barreau,
                     "geste": "pip install " + " ".join(CURE_PIN_IMAGE),
                     "source": "l'épingle du maître", "ok": _pip(*CURE_PIN_IMAGE)})
            elif m.get("image_guérie"):
                print(f"[pharmacie: boot] L'IMAGE QUI GUÉRIT posée d'office "
                      f"(la mémoire, {MEDECIN['memoire_source']}) : "
                      f"pip install {' '.join(m['image_guérie'])}")
                MEDECIN["cures"].append(
                    {"essai": "boot", "mal": mal, "cure": barreau,
                     "geste": "pip install " + " ".join(m["image_guérie"]),
                     "source": "la mémoire (le socle guéri)",
                     "ok": _pip(*m["image_guérie"])})
            else:
                print(f"[pharmacie: boot] le barreau « {barreau} » demeure "
                      "SANS MUNITIONS (CURE_PIN_IMAGE = None, aucune image "
                      "guérie vécue) — le geste qui reste est L'IMAGE MÊME, "
                      "à l'UI : Exécution → Modifier le type d'environnement")
            return
        if barreau == "la cure triton":
            print("[pharmacie: boot] LA CURE TRITON posée d'office (la "
                  "mémoire : le barreau non épuisé le plus bas du mal dernier)")
            MEDECIN["cures"].append(
                {"essai": "boot", "mal": mal, "cure": barreau,
                 "geste": "pip install -U triton", "source": "la mémoire",
                 "ok": _pip("-U", "triton")})
            return
        if barreau == "les épingles du père":
            ep = _epingle("torch", "triton") or "triton"
            print(f"[pharmacie: boot] LES ÉPINGLES DU PÈRE posées d'office "
                  f"(la mémoire) : pip install {ep}")
            MEDECIN["cures"].append(
                {"essai": "boot", "mal": mal, "cure": barreau,
                 "geste": f"pip install {ep}", "source": "la mémoire",
                 "ok": _pip(ep)})
            ep2 = _epingle("numba", "llvmlite")
            if ep2:
                MEDECIN["cures"].append(
                    {"essai": "boot", "mal": mal, "cure": barreau,
                     "geste": f"pip install {ep2}", "source": "la mémoire",
                     "ok": _pip(ep2)})
            return
    print(f"[pharmacie: boot] LA PHARMACIE ÉPUISÉE au mal « {mal} » — tous "
          "les barreaux pip vécus et échoués ; le seul qui reste est "
          "L'IMAGE MÊME, à l'UI (le fail-closed la nommera, jamais muet)")


def _ouvrir_la_pharmacie():
    """LA PHARMACIE S'OUVRE AU PREMIER LANCEMENT (la cellule 8) — le journal
    vit à SORTIES, né à la cellule 4 : LA LOI DU NOTEBOOK (la 2ter court
    AVANT le juge) interdit de lire la mémoire à la 2ter même ; elle se lit
    QUAND le chemin existe, JUSTE AVANT le premier fils (le pré-posage
    précède toujours le premier lancement) ; au FILS : jamais (le noyau
    l'a lue, les cures sont déjà posées)."""
    if _LA_PHARMACIE_OUVERTE["fait"] or not PHARMACIE_MEMOIRE:
        return
    if os.environ.get("COUVEUSE") == "1":
        return
    _LA_PHARMACIE_OUVERTE["fait"] = True
    _lire_la_mémoire()
    _préposer_la_cure_au_boot()


_LA_PHARMACIE_OUVERTE = {"fait": False}

# ============================ LA COUVEUSE (le fils supervisé) ================
# LE PRINCIPE (la v16, vécue au compute) : la boucle RL court en FILS — un
# python neuf qui rejoue les cellules 0→8 TELLES QUELLES, les sources VÉCUES
# de l'historique même du noyau (la cellule 0 au jeton-fichier, jamais au
# sélecteur). Le NOYAU devient L'HÔPITAL : il surveille le tuyau du fils —
# un abort natif PARLE AU TUYAU du fils : LA LIGNE DU MAL est CAPTÉE, mot
# pour mot ; et au décès : LE DIAGNOSTIC, LA CURE QUE LE MAL NOMME, puis la
# RELANCE — le fils REPREND au point du pas sauvé (AU PLUS UN pas perdu :
# la loi du point à chaque pas). Au terme des essais : FAIL-CLOSED nommé.

_LIGNES_CELLULES = [
    ("cellule 0 — le Drive au jeton",
     "import json, os, pathlib, sys, threading, time"),
    ("cellule 1 — la route des pièces",
     "# LA ROUTE CORRIGÉE : l'URL API de Zenodo rend du JSON (BadZipFile) et le"),
    ("cellule 2 — l'environnement", "import os"),
    ("cellule 2bis — la santé du runtime",
     "import os, subprocess, sys, platform"),
    ("cellule 2ter — la pharmacie automatique",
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
                          "la v17 l'exige telle quelle")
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


def _drapeaux_d_aveu():
    "toutes les signatures de la pharmacopée, aplaties pour le tuyau"
    return [d for _, drapeaux, _ in _PHARMACOPEE for d in drapeaux]


def _courir_le_fils(bootstrap, chemin_cellules, essai):
    """LE TUYAU — chaque ligne du fils imprimée au notebook (le journal du
    run vit au notebook comme toujours) ; la mort PARLE AU TUYAU : LA
    LIGNE DU MAL capturée au premier drapeau d'aveu rencontré (l'abort
    natif comme l'exception), mot pour mot — ce que le noyau d'antan ne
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
    drapeaux = _drapeaux_d_aveu()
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
            if mal is None and any(d in ligne for d in drapeaux):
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


# ------------------------- LE DIAGNOSTIC, LE JUGEMENT, LA CURE ---------------

def _juger_les_cures(mal_nommé, code, socle):
    """LE JUGEMENT — les cures posées sans verdict sont lues au sort du
    lancement qui suit : le mal REVIENT → elles ÉCHOUÈRENT (jamais
    reposées : la mémoire les porte) ; le run VIT ou meurt d'un AUTRE mal
    → elles GUÉRIRENT — et le SOCLE du langement QUI PROUVA la guérison
    devient L'IMAGE QUI GUÉRIT (posée toute seule au dernier barreau des
    sessions à venir). La relance nue ne se juge pas (elle EST la relance)."""
    memoire = MEDECIN["memoire"]
    for c in MEDECIN["cures"]:
        if c.get("verdict") or c["cure"] == "la relance nue":
            continue
        c["verdict"] = ("échouée" if (code != 0 and c["mal"] == mal_nommé)
                        else "guérie")
        if c["verdict"] == "échouée":
            file_ = memoire["cures_echouees"].setdefault(c["mal"], [])
            if c["cure"] not in file_:
                file_.append(c["cure"])
        else:
            MEDECIN["socle_guéri"] = socle
            if not memoire.get("image_guérie"):
                memoire["image_guérie"] = _socle_en_épingles(socle)
        print(f"[pharmacie: jugement] « {c['cure']} » pour « {c['mal']} » : "
              f"{c['verdict']}")


def _poser_la_cure(mal_nommé, essai):
    """LA PHARMACIE — la cure QUE LE MAL NOMME, lue à sa famille ; la
    mémoire court : les barreaux ÉCHOUÉS ne se reposent JAMAIS, les posés
    de la session ne se répètent pas. Les familles transitoires n'ont que
    la relance nue (posable sans fin : la transience est leur nature) ;
    les familles déterministes montent l'escalier. Quand PLUS AUCUN
    barreau ne reste au mal : FAIL-CLOSED D'OFFICE — brûler les lancements
    qui restent ne dirait rien de neuf, le geste UI est NOMMÉ."""
    famille = _famille_de(mal_nommé)
    echouees = set(MEDECIN["memoire"]["cures_echouees"].get(mal_nommé, []))
    posées = {c["cure"] for c in MEDECIN["cures"] if c["mal"] == mal_nommé}
    if famille is _FAMILLES_TRANSITOIRES:
        print(f"[pharmacie] LE DIAGNOSTIC : « {mal_nommé} » — transitoire : "
              "SA médecine est la relance nue (le point du pas sauvé "
              "demeure) ; AUCUNE pip ne se pose pour lui")
        return "la relance nue"
    for barreau in famille:
        if barreau in echouees or barreau in posées:
            continue
        if barreau == "la relance nue":
            print(f"[pharmacie] LE DIAGNOSTIC : « {mal_nommé} » — la cure "
                  "posée : LA RELANCE NUE (un mal peut être transitoire : "
                  "un lancement l'éprouve ; le point du pas sauvé demeure)")
            MEDECIN["cures"].append(
                {"essai": essai, "mal": mal_nommé, "cure": barreau,
                 "geste": "relancer le fils", "ok": True})
            return barreau
        if barreau == "la cure triton":
            print(f"[pharmacie] LE DIAGNOSTIC : « {mal_nommé} » — la cure "
                  "posée : LA CURE TRITON (la racine nommée par la sonde B "
                  "d'antan)")
            MEDECIN["cures"].append(
                {"essai": essai, "mal": mal_nommé, "cure": barreau,
                 "geste": "pip install -U triton", "ok": _pip("-U", "triton")})
            return barreau
        if barreau == "les épingles du père":
            ep = _epingle("torch", "triton") or "triton"
            print(f"[pharmacie] LE DIAGNOSTIC : « {mal_nommé} » — la cure "
                  f"posée : LES ÉPINGLES DU PÈRE (pip install {ep} — la "
                  "version exacte que torch exige de triton : l'image peut "
                  "avoir dérivé de l'épingle)")
            MEDECIN["cures"].append(
                {"essai": essai, "mal": mal_nommé, "cure": barreau,
                 "geste": f"pip install {ep}", "ok": _pip(ep)})
            ep2 = _epingle("numba", "llvmlite")
            if ep2:
                print(f"[pharmacie] la sonde C couverte aussi — pip install "
                      f"{ep2} (l'épingle de numba)")
                MEDECIN["cures"].append(
                    {"essai": essai, "mal": mal_nommé, "cure": barreau,
                     "geste": f"pip install {ep2}", "ok": _pip(ep2)})
            return barreau
        if barreau == "l'image qui guérit":
            if CURE_PIN_IMAGE:
                print(f"[pharmacie] LE DIAGNOSTIC : « {mal_nommé} » — la "
                      "cure posée : L'IMAGE QUI GUÉRIT, À L'ÉPINGLE DU "
                      f"MAÎTRE : pip install {' '.join(CURE_PIN_IMAGE)}")
                MEDECIN["cures"].append(
                    {"essai": essai, "mal": mal_nommé, "cure": barreau,
                     "geste": "pip install " + " ".join(CURE_PIN_IMAGE),
                     "source": "l'épingle du maître",
                     "ok": _pip(*CURE_PIN_IMAGE)})
                return barreau
            if MEDECIN["memoire"].get("image_guérie"):
                épingles = MEDECIN["memoire"]["image_guérie"]
                print(f"[pharmacie] LE DIAGNOSTIC : « {mal_nommé} » — la "
                      "cure posée : L'IMAGE QUI GUÉRIT, TOUTE SEULE (la "
                      f"mémoire, {MEDECIN['memoire_source']}) : pip install "
                      f"{' '.join(épingles)}")
                MEDECIN["cures"].append(
                    {"essai": essai, "mal": mal_nommé, "cure": barreau,
                     "geste": "pip install " + " ".join(épingles),
                     "source": "la mémoire (le socle guéri)",
                     "ok": _pip(*épingles)})
                return barreau
            print(f"[pharmacie] LE DIAGNOSTIC : « {mal_nommé} » — le barreau « "
                  "l'image qui guérit » demeure SANS MUNITIONS (CURE_PIN_"
                  "IMAGE = None, aucune image guérie vécue) : RIEN ne se "
                  "pose — LA PHARMACIE EST ÉPUISÉE pour ce mal")
    raise RuntimeError(
        f"[pharmacie] FAIL-CLOSED — LA PHARMACIE ÉPUISÉE pour « {mal_nommé} » "
        f"au lancement {essai} : TOUS les barreaux pip vécus et échoués "
        + ("; ".join(f"« {b} »" for b in sorted(echouees)) or "aucun")
        + " ; LA LIGNE DU MAL : « "
        + (MEDECIN["ligne_du_mal"] or "muette — lire les journaux du serveur")
        + " ». LA RELANCE NUE EUT SON ESSAI — un mal déterministe ne pardonne "
          "pas le hasard : brûler les lancements qui restent ne dirait rien "
          "de neuf. LE GESTE QUI RESTE : L'IMAGE MÊME, à l'UI — Exécution → "
          "Modifier le type d'environnement (ou Redémarrer l'environnement "
          "d'exécution) puis TOUT REPRENDRE depuis la cellule 0 ; le point "
          "vit au Drive (reprise-rl/etat.pt), RIEN ne se perd.")


def _consigner():
    "LE JOURNAL DE LA PHARMACIE — lisible au bac comme au Drive (miroir)"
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
    fils : LA LIGNE DU MAL lue au tuyau, LE DIAGNOSTIC aux drapeaux d'aveu,
    LE JUGEMENT des cures posées, LA CURE QUE LE MAL NOMME (la mémoire
    court : les échouées ne se reposent jamais), la RELANCE — le fils
    reprend au point du pas sauvé (AU PLUS UN pas perdu) ; au terme des
    essais ou de la pharmacie épuisée : FAIL-CLOSED nommé (l'image à
    l'UI, le point au Drive, RIEN ne se perd). Chaque lancement consigne
    SON SOCLE : le socle du lancement qui vécut devient L'IMAGE QUI GUÉRIT."""
    _ouvrir_la_pharmacie()      # LA MÉMOIRE LUE ICI — SORTIES vit (cellule 4)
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
        socle = _état_du_socle()
        code, mal, queue_fin = _courir_le_fils(bootstrap, chemin_cellules, essai)
        mal_nommé = _diagnostiquer(mal, code, queue_fin)
        duree = round(time.time() - t0)
        MEDECIN["lancements"].append(
            {"essai": essai, "code": code, "ligne_du_mal": mal,
             "mal_nommé": mal_nommé, "duree_s": duree, "socle": socle,
             "queue": queue_fin[-8:]})
        if mal and MEDECIN["ligne_du_mal"] is None:
            MEDECIN["ligne_du_mal"] = mal
        if code != 0:
            MEDECIN["memoire"]["mal_dernier"] = mal_nommé
        else:
            MEDECIN["memoire"]["mal_dernier"] = None
        _juger_les_cures(mal_nommé, code, socle)
        if code == 0 and "socle_guéri" not in MEDECIN:
            MEDECIN["socle_guéri"] = socle
            if not MEDECIN["memoire"].get("image_guérie"):
                MEDECIN["memoire"]["image_guérie"] = _socle_en_épingles(socle)
        if code == 0:
            print(f"\n[couveuse] LE FILS ACHÈVE LE RUN — code 0 en {duree} s ; "
                  "L'IMAGE QUI GUÉRIT "
                  + ("· ".join(MEDECIN["memoire"]["image_guérie"])
                     if MEDECIN["memoire"]["image_guérie"]
                     else "consignée au journal (socle sans versions) — "
                          "rien à épingler")
                  + " ; le point final REPOSÉ au noyau suit (la cellule 6 "
                    "rejouée, les cellules 9→11 prêtes)")
            _consigner()
            return
        print(f"[couveuse] le lancement {essai} MOURUT (code {code}) du mal "
              f"« {mal_nommé} » en {duree} s")
        _consigner()
        if essai >= COUVEUSE_MAX_ESSAIS:
            raise RuntimeError(
                "[couveuse] FAIL-CLOSED — le fils mourut à chacun des "
                f"{COUVEUSE_MAX_ESSAIS} lancements ; LE MAL NOMMÉ : « "
                + (MEDECIN["lancements"][-1]["mal_nommé"] or "muet")
                + " » ; LA LIGNE DU MAL : « "
                + (MEDECIN["ligne_du_mal"]
                   or "muette — lire les journaux du serveur")
                + " » ; LES CURES POSÉES : "
                + (" ; ".join(f"{c['cure']} -> "
                              f"{c.get('verdict', 'ok' if c['ok'] else 'ÉCHEC')}"
                              for c in MEDECIN["cures"]) or "aucune")
                + ". LE GESTE QUI RESTE : L'IMAGE MÊME, à l'UI — Exécution "
                  "→ Modifier le type d'environnement (ou Redémarrer "
                  "l'environnement d'exécution) puis TOUT REPRENDRE depuis "
                  "la cellule 0 ; le point vit au Drive (reprise-rl/etat.pt), "
                  "RIEN ne se perd.")
        _poser_la_cure(mal_nommé, essai)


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
      f"({COUVEUSE_MAX_ESSAIS} lancements max, LA PHARMACIE : le diagnostic "
      "aux drapeaux d'aveu, la mémoire des cures au journal du miroir, "
      "l'image qui guérit posée toute seule) ; le chien de garde à "
      f"{COUVEUSE_SILENCE_S // 60} min de silence ; COUVEUSE_ACTIVEE = False "
      "la désactive (la v15 pure)")
