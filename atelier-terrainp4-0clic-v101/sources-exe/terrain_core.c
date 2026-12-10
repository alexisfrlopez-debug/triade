/* ============================================================================
 * terrain_core.c — LE CŒUR PORTABLE DU KIT TERRAIN P4 (v100)
 * ============================================================================
 * SHA-256 (FIPS 180-4, l'implémentation canonique des mots de 32 bits),
 * CRC-32 (IEEE 802.3, la table calculée au départ), L'ASSEMBLEUR ZIP au mode
 * STOCKAGE (en-têtes locaux 30 o + l'annuaire central + l'EOCD — les champs
 * au format little-endian du ZIP, les dates DOS à zéro : le contenu fait foi,
 * pas l'horodatage). C99, stdlib seule — AUCUNE dépendance au poste.
 * ==========================================================================*/

#include "terrain_core.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* ---------------------------------------------------------------------------
 * SHA-256
 * ------------------------------------------------------------------------ */
static const uint32_t K256[64] = {
    0x428a2f98u, 0x71374491u, 0xb5c0fbcfu, 0xe9b5dba5u,
    0x3956c25bu, 0x59f111f1u, 0x923f82a4u, 0xab1c5ed5u,
    0xd807aa98u, 0x12835b01u, 0x243185beu, 0x550c7dc3u,
    0x72be5d74u, 0x80deb1feu, 0x9bdc06a7u, 0xc19bf174u,
    0xe49b69c1u, 0xefbe4786u, 0x0fc19dc6u, 0x240ca1ccu,
    0x2de92c6fu, 0x4a7484aau, 0x5cb0a9dcu, 0x76f988dau,
    0x983e5152u, 0xa831c66du, 0xb00327c8u, 0xbf597fc7u,
    0xc6e00bf3u, 0xd5a79147u, 0x06ca6351u, 0x14292967u,
    0x27b70a85u, 0x2e1b2138u, 0x4d2c6dfcu, 0x53380d13u,
    0x650a7354u, 0x766a0abbu, 0x81c2c92eu, 0x92722c85u,
    0xa2bfe8a1u, 0xa81a664bu, 0xc24b8b70u, 0xc76c51a3u,
    0xd192e819u, 0xd6990624u, 0xf40e3585u, 0x106aa070u,
    0x19a4c116u, 0x1e376c08u, 0x2748774cu, 0x34b0bcb5u,
    0x391c0cb3u, 0x4ed8aa4au, 0x5b9cca4fu, 0x682e6ff3u,
    0x748f82eeu, 0x78a5636fu, 0x84c87814u, 0x8cc70208u,
    0x90befffau, 0xa4506cebu, 0xbef9a3f7u, 0xc67178f2u
};

static uint32_t rotr(uint32_t x, int n) { return (x >> n) | (x << (32 - n)); }

static void sha256_bloc(sha256_ctx *c, const unsigned char *p)
{
    uint32_t w[64];
    uint32_t a, b, cc, d, e, f, g, h;
    int i;
    for (i = 0; i < 16; i++)
        w[i] = ((uint32_t)p[i * 4] << 24) | ((uint32_t)p[i * 4 + 1] << 16) |
               ((uint32_t)p[i * 4 + 2] << 8) | (uint32_t)p[i * 4 + 3];
    for (i = 16; i < 64; i++) {
        uint32_t s0 = rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >> 3);
        uint32_t s1 = rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >> 10);
        w[i] = w[i - 16] + s0 + w[i - 7] + s1;
    }
    a = c->etat[0]; b = c->etat[1]; cc = c->etat[2]; d = c->etat[3];
    e = c->etat[4]; f = c->etat[5]; g = c->etat[6]; h = c->etat[7];
    for (i = 0; i < 64; i++) {
        uint32_t S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
        uint32_t ch = (e & f) ^ (~e & g);
        uint32_t t1 = h + S1 + ch + K256[i] + w[i];
        uint32_t S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
        uint32_t mj = (a & b) ^ (a & cc) ^ (b & cc);
        uint32_t t2 = S0 + mj;
        h = g; g = f; f = e; e = d + t1;
        d = cc; cc = b; b = a; a = t1 + t2;
    }
    c->etat[0] += a; c->etat[1] += b; c->etat[2] += cc; c->etat[3] += d;
    c->etat[4] += e; c->etat[5] += f; c->etat[6] += g; c->etat[7] += h;
}

void sha256_init(sha256_ctx *c)
{
    c->etat[0] = 0x6a09e667u; c->etat[1] = 0xbb67ae85u;
    c->etat[2] = 0x3c6ef372u; c->etat[3] = 0xa54ff53au;
    c->etat[4] = 0x510e527fu; c->etat[5] = 0x9b05688cu;
    c->etat[6] = 0x1f83d9abu; c->etat[7] = 0x5be0cd19u;
    c->bits = 0; c->rempli = 0;
}

void sha256_maj(sha256_ctx *c, const void *donnees, size_t n)
{
    const unsigned char *p = (const unsigned char *)donnees;
    c->bits += (uint64_t)n * 8u;
    while (n > 0) {
        size_t prendre = 64 - c->rempli;
        if (prendre > n) prendre = n;
        memcpy(c->tampon + c->rempli, p, prendre);
        c->rempli += prendre; p += prendre; n -= prendre;
        if (c->rempli == 64) {
            sha256_bloc(c, c->tampon);
            c->rempli = 0;
        }
    }
}

void sha256_fin(sha256_ctx *c, unsigned char sortie[32])
{
    uint64_t bits = c->bits;               /* la longueur DU MESSAGE, pas du pad */
    unsigned char pad[72];
    size_t pad_len;
    int i;
    const unsigned char *p;
    size_t n;
    pad[0] = 0x80;
    pad_len = (c->rempli < 56) ? (56 - c->rempli) : (120 - c->rempli);
    memset(pad + 1, 0, pad_len - 1);
    /* pousser le remplissage SANS compter ses bits (0x80 + les zéros) */
    p = pad; n = pad_len;
    while (n > 0) {
        size_t prendre = 64 - c->rempli;
        if (prendre > n) prendre = n;
        memcpy(c->tampon + c->rempli, p, prendre);
        c->rempli += prendre; p += prendre; n -= prendre;
        if (c->rempli == 64) {
            sha256_bloc(c, c->tampon);
            c->rempli = 0;
        }
    }
    /* ici c->rempli == 56 par construction : les 8 octets de longueur */
    for (i = 0; i < 8; i++)
        c->tampon[56 + i] = (unsigned char)(bits >> (56 - 8 * i));
    sha256_bloc(c, c->tampon);
    for (i = 0; i < 8; i++) {
        sortie[i * 4]     = (unsigned char)(c->etat[i] >> 24);
        sortie[i * 4 + 1] = (unsigned char)(c->etat[i] >> 16);
        sortie[i * 4 + 2] = (unsigned char)(c->etat[i] >> 8);
        sortie[i * 4 + 3] = (unsigned char)(c->etat[i]);
    }
}

void sha256_hex(const void *donnees, size_t n, char sortie[65])
{
    sha256_ctx c;
    unsigned char d[32];
    int i;
    sha256_init(&c);
    sha256_maj(&c, donnees, n);
    sha256_fin(&c, d);
    for (i = 0; i < 32; i++)
        sprintf(sortie + i * 2, "%02x", d[i]);
    sortie[64] = '\0';
}

int sha256_fichier(const char *chemin, char sortie[65])
{
    FILE *f;
    sha256_ctx c;
    unsigned char tampon[65536];
    unsigned char d[32];
    size_t n;
    int i;
    f = fopen(chemin, "rb");
    if (!f) return 1;
    sha256_init(&c);
    while ((n = fread(tampon, 1, sizeof(tampon), f)) > 0)
        sha256_maj(&c, tampon, n);
    if (ferror(f)) { fclose(f); return 1; }
    fclose(f);
    sha256_fin(&c, d);
    for (i = 0; i < 32; i++)
        sprintf(sortie + i * 2, "%02x", d[i]);
    sortie[64] = '\0';
    return 0;
}

/* ---------------------------------------------------------------------------
 * CRC-32 (IEEE 802.3 — polynomial 0xEDB88320, la table au départ)
 * ------------------------------------------------------------------------ */
static uint32_t table_crc[256];
static int table_crc_prete = 0;

static void preparer_table_crc(void)
{
    uint32_t c;
    int n, k;
    for (n = 0; n < 256; n++) {
        c = (uint32_t)n;
        for (k = 0; k < 8; k++)
            c = (c & 1u) ? (0xEDB88320u ^ (c >> 1)) : (c >> 1);
        table_crc[n] = c;
    }
    table_crc_prete = 1;
}

uint32_t crc32(const void *donnees, size_t n)
{
    const unsigned char *p = (const unsigned char *)donnees;
    uint32_t c = 0xFFFFFFFFu;
    size_t i;
    if (!table_crc_prete) preparer_table_crc();
    for (i = 0; i < n; i++)
        c = table_crc[(c ^ p[i]) & 0xFFu] ^ (c >> 8);
    return c ^ 0xFFFFFFFFu;
}

/* ---------------------------------------------------------------------------
 * L'ASSEMBLEUR ZIP (mode stockage — les en-têtes au format du ZIP)
 * ------------------------------------------------------------------------ */
struct entree_zip {
    char *nom;
    uint32_t crc;
    uint32_t taille;
    uint32_t deplacement;   /* où l'en-tête local vit dans le zip            */
};

struct zip_s {
    FILE *f;
    struct entree_zip *entrees;
    size_t nb;
    size_t cap;
    uint32_t deplacement_courant;
};

static void e16(FILE *f, uint16_t v)
{
    fputc((int)(v & 0xFFu), f);
    fputc((int)((v >> 8) & 0xFFu), f);
}

static void e32(FILE *f, uint32_t v)
{
    fputc((int)(v & 0xFFu), f);
    fputc((int)((v >> 8) & 0xFFu), f);
    fputc((int)((v >> 16) & 0xFFu), f);
    fputc((int)((v >> 24) & 0xFFu), f);
}

zip_t *zip_creer(const char *chemin)
{
    zip_t *z = (zip_t *)calloc(1, sizeof(*z));
    if (!z) return NULL;
    z->f = fopen(chemin, "wb");
    if (!z->f) { free(z); return NULL; }
    z->cap = 8;
    z->entrees = (struct entree_zip *)calloc(z->cap, sizeof(*z->entrees));
    if (!z->entrees) { fclose(z->f); free(z); return NULL; }
    return z;
}

int zip_ajouter(zip_t *z, const char *nom_dans_zip,
                const void *donnees, size_t taille)
{
    struct entree_zip *e;
    size_t nl = strlen(nom_dans_zip);
    if (!z || !z->f || taille > 0xFFFFFFFFull) return 1;
    if (z->nb == z->cap) {
        size_t ncap = z->cap * 2;
        struct entree_zip *ne = (struct entree_zip *)
            realloc(z->entrees, ncap * sizeof(*z->entrees));
        if (!ne) return 2;
        z->entrees = ne; z->cap = ncap;
    }
    e = &z->entrees[z->nb];
    e->nom = (char *)malloc(nl + 1);
    if (!e->nom) return 2;
    memcpy(e->nom, nom_dans_zip, nl + 1);
    e->crc = crc32(donnees, taille);
    e->taille = (uint32_t)taille;
    e->deplacement = z->deplacement_courant;

    /* l'en-tête local (30 o + le nom) */
    e32(z->f, 0x04034b50u);      /* la signature                            */
    e16(z->f, 20);               /* la version exigée (2.0 — le stockage)  */
    e16(z->f, 0);                /* les drapeaux                            */
    e16(z->f, 0);                /* la méthode : 0 = stockage               */
    e16(z->f, 0); e16(z->f, 0);  /* la date/heure DOS à zéro                */
    e32(z->f, e->crc);           /* le CRC-32 des données                   */
    e32(z->f, e->taille);        /* la taille compressée (== brute)         */
    e32(z->f, e->taille);        /* la taille brute                         */
    e16(z->f, (uint16_t)nl);     /* la longueur du nom                      */
    e16(z->f, 0);                /* la longueur du champ supplémentaire     */
    fwrite(nom_dans_zip, 1, nl, z->f);
    if (ferror(z->f)) return 3;
    fwrite(donnees, 1, taille, z->f);
    if (ferror(z->f)) return 3;

    z->deplacement_courant += (uint32_t)(30 + nl + taille);
    z->nb++;
    return 0;
}

int zip_finaliser(zip_t *z)
{
    size_t i;
    uint32_t taille_annuaire = 0;
    uint32_t debut_annuaire;
    int rc = 0;
    if (!z || !z->f) return 1;
    debut_annuaire = z->deplacement_courant;
    for (i = 0; i < z->nb; i++) {
        struct entree_zip *e = &z->entrees[i];
        size_t nl = strlen(e->nom);
        e32(z->f, 0x02014b50u);  /* la signature de l'annuaire              */
        e16(z->f, 20);           /* la version qui créa                      */
        e16(z->f, 20);           /* la version qui exige                    */
        e16(z->f, 0);            /* les drapeaux                            */
        e16(z->f, 0);            /* la méthode : stockage                   */
        e16(z->f, 0); e16(z->f, 0);
        e32(z->f, e->crc);
        e32(z->f, e->taille);
        e32(z->f, e->taille);
        e16(z->f, (uint16_t)nl);
        e16(z->f, 0);            /* le champ supplémentaire                 */
        e16(z->f, 0);            /* le commentaire de la pièce             */
        e16(z->f, 0); e16(z->f, 0);   /* le disque, l'attribut interne       */
        e32(z->f, 0);            /* les attributs externes                 */
        e32(z->f, e->deplacement);
        fwrite(e->nom, 1, nl, z->f);
        free(e->nom);
        e->nom = NULL;
        taille_annuaire += (uint32_t)(46 + nl);
    }
    /* l'EOCD (22 o) */
    e32(z->f, 0x06054b50u);
    e16(z->f, 0); e16(z->f, 0);          /* les disques                      */
    e16(z->f, (uint16_t)z->nb);         /* les pièces SUR CE disque         */
    e16(z->f, (uint16_t)z->nb);         /* les pièces TOTALES               */
    e32(z->f, taille_annuaire);         /* la taille de l'annuaire — RECOMP- */
    e32(z->f, debut_annuaire);          /* TÉE des pièces mêmes              */
    e16(z->f, 0);                       /* la longueur du commentaire       */
    if (ferror(z->f)) rc = 3;
    if (fclose(z->f) != 0 && !rc) rc = 4;
    free(z->entrees);
    free(z);
    return rc;
}

/* ---------------------------------------------------------------------------
 * la lecture d'un fichier entier
 * ------------------------------------------------------------------------ */
int lire_fichier(const char *chemin, unsigned char **sortie, size_t *taille)
{
    FILE *f;
    unsigned char *p;
    long n;
    f = fopen(chemin, "rb");
    if (!f) return 1;
    if (fseek(f, 0, SEEK_END) != 0) { fclose(f); return 1; }
    n = ftell(f);
    if (n < 0) { fclose(f); return 1; }
    if (fseek(f, 0, SEEK_SET) != 0) { fclose(f); return 1; }
    p = (unsigned char *)malloc((size_t)n ? (size_t)n : 1);
    if (!p) { fclose(f); return 2; }
    if (n > 0 && fread(p, 1, (size_t)n, f) != (size_t)n) {
        free(p); fclose(f); return 1;
    }
    fclose(f);
    *sortie = p;
    *taille = (size_t)n;
    return 0;
}
