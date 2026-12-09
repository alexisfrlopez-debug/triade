/* ============================================================================
 * TRIADE-0CLIC-GUI.c — LE PATRON DES EXE GUI 0 CLIC DES TESTS WINDOWS (v100)
 * ============================================================================
 * LA COMMANDE DU MAÎTRE (le 09/12/2026 au soir) : « pour les tests windows,
 * fais des .exe GUI 0 clic ». Le présent fichier est LE PATRON : les ancres
 * TRIADE — LA BATTERIE DUDECT 0 CLIC (v110) · moteur_dudect.py ·     L"TRIADE — LA BATTERIE DUDECT 0 CLIC (v110)\r\n"
    L"le geste 4 des six gestes materiels : n >= 10 runs x N {60, 200, 400} x les QUATRE cibles,\r\n"
    L"l'affinite de coeur fixee, le mesureur SCELLE (dudect_v150.c INTACT byte-byte), le scelle au terme.\r\n"
    L"LA COMMANDE : « pour les tests windows, fais des .exe GUI 0 clic » — la fenetre remplace la console,\r\n"
    L"le .bat demeure LE REPLI EPROUVE. L'agregation et la signature restent AU RETOUR du maitre.\r\n" ·     L"moteur_dudect.py",
    L"MANIFESTE-KIT.txt",
    L"dudect_v150.c",
    L"agregateur_dudect.py",
    L"REGLE-JUGEMENT.txt",
    L"cibles\\manifeste-c.txt", · Depose le zip des preuves AU COFFRE /test — le labo lira les pieces (l'agregation attend les DEUX machines). sont substituées par
 * script contrôlé (instancier_patron.py) — les noms changent, la logique
 * demeure (le précédent du kit v110 : la substitution contrôlée par script).
 *
 * LE RÔLE : LA FENÊTRE, PAS LA CONSOLE. Le maître double-clique l'exe : LA
 * FENÊTRE s'ouvre, LE MOTEUR PART SEUL (aucun bouton, aucune question — la
 * loi 0 clic de l'Entrée 450), le journal du moteur défile EN DIRECT dans la
 * fenêtre (l'EDIT read-only), la ligne d'état vit en haut, le verdict se
 * nomme au terme et le dossier du kit s'ouvre LUI-MÊME. Le .bat demeure LE
 * REPLI ÉPROUVÉ (la logique de l'exe reprend le .bat pas à pas — le patron
 * v200 de la cérémonie reconduit au GUI).
 *
 * LE JOURNAL EN DIRECT : le moteur (python3, stdlib seule) lancé par WSL
 * avec -u (le moteur JAMAIS touché — ses octets demeurent byte-byte) ; les
 * sorties stdout+stderr lues en tuyau par un FIL lecteur, décodées UTF-8,
 * LES SÉQUENCES ANSI STRIPPÉES (l'état tenu AU-DELÀ des lectures), chaque
 * ligne portée à la fenêtre par message (l'EDIT ne se touche jamais d'un
 * autre fil — la fenêtre libère la ligne).
 *
 * LA LIMITATION NOMMÉE (le v200 reconduit) : pas de Windows au bac — l'exe
 * ne fut PAS exécuté au bac ; la logique est celle du .bat, LE .BAT DEMEURE
 * LE REPLI. Compilé : zig cc 0.17.1, x86_64-windows-gnu, PE32+ GUI.
 * ==========================================================================*/

#define UNICODE
#define _UNICODE
#include <windows.h>

/* ---------------------------------------------------------------------------
 * LA CONFIGURATION DU KIT (les ancres substituées — jamais touchées ici)
 * ------------------------------------------------------------------------ */
static const wchar_t *TITRE = L"TRIADE — LA BATTERIE DUDECT 0 CLIC (v110)";
static const wchar_t *MOTEUR = L"moteur_dudect.py";
static const wchar_t *DEPOT = L"Depose le zip des preuves AU COFFRE /test — le labo lira les pieces (l'agregation attend les DEUX machines).";
/* la bannière : des littérales adjacentes concaténées par le compilateur */
static const wchar_t *BANNIERE =
    L"TRIADE — LA BATTERIE DUDECT 0 CLIC (v110)\r\n"
    L"le geste 4 des six gestes materiels : n >= 10 runs x N {60, 200, 400} x les QUATRE cibles,\r\n"
    L"l'affinite de coeur fixee, le mesureur SCELLE (dudect_v150.c INTACT byte-byte), le scelle au terme.\r\n"
    L"LA COMMANDE : « pour les tests windows, fais des .exe GUI 0 clic » — la fenetre remplace la console,\r\n"
    L"le .bat demeure LE REPLI EPROUVE. L'agregation et la signature restent AU RETOUR du maitre.\r\n";
/* les pièces exigées à côté de l'exe AVANT tout geste (fail-closed nommé) */
static const wchar_t *PIECES[] = {
    L"moteur_dudect.py",
    L"MANIFESTE-KIT.txt",
    L"dudect_v150.c",
    L"agregateur_dudect.py",
    L"REGLE-JUGEMENT.txt",
    L"cibles\\manifeste-c.txt",    NULL
};

/* ---------------------------------------------------------------------------
 * L'ÉTAT DE LA FENÊTRE
 * ------------------------------------------------------------------------ */
static HWND g_fenetre, g_statut1, g_statut2, g_journal;
static HFONT g_police;
static HANDLE g_proc = NULL;          /* le moteur (NULL si pas lancé)     */
static ULONGLONG g_debut = 0;         /* le tic du départ du moteur       */
static int g_clos = 0;

/* les codes du fil lecteur : portés au WPARAM de WM_LIGNE (jamais dans la
 * ligne même — un moteur pourrait légitimement dire « 1 ») */
enum { MSG_LIGNE = 0, MSG_WSL_EPROUVE = 1, MSG_WSL_ABSENT = 2,
       MSG_TUYAU = 3, MSG_DOSSIER = 4 };

#define WM_LIGNE   (WM_APP + 1)        /* lParam : PWSTR tas ; wp : code    */
#define WM_FIN     (WM_APP + 2)        /* wParam : le code de sortie moteur */
#define ID_CHRONO  1

/* copie sûre finie (le patron v200 — jamais de wcscpy nu) */
static void coller(wchar_t *dst, size_t cap, const wchar_t *src)
{
    size_t i = 0;
    while (i + 1 < cap && dst[i]) i++;
    for (size_t j = 0; src[j] && i + 1 < cap; j++, i++)
        dst[i] = src[j];
    dst[i] = L'\0';
}

/* ---------------------------------------------------------------------------
 * LE JOURNAL (le fil principal SEUL) : l'append canonique, l'affichage
 * écourté au-delà de 1,5 M chars (la fenêtre est LA VUE — le journal ENTIER
 * vit au dossier des preuves posé par le moteur).
 * ------------------------------------------------------------------------ */
static void journal(const wchar_t *ligne)
{
    static unsigned compteur = 0;
    LRESULT total;
    if (!g_journal) return;
    if ((++compteur & 127) == 0) {
        total = SendMessageW(g_journal, WM_GETTEXTLENGTH, 0, 0);
        if (total > 1500000) {
            SendMessageW(g_journal, EM_SETSEL, 0, 400000);
            SendMessageW(g_journal, EM_REPLACESEL, FALSE,
                         (LPARAM)L"[...] le haut du journal écourté à "
                                  L"l'affichage — le journal ENTIER vit au "
                                  L"dossier des preuves posé par le moteur "
                                  L"[...]\r\n");
        }
    }
    total = SendMessageW(g_journal, WM_GETTEXTLENGTH, 0, 0);
    SendMessageW(g_journal, EM_SETSEL, total, total);
    SendMessageW(g_journal, EM_REPLACESEL, FALSE, (LPARAM)ligne);
    SendMessageW(g_journal, EM_SCROLLCARET, 0, 0);
}

/* la ligne d'état vivante (tronquée aux 188 — la fenêtre, pas une console) */
static void statut(const wchar_t *ligne)
{
    wchar_t s[192];
    size_t i = 0;
    if (!g_statut1) return;
    while (ligne[i] && i < 188) { s[i] = ligne[i]; i++; }
    if (ligne[i]) s[i++] = (wchar_t)0x2026;      /* le point de suite      */
    s[i] = L'\0';
    SendMessageW(g_statut1, WM_SETTEXT, 0, (LPARAM)s);
}

/* ---------------------------------------------------------------------------
 * LE FIL LECTEUR : le dossier du kit, l'épreuve de WSL, le moteur lancé au
 * WSL (stdout+stderr au tuyau), la boucle de lecture, la fin portée.
 * ------------------------------------------------------------------------ */

/* strip ANSI : l'état VIT AU-DELÀ des lectures (une séquence peut couper un
 * tampon en deux) ; '\r' ôté (le moteur écrit '\n'). */
static size_t strip_ansi(unsigned char *b, size_t n, int *etat)
{
    size_t i = 0, o = 0;
    while (i < n) {
        unsigned char c = b[i];
        switch (*etat) {
        case 0:
            if (c == 0x1B) *etat = 1;
            else if (c != '\r') b[o++] = c;
            break;
        case 1:                               /* ESC vu */
            *etat = (c == '[') ? 2 : 0;        /* ESC x : deux octets jetés */
            break;
        default:                              /* dans la séquence CSI */
            if (c >= 0x40 && c <= 0x7E) *etat = 0;
            break;
        }
        i++;
    }
    return o;
}

/* porte UNE ligne brute (octets UTF-8 complets, sans '\n') à la fenêtre */
static void poster_ligne(unsigned char *b, size_t n)
{
    wchar_t *w;
    int wn;
    if (n == 0) return;
    wn = MultiByteToWideChar(CP_UTF8, 0, (LPCSTR)b, (int)n, NULL, 0);
    if (wn <= 0) return;
    w = (wchar_t *)LocalAlloc(LMEM_FIXED, (size_t)(wn + 3) * sizeof(wchar_t));
    if (!w) return;
    MultiByteToWideChar(CP_UTF8, 0, (LPCSTR)b, (int)n, w, wn);
    w[wn] = L'\r'; w[wn + 1] = L'\n'; w[wn + 2] = L'\0';
    PostMessageW(g_fenetre, WM_LIGNE, MSG_LIGNE, (LPARAM)w);  /* libérée par la fenêtre */
}

static DWORD WINAPI fil_lecteur(LPVOID arg)
{
    wchar_t ligne[4096];
    wchar_t kit[1024];
    wchar_t cmd[64];
    STARTUPINFOW si;
    PROCESS_INFORMATION pi;
    SECURITY_ATTRIBUTES sa;
    HANDLE t_lecture = INVALID_HANDLE_VALUE, t_ecriture = INVALID_HANDLE_VALUE;
    DWORD n, code = (DWORD)-1;
    unsigned char tampon[8192];
    unsigned char ligne_octets[65536];
    size_t nl = 0;
    int etat_ansi = 0;
    DWORD i;

    (void)arg;
    /* [le patron v200] le dossier de l'exe est le dossier du kit */
    {
        DWORD lg = GetModuleFileNameW(NULL, kit, 1024);
        if (lg == 0 || lg >= 1024) {
            PostMessageW(g_fenetre, WM_LIGNE, MSG_DOSSIER, 0);
            return 0;
        }
        for (i = lg; i > 0; i--)
            if (kit[i - 1] == L'\\' || kit[i - 1] == L'/') break;
        if (i == 0) {
            PostMessageW(g_fenetre, WM_LIGNE, MSG_DOSSIER, 0);
            return 0;
        }
        if (i > 1 && kit[i - 2] != L':') kit[i - 1] = L'\0';   /* wslpath : pas l'antislash final */
        else kit[i] = L'\0';
        if (!SetCurrentDirectoryW(kit)) {
            PostMessageW(g_fenetre, WM_LIGNE, MSG_DOSSIER, 0);
            return 0;
        }
    }

    /* [1/4] l'épreuve de WSL (wsl.exe --status — le .bat pas à pas) */
    wcscpy(cmd, L"wsl.exe --status");
    ZeroMemory(&si, sizeof(si)); si.cb = sizeof(si);
    ZeroMemory(&pi, sizeof(pi));
    sa.nLength = sizeof(sa); sa.lpSecurityDescriptor = NULL; sa.bInheritHandle = TRUE;
    if (!CreateProcessW(NULL, cmd, NULL, NULL, FALSE, CREATE_NO_WINDOW,
                        NULL, NULL, &si, &pi)) {
        PostMessageW(g_fenetre, WM_LIGNE, MSG_WSL_ABSENT, 0);
        return 0;
    }
    WaitForSingleObject(pi.hProcess, INFINITE);
    CloseHandle(pi.hProcess);
    CloseHandle(pi.hThread);
    PostMessageW(g_fenetre, WM_LIGNE, MSG_WSL_EPROUVE, 0);

    /* [2/4] la ligne du moteur au WSL : python3 -u (le moteur JAMAIS touché) */
    wcscpy(ligne, L"wsl.exe bash -lc \"cd \\\"$(wslpath '");
    coller(ligne, 4096, kit);
    coller(ligne, 4096, L"')\\\" && python3 -u ");
    coller(ligne, 4096, MOTEUR);
    coller(ligne, 4096, L" --auto\"");

    if (!CreatePipe(&t_lecture, &t_ecriture, &sa, 0)) {
        PostMessageW(g_fenetre, WM_LIGNE, MSG_TUYAU, 0);
        return 0;
    }
    SetHandleInformation(t_lecture, HANDLE_FLAG_INHERIT, 0);

    ZeroMemory(&si, sizeof(si)); si.cb = sizeof(si);
    si.dwFlags = STARTF_USESTDHANDLES;
    si.hStdOutput = t_ecriture;               /* stdout+stderr AU MÊME tuyau */
    si.hStdError = t_ecriture;
    si.hStdInput = NULL;
    ZeroMemory(&pi, sizeof(pi));
    if (!CreateProcessW(NULL, ligne, NULL, NULL, TRUE, CREATE_NO_WINDOW,
                        NULL, NULL, &si, &pi)) {
        CloseHandle(t_lecture); CloseHandle(t_ecriture);
        PostMessageW(g_fenetre, WM_LIGNE, MSG_WSL_ABSENT, 0);
        return 0;
    }
    CloseHandle(t_ecriture);
    g_proc = pi.hProcess;

    /* la boucle : lues, strippées (l'état à cheval sur les lectures),
     * coupées à la ligne, portées une à une */
    while (ReadFile(t_lecture, tampon, sizeof(tampon), &n, NULL) && n > 0) {
        size_t o = strip_ansi(tampon, n, &etat_ansi);
        size_t k = 0;
        while (k < o) {
            if (tampon[k] == '\n') {
                poster_ligne(ligne_octets, nl);
                nl = 0;
            } else if (nl < sizeof(ligne_octets)) {
                ligne_octets[nl++] = tampon[k];
            }
            k++;
        }
    }
    if (nl > 0) poster_ligne(ligne_octets, nl);
    CloseHandle(t_lecture);

    WaitForSingleObject(pi.hProcess, INFINITE);
    GetExitCodeProcess(pi.hProcess, &code);
    CloseHandle(pi.hProcess);
    CloseHandle(pi.hThread);
    PostMessageW(g_fenetre, WM_FIN, (WPARAM)code, 0);
    return 0;
}

/* ---------------------------------------------------------------------------
 * LA FENÊTRE
 * ------------------------------------------------------------------------ */

/* les pièces exigées AVANT WSL (fail-closed nommé) ; rend 0 si toutes là,
 * sinon l'index 1-based de la première manquante */
static int pieces_presentes(void)
{
    int i;
    for (i = 0; PIECES[i]; i++)
        if (GetFileAttributesW(PIECES[i]) == INVALID_FILE_ATTRIBUTES)
            return i + 1;
    return 0;
}

static LRESULT CALLBACK procede(HWND f, UINT msg, WPARAM wp, LPARAM lp)
{
    switch (msg) {
    case WM_CREATE: {
        CREATESTRUCTW *cs = (CREATESTRUCTW *)lp;
        int manque;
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

        /* le constat des pièces AVANT tout geste (fail-closed nommé) */
        manque = pieces_presentes();
        if (manque) {
            wchar_t s[1024];
            wcscpy(s, L"[ROUGE] LA PIÈCE MANQUANTE AU KIT : ");
            coller(s, 1024, PIECES[manque - 1]);
            coller(s, 1024, L" — l'exe vit AU DOSSIER DU KIT, à côté du moteur "
                             L"et du manifeste (le dossier de l'exe est le "
                             L"dossier du kit).\r\n");
            journal(s);
            statut(L"[ROUGE] une pièce du kit manque — le kit dézipé ENTIER à côté de l'exe ?");
            SendMessageW(g_statut2, WM_SETTEXT, 0,
                         (LPARAM)L"[ROUGE] kit incomplet — AUCUN geste couru");
            return 0;
        }
        journal(L"[1/4] le WSL du poste s'éprouve (le geste exige WSL — Ubuntu conseillé)\r\n");
        journal(L"[2/4] le moteur autonome court — le journal défile ci-dessous\r\n");
        journal(L"[3/4] au terme le dossier du kit s'ouvrira de lui-même\r\n");
        journal(L"[4/4] le zip des preuves vivra AU DOSSIER DU KIT\r\n\r\n");
        statut(L"le moteur part…");
        SendMessageW(g_statut2, WM_SETTEXT, 0,
                     (LPARAM)L"préparation…");
        g_debut = GetTickCount64();
        SetTimer(f, ID_CHRONO, 500, NULL);
        CreateThread(NULL, 0, fil_lecteur, NULL, 0, NULL);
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
        if (wp != MSG_LIGNE) {                       /* le fil parle de lui */
            switch ((int)wp) {
            case MSG_WSL_EPROUVE:
                statut(L"[1/4] WSL éprouvé — le moteur part…");
                break;
            case MSG_WSL_ABSENT:
                journal(L"\r\n[ROUGE] WSL INTROUVABLE. Installe-le au PowerShell "
                        L"administrateur :\r\n        wsl --install -d Ubuntu\r\n"
                        L"        puis redemarre, rouvre Ubuntu UNE FOIS, et "
                        L"relance cet exe\r\n        (le .bat repli du kit demeure).\r\n");
                statut(L"[ROUGE] WSL introuvable — le remède au journal ci-dessus");
                SendMessageW(g_statut2, WM_SETTEXT, 0,
                             (LPARAM)L"[ROUGE] WSL absent — AUCUN geste couru");
                KillTimer(g_fenetre, ID_CHRONO);
                g_clos = 1;
                break;
            case MSG_TUYAU:
                journal(L"\r\n[ROUGE] le tuyau du journal ne s'ouvrit pas — "
                        L"relance l'exe (le .bat repli demeure).\r\n");
                SendMessageW(g_statut2, WM_SETTEXT, 0,
                             (LPARAM)L"[ROUGE] le tuyau refusa — relance");
                KillTimer(g_fenetre, ID_CHRONO);
                g_clos = 1;
                break;
            case MSG_DOSSIER:
                journal(L"\r\n[ROUGE] l'exe ne trouva pas son propre dossier — "
                        L"relance depuis le dossier du kit dézipé.\r\n");
                SendMessageW(g_statut2, WM_SETTEXT, 0,
                             (LPARAM)L"[ROUGE] le dossier du kit introuvable");
                g_clos = 1;
                break;
            }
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
        wchar_t s[160];
        STARTUPINFOW si;
        PROCESS_INFORMATION pi;
        wchar_t cmd[32];
        g_clos = 1;
        KillTimer(f, ID_CHRONO);
        if (code == 0) {
            journal(L"\r\n[VERT] LE MOTEUR A CLOS LE GESTE (exit 0).\r\n");
            wcscpy(s, L"[VERT] geste clos — le zip des preuves vit AU DOSSIER DU KIT");
        } else {
            journal(L"\r\n[ROUGE] LE MOTEUR A RENDU exit != 0 — le journal ci-dessus "
                    L"NOMME l'écart (un échec mesuré est une pièce aussi "
                    L"précieuse qu'un vert — la loi du projet). Le .bat repli "
                    L"demeure.\r\n");
            wsprintfW(s, L"[ROUGE] exit %u — l'écart nommé au journal ; le repli .bat demeure",
                      code);
        }
        journal(L"\r\n");
        journal(DEPOT);
        journal(L"\r\n\r\nLa fenêtre peut être fermée — le dossier du kit s'ouvre.\r\n");
        SendMessageW(g_statut2, WM_SETTEXT, 0, (LPARAM)s);
        statut(code == 0 ? L"[VERT] le geste est clos — le zip des preuves au dossier du kit"
                         : L"[ROUGE] le geste s'arrêta sur un écart nommé");
        /* [3/4] le dossier du kit s'ouvre de lui-même (le .bat pas à pas) */
        wcscpy(cmd, L"explorer.exe .");
        ZeroMemory(&si, sizeof(si)); si.cb = sizeof(si);
        ZeroMemory(&pi, sizeof(pi));
        CreateProcessW(NULL, cmd, NULL, NULL, FALSE, 0, NULL, NULL, &si, &pi);
        return 0;
    }
    case WM_CLOSE:
        if (!g_clos && g_proc) {
            if (MessageBoxW(f,
                L"Le moteur court encore — fermer la fenêtre L'ARRÊTERA.\n"
                L"Fermer quand même ? (la relance et le .bat repli demeurent)",
                L"TRIADE — le moteur court", MB_OKCANCEL | MB_ICONQUESTION) != IDOK)
                return 0;
            TerminateProcess(g_proc, 1);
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
    classe.lpszClassName = L"TRIADEZeroClic";
    if (!RegisterClassW(&classe)) return 3;

    if (!CreateWindowExW(0, L"TRIADEZeroClic", TITRE,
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
