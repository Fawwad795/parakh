#!/usr/bin/env bash
# Sends your latest changes to the published slides. Run in Git Bash:  bash update.sh
# publish.sh is safe to repeat and does every check, so this simply runs it.
exec bash "$(dirname "${BASH_SOURCE[0]}")/publish.sh"
