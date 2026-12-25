#!/usr/bin/env bash
# Sends your latest changes to the published slides. Run in Git Bash:  bash update.sh
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
OWNER="Fawwad795"; SLUG="$OWNER/parakh-slides"
stop() { printf '\nSTOPPED: %s\n' "$*" >&2; exit 1; }
command -v gh >/dev/null || stop "gh is missing. Run: winget install --id GitHub.cli   then reopen Git Bash."
[ -d .git ] || stop "Not published yet. Run: bash publish.sh"
WHO="$(gh api user --jq .login 2>/dev/null)" || stop "Not signed in to GitHub. Run: gh auth login"
[ "$WHO" = "$OWNER" ] || stop "gh is signed in as $WHO. Run: gh auth switch --user $OWNER"
git config --get remote.origin.url >/dev/null || stop "Not published yet. Run: bash publish.sh"
git add -A
if git diff --cached --quiet; then echo "Nothing new to commit"; else git commit -q -m "Update the slides"; echo "Committed"; fi
git push origin main || stop "The push was refused. Read the message above, then run this again."
bash ./wait-for-pages.sh "$SLUG"
