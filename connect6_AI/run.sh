#!/usr/bin/env bash
# Run the game (GUI, or CLI fallback if pygame/display is unavailable).
set -euo pipefail

cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"
if ! command -v "$PYTHON" >/dev/null 2>&1; then
    PYTHON="python"
fi

exec "$PYTHON" main.py "$@"
