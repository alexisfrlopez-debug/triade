/* ============================================================================
 * terrain_core.h — LE CŒUR PORTABLE DU KIT TERRAIN P4 (v100)
 * ============================================================================
 * La partie ÉPROUVABLE AU BAC : le SHA-256 (le constat des pièces), le CRC-32
 * et L'ASSEMBLEUR ZIP en mode stockage (le retour de preuves). AUCUNE dépendance
 * Windows ici — les mêmes sources compilent au bac (Linux, bac_test_core.c)
 * et au pilote (TERRAIN-P4-0CLIC.c) : le mécanisme éprouvé ici est le mécanisme
 * qui vivra au poste du maître (la limitation nommée : l'exe ne court pas au
 * bac — le cœur, lui, y court VRAIMENT).
 * ==========================================================================*/
#ifndef TERRAIN_CORE_H
#define TERRAIN_CORE_H

#include <stddef.h>
#include <stdint.h>

/* --- SHA-256 (FIPS 180-4) ------------------------------------------------ */
typedef struct {
    uint32_t etat[8];
    uint64_t bits;
    unsigned char tampon[64];
    size_t rempli;
} sha256_ctx;

void sha256_init(sha256_ctx *c);
void sha256_maj(sha256_ctx *c, const void *donnees, size_t n);
void sha256_fin(sha256_ctx *c, unsigned char sortie[32]);
/* le condensé hexadécimal minuscule (sortie : 65 octets, terminé) */
void sha256_hex(const void *donnees, size_t n, char sortie[65]);
/* le condensé d'un FICHIER ENTIER ; rend 0 si lu, 1 si le fichier manqua */
int sha256_fichier(const char *chemin, char sortie[65]);

/* --- CRC-32 (IEEE 802.3, le zip) ----------------------------------------- */
uint32_t crc32(const void *donnees, size_t n);

/* --- L'ASSEMBLEUR ZIP (mode stockage, zéro dépendance) -------------------- */
typedef struct zip_s zip_t;

zip_t *zip_creer(const char *chemin);   /* NULL si l'ouverture refusa        */
/* ajoute UNE pièce (le nom DANS le zip, les données, la taille) ; 0 si vert */
int zip_ajouter(zip_t *z, const char *nom_dans_zip,
                const void *donnees, size_t taille);
/* écrit l'annuaire central et FERME ; 0 si vert ; libère z dans tous les cas */
int zip_finaliser(zip_t *z);

/* --- la lecture d'un fichier entier (malloc — libérer par free) ----------- */
/* rend 0 (et la piece a *sortie, sa taille a *taille) si lu ; 1 si manque ;  */
/* 2 si memoire                                                                */
int lire_fichier(const char *chemin, unsigned char **sortie, size_t *taille);

#endif /* TERRAIN_CORE_H */
