#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""recaler_kit_ceremonie.py — RECALE LE KIT v110 À LA CÉRÉMONIE SUIVANTE (S04-Gamma).

La voie de l'atelier (le précédent vert de la 552, la substitution contrôlée
par script : les noms changent, la logique demeure) :
  1. la liste RÉGÉNÉRÉE (l'état 589 — 111 sources, l'écart INATTENDU nommé :
     UNE SOURCE AJOUTÉE [PLAN-COORDINATION-CLOTURE.md, la 589] + REPRISE
     recalée, jamais habillé) copiée au kit (racine + a-emporter, byte-byte) ;
  2. l'EMPREINTE_ATTENDUE et les textes de vérité recalés dans le moteur,
     signer-ere.bat/.sh et les LISEZMOI (chaque substitution : exactement une
     occurrence, sinon REFUS nommé) ;
  3. le MANIFESTE-KIT.txt régénéré (les 14 pièces recalculées) ;
  4. le zip réassemblé (l'ordre exact des 17 entrées, l'heure du geste) ;
  5. les épreuves : extraction vierge + le moteur --constater sur
     l'extraction même + l'--autotest à la clé jetable + le --guide.

La clé d'ère RESSERT (D279, ac6be798…) — JAMAIS une neuve (D87/D183 : le
laboratoire ne signe jamais). L'exe RESIGNER-1CLIC.exe est BYTE-BYTE
inchangé (il ne porte pas l'empreinte : le moteur la porte)."""

import hashlib
import pathlib
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime, timezone

DEPOT = pathlib.Path("/home/z/my-project/depot")
ATELIER = DEPOT / "atelier-ceremonie-resignature-v110"
KIT = ATELIER / "kit"
ZIP = ATELIER / "TRIADE_kit_ceremonie_ere_ed25519_v110.zip"

# --- la nouvelle vérité (constatée au régénérateur, l'état 589) ---
NOUVELLE_EMPREINTE = "e3dc462eb4db5d2f35b89f15280dde419dbe36f38e6385bd698b9288c1b30060"
ANCIENNE_EMPREINTE = "4322ffca16cd67eb9eb6b896aacfd59419b6279daaeb1f4883881dc296122c36"  # la liste signée à la 555
NOUVELLE_REPRISE = "bc5166b773b19b400c885f8912baa74891f75396f17339266a64cbf1c12eced4"
ANCIENNE_REPRISE = "d2b0db6cb1e854e75a9615ab7318c28494eee923f3e1759d9f01cd82ea65362f"

REFUS = 2


def refus(nom, detail):
    print(f"[recalage] REFUS {nom} : {detail}")
    sys.exit(REFUS)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def substituer(chemin, paires):
    """Chaque paire (ancien, nouveau) doit apparaître EXACTEMENT une fois."""
    txt = chemin.read_text(encoding="utf-8")
    for ancien, nouveau in paires:
        n = txt.count(ancien)
        if n != 1:
            refus(f"substitution {chemin.name}",
                  f"{n} occurrence(s) de [{ancien[:60]}…] — il en faut exactement une")
        txt = txt.replace(ancien, nouveau, 1)
        print(f"  [substitué] {chemin.name} : [{ancien[:48]}…] -> [{nouveau[:48]}…]")
    chemin.write_text(txt, encoding="utf-8")


# ============================================================================
# 1. LA LISTE RÉGÉNÉRÉE -> AU KIT (racine + a-emporter, byte-byte)
# ============================================================================
def copier_liste():
    src = ATELIER / "SOURCES-PRESCRIPTIVES.txt"
    assert sha(src) == NOUVELLE_EMPREINTE, "la liste de l'atelier n'est pas l'état 589 attendu"
    data = src.read_bytes()
    (KIT / "SOURCES-PRESCRIPTIVES.txt").write_bytes(data)
    (KIT / "a-emporter" / "SOURCES-PRESCRIPTIVES.txt").write_bytes(data)
    print(f"  [copiée] la liste {NOUVELLE_EMPREINTE[:8]}… ({len(data)} o) -> kit/ + kit/a-emporter/ (byte-byte)")


# ============================================================================
# 2. LES SUBSTITUTIONS DE VÉRITÉ (moteur, signer-ere, LISEZMOI)
# ============================================================================
def recaler_moteur():
    substituer(KIT / "moteur_resignature_v110.py", [
        (r"""Entrées 543-552) tandis que la liste signée gèle les empreintes à l'état
542 — l'écart SOURCE-NON-PRESCRIPTIVE nommé depuis. LA RE-SIGNATURE : la
liste RÉGÉNÉRÉE aux empreintes courantes [110 sources, SEULE REPRISE
change — l'acte délibéré D262 reconduit, le recoup à la consignation], le""",
         r"""Entrées 554-589, UNE SOURCE AJOUTÉE — le plan de coordination de la
clôture) tandis que la liste signée gèle les empreintes à l'état
552 — l'écart SOURCE-NON-PRESCRIPTIVE nommé depuis. LA RE-SIGNATURE : la
liste RÉGÉNÉRÉE aux empreintes courantes [111 sources, REPRISE + UNE AJOUTÉE
changent — l'acte délibéré D262 reconduit, le recoup à la consignation], le"""),
        (r"""# de l'état 552 (l'acte délibéré D262 reconduit : 110 sources, SEULE REPRISE
# change — d6fafd2d… [l'état gelé à la 542] → d2b0db6c… [l'état 552]).
EMPREINTE_ATTENDUE = "4322ffca16cd67eb9eb6b896aacfd59419b6279daaeb1f4883881dc296122c36"
EMPREINTE_ANCIENNE = "30322dffe8d6b42ed4f4edb30d67150a6b3d467f69dae26940d2ecfec864da97"   # la liste signée à la 550""",
         rf"""# de l'état 589 (l'acte délibéré D262 reconduit : 111 sources, REPRISE + UNE
# AJOUTÉE changent — d2b0db6c… [l'état gelé à la 552] → bc5166b7… [l'état
# 589] ; PLAN-COORDINATION-CLOTURE.md s'ajoute — l'écart INATTENDU nommé au
# régénérateur, jamais habillé).
EMPREINTE_ATTENDUE = "{NOUVELLE_EMPREINTE}"
EMPREINTE_ANCIENNE = "{ANCIENNE_EMPREINTE}"   # la liste signée à la 555"""),
        (r"""        print("         la liste RÉGÉNÉRÉE aux empreintes de l'état 552 du dépôt —")
        print("         110 sources, SEULE REPRISE_PROJET.md recalée (l'écart nommé")
        print("         depuis la 542 : la liste signée à la 550 gelait l'état 542).")""",
         r"""        print("         la liste RÉGÉNÉRÉE aux empreintes de l'état 589 du dépôt —")
        print("         111 sources, REPRISE recalée ET UNE SOURCE AJOUTÉE (l'écart")
        print("         nommé depuis la 555 : la liste signée à la 555 gelait l'état 552).")"""),
        (r"""D279) ; l'écart SOURCE-NON-PRESCRIPTIVE nommé depuis la 542 (la liste
signée gelait les empreintes à l'état 542, les fichiers avancèrent aux
Entrées 543-552) est SOLDÉ au commit qui portera liste + signature ENSEMBLE.""",
         r"""D279) ; l'écart SOURCE-NON-PRESCRIPTIVE nommé depuis la 555 (la liste
signée gelait les empreintes à l'état 552, les fichiers avancèrent aux
Entrées 554-589) est SOLDÉ au commit qui portera liste + signature ENSEMBLE."""),
        (r"""  (la liste RÉGÉNÉRÉE aux empreintes de l'état 552 — l'acte délibéré D262
   reconduit : 110 sources, SEULE REPRISE_PROJET.md recalée, de d6fafd2d…
   [l'état 542 gelé] à d2b0db6c… [l'état 552] ; l'empreinte attendue au kit :
   {court(EMPREINTE_ATTENDUE, 16)} ; la liste signée à la 550 portait
   {court(EMPREINTE_ANCIENNE, 16)})""",
         r"""  (la liste RÉGÉNÉRÉE aux empreintes de l'état 589 — l'acte délibéré D262
   reconduit : 111 sources, REPRISE_PROJET.md recalée de d2b0db6c…
   [l'état 552 gelé] à bc5166b7… [l'état 589], ET UNE SOURCE AJOUTÉE :
   PLAN-COORDINATION-CLOTURE.md [la 589 — le plan de coordination de la
   clôture, l'écart INATTENDU nommé au régénérateur, jamais habillé] ;
   l'empreinte attendue au kit :
   {court(EMPREINTE_ATTENDUE, 16)} ; la liste signée à la 555 portait
   {court(EMPREINTE_ANCIENNE, 16)})"""),
        (r"""  prescriptive RÉGÉNÉRÉE aux empreintes de l'état 552 (sha256 {h_liste} —
  110 sources, seule REPRISE recalée) signée à LA MÊME clé d'ère Ed25519""",
         r"""  prescriptive RÉGÉNÉRÉE aux empreintes de l'état 589 (sha256 {h_liste} —
  111 sources, REPRISE recalée + UNE AJOUTÉE) signée à LA MÊME clé d'ère Ed25519"""),
        (r"""  l'écart SOURCE-NON-PRESCRIPTIVE nommé depuis la 542 est soldé (la liste
  signée gelait l'état 542) ; seuls .sig et .pub.pem ont quitté la machine""",
         r"""  l'écart SOURCE-NON-PRESCRIPTIVE nommé depuis la 555 est soldé (la liste
  signée gelait l'état 552) ; seuls .sig et .pub.pem ont quitté la machine"""),
        (r"""      SOURCES-PRESCRIPTIVES.txt, sha256 {court(EMPREINTE_ATTENDUE, 16)} (la liste
      RÉGÉNÉRÉE aux empreintes de l'état 552 : 110 sources, SEULE REPRISE
      recalée — l'écart nommé depuis la 542 que la re-signature solde).""",
         r"""      SOURCES-PRESCRIPTIVES.txt, sha256 {court(EMPREINTE_ATTENDUE, 16)} (la liste
      RÉGÉNÉRÉE aux empreintes de l'état 589 : 111 sources, REPRISE recalée
      + UNE AJOUTÉE — l'écart nommé depuis la 555 que la re-signature solde)."""),
        (r"""l'état 552 — seule REPRISE recalée).\n""",
         r"""l'état 589 — REPRISE recalée + UNE AJOUTÉE).\n"""),
    ])


def recaler_signer_ere():
    for nom in ["signer-ere.bat", "signer-ere.sh"]:
        substituer(KIT / "a-emporter" / nom, [
            (f'4322ffca16cd67eb9eb6b896aacfd59419b6279daaeb1f4883881dc296122c36', NOUVELLE_EMPREINTE),
            ("la liste régénérée (l'état 552) signée à LA MÊME clé d'ère que la 550",
             "la liste régénérée (l'état 589) signée à LA MÊME clé d'ère que la 550"),
            ("c'est la liste régénérée de l'état 552.", "c'est la liste régénérée de l'état 589."),
        ])
    # le .sh a la même structure en echo " ... " — vérifiée par les paires ci-dessus


def recaler_lisezmoi():
    substituer(KIT / "LISEZMOI-CEREMONIE-RESIGNATURE.txt", [
        (r"""La liste signée à la
550 gèle les empreintes prescrites à l'état 542 [REPRISE d6fafd2d…] tandis
que les fichiers avancèrent aux Entrées 543-552 — l'écart
SOURCE-NON-PRESCRIPTIVE nommé depuis. LE KIT PORTE : la liste RÉGÉNÉRÉE aux
empreintes courantes [l'acte délibéré D262 reconduit : 110 sources, SEULE
REPRISE recalée d6fafd2d… → d2b0db6c…, le recoup à la consignation], le""",
         r"""La liste signée à la
555 gèle les empreintes prescrites à l'état 552 [REPRISE d2b0db6c…] tandis
que les fichiers avancèrent aux Entrées 554-589 — l'écart
SOURCE-NON-PRESCRIPTIVE nommé depuis. LE KIT PORTE : la liste RÉGÉNÉRÉE aux
empreintes courantes [l'acte délibéré D262 reconduit : 111 sources, REPRISE
recalée d2b0db6c… → bc5166b7… ET UNE SOURCE AJOUTÉE — le plan de
coordination de la clôture (la 589), le recoup à la consignation], le"""),
        ("(4322ffca… attendue)", "(e3dc462e… attendue)"),
        (r"""  SOURCES-PRESCRIPTIVES.txt — 9 616 octets — sha256
  4322ffca16cd67eb9eb6b896aacfd59419b6279daaeb1f4883881dc296122c36
  (la liste RÉGÉNÉRÉE aux empreintes de l'état 552 : 110 sources — SEULE
  REPRISE_PROJET.md recalée, l'écart nommé depuis la 542 ; les 109 autres
  sources intactes, le recoup vécu au régénérateur de l'atelier).""",
         rf"""  SOURCES-PRESCRIPTIVES.txt — {len((ATELIER / 'SOURCES-PRESCRIPTIVES.txt').read_bytes())} octets — sha256
  {NOUVELLE_EMPREINTE}
  (la liste RÉGÉNÉRÉE aux empreintes de l'état 589 : 111 sources —
  REPRISE_PROJET.md recalée ET PLAN-COORDINATION-CLOTURE.md ajoutée, l'écart
  nommé depuis la 555 ; les 109 autres sources intactes, le recoup vécu au
  régénérateur de l'atelier)."""),
        ("attendu : 4322ffca… — si l'empreinte diverge, NE PAS SIGNER ;",
         "attendu : e3dc462e… — si l'empreinte diverge, NE PAS SIGNER ;"),
        (r"""  SOURCES-PRESCRIPTIVES.txt   LE FICHIER À SIGNER (9 616 o, 4322ffca… —
                              la liste RÉGÉNÉRÉE de l'état 552)""",
         r"""  SOURCES-PRESCRIPTIVES.txt   LE FICHIER À SIGNER (9 711 o, e3dc462e… —
                              la liste RÉGÉNÉRÉE de l'état 589)"""),
    ])
    substituer(KIT / "a-emporter" / "LISEZMOI-HORS-LIGNE.txt", [
        (r"""                                aux empreintes de l'état 552 — 110 sources,
                                sha256 4322ffca… — la copie byte-byte de la""",
         r"""                                aux empreintes de l'état 589 — 111 sources,
                                sha256 e3dc462e… — la copie byte-byte de la"""),
        ("4322ffca16cd67eb9eb6b896aacfd59419b6279daaeb1f4883881dc296122c36", NOUVELLE_EMPREINTE),
    ])


# ============================================================================
# 3. LE MANIFESTE RÉGÉNÉRÉ (les 14 pièces recalculées)
# ============================================================================
PIECES = [
    "CEREMONIE-ERE-ED25519.md",
    "LISEZMOI-CEREMONIE-RESIGNATURE.txt",
    "RESIGNER-1CLIC.bat",
    "RESIGNER-1CLIC.exe",
    "RESIGNER-1CLIC.sh",
    "SOURCES-PRESCRIPTIVES.pub.pem",
    "SOURCES-PRESCRIPTIVES.txt",
    "a-emporter/CEREMONIE-ERE-ED25519.md",
    "a-emporter/LISEZMOI-HORS-LIGNE.txt",
    "a-emporter/SOURCES-PRESCRIPTIVES.txt",
    "a-emporter/signer-ere.bat",
    "a-emporter/signer-ere.sh",
    "epreuve_adhoc_ed25519.sh",
    "moteur_resignature_v110.py",
]


def regenerer_manifeste():
    lignes = [
        "LE MANIFESTE DU KIT — LA RE-SIGNATURE DE LA LISTE PRESCRIPTIVE (v110)",
        "# (chaque empreinte = l'octet réellement livré ; le recoup au --constater du moteur)",
        f"# (recalé le 10/12/2026 par S04-Gamma pour la cérémonie du cycle suivant : la liste",
        f"#  {NOUVELLE_EMPREINTE[:8]}…, l'état 589 — 111 sources, l'écart INATTENDU nommé)",
    ]
    for piece in PIECES:
        p = KIT / piece
        lignes.append(f"{sha(p)}  {p.stat().st_size}  {piece}")
    (KIT / "MANIFESTE-KIT.txt").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"  [manifeste] régénéré : {len(PIECES)} pièces recalculées")


# ============================================================================
# 4. LE ZIP RÉASSEMBLÉ (l'ordre exact des 17 entrées, l'heure du geste)
# ============================================================================
ENTREES = [
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/", None),
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/RESIGNER-1CLIC.exe", "RESIGNER-1CLIC.exe"),
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/epreuve_adhoc_ed25519.sh", "epreuve_adhoc_ed25519.sh"),
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/LISEZMOI-CEREMONIE-RESIGNATURE.txt", "LISEZMOI-CEREMONIE-RESIGNATURE.txt"),
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/moteur_resignature_v110.py", "moteur_resignature_v110.py"),
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/RESIGNER-1CLIC.bat", "RESIGNER-1CLIC.bat"),
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/CEREMONIE-ERE-ED25519.md", "CEREMONIE-ERE-ED25519.md"),
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/SOURCES-PRESCRIPTIVES.pub.pem", "SOURCES-PRESCRIPTIVES.pub.pem"),
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/MANIFESTE-KIT.txt", "MANIFESTE-KIT.txt"),
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/a-emporter/", None),
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/a-emporter/LISEZMOI-HORS-LIGNE.txt", "a-emporter/LISEZMOI-HORS-LIGNE.txt"),
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/a-emporter/CEREMONIE-ERE-ED25519.md", "a-emporter/CEREMONIE-ERE-ED25519.md"),
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/a-emporter/signer-ere.sh", "a-emporter/signer-ere.sh"),
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/a-emporter/SOURCES-PRESCRIPTIVES.txt", "a-emporter/SOURCES-PRESCRIPTIVES.txt"),
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/a-emporter/signer-ere.bat", "a-emporter/signer-ere.bat"),
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/SOURCES-PRESCRIPTIVES.txt", "SOURCES-PRESCRIPTIVES.txt"),
    ("TRIADE_kit_ceremonie_ere_ed25519_v110/RESIGNER-1CLIC.sh", "RESIGNER-1CLIC.sh"),
]


def assembler_zip():
    maintenant = datetime.now(timezone.utc)
    horodatage = (maintenant.year, maintenant.month, maintenant.day,
                  maintenant.hour, maintenant.minute, maintenant.second)
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for nom_zip, piece in ENTREES:
            info = zipfile.ZipInfo(nom_zip, date_time=horodatage)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o755 << 16 if piece and piece.endswith((".exe", ".sh", ".bat")) else (0o644 << 16)
            if piece is None:  # entrée de répertoire
                info.external_attr = 0o40755 << 16 | 0x10
                z.writestr(info, b"")
            else:
                z.writestr(info, (KIT / piece).read_bytes())
    print(f"  [zip] réassemblé : {ZIP.name} {ZIP.stat().st_size} o — sha256 {sha(ZIP)[:16]}…")


# ============================================================================
# 5. LES ÉPREUVES (extraction vierge + moteur --constater + --autotest + --guide)
# ============================================================================
def eprouver():
    with tempfile.TemporaryDirectory(prefix="kit-v110-recalé-") as tmp:
        ext = pathlib.Path(tmp)
        with zipfile.ZipFile(ZIP) as z:
            z.extractall(ext)
        racine_ext = ext / "TRIADE_kit_ceremonie_ere_ed25519_v110"
        # le recoup du manifeste par le moteur même, sur l'extraction vierge
        r = subprocess.run(
            [sys.executable, str(racine_ext / "moteur_resignature_v110.py"), "--constater"],
            capture_output=True, text=True, timeout=120, cwd=str(racine_ext),
        )
        sortie = r.stdout + r.stderr
        print(sortie[-1200:])
        if r.returncode != 0 or "VERT" not in sortie:
            refus("épreuve --constater", f"code {r.returncode}")
        for marque in ["14 pièce(s) recoupée(s)", NOUVELLE_EMPREINTE[:16], "la lignée"]:
            if marque not in sortie:
                refus("épreuve --constater", f"la marque [{marque}] manque")
        # l'autotest à la clé de laboratoire jetable
        r2 = subprocess.run(
            [sys.executable, str(racine_ext / "moteur_resignature_v110.py"), "--autotest"],
            capture_output=True, text=True, timeout=120, cwd=str(racine_ext),
        )
        if r2.returncode != 0 or "3/3" not in (r2.stdout + r2.stderr):
            refus("épreuve --autotest", (r2.stdout + r2.stderr)[-400:])
        print("  [éprouvé] --autotest : 3/3 à la clé jetable (détruite au terme)")
        # le guide : les textes recalés s'affichent
        r3 = subprocess.run(
            [sys.executable, str(racine_ext / "moteur_resignature_v110.py"), "--guide"],
            capture_output=True, text=True, timeout=60, cwd=str(racine_ext),
        )
        guide = r3.stdout
        for marque in ["l'état 589", "111 sources", NOUVELLE_EMPREINTE[:16]]:
            if marque not in guide:
                refus("épreuve --guide", f"la marque [{marque}] manque au guide")
        print("  [éprouvé] --guide : les textes de vérité recalés (l'état 589, 111 sources)")


def verifier_proprete():
    """Il ne doit rester AUCUNE trace de l'ancienne vérité (hors EMPREINTE_ANCIENNE)."""
    cibles = [
        (KIT / "moteur_resignature_v110.py", ["30322dff", "d6fafd2d", "9 616", "110 sources", "SEULE REPRISE", 'l\'état 552 du dépôt', "Entrées 543-552"]),
        (KIT / "a-emporter" / "signer-ere.bat", ["4322ffca", "l'état 552"]),
        (KIT / "a-emporter" / "signer-ere.sh", ["4322ffca", "l'état 552"]),
        (KIT / "LISEZMOI-CEREMONIE-RESIGNATURE.txt", ["4322ffca", "d6fafd2d", "9 616", "110 sources", "l'état 552 :"]),
        (KIT / "a-emporter" / "LISEZMOI-HORS-LIGNE.txt", ["4322ffca", "110 sources", "l'état 552"]),
    ]
    for chemin, marques in cibles:
        txt = chemin.read_text(encoding="utf-8")
        for m in marques:
            if m in txt:
                refus(f"propreté {chemin.name}", f"la marque ancienne [{m}] subsiste")
    # 4322ffca ne vit au moteur qu'à EMPREINTE_ANCIENNE (exactement une fois)
    txt = (KIT / "moteur_resignature_v110.py").read_text(encoding="utf-8")
    if txt.count("4322ffca") != 1 or "EMPREINTE_ANCIENNE = \"4322ffca" not in txt:
        refus("propreté moteur", "4322ffca doit vivre exactement une fois (EMPREINTE_ANCIENNE)")
    print("  [propreté] aucune trace de l'ancienne vérité ; EMPREINTE_ANCIENNE = la liste de la 555")


if __name__ == "__main__":
    print(f"[recalage] le kit v110 recalé à la cérémonie du cycle suivant (l'état 589)")
    copier_liste()
    recaler_moteur()
    recaler_signer_ere()
    recaler_lisezmoi()
    verifier_proprete()
    regenerer_manifeste()
    assembler_zip()
    eprouver()
    print(f"[recalage] VERT — le zip vit à {ZIP}")
    print(f"[recalage] empreinte du zip : {sha(ZIP)}")
    sys.exit(0)
