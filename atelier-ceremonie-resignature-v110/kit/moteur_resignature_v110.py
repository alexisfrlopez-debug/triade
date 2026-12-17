#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
TRIADE — LE MOTEUR DE LA RE-SIGNATURE DE LA LISTE PRESCRIPTIVE (v110)
================================================================================
LA COMMANDE DU MAÎTRE (le 06/12/2026 au soir) : « d'abord la re-signature ».
LA CÉRÉMONIE D'ÈRE ED25519 EST VÉCUE (l'Entrée 550, l'entrée D279) : la
liste prescriptive est signée à la clé d'ère hors ligne du maître. LA
RÈGLE 4 SUIVIT SON COURS : les fichiers prescrits avancèrent (REPRISE aux
Entrées 554-599, TROIS SOURCES RECALÉES — REPRISE, le cahier des
améliorations, le protocole) tandis que la liste signée gèle les empreintes à l'état
594 — l'écart SOURCE-NON-PRESCRIPTIVE nommé depuis. LA RE-SIGNATURE : la
liste RÉGÉNÉRÉE aux empreintes courantes [111 sources, TROIS RECALÉES
changent — l'acte délibéré D262 reconduit, le recoup à la consignation], le
maître la signe À LA MÊME CLÉ D'ÈRE (la clé consignée D279 — UNE CLÉ NEUVE
NE SIGNE JAMAIS la lignée, le moteur la refusera nommément), seuls .sig et
.pub.pem reviennent, LE COMMIT PORTERA LISTE + SIGNATURE ENSEMBLE.

LA GARDE (D87/D183) : LE LABORATOIRE NE SIGNE JAMAIS — l'autotest s'éprouve
à la CLÉ DE LABORATOIRE JETABLE (détruite au terme) ; AUCUNE clé privée ne
vit au kit. La clé PUBLIQUE d'ère vit au kit (elle est publique au dépôt
depuis la 550 — le recoup de lignée l'exige).

Les commandes (la GUI et le menu ne font que les appeler) :
  --constater              l'intégrité du kit + l'empreinte à signer + la lignée
  --verifier [sig] [pub]   LA COMMANDE EXACTE DE LA GARDE + le recoup de lignée
  --consigner              le PV + le zip de preuves (au /archive/test du coffre)
  --autotest               l'épreuve ad hoc 3/3 (clé de labo jetable)
  --menu                   le menu interactif (le repli sans tkinter)
  --gui                    la GUI tkinter (le clic du batch)
================================================================================
"""

from __future__ import annotations

import argparse
import contextlib
import datetime
import hashlib
import io
import pathlib
import shutil
import subprocess
import sys
import tempfile
import zipfile

ICI = pathlib.Path(__file__).resolve().parent
LISTE = ICI / "SOURCES-PRESCRIPTIVES.txt"
SIG = ICI / "SOURCES-PRESCRIPTIVES.sig"
PUB = ICI / "SOURCES-PRESCRIPTIVES.pub.pem"          # LA CLÉ D'ÈRE (publique, la lignée D279)
PUB_RETOUR = ICI / "SOURCES-PRESCRIPTIVES.pub.retour.pem"   # la pièce rapportée (le recoup)
MANIFESTE = ICI / "MANIFESTE-KIT.txt"

# L'empreinte attendue du fichier à signer — la liste RÉGÉNÉRÉE aux empreintes
# de l'état 599 (l'acte délibéré D262 reconduit : 111 sources, TROIS changent —
# d2b0db6c… [l'état gelé à la 552] → d13eabc3… [l'état
# 599] ; docs/AMELIORATIONS.md et docs/PROTOCOLE_TRIADE.md recalées — les vagues
# RETEX-VLMC D290–D297 et kit v1.4.2 D303 — l'écart INATTENDU nommé au
# régénérateur exit 5, jamais habité).
EMPREINTE_ATTENDUE = "fb68744b1b0abe65364adaf12cf058167af71829fc5ef7366c867a5d28aedbb1"
EMPREINTE_ANCIENNE = "4322ffca16cd67eb9eb6b896aacfd59419b6279daaeb1f4883881dc296122c36"   # la liste signée à la 555
# LA CLÉ D'ÈRE — l'empreinte de la clé publique consignée à l'entrée D279
# (la cérémonie de la 550) : LA MÊME CLÉ ressert, jamais une neuve.
CLE_ERE_ATTENDUE = "ac6be798f0526670d4ecfc5db9b1dac713af79c3f23248c0213842ff0aa2e2ee"

LARGEUR = 80


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def court(h: str, n: int = 8) -> str:
    return h[:n] + "…"


def fr(n: int) -> str:
    return f"{n:,}".replace(",", " ")


def maintenant_utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def separateur(titre: str = "") -> str:
    if titre:
        return "-" * LARGEUR + "\n" + titre + "\n" + "-" * LARGEUR
    return "-" * LARGEUR


def openssl_disponible() -> bool:
    return shutil.which("openssl") is not None


def commande_garde(liste: pathlib.Path, sig: pathlib.Path, pub: pathlib.Path):
    """LA COMMANDE EXACTE DE LA GARDE (scripts/vague35/garde_release.py) :
    openssl pkeyutl -verify -in <liste> -sigfile <sig> -pubin -inkey <pub> -rawin
    (PureEdDSA exige le message brut — l'épreuve ad hoc du labo le prouve)."""
    return subprocess.run(
        ["openssl", "pkeyutl", "-verify", "-in", str(liste),
         "-sigfile", str(sig), "-pubin", "-inkey", str(pub), "-rawin"],
        capture_output=True, text=True,
    )


# ----------------------------------------------------------------------------
# CONSTATER — l'intégrité du kit + l'empreinte à signer + la lignée
# ----------------------------------------------------------------------------
def cmd_constater() -> int:
    print(separateur("L'INTÉGRITÉ DU KIT (le MANIFESTE recoupé pièce à pièce)"))
    if not MANIFESTE.is_file():
        print("  [ROUGE] MANIFESTE-KIT.txt absent du kit — le kit est incomplet.")
        return 5
    lignes_ok, lignes_ko = 0, []
    for ligne in MANIFESTE.read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#") or ligne.startswith("LE MANIFESTE") or ligne.startswith("("):
            continue
        morceaux = ligne.split("  ")
        if len(morceaux) != 3:
            continue
        h, taille, chemin = morceaux[0].strip(), morceaux[1].strip(), morceaux[2].strip()
        cible = ICI / chemin
        if not cible.is_file():
            lignes_ko.append(f"{chemin} — ABSENT")
            continue
        if sha(cible) != h:
            lignes_ko.append(f"{chemin} — empreinte divergente ({court(sha(cible))} ≠ {court(h)})")
        else:
            lignes_ok += 1
    if lignes_ko:
        for ko in lignes_ko:
            print(f"  [ROUGE] {ko}")
        print(f"  le recoup s'arrête : {lignes_ok} pièce(s) verte(s), {len(lignes_ko)} en écart.")
        return 5
    print(f"  [VERT] {lignes_ok} pièce(s) recoupée(s) — le kit est INTACT byte-byte.")

    print()
    print(separateur("LE FICHIER À SIGNER (DÉJÀ DEDANS — la liste RÉGÉNÉRÉE)"))
    if not LISTE.is_file():
        print("  [ROUGE] SOURCES-PRESCRIPTIVES.txt absent du kit.")
        return 5
    h = sha(LISTE)
    print(f"  SOURCES-PRESCRIPTIVES.txt — {fr(LISTE.stat().st_size)} octets — sha256 {h}")
    if h == EMPREINTE_ATTENDUE:
        print(f"  [VERT] l'empreinte == celle attendue ({court(EMPREINTE_ATTENDUE)}) :")
        print("         la liste RÉGÉNÉRÉE aux empreintes de l'état 599 du dépôt —")
        print("         111 sources, TROIS SOURCES RECALÉES (l'écart")
        print("         nommé depuis la 555 : la liste signée à la 555 gelait l'état 552).")
    else:
        print(f"  [ÉCART NOMMÉ] l'empreinte diverge de l'attendue ({court(EMPREINTE_ATTENDUE)}) :")
        print("                la liste fut modifiée après l'assemblage du kit.")
        print("                NE SIGNEZ PAS cette copie — reprendre le kit au coffre ;")
        print("                la divergence sera consignée, jamais habillée.")
        return 5

    print()
    print(separateur("LA CLÉ D'ÈRE — LA LIGNÉE (jamais une clé neuve)"))
    if PUB.is_file():
        h_pub = sha(PUB)
        if h_pub == CLE_ERE_ATTENDUE:
            print(f"  [VERT] SOURCES-PRESCRIPTIVES.pub.pem — sha256 {court(h_pub)} :")
            print("         LA CLÉ D'ÈRE consignée à l'entrée D279 (la cérémonie de la")
            print("         550). C'est À ELLE que la liste régénérée sera signée — une")
            print("         clé neuve serait REFUSÉE nommément (la lignée brisée).")
        else:
            print(f"  [ROUGE] la clé publique au kit diverge de la clé d'ère consignée")
            print(f"          ({court(h_pub)} ≠ {court(CLE_ERE_ATTENDUE)}) — NE SIGNEZ PAS ;")
            print("          l'écart sera nommé, jamais habillé.")
            return 5
    else:
        print("  [ROUGE] SOURCES-PRESCRIPTIVES.pub.pem absent du kit (la clé d'ère")
        print("          publique, la lignée D279) — kit incomplet.")
        return 5

    print()
    print("  LE KIT EST PRÊT — le geste : a-emporter/ → la machine hors ligne (§ 3 du")
    print("  LISEZMOI) ; LA CLÉ D'ÈRE RESSERT (elle est née à la 550 — jamais une neuve) ;")
    print("  seuls .sig et .pub.pem reviendront.")
    return 0


# ----------------------------------------------------------------------------
# VÉRIFIER — la commande exacte de la garde + le recoup de lignée
# ----------------------------------------------------------------------------
def cmd_verifier(sig=None, pub=None) -> int:
    f_sig = pathlib.Path(sig) if sig else SIG
    f_pub = pathlib.Path(pub) if pub else PUB
    print(separateur("LA VÉRIFICATION — LA COMMANDE EXACTE DE LA GARDE"))
    if not LISTE.is_file():
        print("  [ROUGE] SOURCES-PRESCRIPTIVES.txt absent du kit.")
        return 5
    if not f_sig.is_file():
        print("  [ATTENDU] la pièce du maître n'est pas encore au kit :")
        print(f"            {f_sig.name} — déposé au dossier du kit au retour de la")
        print("            machine hors ligne (seuls .sig et .pub.pem quittent la")
        print("            machine du maître — D87/D183).")
        return 4
    if not openssl_disponible():
        print("  [ROUGE] openssl introuvable au PATH — requis pour la vérification")
        print("          (Git pour Windows l'embarque : voir le LISEZMOI-HORS-LIGNE).")
        return 3
    print("  $ openssl pkeyutl -verify -in SOURCES-PRESCRIPTIVES.txt \\")
    print(f"        -sigfile {f_sig.name} -pubin -inkey {f_pub.name} -rawin")
    print()
    v = commande_garde(LISTE, f_sig, f_pub)
    sortie = (v.stdout or "").strip()
    erreur = (v.stderr or "").strip()
    if sortie:
        print("  " + sortie.replace("\n", "\n  "))
    if erreur:
        print("  " + erreur.replace("\n", "\n  "))
    print()
    if v.returncode != 0 or "Signature Verified Successfully" not in (v.stdout or ""):
        print("  [ROUGE] la signature NE VÉRIFIE PAS à la commande de la garde :")
        print("         — la liste signée n'est pas la liste régénérée (une autre édition ?),")
        print("         — ou la signature fut altérée au retour,")
        print("         — ou ce n'est pas la clé d'ère (une clé de test ? une neuve ?).")
        print("         L'écart sera nommé, jamais habillé.")
        return 6
    # LE RECOUP DE LIGNÉE : la signature vérifie — mais À QUELLE CLÉ ?
    if sha(f_pub) != CLE_ERE_ATTENDUE:
        print("  [ROUGE] la signature vérifie à une clé qui N'EST PAS la clé d'ère")
        print(f"          consignée à D279 ({court(sha(f_pub))} ≠ {court(CLE_ERE_ATTENDUE)}) :")
        print("          UNE CLÉ NEUVE NE SIGNE JAMAIS la lignée — la re-signature")
        print("          exige LA MÊME clé que la cérémonie de la 550. Retrouver la")
        print("          clé d'ère (sauvegarde papier/USB) et re-signer ; l'écart sera")
        print("          nommé, jamais habillé.")
        return 7
    print("  [VERT] Signature Verified Successfully — À LA CLÉ D'ÈRE consignée D279 :")
    print("         le maître a bien signé LA LISTE RÉGÉNÉRÉE à LA MÊME clé d'ère ; la")
    print("         re-signature peut se consigner (la commande --consigner compose le")
    print("         PV et le zip de preuves).")
    return 0


# ----------------------------------------------------------------------------
# CONSIGNER — le PV + le zip de preuves
# ----------------------------------------------------------------------------
def f_pieces_pretes() -> bool:
    if not SIG.is_file():
        print("  [ATTENDU] la pièce du maître n'est pas encore au kit :")
        print(f"            {SIG.name} — déposé au dossier du kit au retour de la")
        print("            machine hors ligne (le recoup de lignée se vit au VÉRIFIER).")
        return False
    return True


def composer_pv(date_lisible: str, h_liste: str, h_pub: str, h_sig: str, verif: str) -> str:
    n_liste = LISTE.stat().st_size
    n_sig = SIG.stat().st_size
    return f"""LE PROCÈS-VERBAL DE LA RE-SIGNATURE DE LA LISTE PRESCRIPTIVE — TRIADE
=====================================================================
Vécu le : {date_lisible} (composé par le moteur du kit v110 au retour des pièces)
Le geste : le maître signe LA LISTE PRESCRIPTIVE RÉGÉNÉRÉE à SA CLÉ D'ÈRE
Ed25519 tenue hors ligne — LA MÊME clé que la cérémonie de la 550 (l'entrée
D279) ; l'écart SOURCE-NON-PRESCRIPTIVE nommé depuis la 555 (la liste
signée gelait les empreintes à l'état 552, les fichiers avancèrent aux
Entrées 554-599) est SOLDÉ au commit qui portera liste + signature ENSEMBLE.

LE FICHIER SIGNÉ
  SOURCES-PRESCRIPTIVES.txt — {n_liste} octets — sha256 {h_liste}
  (la liste RÉGÉNÉRÉE aux empreintes de l'état 599 — l'acte délibéré D262
   reconduit : 111 sources, TROIS RECALÉES : REPRISE_PROJET.md de d2b0db6c…
   [l'état 552 gelé] à d13eabc3… [l'état 599] ;
   docs/AMELIORATIONS.md et docs/PROTOCOLE_TRIADE.md [les vagues RETEX-VLMC
   D290–D297 et kit v1.4.2 D303 — l'écart INATTENDU nommé au régénérateur exit 5, jamais habillé] ;
   l'empreinte attendue au kit :
   {court(EMPREINTE_ATTENDUE, 16)} ; la liste signée à la 555 portait
   {court(EMPREINTE_ANCIENNE, 16)})

LA CLÉ PUBLIQUE D'ÈRE (LA LIGNÉE)
  SOURCES-PRESCRIPTIVES.pub.pem — sha256 {h_pub}
  (LA MÊME clé que D279 — le recoup de lignée du moteur l'exigea : une clé
   neuve eût été REFUSÉE nommément)

LA SIGNATURE
  SOURCES-PRESCRIPTIVES.sig — {n_sig} octets — sha256 {h_sig}
  (PureEdDSA, message brut — 64 octets attendus)

LA VÉRIFICATION (LA COMMANDE EXACTE DE LA GARDE)
  $ openssl pkeyutl -verify -in SOURCES-PRESCRIPTIVES.txt \\
      -sigfile SOURCES-PRESCRIPTIVES.sig -pubin \\
      -inkey SOURCES-PRESCRIPTIVES.pub.pem -rawin
  {verif}

LA DISPOSITION (après le dépôt de ce zip au /archive/test du coffre)
  1. le commit au dépôt : LA LISTE RÉGÉNÉRÉE + LA SIGNATURE + la clé publique
     ENSEMBLE (JAMAIS la clé privée) — la liste régénérée prend la place de
     la racine, la signature la sienne ; la garde (scripts/vague35/
     garde_release.py) vérifie l'Ed25519 au .sig détecté — SOURCE-NON-
     PRESCRIPTIVE disparaît avec l'écart gelé, le pre-commit redevient
     vert ;
  2. l'entrée au registre des décisions (le bloc prêt-à-coller ci-dessous) ;
  3. le labo lira ce zip au coffre, recoupera les pièces, consignera l'Entrée.

LE BLOC PRÊT-À-COLLER (l'entrée du registre des décisions — le numéro à la
suite de la numérotation en vigueur)
  D2xx — LA RE-SIGNATURE DE LA LISTE PRESCRIPTIVE VÉCUE (le {date_lisible.split(" à ")[0]}) : la liste
  prescriptive RÉGÉNÉRÉE aux empreintes de l'état 599 (sha256 {h_liste} —
  111 sources, REPRISE recalée + UNE AJOUTÉE) signée à LA MÊME clé d'ère Ed25519
  tenue hors ligne que la cérémonie de la 550 (clé publique sha256 {h_pub},
  l'entrée D279) — la signature vérifiée à la commande exacte de la garde ;
  l'écart SOURCE-NON-PRESCRIPTIVE nommé depuis la 555 est soldé (la liste
  signée gelait l'état 552) ; seuls .sig et .pub.pem ont quitté la machine
  du maître, la clé privée demeure hors ligne (D87/D183 : le laboratoire ne
  signe jamais).

LA GARDE (D87/D183) : ce PV fut composé par le moteur du kit au retour des
pièces du maître — AUCUNE clé privée n'entra au kit, au bac, au coffre ni
au dépôt.
"""


def cmd_consigner() -> int:
    print(separateur("LA CONSIGNATION — LE PV ET LE ZIP DE PREUVES"))
    if not f_pieces_pretes():
        return 4
    if not openssl_disponible():
        print("  [ROUGE] openssl introuvable au PATH — requis pour la vérification.")
        return 3
    v = commande_garde(LISTE, SIG, PUB)
    if v.returncode != 0 or "Signature Verified Successfully" not in (v.stdout or ""):
        print("  [ROUGE] la vérification préalable ÉCHOUE — le PV ne s'écrit pas sur")
        print("         une signature qui ne tient pas (passez d'abord --verifier).")
        sortie = (v.stdout or "").strip()
        erreur = (v.stderr or "").strip()
        if sortie:
            print("  " + sortie.replace("\n", "\n  "))
        if erreur:
            print("  " + erreur.replace("\n", "\n  "))
        return 6
    if sha(PUB) != CLE_ERE_ATTENDUE:
        print("  [ROUGE] le recoup de lignée ÉCHOUE — la clé ne serait pas la clé d'ère")
        print("         consignée D279 ; le PV ne s'écrit pas (une clé neuve ne signe")
        print("         jamais la lignée). Retrouver la clé d'ère, re-signer.")
        return 7

    h_liste, h_pub, h_sig = sha(LISTE), sha(PUB), sha(SIG)
    horodatage = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    date_lisible = datetime.datetime.now(datetime.timezone.utc).strftime("%d/%m/%Y à %H:%M UTC")

    pv = ICI / "PV-RESIGNATURE-ED25519.txt"
    pv.write_text(composer_pv(date_lisible, h_liste, h_pub, h_sig, (v.stdout or "").strip()), encoding="utf-8")
    print("  [ÉCRIT] PV-RESIGNATURE-ED25519.txt")

    zip_nom = f"preuves-resignature-ed25519-{horodatage}.zip"
    zip_chemin = ICI / zip_nom
    with zipfile.ZipFile(zip_chemin, "w", zipfile.ZIP_DEFLATED) as z:
        for piece in [LISTE, SIG, PUB, pv, MANIFESTE]:
            z.write(piece, piece.name)
    print(f"  [ÉCRIT] {zip_nom} ({zip_chemin.stat().st_size} octets)")
    print()
    print("  LE DÉPÔT : ce zip → LE COFFRE DRIVE, DOSSIER /archive/test")
    print("             (la route du maître, le 06/12/2026). Le labo y lira le zip,")
    print("             recoupera les pièces, consignera l'Entrée, portera la liste +")
    print("             la signature au dépôt ENSEMBLE (règle 4).")
    print()
    print("  LE BLOC PRÊT-À-COLLER (l'entrée du registre des décisions) vit au PV § final.")
    return 0


# ----------------------------------------------------------------------------
# AUTOTEST — l'épreuve ad hoc 3/3 (clé de LABORATOIRE jetable)
# ----------------------------------------------------------------------------
def cmd_autotest() -> int:
    print(separateur("L'AUTOTEST — L'ÉPREUVE AD HOC 3/3 (clé de LABORATOIRE jetable)"))
    if not openssl_disponible():
        print("  [ROUGE] openssl introuvable au PATH — l'épreuve ne peut courir.")
        return 3
    if not LISTE.is_file():
        print("  [ROUGE] SOURCES-PRESCRIPTIVES.txt absent du kit.")
        return 5
    vert = 0

    with tempfile.TemporaryDirectory(prefix="epreuve-adhoc-") as tmp_nom:
        tmp = pathlib.Path(tmp_nom)
        liste = tmp / "liste.txt"
        shutil.copyfile(LISTE, liste)
        labkey = tmp / "labkey.pem"
        pub = tmp / "SOURCES-PRESCRIPTIVES.pub.pem"
        sig = tmp / "SOURCES-PRESCRIPTIVES.sig"

        print("  (la clé de LABORATOIRE jetable naît au répertoire temporaire —")
        print("   JAMAIS la clé d'ère du maître ; elle sera détruite au terme)")
        subprocess.run(["openssl", "genpkey", "-algorithm", "ed25519", "-out", str(labkey)],
                       capture_output=True, check=True)
        subprocess.run(["openssl", "pkey", "-in", str(labkey), "-pubout", "-out", str(pub)],
                       capture_output=True, check=True)
        subprocess.run(["openssl", "pkeyutl", "-sign", "-in", str(liste),
                        "-inkey", str(labkey), "-rawin", "-out", str(sig)],
                       capture_output=True, check=True)

        print()
        print("  1) la signature vérifiée à LA COMMANDE EXACTE DE LA GARDE :")
        v = commande_garde(liste, sig, pub)
        if v.returncode == 0 and "Signature Verified Successfully" in (v.stdout or ""):
            print("     Signature Verified Successfully")
            print("     → VERT")
            vert += 1
        else:
            print(f"     → ROUGE ! {(v.stderr or v.stdout or '').strip()}")

        print()
        print("  2) la liste MUTÉE (une ligne forgée ajoutée) :")
        mutee = tmp / "liste-mutee.txt"
        mutee.write_bytes(liste.read_bytes() + b"LIGNE-FORGERE  " + b"0" * 64 + b"\n")
        v = commande_garde(mutee, sig, pub)
        if v.returncode != 0:
            print("     → REFUSÉ (Signature Verification Failure) — la garde refusera LISTE-NON-SIGNEE")
            vert += 1
        else:
            print("     → VERT (le mutant passe : ROUGE !)")

        print()
        print("  3) la signature MUTÉE (un octet retourné) :")
        sig_mutee = tmp / "sig-mutee.sig"
        b = bytearray(sig.read_bytes())
        b[5] ^= 0xFF
        sig_mutee.write_bytes(bytes(b))
        v = commande_garde(liste, sig_mutee, pub)
        if v.returncode != 0:
            print("     → REFUSÉ — la garde refusera LISTE-NON-SIGNEE")
            vert += 1
        else:
            print("     → VERT (le mutant passe : ROUGE !)")

        print()
        print("  4) la clé privée de labo ne quitte jamais le répertoire temporaire :")
        labkey.unlink()
        print("     labkey.pem DÉTRUITE — seul .sig/.pub subsistèrent au temporaire")

    print()
    if vert == 3:
        print("  [VERT 3/3] le mécanisme est VERT — la voie de re-signature est prouvée")
        print("             (l'épreuve vécue au labo, clé jetable, jamais la clé d'ère).")
        print("             Au geste du maître : LA CLÉ D'ÈRE DE LA 550 ressert (jamais une")
        print("             neuve — le recoup de lignée la vérifiera au retour).")
        return 0
    print(f"  [ROUGE {vert}/3] l'épreuve échoue — NE VIVEZ PAS la re-signature avec ce kit ;")
    print("             l'écart sera nommé au coffre, jamais habillé.")
    return 6


# ----------------------------------------------------------------------------
# LE GUIDE (le résumé du pas-à-pas)
# ----------------------------------------------------------------------------
def cmd_guide() -> int:
    print(separateur("LE GUIDE — LA RE-SIGNATURE EN CINQ GESTES"))
    print(f"""
  1 · CONSTATER — le kit intact, le fichier à signer DÉJÀ DEDANS :
      SOURCES-PRESCRIPTIVES.txt, sha256 {court(EMPREINTE_ATTENDUE, 16)} (la liste
      RÉGÉNÉRÉE aux empreintes de l'état 599 : 111 sources, TROIS RECALÉES
      + UNE AJOUTÉE — l'écart nommé depuis la 555 que la re-signature solde).

  2 · EMPORTER — copier a-emporter/ vers la machine HORS LIGNE (clef USB,
      papier). LA CLÉ D'ÈRE DE LA 550 y ressert — retrouvée à sa sauvegarde ;
      jamais elle ne renaît, jamais elle ne revient.

  3 · SIGNER (à la machine hors ligne, openssl 3.x — à LA MÊME clé d'ère) :
        openssl pkeyutl -sign -in SOURCES-PRESCRIPTIVES.txt \\
            -inkey triade-cle-ere-ed25519.pem -rawin -out SOURCES-PRESCRIPTIVES.sig
      (l'aide interactive : signer-ere.bat sous Windows, signer-ere.sh ailleurs ;
       recouper d'abord l'empreinte de la liste — le pas-à-pas hors-ligne y vit ;
       LA CLÉ est triade-cle-ere-ed25519.pem, née à la cérémonie de la 550)

  4 · RAPPORTER — SEULS DEUX FICHIERS quittent la machine hors ligne :
        SOURCES-PRESCRIPTIVES.sig      (la signature de la liste régénérée)
        SOURCES-PRESCRIPTIVES.pub.pem  (la clé publique d'ère — LA MÊME)
      Les déposer au dossier du kit, puis : VÉRIFIER (le bouton 2) — attendu
      « Signature Verified Successfully » — puis CONSIGNER (le bouton 3).

  5 · DÉPOSER — le zip preuves-resignature-ed25519-<horodatage>.zip AU COFFRE
      DRIVE, DOSSIER /archive/test (la route du 06/12/2026). Le labo y lira
      le zip, recoupera, consignera l'Entrée ; le commit du dépôt porte
      LISTE RÉGÉNÉRÉE + SIGNATURE ENSEMBLE (règle 4) — l'écart
      SOURCE-NON-PRESCRIPTIVE disparaît, le pre-commit redevient vert.

  LES RAPPORTS DE GESTES MATÉRIELS vont AUSSI au /archive/test du coffre
  (le GESTE 1 court désormais à L'EXE 0 CLIC — TRIADE_kit_geste1_machine_
  0clic_v100.zip au /livrables ; la consigne des six gestes au kit w35p5).
""")
    return 0


# ----------------------------------------------------------------------------
# LE MENU (le repli console — et l'ossature de la GUI)
# ----------------------------------------------------------------------------
def cmd_menu() -> int:
    while True:
        print()
        print(separateur("TRIADE — LA RE-SIGNATURE DE LA LISTE PRESCRIPTIVE (v110) — LE MENU"))
        print("""  1 · CONSTATER   l'intégrité du kit + l'empreinte à signer + la lignée
  2 · VÉRIFIER    la signature du maître (la commande exacte de la garde)
  3 · CONSIGNER   le PV + le zip de preuves (au /archive/test du coffre)
  4 · AUTOTEST    l'épreuve ad hoc 3/3 (clé de labo jetable)
  5 · GUIDE       le pas-à-pas en cinq gestes
  0 · QUITTER""")
        try:
            choix = input("le geste : ").strip()
        except (EOFError, KeyboardInterrupt):
            return 0
        print()
        if choix == "1":
            cmd_constater()
        elif choix == "2":
            cmd_verifier()
        elif choix == "3":
            cmd_consigner()
        elif choix == "4":
            cmd_autotest()
        elif choix == "5":
            cmd_guide()
        elif choix in ("0", "q", "Q"):
            return 0
        else:
            print("  (choisir 1-5, ou 0 pour quitter)")


# ----------------------------------------------------------------------------
# LA GUI (tkinter seul — le repli menu si absente)
# ----------------------------------------------------------------------------
def cmd_gui() -> int:
    try:
        import tkinter as tk
        from tkinter import scrolledtext
    except Exception as e:
        print(f"[NOTE] tkinter indisponible ({e}) — le menu console prend le relais.")
        return cmd_menu()

    actions = [
        ("1 · CONSTATER", cmd_constater),
        ("2 · VÉRIFIER", cmd_verifier),
        ("3 · CONSIGNER", cmd_consigner),
        ("4 · AUTOTEST", cmd_autotest),
        ("5 · GUIDE", cmd_guide),
    ]

    racine = tk.Tk()
    racine.title("TRIADE — la re-signature de la liste prescriptive (v110)")
    cadre = tk.Frame(racine, padx=10, pady=10)
    cadre.pack(fill="both", expand=True)

    entete = tk.Label(
        cadre, justify="left", anchor="w", font=("TkDefaultFont", 9, "bold"),
        text=("Le fichier à signer est DÉJÀ DEDANS : SOURCES-PRESCRIPTIVES.txt\n"
              f"sha256 {court(EMPREINTE_ATTENDUE, 16)} (la liste RÉGÉNÉRÉE, l'état 599 — TROIS RECALÉES).\n"
              "Le geste du maître : a-emporter/ → hors ligne → LA MÊME clé d'ère que la 550 →\n"
              "seuls .sig et .pub.pem reviennent."),
    )
    entete.pack(fill="x", pady=(0, 8))

    sortie = scrolledtext.ScrolledText(cadre, width=100, height=28, state="disabled")
    sortie.pack(fill="both", expand=True, pady=(0, 8))

    def ecrire(texte: str) -> None:
        sortie.configure(state="normal")
        sortie.insert("end", texte + "\n")
        sortie.see("end")
        sortie.configure(state="disabled")
        racine.update_idletasks()

    def vivre(fonction) -> None:
        tampon = io.StringIO()
        ecrire("=" * LARGEUR)
        try:
            with contextlib.redirect_stdout(tampon):
                code = fonction()
            ecrire(tampon.getvalue().rstrip())
            ecrire(f"[fin du geste — code {code}]")
        except Exception as e:
            ecrire(tampon.getvalue())
            ecrire(f"[ROUGE] le geste échoue : {e}")
        ecrire("=" * LARGEUR)

    barre = tk.Frame(cadre)
    barre.pack(fill="x")
    for etiquette, fonction in actions:
        tk.Button(barre, text=etiquette, width=16,
                  command=lambda f=fonction: vivre(f)).pack(side="left", padx=3)
    tk.Button(barre, text="QUITTER", width=10, command=racine.destroy).pack(side="left", padx=3)

    ecrire("Le moteur est debout — le kit v110 de la re-signature de la liste prescriptive.")
    ecrire("Le geste recommandé : CONSTATER (le bouton 1), puis le GUIDE (le bouton 5).")
    racine.mainloop()
    return 0


# ----------------------------------------------------------------------------
def main() -> int:
    parseur = argparse.ArgumentParser(
        description="TRIADE — le moteur de la re-signature de la liste prescriptive (v110)")
    parseur.add_argument("--constater", action="store_true",
                         help="l'intégrité du kit + l'empreinte à signer + la lignée")
    parseur.add_argument("--verifier", nargs="*", metavar="SIG_PUB",
                         help="la commande exacte de la garde [sig pub]")
    parseur.add_argument("--consigner", action="store_true",
                         help="le PV + le zip de preuves (au /archive/test)")
    parseur.add_argument("--autotest", action="store_true",
                         help="l'épreuve ad hoc 3/3 (clé de labo jetable)")
    parseur.add_argument("--guide", action="store_true", help="le pas-à-pas en cinq gestes")
    parseur.add_argument("--menu", action="store_true", help="le menu interactif")
    parseur.add_argument("--gui", action="store_true", help="la GUI tkinter (le clic du batch)")
    arguments = parseur.parse_args()

    if arguments.constater:
        return cmd_constater()
    if arguments.verifier is not None:
        morceaux = arguments.verifier
        if len(morceaux) > 2:
            print("[ROUGE] --verifier prend au plus deux arguments : sig puis pub.")
            return 2
        return cmd_verifier(*(morceaux if morceaux else [None, None]))
    if arguments.consigner:
        return cmd_consigner()
    if arguments.autotest:
        return cmd_autotest()
    if arguments.guide:
        return cmd_guide()
    if arguments.gui:
        return cmd_gui()
    return cmd_menu()


if __name__ == "__main__":
    sys.exit(main())
