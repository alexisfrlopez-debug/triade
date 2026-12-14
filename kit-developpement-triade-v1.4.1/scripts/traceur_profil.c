/* traceur_profil.c — traceur ptrace générique du kit de terrain du profil
 * (proposition P7 du retour d'expérience VoixLocale-MC, D296 ; spécification
 * TRIADE v0.16.0 § 13.6 ; manuel agent v0.4.1 § 7.6).
 *
 * « Voir les registres à l'instruction fautive » est la moitié du temps de
 * débogage du code machine écrit à la main. Deux défauts du recodage
 * VoixLocale-MC (slot de pile sale, aliasing 32/64) n'ont pas cédé à
 * l'analyse statique et ont cédé en 30 secondes chacun à ce traceur.
 *
 * Usage :
 *   traceur <offset_hex> <binaire> [args du binaire...] [--hits N]
 *           [--peek REG+HEX] [--peek REG+HEX]...
 *
 *   offset_hex   : offset du point d'arrêt depuis la base de l'image (PIE)
 *   --hits N     : nombre de déclenchements avant arrêt (défaut 1, max 50)
 *   --peek REG+HEX : à chaque déclenchement, lire 8 octets à [REG+HEX]
 *                   (REG parmi rax..r15 ; HEX avec préfixe 0x ou sans)
 *
 * Comportement : fork + PTRACE_TRACEME, attente du SIGTRAP d'execve, lecture
 * de /proc/<pid>/maps pour la base de l'image, pose d'un INT3 (0xCC) à
 * base+offset, dump des 16 registres généralistes à chaque déclenchement,
 * restauration de l'octet, pas-à-pas, re-pose du piège. L'enfant est tué à
 * la fin du traçage : c'est un instrument de diagnostic, pas un lanceur.
 *
 * Compilation : cc traceur_profil.c -o traceur   (aucune dépendance)
 * Linux/x86-64. Pour tracer à travers une porte R10 : compiler la variante
 * « porte neutre » du binaire cible — jamais affaiblir le livrable.
 *
 * Référence vécue : voixlocale-mc/outils/debug/traceur.c (session S01).
 */
#include <stdio.h>
#include <stddef.h>
#include <errno.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <unistd.h>
#include <sys/ptrace.h>
#include <sys/wait.h>
#include <sys/user.h>
#include <signal.h>

#define MAX_HITS 50
#define MAX_PEEKS 16

struct peek {
    const char *reg;   /* nom du registre */
    unsigned long off; /* décalage hexadécimal */
};

/* table registre -> champ de user_regs_struct */
static const struct { const char *nom; size_t off; } REGS[] = {
    {"r15", offsetof(struct user_regs_struct, r15)},
    {"r14", offsetof(struct user_regs_struct, r14)},
    {"r13", offsetof(struct user_regs_struct, r13)},
    {"r12", offsetof(struct user_regs_struct, r12)},
    {"rbp", offsetof(struct user_regs_struct, rbp)},
    {"rbx", offsetof(struct user_regs_struct, rbx)},
    {"r11", offsetof(struct user_regs_struct, r11)},
    {"r10", offsetof(struct user_regs_struct, r10)},
    {"r9",  offsetof(struct user_regs_struct, r9)},
    {"r8",  offsetof(struct user_regs_struct, r8)},
    {"rax", offsetof(struct user_regs_struct, rax)},
    {"rcx", offsetof(struct user_regs_struct, rcx)},
    {"rdx", offsetof(struct user_regs_struct, rdx)},
    {"rsi", offsetof(struct user_regs_struct, rsi)},
    {"rdi", offsetof(struct user_regs_struct, rdi)},
    {"rip", offsetof(struct user_regs_struct, rip)},
    {"rsp", offsetof(struct user_regs_struct, rsp)},
    {"eflags", offsetof(struct user_regs_struct, eflags)},
};
#define NREGS (int)(sizeof REGS / sizeof REGS[0])

static unsigned long valeur_reg(struct user_regs_struct *r, const char *nom)
{
    for (int i = 0; i < NREGS; i++)
        if (!strcmp(REGS[i].nom, nom))
            return *(unsigned long *)((char *)r + REGS[i].off);
    return 0;
}

static void dump_regs(struct user_regs_struct *r)
{
    fprintf(stderr, "  rax=%016llx rbx=%016llx rcx=%016llx rdx=%016llx\n",
            r->rax, r->rbx, r->rcx, r->rdx);
    fprintf(stderr, "  rsi=%016llx rdi=%016llx rbp=%016llx rsp=%016llx\n",
            r->rsi, r->rdi, r->rbp, r->rsp);
    fprintf(stderr, "  r8 =%016llx r9 =%016llx r10=%016llx r11=%016llx\n",
            r->r8, r->r9, r->r10, r->r11);
    fprintf(stderr, "  r12=%016llx r13=%016llx r14=%016llx r15=%016llx\n",
            r->r12, r->r13, r->r14, r->r15);
    fprintf(stderr, "  rip=%016llx eflags=%llx\n", r->rip, r->eflags);
}

int main(int argc, char **argv)
{
    if (argc < 3) {
        fprintf(stderr, "usage: traceur <offset_hex> <binaire> [args...] "
                        "[--hits N] [--peek REG+HEX]...\n");
        return 64;
    }
    unsigned long offset = strtoul(argv[1], 0, 16);
    int max_hits = 1;
    struct peek peeks[MAX_PEEKS];
    int npeeks = 0;

    /* analyse des arguments --hits / --peek ; le reste va au binaire cible */
    char *cibles[argc];
    int ncibles = 0;
    for (int i = 2; i < argc; i++) {
        if (!strcmp(argv[i], "--hits")) {
            if (i + 1 < argc) { max_hits = atoi(argv[++i]); }
        } else if (!strcmp(argv[i], "--peek")) {
            if (i + 1 < argc && npeeks < MAX_PEEKS) {
                char *spec = argv[++i];
                char *plus = strchr(spec, '+');
                if (plus) {
                    *plus = '\0';
                    peeks[npeeks].reg = strdup(spec);
                    peeks[npeeks].off = strtoul(plus + 1, 0, 16);
                    npeeks++;
                }
            }
        } else {
            cibles[ncibles++] = argv[i];
        }
    }
    if (max_hits < 1 || max_hits > MAX_HITS) max_hits = 1;
    if (ncibles < 1) { fprintf(stderr, "binaire cible absent\n"); return 64; }
    cibles[ncibles] = NULL;

    pid_t pid = fork();
    if (pid == 0) {
        ptrace(PTRACE_TRACEME, 0, 0, 0);
        raise(SIGSTOP);
        execv(cibles[0], cibles);
        _exit(127);
    }
    int st;
    waitpid(pid, &st, 0);            /* SIGSTOP initial */
    ptrace(PTRACE_CONT, pid, 0, 0);
    waitpid(pid, &st, 0);            /* SIGTRAP d'execve */

    /* base de l'image PIE : première carte du binaire */
    char chemin[64];
    snprintf(chemin, sizeof chemin, "/proc/%d/maps", pid);
    FILE *f = fopen(chemin, "r");
    if (!f) { perror("/proc/maps"); return 1; }
    unsigned long base = 0;
    char ligne[512];
    while (fgets(ligne, sizeof ligne, f)) {
        if (strstr(ligne, cibles[0]) && strstr(ligne, "00000000")) {
            base = strtoul(ligne, 0, 16);
            break;
        }
    }
    fclose(f);
    if (!base) { fprintf(stderr, "base introuvable pour %s\n", cibles[0]); return 1; }

    unsigned long bp = base + offset;
    fprintf(stderr, "base = 0x%lx, bp = 0x%lx, hits = %d, peeks = %d\n",
            base, bp, max_hits, npeeks);

    errno = 0;
    long mot = ptrace(PTRACE_PEEKTEXT, pid, (void *)bp, 0);
    if (mot == -1 && errno) { perror("peektext"); return 1; }
    long sauve = mot;
    long piege = (mot & ~0xffUL) | 0xcc;
    ptrace(PTRACE_POKETEXT, pid, (void *)bp, (void *)piege);

    for (int hit = 0; hit < max_hits; hit++) {
        ptrace(PTRACE_CONT, pid, 0, 0);
        if (waitpid(pid, &st, 0) < 0) break;
        if (!WIFSTOPPED(st)) { fprintf(stderr, "l'enfant s'est arrêté (hit %d)\n", hit); break; }
        fprintf(stderr, "— hit %d à rip=0x%llx —\n", hit + 1,
                (unsigned long long)bp);
        struct user_regs_struct r;
        ptrace(PTRACE_GETREGS, pid, 0, &r);
        dump_regs(&r);
        for (int k = 0; k < npeeks; k++) {
            unsigned long addr = valeur_reg(&r, peeks[k].reg) + peeks[k].off;
            if (addr > 0x1000) {
                errno = 0;
                long w0 = ptrace(PTRACE_PEEKDATA, pid, (void *)addr, 0);
                if (errno) { perror("peekdata"); continue; }
                long w1 = ptrace(PTRACE_PEEKDATA, pid, (void *)(addr + 8), 0);
                fprintf(stderr, "  [%s+0x%lx]=%016lx %016lx\n",
                        peeks[k].reg, peeks[k].off, w0, w1);
            }
        }
        /* restaurer l'octet, reculer rip dessus, avancer d'une instruction,
         * puis reposer le piège pour le hit suivant */
        ptrace(PTRACE_POKETEXT, pid, (void *)bp, (void *)sauve);
        r.rip = bp;
        ptrace(PTRACE_SETREGS, pid, 0, &r);
        ptrace(PTRACE_SINGLESTEP, pid, 0, 0);
        waitpid(pid, &st, 0);
        if (!WIFSTOPPED(st)) break;
        ptrace(PTRACE_POKETEXT, pid, (void *)bp, (void *)piege);
    }

    kill(pid, SIGKILL);
    waitpid(pid, &st, 0);
    return 0;
}
