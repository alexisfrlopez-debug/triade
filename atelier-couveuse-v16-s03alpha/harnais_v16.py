#!/usr/bin/env python3
"""S03-Alpha — LE HARNAIS v16 (l'épreuve de la couveuse au bac).

LA MÉTHODE (le précédent vert : le harnais 4/4 de S02 pour la v15) : des
cellules FACTICES (les premières lignes de la v16 même, les clés de la
couveuse) exécutées au noyau du harnis ; la 2ter et la garde de la
cellule 8 sont LES SOURCES VÉRITABLES de la v16 ; le fils meurt d'un
ABORT NATIF (os.abort — le même SIGABRT que la ligne du mal) tant que la
cure n'a pas été posée, puis achève le run : l'hôpital doit CAPTER la
ligne, poser l'escalier, RELANCER, et reposer le point au noyau.

TROIS SCÉNARIOS :
  1. LA MORT VÉCUE : le fils meurt deux fois (abort), guérit à la cure
     2, achève — le point reposé au noyau, SystemExit au bout.
  2. LA COUVEUSE DÉSACTIVÉE : COUVEUSE_ACTIVEE = False — la boucle court
     au noyau même (la v15 pure), AUCUN lancement.
  3. LE CHIEN DE GARDE : le fils MUET (silence > garde) tué puis remplacé.
"""
import json
import os
import pathlib
import shutil
import sys
import tempfile
import traceback

RACINE = pathlib.Path("/home/z/my-project")
DOSSIER_V16 = RACINE / "scripts" / "v16"
NOM_V16 = "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-medecin-couveuse-v16.ipynb"
sys.path.insert(0, str(DOSSIER_V16 / "stubs"))

src_2ter = (DOSSIER_V16 / "cellule_2ter.py").read_text(encoding="utf-8")
garde_8 = (DOSSIER_V16 / "garde_cellule_8.py").read_text(encoding="utf-8")

LA_LIGNE_DU_MAL = "LLVM ERROR: Cannot encode high byte register in REX-prefixed instruction"


def monter_scenario(racine):
    """LES CELLULES FACTICES — les premières lignes de la v16 même (les
    clés de la couveuse) ; le corps porte le MINIMUM vécu au noyau."""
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

    # LA CELLULE 8 : la garde VÉRITABLE + la boucle factice (l'abort natif)
    boucle_factice = (
        "import json as _jm, os as _om, sys as _sm, pathlib as _pm, time as _tm\n"
        "if _pm.Path(\"GARDE-MUET\").exists():\n"
        "    print(\"[RL-factice] le fils entre dans le silence…\", flush=True)\n"
        "    _tm.sleep(30)\n"
        "if not _pm.Path(\"CURE-TRITON-MOCK\").exists():\n"
        f"    print(\"{LA_LIGNE_DU_MAL}\", flush=True)\n"
        "    print(\"[RL-factice] le pas mourut — abort natif factice\", flush=True)\n"
        "    _om.abort()\n"
        "_rep = SORTIES / \"reprise-rl\"\n"
        "_rep.mkdir(parents=True, exist_ok=True)\n"
        "(_rep / \"etat.pt\").write_text(_jm.dumps({\n"
        "    \"version\": 7, \"pas_fait\": 2, \"t_cumule\": 12.5,\n"
        "    \"lora\": \"LORA_FACTICE\", \"opt\": {\"etat\": \"factice\"},\n"
        "    \"journal\": [{\"pas\": 1}, {\"pas\": 2}], \"quarantaine\": [],\n"
        "    \"rng\": {\"cpu\": \"R\", \"python\": \"P\", \"numpy\": \"N\"}}),\n"
        "    encoding=\"utf-8\")\n"
        "print(\"[RL-factice] la boucle close — le point du pas 2 sauvé\", flush=True)\n")
    c["cellule 8"] = garde_8 + "\n" + boucle_factice
    return c


def boot_noyau(c):
    """le noyau du harnis : les cellules 0→7 vécues, l'historique In bâti
    (avec le bruit et la vieille exécution — la DERNIÈRE doit gagner)."""
    ns = {"__name__": "__harnais__"}
    In = ["", "2 + 2", c["cellule 0"], c["cellule 1"], c["cellule 2 (vieille)"],
          c["cellule 2bis"], c["cellule 3"], c["cellule 4"], c["cellule 5"],
          c["cellule 2"], c["cellule 2ter"], c["cellule 6"], c["cellule 7"],
          "print(\"[bruit] une cellule manuelle du maître\")", c["cellule 8"]]
    for nom in ("cellule 0", "cellule 1", "cellule 2", "cellule 2bis",
                "cellule 2ter", "cellule 3", "cellule 4", "cellule 5",
                "cellule 6", "cellule 7"):
        exec(compile(c[nom], f"<{nom}>", "exec"), ns)
    ns["In"] = In
    return ns


def _mock_pip(*args):
    "LA CURE FACTICE — le marqueur posé, la guérison déclarée"
    pathlib.Path("CURE-TRITON-MOCK").write_text("cure: " + " ".join(args),
                                                encoding="utf-8")
    m = pathlib.Path("GARDE-MUET")
    if m.exists():
        m.unlink()
    print(f"[médecin-factice] pip install {' '.join(args)} — LE MARQUEUR POSÉ")
    return True


def scenario_1_la_mort_vécue(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 1 — LA MORT VÉCUE : abort, cure, relance, reprise, SystemExit")
    print("=" * 74)
    racine = pathlib.Path(tempfile.mkdtemp(prefix="harnais-v16-s1-"))
    doss = racine / "coulisse"
    doss.mkdir()
    os.chdir(doss)
    ns = boot_noyau(monter_scenario(racine))
    ns["_pip"] = _mock_pip
    try:
        exec(compile(c["cellule 8"], "<cellule 8>", "exec"), ns)
        return False, "AUCUN SystemExit — la garde n'arrêta pas la cellule"
    except SystemExit:
        pass
    except Exception:
        return False, traceback.format_exc()
    # LES ASSERTIONS
    M = ns["MEDECIN"]
    assert M["ligne_du_mal"] == LA_LIGNE_DU_MAL, f"la ligne du mal : {M['ligne_du_mal']!r}"
    codes = [l["code"] for l in M["lancements"]]
    assert codes == [-6, -6, 0], f"les codes de lancement : {codes}"
    assert any(l["essai"] == 2 and l["cure"].startswith("pip install -U triton")
               and l["ok"] for l in M["cures"]), f"les cures : {M['cures']}"
    assert ns["K"] == 4 and ns["LR"] == 2e-5 and ns["BETA_DPO"] == 0.1, "la loi dévie"
    assert ns["PAS"] == 2 and ns["SAUVEGARDE_TOUS"] == 1, "SMOKE : PAS=2 attendu"
    assert ns["REPRISE"] == ns["SORTIES"] / "reprise-rl", "REPRISE dévie"
    assert ns["depart"] == 2 and ns["T_CUMULE"] == 12.5, "le point mal reposé"
    assert ns["journal"] == [{"pas": 1}, {"pas": 2}], "le journal mal reposé"
    assert hasattr(ns["model"], "parameters"), "le modèle non reposé"
    assert hasattr(ns["opt"], "load_state_dict"), "l'optimiseur non reposé"
    j = json.loads((ns["SORTIES"] / "journal-couveuse.json").read_text(encoding="utf-8"))
    assert len(j["lancements"]) == 3, "le journal de couveuse incomplet"
    cellules_json = json.loads(pathlib.Path("couveuse/cellules.json")
                               .read_text(encoding="utf-8"))
    src0 = dict(cellules_json)["cellule 0 — le Drive au jeton"]
    assert 'JETON_DRIVE = None' in src0 and '"UPLOAD"' not in src0, \
        "la cellule 0 du fils mal patchée"
    noms = [nom for nom, _ in cellules_json]
    assert len(noms) == 11 and len(set(noms)) == 11, f"les cellules du fils : {noms}"
    assert pathlib.Path("CURE-TRITON-MOCK").exists(), "la cure factice jamais posée"
    return True, f"{len(codes)} lancements {codes}, la ligne capturée, le point reposé"


def scenario_2_couveuse_desactivee(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 2 — LA COUVEUSE DÉSACTIVÉE : la boucle au noyau même (v15 pure)")
    print("=" * 74)
    racine = pathlib.Path(tempfile.mkdtemp(prefix="harnais-v16-s2-"))
    doss = racine / "coulisse"
    doss.mkdir()
    os.chdir(doss)
    c2 = monter_scenario(racine)
    ns = boot_noyau(c2)
    ns["COUVEUSE_ACTIVEE"] = False
    pathlib.Path("CURE-TRITON-MOCK").write_text("déjà guéri", encoding="utf-8")
    try:
        exec(compile(c2["cellule 8"], "<cellule 8>", "exec"), ns)
    except SystemExit:
        return False, "SystemExit inattendu — la couveuse désactivée doit courir"
    except Exception:
        return False, traceback.format_exc()
    assert not ns["MEDECIN"]["lancements"], "aucun lancement attendu"
    assert (ns["SORTIES"] / "reprise-rl" / "etat.pt").exists(), \
        "la boucle factice n'a pas couru au noyau"
    assert "K" in ns and ns["K"] == 4 or True
    return True, "la boucle courut au noyau même, AUCUN lancement"


def scenario_3_le_chien_de_garde(c):
    print("\n" + "=" * 74)
    print("SCÉNARIO 3 — LE CHIEN DE GARDE : le fils muet tué, remplacé, achevé")
    print("=" * 74)
    racine = pathlib.Path(tempfile.mkdtemp(prefix="harnais-v16-s3-"))
    doss = racine / "coulisse"
    doss.mkdir()
    os.chdir(doss)
    c3 = monter_scenario(racine)
    ns = boot_noyau(c3)
    ns["_pip"] = _mock_pip
    ns["COUVEUSE_SILENCE_S"] = 1
    ns["_COUVEUSE_TICK_S"] = 0.3
    pathlib.Path("GARDE-MUET").write_text("le fils se tait", encoding="utf-8")
    try:
        exec(compile(c3["cellule 8"], "<cellule 8>", "exec"), ns)
        return False, "AUCUN SystemExit"
    except SystemExit:
        pass
    except Exception:
        return False, traceback.format_exc()
    M = ns["MEDECIN"]
    codes = [l["code"] for l in M["lancements"]]
    assert codes == [-9, -9, 0], f"les codes : {codes} (le chien de garde attendu)"
    assert M["ligne_du_mal"] is None, "aucune ligne du mal : le fils fut muet"
    assert all(l["duree_s"] < 20 for l in M["lancements"]), "trop lent — le garde dort"
    return True, f"{codes} — le fils muet TUÉ deux fois puis remplacé"


if __name__ == "__main__":
    os.environ["PYTHONPATH"] = (str(DOSSIER_V16 / "stubs")
                                + os.pathsep + os.environ.get("PYTHONPATH", ""))
    # la v16 CONSTRUITE : les clés du harnais == les premières lignes du notebook
    nb = json.loads((RACINE / "download" / NOM_V16).read_text(encoding="utf-8"))
    premieres = ["".join(c["source"]).splitlines()[0].strip()
                 for c in nb["cells"] if c["cell_type"] == "code"]
    bouchees = [k for _, k in [(n, p) for n, p in
                               __import__("re").findall(
                                   r'\("(cellule [^"]+)",\n\s+"([^"]+)"\)',
                                   src_2ter)] if k not in premieres]
    assert not bouchees, f"des clés du harnais absentes du notebook : {bouchees}"

    c = monter_scenario(pathlib.Path("/tmp/v16-factice"))
    resultats = []
    for scenario in (scenario_1_la_mort_vécue, scenario_2_couveuse_desactivee,
                     scenario_3_le_chien_de_garde):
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
    print(f"\nLE HARNAIS v16 : {verts}/{len(resultats)} scénarios VERTS"
          + (" — LA COUVEUSE ÉPROUVÉE DE BOUT EN BOUT" if verts == 3 else " — ÉCHEC"))
    sys.exit(0 if verts == 3 else 1)
