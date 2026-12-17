#!/usr/bin/env python3
"""
terrain_factice_syscalls.py — P23 (le second geste) : LE TERRAIN FACTICE DES
SYSCALLS REJOINT LE KIT — LE JOURNAL SÉMANTIQUE POUR ORACLE (kit v1.4.4).

Née au projet-fils VoixLocale-MC (CH-09, D61-fils — la proposition P16
d'antan, servie au kit par P23 : « le terrain factice des syscalls rejoint
le kit [le journal sémantique pour oracle] »). La différentielle croisée
des blocs à syscalls confronte LE JOURNAL SÉMANTIQUE, PAS LES NUMÉROS :
l'ISA change le numéro (write = 64 chez aarch64, 1 chez x86-64 ; openat chez
l'un, open/openat chez l'autre — le noyau aarch64 ne connaît PAS open),
JAMAIS le comportement. Les adresses divergent par ISA, LE FLUX NON.

Le terrain virtualise :
  - LE SYSTÈME DE FICHIERS : un dict chemin -> octets ; les fd ouverts
    vivent à partir de 3 ; read rend les octets du fichier à la position ;
    L'ÉCRITURE vit au fichier (O_CREAT/O_TRUNC honorés, l'append à la
    position, les répertoires nommés refusent -EISDIR) ;
  - LES POLITIQUES : comportement_write/comportement_read — le simulacre
    des écritures partielles et lectures courtes ;
  - LE JOURNAL : la liste des événements sémantiques — C'EST L'ORACLE de
    la différentielle ;
  - LE POSITIONNEMENT : lseek SEEK_SET seul au contrat.

LA LIMITE DE CLASSE : le terrain virtualise le COMPORTEMENT des appels,
pas le noyau — ni planification, ni signaux, ni E/S asynchrones ; le réel
s'éprouve au terrain du maître.

--self-test : LA DIFFÉRENTIELLE CROISÉE SINTHÉTIQUE — la MÊME séquence
(open O_CREAT|O_TRUNC -> write « hello » -> close -> open -> read ->
close -> exit_group) vit aux DEUX faces ISA à l'émulateur (unicorn), et
LES JOURNAUX SE CONFRONTENT : identiques événement par événement, la
preuve que l'oracle porte le FLUX, jamais les numéros.

Dépendances : keystone, capstone inutile ici, unicorn (les deux faces) ;
une dépendance absente est NOMMÉE, jamais muette.
"""
import sys

try:
    import keystone
    import unicorn
    from unicorn import Uc, UC_HOOK_INSN, UC_HOOK_INTR
    from unicorn.x86_const import (UC_X86_INS_SYSCALL, UC_X86_REG_RAX,
                                   UC_X86_REG_RDI, UC_X86_REG_RSI, UC_X86_REG_RDX)
    from unicorn.arm64_const import (UC_ARM64_REG_X0, UC_ARM64_REG_X1,
                                     UC_ARM64_REG_X2, UC_ARM64_REG_X8,
                                     UC_ARM64_REG_PC)
except ImportError:
    Uc = None

MASQUE = 0xFFFFFFFFFFFFFFFF


class TerrainFactice:
    """Le modèle commun — les deux faces ISA y passent."""

    def __init__(self):
        self.fichiers = {}          # chemin (str) -> octets
        self.repertoires = set()    # les chemins nommés répertoires
        self.fd_ouverts = {}        # fd -> [chemin, position]
        self.prochain_fd = 3
        self.journal = []           # les événements sémantiques (l'oracle)
        self.comportement_write = lambda fd, donnees, compte: compte
        self.comportement_read = lambda fd, reste: reste
        self.forcer_fstat = False   # le drapeau du refus simulé (-EIO)
        self.code_sortie = None     # le code du exit_group vu

    # ---- le modèle ----
    def ouvrir(self, chemin: bytes, flags: int):
        chemin_s = chemin.split(b'\x00')[0].decode('utf-8', 'surrogateescape')
        self.journal.append(('open', chemin_s, flags))
        if chemin_s in self.repertoires:
            return -21              # -EISDIR
        if chemin_s not in self.fichiers:
            if flags & 0x40:         # O_CREAT — l'écriture vit au fichier
                self.fichiers[chemin_s] = b''
            else:
                return -2           # -ENOENT
        elif flags & 0x200:          # O_TRUNC — le fichier TRONQUÉ à zéro
            self.fichiers[chemin_s] = b''
        fd = self.prochain_fd
        self.prochain_fd += 1
        self.fd_ouverts[fd] = [chemin_s, 0]
        return fd

    def fstat(self, fd, adresse_buf, uc):
        self.journal.append(('fstat', fd))
        if self.forcer_fstat:
            return -5               # -EIO (le refus simulé)
        if fd not in self.fd_ouverts:
            return -9               # -EBADF
        taille = len(self.fichiers[self.fd_ouverts[fd][0]])
        uc.mem_write(adresse_buf + 48, taille.to_bytes(8, 'little'))
        return 0

    def lire(self, fd, adresse, compte, uc):
        self.journal.append(('read', fd, compte))
        if fd not in self.fd_ouverts:
            return -9
        chemin, pos = self.fd_ouverts[fd]
        donnees = self.fichiers[chemin]
        reste = max(0, len(donnees) - pos)
        n = self.comportement_read(fd, min(compte, reste))
        n = max(0, min(n, reste))
        if n:
            uc.mem_write(adresse, donnees[pos:pos + n])
        self.fd_ouverts[fd][1] = pos + n
        return n

    def fermer(self, fd):
        self.journal.append(('close', fd))
        if fd in self.fd_ouverts:
            del self.fd_ouverts[fd]
            return 0
        return -9

    def ecrire(self, fd, adresse, compte, uc):
        donnees = bytes(uc.mem_read(adresse, compte)) if compte else b''
        rendu = self.comportement_write(fd, donnees, compte)
        self.journal.append(('write', fd, donnees, rendu))
        if fd in (1, 2):
            return rendu            # stdout/stderr
        if fd not in self.fd_ouverts:
            return -9               # -EBADF
        chemin, pos = self.fd_ouverts[fd]
        corps = bytearray(self.fichiers[chemin])
        if pos + rendu > len(corps):        # l'append au-delà de la fin
            corps += b'\x00' * (pos + rendu - len(corps))
        corps[pos:pos + rendu] = donnees[:rendu]
        self.fichiers[chemin] = bytes(corps)
        self.fd_ouverts[fd][1] = pos + rendu
        return rendu

    def positionner(self, fd, offset, whence):
        self.journal.append(('lseek', fd, offset, whence))
        if fd not in self.fd_ouverts:
            return -9                   # -EBADF
        if whence != 0:                 # SEEK_SET seul au contrat
            return -22
        self.fd_ouverts[fd][1] = offset
        return offset

    def sortir(self, code):
        self.journal.append(('exit_group', code & 0xFFFFFFFF))
        self.code_sortie = code & 0xFFFFFFFF

    def retenir(self, chemin: str, octets: bytes):
        self.fichiers[chemin] = octets


def _lire_chemin(uc, adresse, limite=512):
    brut = bytes(uc.mem_read(adresse, limite))
    return brut.split(b'\x00')[0]


def virtualiser_x86(uc, terrain: TerrainFactice):
    """La face x86-64 : le hook SYSCALL (nr à rax, args rdi/rsi/rdx)."""

    def cb(uc, user):
        nr = uc.reg_read(UC_X86_REG_RAX)
        a0 = uc.reg_read(UC_X86_REG_RDI)
        a1 = uc.reg_read(UC_X86_REG_RSI)
        a2 = uc.reg_read(UC_X86_REG_RDX)
        r = 0
        if nr == 0:                                    # read
            r = terrain.lire(a0, a1, a2, uc)
        elif nr == 1:                                  # write
            r = terrain.ecrire(a0, a1, a2, uc)
        elif nr == 2:                                  # open
            r = terrain.ouvrir(_lire_chemin(uc, a0), a1)
        elif nr == 257:                               # openat
            r = terrain.ouvrir(_lire_chemin(uc, a1), a2)
        elif nr == 3:                                  # close
            r = terrain.fermer(a0)
        elif nr == 5:                                  # fstat
            r = terrain.fstat(a0, a1, uc)
        elif nr == 8:                                   # lseek
            r = terrain.positionner(a0, a1, a2)
        elif nr == 231:                                # exit_group
            terrain.sortir(a0)
            uc.emu_stop()
            return
        else:
            r = -38                                    # -ENOSYS
        uc.reg_write(UC_X86_REG_RAX, r & MASQUE)

    uc.hook_add(UC_HOOK_INSN, cb, None, 1, 0, UC_X86_INS_SYSCALL)


def virtualiser_a64(uc, terrain: TerrainFactice):
    """La face aarch64 : le hook INTR (svc #0 — l'opcode 01 00 00 D4 à
    PC-4 : AU CROCHET, PC POINTE DÉJÀ APRÈS le svc [l'auto-avancement
    d'unicorn] ; nr à x8, args x0-x3 ; le PC NE SE RE-POSE JAMAIS)."""

    def cb(uc, intno, user):
        pc = uc.reg_read(UC_ARM64_REG_PC)
        op = bytes(uc.mem_read(pc - 4, 4))
        if op != b"\x01\x00\x00\xd4":
            return                     # pas un svc #0 — l'exception vit
        nr = uc.reg_read(UC_ARM64_REG_X8)
        a0 = uc.reg_read(UC_ARM64_REG_X0)
        a1 = uc.reg_read(UC_ARM64_REG_X1)
        a2 = uc.reg_read(UC_ARM64_REG_X2)
        r = 0
        if nr == 63:                                   # read
            r = terrain.lire(a0, a1, a2, uc)
        elif nr == 64:                                 # write
            r = terrain.ecrire(a0, a1, a2, uc)
        elif nr == 56:                                 # openat
            r = terrain.ouvrir(_lire_chemin(uc, a1), a2)
        elif nr == 57:                                 # close
            r = terrain.fermer(a0)
        elif nr == 80:                                 # fstat
            r = terrain.fstat(a0, a1, uc)
        elif nr == 62:                                 # lseek
            r = terrain.positionner(a0, a1, a2)
        elif nr == 94:                                 # exit_group
            terrain.sortir(a0)
            uc.emu_stop()
            return
        else:
            r = -38                                    # -ENOSYS
        uc.reg_write(UC_ARM64_REG_X0, r & MASQUE)

    uc.hook_add(UC_HOOK_INTR, cb)


# ---------------- LA DIFFÉRENTIELLE CROISÉE SYNTHÉTIQUE (self-test) ----------------
BASE, PILE, DONNEES = 0x100000, 0x200000, 0x300000
CHEMIN, TAMPON_ECRIT, TAMPON_LECT = 0x300000, 0x300100, 0x300200

SEQ_X86 = """mov rax, 257
mov rdi, -100
mov rsi, 0x300000
mov rdx, 0x241
syscall
mov rdi, rax
mov rax, 1
mov rsi, 0x300100
mov rdx, 5
syscall
mov rax, 3
syscall
mov rax, 257
mov rsi, 0x300000
mov rdx, 0
syscall
mov rdi, rax
mov rax, 0
mov rsi, 0x300200
mov rdx, 16
syscall
mov rax, 3
syscall
mov rax, 231
mov rdi, 0
syscall"""

SEQ_A64 = """mov x8, #56
mov x1, #0x300000
mov x2, #0x241
svc #0
mov x19, x0
mov x0, x19
movz x1, #0x30, lsl #16
movk x1, #0x100
mov x2, #5
mov x8, #64
svc #0
mov x0, x19
mov x8, #57
svc #0
mov x8, #56
mov x1, #0x300000
mov x2, #0
svc #0
mov x19, x0
mov x0, x19
movz x1, #0x30, lsl #16
movk x1, #0x200
mov x2, #16
mov x8, #63
svc #0
mov x0, x19
mov x8, #57
svc #0
mov x8, #94
mov x0, #0
svc #0"""


def _epreuve(numero, libelle, ok, detail):
    print(f"  {numero} {libelle:70s} {'VERT' if ok else 'ROUGE'}  {detail}")
    return ok


def _lancer(seq, arch):
    ks = keystone.Ks(keystone.KS_ARCH_X86 if arch == "x86"
                     else keystone.KS_ARCH_ARM64,
                     keystone.KS_MODE_64 if arch == "x86" else 0)
    enc, _ = ks.asm(seq)
    terrain = TerrainFactice()
    if arch == "x86":
        uc = Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_64)
        virtualiser_x86(uc, terrain)
    else:
        uc = Uc(unicorn.UC_ARCH_ARM64, unicorn.UC_MODE_LITTLE_ENDIAN)
        virtualiser_a64(uc, terrain)
    uc.mem_map(BASE, 0x1000)
    uc.mem_map(PILE, 0x1000)
    uc.mem_map(DONNEES, 0x1000)
    uc.mem_write(BASE, bytes(enc))
    uc.mem_write(CHEMIN, b"essai.txt\x00")
    uc.mem_write(TAMPON_ECRIT, b"hello")
    uc.emu_start(BASE, BASE + len(enc), count=512)
    return terrain


def self_test():
    print("TERRAIN FACTICE DES SYSCALLS (P23) — le journal sémantique pour oracle "
          "(la différentielle croisée synthétique)\n")
    if Uc is None:
        print("  ROUGE  unicorn/keystone absents : pip install unicorn keystone-engine")
        return False
    tout = []
    # la face x86-64
    t_x86 = _lancer(SEQ_X86, "x86")
    flux_attendu = ["open", "write", "close", "open", "read", "close", "exit_group"]
    flux_x86 = [e[0] for e in t_x86.journal]
    tout.append(_epreuve("a", "la face x86-64 vit la séquence ENTIÈRE (7 événements)",
                          flux_x86 == flux_attendu, f"{' -> '.join(flux_x86)}"))
    ecrit = next((e for e in t_x86.journal if e[0] == 'write'), None)
    tout.append(_epreuve("b", "l'écriture porta « hello » (5 octets) au fichier",
                          ecrit and ecrit[2] == b"hello" and ecrit[3] == 5,
                          f"write({ecrit[1]}, {ecrit[2]!r}, {ecrit[3]})" if ecrit else "aucun write"))
    tout.append(_epreuve("c", "le code de sortie x86 = 0 (exit_group vu)",
                          t_x86.code_sortie == 0, f"code = {t_x86.code_sortie}"))
    # la face aarch64 — LES MÊMES événements, D'AUTRES numéros d'appels
    t_a64 = _lancer(SEQ_A64, "a64")
    flux_a64 = [e[0] for e in t_a64.journal]
    tout.append(_epreuve("d", "la face aarch64 vit LA MÊME séquence (write = 64 ici, 1 là-bas)",
                          flux_a64 == flux_attendu, f"{' -> '.join(flux_a64)}"))
    # LA CONFRONTATION : les journaux sémantiques IDENTIQUES — l'oracle porte
    # le flux, jamais les numéros
    identiques = t_x86.journal == t_a64.journal
    tout.append(_epreuve("e", "LES JOURNAUX CONFRONTÉS : identiques événement par événement",
                          identiques,
                          "l'ISA changea les numéros (write 1 vs 64, open 257 vs openat 56), "
                          "JAMAIS le comportement"))
    # le modèle : O_TRUNC + la lecture relit l'écrit
    lu = t_a64.fichiers.get("essai.txt")
    tout.append(_epreuve("f", "le modèle porta l'écriture AU FICHIER (le dict relit « hello »)",
                          lu == b"hello", f"fichiers['essai.txt'] = {lu!r}"))
    print(f"\n  VERDICT P23b : {'TOUT VERT' if all(tout) else 'ROUGE'} "
          f"({sum(1 for v in tout if v)}/{len(tout)} épreuves vertes)")
    return all(tout)


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(0 if self_test() else 1)
    print(__doc__)
    sys.exit(0)
