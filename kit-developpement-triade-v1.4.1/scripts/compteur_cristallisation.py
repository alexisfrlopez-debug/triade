#!/usr/bin/env python3
"""
compteur_cristallisation.py — l'instrument de cristallisation R6 (proposition
P8 du retour d'expérience VoixLocale-MC, D297 ; spécification TRIADE v0.16.0
§ 9 ; manuel agent v0.4.1).

R6 exige dix vérifications réussies pour rendre un bloc immuable. Jusqu'ici la
discipline était une consigne de session ; v0.16.0 en fait un instrument :

  - le compteur vit dans un état PERSISTÉ (frag-prf dans la vraie carte ;
    fichier JSON autonome pour ce contrôle générique) ;
  - un tour de vérification complet qui ÉCHOUE n'incrémente rien ;
  - le compteur plafonne au seuil (10 par défaut) : cristallisé = immuable,
    il ne compte plus ;
  - `immutabiliser` n'accorde l'état cristallise que si TOUTES les exigences
    du registre attendu sont au seuil — par fait de compteur, jamais par
    déclaration.

Usage :
  python3 compteur_cristallisation.py etat      [fichier.json]
  python3 compteur_cristallisation.py verifier <blocs> <commande...> [n] [fichier.json]
  python3 compteur_cristallisation.py immutabiliser [blocs] [fichier.json]
  python3 compteur_cristallisation.py --self-test

  <blocs> : liste d'identifiants séparés par des virgules (b7f3a9,ae21c8)
  <commande...> : la commande de vérification complète (verrou + oracle +
  conformité) — exit 0 = tour vert, sinon rien ne monte.

Codes : 0 = vert ; 1 = refus nommé ; 64 = usage.
"""
import json
import pathlib
import subprocess
import sys
import tempfile

SEUIL_DEFAUT = 10


def charger(chemin):
    p = pathlib.Path(chemin)
    if p.exists():
        return json.loads(p.read_text())
    return {'seuil': SEUIL_DEFAUT, 'compteurs': {}, 'etats': {}}


def sauver(chemin, etat):
    pathlib.Path(chemin).write_text(json.dumps(etat, indent=1, sort_keys=True))


def verifier(blocs, commande, n, chemin, seuil=SEUIL_DEFAUT):
    """n tours ; un tour VERT incrémente, un tour ROUGE n'incrémente rien."""
    etat = charger(chemin)
    etat['seuil'] = seuil
    verts = 0
    for tour in range(1, n + 1):
        r = subprocess.run(commande, capture_output=True, text=True)
        if r.returncode != 0:
            print('tour %d/%d : ROUGE (exit %d) — AUCUN compteur ne monte\n  %s'
                  % (tour, n, r.returncode, (r.stdout or r.stderr).strip()[:200]))
            sauver(chemin, etat)
            return 1
        verts += 1
        for b in blocs:
            precedent = etat['compteurs'].get(b, 0)
            etat['compteurs'][b] = min(seuil, precedent + 1)
        print('tour %d/%d : VERT — compteurs %s'
              % (tour, n, {b: etat['compteurs'][b] for b in blocs}))
        sauver(chemin, etat)
    print('\n%d tour(s) vert(s) consigné(s) dans %s' % (verts, chemin))
    return 0


def immutabiliser(blocs, chemin):
    etat = charger(chemin)
    seuil = etat.get('seuil', SEUIL_DEFAUT)
    manquants = [b for b in blocs if etat['compteurs'].get(b, 0) < seuil]
    if manquants:
        for b in manquants:
            print('REFUS %s : %d/%d vérifications — pas de cristallisation'
                  % (b, etat['compteurs'].get(b, 0), seuil))
        print('\nimmutabilisation REFUSÉE : %d bloc(s) sous le seuil' % len(manquants))
        return 1
    for b in blocs:
        if etat['etats'].get(b) != 'cristallise':
            etat['etats'][b] = 'cristallise'
    sauver(chemin, etat)
    print('cristallisation : %s — par fait de compteur, %d/%d'
          % (', '.join(blocs), seuil, seuil))
    return 0


def etat_lisible(chemin):
    etat = charger(chemin)
    seuil = etat.get('seuil', SEUIL_DEFAUT)
    if not etat['compteurs']:
        print('%s : aucun compteur — seuil %d' % (chemin, seuil))
        return 0
    for b, n in sorted(etat['compteurs'].items()):
        etat_b = etat['etats'].get(b, 'verifie')
        print('%-12s %2d/%d  %s' % (b, n, seuil, etat_b))
    return 0


# ---------------------------------------------------------------------------
# Autotest : trois tours verts cristallisent (seuil réduit à 3) ; un tour
# rouge n'incrémente rien ; l'immuabilisation de bonne foi est refusée tant
# que le seuil n'est pas atteint ; un bloc cristallisé ne compte plus.
# ---------------------------------------------------------------------------
def self_test():
    with tempfile.TemporaryDirectory() as d:
        chemin = pathlib.Path(d) / 'cristallisation.json'
        verts = 0
        # 1) trois tours verts -> compteur 3/3
        r = verifier(['a1', 'b2'], ['true'], 3, str(chemin), seuil=3)
        etat = charger(chemin)
        if r == 0 and etat['compteurs'] == {'a1': 3, 'b2': 3}:
            print('VERT  trois tours verts : compteurs au seuil')
            verts += 1
        else:
            print('ROUGE compteurs : %s' % etat['compteurs'])
        # 2) immutabiliser
        r = immutabiliser(['a1', 'b2'], str(chemin))
        etat = charger(chemin)
        if r == 0 and etat['etats'] == {'a1': 'cristallise', 'b2': 'cristallise'}:
            print('VERT  immutabilisation par fait de compteur')
            verts += 1
        else:
            print("ROUGE etats : %s" % etat['etats'])
        # 3) un tour rouge n'incrémente rien
        r = verifier(['a1'], ['sh', '-c', 'exit 1'], 1, str(chemin), seuil=3)
        if r == 1 and charger(chemin)['compteurs']['a1'] == 3:
            print('VERT  un tour rouge ne monte aucun compteur')
            verts += 1
        else:
            print("ROUGE le tour rouge a compté !")
        # 4) un bloc cristallisé ne compte plus (plafond)
        verifier(['a1'], ['true'], 1, str(chemin), seuil=3)
        if charger(chemin)['compteurs']['a1'] == 3:
            print('VERT  un bloc cristallisé plafonne (immuable)')
            verts += 1
        else:
            print("ROUGE le compteur a dépassé le seuil")
        # 5) immutabiliser de bonne foi refusé sous le seuil
        r = verifier(['c3'], ['true'], 1, str(chemin), seuil=3)
        r2 = immutabiliser(['c3'], str(chemin))
        if r2 == 1:
            print('VERT  immutabilisation sous le seuil REFUSÉE et nommée')
            verts += 1
        else:
            print("ROUGE immutabilisation accordée prématurément")
    print('\nautotest compteur_cristallisation : %d/5' % verts)
    return 0 if verts == 5 else 1


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 64
    if args[0] == '--self-test':
        return self_test()
    cmd = args[0]
    if cmd == 'etat':
        return etat_lisible(args[1] if len(args) > 1 else 'cristallisation.json')
    if cmd == 'verifier':
        if len(args) < 3:
            print('usage : verifier <blocs,c...> <commande...> [n] [fichier]', file=sys.stderr)
            return 64
        blocs = args[1].split(',')
        reste = args[2:]
        try:
            n = int(reste[-1]) if len(reste) > 2 and reste[-1].isdigit() else 1
        except ValueError:
            n = 1
        fin_fichier = reste[-1] if reste and not reste[-1].isdigit() else None
        commande = reste[:len(reste) - (2 if fin_fichier else 1)] \
            if len(reste) > 1 else reste
        fichier = fin_fichier or 'cristallisation.json'
        if len(reste) == 1:
            return 64
        return verifier(blocs, commande, n, fichier)
    if cmd == 'immutabiliser':
        if len(args) >= 2 and ',' in args[1]:
            blocs = args[1].split(',')
            fichier = args[2] if len(args) > 2 else 'cristallisation.json'
        elif len(args) >= 2:
            blocs = [args[1]]
            fichier = args[2] if len(args) > 2 else 'cristallisation.json'
        else:
            return 64
        return immutabiliser(blocs, fichier)
    print(__doc__)
    return 64


if __name__ == '__main__':
    sys.exit(main())
