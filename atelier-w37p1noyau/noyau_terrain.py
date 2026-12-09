#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""noyau_terrain.py — LE NOYAU TRANSFÉRABLE (P1, la vague 37 « Débusquage », le plan
PLAN-W37DEBUSQUAGE.md gelé à l'Entrée 574).

LA BOUCLE D'EVIDENCE (la spécification TRIADE § 8.4, née D43) en MODULE AUTONOME,
découplé de la gouvernance : ni la carte (l'index chiffré des blocs), ni le
scellement (les empreintes signées d'ère), ni l'intention signée ne voyagent.
Le transférable est LA BOUCLE, pas la gouvernance.

LES CINQ ÉLÉMENTS NORMÉS, tels que la spécification les fixe :

1. LE JOURNAL D'EXÉCUTION — l'artefact livré écrit ses preuves au fil de l'eau
   (fichier à côté de l'exécutable, ligne par ligne) ; la règle d'honnêteté est
   absolue : une ligne n'est écrite qu'après la vérification de l'étape qu'elle
   atteste — une ligne présente vaut preuve ; LA DERNIÈRE LIGNE VISIBLE
   LOCALISE TOUTE MORTALITÉ À L'INTERVALLE PRÈS.
2. LA LECTURE ASYMETRIQUE — le terrain retourne son verdict par un canal à
   faible bande passante : le journal (éventuellement complété d'une capture).
   Le module n'exige du terrain QUE ce document, jamais un diagnostic : la
   charge d'analyse reste à l'atelier.
3. L'INSTRUMENTATION CONTRACTUALISÉE — les sondes de trace aux frontières se
   DÉCLARENT au contrat : elles journalisent des FAITS (positions d'exécution,
   retours vérifiés, empreintes mesurées), jamais un succès non prouvé ; leur
   retrait après constat vert est promis et vérifiable (le journal nominal
   redevient exactement sa séquence de preuves).
4. LE DIFF CHIRURGICAL — chaque itération ne modifie que les blocs révisés ;
   l'audit vérifie mécaniquement qu'AUCUN octet hors des zones autorisées ne
   bouge.
5. L'ARCHIVE BRUTE — chaque journal terrain est archivé TEL QUEL (octets
   d'origine, encodage et fins de ligne compris) avec son empreinte : LA PREUVE
   EST LE DOCUMENT, PAS SON RÉSUMÉ.

LE CONTRAT D'ENTRÉE MINIMAL (quatre entrées, rien d'autre) :

1. LE BINAIRE CIBLE — nom et empreinte attendue (la pièce que le terrain
   exécutera ; l'empreinte est ASSERTÉE au journal par le terrain lui-même) ;
2. LE MODÈLE D'ENVIRONNEMENT — la déclaration des SEPT ÉLÉMENTS DU PROFIL :
   (1) ISA et types, (2) ABI d'appel, (3) format d'exécutable et protections,
   (4) interface système autorisée, (5) mécanisme de patch à chaud,
   (6) moteur de notation et round-trip, (7) granularité des blocs et adresses
   stables — CE QUE LE MODÈNE NE CAPTURE PAS SE NOMME À LA DÉCLARATION (la
   frontière de recherche se déclare, elle ne se découvre pas) ;
3. LE SCÉNARIO — les étapes attendues (T0, T1, … Tn), chaque étape portant son
   libellé de preuve ;
4. LE SCHÉMA DE TÉMOIN — le format des lignes du journal : l'entête, la ligne
   d'empreinte, la ligne d'échec nommé, la ligne de verdict, la fenêtre des
   sondes.

CE QUE LE DÉCOUPLAGE PERD (nommé, jamais tu) : l'intégrité scellée (l'empreinte
de la pièce est ASSERTÉE par le témoin, plus garantie par une chaîne de
scellement hors-ligne) et la traçabilité de carte (les adresses scellées, la
génération de la carte, la lignée signée ne voyagent pas). Le module accepte
N'IMPORTE QUEL binaire déclaré au contrat — la confiance en la pièce elle-même
est HORS de son périmètre : elle se traite à la gouvernance de celui qui branche.

LIMITES NOMMÉES (la classe C43 au vocabulaire) : le module REPRODUIT une campagne
connue par lecture de journaux archivés ; il ne découvre rien ; il ne prouve
RIEN au-delà de ce que les journaux prouvent ; un run sans journal est un ÉCART
NOMMÉ, jamais un nombre reconstruit.
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional

__version__ = "1.0.0"


# ---------------------------------------------------------------------------
# LE CONTRAT D'ENTRÉE MINIMAL
# ---------------------------------------------------------------------------

@dataclass
class ModeleEnvironnement:
    """La déclaration du modèle d'environnement — les SEPT éléments du profil.

    Chaque élément porte CE QUE LE MODÈLE CAPTURE ; `hors_modele` nomme CE QU'IL
    NE CAPTURE PAS (la frontière de recherche se déclare, elle ne se devine pas).
    """

    isa_types: str = ""            # (1) ISA, largeur des types, alignements, boutisme
    abi_appel: str = ""            # (2) registres de passage, volatilité, zone d'accueil
    format_exec: str = ""          # (3) format d'exécutable, DEP/NX, ASLR/PIE, CFI
    interface_systeme: str = ""    # (4) IAT, syscalls, libc autorisée
    patch_chaud: str = ""          # (5) bascule atomique, invalidation du cache I
    moteur_notation: str = ""      # (6) notation, vérificateur de round-trip
    granularite_blocs: str = ""    # (7) granularité, padding, adresses stables
    hors_modele: list[str] = field(default_factory=list)  # CE QUI N'EST PAS MODÉLISÉ

    def complet(self) -> bool:
        return all([self.isa_types, self.abi_appel, self.format_exec,
                    self.interface_systeme, self.patch_chaud,
                    self.moteur_notation, self.granularite_blocs])

    def dictionnaire(self) -> dict:
        return asdict(self)


@dataclass
class EtapeScenario:
    """Une étape du scénario : l'identifiant (T0, T1, …) et son libellé."""
    identifiant: str
    libelle: str


@dataclass
class SchemaTemoin:
    """Le schéma de témoin : le format des lignes du journal terrain.

    `entete`            : le motif de la première ligne (l'identité du témoin) ;
    `ligne_empreinte`   : le motif de la ligne qui ASSERT l'empreinte de la pièce ;
    `ligne_echec`       : le motif d'un échec nommé (la classe entre crochets) ;
    `ligne_verdict_vert`: le motif du verdict final vert ;
    `fenetre_sondes`     : (première, dernière) ligne où les sondes contractualisées
                          vivent légitimement (l'instrumentation a SA fenêtre) ;
    `ligne_sonde`        : le motif d'une ligne de sonde.
    """
    entete: str = r"^=== .* ===\s*$"
    ligne_empreinte: str = r"sha256 ([0-9a-f]{8,})"
    ligne_echec: str = r"ÉCHEC NOMMÉ \[([^\]]+)\] ?: ?(.*)"
    ligne_verdict_vert: str = r"=== .* : VERT .* ==="
    ligne_sonde: str = r"^\[sonde\] (.*)"
    fenetre_sondes: tuple[str, str] = ("[S0]", "[sonde]")


@dataclass
class ContratDEntree:
    """LE CONTRAT D'ENTRÉE MINIMAL — quatre entrées, rien d'autre."""
    binaire_cible: str                       # le nom de la pièce exécutée au terrain
    empreinte_cible: str                     # l'empreinte attendue (hex sha256, préfixe accepté)
    modele_environnement: ModeleEnvironnement
    scenario: list[EtapeScenario]
    schema_temoin: SchemaTemoin
    empreinte_journal: str = ""              # L'ARCHIVE BRUTE : l'empreinte du journal
                                             # archivé (élément 5) — vide = non exigée

    def dictionnaire(self) -> dict:
        return {
            "binaire_cible": self.binaire_cible,
            "empreinte_cible": self.empreinte_cible,
            "modele_environnement": self.modele_environnement.dictionnaire(),
            "scenario": [asdict(e) for e in self.scenario],
            "schema_temoin": asdict(self.schema_temoin),
            "empreinte_journal": self.empreinte_journal,
        }


# ---------------------------------------------------------------------------
# LES VERDICTS
# ---------------------------------------------------------------------------

@dataclass
class Verdict:
    """Le verdict recomposé DEPUIS LE JOURNAL SEUL (la lecture asymétrique).

    `mort`             : None si le run est vert ; sinon le couple
                         (dernière preuve visible, prochaine étape attendue) —
                         LA MORTALITÉ EST LOCALISÉE À L'INTERVALLE PRÈS ;
    `echec_nomme`      : la classe nommée par le terrain (entre crochets) et son
                         texte, si une ligne d'échec vit au journal ;
    `etapes_prouvees`  : les identifiants d'étapes qui portent AU MOINS une
                         ligne de preuve ;
    `etapes_attendues` : les identifiants du scénario (le contrat) ;
    `empreinte_assertee` : l'empreinte de la pièce ASSERTÉE au journal ;
    `sondes`           : les lignes de sonde vues dans la fenêtre contractualisée
                         (l'instrumentation), et celles HORS fenêtre (l'écart) ;
    `ligne_finale`     : la dernière ligne visible du journal (la preuve la plus
                         avancée — la localisation de toute mortalité).
    """
    run: str
    vert: bool
    mort: Optional[tuple[str, str]]
    echec_nomme: Optional[tuple[str, str]]
    etapes_prouvees: list[str]
    etapes_attendues: list[str]
    empreinte_assertee: Optional[str]
    sondes_fenetre: list[str]
    sondes_hors_fenetre: list[str]
    ligne_finale: str

    def dictionnaire(self) -> dict:
        d = asdict(self)
        d["mort"] = list(self.mort) if self.mort else None
        d["echec_nomme"] = list(self.echec_nomme) if self.echec_nomme else None
        return d


class RefusNomme(Exception):
    """Le refus nommé du module — jamais un diagnostic muet.

    Le porteur `code` nomme la classe du refus :
    ARCHIVE-MUTÉE (le journal ne recoupe pas l'empreinte d'archive) ;
    LECTURE-NON-JOURNAL (le document ne suit pas le schéma de témoin) ;
    EMPREINTE-ASSERTÉE-FAUSSE (la pièce assertée ≠ la pièce du contrat) ;
    CONTRAT-INCOMPLET (le modèle d'environnement n'a pas ses sept éléments) ;
    JOURNAL-VIDE (aucune ligne de preuve).
    """
    def __init__(self, code: str, detail: str):
        super().__init__(f"{code} : {detail}")
        self.code = code
        self.detail = detail


# ---------------------------------------------------------------------------
# L'ÉLÉMENT 5 : L'ARCHIVE BRUTE
# ---------------------------------------------------------------------------

def empreinte_archive(chemin: Path) -> str:
    """Le sha256 du journal TEL QUEL — octets d'origine, fins de ligne comprises."""
    h = hashlib.sha256()
    h.update(Path(chemin).read_bytes())
    return h.hexdigest()


# ---------------------------------------------------------------------------
# LES ÉLÉMENTS 1 ET 2 : LE JOURNAL D'EXÉCUTION, LA LECTURE ASYMETRIQUE
# ---------------------------------------------------------------------------

def _normaliser_octets(brut: bytes) -> str:
    """Décode le journal en préservant les lignes (CRLF ou LF, l'archive est brute)."""
    return brut.decode("utf-8", errors="replace")


def _etapes_depuis_lignes(lignes: list[str]) -> list[str]:
    """Les identifiants d'étapes [T*]/[S*] vus dans l'ordre d'écriture (append-only)."""
    vues, ordre = set(), []
    for l in lignes:
        m = re.match(r"^\[(T\d+|S\d+)\]", l)
        if m and m.group(1) not in vues:
            vues.add(m.group(1))
            ordre.append(m.group(1))
    return ordre


def verdict_depuis_journal(contrat: ContratDEntree, chemin_journal: Path) -> Verdict:
    """LA LECTURE ASYMETRIQUE : le verdict recomposé depuis LE JOURNAL SEUL.

    Le module lit UNIQUEMENT le journal archivé (et l'empreinte d'archive
    déclarée au contrat) : jamais un diagnostic du terrain, jamais un résumé,
    jamais une pièce. Tout écart reçoit son REFUS NOMMÉ.
    """
    chemin_journal = Path(chemin_journal)
    brut = chemin_journal.read_bytes()
    # (5) l'archive brute : l'empreinte du document, TEL QUEL
    if contrat.empreinte_journal:
        obtenue = hashlib.sha256(brut).hexdigest()
        if obtenue != contrat.empreinte_journal:
            raise RefusNomme(
                "ARCHIVE-MUTÉE",
                f"sha256 du journal {obtenue[:16]}… ≠ l'empreinte d'archive "
                f"{contrat.empreinte_journal[:16]}… — la preuve est le document, "
                "pas son résumé : UN SEUL octet muté refuse le run entier",
            )

    texte = _normaliser_octets(brut)
    lignes = [l for l in texte.splitlines() if l.strip()]
    sch = contrat.schema_temoin

    # le document suit-il le schéma de témoin ? (la lecture asymétrique n'accepte
    # QUE ce format — un verdict du terrain, un résumé, un courriel : refus)
    if not lignes or not re.search(sch.entete, lignes[0]):
        raise RefusNomme(
            "LECTURE-NON-JOURNAL",
            "le document ne suit pas le schéma de témoin (l'entête attend "
            f"{sch.entete!r}) — le module ne consomme QUE le journal",
        )
    if not contrat.modele_environnement.complet():
        manquants = [
            n for n, v in (
                ("isa_types", contrat.modele_environnement.isa_types),
                ("abi_appel", contrat.modele_environnement.abi_appel),
                ("format_exec", contrat.modele_environnement.format_exec),
                ("interface_systeme", contrat.modele_environnement.interface_systeme),
                ("patch_chaud", contrat.modele_environnement.patch_chaud),
                ("moteur_notation", contrat.modele_environnement.moteur_notation),
                ("granularite_blocs", contrat.modele_environnement.granularite_blocs),
            ) if not v
        ]
        raise RefusNomme(
            "CONTRAT-INCOMPLET",
            f"le modèle d'environnement n'a pas ses sept éléments : "
            f"manquent {', '.join(manquants)}",
        )

    preuves = [l for l in lignes if re.match(r"^\[(T\d+|S\d+)\]", l)]
    if not preuves:
        raise RefusNomme("JOURNAL-VIDE", "aucune ligne de preuve au journal")

    # les témoins d'antan mélangent NFC et NFD : les MOTIFS se normalisent en NFD
    # comme les lignes — la comparaison ne dépend jamais de la forme Unicode
    motif_echec = unicodedata.normalize("NFD", sch.ligne_echec)
    motif_empreinte = unicodedata.normalize("NFD", sch.ligne_empreinte)
    motif_verdict = unicodedata.normalize("NFD", sch.ligne_verdict_vert)

    # l'empreinte ASSERTÉE par le témoin (la pièce lue avant tout geste)
    empreinte_assertee = None
    for l in lignes:
        m = re.search(motif_empreinte, _sans_accent(l))
        if m:
            empreinte_assertee = m.group(1)
            break
    if empreinte_assertee:
        n = min(len(empreinte_assertee), len(contrat.empreinte_cible))
        if empreinte_assertee[:n] != contrat.empreinte_cible[:n]:
            raise RefusNomme(
                "EMPREINTE-ASSERTÉE-FAUSSE",
                f"la pièce assertée au journal ({empreinte_assertee[:16]}…) n'est pas "
                f"la pièce du contrat ({contrat.empreinte_cible[:16]}…)",
            )

    # (3) l'instrumentation contractualisée : les sondes dans LEUR fenêtre
    sondes_fenetre, sondes_hors = [], []
    en_fenetre = False
    for l in lignes:
        if l.startswith(contrat.schema_temoin.fenetre_sondes[0]):
            en_fenetre = True
        m = re.match(sch.ligne_sonde, l)
        if m:
            (sondes_fenetre if en_fenetre else sondes_hors).append(l)
    # une sonde journalise un FAIT (une position, une mesure, un refus nommé) —
    # jamais un succès nu : le motif exige un « : » porteur de fait
    for l in sondes_fenetre:
        if ":" not in l and "—" not in l:
            raise RefusNomme(
                "SONDE-SANS-FAIT",
                f"la sonde {l[:60]!r} ne journalise pas un fait — jamais un succès non prouvé",
            )

    # (1) le journal d'exécution : les étapes prouvées, l'échec nommé, la mortalité
    etapes_vues = _etapes_depuis_lignes(preuves)
    echec = None
    for l in lignes:
        m = re.search(motif_echec, _sans_accent(l))
        if m:
            echec = (unicodedata.normalize("NFC", m.group(1)),
                     unicodedata.normalize("NFC", m.group(2)).strip())
            break
    vert = (echec is None
            and bool(re.search(motif_verdict, _sans_accent(texte)))
            and set(e.identifiant for e in contrat.scenario
                    if e.identifiant.startswith("T")) <= set(etapes_vues))

    mort = None
    if not vert:
        # la dernière ligne visible localise la mortalité à l'intervalle près :
        # (la dernière preuve écrite, la prochaine étape attendue du contrat)
        attendues = [e.identifiant for e in contrat.scenario]
        prouvees = etapes_vues
        derniere = prouvees[-1] if prouvees else "(aucune)"
        prochaine = None
        for a in attendues:
            if a not in prouvees:
                prochaine = a
                break
        mort = (derniere, prochaine if prochaine else "(fin du scénario)")

    return Verdict(
        run=contrat.binaire_cible,
        vert=vert,
        mort=mort,
        echec_nomme=echec,
        etapes_prouvees=etapes_vues,
        etapes_attendues=[e.identifiant for e in contrat.scenario],
        empreinte_assertee=empreinte_assertee,
        sondes_fenetre=sondes_fenetre,
        sondes_hors_fenetre=sondes_hors,
        ligne_finale=lignes[-1],
    )


def _sans_accent(s: str) -> str:
    """Les témoins d'antan mélangent l'accentué et le décomposé (NFC/NFD) :
    la comparaison des motifs se fait sur la forme décomposée normalisée."""
    return unicodedata.normalize("NFD", s)


# ---------------------------------------------------------------------------
# L'ÉLÉMENT 3 (vérification de la promesse de retrait) : LE JOURNAL NOMINAL
# ---------------------------------------------------------------------------

def journal_nominal(contrat: ContratDEntree, chemin_journal: Path) -> list[str]:
    """La promesse de retrait des sondes, VÉRIFIABLE : le journal nominal est la
    séquence de preuves du scénario, TOUTE ligne parasite (une sonde oubliée
    après le vert) est un écart nommé."""
    verdict = verdict_depuis_journal(contrat, chemin_journal)
    parasites = []
    for l in verdict.sondes_fenetre + verdict.sondes_hors_fenetre:
        parasites.append(l)
    return parasites


# ---------------------------------------------------------------------------
# L'ÉLÉMENT 4 : LE DIFF CHIRURGICAL
# ---------------------------------------------------------------------------

def diff_chirurgical(piece_avant: Path, piece_apres: Path,
                     zones_autorisees: list[tuple[int, int]]) -> dict:
    """L'audit d'itération : AUCUN octet hors des zones autorisées ne bouge.

    `zones_autorisees` : la liste des intervalles [début, fin) (offsets octets)
    que l'itération déclare toucher (blocs révisés, chaînes, version, sommes).
    Retour : {"hors_zones": [(offset, avant, apres), …], "dans_zones": …} —
    une liste `hors_zones` NON VIDE est le refus de l'audit (l'héritage doit
    demeurer octet-identique hors des zones).
    """
    avant = Path(piece_avant).read_bytes()
    apres = Path(piece_apres).read_bytes()
    if len(avant) != len(apres):
        return {"hors_zones": [(-1, len(avant), len(apres))],
                "note": "les tailles diffèrent — hors zones par construction"}
    hors, dans = [], 0
    autorise = bytearray(len(avant))
    for debut, fin in zones_autorisees:
        for i in range(max(0, debut), min(len(autorise), fin)):
            autorise[i] = 1
    for i, (a, b) in enumerate(zip(avant, apres)):
        if a != b:
            if autorise[i]:
                dans += 1
            else:
                hors.append((i, a, b))
    return {"hors_zones": hors, "octets_dans_zones": dans}


# ---------------------------------------------------------------------------
# LE MANIFESTE
# ---------------------------------------------------------------------------

def manifeste(contrat: ContratDEntree, note: str = "") -> str:
    """Le manifeste du module : la déclaration JSON du contrat et des pertes."""
    doc = {
        "module": "noyau_terrain",
        "version": __version__,
        "elements": [
            "journal d'exécution",
            "lecture asymétrique",
            "instrumentation contractualisée",
            "diff chirurgical",
            "archive brute",
        ],
        "contrat_d_entree": contrat.dictionnaire(),
        "ce_que_le_decouplage_perd": [
            "l'intégrité scellée : l'empreinte de la pièce est ASSERTÉE au journal "
            "par le terrain, plus garantie par une chaîne de scellement hors-ligne",
            "la traçabilité de carte : les adresses scellées, la génération de "
            "carte et la lignée signée ne voyagent pas",
        ],
        "limites": [
            "le module reproduit une campagne connue par lecture de journaux "
            "archivés ; il ne découvre rien encore",
            "un run sans journal est un écart nommé, jamais un nombre reconstruit",
        ],
        "note": note,
    }
    return json.dumps(doc, ensure_ascii=False, indent=2)
