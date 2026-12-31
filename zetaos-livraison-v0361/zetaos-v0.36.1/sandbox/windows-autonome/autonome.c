/* ------------------------------------------------------------------
 * autonome.c - ZetaOS phase 0 : la piece autonome / the autonomous piece
 * v1.3 - zero clic : lance la GUI (Zeta plein ecran sous WSLg), genere
 *        les rapports (HCL double face, crible des dix jeux) et les
 *        consigne au dossier Drive dedie /ZetaOS/rapports par la
 *        passerelle (passerelle.txt a cote de l'exe).
 *
 *        zero click: launches the GUI (Zeta full-screen under WSLg),
 *        generates the reports (two-sided HCL, ten-games screening)
 *        and consigns them to the dedicated /ZetaOS/rapports Drive
 *        folder through the gateway (passerelle.txt beside the exe).
 *
 * Autosuffisante / self-contained : les neuf scripts du kit v1.4 sont
 * embarques et deployes a chaque execution - rien a installer, aucune
 * dependance hors Windows 10/11 (wsl.exe, powershell.exe, WinHTTP).
 * The kit v1.4's nine scripts are embedded and deployed at every run -
 * nothing to install, no dependency beyond Windows 10/11.
 *
 * Compilee par / compiled with : zig cc -target x86_64-windows-gnu
 * (meme chaine que le lanceur v1.2 / same toolchain as the v1.2 launcher)
 *
 * Scripts embarques en ASCII pur (.ps1, regle du projet) ; sortie
 * console en ASCII ; fichiers de scripts recopies octet pour octet.
 * Neutral project tooling - aucune cle n'est affichee, aucune n'est
 * commitee : la passerelle se lit dans passerelle.txt a cote de l'exe.
 * v1.1 : la cle PAR DEFAUT (pour --passerelle) vient de .cle-passerelle.txt
 * au moment de la construction (cle-defaut.h genere), jamais du depot ;
 * le code de la passerelle (passerelle-drive.gs) est embarque aussi,
 * pose a cote de l'exe par --installer-passerelle.
 * v1.1: the DEFAULT key (for --passerelle) comes from .cle-passerelle.txt
 * at build time (generated cle-defaut.h), never from the repository; the
 * gateway's code (passerelle-drive.gs) is embedded too, laid beside the
 * exe by --installer-passerelle.
 * v1.2 : la reponse d'Apps Script se lit en GET a l'URL du 302 - le POST
 *        atteint /exec et execute, puis l'URL de redirection ne sert la
 *        reponse qu'au GET ; v1.1 y re-POSTait le corps et lisait 405
 *        (la consignation reussissait, le verdict seul etait faux).
 * v1.2: Apps Script's answer is read with a GET at the 302's URL - the
 *        POST reaches /exec and runs; the redirect URL then serves the
 *        answer to a GET only; v1.1 re-POSTed the body there and read
 *        405 (the consignment succeeded, only the verdict was wrong).
 * v1.3 : le kit embarque passe au v1.4 - le maillon umu [4/8] du bootstrap
 *        pose le paquet officiel de la sortie publiee (RPM Fedora, empreinte
 *        sha256, dnf), la construction source restant le repli ; la v1.2
 *        embarquait encore le bootstrap v1.2 (pipx) et tombait a chaque
 *        passe au "No matching distribution found for umu-launcher".
 * v1.3: the embedded kit moves to v1.4 - the bootstrap's umu link [4/8]
 *        lays the published release's official package (Fedora RPM, sha256
 *        fingerprint, dnf), the source build remaining the fallback; v1.2
 *        still embedded the v1.2 bootstrap (pipx) and fell at every run on
 *        "No matching distribution found for umu-launcher".
 * v1.4 : le kit complet, zero manipulation de fichiers - decision de la
 *        direction du projet (29/12/2026) apres une journee perdue a poser
 *        des fichiers a la main : (1) token_git.txt pose a cote de l'exe est
 *        recopie puis pose dans la distro (/root/.zetaos, root, mode 600)
 *        avant l'etape Zeta - le depot Zeta est prive ; (2) un sandbox.env
 *        par defaut est embarque (adresse du depot Zeta reglee, aucun
 *        secret), le fichier pose a cote de l'exe restant prefere ; (3) un
 *        passerelle.txt deja present dans un kit precedent (Downloads,
 *        Bureau, Documents) est repris automatiquement quand l'exe n'en a
 *        pas ; (4) la synthese consignee dit la consignation en cours au
 *        lieu d'une ligne vide, la synthese locale etant reecrite apres.
 * v1.4: the all-in-one kit, zero file handling - the project leadership's
 *        decision (29/12/2026) after a day lost laying files by hand: (1) a
 *        token_git.txt beside the exe is copied then laid inside the distro
 *        (/root/.zetaos, root, mode 600) before the Zeta step - the Zeta
 *        repository is private; (2) a default sandbox.env is embedded (the
 *        Zeta repository's address set, no secret), a file laid beside the
 *        exe remaining preferred; (3) a passerelle.txt already present in a
 *        previous kit (Downloads, Desktop, Documents) is reused automatically
 *        when the exe has none; (4) the consigned summary tells the
 *        consignment in progress instead of an empty line, the local summary
 *        being rewritten afterwards.
 * v1.5 : le correctif awk - la premiere passe du kit complet s'arreta a
 *        "install-zeta-latest.sh: line 32: awk: command not found" : l'image
 *        WSL minimale de Fedora ne porte aucun awk, et le bootstrap n'en
 *        posait pas. Le kit n'exige plus awk (cut de coreutils tient le
 *        role), chaque script nomme ses commandes manquantes au prevol, le
 *        bootstrap pose gawk/file/systemd-container, et le critere de
 *        bootstrap complet les exige - la distro existante les recevra a
 *        la prochaine passe.
 * v1.5: the awk fix - the all-in-one kit's first run stopped at
 *        "install-zeta-latest.sh: line 32: awk: command not found": the
 *        minimal Fedora WSL image carries no awk, and the bootstrap never
 *        laid one. The kit no longer requires awk (coreutils' cut takes
 *        the role), every script names its missing commands at a preflight,
 *        the bootstrap lays gawk/file/systemd-container, and the
 *        complete-bootstrap criterion requires them - the existing distro
 *        will receive them at the next run.
 * v1.6 : la GUI reparee et prouvee - la premiere passe du kit v1.5 installa
 *        Zeta (l'awk repare) mais la GUI mourut en silence : l'enveloppe
 *        zeta-shell placait ses drapeaux APRES le separateur -- (Chromium
 *        ne les lit jamais) et la branche Wayland laissait DISPLAY vide -
 *        l'electron X11 mourrait a "Missing X server or $DISPLAY" (l'erreur
 *        reproduite ici sur le binaire Linux officiel). Le kit v1.6 installe
 *        l'AppImage Linux OFFICIEL de la sortie (empreinte sha256 verifiee),
 *        regle DISPLAY et WAYLAND_DISPLAY ensemble, place les drapeaux
 *        AVANT l'application - et la piece verifie que l'unite survit,
 *        consignant le journal de l'unite au journal d'execution.
 * v1.6: the GUI repaired and proven - kit v1.5's first run installed Zeta
 *        (awk fixed) but the GUI died silently: the zeta-shell wrapper placed
 *        its switches AFTER the -- separator (Chromium never reads them) and
 *        the Wayland branch left DISPLAY unset - the X11 electron died at
 *        "Missing X server or $DISPLAY" (the error reproduced here on the
 *        official Linux binary). Kit v1.6 installs the release's OFFICIAL
 *        Linux AppImage (sha256 fingerprint verified), sets DISPLAY and
 *        WAYLAND_DISPLAY together, places the switches BEFORE the application
 *        - and the piece verifies that the unit survives, consigning the
 *        unit's journal to the execution log.
 * v1.7 : la version Linux nommee - la passe 20261228-184919 installa bien
 *        l'AppImage Linux v2.25.0 (sha256 verifie) mais la GUI mourut a
 *        "cd: /opt/zeta/app: Permission denied" : l'arbre extrait de
 *        l'AppImage appartient a root en mode 700, l'utilisateur de session
 *        ne pouvait pas y entrer. Le depot Zeta tient desormais des branches
 *        par plateforme (windows, linux, android) et un versionnage par
 *        plateforme (windows-vX.Y.Z, linux-vX.Y.Z, android-vX.Y.Z) ; le kit
 *        resout l'etiquette de SA plateforme (ZETA_PLATFORM, linux par
 *        defaut) et la release qui la porte ; l'arbre extrait est rendu
 *        traversable (chown + chmod a+rX) et l'enveloppe exporte HOME
 *        (l'ancienne voie npm mourrait a "Failed to get 'userData' path").
 * v1.7: the named Linux version - run 20261228-184919 did install the
 *        v2.25.0 Linux AppImage (sha256 verified) but the GUI died at
 *        "cd: /opt/zeta/app: Permission denied": the AppImage's extracted
 *        tree belongs to root at mode 700, the session user could not enter
 *        it. The Zeta repository now carries per-platform branches (windows,
 *        linux, android) and per-platform versioning (windows-vX.Y.Z,
 *        linux-vX.Y.Z, android-vX.Y.Z); the kit resolves ITS platform's tag
 *        (ZETA_PLATFORM, linux by default) and the release carrying it; the
 *        extracted tree is made traversable (chown + chmod a+rX) and the
 *        wrapper exports HOME (the old npm route died at "Failed to get
 *        'userData' path").
 * v1.8 : l'echelle de lancement - la passe 20261228-192408 vit l'electron
 *        mourir a SIGTRAP en 400 ms, sans un mot (un ecart que l'atelier,
 *        sans WSL, ne reproduit pas : ses essais Xvfb vivent). L'enveloppe
 *        essaye chaque mode A VOIX HAUTE dans le journal de l'unite - X11
 *        eprouve d'abord, --no-sandbox ensuite, --disable-gpu enfin - le
 *        premier qui survit quinze secondes reste, chaque mort nomme son
 *        code : les morts anonymes sont finies.
 * v1.8: the launching ladder - run 20261228-192408 saw the electron die at
 *        SIGTRAP within 400 ms, without a word (a gap the workshop, without
 *        WSL, does not reproduce: its Xvfb trials live). The wrapper tries
 *        every mode OUT LOUD in the unit's journal - proven X11 first,
 *        --no-sandbox next, --disable-gpu last - the first surviving fifteen
 *        seconds stays, every death names its code: anonymous deaths are over.
 * v1.9 : la cause trouvée — le kit v1.8 n'est jamais arrivé sur la machine de
 *        référence. Les passes 195659, 214118 et 214408 le disent : l'installateur
 *        s'arrêtait à « pathspec 'v2.26.0' did not match » — la branche de mise à
 *        jour ne cherchait jamais l'étiquette de la plateforme (linux-vX.Y.Z) —
 *        avant l'AppImage et avant l'enveloppe ; le bilan, lui, disait « Zeta
 *        v2.25.0 » sans un mot d'échec. La machine n'a donc jamais reçu l'échelle
 *        du v1.8 : l'enveloppe v1.7, qui mourait, est celle qui tournait encore.
 *        L'installateur cherche l'étiquette de la plateforme d'abord, nomme
 *        chacun de ses arrêts (ligne et code), et la pièce consigne l'échec de
 *        la mise à jour au lieu de le taire. L'enveloppe devient une échelle
 *        ciblée : X11 d'abord (la voie éprouvée sous WSLg — la machine n'a
 *        jamais essayé autre chose que Wayland), puis --disable-gpu, --no-sandbox,
 *        --ui-toolkit=fallback, Wayland en dernier recours ; à chaque mort, la
 *        preuve se consigne : les dernières lignes de l'application, la trace
 *        verbose de Chromium, les derniers appels système (strace). La pièce
 *        attend le verdict de l'échelle (jusqu'à sept minutes) au lieu de
 *        douze secondes fixes. strace, les polices et le curseur entrent au
 *        bootstrap ; le bit setuid de chrome-sandbox se pose après tout chown.
 * v1.9: the cause found — kit v1.8 never reached the reference machine. Runs
 *        195659, 214118 and 214408 say it: the installer stopped at "pathspec
 *        'v2.26.0' did not match" — the update branch never looked for the
 *        platform tag (linux-vX.Y.Z) — before the AppImage and before the
 *        wrapper; the summary, for its part, said "Zeta v2.25.0" without one
 *        word of failure. The machine thus never received the v1.8 ladder: the
 *        v1.7 wrapper, the dying one, was still the one running. The installer
 *        looks for the platform tag first, names each of its stops (line and
 *        code), and the piece consigns the update's failure instead of
 *        silencing it. The wrapper becomes a targeted ladder: X11 first (the
 *        route proven under WSLg — the machine never tried anything but
 *        Wayland), then --disable-gpu, --no-sandbox, --ui-toolkit=fallback,
 *        Wayland as a last resort; at every death the evidence is consigned:
 *        the application's last lines, Chromium's verbose trail, the last
 *        syscalls (strace). The piece waits for the ladder's verdict (up to
 *        seven minutes) instead of twelve fixed seconds. strace, the fonts and
 *        the cursor enter the bootstrap; chrome-sandbox's setuid bit is set
 *        after any chown.
 * v1.10: .config given back - runs 20261228-235858 and 20261229-003410 (v1.9)
 *        brought the proof: every ladder mode died at mkdir("~/.config/Zeta")
 *        = EACCES, then SIGTRAP. The installer, running as root, created
 *        .config through its mkdir -p and gave only .config/systemd to the
 *        session user - .config stayed root's, 0755, and the browser could
 *        not create its data directory (reproduced on the official AppImage:
 *        not writable -> dead within 1 s, signal 5; writable -> alive).
 *        The installer now gives the unit's tree to the session user down
 *        to .config itself, at EVERY pass (the already laid distro is
 *        repaired at the next one), and verifies it; the wrapper's preflight
 *        names the death before any attempt should it ever come back.
 * v1.10: .config rendu - les passes 20261228-235858 et 20261229-003410 (v1.9)
 *        ont apporté la preuve : tous les modes de l'échelle mouraient à
 *        mkdir("~/.config/Zeta") = EACCES, puis SIGTRAP. L'installateur, en
 *        root, créait .config par son mkdir -p et ne donnait que
 *        .config/systemd à l'utilisateur de session - .config restait à root,
 *        0755, et le navigateur ne pouvait pas créer son dossier de données
 *        (reproduit sur l'AppImage officiel : non inscriptible -> morte en 1 s,
 *        signal 5 ; inscriptible -> vivante). L'installateur donne désormais
 *        l'arbre de l'unité à l'utilisateur de session jusqu'à .config
 *        lui-même, à CHAQUE passe (la distro déjà posée est réparée à la
 *        suivante), et le vérifie ; le prévol de l'enveloppe nomme la mort
 *        avant tout essai si elle revenait.
 * v1.11: the keeper - run 20261229-011332 (v1.10) saw the GUI ALIVE (x11),
 *        then closed: WSL shuts a distro down fifteen seconds after its last
 *        wsl.exe session ends (instanceIdleTimeout, 15,000 ms by default),
 *        systemd services included - the piece ended its chain, closed its
 *        console, and the unit died with the distro. A hidden, detached
 *        wsl.exe now keeps the distro awake while the unit lives (active or
 *        restarting) and steps aside as soon as it stops: closing Zeta turns
 *        the desktop off. The wrapper writes a durable closure trace (code,
 *        last lines) in the home directory; the next run consigns it before
 *        relaunching, with the unit's last lines at the previous boot.
 * v1.11: le veilleur - la passe 20261229-011332 (v1.10) vit la GUI VIVANTE
 *        (x11), puis refermee : WSL eteint une distro quinze secondes apres la
 *        fin de sa derniere session wsl.exe (instanceIdleTimeout, 15 000 ms
 *        par defaut), services systemd compris - la piece finissait sa chaine,
 *        fermait sa console, et l'unite mourait avec la distro. Un wsl.exe
 *        cache, detache, tient desormais la distro eveillee tant que l'unite
 *        vit (active ou en redemarrage) et s'efface des qu'elle s'arrete :
 *        fermer Zeta eteint le bureau. L'enveloppe ecrit une trace durable de
 *        fermeture (code, dernieres lignes) au domicile ; la passe suivante la
 *        consigne avant de relancer, avec les dernieres lignes de l'unite au
 *        demarrage precedent.
 * ------------------------------------------------------------------
 */

#include <windows.h>
#include <winhttp.h>
#include <shlobj.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <direct.h>
#include <sys/stat.h>
#include <ctype.h>
#include <shellapi.h> /* ShellExecuteA : ouvrir script.google.com / open script.google.com */

#include "resources.h"  /* genere par construire.sh / generated by construire.sh */
#include "cle-defaut.h" /* idem : CLE_DEFAUT, vide si la cle est absente / same, empty if the key is absent */

#define VERSION_PIECE   "1.11"
#define DISTRO          "ZetaOS-P0"
#define DOSSIER_KIT_TMP "ZetaOS-P0-autonome"
#define LIEN_RAPPORTS   "https://drive.google.com/drive/folders/1tyZXfm8oVzJ9KRlXrfo5ecZx86bSmtaS"
#define CAP_OCTETS      (4UL * 1024UL * 1024UL) /* taille max consignee / max consigned size */

/* sandbox.env par defaut embarque : l'adresse du depot Zeta est reglee (decision
   de la direction du projet, 29/12/2026), aucun secret n'y figure ; le fichier
   sandbox.env pose a cote de l'exe, s'il existe, reste prefere.
   embedded default sandbox.env: the Zeta repository's address is set (the project
   leadership's decision, 29/12/2026), no secret in it; a sandbox.env laid beside
   the exe, if any, remains preferred. */
static const char SANDBOX_ENV_DEFAUT[] =
    "# sandbox.env - defaut embarque de la piece autonome v1.4 / embedded default of the v1.4 autonomous piece\n"
    "# Le fichier sandbox.env pose a cote de l'exe, s'il existe, est prefere.\n"
    "# A sandbox.env laid beside the exe, if any, is preferred.\n"
    "ZETA_REPO_URL=https://github.com/alexisfrlopez-debug/zeta\n"
    "ZETA_PLATFORM=linux\n"
    "ZETA_INSTALL_DIR=/opt/zeta\n"
    "TRIADE_REPO_URL=\n"
    "TRIADE_INSTALL_DIR=/opt/triade\n"
    "ZETA_TOKEN_FILE=~/.zetaos/token_git.txt\n"
    "STEAM_LIBRARY_W=\"/mnt/c/Program Files (x86)/Steam/steamapps/common\"\n"
    "OBSERVE_SECONDS=300\n"
    "FEDORA_RELEASE=44\n";

/* ---- etat global de la chaine / chain state ---- */
static char g_exe_dir[MAX_PATH]      = "";
static char g_kit_dir[MAX_PATH * 2]  = "";
static char g_rapports[MAX_PATH * 2] = "";
static char g_rapports_wsl[2048]     = "";
static char g_stamp[32]              = "";
static char g_zeta_version[128]      = "";
static char g_note_distro[256]       = "";
static char g_note_zeta[512]         = "";
static char g_note_gui[512]          = "";
static char g_note_hcl[256]          = "";
static char g_note_crible[256]       = "";
static char g_note_consign[512]      = "";
static char g_url_passerelle[512]    = "";
static char g_cle_passerelle[128]    = "";
static int  g_sans_crible = 0;
static int  g_sans_gui    = 0;
static int  g_env_present = 0;
static int  g_env_defaut  = 0;        /* sandbox.env embarque par defaut / default embedded sandbox.env */
static int  g_token_present = 0;      /* token_git.txt a cote de l'exe / token_git.txt beside the exe */
static char g_passerelle_src[MAX_PATH * 2] = ""; /* d'ou vient la configuration / where the configuration comes from */
static FILE *g_journal    = NULL;

/* ==================================================================
 * journal bilingue / bilingual log (console + fichier / file)
 * ================================================================== */
static void xlog(const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    vfprintf(stdout, fmt, ap);
    va_end(ap);
    fflush(stdout);
    if (g_journal) {
        va_start(ap, fmt);
        vfprintf(g_journal, fmt, ap);
        va_end(ap);
        fflush(g_journal);
    }
}

/* ==================================================================
 * utilitaires / helpers
 * ================================================================== */
static void mkdirs(const char *path)
{
    char tmp[MAX_PATH * 2];
    size_t i, n = strlen(path);
    if (n == 0 || n >= sizeof tmp) return;
    memcpy(tmp, path, n + 1);
    for (i = 0; i < n; i++) {
        if (tmp[i] == '\\' || tmp[i] == '/') {
            char c = tmp[i];
            tmp[i] = 0;
            if (i > 2) _mkdir(tmp);
            tmp[i] = c;
        }
    }
    _mkdir(tmp);
}

static int lire_fichier(const char *path, char **buf, unsigned long *len)
{
    FILE *f = fopen(path, "rb");
    long sz;
    if (!f) return 0;
    fseek(f, 0, SEEK_END);
    sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (sz < 0) { fclose(f); return 0; }
    *buf = (char *)malloc((size_t)sz + 1);
    if (!*buf) { fclose(f); return 0; }
    if (sz > 0 && fread(*buf, 1, (size_t)sz, f) != (size_t)sz) {
        free(*buf); fclose(f); return 0;
    }
    (*buf)[sz] = 0;
    *len = (unsigned long)sz;
    fclose(f);
    return 1;
}

static void chomp(char *s)
{
    size_t n = strlen(s);
    while (n > 0 && (s[n-1] == '\n' || s[n-1] == '\r' || s[n-1] == ' ' || s[n-1] == '\t'))
        s[--n] = 0;
    size_t i = 0;
    while (s[i] == ' ' || s[i] == '\t') i++;
    if (i > 0) memmove(s, s + i, strlen(s + i) + 1);
}

/* C:\A\B -> /mnt/c/A/B (null-terminate dans out) */
static int chemin_windows_vers_wsl(const char *win, char *out, size_t outsz)
{
    size_t i = 0, j = 0;
    if (!win || (win[0] == 0 || win[1] != ':' || (win[2] != '\\' && win[2] != '/')))
        return 0;
    if (snprintf(out, outsz, "/mnt/%c", (char)tolower((unsigned char)win[0])) >= (int)outsz)
        return 0;
    j = strlen(out);
    for (i = 2; win[i] && j + 2 < outsz; i++) {
        if (win[i] == '\\') out[j++] = '/';
        else out[j++] = win[i];
    }
    out[j] = 0;
    return 1;
}

/* ==================================================================
 * execution avec relais / run with output relay
 * ================================================================== */
static int run_capture(const char *cmdline, char *out, size_t outsz)
{
    SECURITY_ATTRIBUTES sa;
    HANDLE rd = NULL, wr = NULL;
    STARTUPINFOA si;
    PROCESS_INFORMATION pi;
    char cmd[4096], tmp[4096];
    DWORD n = 0, kept;
    unsigned long outlen = 0;
    DWORD code = (DWORD)-1;

    if (out) out[0] = 0;
    sa.nLength = sizeof sa; sa.bInheritHandle = TRUE; sa.lpSecurityDescriptor = NULL;
    if (!CreatePipe(&rd, &wr, &sa, 0)) return -1;
    SetHandleInformation(rd, HANDLE_FLAG_INHERIT, 0);

    ZeroMemory(&si, sizeof si);
    si.cb = sizeof si;
    si.dwFlags = STARTF_USESTDHANDLES;
    si.hStdOutput = wr;
    si.hStdError = wr;
    si.hStdInput = GetStdHandle(STD_INPUT_HANDLE);

    strncpy(cmd, cmdline, sizeof cmd - 1);
    cmd[sizeof cmd - 1] = 0;
    if (!CreateProcessA(NULL, cmd, NULL, NULL, TRUE, CREATE_NO_WINDOW, NULL, NULL, &si, &pi)) {
        CloseHandle(rd); CloseHandle(wr);
        xlog("  [ERREUR/ERROR] CreateProcess a echoue / failed (%lu)\n", (unsigned long)GetLastError());
        return -1;
    }
    CloseHandle(wr);

    for (;;) {
        DWORD i;
        if (!ReadFile(rd, tmp, sizeof tmp, &n, NULL) || n == 0) break;
        kept = 0;
        for (i = 0; i < n; i++)
            if (tmp[i] != 0) tmp[kept++] = tmp[i]; /* wsl -l sort en UTF-16LE : les octets nuls sautent */
        fwrite(tmp, 1, kept, stdout);
        fflush(stdout);
        if (g_journal) { fwrite(tmp, 1, kept, g_journal); fflush(g_journal); }
        if (out && outlen + kept < outsz) {
            memcpy(out + outlen, tmp, (size_t)kept);
            outlen += kept;
            out[outlen] = 0;
        }
    }
    CloseHandle(rd);
    WaitForSingleObject(pi.hProcess, INFINITE);
    GetExitCodeProcess(pi.hProcess, &code);
    CloseHandle(pi.hThread);
    CloseHandle(pi.hProcess);
    return (int)code;
}

static int run_detache(const char *cmdline)
{
    STARTUPINFOA si;
    PROCESS_INFORMATION pi;
    char cmd[4096];
    ZeroMemory(&si, sizeof si);
    si.cb = sizeof si;
    strncpy(cmd, cmdline, sizeof cmd - 1);
    cmd[sizeof cmd - 1] = 0;
    if (!CreateProcessA(NULL, cmd, NULL, NULL, FALSE,
                        DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP, NULL, NULL, &si, &pi))
        return -1;
    CloseHandle(pi.hThread);
    CloseHandle(pi.hProcess);
    return 0;
}

/* ==================================================================
 * base64 (standard, sans retours a la ligne / no line breaks)
 * ================================================================== */
static size_t b64_enc(const unsigned char *in, size_t len, char *out)
{
    static const char t[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    size_t i, j = 0;
    for (i = 0; i + 2 < len; i += 3) {
        unsigned v = ((unsigned)in[i] << 16) | ((unsigned)in[i+1] << 8) | in[i+2];
        out[j++] = t[(v >> 18) & 63]; out[j++] = t[(v >> 12) & 63];
        out[j++] = t[(v >> 6) & 63];  out[j++] = t[v & 63];
    }
    if (i + 1 == len) {
        unsigned v = (unsigned)in[i] << 16;
        out[j++] = t[(v >> 18) & 63]; out[j++] = t[(v >> 12) & 63];
        out[j++] = '='; out[j++] = '=';
    } else if (i + 2 == len) {
        unsigned v = ((unsigned)in[i] << 16) | ((unsigned)in[i+1] << 8);
        out[j++] = t[(v >> 18) & 63]; out[j++] = t[(v >> 12) & 63];
        out[j++] = t[(v >> 6) & 63];  out[j++] = '=';
    }
    out[j] = 0;
    return j;
}

/* echappement JSON minimal pour noms de fichiers / minimal JSON escaping */
static void json_esc(const char *s, char *out, size_t outsz)
{
    size_t i, j = 0;
    for (i = 0; s[i] && j + 7 < outsz; i++) {
        unsigned char c = (unsigned char)s[i];
        if (c == '"' || c == '\\') { out[j++] = '\\'; out[j++] = (char)c; }
        else if (c < 0x20) { j += (size_t)snprintf(out + j, outsz - j, "\\u%04x", c); }
        else out[j++] = (char)c;
    }
    out[j] = 0;
}

/* ==================================================================
 * WinHTTP : POST JSON, puis la reponse lue en GET apres le 302
 * (script.google.com repond 302 vers script.googleusercontent.com :
 *  le POST atteint /exec et execute le script ; la reponse, elle,
 *  se lit en GET a l'URL de redirection - l'y re-POSTer vaut 405.
 *  Le fil reel eprouve a la v1.2 : POST /exec -> 302 -> GET echo
 *  -> 200. La politique automatique de WinHTTP transformerait le
 *  POST en GET et perdrait le corps : le premier envoi se fait donc
 *  a la main, le corps a bord ; les sauts suivants sont des GET.)
 *
 * WinHTTP: POST JSON, then the answer read with a GET after the 302
 * (script.google.com answers a 302 toward script.googleusercontent.com:
 *  the POST reaches /exec and runs the script; the answer itself is
 *  read with a GET at the redirect URL - re-POSTing there earns a
 *  405. The live wire proven at v1.2: POST /exec -> 302 -> GET echo
 *  -> 200. WinHTTP's automatic policy would turn the POST into a GET
 *  and drop the body: the first send is therefore made by hand, the
 *  body aboard; the following hops are GETs.)
 * Note : l'API WinHTTP ne parle qu'en caracteres larges.
 * Note: the WinHTTP API speaks wide characters only.
 * ================================================================== */
static int http_post_json(const char *url, const char *body,
                          char *resp, size_t resp_sz, int *http_code)
{
    HINTERNET ses = NULL, con = NULL, req = NULL;
    URL_COMPONENTSW uc;
    wchar_t wurl[2048], whost[512], wpath[2048], wloc[2048];
    char buf[8192];
    DWORD n, sz, status = 0, pol, prot;
    int hop, res = -1, envoie = 1; /* 1 : le POST initial ; 0 : le saut se lit en GET / the initial POST; the hop is read with a GET */
    size_t got = 0;

    if (resp) resp[0] = 0;
    if (http_code) *http_code = 0;
    MultiByteToWideChar(CP_ACP, 0, url, -1, wurl, 2048);
    wurl[2047] = 0;

    ses = WinHttpOpen(L"ZetaOS-P0-autonome/1.0", WINHTTP_ACCESS_TYPE_DEFAULT_PROXY,
                      WINHTTP_NO_PROXY_NAME, WINHTTP_NO_PROXY_BYPASS, 0);
    if (!ses) return -1;

    for (hop = 0; hop < 5; hop++) {
        ZeroMemory(&uc, sizeof uc);
        uc.dwStructSize = sizeof uc;
        uc.lpszHostName = whost; uc.dwHostNameLength = 512;
        uc.lpszUrlPath = wpath;  uc.dwUrlPathLength = 2048;
        if (!WinHttpCrackUrl(wurl, 0, 0, &uc)) goto fin;

        con = WinHttpConnect(ses, whost, uc.nPort, 0);
        if (!con) goto fin;
        req = WinHttpOpenRequest(con, envoie ? L"POST" : L"GET", wpath[0] ? wpath : L"/",
                                 NULL, WINHTTP_NO_REFERER,
                                 WINHTTP_DEFAULT_ACCEPT_TYPES,
                                 (uc.nScheme == INTERNET_SCHEME_HTTPS) ? WINHTTP_FLAG_SECURE : 0);
        if (!req) goto fin;

        pol = WINHTTP_OPTION_REDIRECT_POLICY_NEVER; /* pas de suivi auto : le POST doit survivre / no auto-follow: the POST must survive */
        WinHttpSetOption(req, WINHTTP_OPTION_REDIRECT_POLICY, &pol, sizeof pol);
        prot = WINHTTP_FLAG_SECURE_PROTOCOL_TLS1_2;
        WinHttpSetOption(req, WINHTTP_OPTION_SECURE_PROTOCOLS, &prot, sizeof prot); /* defensif / defensive */

        if (envoie) {
            /* le corps ne voyage que sur ce premier envoi / the body travels on this first send only */
            if (!WinHttpSendRequest(req, L"Content-Type: application/json\r\n",
                                    (DWORD)-1, (LPVOID)body, (DWORD)strlen(body),
                                    (DWORD)strlen(body), 0))
                goto fin;
        } else {
            /* apres le 302, l'echo ne sert la reponse qu'au GET / after the 302, the echo serves the answer to a GET only */
            if (!WinHttpSendRequest(req, WINHTTP_NO_ADDITIONAL_HEADERS, 0,
                                    WINHTTP_NO_REQUEST_DATA, 0, 0, 0))
                goto fin;
        }
        if (!WinHttpReceiveResponse(req, NULL)) goto fin;

        status = 0; sz = sizeof status;
        WinHttpQueryHeaders(req, WINHTTP_QUERY_STATUS_CODE | WINHTTP_QUERY_FLAG_NUMBER,
                            WINHTTP_HEADER_NAME_BY_INDEX, &status, &sz, WINHTTP_NO_HEADER_INDEX);

        if (status / 100 == 3) { /* suivi manuel / manual hop */
            sz = sizeof wloc;
            if (WinHttpQueryHeaders(req, WINHTTP_QUERY_LOCATION, WINHTTP_HEADER_NAME_BY_INDEX,
                                    wloc, &sz, WINHTTP_NO_HEADER_INDEX) && wloc[0]) {
                WinHttpCloseHandle(req); req = NULL;
                WinHttpCloseHandle(con); con = NULL;
                wcsncpy(wurl, wloc, 2047);
                wurl[2047] = 0;
                envoie = 0; /* la reponse se lit en GET / the answer is read with a GET */
                continue;
            }
            goto fin;
        }

        if (http_code) *http_code = (int)status;
        if (resp) {
            got = 0;
            while (got + 1 < resp_sz &&
                   WinHttpReadData(req, buf, (DWORD)(sizeof buf < resp_sz - got ? sizeof buf : resp_sz - got), &n) &&
                   n > 0) {
                memcpy(resp + got, buf, n);
                got += n;
            }
            resp[got] = 0;
        }
        res = (status == 200) ? 0 : -2;
        goto fin;
    }
fin:
    if (req) WinHttpCloseHandle(req);
    if (con) WinHttpCloseHandle(con);
    if (ses) WinHttpCloseHandle(ses);
    return res;
}

/* ==================================================================
 * depot du kit embarque / embedded kit deployment
 * ================================================================== */
static int deployer_kit(void)
{
    struct res_entree { const char *nom; const unsigned char *data; unsigned long len; };
    static const struct res_entree ents[] = {
        { "setup-wsl2-fedora.ps1",  RES_setup_wsl2_fedora_ps1,  RES_setup_wsl2_fedora_ps1_LEN  },
        { "bootstrap-sandbox.sh",  RES_bootstrap_sandbox_sh,   RES_bootstrap_sandbox_sh_LEN   },
        { "install-zeta-latest.sh",RES_install_zeta_latest_sh, RES_install_zeta_latest_sh_LEN },
        { "update-latest.sh",       RES_update_latest_sh,       RES_update_latest_sh_LEN       },
        { "games-screening.sh",     RES_games_screening_sh,    RES_games_screening_sh_LEN     },
        { "games-list.conf",        RES_games_list_conf,        RES_games_list_conf_LEN        },
        { "hcl-inventory.ps1",      RES_hcl_inventory_ps1,      RES_hcl_inventory_ps1_LEN      },
        { "hcl-inventory.sh",       RES_hcl_inventory_sh,        RES_hcl_inventory_sh_LEN       },
        { "sandbox.env.example",    RES_sandbox_env_example,    RES_sandbox_env_example_LEN    },
    };
    size_t i;
    mkdirs(g_kit_dir);
    for (i = 0; i < sizeof ents / sizeof ents[0]; i++) {
        char chemin[MAX_PATH * 2];
        FILE *f;
        snprintf(chemin, sizeof chemin, "%s\\%s", g_kit_dir, ents[i].nom);
        f = fopen(chemin, "wb");
        if (!f) { xlog("  [ERREUR/ERROR] ecriture / write: %s\n", chemin); return 0; }
        if (ents[i].len > 0) fwrite(ents[i].data, 1, ents[i].len, f);
        fclose(f);
    }
    /* sandbox.env de l'utilisateur, s'il est pose a cote de l'exe / user's sandbox.env beside the exe */
    {
        char src[MAX_PATH * 2], dst[MAX_PATH * 2];
        snprintf(src, sizeof src, "%s\\sandbox.env", g_exe_dir);
        snprintf(dst, sizeof dst, "%s\\sandbox.env", g_kit_dir);
        if (GetFileAttributesA(src) != INVALID_FILE_ATTRIBUTES) {
            if (!CopyFileA(src, dst, FALSE))
                xlog("  [NOTE] sandbox.env present mais copie refusee / present but copy refused\n");
            else {
                g_env_present = 1;
                xlog("  sandbox.env charge depuis le dossier de l'exe / loaded from the exe's folder\n");
            }
        }
        if (!g_env_present) {
            /* le defaut embarque : le depot Zeta est regle, rien n'est devine d'autre /
               the embedded default: the Zeta repository is set, nothing else is guessed */
            FILE *f = fopen(dst, "wb");
            if (f) {
                fwrite(SANDBOX_ENV_DEFAUT, 1, strlen(SANDBOX_ENV_DEFAUT), f);
                fclose(f);
                g_env_present = 1;
                g_env_defaut = 1;
                xlog("  sandbox.env : defaut embarque (depot Zeta regle) / embedded default (Zeta repository set)\n");
            } else
                xlog("  [ERREUR/ERROR] sandbox.env par defaut non ecrit / default sandbox.env not written\n");
        }
    }
    /* token_git.txt a cote de l'exe (depot prive) : recopie vers le kit, pose dans la
       distro a l'etape 2 ; aucune valeur n'est affichee.
       token_git.txt beside the exe (private repository): copied to the kit, laid inside
       the distro at step 2; no value is displayed. */
    {
        char src[MAX_PATH * 2], dst[MAX_PATH * 2];
        snprintf(src, sizeof src, "%s\\token_git.txt", g_exe_dir);
        snprintf(dst, sizeof dst, "%s\\token_git.txt", g_kit_dir);
        g_token_present = 0;
        if (GetFileAttributesA(src) != INVALID_FILE_ATTRIBUTES) {
            if (!CopyFileA(src, dst, FALSE))
                xlog("  [NOTE] token_git.txt present mais copie refusee / present but copy refused\n");
            else {
                g_token_present = 1;
                xlog("  jeton git : present a cote de l'exe, il sera pose dans la distro / git token: present beside the exe, it will be laid inside the distro\n");
            }
        } else
            xlog("  jeton git : absent a cote de l'exe (depot public seulement) / git token: absent beside the exe (public repository only)\n");
    }
    return 1;
}

/* ==================================================================
 * pre-vol / pre-flight
 * ================================================================== */
static int wsl_disponible(void)
{
    return run_capture("wsl.exe --version", NULL, 0) == 0;
}

static int distro_presente(void)
{
    static char sortie[8192];
    if (run_capture("wsl.exe -l -q", sortie, sizeof sortie) != 0) return 0;
    return strstr(sortie, DISTRO) != NULL;
}

static void redemarrer_distro(void)
{
    xlog("  redemarrage de la distro (systemd a la charge) / distro restart (systemd loading)...\n");
    run_capture("wsl.exe --terminate " DISTRO, NULL, 0);
    Sleep(8000);
    run_capture("wsl.exe -d " DISTRO " -- true", NULL, 0);
}

static int bootstrap_necessaire(void)
{
    char cmd[512];
    /* strace entre au critère (kit v1.9) : la distro déjà posée le reçoit à la passe suivante */
    /* strace enters the criterion (kit v1.9): the already laid distro receives it at the next run */
    snprintf(cmd, sizeof cmd,
        "wsl.exe -d " DISTRO " -- bash -c \"grep -q systemd /etc/wsl.conf 2>/dev/null && command -v umu-run >/dev/null"
        " && command -v file >/dev/null && command -v machinectl >/dev/null && command -v strace >/dev/null\"");
    return run_capture(cmd, NULL, 0) != 0;
}

/* ==================================================================
 * le jeton git dans la distro / the git token inside the distro
 * ================================================================== */
static void poser_jeton_distro(void)
{
    char cmd[MAX_PATH * 4], wslpath[2048];
    if (!g_token_present) return;
    if (!chemin_windows_vers_wsl(g_kit_dir, wslpath, sizeof wslpath)) {
        xlog("  [NOTE] jeton git : chemin du kit non convertible / kit path cannot be converted\n");
        return;
    }
    snprintf(cmd, sizeof cmd,
        "wsl.exe -d " DISTRO " -u root -- bash -c \"mkdir -p /root/.zetaos && cp '%s/token_git.txt' "
        "/root/.zetaos/token_git.txt && chmod 600 /root/.zetaos/token_git.txt && echo TOKEN_POSE\"",
        wslpath);
    if (run_capture(cmd, NULL, 0) == 0)
        xlog("  jeton git pose dans la distro / git token laid inside the distro (/root/.zetaos/token_git.txt)\n");
    else
        xlog("  [NOTE] jeton git non pose dans la distro - depot prive : l'installation de Zeta echouera / git token not laid inside the distro - private repository: Zeta's install will fail\n");
}

/* ==================================================================
 * les etapes / the steps
 * ================================================================== */
static void etape_installer(void)
{
    char cmd[MAX_PATH * 2];

    xlog("[ETAPE/STEP 2/7] Bac a sable absent : installation complete / sandbox missing: full install\n");
    xlog("  (image WSL officielle de Fedora 44, bootstrap, Zeta - les scripts du kit v1.4 embarques)\n");
    xlog("  (official Fedora 44 WSL image, bootstrap, Zeta - the embedded kit v1.4's scripts)\n");

    snprintf(cmd, sizeof cmd,
        "powershell.exe -NoProfile -ExecutionPolicy Bypass -File \"%s\\setup-wsl2-fedora.ps1\"", g_kit_dir);
    if (run_capture(cmd, NULL, 0) != 0 || !distro_presente()) {
        xlog("  [ECHEC/FAILURE] import du distro / distro import\n");
        strncpy(g_note_distro, "import echoue / import failed", sizeof g_note_distro - 1);
        return;
    }
    xlog("  distro importe / distro imported\n");

    snprintf(cmd, sizeof cmd, "wsl.exe -d " DISTRO " --cd \"%s\" -- bash bootstrap-sandbox.sh", g_kit_dir);
    run_capture(cmd, NULL, 0);
    redemarrer_distro();

    if (g_env_present && !g_token_present) {
        /* sans jeton a poser : l'installation se tente ici ; avec jeton, l'etape 3 la tente
           apres la pose / with no token to lay: the install is tried here; with a token,
           step 3 tries it after the laying */
        snprintf(cmd, sizeof cmd, "wsl.exe -d " DISTRO " --cd \"%s\" -- bash install-zeta-latest.sh", g_kit_dir);
        run_capture(cmd, NULL, 0);
    } else if (!g_env_present) {
        xlog("  [NOTE] sandbox.env absent : Zeta ne sera pas installe (posez-le a cote de l'exe)\n");
        xlog("         sandbox.env absent: Zeta will not be installed (place it beside the exe)\n");
    }
    strncpy(g_note_distro, "installee par l'autonome / installed by the autonomous piece",
            sizeof g_note_distro - 1);
}

static void etape_zeta(void)
{
    char cmd[MAX_PATH * 2];
    char sortie[512];
    int present, rc;

    snprintf(cmd, sizeof cmd, "wsl.exe -d " DISTRO " -- test -d /opt/zeta");
    present = (run_capture(cmd, NULL, 0) == 0);

    if (!present && g_env_present) {
        snprintf(cmd, sizeof cmd, "wsl.exe -d " DISTRO " --cd \"%s\" -- bash install-zeta-latest.sh", g_kit_dir);
        run_capture(cmd, NULL, 0);
        present = (run_capture("wsl.exe -d " DISTRO " -- test -d /opt/zeta", NULL, 0) == 0);
    }

    if (present && g_env_present) {
        xlog("  mise a jour vers les dernieres versions publiees / update to the latest published versions\n");
        snprintf(cmd, sizeof cmd, "wsl.exe -d " DISTRO " --cd \"%s\" -- bash update-latest.sh", g_kit_dir);
        rc = run_capture(cmd, NULL, 0);
        /* v1.9 : un échec de la mise à jour se dit au bilan — le kit v1.8 l'a tu trois fois */
        /* v1.9: an update failure is said in the summary — kit v1.8 silenced it three times */
        if (rc != 0) {
            xlog("  [ECHEC/FAILURE] la mise a jour de Zeta s'est arretee (code %d) — la ligne ERROR ci-dessus nomme la cause / the Zeta update stopped (code %d) — the ERROR line above names the cause\n", rc, rc);
            strncpy(g_note_zeta, "mise a jour en echec / update failed", sizeof g_note_zeta - 1);
        }
    } else if (present) {
        xlog("  [NOTE] sandbox.env absent : pas de mise a jour automatique / no automatic update\n");
    }

    if (present) {
        char version_lue[256];

        version_lue[0] = 0;
        run_capture("wsl.exe -d " DISTRO " -- cat /opt/zeta/.zetaos-version", version_lue, sizeof version_lue);
        chomp(version_lue);
        if (version_lue[0]) snprintf(g_zeta_version, sizeof g_zeta_version, "v%s", version_lue);
        else snprintf(g_zeta_version, sizeof g_zeta_version, "version non lue / version unread");
        if (strstr(g_note_zeta, "echec") || strstr(g_note_zeta, "failed")) {
            snprintf(sortie, sizeof sortie, "%s — Zeta reste a / Zeta stays at %s a / at /opt/zeta", g_note_zeta, g_zeta_version);
            strncpy(g_note_zeta, sortie, sizeof g_note_zeta - 1);
            g_note_zeta[sizeof g_note_zeta - 1] = 0;
        } else {
            snprintf(g_note_zeta, sizeof g_note_zeta, "Zeta %s a / at /opt/zeta", g_zeta_version);
        }
    } else {
        strncpy(g_note_zeta, "Zeta non installe / Zeta not installed", sizeof g_note_zeta - 1);
        xlog("  [NOTE] Zeta absent du bac a sable - la GUI restera fermee / Zeta absent - the GUI stays closed\n");
    }
}

static void verifier_unite_gui(void);

static void etape_gui(void)
{
    char cmd[MAX_PATH * 2];
    char sortie[1024];
    int rc;

    if (!strstr(g_note_zeta, "/opt/zeta")) {
        strncpy(g_note_gui, "non demarree : Zeta absent / not started: Zeta missing", sizeof g_note_gui - 1);
        return;
    }

    /* v1.11 : la fermeture precedente se consigne avant de relancer - la trace durable de
     * l'enveloppe (au domicile, elle survit a l'extinction de la distro) et les dernieres
     * lignes de l'unite au demarrage precedent : si la GUI s'est refermee, la passe le dit.
     * v1.11: the previous closure is consigned before relaunching - the wrapper's durable
     * trace (in the home directory, it survives the distro's shutdown) and the unit's
     * last lines at the previous boot: should the GUI have closed, the run says so. */
    run_capture("wsl.exe -d " DISTRO " -u zeta -- bash -c \"export XDG_RUNTIME_DIR=/run/user/$(id -u); "
                "if [ -f ~/.local/state/zeta-shell/derniere-fermeture.log ]; then echo '  -- fermeture precedente / previous closure --'; "
                "tail -n 22 ~/.local/state/zeta-shell/derniere-fermeture.log | cut -c1-220 | sed 's/^/  | /'; fi; "
                "journalctl --user -u zeta-shell -b -1 --no-pager -n 12 2>/dev/null | cut -c1-220 | sed 's/^/  | (boot precedent) /'\"",
                NULL, 0);

    /* l'unite systemd de l'utilisateur zeta (autostart plein ecran) / zeta's user systemd unit */
    snprintf(cmd, sizeof cmd,
        "wsl.exe -d " DISTRO " -u root -- machinectl shell zeta@.host /bin/bash -c \"systemctl --user start zeta-shell\"");
    rc = run_capture(cmd, sortie, sizeof sortie);
    if (rc == 0) {
        xlog("  unite zeta-shell demarree / zeta-shell unit started\n");
        verifier_unite_gui();
        return;
    }

    /* repli : lancement direct detached / fallback: direct detached launch */
    xlog("  machinectl a refuse (%d) - lancement direct / machinectl declined (%d) - direct launch\n", rc, rc);
    snprintf(cmd, sizeof cmd, "wsl.exe -d " DISTRO " -u zeta -- /usr/local/bin/zeta-shell");
    if (run_detache(cmd) == 0) {
        xlog("  zeta-shell lance directement (repli) / zeta-shell launched directly (fallback)\n");
        verifier_unite_gui();
    } else {
        strncpy(g_note_gui, "echec de lancement / launch failed", sizeof g_note_gui - 1);
    }
}

/* l'unite dit-elle vivante ? l'echelle rend son verdict au journal, la piece l'attend
   (jusqu'a sept minutes : chaque mode mort se relit sous strace avant de ceder la
   place), puis consigne ses lignes / does the unit live? the ladder gives its verdict
   to the journal, the piece waits for it (up to seven minutes: every dead mode is
   reread under strace before giving way), then consigns its lines */
static void verifier_unite_gui(void)
{
    char sortie[1024];
    int i, verdict = 0;

    for (i = 0; i < 84 && verdict == 0; i++) {
        Sleep(5000);
        sortie[0] = 0;
        run_capture("wsl.exe -d " DISTRO " -u zeta -- bash -c \"export XDG_RUNTIME_DIR=/run/user/$(id -u); journalctl --user -u zeta-shell -b 0 --no-pager -n 600 2>/dev/null | grep -F '[zeta-shell]' | grep -F -e VIVANTE -e 'TOUS LES MODES SONT MORTS' | tail -n 1\"",
                    sortie, sizeof sortie);
        chomp(sortie);
        if (strstr(sortie, "VIVANTE")) verdict = 1;
        else if (strstr(sortie, "TOUS LES MODES SONT MORTS")) verdict = -1;
    }
    if (verdict == 1) {
        strncpy(g_note_gui, "demarree : unite zeta-shell active (WSLg plein ecran) / started: zeta-shell unit active (full-screen WSLg)",
                sizeof g_note_gui - 1);
        xlog("  unite zeta-shell ACTIVE — la GUI vit / the GUI lives\n");
        /* v1.11 : le veilleur. WSL eteint une distro quinze secondes apres la fin de sa
         * derniere session wsl.exe (instanceIdleTimeout, 15 000 ms par defaut), services
         * systemd compris : la piece finit sa chaine, ferme sa console, et la GUI meurt
         * avec la distro (passe 20261229-011332 : VIVANTE, puis refermee). Un wsl.exe
         * cache, detache, tient la distro eveillee tant que l'unite vit (active ou en
         * redemarrage) et s'efface des qu'elle s'arrete : fermer Zeta eteint le bureau.
         * v1.11: the keeper. WSL shuts a distro down fifteen seconds after its last
         * wsl.exe session ends (instanceIdleTimeout, 15,000 ms by default), systemd
         * services included: the piece ends its chain, closes its console, and the GUI
         * dies with the distro (run 20261229-011332: ALIVE, then closed). A hidden,
         * detached wsl.exe keeps the distro awake while the unit lives (active or
         * restarting) and steps aside as soon as it stops: closing Zeta turns the
         * desktop off. */
        if (run_detache("wsl.exe -d " DISTRO " -u zeta -- bash -c \"export XDG_RUNTIME_DIR=/run/user/$(id -u); "
                        "while :; do s=$(systemctl --user show zeta-shell -p ActiveState --value 2>/dev/null); "
                        "case $s in active|activating|deactivating) ;; *) exit 0;; esac; sleep 5; done\"") == 0)
            xlog("  veilleur pose : la distro reste eveillee tant que l'unite vit / keeper laid: the distro stays awake while the unit lives\n");
        else
            xlog("  [NOTE] veilleur non pose (%lu) : WSL eteindra la distro 15 s apres la fermeture de cette fenetre / keeper not laid: WSL will shut the distro down 15 s after this window closes\n",
                 (unsigned long)GetLastError());
    } else if (verdict == -1) {
        strncpy(g_note_gui, "l'unite n'a pas survecu : tous les modes de l'echelle sont morts (la preuve de chaque mort est consignee dans journal-execution.log) / the unit did not survive: every ladder mode died (each death's evidence is consigned in journal-execution.log)",
                sizeof g_note_gui - 1);
        xlog("  unite zeta-shell : TOUS LES MODES SONT MORTS — la preuve se consigne / every ladder mode died — the evidence is consigned\n");
    } else {
        strncpy(g_note_gui, "l'unite n'a pas rendu de verdict en sept minutes (journal consigne) / the unit gave no verdict within seven minutes (journal consigned)",
                sizeof g_note_gui - 1);
        xlog("  unite zeta-shell : aucun verdict en sept minutes / no verdict within seven minutes\n");
    }
    run_capture("wsl.exe -d " DISTRO " -u zeta -- bash -c \"export XDG_RUNTIME_DIR=/run/user/$(id -u); journalctl --user -u zeta-shell -b 0 --no-pager -n 600 2>/dev/null | grep -F '[zeta-shell]' | tail -n 160\"", NULL, 0);
}

static void etape_hcl(void)
{
    char cmd[MAX_PATH * 3];
    int rc1 = 0, rc2 = 0;

    xlog("[ETAPE/STEP 5/7] Rapport HCL double face / two-sided HCL report\n");

    snprintf(cmd, sizeof cmd,
        "powershell.exe -NoProfile -ExecutionPolicy Bypass -File \"%s\\hcl-inventory.ps1\" -OutDir \"%s\"",
        g_kit_dir, g_rapports);
    rc1 = run_capture(cmd, NULL, 0);

    snprintf(cmd, sizeof cmd,
        "wsl.exe -d " DISTRO " --cd \"%s\" -- env \"OUT_MD=%s/rapport-hcl.md\" \"OUT_JSON=%s/rapport-hcl-linux.json\" bash hcl-inventory.sh \"%s/rapport-hcl-windows.json\"",
        g_kit_dir, g_rapports_wsl, g_rapports_wsl, g_rapports_wsl);
    rc2 = run_capture(cmd, NULL, 0);

    if (rc1 == 0 && rc2 == 0)
        strncpy(g_note_hcl, "ecrit / written (rapport-hcl.md)", sizeof g_note_hcl - 1);
    else
        snprintf(g_note_hcl, sizeof g_note_hcl, "partiel ou echoue / partial or failed (cote Windows %d, cote Linux %d)",
                 rc1, rc2);
}

static void etape_crible(void)
{
    char cmd[MAX_PATH * 3];
    int rc;

    xlog("[ETAPE/STEP 6/7] Crible des dix jeux / ten-games screening\n");
    xlog("  (observation de 300 s par jeu par defaut - ajustable dans sandbox.env, OBSERVE_SECONDS)\n");
    xlog("  (300 s observation per game by default - adjustable in sandbox.env, OBSERVE_SECONDS)\n");

    snprintf(cmd, sizeof cmd,
        "wsl.exe -d " DISTRO " --cd \"%s\" -- env \"REPORT=%s/rapport-crible.md\" \"LOG_DIR=%s/journaux\" bash games-screening.sh",
        g_kit_dir, g_rapports_wsl, g_rapports_wsl);
    rc = run_capture(cmd, NULL, 0);

    if (rc == 0)
        strncpy(g_note_crible, "ecrit / written (rapport-crible.md)", sizeof g_note_crible - 1);
    else
        snprintf(g_note_crible, sizeof g_note_crible, "echec (code %d) - voir journal / failed (code %d) - see log",
                 rc, rc);
}

/* ==================================================================
 * passerelle / gateway
 * ================================================================== */
/* lit un passerelle.txt (URL /exec en ligne 1, cle en ligne 2) ; dit s'il est valide -
   un modele a coller n'est pas une configuration.
   reads a passerelle.txt (/exec URL on line 1, key on line 2); tells whether it is
   valid - a template to fill is not a configuration. */
static int lire_passerelle(const char *chemin)
{
    char *buf = NULL, *l1, *l2;
    unsigned long len = 0;
    if (!lire_fichier(chemin, &buf, &len)) return 0;
    if (len >= 3 && (unsigned char)buf[0] == 0xEF && (unsigned char)buf[1] == 0xBB && (unsigned char)buf[2] == 0xBF)
        memmove(buf, buf + 3, len - 2); /* BOM UTF-8 du bloc-notes / notepad's UTF-8 BOM */
    l1 = buf;
    l2 = strchr(buf, '\n');
    if (l2) { *l2 = 0; l2++; } else l2 = (char *)"";
    chomp(l1); chomp(l2);
    if (strncmp(l1, "http", 4) != 0 || !strstr(l1, "/exec") || l2[0] == 0) { free(buf); return 0; }
    strncpy(g_url_passerelle, l1, sizeof g_url_passerelle - 1);
    strncpy(g_cle_passerelle, l2, sizeof g_cle_passerelle - 1);
    free(buf);
    snprintf(g_passerelle_src, sizeof g_passerelle_src, "%s", chemin);
    return 1;
}

/* cherche un passerelle.txt valide dans un dossier puis dans ses sous-dossiers ZetaOS*
   (y en cherchant aussi leur sous-dossier sandbox, la forme des kits precedents).
   searches a valid passerelle.txt in a folder then in its ZetaOS* subfolders (looking
   also in their sandbox subfolder, the earlier kits' shape). */
static int passerelle_dans_dossier(const char *dossier)
{
    char chemin[MAX_PATH * 2], motif[MAX_PATH * 2], sous[MAX_PATH * 2];
    WIN32_FIND_DATAA fd;
    HANDLE h;
    int trouve = 0;

    snprintf(chemin, sizeof chemin, "%s\\passerelle.txt", dossier);
    if (lire_passerelle(chemin)) return 1;

    snprintf(motif, sizeof motif, "%s\\ZetaOS*", dossier);
    h = FindFirstFileA(motif, &fd);
    if (h == INVALID_HANDLE_VALUE) return 0;
    do {
        if (!(fd.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY)) continue;
        snprintf(sous, sizeof sous, "%s\\%s", dossier, fd.cFileName);
        snprintf(chemin, sizeof chemin, "%s\\passerelle.txt", sous);
        if (lire_passerelle(chemin)) { trouve = 1; break; }
        snprintf(chemin, sizeof chemin, "%s\\sandbox\\passerelle.txt", sous);
        if (lire_passerelle(chemin)) { trouve = 1; break; }
    } while (FindNextFileA(h, &fd));
    FindClose(h);
    return trouve;
}

static void charger_passerelle(void)
{
    char chemin[MAX_PATH * 2], profil[MAX_PATH], cible[MAX_PATH * 2];
    static const char *sous_dossiers[] = { "Downloads", "Desktop", "Documents" };
    size_t i;

    snprintf(chemin, sizeof chemin, "%s\\passerelle.txt", g_exe_dir);
    if (lire_passerelle(chemin)) return;

    /* rien de valide a cote de l'exe : un kit precedent peut porter la configuration -
       elle est reprise (et recopiee a cote de l'exe pour la fois suivante).
       nothing valid beside the exe: an earlier kit may carry the configuration - it is
       reused (and copied beside the exe for the next time). */
    if (!GetEnvironmentVariableA("USERPROFILE", profil, sizeof profil)) return;
    for (i = 0; i < sizeof sous_dossiers / sizeof sous_dossiers[0]; i++) {
        snprintf(chemin, sizeof chemin, "%s\\%s", profil, sous_dossiers[i]);
        if (passerelle_dans_dossier(chemin)) {
            xlog("passerelle.txt repris d'un kit precedent / reused from an earlier kit : %s\n", g_passerelle_src);
            snprintf(cible, sizeof cible, "%s\\passerelle.txt", g_exe_dir);
            CopyFileA(g_passerelle_src, cible, FALSE); /* au mieux / best effort */
            return;
        }
    }
}

/* ==================================================================
 * diagnostic de la passerelle / gateway diagnosis (v1.1)
 * ================================================================== */
/* >>> extraits purs - eprouves en natif (test-natif/essai) /
 *     pure extracts - natively tested (test-natif/essai) */
static int contient_ci(const char *s, const char *mot)
{
    size_t i, j;
    for (i = 0; s[i]; i++) {
        for (j = 0; mot[j] && s[i + j]; j++)
            if (tolower((unsigned char)s[i + j]) != tolower((unsigned char)mot[j]))
                break;
        if (!mot[j]) return 1;
    }
    return 0;
}

static int commence_par_ci(const char *s, const char *mot)
{
    size_t j;
    for (j = 0; mot[j] && s[j]; j++)
        if (tolower((unsigned char)s[j]) != tolower((unsigned char)mot[j]))
            return 0;
    return mot[j] == 0;
}

static int finit_par_ci(const char *s, const char *mot)
{
    size_t ls = strlen(s), lm = strlen(mot), i;
    if (ls < lm) return 0;
    for (i = 0; i < lm; i++)
        if (tolower((unsigned char)s[ls - lm + i]) != tolower((unsigned char)mot[i]))
            return 0;
    return 1;
}

/* classe la forme de l'URL : 0 plausible ; 1 lien Drive/docs ; 2 page
 * script.google.com (accueil, editeur) ; 3 /macros/ sans /exec ; 4 http nu */
static int classer_url(const char *url)
{
    if (contient_ci(url, "drive.google.com") || contient_ci(url, "docs.google.com"))
        return 1; /* lien d'un dossier ou document Drive / a Drive folder or doc link */
    if (commence_par_ci(url, "http://"))
        return 4; /* http nu : la cle circulerait en clair / plain http: the key would travel clear */
    if (contient_ci(url, "script.google.com")) {
        if (contient_ci(url, "/macros/"))
            return finit_par_ci(url, "/exec") ? 0 : 3;
        return 2; /* accueil ou editeur Apps Script / Apps Script home or editor page */
    }
    return 0;
}
/* <<< fin des extraits purs / pure extracts end */

static void conseil_url(const char *url)
{
    switch (classer_url(url)) {
    case 1:
        xlog("  -> c'est le lien d'un DOSSIER (ou d'un document) Drive, pas l'URL de la web app.\n");
        xlog("     L'URL de la passerelle est donnee par le DEPLOIEMENT Apps Script : elle finit par /exec.\n");
        xlog("     This is a Drive folder (or document) link, not the web app URL.\n");
        xlog("     The gateway URL comes from the Apps Script DEPLOYMENT: it ends with /exec.\n");
        break;
    case 2:
        xlog("  -> c'est l'adresse d'une PAGE de script.google.com (accueil ou editeur), pas du depot.\n");
        xlog("     Faites : Deployer > Nouveau deploiement > Application Web, et prenez l'URL qui finit par /exec.\n");
        xlog("     This is a script.google.com PAGE address (home or editor), not a deployment's.\n");
        xlog("     Do: Deploy > New deployment > Web app, and take the URL ending with /exec.\n");
        break;
    case 3:
        xlog("  -> l'URL ne finit pas par /exec : /dev (test) ou lien tronque ne conviennent pas.\n");
        xlog("     Reprenez l'URL EXACTE du deploiement, elle finit par /exec.\n");
        xlog("     The URL does not end with /exec: /dev (test) or a truncated link will not do.\n");
        xlog("     Take the deployment's EXACT URL, it ends with /exec.\n");
        break;
    case 4:
        xlog("  -> l'URL doit commencer par https://\n");
        xlog("     The URL must start with https://\n");
        break;
    }
}

static void conseil_reponse(int code, const char *resp)
{
    int html = (resp && (resp[0] == '<' || strstr(resp, "<!DOCTYPE") || strstr(resp, "<html")));
    if (code == 405) {
        xlog("  -> l'URL repond mais refuse la requete. Deux causes connues :\n");
        xlog("     - l'URL est une PAGE (script.google.com sans deploiement) : prenez celle du DEPLOIEMENT (/exec) ;\n");
        xlog("     - la reponse etait relue en POST a l'URL du 302 (elle ne se lit qu'en GET) : defaut corrige\n");
        xlog("       en v1.2 - verifiez que le bandeau porte v1.2.\n");
        xlog("     The URL answers but refuses the request. Two known causes:\n");
        xlog("     - the URL is a PAGE (script.google.com without a deployment): take the DEPLOYMENT's (/exec);\n");
        xlog("     - the answer was re-read with a POST at the 302's URL (it is only readable with a GET): a\n");
        xlog("       flaw corrected at v1.2 - check the banner carries v1.2.\n");
        return;
    }
    if (code == 404) {
        xlog("  -> depot /exec introuvable : URL erronee ou deploiement supprime - redeployez.\n");
        xlog("     /exec deployment not found: wrong URL or deleted deployment - redeploy.\n");
        return;
    }
    if (code == 401 || code == 403) {
        xlog("  -> acces refuse : le deploiement doit etre regle sur Qui a acces : TOUT LE MONDE.\n");
        xlog("     Access refused: the deployment must be set to Who has access: ANYONE.\n");
        return;
    }
    if (code == 0) {
        xlog("  -> aucune reponse HTTP : reseau, DNS, proxy ou hors-ligne.\n");
        xlog("     No HTTP answer: network, DNS, proxy or offline.\n");
        return;
    }
    if (html) {
        xlog("  -> la reponse est une page web (souvent une page de connexion) : reglez l'acces sur TOUT LE MONDE.\n");
        xlog("     The answer is a web page (often a sign-in page): set the access to ANYONE.\n");
        return;
    }
    if (code == 200) {
        xlog("  -> la passerelle repond mais refuse la cle : la ligne 2 de passerelle.txt porte la cle du script.\n");
        xlog("     The gateway answers but refuses the key: passerelle.txt's line 2 carries the script's key.\n");
        return;
    }
    xlog("  -> code %d inattendu : verifiez l'URL du deploiement et la cle.\n", code);
    xlog("     Unexpected code %d: check the deployment URL and the key.\n", code);
}

/* verdict de la passerelle configuree / configured gateway's verdict */
static int tester_passerelle(void)
{
    char corps[768], resp[1024];
    int code = 0, rc;

    if (strncmp(g_url_passerelle, "http", 4) != 0 || g_cle_passerelle[0] == 0) {
        xlog("NON CONFIGUREE / NOT CONFIGURED\n");
        xlog("       (passerelle.txt absent ou incomplet a cote de l'exe / missing or incomplete beside the exe)\n");
        xlog("  -> reglage unique / one-time setup :  --installer-passerelle\n");
        return 0;
    }
    if (classer_url(g_url_passerelle) != 0) {
        xlog("URL INADEQUATE / UNSUITABLE URL (requete non tente / request not attempted)\n");
        conseil_url(g_url_passerelle);
        return 0;
    }
    snprintf(corps, sizeof corps, "{\"k\":\"%s\",\"ping\":1}", g_cle_passerelle);
    rc = http_post_json(g_url_passerelle, corps, resp, sizeof resp, &code);
    if (rc == 0 && strstr(resp, "\"ok\":true")) {
        xlog("OPERATIONNELLE / OPERATIONAL (%.60s)\n", resp);
        return 1;
    }
    if (rc == 0 && code == 200) {
        /* reponse 200 sans ok:true : la passerelle vit, la cle est refusee /
           a 200 without ok:true: the gateway lives, the key is refused */
        xlog("CLE REFUSEE / KEY REFUSED (http %d)\n", code);
        xlog("  reponse / response: %.120s\n", resp);
        xlog("  -> la ligne 2 de passerelle.txt doit porter la cle du script (passerelle-modele.txt).\n");
        xlog("     passerelle.txt's line 2 must carry the script's key (passerelle-modele.txt).\n");
        return 0;
    }
    xlog("INJOIGNABLE / UNREACHABLE (http %d)\n", code);
    xlog("  reponse / response: %.160s\n", resp);
    conseil_reponse(code, resp);
    return 0;
}

/* --passerelle <URL> [cle] : ecrit la configuration puis l'epreuve /
   writes the configuration then puts it to the test */
static void commande_passerelle(const char *url, const char *cle)
{
    char chemin[MAX_PATH * 2], cle_final[128];
    FILE *f;

    xlog("ZetaOS phase 0 - CONFIGURATION DE LA PASSERELLE / GATEWAY CONFIGURATION v%s\n\n", VERSION_PIECE);

    if (classer_url(url) != 0) {
        xlog("URL refusee / URL refused: %s\n\n", url);
        conseil_url(url);
        return;
    }

    charger_passerelle(); /* la cle existante, s'il y en a une / an existing key, if any */
    if (cle && cle[0])
        snprintf(cle_final, sizeof cle_final, "%s", cle);
    else if (g_cle_passerelle[0])
        snprintf(cle_final, sizeof cle_final, "%s", g_cle_passerelle);
    else if (CLE_DEFAUT[0])
        snprintf(cle_final, sizeof cle_final, "%s", CLE_DEFAUT);
    else {
        xlog("Aucune cle disponible / no key available :\n");
        xlog("  zetaos-phase0-autonome.exe --passerelle <URL> <cle>\n");
        return;
    }

    snprintf(chemin, sizeof chemin, "%s\\passerelle.txt", g_exe_dir);
    f = fopen(chemin, "wb");
    if (!f) {
        xlog("[ERREUR/ERROR] ecriture impossible / cannot write: %s\n", chemin);
        return;
    }
    fprintf(f, "%s\r\n%s\r\n", url, cle_final);
    fclose(f);
    xlog("passerelle.txt ecrit / written: %s\n", chemin);

    g_url_passerelle[0] = 0;
    g_cle_passerelle[0] = 0;
    charger_passerelle();

    xlog("\n[test de la passerelle / gateway test]\n");
    if (tester_passerelle())
        xlog("\nPasserelle operationnelle : la consignation au dossier /ZetaOS/rapports est armee.\n");
    else
        xlog("\nLa passerelle ne repond pas encore : suivez les conseils ci-dessus.\n");
}

/* --installer-passerelle : le reglage assiste / the assisted setup */
static void commande_installer(void)
{
    char chemin[MAX_PATH * 2];
    FILE *f;

    xlog("ZetaOS phase 0 - REGLAGE ASSISTE DE LA PASSERELLE / ASSISTED GATEWAY SETUP v%s\n\n", VERSION_PIECE);

    /* le code de la passerelle se pose a cote de l'exe /
       the gateway's code lands beside the exe */
    snprintf(chemin, sizeof chemin, "%s\\passerelle-drive.gs", g_exe_dir);
    f = fopen(chemin, "wb");
    if (f) {
        if (RES_passerelle_gs_LEN > 0) fwrite(RES_passerelle_gs, 1, RES_passerelle_gs_LEN, f);
        fclose(f);
        xlog("Le code de la passerelle est pose a cote de l'exe / the gateway's code now lies beside the exe:\n  %s\n", chemin);
    } else
        xlog("[NOTE] %s non ecrit (droits ?) / not written (permissions?)\n", chemin);

    snprintf(chemin, sizeof chemin, "%s\\passerelle-modele.txt", g_exe_dir);
    f = fopen(chemin, "wb");
    if (f) {
        fprintf(f, "https://COLLEZ-ICI-L-URL-DE-VOTRE-WEB-APP\r\n%s\r\n",
                CLE_DEFAUT[0] ? CLE_DEFAUT : "COLLEZ-LA-CLE-ICI");
        fclose(f);
        xlog("Le modele est pose / the model now lies there: %s\n\n", chemin);
    }

    xlog("LES SIX GESTES / THE SIX STEPS (une fois pour toutes / once and for all, environ 3 min) :\n\n");
    xlog("  1. Ouvrez script.google.com (il s'ouvre a present) et connectez-vous au compte\n");
    xlog("     proprietaire du dossier /ZetaOS / open script.google.com (it opens now) and sign\n");
    xlog("     in with the /ZetaOS folder's owning account.\n");
    xlog("  2. Nouveau projet / New project > collez le code de passerelle-drive.gs > nommez-le\n");
    xlog("     ZetaOS-passerelle / paste the passerelle-drive.gs code > name it ZetaOS-passerelle.\n");
    xlog("  3. Deployer / Deploy > Nouveau deploiement / New deployment > Application Web / Web app :\n");
    xlog("     - Executer en tant que / Execute as : Moi / Me\n");
    xlog("     - Qui a acces / Who has access : Tout le monde / Anyone\n");
    xlog("  4. Autorisez l'acces a Drive / authorize Drive access (le compte proprietaire / the owner).\n");
    xlog("  5. Copiez l'URL fournie / copy the provided URL : elle finit par /exec (it ends with /exec).\n");
    xlog("  6. Revenez ici et lancez / come back here and run :\n");
    xlog("       zetaos-phase0-autonome.exe --passerelle https://script.google.com/macros/s/.../exec\n\n");

    xlog("Ouverture de script.google.com / opening script.google.com...\n");
    ShellExecuteA(NULL, "open", "https://script.google.com", NULL, NULL, SW_SHOWNORMAL);
    xlog("(si le navigateur ne s'ouvre pas, allez a / if the browser does not open, go to https://script.google.com)\n");
}

static int consigner_fichier(const char *chemin, const char *nom_relatif)
{
    char *buf = NULL, *b64 = NULL, *json = NULL;
    unsigned long len = 0, cap;
    char nom_final[600], n_esc[700], r_esc[128], resp[1024];
    int code = 0, rc;

    if (!lire_fichier(chemin, &buf, &len)) return 0;
    cap = len;
    if (cap > CAP_OCTETS) {
        cap = CAP_OCTETS; /* extrait conserve / truncated excerpt kept */
        xlog("  %s : %lu octets, extrait des %lu premiers / bytes, excerpt of the first %lu\n",
             nom_relatif, (unsigned long)len, (unsigned long)cap);
    }
    if (len > cap)
        snprintf(nom_final, sizeof nom_final, "%s (extrait/truncated)", nom_relatif);
    else
        snprintf(nom_final, sizeof nom_final, "%s", nom_relatif);

    b64 = (char *)malloc(((size_t)cap / 3 + 2) * 4 + 8);
    json = (char *)malloc(((size_t)cap / 3 + 2) * 4 + 2048);
    if (!b64 || !json) { free(buf); free(b64); free(json); return 0; }
    b64_enc((const unsigned char *)buf, cap, b64);

    json_esc(nom_final, n_esc, sizeof n_esc);
    json_esc(g_stamp, r_esc, sizeof r_esc);
    snprintf(json, ((size_t)cap / 3 + 2) * 4 + 2048,
             "{\"k\":\"%s\",\"r\":\"%s\",\"n\":\"%s\",\"c\":\"%s\"}",
             g_cle_passerelle, r_esc, n_esc, b64);

    rc = http_post_json(g_url_passerelle, json, resp, sizeof resp, &code);
    free(buf); free(b64); free(json);
    if (rc == 0 && strstr(resp, "\"ok\":true")) {
        xlog("  + %-34s OK\n", nom_relatif);
        return 1;
    }
    xlog("  + %-34s ECHEC / FAILED (http %d) %.120s\n", nom_relatif, code, resp);
    return 0;
}

static void etape_consigner(void)
{
    char motif[MAX_PATH * 3];
    char chemin[MAX_PATH * 3];
    WIN32_FIND_DATAA fd;
    HANDLE h;
    int ok = 0, total = 0;

    xlog("[ETAPE/STEP 7/7] Consignation au dossier Drive dedie / consignment to the dedicated Drive folder\n");

    if (strncmp(g_url_passerelle, "http", 4) != 0 || g_cle_passerelle[0] == 0) {
        xlog("  passerelle non configuree : les rapports demeurent locaux / gateway not configured: reports stay local\n");
        xlog("  -> reglage unique / one-time setup :  --installer-passerelle\n");
        xlog("     puis / then :  --passerelle <URL-de-la-web-app / web-app-URL>\n");
        snprintf(g_note_consign, sizeof g_note_consign,
                 "non configuree (rapports locaux a / local reports at %s)", g_rapports);
        return;
    }

    /* fichiers de la racine du dossier de la passe / the run folder's root files */
    snprintf(motif, sizeof motif, "%s\\*", g_rapports);
    h = FindFirstFileA(motif, &fd);
    if (h != INVALID_HANDLE_VALUE) {
        do {
            if (fd.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) continue;
            snprintf(chemin, sizeof chemin, "%s\\%s", g_rapports, fd.cFileName);
            total++; ok += consigner_fichier(chemin, fd.cFileName);
        } while (FindNextFileA(h, &fd));
        FindClose(h);
    }
    /* journaux du crible / the screening's logs */
    snprintf(motif, sizeof motif, "%s\\journaux\\*", g_rapports);
    h = FindFirstFileA(motif, &fd);
    if (h != INVALID_HANDLE_VALUE) {
        do {
            char rel[MAX_PATH];
            if (fd.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) continue;
            snprintf(chemin, sizeof chemin, "%s\\journaux\\%s", g_rapports, fd.cFileName);
            snprintf(rel, sizeof rel, "journaux/%s", fd.cFileName);
            total++; ok += consigner_fichier(chemin, rel);
        } while (FindNextFileA(h, &fd));
        FindClose(h);
    }

    if (total > 0 && ok == total) {
        xlog("  %d/%d pieces consignees / pieces consigned\n", ok, total);
        xlog("  dossier Drive : %s (sous-dossier de la passe : %s)\n", LIEN_RAPPORTS, g_stamp);
        xlog("  Drive folder: %s (this run's subfolder: %s)\n", LIEN_RAPPORTS, g_stamp);
        snprintf(g_note_consign, sizeof g_note_consign,
                 "%d pieces au dossier / to the folder /ZetaOS/rapports/%s", ok, g_stamp);
    } else {
        xlog("  %d/%d seulement - passerelle a verifier / only %d/%d - gateway to check\n", ok, total, ok, total);
        xlog("  -> diagnostic : --self-test ; reglage / setup : --installer-passerelle\n");
        snprintf(g_note_consign, sizeof g_note_consign,
                 "partielle (%d/%d) - passerelle a verifier / partial - gateway to check", ok, total);
    }
}

/* ==================================================================
 * synthese / summary
 * ================================================================== */
static void ecrire_synthese(void)
{
    char chemin[MAX_PATH * 2];
    FILE *f;
    char machine[64] = "", utilisateur[64] = "";

    DWORD n = sizeof machine; GetComputerNameA(machine, &n);
    n = sizeof utilisateur; GetUserNameA(utilisateur, &n);

    snprintf(chemin, sizeof chemin, "%s\\00-synthese.md", g_rapports);
    f = fopen(chemin, "wb");
    if (!f) return;
    fprintf(f, "# Synthese d'execution autonome - ZetaOS phase 0 | Autonomous run summary - ZetaOS phase 0\n\n");
    fprintf(f, "- Passe / Run : %s\n", g_stamp);
    fprintf(f, "- Machine : %s (%s)\n", machine, utilisateur);
    fprintf(f, "- Piece autonome / autonomous piece : v%s\n", VERSION_PIECE);
    fprintf(f, "- Dossier local / local folder : %s\n", g_rapports);
    fprintf(f, "- Distro WSL / WSL distro : %s - %s\n", DISTRO, g_note_distro[0] ? g_note_distro : "deja presente / already present");
    fprintf(f, "- Zeta : %s\n", g_note_zeta);
    fprintf(f, "- GUI : %s\n", g_note_gui);
    fprintf(f, "- Rapport HCL / HCL report : %s\n", g_note_hcl);
    fprintf(f, "- Crible / screening : %s\n", g_note_crible);
    fprintf(f, "- Consignation Drive / Drive consignment : %s\n", g_note_consign);
    fprintf(f, "\nLe journal complet est / the full log is: journal-execution.log\n");
    fprintf(f, "Dossier Drive dedie / dedicated Drive folder : %s\n", LIEN_RAPPORTS);
    fclose(f);
}

/* ==================================================================
 * autotest / self-test
 * ================================================================== */

/* apres les commandes de reglage : pause courte, une touche abbrege /
   after the setup commands: short pause, a key shortens it */
static void retour_pause(void)
{
    int i;
    xlog("\n(Fermeture dans 30 s - ou appuyez sur une touche / closing in 30 s - or press a key)\n");
    for (i = 30; i > 0; i--) {
        if ((GetAsyncKeyState(VK_SPACE) | GetAsyncKeyState(VK_RETURN) |
             GetAsyncKeyState(VK_ESCAPE)) & 0x8000) break;
        Sleep(1000);
    }
}

static void autotest(void)
{
    xlog("ZetaOS phase 0 - AUTOTEST DE LA PIECE AUTONOME / AUTONOMOUS PIECE SELF-TEST v%s\n\n", VERSION_PIECE);

    xlog("[1/3] wsl.exe : ");
    if (wsl_disponible()) xlog("PRESENT / PRESENT\n");
    else { xlog("ABSENT - Windows 10 2004+ requis / required\n"); return; }

    xlog("[2/3] distro %s : ", DISTRO);
    if (distro_presente()) xlog("PRESENTE / PRESENT\n");
    else xlog("ABSENTE (l'autonome l'installera a la prochaine passe / the piece will install it at the next run)\n");

    xlog("[3/3] passerelle Drive / Drive gateway : ");
    charger_passerelle();
    if (g_passerelle_src[0]) xlog("(configuration lue depuis / configuration read from : %s)\n", g_passerelle_src);
    tester_passerelle();
}

/* ==================================================================
 * principal / main
 * ================================================================== */
static void aide(void)
{
    xlog("ZetaOS phase 0 - piece autonome / autonomous piece v%s\n\n", VERSION_PIECE);
    xlog("  zetaos-phase0-autonome.exe            passe complete / full run (defaut / default)\n");
    xlog("  --sans-crible                         sans le crible des dix jeux / skip the ten-games screening\n");
    xlog("  --sans-gui                            sans lancer Zeta / skip Zeta's launch\n");
    xlog("  --self-test                           autotest (wsl, distro, passerelle) / self-test\n");
    xlog("  --installer-passerelle                reglage assiste de la consignation / assisted gateway setup\n");
    xlog("  --passerelle <URL> [cle]              ecrit passerelle.txt puis teste / write passerelle.txt then test\n");
    xlog("  --aide                                cette aide / this help\n\n");
    xlog("Fichiers a cote de l'exe (optionnels, tout est embarque ou repris sinon) / files beside the exe\n");
    xlog("  token_git.txt  le jeton GitHub (depot Zeta prive) - pose dans la distro a chaque passe\n");
    xlog("                 the GitHub token (private Zeta repository) - laid inside the distro at every run\n");
    xlog("  passerelle.txt  ligne 1 : URL de la web app, ligne 2 : la cle / line 1: web app URL, line 2: the key\n");
    xlog("                 sinon repris d'un kit precedent (Downloads, Bureau, Documents) / else reused from an earlier kit\n");
    xlog("  sandbox.env    les adresses des depots / repos' addresses - sinon defaut embarque / else embedded default\n");
}

int main(int argc, char **argv)
{
    char exe[MAX_PATH], documents[MAX_PATH * 2], chemin_journal[MAX_PATH * 2];
    char sousdossier[MAX_PATH * 3], tempdir[MAX_PATH * 2];
    time_t t;
    struct tm *lt;
    int i, wsl_ok = 0, distro_la = 0, autotest_voulu = 0, installer_voulu = 0;
    const char *url_passerelle = NULL, *cle_passerelle = NULL;

    SetConsoleTitleA("ZetaOS phase 0 - piece autonome / autonomous piece");
    SetConsoleOutputCP(65001); /* les scripts du kit ecrivent en UTF-8 / kit scripts write UTF-8 */

    for (i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--sans-crible")) g_sans_crible = 1;
        else if (!strcmp(argv[i], "--sans-gui")) g_sans_gui = 1;
        else if (!strcmp(argv[i], "--self-test")) autotest_voulu = 1;
        else if (!strcmp(argv[i], "--installer-passerelle")) installer_voulu = 1;
        else if (!strcmp(argv[i], "--passerelle")) {
            if (i + 1 >= argc) {
                xlog("Usage / usage: --passerelle <URL-de-la-web-app / web-app-URL> [cle / key]\n");
                return 2;
            }
            url_passerelle = argv[++i];
            if (i + 1 < argc && argv[i+1][0] != '-' && !commence_par_ci(argv[i+1], "http"))
                cle_passerelle = argv[++i]; /* cle explicite / explicit key */
        }
        else if (!strcmp(argv[i], "--aide") || !strcmp(argv[i], "--help")) { aide(); return 0; }
        else { xlog("Option inconnue / unknown option: %s (voir / see --aide)\n", argv[i]); return 2; }
    }

    /* dossier de l'exe / the exe's folder */
    GetModuleFileNameA(NULL, exe, MAX_PATH);
    if (strrchr(exe, '\\')) *(strrchr(exe, '\\')) = 0;
    strncpy(g_exe_dir, exe, sizeof g_exe_dir - 1);

    if (autotest_voulu) { autotest(); retour_pause(); return 0; }
    if (installer_voulu) { commande_installer(); retour_pause(); return 0; }
    if (url_passerelle)  { commande_passerelle(url_passerelle, cle_passerelle); retour_pause(); return 0; }

    /* l'horodatage de la passe / the run's stamp */
    t = time(NULL); lt = localtime(&t);
    strftime(g_stamp, sizeof g_stamp, "%Y%m%d-%H%M%S", lt);

    /* dossier des rapports : Documents\ZetaOS-P0\rapports\<passe> */
    if (!SHGetFolderPathA(NULL, CSIDL_PERSONAL, NULL, 0, documents)) documents[0] = 0;
    if (documents[0] == 0) snprintf(documents, sizeof documents, "%s\\Documents", g_exe_dir);
    snprintf(sousdossier, sizeof sousdossier, "%s\\ZetaOS-P0\\rapports\\%s", documents, g_stamp);
    strncpy(g_rapports, sousdossier, sizeof g_rapports - 1);
    mkdirs(g_rapports);
    mkdirs((snprintf(chemin_journal, sizeof chemin_journal, "%s\\journaux", g_rapports), chemin_journal));

    if (!chemin_windows_vers_wsl(g_rapports, g_rapports_wsl, sizeof g_rapports_wsl)) {
        xlog("[ERREUR/ERROR] dossier de rapports non convertible en chemin WSL / cannot be turned into a WSL path:\n%s\n", g_rapports);
        return 2;
    }

    /* le journal de la passe / the run's log */
    snprintf(chemin_journal, sizeof chemin_journal, "%s\\journal-execution.log", g_rapports);
    g_journal = fopen(chemin_journal, "wb");

    xlog("================================================================\n");
    xlog(" ZETAOS PHASE 0 - PIECE AUTONOME / AUTONOMOUS PIECE v%s\n", VERSION_PIECE);
    xlog(" zero clic : GUI Zeta, rapports, consignation au Drive\n");
    xlog(" zero click: Zeta GUI, reports, consignment to Drive\n");
    xlog("================================================================\n\n");
    xlog("Passe / Run : %s\n", g_stamp);
    xlog("Rapports locaux / local reports : %s\n\n", g_rapports);

    charger_passerelle();
    if (strncmp(g_url_passerelle, "http", 4) == 0)
        xlog("Passerelle Drive : configuree / Drive gateway: configured\n\n");
    else {
        xlog("Passerelle Drive : non configuree (rapports locaux seulement)\n");
        xlog("Drive gateway: not configured (local reports only)\n");
        xlog("  -> reglage unique / one-time setup : --installer-passerelle\n\n");
    }

    /* ---- etape 1 : verifications / checks ---- */
    xlog("[ETAPE/STEP 1/7] Verifications / checks\n");
    wsl_ok = wsl_disponible();
    if (!wsl_ok) {
        xlog("  [ERREUR/ERROR] wsl.exe introuvable / not found.\n");
        xlog("  Installez WSL puis relancez / install WSL then relaunch:  wsl --install\n");
        strncpy(g_note_consign, "passe interrompue : WSL absent / run stopped: no WSL", sizeof g_note_consign - 1);
        ecrire_synthese();
        xlog("\nRapports locaux / local reports: %s\n", g_rapports);
        xlog("Fermeture automatique dans 15 s / auto-closing in 15 s...\n");
        for (i = 15; i > 0; i--) { xlog("\r  %d s  ", i); Sleep(1000); }
        xlog("\n");
        return 1;
    }
    distro_la = distro_presente();
    xlog("  WSL present / present ; distro %s : %s\n", DISTRO,
         distro_la ? "presente / present" : "absente / absent");
    run_capture("wsl.exe -l -v", NULL, 0);

    /* le kit embarque se deploie toujours (les scripts servent aux rapports) */
    if (!GetTempPathA(sizeof tempdir, tempdir)) snprintf(tempdir, sizeof tempdir, ".\\");
    if (tempdir[0] && tempdir[strlen(tempdir) - 1] == '\\') tempdir[strlen(tempdir) - 1] = 0;
    snprintf(g_kit_dir, sizeof g_kit_dir, "%s\\%s", tempdir, DOSSIER_KIT_TMP);
    if (!deployer_kit()) return 2;

    /* ---- etape 2 : le bac a sable / the sandbox ---- */
    if (!distro_la) etape_installer();
    else {
        strncpy(g_note_distro, "deja presente / already present", sizeof g_note_distro - 1);
        xlog("[ETAPE/STEP 2/7] Bac a sable deja en place / sandbox already in place\n");
        if (bootstrap_necessaire()) {
            xlog("  bootstrap incomplet detecte : bootstrap-sandbox.sh relance / incomplete bootstrap detected: rerun\n");
            char cmd[MAX_PATH * 2];
            snprintf(cmd, sizeof cmd, "wsl.exe -d " DISTRO " --cd \"%s\" -- bash bootstrap-sandbox.sh", g_kit_dir);
            run_capture(cmd, NULL, 0);
            redemarrer_distro();
        }
    }
    poser_jeton_distro();

    /* ---- etape 3 : Zeta ---- */
    xlog("[ETAPE/STEP 3/7] Zeta a sa derniere version / Zeta at its latest version\n");
    etape_zeta();

    /* ---- etape 4 : la GUI ---- */
    xlog("[ETAPE/STEP 4/7] GUI : Zeta plein ecran sous WSLg / full-screen Zeta under WSLg\n");
    if (g_sans_gui) {
        strncpy(g_note_gui, "ignoree (--sans-gui) / skipped", sizeof g_note_gui - 1);
        xlog("  ignoree / skipped\n");
    } else etape_gui();

    /* ---- etape 5 : le rapport HCL ---- */
    etape_hcl();

    /* ---- etape 6 : le crible ---- */
    if (g_sans_crible) {
        xlog("[ETAPE/STEP 6/7] Crible ignore / screening skipped\n");
        strncpy(g_note_crible, "ignore / skipped", sizeof g_note_crible - 1);
    } else etape_crible();

    /* ---- etape 7 : la consignation ---- */
    if (strncmp(g_url_passerelle, "http", 4) == 0 && g_cle_passerelle[0] != 0 && g_note_consign[0] == 0)
        snprintf(g_note_consign, sizeof g_note_consign,
                 "en cours vers / in progress to /ZetaOS/rapports/%s (le verdict est au journal / the verdict is in the log)", g_stamp);
    ecrire_synthese();

    /* le journal se ferme avant la consignation : la piece consignee est complete
       the log closes before consignment: the consigned piece is complete */
    if (g_journal) { fclose(g_journal); g_journal = NULL; }
    etape_consigner();
    /* la synthese locale dit le verdict de la consignation / the local summary tells the consignment's verdict */
    ecrire_synthese();

    /* ---- le bilan / the summary ---- */
    xlog("\n----------------------------------------------------------------\n");
    xlog(" BILAN / SUMMARY\n");
    xlog("----------------------------------------------------------------\n");
    xlog("  distro   : %s\n", g_note_distro);
    xlog("  Zeta     : %s\n", g_note_zeta);
    xlog("  GUI      : %s\n", g_note_gui);
    xlog("  HCL      : %s\n", g_note_hcl);
    xlog("  crible   : %s\n", g_note_crible);
    xlog("  consign. : %s\n", g_note_consign);
    xlog("  rapports : %s\n", g_rapports);
    xlog("----------------------------------------------------------------\n\n");

    xlog("Fermeture automatique dans 15 s / auto-closing in 15 s...\n");
    for (i = 15; i > 0; i--) { xlog("\r  %d s  ", i); Sleep(1000); }
    xlog("\n");
    return 0;
}
