#!/usr/bin/env bash
# Puts this folder on GitHub Pages. Run in Git Bash:  bash publish.sh
# It creates a PUBLIC repo, so anyone with the link can open the slides. Safe to run again if it stops.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
OWNER="Fawwad795"; SLUG="$OWNER/parakh-slides"
stop() { printf '\nSTOPPED: %s\n' "$*" >&2; exit 1; }
say()  { printf '\n==> %s\n' "$*"; }
trap 'printf "\nSTOPPED at line %s. Read the message above, fix it, then run this again.\n" "$LINENO" >&2' ERR

say "Checking the folder and the GitHub account"
[ -f index.html ] || stop "index.html is not here. Run this inside the parakh-slides folder."
command -v git >/dev/null || stop "git is missing."
command -v gh >/dev/null || stop "gh is missing. Run: winget install --id GitHub.cli   then reopen Git Bash."
WHO="$(gh api user --jq .login 2>/dev/null)" || stop "Not signed in to GitHub. Run: gh auth login"
[ "$WHO" = "$OWNER" ] || stop "gh is signed in as $WHO. Run: gh auth switch --user $OWNER"
if [ ! -d .git ] && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  stop "This folder is inside another git repo. Move it out first, for example to D:/parakh-slides."
fi

say "Commit"
[ -d .git ] || git init -q
git symbolic-ref HEAD refs/heads/main
git config user.name "Syed Fawwad Ahmed"
git config user.email "148066078+Fawwad795@users.noreply.github.com"
git add -A
if git diff --cached --quiet; then echo "Nothing new to commit"; else git commit -q -m "Update the slides"; echo "Committed"; fi

say "Public repo $SLUG"
if SEEN="$(gh repo view "$SLUG" --json visibility --jq .visibility 2>/dev/null)"; then
  [ "$SEEN" = "PUBLIC" ] || stop "$SLUG already exists and is $SEEN. Free GitHub Pages needs a public repo."
  echo "Already there"
else
  gh repo create "$SLUG" --public --description "Slides" >/dev/null
  echo "Created"
fi
URL="https://github.com/$SLUG.git"
git remote add origin "$URL" 2>/dev/null || git remote set-url origin "$URL"
gh auth setup-git
git push -u origin main || stop "The push was refused. If the repo holds other files, look at it before you run this again."

say "GitHub Pages"
if gh api "repos/$SLUG/pages" >/dev/null 2>&1; then echo "Already on"; else
  printf '{"source":{"branch":"main","path":"/"}}' | gh api -X POST "repos/$SLUG/pages" --input - >/dev/null
  echo "Turned on"
fi
bash ./wait-for-pages.sh "$SLUG"
