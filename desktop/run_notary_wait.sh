#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
set -a; source ~/secure_env/production.env; set +a
python3 scripts/notary_wait.py >> logs/notary_wait.log 2>&1
