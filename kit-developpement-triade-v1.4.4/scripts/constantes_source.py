#!/usr/bin/env python3
"""
constantes_source.py — le contrôle P12 : la relecture des constantes contre
leur source unique (retour d'expérience VoixLocale-MC, D303 ; manuel agent
TRIADE v0.4.10, § 7.6, la règle du piège 11 : « une borne structurelle se
DÉRIVE de la source unique (fixture, manifeste) — jamais copiée de tête »).

Le vécu qui l'a fait naître : HIS-01 écrivit son qword `{"text":` dans le
mauvais ordre d'octets ; FIL-02 vécut l'off-by-one du coupe-nom (9 écrit,
thetasym = 8) — chacun attrapé à la RELECTURE GUIDÉE, jamais par le
round-trip. La présente outille la relecture :

  - LA TABLE : le manifeste du projet (ou toute source Python de constantes)
    est la SOURCE UNIQUE — les `NOM = valeur` (expressions arithmétiques
    simples admises : `ADR + 0x28`) ET les listes de valeurs (les plans de
    blocs `BLOCS`, les tables de chaînes) ;
  - LA NOTATION : chaque littéral HEXADÉCIMAL cité au COMMENTAIRE d'un
    fichier de notation doit se RECOUPER à la table — directement, ou par
    COMPOSITION (base + offset nommé : `[r15 + 0x750008]` =
    ADR_GLOBALS + G_ARGV, la convention du manifeste) ; un littéral NON
    TRACÉ est un CANDIDAT DE RECOPIE DE TÊTE, nommé pour la revue ;
  - LE CODE (littéraux hors commentaires) se joint à l'épreuve par
    `--code` — les offsets locaux et l'arithmétique interne y vivent
    légitimement, la relecture des constantes STRUCTURELLES commence au
    commentaire (le libellé du piège 11 : « cité en commentaire ») ;
  - LE SEUIL (0x1000 par défaut, réglable) laisse libres les petits
    littéraux — l'outil NOMME, la revue TRIE.

Nature de l'outil : un recoupement mécanique, pas un garde de build — sur
un corpus réel il peut nommer des candidats légitimes (des constantes de
source vivant ailleurs qu'au manifeste : fixtures, en-têtes C) ; chacun se
tranche à la revue ou s'ajoute à la table. L'autotest prouve que les
familles vivent : le tracé silencieux, le non-tracé nommé, l'expression et
la composition résolues, la liste chargée, le petit littéral libre.

Usage :
  python3 constantes_source.py <manifeste.py> <fichier.s | dossier> [fichiers...]
  python3 constantes_source.py --code <manifeste.py> <notations...>
  python3 constantes_source.py --seuil 0x100 <manifeste.py> <notations...>
  python3 constantes_source.py --self-test

Codes de sortie : 0 = tout littéral au-dessus du seuil tracé ; 1 = littéraux
non tracés nommés ; 64 = usage. Dépendances : aucune (stdlib pure).
"""
import ast
import pathlib
import re
import sys

SEUIL_DEFAUT = 0x1000
HEX = re.compile(r'0x[0-9A-Fa-f]+')


def charger_table(chemin):
    """La source unique : `NOM = valeur` + listes de valeurs d'un manifeste.

    Admet les expressions arithmétiques simples (+, -) sur des constantes
    déjà résolues (`ADR_CHAINES + 0x28`) et les listes de tuples de valeurs
    (les plans de blocs). Jamais d'exécution du manifeste : on PARSE, on
    n'évalue pas du code arbitraire. Renvoie (dict nom->valeur, set valeurs
    de listes).
    """
    source = pathlib.Path(chemin).read_text(encoding='utf-8')
    table, en_listes = {}, set()
    arbre = ast.parse(source)

    def valeur(noeud):
        if isinstance(noeud, ast.Constant) and isinstance(noeud.value, int):
            return noeud.value
        if isinstance(noeud, ast.BinOp) and isinstance(noeud.op, (ast.Add, ast.Sub)):
            g, d = valeur(noeud.left), valeur(noeud.right)
            if g is not None and d is not None:
                return g + d if isinstance(noeud.op, ast.Add) else g - d
        if isinstance(noeud, ast.Name) and noeud.id in table:
            return table[noeud.id]
        return None

    def valeurs_liste(noeud):
        """Les int d'une constante-liste (récursive, plate)."""
        if isinstance(noeud, ast.Constant) and isinstance(noeud.value, int):
            yield noeud.value
        elif isinstance(noeud, (ast.List, ast.Tuple, ast.Set)):
            for elt in noeud.elts:
                yield from valeurs_liste(elt)

    for noeud in ast.walk(arbre):
        if isinstance(noeud, ast.Assign) and len(noeud.targets) == 1 \
                and isinstance(noeud.targets[0], ast.Name):
            nom = noeud.targets[0].id
            val = valeur(noeud.value)
            if val is not None and nom.isupper():
                table[nom] = val
            elif isinstance(noeud.value, (ast.List, ast.Tuple, ast.Set)):
                en_listes.update(valeurs_liste(noeud.value))
    return table, en_listes


def tracer(val, table, en_listes, seuil):
    """Renvoie la source du littéral : 'direct'/'liste', 'composée' (base +
    offset nommé), ou None (non tracé)."""
    valeurs = set(table.values()) | en_listes
    if val in set(table.values()):
        return 'direct'
    if val in en_listes:
        return 'liste'
    # la composition : base (grande, dans la table) + offset nommé (petit)
    for base in table.values():
        ecart = val - base
        if base >= seuil and 0 < ecart < seuil and ecart in valeurs:
            return 'composée'
    return None


def examiner(chemins, chemin_table, seuil, code_aussi=False):
    """Renvoie (trouves, traces, total, nb_table, nb_listes)."""
    table, en_listes = charger_table(chemin_table)
    valeurs = set(table.values()) | en_listes
    fichiers = []
    for c in chemins:
        p = pathlib.Path(c)
        if p.is_dir():
            fichiers.extend(sorted(p.glob('*.s')))
        else:
            fichiers.append(p)

    trouves, traces, total = [], 0, 0
    for f in fichiers:
        for numero, ligne in enumerate(f.read_text(encoding='utf-8',
                                                   errors='replace').splitlines(), 1):
            texte = ligne if code_aussi else (ligne.split(';', 1)[1] if ';' in ligne else '')
            if not texte.strip():
                continue
            for m in HEX.finditer(texte):
                val = int(m.group(0), 16)
                if val < seuil:
                    continue
                total += 1
                source = tracer(val, table, en_listes, seuil)
                if source is not None:
                    traces += 1
                else:
                    trouves.append((f.name, numero, m.group(0), ligne.strip()[:76]))
    return trouves, traces, total, len(table), len(en_listes)


# ------------------------------- AUTOTEST ---------------------------------

def self_test():
    """Sept épreuves : la table, le tracé silencieux, le non-tracé nommé,
    l'expression résolue, la composition base+offset, la liste chargée,
    le code hors-scope par défaut."""
    import os
    import tempfile
    results = []

    tmp = tempfile.mkdtemp(prefix='p12-')
    man = os.path.join(tmp, 'manifeste.py')
    with open(man, 'w', encoding='utf-8') as f:
        f.write("BLOCS = [('A', 'a-bloc', 0x1000), ('B', 'b-bloc', 0x2000)]\n"
                "ADR_A = 0x18000\n"
                "ADR_B = ADR_A + 0x28\n"
                "ADR_G = 0x750000\n"
                "G_ARGV = 0x08\n"
                "BORNE = 8\n"
                "locale = 0x1234  # minuscule : hors table\n")
    nots = os.path.join(tmp, 'bloc.s')
    with open(nots, 'w', encoding='utf-8') as f:
        f.write("    mov rax, [r15 + 0x750008]  ; G_ARGV : ADR_G + G_ARGV (composée)\n"
                "    ; le slot 0x2000 : BLOCS (liste)\n"
                "    ; ADR_B vit a 0x18028 (expression resolue)\n"
                "    ; 0x17000 : la recopie de tete\n"
                "    mov rdx, [rbx + 0x18]  ; l'offset local libre\n"
                "    mov rcx, 0x18000      ; ADR_A en CODE (hors-scope par defaut)\n")

    # (a) la table : expressions + liste + majuscules seules
    table, en_listes = charger_table(man)
    ok_a = (table.get('ADR_B') == 0x18028 and table.get('G_ARGV') == 0x08
            and 'locale' not in table and 0x2000 in en_listes)
    results.append(('a', 'la table charge : expressions, listes, majuscules seules',
                     ok_a))

    # (b) l'épreuve en commentaires : 0x2000 et 0x18028 TRACÉES, 0x17000 NOMMÉE
    trouves, traces, total, _, _ = examiner([nots], man, SEUIL_DEFAUT)
    ok_b = (len(trouves) == 1 and trouves[0][2] == '0x17000'
            and traces == 2 and total == 3)
    results.append(('b', 'commentaires : composée + liste + expression TRACÉES, '
                   '0x17000 NOMMÉ', ok_b))

    # (c) la composition : 0x750008 = ADR_G + G_ARGV reconnue
    ok_c = tracer(0x750008, table, en_listes, SEUIL_DEFAUT) == 'composée'
    results.append(('c', 'la composition base + offset nommé (0x750000 + 0x08)', ok_c))

    # (d) le code hors-scope par défaut, inclus à --code
    t_def, _, to_def, _, _ = examiner([nots], man, SEUIL_DEFAUT)
    t_code, _, to_code, _, _ = examiner([nots], man, SEUIL_DEFAUT, code_aussi=True)
    ok_d = (to_def == 3 and to_code == 5)
    results.append(('d', 'le code hors-scope par défaut (le libellé : « en '
                   'commentaire »), inclus à --code', ok_d))

    # (e) le petit littéral libre sous le seuil
    t_seuil, _, to_seuil, _, _ = examiner([nots], man, 0x100000)
    ok_e = all(t[2] != '0x18' for t in t_seuil)
    results.append(('e', '0x18 sous le seuil : libre (la disposition D291 porte '
                   'la géométrie interne)', ok_e))

    # (f) la table absente : l'erreur nommée, jamais muette
    try:
        charger_table(os.path.join(tmp, 'absent.py'))
        ok_f = False
    except FileNotFoundError as e:
        ok_f = 'absent.py' in str(e)
    results.append(('f', 'le manifeste absent : l\'erreur NOMMÉE', ok_f))

    # (g) le silence du tout-tracé
    propre = os.path.join(tmp, 'propre.s')
    with open(propre, 'w', encoding='utf-8') as f:
        f.write("    ; le slot 0x1000 et l'adresse 0x18028\n")
    t3, tr3, to3, _, _ = examiner([propre], man, SEUIL_DEFAUT)
    ok_g = (not t3 and tr3 == 2 and to3 == 2)
    results.append(('g', 'le corpus tout-tracé : silence (exit 0)', ok_g))

    print("AUTOTEST constantes_source.py (P12) — %d épreuves" % len(results))
    for num, libelle, ok in results:
        print("  %s  %s  %s" % (num, libelle.ljust(64), 'VERT' if ok else 'ROUGE'))
    return all(ok for _, _, ok in results)


def usage():
    print(__doc__)
    sys.exit(64)


def main(argv):
    if '--self-test' in argv:
        sys.exit(0 if self_test() else 1)

    seuil = SEUIL_DEFAUT
    code_aussi = '--code' in argv
    if '--seuil' in argv:
        i = argv.index('--seuil')
        try:
            seuil = int(argv[i + 1], 0)
            del argv[i:i + 2]
        except (IndexError, ValueError):
            usage()
    args = [a for a in argv if not a.startswith('--')]
    if len(args) < 2:
        usage()
    chemin_table, chemins = args[0], args[1:]

    trouves, traces, total, nb_table, nb_listes = examiner(
        chemins, chemin_table, seuil, code_aussi)
    print("constantes_source.py (P12) — table : %d constantes + %d valeurs de "
          "listes ; %d littéraux >= 0x%X %s, %d tracés (directs + composés), "
          "%d non tracés" % (nb_table, nb_listes, total, seuil,
                             '(code inclus)' if code_aussi else 'en commentaires',
                             traces, len(trouves)))
    for nom, numero, lit, contexte in trouves:
        print("  NON TRACÉ  %s:%d  %s  | %s" % (nom, numero, lit, contexte))
    if trouves:
        print("\nChaque littéral non tracé est un CANDIDAT DE RECOPIE DE TÊTE "
              "(piège 11) — la revue tranche : trace-le à la table, corrige le "
              "littéral, ou nomme sa source ailleurs (fixture, en-tête).")
    sys.exit(1 if trouves else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
