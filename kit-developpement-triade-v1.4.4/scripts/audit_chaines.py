#!/usr/bin/env python3
"""
audit_chaines.py — P25 : L'AUDIT DES CHAÎNES (kit v1.4.4).

Née du cas serré du port fil-04 (RETEX § 17 du fils, D63 — le piège 4) : les
constantes larges des noms tapées « comme du texte » — « gt » encodé 0x7476
(= « vt » en mémoire !), « sc », « TA », « ri », « ne », « -b », « -a »,
« y- », « xt » — cinq noms et le marqueur CDATA faussés, TOUS assemblés sans
plainte, le round-trip VERT. La faute ne vit NI à l'assemblage NI au
round-trip : elle vit À LA LECTURE MÉMOIRE.

LA RÈGLE (P25) : chaque couple 16 bits se relit en OCTETS MÉMOIRE — le
PREMIER caractère au byte BAS (« gt » = 0x7467 : g = 0x67 bas, t = 0x74
haut, JAMAIS l'inverse) ; la constante qui tient dans l'imm16 se pose SANS
TRANCHE (0xD800 : movz #0xD800 — jamais « movz #0xD8, lsl #16 » qui vaut
0x00D80000 : le tampon dans la tranche, la sœur P23) ; ET L'AUDIT OUTILLÉ
TRANCHE : chaque constante se RECONSTRUIT DU DÉSASSEMBLAGE (capstone relit
l'immédiat et la tranche) et se CONFRONTE à la chaîne attendue — l'audit
nomme, la revue trie.

--self-test : les épreuves synthétiques (le couple inversé NOMMÉ, le couple
juste SILENT, la reconstruction du désassemblage, le tampon dans la
tranche détecté).
--scan FICHIER : l'audit réel d'un fichier de notation (.s/.asm) : chaque
movz/movk reconstruit, décodé, confronté aux chaînes attendues des
commentaires voisins (« attendu: "gt" » ou l'annotation « cible:"…" »).

Dépendances : keystone + capstone (la reconstruction vit du désassemblage) ;
une dépendance absente est NOMMÉE, jamais muette.
"""
import re
import sys

try:
    import keystone
    import capstone
    KS = lambda: keystone.Ks(keystone.KS_ARCH_ARM64, 0)
    CP = lambda: capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_LITTLE_ENDIAN)
except ImportError:
    KS = CP = None


def couple_vers_chaine(valeur16):
    """Le décodage MÉMOIRE : le PREMIER caractère au byte BAS (petit-boutien)."""
    b = valeur16 & 0xFF
    h = (valeur16 >> 8) & 0xFF
    return chr(b) + chr(h)


def chaine_vers_couple(deux):
    """L'encodage juste : « gt » -> 0x7467 (g au BAS, t au HAUT)."""
    return (ord(deux[1]) << 8) | ord(deux[0])


def valeur_posee(notation):
    """LA RECONSTRUCTION DU DÉSASSEMBLAGE : assemble (keystone), relis
    (capstone), extrais la valeur posée — capstone CANONISE movz en « mov »
    et IMPRIME LA VALEUR CALCULÉE (0xd80000 pour la tranche lsl #16) : la
    reconstruction suit la canonisation de l'outil, jamais l'intuition ;
    « movk » demeure distinct et REMPLACE sa tranche."""
    if KS is None:
        raise RuntimeError("keystone/capstone absents : pip install keystone-engine capstone")
    enc, _ = KS().asm(notation)
    instrs = list(CP().disasm(bytes(enc), 0))
    valeur, tranches = 0, []
    for ins in instrs:
        if ins.mnemonic not in ("mov", "movz", "movk", "movn"):
            continue
        imm = re.search(r"#(0x[0-9a-fA-F]+|\d+)", ins.op_str)
        if not imm:
            continue
        iv = int(imm.group(1), 0)
        lsl = re.search(r"lsl\s*#(\d+)", ins.op_str)
        dec = int(lsl.group(1)) if lsl else max(0, ((iv.bit_length() - 1) // 16) * 16 if iv > 0xFFFF else 0)
        if ins.mnemonic in ("mov", "movz"):
            valeur = iv                    # l'immédiat imprimé EST la valeur posée
        else:  # movk : remplace SA tranche (l'immédiat porté à sa tranche)
            valeur = (valeur & ~(0xFFFF << dec)) | (iv & (0xFFFF << dec))
        tranches.append((ins.mnemonic, iv, dec))
    return valeur, tranches


def audit_ligne(ligne):
    """L'audit d'une notation movz/movk isolée (mode --scan) : la valeur
    reconstruite, la/les chaînes décodées, le verdict."""
    valeur, tranches = valeur_posee(ligne)
    chaines = []
    v = valeur
    while v:
        chaines.append(couple_vers_chaine(v & 0xFFFF))
        v >>= 16
    return valeur, "".join(chaines), tranches


def self_test():
    print("AUDIT DES CHAÎNES (P25) — le couple 16 bits = octets mémoire, le premier char au byte BAS\n")
    if KS is None:
        print("  ROUGE  keystone/capstone absents : pip install keystone-engine capstone")
        return False
    tout = []
    def epreuve(num, lib, ok, det):
        print(f"  {num} {lib:66s} {'VERT' if ok else 'ROUGE'}  {det}")
        tout.append(ok)

    # a) LE COUPLE INVERSÉ — le piège vécu : « gt » tapé comme du texte
    faux = couple_vers_chaine(0x7476)     # tapé « gt » à l'endroit du texte
    juste = couple_vers_chaine(0x7467)     # encodé mémoire : g bas, t haut
    epreuve("a", "0x7476 décode « vt » (le couple inversé du vécu)", faux == "vt",
            f"« gt » tapé comme du texte vaut « {faux} » en mémoire — la faute des cinq noms")
    epreuve("b", "0x7467 décode « gt » (le couple juste)", juste == "gt",
            "g = 0x67 au byte BAS, t = 0x74 au HAUT")
    # c) l'encodage juste : la chaîne vers le couple
    epreuve("c", "chaine_vers_couple(\"gt\") == 0x7467",
            chaine_vers_couple("gt") == 0x7467, "l'aller-retour du codage mémoire")
    # d) LA RECONSTRUCTION DU DÉSASSEMBLAGE : movz #0x7467 -> « gt »
    val, tr = valeur_posee("movz w0, #0x7467")
    epreuve("d", "movz #0x7467 reconstruit « gt » DU DÉSASSEMBLAGE",
            val == 0x7467 and couple_vers_chaine(val) == "gt",
            f"capstone relit l'immédiat : {hex(val)} -> « {couple_vers_chaine(val)} »")
    # e) la composée 32 bits : « data » = « da » (couple BAS) + « ta » (couple
    #    HAUT) — le movz porte la tranche HAUTE, le movk la BASSE. LES COUPLES
    #    SE CALCULENT PAR LA FONCTION (chaine_vers_couple), JAMAIS TAPÉS À LA
    #    MAIN — le piège même de l'audit ne doit pas hanter son épreuve.
    c_bas, c_haut = chaine_vers_couple("da"), chaine_vers_couple("ta")
    valj, _ = valeur_posee(f"movz w0, #{hex(c_haut)}, lsl #16\nmovk w0, #{hex(c_bas)}")
    c_bas_i, c_haut_i = chaine_vers_couple("ad"), chaine_vers_couple("at")
    vali, _ = valeur_posee(f"movz w0, #{hex(c_haut_i)}, lsl #16\nmovk w0, #{hex(c_bas_i)}")
    chj = "".join(couple_vers_chaine((valj >> s) & 0xFFFF) for s in (0, 16))
    chi = "".join(couple_vers_chaine((vali >> s) & 0xFFFF) for s in (0, 16))
    epreuve("e", "la composée juste décode « data » (chaque couple au byte bas)",
            chj == "data", f"{hex(valj)} -> « {chj} » (movz la HAUTE « ta », movk la BASSE « da »)")
    epreuve("f", f"la composée inversée décode « {chi} » — l'audit LA NOMME",
            chi != "data", f"{hex(vali)} -> « {chi} » ≠ « data » — les couples tapés comme du texte, faussés en mémoire")
    # g) LE TAMPON DANS LA TRANCHE (la sœur P23) : 0xD800 posé par tranche
    valt, trt = valeur_posee("movz w0, #0xD8, lsl #16")
    epreuve("g", "« movz #0xD8, lsl #16 » reconstruit 0x00D80000 (le tampon)",
            valt == 0x00D80000, f"la valeur posée {hex(valt)} ≠ 0xD800 — l'audit tranche, l'œil non")
    vals, _ = valeur_posee("movz w0, #0xD800")
    epreuve("h", "« movz #0xD800 » (SANS TRANCHE) pose exactement 0xD800",
            vals == 0xD800, f"la valeur posée {hex(vals)} = la constante — la règle imm16")
    print(f"\n  VERDICT P25 : {'TOUT VERT' if all(tout) else 'ROUGE'} "
          f"({sum(tout)}/{len(tout)} épreuves vertes)")
    return all(tout)


def scan(chemin):
    """L'audit réel : chaque ligne movz/movk du fichier reconstruite, décodée,
    confrontée aux chaînes attendues des commentaires voisins."""
    if KS is None:
        print("ROUGE : keystone/capstone absents (pip install keystone-engine capstone)")
        return False
    lignes = open(chemin, encoding="utf-8", errors="replace").read().splitlines()
    verdict = True
    audites = 0
    for i, l in enumerate(lignes):
        if not re.search(r"\b(movz|movk)\b", l):
            continue
        # le fragment multi-lignes : cette ligne + les suivantes du même couple
        fragment = [l]
        j = i + 1
        while j < len(lignes) and re.search(r"\b(movk)\b", lignes[j]) and len(fragment) < 4:
            fragment.append(lignes[j])
            j += 1
        try:
            valeur, chaine, tranches = audit_ligne("\n".join(fragment))
        except Exception as e:
            print(f"  ligne {i+1} : NON AUDITABLE — {e}")
            verdict = False
            continue
        # la chaîne attendue : le commentaire le plus proche qui en porte une
        attendue = None
        for k in range(i, max(-1, i - 6), -1):
            m = re.search(r'attendu\s*:\s*"([^"]+)"', lignes[k]) or \
                re.search(r'cible\s*:\s*"([^"]+)"', lignes[k])
            if m:
                attendue = m.group(1)
                break
        marque = ""
        if attendue is not None and attendue != chaine:
            marque = f"  << ÉCART : attendu « {attendue} », la mémoire lit « {chaine} »"
            verdict = False
        elif attendue is not None:
            marque = "  (conforme à l'attendu)"
        print(f"  ligne {i+1} : {hex(valeur)} -> « {chaine} » "
              f"[{' '.join(f'{m}:{hex(v)}:{d}' for m, v, d in tranches)}]{marque}")
        audites += 1
    print(f"\n  AUDIT : {audites} constante(s) reconstruite(s) — "
          f"{'VERT' if verdict else 'ROUGE (écarts nommés ci-dessus)'}")
    return verdict


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(0 if self_test() else 1)
    chemins = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not chemins:
        print(__doc__)
        sys.exit(1)
    code = 0
    for c in chemins:
        print(f"=== AUDIT DES CHAÎNES : {c} ===")
        if not scan(c):
            code = 1
    sys.exit(code)
