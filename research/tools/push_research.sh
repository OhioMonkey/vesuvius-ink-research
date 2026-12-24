#!/bin/bash
# usage: push.sh "message" file [file...]   (paths relative to ~/scrolls/research; only files this session changed)
# Stages only the named files, never deletes, pulls first, stops on any conflict.
set -euo pipefail
msg="$1"; shift; [ $# -gt 0 ] || { echo "name the files to push"; exit 1; }
SRC=~/scrolls/research
CLONE=~/scrolls/vesuvius-push
[ -d "$CLONE" ] || { git clone -q https://github.com/OhioMonkey/vesuvius-ink-research.git "$CLONE"; git -C "$CLONE" config core.hooksPath .githooks; }
cd "$CLONE"
[ -z "$(git status --porcelain)" ] || { echo "STOP: clone not clean"; git status --short; exit 1; }
last=$(git rev-parse HEAD)
git pull -q --ff-only origin main || { echo "STOP: pull failed, ask Matthias"; exit 1; }
for f in "$@"; do
  [ -f "$SRC/$f" ] || { echo "STOP: no such file $f"; exit 1; }
  git diff --quiet "$last" HEAD -- "research/$f" || { echo "STOP: research/$f was changed by someone else, ask Matthias"; exit 1; }
done
for f in "$@"; do mkdir -p "research/$(dirname "$f")"; cp "$SRC/$f" "research/$f"; git add -- "research/$f"; done
git diff --cached --quiet && { echo "nothing new"; exit 0; }
git diff --cached --name-status
git commit -q -m "$msg" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
git push -q origin HEAD:main || { echo "STOP: push rejected, someone pushed meanwhile; nothing overwritten"; exit 1; }
git log --oneline -1
