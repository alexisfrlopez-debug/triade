#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""recaler_kit_ceremonie_599.py — RECALE LE KIT v110 À L'ÉTAT 599 (S04-Gamma, le 17/12/2026).

La voie de l'atelier (le précédent vert du 11/12 — recaler_kit_ceremonie_594.py — la
substitution contrôlée par script : les noms changent, la logique demeure) :
  1. la liste RÉGÉNÉRÉE (l'état 599 — 111 sources, TROIS RECALÉES depuis la 594 :
     REPRISE_PROJET.md + docs/AMELIORATIONS.md + docs/PROTOCOLE_TRIADE.md [les vagues
     RETEX-VLMC D290–D297 et kit v1.4.2 D303], l'écart INATTENDU du régénérateur nommé
     exit 5, JAMAIS habité) copiée au kit (racine + a-emporter, byte-byte) ;
  2. l'EMPREINTE_ATTENDUE et les textes de vérité recalés dans le moteur,
     signer-ere.bat/.sh et les LISEZMOI (chaque substitution : exactement une
     occurrence, sinon REFUS nommé) ;
  3. le MANIFESTE-KIT.txt régénéré (les 14 pièces recalculées) ;
  4. le zip réassemblé (l'ordre exact des 17 entrées, l'heure du geste) ;
  5. les épreuves : extraction vierge + le moteur --constater sur l'extraction même +
     l'--autotest à la clé jetable + le --guide.

EMPREINTE_ANCIENNE demeure 4322ffca… (la liste signée à la 555 — aucune signature
neuve depuis la 594 : la liste 32c76413… est celle que le kit VIVAIT, la signée à la
racine du dépôt demeure 4322ffca…) ; la clé d'ère RESSERT (D279, ac6be798…) — JAMAIS
une neuve. L'exe RESIGNER-1CLIC.exe est BYTE-BYTE inchangé."""

import hashlib
import pathlib
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime, timezone

DEPOT = pathlib.Path("/home/z/my-project/scripts/triade-git")
ATELIER = DEPOT / "atelier-ceremonie-resignature-v110"
KIT = ATELIER / "kit"
ZIP = ATELIER / "TRIADE_kit_ceremonie_ere_ed25519_v110.zip"

# --- la nouvelle vérité (constatée au régénérateur, l'état 599 — le 17/12) ---
NOUVELLE_EMPREINTE = "fb68744b1b0abe65364adaf12cf058167af71829fc5ef7366c867a5d28aedbb1"
EMPREINTE_594 = "32c76413d70b949598989d5ba085dc3bf4a527c6c9a7817e63a5169f9ecd15b4"  # la liste de l'état 594 (au kit actuel)
NOUVELLE_REPRISE = "d13eabc3dbbe0cee41ea926d7016a69319622818a2a6481d5e1d3091920f0e40"  # l'état 599
REPRISE_594 = "39085d3afba85941da4575fb55b757d241dfc357a2ebb1d877452e21d2b16f64"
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
        print(f"  [substitué] {chemin.name} : [{ancien[:44]}…] -> [{nouveau[:44]}…]")
    chemin.write_text(txt, encoding="utf-8")


# ============================================================================
# 1. LA LISTE RÉGÉNÉRÉE -> AU KIT (racine + a-emporter, byte-byte)
# ============================================================================
def copier_liste():
    src = ATELIER / "SOURCES-PRESCRIPTIVES.txt"
    if sha(src) != NOUVELLE_EMPREINTE:
        refus("copie liste", "la liste de l'atelier n'est pas l'état 599 attendu")
    data = src.read_bytes()
    assert len(data) == 9711, f"la liste 599 doit demeurer 9 711 o (lue {len(data)})"
    (KIT / "SOURCES-PRESCRIPTIVES.txt").write_bytes(data)
    (KIT / "a-emporter" / "SOURCES-PRESCRIPTIVES.txt").write_bytes(data)
    print(f"  [copiée] la liste {NOUVELLE_EMPREINTE[:8]}… (9 711 o) -> kit/ + kit/a-emporter/ (byte-byte)")


# ============================================================================
# 2. LES SUBSTITUTIONS DE VÉRITÉ (moteur, signer-ere, LISEZMOI)
# ============================================================================
def recaler_moteur():
    substituer(KIT / "moteur_resignature_v110.py", [
        ("Entrées 554-594, UNE SOURCE AJOUTÉE — le plan de coordination de la\nclôture) tandis que la liste signée gèle les empreintes à l'état\n552 — l'écart SOURCE-NON-PRESCRIPTIVE nommé depuis. LA RE-SIGNATURE : la\nliste RÉGÉNÉRÉE aux empreintes courantes [111 sources, REPRISE + UNE AJOUTÉE\nchangent",
         "Entrées 554-599, TROIS SOURCES RECALÉES — REPRISE, le cahier des\naméliorations, le protocole) tandis que la liste signée gèle les empreintes à l'état\n594 — l'écart SOURCE-NON-PRESCRIPTIVE nommé depuis. LA RE-SIGNATURE : la\nliste RÉGÉNÉRÉE aux empreintes courantes [111 sources, TROIS RECALÉES\nchangent"),
        (rf"""# de l'état 594 (l'acte délibéré D262 reconduit : 111 sources, REPRISE + UNE
# AJOUTÉE changent — d2b0db6c… [l'état gelé à la 552] → 39085d3a… [l'état
# 594] ; PLAN-COORDINATION-CLOTURE.md s'ajoute — l'écart INATTENDU nommé au
# régénérateur, jamais habillé).
""" + f'EMPREINTE_ATTENDUE = "{EMPREINTE_594}"',
         rf"""# de l'état 599 (l'acte délibéré D262 reconduit : 111 sources, TROIS changent —
# d2b0db6c… [l'état gelé à la 552] → {NOUVELLE_REPRISE[:8]}… [l'état
# 599] ; docs/AMELIORATIONS.md et docs/PROTOCOLE_TRIADE.md recalées — les vagues
# RETEX-VLMC D290–D297 et kit v1.4.2 D303 — l'écart INATTENDU nommé au
# régénérateur exit 5, jamais habité).
""" + f'EMPREINTE_ATTENDUE = "{NOUVELLE_EMPREINTE}"'),
        ('print("         la liste RÉGÉNÉRÉE aux empreintes de l\'état 594 du dépôt —")\n        print("         111 sources, REPRISE recalée ET UNE SOURCE AJOUTÉE (l\'écart")',
         'print("         la liste RÉGÉNÉRÉE aux empreintes de l\'état 599 du dépôt —")\n        print("         111 sources, TROIS SOURCES RECALÉES (l\'écart")'),
        ("Entrées 554-594) est SOLDÉ au commit qui portera liste + signature ENSEMBLE.",
         "Entrées 554-599) est SOLDÉ au commit qui portera liste + signature ENSEMBLE."),
        (rf"""  (la liste RÉGÉNÉRÉE aux empreintes de l'état 594 — l'acte délibéré D262
   reconduit : 111 sources, REPRISE_PROJET.md recalée de d2b0db6c…
   [l'état 552 gelé] à 39085d3a… [l'état 594], ET UNE SOURCE AJOUTÉE :
   PLAN-COORDINATION-CLOTURE.md [la 589 — le plan de coordination de la
   clôture, l'écart INATTENDU nommé au régénérateur, jamais habillé] ;""",
         rf"""  (la liste RÉGÉNÉRÉE aux empreintes de l'état 599 — l'acte délibéré D262
   reconduit : 111 sources, TROIS RECALÉES : REPRISE_PROJET.md de d2b0db6c…
   [l'état 552 gelé] à {NOUVELLE_REPRISE[:8]}… [l'état 599] ;
   docs/AMELIORATIONS.md et docs/PROTOCOLE_TRIADE.md [les vagues RETEX-VLMC
   D290–D297 et kit v1.4.2 D303 — l'écart INATTENDU nommé au régénérateur exit 5, jamais habillé] ;"""),
        ("prescriptive RÉGÉNÉRÉE aux empreintes de l'état 594 (sha256 {h_liste} —",
         "prescriptive RÉGÉNÉRÉE aux empreintes de l'état 599 (sha256 {h_liste} —"),
        ("RÉGÉNÉRÉE aux empreintes de l'état 594 : 111 sources, REPRISE recalée",
         "RÉGÉNÉRÉE aux empreintes de l'état 599 : 111 sources, TROIS RECALÉES"),
        ("(la liste RÉGÉNÉRÉE, l'état 594 — REPRISE recalée + UNE AJOUTÉE).\\n",
         "(la liste RÉGÉNÉRÉE, l'état 599 — TROIS RECALÉES).\\n"),
    ])


def recaler_signer_ere():
    substituer(KIT / "a-emporter" / "signer-ere.bat", [
        (f'set ATTENDU={EMPREINTE_594}', f'set ATTENDU={NOUVELLE_EMPREINTE}'),
        ("echo  la liste régénérée (l'état 594) signée à LA MÊME clé d'ère que la 550",
         "echo  la liste régénérée (l'état 599) signée à LA MÊME clé d'ère que la 550"),
        ("echo      [VERT] l'empreinte recoupée — c'est la liste régénérée de l'état 594.",
         "echo      [VERT] l'empreinte recoupée — c'est la liste régénérée de l'état 599."),
    ])
    substituer(KIT / "a-emporter" / "signer-ere.sh", [
        (f'ATTENDU={EMPREINTE_594}', f'ATTENDU={NOUVELLE_EMPREINTE}'),
        (" la liste régénérée (l'état 594) signée à LA MÊME clé d'ère que la 550",
         " la liste régénérée (l'état 599) signée à LA MÊME clé d'ère que la 550"),
        ("c'est la liste régénérée de l'état 594.", "c'est la liste régénérée de l'état 599."),
    ])


def recaler_lisezmoi():
    substituer(KIT / "LISEZMOI-CEREMONIE-RESIGNATURE.txt", [
        ("que les fichiers avancèrent aux Entrées 554-594 — l'écart",
         "que les fichiers avancèrent aux Entrées 554-599 — l'écart"),
        ("recalée d2b0db6c… → 39085d3a… ET UNE SOURCE AJOUTÉE — le plan de\ncoordination de la clôture (la 589), le recoup à la consignation], le",
         "recalée d2b0db6c… → d13eabc3… ET DEUX SOURCES RECALÉES — le cahier\ndes améliorations et le protocole (les RETEX-VLMC D290–D297, le kit v1.4.2 D303), le recoup à la consignation], le"),
        ("(32c76413… attendue)", "(fb68744b… attendue)"),
        (EMPREINTE_594, NOUVELLE_EMPREINTE),
        ("(la liste RÉGÉNÉRÉE aux empreintes de l'état 594 : 111 sources —\n  REPRISE_PROJET.md recalée ET PLAN-COORDINATION-CLOTURE.md ajoutée, l'écart\n  nommé depuis la 555 ; les 109 autres sources intactes, le recoup vécu au\n  régénérateur de l'atelier). La copie",
         "(la liste RÉGÉNÉRÉE aux empreintes de l'état 599 : 111 sources —\n  TROIS RECALÉES [REPRISE_PROJET.md + docs/AMELIORATIONS.md +\n  docs/PROTOCOLE_TRIADE.md — les RETEX-VLMC D290–D297, le kit v1.4.2 D303],\n  l'écart INATTENDU nommé au régénérateur exit 5 ; les 108 autres sources\n  intactes, le recoup vécu au régénérateur de l'atelier). La copie"),
        ("attendu : 32c76413… — si l'empreinte diverge, NE PAS SIGNER ;",
         "attendu : fb68744b… — si l'empreinte diverge, NE PAS SIGNER ;"),
        ("LE FICHIER À SIGNER (9 711 o, 32c76413… —\n                              la liste RÉGÉNÉRÉE de l'état 594)",
         "LE FICHIER À SIGNER (9 711 o, fb68744b… —\n                              la liste RÉGÉNÉRÉE de l'état 599)"),
    ])
    substituer(KIT / "a-emporter" / "LISEZMOI-HORS-LIGNE.txt", [
        ("aux empreintes de l'état 594 — 111 sources,\n                                sha256 32c76413… — la copie byte-byte de la",
         "aux empreintes de l'état 599 — 111 sources,\n                                sha256 fb68744b… — la copie byte-byte de la"),
        (f"attendu :  {EMPREINTE_594}", f"attendu :  {NOUVELLE_EMPREINTE}"),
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
        "# (recalé le 17/12/2026 par S04-Gamma pour la cérémonie du cycle suivant : la liste",
        f"#  {NOUVELLE_EMPREINTE[:8]}…, l'état 599 — 111 sources, TROIS RECALÉES depuis la 594 [le",
        "#  plan posé à la 589 ; REPRISE + le cahier des améliorations + le protocole — les",
        "#  vagues RETEX-VLMC D290–D297 et kit v1.4.2 D303 ; l'écart INATTENDU du régénérateur",
        "#  nommé exit 5, jamais habité])",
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
        for marque in ["l'état 599", "111 sources", NOUVELLE_EMPREINTE[:16]]:
            if marque not in guide:
                refus("épreuve --guide", f"la marque [{marque}] manque au guide")
        print("  [éprouvé] --guide : les textes de vérité recalés (l'état 599, 111 sources)")


def verifier_proprete():
    """Il ne doit rester AUCUNE trace de la vérité 594 (les références
    historiques « la 555/552 » et « la 589 » [le plan posé] demeurent légitimes)."""
    cibles = [
        (KIT / "moteur_resignature_v110.py", ["32c76413", "39085d3a", "l'état 594", "554-594"]),
        (KIT / "a-emporter" / "signer-ere.bat", ["32c76413", "l'état 594"]),
        (KIT / "a-emporter" / "signer-ere.sh", ["32c76413", "l'état 594"]),
        (KIT / "LISEZMOI-CEREMONIE-RESIGNATURE.txt", ["32c76413", "39085d3a", "l'état 594"]),
        (KIT / "a-emporter" / "LISEZMOI-HORS-LIGNE.txt", ["32c76413", "l'état 594"]),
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
    print("  [propreté] aucune trace de la vérité 594 ; EMPREINTE_ANCIENNE = la liste de la 555 (inchangée)")


if __name__ == "__main__":
    print("[recalage] le kit v110 recalé à l'état 599 (le 17/12/2026, S04-Gamma)")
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
