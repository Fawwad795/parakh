#!/usr/bin/env bash
# Puts this folder on GitHub Pages. Run in Git Bash:  bash publish.sh
# It puts the slides in the present/ folder of the gh-pages branch of Fawwad795/parakh, and touches no other branch.
# That repo is public, so anyone with the link can open the slides. Safe to run again if it stops.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
OWNER="Fawwad795"; SLUG="$OWNER/parakh"; BRANCH="gh-pages"
stop() { printf '\nSTOPPED: %s\n' "$*" >&2; exit 1; }
say()  { printf '\n==> %s\n' "$*"; }
trap 'printf "\nSTOPPED at line %s. Read the message above, fix it, then run this again.\n" "$LINENO" >&2' ERR

say "Checking the folder and the GitHub account"
[ -f index.html ] && [ -f deck.js ] || stop "The slides are not here. Run this inside the parakh-slides folder."
command -v git >/dev/null || stop "git is missing."
command -v gh >/dev/null || stop "gh is missing. Run: winget install --id GitHub.cli   then reopen Git Bash."
WHO="$(gh api user --jq .login 2>/dev/null)" || stop "Not signed in to GitHub. Run: gh auth login"
[ "$WHO" = "$OWNER" ] || stop "gh is signed in as $WHO. Run: gh auth switch --user $OWNER"
SEEN="$(gh api "repos/$SLUG" --jq .visibility 2>/dev/null)" || stop "Can't find $SLUG on GitHub."
[ "$SEEN" = "public" ] || stop "$SLUG is $SEEN. Free GitHub Pages needs a public repo."
if [ ! -d .git ] && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  stop "This folder is inside another git repo. Move it out first, for example to D:/parakh-slides."
fi

say "Commit"
[ -d .git ] || git init -q
git symbolic-ref HEAD refs/heads/main
git config user.name "Syed Fawwad Ahmed"
git config user.email "148066078+Fawwad795@users.noreply.github.com"
URL="https://github.com/$SLUG.git"
git remote add origin "$URL" 2>/dev/null || git remote set-url origin "$URL"
gh auth setup-git
git add -A
if git diff --cached --quiet; then echo "Nothing new to commit"; else git commit -q -m "Update the slides"; echo "Committed"; fi

say "Sending the slides to $SLUG, branch $BRANCH, folder present"
PARENT=""
if [ -n "$(git ls-remote --heads origin "$BRANCH")" ]; then
  git fetch -q origin "$BRANCH"; PARENT="$(git rev-parse FETCH_HEAD)"
fi
HOME_PAGE="$(printf '<!doctype html><meta charset="utf-8"><title>parakh</title><meta http-equiv="refresh" content="0; url=present/"><a href="present/">Slides</a>\n' | git hash-object -w --stdin)"
EMPTY="$(printf '' | git hash-object -w --stdin)"
TREE="$(printf '100644 blob %s\t.nojekyll\n100644 blob %s\tindex.html\n040000 tree %s\tpresent\n' "$EMPTY" "$HOME_PAGE" "$(git rev-parse 'HEAD^{tree}')" | git mktree)"
if [ -n "$PARENT" ] && [ "$(git rev-parse "$PARENT^{tree}")" = "$TREE" ]; then
  NEW="$PARENT"; echo "Already up to date"
else
  NEW="$(git commit-tree "$TREE" ${PARENT:+-p "$PARENT"} -m "Update the slides")"
  git push origin "$NEW:refs/heads/$BRANCH" || stop "The push was refused and nothing was changed on GitHub. Paste the message above to Claude before you try anything else."
fi

say "GitHub Pages"
SOURCE='{"source":{"branch":"gh-pages","path":"/"}}'
if FROM="$(gh api "repos/$SLUG/pages" --jq .source.branch 2>/dev/null)"; then
  if [ "$FROM" = "$BRANCH" ]; then echo "Already on"; else
    printf '%s' "$SOURCE" | gh api -X PUT "repos/$SLUG/pages" --input - >/dev/null; echo "Switched from $FROM to $BRANCH"
  fi
else
  printf '%s' "$SOURCE" | gh api -X POST "repos/$SLUG/pages" --input - >/dev/null; echo "Turned on"
fi
bash ./wait-for-pages.sh "$SLUG" "$NEW"
