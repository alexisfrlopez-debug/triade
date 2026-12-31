#!/usr/bin/env bash
# garde-jetons.sh — la garde anti-jeton de l'arbre indexé · the indexed tree's token guard
#
# FR — Court avant chaque commit : aucun jeton, aucune clef privée n'entre au dépôt. Lit l'arbre INDEXÉ
# (ce qui va être commis), jamais le dossier de travail ; un seul coup arrête le commit et nomme le fichier
# et la ligne — jamais le jeton lui-même, qui ne s'affiche pas. Les clefs PUBLIQUES d'ancrage font partie
# de la preuve : l'exception motivée du .gitignore les dit, et la garde les laisse passer.
# EN — Runs before every commit: no token, no private key enters the repository. Reads the INDEXED tree
# (what is about to be committed), never the working folder; a single hit stops the commit and names the file
# and the line — never the token itself, which is not displayed. The PUBLIC anchoring keys are part of the
# proof: the .gitignore's reasoned exception says so, and the guard lets them through.
#
#   outils/garde-jetons.sh            (depuis la racine du dépôt · from the repository root) ; sortie 0 : propre · exit 0: clean
set -euo pipefail
cd "$(dirname "$0")/.."

PATTERNS=(
  'ghp_[A-Za-z0-9]{20,}'
  'gho_[A-Za-z0-9]{20,}'
  'github_pat_[A-Za-z0-9_]{20,}'
  'AIza[0-9A-Za-z_-]{30,}'
  'ya29\.[0-9A-Za-z_-]{20,}'
  'sk-[A-Za-z0-9]{20,}'
  'xox[abp]-[A-Za-z0-9-]{10,}'
  '"refresh_token"[[:space:]]*:[[:space:]]*"[^"]{8,}"'
  '"client_secret"[[:space:]]*:[[:space:]]*"[^"]{8,}"'
  '-----BEGIN ([A-Z ]+ )?PRIVATE KEY-----'
)
NAMES=(
  'token_git\.txt$'
  'token_[a-z_]*\.txt$'
  'oauth_token_.*\.json$'
  '\.key$'
  '\.pem$'
)

hits=0
for p in "${PATTERNS[@]}"; do
  # -l : seuls les chemins — le contenu assorti ne s'affiche jamais · -l: paths only — the matched content is never displayed
  while IFS= read -r f; do
    [ -n "$f" ] || continue
    echo "REFUS · REFUSED : $f — motif · pattern: $p"
    hits=$((hits + 1))
  done < <(git grep --cached -I -l -E -- "$p" 2>/dev/null || true)
done
for p in "${NAMES[@]}"; do
  while IFS= read -r f; do
    [ -n "$f" ] || continue
    case "$f" in
      docs/ancres-projet/*.pem|docs/ancres-projet/tsa/*.pem|triade/tests/vectors/*.pem) continue ;;   # clefs publiques et certificat PUBLIC épinglé de l'autorité de temps, exception motivée · public keys and the time authority's PINNED PUBLIC certificate, reasoned exception
    esac
    echo "REFUS · REFUSED : $f — nom de secret · secret name ($p)"
    hits=$((hits + 1))
  done < <(git ls-files --cached | grep -E -- "$p" || true)
done
if [ "$hits" -gt 0 ]; then
  echo "garde : $hits coup(s) — rien ne se commet · hit(s): nothing is committed" >&2
  exit 1
fi
echo "garde : l'arbre indexé est propre ($(git ls-files --cached | wc -l) fichiers · files) · the indexed tree is clean"
