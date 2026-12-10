/* FICHIER: loupe-05.c */
#include "windows.h"

#define TAMPON_CUMUL (64 * 1024)
#define CUMUL_FENETRE TAMPON_CUMUL

typedef struct {
    uint8_t  state[8];
    uint8_t  buffer[64];
    uint64_t count_lo;
    uint64_t count_hi;
} SHA256_CTX;

/* Héritage tls13-01 : initialisation du contexte */
static void tls13_01_init(SHA256_CTX* ctx) {
    ctx->state[0] = 0x6a09e667;
    ctx->state[1] = 0xbb67ae85;
    ctx->state[2] = 0x3c6ef372;
    ctx->state[3] = 0xa54ff53a;
    ctx->state[4] = 0x510e527f;
    ctx->state[5] = 0x9b05688c;
    ctx->state[6] = 0x1f83d9ab;
    ctx->state[7] = 0x5be0cd19;
    ctx->count_lo = 0;
    ctx->count_hi = 0;
    for (int i = 0; i < 64; ++i) {
        ctx->buffer[i] = 0;
    }
}

/* Héritage tls13-03 : absorption d'un bloc de 64 octets */
static void tls13_03_absorb(SHA256_CTX* ctx, const uint8_t* block) {
    uint32_t a = ctx->state[0], b = ctx->state[1], c = ctx->state[2], d = ctx->state[3];
    uint32_t e = ctx->state[4], f = ctx->state[5], g = ctx->state[6], h = ctx->state[7];
    uint32_t w[64];
    uint32_t s0, s1, maj, ch;
    uint32_t t1, t2;

    for (int i = 0; i < 16; ++i) {
        w[i] = (block[i * 4] << 24) | (block[i * 4 + 1] << 16) | (block[i * 4 + 2] << 8) | block[i * 4 + 3];
    }
    for (int i = 16; i < 64; ++i) {
        s0 = (w[i-15] >> 7) | (w[i-15] << 25);
        s0 ^= (w[i-15] >> 18) | (w[i-15] << 14);
        s0 ^= (w[i-7] >> 3) | (w[i-7] << 29);
        s1 = (w[i-2] >> 17) | (w[i-2] << 15);
        s1 ^= (w[i-2] >> 19) | (w[i-2] << 13);
        s1 ^= (w[i-13] >> 10) | (w[i-13] << 22);
        w[i] = w[i-16] + s0 + w[i-7] + s1;
    }

    for (int i = 0; i < 64; ++i) {
        s0 = (a >> 2) | (a << 30);
        s0 ^= (a >> 13) | (a << 19);
        s0 ^= (a >> 22) | (a << 10);
        s1 = (e >> 6) | (e << 26);
        s1 ^= (e >> 11) | (e << 21);
        s1 ^= (e >> 25) | (e << 7);
        ch = (e & f) ^ (~e & g);
        maj = (a & b) ^ (a & c) ^ (b & c);
        t1 = h + s1 + ch + 0x4ed8aa4a + w[i];
        t2 = s0 + maj;
        h = g;
        g = f;
        f = e;
        e = d + t1;
        d = c;
        c = b;
        b = a;
        a = t1 + t2;
    }

    ctx->state[0] += a;
    ctx->state[1] += b;
    ctx->state[2] += c;
    ctx->state[3] += d;
    ctx->state[4] += e;
    ctx->state[5] += f;
    ctx->state[6] += g;
    ctx->state[7] += h;
}

/* Héritage tls13-04 : finalisation du condensé */
static void tls13_04_final(SHA256_CTX* ctx, uint8_t* digest) {
    uint64_t total_bits = (ctx->count_hi << 32) + ctx->count_lo;
    size_t pad_index = (ctx->count_lo & 0x3f) / 8;
    uint8_t pad_len = (128 - ((ctx->count_lo & 0x3f) + 1 + 8)) / 8;

    ctx->buffer[pad_index] = 0x80;
    for (size_t i = 0; i < pad_len; ++i) {
        ctx->buffer[pad_index + 1 + i] = 0;
    }
    ctx->buffer[pad_index + 1 + pad_len] = (total_bits >> 56) & 0xff;
    ctx->buffer[pad_index + 2 + pad_len] = (total_bits >> 48) & 0xff;
    ctx->buffer[pad_index + 3 + pad_len] = (total_bits >> 40) & 0xff;
    ctx->buffer[pad_index + 4 + pad_len] = (total_bits >> 32) & 0xff;
    ctx->buffer[pad_index + 5 + pad_len] = (total_bits >> 24) & 0xff;
    ctx->buffer[pad_index + 6 + pad_len] = (total_bits >> 16) & 0xff;
    ctx->buffer[pad_index + 7 + pad_len] = (total_bits >> 8) & 0xff;
    ctx->buffer[pad_index + 8 + pad_len] = total_bits & 0xff;

    if (pad_index + 9 + pad_len < 64) {
        tls13_03_absorb(ctx, ctx->buffer);
    } else {
        tls13_03_absorb(ctx, ctx->buffer);
        for (int i = 0; i < 64; ++i) ctx->buffer[i] = 0;
        tls13_03_absorb(ctx, ctx->buffer);
    }

    for (int i = 0; i < 8; ++i) {
        digest[i * 4] = (ctx->state[i] >> 24) & 0xff;
        digest[i * 4 + 1] = (ctx->state[i] >> 16) & 0xff;
        digest[i * 4 + 2] = (ctx->state[i] >> 8) & 0xff;
        digest[i * 4 + 3] = ctx->state[i] & 0xff;
    }
}

int loupe_05_sha256_gamme(HANDLE session, uint64_t decalage, uint64_t longueur, uint8_t* sortie) {
    if (session == INVALID_HANDLE_VALUE) return -4;
    if (sortie == NULL) return -5;

    LARGE_INTEGER file_size, offset, new_pos;
    file_size.QuadPart = 0;
    if (!GetFileSizeEx(session, &file_size)) return -6;
    if (decalage + longueur > (uint64_t)file_size.QuadPart) return -3;

    offset.QuadPart = decalage;
    if (!SetFilePointerEx(session, offset, &new_pos, FILE_BEGIN)) return -6;

    SHA256_CTX ctx;
    tls13_01_init(&ctx);

    uint8_t tampon[TAMPON_CUMUL];
    uint64_t restant = longueur;

    while (restant > 0) {
        DWORD a_lire = restant > CUMUL_FENETRE ? CUMUL_FENETRE : (DWORD)restant;
        DWORD lus = 0;
        if (!ReadFile(session, tampon, a_lire, &lus, NULL)) return -6;
        if (lus == 0 && restant > 0) return -6;

        for (DWORD i = 0; i < lus; i += 64) {
            if (i + 64 <= lus) {
                tls13_03_absorb(&ctx, &tampon[i]);
            } else {
                uint8_t bloc_partiel[64] = {0};
                for (DWORD j = 0; j < lus - i; ++j) {
                    bloc_partiel[j] = tampon[i + j];
                }
                tls13_03_absorb(&ctx, bloc_partiel);
            }
        }
        restant -= lus;
    }

    tls13_04_final(&ctx, sortie);
    return 0;
}
