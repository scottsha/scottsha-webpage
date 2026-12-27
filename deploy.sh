#!/usr/bin/env bash
# Safe deploy script for scottsha.com on Hostinger (ssh host: scottshacom).
# Targets ONLY domains/scottsha.com/public_html/ (never touches gothamcitymusic.org or glcsingers.org).
#
# Usage:
#   ./deploy.sh --dry-run   # Preview changes without modifying the server
#   ./deploy.sh             # Regenerate HTML and sync public_html/ to scottsha.com

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REMOTE_HOST="scottshacom"
REMOTE_DIR="domains/scottsha.com/public_html/"
DRY_RUN=""

for arg in "$@"; do
  case "$arg" in
    -n|--dry-run)
      DRY_RUN="--dry-run"
      ;;
    -h|--help)
      echo "Usage: $0 [--dry-run|-n]"
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      echo "Usage: $0 [--dry-run|-n]" >&2
      exit 1
      ;;
  esac
done

YELLOW_SRC="${REPO_ROOT}/vendor/yellowpincenez/scripts"
if [[ ! -f "${YELLOW_SRC}/yellow_monocle.js" || ! -f "${YELLOW_SRC}/yellow_gui.js" ]]; then
  echo "==> Initializing vendor/yellowpincenez submodule"
  git -C "${REPO_ROOT}" submodule update --init vendor/yellowpincenez
fi

echo "==> Syncing Yellow Pince-nez scripts from vendor/yellowpincenez"
cp "${YELLOW_SRC}/yellow_monocle.js" "${YELLOW_SRC}/yellow_gui.js" "${REPO_ROOT}/public_html/scripts/"

echo "==> Regenerating static pages via page_genie/pagegenie.py"
python3 "${REPO_ROOT}/page_genie/pagegenie.py"

echo "==> Syncing public_html/ -> ${REMOTE_HOST}:${REMOTE_DIR} ${DRY_RUN:+(DRY RUN)}"
rsync -avzc --delete --delete-excluded ${DRY_RUN} \
  --exclude='.DS_Store' \
  --exclude='Thumbs.db' \
  --exclude='*~' \
  -e "ssh -o BatchMode=yes -o ConnectTimeout=10" \
  "${REPO_ROOT}/public_html/" \
  "${REMOTE_HOST}:${REMOTE_DIR}"

if [[ -n "$DRY_RUN" ]]; then
  echo "==> Dry run complete. Re-run without --dry-run to deploy."
else
  echo "==> Deploy complete."
fi
