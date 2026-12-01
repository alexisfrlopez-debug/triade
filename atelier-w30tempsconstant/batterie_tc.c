/* batterie_tc.c — LA BATTERIE TEMPS CONSTANT MULTI-MACHINES (W30TEMPS CONSTANT,
 * l'Axe 5, la vague 30 ; le plan gelé PLAN-W30AXES.md ; les hypothèses
 * pré-enregistrées à PRE-ENREGISTREMENT-N200.txt AVANT toute mesure).
 * [LE CORRECTIF DU PROMPT 2, le 01/12 — LA RE-BATTERIE W31 : le témoin
 * fautif INÉLIMINABLE (l'accumulation volatile + la valeur consommée + le
 * puits publié au flux stderr) — l'élimination de code mort à -O2 l'avait
 * tué au runner x86-64 ; le code vit à la présente source, la mesure W30
 * mintée demeure INTACTE au pack, la RE-batterie vit à atelier-w31tempsconstant.]
 *
 * LE BRAS A — LE CHRONOMÉTRAGE RÉEL : la suite cryptographique à l'ère OpenSSL
 * EVP (sha256 · md5 · hmac-sha256 · hkdf-sha256 · x25519 · aes-256-gcm) + LE
 * TÉMOIN FAUTIF (l'itération dépendante de la classe — la batterie DOIT
 * l'attraper). Deux classes de secret à longueur ÉGALE, échantillons
 * ENTRelacés, RDTSC sérialisé (rdtscp), warm-up, l'ordre IMPOSÉ N=60 → 200 →
 * 400, n=10 runs par N — le protocole du kit d'antan reconduit trait pour trait.
 *
 * Usage : batterie_tc <primitif> <N> <runs>   → CSV : primitif,N,run,classe,cycles
 * Le cœur est épinglé EXTERNEMENT (taskset -c 0 …) — la convention du kit.
 * Compilation : gcc -O2 -lcrypto -o batterie_tc batterie_tc.c
 */
#include <openssl/evp.h>
#include <openssl/hmac.h>
#include <openssl/kdf.h>
#include <openssl/core_names.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define VOL 4096            /* le volume des messages (la convention 4 Kio) */
#define WARMUP 64           /* le warm-up avant chaque série mesurée */

static uint8_t bufA[VOL], bufB[VOL], sortie[VOL + 64];
static uint8_t cleA[32], cleB[32], sel[16], info[16], pub[32];

/* ---- le témoin fautif INÉLIMINABLE (le correctif du prompt 2, le 01/12 :
 * l'élimination de code mort à -O2 tua le témoin au runner x86-64 — |t|<1 à
 * la vague 30, la fonte d'amplitude restait confondue avec le DCE). TROIS
 * tenons, plus AUCUN compilateur ne peut la retirer :
 *   (1) l'accumulation VOLATILE (le puits puits_temoin, jamais élagable) ;
 *   (2) la valeur CONSOMMÉE au return (l'appelant la replie au puits) ;
 *   (3) le puits PUBLIÉ AU FLUX (stderr) à la clôture de main — la pièce au
 *       rapport, le témoin vivant se lit au journal. */
static volatile uint64_t puits_temoin = 0;

static uint64_t temoin_fautif(const uint8_t *s, size_t n) {
    uint64_t acc = 0;
    size_t tours = 40 + (s[0] & 0x3f);          /* l'itération dépend du secret */
    for (size_t i = 0; i < tours; i++)
        for (size_t j = 0; j < n; j++) acc += s[j] * (uint8_t)(i + 1);
    puits_temoin = puits_temoin * 31u + acc;     /* (1) l'accumulation volatile */
    return acc;                                  /* (2) la valeur consommée */
}

/* ---- LE CHRONO PORTÉ PAR ARCHITECTURE (le multi-silicium l'exige) :
 * x86-64 → rdtscp sérialisé ; aarch64 → le compteur virtuel cntvct_el0 ;
 * les autres → l'horloge monotone en ns (la résolution moindre, nommée). */
#if defined(__x86_64__) || defined(__amd64__)
static uint64_t rdtscp_f(void) {
    unsigned aux;
    uint32_t lo, hi;
    __asm__ volatile ("rdtscp" : "=a"(lo), "=d"(hi), "=c"(aux) :: "memory");
    return ((uint64_t)hi << 32) | lo;
}
#define UNITE_CHRONO "cycles-rdtscp"
#elif defined(__aarch64__)
static uint64_t rdtscp_f(void) {
    uint64_t v;
    __asm__ volatile ("isb; mrs %0, cntvct_el0" : "=r"(v) :: "memory");
    return v;
}
#define UNITE_CHRONO "cycles-cntvct"
#else
static uint64_t rdtscp_f(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint64_t)ts.tv_sec * 1000000000ull + ts.tv_nsec;
}
#define UNITE_CHRONO "ns-monotone"
#endif

/* ---- une opération chronométrée par primitif — la classe A ou B ------------- */
static uint64_t une_op(const char *p, int classe) {
    const uint8_t *msg = classe ? bufB : bufA;
    const uint8_t *cle = classe ? cleB : cleA;
    uint64_t t0, t1, acc = 0;
    unsigned int lenu = 0;

    if (strcmp(p, "temoin-fautif") == 0) {
        t0 = rdtscp_f();
        acc = temoin_fautif(classe ? bufB : bufA, 512);
        t1 = rdtscp_f();
        puits_temoin = puits_temoin * 33u + acc;  /* (2) la valeur consommée —
                                                     le repli au puits volatile */
        return t1 - t0;
    }
    if (strcmp(p, "sha256") == 0 || strcmp(p, "md5") == 0) {
        const EVP_MD *md = strcmp(p, "sha256") == 0 ? EVP_sha256() : EVP_md5();
        t0 = rdtscp_f();
        EVP_Digest(msg, VOL, sortie, NULL, md, NULL);
        t1 = rdtscp_f();
        return t1 - t0;
    }
    if (strcmp(p, "hmac-sha256") == 0) {
        t0 = rdtscp_f();
        HMAC(EVP_sha256(), cle, 32, msg, VOL, sortie, &lenu);
        t1 = rdtscp_f();
        return t1 - t0;
    }
    if (strcmp(p, "hkdf-sha256") == 0) {
        EVP_KDF *kdf = EVP_KDF_fetch(NULL, "HKDF", NULL);
        EVP_KDF_CTX *k = EVP_KDF_CTX_new(kdf);
        EVP_KDF_free(kdf);
        OSSL_PARAM params[5];
        int i = 0;
        params[i++] = OSSL_PARAM_construct_octet_string(OSSL_KDF_PARAM_SECRET,
                                                        (void *)cle, 32);
        params[i++] = OSSL_PARAM_construct_octet_string(OSSL_KDF_PARAM_SALT, sel, 16);
        params[i++] = OSSL_PARAM_construct_octet_string(OSSL_KDF_PARAM_INFO, info, 16);
        params[i] = OSSL_PARAM_construct_end();
        EVP_KDF_CTX_set_params(k, params);
        t0 = rdtscp_f();
        EVP_KDF_derive(k, sortie, 32, params);
        t1 = rdtscp_f();
        EVP_KDF_CTX_free(k);
        return t1 - t0;
    }
    if (strcmp(p, "x25519") == 0) {
        /* le secret = le scalaire privé ; l'opération = la poignée complète
           (le plier de la poignée — le secret du côté A ou B, pub fixe) */
        EVP_PKEY *privee = NULL, *publique = NULL;
        EVP_PKEY_CTX *base = NULL;
        uint8_t scalaire[32];
        memcpy(scalaire, cle, 32);
        scalaire[0] &= 248; scalaire[31] &= 127; scalaire[31] |= 64;   /* le clamp RFC 7748 */
        base = EVP_PKEY_CTX_new_id(EVP_PKEY_X25519, NULL);
        EVP_PKEY_keygen_init(base);
        EVP_PKEY_generate(base, &publique);
        EVP_PKEY_CTX_free(base);
        EVP_PKEY_CTX *kp = EVP_PKEY_CTX_new_id(EVP_PKEY_X25519, NULL);
        EVP_PKEY_fromdata_init(kp);
        OSSL_PARAM bp[2];
        uint8_t puboct[32];
        size_t l = 32;
        EVP_PKEY_get_raw_public_key(publique, puboct, &l);
        bp[0] = OSSL_PARAM_construct_octet_string(OSSL_PKEY_PARAM_PUB_KEY, puboct, 32);
        bp[1] = OSSL_PARAM_construct_end();
        EVP_PKEY_fromdata(kp, &publique, EVP_PKEY_PUBLIC_KEY, bp);
        EVP_PKEY_CTX_free(kp);
        EVP_PKEY_CTX *sp = EVP_PKEY_CTX_new_id(EVP_PKEY_X25519, NULL);
        EVP_PKEY_fromdata_init(sp);
        OSSL_PARAM sp2[2];
        sp2[0] = OSSL_PARAM_construct_octet_string(OSSL_PKEY_PARAM_PRIV_KEY, scalaire, 32);
        sp2[1] = OSSL_PARAM_construct_end();
        EVP_PKEY_fromdata(sp, &privee, EVP_PKEY_KEYPAIR, sp2);
        EVP_PKEY_CTX_free(sp);
        EVP_PKEY_CTX *d = EVP_PKEY_CTX_new(privee, NULL);
        EVP_PKEY_derive_init(d);
        EVP_PKEY_derive_set_peer(d, publique);
        size_t ol = 32;
        t0 = rdtscp_f();
        EVP_PKEY_derive(d, sortie, &ol);
        t1 = rdtscp_f();
        EVP_PKEY_CTX_free(d);
        EVP_PKEY_free(privee);
        EVP_PKEY_free(publique);
        return t1 - t0;
    }
    if (strcmp(p, "aes-256-gcm") == 0) {
        /* le contexte POSÉ hors du chronomètre (la convention à contexte posé) :
           la classe change la CLÉ, le message est FIXE — la mise en place
           comprise serait un faux écart par construction */
        EVP_CIPHER_CTX *c = EVP_CIPHER_CTX_new();
        EVP_EncryptInit_ex(c, EVP_aes_256_gcm(), NULL, cle, NULL);
        int l = 0;
        t0 = rdtscp_f();
        EVP_EncryptUpdate(c, sortie, &l, bufA, VOL);
        t1 = rdtscp_f();
        EVP_CIPHER_CTX_free(c);
        return t1 - t0;
    }
    fprintf(stderr, "primitif inconnu : %s\n", p);
    exit(2);
}

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "usage : %s <primitif> <N> <runs>\n", argv[0]);
        return 2;
    }
    const char *p = argv[1];
    int N = atoi(argv[2]), runs = atoi(argv[3]);

    /* les deux classes de secret — mêmes longueurs, contenus distincts */
    for (int i = 0; i < VOL; i++) { bufA[i] = (uint8_t)(i * 7 + 3); bufB[i] = (uint8_t)(i * 11 + 29); }
    for (int i = 0; i < 32; i++) { cleA[i] = (uint8_t)(i * 13 + 5); cleB[i] = (uint8_t)(i * 3 + 97); }
    for (int i = 0; i < 16; i++) { sel[i] = (uint8_t)(i * 5); info[i] = (uint8_t)(i * 9); }
    (void)pub;

    /* LE WARM-UP : l'état rapide atteint avant toute mesure (la recette du bac) */
    for (int i = 0; i < WARMUP; i++) { une_op(p, 0); une_op(p, 1); }

    /* l'ordre imposé vit à l'INVOCATION (N donné par le wrapper, l'ordre
       N=60→200→400 par le lanceur) ; ici : runs×(N par classe ENTRelacés) */
    for (int r = 0; r < runs; r++)
        for (int i = 0; i < N; i++) {
            uint64_t ca = une_op(p, 0);
            uint64_t cb = une_op(p, 1);
            printf("%s,%d,%d,0,%llu\n", p, N, r, (unsigned long long)ca);
            printf("%s,%d,%d,1,%llu\n", p, N, r, (unsigned long long)cb);
            fflush(stdout);
        }

    /* (3) LE PUITS PUBLIÉ AU FLUX — la clôture porte la somme témoin : la
       pièce au journal, le compilateur ne peut plus retirer la faute */
    fprintf(stderr, "temoin-puits %s N=%d runs=%d : %llu\n", p, N, runs,
            (unsigned long long)puits_temoin);
    return 0;
}
