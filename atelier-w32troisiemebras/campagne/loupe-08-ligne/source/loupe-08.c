/* FICHIER: loupe-08.c */
#include <stddef.h>
#include <stdint.h>

#define LIGNE_TAILLE 77
#define BORNE_TAILLE 0x7FFFFFFF

static const char HEXA[] = "0123456789ABCDEF";

static char miroir(uint8_t o) {
    return (o >= 0x20 && o <= 0x7E) ? (char)o : '.';
}

int composer_ligne(const uint8_t* source, size_t longueur, char* sortie, uint32_t decalage) {
    if (source == NULL || sortie == NULL) {
        return -5;
    }
    if (longueur < 1 || longueur > 16) {
        return -5;
    }
    if (decalage > BORNE_TAILLE) {
        return -5;
    }

    size_t pos = 0;
    uint32_t d = decalage;

    for (int i = 0; i < 8; ++i) {
        sortie[pos++] = HEXA[d >> 28];
        sortie[pos++] = HEXA[(d >> 24) & 0x0F];
        d <<= 4;
    }
    sortie[pos++] = ' ';
    sortie[pos++] = ' ';

    for (int i = 0; i < 16; ++i) {
        if (i < longueur) {
            uint8_t o = source[i];
            sortie[pos++] = HEXA[o >> 4];
            sortie[pos++] = HEXA[o & 0x0F];
        } else {
            sortie[pos++] = ' ';
            sortie[pos++] = ' ';
        }
        if (i == 7) {
            sortie[pos++] = ' ';
        }
        sortie[pos++] = ' ';
    }

    for (int i = 0; i < 16; ++i) {
        if (i < longueur) {
            sortie[pos++] = miroir(source[i]);
        } else {
            sortie[pos++] = ' ';
        }
    }

    sortie[pos] = '\0';

    return 0;
}
