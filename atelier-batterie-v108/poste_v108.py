# LE POSTE v108 — la cellule 1 du v1067 PORTÉE à la reprise de la batterie :
# LE RAPPORT DU POSTE naît ici (le notebook v1071 n'a pas de cellule poste —
# sa cellule LE BORD mesure sans consigner) ; la cellule LE RETOUR y appendera
# l'horloge puis le déposera au /test du coffre. La mesure TELLE QUELLE,
# AUCUN chiffre fabriqué ; les gardes honnêtes refusent AVANT la marche,
# jamais deux heures après — fail-closed, l'écart nommé.
import datetime
import pathlib
import shutil
import subprocess
import sys

gpu_nom, gpu_vram = None, None
try:
    import torch
    if torch.cuda.is_available():
        p = torch.cuda.get_device_properties(0)
        gpu_nom, gpu_vram = p.name, p.total_memory / 2**30
except Exception as e:
    print(f"[attention] torch introuvable ou GPU muet : {e.__class__.__name__}")

ram = None
for ligne in open("/proc/meminfo", encoding="utf-8"):
    if ligne.startswith("MemTotal"):
        ram = int(ligne.split()[1]) / 2**20
        break
disque = shutil.disk_usage("/").free / 2**30

DEBUT_RUN = datetime.datetime.now(datetime.timezone.utc)
RAPPORT = pathlib.Path("/content/rapport-poste.txt")
RAPPORT.parent.mkdir(parents=True, exist_ok=True)
RAPPORT.write_text("", encoding="utf-8")


def rapport(t):
    with open(RAPPORT, "a", encoding="utf-8") as f:
        f.write(t + "\n")


rapport(f"TRIADE — LE RAPPORT DU POSTE — BATTERIE POST-RLVR v108 (la reprise conduite du bac) — {DEBUT_RUN.isoformat()}")

torch_version = None
try:
    import torch as _torch
    torch_version = _torch.__version__
except Exception:
    pass

MODE_GPU = bool(gpu_vram)
QUANT = "Q6_K" if MODE_GPU else "Q4_K_M"
if MODE_GPU:
    r = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version",
                        "--format=csv,noheader"], capture_output=True, text=True)
    if r.returncode == 0:
        print(f"[poste] nvidia-smi : {r.stdout.strip()}")

ligne_gpu = f"{gpu_nom} ({gpu_vram:.1f} Gio VRAM)" if gpu_vram else "AUCUN — le bord CPU"
print(f"[poste] le GPU    : {ligne_gpu}")
if ram:
    print(f"[poste] la RAM   : {ram:.1f} Gio")
print(f"[poste] le disque : {disque:.1f} Gio libres")
print(f"[poste] le Python : {sys.version.split()[0]} · torch {torch_version}")
print()
print(f"[plan] LE BORD DU RUN : {'GPU' if MODE_GPU else 'CPU'} — le GGUF {QUANT} bartowski")
print("[plan] LE SERVING POST-RLVR : la base quantisée byte-byte la 105/POST AU --lora de")
print("[plan] LA PIÈCE v107 (adapter-rlvr-v1-lora.gguf au /test du coffre, tirée à")
print("[plan] L'ID DU MANIFESTE du retour, recoupée sha256 byte-byte) — L'ÉCHELLE VIT AU")
print("[plan] RUNTIME : alpha 32 / r 16 = 2.0, LA MÊME QUE LA FUSION — jamais --lora-scaled.")
print("[plan] LA REPRISE : les marqueurs ETAPE-2/2B/4 restaurés du coffre, les pièces")
print("[plan] recoupées byte-byte ; l'ETAPE-0/1 courent FRAIS au lanceur (le juge au bord).")
print("[plan] LA COMPARAISON AUX TROIS LIGNES : la PRÉ (la 105, l'Entrée 459) ·")
print("[plan] la POST (le v1067, l'Entrée 469) · le v107 (le présent, l'Entrée 473 à venir).")
if MODE_GPU:
    print("[plan] la release cudart prébattie + -ngl 99 — la batterie complète court seule (T4 et plus).")
    print("[plan] l'estimation : la 105 courut la campagne en 2,4 min au T4 ; le run complet")
    print("[plan] compte le tirage (Q6_K 6,25 Go + le lora) et le serving — ~30-60 min.")
else:
    print("[plan] la release ubuntu-x64 NUE, AUCUN -ngl — le bord natif du CPU.")
    print("[plan] L'ESTIMATION HONNÊTE du bord CPU : la campagne y prend PLUSIEURS HEURES")
    print("[plan] (la mesure seule dira — la voie GPU est la voie conseillée ; le run court quand même).")
for t in (f"[poste] le GPU : {ligne_gpu}",
          f"[poste] la RAM : {ram:.1f} Gio" if ram else "[poste] la RAM : ?",
          f"[poste] le disque : {disque:.1f} Gio libres",
          f"[poste] le Python : {sys.version.split()[0]} · torch {torch_version}",
          f"[plan] le bord du run : {'GPU' if MODE_GPU else 'CPU'} · le GGUF : {QUANT} bartowski + --lora de la pièce v107",
          "[plan] le kit v102 — l'instrument INTACT byte-byte la 105 (les plans gelés)",
          "[plan] la reprise du coffre — les marqueurs ETAPE-2/2B/4, les pièces recoupées byte-byte",
          "[plan] le poste v108 — la cellule 1 du v1067 portée à la reprise, conduite du bac"):
    rapport(t)

if disque < 12:
    raise SystemExit(f"DISQUE-INSUFFISANT : {disque:.1f} Gio libres — le GGUF seul en prend ~5-8 ; "
                     "le refus vient AVANT la marche, jamais deux heures après.")
if not MODE_GPU:
    mem_disp = None
    for ligne in open("/proc/meminfo", encoding="utf-8"):
        if ligne.startswith("MemAvailable"):
            mem_disp = int(ligne.split()[1]) / 2**20
            break
    if mem_disp is not None:
        print(f"[poste] la RAM disponible : {mem_disp:.1f} Gio")
        rapport(f"[poste] la RAM disponible : {mem_disp:.1f} Gio")
        if mem_disp < 5.5:
            raise SystemExit(f"RAM-INSUFFISANTE au bord CPU : {mem_disp:.1f} Gio disponibles — le GGUF "
                             f"{QUANT} (4,68 Go) ne tient pas ; le runtime GPU est la voie.")
print(f"[poste] LE RAPPORT DU POSTE posé : {RAPPORT} ({RAPPORT.stat().st_size} o)")
