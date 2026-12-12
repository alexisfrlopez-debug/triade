#!/usr/bin/env python3
"""S03-Alpha — LE HARNAIS v19 (l'épreuve de la saignée et du mal OOM).

LA MÉTHODE (le précédent vert : le harnais 7/7 de la v18, lui-même né du
6/6 de la v17) : des cellules FACTICES (les premières lignes de la v19
même, les clés de la couveuse) exécutées au noyau du harnis ; la 2ter v19
est LA SOURCE VÉRITABLE ; le garde de la cellule 8 est LE GARDE VÉRITABLE
de la v16 (byte pour byte) ; le fils meurt des maux factices — le mal OOM
meurt TOUJOURS (le mur du pas 143) tant que la pharmacie ne fail-close pas.

LE TORCH FACTIF v19 : LE CUDA FACTIF — les tenseurs y vivent REGISTRÉS,
la mémoire allouée se lit (LA SAIGNÉE s'y éprouve : le noyau rendu à nu
rend les tenseurs vivants, le registre les voit mourir), LE RECENSEMENT
s'y nomme (un teneur vivant hors du tapis du noyau y demeure, nommé).

SEPT SCÉNARIOS :
  1. LA MORT OOM VÉCUE : le journal v18 RÉEL DU MAÎTRE semé (quatre fils
     tombés du même mur) ; le fils meurt d'OOME à chaque lancement — LA
     SAIGNÉE consignée au premier décès, JUGÉE ÉCHOUÉE au second,
     FAIL-CLOSED AU 2e LANCEMENT, LE GESTE NOMMÉ (un GPU plus gros,
     A100/L4) — JAMAIS QUATRE (la v18 en brûla quatre).
  2. LA SAIGNÉE À NU : les quatre noms d'antan + le Out + CHAQUE nom dont
     l'objet tient du CUDA (un __dict__, un dicôme, un défaut de fonction)
     — RENDUS ; la mémoire allouée tombe à 0 ; le plafond du fils lu ;
     le tapis non-CUDA INTACT (les réglages, la mémoire du médecin).
  3. LE RECENSEMENT : un teneur vivant HORS du tapis du noyau (au module
     factif même) — la saignée ne le rend pas, LE RECENSEMENT LE NOMME
     (forme, dtype, taille) — jamais muet.
  4. LE MAL TRANSITOIRE : BadZipFile (code 1) — LE DIAGNOSTIC nomme le
     transitoire, AUCUNE pip, la relance nue guérit.
  5. LA MÉMOIRE v16 LUE : le journal vécu du maître semé — la relance
     nue SAUTÉE (le mal d'antan déterministe), FAIL-CLOSED D'OFFICE AU
     PREMIER lancement, AUCUNE pip, UN seul fils brûlé.
  6. LE CHIEN DE GARDE : le fils MUET tué deux fois (code -9), remplacé,
     achevé — le diagnostic LE FILS MUET, AUCUNE pip.
  7. LA COUVEUSE DÉSACTIVÉE : COUVEUSE_ACTIVEE = False — la boucle court
     au noyau même (la v15 pure), AUCUN lancement.
"""
import hashlib
import io
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile
import traceback
from contextlib import redirect_stdout

RACINE = pathlib.Path("/home/z/my-project")
DOSSIER_V19 = RACINE / "scripts" / "v19"
GARDE_V16 = RACINE / "scripts" / "v16" / "garde_cellule_8.py"
NOM_V19 = "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-saignee-v19.ipynb"
sys.path.insert(0, str(DOSSIER_V19 / "stubs"))

src_2ter = (DOSSIER_V19 / "cellule_2ter.py").read_text(encoding="utf-8")
garde_8 = GARDE_V16.read_text(encoding="utf-8").rstrip("\n") \
    if GARDE_V16.exists() else \
    (RACINE / "depot-git" / "atelier-couveuse-v16-s03alpha" /
     "garde_cellule_8.py").read_text(encoding="utf-8").rstrip("\n")
      # LA GARDE VÉRITABLE v16 — byte pour byte

LA_LIGNE_DU_MAL_OOM = ("torch.OutOfMemoryError: CUDA out of memory. Tried to "
                       "allocate 352.00 MiB. GPU 0 has a total capacity of "
                       "14.56 GiB of which 319.81 MiB is free. Process 4614 "
                       "has 2.23 GiB memory in use.")
LA_LIGNE_DU_SOCLE = ("[RL/décès] le pas 143 meurt en OOM AVANT la paire "
                     "(le socle même) — alloué 10.20 Gio")
LA_LIGNE_DU_MAL = "LLVM ERROR: Cannot encode high byte register in REX-prefixed instruction"
LE_MAL_JIT = "LE MAL JIT (LLVM)"
LE_MAL_OOM = "LA MÉMOIRE ÉPUISÉE (OOM)"
LE_MAL_TRANSITOIRE = "LE MAL TRANSITOIRE (la pièce, le réseau)"
LE_FILS_MUET = "LE FILS MUET (la garde)"
LE_JOURNAL_V18_RÉEL = RACINE / "scripts" / "journal-couveuse-v18-réel.json"


def monter_scenario(racine, mode):
    """LES CELLULES FACTICES — les premières lignes de la v19 même (les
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
        "print(\"odèle-factice] le modèle factice bâti\")\n")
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
        "if _mode == 'oom':\n"
        f"    print({LA_LIGNE_DU_SOCLE!r}, flush=True)\n"
        "    print('Traceback (most recent call last):', flush=True)\n"
        f"    print({LA_LIGNE_DU_MAL_OOM!r}, flush=True)\n"
        "    raise RuntimeError('OOM factice — le mur du pas 143')\n"
        "if _mode == 'jit' and not _pm.Path('CURE-TRITON-MOCK').exists():\n"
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
    print(f"édecin-factice] pip install {' '.join(args)} — LE MARQUEUR POSÉ")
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


def _semer_journal_v18_réel(racine):
    """LE JOURNAL v18 RÉEL DU MAÎTRE (tiré du miroir du Drive — le 12/12 à
    15h) : QUATRE fils tombés du MÊME mal OOM au pas 143, la mémoire
    portant le mal dernier OOM et les cures JIT échouées d'antan."""
    j = json.loads(LE_JOURNAL_V18_RÉEL.read_text(encoding="utf-8"))
    (racine / "sorties").mkdir(parents=True, exist_ok=True)
    (racine / "sorties" / "journal-couveuse.json").write_text(
        json.dumps(j, ensure_ascii=False, indent=1), encoding="utf-8")
    return j


def _coulisse(prefixe, mode):
    racine = pathlib.Path(tempfile.mkdtemp(prefix=prefixe))
    doss = racine / "coulisse"
    doss.mkdir()
    os.chdir(doss)
    pathlib.Path("MODE-BOUCLE").write_text(mode, encoding="utf-8")
    return racine


def _exécuter_la_cellule_8(c, ns):
    exec(compile(c["cellule 8"], "<cellule 8>", "exec"), ns)


# ============================================================ LES SCÉNARIOS
def scenario_1_la_mort_oom_vécue(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 1 — LA MORT OOM VÉCUE : la saignée jugée, fail-closed AU 2e")
    print("=" * 74)
    racine = _coulisse("harnais-v19-s1-", "oom")
    _semer_journal_v18_réel(racine)
    ns = boot_noyau(monter_scenario(racine, "oom"), pip_mock=_mock_pip)
    échec = None
    try:
        _exécuter_la_cellule_8(c, ns)
        échec = "AUCUN FAIL-CLOSED — le mur du pas 143 devait l'imposer"
    except RuntimeError as e:
        échec = str(e)
    except Exception:
        return False, traceback.format_exc()
    M = ns["MEDECIN"]
    assert "PHARMACIE ÉPUISÉE" in échec, f"le fail-closed : {échec[:200]}"
    assert "GPU PLUS GROS" in échec and "A100" in échec, \
        f"le geste du maître nommé (un GPU plus gros) : {échec[-300:]}"
    codes = [l["code"] for l in M["lancements"]]
    # (v19) DEUX LANCEMENTS SEULS au mal OOM — la saignée JUGÉE au 2e, le
    # fail-closed tombe : la v18 en brûla QUATRE (~19 min chacune)
    assert codes == [1, 1], \
        f"DEUX lancements au mal OOM (jamais quatre) : {codes}"
    mals = [l["mal_nommé"] for l in M["lancements"]]
    assert mals == [LE_MAL_OOM, LE_MAL_OOM], f"les maux : {mals}"
    saignée = [x for x in M["cures"] if x["cure"] == "la saignée du noyau"]
    assert len(saignée) == 1 and saignée[0]["essai"] == 1 \
        and saignée[0]["verdict"] == "échouée", \
        f"LA SAIGNÉE consignée au 1er décès et JUGÉE ÉCHOUÉE au 2e : {M['cures']}"
    assert not pathlib.Path("PIP-LOG").exists(), "une pip se posa pour le mal OOM"
    j = json.loads((ns["SORTIES"] / "journal-couveuse.json").read_text(
        encoding="utf-8"))
    assert len(j["lancements"]) == 2, "le journal consigna les deux lancements"
    assert j["memoire"]["mal_dernier"] == LE_MAL_OOM, "le mal dernier porté"
    assert "la saignée du noyau" in j["memoire"]["cures_echouees"].get(
        LE_MAL_OOM, []), "la saignée échouée PORTÉE À LA MÉMOIRE"
    compteur = int(pathlib.Path("COMPTEUR-BOUCLE").read_text())
    assert compteur == 2, f"le fils courut deux fois : {compteur}"
    return True, (f"{codes} — le journal v18 RÉEL semé (quatre morts d'antan "
                  "lues) ; LA SAIGNÉE consignée au 1er décès, JUGÉE ÉCHOUÉE "
                  "au 2e, FAIL-CLOSED AU 2e LANCEMENT, LE GESTE NOMMÉ (un "
                  "GPU plus gros à l'UI — A100/L4) ; AUCUNE pip ; jamais "
                  "quatre")


def scenario_2_la_saignée_à_nu(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 2 — LA SAIGNÉE À NU : tout objet CUDA du tapis rendu")
    print("=" * 74)
    racine = _coulisse("harnais-v19-s2-", "jit")
    ns = boot_noyau(monter_scenario(racine, "jit"), pip_mock=_mock_pip)
    t = ns["torch"]

    def _poser(clé, fabriqu):
        ns[clé] = fabriqu()

    _poser("corps", lambda: t.Tensor((256, 1024, 1024)))       # 0,50 Gio
    _poser("tete", lambda: t.Tensor((128, 1024, 1024)))        # 0,25 Gio
    _poser("opt", lambda: {"m": t.Tensor((64, 1024, 1024))})   # 0,125 Gio

    class _PorteCuda:                     # le __dict__ tient le tenseur
        pass

    def _porte():
        p = _PorteCuda()
        p.w = t.Tensor((256, 1024, 1024))  # 0,50 Gio
        return p

    ns["model"] = _porte()

    def _dicôme():
        return {"cache": [t.Tensor((64, 1024, 1024))]}         # 0,125 Gio

    _poser("cache_dicôme", _dicôme)
    _env_fn = {"__t": t, "__builtins__": __builtins__}
    exec("def _fn_tenant(x=__t.Tensor((16, 1024, 1024))):\n    return x",
         _env_fn)
    ns["fn_tenant"] = _env_fn["_fn_tenant"]                   # 0,03 Gio
    del _env_fn          # le local ne tiendra pas le tenseur au-delà de la saignée
    ns["Out"] = {7: t.Tensor((8, 1024, 1024))}                 # 0,016 Gio
    ns["MEDECIN_GARDE"] = {"clef": "valeur"}                   # non-CUDA : gardé
    avant = t.cuda.memory_allocated()
    attendu = (256 + 128 + 64 + 256 + 64 + 16 + 8) * 1024 * 1024 * 2
    assert abs(avant - attendu) < 2**10, f"l'avant : {avant} ≠ {attendu}"
    sortie = io.StringIO()
    with redirect_stdout(sortie):
        ns["_saigner_le_noyau"]()
    texte_sortie = sortie.getvalue()
    après = t.cuda.memory_allocated()
    assert après == 0, f"le noyau détient encore {après} octets"
    assert "LE NOYAU RENDU À NU" in texte_sortie, "la preuve imprimée"
    assert "plafond du fils" in texte_sortie, "le plafond lu au driver"
    assert "recensement" not in texte_sortie, "aucun recensement à nu"
    for n in ("model", "corps", "tete", "opt", "cache_dicôme", "fn_tenant"):
        assert ns[n] is None, f"« {n} » non rendu"
    assert ns["Out"] == {} and ns["MEDECIN_GARDE"] == {"clef": "valeur"}, \
        "le tapis non-CUDA demeure (le Out vidé, le reste gardé)"
    assert "model" in texte_sortie and "cache_dicôme" in texte_sortie \
        and "fn_tenant" in texte_sortie, \
        f"les noms rendus nommés : {texte_sortie}"
    return True, (f"{avant / 2**30:.2f} → 0,00 Gio — les quatre noms "
                  "d'antan + le Out + le dicôme + LE DÉFAUT DE FONCTION "
                  "rendus ; le tapis non-CUDA INTACT ; le plafond du fils "
                  "lu au driver")


def scenario_3_le_recensement(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 3 — LE RECENSEMENT : le teneur hors du tapis NOMMÉ (jamais muet)")
    print("=" * 74)
    racine = _coulisse("harnais-v19-s3-", "jit")
    ns = boot_noyau(monter_scenario(racine, "jit"), pip_mock=_mock_pip)
    t = ns["torch"]
    # LE TENEUR MYSTÈRE — vivant AU MODULE factif même : HORS du tapis du
    # noyau (ce que la marche des noms ne saignera jamais)
    t._cache_mystère = [t.Tensor((512, 1024, 1024))]            # 1,00 Gio
    try:
        sortie = io.StringIO()
        with redirect_stdout(sortie):
            ns["_saigner_le_noyau"]()
        texte_sortie = sortie.getvalue()
        après = t.cuda.memory_allocated()
        assert après >= 2**30, "le teneur mystère vit (hors du tapis)"
        assert "recensement" in texte_sortie, \
            f"LE RECENSEMENT devait nommer le teneur : {texte_sortie}"
        assert "512" in texte_sortie and "1024" in texte_sortie, \
            f"la forme du teneur nommée : {texte_sortie}"
        assert "Mio" in texte_sortie, "la taille nommée"
        return True, (f"le teneur mystère (1,00 Gio, hors du tapis) DEMEURE "
                      f"— LE RECENSEMENT LE NOMME : « {texte_sortie.strip().splitlines()[-1][:120]}… »")
    finally:
        del t._cache_mystère            # le bac rangé pour les scénarios qui suivent
        import gc as _gcn
        _gcn.collect()


def scenario_4_le_mal_transitoire(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 4 — LE MAL TRANSITOIRE : BadZipFile, AUCUNE pip, la relance guérit")
    print("=" * 74)
    racine = _coulisse("harnais-v19-s4-", "transitoire")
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


def scenario_5_la_mémoire_v16_lue(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 5 — LA MÉMOIRE v16 LUE : LE MAL JIT DÉTERMINISTE — UN SEUL fils")
    print("=" * 74)
    racine = _coulisse("harnais-v19-s5-", "jit")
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
    assert codes == [-6], f"UN SEUL lancement : {codes} (la relance nue sautée)"
    échouées = M["memoire"]["cures_echouees"].get(LE_MAL_JIT, [])
    assert {"la cure triton", "les épingles du père"} <= set(échouées), \
        f"la mémoire dérivée : {M['memoire']}"
    assert M["memoire"]["mal_dernier"] == LE_MAL_JIT, "le mal du dernier décès"
    assert not M["cures"], f"AUCUNE cure posée : {M['cures']}"
    assert not pathlib.Path("PIP-LOG").exists(), "une pip se posa malgré la mémoire"
    return True, ("la mémoire DÉRIVÉE du journal v16 ; LA RELANCE NUE SAUTÉE "
                  "(le mal d'antan déterministe) ; UN SEUL lancement [-6] ; "
                  "AUCUNE pip ; FAIL-CLOSED D'OFFICE nommant l'image à l'UI")


def scenario_6_le_chien_de_garde(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 6 — LE CHIEN DE GARDE : le fils muet tué, remplacé, achevé")
    print("=" * 74)
    racine = _coulisse("harnais-v19-s6-", "muet")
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
    return True, (f"{codes} — le fils muet TUÉ deux fois puis remplacé ; le "
                  "diagnostic « LE FILS MUET (la garde) » ; AUCUNE pip")


def scenario_7_la_couveuse_désactivée(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 7 — LA COUVEUSE DÉSACTIVÉE : la boucle au noyau même (v15 pure)")
    print("=" * 74)
    racine = _coulisse("harnais-v19-s7-", "jit")
    c7 = monter_scenario(racine, "jit")
    ns = boot_noyau(c7, pip_mock=_mock_pip)
    ns["COUVEUSE_ACTIVEE"] = False
    pathlib.Path("CURE-TRITON-MOCK").write_text("déjà guéri", encoding="utf-8")
    try:
        _exécuter_la_cellule_8(c7, ns)
    except SystemExit:
        return False, "SystemExit inattendu — la couveuse désactivée doit courir"
    except Exception:
        return False, traceback.format_exc()
    assert not ns["MEDECIN"]["lancements"], "aucun lancement attendu"
    assert (ns["SORTIES"] / "reprise-rl" / "etat.pt").exists(), \
        "la boucle factice n'a pas couru au noyau"
    return True, "la boucle courut au noyau même, AUCUN lancement"


if __name__ == "__main__":
    os.environ["PYTHONPATH"] = (str(DOSSIER_V19 / "stubs")
                                + os.pathsep + os.environ.get("PYTHONPATH", ""))
    # la v19 CONSTRUITE : les clés du harnais == les premières lignes du notebook
    nb = json.loads((RACINE / "download" / NOM_V19).read_text(encoding="utf-8"))
    premieres = ["".join(c["source"]).splitlines()[0].strip()
                 for c in nb["cells"] if c["cell_type"] == "code"]
    bouchees = [k for _, k in [(n, p) for n, p in
                               re.findall(r'\("(cellule [^"]+)",\n\s+"([^"]+)"\)',
                                          src_2ter)] if k not in premieres]
    assert not bouchees, f"des clés du harnais absentes du notebook : {bouchees}"
    # la garde du harnais == la cellule 8 du notebook (byte pour byte)
    c8 = "".join(nb["cells"][22]["source"])
    assert c8.startswith(garde_8 + "\n"), \
        "la cellule 8 du notebook ne porte pas la garde v16 en tête"
    # la cellule 5 du notebook : LE PRATICIEN v18 INTACT (byte pour byte)
    v18_nb = json.loads((RACINE / "depot-git" /
                         "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-praticien-v18.ipynb")
                        .read_text(encoding="utf-8"))
    assert "".join(nb["cells"][16]["source"]) \
        == "".join(v18_nb["cells"][16]["source"]), \
        "la cellule 5 du notebook n'est pas byte pour byte la v18"
    # la 2ter du notebook == LA SOURCE VÉRITABLE du harnais
    assert "".join(nb["cells"][10]["source"]).rstrip("\n") == src_2ter.rstrip("\n"), \
        "la 2ter du notebook n'est pas la source du harnais"

    c = monter_scenario(pathlib.Path("/tmp/v19-factice"), "oom")
    resultats = []
    for scenario in (scenario_1_la_mort_oom_vécue,
                     scenario_2_la_saignée_à_nu,
                     scenario_3_le_recensement,
                     scenario_4_le_mal_transitoire,
                     scenario_5_la_mémoire_v16_lue,
                     scenario_6_le_chien_de_garde,
                     scenario_7_la_couveuse_désactivée):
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
    print(f"\nLE HARNAIS v19 : {verts}/{len(resultats)} scénarios VERTS"
          + (" — LA SAIGNÉE ET LE MAL OOM ÉPROUVÉS DE BOUT EN BOUT"
             if verts == 7 else " — ÉCHEC"))
    sys.exit(0 if verts == 7 else 1)
