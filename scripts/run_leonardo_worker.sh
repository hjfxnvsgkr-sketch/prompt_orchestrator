#!/usr/bin/env bash
# One-click launcher for the visual (image) worker.
# Reads API URL and Leonardo key from .env.worker (sibling to this script).

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
ENV_FILE="${SCRIPT_DIR}/.env.worker"

if [[ -f "${ENV_FILE}" ]]; then
  # shellcheck disable=SC2046
  export $(grep -v '^#' "${ENV_FILE}" | xargs)
fi

API_URL="${API_URL:-http://localhost:8060}"
WORKER_ID="${WORKER_ID:-leonardo-worker}"
MODALITIES="${MODALITIES:-visual}"
ROUTES="${ROUTES:-image_orchestrator}"
POST_DELAY="${POST_DELAY:-1.0}"

if [[ -z "${LEONARDO_API_KEY:-}" ]]; then
  echo "ERROR: Set LEONARDO_API_KEY in scripts/.env.worker" >&2
  exit 1
fi

cd "${ROOT_DIR}"

if [[ ! -d ".venv" ]]; then
  python3 -m venv .venv
fi
source .venv/bin/activate
pip install -q -r requirements.txt

PYTHONPATH="${ROOT_DIR}" \
python3 jobs_worker.py \
  --host "${API_URL}" \
  --worker-id "${WORKER_ID}" \
  --modalities "${MODALITIES}" \
  --routes "${ROUTES}" \
  --post-delay "${POST_DELAY}"
