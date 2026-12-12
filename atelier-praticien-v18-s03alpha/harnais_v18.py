#!/usr/bin/env python3
"""S03-Alpha — LE HARNAIS v18 (l'épreuve du praticien et de la pharmacie).

LA MÉTHODE (le précédent vert : le harnais 6/6 de la v17, lui-même né du
3/3 de la v16) : des cellules FACTICES (les premières lignes de la v18
même, les clés de la couveuse) exécutées au noyau du harnis ; la 2ter v18
est LA SOURCE VÉRITABLE ; le garde de la cellule 8 est LE GARDE VÉRITABLE
de la v16 (byte pour byte) ; le fils meurt des maux factices tant que la
cure n'a pas été posée, puis achève le run.

SEPT SCÉNARIOS :
  1. LA MORT JIT VÉCUE : le fils meurt deux fois (abort LLVM), guérit à
     la cure triton, achève — le point reposé, SystemExit au bout.
  2. LE MAL TRANSITOIRE : le fils meurt d'un BadZipFile (code 1) — LE
     DIAGNOSTIC nomme le transitoire, AUCUNE pip ne se pose, la relance
     nue guérit.
  3. LA MÉMOIRE v16 LUE + LE MAL DÉTERMINISTE : le journal vécu du maître
     semé au bac — la relance nue SAUTÉE (v18), FAIL-CLOSED D'OFFICE AU
     PREMIER lancement, AUCUNE pip, UN seul fils brûlé (la v17 en brûla
     deux).
  4. L'IMAGE QUI GUÉRIT : la mémoire porte l'image guérie — elle se pose
     TOUTE SEULE AU BOOT, le premier lancement achève le run.
  5. LA COUVEUSE DÉSACTIVÉE : COUVEUSE_ACTIVEE = False — la boucle court
     au noyau même (la v15 pure), AUCUN lancement.
  6. LE CHIEN DE GARDE : le fils MUET tué deux fois (code -9), remplacé,
     achevé — le diagnostic LE FILS MUET, AUCUNE pip.
  7. LE PRATICIEN (le dépôt RÉEL au bac — le gym du Colab même, sha256
     recoupé) : LA FIDÉLITÉ (la verte 5.0 au travers, le REFUS 0.0 au
     travers, bit pour bit) ; LA MORT VÉCUE (la notation VERTE mutée d'UNE
     ligne tueuse — l'épisode d'antan reproduit : le gym nu MEURT, le
     praticien DÉFUSE — le refus rendu, le mot consigné, le praticien
     ressuscité, la verte ENCORE 5.0) ; LA BATTERIE (les formes qui
     tuent l'assembleur, DÉFUSÉES) ; LE SUICIDE (le mécanisme prouvé) ;
     LES MOTS D'ANTAN REJOUÉS (aucun ne tue le run) ; LE REPOS ET LE
     RÉVEIL (la résurrection paresseuse).
"""
import hashlib
import json
import os
import pathlib
import shutil
import sys
import tempfile
import traceback

RACINE = pathlib.Path("/home/z/my-project")
DOSSIER_V18 = RACINE / "scripts" / "v18"
DOSSIER_V16 = RACINE / "depot-git" / "atelier-couveuse-v16-s03alpha"
NOM_V18 = "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-praticien-v18.ipynb"
sys.path.insert(0, str(DOSSIER_V18 / "stubs"))

src_2ter = (DOSSIER_V18 / "cellule_2ter.py").read_text(encoding="utf-8")
garde_8 = (DOSSIER_V16 / "garde_cellule_8.py").read_text(encoding="utf-8") \
    .rstrip("\n")      # LA GARDE VÉRITABLE v16 — byte pour byte

LA_LIGNE_DU_MAL = "LLVM ERROR: Cannot encode high byte register in REX-prefixed instruction"
LE_MAL_JIT = "LE MAL JIT (LLVM)"
LE_MAL_TRANSITOIRE = "LE MAL TRANSITOIRE (la pièce, le réseau)"
LE_FILS_MUET = "LE FILS MUET (la garde)"


def monter_scenario(racine, mode):
    """LES CELLULES FACTICES — les premières lignes de la v18 même (les
    clés de la couveuse) ; le corps porte le MINIMUM vécu au noyau ; le
    MODE gouverne la boucle factice (le mal qu'elle meurt) — il vit au
    cwd du scénario (la boucle le lit RELATIF, le fils comme le noyau)."""
    sorties = racine / "sorties"
    sorties.mkdir(parents=True, exist_ok=True)
    abs_sorties = str(sorties)
    c = {}
    c["cellule 0"] = (
        "import json, os, pathlib, sys, threading, time\n"
        "JETON_DRIVE = \"UPLOAD\"\n"
        "_SOURCE_JETON = None\n"
        "print(\"[jeton-factice] aucun jeton — la voie v6 factice\")\n")
    c["cellule 1"] = (
        "# LA ROUTE CORRIGÉE : l'URL API de Zenodo rend du JSON (BadZipFile) et le\n"
        f"REPO = pathlib.Path({str(racine / 'depot')!r})\n"
        "print(\"[route-factice] le dépôt factice vivant\")\n")
    c["cellule 2"] = (
        "import os\n"
        "MODE = \"SMOKE\"\n"
        "GRAINE = 20261206\n"
        "print(\"[graine-factice] 20261206 — MODE SMOKE factice\")\n")
    c["cellule 2 (vieille)"] = c["cellule 2"] + (
        "# UNE VIEILLE EXÉCUTION — la DERNIÈRE doit gagner\n")
    c["cellule 2bis"] = (
        "import os, subprocess, sys, platform\n"
        "def sonde(nom, code, timeout=300):\n"
        "    print(f\"[santé-factice:{nom}] VERT\")\n"
        "    return True\n"
        "_V = _A = _D = _B = _C = True\n"
        "print(\"[santé-factice] les sondes vertes\")\n")
    c["cellule 2ter"] = src_2ter
    c["cellule 3"] = (
        "import json, re\n"
        "CANARI = \"TRIADE-CANARI-factice\"\n"
        "DS = REPO / \"dataset-factice\"\n"
        "print(\"[canari-factice] la phrase localisée\")\n")
    c["cellule 4"] = (
        "import hashlib, json, os\n"
        "import pathlib\n"
        f"SORTIES = pathlib.Path({abs_sorties!r})\n"
        "def drive_pousser_si_actif(relatif):\n"
        "    return True\n"
        "print(f\"[sorties-factice] {{SORTIES}}\")\n")
    c["cellule 5"] = (
        "import hashlib, json, sys\n"
        "print(\"[gym-factice] la chaîne factice opérationnelle\")\n")
    c["cellule 6"] = (
        "import torch\n"
        "class _ModeleFactice:\n"
        "    def parameters(self):\n"
        "        return []\n"
        "model = _ModeleFactice()\n"
        "MODELE = \"Qwen2.5-factice\"\n"
        "CHOIX_DEPART = \"base nue factice\"\n"
        "print(\"[modèle-factice] le modèle factice bâti\")\n")
    c["cellule 7"] = (
        "import gc, random, statistics, time\n"
        "def poser_quartet_rng(e):\n"
        "    assert set(e) == {\"cpu\", \"python\", \"numpy\"}\n"
        "print(\"[grille-factice] les outils de passe posés\")\n")

    # LA CELLULE 8 : la garde VÉRITABLE v16 + la boucle factice aux maux
    boucle_factice = (
        "import json as _jm, os as _om, sys as _sm, pathlib as _pm, time as _tm\n"
        "_c = _pm.Path('COMPTEUR-BOUCLE')\n"
        "_n = int(_c.read_text()) if _c.exists() else 0\n"
        "_c.write_text(str(_n + 1))\n"
        "_mode = _pm.Path('MODE-BOUCLE').read_text().strip()\n"
        "if _mode == 'muet' and _n + 1 <= 2:\n"
        "    print('[RL-factice] le fils entre dans le silence…', flush=True)\n"
        "    _tm.sleep(30)\n"
        "if _mode == 'transitoire' and _n + 1 == 1:\n"
        "    print('Traceback (most recent call last):', flush=True)\n"
        "    print('  File \"tirer_la_piece.py\", line 88, in tirer', flush=True)\n"
        "    raise RuntimeError('zipfile.BadZipFile: File is not a zip file')\n"
        "if _mode == 'jit' and not _pm.Path('CURE-TRITON-MOCK').exists():\n"
        f"    print({LA_LIGNE_DU_MAL!r}, flush=True)\n"
        "    print('[RL-factice] le pas mourut — abort natif factice', flush=True)\n"
        "    _om.abort()\n"
        "if _mode == 'jit-image' and not _pm.Path('CURE-IMAGE-MOCK').exists():\n"
        f"    print({LA_LIGNE_DU_MAL!r}, flush=True)\n"
        "    print('[RL-factice] le pas mourut — abort natif factice', flush=True)\n"
        "    _om.abort()\n"
        "_rep = SORTIES / \"reprise-rl\"\n"
        "_rep.mkdir(parents=True, exist_ok=True)\n"
        "(_rep / \"etat.pt\").write_text(_jm.dumps({\n"
        "    \"version\": 7, \"pas_fait\": 2, \"t_cumule\": 12.5,\n"
        "    \"lora\": \"LORA_FACTICE\", \"opt\": {\"etat\": \"factice\"},\n"
        "    \"journal\": [{\"pas\": 1}, {\"pas\": 2}], \"quarantaine\": [],\n"
        "    \"rng\": {\"cpu\": \"R\", \"python\": \"P\", \"numpy\": \"N\"}}),\n"
        "    encoding=\"utf-8\")\n"
        "print('[RL-factice] la boucle close — le point du pas 2 sauvé', flush=True)\n")
    c["cellule 8"] = garde_8 + "\n" + boucle_factice
    return c


def boot_noyau(c, pip_mock=None):
    """le noyau du harnis : les cellules 0→7 vécues, l'historique In bâti
    (avec le bruit et la vieille exécution — la DERNIÈRE doit gagner) ;
    LA PIP FACTICE injectée AVANT la 2ter (la pharmacie la lit au boot)."""
    ns = {"__name__": "__harnais__"}
    In = ["", "2 + 2", c["cellule 0"], c["cellule 1"], c["cellule 2 (vieille)"],
          c["cellule 2bis"], c["cellule 3"], c["cellule 4"], c["cellule 5"],
          c["cellule 2"], c["cellule 2ter"], c["cellule 6"], c["cellule 7"],
          "print(\"[bruit] une cellule manuelle du maître\")", c["cellule 8"]]
    for nom in ("cellule 0", "cellule 1", "cellule 2", "cellule 2bis",
                "cellule 2ter", "cellule 3", "cellule 4", "cellule 5",
                "cellule 6", "cellule 7"):
        if nom == "cellule 2ter" and pip_mock is not None:
            ns["_pip"] = pip_mock      # AVANT la 2ter : la pharmacie lira la
        exec(compile(c[nom], f"<{nom}>", "exec"), ns)  # pip factice au boot
    ns["In"] = In
    return ns


def _mock_pip(*args):
    "LA CURE FACTICE — le geste consigné au journal du bac, le marqueur posé"
    with pathlib.Path("PIP-LOG").open("a", encoding="utf-8") as f:
        f.write(" ".join(args) + "\n")
    if "-U" in args and "triton" in args:
        pathlib.Path("CURE-TRITON-MOCK").write_text(
            "cure: " + " ".join(args), encoding="utf-8")
    if any("==" in a for a in args):
        pathlib.Path("CURE-IMAGE-MOCK").write_text(
            "image: " + " ".join(args), encoding="utf-8")
    print(f"[médecin-factice] pip install {' '.join(args)} — LE MARQUEUR POSÉ")
    return True


def _semer_journal_v16(racine):
    """LE JOURNAL VÉCU DU MAÎTRE (la forme v16 ancienne) — quatre fils
    tombés de la même ligne à ~292 s, les cures triton/épingle posées
    aux essais 2-3, le fail-closed au 4e (10:49:17)."""
    j = {"cures": [
            {"essai": 2, "cure": "pip install -U triton", "ok": True},
            {"essai": 3, "cure": "pip install triton==3.1.0 (l'épingle du père)",
             "ok": True},
            {"essai": 3,
             "cure": "pip install llvmlite==0.44.0 (l'épingle de numba)",
             "ok": True}],
         "lancements": [
            {"essai": e, "code": -6, "ligne_du_mal": LA_LIGNE_DU_MAL,
             "duree_s": 292 + e, "queue": [LA_LIGNE_DU_MAL]}
            for e in (1, 2, 3, 4)],
         "ligne_du_mal": LA_LIGNE_DU_MAL,
         "instant": "2026-12-12 10:49:17"}
    (racine / "sorties").mkdir(parents=True, exist_ok=True)
    (racine / "sorties" / "journal-couveuse.json").write_text(
        json.dumps(j, ensure_ascii=False, indent=1), encoding="utf-8")


def _semer_journal_image_guérie(racine):
    """LE JOURNAL v17 d'une session guérie — la mémoire porte L'IMAGE QUI
    GUÉRIT (le socle d'un run qui vécut)."""
    j = {"cures": [{"essai": "boot", "mal": LE_MAL_JIT,
                    "cure": "l'image qui guérit",
                    "geste": "pip install triton==3.2.0 llvmlite==0.43.0 "
                             "numba==0.60.0",
                    "source": "la mémoire (le socle guéri)", "ok": True}],
         "lancements": [
            {"essai": 1, "code": 0, "ligne_du_mal": None, "mal_nommé": None,
             "duree_s": 124_000, "socle": None, "queue": []}],
         "ligne_du_mal": None,
         "memoire": {"cures_echouees": {LE_MAL_JIT: ["la cure triton",
                                                     "les épingles du père"]},
                     "image_guérie": ["triton==3.2.0", "llvmlite==0.43.0",
                                      "numba==0.60.0"],
                     "mal_dernier": LE_MAL_JIT},
         "memoire_source": "locale"}
    (racine / "sorties").mkdir(parents=True, exist_ok=True)
    (racine / "sorties" / "journal-couveuse.json").write_text(
        json.dumps(j, ensure_ascii=False, indent=1), encoding="utf-8")


def _coulisse(prefixe, mode):
    racine = pathlib.Path(tempfile.mkdtemp(prefix=prefixe))
    doss = racine / "coulisse"
    doss.mkdir()
    os.chdir(doss)
    pathlib.Path("MODE-BOUCLE").write_text(mode, encoding="utf-8")
    return racine


def _exécuter_la_cellule_8(c, ns):
    exec(compile(c["cellule 8"], "<cellule 8>", "exec"), ns)


def scenario_1_la_mort_jit_vécue(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 1 — LA MORT JIT VÉCUE : diagnostic, cure triton, guérison")
    print("=" * 74)
    racine = _coulisse("harnais-v18-s1-", "jit")
    ns = boot_noyau(monter_scenario(racine, "jit"), pip_mock=_mock_pip)
    try:
        _exécuter_la_cellule_8(c, ns)
        return False, "AUCUN SystemExit — la garde n'arrêta pas la cellule"
    except SystemExit:
        pass
    except Exception:
        return False, traceback.format_exc()
    M = ns["MEDECIN"]
    codes = [l["code"] for l in M["lancements"]]
    assert codes == [-6, -6, 0], f"les codes de lancement : {codes}"
    mals = [l["mal_nommé"] for l in M["lancements"]]
    assert mals == [LE_MAL_JIT, LE_MAL_JIT, None], f"les maux : {mals}"
    assert M["ligne_du_mal"] == LA_LIGNE_DU_MAL, f"la ligne du mal : {M['ligne_du_mal']!r}"
    poses = [(x["cure"], x["essai"], x.get("verdict")) for x in M["cures"]]
    assert ("la relance nue", 1, None) in poses, f"les cures : {poses}"
    cure_triton = [x for x in M["cures"] if x["cure"] == "la cure triton"]
    assert len(cure_triton) == 1 and cure_triton[0]["ok"] \
        and cure_triton[0]["verdict"] == "guérie", f"les cures : {poses}"
    assert not M["memoire"]["cures_echouees"], \
        f"aucune échouée : {M['memoire']['cures_echouees']}"
    assert M["memoire"]["mal_dernier"] is None, "le run achevé : plus de mal en attente"
    assert "socle_guéri" in M and "image_guérie" in M["memoire"], "le socle guéri consigné"
    assert ns["K"] == 4 and ns["LR"] == 2e-5 and ns["BETA_DPO"] == 0.1, "la loi dévie"
    assert ns["PAS"] == 2 and ns["SAUVEGARDE_TOUS"] == 1, "SMOKE : PAS=2 attendu"
    assert ns["REPRISE"] == ns["SORTIES"] / "reprise-rl", "REPRISE dévie"
    assert ns["depart"] == 2 and ns["T_CUMULE"] == 12.5, "le point mal reposé"
    assert ns["journal"] == [{"pas": 1}, {"pas": 2}], "le journal mal reposé"
    assert hasattr(ns["model"], "parameters"), "le modèle non reposé"
    assert hasattr(ns["opt"], "load_state_dict"), "l'optimiseur non reposé"
    j = json.loads((ns["SORTIES"] / "journal-couveuse.json").read_text(encoding="utf-8"))
    assert len(j["lancements"]) == 3, "le journal de couveuse incomplet"
    assert all("socle" in l and "mal_nommé" in l for l in j["lancements"]), \
        "le socle ou le mal nommé manquent au journal"
    cellules_json = json.loads(pathlib.Path("couveuse/cellules.json")
                               .read_text(encoding="utf-8"))
    src0 = dict(cellules_json)["cellule 0 — le Drive au jeton"]
    assert 'JETON_DRIVE = None' in src0 and '"UPLOAD"' not in src0, \
        "la cellule 0 du fils mal patchée"
    noms = [nom for nom, _ in cellules_json]
    assert len(noms) == 11 and len(set(noms)) == 11, f"les cellules du fils : {noms}"
    poses_pip = pathlib.Path("PIP-LOG").read_text(encoding="utf-8").splitlines()
    assert poses_pip == ["-U triton"], f"les pips : {poses_pip}"
    return True, (f"{codes} ; le mal nommé « {LE_MAL_JIT} » à chaque mort ; "
                  "la cure triton posée à l'essai 2, JUGÉE GUÉRIE ; le socle "
                  "guéri consigné ; le point reposé au noyau")


def scenario_2_le_mal_transitoire(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 2 — LE MAL TRANSITOIRE : BadZipFile, AUCUNE pip, la relance guérit")
    print("=" * 74)
    racine = _coulisse("harnais-v18-s2-", "transitoire")
    ns = boot_noyau(monter_scenario(racine, "transitoire"), pip_mock=_mock_pip)
    try:
        _exécuter_la_cellule_8(c, ns)
        return False, "AUCUN SystemExit"
    except SystemExit:
        pass
    except Exception:
        return False, traceback.format_exc()
    M = ns["MEDECIN"]
    codes = [l["code"] for l in M["lancements"]]
    assert codes == [1, 0], f"les codes : {codes}"
    mals = [l["mal_nommé"] for l in M["lancements"]]
    assert mals == [LE_MAL_TRANSITOIRE, None], f"les maux : {mals}"
    assert all(x["cure"] == "la relance nue" for x in M["cures"]), \
        f"AUCUNE pip pour le transitoire : {M['cures']}"
    assert not pathlib.Path("PIP-LOG").exists(), "une pip se posa pour un mal transitoire"
    assert "socle_guéri" in M, "le socle du run achevé consigné"
    assert ns["depart"] == 2, "le point mal reposé"
    return True, (f"{codes} ; le diagnostic « {LE_MAL_TRANSITOIRE} » — la "
                  "relance nue SEULE posée, le 2e lancement acheva le run")


def scenario_3_la_mémoire_v16_lue(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 3 — LA MÉMOIRE v16 LUE : LE MAL DÉTERMINISTE — UN SEUL fils brûlé")
    print("=" * 74)
    racine = _coulisse("harnais-v18-s3-", "jit")
    _semer_journal_v16(racine)
    ns = boot_noyau(monter_scenario(racine, "jit"), pip_mock=_mock_pip)
    échec = None
    try:
        _exécuter_la_cellule_8(c, ns)
        échec = "AUCUN FAIL-CLOSED — la pharmacie épuisée devait tomber"
    except RuntimeError as e:
        échec = str(e)
    except Exception:
        return False, traceback.format_exc()
    M = ns["MEDECIN"]
    assert "PHARMACIE ÉPUISÉE" in échec, f"le fail-closed : {échec[:200]}"
    assert "L'IMAGE MÊME" in échec and LE_MAL_JIT in échec, "le geste UI nommé"
    codes = [l["code"] for l in M["lancements"]]
    # (v18) LA RELANCE NUE SAUTÉE : le mal d'antan DÉTERMINISTE (des cures
    # échouées à sa mémoire) — UN SEUL lancement brûlé (la v17 en brûla deux)
    assert codes == [-6], f"UN SEUL lancement : {codes} (la relance nue sautée)"
    échouées = M["memoire"]["cures_echouees"].get(LE_MAL_JIT, [])
    assert {"la cure triton", "les épingles du père"} <= set(échouées), \
        f"la mémoire dérivée : {M['memoire']}"
    assert M["memoire"]["mal_dernier"] == LE_MAL_JIT, "le mal du dernier décès"
    assert not M["cures"], f"AUCUNE cure posée (l'escalier épuisé d'office) : {M['cures']}"
    assert not pathlib.Path("PIP-LOG").exists(), "une pip se posa malgré la mémoire"
    j = json.loads((ns["SORTIES"] / "journal-couveuse.json").read_text(encoding="utf-8"))
    assert len(j["lancements"]) == 1 and "memoire" in j, "le journal consigné avec la mémoire"
    return True, ("la mémoire DÉRIVÉE du journal v16 (triton + épingles "
                  "ÉCHOUÉES, le mal dernier JIT) ; LA RELANCE NUE SAUTÉE "
                  "(le mal d'antan déterministe — v18) ; UN SEUL lancement "
                  "[-6] ; AUCUNE pip ; FAIL-CLOSED D'OFFICE nommant "
                  "l'image à l'UI — la v17 en eût brûlé deux")


def scenario_4_l_image_qui_guérie(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 4 — L'IMAGE QUI GUÉRIT : posée TOUTE SEULE au boot, run achevé")
    print("=" * 74)
    racine = _coulisse("harnais-v18-s4-", "jit-image")
    _semer_journal_image_guérie(racine)
    ns = boot_noyau(monter_scenario(racine, "jit-image"), pip_mock=_mock_pip)
    try:
        _exécuter_la_cellule_8(c, ns)
        return False, "AUCUN SystemExit"
    except SystemExit:
        pass
    except Exception:
        return False, traceback.format_exc()
    M = ns["MEDECIN"]
    codes = [l["code"] for l in M["lancements"]]
    assert codes == [0], f"UN SEUL lancement, guéri d'office : {codes}"
    boot = [x for x in M["cures"] if x["essai"] == "boot"]
    assert len(boot) == 1 and boot[0]["cure"] == "l'image qui guérit" \
        and boot[0]["source"] == "la mémoire (le socle guéri)" \
        and boot[0]["verdict"] == "guérie", f"la cure de boot : {boot}"
    poses = pathlib.Path("PIP-LOG").read_text(encoding="utf-8").splitlines()
    assert poses == ["triton==3.2.0 llvmlite==0.43.0 numba==0.60.0"], \
        f"l'image posée d'office : {poses}"
    assert M["memoire"]["image_guérie"] == ["triton==3.2.0", "llvmlite==0.43.0",
                                            "numba==0.60.0"], \
        "l'image guérie PRÉSERVÉE (jamais écrasée par un socle sans versions)"
    assert "socle_guéri" in M, "le socle du run achevé consigné"
    assert ns["depart"] == 2, "le point mal reposé"
    j = json.loads((ns["SORTIES"] / "journal-couveuse.json").read_text(encoding="utf-8"))
    assert j["memoire"]["image_guérie"], "la chaîne de la mémoire portée au journal"
    return True, ("l'image qui guérit lue à la mémoire et POSÉE D'OFFICE AU "
                  "BOOT (pip install triton==3.2.0 llvmlite==0.43.0 "
                  "numba==0.60.0) ; le PREMIER lancement achève le run [0]")


def scenario_5_la_couveuse_désactivée(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 5 — LA COUVEUSE DÉSACTIVÉE : la boucle au noyau même (v15 pure)")
    print("=" * 74)
    racine = _coulisse("harnais-v18-s5-", "jit")
    c5 = monter_scenario(racine, "jit")
    ns = boot_noyau(c5, pip_mock=_mock_pip)
    ns["COUVEUSE_ACTIVEE"] = False
    pathlib.Path("CURE-TRITON-MOCK").write_text("déjà guéri", encoding="utf-8")
    try:
        _exécuter_la_cellule_8(c5, ns)
    except SystemExit:
        return False, "SystemExit inattendu — la couveuse désactivée doit courir"
    except Exception:
        return False, traceback.format_exc()
    assert not ns["MEDECIN"]["lancements"], "aucun lancement attendu"
    assert (ns["SORTIES"] / "reprise-rl" / "etat.pt").exists(), \
        "la boucle factice n'a pas couru au noyau"
    return True, "la boucle courut au noyau même, AUCUN lancement"


def scenario_6_le_chien_de_garde(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 6 — LE CHIEN DE GARDE : le fils muet tué, remplacé, achevé")
    print("=" * 74)
    racine = _coulisse("harnais-v18-s6-", "muet")
    ns = boot_noyau(monter_scenario(racine, "muet"), pip_mock=_mock_pip)
    ns["COUVEUSE_SILENCE_S"] = 1
    ns["_COUVEUSE_TICK_S"] = 0.3
    try:
        _exécuter_la_cellule_8(c, ns)
        return False, "AUCUN SystemExit"
    except SystemExit:
        pass
    except Exception:
        return False, traceback.format_exc()
    M = ns["MEDECIN"]
    codes = [l["code"] for l in M["lancements"]]
    assert codes == [-9, -9, 0], f"les codes : {codes} (le chien de garde attendu)"
    mals = [l["mal_nommé"] for l in M["lancements"]]
    assert mals == [LE_FILS_MUET, LE_FILS_MUET, None], f"les maux : {mals}"
    assert M["ligne_du_mal"] is None, "aucune ligne du mal : le fils fut muet"
    assert all(x["cure"] == "la relance nue" for x in M["cures"]), \
        f"AUCUNE pip pour le fils muet : {M['cures']}"
    assert not pathlib.Path("PIP-LOG").exists(), "une pip se posa pour un fils muet"
    assert all(l["duree_s"] < 20 for l in M["lancements"]), "trop lent — le garde dort"
    return True, (f"{codes} — le fils muet TUÉ deux fois puis remplacé ; le "
                  "diagnostic « LE FILS MUET (la garde) » ; AUCUNE pip")


def scenario_7_le_praticien(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 7 — LE PRATICIEN : le dépôt RÉEL, la mort d'antan DÉFUSÉE")
    print("=" * 74)
    racine = _coulisse("harnais-v18-s7-", "jit")
    depot = pathlib.Path("/home/z/my-project/depot")
    assert (depot / "atelier-gym-3x9cf4e5d" / "triade_gym.py").exists(), \
        "LE DÉPÔT RÉEL ABSENT au bac — le cloner éparse avant le harnais"
    sha = hashlib.sha256(
        (depot / "atelier-gym-3x9cf4e5d" / "triade_gym.py").read_bytes()
    ).hexdigest()
    assert sha.startswith("8871070bfbec66e3"), \
        f"le gym du bac a dérivé du gym du Colab : {sha[:16]}…"
    sorties = racine / "sorties"
    sorties.mkdir(parents=True, exist_ok=True)
    ns = {"__name__": "__harnais_praticien__", "REPO": depot, "SORTIES": sorties,
          "_A": True, "_B": True, "_C": True, "_D": True,
          "sonde": lambda nom, code, timeout=300: True,
          "miroir_actif": lambda: False,
          "drive_pousser_si_actif": lambda r: True,
          "drive_tirer": lambda r: False}
    exec(compile(src_2ter, "<cellule 2ter v18>", "exec"), ns)

    # LA CELLULE 5 VÉRITABLE (le geste même du notebook v18) : le gym RÉEL
    # importé, le pansement posé — l'épisode d'antan rejoué au travers
    sys.path.insert(0, str(depot / "atelier-gym-3x9cf4e5d"))
    import triade_gym
    train_lignes = [json.loads(l) for l in
                    (depot / "atelier-corpus-2i7iy3xmg/dataset/train.jsonl")
                    .read_text(encoding="utf-8").splitlines() if l.strip()]
    la_verte = next(t for t in train_lignes if t.get("verdict") == "VERT")
    r_nu = triade_gym.episode(la_verte["bloc"], la_verte["reponse"])
    assert r_nu["recompense_totale"] == 5.0, \
        "le gym nu du bac n'est pas vert — l'écart nommé (le dépôt ?)"
    triade_gym.episode = ns["_pansement_episode"](triade_gym.episode)

    # 1. LA FIDÉLITÉ : la verte → 5.0 AU TRAVERS ; le REFUS → 0.0 AU TRAVERS
    r = triade_gym.episode(la_verte["bloc"], la_verte["reponse"])
    assert r["recompense_totale"] == 5.0, f"le praticien déforme le VERT : {r}"
    r2 = triade_gym.episode(la_verte["bloc"],
                            "cmp qword ptr [rax], qword ptr [rbx]")
    assert r2["recompense_totale"] == 0.0, f"le praticien déforme le REFUS : {r2}"

    # 2. LA MORT D'ANTAN DÉFUSÉE : la notation VERTE mutée d'UNE ligne
    #    tueuse (l'épisode réel qui tua les fils au Colab) — le praticien
    #    meurt, LE REFUS rendu, le mot consigné, le praticien ressuscité
    lignes = la_verte["reponse"].rstrip("\n").split("\n")
    indices = [i for i, l in enumerate(lignes)
               if l.strip() and not l.strip().endswith(":")]
    for tueuse in ("movzx r8d, ah", "mov ah, dil", "cmp ah, bpl"):
        mutés = list(lignes)
        mutés[indices[-1]] = tueuse
        rm = triade_gym.episode(la_verte["bloc"], "\n".join(mutés))
        assert rm["recompense_totale"] == 1.0, f"le refus attendu : {rm}"
        assert rm["niveaux"]["syntaxe"]["vert"] is True, "la syntaxe vécut"
        assert rm["niveaux"]["expansion"]["vert"] is False, "l'expansion ROUGE"
        assert "FORME-INENCODABLE" in rm["niveaux"]["expansion"]["refus"]

    # 3. LA RÉSURRECTION PROUVÉE : la verte ENCORE → 5.0 (le ressuscité
    #    juge à l'identique)
    r3 = triade_gym.episode(la_verte["bloc"], la_verte["reponse"])
    assert r3["recompense_totale"] == 5.0

    # 4. LE MOT DU MAL CONSIGNÉ au miroir (les notations, la ligne du mal)
    mots = [json.loads(l) for l in
            (sorties / "mots-du-mal.jsonl").read_text(encoding="utf-8")
            .splitlines() if l.strip()]
    assert len(mots) == 3 and all(m.get("logique") for m in mots), \
        f"les mots consignés : {len(mots)}"
    assert ns["_PRATICIEN"]["morts"] >= 3, "les morts du praticien"

    # 5. L'ÉPREUVE DE LA CELLULE 5 : LA BATTERIE (les formes tueuses
    #    DÉFUSÉES), LE SUICIDE (le mécanisme), LES MOTS D'ANTAN REJOUÉS
    morts_avant = ns["_PRATICIEN"]["morts"]
    ns["_épreuve_de_la_batterie"](triade_gym.episode)
    assert ns["_PRATICIEN"]["morts"] > morts_avant, \
        "l'épreuve ne vécut aucune mort (la batterie + le suicide attendus)"
    assert len([l for l in
                (sorties / "mots-du-mal.jsonl").read_text(encoding="utf-8")
                .splitlines() if l.strip()]) == 3, \
        "l'épreuve ne consigne RIEN (la batterie se re-vit, jamais consignée)"

    # 6. LE REPOS ET LE RÉVEIL (la résurrection paresseuse de la cellule 5)
    ns["_praticien_reposer"]()
    assert ns["_PRATICIEN"]["proc"] is None, "le praticien reposé"
    r4 = triade_gym.episode(la_verte["bloc"], la_verte["reponse"])
    assert r4["recompense_totale"] == 5.0, "le praticien réveillé juge faux"
    ns["_praticien_reposer"]()
    return True, ("LA FIDÉLITÉ (5.0 et 0.0 AU TRAVERS, bit pour bit) ; "
                  "LA MORT D'ANTAN DÉFUSÉE — la notation VERTE mutée d'UNE "
                  "ligne (movzx r8d, ah / mov ah, dil / cmp ah, bpl : "
                  "l'épisode qui tua les fils au Colab) rend LE REFUS "
                  "« FORME-INENCODABLE » (1.0), le praticien mort-ressuscité "
                  "3 fois, LES MOTS consignés au miroir ; LA BATTERIE "
                  "défuse les formes tueuses ; LE SUICIDE prouve le "
                  "mécanisme ; LES MOTS D'ANTAN rejoués sans tuer ; le "
                  "praticien REPOSÉ-RÉVEILLÉ juge à l'identique")


if __name__ == "__main__":
    os.environ["PYTHONPATH"] = (str(DOSSIER_V18 / "stubs")
                                + os.pathsep + os.environ.get("PYTHONPATH", ""))
    # la v18 CONSTRUITE : les clés du harnais == les premières lignes du notebook
    nb = json.loads((RACINE / "download" / NOM_V18).read_text(encoding="utf-8"))
    premieres = ["".join(c["source"]).splitlines()[0].strip()
                 for c in nb["cells"] if c["cell_type"] == "code"]
    bouchees = [k for _, k in [(n, p) for n, p in
                               __import__("re").findall(
                                   r'\("(cellule [^"]+)",\n\s+"([^"]+)"\)',
                                   src_2ter)] if k not in premieres]
    assert not bouchees, f"des clés du harnais absentes du notebook : {bouchees}"
    # la garde du harnais == la cellule 8 du notebook (byte pour byte)
    c8 = "".join(nb["cells"][22]["source"])
    assert c8.startswith(garde_8 + "\n"), \
        "la cellule 8 du notebook ne porte pas la garde v16 en tête"
    # la cellule 5 du notebook : la loi v15 + LE PANSEMENT v18
    c5 = "".join(nb["cells"][16]["source"])
    assert c5.rstrip("\n").endswith(
        (DOSSIER_V18 / "cellule_5_suffixe.py").read_text(encoding="utf-8")
        .rstrip("\n")), "la cellule 5 du notebook ne porte pas le suffixe v18"

    c = monter_scenario(pathlib.Path("/tmp/v18-factice"), "jit")
    resultats = []
    for scenario in (scenario_1_la_mort_jit_vécue,
                     scenario_2_le_mal_transitoire,
                     scenario_3_la_mémoire_v16_lue,
                     scenario_4_l_image_qui_guérie,
                     scenario_5_la_couveuse_désactivée,
                     scenario_6_le_chien_de_garde,
                     scenario_7_le_praticien):
        try:
            ok, message = scenario(c)
        except Exception:
            ok, message = False, traceback.format_exc()
        resultats.append((scenario.__name__, ok, message))
        print(f"\n>>> {scenario.__name__} : {'VERT' if ok else 'ROUGE'} — {message}\n")

    print("=" * 74)
    for nom, ok, _ in resultats:
        print(f"{'VERT' if ok else 'ROUGE '} — {nom}")
    verts = sum(1 for _, ok, _ in resultats if ok)
    print(f"\nLE HARNAIS v18 : {verts}/{len(resultats)} scénarios VERTS"
          + (" — LE PRATICIEN ET LA PHARMACIE ÉPROUVÉS DE BOUT EN BOUT"
             if verts == 7 else " — ÉCHEC"))
    sys.exit(0 if verts == 7 else 1)
