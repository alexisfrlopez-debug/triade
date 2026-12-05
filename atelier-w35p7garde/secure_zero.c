/* TRIADE — LE MODULE NATIF DE ZÉROÏSATION (le prompt 7, tâche 3 — la vague 35)
 * secure_zero.c — LE LABO, JAMAIS LE COFFRE RÉEL :
 *   le module opère sur des copies de laboratoire ; les phrases de test de
 *   l'autotest sont PUBLIQUES et MARQUÉES ; le coffre de jetons réel n'est
 *   jamais touché par ce code (aucun accès fichier).
 *
 * Les trois gestes prescrits :
 *   1. mlock            — la page clé verrouillée en mémoire (aucun swap) ;
 *   2. zéroïsation      — memset AU TRAVERS D'UN POINTEUR VOLATILE (le
 *      compilateur ne peut pas l'élider : la leçon CF2 — la borne Python
 *      best-effort est nommée depuis la vague 18) PUIS relecture VÉRIFIÉE
 *      OCTET PAR OCTET — la porte fail-closed ;
 *   3. dumpable cleared — prctl(PR_SET_DUMPABLE, 0) : le noyau ne core-dump
 *      plus le processus — la mémoire clé ne s'écrit pas sur disque.
 *
 * Convention : tout retour 0 = VERT ; tout retour non nul = REFUS NOMMÉ.
 */
#include <errno.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/prctl.h>

/* le pointeur volatile : l'appel ne peut être ni supprimé ni réordonné hors
 * du chemin de contrôle (memset direct peut être éliminé si la mémoire n'est
 * plus lue ensuite — l'élimination est PRECISÉMENT ce que la relecture
 * octet par octet rend impossible) */
static void *(*volatile triade_memset_ptr)(void *, int, size_t) = memset;

/* LA VÉRIFICATION SEULE (la relecture octet par octet) — exposée pour le
 * contrôle négatif : un dump non zéroisé DOIT être refusé. Retour : 0 si tout
 * est nul, sinon l'index (1-based) du premier octet survivant. */
int triade_verifie_zero(const void *p, size_t n)
{
    const volatile unsigned char *q = (const volatile unsigned char *)p;
    for (size_t i = 0; i < n; i++)
        if (q[i] != 0x00)
            return (int)(i + 1);
    return 0;
}

/* LA ZÉROÏSATION VÉRIFIÉE : zéroise PUIS relit. Retour 0 = VERT (tout nul) ;
 * retour > 0 = l'index du premier octet survivant (REFUS nommé) ;
 * retour -1 = argument invalide. */
int triade_secure_zero(void *p, size_t n)
{
    if (p == 0)
        return n ? -1 : 0;
    triade_memset_ptr(p, 0, n);
    return triade_verifie_zero(p, n);
}

/* mlock : retour 0 = VERT (la page verrouillée) ; -1 = le refus NOMMÉ du
 * bac (RLIMIT_MEMLOCK / seccomp — errno portant la cause, jamais habillé). */
int triade_mlock(const void *p, size_t n)
{
    return mlock(p, n);
}

int triade_munlock(const void *p, size_t n)
{
    return munlock(p, n);
}

/* dumpable cleared : retour 0 = VERT. */
int triade_set_nondumpable(void)
{
    return prctl(PR_SET_DUMPABLE, 0, 0, 0, 0);
}

int triade_get_dumpable(void)
{
    return prctl(PR_GET_DUMPABLE, 0, 0, 0, 0);
}
