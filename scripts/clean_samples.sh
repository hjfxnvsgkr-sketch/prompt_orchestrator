#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

echo "Cleaning samples and queue state..."
DOWNLOAD_ROOT="${HOME}/Downloads/PromptOrchestrator"
rm -rf samples/input/* samples/output/* samples/manifests/* || true
rm -f queue_state.json data/queue_state_windows.json || true
rm -f jobs_worker.log logs/*.log || true
rm -rf "${DOWNLOAD_ROOT}/output" "${DOWNLOAD_ROOT}/logs" "${DOWNLOAD_ROOT}/samples" || true
mkdir -p samples/input samples/output samples/manifests logs "${DOWNLOAD_ROOT}/output" "${DOWNLOAD_ROOT}/logs"

echo "Done. Backend/worker can be restarted on a clean slate."
