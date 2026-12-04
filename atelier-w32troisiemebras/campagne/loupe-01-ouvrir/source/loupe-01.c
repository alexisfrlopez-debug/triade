/* FICHIER: loupe-01.c */
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "windows.h"

#define MAX_PATH 260
#define BORNE_TAILLE (2LL * 1024 * 1024 * 1024)

struct cadre {
    char chemin[MAX_PATH];
    HANDLE poignee;
    int64_t taille;
    int64_t vue;
    int64_t curseur;
    int64_t remplissage;
};

static int loupe_01_ouvrir(struct cadre* c, const wchar_t* chemin_utf16) {
    LARGE_INTEGER taille_li;
    DWORD erreur_os;
    BOOL resultat_os;

    memset(c, 0, sizeof(*c));

    if (c->poignee != INVALID_HANDLE_VALUE) {
        return -5;
    }

    c->poignee = CreateFileW(chemin_utf16, GENERIC_READ | GENERIC_WRITE, FILE_SHARE_READ, NULL, OPEN_EXISTING, 0, NULL);
    if (c->poignee == INVALID_HANDLE_VALUE) {
        erreur_os = GetLastError();
        if (erreur_os == ERROR_FILE_NOT_FOUND || erreur_os == ERROR_PATH_NOT_FOUND) {
            return -2;
        }
        if (erreur_os == ERROR_SHARING_VIOLATION) {
            return -7;
        }
        return -6;
    }

    resultat_os = GetFileSizeEx(c->poignee, &taille_li);
    if (!resultat_os) {
        CloseHandle(c->poignee);
        c->poignee = INVALID_HANDLE_VALUE;
        return -6;
    }
    c->taille = taille_li.QuadPart;

    if (c->taille > BORNE_TAILLE) {
        CloseHandle(c->poignee);
        c->poignee = INVALID_HANDLE_VALUE;
        return -3;
    }

    WideCharToMultiByte(CP_UTF8, 0, chemin_utf16, -1, c->chemin, MAX_PATH, NULL, NULL);

    c->vue = 0;
    c->curseur = 0;
    c->remplissage = (c->taille < 384) ? c->taille : 384;

    return 0;
}
