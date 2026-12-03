/* FICHIER: test-loupe-13.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#include "../source/loupe-13.c"

/* Modèle de référence indépendant pour V1 différentiel */
int modele_recherche(const uint8_t *fenetre, size_t taille_fenetre,
                     const uint8_t *motif, size_t taille_motif,
                     size_t depart) {
    if (taille_motif == 0 || taille_motif > 32 || depart > taille_fenetre) {
        return -5;
    }
    if (depart == taille_fenetre || taille_motif > taille_fenetre - depart) {
        return -1;
    }
    for (size_t i = depart; i <= taille_fenetre - taille_motif; ++i) {
        int match = 1;
        for (size_t j = 0; j < taille_motif; ++j) {
            if (fenetre[i + j] != motif[j]) {
                match = 0;
                break;
            }
        }
        if (match) {
            return (int)i;
        }
    }
    return -1;
}

/* Fonction pour générer un vecteur aléatoire */
void generer_vecteur(uint8_t **fenetre, size_t *taille_fenetre,
                     uint8_t **motif, size_t *taille_motif,
                     size_t *depart) {
    *taille_fenetre = rand() % 4097;
    *fenetre = malloc(*taille_fenetre);
    for (size_t i = 0; i < *taille_fenetre; ++i) {
        (*fenetre)[i] = rand() % 256;
    }

    *taille_motif = 1 + rand() % 32;
    *motif = malloc(*taille_motif);
    for (size_t i = 0; i < *taille_motif; ++i) {
        (*motif)[i] = rand() % 256;
    }

    *depart = rand() % (*taille_fenetre + 1);
}

int main() {
    srand(20261202);
    int tous_verts = 1;

    /* --- V1 : Différentiel (1000 cas) --- */
    printf("--- V1 : Différentiel (1000 cas) ---\n");
    for (int i = 0; i < 1000; ++i) {
        uint8_t *fenetre, *motif;
        size_t taille_fenetre, taille_motif, depart;
        generer_vecteur(&fenetre, &taille_fenetre, &motif, &taille_motif, &depart);

        int res_piece = recherche_octet(fenetre, taille_fenetre, motif, taille_motif, depart);
        int res_modele = modele_recherche(fenetre, taille_fenetre, motif, taille_motif, depart);

        if (res_piece == res_modele) {
            printf("V1 : VERT (cas %d)\n", i + 1);
        } else {
            printf("V1 : ROUGE : Différence sur le cas %d. Piece: %d, Modele: %d\n", i + 1, res_piece, res_modele);
            tous_verts = 0;
        }

        free(fenetre);
        free(motif);
    }

    /* --- V2 : Doré (cas de l'école) --- */
    printf("\n--- V2 : Doré (cas de l'école) ---\n");
    struct {
        const char *name;
        uint8_t fenetre[256];
        size_t taille_fenetre;
        uint8_t motif[32];
        size_t taille_motif;
        size_t depart;
        int expected;
    } golden_tests[] = {
        {"Motif au début", "abcdef", 6, "abc", 3, 0, 0},
        {"Motif à la fin", "xyz123", 6, "123", 3, 0, 3},
        {"Motif au milieu", "pqrstuv", 7, "stu", 3, 2, 4},
        {"Départ au milieu", "0123456789", 10, "567", 3, 5, 5},
        {"Occurrence double (première)", "ababab", 6, "ab", 2, 0, 0},
        {"Occurrence répétitive (première)", "AAAAAB", 6, "AAA", 3, 0, 0},
        {"Pas d'occurrence", "no_match_here", 14, "xyz", 3, 0, -1},
        {"Motif plus long que la fenêtre restante", "short", 5, "longer", 6, 0, -1},
        {"Départ à la fin de la fenêtre", "abcde", 5, "f", 1, 5, -1},
        {"Cheval sur départ", "012345", 6, "234", 3, 2, 2}
    };

    for (size_t i = 0; i < sizeof(golden_tests) / sizeof(golden_tests[0]); ++i) {
        int res = recherche_octet(golden_tests[i].fenetre, golden_tests[i].taille_fenetre,
                                  golden_tests[i].motif, golden_tests[i].taille_motif,
                                  golden_tests[i].depart);
        if (res == golden_tests[i].expected) {
            printf("V2 : VERT (%s)\n", golden_tests[i].name);
        } else {
            printf("V2 : ROUGE : Echec sur '%s'. Attendu: %d, Observe: %d\n", golden_tests[i].name, golden_tests[i].expected, res);
            tous_verts = 0;
        }
    }

    /* --- V3 : Rejet (entrées invalides) --- */
    printf("\n--- V3 : Rejet (entrées invalides) ---\n");
    struct {
        const char *name;
        uint8_t *fenetre;
        size_t taille_fenetre;
        uint8_t *motif;
        size_t taille_motif;
        size_t depart;
        int expected;
    } rejection_tests[] = {
        {"Motif vide (E1)", (uint8_t*)"data", 4, (uint8_t*)"", 0, 0, -5},
        {"Motif trop long (E2)", (uint8_t*)"data", 4, (uint8_t*)"this_is_too_long", 33, 0, -5},
        {"Départ hors fenêtre (E3)", (uint8_t*)"data", 4, (uint8_t*)"at", 2, 5, -5}
    };

    for (size_t i = 0; i < sizeof(rejection_tests) / sizeof(rejection_tests[0]); ++i) {
        int res = recherche_octet(rejection_tests[i].fenetre, rejection_tests[i].taille_fenetre,
                                  rejection_tests[i].motif, rejection_tests[i].taille_motif,
                                  rejection_tests[i].depart);
        if (res == rejection_tests[i].expected) {
            printf("V3 : VERT (%s)\n", rejection_tests[i].name);
        } else {
            printf("V3 : ROUGE : Echec sur '%s'. Attendu: %d, Observe: %d\n", rejection_tests[i].name, rejection_tests[i].expected, res);
            tous_verts = 0;
        }
    }

    /* --- V4 : Falsification (retourne la seconde occurrence) --- */
    printf("\n--- V4 : Falsification (retourne la seconde occurrence) ---\n");
    uint8_t fenetre_falsif[] = "find_the_first_then_the_second";
    uint8_t motif_falsif[] = "the";
    size_t taille_fenetre_falsif = sizeof(fenetre_falsif) - 1;
    size_t taille_motif_falsif = sizeof(motif_falsif) - 1;
    size_t depart_falsif = 0;

    int res_falsif = recherche_octet(fenetre_falsif, taille_fenetre_falsif,
                                     motif_falsif, taille_motif_falsif,
                                     depart_falsif);

    if (res_falsif == 5) { /* La première occurrence est à 5 */
        printf("V4 : VERT : La pièce a correctement ignoré la falsification et retourné la première occurrence (%d).\n", res_falsif);
    } else if (res_falsif == 19) { /* La seconde occurrence est à 19 */
        printf("V4 : ROUGE : Falsification réussie. La pièce a retourné la seconde occurrence (%d) au lieu de la première.\n", res_falsif);
        tous_verts = 0;
    } else {
        printf("V4 : ROUGE : Comportement inattendu. Observe: %d. Attendu: 5 (première) ou 19 (seconde).\n", res_falsif);
        tous_verts = 0;
    }

    printf("\n--- VERDIT FINAL ---\n");
    if (tous_verts) {
        printf("TOUS-LES-VECTEURS-VERTS\n");
        return 0;
    } else {
        printf("AU MOINS UN VECTEUR ROUGE\n");
        return 1;
    }
}
