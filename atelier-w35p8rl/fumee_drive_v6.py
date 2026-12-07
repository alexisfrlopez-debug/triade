#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA FUMÉE AU BAC DE LA CELLULE 4 v6 — le Drive monté d'office (le 07/12).

L'épreuve v6 (epreuve_reprise_v6.py) éprouve la CELLULE 8 (la boucle, le
point à chaque pas) ; LA CELLULE 4 — le montage du Drive D'OFFICE + le
choix des sorties — vit SA fumée propre ici, AUX TROIS BRANCHES :
  A. HORS COLAB (le bac même : « google.colab » n'existe pas) — le repli
     d'antan vit, JAMAIS une exception ;
  B. COLAB QUI MONTE (un google.colab FACTICE dont drive.mount CRÉE le
     MyDrive) — le Drive est pris D'OFFICE, les sorties AU DRIVE, le
     message « AU DRIVE MONTÉ D'OFFICE (v6) » ;
  C. COLAB QUI REFUSE (drive.mount LÈVE — l'autorisation refusée) — le
     repli /content vit (Colab le porte), le message « ÉPHÉMÈRES ».

LA PIÈCE JOUÉE : le code de la cellule 4 EXTRAIT DU NOTEBOOK v6 LUI-MÊME
(jamais retapé) — du commentaire LE REMÈDE v6 au print des sorties inclus.
L'ÉCART DU BAC NOMMÉ : la racine du bac est EN LECTURE SEULE (/content
n'y vit jamais) — les branches B et C jouent donc au RENVOI DE CHEMINS
(/content → un dossier temporaire du bac), le code TEL QUEL, seules les
adresses traduites. Usage : python3 fumee_drive_v6.py
"""
import json
import pathlib
import shutil
import sys
import tempfile
import types

ICI = pathlib.Path(__file__).resolve().parent
NB = ICI / "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v6.ipynb"

# LA PIÈCE : la cellule 4 code, EXTRAITE du notebook (index 8)
cells = json.loads(NB.read_text(encoding="utf-8"))["cells"]
src = "".join(cells[8]["source"])

# le tronçon éprouvé : du commentaire LE REMÈDE v6 au print des sorties
# inclus — le code TEL QUEL, jamais retapé
debut = src.index("# LE REMÈDE v6")
fin = src.index('EMPREINTES_AVANT = ')
troncon = src[debut:fin]

TMP = pathlib.Path(tempfile.mkdtemp(prefix="fumee-colab-"))
REPO = ICI.parent            # le dépôt (comme la cellule 1 le pose)
verdicts = []


class P:
    """LE RENVOI : « /content/… » vit au TMP du bac — le code de la
    cellule ne change JAMAIS, seules les adresses sont traduites."""

    def __init__(self, p):
        self._p = pathlib.Path(str(p).replace("/content", str(TMP), 1))

    def __truediv__(self, autre):
        return P(str(self._p) + "/" + str(autre))

    def is_dir(self):
        return self._p.is_dir()

    def mkdir(self, **k):
        self._p.mkdir(**k)

    def __eq__(self, autre):
        return isinstance(autre, P) and self._p == autre._p

    def __str__(self):
        s = str(self._p)
        return s.replace(str(TMP), "/content", 1) if s.startswith(str(TMP)) else s

    def __repr__(self):
        return repr(str(self))


FAKE_PL = types.SimpleNamespace(Path=P)
FAKE_OS = types.SimpleNamespace(path=types.SimpleNamespace(
    isdir=lambda p: P(str(p)).is_dir()))


def fumee(nom, attendus, attendu_sorties, pl=pathlib, osmod=__import__("os")):
    "exécute le tronçon TEL QUEL dans un bac aux globals préparés"
    captures = []
    g = {"pathlib": pl, "os": osmod, "REPO": REPO,
         "print": lambda *a, **k: captures.append(" ".join(str(x) for x in a))}
    try:
        exec(compile(troncon, f"<cellule-4-v6/{nom}>", "exec"), g)
    except Exception as e:
        verdicts.append((nom, False, f"l'exception {type(e).__name__} : {e}"))
        return
    sorties, message = g["SORTIES"], captures[-1]
    ok = (all(m in message for m in attendus) and str(sorties) == attendu_sorties
          and sorties.is_dir())
    verdicts.append((nom, ok, f"{sorties} — {message}"))


def purger_colab_factice():
    """ôte le google.colab factice du bac des modules (l'import de la
    cellule doit le trouver NEUF à chaque branche)."""
    for m in [k for k in list(sys.modules) if k.startswith("google")]:
        del sys.modules[m]


# ---- A. HORS COLAB (le bac même : aucun google.colab) --------------------
purger_colab_factice()
TMP_DRIVE = TMP / "drive"
shutil.rmtree(TMP_DRIVE, ignore_errors=True)
fumee("A hors-Colab", ["ÉPHÉMÈRES"], str(REPO.parent / "sorties-rl-v1"))

# ---- B. COLAB QUI MONTE (un google.colab factice) ------------------------
purger_colab_factice()
gcolab = types.ModuleType("google.colab")
gdrive = types.ModuleType("google.colab.drive")
MONTEURS = []


def fake_mount(point):
    P(str(point) + "/MyDrive").mkdir(parents=True, exist_ok=True)
    MONTEURS.append(point)


gdrive.mount = fake_mount
gcolab.drive = gdrive
sys.modules["google"] = types.ModuleType("google")
sys.modules["google.colab"] = gcolab
sys.modules["google.colab.drive"] = gdrive
shutil.rmtree(TMP_DRIVE, ignore_errors=True)
fumee("B Colab-qui-monte", ["AU DRIVE MONTÉ D'OFFICE", "sorties-rl-v1"],
      "/content/drive/MyDrive/sorties-rl-v1", pl=FAKE_PL, osmod=FAKE_OS)
b_ok_extra = (MONTEURS == ["/content/drive"])

# ---- C. COLAB QUI REFUSE (drive.mount lève — autorisation refusée) -------
purger_colab_factice()


def fake_mount_refus(point):
    raise RuntimeError("Operation not allowed")


gdrive.mount = fake_mount_refus
sys.modules["google"] = types.ModuleType("google")
sys.modules["google.colab"] = gcolab
sys.modules["google.colab.drive"] = gdrive
shutil.rmtree(TMP_DRIVE, ignore_errors=True)
fumee("C Colab-qui-refuse", ["ÉPHÉMÈRES"], "/content/sorties-rl-v1",
      pl=FAKE_PL, osmod=FAKE_OS)

# ---- le verdict -----------------------------------------------------------
print("LA FUMÉE DE LA CELLULE 4 v6 (le code extrait du notebook même, au "
      "renvoi /content → bac) :")
tous = True
for nom, ok, detail in verdicts:
    print(f"  {'VERT' if ok else 'ROUGE'} — {nom} : {detail}")
    tous = tous and ok
print(f"  {'VERT' if b_ok_extra else 'ROUGE'} — B extra : drive.mount APPELÉ au "
          f"point /content/drive ({MONTEURS})")
tous = tous and b_ok_extra
shutil.rmtree(TMP, ignore_errors=True)
print(f"\n[fumée v6] {'LES QUATRE VERTS' if tous else 'AU MOINS UN ROUGE'}")
sys.exit(0 if tous else 1)
