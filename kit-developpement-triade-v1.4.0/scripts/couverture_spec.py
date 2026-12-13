#!/usr/bin/env python3
"""
couverture_spec.py — contrôle de couverture de spécification (proposition P3,
retour d'expérience VoixLocale-MC, D292 ; spécification TRIADE v0.16.0 § 2.2).

La leçon fondatrice : quand l'oracle ET le binaire partagent la même omission,
15 000 cas différentiels restent verts — la différentielle valide la conformité
au modèle, jamais la complétude du modèle. Le remède est mécanique :

  chaque post-condition (Qn), invariant (In) et cas d'échec (En) d'une
  spécification I doit être RELIÉ par identifiant à au moins un vecteur nommé
  (Vn) du champ Vecteurs ; et un vecteur qui ne référence aucune exigence est
  orphelin. La liaison s'écrit DANS la spécification (règle de rédaction
  v0.15 devenue contrôle v0.16 : « verrouille Q2 », « rejette E1 »).

Le contrôle lit le gabarit § 2.2 de la spécification (Identifiant, Contrat
pre/post/inv, Échecs, Vecteurs) — l'oracle et le binaire ne sont pas lus :
c'est le point (D10/D17 : l'oracle dérive de I, jamais l'inverse).

Usage :
  python3 couverture_spec.py <fichier.md | dossier>
  python3 couverture_spec.py --self-test

Codes : 0 = couverture verte ; 1 = exigences non reliées nommées ; 64 = usage.
"""
import pathlib
import re
import sys

CHAMPS = re.compile(r'^(pre|post|inv|Echecs|Échecs|Vecteurs|Fixtures|Provenance|'
                    r'Decisions|Décisions|Intention|Contrat)\s*:', re.IGNORECASE)
EXIGENCE = re.compile(r'\b([QIP]\d+)\b')          # Q1 Q2…, I1 I2…, P1 P2…
ECHEC = re.compile(r'\b(E\d+)\b')                 # E1 E2…
VECTEUR = re.compile(r'\b(V\d+)\b')


def parser_spec(texte):
    """Extrait (identifiant, exigences, echecs, vecteurs) du gabarit § 2.2.

    exigences : ids Qn/In/Pn trouvés dans les blocs Contrat (pre/post/inv) ;
    echecs : ids En du bloc Échecs ; vecteurs : {Vn : texte de la ligne}.
    """
    ident = ''
    exigences, echecs, vecteurs = set(), set(), {}
    bloc = None
    for ln in texte.splitlines():
        ligne = ln.strip()
        m = re.match(r'^([A-Z]{3}-\d+)\s', ligne)
        if m:
            ident = m.group(1)
            continue
        m = CHAMPS.match(ligne)
        if m:
            bloc = m.group(1).lower()
            reste = ligne[m.end():]
        elif bloc and (ligne.startswith('E') or ligne.startswith('V')):
            reste = ligne
        else:
            continue
        if bloc in ('pre', 'post', 'inv'):
            exigences |= set(EXIGENCE.findall(reste))
        elif bloc in ('echecs', 'échecs'):
            echecs |= set(ECHEC.findall(reste))
        elif bloc == 'vecteurs':
            for vm in VECTEUR.finditer(reste):
                # la ligne du vecteur : tout ce qui suit l'identifiant
                debut = reste.find(vm.group(0))
                vecteurs[vm.group(0)] = reste[debut:].strip()
    return ident, exigences, echecs, vecteurs


def couvrir(texte):
    """Renvoie (exigences_non_reliees, echecs_non_relies, vecteurs_orphelins)."""
    _, exigences, echecs, vecteurs = parser_spec(texte)
    corpus_vecteurs = '\n'.join(vecteurs.values())
    reliees = set(EXIGENCE.findall(corpus_vecteurs)) | set(ECHEC.findall(corpus_vecteurs))
    non_relies = sorted(exigences - reliees, key=lambda x: (x[0], int(x[1:])))
    echecs_non_relies = sorted(echecs - reliees, key=lambda x: int(x[1:]))
    orphelins = []
    for vid, vtexte in vecteurs.items():
        if not (EXIGENCE.search(vtexte) or ECHEC.search(vtexte)):
            orphelins.append(vid)
    return non_relies, echecs_non_relies, sorted(orphelins)


def verifier(chemin):
    """Renvoie la liste des manquements nommés d'un fichier de spécification."""
    manquements = []
    non_relies, echecs_nr, orphelins = couvrir(pathlib.Path(chemin).read_text())
    for q in non_relies:
        manquements.append('%s : exigence %s sans vecteur qui la référence' % (chemin, q))
    for e in echecs_nr:
        manquements.append('%s : cas d\'échec %s sans vecteur de rejet qui le référence'
                            % (chemin, e))
    for v in orphelins:
        manquements.append('%s : vecteur %s orphelin — référence l\'exigence exercée'
                            % (chemin, v))
    return manquements


# ---------------------------------------------------------------------------
# Autotest : la spec couverte passe, la spec trouée nomme ses trous.
# ---------------------------------------------------------------------------
SPEC_COUVERTE = """TST-01 . demonstration . revision 1
Intention : prouver le contrôle.
Contrat :
  pre : P1 entree valide
  post : Q1 sortie 42 ; Q2 arret propre
  inv : I1 r15 invariant
Echecs :
  E1 : entree absente -> arret propre 66
Vecteurs :
  V1 : execution simple (entree valide, P1) -> verrouille Q1
  V2 : entree absente -> rejette E1, verrouille Q2
  V3 : longue execution -> verrouille I1
"""

SPEC_TROUEE = """TST-02 . demonstration . revision 1
Intention : prouver que le contrôle nomme les trous.
Contrat :
  pre : P1 entree valide
  post : Q1 sortie 42 ; Q2 arret propre
Echecs :
  E1 : entree absente -> arret propre 66
Vecteurs :
  V1 : execution simple -> verrouille Q1
  V2 : executionfantome sans reference
"""


def self_test():
    verts = 0
    attendus = couvrir(SPEC_COUVERTE)
    if attendus == ([], [], []):
        print('VERT  spec couverte : zéro manquement')
        verts += 1
    else:
        print('ROUGE spec couverte déclare des manquements : %s' % (attendus,))
    non_relies, echecs_nr, orphelins = couvrir(SPEC_TROUEE)
    ok = non_relies == ['P1', 'Q2'] and echecs_nr == ['E1'] and orphelins == ['V2']
    print(('VERT  ' if ok else 'ROUGE ') +
          'spec trouée nommée : exigences %s, échecs %s, orphelins %s'
          % (non_relies, echecs_nr, orphelins))
    if ok:
        verts += 1
    print('\nautotest couverture_spec : %d/2' % verts)
    return 0 if verts == 2 else 1


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 64
    if sys.argv[1] == '--self-test':
        return self_test()
    cibles = []
    for arg in sys.argv[1:]:
        p = pathlib.Path(arg)
        if p.is_dir():
            cibles += sorted(p.glob('*.md'))
        elif p.is_file():
            cibles.append(p)
    if not cibles:
        print('aucune spécification trouvée', file=sys.stderr)
        return 64
    manquements = []
    for c in cibles:
        manquements += verifier(c)
    for m in manquements:
        print('NON-RELIÉ %s' % m)
    print('\n%d manquement(s) sur %d spécification(s) — la règle : chaque '
          'post-condition, invariant et cas d\'échec référencé par un vecteur '
          'nommé (écrit DANS la spec : « verrouille Qn », « rejette En »)'
          % (len(manquements), len(cibles)))
    return 1 if manquements else 0


if __name__ == '__main__':
    sys.exit(main())
