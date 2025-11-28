#!/usr/bin/env bash
set -euo pipefail

# Canonical sync + smoke runner for Prompt Orchestrator on headless hosts.
# Defaults to the GPU path but falls back to the script directory when .git is elsewhere.

CANONICAL_REPO="/home/poadmin/tools/prompt_orchestrator"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="${REPO_ROOT:-$CANONICAL_REPO}"
if [ ! -d "$REPO_ROOT/.git" ]; then
  REPO_ROOT="$SCRIPT_DIR"
fi

LOG_PATH="${LOG_PATH:-$REPO_ROOT/logs/run_po_cycle.log}"
STATE_PATH="${STATE_PATH:-$REPO_ROOT/logs/run_po_cycle_state.json}"
mkdir -p "$(dirname "$LOG_PATH")"

timestamp() {
  date -u +"%Y-%m-%dT%H:%M:%SZ"
}

log() {
  local msg="$1"
  local line="[$(timestamp)] $msg"
  echo "$line" | tee -a "$LOG_PATH"
}

write_state() {
  local exit_code="$1"
  local status="$2"
  local smoke_status="$3"
  local had_updates="$4"
  local last_commit="$5"
  local last_message="$6"
  cat >"$STATE_PATH" <<EOF
{
  "last_run": "$(timestamp)",
  "exit_code": $exit_code,
  "status": "$status",
  "smoke": "$smoke_status",
  "branch": "$CURRENT_BRANCH",
  "had_updates": $had_updates,
  "last_commit": "$last_commit",
  "last_message": "$last_message"
}
EOF
}

SMOKE_STATUS="skipped"
HAD_UPDATES=false
LAST_COMMIT="unknown"
LAST_MESSAGE="unknown"
CURRENT_BRANCH="unknown"
EXIT_STATE_WRITTEN=false

trap 'EXIT_CODE=$?; if [ "$EXIT_STATE_WRITTEN" = false ]; then log "[sync] WARNING: exiting early with code $EXIT_CODE"; write_state "$EXIT_CODE" "error" "$SMOKE_STATUS" "$HAD_UPDATES" "$LAST_COMMIT" "$LAST_MESSAGE"; fi' EXIT

cd "$REPO_ROOT"

if [ ! -d .git ]; then
  log "[sync] .git not found at $REPO_ROOT; aborting."
  EXIT_STATE_WRITTEN=true
  write_state 1 "no-git" "skipped" false "unknown" "git-metadata-missing"
  exit 1
fi

CURRENT_BRANCH="$(git rev-parse --abbrev-ref HEAD)"
if [ "$CURRENT_BRANCH" = "HEAD" ]; then
  log "[sync] ERROR: Detached HEAD detected; please check out a branch."
  EXIT_STATE_WRITTEN=true
  write_state 1 "detached-head" "skipped" false "$(git rev-parse --short HEAD 2>/dev/null || echo unknown)" "detached-head"
  exit 1
fi

LAST_COMMIT="$(git rev-parse --short HEAD)"
LAST_MESSAGE="$(git log -1 --pretty=%s)"

# Detect dirty working tree but do not stash; log and skip pull to avoid clobbering local work.
if [ -n "$(git status --porcelain)" ]; then
  log "[sync] Working tree has uncommitted changes; skipping pull (no auto-stash)."
  log "[sync] Fetching origin…"
  git fetch origin
  EXIT_STATE_WRITTEN=true
  write_state 0 "dirty-working-tree" "$SMOKE_STATUS" "$HAD_UPDATES" "$LAST_COMMIT" "$LAST_MESSAGE"
  exit 0
fi

log "[sync] Fetching origin…"
git fetch origin

if ! git show-ref --verify --quiet "refs/remotes/origin/$CURRENT_BRANCH"; then
  log "[sync] WARNING: origin/$CURRENT_BRANCH not found; skipping pull."
  EXIT_STATE_WRITTEN=true
  write_state 0 "no-remote-branch" "$SMOKE_STATUS" "$HAD_UPDATES" "$LAST_COMMIT" "$LAST_MESSAGE"
  exit 0
fi

LOCAL_SHA="$(git rev-parse HEAD)"
REMOTE_SHA="$(git rev-parse "origin/$CURRENT_BRANCH")"

if [ "$LOCAL_SHA" = "$REMOTE_SHA" ]; then
  log "[sync] Already up to date."
  EXIT_STATE_WRITTEN=true
  write_state 0 "already-up-to-date" "$SMOKE_STATUS" "$HAD_UPDATES" "$LAST_COMMIT" "$LAST_MESSAGE"
  exit 0
fi

log "[sync] New commits found, pulling…"
git pull --rebase origin "$CURRENT_BRANCH"
HAD_UPDATES=true
LAST_COMMIT="$(git rev-parse --short HEAD)"
LAST_MESSAGE="$(git log -1 --pretty=%s)"

# Optional backend smoke test.
if [ -f "desktop/smoke_test_backend.py" ] && command -v python3 >/dev/null 2>&1; then
  if [ -f ".venv/bin/activate" ]; then
    # shellcheck disable=SC1091
    source ".venv/bin/activate"
  fi
  if python3 desktop/smoke_test_backend.py; then
    log "[sync] Smoke test passed."
    SMOKE_STATUS="passed"
  else
    log "[sync] WARNING: smoke test failed"
    SMOKE_STATUS="failed"
  fi
else
  log "[sync] Smoke test skipped (missing desktop/smoke_test_backend.py or python3)."
fi

EXIT_STATE_WRITTEN=true
write_state 0 "ok" "$SMOKE_STATUS" "$HAD_UPDATES" "$LAST_COMMIT" "$LAST_MESSAGE"
