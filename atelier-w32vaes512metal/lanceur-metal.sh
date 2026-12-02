#!/bin/bash
# LANCEUR-MÉTAL — LA CAMPAGNE VAES512 AU MÉTAL NU (W32, le prompt C ; le plan gelé
# PLAN-W32VAES512.md sha256 consigné à EMPREINTES-PLANS-VAGUE32.txt AVANT ce script).
#
# LES QUATRE PORTES par pièce AVANT TOUTE MESURE (re-passées au silicium de la
# mesure, jamais héritées du bac) ; PUIS les DEUX SESSIONS de CINQ passes
# entrelacées, l'ordre roté v2 → v1 → C → EVP → ctr4 → unroll2 → unroll4,
# chaque pièce à SON process frais, n=20 par passe (la convention W30 du plan §4).
set -u
DEPOT="$(cd "$(dirname "$0")/.." && pwd)"
W32="$DEPOT/atelier-w32vaes512metal"
BUILD="$W32/build"
LOG="$W32/mesures-brutes-metal.txt"
PORTES="$W32/portes-metal.json"
FLAGS="-O2 -mavx512f -mavx512bw -mavx512vl -mvaes -mvpclmulqdq"

mkdir -p "$BUILD"
: > "$LOG"

log() { echo "$@" | tee -a "$LOG"; }

# ---------------------------------------------------------------------------
# 0. L'EMPREINTE DU SILICIUM (le plan §4 : l'état de fréquence consigné)
# ---------------------------------------------------------------------------
{
  echo "=== L'EMPREINTE DU SILICIUM ($(date -u +%Y-%m-%dT%H:%M:%SZ)) ==="
  lscpu | sed -n '1,25p'
  echo "--- governor ---"
  cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null || echo "(absent au runner)"
  echo "--- les drapeaux VAES/VPCLMULQDQ ---"
  grep -m1 -o -E '(^| )(vaes|vpclmulqdq)( |$)' /proc/cpuinfo | sort -u || true
  grep -m1 flags /proc/cpuinfo | grep -o -E 'vaes|vpclmulqdq' | sort -u
  echo "--- la charge au départ ---"; cat /proc/loadavg
} > "$W32/empreinte-cpu-runner-w32.txt" 2>&1
cat "$W32/empreinte-cpu-runner-w32.txt"

# ---------------------------------------------------------------------------
# 1. LA CONSTRUCTION (la consigne W31 : gcc -O2 aux drapeaux VAES512, -lcrypto)
# ---------------------------------------------------------------------------
log "=== LA CONSTRUCTION ($(date -u +%H:%M:%SZ)) ==="
cd "$BUILD"
# LES QUATRE PIÈCES DU PROMPT C
gcc $FLAGS -o sched512v2  "$DEPOT/atelier-w30vaes512opt/couloir_sched512v2.c"    "$DEPOT/atelier-w30vaes512opt/couloir_sched512v2.S"    -lcrypto || exit 2
gcc $FLAGS -o sched512v1  "$DEPOT/atelier-w29vaes512/couloir_sched512.c"          "$DEPOT/atelier-w29vaes512/couloir_sched512.S"          -lcrypto || exit 2
gcc $FLAGS -o portage-c   "$DEPOT/atelier-w29vaes512/couloir_vaes512.c"                                                                  -lcrypto || exit 2
gcc $FLAGS -o sched512v2mut "$DEPOT/atelier-w30vaes512opt/couloir_sched512v2mut.c" "$DEPOT/atelier-w30vaes512opt/couloir_sched512v2mut.S" -lcrypto || exit 2
# LA MATRICE W31 (les trois variantes vertes — le plan W32SCHED §2)
for v in ctr4-kar8-unroll1 ctr2-kar8-unroll2 ctr2-kar8-unroll4; do
  gcc $FLAGS -o "variante-$v"      "$DEPOT/atelier-w31vaes512mat/variante-$v/couloir.c" "$DEPOT/atelier-w31vaes512mat/variante-$v/couloir.S"      -lcrypto || exit 2
  gcc $FLAGS -o "variante-$v-mut"  "$DEPOT/atelier-w31vaes512mat/variante-$v/couloir.c" "$DEPOT/atelier-w31vaes512mat/variante-$v/couloir_mut.S"  -lcrypto || exit 2
done
# LES MUTANTS NOMMÉS du v1 et du portage C (la mutation ponctuelle GRAVÉE avant la porte)
sed 's/FRAPPE2 zmm1, zmm2, 0x000, 0x040, 0x600, 0x640/FRAPPE2 zmm1, zmm2, 0x000, 0x048, 0x600, 0x640/' \
    "$DEPOT/atelier-w29vaes512/couloir_sched512.S" > couloir_sched512mut.S
sed 's/const __m512i r0 = e->ct.rk\[0\]/const __m512i r0 = e->ct.rk[1]/' \
    "$DEPOT/atelier-w29vaes512/couloir_vaes512.c" > couloir_vaes512mut.c
gcc $FLAGS -o sched512v1mut "$DEPOT/atelier-w29vaes512/couloir_sched512.c" couloir_sched512mut.S -lcrypto || exit 2
gcc $FLAGS -o portage-cmut  couloir_vaes512mut.c                                  -lcrypto || exit 2
# LES VECTEURS DORÉS au CWD (les pilotes y retombent — les trois copies byte-byte identiques)
cp "$DEPOT/atelier-w29vaes512/vecteurs-dores-nist.json" vecteurs-dores-nist.json
log "CONSTRUCTION : 9/9 binaires (les pièces + les mutants)"

# ---------------------------------------------------------------------------
# 2. LES QUATRE PORTES par pièce — AVANT TOUTE MESURE (le plan §3)
#    (l'EVP est la RÉFÉRENCE — les portes comparent contre lui)
# ---------------------------------------------------------------------------
log "=== LES PORTES ($(date -u +%H:%M:%SZ)) ==="
python3 - <<'PYPORTES' > "$PORTES" 2>>"$LOG"
import json, subprocess, pathlib, hashlib, datetime
ICI = pathlib.Path('.')
def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
portes = {"horodatage": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'), "pieces": {}}
def porte(binaire, mode, attendu_rc=0):
    p = subprocess.run([f"./{binaire}", mode], capture_output=True, text=True, timeout=600, cwd=ICI)
    return {"code": p.returncode, "sortie": (p.stdout + p.stderr).strip().splitlines()[-1] if (p.stdout+p.stderr).strip() else "",
            "verdict": "VERT" if p.returncode == attendu_rc else "ROUGE"}
for nom, bin_, bin_mut in [
    ("sched512v2 (le schedule v2)", "sched512v2", "sched512v2mut"),
    ("sched512v1 (le schedule v1 scellé)", "sched512v1", "sched512v1mut"),
    ("portage-c (le portage C)", "portage-c", "portage-cmut"),
    ("variante-ctr4-kar8-unroll1", "variante-ctr4-kar8-unroll1", "variante-ctr4-kar8-unroll1-mut"),
    ("variante-ctr2-kar8-unroll2", "variante-ctr2-kar8-unroll2", "variante-ctr2-kar8-unroll2-mut"),
    ("variante-ctr2-kar8-unroll4", "variante-ctr2-kar8-unroll4", "variante-ctr2-kar8-unroll4-mut"),
]:
    v = {"cavp_20_20": porte(bin_, "--kat"),
         "roundtrip": porte(bin_, "--roundtrip"),
         "session": porte(bin_, "--session-vert"),
         "mutant_refuse": porte(bin_mut, "--negatif-mutant")}
    v["quatre_portes"] = "VERTES 4/4" if all(d["verdict"] == "VERT" for d in v.values()) else "ROUGE — LA PIÈCE NE SE MESURE PAS"
    portes["pieces"][nom] = v
# les mutants nommés du v1 et du C — les sha256 GRAVÉS (la discipline W31)
portes["mutants_nommes"] = {
    "couloir_sched512mut.S (v1 : la frappe 0x040 → 0x048)": sha("couloir_sched512mut.S"),
    "couloir_vaes512mut.c (C : rk[0] → rk[1])": sha("couloir_vaes512mut.c"),
}
print(json.dumps(portes, ensure_ascii=False, indent=1))
PYPORTES
cat "$PORTES" >> "$LOG"
# LA RÈGLE : une pièce sans ses quatre portes vertes ne se mesure pas
python3 -c "
import json, sys
p = json.load(open('$PORTES'))
rouges = [n for n, v in p['pieces'].items() if v['quatre_portes'] != 'VERTES 4/4']
if rouges:
    print('REFUS — pièces sans leurs quatre portes :', rouges); sys.exit(3)
print('LES PORTES : 6/6 PIÈCES AUX QUATRE PORTES VERTES — la mesure peut courir')
" >> "$LOG" 2>&1 || exit 3
tail -1 "$LOG"

# ---------------------------------------------------------------------------
# 3. LES DEUX SESSIONS — CINQ PASSES ENTRELACÉES chacune (le plan §4/§5)
# ---------------------------------------------------------------------------
mesure_une_piece() {  # $1 = étiquette, $2 = binaire, $3 = mode
  log "--- $1 ($(date -u +%H:%M:%SZ)) ---"
  ./"$2" $3 20 >> "$LOG" 2>&1 || log "ROUGE-MESURE : $1 a refusé"
}
for session in A B; do
  log "=================== LA SESSION $session ($(date -u +%H:%M:%SZ)) ==================="
  for passe in 1 2 3 4 5; do
    log "----- la passe $passe (l'ordre roté, chaque pièce à son process frais) -----"
    mesure_une_piece "SCHED-V2 passe $passe"      sched512v2 --mesure
    mesure_une_piece "SCHED-V1 passe $passe"      sched512v1 --mesure
    mesure_une_piece "PORTAGE-C passe $passe"     portage-c  --mesure
    mesure_une_piece "EVP passe $passe"           sched512v2 --mesure-evp
    mesure_une_piece "VARIANTE-CTR4 passe $passe" variante-ctr4-kar8-unroll1 --mesure
    mesure_une_piece "VARIANTE-UNROLL2 passe $passe" variante-ctr2-kar8-unroll2 --mesure
    mesure_une_piece "VARIANTE-UNROLL4 passe $passe" variante-ctr2-kar8-unroll4 --mesure
  done
done
log "=== LA CLÔTURE DE LA CAMPAGNE ($(date -u +%Y-%m-%dT%H:%M:%SZ)) — AUTOTEST-DISTANT ==="
echo "CAMPAGNE CLOSE — les mesures-brutes au présent dossier"
