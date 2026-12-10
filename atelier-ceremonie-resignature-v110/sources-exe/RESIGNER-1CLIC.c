/* ============================================================================
 * RESIGNER-1CLIC.c — TRIADE — LE CLIC UNIQUE de la re-signature de la liste (v110)
 * ============================================================================
 * LE RÔLE : ouvrir le moteur de la re-signature (moteur_resignature_v110.py
 * --gui) D'UN SEUL CLIC, exactement comme RESIGNER-1CLIC.bat (le repli) :
 * l'exe trouve Python 3.8+ (py -3, puis python), lance la GUI tkinter, et
 * nomme le geste si Python manque. LE MOTEUR PORTE TOUT LE POIDS DU GESTE —
 * l'exe n'est que la porte.
 *
 * Compilé au bac : zig cc 0.17.1, cible x86_64-windows-gnu (PE32+ console).
 * La logique reprend le .bat pas à pas ; le .bat demeure le repli éprouvé.
 * (le patron v200 de la cérémonie d'ère — la même porte, le geste autre)
 * ==========================================================================*/

#include <windows.h>
#include <stdio.h>

static wchar_t rep_exe[MAX_PATH + 2];

/* Exécute une ligne de commande ; renvoie le code de sortie, -1 si non
 * lançable. silence=1 : la sortie de l'enfant va vers NUL (le « >nul 2>&1 »
 * du .bat). Le répertoire de travail est le dossier de l'exe. */
static int executer(const wchar_t *ligne, int silence, int *lance)
{
    STARTUPINFOW si;
    PROCESS_INFORMATION pi;
    SECURITY_ATTRIBUTES sa;
    HANDLE h_nul = INVALID_HANDLE_VALUE;
    DWORD code = (DWORD)-1;

    *lance = 0;
    ZeroMemory(&si, sizeof(si));
    ZeroMemory(&pi, sizeof(pi));
    si.cb = sizeof(si);
    sa.nLength = sizeof(sa);
    sa.lpSecurityDescriptor = NULL;
    sa.bInheritHandle = TRUE;

    if (silence) {
        h_nul = CreateFileW(L"NUL", GENERIC_WRITE,
                            FILE_SHARE_WRITE | FILE_SHARE_READ,
                            &sa, OPEN_EXISTING, 0, NULL);
        if (h_nul != INVALID_HANDLE_VALUE) {
            si.dwFlags = STARTF_USESTDHANDLES;
            si.hStdOutput = h_nul;
            si.hStdError = h_nul;
            si.hStdInput = GetStdHandle(STD_INPUT_HANDLE);
        }
    }
    if (CreateProcessW(NULL, (LPWSTR)ligne, NULL, NULL, TRUE, 0,
                       NULL, rep_exe, &si, &pi)) {
        *lance = 1;
        WaitForSingleObject(pi.hProcess, INFINITE);
        GetExitCodeProcess(pi.hProcess, &code);
        CloseHandle(pi.hProcess);
        CloseHandle(pi.hThread);
    }
    if (h_nul != INVALID_HANDLE_VALUE)
        CloseHandle(h_nul);
    return (int)code;
}

/* Construit « <interpréteur> -c "import sys; sys.exit(...)" » sans printf
 * à formats ambigus : assemblage large octet par octet, sûr. */
static void faire_ligne_test(wchar_t *dst, size_t cap, const wchar_t *interp)
{
    static const wchar_t *test =
        L"-c \"import sys; sys.exit(0 if sys.version_info >= (3,8) else 5)\"";
    size_t i = 0;
    while (interp[i] && i + 1 < cap) { dst[i] = interp[i]; i++; }
    dst[i] = L'\0';
    /* concaténation contrôlée */
    for (size_t j = 0; test[j] && i + 1 < cap; j++, i++)
        dst[i] = test[j];
    dst[i] = L'\0';
}

int main(void)
{
    wchar_t chemin[MAX_PATH + 2];
    wchar_t ligne[512];
    const wchar_t *interp = NULL;
    DWORD n;
    int lance = 0, code = -1;
    DWORD i;

    /* le dossier de l'exe est le dossier du kit (le « cd /d "%~dp0" ») */
    n = GetModuleFileNameW(NULL, chemin, MAX_PATH);
    if (n == 0 || n >= MAX_PATH)
        return 3;
    for (i = n; i > 0; i--)
        if (chemin[i - 1] == L'\\' || chemin[i - 1] == L'/')
            break;
    if (i == 0)
        return 3;
    chemin[i] = L'\0';
    wcscpy(rep_exe, chemin);
    if (!SetCurrentDirectoryW(rep_exe))
        return 3;

    SetConsoleOutputCP(CP_UTF8);

    printf("[1/2] le Python du poste...\n");
    faire_ligne_test(ligne, 512, L"py -3");
    if (executer(ligne, 1, &lance) == 0 && lance)
        interp = L"py -3";
    if (interp == NULL) {
        faire_ligne_test(ligne, 512, L"python");
        if (executer(ligne, 1, &lance) == 0 && lance)
            interp = L"python";
    }
    if (interp == NULL) {
        printf("[ROUGE] Python 3.8+ introuvable. Installe-le depuis python.org\n");
        printf("        (coche bien \"Add python.exe to PATH\"), puis relance ce\n");
        printf("        fichier — ou RESIGNER-1CLIC.bat, le repli du kit.\n");
        system("pause");
        return 3;
    }

    printf("[2/2] le moteur s'ouvre (tkinter seul — le repli menu console)...\n");
    wcscpy(ligne, interp);
    wcscat(ligne, L" -X utf8 moteur_resignature_v110.py --gui");
    code = executer(ligne, 0, &lance);
    if (!lance)
        code = 3;
    if (code != 0)
        system("pause");          /* le « if errorlevel 1 pause » du .bat */
    return code;
}
