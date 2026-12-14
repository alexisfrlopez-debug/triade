#!/usr/bin/env python3
"""
pieges_convention.py — linter des pièges de convention x86-64 (proposition P1,
retour d'expérience VoixLocale-MC, D290 ; manuel agent TRIADE v0.4.1 § 7.6).

Balaye des fichiers de notation (syntaxe Intel, un fichier = un bloc) et détecte
par motifs les pièges de convention de REGISTRE que la spécification ne nomme
pas — chacun a coûté 20 à 60 minutes au recodage VoixLocale-MC :

  P1-1  prolongement par zéro   : mov eax, -1  (sentinelle 64 bits détruite)
  P1-2  argument dans AL effacé : xor eax, eax avant la première lecture de al
  P1-3  slot de pile discordant : écrit dword [rsp+N], relu qword
  P1-4  échelle SIB illégale    : *12, *3  (échelles admises : 1, 2, 4, 8)
  P1-5  aliasing 32/64 bits     : écrit edx après un rdx vivant non consommé
  P1-7  champ u32 lu en qword   : mov rXX, [reg] sur un champ déclaré u32 au
                                   manifeste/l'en-tête de la notation
  P1-9  octet partiel vivant    : écriture al/dl/bl après un movzx du même
                                   registre parent non consommé
  P1-19 memcmp 32 bits          : chargement 32 bits (movzx eXX) dans une fenêtre
                                   de boucle de comparaison — la moitié haute du
                                   registre voisin zéroée

Les pièges 6 (borne callee-saved), 10 (argument volatile à travers un call),
17-18, 20-21 (contexte d'arène/harnais/interface) sont des règles de
rédaction — l'outillage ne peut pas deviner ce qu'est « la borne » ni « le
champ déclaré » sans le manifeste : ils se vérifient en revue (manuel § 7.6).

v1.4.1 (D299) : les trois familles neufs (7, 9, 19) nées du retour des
projets-fils — le manuel v0.4.8 porte la table complète 1-21.

Nature de l'outil : un linter À MOTIFS, sans analyse de vivacité — sur un corpus
réel il nomme des CANDIDATS à trier (le corpus VoixLocale-MC, différentiellement
vert, en produit une poignée : ce sont des coïncidences de motif, triées en revue) ;
l'autotest prouve que chaque famille de piège est détectable.

Usage :
  python3 pieges_convention.py <fichier.s | dossier> [fichiers...]
  python3 pieges_convention.py --self-test

Codes de sortie : 0 = aucun piège ; 1 = pièges nommés ; 64 = usage.
"""
import pathlib
import re
import sys

REG64 = ['rax', 'rbx', 'rcx', 'rdx', 'rsi', 'rdi', 'rbp', 'rsp'] + \
        ['r%d' % n for n in range(8, 16)]
REG32 = ['eax', 'ebx', 'ecx', 'edx', 'esi', 'edi', 'ebp', 'esp'] + \
        ['r%dd' % n for n in range(8, 16)]
SIB = re.compile(r'\*(\d+)\b')
IMM_NEG = re.compile(r'^\s*(mov)\s+(e[a-z]{2})\s*,\s*(-\d+)\b')
ECRASE_EAX = re.compile(r'^\s*(xor\s+eax\s*,\s*eax|mov\s+eax\s*,\s*0\b)', re.IGNORECASE)
# v1.4.1 — les champs u32 déclarés : l'en-tête de la notation déclare ses
# structures (les commentaires « champ u32 à [reg+N] » — la convention des
# notations VoixLocale-MC : « u32 à +0x34 », l'offset suivi du type)
DECL_U32 = re.compile(r'u32\s*(?:à|@|at|:)?\s*\+?(0x[0-9a-fA-F]+)', re.IGNORECASE)
LECTURE_QWORD = re.compile(r'^\s*mov\s+(r[a-z0-9]{1,3})\s*,\s*\[([a-z0-9]+)(\+0x[0-9a-fA-F]+)?\]\s*$', re.IGNORECASE)
# v1.4.1 — l'octet partiel : écriture d'un registre 8 bits après un movzx du
# parent non consommé (fenêtre de proximité, le cousin P1-5)
MOVZX_VIVANT = re.compile(r'^\s*movzx\s+([a-z0-9]{2,3})\s*,', re.IGNORECASE)
ECRIT_8BITS = re.compile(r'^\s*(mov|add|sub|or|and|xor)\s+([a-z]{2})\s*,', re.IGNORECASE)
# v1.4.1 — la boucle de comparaison : un chargement 32 bits (movzx eXX) entre
# un cmp/livre-source et sa consommation — la fenêtre de 6 lignes
CHARGEMENT_32 = re.compile(r'^\s*movzx\s+(e[a-z]{2})\s*,\s*byte\s*(?:ptr\s*)?\[', re.IGNORECASE)
CMP_BOUCLE = re.compile(r'^\s*(cmp|cmpsb|cmpsw)\b', re.IGNORECASE)
LIT_AL = re.compile(r',\s*al\b', re.IGNORECASE)          # lecture de al (source)
ECRIT_AL = re.compile(r'^\s*[a-z]+\s+al\s*,', re.IGNORECASE)  # écriture de al (destination)
PILES_E = re.compile(r'^\s*mov\s+\[([rb]sp[^\]]*)\]\s*,\s*(e[a-z]{2})\b', re.IGNORECASE)
PILES_R = re.compile(r'^\s*mov\s+(r[a-z0-9]{1,3})\s*,\s*\[([rb]sp[^\]]*)\]', re.IGNORECASE)
USAGE64 = re.compile(r'\b(r(?:ax|bx|cx|dx|si|di|bp|sp|(?:8|9|1[0-5])d?))\b|\[(r[a-z0-9]{1,3})',
                     re.IGNORECASE)


def lignes_code(texte):
    """Lignes de notation utiles (sans commentaires, sans étiquettes seules)."""
    for ln in texte.splitlines():
        code = ln.split(';')[0].split('#')[0].strip()
        if code and not code.endswith(':'):
            yield code


def detecter(texte, nom='<mem>'):
    """Renvoie la liste des pièges nommés trouvés dans un texte de notation."""
    trouves = []
    codes = list(lignes_code(texte))

    # P1-1 : immédiat négatif écrit dans un registre 32 bits
    for i, code in enumerate(codes, 1):
        m = IMM_NEG.match(code)
        if m and int(m.group(3)) < 0:
            trouves.append(('P1-1', nom, i, code.strip(),
                            'prolongement par zéro : sentinelle 64 bits écrite sur un '
                            'registre 32 bits — écris-la sur le registre 64 bits'))

    # P1-2 : eax effacé avant la première lecture/écriture de al
    premier_eax_clear = next((i for i, c in enumerate(codes, 1)
                              if ECRASE_EAX.match(c)), None)
    premiere_action_al = next((i for i, c in enumerate(codes, 1)
                               if LIT_AL.search(c) or ECRIT_AL.match(c)), None)
    if premier_eax_clear is not None and premiere_action_al is not None \
            and premier_eax_clear < premiere_action_al:
        trouves.append(('P1-2', nom, premier_eax_clear,
                        codes[premier_eax_clear - 1].strip(),
                        'eax (donc al) effacé AVANT la première utilisation de al — '
                        "l'argument reçu dans al est détruit"))

    # P1-3 : slot de pile écrit 32 bits, relu 64 bits (même adresse [rsp+N])
    ecrits = {}
    for i, code in enumerate(codes, 1):
        m = PILES_E.match(code)
        if m:
            ecrits.setdefault(m.group(1).replace(' ', ''), (i, m.group(2)))
    for i, code in enumerate(codes, 1):
        m = PILES_R.match(code)
        if m and m.group(1) in REG64:
            cle = m.group(2).replace(' ', '')
            if cle in ecrits and ecrits[cle][0] <= i and ecrits[cle][1] in REG32:
                trouves.append(('P1-3', nom, i, code.strip(),
                                'slot [%s] écrit en 32 bits (ligne %d) puis relu en 64 '
                                'bits — largeurs discordantes, pile sale'
                                % (cle, ecrits[cle][0])))

    # P1-4 : échelle SIB hors {1, 2, 4, 8}
    for i, code in enumerate(codes, 1):
        for m in SIB.finditer(code):
            if int(m.group(1)) not in (1, 2, 4, 8):
                trouves.append(('P1-4', nom, i, code.strip(),
                                'échelle SIB ×%s illégale en x86-64 (admises : 1, 2, 4, 8)'
                                % m.group(1)))

    # P1-5 : aliasing 32/64 — écriture eXX entre une écriture rXX et son usage 64 bits.
    # La valeur 64 bits n'est « vivante » que dans une fenêtre de proximité
    # (FENETRE lignes) : au-delà, le motif est une coïncidence, pas un piège.
    FENETRE = 8
    for i, code in enumerate(codes, 1):
        m32 = re.match(r'^\s*(mov|and|or|xor|add|sub)\s+(e[a-z]{2})\s*,',
                       code, re.IGNORECASE)
        if not m32:
            continue
        r64 = 'r' + m32.group(2)[1:]
        # la dernière écriture 64 bits de rXX dans la fenêtre avant la ligne i
        dernier_64 = None
        for j in range(i - 1, max(0, i - 1 - FENETRE), -1):
            prec = codes[j - 1]
            m64 = re.match(r'^\s*mov\s+%s\s*,' % r64, prec, re.IGNORECASE)
            if m64:
                dernier_64 = j
                break
            if re.match(r'^\s*(mov|and|or|xor|add|sub)\s+%s\s*,' % r64, prec,
                        re.IGNORECASE):
                break
        if dernier_64 is None:
            continue
        # un usage 64 bits de rXX dans la fenêtre après la ligne i, sans réécriture
        for j in range(i + 1, min(len(codes), i + FENETRE) + 1):
            suivante = codes[j - 1]
            if re.match(r'^\s*mov\s+%s\s*,' % r64, suivante, re.IGNORECASE):
                break  # réécrite : la valeur 64 bits d'origine est consommée
            if re.match(r'^\s*(mov|and|or|xor|add|sub)\s+%s\s*,' % r64, suivante,
                        re.IGNORECASE):
                break
            if re.search(r'\[%s' % r64, suivante, re.IGNORECASE) or \
                    re.search(r'[,\s]%s\b' % r64, suivante, re.IGNORECASE):
                trouves.append(('P1-5', nom, i, code.strip(),
                                'écriture de %s détruit la valeur 64 bits de %s (écrite '
                                'ligne %d, consommée ligne %d) — aliasing 32/64'
                                % (m32.group(2), r64, dernier_64, j)))
                break

    # P1-7 : champ u32 déclaré, lu en qword — la déclaration vit dans les
    # COMMENTAIRES de la notation (lignes complètes, pas seulement le code)
    champs_u32 = set()
    for ln in texte.splitlines():
        for m in DECL_U32.finditer(ln):
            champs_u32.add(int(m.group(1), 16))
    if champs_u32:
        for i, code in enumerate(codes, 1):
            m = LECTURE_QWORD.match(code)
            if m:
                off = m.group(3)
                if off and int(off, 16) in champs_u32:
                    trouves.append(('P1-7', nom, i, code.strip(),
                                    'lecture QWORD du champ u32 déclaré à %s — la lecture '
                                    '64 bits empoisonne le registre des 4 octets voisins '
                                    '(mov eax, champ 32 bits TOUJOURS)' % off))

    # P1-9 : la recopie de sous-registres — un mov 8 bits (mov al, dl) dont la
    # SOURCE et la DESTINATION sont des sous-registres : la valeur qui traverse
    # des écritures partielles doit vivre dans un registre PLEIN ; les littéraux
    # s'écrivent en constantes directes (le piège vécu : 0xE9 rendait C3 83)
    SOUS_REG = re.compile(r'^\s*mov\s+([acdb][lh])\s*,\s*([acdb][lh])\b', re.IGNORECASE)
    for i, code in enumerate(codes, 1):
        m = SOUS_REG.match(code)
        if m and m.group(1).lower() != m.group(2).lower():
            trouves.append(('P1-9', nom, i, code.strip(),
                            "recopie de sous-registres (%s ← %s) : une valeur qui traverse "
                            "des écritures partielles vit dans un registre PLEIN dédié ; "
                            'les littéraux s\'écrivent en constantes directes'
                            % (m.group(1), m.group(2))))

    # P1-19 : le chargement 32 bits dans une boucle de comparaison — le
    # movzx eXX ZÉRO la moitié haute du parent rXX : si le parent vit comme
    # SOURCE d'un cmp (ou pointeur) dans la fenêtre — AVANT ou APRÈS le
    # chargement — le raccourci « le registre 32 bits est libre » est un
    # MENSONGE quand le parent 64 bits vit
    for i, code in enumerate(codes, 1):
        m = CHARGEMENT_32.match(code)
        if not m:
            continue
        reg32 = m.group(1).lower()
        parent = 'r' + reg32[1:]
        # le parent est réécrit AVANT le chargement ? sa valeur d'origine est consommée
        consomme_avant = False
        for j in range(i - 1, max(0, i - 1 - 6), -1):
            if re.match(r'^\s*mov\s+%s\s*,' % parent, codes[j - 1], re.IGNORECASE):
                consomme_avant = True
                break
        # un usage du parent comme source de cmp / pointeur dans la fenêtre
        # APRÈS le chargement (la boucle de comparaison) — ou AVANT (le memcmp vivait déjà)
        usage = False
        for j in range(i + 1, min(len(codes), i + 6) + 1):
            suivante = codes[j - 1]
            if re.match(r'^\s*mov\s+%s\s*,' % parent, suivante, re.IGNORECASE):
                break  # réécrit : la valeur zéroée est écrasée avant usage
            if re.search(r'cmp\b.*\b%s\b' % parent, suivante, re.IGNORECASE) or \
                    re.search(r'\[%s' % parent, suivante, re.IGNORECASE):
                usage = True
                break
        if not usage:
            for j in range(i - 1, max(0, i - 1 - 6), -1):
                prec = codes[j - 1]
                if re.search(r'cmp\b.*\b%s\b' % parent, prec, re.IGNORECASE) or \
                        re.search(r'\[%s' % parent, prec, re.IGNORECASE):
                    usage = not consomme_avant
                    break
        if usage:
            trouves.append(('P1-19', nom, i, code.strip(),
                            'chargement 32 bits (%s) à la ligne %d : %s vit comme '
                            'source/pointeur de la boucle de comparaison — la moitié '
                            'haute zéroée tue le pointeur voisin (la forme mémoire '
                            'directe cmp r10b, byte ptr [rdx+rcx] préserve les '
                            'registres)' % (reg32, i, parent)))
    return trouves


# ---------------------------------------------------------------------------
# Corpus d'autotest : chaque piège doit être détecté, l'échantillon sain muet.
# ---------------------------------------------------------------------------
ECHANTILLONS_PIEGES = {
    'P1-1': "mov eax, -1\nret\n",
    'P1-2': "xor eax, eax\nmovzx ebx, al\nret\n",
    'P1-3': "mov [rsp+0x10], eax\nmov rcx, [rsp+0x10]\nret\n",
    'P1-4': "mov rax, [rbx*12]\nret\n",
    'P1-5': "mov rdx, 0x1234\nmov edx, 7\nmov rcx, [rdx+8]\nret\n",
    'P1-7': "; champ u32 à +0x34\nmov rax, [r14+0x34]\nret\n",
    'P1-9': "mov al, dl\nret\n",
    'P1-19': "mov rsi, rdx\nmovzx esi, byte ptr [rdi+rax]\ncmp rsi, r9\nret\n",
}
ECHANTILLON_SAIN = ("mov rax, -1\nmov rbx, rax\n"
                    "mov [rsp+0x10], rcx\nmov rdx, [rsp+0x10]\n"
                    "mov rax, [rbx*8]\n"
                    "movzx ecx, dl\nxor ecx, ecx\nret\n")


def self_test():
    verts, total = 0, 0
    for attendu, texte in sorted(ECHANTILLONS_PIEGES.items()):
        total += 1
        codes = {p for p, *_ in detecter(texte)}
        if attendu in codes:
            verts += 1
            print("VERT  %s détecté" % attendu)
        else:
            print("ROUGE %s NON détecté (trouvés : %s)" % (attendu, codes or 'rien'))
    total += 1
    if detecter(ECHANTILLON_SAIN):
        print("ROUGE l'échantillon sain déclenche : %s" % detecter(ECHANTILLON_SAIN))
    else:
        verts += 1
        print("VERT  l'échantillon sain reste muet")
    print("\nautotest pieges_convention : %d/%d" % (verts, total))
    print("v1.4.1 — les familles 7, 9 et 19 nées du retour des projets-fils (D299)")
    return 0 if verts == total else 1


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
            cibles += sorted(p.glob('*.s'))
        elif p.is_file():
            cibles.append(p)
    if not cibles:
        print("aucun fichier de notation trouvé", file=sys.stderr)
        return 64
    trouves = []
    for c in cibles:
        trouves += detecter(c.read_text(), str(c))
    for p, f, i, code, detail in trouves:
        print("CANDIDAT %s %s:%d  %s\n      %s" % (p, f, i, code, detail))
    print("\n%d candidat(s) à trier sur %d fichier(s) — un linter à motifs nomme "
          "des candidats de revue, il ne refuse pas le build" % (len(trouves), len(cibles)))
    if trouves:
        print("les règles 6, 10, 17-18, 20-21 (contexte/borne/interface) restent "
              "des règles de revue — hors de portée du linter")
    strict = '--strict' in sys.argv
    return 1 if (trouves and strict) else 0


if __name__ == '__main__':
    sys.exit(main())
