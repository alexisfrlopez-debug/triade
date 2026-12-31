/* ------------------------------------------------------------------
 * lancer-phase0.c - ZetaOS phase 0, lanceur Windows / Windows launcher
 * v1.2 - la pièce compilée du lanceur du kit de bac à sable WSL2.
 * Lance lancer-phase0.bat s'il est présent à côté d'elle, sinon
 * setup-wsl2-fedora.ps1 directement, avec -ExecutionPolicy Bypass.
 * ------------------------------------------------------------------
 * Compilée par / compiled with : zig cc -target x86_64-windows-gnu
 */

#include <windows.h>
#include <stdio.h>
#include <string.h>

static int run(const char *app, char *cmdline)
{
    STARTUPINFOA si;
    PROCESS_INFORMATION pi;
    ZeroMemory(&si, sizeof si);
    si.cb = sizeof si;
    ZeroMemory(&pi, sizeof pi);
    if (!CreateProcessA(app, cmdline, NULL, NULL, TRUE, 0, NULL, NULL, &si, &pi)) {
        fprintf(stderr, "[ERREUR/ERROR] CreateProcess a echoue / failed (%lu)\n",
                (unsigned long)GetLastError());
        return -1;
    }
    WaitForSingleObject(pi.hProcess, INFINITE);
    DWORD code = 0;
    GetExitCodeProcess(pi.hProcess, &code);
    CloseHandle(pi.hThread);
    CloseHandle(pi.hProcess);
    return (int)code;
}

int main(int argc, char **argv)
{
    char exe[MAX_PATH], dir[MAX_PATH], ps1[MAX_PATH], bat[MAX_PATH];
    char cmdline[3072];

    GetModuleFileNameA(NULL, exe, MAX_PATH);
    char *p = strrchr(exe, '\\');
    if (!p) {
        fprintf(stderr, "[ERREUR/ERROR] chemin introuvable / path not found\n");
        return 2;
    }
    *p = 0;
    strcpy(dir, exe);

    printf("ZetaOS PHASE 0 - LANCEUR / LAUNCHER v1.2\n\n");

    /* le .bat du menu, a cote du lanceur / the menu's .bat, beside it */
    snprintf(bat, sizeof bat, "%s\\lancer-phase0.bat", dir);
    if (GetFileAttributesA(bat) != INVALID_FILE_ATTRIBUTES) {
        snprintf(cmdline, sizeof cmdline, "cmd.exe /d /c \"\"%s\"\"", bat);
        int rc = run("cmd.exe", cmdline);
        printf("\n[TERMINE/DONE] Code retour / return code: %d\n", rc);
        return rc;
    }

    /* sinon, le script d'import, ici ou au parent (arbre du depot)
       otherwise, the import script, here or in the parent (repo tree) */
    snprintf(ps1, sizeof ps1, "%s\\setup-wsl2-fedora.ps1", dir);
    if (GetFileAttributesA(ps1) == INVALID_FILE_ATTRIBUTES) {
        snprintf(ps1, sizeof ps1, "%s\\..\\setup-wsl2-fedora.ps1", dir);
    }
    if (GetFileAttributesA(ps1) != INVALID_FILE_ATTRIBUTES) {
        snprintf(cmdline, sizeof cmdline,
                 "powershell.exe -NoProfile -ExecutionPolicy Bypass -File \"%s\"", ps1);
        for (int i = 1; i < argc; i++) {
            size_t n = strlen(cmdline);
            snprintf(cmdline + n, sizeof cmdline - n, " \"%s\"", argv[i]);
        }
        int rc = run("powershell.exe", cmdline);
        printf("\n[TERMINE/DONE] Code retour / return code: %d\n", rc);
        fflush(stdout);
        system("cmd.exe /d /c pause"); /* garder la fenetre ouverte / keep open */
        return rc;
    }

    fprintf(stderr,
            "[ERREUR/ERROR] ni lancer-phase0.bat ni setup-wsl2-fedora.ps1\n"
            "introuvables a cote du lanceur / not found beside the launcher:\n%s\n",
            dir);
    system("cmd.exe /d /c pause");
    return 2;
}
