#!/usr/bin/env bash
# Creates the private GitHub repo from this folder. Safe to run again if it stops.
set -euo pipefail
cd "$(dirname "$0")"
OWNER="Fawwad795"; SLUG="$OWNER/parakh"
stop() { printf '\nSTOPPED: %s\n' "$*" >&2; exit 1; }
say()  { printf '\n==> %s\n' "$*"; }

say "Checking the GitHub account"
command -v gh >/dev/null || stop "gh is missing. Run: winget install --id GitHub.cli   then reopen Git Bash."
gh auth status >/dev/null 2>&1 || stop "Not signed in. Run: gh auth login"
WHO="$(gh api user --jq .login)"
[ "$WHO" = "$OWNER" ] || stop "gh is signed in as $WHO. Run: gh auth switch --user $OWNER"

say "First commit"
[ -d .git ] || git init -q -b main
ON="$(git symbolic-ref --short HEAD)"
[ "$ON" = main ] || stop "You are on branch $ON. Commit your work there, run: git switch main   then run this again."
git config user.name "Syed Fawwad Ahmed"
git config user.email "148066078+Fawwad795@users.noreply.github.com"
git config core.hooksPath .githooks
git add -A
git update-index --chmod=+x .githooks/commit-msg setup.sh
git diff --cached --quiet || git commit -q -m "$(git rev-parse -q --verify HEAD >/dev/null && echo "Update the benchmark" || echo "Add the quiz grading benchmark")"

say "Private repo $SLUG"
gh repo view "$SLUG" >/dev/null 2>&1 || gh repo create "$SLUG" --private \
  --description "Elements.AI task: grading handwritten quizzes with open-source vision-language models"
git config --get remote.origin.url >/dev/null || git remote add origin "https://github.com/$SLUG.git"
gh auth setup-git
git push -u origin main

say "Labels and milestone"
label() { gh label create "$1" --repo "$SLUG" --color "$2" --description "$3" --force >/dev/null; echo "  $1"; }
label "research" "5319E7" "Decisions that need evidence"
label "data"     "1D76DB" "Quizzes, photos and human marks"
label "harness"  "BFD4F2" "Grading and scoring code"
label "run"      "0E8A16" "Spends GPU time on Modal"
label "report"   "FBCA04" "Tables, charts and slides"
label "today"    "B60205" "Due 25 December, 5 PM"
MILE="Demo due 25 Dec, 5 PM"
gh api "repos/$SLUG/milestones?state=all" --jq '.[].title' | grep -Fxq "$MILE" \
  || gh api "repos/$SLUG/milestones" -f title="$MILE" >/dev/null

say "Issues"
# Issues 1 to 5 from the first version of this script are rewritten in place, so nothing is doubled.
OLD="Write, photograph and mark the quizzes
Smoke run with two models
Benchmark all eight models
Measure speed for 10,000 quizzes
Make the 10 slides"
HAVE="$(gh issue list --repo "$SLUG" --state all --limit 100 --json number,title --jq '.[] | "\(.number) \(.title)"')"
# A phrase that only the current text of each issue holds.
marker() { case "$1" in 2) echo "seecs-logo.png" ;; 3) echo "its own maximum mark" ;; 6) echo "NUST-UHWR" ;; 7) echo "GitHub Pages" ;; *) echo "**Goal.**" ;; esac; }
for f in docs/issues/[1-7].md; do
  n="$(basename "$f" .md)"; title="$(sed -n 1p "$f")"; kind="$(sed -n 2p "$f")"
  now="$(sed -n "s/^$n //p" <<<"$HAVE")"
  body="$(mktemp)"; tail -n +3 "$f" > "$body"
  if [ -z "$now" ]; then
    gh issue create --repo "$SLUG" --title "$title" --body-file "$body" --label "$kind,today" \
      --milestone "$MILE" --assignee "$OWNER" >/dev/null
    echo "  created #$n $title"
  elif [ "$now" = "$title" ] && gh issue view "$n" --repo "$SLUG" --json body --jq .body | grep -Fq "$(marker "$n")"; then
    echo "  kept    #$n $now"
  elif [ "$now" = "$title" ] || grep -Fxq "$now" <<<"$OLD"; then
    drop="$(gh issue view "$n" --repo "$SLUG" --json labels --jq '[.labels[].name] | map(select(. != "today")) | join(",")')"
    [ -z "$drop" ] || gh issue edit "$n" --repo "$SLUG" --remove-label "$drop" >/dev/null
    gh issue edit "$n" --repo "$SLUG" --title "$title" --body-file "$body" --add-label "$kind,today" \
      --milestone "$MILE" --add-assignee "$OWNER" >/dev/null
    echo "  updated #$n $title"
  else
    echo "  SKIPPED #$n, because it is now: $now"
  fi
  rm -f "$body"
done

say "Done: https://github.com/$SLUG"
