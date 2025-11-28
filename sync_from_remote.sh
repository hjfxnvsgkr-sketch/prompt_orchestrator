#!/usr/bin/env bash
set -euo pipefail

# Canonical sync script for Prompt Orchestrator on macOS.

REPO_ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$REPO_ROOT"

if [ ! -d .git ]; then
  echo "[sync] .git not found; skipping sync."
  exit 0
fi

CURRENT_BRANCH="$(git rev-parse --abbrev-ref HEAD)"
if [ "$CURRENT_BRANCH" = "HEAD" ]; then
  echo "[sync] ERROR: Detached HEAD detected; please check out a branch."
  exit 1
fi

# Stash local changes to keep the pull clean.
if [ -n "$(git status --porcelain)" ]; then
  STASH_NAME="auto-sync-$(date +%Y%m%d-%H%M%S)"
  echo "[sync] Local changes detected; stashing as $STASH_NAME"
  git stash push -m "$STASH_NAME" --include-untracked >/dev/null
fi

echo "[sync] Fetching origin…"
git fetch origin

if ! git show-ref --verify --quiet "refs/remotes/origin/$CURRENT_BRANCH"; then
  echo "[sync] WARNING: origin/$CURRENT_BRANCH not found; skipping pull."
  exit 0
fi

LOCAL_SHA="$(git rev-parse HEAD)"
REMOTE_SHA="$(git rev-parse "origin/$CURRENT_BRANCH")"

if [ "$LOCAL_SHA" = "$REMOTE_SHA" ]; then
  echo "[sync] Already up to date."
  exit 0
fi

echo "[sync] New commits found, pulling…"
git pull --rebase origin "$CURRENT_BRANCH"

# Optional backend smoke test.
if [ -f "desktop/smoke_test_backend.py" ] && command -v python3 >/dev/null 2>&1; then
  if [ -f ".venv/bin/activate" ]; then
    # shellcheck disable=SC1091
    source ".venv/bin/activate"
  fi
  if python3 desktop/smoke_test_backend.py; then
    echo "[sync] Smoke test passed."
  else
    echo "[sync] WARNING: smoke test failed"
  fi
else
  echo "[sync] Smoke test skipped (missing desktop/smoke_test_backend.py or python3)."
fi
