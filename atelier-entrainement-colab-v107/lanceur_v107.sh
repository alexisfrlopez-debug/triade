%%writefile /content/lanceur.sh
#!/bin/bash
# TRIADE — LE LANCEUR DE L'ÉTAPE RLVR (Colab, piloté de la sandbox du labo).
# v107 : LE SÉQUENCEUR SEUL ÉVOLUE (le précédent v1065 : « LE SÉQUENCEUR SEUL
# ÉVOLUE — les TROIS scripts Python demeurent BYTE-BYTE ») — les scripts
# triade_train.py (LA MACHINERIE importée), triade_fusion_gguf.py et
# triade_coffre.py demeurent BYTE-BYTE le v1063/v1066 ; L'ÉTAPE RLVR
# (triade_rlvr.py, l'amendement AJOUTÉ — AMENDEMENT-V107-RLVR.md) s'insère à
# L'ETAPE-2 à la place du SFT+DPO (la base = le continu adapter-dpo-v1, la
# génalogie GGUF F16 → PEFT, posée par la cellule du notebook AVANT le
# lancement). LES CHANGEMENTS NOMMÉS :
#   n°1 ETAPE-0 porte AUSSI les dépendances du juge (keystone, capstone,
#       llguidance, tokenizers) — le juge vit au bord ;
#   n°2 ETAPE-2 = triade_rlvr.py (LA BOUCLE AU JUGE du plan v107 gelé) ;
#   n°3 ETAPE-2B NOUVELLE : LA PIÈCE — adapter-rlvr-v1 converti au GGUF LoRA
#       par convert_lora_to_gguf.py (JAMAIS --lora-scaled : l'échelle vit au
#       runtime, α/r = 2,0) puis TÉLÉVERSÉ au /test du coffre PAR
#       triade_coffre.py (BYTE-BYTE) — LA LOI DU PLAN GELÉ § 4 : l'œuvre
#       téléversée AVANT l'éval ;
#   n°4 ETAPE-3 (LA FUSION) ABSENTE v107 : le script fusion demeure au bord
#       BYTE-BYTE mais ne court PAS — la fusion nomme ses sorties du NOM DU
#       MODÈLE (NOM_BASE = …-Triade-SFT-DPO-v1, l'identité du run v1066) ; la
#       fusion du v107 attend LA COMMANDE DU MAÎTRE (la montée HF v2 suit la
#       batterie v108, la chaîne § 6 du plan gelé) ;
#   n°5 le zip des pièces posé dès l'ETAPE-2 close (v1065 n°3 reconduit), la
#       liste des petites portée aux pièces RLVR.
# Chaque étape nommée porte son marqueur ; LE ROUGE ARRÊTE LA MARCHE (fail-closed).
# LA FRAGMENTATION TUÉE AU BORD (la leçon du terrain.12 : expandable_segments).
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
mkdir -p /content/triade-out /content/logs
PY=$(which python3)
T0=$(date +%s)
chrono() { echo "[CHRONO] $1 : $(( $(date +%s) - T0 )) s depuis le lancement"; }
echo "[LANCEUR] $(date -u +%Y-%m-%dT%H:%M:%SZ) — le bord s'annonce :"
nvidia-smi | head -12
free -g | head -2
df -h /content | tail -1
LIBRE_KIO=$(df --output=avail -B1G /content | tail -1)
echo "[LANCEUR] disque libre : ${LIBRE_KIO} Gio"
if [ "${LIBRE_KIO}" -lt 55 ]; then
  echo "[LANCEUR] DISQUE-SERRÉ nommé (${LIBRE_KIO} Gio < 55 Gio) — la marche continue, le nettoyage entre étapes s'annonce"
fi

# --- LE JETON HF EXPORTÉ (v1065 n°1 reconduit) -------------------------------
if [ -f /content/hf-token.txt ]; then
  HF_TOKEN=$(tr -d '[:space:]' < /content/hf-token.txt)
  export HF_TOKEN
  echo "[LANCEUR] HF_TOKEN exporté — le modèle se télécharge authentifié"
else
  echo "[LANCEUR] hf-token.txt ABSENT — le téléchargement reste anonyme (~15-19 min vécus ; jamais bloquant)"
fi

# --- LLAMA.CPP EN TÂCHE DE FOND (v1065 n°2 reconduit) -------------------------
# (le clone sert l'ETAPE-2B : convert_lora_to_gguf.py y vit ; le build de
#  llama-quantize demeure pour la fusion à venir, la commande du maître)
if [ -f /content/llama.cpp/convert_lora_to_gguf.py ]; then
  echo "[LANCEUR] llama.cpp déjà cloné — la tâche de fond n'est pas rouverte"
else
  nohup bash -c '
    git clone --depth 1 https://github.com/ggml-org/llama.cpp /content/llama.cpp
    cmake -S /content/llama.cpp -B /content/llama.cpp/build -DGGML_CUDA=OFF -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_BUILD_SERVER=OFF -DCMAKE_BUILD_TYPE=Release
    cmake --build /content/llama.cpp/build --target llama-quantize -j '"$(nproc)"'
  ' > /content/logs/llama.log 2>&1 &
  echo "[LANCEUR] llama.cpp préparé en tâche de fond (journal : /content/logs/llama.log)"
fi

# ---------------------------------------------------------------------------
if [ -f /content/triade-out/ETAPE-0-FAIT ]; then
  echo "=== ETAPE-0 : DÉJÀ FAITE (le marqueur) — sautée ==="
else
echo "=== ETAPE-0 : LES DÉPENDANCES (l'entraînement ET le juge) ==="
$PY -m pip install -q peft bitsandbytes accelerate matplotlib gguf llguidance tokenizers keystone-engine capstone 2>&1 | tail -2
$PY - <<'EOF'
import torch, transformers, peft, bitsandbytes
print(f"[versions] torch {torch.__version__} | transformers {transformers.__version__} "
      f"| peft {peft.__version__} | bitsandbytes {bitsandbytes.__version__} "
      f"| cuda {torch.version.cuda} | GPU {torch.cuda.get_device_name(0)}")
import capstone, keystone
print(f"[versions] capstone {capstone.__version__} | keystone {keystone.__version__} — le juge vit au bord")
EOF
touch /content/triade-out/ETAPE-0-FAIT
fi
chrono "ETAPE-0 close"

# ---------------------------------------------------------------------------
if [ -f /content/triade-out/ETAPE-1-FAIT ]; then
  echo "=== ETAPE-1 : DÉJÀ FAITE (le marqueur) — sautée ==="
  EMP=$($PY -c "import json; print(json.load(open('/content/triade-out/config-entrainement-v1.json'))['revision_hf'])")
else
echo "=== ETAPE-1 : L'EMPREINTE DU MODÈLE (l'identifiant ET l'empreinte consignés) ==="
EMP=$($PY - <<'EOF'
from huggingface_hub import model_info
print(model_info("Qwen/Qwen2.5-Coder-7B-Instruct").sha)
EOF
)
echo "[ETAPE-1] révision HF : ${EMP}"
$PY - "$EMP" <<'EOF'
import json, platform, subprocess, sys, time
import torch, transformers, peft, bitsandbytes
cfg = {
  "schema": "TRIADE-RLVR-CONFIG-v1",
  "horodatage_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
  "modele": "Qwen/Qwen2.5-Coder-7B-Instruct",
  "revision_hf": sys.argv[1],
  "base": "adapter-dpo-v1 (la génalogie GGUF F16 → PEFT, la cellule du notebook)",
  "plan": "PLAN-V107-RLVR.md (gelé — le commit git AVANT toute mesure)",
  "gpu": torch.cuda.get_device_name(0),
  "vram_gio": round(torch.cuda.get_device_properties(0).total_memory / 2**30, 1),
  "ram_gio_totale": subprocess.run(["free", "-g"], capture_output=True, text=True).stdout.splitlines()[1].split()[1],
  "python": platform.python_version(),
  "versions": {"torch": torch.__version__, "transformers": transformers.__version__,
               "peft": peft.__version__, "bitsandbytes": bitsandbytes.__version__},
  "canal": "google-colab-cli (colab.pa.googleapis.com, le compte de service du projet)",
}
open("/content/triade-out/config-entrainement-v1.json", "w").write(json.dumps(cfg, indent=1, ensure_ascii=False))
print("[ETAPE-1] config-entrainement-v1.json posée (le schéma TRIADE-RLVR-CONFIG-v1)")
EOF
touch /content/triade-out/ETAPE-1-FAIT
fi
chrono "ETAPE-1 close"

# ---------------------------------------------------------------------------
if [ -f /content/triade-out/ETAPE-2-FAIT ]; then
  echo "=== ETAPE-2 : DÉJÀ FAITE (le marqueur) — sautée ==="
else
echo "=== ETAPE-2 : L'ÉTAPE RLVR — LA BOUCLE AU JUGE (le plan v107 gelé § 3) ==="
if [ ! -d /content/triade-out/adapter-dpo-v1 ]; then
  echo "[LANCEUR] ETAPE-2 ROUGE — la génalogie ABSENTE : le continu adapter-dpo-v1 n'est pas posé"
  echo "         (la cellule LA GÉNÉALOGIE du notebook d'abord — la pièce GGUF F16 → PEFT)"
  touch /content/triade-out/ETAPE-2-ROUGE
  exit 2
fi
if $PY -X utf8 /content/triade_rlvr.py --empreinte "$EMP"; then
  touch /content/triade-out/ETAPE-2-FAIT
else
  touch /content/triade-out/ETAPE-2-ROUGE
  echo "[LANCEUR] ETAPE-2 ROUGE — la marche s'arrête (fail-closed)"
  exit 2
fi
fi
chrono "ETAPE-2 close"

# --- LE ZIP DES PIÈCES DÈS L'ETAPE-2 CLOSE (v1065 n°3 reconduit) -------------
if [ -f /content/triade-out/TRIADE_entrainement_colab_v1.zip ]; then
  echo "[LANCEUR] le zip des pièces déjà posé — non refait"
else
$PY - <<'EOF'
import pathlib, zipfile
OUT = pathlib.Path("/content/triade-out")
PETITES = ["rapport-rlvr-v1.txt", "journal-rlvr-v1.json",
           "config-entrainement-v1.json", "coffre-manifeste-gguf-v1.json"]
entrees = [n for n in PETITES if (OUT / n).exists()]
if entrees:
    ZIP = OUT / "TRIADE_entrainement_colab_v1.zip"
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for n in entrees:
            z.write(OUT / n, n)
        for d in sorted(OUT.glob("adapter-rlvr-*")):
            for f in sorted(d.rglob("*")):
                if f.is_file():
                    z.write(f, str(f.relative_to(OUT)))
    print(f"[LANCEUR] le zip des pièces posé ({ZIP.stat().st_size / 2**20:.1f} Mio) — le veilleur le porte au Drive")
EOF
fi

# ---------------------------------------------------------------------------
# --- ETAPE-2B NOUVELLE : LA PIÈCE (la loi du plan gelé § 4) ------------------
# L'ADAPTATEUR CONVERTI AU GGUF LoRA (l'échelle vit au runtime — JAMAIS
# --lora-scaled) PUIS TÉLÉVERSÉ au /test du coffre par triade_coffre.py
# (BYTE-BYTE) — l'œuvre AVANT l'éval, la batterie v108 lira la pièce AU
# COFFRE (la cellule LA BATTERIE la tire à l'ID du manifeste du retour).
if [ -f /content/triade-out/ETAPE-2B-FAIT ]; then
  echo "=== ETAPE-2B : DÉJÀ FAITE (le marqueur) — sautée ==="
else
echo "=== ETAPE-2B : LA PIÈCE — adapter-rlvr-v1 AU GGUF LoRA, puis le /test du coffre ==="
if [ ! -d /content/triade-out/adapter-rlvr-v1 ]; then
  echo "[LANCEUR] ETAPE-2B ROUGE — l'adaptateur final ABSENT (l'ETAPE-2 d'abord)"
  touch /content/triade-out/ETAPE-2B-ROUGE
  exit 21
fi
ATTENTE=0
while [ ! -f /content/llama.cpp/convert_lora_to_gguf.py ] && [ $ATTENTE -lt 600 ]; do
  sleep 15; ATTENTE=$((ATTENTE + 15))
  echo "[ETAPE-2B] llama.cpp attendu pour convert_lora_to_gguf.py (${ATTENTE} s)"
done
if [ ! -f /content/llama.cpp/convert_lora_to_gguf.py ]; then
  echo "[LANCEUR] ETAPE-2B ROUGE — llama.cpp n'est pas là (le clone a manqué, le journal : /content/logs/llama.log)"
  touch /content/triade-out/ETAPE-2B-ROUGE
  exit 21
fi
COMMIT_LLAMA=$(git -C /content/llama.cpp rev-parse HEAD 2>/dev/null || echo "inconnu")
echo "[ETAPE-2B] llama.cpp au commit ${COMMIT_LLAMA}"
$PY - "$COMMIT_LLAMA" <<'EOF'
import json, pathlib, sys
cfg = pathlib.Path("/content/triade-out/config-entrainement-v1.json")
d = json.loads(cfg.read_text())
d["convert_lora_to_gguf_commit"] = sys.argv[1]
d["lora_scale"] = "alpha 32 / r 16 = 2.0 — L'ÉCHELLE VIT AU RUNTIME, JAMAIS --lora-scaled"
cfg.write_text(json.dumps(d, indent=1, ensure_ascii=False))
print("[ETAPE-2B] le commit de la conversion consigné à la config")
EOF
if $PY /content/llama.cpp/convert_lora_to_gguf.py /content/triade-out/adapter-rlvr-v1 \
     --outfile /content/triade-out/adapter-rlvr-v1-lora.gguf; then
  echo "[ETAPE-2B] la pièce posée : adapter-rlvr-v1-lora.gguf ($(stat -c %s /content/triade-out/adapter-rlvr-v1-lora.gguf) o)"
else
  touch /content/triade-out/ETAPE-2B-ROUGE
  echo "[LANCEUR] ETAPE-2B ROUGE — la conversion a manqué (fail-closed)"
  exit 22
fi
if $PY -X utf8 /content/triade_coffre.py gguf; then
  touch /content/triade-out/ETAPE-2B-FAIT
else
  touch /content/triade-out/ETAPE-2B-ROUGE
  echo "[LANCEUR] ETAPE-2B ROUGE — le /test n'est pas confirmé (les pièces demeurent au bord)"
  exit 23
fi
fi
chrono "ETAPE-2B close"

# ---------------------------------------------------------------------------
# --- ETAPE-3 : LA FUSION — ABSENTE v107, NOMMÉE -------------------------------
# triade_fusion_gguf.py demeure AU BORD BYTE-BYTE mais NE COU PAS : il fusionne
# ADAPT = adapter-dpo-v1 sous le NOM_BASE …-Triade-SFT-DPO-v1 (l'identité du
# run v1066 — les noms sont la loi). La fusion du v107 attend LA COMMANDE DU
# MAÎTRE (la montée HF v2 suit la batterie v108 — la chaîne § 6 du plan gelé).
echo "=== ETAPE-3 : LA FUSION — ABSENTE v107 (la commande du maître ; le script au bord byte-byte) ==="

# ---------------------------------------------------------------------------
if [ -f /content/triade-out/ETAPE-4-FAIT ]; then
  echo "=== ETAPE-4 : DÉJÀ FAITE (le marqueur) — sautée ==="
else
echo "=== ETAPE-4 : LE RETOUR AU COFFRE (les petites pièces — le cœur, la pièce lora, est posé dès l'ETAPE-2B) ==="
cd /content/triade-out
if $PY -X utf8 /content/triade_coffre.py petites; then
  touch /content/triade-out/ETAPE-4-FAIT
else
  touch /content/triade-out/ETAPE-4-ROUGE
  echo "[LANCEUR] ETAPE-4 ROUGE — les pièces demeurent au bord, le coffre n'est pas confirmé"
  exit 4
fi
fi

chrono "ETAPE-4 close"
echo "[LANCEUR] TERME — $(date -u +%Y-%m-%dT%H:%M:%SZ) — les étapes closes (0·1·2·2B·3-absente·4)"
echo "[LANCEUR] LA BATTERIE v108 SUIT : la cellule LA BATTERIE du notebook (le serving POST-RLVR + la campagne + la comparaison aux trois lignes)"
