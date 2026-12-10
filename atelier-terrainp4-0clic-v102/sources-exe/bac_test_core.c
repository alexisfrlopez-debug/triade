/* ============================================================================
 * bac_test_core.c — L'ÉPREUVE DU BAC POUR LE CŒUR PORTABLE (v100)
 * ============================================================================
 * LA LIMITATION NOMMÉE : l'exe ne court pas au bac (pas de Windows ici) — mais
 * LE CŒUR, lui, y court VRAIMENT : les mêmes sources (terrain_core.c) compilent
 * au bac et vérifient :
 *   1. SHA-256 aux vecteurs canoniques (FIPS 180-4) ;
 *   2. le témoin de la formule scellée (2 000 octets, (i*7+3)%256) — le sha256
 *      confronté à la pièce du dépôt même ;
 *   3. CRC-32 à la valeur de contrôle IEEE (0xCBF43926 sur "123456789") ;
 *   4. L'ASSEMBLEUR ZIP : trois pièces assemblées, le zip vérifié dehors par
 *      unzip -t et les octets extraits recoupés (le script de smoke fait la
 *      confrontation).
 * ==========================================================================*/

#include "terrain_core.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int echecs = 0;

static void verifie(const char *nom, const char *obtenu, const char *attendu)
{
    if (strcmp(obtenu, attendu) == 0) {
        printf("[VERT] %s : %s\n", nom, obtenu);
    } else {
        printf("[ROUGE] %s :\n  attendu  %s\n  obtenu   %s\n", nom, attendu, obtenu);
        echecs++;
    }
}

int main(int argc, char **argv)
{
    char hex[65];
    unsigned char temoin[2000];
    unsigned char motif[4096];
    size_t i;
    zip_t *z;
    FILE *f;

    /* [1] SHA-256 — les vecteurs canoniques */
    sha256_hex("", 0, hex);
    verifie("sha256(vide)",
        hex,
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855");
    sha256_hex("abc", 3, hex);
    verifie("sha256(abc)",
        hex,
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
    sha256_hex("abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq", 56, hex);
    verifie("sha256(448 bits)",
        hex,
        "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1");

    /* [2] LE TÉMOIN de la formule scellée (2 000 octets, (i*7+3)%256) */
    for (i = 0; i < sizeof(temoin); i++)
        temoin[i] = (unsigned char)((i * 7 + 3) % 256);
    if (argc > 1)
        sha256_fichier(argv[1], hex);
    else
        sha256_hex(temoin, sizeof(temoin), hex);
    printf("%s : %s\n", argc > 1 ? "sha256(temoin du fichier)" : "sha256(temoin formule)",
           hex);

    /* [3] CRC-32 — la valeur de contrôle IEEE */
    {
        uint32_t c = crc32("123456789", 9);
        if (c == 0xCBF43926u) {
            printf("[VERT] crc32(\"123456789\") = %08x\n", c);
        } else {
            printf("[ROUGE] crc32(\"123456789\") = %08x (attendu cbf43926)\n", c);
            echecs++;
        }
    }

    /* [4] L'ASSEMBLEUR ZIP : trois pièces (le texte, le motif, le témoin) */
    for (i = 0; i < sizeof(motif); i++)
        motif[i] = (unsigned char)(i * 31 + 7);
    z = zip_creer("bac-test-preuves.zip");
    if (!z) { printf("[ROUGE] zip_creer refusa\n"); return 2; }
    if (zip_ajouter(z, "journal-test.txt", "la ligne du journal\r\n", 22)) {
        printf("[ROUGE] zip_ajouter(journal)\n"); return 2;
    }
    if (zip_ajouter(z, "motif.bin", motif, sizeof(motif))) {
        printf("[ROUGE] zip_ajouter(motif)\n"); return 2;
    }
    if (zip_ajouter(z, "temoin-rejeu.bin", temoin, sizeof(temoin))) {
        printf("[ROUGE] zip_ajouter(temoin)\n"); return 2;
    }
    if (zip_finaliser(z)) { printf("[ROUGE] zip_finaliser\n"); return 2; }
    printf("[VERT] bac-test-preuves.zip assemblé (3 pièces, mode stockage)\n");

    /* la sortie attendue par le script de smoke : la pièce du témoin à la
     * ligne, pour la confrontation au dépôt */
    f = fopen("bac-test-temoin-genere.bin", "wb");
    if (f) {
        fwrite(temoin, 1, sizeof(temoin), f);
        fclose(f);
        printf("[VERT] bac-test-temoin-genere.bin écrit (2 000 octets)\n");
    }

    printf(echecs ? "[VERDICT] ROUGE — %d écart(s)\n" : "[VERDICT] VERT — le cœur éprouvé\n",
           echecs);
    return echecs ? 1 : 0;
}
