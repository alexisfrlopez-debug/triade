#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""recaler_kit_ceremonie_594.py — RECALE LE KIT v110 À L'ÉTAT 594 (S04-Gamma, le 11/12/2026).

La voie de l'atelier (le précédent vert du 10/12 — la substitution contrôlée
par script : les noms changent, la logique demeure) :
  1. la liste RÉGÉNÉRÉE (l'état 594 — 111 sources, l'écart INATTENDU demeure :
     le PLAN posé à la 589 ; SEULE REPRISE a recalé depuis, 589 → 594) copiée
     au kit (racine + a-emporter, byte-byte) ;
  2. l'EMPREINTE_ATTENDUE et les textes de vérité recalés dans le moteur,
     signer-ere.bat/.sh et les LISEZMOI (chaque substitution : exactement une
     occurrence, sinon REFUS nommé) ;
  3. le MANIFESTE-KIT.txt régénéré (les 14 pièces recalculées) ;
  4. le zip réassemblé (l'ordre exact des 17 entrées, l'heure du geste) ;
  5. les épreuves : extraction vierge + le moteur --constater sur
     l'extraction même + l'--autotest à la clé jetable + le --guide.

EMPREINTE_ANCIENNE demeure 4322ffca… (la liste signée à la 555 — aucune
signature neuve depuis) ; la clé d'ère RESSERT (D279, ac6be798…) — JAMAIS
une neuve. L'exe RESIGNER-1CLIC.exe est BYTE-BYTE inchangé."""

import hashlib
import pathlib
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime, timezone

DEPOT = pathlib.Path("/home/z/my-project/scripts/depot-triade")
ATELIER = DEPOT / "atelier-ceremonie-resignature-v110"
KIT = ATELIER / "kit"
ZIP = ATELIER / "TRIADE_kit_ceremonie_ere_ed25519_v110.zip"

# --- la nouvelle vérité (constatée au régénérateur, l'état 594 — le 11/12) ---
NOUVELLE_EMPREINTE = "32c76413d70b949598989d5ba085dc3bf4a527c6c9a7817e63a5169f9ecd15b4"
EMPREINTE_589 = "e3dc462eb4db5d2f35b89f15280dde419dbe36f38e6385bd698b9288c1b30060"  # la liste de l'état 589 (au kit actuel)
NOUVELLE_REPRISE = "39085d3afba85941da4575fb55b757d241dfc357a2ebb1d877452e21d2b16f64"  # l'état 594
REPRISE_589 = "bc5166b773b19b400c885f8912baa74891f75396f17339266a64cbf1c12eced4"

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
    assert sha(src) == NOUVELLE_EMPREINTE, "la liste de l'atelier n'est pas l'état 594 attendu"
    data = src.read_bytes()
    (KIT / "SOURCES-PRESCRIPTIVES.txt").write_bytes(data)
    (KIT / "a-emporter" / "SOURCES-PRESCRIPTIVES.txt").write_bytes(data)
    print(f"  [copiée] la liste {NOUVELLE_EMPREINTE[:8]}… ({len(data)} o) -> kit/ + kit/a-emporter/ (byte-byte)")


# ============================================================================
# 2. LES SUBSTITUTIONS DE VÉRITÉ (moteur, signer-ere, LISEZMOI)
# ============================================================================
def recaler_moteur():
    substituer(KIT / "moteur_resignature_v110.py", [
        ("Entrées 554-589, UNE SOURCE AJOUTÉE", "Entrées 554-594, UNE SOURCE AJOUTÉE"),
        (rf"""# de l'état 589 (l'acte délibéré D262 reconduit : 111 sources, REPRISE + UNE
# AJOUTÉE changent — d2b0db6c… [l'état gelé à la 552] → bc5166b7… [l'état
# 589] ; PLAN-COORDINATION-CLOTURE.md s'ajoute — l'écart INATTENDU nommé au
# régénérateur, jamais habillé).
""" + f'EMPREINTE_ATTENDUE = "{EMPREINTE_589}"',
         rf"""# de l'état 594 (l'acte délibéré D262 reconduit : 111 sources, REPRISE + UNE
# AJOUTÉE changent — d2b0db6c… [l'état gelé à la 552] → {NOUVELLE_REPRISE[:8]}… [l'état
# 594] ; PLAN-COORDINATION-CLOTURE.md s'ajoute — l'écart INATTENDU nommé au
# régénérateur, jamais habillé).
""" + f'EMPREINTE_ATTENDUE = "{NOUVELLE_EMPREINTE}"'),
        ('la liste RÉGÉNÉRÉE aux empreintes de l\'état 589 du dépôt —',
         'la liste RÉGÉNÉRÉE aux empreintes de l\'état 594 du dépôt —'),
        ("Entrées 554-589) est SOLDÉ au commit qui portera liste + signature ENSEMBLE.",
         "Entrées 554-594) est SOLDÉ au commit qui portera liste + signature ENSEMBLE."),
        (rf"""  (la liste RÉGÉNÉRÉE aux empreintes de l'état 589 — l'acte délibéré D262
   reconduit : 111 sources, REPRISE_PROJET.md recalée de d2b0db6c…
   [l'état 552 gelé] à bc5166b7… [l'état 589], ET UNE SOURCE AJOUTÉE :""",
         rf"""  (la liste RÉGÉNÉRÉE aux empreintes de l'état 594 — l'acte délibéré D262
   reconduit : 111 sources, REPRISE_PROJET.md recalée de d2b0db6c…
   [l'état 552 gelé] à {NOUVELLE_REPRISE[:8]}… [l'état 594], ET UNE SOURCE AJOUTÉE :"""),
        ("prescriptive RÉGÉNÉRÉE aux empreintes de l'état 589 (sha256 {h_liste} —",
         "prescriptive RÉGÉNÉRÉE aux empreintes de l'état 594 (sha256 {h_liste} —"),
        ("RÉGÉNÉRÉE aux empreintes de l'état 589 : 111 sources, REPRISE recalée",
         "RÉGÉNÉRÉE aux empreintes de l'état 594 : 111 sources, REPRISE recalée"),
        ("(la liste RÉGÉNÉRÉE, l'état 589 — REPRISE recalée + UNE AJOUTÉE).\\n",
         "(la liste RÉGÉNÉRÉE, l'état 594 — REPRISE recalée + UNE AJOUTÉE).\\n"),
    ])


def recaler_signer_ere():
    substituer(KIT / "a-emporter" / "signer-ere.bat", [
        (f'set ATTENDU={EMPREINTE_589}', f'set ATTENDU={NOUVELLE_EMPREINTE}'),
        ("echo  la liste régénérée (l'état 589) signée à LA MÊME clé d'ère que la 550",
         "echo  la liste régénérée (l'état 594) signée à LA MÊME clé d'ère que la 550"),
        ("echo      [VERT] l'empreinte recoupée — c'est la liste régénérée de l'état 589.",
         "echo      [VERT] l'empreinte recoupée — c'est la liste régénérée de l'état 594."),
    ])
    substituer(KIT / "a-emporter" / "signer-ere.sh", [
        (f'ATTENDU={EMPREINTE_589}', f'ATTENDU={NOUVELLE_EMPREINTE}'),
        (" la liste régénérée (l'état 589) signée à LA MÊME clé d'ère que la 550",
         " la liste régénérée (l'état 594) signée à LA MÊME clé d'ère que la 550"),
        ("c'est la liste régénérée de l'état 589.", "c'est la liste régénérée de l'état 594."),
    ])


def recaler_lisezmoi():
    substituer(KIT / "LISEZMOI-CEREMONIE-RESIGNATURE.txt", [
        ("que les fichiers avancèrent aux Entrées 554-589 — l'écart",
         "que les fichiers avancèrent aux Entrées 554-594 — l'écart"),
        ("recalée d2b0db6c… → bc5166b7… ET UNE SOURCE AJOUTÉE",
         f"recalée d2b0db6c… → {NOUVELLE_REPRISE[:8]}… ET UNE SOURCE AJOUTÉE"),
        ("(e3dc462e… attendue)", "(32c76413… attendue)"),
        (EMPREINTE_589, NOUVELLE_EMPREINTE),
        ("(la liste RÉGÉNÉRÉE aux empreintes de l'état 589 : 111 sources —",
         "(la liste RÉGÉNÉRÉE aux empreintes de l'état 594 : 111 sources —"),
        ("attendu : e3dc462e… — si l'empreinte diverge, NE PAS SIGNER ;",
         "attendu : 32c76413… — si l'empreinte diverge, NE PAS SIGNER ;"),
        ("LE FICHIER À SIGNER (9 711 o, e3dc462e… —\n                              la liste RÉGÉNÉRÉE de l'état 589)",
         "LE FICHIER À SIGNER (9 711 o, 32c76413… —\n                              la liste RÉGÉNÉRÉE de l'état 594)"),
    ])
    substituer(KIT / "a-emporter" / "LISEZMOI-HORS-LIGNE.txt", [
        ("aux empreintes de l'état 589 — 111 sources,",
         "aux empreintes de l'état 594 — 111 sources,"),
        ("sha256 e3dc462e… — la copie byte-byte de la",
         "sha256 32c76413… — la copie byte-byte de la"),
        (f"attendu :  {EMPREINTE_589}", f"attendu :  {NOUVELLE_EMPREINTE}"),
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
        "# (recalé le 11/12/2026 par S04-Gamma pour la cérémonie du cycle suivant : la liste",
        f"#  {NOUVELLE_EMPREINTE[:8]}…, l'état 594 — 111 sources, l'écart INATTENDU demeure [le",
        "#  plan posé à la 589 ; SEULE REPRISE a recalé depuis, 589 → 594])",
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
        for marque in ["l'état 594", "111 sources", NOUVELLE_EMPREINTE[:16]]:
            if marque not in guide:
                refus("épreuve --guide", f"la marque [{marque}] manque au guide")
        print("  [éprouvé] --guide : les textes de vérité recalés (l'état 594, 111 sources)")


def verifier_proprete():
    """Il ne doit rester AUCUNE trace de la vérité 589 (les références
    historiques « la 589 » [le plan posé] et « l'état 552/555 » demeurent légitimes)."""
    cibles = [
        (KIT / "moteur_resignature_v110.py", ["e3dc462e", "bc5166b7", "l'état 589", "554-589"]),
        (KIT / "a-emporter" / "signer-ere.bat", ["e3dc462e", "l'état 589"]),
        (KIT / "a-emporter" / "signer-ere.sh", ["e3dc462e", "l'état 589"]),
        (KIT / "LISEZMOI-CEREMONIE-RESIGNATURE.txt", ["e3dc462e", "bc5166b7", "l'état 589"]),
        (KIT / "a-emporter" / "LISEZMOI-HORS-LIGNE.txt", ["e3dc462e", "l'état 589"]),
    ]
    for chemin, marques in cibles:
        txt = chemin.read_text(encoding="utf-8")
        for m in marques:
            if m in txt:
                refus(f"propreté {chemin.name}", f"la marque ancienne [{m}] subsiste")
    # 4322ffca ne vit au moteur qu'à EMPREINTE_ANCIENNE (exactement une fois) — inchangée
    txt = (KIT / "moteur_resignature_v110.py").read_text(encoding="utf-8")
    if txt.count("4322ffca") != 1 or 'EMPREINTE_ANCIENNE = "4322ffca' not in txt:
        refus("propreté moteur", "4322ffca doit vivre exactement une fois (EMPREINTE_ANCIENNE)")
    print("  [propreté] aucune trace de la vérité 589 ; EMPREINTE_ANCIENNE = la liste de la 555 (inchangée)")


if __name__ == "__main__":
    print("[recalage] le kit v110 recalé à l'état 594 (le 11/12/2026, S04-Gamma)")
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
