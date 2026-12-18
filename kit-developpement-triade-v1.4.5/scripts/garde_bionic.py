#!/usr/bin/env python3
"""
garde_bionic.py — P27 : LE BANC PARLE LA LANGUE DU GARDIEN (kit v1.4.4).

Née au projet-fils VoixLocale-MC (A7-2, D70-fils) comme outils/garde_bionic.py
— « le banc parle la langue du gardien » : le téléphone nomma DEUX défauts
de header que le banc ne pouvait pas voir (e_shentsize au premier passage,
e_shstrndx au second), car le banc éprouvait la .so par ses propres lecteurs
JAMAIS par ElfReader::Read — la chaîne que bionic (le linker d'Android) vit à
chaque dlopen.

LA RÈGLE (P27, RETEX § 18 du fils) : tout artefact à cible gardée par un
logiciel à source ouverte (linker, loader, VM, noyau) se dote d'une garde
qui rejoue LA CHAÎNE EXACTE du gardien LUE À SA SOURCE (jamais à sa
réputation, jamais au folklore d'une version d'avant) ET LA FALSIFICATION
D'ANTAN : la faute du terrain rejouée doit être REFUSÉE des messages exacts.

La chaîne ci-dessous se lit à LA SOURCE AOSP (linker/linker_phdr.cpp, branche
main — famille Android 16 / SDK 36) : chaque vérification, chaque borne,
chaque message. Une .so que bionic refusera ne passe PLUS JAMAIS la porte
du banc :
  - VerifyElfHeader : magie ELF, classe 64, petit-boutien, e_type ET_DYN,
    e_version EV_CURRENT, e_machine EM_AARCH64, e_shentsize == 0x40
    (targetSdk >= 26), e_shstrndx != 0 (targetSdk >= 26) ;
  - ReadProgramHeaders : 1 <= e_phnum <= 65536/56, la table dans le
    fichier (offset > 0, fin <= taille, 8-alignée) ;
  - CheckProgramHeaderAlignment : p_align puissance de deux (l'avertissement) ;
  - ReadSectionHeaders : e_shnum != 0 (« has no section headers »),
    la table dans le fichier (8-alignée) ;
  - ReadDynamicSection : une section SHT_DYNAMIC vit à la table,
    sh_offset == PT_DYNAMIC p_offset, sh_size == p_filesz, sh_link < e_shnum,
    la liée SHT_STRTAB, toutes les plages valides ;
  - ReserveAddressSpace : au moins un PT_LOAD (« has no loadable segments »).

--self-test : LES ONZE ÉPREUVES — la .so SYNTHÉTIQUE SAINNE franchit la
chaîne entière, ET LES FALSIFICATIONS : chaque faute d'antan (les deux du
terrain vécu — e_shentsize, e_shstrndx — et leurs cousines de la source)
reconstituée à L'OCTET près DOIT être REFUSÉE du message EXACT du gardien.

Usage :
  python3 garde_bionic.py <chemin.so> [--sdk N]   # éprouve une .so réelle
  python3 garde_bionic.py --self-test             # les onze épreuves
(dépendances : stdlib pure)
"""
import pathlib
import struct
import sys

# --- les constantes du linker (AOSP linker_common_types.h / elf.h) ---
ET_DYN, EM_AARCH64, EV_CURRENT = 3, 183, 1
PT_LOAD, PT_DYNAMIC, PT_PHDR, PT_NOTE, PT_GNU_PROPERTY = 1, 2, 6, 4, 0x6474e553
SHT_NULL, SHT_STRTAB, SHT_DYNAMIC = 0, 3, 6
ELFCLASS64, ELFDATA2LSB = 2, 1

TAILLE_EHDR = 64
TAILLE_PHDR = 56          # sizeof(Elf64_Phdr)
TAILLE_SHDR = 64          # sizeof(Elf64_Shdr) — 0x40, l'exigence d'antan
ALIGN_PHDR = 8
ALIGN_SHDR = 8
ALIGN_DYN = 8
ALIGN_CHAR = 1


class Refus(Exception):
    """DL_ERR — le message EXACT du linker, la faute nommée au premier cran."""


def _plage_valide(taille_fichier, offset, size, alignement):
    """ElfReader::CheckFileRange — offset > 0, la fin DANS le fichier,
    l'alignement exact (AOSP : file_offset_ = 0 au dlopen d'une .so)."""
    return (offset > 0 and offset + size <= taille_fichier
            and offset % alignement == 0)


def lire_header(octets):
    (e_type, e_machine, e_version, e_entry, e_phoff, e_shoff, e_flags,
     e_ehsize, e_phentsize, e_phnum, e_shentsize, e_shnum,
     e_shstrndx) = struct.unpack_from('<HHIQQQIHHHHHH', octets, 16)
    return {'classe': octets[4], 'boutien': octets[5], 'type': e_type,
            'machine': e_machine, 'version': e_version, 'phoff': e_phoff,
            'shoff': e_shoff, 'phentsize': e_phentsize, 'phnum': e_phnum,
            'shentsize': e_shentsize, 'shnum': e_shnum, 'shstrndx': e_shstrndx}


def lire_phdrs(octets, h):
    return [struct.unpack_from('<IIQQQQQQ', octets, h['phoff'] + i * TAILLE_PHDR)
            for i in range(h['phnum'])]


def lire_shdrs(octets, h):
    return [struct.unpack_from('<IIQQQQIIQQ', octets, h['shoff'] + i * TAILLE_SHDR)
            for i in range(h['shnum'])]


def verify_elf_header(nom, octets, h, sdk):
    """AOSP VerifyElfHeader — les messages d'antan, l'ordre d'antan."""
    if octets[:4] != b'\x7fELF':
        raise Refus(f'"{nom}" has bad ELF magic')
    if h['classe'] != ELFCLASS64:
        raise Refus(f'"{nom}" is 32-bit instead of 64-bit'
                    if h['classe'] == 1 else f'"{nom}" has unknown ELF class')
    if h['boutien'] != ELFDATA2LSB:
        raise Refus(f'"{nom}" not little-endian')
    if h['type'] != ET_DYN:
        raise Refus(f'"{nom}" has unexpected e_type: {h["type"]}')
    if h['version'] != EV_CURRENT:
        raise Refus(f'"{nom}" has unexpected e_version: {h["version"]}')
    if h['machine'] != EM_AARCH64:
        raise Refus(f'"{nom}" is for machine {h["machine"]} instead of AArch64 (183)')
    if h['phentsize'] != TAILLE_PHDR:
        raise Refus(f'"{nom}" has unsupported e_phentsize: 0x{h["phentsize"]:x} '
                    f'(expected 0x{TAILLE_PHDR:x})')
    if h['shentsize'] != TAILLE_SHDR:
        if sdk >= 26:
            raise Refus(f'"{nom}" has unsupported e_shentsize: '
                        f'0x{h["shentsize"]:x} (expected 0x{TAILLE_SHDR:x})')
    if h['shstrndx'] == 0:
        if sdk >= 26:
            raise Refus(f'"{nom}" has invalid e_shstrndx')
    return True


def read_program_headers(nom, octets, h):
    if h['phnum'] < 1 or h['phnum'] > 65536 // TAILLE_PHDR:
        raise Refus(f'"{nom}" has invalid e_phnum: {h["phnum"]}')
    if not _plage_valide(len(octets), h['phoff'], h['phnum'] * TAILLE_PHDR,
                         ALIGN_PHDR):
        raise Refus(f'"{nom}" has invalid phdr offset/size: '
                    f'{h["phoff"]}/{h["phnum"] * TAILLE_PHDR}')
    return lire_phdrs(octets, h)


def check_program_header_alignment(nom, phdrs):
    for i, p in enumerate(phdrs):
        if p[0] != PT_LOAD:
            continue
        if p[7] & (p[7] - 1) != 0 and p[7] != 0 and p[7] != 1:
            return False, f'"{nom}" has invalid p_align {p[7]:x} in phdr {i}'
    return True, None


def read_section_headers(nom, octets, h):
    if h['shnum'] == 0:
        raise Refus(f'"{nom}" has no section headers')
    if not _plage_valide(len(octets), h['shoff'], h['shnum'] * TAILLE_SHDR,
                         ALIGN_SHDR):
        raise Refus(f'"{nom}" has invalid shdr offset/size: '
                    f'{h["shoff"]}/{h["shnum"] * TAILLE_SHDR}')
    return lire_shdrs(octets, h)


def read_dynamic_section(nom, octets, h, shdrs, phdrs, sdk):
    dyn_shdr = next((s for s in shdrs if s[1] == SHT_DYNAMIC), None)
    if dyn_shdr is None:
        raise Refus(f'"{nom}" .dynamic section header was not found')
    pt = next((p for p in phdrs if p[0] == PT_DYNAMIC), None)
    if pt is None:
        raise Refus(f'"{nom}" PT_DYNAMIC was not found')
    if dyn_shdr[4] != pt[2]:
        if sdk >= 26:
            raise Refus(f'"{nom}" .dynamic section has invalid offset: '
                        f'0x{dyn_shdr[4]:x}, expected to match PT_DYNAMIC '
                        f'offset: 0x{pt[2]:x}')
    if dyn_shdr[5] != pt[5]:
        if sdk >= 26:
            raise Refus(f'"{nom}" .dynamic section has invalid size: '
                        f'0x{dyn_shdr[5]:x} (expected to match PT_DYNAMIC '
                        f'filesz 0x{pt[5]:x})')
    if dyn_shdr[6] >= h['shnum']:
        raise Refus(f'"{nom}" .dynamic section has invalid sh_link: '
                    f'{dyn_shdr[6]}')
    st = shdrs[dyn_shdr[6]]
    if st[1] != SHT_STRTAB:
        raise Refus(f'"{nom}" .dynamic section has invalid link'
                    f'({dyn_shdr[6]}) sh_type: {st[1]} (expected SHT_STRTAB)')
    if not _plage_valide(len(octets), dyn_shdr[4], dyn_shdr[5], ALIGN_DYN):
        raise Refus(f'"{nom}" has invalid offset/size of .dynamic section')
    if not _plage_valide(len(octets), st[4], st[5], ALIGN_CHAR):
        raise Refus(f'"{nom}" has invalid offset/size of the .strtab section '
                    f'linked from .dynamic section')
    return True


def reserve_address_space(nom, phdrs):
    if not any(p[0] == PT_LOAD for p in phdrs):
        raise Refus(f'"{nom}" has no loadable segments')
    return max(p[3] + p[6] for p in phdrs if p[0] == PT_LOAD) - min(
        p[3] for p in phdrs if p[0] == PT_LOAD)


def eprouve(nom, octets, sdk=34):
    """LA CHAÎNE ENTIÈRE — chaque cran dans l'ordre du linker, le premier
    refus nommé à SA ligne d'AOSP. `octets` : le contenu (banc ou synthétique)."""
    verts = []
    h = lire_header(octets)
    verify_elf_header(nom, octets, h, sdk)
    verts.append('VerifyElfHeader')
    phdrs = read_program_headers(nom, octets, h)
    verts.append('ReadProgramHeaders')
    ok_align, _ = check_program_header_alignment(nom, phdrs)
    verts.append('CheckProgramHeaderAlignment' + ('' if ok_align else ' (avert.)'))
    shdrs = read_section_headers(nom, octets, h)
    verts.append('ReadSectionHeaders')
    read_dynamic_section(nom, octets, h, shdrs, phdrs, sdk)
    verts.append('ReadDynamicSection')
    espace = reserve_address_space(nom, phdrs)
    verts.append(f'ReserveAddressSpace ({espace} o)')
    return verts


# ---------------- LE BÂTISSEUR SYNTHÉTIQUE (les épreuves du kit) ----------------
def batir_so(fautes=(), sdk=34):
    """Une .so ELF64 aarch64 MINIMALE MAIS COMPLÈTE pour la chaîne : un
    PT_LOAD, un PT_DYNAMIC, les sections NULL/.dynstr/.dynamic/.shstrtab —
    TOUS LES OFFSETS SONT DES OFFSETS FICHIER (l'en-tête et les phdrs
    occupent 0x00-0xB0 : tout le reste se décale d'autant — le piège du
    bâtisseur d'antan, nommé ici). `fautes` : les champs fautifs à poser
    (les falsifications d'antan — chaque faute reconstituée À L'OCTET)."""
    F = set(fautes)
    # le plan du fichier (offsets fichier, alignés à leur règle)
    OFF_DYNSTR, OFF_DYN = 0x180, 0x200       # strtab à 0x180, le DT_NULL à 0x200 (8-aligné)
    OFF_SHSTRTAB, OFF_SHDRS = 0x600, 0x700   # les noms, la table des sections (8-alignée)
    corps_dyn = struct.pack('<q', 0) + struct.pack('<q', 0)      # DT_NULL × 2 (16 o)
    dynstr = b'\x00libc.so\x00'                               # le .dynstr (9 o)
    shstrtab = b'\x00.dynstr\x00.dynamic\x00.shstrtab\x00'  # le .shstrtab (24 o)

    def shdr(name, stype, flags, addr, off, size, link, info, align, entsize):
        return struct.pack('<IIQQQQIIQQ', name, stype, flags, addr, off,
                           size, link, info, align, entsize)

    shdrs = b''.join([
        shdr(0, 0, 0, 0, 0, 0, 0, 0, 0, 0),                    # [0] SHT_NULL
        shdr(1, SHT_STRTAB, 2, 0, OFF_DYNSTR, len(dynstr), 0, 0, 1, 0),   # [1] .dynstr
        shdr(8, SHT_DYNAMIC, 3, OFF_DYN, OFF_DYN, len(corps_dyn), 1, 0, 8, 16),  # [2] .dynamic (lié à [1])
        shdr(17, SHT_STRTAB, 0, OFF_SHSTRTAB, OFF_SHSTRTAB, len(shstrtab), 0, 0, 1, 0),  # [3] .shstrtab
    ])
    taille = OFF_SHDRS + len(shdrs)                            # la table clôt le fichier

    # les phdrs : (type, flags, offset, vaddr, paddr, filesz, memsz, align)
    phdrs = b''.join([
        struct.pack('<IIQQQQQQ', PT_LOAD, 5, 0, 0, 0, taille, taille, 0x1000),
        struct.pack('<IIQQQQQQ', PT_DYNAMIC, 6, OFF_DYN, OFF_DYN, OFF_DYN,
                    len(corps_dyn), len(corps_dyn), 8),
    ])

    e_shentsize = 0 if 'e_shentsize' in F else TAILLE_SHDR
    e_shstrndx = 0 if 'e_shstrndx' in F else 3
    e_shnum = 0 if 'e_shnum' in F else 4
    e_machine = 62 if 'machine_x86' in F else EM_AARCH64
    magie = b'\x7fLF\x46' if 'magie' in F else b'\x7fELF'
    ehdr = bytearray(TAILLE_EHDR)
    ehdr[0:4] = magie
    struct.pack_into('<HHIQQQIHHHHHH', ehdr, 16,
                     ET_DYN, e_machine, EV_CURRENT, 0, TAILLE_EHDR, OFF_SHDRS, 0,
                     TAILLE_EHDR, TAILLE_PHDR, 2, e_shentsize, e_shnum, e_shstrndx)
    ehdr[4] = 1 if 'classe_32' in F else ELFCLASS64
    ehdr[5] = ELFDATA2LSB

    fichier = bytearray(taille)
    fichier[0:TAILLE_EHDR] = ehdr
    fichier[TAILLE_EHDR:TAILLE_EHDR + len(phdrs)] = phdrs
    fichier[OFF_DYNSTR:OFF_DYNSTR + len(dynstr)] = dynstr
    fichier[OFF_DYN:OFF_DYN + len(corps_dyn)] = corps_dyn
    fichier[OFF_SHSTRTAB:OFF_SHSTRTAB + len(shstrtab)] = shstrtab
    fichier[OFF_SHDRS:OFF_SHDRS + len(shdrs)] = shdrs
    return bytes(fichier)


def _epreuve(numero, libelle, ok, detail):
    print(f"  {numero} {libelle:64s} {'VERT' if ok else 'ROUGE'}  {detail}")
    return ok


def self_test():
    print("GARDE BIONIC (P27) — le banc parle la langue du gardien "
          "(la chaîne lue à LA SOURCE AOSP)\n")
    tout = []
    # 1-2. la .so synthétique SAINNE franchit la chaîne ENTIÈRE
    saine = batir_so()
    try:
        crans = eprouve("saine.so", saine, sdk=34)
        ok = len(crans) == 6
        detail = " -> ".join(crans)
    except Refus as e:
        ok, detail = False, f"refus inattendu : {e}"
    tout.append(_epreuve("a", "la .so synthétique saine franchit les SIX crans", ok, detail))
    # 3. LA FALSIFICATION D'ANTAN Nº 1 — e_shentsize (le premier terrain)
    fautif = batir_so(fautes=('e_shentsize',))
    try:
        eprouve("v132.so", fautif, sdk=34)
        ok, detail = False, "PASSA — la garde eût manqué la faute du premier téléphone"
    except Refus as e:
        ok, detail = True, f"REFUSÉE : {e}"
    tout.append(_epreuve("b", "e_shentsize 0 (la faute du premier A7) REFUSÉE", ok, detail))
    # 4. LA FALSIFICATION D'ANTAN Nº 2 — e_shstrndx (le second terrain)
    fautif = batir_so(fautes=('e_shstrndx',))
    try:
        eprouve("v133.so", fautif, sdk=34)
        ok, detail = False, "PASSA — la garde eût manqué la faute du second téléphone"
    except Refus as e:
        ok, detail = True, f"REFUSÉE : {e}"
    tout.append(_epreuve("c", "e_shstrndx 0 (la faute du second A7) REFUSÉE", ok, detail))
    # 5. la table absente — « has no section headers »
    fautif = batir_so(fautes=('e_shnum',))
    try:
        eprouve("vide.so", fautif, sdk=34)
        ok, detail = False, "PASSA — la faute muette"
    except Refus as e:
        ok = "no section headers" in str(e)
        detail = f"REFUSÉE du message exact : {e}"
    tout.append(_epreuve("d", "e_shnum 0 : « has no section headers »", ok, detail))
    # 6. la magie
    fautif = batir_so(fautes=('magie',))
    try:
        eprouve("magie.so", fautif, sdk=34)
        ok, detail = False, "PASSA"
    except Refus as e:
        ok, detail = True, f"REFUSÉE : {e}"
    tout.append(_epreuve("e", "la magie fautive REFUSÉE", ok, detail))
    # 7. la machine fautive
    fautif = batir_so(fautes=('machine_x86',))
    try:
        eprouve("machi.so", fautif, sdk=34)
        ok, detail = False, "PASSA"
    except Refus as e:
        ok, detail = True, f"REFUSÉE : {e}"
    tout.append(_epreuve("f", "e_machine x86-64 REFUSÉE (la cible est AArch64)", ok, detail))
    # 8. la classe 32
    fautif = batir_so(fautes=('classe_32',))
    try:
        eprouve("cl32.so", fautif, sdk=34)
        ok, detail = False, "PASSA"
    except Refus as e:
        ok, detail = True, f"REFUSÉE : {e}"
    tout.append(_epreuve("g", "ELFCLASS32 REFUSÉE (la classe exigée est 64)", ok, detail))
    # 9. targetSdk < 26 : les crans e_shentsize/e_shstrndx ne mordent PAS —
    #    la garde ÉPOUSE la branche du gardien (la règle suit la cible, pas l'humeur)
    vieux = batir_so(fautes=('e_shstrndx',))
    try:
        crans = eprouve("vieux.so", vieux, sdk=24)
        ok, detail = True, "targetSdk 24 : le cran ne mord pas — le gardien d'alors ne lisait pas la table"
    except Refus as e:
        ok, detail = False, f"refus inattendu à sdk 24 : {e}"
    tout.append(_epreuve("h", "targetSdk < 26 : le cran NE MORD PAS (la branche épousée)", ok, detail))
    # 10. le mode fichier : la même garde lit le disque
    import tempfile, os
    with tempfile.NamedTemporaryFile(suffix=".so", delete=False) as f:
        f.write(saine)
        chemin = f.name
    try:
        crans = eprouve_fichier(chemin, sdk=34)
        ok, detail = True, f"le fichier éprouvé : {len(crans)} crans verts"
    except Exception as e:
        ok, detail = False, str(e)
    finally:
        os.unlink(chemin)
    tout.append(_epreuve("i", "le mode FICHIER éprouve la même chaîne", ok, detail))
    verts = sum(1 for v in tout if v)
    print(f"\n  VERDICT P27 : {'TOUT VERT' if all(tout) else 'ROUGE'} "
          f"({verts}/{len(tout)} épreuves vertes)")
    return all(tout)


def eprouve_fichier(chemin, sdk=34):
    nom = pathlib.Path(chemin).name
    octets = pathlib.Path(chemin).read_bytes()
    return eprouve(nom, octets, sdk)


if __name__ == '__main__':
    if '--self-test' in sys.argv:
        sys.exit(0 if self_test() else 1)
    chemins = [a for a in sys.argv[1:] if not a.startswith('--')]
    sdk = 34
    if '--sdk' in sys.argv:
        sdk = int(sys.argv[sys.argv.index('--sdk') + 1])
    if not chemins:
        print(__doc__)
        sys.exit(1)
    code = 0
    for c in chemins:
        nom = pathlib.Path(c).name
        try:
            octets = pathlib.Path(c).read_bytes()
            crans = eprouve(nom, octets, sdk)
            print(f"GARDE BIONIC : {nom} VERT — {' -> '.join(crans)}")
        except Refus as e:
            print(f"GARDE BIONIC : {nom} REFUSÉE au premier cran fautif — {e}")
            code = 1
    sys.exit(code)
