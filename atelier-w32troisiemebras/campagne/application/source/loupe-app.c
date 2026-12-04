/* FICHIER: loupe-app.c */
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <stdbool.h>
#include <stdio.h>
#include "windows.h"
#include <winerror.h>

/* --- VERDICTS (ABI) --- */
#define VERDICT_OK 0
#define VERDICT_FIN -1
#define VERDICT_ABSENT -2
#define VERDICT_HORS_BORNES -3
#define VERDICT_SESSION -4
#define VERDICT_ENTREE -5
#define VERDICT_SYSTEME -6
#define VERDICT_VERROUILLE -7

/* --- LOUPE-04: CADRE DE SESSION (960 o) --- */
typedef struct {
    HANDLE handle;
    LARGE_INTEGER taille;
    LARGE_INTEGER position;
    uint8_t tampon[384];
    bool marque_sale;
} LoupeSession;

/* --- LOUPE-08: LIGNE HEXA (77 o) --- */
typedef struct {
    char offset[9];
    char groupes[16 * 3];
    char ascii[17];
} LoupeLigne;

/* --- LOUPE-09: ÉCRAN (2320 o) --- */
#define LARGEUR_ECRAN 80
#define HAUTEUR_ECRAN 29
typedef struct {
    char entete[LARGEUR_ECRAN];
    char grille[HAUTEUR_ECRAN][LARGEUR_ECRAN];
    char barre_etat[LARGEUR_ECRAN];
} LoupeEcran;

/* --- ÉTAT GLOBAL --- */
static LoupeSession session = {0};
static LoupeEcran ecran = {0};
static LoupeLigne ligne = {0};
static uint32_t curseur_lig = 0;
static uint32_t curseur_col = 0;
static uint32_t position_vue = 0;
static uint32_t lignes_affichables = HAUTEUR_ECRAN - 3;

/* --- PROTOTYPES INTERNES --- */
static void construire_entete(void);
static void construire_ligne(uint32_t offset, const uint8_t* donnees);
static void peindre_ecran(void);
static bool deplacer_vue(int32_t delta_lignes);
static bool est_deplacement_valide(LONGLONG nouvelle_pos);

/* --- LOUPE-01: ouvrir --- */
int loupe_ouvrir(const char* chemin) {
    if (session.handle != INVALID_HANDLE_VALUE) {
        return VERDICT_SESSION;
    }

    HANDLE h = CreateFileW((LPCWSTR)chemin, GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING, 0, NULL);
    if (h == INVALID_HANDLE_VALUE) {
        DWORD err = GetLastError();
        if (err == ERROR_FILE_NOT_FOUND) return VERDICT_ABSENT;
        if (err == ERROR_SHARING_VIOLATION || err == ERROR_LOCK_VIOLATION) return VERDICT_VERROUILLLE;
        return VERDICT_SYSTEME;
    }

    if (!GetFileSizeEx(h, &session.taille)) {
        CloseHandle(h);
        return VERDICT_SYSTEME;
    }

    session.handle = h;
    session.position.QuadPart = 0;
    session.marque_sale = false;
    position_vue = 0;
    curseur_lig = 0;
    curseur_col = 0;
    construire_entete();
    return VERDICT_OK;
}

/* --- LOUPE-02: lire --- */
int loupe_lire(uint32_t offset, uint32_t taille_lue) {
    if (session.handle == INVALID_HANDLE_VALUE) return VERDICT_SESSION;
    if (taille_lue > sizeof(session.tampon)) return VERDICT_ENTREE;

    if (!est_deplacement_valide(offset) || !est_deplacement_valide(offset + taille_lue - 1)) {
        return VERDICT_HORS_BORNES;
    }

    LARGE_INTEGER pos = {0};
    pos.QuadPart = offset;
    LARGE_INTEGER nouv_pos = {0};
    SetFilePointerEx(session.handle, pos, &nouv_pos, FILE_BEGIN);

    DWORD lus = 0;
    if (!ReadFile(session.handle, session.tampon, taille_lue, &lus, NULL)) {
        return VERDICT_SYSTEME;
    }

    session.position.QuadPart = offset + lus;
    return VERDICT_OK;
}

/* --- LOUPE-03: fermer --- */
int loupe_fermer(void) {
    if (session.handle != INVALID_HANDLE_VALUE) {
        CloseHandle(session.handle);
        session.handle = INVALID_HANDLE_VALUE;
    }
    memset(&session, 0, sizeof(session));
    return VERDICT_OK;
}

/* --- LOUPE-12: aller --- */
int loupe_aller(uint32_t offset) {
    if (session.handle == INVALID_HANDLE_VALUE) return VERDICT_SESSION;
    if (!est_deplacement_valide(offset)) return VERDICT_HORS_BORNES;

    position_vue = offset;
    curseur_lig = 0;
    curseur_col = 0;
    return VERDICT_OK;
}

/* --- LOUPE-13: recherche --- */
int loupe_rechercher(const uint8_t* motif, uint32_t taille_motif, uint32_t* position_trouvee) {
    if (session.handle == INVALID_HANDLE_VALUE) return VERDICT_SESSION;
    if (taille_motif == 0 || taille_motif > sizeof(session.tampon)) return VERDICT_ENTREE;

    LONGLONG pos_courante = position_vue;
    while (pos_courante + taille_motif <= session.taille.QuadPart) {
        if (loupe_lire(pos_courante, taille_motif) != VERDICT_OK) {
            return VERDICT_SYSTEME;
        }
        if (memcmp(session.tampon, motif, taille_motif) == 0) {
            *position_trouvee = pos_courante;
            position_vue = pos_courante;
            curseur_lig = 0;
            curseur_col = 0;
            return VERDICT_OK;
        }
        pos_courante++;
    }
    return VERDICT_FIN;
}

/* --- LOUPE-14: suivant --- */
int loupe_suivant(const uint8_t* motif, uint32_t taille_motif, uint32_t* position_trouvee) {
    if (session.handle == INVALID_HANDLE_VALUE) return VERDICT_SESSION;

    LONGLONG pos_debut = position_vue + 1;
    if (pos_debut + taille_motif > session.taille.QuadPart) {
        return VERDICT_FIN;
    }

    LONGLONG pos_courante = pos_debut;
    while (pos_courante + taille_motif <= session.taille.QuadPart) {
        if (loupe_lire(pos_courante, taille_motif) != VERDICT_OK) {
            return VERDICT_SYSTEME;
        }
        if (memcmp(session.tampon, motif, taille_motif) == 0) {
            *position_trouvee = pos_courante;
            position_vue = pos_courante;
            curseur_lig = 0;
            curseur_col = 0;
            return VERDICT_OK;
        }
        pos_courante++;
    }
    return VERDICT_FIN;
}

/* --- LOUPE-15: curseur --- */
int loupe_Curseur_deplacer(int delta_lig, int delta_col) {
    if (session.handle == INVALID_HANDLE_VALUE) return VERDICT_SESSION;

    int32_t nouvelle_lig = (int32_t)curseur_lig + delta_lig;
    if (nouvelle_lig < 0) nouvelle_lig = 0;
    curseur_lig = (uint32_t)nouvelle_lig;

    int32_t nouvelle_col = (int32_t)curseur_col + delta_col;
    if (nouvelle_col < 0) nouvelle_col = 0;
    if (nouvelle_col > 15) nouvelle_col = 15;
    curseur_col = (uint32_t)nouvelle_col;

    uint32_t max_lig = (session.taille.QuadPart - position_vue) / 16;
    if (max_lig > lignes_affichables) max_lig = lignes_affichables;
    if (curseur_lig >= max_lig) curseur_lig = max_lig - 1;

    return VERDICT_OK;
}

/* --- LOUPE-16: saisie --- */
int loupe_saisir(uint8_t octet) {
    if (session.handle == INVALID_HANDLE_VALUE) return VERDICT_SESSION;

    LONGLONG pos_ecriture = position_vue + (curseur_lig * 16) + curseur_col;
    if (!est_deplacement_valide(pos_ecriture)) return VERDICT_HORS_BORNES;

    session.tampon[curseur_lig * 16 + curseur_col] = octet;
    session.marque_sale = true;

    loupe_Curseur_deplacer(0, 1);
    return VERDICT_OK;
}

/* --- LOUPE-17: sauver --- */
int loupe_sauver(void) {
    if (session.handle == INVALID_HANDLE_VALUE) return VERDICT_SESSION;
    if (!session.marque_sale) return VERDICT_OK;

    LARGE_INTEGER pos_ecriture = {0};
    pos_ecriture.QuadPart = position_vue;
    SetFilePointerEx(session.handle, pos_ecriture, NULL, FILE_BEGIN);

    for (uint32_t i = 0; i < sizeof(session.tampon); ++i) {
        DWORD ecrits = 0;
        if (!WriteFile(session.handle, &session.tampon[i], 1, &ecrits, NULL)) {
            return VERDICT_SYSTEME;
        }
    }

    session.marque_sale = false;
    return VERDICT_OK;
}

/* --- FONCTIONS INTERNES --- */
static bool est_deplacement_valide(LONGLONG nouvelle_pos) {
    return nouvelle_pos >= 0 && nouvelle_pos < session.taille.QuadPart;
}

static void construire_entete(void) {
    snprintf(ecran.entete, LARGEUR_ECRAN, "Offset  00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F  ASCII");
}

static void construire_ligne(uint32_t offset, const uint8_t* donnees) {
    snprintf(ligne.offset, sizeof(ligne.offset), "%08X", offset);
    char* p_groupe = ligne.groupes;
    char* p_ascii = ligne.ascii;
    for (int i = 0; i < 16; ++i) {
        sprintf(p_groupe, "%02X", donnees[i]);
        p_groupe += 2;
        *p_ascii++ = (donnees[i] >= 0x20 && donnees[i] <= 0x7E) ? donnees[i] : '.';
    }
    *p_ascii = '\0';
}

static void peindre_ecran(void) {
    construire_entete();
    for (uint32_t i = 0; i < lignes_affichables; ++i) {
        uint32_t offset_lig = position_vue + (i * 16);
        construire_ligne(offset_lig, session.tampon + (i * 16));
        memcpy(ecran.grille[i], ligne.offset, sizeof(ligne.offset) - 1);
        memcpy(ecran.grille[i] + 8, ligne.groupes, sizeof(ligne.groupes) - 1);
        memcpy(ecran.grille[i] + 56, ligne.ascii, sizeof(ligne.ascii) - 1);
        ecran.grille[i][LARGEUR_ECRAN - 1] = '\0';
    }

    snprintf(ecran.barre_etat, LARGEUR_ECRAN, "Position: %u / %llu | Curseur: %u,%u | Sale: %s",
             (uint32_t)position_vue, session.taille.QuadPart, curseur_lig, curseur_col,
             session.marque_sale ? "OUI" : "NON");
}

static bool deplacer_vue(int32_t delta_lignes) {
    LONGLONG nouvelle_pos = position_vue + (delta_lignes * 16LL);
    if (!est_deplacement_valide(nouvelle_pos)) {
        if (nouvelle_pos < 0) position_vue = 0;
        else if (nouvelle_pos >= session.taille.QuadPart) {
            position_vue = ((session.taille.QuadPart / 16) - lignes_affichables) * 16;
            if (position_vue < 0) position_vue = 0;
        }
        return false;
    }
    position_vue = nouvelle_pos;
    return true;
}
