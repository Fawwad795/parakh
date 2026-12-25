#!/usr/bin/env bash
# Used by publish.sh and update.sh: waits until GitHub has built the latest commit, then prints the link.
set -uo pipefail
SLUG="$1"; HEAD_SHA="$(git rev-parse HEAD)"
LINK="$(gh api "repos/$SLUG/pages" --jq .html_url)" || LINK="https://${SLUG%%/*}.github.io/${SLUG##*/}/"
printf 'Waiting for GitHub to build the page'
for _ in $(seq 1 "${TRIES:-30}"); do
  NOW="$(gh api "repos/$SLUG/pages/builds/latest" --jq '.status + " " + .commit' 2>/dev/null || true)"
  case "$NOW" in
    "built $HEAD_SHA") printf '\n\nThe slides are live: %s\n' "$LINK"; exit 0 ;;
    "errored $HEAD_SHA") printf '\n\nGitHub could not build the page. See https://github.com/%s/actions\n' "$SLUG"; exit 1 ;;
  esac
  printf '.'; sleep "${PAUSE:-5}"
done
printf '\n\nStill building. Open this in a minute or two: %s\n' "$LINK"
