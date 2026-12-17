#!/usr/bin/env python3
"""
fins_de_lignes.py — le contrôle P19 (le versant outillé) : LES FINS DE LIGNE
DES FICHIERS MACHINE-EXÉCUTÉS (retour d'expérience VoixLocale-MC, D305 ; le
piège 34 du RETEX § 15.3 — la .bat du kit perdit son CRLF DEUX FOIS : la
réécriture Python du titre laissa des fins LF, et le goto/:fin comme les
blocs parenthésés peuvent boguer au vieux cmd.exe — le sceau rescellé,
le kit rectifié).

LA RÈGLE : tout fichier MACHINE-EXÉCUTÉ (.bat, .cmd) porte ses fins de
ligne natives — CRLF sous Windows ; les textes humains (.md, .txt, .py…)
vivent en LF ; un fichier MIXTE (CRLF et LF mêlés) est une odeur nommée
partout. L'outil qui RÉÉCRIT un fichier PRÉSERVE ses fins de ligne.

Aucune dépendance. Usage :
  python3 fins_de_lignes.py chemin...         # examine fichiers/dossiers
  python3 fins_de_lignes.py --corriger f.bat  # recoud la .bat en CRLF
  python3 fins_de_lignes.py --self-test       # les épreuves intégrées
"""
import os
import sys

MACHINE = (".bat", ".cmd")          # exécutés par l'interpréteur de commandes
TEXTUELS = (".md", ".txt", ".py", ".c", ".h", ".sh", ".json", ".html", ".css")


def compter(data: bytes):
    """Compte les fins de ligne : (crlf, lf_seuls, cr_seuls)."""
    crlf = data.count(b"\r\n")
    lf = data.count(b"\n") - crlf
    cr = data.count(b"\r") - crlf
    return crlf, lf, cr


def statut(chemin: str, data: bytes):
    """(ok, message) — la règle par extension ; le contenu mixte est une odeur."""
    ext = os.path.splitext(chemin)[1].lower()
    crlf, lf, cr = compter(data)
    total = crlf + lf + cr
    if total == 0:
        return True, "aucune fin de ligne (binaire ou vide) — silencieux"
    if ext in MACHINE:
        if lf == 0 and cr == 0:
            return True, f"CRLF intégral ({crlf} lignes) — la machine est servie"
        return False, (f"FIN LF DANS UNE PIÈCE MACHINE : {crlf} CRLF + {lf} LF "
                       f"(+{cr} CR) — le goto/:fin et les blocs parenthésés "
                       f"peuvent boguer au vieux cmd.exe (le piège 34, vécu deux fois)")
    if crlf and lf:
        return False, (f"FINS MIXTES : {crlf} CRLF + {lf} LF — l'outil qui a "
                       f"réécrit la pièce n'a pas préservé ses fins de ligne")
    if cr:
        return False, f"{cr} CR seuls (les fins Mac d'antan) — une odeur nommée"
    return True, f"LF intégral ({lf} lignes) — le texte humain est servi"


def parcourir(chemin):
    if os.path.isfile(chemin):
        return [chemin]
    out = []
    for racine, _dirs, fichiers in os.walk(chemin):
        if ".git" in racine.split(os.sep):
            continue
        for f in sorted(fichiers):
            out.append(os.path.join(racine, f))
    return out


def examiner(chemins, corriger=False):
    tout_vert = True
    examines = 0
    for c in chemins:
        for f in parcourir(c):
            ext = os.path.splitext(f)[1].lower()
            if ext not in MACHINE and ext not in TEXTUELS:
                continue
            with open(f, "rb") as fh:
                data = fh.read()
            examines += 1
            ok, msg = statut(f, data)
            if not ok and corriger and ext in MACHINE:
                texte = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
                with open(f, "wb") as fh:
                    fh.write(texte)
                ok2, msg2 = statut(f, texte)
                ok = ok2
                msg = f"RECOUSU en CRLF — {msg2}"
            print(f"  {'VERT ' if ok else 'ROUGE'} {f}\n       {msg}")
            tout_vert = tout_vert and ok
    print(f"\n  VERDICT : {'TOUT VERT' if tout_vert else 'ROUGE'} ({examines} fichiers examinés)")
    return tout_vert


def self_test():
    """Les épreuves intégrées — la détection, la silencieuse, la recousure."""
    results = []

    def epreuve(numero, libelle, ok, detail=""):
        results.append(ok)
        print(f"  {numero} {libelle:62s} {'VERT' if ok else 'ROUGE'}  {detail}")

    bat_crlf = b"@echo off\r\ngoto fin\r\n:fin\r\n"
    bat_lf = b"@echo off\ngoto fin\n:fin\n"
    md_mixte = b"# titre\r\nparagraphe\n"
    md_lf = b"# titre\nparagraphe\n"

    epreuve("a", "la .bat CRLF intégrale est VERTE", statut("x.bat", bat_crlf)[0],
            "la machine est servie")
    ok_bat, _ = statut("x.bat", bat_lf)
    epreuve("b", "la .bat aux fins LF est ROUGE (le piège 34, vécu deux fois)",
            not ok_bat, "le goto/:fin peut boguer au vieux cmd.exe")
    ok_md, _ = statut("x.md", md_mixte)
    epreuve("c", "le texte MIXTE (CRLF + LF) est ROUGE", not ok_md,
            "l'outil qui réécrit préserve les fins de ligne")
    epreuve("d", "le texte LF intégral est VERT", statut("x.md", md_lf)[0],
            "le texte humain est servi")
    recousu = bat_lf.replace(b"\n", b"\r\n")
    epreuve("e", "la recousure rend la .bat VERTE (—corriger)",
            statut("x.bat", recousu)[0], f"{len(recousu)} octets, CRLF intégral")
    crlf, lf, cr = compter(b"a\r\nb\nc\r\nd\n")
    epreuve("f", "le compteur départage (2 CRLF + 2 LF)",
            (crlf, lf, cr) == (2, 2, 0), f"crlf={crlf} lf={lf} cr={cr}")

    tout = all(results)
    print(f"\n  VERDICT self-test : {'TOUT VERT' if tout else 'ROUGE'} "
          f"({sum(results)}/{len(results)})")
    return tout


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    if args[0] == "--self-test":
        sys.exit(0 if self_test() else 1)
    corriger = "--corriger" in args
    cibles = [a for a in args if a != "--corriger"]
    sys.exit(0 if examiner(cibles, corriger=corriger) else 1)
