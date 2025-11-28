#!/bin/bash
# Double-clickable launcher for Leonardo visual worker.
DIR="$(cd "$(dirname "$0")" && pwd)"
exec "${DIR}/run_leonardo_worker.sh"
