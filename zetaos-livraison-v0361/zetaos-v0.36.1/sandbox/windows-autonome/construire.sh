#!/usr/bin/env bash
# construire.sh - ZetaOS phase 0 : construction de la piece autonome v1.4
# Construit zetaos-phase0-autonome.exe (Windows x86_64, 0 dependance)
# a partir d'autonome.c, des neuf scripts du kit v1.4 embarques, du code
# de la passerelle (passerelle/passerelle-drive.gs) et de la cle par
# defaut (generee dans cle-defaut.h, lue dans un fichier local qui ne
# se committe jamais).
#
# Builds zetaos-phase0-autonome.exe (Windows x86_64, zero dependency)
# from autonome.c, the kit v1.4's nine embedded scripts, the gateway's
# code (passerelle/passerelle-drive.gs) and the default key (generated
# into cle-defaut.h, read from a local file that is never committed).
#
# v1.1 : --installer-passerelle pose le code embarque a cote de l'exe ;
#        --passerelle <URL> ecrit passerelle.txt (cle par defaut si le
#        fichier de cle est fourni a la construction, sinon cle exigee).
#        v1.1: --installer-passerelle lays the embedded code beside the
#        exe; --passerelle <URL> writes passerelle.txt (default key when
#        the key file is given at build time, otherwise the key is
#        required explicitly).
# v1.3 : le kit embarque est le v1.4 (le maillon umu [4/8] au paquet officiel
#        de la sortie, la construction source en repli) ; la piece se construit
#        sans cle par defaut lorsque le fichier de cle est absent.
#        v1.3: the embedded kit is v1.4 (the umu link [4/8] to the release's
#        official package, the source build as fallback); the piece builds
#        without a default key when the key file is absent.
# v1.4 : le kit complet, zero manipulation - le jeton git a cote de l'exe se pose
#        dans la distro, un sandbox.env par defaut est embarque, un passerelle.txt
#        d'un kit precedent est repris. Aucune valeur de jeton n'est embarquee.
#        v1.4: the all-in-one kit, zero file handling - the git token beside the exe
#        is laid inside the distro, a default sandbox.env is embedded, a previous
#        kit's passerelle.txt is reused. No token value is embedded.
#
#
# Usage : bash construire.sh [dossier-du-kit] [sortie.exe] [zig] [fichier-cle]
#         le dossier du kit porte les neuf scripts (defaut : ../sandbox
#         de l'arbre du depot - les memes pieces que la source scellee)
#         fichier-cle : 48 caracteres, defaut ../.cle-passerelle.txt
set -euo pipefail

ICI="$(cd "$(dirname "$0")" && pwd)"
KIT="${1:-$ICI/../sandbox}"
EXE="${2:-$ICI/../zetaos-phase0-autonome.exe}"
ZIG="${3:-zig}"
FICHIER_CLE="${4:-$ICI/../.cle-passerelle.txt}"
GS="$ICI/../passerelle/passerelle-drive.gs"

for f in setup-wsl2-fedora.ps1 bootstrap-sandbox.sh install-zeta-latest.sh \
         update-latest.sh games-screening.sh games-list.conf \
         hcl-inventory.ps1 hcl-inventory.sh sandbox.env.example; do
    [ -f "$KIT/$f" ] || { echo "PIECE MANQUANTE / MISSING PIECE: $KIT/$f"; exit 1; }
done
[ -f "$GS" ] || { echo "PIECE MANQUANTE / MISSING PIECE: $GS"; exit 1; }

# --- les ressources embarquees / the embedded resources -------------------
# dix pieces : les neuf scripts du kit v1.4 + le code de la passerelle /
# ten pieces: the kit v1.4's nine scripts + the gateway's code
python3 - "$KIT" "$ICI" <<'PY'
import sys, os
kit, ici = sys.argv[1], sys.argv[2]
racine = os.path.dirname(ici)
ENTREES = [
    (os.path.join(kit, "setup-wsl2-fedora.ps1"),  "RES_setup_wsl2_fedora_ps1"),
    (os.path.join(kit, "bootstrap-sandbox.sh"),   "RES_bootstrap_sandbox_sh"),
    (os.path.join(kit, "install-zeta-latest.sh"), "RES_install_zeta_latest_sh"),
    (os.path.join(kit, "update-latest.sh"),       "RES_update_latest_sh"),
    (os.path.join(kit, "games-screening.sh"),     "RES_games_screening_sh"),
    (os.path.join(kit, "games-list.conf"),        "RES_games_list_conf"),
    (os.path.join(kit, "hcl-inventory.ps1"),      "RES_hcl_inventory_ps1"),
    (os.path.join(kit, "hcl-inventory.sh"),       "RES_hcl_inventory_sh"),
    (os.path.join(kit, "sandbox.env.example"),    "RES_sandbox_env_example"),
    (os.path.join(racine, "passerelle", "passerelle-drive.gs"), "RES_passerelle_gs"),
]

with open(os.path.join(ici, "resources.h"), "w") as h:
    h.write("/* resources.h - genere par construire.sh - ne pas editer / generated, do not edit */\n")
    h.write("#ifndef RESOURCES_H\n#define RESOURCES_H\n\n")
    for chemin, sym in ENTREES:
        h.write("extern const unsigned char %s[];\n" % sym)
    h.write("\n")
    for chemin, sym in ENTREES:
        data = open(chemin, "rb").read()
        h.write("#define %s_LEN %dUL\n" % (sym, len(data)))
    h.write("\n#endif\n")

with open(os.path.join(ici, "resources.c"), "w") as c:
    c.write("/* resources.c - genere par construire.sh - ne pas editer / generated, do not edit */\n")
    c.write("/* dix pieces embarquees, octets exacts / ten embedded pieces, exact bytes */\n")
    c.write('#include "resources.h"\n\n')
    for chemin, sym in ENTREES:
        data = open(chemin, "rb").read()
        c.write("const unsigned char %s[] = {\n" % sym)
        for i in range(0, len(data), 20):
            c.write(",".join("0x%02x" % b for b in data[i:i+20]) + ",\n")
        c.write("};\n\n")
print("resources.c/h generes (10 pieces) / generated (10 pieces)")
PY

# --- la cle par defaut / the default key ----------------------------------
# lue dans FICHIER_CLE, validee, ecrite dans cle-defaut.h ; AUCUNE valeur
# n'est affichee ni commitee. Absente : CLE_DEFAUT reste vide et
# --passerelle exigera la cle explicite.
# read from FICHIER_CLE, validated, written to cle-defaut.h; NO value is
# displayed or committed. Absent: CLE_DEFAUT stays empty and
# --passerelle will require the explicit key.
python3 - "$FICHIER_CLE" "$ICI" <<'PY'
import sys, os
chemin, ici = sys.argv[1], sys.argv[2]
cle = ""
try:
    cle = open(chemin, "rb").read().decode("ascii", "replace").strip()
except FileNotFoundError:
    pass
if not (len(cle) == 48 and all(ch in "0123456789abcdef" for ch in cle)):
    cle = ""  # forme inattendue : pas de cle par defaut / unexpected shape: no default key
with open(os.path.join(ici, "cle-defaut.h"), "w") as h:
    h.write("/* cle-defaut.h - genere par construire.sh - ne pas editer / generated, do not edit */\n")
    h.write("#ifndef CLE_DEFAUT_H\n#define CLE_DEFAUT_H\n")
    h.write('#define CLE_DEFAUT "%s"\n' % cle)
    h.write("#endif\n")
print("cle-defaut.h genere / generated (cle par defaut / default key : %s)"
      % ("presente / present" if cle else "ABSENTE / absent"))
PY

"$ZIG" cc -target x86_64-windows-gnu -O2 -std=gnu11 -Wall \
    -o "$EXE" "$ICI/autonome.c" "$ICI/resources.c" \
    -lwinhttp -lshell32 -ladvapi32

echo "piece construite / piece built: $EXE"
