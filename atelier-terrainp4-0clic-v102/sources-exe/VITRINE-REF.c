/* ============================================================================
 * VITRINE-REF.c — LA VITRINE DE RÉFÉRENCE DU KIT D'INSTRUMENT v102
 * ============================================================================
 * LE CONTRÔLE DE L'INSTRUMENT : une fenêtre minimale PORTANT LES PARAMÈTRES
 * MÊMES du démarrage de loupe-09 (WinMain, lu au bac à la notation — la
 * pièce JAMAIS touchée) :
 *   - WNDCLASSEXW née memset-zéro (cbSize 80), lpfnWndProc par pointeur,
 *     hInstance = GetModuleHandleW(NULL), hCursor = LoadCursorW(NULL,
 *     IDC_ARROW), hbrBackground = NULL (le paramètre de loupe-09),
 *     lpszMenuName = (LPCWSTR)5 (LE paramètre de loupe-09), hIcon/hIconSm
 *     NULL ;
 *   - CreateWindowExW(0, classe, titre, 0x00EF0000, CW_USEDEFAULT,
 *     CW_USEDEFAULT, 640, 480, NULL, NULL, hInstance, NULL) — le style et
 *     la taille de loupe-09 ;
 *   - ShowWindow(hwnd, SW_SHOW) — puis LA MÊME BOUCLE que win-03 :
 *     while (GetMessageW(&msg, NULL, 0, 0) > 0) { Translate; Dispatch; }
 *     — le « jle » du scellé couvrant 0 ET −1 ;
 *   - le retour : (int)msg.wParam — le code 0 observable comme loupe.
 *
 * CE QU'ELLE N'A PAS (l'écart nommé au LISEZMOI) : le PE artisanal de
 * loupe.exe, la minilibc et la boucle scellées, les 18 blocs, le fichier
 * ouvert avant la fenêtre, la chaîne WM_SIZE→loupe-11. Elle est LE CONTRÔLE :
 * si ELLE vit au poste, l'instrument est calibré et le site de la mort de
 * loupe.exe est LOUPE-SPECIFIQUE AU POSTE ; si elle meurt aussi, LE POSTE
 * refuse le démarrage fenêtré du geste même — le site est LE POSTE.
 *
 * Le seul ajout délibéré : un WM_PAINT minimal (fond gris, une ligne de
 * texte) — la fenêtre de contrôle doit se lire à l'œil nu en deux secondes
 * de vie ; TOUT LE RESTE est le miroir de loupe-09.
 *
 * Compilé : zig cc 0.17.1, x86_64-windows-gnu, PE32+ GUI (subsystem windows).
 * ==========================================================================*/

#define UNICODE
#define _UNICODE
#include <windows.h>

static const wchar_t *TITRE =
    L"TRIADE — la vitrine de r\xE9\x66\xE9rence de l'instrument v102 "
    L"(le contr\xF4le : deux secondes, puis elle se referme)";

static LRESULT CALLBACK procede(HWND f, UINT msg, WPARAM wp, LPARAM lp)
{
    switch (msg) {
    case WM_PAINT: {
        PAINTSTRUCT ps;
        HDC dc = BeginPaint(f, &ps);
        RECT rc;
        GetClientRect(f, &rc);
        FillRect(dc, &rc, (HBRUSH)GetStockObject(GRAY_BRUSH));
        SetBkMode(dc, TRANSPARENT);
        TextOutW(dc, 16, 16,
                 L"TRIADE — VITRINE DE R\xC9F\xC9RENCE (contr\xF4le v102)",
                 45);
        EndPaint(f, &ps);
        return 0;
    }
    case WM_CLOSE:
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
    WNDCLASSEXW classe;          /* 80 octets — LE CADRE DE loupe-09        */
    MSG msg;
    HWND fen;

    (void)avant; (void)ligne_cmd; (void)montre;

    /* le cadre né memset-zéro, les champs vifs posés UN À UN — le miroir
     * exact du WinMain de loupe-09 (notation loupe-09-ecran.asm) */
    {
        unsigned char *p = (unsigned char *)&classe;
        DWORD i;
        for (i = 0; i < sizeof(classe); i++) p[i] = 0;
    }
    classe.cbSize = 80;
    classe.lpfnWndProc = procede;
    classe.hInstance = GetModuleHandleW(NULL);
    classe.hCursor = LoadCursorW(NULL, (LPCWSTR)IDC_ARROW);
    classe.hbrBackground = NULL;            /* LE paramètre de loupe-09    */
    classe.lpszMenuName = (LPCWSTR)5;        /* LE paramètre de loupe-09    */
    classe.lpszClassName = L"TRIADERefV102";
    if (!RegisterClassExW(&classe)) return 1;

    fen = CreateWindowExW(0, L"TRIADERefV102", TITRE,
                          0x00EF0000,          /* LE style de loupe-09     */
                          CW_USEDEFAULT, CW_USEDEFAULT,
                          640, 480,             /* LA taille de loupe-09    */
                          NULL, NULL, inst, NULL);
    if (!fen) return 1;

    ShowWindow(fen, SW_SHOW);

    /* LA MÊME BOUCLE QUE WIN-03 (l'héritage scellé de loupe.exe) :
     * GetMessageW rend ≤ 0 (0 = WM_QUIT, −1 = l'erreur) → la sortie */
    while (GetMessageW(&msg, NULL, 0, 0) > 0) {
        TranslateMessage(&msg);
        DispatchMessageW(&msg);
    }
    return (int)msg.wParam;
}
