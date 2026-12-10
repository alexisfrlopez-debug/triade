/* ============================================================================
 * GESTE1-0CLIC.c — TRIADE — L'EXE 0 CLIC AUTONOME DU GESTE MACHINE (v100)
 * ============================================================================
 * LE RÔLE : LE GESTE 1 du kit atelier-w35p5murs D'UN SEUL geste — le maître
 * double-clique, TOUT LE RESTE EST AUTONOME : l'exe ouvre WSL au dossier du
 * kit et lance le moteur (moteur_geste1.py --auto) qui bâtit la chaîne en
 * espace utilisateur, court les DIX PAIRES puis la composition L1a, scelle
 * les preuves et pose le zip au dossier du kit. Aucun clic, aucune question,
 * aucun sudo pendant le run. Le .bat demeure LE REPLI ÉPROUVÉ (la logique
 * reprend GESTE1-0CLIC.bat pas à pas — le patron v200 de la cérémonie).
 *
 * Compilé au bac : zig cc 0.17.1, cible x86_64-windows-gnu (PE32+ console).
 * L'exe ne fut PAS exécuté au bac (pas de Windows au bac — la limitation
 * nommée du v200, reconduite) : la logique est celle du .bat, le .bat
 * demeure le repli.
 * ==========================================================================*/

#include <windows.h>
#include <stdio.h>

/* Exécute une ligne de commande ; renvoie le code de sortie, -1 si non
 * lançable. silence=1 : la sortie de l'enfant va vers NUL. Le répertoire
 * de travail est le dossier de l'exe. */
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
    if (CreateProcessW(NULL, (LPWSTR)ligne, NULL, NULL, TRUE,
                       0, NULL, NULL, &si, &pi)) {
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

/* la copie contrôlée de wcscpy/wcscat — assemblage sûr, pas de printf
 * aux formats ambigus (le patron v200). */
static void coller(wchar_t *dst, size_t cap, const wchar_t *src)
{
    size_t i = 0;
    while (dst[i]) i++;
    for (size_t j = 0; src[j] && i + 1 < cap; j++, i++)
        dst[i] = src[j];
    dst[i] = L'\0';
}

int main(void)
{
    wchar_t chemin[MAX_PATH + 2];
    wchar_t ligne[2048];
    DWORD n, i;
    int lance = 0, code = -1;

    /* le dossier de l'exe est le dossier du kit (le « cd /d "%~dp0" ») */
    n = GetModuleFileNameW(NULL, chemin, MAX_PATH);
    if (n == 0 || n >= MAX_PATH)
        return 3;
    for (i = n; i > 0; i--)
        if (chemin[i - 1] == L'\\' || chemin[i - 1] == L'/')
            break;
    if (i == 0)
        return 3;
    if (i > 1 && chemin[i - 2] != L':')       /* pas la racine C:\ */
        chemin[i - 1] = L'\0';                 /* l'antislash final ôté (wslpath) */
    else
        chemin[i] = L'\0';
    if (!SetCurrentDirectoryW(chemin))
        return 3;

    SetConsoleOutputCP(CP_UTF8);

    printf("[1/3] le WSL du poste (le geste exige WSL)\n");
    printf("================================================================================\n");
    printf("TRIADE — LE GESTE MACHINE 0 CLIC (v100)\n");
    printf("les DIX PAIRES CF3-v3e-paire-12..45 puis la composition L1a — la machine du maître\n");
    printf("================================================================================\n");

    /* la ligne : wsl.exe bash -lc "cd \"$(wslpath '<kit>')\" && python3 moteur_geste1.py --auto" */
    wcscpy(ligne, L"wsl.exe bash -lc \"cd \\\"$(wslpath '");
    coller(ligne, 2048, chemin);
    coller(ligne, 2048, L"')\\\" && python3 moteur_geste1.py --auto\"");

    code = executer(ligne, 0, &lance);
    if (!lance) {
        printf("[ROUGE] WSL introuvable. Installe-le au PowerShell administrateur :\n");
        printf("        wsl --install -d Ubuntu\n");
        printf("        puis redemarre, rouvre Ubuntu UNE FOIS, et relance cet exe\n");
        printf("        (ou GESTE1-0CLIC.bat, le repli eprouve du kit).\n");
        system("pause");
        return 3;
    }

    printf("\n[2/3] le dossier du kit s'ouvre (le zip des preuves y vit)\n");
    wcscpy(ligne, L"explorer .");
    executer(ligne, 1, &lance);

    printf("[3/3] le geste est clos. Le zip preuves-geste1-*.zip vit au dossier du kit :\n");
    printf("        Depose-le AU COFFRE /archive/test — le labo lira les pieces.\n");
    system("pause");
    return (code == 0) ? 0 : code;
}
