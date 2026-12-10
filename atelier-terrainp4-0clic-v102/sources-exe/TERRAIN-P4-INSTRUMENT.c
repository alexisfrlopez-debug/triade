/* ============================================================================
 * TERRAIN-P4-INSTRUMENT.c — LE KIT D'INSTRUMENT DE LA PIÈCE DE TERRAIN P4 (v102)
 * ============================================================================
 * LE PONT DEUX COMMANDES : la consigne C-20261210-terrain-p4-retour-v101
 * (le geste qui discrimine) REVINT DU POSTE DU MAÎTRE — « la fenêtre Loupe
 * ne s'ouvre pas » : la fenêtre mourut AUSSI HORS PILOTE (le .bat, le
 * double-clic — la branche nommée au diagnostic) → C'EST LE DÉMARRAGE DU
 * MOTEUR qui meurt au vrai Windows 10.0.19045, et la v102 naît KIT
 * D'INSTRUMENT — le site de la mort sera nommé par les FAITS, jamais deviné.
 *
 * CE QUE LE SOURCE DE LOUPE.EXE ÉTABLIT (lu au bac, la pièce jamais touchée) :
 *   - loupe-09 (WinMain) n'a QUE DEUX sorties : la vitrine impossible
 *     (MessageBoxW + ExitProcess(1) — AUCUNE fenêtre d'explication ne vécut
 *     au poste) et ExitProcess(0) APRÈS LE RETOUR de la boucle win-03 ;
 *   - win-03 (l'héritage scellé démo) est SAIN : MSG sur sa pile, hwnd NULL,
 *     filtre 0/0, alignement 16 juste, « jle » couvrant 0 ET −1 ;
 *   - PERSONNE au binaire ne poste WM_QUIT au démarrage (loupe-18, seul
 *     auteur, n'est joint par aucun message de démarrage) ;
 *   - le code de c1115105 est OCTET-IDENTIQUE à celui de dev.8 (054de960 —
 *     seuls le qword version et les sommes R10 bougèrent au port 0.1.1),
 *     et dev.8 VÉCUT au poste d'antan (Windows 11 10.0.26300) → LA VARIABLE
 *     QUI RESTE EST LE POSTE.
 *
 * LES QUATRE INSTRUMENTS (les huit phases v101 reconduites, la cure entière :
 * la ligne au tampon inscriptible, la ligne de vie du pid, le verdict écrit
 * dans tous les chemins, la garde garde_createprocess.py) :
 *   [1/7] LE CONTRÔLE — VITRINE-REF.exe (une fenêtre minimale aux PARAMÈTRES
 *         MÊMES de loupe-09 : classe 80 o, menu (LPCWSTR)5, fond NULL, style
 *         0x00EF0000, 640×480, CW_USEDEFAULT, SW_SHOW, LA MÊME BOUCLE) : si
 *         ELLE vit au poste, l'instrument est calibré ; si elle meurt aussi,
 *         LE SITE EST LE POSTE — nommé par le contrôle même ;
 *   [2/7] ESSAI 1 — loupe.exe temoin-rejeu.bin (LA LIGNE DU HARNAIS) : la
 *         guette resserrée à 10 ms SUR 10 s — la fenêtre vécut-elle un
 *         éclair ? de quel millième de seconde à quel autre ? le code de
 *         sortie NOMMÉ ; SI la fenêtre vit au terme, LA SÉQUENCE K6F COURT
 *         sur elle (les phases v101 : géométrie → End → 24 pages → « 4d » →
 *         observation → double clôture) — LA PIÈCE EST ALORS SERVIE ;
 *   [3/7] ESSAI 2 — loupe.exe SEUL (la vitrine vide : le chemin du double-clic
 *         nu) — les mêmes faits ;
 *   [4/7] ESSAI 3 — loupe.exe « chemin absolu du témoin » (la ligne du .bat :
 *         le chemin QUOTÉ — le parseur de loupe-09 y verra le guillemet
 *         ouvrant, l'écart latéral nommé au source) — les mêmes faits.
 *   [5/7] LA SYNTHÈSE — le tableau des faits des quatre lancements ;
 *   [6/7] LE VERDICT D'INSTRUMENT — NOMMÉ par les faits, jamais habillé ;
 *   [7/7] LE RETOUR — le constat + le zip au dossier du kit → /test du coffre.
 *
 * L'OBSERVABLE (la C43, reconduit) : le pilote CONSIGNE, il NE JUGE PAS. La
 * corruption silencieuse ne se voit pas dehors — SI la séquence K6F court,
 * le verdict de terrain APPARTIENT AU MAÎTRE.
 *
 * LA LIMITATION NOMMÉE (reconduite) : pas de Windows au bac — l'exe ne court
 * pas ici ; LE CŒUR, lui, y court vraiment (terrain_core.c éprouvé au bac).
 * LE .BAT ET LES MAINS DU MAÎTRE DEMEURENT LE REPLI.
 *
 * Compilé : zig cc 0.17.1, x86_64-windows-gnu, PE32+ GUI (subsystem windows).
 * ==========================================================================*/

#define UNICODE
#define _UNICODE
#include <windows.h>

#include <stdio.h>
#include <stdarg.h>

#include "terrain_core.h"

/* ---------------------------------------------------------------------------
 * LA CONFIGURATION DU KIT
 * ------------------------------------------------------------------------ */
static const wchar_t *TITRE =
    L"TRIADE — TERRAIN P4 INSTRUMENT — le kit d'instrument du démarrage du "
    L"moteur (v102)";

static const wchar_t *BANNIERE =
    L"LE KIT D'INSTRUMENT DE CH-10 P4 — LE DÉMARRAGE DU MOTEUR\r\n"
    L"=====================================================\r\n"
    L"Ton geste discrimina : la fen\x82tre Loupe ne s'ouvre pas AUSSI HORS "
    L"PILOTE\r\n"
    L"(le .bat, le double-clic) \x97 c'est le D\xC9MARRAGE du moteur qui meurt "
    L"au\r\n"
    L"vrai Windows 10. Le source lu au bac dit : la SEULE sortie muette code 0 "
    L"est\r\n"
    L"APR\xC8S la boucle de messages \x97 et le code de loupe.exe est "
    L"octet-identique \xE0\r\n"
    L"celui qui v\xE9\x63ut au Windows 11 d'antan \x97 LA VARIABLE QUI RESTE EST "
    L"LE POSTE.\r\n"
    L"L'instrument le nommera par les faits : LE CONTR\xD4LE (une vitrine de "
    L"r\xE9\x66\xE9\r\n"
    L"rence aux param\xE8tres m\xEAmes de loupe-09), puis TROIS ESSAI\x97 de "
    L"lancement\r\n"
    L"(la ligne du harnais, la vitrine vide, le chemin absolu du .bat), la "
    L"guette\r\n"
    L"\xE0 10 ms — et SI la fen\x86tre vit, LA S\xC9QUENCE K6F COURT sur elle "
    L"m\xEAme\r\n"
    L"(la pi\xE8\x63e de terrain serait alors servie \x97 le verdict de terrain "
    L"t'appartient).\r\n"
    L"=====================================================\r\n\r\n";

static const wchar_t *PIECES[] = {
    L"loupe.exe", L"temoin-rejeu.bin", L"VITRINE-REF.exe", NULL
};

static const wchar_t *DEPOT =
    L"LE RETOUR : d\xE9pose preuves-terrain-p4-v102.zip AU /test DU COFFRE "
    L"Drive\r\n"
    L"(le zip vit au dossier du kit, \xE0 c\xF4t\xE9 de l'exe) \x97 le site de "
    L"la mort se\r\n"
    L"lira des faits consign\xE9s, la consigne demeure \xE0 AU-MAITRE/.";

/* les messages de la séquence (les CONSTANTES DU HARNAIS — jamais retapées) */
#define M_KEYDOWN   0x100
#define M_CHAR      0x102
#define M_CLOSE     0x010
#define M_PAINT     0x00F
#define M_VSCROLL   0x115
#define K_END       0x23
#define SB_PAGEDOWN 3

/* ---------------------------------------------------------------------------
 * L'ÉTAT DE LA FENÊTRE
 * ------------------------------------------------------------------------ */
static HWND g_fenetre, g_statut1, g_statut2, g_journal;
static HFONT g_police;
static HANDLE g_fil_pilote = NULL;
static volatile LONG g_pilote_actif = 0;
static ULONGLONG g_debut = 0;
static int g_clos = 0;

#define WM_LIGNE   (WM_APP + 1)
#define WM_FIN     (WM_APP + 2)
#define ID_CHRONO  1

enum { MSG_LIGNE = 0, MSG_DOSSIER = 1, MSG_MANQUE = 2, MSG_TERMINE = 3 };

/* ---------------------------------------------------------------------------
 * LE JOURNAL : la fenêtre ET le fichier de preuves (le même texte aux deux)
 * ------------------------------------------------------------------------ */
static FILE *g_journal_fichier = NULL;

static void journal(const wchar_t *ligne)      /* le fil principal SEUL    */
{
    static unsigned compteur = 0;
    LRESULT total;
    if (!g_journal) return;
    if ((++compteur & 127) == 0) {
        total = SendMessageW(g_journal, WM_GETTEXTLENGTH, 0, 0);
        if (total > 1500000) {
            SendMessageW(g_journal, EM_SETSEL, 0, 400000);
            SendMessageW(g_journal, EM_REPLACESEL, FALSE,
                         (LPARAM)L"[...] le haut du journal \xE9court\xE9 \xE0 "
                                  L"l'affichage — le journal ENTIER vit au zip "
                                  L"de preuves [...]\r\n");
        }
    }
    total = SendMessageW(g_journal, WM_GETTEXTLENGTH, 0, 0);
    SendMessageW(g_journal, EM_SETSEL, total, total);
    SendMessageW(g_journal, EM_REPLACESEL, FALSE, (LPARAM)ligne);
    SendMessageW(g_journal, EM_SCROLLCARET, 0, 0);
}

static void statut(const wchar_t *ligne)
{
    wchar_t s[192];
    size_t i = 0;
    if (!g_statut1) return;
    while (ligne[i] && i < 188) { s[i] = ligne[i]; i++; }
    if (ligne[i]) s[i++] = (wchar_t)0x2026;
    s[i] = L'\0';
    SendMessageW(g_statut1, WM_SETTEXT, 0, (LPARAM)s);
}

/* NOTER : la ligne portée AU FICHIER (UTF-8) ET À LA FENÊTRE (Unicode) —
 * le pilote (second fil) n'écrit JAMAIS l'EDIT directement : la ligne va
 * par message, la fenêtre la libère. */
static void noter(const char *fmt, ...)
{
    char utf8[4096];
    wchar_t *w;
    int wn;
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(utf8, sizeof(utf8), fmt, ap);
    va_end(ap);
    if (g_journal_fichier) {
        fputs(utf8, g_journal_fichier);
        fputc('\n', g_journal_fichier);
        fflush(g_journal_fichier);
    }
    wn = MultiByteToWideChar(CP_UTF8, 0, utf8, -1, NULL, 0);
    if (wn <= 0) return;
    w = (wchar_t *)LocalAlloc(LMEM_FIXED, (size_t)(wn + 4) * sizeof(wchar_t));
    if (!w) return;
    MultiByteToWideChar(CP_UTF8, 0, utf8, -1, w, wn);
    wcscat(w, L"\r\n");
    PostMessageW(g_fenetre, WM_LIGNE, MSG_LIGNE, (LPARAM)w);
}

/* ---------------------------------------------------------------------------
 * LES OBSERVATIONS (nommées, jamais habillées)
 * ------------------------------------------------------------------------ */

/* le code de sortie en clair : les plantages nommés, le reste brut */
static void nommer_code(DWORD code, char *sortie, size_t cap)
{
    switch (code) {
    case 0:          snprintf(sortie, cap, "0 (fermé propre)"); break;
    case 1:          snprintf(sortie, cap, "1"); break;
    case 0xC0000005: snprintf(sortie, cap,
                     "0xC0000005 (ACCÈS INVALIDE → le plantage lu)"); break;
    case 0xC0000409: snprintf(sortie, cap,
                     "0xC0000409 (l'échec rapide → pile/garde)"); break;
    case 0xC0000374: snprintf(sortie, cap,
                     "0xC0000374 (LE TAS CORROMPU → heap corruption)"); break;
    case 0xC0000135: snprintf(sortie, cap,
                     "0xC0000135 (bibliothèque introuvable)"); break;
    default:         snprintf(sortie, cap, "0x%08X", (unsigned)code); break;
    }
}

/* ---------------------------------------------------------------------------
 * LA GUETTE À 10 ms — les faits datés en millisecondes, TELS QUELS
 * ------------------------------------------------------------------------ */
static DWORD g_pid_cible = 0;
static const wchar_t *g_classe_attendue = NULL;
static HWND g_vue = NULL;
static int g_vue_visible = 0;
static wchar_t g_classe_lue[64];

static BOOL CALLBACK enum_fenetres(HWND h, LPARAM lp)
{
    DWORD pid = 0;
    GetWindowThreadProcessId(h, &pid);
    if (pid != g_pid_cible) return TRUE;
    if (g_vue) return TRUE;               /* la PREMIÈRE fenêtre du pid fait foi */
    g_vue = h;
    g_vue_visible = IsWindowVisible(h);
    if (!GetClassNameW(h, g_classe_lue, 64)) g_classe_lue[0] = L'\0';
    (void)lp;
    return TRUE;
}

/* la fenêtre du pid, si elle vit (une passe d'énumération) */
static HWND fenetre_du_pid(DWORD pid, wchar_t *classe, size_t cap_classe,
                           int *visible)
{
    g_pid_cible = pid;
    g_vue = NULL;
    g_vue_visible = 0;
    g_classe_lue[0] = L'\0';
    EnumWindows(enum_fenetres, 0);
    if (classe && cap_classe) {
        size_t i = 0;
        while (i + 1 < cap_classe && g_classe_lue[i]) {
            classe[i] = g_classe_lue[i];
            i++;
        }
        if (classe) classe[i] = L'\0';
    }
    if (visible) *visible = g_vue_visible;
    return g_vue;
}

/* LES FAITS D'UN LANCEMENT : tout ce que le poste daigne dire dehors */
struct faits {
    int      fenetre_vue;        /* une fenêtre top-level du pid fut vue   */
    ULONGLONG vue_de_ms;         /* premier passage qui la vit             */
    ULONGLONG vue_a_ms;          /* dernier passage qui la vit             */
    int      visible;            /* IsWindowVisible au premier passage     */
    wchar_t  classe[64];         /* la classe au premier passage           */
    DWORD    code;               /* le code de sortie (si lu)              */
    int      code_lu;            /* le moteur mourut avant le terme        */
    ULONGLONG mort_ms;           /* la mort datée                          */
    int      vivant_au_terme;    /* le moteur survécut à la limite         */
};

/* LA GUETTE : 10 ms la passe, sur limite_ms — les faits, rien d'autre */
static void guetter(HANDLE proc, DWORD pid, ULONGLONG limite_ms,
                    struct faits *f)
{
    ULONGLONG debut = GetTickCount64();
    f->fenetre_vue = 0;
    f->vue_de_ms = f->vue_a_ms = 0;
    f->visible = 0;
    f->classe[0] = L'\0';
    f->code = 0;
    f->code_lu = 0;
    f->mort_ms = 0;
    f->vivant_au_terme = 0;
    g_pid_cible = pid;
    for (;;) {
        ULONGLONG t = GetTickCount64() - debut;
        HWND vue;
        if (t >= limite_ms) break;
        vue = fenetre_du_pid(pid, NULL, 0, NULL);
        if (vue && !f->fenetre_vue) {
            f->fenetre_vue = 1;
            f->vue_de_ms = GetTickCount64() - debut;
            f->visible = g_vue_visible;
            wcscpy(f->classe, g_classe_lue);
        }
        if (vue) f->vue_a_ms = GetTickCount64() - debut;
        if (WaitForSingleObject(proc, 10) == WAIT_OBJECT_0) {
            GetExitCodeProcess(proc, &f->code);
            f->code_lu = 1;
            f->mort_ms = GetTickCount64() - debut;
            return;
        }
    }
    /* au terme : mort dans la dernière tranche ? sinon vivant */
    if (WaitForSingleObject(proc, 0) == WAIT_OBJECT_0) {
        GetExitCodeProcess(proc, &f->code);
        f->code_lu = 1;
        f->mort_ms = limite_ms;
    } else {
        f->vivant_au_terme = 1;
    }
}

/* LES FAITS EN LIGNES — la même langue pour les quatre lancements */
static void raconter(const char *nom, const struct faits *f)
{
    char nom_code[64];
    if (f->code_lu) {
        nommer_code(f->code, nom_code, sizeof(nom_code));
        noter("  %s : le moteur MOURUT à +%llu ms — code %s", nom,
              (unsigned long long)f->mort_ms, nom_code);
    } else {
        noter("  %s : le moteur VIT au terme des %llu ms de guette", nom,
              (unsigned long long)f->vue_a_ms > 10000 ? 10000 : 10000);
    }
    if (f->fenetre_vue) {
        char cl8[128];
        int n = WideCharToMultiByte(CP_UTF8, 0, f->classe, -1, cl8,
                                    sizeof(cl8), NULL, NULL);
        if (n <= 0) cl8[0] = '\0';
        noter("  %s : la fenêtre VÉCUT de +%llu ms à +%llu ms (classe \"%s\", "
              "%s%s)", nom,
              (unsigned long long)f->vue_de_ms,
              (unsigned long long)f->vue_a_ms, cl8,
              f->visible ? "visible" : "INVISIBLE",
              (wcscmp(f->classe, L"LoupeHexa") == 0)
                  ? " — LA CLASSE ATTENDUE" : "");
    } else {
        noter("  %s : AUCUNE fenêtre ne vit à la guette (10 ms la passe — "
              "une fenêtre morte avant 10 ms peut lui échapper : l'écart "
              "nommé)", nom);
    }
}

/* ---------------------------------------------------------------------------
 * LE FIL PILOTE : les sept phases de l'instrument
 * ------------------------------------------------------------------------ */

/* LA SÉQUENCE K6F (les phases v101, reconduites telles quelles) — rend :
 * 1 si la fenêtre vit au terme (le verdict SURVIVANT est à la main du
 * pilote appelant), 0 si le moteur mourut (le code déjà consigné au journal),
 * -1 si la fenêtre ne vécut pas au moment de la séquence. */
static int sequence_k6f(HWND fen, HANDLE proc, DWORD pid)
{
    DWORD i;
    int passe;
    int verdict_plante = 0;
    int verdict_ferme = 0;
    int verdict_vivant = 0;
    DWORD code = 0;
    char nom[64];

    (void)proc;
    (void)pid;

    /* la géométrie — le client calé à 640×440 (le TAILLE_MSG du harnais) */
    for (passe = 0; passe < 3; passe++) {
        RECT r, rc;
        LONG lg_ext, ht_ext;
        int dx = 0, dy = 0;
        GetWindowRect(fen, &r);
        GetClientRect(fen, &rc);
        dx = 640 - (rc.right - rc.left);
        dy = 440 - (rc.bottom - rc.top);
        if (dx == 0 && dy == 0) break;
        lg_ext = (r.right - r.left) + dx;
        ht_ext = (r.bottom - r.top) + dy;
        MoveWindow(fen, r.left, r.top, lg_ext, ht_ext, TRUE);
        Sleep(300);
    }
    {
        RECT rc;
        GetClientRect(fen, &rc);
        noter("  [K6f] le client lu : %ld×%ld %s",
              (long)(rc.right - rc.left), (long)(rc.bottom - rc.top),
              ((rc.right - rc.left) == 640 && (rc.bottom - rc.top) == 440)
              ? "(calé)" : "(l'ÉCART NOMMÉ — la séquence court telle quelle)");
    }
    PostMessageW(fen, M_PAINT, 0, 0);
    Sleep(500);

    /* la séquence K6F — message à message */
    noter("  [K6f] WM_KEYDOWN VK_END (0x23) — le curseur à la colonne 15");
    PostMessageW(fen, M_KEYDOWN, K_END, 0);
    Sleep(300);
    for (i = 0; i < 24; i++) {
        PostMessageW(fen, M_VSCROLL, SB_PAGEDOWN, 0);
        if (i == 0)
            noter("  [K6f] WM_VSCROLL SB_PAGEDOWN (3) × 24 — la scrollbar "
                  "glisse la vue au-delà du curseur...");
        Sleep(150);
    }
    noter("  [K6f] les 24 pages postées — le curseur HORS VUE : l'indice "
          "fenêtre[curseur − vue] deviendra NÉGATIF");
    {
        DWORD cc = 0;
        if (WaitForSingleObject(proc, 0) == WAIT_OBJECT_0) {
            GetExitCodeProcess(proc, &cc);
            nommer_code(cc, nom, sizeof(nom));
            noter("  [K6f] le moteur MOURUT AU DÉFILEMENT (code %s) → le "
                  "plantage lu avant même la saisie", nom);
            return 0;
        }
    }
    noter("  [K6f] WM_CHAR '4' (0x34)");
    PostMessageW(fen, M_CHAR, 0x34, 0);
    Sleep(300);
    noter("  [K6f] WM_CHAR 'd' (0x64) — l'octet 0x4D : L'ÉCRITURE "
          "fenêtre[curseur − vue], le contrôle manquant (0x63b1 : "
          "sub 0x218(%rbx),%rax puis mov (%rdx,%rax,1))");
    PostMessageW(fen, M_CHAR, 0x64, 0);
    Sleep(400);
    PostMessageW(fen, M_PAINT, 0, 0);
    Sleep(600);

    /* l'observation — 2 s : la fenêtre vit-elle, le code se lit-il */
    noter("  [K6f] L'OBSERVATION : 2 s d'attente → l'observable se lit");
    Sleep(2000);
    if (WaitForSingleObject(proc, 0) == WAIT_OBJECT_0) {
        GetExitCodeProcess(proc, &code);
        nommer_code(code, nom, sizeof(nom));
        noter("  [K6f] LE PROCESS MOURUT À LA SAISIE : code %s → LE PLANTAGE "
              "LU", nom);
        return 0;
    } else {
        DWORD_PTR reponse = 0;
        LRESULT sr = SendMessageTimeoutW(fen, WM_NULL, 0, 0,
                                         SMTO_ABORTIFHUNG, 1500, &reponse);
        noter("  [K6f] le process VIT après la saisie ; la fenêtre %s — "
              "l'écriture ne faulta pas dehors : la corruption silencieuse "
              "DEMEURE POSSIBLE (elle vit dans les entrailles du tas, "
              "invisible dehors)",
              (sr && IsWindow(fen)) ? "répond" :
              (IsWindow(fen) ? "NE RÉPOND PAS (l'écart nommé)" :
               "est MORTE (le process vit — l'écart nommé)"));
    }

    /* la double clôture — le protocole MODIFIÉ */
    noter("  [K6f] LA DOUBLE CLÔTURE : le premier WM_CLOSE REFUSÉ sur "
          "écritures non sauvegardées, le second force");
    PostMessageW(fen, M_CLOSE, 0, 0);
    Sleep(2000);
    if (WaitForSingleObject(proc, 0) == WAIT_OBJECT_0) {
        GetExitCodeProcess(proc, &code);
        nommer_code(code, nom, sizeof(nom));
        noter("  [K6f] le PREMIER close FERMA le moteur : code %s", nom);
        if (code != 0) verdict_plante = 1; else verdict_ferme = 1;
    } else {
        noter("  [K6f] le premier close vécut — le moteur tient (le refus du "
              "protocole MODIFIÉ ou l'écrit non sauvegardé)");
        PostMessageW(fen, M_CLOSE, 0, 0);
        for (i = 0; i < 25; i++) {
            if (WaitForSingleObject(proc, 0) == WAIT_OBJECT_0) break;
            Sleep(200);
        }
        if (WaitForSingleObject(proc, 0) == WAIT_OBJECT_0) {
            GetExitCodeProcess(proc, &code);
            nommer_code(code, nom, sizeof(nom));
            noter("  [K6f] le second close FERMA le moteur : code %s", nom);
            if (code != 0) verdict_plante = 1; else verdict_ferme = 1;
        } else {
            noter("  [K6f] le moteur SURVIT à la double clôture — la fenêtre "
                  "vit : ferme-la à la main si tu veux (le verdict SURVIVANT "
                  "se consigne tel quel)");
            verdict_vivant = 1;
        }
    }
    if (verdict_plante)
        noter("  [K6f] LE VERDICT DU PILOTE : PLANTÉ — un code de plantage "
              "fut lu");
    else if (verdict_ferme)
        noter("  [K6f] LE VERDICT DU PILOTE : FERMÉ PROPRE — exit 0 lu à la "
              "clôture, AUCUN plantage lu");
    else if (verdict_vivant)
        noter("  [K6f] LE VERDICT DU PILOTE : SURVIVANT — la fenêtre vit "
              "après la double clôture");
    return 1;
}

/* LE LANCEMENT D'UN ESSAI — la ligne au tampon inscriptible (la garde v101),
 * les faits à la guette de 10 ms. Rend le handle du process (à fermer par
 * l'appelant) ou NULL si le lancement refusa. */
static HANDLE lancer(const wchar_t *ligne_cmd, STARTUPINFOW *si,
                     PROCESS_INFORMATION *pi, DWORD *err)
{
    HANDLE retour = NULL;
    ZeroMemory(si, sizeof(STARTUPINFOW));
    si->cb = sizeof(STARTUPINFOW);
    ZeroMemory(pi, sizeof(PROCESS_INFORMATION));
    SetLastError(0);
    if (!CreateProcessW(NULL, (LPWSTR)ligne_cmd, NULL, NULL, FALSE, 0,
                        NULL, NULL, si, pi)) {
        *err = GetLastError();
        return NULL;
    }
    *err = 0;
    CloseHandle(pi->hThread);
    retour = pi->hProcess;
    return retour;
}

static DWORD WINAPI fil_pilote(LPVOID arg)
{
    char hex[65];
    wchar_t kit[1024];
    DWORD i, lg;
    STARTUPINFOW si;
    PROCESS_INFORMATION pi;
    int k6f_courut = 0;
    int k6f_verdict = 0;        /* 1 = la séquence courut jusqu'au bout     */
    int controle_vivant = 0;
    int moteurs_morts = 0;      /* les essais loupe morts avant le terme    */
    int fenetres_vues = 0;     /* les essais où une fenêtre vécut un éclair*/
    struct faits fa;
    wchar_t ligne[2048];
    DWORD err_lancement;

    (void)arg;

    /* [LE CONSTAT] — le dossier du kit, les pièces, le journal */
    lg = GetModuleFileNameW(NULL, kit, 1024);
    if (lg == 0 || lg >= 1024) {
        PostMessageW(g_fenetre, WM_LIGNE, MSG_DOSSIER, 0);
        PostMessageW(g_fenetre, WM_FIN, 1, 0);
        return 0;
    }
    for (i = lg; i > 0; i--)
        if (kit[i - 1] == L'\\' || kit[i - 1] == L'/') break;
    if (i == 0) {
        PostMessageW(g_fenetre, WM_LIGNE, MSG_DOSSIER, 0);
        PostMessageW(g_fenetre, WM_FIN, 1, 0);
        return 0;
    }
    kit[i] = L'\0';
    if (!SetCurrentDirectoryW(kit)) {
        PostMessageW(g_fenetre, WM_LIGNE, MSG_DOSSIER, 0);
        PostMessageW(g_fenetre, WM_FIN, 1, 0);
        return 0;
    }
    for (i = 0; PIECES[i]; i++) {
        if (GetFileAttributesW(PIECES[i]) == INVALID_FILE_ATTRIBUTES) {
            PostMessageW(g_fenetre, WM_LIGNE, MSG_MANQUE, (LPARAM)i);
            PostMessageW(g_fenetre, WM_FIN, 1, 0);
            return 0;
        }
    }
    CreateDirectoryW(L"preuves-terrain-p4-v102", NULL);
    g_journal_fichier = fopen("preuves-terrain-p4-v102\\journal-terrain-p4-v102.txt",
                              "wb");
    if (!g_journal_fichier) {
        g_journal_fichier = fopen("journal-terrain-p4-v102.txt", "wb");
        if (!g_journal_fichier) {
            PostMessageW(g_fenetre, WM_LIGNE, MSG_DOSSIER, 1);
            PostMessageW(g_fenetre, WM_FIN, 1, 0);
            return 0;
        }
        noter("[ROUGE] le dossier preuves-terrain-p4-v102 ne s'ouvrit pas — "
              "le journal vit au dossier du kit même");
    }
    noter("[CONSTAT] le kit d'instrument v102 : le pilote, loupe.exe, "
          "temoin-rejeu.bin, VITRINE-REF.exe — le contrôle, puis les essais");
    if (sha256_fichier("loupe.exe", hex))
        noter("[CONSTAT] loupe.exe : INTROUVABLE à la lecture (l'épreuve de "
              "pièce avait passé — l'écart nommé)");
    else
        noter("[CONSTAT] loupe.exe : sha256 %s (le binaire sujet, JAMAIS "
              "touché — c'est LUI la pièce)", hex);
    if (sha256_fichier("temoin-rejeu.bin", hex))
        noter("[CONSTAT] temoin-rejeu.bin : INTROUVABLE à la lecture");
    else
        noter("[CONSTAT] temoin-rejeu.bin : sha256 %s (la formule scellée, "
              "2 000 octets)", hex);
    if (sha256_fichier("VITRINE-REF.exe", hex))
        noter("[CONSTAT] VITRINE-REF.exe : INTROUVABLE à la lecture");
    else
        noter("[CONSTAT] VITRINE-REF.exe : sha256 %s (le contrôle de "
              "l'instrument)", hex);
    {
        /* la version du poste (RtlGetVersion — l'honnêteté de l'environnement) */
        typedef LONG (WINAPI *fn_rtl)(void *);
        fn_rtl rtl = (fn_rtl)(void *)GetProcAddress(GetModuleHandleW(L"ntdll.dll"),
                                                    "RtlGetVersion");
        if (rtl) {
            struct { ULONG ulSize; ULONG ulMajor; ULONG ulMinor;
                     ULONG ulBuild; ULONG ulPlateforme;
                     wchar_t szCSD[128]; } osv;
            ZeroMemory(&osv, sizeof(osv));
            osv.ulSize = (ULONG)sizeof(osv);
            if (rtl(&osv) == 0)
                noter("[CONSTAT] le poste : Windows %lu.%lu.%lu",
                      (unsigned long)osv.ulMajor, (unsigned long)osv.ulMinor,
                      (unsigned long)osv.ulBuild);
        }
    }

    /* [1/7] LE CONTRÔLE — la vitrine de référence aux paramètres de loupe-09 */
    noter("");
    noter("[1/7] LE CONTRÔLE : VITRINE-REF.exe — une fenêtre minimale aux "
          "PARAMÈTRES MÊMES de loupe-09 (classe 80 o, fond NULL, menu "
          "(LPCWSTR)5, style 0x00EF0000, 640×480, la même boucle)");
    wcscpy(ligne, L"VITRINE-REF.exe");
    {
        HANDLE ref = lancer(ligne, &si, &pi, &err_lancement);
        if (!ref) {
            noter("[ROUGE] le lancement du contrôle refusa (code %lu) — "
                  "l'instrument s'arrête : le kit est incomplet ?",
                  (unsigned long)err_lancement);
            PostMessageW(g_fenetre, WM_FIN, 1, 0);
            return 0;
        }
        noter("  le contrôle parti : pid %lu — la fenêtre guettée (10 ms la "
              "passe)", (unsigned long)pi.dwProcessId);
        guetter(ref, pi.dwProcessId, 4000, &fa);
        if (fa.fenetre_vue) {
            ULONGLONG vie = (fa.code_lu ? fa.mort_ms : fa.vue_a_ms)
                            - fa.vue_de_ms;
            noter("  la fenêtre du contrôle vécut (classe \"%S\", %llu ms "
                  "%s)", fa.classe, (unsigned long long)vie,
                  fa.code_lu ? "avant sa fermeture" : "au moins");
            if (!fa.code_lu) {
                /* 2 s de vie la fenêtre tenue, puis fermeture */
                HWND fref = fenetre_du_pid(pi.dwProcessId, NULL, 0, NULL);
                ULONGLONG attente = 0;
                if (fref) PostMessageW(fref, M_CLOSE, 0, 0);
                while (attente < 3000) {
                    if (WaitForSingleObject(ref, 100) == WAIT_OBJECT_0) break;
                    attente += 100;
                }
                if (WaitForSingleObject(ref, 0) == WAIT_OBJECT_0) {
                    GetExitCodeProcess(ref, &fa.code);
                    fa.code_lu = 1;
                    {
                        char nom[64];
                        nommer_code(fa.code, nom, sizeof(nom));
                        noter("  le contrôle ferma proprement : code %s", nom);
                    }
                } else {
                    TerminateProcess(ref, 1);
                    noter("  le contrôle refusa de fermer (l'écart nommé) — "
                          "terminé à la main de l'instrument");
                }
                controle_vivant = 1;
            } else {
                char nom[64];
                nommer_code(fa.code, nom, sizeof(nom));
                noter("  [ROUGE] le contrôle MOURUT AVANT LE TERME (code %s) — "
                      "LE POSTE REFUSE AUSSI LA VITRINE DE RÉFÉRENCE", nom);
            }
        } else {
            noter("  [ROUGE] AUCUNE fenêtre du contrôle ne vécut %s",
                  fa.code_lu ? "(le contrôle mourut avant sa fenêtre)" :
                  "(le contrôle vécut 4 s sans fenêtre — l'écart nommé)");
            if (fa.code_lu) {
                char nom[64];
                nommer_code(fa.code, nom, sizeof(nom));
                noter("  le code du contrôle : %s", nom);
            }
        }
        CloseHandle(ref);
    }

    /* [2/7] ESSAI 1 — la ligne de commande du harnais */
    noter("");
    noter("[2/7] ESSAI 1 : loupe.exe temoin-rejeu.bin — LA LIGNE DU HARNAIS "
          "(le geste mort au v101) — la guette à 10 ms sur 10 s");
    wcscpy(ligne, L"loupe.exe temoin-rejeu.bin");
    {
        HANDLE moteur = lancer(ligne, &si, &pi, &err_lancement);
        if (!moteur) {
            noter("[ROUGE] le lancement refusa (code %lu) — loupe.exe vit-il "
                  "à côté du pilote ?", (unsigned long)err_lancement);
        } else {
            HWND fen = NULL;
            wchar_t classe[64];
            int visible = 0;
            noter("  le moteur parti : pid %lu", (unsigned long)pi.dwProcessId);
            guetter(moteur, pi.dwProcessId, 10000, &fa);
            raconter("essai 1", &fa);
            if (fa.fenetre_vue) fenetres_vues++;
            if (fa.vivant_au_terme) {
                fen = fenetre_du_pid(pi.dwProcessId, classe, 64, &visible);
                if (fen) {
                    char cl8[128];
                    int n = WideCharToMultiByte(CP_UTF8, 0, classe, -1, cl8,
                                                sizeof(cl8), NULL, NULL);
                    if (n <= 0) cl8[0] = '\0';
                    noter("  la fenêtre VIT AU TERME (classe \"%s\", %s) — "
                          "LA SÉQUENCE K6F COURT SUR ELLE (la pièce de "
                          "terrain serait servie)",
                          cl8, visible ? "visible" : "INVISIBLE");
                    noter("");
                    noter("  [K6f] LA GÉOMÉTRIE : le client calé à 640×440 "
                          "(le TAILLE_MSG du harnais)");
                    if (sequence_k6f(fen, moteur, pi.dwProcessId) == 1)
                        k6f_verdict = 1;
                    k6f_courut = 1;
                } else {
                    noter("  la fenêtre ne se retrouva pas à l'instant de la "
                          "séquence (l'écart nommé) — l'essai se consigne "
                          "tel quel");
                }
            } else {
                moteurs_morts++;
            }
            CloseHandle(moteur);
        }
    }

    /* [3/7] ESSAI 2 — la vitrine vide (le double-clic nu) */
    noter("");
    noter("[3/7] ESSAI 2 : loupe.exe SEUL — la vitrine vide (le chemin du "
          "double-clic nu) — la guette à 10 ms sur 10 s");
    wcscpy(ligne, L"loupe.exe");
    {
        HANDLE moteur = lancer(ligne, &si, &pi, &err_lancement);
        if (!moteur) {
            noter("[ROUGE] le lancement refusa (code %lu)",
                  (unsigned long)err_lancement);
        } else {
            noter("  le moteur parti : pid %lu", (unsigned long)pi.dwProcessId);
            guetter(moteur, pi.dwProcessId, 10000, &fa);
            raconter("essai 2", &fa);
            if (fa.fenetre_vue) fenetres_vues++;
            if (fa.vivant_au_terme) {
                HWND fen = fenetre_du_pid(pi.dwProcessId, NULL, 0, NULL);
                if (fen) {
                    PostMessageW(fen, M_CLOSE, 0, 0);
                    {
                        DWORD att = 0;
                        while (att < 4000) {
                            if (WaitForSingleObject(moteur, 100) ==
                                WAIT_OBJECT_0) break;
                            att += 100;
                        }
                    }
                    if (WaitForSingleObject(moteur, 0) != WAIT_OBJECT_0) {
                        PostMessageW(fen, M_CLOSE, 0, 0);
                        {
                            DWORD att = 0;
                            while (att < 3000) {
                                if (WaitForSingleObject(moteur, 100) ==
                                    WAIT_OBJECT_0) break;
                                att += 100;
                            }
                        }
                        if (WaitForSingleObject(moteur, 0) != WAIT_OBJECT_0)
                            TerminateProcess(moteur, 1);
                    }
                    noter("  la vitrine vide refermée par l'instrument "
                          "(le protocole MODIFIÉ : le double close)");
                }
            } else {
                moteurs_morts++;
            }
            CloseHandle(moteur);
        }
    }

    /* [4/7] ESSAI 3 — le chemin absolu du témoin (la ligne du .bat) */
    noter("");
    noter("[4/7] ESSAI 3 : loupe.exe « chemin absolu du témoin » — la ligne "
          "du .bat (le chemin QUOTÉ ; le parseur de loupe-09 y verra le "
          "guillemet ouvrant — l'écart latéral nommé au source)");
    wcscpy(ligne, L"loupe.exe \"");
    wcscat(ligne, kit);
    wcscat(ligne, L"temoin-rejeu.bin\"");
    {
        HANDLE moteur = lancer(ligne, &si, &pi, &err_lancement);
        if (!moteur) {
            noter("[ROUGE] le lancement refusa (code %lu)",
                  (unsigned long)err_lancement);
        } else {
            char ligne8[1024];
            int n = WideCharToMultiByte(CP_UTF8, 0, ligne, -1, ligne8,
                                        sizeof(ligne8), NULL, NULL);
            if (n <= 0) ligne8[0] = '\0';
            noter("  la ligne lancée : %s", ligne8);
            noter("  le moteur parti : pid %lu", (unsigned long)pi.dwProcessId);
            guetter(moteur, pi.dwProcessId, 10000, &fa);
            raconter("essai 3", &fa);
            if (fa.fenetre_vue) fenetres_vues++;
            if (fa.vivant_au_terme) {
                HWND fen = fenetre_du_pid(pi.dwProcessId, NULL, 0, NULL);
                if (fen) {
                    PostMessageW(fen, M_CLOSE, 0, 0);
                    {
                        DWORD att = 0;
                        while (att < 4000) {
                            if (WaitForSingleObject(moteur, 100) ==
                                WAIT_OBJECT_0) break;
                            att += 100;
                        }
                    }
                    if (WaitForSingleObject(moteur, 0) != WAIT_OBJECT_0) {
                        PostMessageW(fen, M_CLOSE, 0, 0);
                        {
                            DWORD att = 0;
                            while (att < 3000) {
                                if (WaitForSingleObject(moteur, 100) ==
                                    WAIT_OBJECT_0) break;
                                att += 100;
                            }
                        }
                        if (WaitForSingleObject(moteur, 0) != WAIT_OBJECT_0)
                            TerminateProcess(moteur, 1);
                    }
                    noter("  la vitrine à chemin absolu refermée par "
                          "l'instrument (le protocole MODIFIÉ)");
                }
            } else {
                moteurs_morts++;
            }
            CloseHandle(moteur);
        }
    }

    /* [5/7] LA SYNTHÈSE — le tableau des faits */
    noter("");
    noter("[5/7] LA SYNTHÈSE DES FAITS :");
    noter("  le contrôle  : %s",
          controle_vivant ? "VIVANT — la vitrine de référence vécut au poste "
          "(l'instrument est calibré)" :
          "MORT OU AVEUGLE — le poste refuse aussi la vitrine de référence");
    if (k6f_courut)
        noter("  la séquence K6F : %s — LA PIÈCE DE TERRAIN FUT SERVIE "
              "(le verdict de terrain t'appartient, la C43)",
              k6f_verdict ? "courut jusqu'à son verdict de pilote" :
              "courut jusqu'à la mort du moteur (consignée ci-dessus)");
    else
        noter("  la séquence K6F : NE COURUT PAS — la fenêtre du moteur ne "
              "vécut pas jusqu'à la séquence (la pièce demeure SANS VERDICT "
              "sur l'observable)");
    noter("  les essais loupe : %d/3 morts avant le terme, %d/3 où une "
          "fenêtre vécut un éclair à la guette de 10 ms",
          moteurs_morts, fenetres_vues);

    /* [6/7] LE VERDICT D'INSTRUMENT — nommé par les faits, jamais habillé */
    noter("");
    noter("[6/7] LE VERDICT D'INSTRUMENT :");
    if (!controle_vivant) {
        noter("  LE POSTE EST LE SITE — la vitrine de référence (les "
              "paramètres mêmes de loupe-09, un exe compilé pour l'occasion) "
              "NE VÉCUT PAS non plus : ce poste refuse le démarrage fenêtré "
              "DU GESTE MÊME (sécurité, stratégie, chargeur — le poste seul "
              "pourra nommer la voie) ; la pièce loupe.exe demeure TUE à "
              "l'attente du poste guéri, la séquence K6F demeure À SERVIR");
    } else if (k6f_courut) {
        noter("  LE MOTEUR DÉMARRA — la fenêtre vécut au terme de l'essai 1 "
              "et LA SÉQUENCE K6F COURUT : le verdict de PILOTE se lit "
              "ci-dessus (PLANTÉ / FERMÉ PROPRE / SURVIVANT), LE VERDICT DE "
              "TERRAIN T'APPARTIENT (la corruption silencieuse ne se voit "
              "pas dehors)");
    } else if (moteurs_morts == 3) {
        noter("  LE DÉMARRAGE DU MOTEUR MEURT AU POSTE — le contrôle vécut, "
              "les TROIS essais moururent avant le terme%s : le site est LE "
              "MOTEUR À CE POSTE (son démarrage spécifique — le PE artisanal, "
              "les blocs scellés, la boucle héritée — le poste seul nommera "
              "la voie : WM_QUIT déjà dans la file, ou GetMessageW rendant "
              "−1)",
              fenetres_vues ? " (une fenêtre vécut un éclair : la boucle "
              "rendit la main à sa première itération)" : "");
    } else {
        noter("  ÉTAT MITIGÉ — certains essais vécurent, d'autres moururent : "
              "les faits ci-dessus se lisent tels quels (l'instrument "
              "consigne, il ne devine pas)");
    }
    noter("  La clôture de CH-10 demeure À TA COMMANDE ; la pièce de terrain "
          "demeure SANS VERDICT SUR L'OBSERVABLE tant que la séquence K6F "
          "n'a pas couru (la C43).");

    /* [7/7] LE RETOUR — le constat + le zip */
constat:
    {
        FILE *c = fopen("preuves-terrain-p4-v102\\constat-terrain-p4-v102.txt",
                         "wb");
        if (c) {
            char hexl[65] = "?", hext[65] = "?", hexr[65] = "?";
            sha256_fichier("loupe.exe", hexl);
            sha256_fichier("temoin-rejeu.bin", hext);
            sha256_fichier("VITRINE-REF.exe", hexr);
            fprintf(c, "LE CONSTAT DE L'INSTRUMENT DE TERRAIN P4 v102\r\n"
                      "=====\r\n\r\n"
                      "le kit       : TERRAIN-P4-INSTRUMENT v102\r\n"
                      "loupe.exe    : sha256 %s\r\n"
                      "le temoin    : sha256 %s (2 000 octets)\r\n"
                      "la référence : sha256 %s\r\n"
                      "le contrôle  : %s\r\n"
                      "la séquence K6F : %s\r\n"
                      "le verdict d'instrument : le journal intégral fait foi "
                      "(journal-terrain-p4-v102.txt)\r\n"
                      "le verdict de terrain : AU MAÎTRE (la C43)\r\n",
                      hexl, hext, hexr,
                      controle_vivant ? "VIVANT (la vitrine de référence vécut)"
                      : "MORT OU AVEUGLE",
                      k6f_courut ? "COURUT (consignée au journal)"
                      : "NE COURUT PAS");
            fclose(c);
        }
        if (g_journal_fichier) fclose(g_journal_fichier);
        g_journal_fichier = NULL;
        {
            unsigned char *d1 = NULL, *d2 = NULL;
            size_t n1 = 0, n2 = 0;
            zip_t *z = zip_creer("preuves-terrain-p4-v102.zip");
            int vert = 1;
            if (!z) {
                noter("[ROUGE] le zip de retour refusa de naître — le "
                      "DOSSIER preuves-terrain-p4-v102 demeure (dépose-le "
                      "entier)");
                vert = 0;
            } else {
                if (lire_fichier("preuves-terrain-p4-v102\\journal-terrain-p4-v102.txt",
                                 &d1, &n1) == 0)
                    zip_ajouter(z, "journal-terrain-p4-v102.txt", d1, n1);
                else vert = 0;
                if (lire_fichier("preuves-terrain-p4-v102\\constat-terrain-p4-v102.txt",
                                 &d2, &n2) == 0)
                    zip_ajouter(z, "constat-terrain-p4-v102.txt", d2, n2);
                else vert = 0;
                zip_finaliser(z);
                if (d1) free(d1);
                if (d2) free(d2);
                if (vert)
                    noter("[RETOUR] preuves-terrain-p4-v102.zip ASSEMBLÉ au "
                          "dossier du kit — dépose-le au /test du coffre");
            }
        }
    }
    PostMessageW(g_fenetre, WM_FIN, 0, 0);
    return 0;
}

/* ---------------------------------------------------------------------------
 * LA FENÊTRE (le patron v101 reconduit)
 * ------------------------------------------------------------------------ */
static LRESULT CALLBACK procede(HWND f, UINT msg, WPARAM wp, LPARAM lp)
{
    switch (msg) {
    case WM_CREATE: {
        CREATESTRUCTW *cs = (CREATESTRUCTW *)lp;
        g_fenetre = f;
        g_police = CreateFontW(-15, 0, 0, 0, FW_NORMAL, 0, 0, 0,
                               DEFAULT_CHARSET, OUT_DEFAULT_PRECIS,
                               CLIP_DEFAULT_PRECIS, FIXED_PITCH | CLEARTYPE_QUALITY,
                               FF_MODERN, L"Consolas");
        g_statut1 = CreateWindowExW(0, L"STATIC", L"",
                                    WS_CHILD | WS_VISIBLE | SS_ENDELLIPSIS,
                                    8, 6, 200, 20, f, NULL, cs->hInstance, NULL);
        g_statut2 = CreateWindowExW(0, L"STATIC", L"",
                                    WS_CHILD | WS_VISIBLE | SS_ENDELLIPSIS,
                                    8, 28, 200, 20, f, NULL, cs->hInstance, NULL);
        g_journal = CreateWindowExW(WS_EX_CLIENTEDGE, L"EDIT", L"",
                                    WS_CHILD | WS_VISIBLE | WS_VSCROLL |
                                    ES_MULTILINE | ES_READONLY,
                                    0, 52, 200, 100, f, NULL, cs->hInstance, NULL);
        if (g_police) {
            SendMessageW(g_journal, WM_SETFONT, (WPARAM)g_police, TRUE);
            SendMessageW(g_statut1, WM_SETFONT, (WPARAM)g_police, TRUE);
            SendMessageW(g_statut2, WM_SETFONT, (WPARAM)g_police, TRUE);
        }
        SendMessageW(g_journal, EM_LIMITTEXT, 0, 0);
        journal(L"================================================================================\r\n");
        journal(BANNIERE);
        journal(L"================================================================================\r\n\r\n");
        journal(L"[1/7] le contrôle — [2/7] l'essai du harnais — [3/7] la vitrine "
                L"vide — [4/7] le chemin absolu — [5/7] la synthèse — "
                L"[6/7] le verdict d'instrument — [7/7] le retour\r\n\r\n");
        statut(L"le pilote part seul — 0 clic, tout est autonome");
        SendMessageW(g_statut2, WM_SETTEXT, 0, (LPARAM)L"pr\xE9paration\x2026");
        g_debut = GetTickCount64();
        SetTimer(f, ID_CHRONO, 500, NULL);
        InterlockedExchange(&g_pilote_actif, 1);
        g_fil_pilote = CreateThread(NULL, 0, fil_pilote, NULL, 0, NULL);
        return 0;
    }
    case WM_SIZE: {
        int lg = LOWORD(lp), ht = HIWORD(lp);
        int lgt = lg - 16 > 200 ? lg - 16 : 200;
        MoveWindow(g_statut1, 8, 6, lgt, 20, TRUE);
        MoveWindow(g_statut2, 8, 28, lgt, 20, TRUE);
        MoveWindow(g_journal, 0, 52, lg, ht - 52 > 60 ? ht - 52 : 60, TRUE);
        return 0;
    }
    case WM_TIMER:
        if (wp == ID_CHRONO && !g_clos && g_debut) {
            ULONGLONG ec = GetTickCount64() - g_debut;
            DWORD sec = (DWORD)(ec / 1000);
            wchar_t s2[96];
            wsprintfW(s2, L"en cours depuis %02u:%02u:%02u — 0 clic, tout est autonome",
                      sec / 3600, (sec / 60) % 60, sec % 60);
            SendMessageW(g_statut2, WM_SETTEXT, 0, (LPARAM)s2);
        }
        return 0;
    case WM_LIGNE: {
        wchar_t *l = (wchar_t *)lp;
        if (wp == MSG_MANQUE) {
            wchar_t s[1024];
            wcscpy(s, L"\r\n[ROUGE] LA PI\xC8CE MANQUANTE AU KIT : ");
            wcscat(s, PIECES[lp]);
            wcscat(s, L" — l'exe vit AU DOSSIER DU KIT, \xE0 c\xF4t\xE9 du moteur "
                    L"et du t\xE9moin (le kit d\xE9zip\xE9 ENTIER).\r\n");
            journal(s);
            statut(L"[ROUGE] une pi\xE8\x63e du kit manque — AUCUN geste couru");
            SendMessageW(g_statut2, WM_SETTEXT, 0,
                         (LPARAM)L"[ROUGE] kit incomplet — AUCUN geste couru");
            KillTimer(g_fenetre, ID_CHRONO);
            g_clos = 1;
            return 0;
        }
        if (wp == MSG_DOSSIER) {
            journal(L"\r\n[ROUGE] l'exe ne trouva pas son dossier ou le dossier "
                    L"des preuves refusa de na\xEEtre — relance depuis le dossier "
                    L"du kit d\xE9zip\xE9.\r\n");
            SendMessageW(g_statut2, WM_SETTEXT, 0,
                         (LPARAM)L"[ROUGE] le dossier refusa");
            KillTimer(g_fenetre, ID_CHRONO);
            g_clos = 1;
            return 0;
        }
        if (l) {
            if (l[0] != L'\0') {
                journal(l);
                statut(l);
            }
            LocalFree(l);
        }
        return 0;
    }
    case WM_FIN: {
        DWORD code = (DWORD)wp;
        STARTUPINFOW si;
        PROCESS_INFORMATION pi;
        g_clos = 1;
        InterlockedExchange(&g_pilote_actif, 0);
        KillTimer(f, ID_CHRONO);
        if (code == 0) {
            journal(L"\r\n[VERT] L'INSTRUMENT A CLOS SES SEPT PHASES (les faits "
                    L"complets au zip de retour).\r\n");
            journal(L"le dossier du kit s'ouvre — d\xE9pose "
                    L"preuves-terrain-p4-v102.zip au /test du coffre, le site "
                    L"de la mort se lira des faits.\r\n");
            statut(L"[VERT] l'instrument est clos — le zip de retour au dossier du kit");
        } else {
            journal(L"\r\n[ROUGE] LE PILOTE S'ARR\xC8TA SUR UN \xC9CART NOMM\xC9 "
                    L"(le journal ci-dessus) — le .bat repli demeure : les "
                    L"mains du ma\xEEtre au clavier, le LISEZMOI porte la "
                    L"s\xE9quence.\r\n");
            statut(L"[ROUGE] le pilote s'arr\xEAta sur un \xE9cart nomm\xE9 — le repli .bat");
        }
        journal(L"\r\n");
        journal(DEPOT);
        journal(L"\r\n\r\nLa fen\xEAtre peut \xEAtre ferm\xE9e — le dossier du kit s'ouvre.\r\n");
        {
            wchar_t cmd[32];
            wcscpy(cmd, L"explorer.exe .");
            ZeroMemory(&si, sizeof(si)); si.cb = sizeof(si);
            ZeroMemory(&pi, sizeof(pi));
            CreateProcessW(NULL, cmd, NULL, NULL, FALSE, 0, NULL, NULL, &si, &pi);
        }
        return 0;
    }
    case WM_CLOSE:
        if (InterlockedCompareExchange(&g_pilote_actif, 0, 0)) {
            if (MessageBoxW(f,
                L"Le pilote court encore — fermer la fen\xEAtre arr\xEAtera les "
                L"essais en cours.\r\nFermer quand m\xEAme ? (la relance et le "
                L".bat repli demeurent)",
                L"TRIADE — le pilote court", MB_OKCANCEL | MB_ICONQUESTION) != IDOK)
                return 0;
            InterlockedExchange(&g_pilote_actif, 0);
        }
        DestroyWindow(f);
        return 0;
    case WM_DESTROY:
        PostQuitMessage(0);
        return 0;
    }
    return DefWindowProcW(f, msg, wp, lp);
}

int APIENTRY WinMain(HINSTANCE inst, HINSTANCE avant, LPSTR ligne_cmd, int montre)
{
    WNDCLASSW classe;
    MSG msg;
    (void)avant; (void)ligne_cmd; (void)montre;

    ZeroMemory(&classe, sizeof(classe));
    classe.lpfnWndProc = procede;
    classe.hInstance = inst;
    classe.hCursor = LoadCursorW(NULL, (LPCWSTR)IDC_ARROW);
    classe.hIcon = LoadIconW(NULL, (LPCWSTR)IDI_APPLICATION);
    classe.hbrBackground = (HBRUSH)(COLOR_BTNFACE + 1);
    classe.lpszClassName = L"TRIADETerrainP4";
    if (!RegisterClassW(&classe)) return 3;

    if (!CreateWindowExW(0, L"TRIADETerrainP4", TITRE,
                        WS_OVERLAPPEDWINDOW,
                        CW_USEDEFAULT, CW_USEDEFAULT, 920, 640,
                        NULL, NULL, inst, NULL))
        return 3;
    ShowWindow(g_fenetre, SW_SHOW);
    UpdateWindow(g_fenetre);

    while (GetMessageW(&msg, NULL, 0, 0) > 0) {
        TranslateMessage(&msg);
        DispatchMessageW(&msg);
    }
    return (int)msg.wParam;
}
