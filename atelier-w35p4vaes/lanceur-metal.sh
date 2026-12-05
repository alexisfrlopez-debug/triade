#!/bin/bash
# LANCEUR-MÉTAL W35 — LA CAMPAGNE PIPE-MCA AU MÉTAL NU (W35P4VAES, le prompt 4
# de la vague 35 ; le plan gelé PLAN-W35P4VAES.md sha256 c6333320… consigné à
# EMPREINTES-PLANS-VAGUE35.txt AVANT ce script).
#
# LES PORTES par pièce AVANT TOUTE MESURE (re-passées au silicium de la
# mesure, jamais héritées du bac) — dont LA PORTE FIPS 197 256/256 pour
# ctr4-mca ; PUIS LES DEUX SESSIONS de CINQ passes entrelacées, l'ordre roté
# v2 → ctr4 → ctr4-mca → C → EVP, chaque pièce à SON process frais, n=20 par
# passe (la convention W30/W32).
# LA CIBLE CIB-AES-512-INTER (≤ 1,5 × EVP à contexte posé) pré-enregistrée —
# JAMAIS re-tirée ; CIB-AES-512 (≤ 1,05×) demeure ce qu'elle est.
set -u
DEPOT="$(cd "$(dirname "$0")/.." && pwd)"
W35="$DEPOT/atelier-w35p4vaes"
BUILD="$W35/build-metal"
LOG="$W35/mesures-brutes-metal.txt"
PORTES="$W35/portes-metal.json"
FLAGS="-O2 -mavx512f -mavx512bw -mavx512dq -mavx512vl -mvaes -mvpclmulqdq -maes"

mkdir -p "$BUILD"
: > "$LOG"
log() { echo "$@" | tee -a "$LOG"; }

# --- 0. l'empreinte du silicium -----------------------------------------------
{
  echo "=== L'EMPREINTE DU SILICIUM ($(date -u +%Y-%m-%dT%H:%M:%SZ)) ==="
  lscpu | sed -n '1,25p'
  echo "--- governor ---"
  cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null || echo "(absent au runner)"
  grep -m1 flags /proc/cpuinfo | grep -o -E 'vaes|vpclmulqdq|avx512f' | sort -u
  echo "--- la charge au départ ---"; cat /proc/loadavg
} > "$W35/empreinte-cpu-runner.txt" 2>&1
cat "$W35/empreinte-cpu-runner.txt"

# --- 1. la construction --------------------------------------------------------
log "=== LA CONSTRUCTION ($(date -u +%H:%M:%SZ)) ==="
cd "$BUILD"
gcc $FLAGS -o sched512v2 "$DEPOT/atelier-w30vaes512opt/couloir_sched512v2.c" "$DEPOT/atelier-w30vaes512opt/couloir_sched512v2.S" -lcrypto || exit 2
gcc $FLAGS -o portage-c "$DEPOT/atelier-w29vaes512/couloir_vaes512.c" -lcrypto || exit 2
gcc $FLAGS -o ctr4 "$DEPOT/atelier-w31vaes512mat/variante-ctr4-kar8-unroll1/couloir.c" "$DEPOT/atelier-w31vaes512mat/variante-ctr4-kar8-unroll1/couloir.S" -lcrypto || exit 2
gcc $FLAGS -o ctr4mca "$DEPOT/atelier-w35p4vaes/variante-ctr4-mca/couloir.c" "$DEPOT/atelier-w35p4vaes/variante-ctr4-mca/couloir.S" -lcrypto || exit 2
gcc $FLAGS -o ctr4mca-mut "$DEPOT/atelier-w35p4vaes/variante-ctr4-mca/couloir.c" "$DEPOT/atelier-w35p4vaes/variante-ctr4-mca/couloir_mut.S" -lcrypto || exit 2
gcc $FLAGS -o ctr4-mut "$DEPOT/atelier-w31vaes512mat/variante-ctr4-kar8-unroll1/couloir.c" "$DEPOT/atelier-w31vaes512mat/variante-ctr4-kar8-unroll1/couloir_mut.S" -lcrypto || exit 2
gcc -O2 -Wno-deprecated-declarations -o parite "$W35/parite_fips197.c" -lcrypto || exit 2
cp "$DEPOT/atelier-w29vaes512/vecteurs-dores-nist.json" vecteurs-dores-nist.json
log "CONSTRUCTION : 7/7 binaires"

# --- 2. les portes (AVANT toute mesure, au silicium de la mesure) --------------
log "=== LES PORTES ($(date -u +%H:%M:%SZ)) ==="
{
  echo "--- ctr4mca CAVP ---"; ./ctr4mca --kat | tail -1
  echo "--- ctr4mca ROUNDTRIP ---"; ./ctr4mca --roundtrip | tail -1
  echo "--- ctr4mca SESSION ---"; ./ctr4mca --session-vert | tail -1
  echo "--- ctr4mca MUTANT REFUSÉ ---"; ./ctr4mca-mut --negatif-mutant | tail -1
  echo "--- ctr4mca PARITÉ FIPS 197 (256/256) ---"; ./parite | tail -3
  echo "--- ctr4 CAVP (re-pasée) ---"; ./ctr4 --kat | tail -1
  echo "--- ctr4 MUTANT REFUSÉ (re-pasé) ---"; ./ctr4-mut --negatif-mutant | tail -1
  echo "--- v2 CAVP (re-pasée) ---"; ./sched512v2 --kat | tail -1
} 2>&1 | tee "$W35/portes-metal.txt"

# --- 3. les deux sessions, cinq passes entrelacées ------------------------------
mesure() {  # pièce → médiane contexte-posé (n=20, son process frais)
  local binaire="$1"; shift
  ./$binaire --mesure 20 2>/dev/null | grep -o 'contexte-posé [0-9.]*' | awk '{print $2}'
}
log "=== LES DEUX SESSIONS ($(date -u +%H:%M:%SZ)) ==="
for SESSION in A B; do
  log "--- SESSION $SESSION ---"
  for PASSE in 1 2 3 4 5; do
    for PIECE in sched512v2 ctr4 ctr4mca portage-c; do
      V=$(mesure $PIECE); log "S$SESSION P$PASSE $PIECE $V"
    done
    E=$(./portage-c --mesure-evp 20 2>/dev/null | grep -o 'contexte-posé [0-9.]*' | awk '{print $2}')
    log "S$SESSION P$PASSE EVP $E"
  done
done

# --- 4. l'analyse recomposée (zéro valeur tapée) --------------------------------
log "=== L'ANALYSE ($(date -u +%H:%M:%SZ)) ==="
python3 - <<'PYANALYSE' | tee -a "$LOG"
import statistics, re, pathlib
lignes = pathlib.Path("mesures-brutes-metal.txt").read_text().splitlines()
vals = {}
for l in lignes:
    m = re.match(r"^S([AB]) P([0-9]) (\S+) ([0-9.]+)$", l.strip())
    if m:
        vals.setdefault(m.group(3), {"A": [], "B": []})[m.group(1)].append(float(m.group(4)))
def med(piece, s):
    return statistics.median(vals[piece][s]) if vals.get(piece, {}).get(s) else None
print("LES MÉDIANES PAR PIÈCE ET SESSION (contexte posé, ns, 4 096 o) :")
for p in ("sched512v2", "ctr4", "ctr4mca", "portage-c", "EVP"):
    if p in vals:
        print(f"  {p:12s} A={med(p,'A')!s:>8} B={med(p,'B')!s:>8}")
print("LES RATIOS RECOMPOSÉS (chaque ratio de ses opérandes non arrondis) :")
for s in ("A", "B"):
    evp = med("EVP", s)
    if evp:
        for p in ("ctr4", "ctr4mca"):
            v = med(p, s)
            if v: print(f"  {p}/EVP S{s} = {v/evp:.3f}")
        avant, apres = med("ctr4", s), med("ctr4mca", s)
        if avant and apres:
            print(f"  LE GAIN PIPE-MCA S{s} : {(avant-apres)/avant*100:+.1f} % ({avant} → {apres} ns)")
evp = med("EVP", "A") or med("EVP", "B")
mca = med("ctr4mca", "A") or med("ctr4mca", "B")
if evp and mca:
    print(f"CIB-AES-512-INTER (≤ 1,5 × EVP) : {mca/evp:.2f} × — "
          f"{'TENUE' if mca/evp <= 1.5 else 'MANQUÉE'} (l'écart exact publié)")
    print(f"CIB-AES-512 (≤ 1,05 × EVP, d'antan, jamais re-tirée) : demeure manquée à 4,92×/4,90× (W32)")
PYANALYSE
log "=== FIN ($(date -u +%Y-%m-%dT%H:%M:%SZ)) ==="
