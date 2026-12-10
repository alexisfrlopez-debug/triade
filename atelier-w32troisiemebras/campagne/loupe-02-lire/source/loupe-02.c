/* FICHIER: loupe-02.c */
#include <stdint.h>
#include <stddef.h>
#include "windows.h"

#define TAMPON_SESSION 384

/* Structure d'état pour la session de lecture */
typedef struct {
    HANDLE session_handle;
    LARGE_INTEGER file_size;
} LoupeSession;

/* Fonction d'initialisation de la session */
int loupe_02_initialiser_session(LoupeSession* etat, HANDLE poignee_cadre) {
    if (poignee_cadre == INVALID_HANDLE_VALUE) {
        return -4; /* SESSION */
    }
    etat->session_handle = poignee_cadre;
    if (!GetFileSizeEx(etat->session_handle, &etat->file_size)) {
        return -6; /* SYSTÈME */
    }
    return 0;
}

/* Fonction principale de lecture de la fenêtre */
int loupe_02_lire_fenetre(
    LoupeSession* etat,
    uintptr_t decalage,
    uint8_t* tampon_cadre,
    size_t* remplissage
) {
    /* Préconditions */
    if (etat->session_handle == INVALID_HANDLE_VALUE) {
        return -4; /* SESSION */
    }
    if (decalage % 16 != 0) {
        return -5; /* ENTRÉE */
    }
    if (decalage >= (size_t)etat->file_size.QuadPart) {
        return -3; /* HORS-BORNES */
    }

    /* Calcul de la taille de la fenêtre à lire */
    *remplissage = (size_t)etat->file_size.QuadPart - decalage;
    if (*remplissage > TAMPON_SESSION) {
        *remplissage = TAMPON_SESSION;
    }

    /* Repositionnement du pointeur de fichier */
    LARGE_INTEGER decalage_li;
    decalage_li.QuadPart = (LONGLONG)decalage;
    LARGE_INTEGER nouveau_pointeur;
    if (!SetFilePointerEx(etat->session_handle, decalage_li, &nouveau_pointeur, FILE_BEGIN)) {
        return -6; /* SYSTÈME */
    }

    /* Lecture des données du fichier */
    DWORD octets_lus = 0;
    if (!ReadFile(etat->session_handle, tampon_cadre, (DWORD)*remplissage, &octets_lus, NULL)) {
        return -6; /* SYSTÈME */
    }
    *remplissage = (size_t)octets_lus;

    /* Post-traitement : recouvrement du journal (simulation) */
    /* Dans une implémentation réelle, on parcourrait ici les entrées du journal
       (loupe-16) et on appliquerait les modifications sur `tampon_cadre`.
       Pour le code source, cette logique est abstraite car elle dépend
       d'une structure de données externe non fournie. */

    return 0;
}
