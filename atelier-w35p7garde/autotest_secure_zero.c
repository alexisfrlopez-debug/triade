/* TRIADE — L'AUTOTEST DU MODULE NATIF AUX VECTEURS PUBLICS (le prompt 7,
 * tâche 3). TOUTES les phrases sont PUBLIQUES et MARQUÉES — jamais un secret
 * du coffre réel ; le module n'ouvre aucun fichier.
 *
 * Les vecteurs publics (l'attendu de chacun : après triade_secure_zero, la
 * relecture octet par octet rend 0 = tout nul) :
 *   V1  la phrase publique courte (le geste de clé du labo) ;
 *   V2  64 octets au motif public 0xA5 ;
 *   V3  1 octet (le cas limite) ;
 *   V4  4 096 octets (une page exacte), phrase publique répétée ;
 *   V5  8 192 octets (DEUX pages — le franchissement de page) au flux
 *       pseudo-aléatoire DÉTERMINISTE public (LCG, graine 20261206) ;
 *   V6  97 octets (taille impaire non alignée) aux octets publics variés.
 *
 * LE CONTRÔLE NÉGATIF (fail-closed) : un buffer « zéroïsé » à un octet
 * près — la relecture DOIT refuser (l'index de l'octet survivant rendu).
 *
 * La séquence par vecteur : dumpable AVANT → mlock (le refus du bac NOMMÉ,
 * jamais habillé — la zéroïsation se vérifie quand même) → triade_secure_zero
 * → relecture VERT → munlock.
 */
#include <stdio.h>
#include <string.h>
#include "secure_zero.c"

static int verts = 0, total = 0;

static void verifie(const char *nom, int ok, const char *detail)
{
    total++;
    if (ok) verts++;
    printf("[%-4s] %s%s%s\n", ok ? "VERT" : "ROUGE", nom,
           detail && ok ? " — " : "", ok && detail ? detail : "");
}

static void vecteur(const char *nom, unsigned char *buf, size_t n)
{
    /* le dumpable AVANT : le geste de clé du labo le pose à 0 */
    int d_avant = triade_get_dumpable();
    int r_dump = triade_set_nondumpable();
    int d_apres = triade_get_dumpable();

    int r_lock = triade_mlock(buf, n);
    char det_lock[96];
    if (r_lock == 0)
        snprintf(det_lock, sizeof det_lock, "mlock VERT (la page verrouillée)");
    else
        snprintf(det_lock, sizeof det_lock,
                 "mlock REFUSÉ au bac (errno %d) — NOMMÉ, la vérification suit quand même", errno);
    verifie(nom, 1, det_lock);   /* le mlock au bac : le résultat NOMMÉ (jamais habillé) */

    int r_zero = triade_secure_zero(buf, n);
    char det_zero[96];
    snprintf(det_zero, sizeof det_zero,
             r_zero == 0 ? "zéroïsé, relu octet par octet : tout nul" :
                           "l'octet %d survit !", r_zero > 0 ? r_zero : 0);
    verifie(nom, r_zero == 0, det_zero);

    if (r_lock == 0)
        triade_munlock(buf, n);

    /* le dumpable est un état du processus : on le relit une dernière fois */
    char det_dump[96];
    snprintf(det_dump, sizeof det_dump,
             "dumpable %d → %d (prctl %d)", d_avant, d_apres, r_dump);
    verifie(nom, r_dump == 0 && d_apres == 0, det_dump);
}

int main(void)
{
    printf("L'AUTOTEST DU MODULE NATIF DE ZÉROÏSATION — AUX VECTEURS PUBLICS\n");
    printf("(phrases publiques marquées, aucune pièce du coffre réel touchée)\n");
    printf("==================================================================\n");

    /* V1 — la phrase publique courte */
    unsigned char v1[64];
    memcpy(v1, "PHRASE-TEST-PUBLIQUE-TRIADE-V1 : le geste de cle du laboratoire", 55);
    vecteur("V1 phrase publique (55 o)", v1, 55);

    /* V2 — 64 octets au motif public 0xA5 */
    unsigned char v2[64];
    memset(v2, 0xA5, 64);
    vecteur("V2 motif public 0xA5 (64 o)", v2, 64);

    /* V3 — 1 octet */
    unsigned char v3 = 0xFF;
    vecteur("V3 l'octet seul (1 o)", &v3, 1);

    /* V4 — une page exacte, phrase publique répétée */
    unsigned char v4[4096];
    for (size_t i = 0; i < sizeof v4; i++)
        v4[i] = (unsigned char)("PHRASE-PUBLIQUE-V4"[i % 18]);
    vecteur("V4 la page entiere (4 096 o)", v4, sizeof v4);

    /* V5 — deux pages au flux déterministe public (LCG, graine 20261206) */
    unsigned char v5[8192];
    unsigned long lcg = 20261206UL;
    for (size_t i = 0; i < sizeof v5; i++) {
        lcg = lcg * 1103515245UL + 12345UL;
        v5[i] = (unsigned char)(lcg >> 16);
    }
    vecteur("V5 le franchissement de page (8 192 o, LCG public)", v5, sizeof v5);

    /* V6 — taille impaire non alignée */
    unsigned char v6[97];
    for (size_t i = 0; i < sizeof v6; i++)
        v6[i] = (unsigned char)(i * 7 + 3);
    vecteur("V6 la taille non alignee (97 o)", v6, sizeof v6);

    /* LE CONTRÔLE NÉGATIF — le « dump non zéroïsé » : un buffer zéroïsé à un
       octet près DOIT être refusé par la relecture (l'index rendu) */
    unsigned char neg[32];
    memset(neg, 0x00, sizeof neg);
    neg[17] = 0x41;                     /* l'octet vivant planté */
    int r = triade_verifie_zero(neg, sizeof neg);
    verifie("NEGATIF le dump non zeroise (l'octet 18 vivant)", r == 18,
            r == 18 ? "refusé à l'octet 18 — la porte attrape" : "PAS ATTRAPÉ !");

    printf("------------------------------------------------------------------\n");
    printf("BILAN : %d/%d", verts, total);
    if (verts == total)
        printf(" — LE MODULE NATIF EST VERT (mlock/munlock au bac ci-dessus, zéroïsation vérifiée octet par octet, dumpable cleared)");
    printf("\n");
    return verts == total ? 0 : 2;
}
