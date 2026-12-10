/* FICHIER: loupe-13.c */
#include <stddef.h>
#include <stdint.h>
#include <string.h>

#define MOTIF_MAX 32

int recherche_octet(const uint8_t *fenetre, size_t taille_fenetre,
                    const uint8_t *motif, size_t taille_motif,
                    size_t depart) {
    /* Contraintes d'entrée (E1, E2, E3) */
    if (taille_motif == 0 || taille_motif > MOTIF_MAX || depart > taille_fenetre) {
        return -5;
    }

    /* Cas triviaux (Q2, Q3) */
    if (depart == taille_fenetre || taille_motif > taille_fenetre - depart) {
        return -1;
    }

    /* Recherche de la première occurrence (Q1, Q4) */
    for (size_t i = depart; i <= taille_fenetre - taille_motif; ++i) {
        if (memcmp(&fenetre[i], motif, taille_motif) == 0) {
            return (int)i;
        }
    }

    /* Aucune occurrence trouvée */
    return -1;
}
