#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""campagne_trois_bras.py — LE PILOTE DE LA CAMPAGNE TROIS-BRAS (bras S,
W32TROISIEMEBRAS, le prompt F de la vague 32). La campagne vit à sa session
propre au serving GLM vivant (le CLI z-ai du bac de record, glm-4-plus — le
même agent que les bras T/C d'antan) ; gcc -O2 -std=c11 -Wall -Wextra contre
le shim windows.h du labo.

CHAQUE appel au modèle PASSE PAR LA RIG (kit-trois-bras/rig_s.py) — le
journal naît de l'outil, zéro estimation (la garantie L6). Le pilote ne
touche JAMAIS le modèle directement.

LES STOP RULES D207 (bornées au code, jamais à l'humeur) :
  - ≤ 12 appels par unité (le plafond — la réconciliation le vérifie) ;
  - ≤ 5 tours de correctifs par unité ;
  - la campagne s'ARRÊTE NOMMÉE si DEUX unités consécutives atteignent la
    stop rule sans vert.

Le verdict : vert = la pièce compile (gcc exit 0) ET le binaire de test
rend exit 0 avec la ligne « TOUS-LES-VECTEURS-VERTS ». L'échappé du bras S
est nommé À LA PIÈCE DU TEST (le juge D264 INACTIF par dessein).

Usage : python3 campagne_trois_bras.py [unité]   (sans argument : la
campagne entière à l'ordre stratifié du registre)
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = pathlib.Path("/home/z/my-project/work/triade-repo")
KIT = REPO / "atelier-w32troisiemebras" / "kit-trois-bras"
CAMPAGNE = REPO / "atelier-w32troisiemebras" / "campagne"
RIG = KIT / "rig_s.py"
JOURNAL = KIT / "journal-trois-bras-S.jsonl"
REGISTRE_UNITES = json.loads((KIT / "registre-unites.json").read_text(
    encoding="utf-8"))

PLAFOND_APPELS = 12
PLAFOND_CORRECTIFS = 5
GCC = ["gcc", "-O2", "-std=c11", "-Wall", "-Wextra"]

# le shim windows.h du labo baseline (la tradition), ÉTENDU aux prototypes
# STRICTS des listes IAT des contrats de la campagne (GetFileSizeEx,
# CloseHandle, WriteFile) — l'extension NOMMÉE au journal de campagne
SHIM_BASE = (REPO / "atelier-baseline-20261117/lab/shim/windows.h").read_text(
    encoding="utf-8")
SHIM_EXT = """
/* L'EXTENSION DE LA CAMPAGNE TROIS-BRAS (nommée) : les prototypes STRICTS
   des listes IAT des contrats loupe-01/loupe-17 (D161) absents du shim
   baseline — rien d'autre, la liste fermée */
BOOL GetFileSizeEx(HANDLE, LARGE_INTEGER*);
BOOL CloseHandle(HANDLE);
BOOL WriteFile(HANDLE, const void*, DWORD, DWORD*, void*);
"""

UNITES_CFG = {
    "loupe-13-recherche": {"piece": "loupe-13.c", "shim": False},
    "loupe-16-saisie": {"piece": "loupe-16.c", "shim": False},
    "loupe-05-sha256": {"piece": "loupe-05.c", "shim": True},
    "loupe-02-lire": {"piece": "loupe-02.c", "shim": True},
    "loupe-08-ligne": {"piece": "loupe-08.c", "shim": False},
    "loupe-01-ouvrir": {"piece": "loupe-01.c", "shim": True},
    "application": {"piece": "loupe-app.c", "shim": True},
}


def appels_unite(unite: str) -> int:
    if not JOURNAL.exists():
        return 0
    n = 0
    for line in JOURNAL.read_text(encoding="utf-8").splitlines():
        if line.strip():
            d = json.loads(line)
            if d["unite"] == unite:
                n += 1
    return n


def correctifs_unite(unite: str) -> int:
    if not JOURNAL.exists():
        return 0
    n = 0
    for line in JOURNAL.read_text(encoding="utf-8").splitlines():
        if line.strip():
            d = json.loads(line)
            if d["unite"] == unite and d["phase"] == "correctif":
                n += 1
    return n


def rig(phase: str, unite: str, prompt: str, dossier: pathlib.Path,
        nom: str) -> str:
    """L'UNIQUE chemin vers le modèle : la rig. Le budget VÉRIFIÉ AVANT."""
    if appels_unite(unite) >= PLAFOND_APPELS:
        raise SystemExit(f"[stop-rule] {unite} : le plafond de "
                         f"{PLAFOND_APPELS} appels atteint — la règle, "
                         "jamais l'humeur")
    pf = dossier / "prompts" / f"{nom}.txt"
    pf.parent.mkdir(parents=True, exist_ok=True)
    pf.write_text(prompt, encoding="utf-8")
    rep = subprocess.run(
        [sys.executable, str(RIG), "--phase", phase, "--unite", unite,
         "--prompt-fichier", str(pf)],
        capture_output=True, text=True, timeout=900)
    if rep.returncode != 0:
        raise SystemExit(f"APPEL-ROUGE à la rig ({phase}/{unite}) : "
                         f"{rep.stderr[-400:]}")
    (dossier / "prompts" / f"{nom}.reponse.txt").write_text(
        rep.stdout, encoding="utf-8")
    return rep.stdout


def extraire_c(texte: str):
    """Le bloc de code C le plus long de la réponse (le fichier rendu)."""
    blocs = re.findall(r"```(?:c|C)?\s*\n(.*?)```", texte, re.S)
    if not blocs:
        return None, None
    bloc = max(blocs, key=len)
    m = re.search(r"/\*\s*FICHIER\s*:\s*([\w.\-]+)\s*\*/", bloc[:400])
    return bloc, (m.group(1) if m else None)


def compiler_piece(dossier: pathlib.Path, piece: str, shim_dir: pathlib.Path):
    src = dossier / "source" / piece
    cmd = GCC + ["-c", str(src), "-o", str(dossier / "source" / "piece.o"),
                 "-I", str(shim_dir)]
    rep = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    (dossier / "sortie-gcc-piece.txt").write_text(
        "$ " + " ".join(cmd) + "\n" + rep.stdout + rep.stderr,
        encoding="utf-8")
    return rep.returncode, rep.stdout + rep.stderr


def compiler_test(dossier: pathlib.Path, test: str, shim_dir: pathlib.Path):
    src = dossier / "tests" / test
    cmd = GCC + [str(src), "-o", str(dossier / "tests" / "binaire-test"),
                 "-I", str(shim_dir)]
    rep = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    (dossier / "sortie-gcc-test.txt").write_text(
        "$ " + " ".join(cmd) + "\n" + rep.stdout + rep.stderr,
        encoding="utf-8")
    return rep.returncode, rep.stdout + rep.stderr


def courir_test(dossier: pathlib.Path):
    rep = subprocess.run([str(dossier / "tests" / "binaire-test")],
                         capture_output=True, text=True, timeout=240,
                         cwd=str(dossier / "tests"))
    (dossier / "sortie-tests.txt").write_text(
        rep.stdout + ("\n[stderr]\n" + rep.stderr if rep.stderr else "") +
        f"\n[code retour : {rep.returncode}]", encoding="utf-8")
    return rep.returncode, rep.stdout + rep.stderr


def contrat_de(unite: str) -> str:
    for u in REGISTRE_UNITES["unites"]:
        if u["id"] == unite:
            chemin = REPO / u["contrat"].split(" ")[0]
            return chemin.read_text(encoding="utf-8")
    raise SystemExit(f"unité inconnue : {unite}")


ENTETE = """Tu es l'agent du BRAS S (« workflow agent standard ») de la
campagne trois-bras W32TROISIEMEBRAS : le même agent que les bras T/C
d'antan, les MÊMES CONTRATS I, mais le workflow STANDARD — le source C haut
niveau + gcc + les tests, la boucle de correction libre — SANS gouvernance
TRIADE (pas de carte, pas de sceau, pas de juge). Tu écris du C lisible et
complet ; la qualité se prouve aux tests.

"""


def prompt_spec(unite, contrat):
    return ENTETE + f"""PHASE « spec » de l'unité {unite} — LA LECTURE
D'ABORD (la tradition d'antan : la spec lue avant tout code).

Lis le CONTRAT ci-dessous intégralement et rends TES NOTES D'AUTEUR :
1. l'intention reformulée en une phrase ;
2. les préconditions (P) et postconditions (Q) qui comptent ;
3. les invariants (I) ;
4. les échecs nommés (E) et leurs verdicts ;
5. les vecteurs de test (V) à armer plus tard.

AUCUN code dans cette réponse — des notes, en français, compactes
(≤ 40 lignes).

<CONTRAT>
{contrat}
</CONTRAT>"""


def prompt_source(unite, contrat, piece, avec_shim, shim):
    s = ""
    if avec_shim:
        s = f"""
<SHIM WINDOWS.H DU LABO (les types et prototypes STRICTS, la liste fermée
— inclus par #include "windows.h" ; les IMPLÉMENTATIONS ne sont PAS ici,
elles vivent au harnais de test ; compile : gcc -O2 -std=c11 -Wall -Wextra
-c pièce.c -I <dossier-du-shim>)>
{shim}
</SHIM>
"""
    return ENTETE + f"""PHASE « source-c » de l'unité {unite} — LA RÉDACTION
DU SOURCE HAUT NIVEAU.

Rédige le fichier {piece} : le C lisible, les fonctions claires, AUCUNE
contrainte de notation, AUCUN assembleur — le workflow standard. La
SÉMANTIQUE du contrat fait foi : les verdicts (rax = -3/-4/-5/-6…) deviennent
les valeurs de retour des fonctions ; les registres/offsets du contrat
décrivent la sémantique, PAS l'interface C — tu conçois l'interface C
publique toi-même (des fonctions nommées, une structure d'état si le
contrat en demande).{s}
Contraintes : gcc -O2 -std=c11 -Wall -Wextra SANS erreur ni avertissement ;
le C11 standard ; SOUS 300 lignes ; UN SEUL fichier complet et compilable
tel quel. Rends UNIQUEMENT le bloc de code ```c ... ``` — aucun texte
autour. La première ligne du bloc : /* FICHIER: {piece} */

<CONTRAT>
{contrat}
</CONTRAT>"""


def prompt_tests(unite, contrat, piece, test, avec_shim, source):
    sh = ""
    if avec_shim:
        sh = """
Fournis AUSSI dans le même fichier les SHIMS POSIX des fonctions Windows
appelées par la pièce (CreateFileW → open + flock, ReadFile → pread,
SetFilePointerEx → lseek, GetFileSizeEx → fstat, WriteFile → pwrite,
CloseHandle → close, GetLastError → errno traduit) — la tradition du harnais
d'antan : la pièce est incluse TELLE QUELLE, jamais touchée."""
    return ENTETE + f"""PHASE « tests-c » de l'unité {unite} — L'ÉCRITURE
DES TESTS : tu as déjà livré la pièce ci-dessous (ton code, l'interface est
la tienne) — écris SON harnais de test.

Écris le fichier {test} : un main() qui arme les VECTEURS du contrat —
V1 différentiel (un modèle de référence implémenté DANS le test, en C
standard, INDÉPENDANT de la pièce — jamais un appel à la pièce pour
fabriquer l'attendu), V2 doré (les cas de l'école du contrat), V3 rejet
(les verdicts d'échec E), V4/V5 falsification et scénario si le contrat
les porte. Les vecteurs V1 différentiels : au moins 1 000 cas aléatoires
à graine FIXE (srand(20261202)).{sh}
La pièce est incluse par #include "../source/{piece}" — TELLE QUELLE,
jamais recopiée ni modifiée.
Chaque vecteur affiche sa ligne « V1 : VERT » / « V1 : ROUGE : <cause> ».
La DERNIÈRE ligne : « TOUS-LES-VECTEURS-VERTS » si et seulement si tout
est vert ; return 0 seulement alors, return 1 sinon. SOUS 350 lignes.
Rends UNIQUEMENT le bloc ```c ... ``` — la première ligne : /* FICHIER: {test} */

<CONTRAT>
{contrat}
</CONTRAT>

<TA PIÈCE LIVRÉE (l'interface est la tienne)>
{source}
</TA PIÈCE LIVRÉE>"""


def prompt_correctif(unite, fichier_attendu, sortie, echec, contrat,
                      fichier_courant, autre_fichier=None):
    autre = ""
    if autre_fichier:
        autre = f"""
<L'AUTRE FICHIER (INTACT, pour l'interface — jamais à rendre)>
{autre_fichier[:6000]}
</L'AUTRE FICHIER>
"""
    return ENTETE + f"""PHASE « correctif » de l'unité {unite} — UN TOUR DE
CORRECTION (la boucle libre). Tu as déjà livré le fichier ci-dessous : il
échoue. Corrige-le en conservant L'INTERFACE et la SÉMANTIQUE DU CONTRAT —
ne réinvente rien, le plus petit changement qui répare.

L'échec AU COLLANT ({echec}) :

<SORTIE VERBATIM>
{sortie[:6000]}
</SORTIE>
{autre}
<LE CONTRAT (la sémantique fait foi)>
{contrat}
</LE CONTRAT>

<LE FICHIER FAUTIF TEL QUE LIVRÉ>
{fichier_courant}
</LE FICHIER FAUTIF>

Rends UNIQUEMENT le bloc ```c ... ``` du fichier fautif corrigé ENTIER —
jamais un diff, jamais un fragment — la première ligne :
/* FICHIER: {fichier_attendu} */"""


def prompt_revue(unite, contrat, source):
    return ENTETE + f"""PHASE « revue » de l'unité {unite} — LA REVUE
FINALE.

Relis ta pièce contre les INVARIANTS (I) du contrat, point par point :
cite chaque invariant, constate en une phrase comment le source le tient
(ou nomme l'écart). Conclus par la ligne « REVUE : CONFORME » ou
« REVUE : ÉCART : <nommé> ». Compact (≤ 25 lignes).

<CONTRAT>
{contrat}
</CONTRAT>

<TA PIÈCE LIVRÉE>
{source}
</TA PIÈCE LIVRÉE>"""


def mener_unite(unite: str) -> dict:
    cfg = UNITES_CFG[unite]
    dossier = CAMPAGNE / unite
    if dossier.exists():
        shutil.rmtree(dossier)
    (dossier / "source").mkdir(parents=True)
    (dossier / "tests").mkdir(parents=True)
    (dossier / "prompts").mkdir(parents=True)

    # le shim de l'unité (le labo baseline + l'extension nommée)
    shim_dir = dossier / "shim"
    shim_dir.mkdir()
    shim_txt = SHIM_BASE + (SHIM_EXT if cfg["shim"] else "")
    (shim_dir / "windows.h").write_text(shim_txt, encoding="utf-8")

    contrat = contrat_de(unite)
    piece, test = cfg["piece"], "test-" + cfg["piece"]
    piece_path = dossier / "source" / piece
    test_path = dossier / "tests" / test
    journal_unite = {"id": unite, "vert": False, "appels": 0,
                     "prompt_tokens": 0, "completion_tokens": 0,
                     "piece_test": None, "echappe_nomme": None,
                     "temps_s": 0.0, "stop_rule": None}

    def compte():
        j = journal_unite
        j["appels"] = appels_unite(unite)
        if JOURNAL.exists():
            for line in JOURNAL.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    d = json.loads(line)
                    if d["unite"] == unite:
                        j["prompt_tokens"] += 0  # recompté à la fin
        return j["appels"]

    print(f"\n=== {unite} (l'ordre stratifié, graine 20261202) ===")

    # 1 · la spec
    rig("spec", unite, prompt_spec(unite, contrat), dossier, "01-spec")
    (dossier / "spec.txt").write_text(
        (dossier / "prompts" / "01-spec.reponse.txt").read_text(
            encoding="utf-8"), encoding="utf-8")
    print(f"  spec : {appels_unite(unite)} appel(s)")

    # 2 · le source haut niveau
    rig("source-c", unite,
        prompt_source(unite, contrat, piece, cfg["shim"], shim_txt),
        dossier, "02-source-c")
    code, fic = extraire_c((dossier / "prompts" / "02-source-c.reponse.txt")
                           .read_text(encoding="utf-8"))
    if code is None:
        journal_unite["echappe_nomme"] = (
            "SOURCE-HORS-FORMAT : la réponse sans bloc de code — la pièce "
            "jamais née")
        return journal_unite
    piece_path.write_text(code, encoding="utf-8")

    # 3 · la boucle compile/correctif de la pièce
    rc, sortie = compiler_piece(dossier, piece, shim_dir)
    tours = 0
    while rc != 0:
        if correctifs_unite(unite) >= PLAFOND_CORRECTIFS or \
           compte() >= PLAFOND_APPELS:
            journal_unite["stop_rule"] = (
                "le plafond atteint à la compilation de la pièce — "
                f"{correctifs_unite(unite)} correctifs / "
                f"{compte()} appels")
            journal_unite["echappe_nomme"] = (
                "COMPILATION-ROUGE : " + "; ".join(
                    sortie.strip().splitlines()[-3:])[:300])
            return journal_unite
        tours += 1
        rig("correctif", unite,
            prompt_correctif(unite, piece, sortie,
                             f"la compilation gcc de {piece}", contrat,
                             piece_path.read_text(encoding="utf-8")),
            dossier, f"03-corr-piece-{tours}")
        code, fic = extraire_c(
            (dossier / "prompts" / f"03-corr-piece-{tours}.reponse.txt")
            .read_text(encoding="utf-8"))
        if code:
            cible = piece_path if (fic is None or fic == piece) else (
                test_path if fic == test else piece_path)
            cible.write_text(code, encoding="utf-8")
        rc, sortie = compiler_piece(dossier, piece, shim_dir)
    print(f"  pièce : compile PROPRE en {appels_unite(unite)} appel(s)")

    # 4 · les tests
    if compte() >= PLAFOND_APPELS:
        journal_unite["stop_rule"] = "le plafond atteint avant les tests"
        journal_unite["echappe_nomme"] = "BUDGET-ÉPUISÉ-SANS-TEST"
        return journal_unite
    rig("tests-c", unite, prompt_tests(unite, contrat, piece, test,
                                       cfg["shim"],
                                       piece_path.read_text(
                                           encoding="utf-8")),
        dossier, "04-tests-c")
    code, fic = extraire_c((dossier / "prompts" / "04-tests-c.reponse.txt")
                           .read_text(encoding="utf-8"))
    if code is None:
        journal_unite["echappe_nomme"] = (
            "TESTS-HORS-FORMAT : la réponse sans bloc de code — le harnais "
            "jamais né")
        return journal_unite
    test_path.write_text(code, encoding="utf-8")

    # 5 · la boucle compile/run/correctif du harnais
    rc_c, sortie_c = compiler_test(dossier, test, shim_dir)
    rc_r, sortie_r = 1, ""
    if rc_c == 0:
        rc_r, sortie_r = courir_test(dossier)
    tours = 0
    while rc_c != 0 or rc_r != 0:
        if correctifs_unite(unite) >= PLAFOND_CORRECTIFS or \
           compte() >= PLAFOND_APPELS:
            journal_unite["stop_rule"] = (
                "le plafond atteint au harnais — "
                f"{correctifs_unite(unite)} correctifs / {compte()} appels")
            fautif = ("la compilation du harnais" if rc_c != 0
                      else "l'exécution des tests")
            lignes = (sortie_c if rc_c != 0 else sortie_r).strip()
            journal_unite["echappe_nomme"] = (
                f"TESTS-ROUGES ({fautif}) : " + "; ".join(
                    [l for l in lignes.splitlines()
                     if "ROUGE" in l or "error" in l][:3])[:400])
            return journal_unite
        tours += 1
        fautif = test
        echec = ("la compilation gcc du harnais" if rc_c != 0
                 else "l'exécution du binaire de test")
        sortie = sortie_c if rc_c != 0 else sortie_r
        rig("correctif", unite,
            prompt_correctif(unite, fautif, sortie, echec, contrat,
                             test_path.read_text(encoding="utf-8"),
                             piece_path.read_text(encoding="utf-8")),
            dossier, f"05-corr-test-{tours}")
        code, fic = extraire_c(
            (dossier / "prompts" / f"05-corr-test-{tours}.reponse.txt")
            .read_text(encoding="utf-8"))
        if code:
            if fic == piece:
                piece_path.write_text(code, encoding="utf-8")
                rc2, _ = compiler_piece(dossier, piece, shim_dir)
                if rc2 != 0:
                    rc_c, sortie_c = 1, "la pièce corrigée ne compile plus"
                    continue
            elif fic is None or fic == test:
                test_path.write_text(code, encoding="utf-8")
        rc_c, sortie_c = compiler_test(dossier, test, shim_dir)
        if rc_c == 0:
            rc_r, sortie_r = courir_test(dossier)

    # les tests verts ?
    verts = "TOUS-LES-VECTEURS-VERTS" in sortie_r
    if not verts:
        rouges = [l for l in sortie_r.splitlines() if "ROUGE" in l]
        journal_unite["echappe_nomme"] = (
            "VECTEURS-ROUGES à la pièce du test : " +
            (" ; ".join(rouges[:3]) if rouges else
             "la ligne finale des verts absente")[:400])
    else:
        journal_unite["vert"] = True
        journal_unite["piece_test"] = (
            f"atelier-w32troisiemebras/campagne/{unite}/sortie-tests.txt "
            "— le harnais intégral VERT, la ligne finale des verts rendue")
    print(f"  harnais : {'VERT' if verts else 'ROUGE'} à "
          f"{appels_unite(unite)} appel(s)")

    # 6 · la revue finale (au budget restant)
    if compte() < PLAFOND_APPELS:
        rig("revue", unite,
            prompt_revue(unite, contrat, piece_path.read_text(
                encoding="utf-8")[:8000]), dossier, "06-revue")
        (dossier / "revue.txt").write_text(
            (dossier / "prompts" / "06-revue.reponse.txt").read_text(
                encoding="utf-8"), encoding="utf-8")
    else:
        journal_unite["stop_rule"] = (
            "le plafond atteint avant la revue — la revue omise à la règle")
    return journal_unite


def main():
    CAMPAGNE.mkdir(parents=True, exist_ok=True)
    ordre = [o["unite"] for o in REGISTRE_UNITES["ordre_stratifie"]]
    if len(sys.argv) > 1:
        ordre = [u for u in ordre if u in sys.argv[1:]]
    resultats = []
    consecutifs_stop = 0
    for unite in ordre:
        r = mener_unite(unite)
        resultats.append(r)
        if not r["vert"] and r.get("stop_rule"):
            consecutifs_stop += 1
            if consecutifs_stop >= 2:
                print("\n[stop-rule] DEUX unités consécutives à la règle "
                      "sans vert — LA CAMPAGNE S'ARRÊTE NOMMÉE (D207)")
                break
        else:
            consecutifs_stop = 0
    (CAMPAGNE / "deroulement.json").write_text(
        json.dumps(resultats, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n=== LE DÉROULEMENT ===")
    for r in resultats:
        print(f"  {r['id']:20s} {'VERT' if r['vert'] else 'ROUGE'} "
              f"· {r.get('echappe_nomme') or r.get('piece_test','')[:60]}")


if __name__ == "__main__":
    main()
