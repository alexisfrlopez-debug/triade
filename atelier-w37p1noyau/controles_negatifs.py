#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""controles_negatifs.py — LES CONTRÔLES NÉGATIFS DU NOYAU (P1, la loi 8 des
LOIS COMMUNES : tout garde neuf est falsifié au moins une fois avant d'être
déclaré tenant).

CN1  UN JOURNAL À UN OCTET MUTÉ → REFUS NOMMÉ (ARCHIVE-MUTÉE)
     La preuve est le document : le sha256 de l'archive brute ne recoupe plus —
     le run entier est refusé, jamais lu en diagonale.

CN2  UNE LIGNE RETIRÉE → L'INTERVALLE DE MORTALITÉ SE DÉPLACE, IL NE DISPARAÎT PAS
     Le journal du run 4 (mortalité [T1 → T2]) : retirer la ligne de preuve [T1]
     déplace l'intervalle à [T0 → T1] ; le run demeure MORT — la mortalité est
     localisée À L'INTERVALLE PRÈS, jamais effacée.

CN3  LE DIFF CHIRURGICAL FALSIFIÉ : un octet muté HORS des zones autorisées est
     ATTRAPÉ ; le même octet muté DANS la zone déclarée est admis — la zone ne
     se devine pas, elle se déclare.

CN4  LA LECTURE ASYMETRIQUE FALSIFIÉE : le module REFUSE un VERDICT du terrain
     (un diagnostic) pour journal — il ne consomme QUE le document au schéma de
     témoin.

Sortie : controles-negatifs.txt — les quatre verdicts, chacun VERT (le garde
tient) ou ÉCHEC NOMMÉ (publié comme tel).
"""

from __future__ import annotations

import pathlib
import sys
import tempfile

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))

import noyau_terrain as nt
from rejeu_12_runs import PROFIL_WIN11_PE, SCENARIO_M10

ARCHIVES = ICI / "archives"
LIGNES = []


def journal_run(run: int, dossier: str) -> pathlib.Path:
    return ARCHIVES / dossier / "temoin-loupe.txt"


def contrat_pour(chemin: pathlib.Path, empreinte_journal: str,
                 empreinte_piece: str = "b494ff90") -> nt.ContratDEntree:
    return nt.ContratDEntree(
        binaire_cible="loupe.exe (kit du run)",
        empreinte_cible=empreinte_piece,  # la pièce assertée au témoin du run visé
        modele_environnement=PROFIL_WIN11_PE,
        scenario=SCENARIO_M10,
        schema_temoin=nt.SchemaTemoin(),
        empreinte_journal=empreinte_journal,
    )


def cn1_octet_mute() -> str:
    """CN1 : un octet muté → le refus nommé ARCHIVE-MUTÉE."""
    source = journal_run(3, "run-03-dev3")
    empreinte_origine = nt.empreinte_archive(source)
    brut = bytearray(source.read_bytes())
    assert len(brut) > 200
    brut[200] ^= 0x01  # UN SEUL octet muté (le corps d'une ligne de preuve)
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as fh:
        fh.write(bytes(brut))
        muté = pathlib.Path(fh.name)
    try:
        try:
            nt.verdict_depuis_journal(contrat_pour(muté, empreinte_origine), muté)
            return "ÉCHEC NOMMÉ : le journal muté fut ACCEPTÉ — le garde ne tient pas"
        except nt.RefusNomme as e:
            if e.code == "ARCHIVE-MUTÉE":
                return ("VERT : le journal à UN octet muté REFUSÉ nommément "
                        f"[{e.code}] — la preuve est le document, pas son résumé")
            return f"ÉCHEC NOMMÉ : refus inattendu [{e.code}] {e.detail[:60]}"
    finally:
        muté.unlink()


def cn2_ligne_retiree() -> str:
    """CN2 : une ligne retirée → l'intervalle de mortalité se déplace, ne disparaît pas."""
    source = journal_run(4, "run-04-dev4")   # mortalité recomposée [T1 → T2]
    empreinte_origine = nt.empreinte_archive(source)
    lignes = source.read_bytes().split(b"\n")
    # retirer LA ligne de preuve [T1] (la session) — le journal raccourci d'UNE preuve
    restantes = [l for l in lignes if not l.strip().startswith(b"[T1]")]
    assert len(restantes) < len(lignes), "la ligne [T1] devait être présente"
    raccourci = pathlib.Path(tempfile.mkdtemp()) / "temoin-loupe-raccourci.txt"
    raccourci.write_bytes(b"\n".join(restantes))
    empreinte_raccord = nt.empreinte_archive(raccourci)  # le contrat recalculé de la copie
    try:
        avant = nt.verdict_depuis_journal(
            contrat_pour(source, empreinte_origine, empreinte_piece="1f2da2833b47265e"),
            source)
        apres = nt.verdict_depuis_journal(
            contrat_pour(raccourci, empreinte_raccord, empreinte_piece="1f2da2833b47265e"),
            raccourci)
        if avant.vert or apres.vert:
            return "ÉCHEC NOMMÉ : un run mort devint vert en retirant une ligne — JAMAIS"
        if tuple(apres.mort) == tuple(avant.mort):
            return (f"ÉCHEC NOMMÉ : l'intervalle n'a pas bougé "
                    f"({avant.mort} → {apres.mort})")
        return (f"VERT : la ligne [T1] retirée — l'intervalle de mortalité SE DÉPLACE "
                f"[{' → '.join(avant.mort)}] → [{' → '.join(apres.mort)}], "
                "le run demeure MORT : la mortalité ne disparaît pas")
    finally:
        raccourci.unlink()
        raccourci.parent.rmdir()


def cn3_diff_chirurgical() -> str:
    """CN3 : l'octet hors zone ATTRAPÉ ; l'octet dans la zone admis."""
    piece = bytearray(b"A" * 256 + b"B" * 256)
    zones = [(256, 512)]  # la zone déclarée : la seconde moitié SEULEMENT
    dans = bytearray(piece)
    dans[300] ^= 0xFF  # un octet DANS la zone déclarée
    hors = bytearray(piece)
    hors[10] ^= 0xFF   # un octet HORS zone (la première moitié)
    base = pathlib.Path(tempfile.mkdtemp())
    f0, f1, f2 = base / "p0", base / "p1", base / "p2"
    f0.write_bytes(bytes(piece)); f1.write_bytes(bytes(dans)); f2.write_bytes(bytes(hors))
    r_dans = nt.diff_chirurgical(f0, f1, zones)
    r_hors = nt.diff_chirurgical(f0, f2, zones)
    try:
        if r_dans["hors_zones"] or r_dans["octets_dans_zones"] != 1:
            return "ÉCHEC NOMMÉ : l'octet DANS la zone ne fut pas admis comme tel"
        if not r_hors["hors_zones"]:
            return "ÉCHEC NOMMÉ : l'octet HORS zone passa l'audit — le garde ne tient pas"
        return ("VERT : l'octet muté DANS la zone déclarée admis (1 octet), "
                "le même octet HORS zone ATTRAPÉ "
                f"({len(r_hors['hors_zones'])} octet(s) hors zones nommés)")
    finally:
        for f in (f0, f1, f2):
            f.unlink()
        base.rmdir()


def cn4_lecture_non_journal() -> str:
    """CN4 : le module REFUSE un diagnostic du terrain pour journal."""
    verdict_terrain = ARCHIVES / "run-03-dev3" / "VERDICT-run-loupe-dev3.txt"
    if not verdict_terrain.exists():
        return "ÉCHEC NOMMÉ : le VERDICT du run 3 n'est pas au bac (rapatriement incomplet)"
    try:
        nt.verdict_depuis_journal(contrat_pour(verdict_terrain, ""), verdict_terrain)
        return "ÉCHEC NOMMÉ : un VERDICT du terrain fut lu comme journal — JAMAIS"
    except nt.RefusNomme as e:
        if e.code == "LECTURE-NON-JOURNAL":
            return ("VERT : le VERDICT du terrain (un diagnostic) REFUSÉ nommément "
                    f"[{e.code}] — la lecture asymétrique ne consomme QUE le journal")
        return f"ÉCHEC NOMMÉ : refus inattendu [{e.code}] {e.detail[:60]}"


def main() -> int:
    LIGNES.append("LES CONTRÔLES NÉGATIFS DU NOYAU — P1, la vague 37 (la loi 8 :")
    LIGNES.append("tout garde neuf falsifié au moins une fois avant d'être déclaré tenant)")
    LIGNES.append("")
    for nom, fn in [("CN1 UN JOURNAL À UN OCTET MUTÉ → REFUS", cn1_octet_mute),
                    ("CN2 UNE LIGNE RETIRÉE → L'INTERVALLE SE DÉPLACE", cn2_ligne_retiree),
                    ("CN3 LE DIFF CHIRURGICAL FALSIFIÉ", cn3_diff_chirurgical),
                    ("CN4 LA LECTURE ASYMETRIQUE FALSIFIÉE", cn4_lecture_non_journal)]:
        resultat = fn()
        LIGNES.append(f"[{nom}]")
        LIGNES.append(f"        {resultat}")
        LIGNES.append("")
    texte = "\n".join(LIGNES)
    (ICI / "controles-negatifs.txt").write_text(texte + "\n", encoding="utf-8")
    print(texte)
    return 0


if __name__ == "__main__":
    sys.exit(main())
