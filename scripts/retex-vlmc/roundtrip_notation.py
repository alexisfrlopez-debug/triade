#!/usr/bin/env python3
"""
roundtrip_notation.py — vérificateur de round-trip de notation avec COMPLÉTUDE
et DÉTERMINISME (proposition P6 du retour d'expérience VoixLocale-MC, D295 ;
manuel agent TRIADE v0.4.1 § 6 ; spécification v0.16.0).

Le round-trip de notation v0.15 vérifiait la comparaison exacte
octets → désassemblage → notation → ré-assemblage → octets. Il était ambigu
sur deux points, appris au recodage VoixLocale-MC :

  1. COMPLÉTUDE — l'assembleur peut JETER des lignes sans erreur (vecteur du
     défaut ent-01 : un `call $+5` silencieusement avalé). Le désassemblage
     doit rendre EXACTEMENT autant d'instructions que la notation en déclare,
     et couvrir EXACTEMENT la longueur des octets. Une ligne jetée = refus.

  2. DÉTERMINISME — un moteur de notation peut fuir de l'état entre
     assemblages (Keystone l'a fait : « Invalid operand » changeant d'humeur
     entre deux exécutions, tolérance intermittente à l'échelle SIB ×12).
     La stabilité s'exige, jamais la chance : chaque assemblage se fait
     DEUX FOIS avec des moteurs neufs, et les octets doivent être identiques.

Usage :
  python3 roundtrip_notation.py verifier <fichier.s>
  python3 roundtrip_notation.py tous-verifier [dossier] [--arch x86-64]
  python3 roundtrip_notation.py --self-test        (sans keystone/capstone)
  python3 roundtrip_notation.py --self-test-live   (avec keystone/capstone)

Codes : 0 = vert ; 1 = rouge ; 64 = usage ; 77 = SKIP (moteurs absents).
"""
import pathlib
import sys

INTERDITS = ('.globl', '.globally', '.global', '.section', '.text', '.data',
             '.bss', '.org', '.align', '.db', '.dw', '.dd', '.dq', '.byte',
             '.word', '.asciz', '.ascii', '.string', '.fill', '.space')


def nettoyer(texte):
    """(texte_net, nb_lignes_instructions) — refuse les directives."""
    lignes, instructions = [], 0
    for ln in texte.splitlines():
        code = ln.split(';')[0].split('#')[0].rstrip()
        if not code.strip():
            continue
        premier = code.strip().split()[0].lower()
        if premier in INTERDITS:
            raise ValueError('directive interdite dans la notation : %r' % code.strip())
        lignes.append(code)
        if not (code.strip().endswith(':') and ' ' not in code.strip()):
            instructions += 1
    return '\n'.join(lignes), instructions


def assembler_deux_fois(propre, assembler):
    """Assemble DEUX fois ; refuse la non-stabilité.

    L'assembleur fourni doit créer un moteur NEUF à chaque appel (l'état fuit
    entre assemblages — la fraîcheur du moteur est la moitié du contrôle :
    c'est le contrat de l'assembleur injecté, voir moteurs_live).
    Renvoie (octets, nb_lignes_asm) ; lève en cas d'écart entre les deux essais.
    """
    essais = []
    for _ in range(2):
        encodage, nb = assembler(propre)
        essais.append((bytes(encodage), nb))
    if essais[0] != essais[1]:
        raise ValueError('assembleur NON DÉTERMINISTE : deux assemblages '
                         'rendent des octets différents — écarte cet outillage')
    if essais[0][1] == 0:
        raise ValueError('notation vide')
    return essais[0]


def verifier_fichier(chemin, assembler, desassembler):
    """Round-trip intégral avec complétude. Renvoie (ok, detail)."""
    propre, nb_lignes = nettoyer(pathlib.Path(chemin).read_text())
    octets, _ = assembler_deux_fois(propre, assembler)
    instrs = list(desassembler(octets))
    couvert = sum(i[2] for i in instrs)            # (mnemo, ops, taille)
    if couvert != len(octets):
        return False, ('complétude de couverture : %d octets désassemblés pour %d '
                       '— désassemblage incomplet' % (couvert, len(octets)))
    if len(instrs) != nb_lignes:
        return False, ('complétude de comptage : %d instructions rendues pour %d lignes '
                       'de notation — ligne(s) jetée(s) en silence par l\'assembleur'
                       % (len(instrs), nb_lignes))
    renot = '\n'.join(('%s %s' % (i[0], i[1])).rstrip() for i in instrs)
    octets2, _ = assembler_deux_fois(renot, assembler)
    if octets2 != octets:
        k = next((k for k in range(min(len(octets), len(octets2)))
                  if octets[k] != octets2[k]), min(len(octets), len(octets2)))
        return False, ('divergence à l\'octet %d : %s != %s'
                       % (k, octets[k:k + 8].hex(), octets2[k:k + 8].hex()))
    return True, ('round-trip %d instructions, %d octets, identité stricte, '
                  'complétude et déterminisme verts'
                  % (len(instrs), len(octets)))


# ---------------------------------------------------------------------------
# Moteurs réels (keystone / capstone) — absents => SKIP honnête, pas un vert.
# ---------------------------------------------------------------------------
ARCHES = {'x86-64': ('KS_ARCH_X86', 'KS_MODE_64', 'CS_ARCH_X86', 'CS_MODE_64')}


def moteurs_live(arch='x86-64'):
    import keystone
    import capstone
    ks_arch, ks_mode, cs_arch, cs_mode = ARCHES[arch]
    ks_arch, ks_mode = getattr(keystone, ks_arch), getattr(keystone, ks_mode)

    def assembler(texte):
        ks = keystone.Ks(ks_arch, ks_mode)      # moteur NEUF à chaque appel
        enc, _ = ks.asm(texte)
        return enc, len(enc)

    def desassembler(octets):
        cs = capstone.Cs(getattr(capstone, cs_arch), getattr(capstone, cs_mode))
        for i in cs.disasm(octets, 0):
            yield (i.mnemonic, i.op_str, i.size)

    return assembler, desassembler


# ---------------------------------------------------------------------------
# Autotest SANS moteurs : la logique de complétude/déterminisme s'éprouve sur
# un moteur simulé qui jette une ligne (le défaut ent-01) et un moteur
# instable (le défaut Keystone vécu).
# ---------------------------------------------------------------------------
def self_test():
    class MoteurFidele:
        """Assembleur simulé fidèle : nop / ret / int3, par mnémonique."""

        def __call__(self, texte):
            octets, instrs = b'', []
            for ln in texte.splitlines():
                mn = ln.strip().split()[0] if ln.strip() else ''
                if mn == 'nop':
                    octets += b'\x90'
                    instrs.append(('nop', '', 1))
                elif mn == 'ret':
                    octets += b'\xc3'
                    instrs.append(('ret', '', 1))
                elif mn == 'int3':
                    octets += b'\xcc'
                    instrs.append(('int3', '', 1))
            return octets, len(instrs)

    class MoteurQuiJette:
        """Simule le défaut vécu : une ligne avalée SANS erreur."""

        def __call__(self, texte):
            octets, instrs = b'', []
            for ln in texte.splitlines():
                mn = ln.strip().split()[0] if ln.strip() else ''
                if mn == 'call':
                    continue                       # jetée silencieusement
                octets += b'\x90'
                instrs.append(('nop', '', 1))
            return octets, len(instrs)

    class MoteurInstable:
        """Simule l'état fuyant : rend des octets différents au 2e appel."""
        essais = 0

        def __call__(self, texte):
            MoteurInstable.essais += 1
            return (b'\x90' if MoteurInstable.essais == 1 else b'\xcc') * \
                max(1, len(texte.splitlines())), 1

    def desasm_sim(octets):
        for b in octets:
            yield {0x90: ('nop', '', 1), 0xc3: ('ret', '', 1),
                   0xcc: ('int3', '', 1)}.get(b, ('?', '', 1))

    import tempfile
    tmp = pathlib.Path(tempfile.mkdtemp())
    sain = tmp / 'sain.s'
    sain.write_text('nop\nret\n')
    ok, detail = verifier_fichier(sain, MoteurFidele(), desasm_sim)
    print(('VERT  ' if ok else 'ROUGE ') + 'notation saine : ' + detail)
    v1 = ok

    jetee = tmp / 'jetee.s'
    jetee.write_text('nop\ncall $+5\nret\n')
    ok, detail = verifier_fichier(jetee, MoteurQuiJette(), desasm_sim)
    attendu = not ok and 'jetée' in detail
    print(('VERT  ' if attendu else 'ROUGE ') + 'ligne jetée détectée : ' + detail)
    v2 = attendu

    instable = tmp / 'instable.s'
    instable.write_text('nop\n')
    try:
        verifier_fichier(instable, MoteurInstable(), desasm_sim)
        print('ROUGE moteur instable accepté — le déterminisme ne joue pas')
        v3 = False
    except ValueError as e:
        print('VERT  moteur non déterministe écarté : %s' % e)
        v3 = 'NON DÉTERMINISTE' in str(e)
    print('\nautotest roundtrip_notation : %d/3' % (v1 + v2 + v3))
    return 0 if (v1 and v2 and v3) else 1


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 64
    if args[0] == '--self-test':
        return self_test()
    try:
        assembler, desassembler = moteurs_live('x86-64')
    except ImportError:
        print("SKIP — keystone/capstone absents (pip install keystone-engine capstone)")
        return 77
    if args[0] == '--self-test-live':
        return self_test_live(assembler, desassembler)
    if args[0] == 'verifier':
        ok, detail = verifier_fichier(pathlib.Path(args[1]), assembler, desassembler)
        print(('VERDICT:VERT ' if ok else 'VERDICT:ROUGE ') + detail)
        return 0 if ok else 1
    if args[0] == 'tous-verifier':
        dossier = pathlib.Path(args[1]) if len(args) > 1 else pathlib.Path('notation')
        echecs = 0
        for s in sorted(dossier.glob('*.s')):
            ok, detail = verifier_fichier(s, assembler, desassembler)
            print(('OK ' if ok else 'ECHEC ') + '%-36s %s' % (s.name, '' if ok else detail))
            echecs += 0 if ok else 1
        print('\n' + ('TOUS VERTS' if echecs == 0 else '%d ROUGES' % echecs))
        return 1 if echecs else 0
    print(__doc__)
    return 64


def self_test_live(assembler, desassembler):
    import tempfile
    tmp = pathlib.Path(tempfile.mkdtemp()) / 'echantillon.s'
    tmp.write_text('mov rax, -1\nmov rbx, rax\nret\n')
    ok, detail = verifier_fichier(tmp, assembler, desassembler)
    print(('VERT  ' if ok else 'ROUGE ') + detail)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
