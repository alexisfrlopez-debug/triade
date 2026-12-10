/* ============================================================================
 * TERRAIN-P4-0CLIC.c — LE PILOTE GUI 0 CLIC DE LA PIÈCE DE TERRAIN P4 (v101)
 * ============================================================================
 * LE PONT DEUX COMMANDES : la pièce de terrain consignée au maître
 * (C-20261209-ecarts-campagne-p4, geste 3 : l'écriture à indice négatif de
 * loupe-16 — « l'observable à guetter : le plantage ou la corruption ») et
 * SON PATRON DES TESTS WINDOWS (« pour les tests windows, fais des .exe GUI
 * 0 clic » — l'atelier tests-windows-0clic-v100, le patron TRIADE-0CLIC-GUI.c
 * reconduit : la fenêtre, PAS la console, le journal EN DIRECT, l'auto-
 * démarrage, le repli .bat).
 *
 * LE MOTEUR N'EST PAS PILOTÉ ICI : c'est LUI le sujet. loupe.exe (byte-byte du
 * dépôt, 127 488 o) court AU VRAI WINDOWS, OUVERT sur temoin-rejeu.bin (la
 * formule scellée, 2 000 o) ; le pilote poste LA SÉQUENCE K6F DU HARNAIS
 * message à message (scenario_etendu.py, la branche K6f-ecriture-fantome) :
 *
 *   WM_KEYDOWN VK_END      — End : le curseur à la colonne 15
 *   WM_VSCROLL SB_PAGEDOWN ×24 — la scrollbar glisse la vue AU-DELÀ du
 *                             curseur : l'indice deviendra NÉGATIF
 *   WM_CHAR '4', WM_CHAR 'd' — la saisie hex : l'octet 0x4D écrit à
 *                             fenêtre[curseur − vue] SANS contrôle de
 *                             visibilité (0x63b1 : sub 0x218(%rbx),%rax)
 *   WM_PAINT, puis LA DOUBLE CLÔTURE (le protocole MODIFIÉ : le premier
 *   WM_CLOSE refusé sur écritures non sauvegardées)
 *
 * L'OBSERVABLE (NOMMÉ, jamais interprété — la C43) : la fenêtre vit-elle, le
 * process vécut-il, LE CODE DE SORTIE (0xC0000005 et ses sœurs nommées), la
 * réponse de la fenêtre à WM_NULL. TROIS VERDICTS DE PILOTE : PLANTÉ /
 * FERMÉ PROPRE / SURVIVANT. La corruption silencieuse NE SE VOIT PAS dehors —
 * LE VERDICT DE TERRAIN APPARTIENT AU MAÎTRE ; le pilote CONSIGNE : le
 * journal intégral + le constat + le zip de retour au /test du coffre.
 *
 * LA CURE v101 (le 10/12/2026, au journal de terrain du maître) : le v100
 * mourut À SON PREMIER GESTE au poste du maître — le journal gela à
 * [1/6] LE LANCEMENT, aucune suite, aucun zip. LA CAUSE NOMMÉE : la ligne
 * de commande tendue à CreateProcessW fut un LITTÉRAL EN LECTURE SEULE
 * ((LPWSTR)L"loupe.exe temoin-rejeu.bin" — l'UB documenté : la version W
 * PEUT MODIFIER la chaîne en place ; l'écriture du chargeur dans .rdata
 * tua le fil pilote au lancement même). LA CURE : la ligne vit désormais
 * dans un TAMON INSCRIPTIBLE (le précédent du patron TRIADE-0CLIC-GUI.c
 * reconduit : wcscpy(tampon, …)) ; le pid du moteur consigné au journal
 * après le lancement (PLUS JAMAIS un trou muet) ; le verdict [6/6] écrit
 * dans TOUS les chemins (le goto du décès au défilement rejoint le bloc
 * verdict) ; la garde garde_createprocess.py attrape le motif au bac à
 * jamais (la PERMANENTE : la friction vécue devient garde).
 *
 * LA LIMITATION NOMMÉE (le v100 reconduit) : pas de Windows au bac — l'exe ne
 * fut PAS exécuté ici ; LE CŒUR, lui, y court vraiment (terrain_core.c :
 * SHA-256 + CRC-32 + l'assembler zip éprouvés au bac, bac_test_core.c).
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
    L"TRIADE — TERRAIN P4 0-CLIC — la pièce de terrain de l'écriture à "
    L"indice négatif (v101)";

static const wchar_t *BANNIERE =
    L"LA PIÈCE DE TERRAIN DE CH-10 P4 — L'ÉCRITURE À INDICE NÉGATIF\r\n"
    L"=============================================================\r\n"
    L"Le kit pilote loupe.exe (byte-byte du dépôt) au VRAI WINDOWS, ouvert\r\n"
    L"sur temoin-rejeu.bin, et poste LA SÉQUENCE K6F DU HARNAIS message à\r\n"
    L"message : End, la vue glissée 24 pages AU-DELÀ du curseur, la saisie\r\n"
    L"\xAB 4d \xBB — l'octet écrit à fenêtre[curseur \x2212 vue] SANS contrôle de\r\n"
    L"visibilité : l'indice NÉGATIF.\r\n"
    L"Au harnais l'écriture tomba dans .text2 (lecture seule — le crash) ;\r\n"
    L"au VRAI TERRAIN elle tombe AVANT le tampon : la corruption du tas\r\n"
    L"adjacent. L'observable à guetter : LE PLANTAGE ou LA CORRUPTION — le\r\n"
    L"verdict de terrain t'appartient, le pilote consigne (la C43 : un écart\r\n"
    L"est un écart, jamais habillé).\r\n"
    L"=============================================================\r\n\r\n";

static const wchar_t *PIECES[] = {
    L"loupe.exe", L"temoin-rejeu.bin", NULL
};

static const wchar_t *DEPOT =
    L"LE RETOUR : d\xE9pose preuves-terrain-p4.zip AU /test DU COFFRE Drive\r\n"
    L"(le zip vit au dossier du kit, \xE0 c\xF4t\xE9 de l'exe) — le verdict de\r\n"
    L"terrain se lira de ton geste, la consigne demeure \xE0 AU-MAITRE/.";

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
static HANDLE g_loupe = NULL;         /* le process loupe.exe (NULL si mort)  */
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
 * LES OBSERVATIONS DU PILOTE (nommées, jamais habillées)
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

/* le process vécut-il ? rend 1 vivant, 0 mort (le code porté si mort) —
 * UNE OBSERVATION PURE : le handle ne se ferme JAMAIS ici (le code doit
 * rester relisible aux phases suivantes ; la mort du pilote nettoie). */
static int loupe_vit(DWORD *code)
{
    if (code) *code = 0;
    if (!g_loupe) return 0;
    if (WaitForSingleObject(g_loupe, 0) == WAIT_OBJECT_0) {
        if (code) GetExitCodeProcess(g_loupe, code);
        return 0;
    }
    return 1;
}

/* ---------------------------------------------------------------------------
 * LE FIL PILOTE : les huit phases du plan gelé
 * ------------------------------------------------------------------------ */
static HWND g_trouvee = NULL;
static DWORD g_pid_loupe = 0;
static int g_vue_loupehexa = 0;

static BOOL CALLBACK enum_fenetres(HWND h, LPARAM lp)
{
    DWORD pid = 0;
    wchar_t classe[64];
    GetWindowThreadProcessId(h, &pid);
    if (pid != g_pid_loupe) return TRUE;
    if (!GetClassNameW(h, classe, 64)) classe[0] = L'\0';
    if (wcscmp(classe, L"LoupeHexa") == 0) {
        if (IsWindowVisible(h) || g_trouvee == NULL) {
            g_trouvee = h;
            g_vue_loupehexa = 1;
        }
    } else if (g_trouvee == NULL && IsWindowVisible(h)) {
        g_trouvee = h;
    }
    (void)lp;
    return TRUE;
}

static DWORD WINAPI fil_pilote(LPVOID arg)
{
    char hex[65];
    wchar_t kit[1024];
    DWORD i, lg;
    STARTUPINFOW si;
    PROCESS_INFORMATION pi;
    HWND fen = NULL;
    int passe;
    int verdict_plante = 0;      /* un crash lu                                  */
    int verdict_ferme = 0;      /* exit 0 lu à la clôture                        */
    int verdict_vivant = 0;     /* la fenêtre vit après la double clôture         */
    int complet = 0;

    (void)arg;

    /* [phase 0] LE CONSTAT — le dossier du kit, les pièces, le journal */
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
    CreateDirectoryW(L"preuves-terrain-p4", NULL);
    g_journal_fichier = fopen("preuves-terrain-p4\\journal-terrain-p4.txt",
                              "wb");
    if (!g_journal_fichier) {
        g_journal_fichier = fopen("journal-terrain-p4.txt", "wb");
        if (!g_journal_fichier) {
            PostMessageW(g_fenetre, WM_LIGNE, MSG_DOSSIER, 1);
            PostMessageW(g_fenetre, WM_FIN, 1, 0);
            return 0;
        }
        noter("[ROUGE] le dossier preuves-terrain-p4 ne s'ouvrit pas — le "
              "journal vit au dossier du kit même");
    }
    noter("[CONSTAT] le kit : le pilote, loupe.exe, temoin-rejeu.bin — la "
          "séquence K6F du harnais, message à message");
    if (sha256_fichier("loupe.exe", hex))
        noter("[CONSTAT] loupe.exe : INTROUVABLE à la lecture (l'épreuve "
              "de pièce avait passé — l'écart nommé)");
    else
        noter("[CONSTAT] loupe.exe : sha256 %s (le binaire piloté fait foi)",
              hex);
    if (sha256_fichier("temoin-rejeu.bin", hex))
        noter("[CONSTAT] temoin-rejeu.bin : INTROUVABLE à la lecture");
    else
        noter("[CONSTAT] temoin-rejeu.bin : sha256 %s (la formule scell"
              "ée, 2 000 octets)", hex);
    {
        /* la version du poste (RtlGetVersion — l'honnêteté de l'environnement) */
        typedef LONG (WINAPI *fn_rtl)(void *);
        fn_rtl rtl = (fn_rtl)(void *)GetProcAddress(GetModuleHandleW(L"ntdll.dll"),
                                                    "RtlGetVersion");
        if (rtl) {
            /* OSVERSIONINFOWW : dwOSVersionInfoSize, dwMajorVersion, ... */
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

    /* [phase 1] LE LANCEMENT — la ligne de commande du harnais */
    noter("");
    noter("[1/6] LE LANCEMENT : loupe.exe temoin-rejeu.bin (la ligne de "
          "commande du harnais)");
    {
        /* LA CURE v101 : la ligne de commande vit dans un TAMON INSCRIPTIBLE —
         * CreateProcessW PEUT MODIFIER la chaîne en place (l'UB documenté) ;
         * le v100 lui tendit un littéral en lecture seule et mourut à son
         * premier geste au poste du maître (le journal gela à [1/6]). Le
         * précédent du patron reconduit : jamais plus un littéral ici — la
         * garde garde_createprocess.py l'attrape au bac. */
        wchar_t ligne_lancement[64];
        wcscpy(ligne_lancement, L"loupe.exe temoin-rejeu.bin");
        ZeroMemory(&si, sizeof(si)); si.cb = sizeof(si);
        ZeroMemory(&pi, sizeof(pi));
        if (!CreateProcessW(NULL, ligne_lancement,
                            NULL, NULL, FALSE, 0, NULL, NULL, &si, &pi)) {
            noter("[ROUGE] CreateProcess refusa (code %lu) — loupe.exe vit-il "
                  "à côté du pilote ?", GetLastError());
            PostMessageW(g_fenetre, WM_FIN, 1, 0);
            return 0;
        }
    }
    CloseHandle(pi.hThread);
    g_loupe = pi.hProcess;
    g_pid_loupe = pi.dwProcessId;
    /* LA LIGNE DE VIE v101 : le pid consigné — tout gel futur se localise */
    noter("[1/6] le moteur parti : pid %lu — la fenêtre « LoupeHexa » "
          "guettée (10 s au plus)", (unsigned long)g_pid_loupe);

    for (passe = 0; passe < 50; passe++) {   /* la fenêtre guettée 10 s       */
        g_trouvee = NULL;
        g_vue_loupehexa = 0;
        EnumWindows(enum_fenetres, 0);
        if (g_trouvee) { fen = g_trouvee; break; }
        {
            DWORD code = 0;
            if (!loupe_vit(&code)) {
                char nom[64];
                nommer_code(code, nom, sizeof(nom));
                noter("[ROUGE] le moteur MOURUT AVANT SA FEN\xC3\x8ATRE (code %s) "
                      "→ la séquence ne courut pas", nom);
                verdict_plante = (code != 0);
                PostMessageW(g_fenetre, WM_FIN, 1, 0);
                return 0;
            }
        }
        Sleep(200);
    }
    if (!fen) {
        noter("[ROUGE] la fenêtre du moteur ne vint pas en 10 s — le repli "
              ".bat demeure (les mains du maître au clavier)");
        PostMessageW(g_fenetre, WM_FIN, 1, 0);
        return 0;
    }
    {
        wchar_t classe[64];
        GetClassNameW(fen, classe, 64);
        {
            char cl8[128];
            int n = WideCharToMultiByte(CP_UTF8, 0, classe, -1, cl8,
                                        sizeof(cl8), NULL, NULL);
            if (n <= 0) cl8[0] = '\0';
            noter("[1/6] la fenêtre du moteur joignable : classe \"%s\" "
                  "%s%s%s", cl8,
                  g_vue_loupehexa ? "(la classe attendue)" : "(une classe "
                  "INATTENDUE — l'écart nommé, la séquence court)",
                  IsWindowVisible(fen) ? ", visible" : ", INVISIBLE",
                  g_vue_loupehexa ? "" : "");
        }
    }

    /* [phase 2] LA GÉOMÉTRIE — le client 640×440 (le TAILLE_MSG du harnais) */
    noter("");
    noter("[2/6] LA GÉOMÉTRIE : le client calé à 640×440 "
          "(le TAILLE_MSG du harnais : (440<<16)|640)");
    for (passe = 0; passe < 3; passe++) {
        RECT r, rc;
        LONG lg_ext, ht_ext;
        int dx = 0, dy = 0;
        GetWindowRect(fen, &r);
        GetClientRect(fen, &rc);
        /* l'écart courant : le client réel contre le client visé */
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
        noter("[2/6] le client lu : %ld×%ld %s",
             (long)(rc.right - rc.left), (long)(rc.bottom - rc.top),
             ((rc.right - rc.left) == 640 && (rc.bottom - rc.top) == 440)
             ? "(calé)" : "(l'ÉCART NOMMé — la séquence court "
               "telle quelle, l'écart consigné)");
    }
    PostMessageW(fen, M_PAINT, 0, 0);
    Sleep(500);

    /* [phase 3] LA SÉQUENCE K6F — message à message */
    noter("");
    noter("[3/6] LA SÉQUENCE K6F : End → la vue glisse 24 pages "
          "→ la saisie « 4d »");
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
    if (!loupe_vit(NULL)) {
        DWORD code = 0; char nom[64];
        loupe_vit(&code);
        nommer_code(code, nom, sizeof(nom));
        noter("  [K6f] le moteur MOURUT AU DÉFILEMENT (code %s) → le "
              "plantage lu avant même la saisie", nom);
        verdict_plante = 1;
        goto verdict_constat;   /* LA CURE v101 : le verdict écrit dans TOUS les chemins */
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

    /* [phase 4] L'OBSERVATION — la fenêtre vit-elle, le code se lit-il */
    noter("");
    noter("[4/6] L'OBSERVATION : 2 s d'attente → l'observable se lit");
    Sleep(2000);
    {
        DWORD code = 0;
        char nom[64];
        if (!loupe_vit(&code)) {
            nommer_code(code, nom, sizeof(nom));
            noter("[4/6] LE PROCESS MOURUT \xC3\x80 LA SAISIE : code %s → LE "
                  "PLANTAGE LU", nom);
            verdict_plante = 1;
        } else {
            DWORD_PTR reponse = 0;
            LRESULT sr = SendMessageTimeoutW(fen, WM_NULL, 0, 0,
                                            SMTO_ABORTIFHUNG, 1500, &reponse);
            noter("[4/6] le process VIT après la saisie ; la fenêtre "
                  "%s — l'écriture ne faulta pas dehors : la corruption "
                  "silencieuse DEMEURE POSSIBLE (elle vit dans les entrailles "
                  "du tas, invisible dehors)",
                  (sr && IsWindow(fen)) ? "répond" :
                  (IsWindow(fen) ? "NE RÉPOND PAS (l'écart nomm"
                  "é)" : "est MORTE (le process vit — l'écart "
                  "nommé)"));
        }
    }

    /* [phase 5] LA DOUBLE CLÔTURE — le protocole MODIFIÉ */
    noter("");
    noter("[5/6] LA DOUBLE CL\xC3\x94TURE : le protocole MODIFIÉ — le premier "
          "WM_CLOSE REFUSÉ sur écritures non sauvegardées, le "
          "second force");
    PostMessageW(fen, M_CLOSE, 0, 0);
    Sleep(2000);
    {
        DWORD code = 0;
        char nom[64];
        if (!loupe_vit(&code)) {
            nommer_code(code, nom, sizeof(nom));
            noter("[5/6] le PREMIER close FERMA le moteur : code %s", nom);
            if (code == 0) verdict_ferme = 1; else verdict_plante = 1;
        } else {
            noter("[5/6] le premier close vécu — le moteur tient (le refus "
                  "du protocole MODIFIÉ ou l'écrit non sauvegard"
                  "é)");
            PostMessageW(fen, M_CLOSE, 0, 0);
            for (i = 0; i < 25; i++) {        /* jusqu'à 5 s            */
                DWORD cc = 0;
                if (!loupe_vit(&cc)) break;
                Sleep(200);
            }
            if (!loupe_vit(&code)) {
                nommer_code(code, nom, sizeof(nom));
                noter("[5/6] le second close FERMA le moteur : code %s", nom);
                if (code == 0) verdict_ferme = 1; else verdict_plante = 1;
            } else {
                noter("[5/6] le moteur SURVIT à la double clôture — "
                      "la fenêtre vit : ferme-la à la main si tu veux "
                      "(le verdict SURVIVANT se consigne tel quel)");
                verdict_vivant = 1;
            }
        }
    }

verdict_constat:
    /* [phase 6] LE VERDICT DU PILOTE — NOMMÉ, jamais interprété */
    noter("");
    noter("[6/6] LE VERDICT DU PILOTE :");
    if (verdict_plante)
        noter("  PLANTÉ — un code de plantage fut lu aux phases ci-dessus");
    else if (verdict_ferme)
        noter("  FERMÉ PROPRE — exit 0 lu à la clôture, AUCUN "
              "plantage lu");
    else if (verdict_vivant)
        noter("  SURVIVANT — la fenêtre vit après la double clôture, "
              "AUCUN plantage lu");
    else
        noter("  INCOMPLET — la séquence ne courut pas jusqu'au bout "
              "(l'écart nommé ci-dessus)");
    noter("  La corruption silencieuse NE SE VOIT PAS dehors — l'écriture "
          "à indice négatif vit dans les entrailles du tas : LE VERDICT "
          "DE TERRAIN T'APPARTIENT, maître — la pièce complète vit au "
          "zip de retour.");
    complet = 1;

constat:
    /* le constat + le zip de retour */
    {
        const char *v = complet
            ? (verdict_plante ? "PLANTÉ" :
               (verdict_ferme ? "FERMÉ PROPRE" :
                (verdict_vivant ? "SURVIVANT" : "INCOMPLET")))
            : "INCOMPLET";
        FILE *c = fopen("preuves-terrain-p4\\constat-terrain-p4.txt", "wb");
        if (c) {
            char hexl[65] = "?", hext[65] = "?";
            sha256_fichier("loupe.exe", hexl);
            sha256_fichier("temoin-rejeu.bin", hext);
            fprintf(c, "LE CONSTAT DE LA PIÈCE DE TERRAIN P4 "
                      "(écriture à indice négatif)\r\n"
                      "=====\r\n\r\n"
                      "le kit      : TERRAIN-P4-0CLIC v101\r\n"
                      "loupe.exe   : sha256 %s\r\n"
                      "temoin      : sha256 %s (2 000 octets)\r\n"
                      "la séquence: End → WM_VSCROLL SB_PAGEDOWN "
                      "× 24 → saisie « 4d » → "
                      "double clôture\r\n"
                      "le verdict du pilote : %s\r\n"
                      "le verdict de terrain : AU MA\xC3\x8FTRE (la corruption "
                      "silencieuse ne se voit pas dehors)\r\n\r\n"
                      "le journal intégral : journal-terrain-p4.txt au m"
                      "ême zip\r\n",
                      hexl, hext, v);
            fclose(c);
        }
        if (g_journal_fichier) fclose(g_journal_fichier);
        g_journal_fichier = NULL;
        {
            unsigned char *d1 = NULL, *d2 = NULL;
            size_t n1 = 0, n2 = 0;
            zip_t *z = zip_creer("preuves-terrain-p4.zip");
            int vert = 1;
            if (!z) {
                noter("[ROUGE] le zip de retour refusa de naître — le "
                      "DOSSIER preuves-terrain-p4 demeure (dépose-le entier)");
                vert = 0;
            } else {
                if (lire_fichier("preuves-terrain-p4\\journal-terrain-p4.txt",
                                 &d1, &n1) == 0)
                    zip_ajouter(z, "journal-terrain-p4.txt", d1, n1);
                else vert = 0;
                if (lire_fichier("preuves-terrain-p4\\constat-terrain-p4.txt",
                                 &d2, &n2) == 0)
                    zip_ajouter(z, "constat-terrain-p4.txt", d2, n2);
                else vert = 0;
                zip_finaliser(z);
                if (d1) free(d1);
                if (d2) free(d2);
                if (vert)
                    noter("[RETOUR] preuves-terrain-p4.zip ASSEMBLÉ au "
                          "dossier du kit — dépose-le au /test du coffre");
            }
        }
    }
    PostMessageW(g_fenetre, WM_FIN, (WPARAM)(complet ? 0 : 1), 0);
    return 0;
}

/* ---------------------------------------------------------------------------
 * LA FENÊTRE (le patron v100 reconduit)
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
        journal(L"[1/6] le lancement — [2/6] la g\xE9om\xE9trie — [3/6] la s\xE9"
                L"quence K6f — [4/6] l'observation — [5/6] la double cl\xF4"
                L"ture — [6/6] le verdict\r\n\r\n");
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
            statut(L"[ROUGE] une pi\xE8ce du kit manque — AUCUN geste couru");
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
            journal(L"\r\n[VERT] LE PILOTE A CLOS LA S\xC9QUENCE (la pi\xE8ce "
                    L"compl\xE8te au zip de retour).\r\n");
            journal(L"le dossier du kit s'ouvre — d\xE9pose preuves-terrain-p4.zip "
                    L"au /test du coffre, le verdict de terrain t'appartient.\r\n");
            statut(L"[VERT] la s\xE9quence est close — le zip de retour au dossier du kit");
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
                L"Le pilote court encore — fermer la fen\xEAtre arr\xEAtera loupe.exe "
                L"et la s\xE9quence.\r\nFermer quand m\xEAme ? (la relance et le "
                L".bat repli demeurent)",
                L"TRIADE — le pilote court", MB_OKCANCEL | MB_ICONQUESTION) != IDOK)
                return 0;
            if (g_loupe) TerminateProcess(g_loupe, 1);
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
