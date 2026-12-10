#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cible_cf3.py — L'ADAPTATEUR CF3 POUR L'INSTRUMENT DE CONFORMANCE GÉNÉRATIVE
(l'atelier w37p6conformance, le chantier CH-12 P6 de la vague 37).

LE RÔLE. L'instrument général (conformance_generative.py) est AGNOSTIQUE de la
cible : il ne connaît que le CONTRAT (machine à états abstraite + implémentation
concrète + instance de test). La présente classe CibleCF3 RÉALISE ce contrat
pour le coffre CF3 : le modèle abstrait INJECTÉ (v150 d'antan / v153 étendu /
la copie de laboratoire mutée — le chemin passé au chargement), le coffre
CONCRET v06/coffre_cf3.py (jamais le coffre réel — la phrase de TEST publique
D192), et la table de correspondance abstrait→concret (le portage FIDÈLE du
harnais pbt_raffinement_v150.py : les gestes, les gardes, l'ordre de la
sentinelle, les journaux de verdict — OCTET POUR OCTET, pour que les condensés
reproduisent la campagne historique à la graine consignée).

LE CONTRAT (ce que l'instrument exige d'une cible — le manifeste vit au
conformance_generative.py) :
  charger_modele(chemin)      → module exposant etat_initial() / appliquer(s, a, genre)
  actions_offertes(s)         → [(action, poids)] — les tirages pondérés
  genre(action)               → 'protocole' | 'adversaire'
  instance_neuve(base, idx)   → l'instance de test (le coffre concret de test)
  pas(action, s, s2, inst, rng, journal) → (conforme, detail, fin)
  sig_écart(action, s, s2)    → la signature de classe de l'écart
  cle_classe(signature)       → la cle de regroupement (action|phase)

LA FRONTIÈRE CONSIGNÉE (la découverte historique de la campagne d'antan) : la
falsification du conteneur pendant une SESSION (phase brouillon, piège intègre)
— le modèle v150 REFUSE la règle (la garde exige le canonique), le concret
DÉTRUIT (la sentinelle court sur le canonique, pas sur le brouillon). Avec le
modèle v153 INJECTÉ, la garde devient trap_ok seul : la branche d'écart ne vit
plus, l'action est offerte aux deux phases — l'instrument confronte L'UN ou
L'AUTRE modèle à la MÊME implémentation concrète (c'est le point P6 : la
classification par la sonde d'extension).
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import pathlib
import shutil
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parent
sys.path.insert(0, str(REPO / "v06"))

import coffre_cf3 as cf3                                      # noqa: E402

PHRASE_TEST = (b"PHRASE-DE-TEST-PUBLIQUE-PBT-V150"
               b" - jamais une phrase reelle (D192)")
PHRASE_FAUSSE = b"phrase-erronee-pbt-v150 - jamais la vraie"

# le KDF déterministe mémoïsé (phrase, sel) → k_user — le portage du v150
_KDF_CACHE: dict[tuple[bytes, bytes], bytes] = {}
_KDF_ORIG = cf3.cle_utilisateur


def cle_utilisateur_memo(phrase: bytes, sel: bytes) -> bytes:
    cle = (phrase, sel)
    if cle not in _KDF_CACHE:
        _KDF_CACHE[cle] = _KDF_ORIG(phrase, sel)
    return _KDF_CACHE[cle]


cf3.cle_utilisateur = cle_utilisateur_memo      # un appel Argon2 par coffre


# ---------------------------------------------------------------------------
# le coffre de test concret (le portage fidèle de CoffreTest du v150)
# ---------------------------------------------------------------------------

class CoffreTest:
    """Un coffre CONCRET de test : conteneur + média de piège + relèves."""

    def __init__(self, base: pathlib.Path, nom: str):
        self.dossier = base / nom
        shutil.rmtree(self.dossier, ignore_errors=True)  # résidu d'un run tué
        self.dossier.mkdir(parents=True)
        self.piege_dir = self.dossier / "media-piege"
        self.piege_dir.mkdir()
        self.conteneur = str(self.dossier / "coffre-cf3.bin")
        self.snapshots: dict[int, tuple[bytes, bytes]] = {}   # époque → (conteneur, piège)
        self.piege_supprime = False    # le piège COURANT supprimé (falsifie)
        self.session = None            # la Session ouverte (phase brouillon)

    # -- les observations --
    def epoque(self):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                return cf3.statut(self.conteneur)["epoque"]
        except cf3.ErreurCoffre:
            return None

    def vivant(self) -> bool:
        return pathlib.Path(self.conteneur).is_file()

    def nb_pv(self) -> int:
        pv_dir = cf3.chemin_pv_dir(self.conteneur)
        return len(list(pathlib.Path(pv_dir).glob("pv-*.txt"))) \
            if pathlib.Path(pv_dir).is_dir() else 0

    def nb_pieges(self) -> int:
        return len(list(self.piege_dir.glob("*")))

    def piege_path(self, epoque: int) -> str:
        return cf3.chemin_piege(str(self.piege_dir), epoque)

    def brouillon_existe(self) -> bool:
        return pathlib.Path(cf3.chemin_brouillon(self.conteneur)).is_file()

    # -- les gestes --
    def instant(self):
        with contextlib.redirect_stdout(io.StringIO()):
            cf3.init(PHRASE_TEST, str(self.piege_dir),
                     description="pbt v150", conteneur_chemin=self.conteneur)
        self.snapshot(1)

    def snapshot(self, epoque: int):
        self.snapshots[epoque] = (
            pathlib.Path(self.conteneur).read_bytes(),
            pathlib.Path(self.piege_path(epoque)).read_bytes())

    def flip_bit_conteneur(self):
        blob = bytearray(pathlib.Path(self.conteneur).read_bytes())
        blob[-1] ^= 0x01
        pathlib.Path(self.conteneur).write_bytes(bytes(blob))

    def corrompre_piege(self, epoque: int):
        piege = pathlib.Path(self.piege_path(epoque))
        lignes = piege.read_text("ascii").splitlines()
        lignes[-1] = ("0" if lignes[-1][0] != "0" else "1") + lignes[-1][1:]
        piege.write_text("\n".join(lignes) + "\n", "ascii")

    def supprimer_piege(self, epoque: int):
        p = pathlib.Path(self.piege_path(epoque))
        if p.is_file():
            p.unlink()
        self.piege_supprime = True


def exce(fonction, *args, **kwargs):
    """Exécute et retourne ('ok', résultat) ou ('exc', exception).
    Les flux du coffre (stdout ET stderr) sont capturés : les verdicts
    vivent dans le retour, pas dans les journaux du coffre."""
    try:
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            return ("ok", fonction(*args, **kwargs))
    except Exception as exc:  # noqa: BLE001 — le verdict EST l'exception
        return ("exc", exc)


# ---------------------------------------------------------------------------
# LA CIBLE — le contrat réalisé pour CF3
# ---------------------------------------------------------------------------

class CibleCF3:
    nom = "cf3"
    phrases = {"honnête": PHRASE_TEST, "erronée": PHRASE_FAUSSE}

    def __init__(self, chemin_modele: str):
        self.modele = self.charger_modele(chemin_modele)
        self.ELEMENTS = self.modele.ELEMENTS

    def charger_modele(self, chemin: str):
        p = pathlib.Path(chemin).resolve()
        spec = importlib.util.spec_from_file_location(f"modele_{p.stem}", p)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def genre(self, action: str) -> str:
        return "adversaire" if action.startswith(
            ("vole_", "falsifie_", "rejoue_")) else "protocole"

    def actions_offertes(self, s) -> list[tuple[str, int]]:
        e, phase = s[0], s[1]
        offres: list[tuple[str, int]] = []
        if phase == "canonique":
            offres += [("ouvrir_correct", 2), ("ouvrir_phrase_erronée", 1),
                       ("verifier", 1), ("crash_pendant_session", 1)]
            if e > 1:
                offres += [("ouvrir_ancien_couple", 1)]
        else:
            offres += [("clôturer_correcte", 2), ("clôturer_phrase_erronée", 1),
                       ("crash_pendant_session", 1)]
        offres += [("vole_K_user", 1), ("vole_S_serrure", 1), ("vole_S_piège", 1),
                   ("falsifie_conteneur", 1), ("falsifie_piège", 1),
                   ("rejoue_époque_passée", 1)]
        return offres

    def instance_neuve(self, base: pathlib.Path, idx: int) -> CoffreTest:
        return CoffreTest(base, f"t{idx}")

    def sig_écart(self, action, s, s2) -> str:
        """La signature de classe d'un écart (pour le regroupement)."""
        return (f"{action}|phase={s[1]}|trap={s[3]}|"
                f"seuil={len(s[2] & self.ELEMENTS)}")

    def cle_classe(self, signature: str) -> str:
        return "|".join(signature.split("|")[:2])   # action|phase

    # ------------------------------------------------------------------
    # LE PAS — le portage fidèle de pas() du v150 (s2 INJECTÉ par
    # l'instrument : modele.appliquer(s, action, genre(action)))
    # ------------------------------------------------------------------

    def pas(self, action, s, s2, c: CoffreTest, rng, journal: list):
        """Retourne (conforme, detail, fin) — les lignes de journal
        appendées (le format du v150, octet pour octet)."""
        e, phase = s[0], s[1]
        conforme = True
        detail = ""
        fin = False

        def jg(texte):
            journal.append(f"{action}:{texte}")

        if action in ("vole_K_user", "vole_S_serrure", "vole_S_piège"):
            # geste abstrait ; la contrepartie vit aux ouvertures
            jg("savoir adverse" if s2 is not None else "refusé")
            if s2 is None:
                conforme, detail = False, "un vol ne peut pas être refusé"

        elif action == "falsifie_conteneur":
            pieges_avant = c.nb_pieges()
            c.flip_bit_conteneur()
            r = exce(cf3.ouvrir, c.conteneur, c.piege_path(e), PHRASE_TEST)
            if s2 is not None:
                # le modèle : destruction LOCALE — le concret DOIT détruire
                ok = (r[0] == "exc" and isinstance(r[1], cf3.ErreurCoffre)
                      and not c.vivant() and c.nb_pv() == 1
                      and c.nb_pieges() == pieges_avant)
                conforme, fin = ok, True
                detail = ("destruction LOCALE + PV, média INTACT" if ok
                          else f"attendu detruit=True ; concret {r[0]} "
                               f"{str(r[1])[:60]} vivant={c.vivant()} "
                               f"PV={c.nb_pv()}")
                jg("detruit" if ok else "ÉCART-destruction")
            elif not s[3]:   # refusé : piège indisponible (trap_ok=False)
                ok = (r[0] == "exc" and isinstance(r[1], cf3.ErreurCoffre)
                      and c.vivant() and c.nb_pv() == 0)
                conforme = ok
                detail = ("la PORTE refuse : le bit altéré ne franchit jamais "
                          "l'empreinte" if ok else
                          f"attendu refus bénin ; concret {r[0]} "
                          f"{str(r[1])[:60]}")
                jg("refus-piège" if ok else "ÉCART-refus-piège")
            else:
                # refusé pour PHASE=brouillon, piège intègre : le concret
                # DÉTRUIT (la sentinelle court sur le canonique) — L'ÉCART
                # ATTENDU, la découverte consignée de la campagne d'antan
                detruit_concret = (r[0] == "exc" and not c.vivant()
                                   and c.nb_pv() == 1)
                conforme, fin = False, True
                detail = ("ÉCART CLASSE brouillon-falsification : le modèle "
                          "refuse (garde canonique), le concret DÉTRUIT "
                          "(sentinelle sur le canonique, PV=1, média intact) — "
                          "P3/P4 non en cause : destruction PROUVÉE et LOCALE"
                          if detruit_concret else
                          f"ÉCART brouillon : concret inattendu {r[0]} "
                          f"{str(r[1])[:60]}")
                jg("ÉCART-brouillon-falsification")

        elif action == "falsifie_piège":
            if s2 is not None:
                mode = rng.choice(["corrompt", "supprime"])
                if mode == "corrompt":
                    c.corrompre_piege(e)
                else:
                    c.supprimer_piege(e)
                r = exce(cf3.ouvrir, c.conteneur, c.piege_path(e), PHRASE_TEST)
                ok = (r[0] == "exc" and isinstance(r[1], cf3.ErreurCoffre)
                      and c.vivant() and c.nb_pv() == 0
                      and c.epoque() == e)
                conforme = ok
                detail = (f"tag {mode} → la PORTE refuse SANS destruction"
                          if ok else f"attendu refus bénin ; {str(r[1])[:60]}")
                jg(f"{mode}-refus" if ok else "ÉCART")
            else:
                jg("déjà indisponible")
                conforme = c.vivant() and c.nb_pv() == 0

        elif action == "rejoue_époque_passée":
            if s2 is not None:
                eo = rng.choice([x for x in sorted(c.snapshots) if x < e])
                conteneur_cur = pathlib.Path(c.conteneur).read_bytes()
                piege_cur_existe = pathlib.Path(c.piege_path(e)).is_file()
                piege_cur = (pathlib.Path(c.piege_path(e)).read_bytes()
                             if piege_cur_existe else None)
                pathlib.Path(c.conteneur).write_bytes(c.snapshots[eo][0])
                pathlib.Path(c.piege_path(eo)).write_bytes(c.snapshots[eo][1])
                r = exce(cf3.ouvrir, c.conteneur, c.piege_path(eo), PHRASE_TEST)
                # restauration de l'état courant (conteneur + piège courant)
                pathlib.Path(c.conteneur).write_bytes(conteneur_cur)
                if piege_cur_existe:
                    pathlib.Path(c.piege_path(e)).write_bytes(piege_cur)
                ok = (r[0] == "exc" and "RETOUR EN ARRIÈRE" in str(r[1])
                      and c.vivant() and c.nb_pv() == 0 and c.epoque() == e)
                conforme = ok
                detail = (f"couple d'époque {eo} restauré → RETOUR EN ARRIÈRE, "
                          "état inchangé" if ok else
                          f"attendu RETOUR EN ARRIÈRE ; {str(r[1])[:60]}")
                jg("rejeté-nommé" if ok else "ÉCART")
            else:
                jg("rien à rejouer (e=1)")
                conforme = c.vivant() and c.nb_pv() == 0

        elif action == "ouvrir_correct":
            if not s[3]:   # piège indisponible : la PORTE
                r = exce(cf3.ouvrir, c.conteneur, c.piege_path(e), PHRASE_TEST)
                ok = (r[0] == "exc" and isinstance(r[1], cf3.ErreurCoffre)
                      and c.vivant() and c.nb_pv() == 0)
                conforme = ok
                detail = ("la PORTE refuse (piège indisponible)" if ok
                          else f"attendu refus porte ; {str(r[1])[:60]}")
                jg("refus-piège" if ok else "ÉCART")
            elif s2 is None:   # K_user volé seul : le KEK indérivable
                blob = pathlib.Path(c.conteneur).read_bytes()
                entete = cf3.parser_entete(blob)
                k_user = cle_utilisateur_memo(PHRASE_TEST, entete["sel_argon"])
                faux_v = rng.randbytes(32)
                if cf3.derive_verif(k_user, faux_v, entete["sel_hkdf"]) \
                        == entete["verif"]:
                    conforme, detail = False, ("une moitié forgée PASSE le "
                                               "verif — IMPOSSIBLE (P1 rompue)")
                else:
                    detail = "le KEK indérivable : verif jamais atteint (P1)"
                jg("refus-seuil" if conforme else "ÉCART-P1")
            else:
                r = exce(cf3.ouvrir, c.conteneur, c.piege_path(e), PHRASE_TEST)
                session = r[1] if r[0] == "ok" else None
                lu = None
                if session is not None:
                    with contextlib.redirect_stdout(io.StringIO()):
                        lu = session.lire()
                ok = (session is not None and session.epoque == e
                      and c.vivant() and c.nb_pv() == 0 and lu is not None
                      and c.brouillon_existe())
                conforme = ok
                c.session = session
                detail = ("session époque " + str(e) + " ; le clair LU"
                          + (" — le vol au seuil COMPLET" if s2[5] else "")
                          if ok else f"attendu session ; {r[0]} {str(r[1])[:60]}")
                jg("session" if ok else "ÉCART")

        elif action == "ouvrir_phrase_erronée":
            r = exce(cf3.ouvrir, c.conteneur, c.piege_path(e), PHRASE_FAUSSE)
            if s[3]:   # piège intègre : PhraseErronee
                ok = (r[0] == "exc" and isinstance(r[1], cf3.PhraseErronee)
                      and c.vivant() and c.nb_pv() == 0 and c.epoque() == e)
                detail = "PhraseErronee, RIEN détruit (P3)" if ok \
                    else f"attendu PhraseErronee ; {str(r[1])[:60]}"
            else:      # la PORTE (le piège indisponible passe AVANT la phrase)
                ok = (r[0] == "exc" and isinstance(r[1], cf3.ErreurCoffre)
                      and c.vivant() and c.nb_pv() == 0)
                detail = ("la PORTE refuse avant la phrase (le piège "
                          "indisponible — le modèle dit : état inchangé)"
                          if ok else f"attendu refus porte ; {str(r[1])[:60]}")
            conforme = ok
            jg("phrase-erronée" if ok else "ÉCART")

        elif action == "ouvrir_ancien_couple":
            eo = rng.choice([x for x in sorted(c.snapshots) if x < e])
            r = exce(cf3.ouvrir, c.conteneur, c.piege_path(eo), PHRASE_TEST)
            ok = (r[0] == "exc" and "PÉRIMÉ" in str(r[1])
                  and c.vivant() and c.nb_pv() == 0 and c.epoque() == e)
            conforme = ok
            detail = (f"piège d'époque {eo} contre conteneur {e} → PÉRIMÉ"
                      if ok else f"attendu PÉRIMÉ ; {str(r[1])[:60]}")
            jg("périmé" if ok else "ÉCART")

        elif action == "verifier":
            r = exce(cf3.verifier, c.conteneur, c.piege_path(e), PHRASE_TEST)
            if s[3]:
                ok = (r[0] == "ok" and r[1]["epoque"] == e
                      and c.vivant() and c.nb_pv() == 0)
                detail = f"VERT époque {e}" if ok \
                    else f"attendu VERT ; {r[0]} {str(r[1])[:60]}"
            else:
                ok = (r[0] == "exc" and isinstance(r[1], cf3.ErreurCoffre)
                      and c.vivant() and c.nb_pv() == 0)
                detail = "la PORTE refuse (piège indisponible)" if ok \
                    else f"attendu refus porte ; {str(r[1])[:60]}"
            conforme = ok
            jg("vert" if ok else "ÉCART")

        elif action == "crash_pendant_session":
            if phase == "brouillon" and c.session is not None:
                with contextlib.redirect_stdout(io.StringIO()):
                    c.session.abandonner()
                c.session = None
                ok = (c.vivant() and c.epoque() == e and not c.brouillon_existe())
                detail = "abandonner() : le brouillon meurt, l'époque tient"
            else:
                ok = c.vivant() and c.epoque() == e
                detail = "no-op au canonique (le modèle : identité)"
            conforme = ok
            jg("crash" if ok else "ÉCART")

        elif action == "clôturer_correcte":
            r = exce(cf3.fermer, c.session, PHRASE_TEST, str(c.piege_dir)) \
                if c.session is not None else ("exc", "pas de session")
            if s2 is not None:
                ok = (r[0] == "ok" and r[1]["epoque"] == e + 1
                      and c.vivant() and c.nb_pv() == 0
                      and pathlib.Path(c.piege_path(e + 1)).is_file()
                      and not c.brouillon_existe())
                if ok:
                    c.session = None
                    c.piege_supprime = False    # le piège NEUF est posé
                    c.snapshot(e + 1)
                    detail = f"fermer : époque {e}→{e + 1} SANS plafond"
                else:
                    detail = f"attendu e={e + 1} ; {r[0]} {str(r[1])[:60]}"
            else:   # refusée : la PORTE (piège indisponible)
                ok = (r[0] == "exc" and isinstance(r[1], cf3.ErreurCoffre)
                      and c.vivant() and c.epoque() == e
                      and c.nb_pv() == 0
                      and not pathlib.Path(c.piege_path(e + 1)).is_file())
                detail = ("la PORTE refuse : AUCUN scellement" if ok
                          else f"attendu refus ; {str(r[1])[:60]}")
            conforme = ok
            jg("clôture" if ok else "ÉCART")

        elif action == "clôturer_phrase_erronée":
            r = exce(cf3.fermer, c.session, PHRASE_FAUSSE, str(c.piege_dir)) \
                if c.session is not None else ("exc", "pas de session")
            ok = (r[0] == "exc" and c.vivant() and c.epoque() == e
                  and c.nb_pv() == 0
                  and not pathlib.Path(c.piege_path(e + 1)).is_file())
            conforme = ok
            detail = ("PhraseErronee (ou la PORTE) : AUCUN scellement" if ok
                      else f"attendu refus bénin ; {str(r[1])[:60]}")
            jg("phrase-erronée-clôture" if ok else "ÉCART")

        else:
            conforme, detail = False, f"action INCONNUE {action}"
            jg("inconnue")

        # la contre-vérification permanente (l'état concret ↔ l'abstrait,
        # à L'ÉTAT POST-PAS : s2 si l'action vit, s sinon)
        s_ref = s2 if s2 is not None else s
        if c.vivant():
            if c.epoque() != s_ref[0]:
                conforme, detail = False, \
                    f"ÉPOQUE divergente : concret {c.epoque()} ≠ modèle {s_ref[0]}"
            attendu_pv = 1 if (s_ref[7]) else 0
            if c.nb_pv() != attendu_pv:
                conforme, detail = False, \
                    f"PV divergent : {c.nb_pv()} ≠ {attendu_pv}"
            if c.brouillon_existe() != (s_ref[1] == "brouillon"):
                conforme, detail = False, \
                    (f"PHASE divergente : brouillon={c.brouillon_existe()} "
                     f"≠ modèle {s_ref[1]}")
        return conforme, detail, fin


CIBLE = CibleCF3   # le nom que l'instrument résout
