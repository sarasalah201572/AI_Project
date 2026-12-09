#!/usr/bin/env bash
# One-time dependency installation (no virtual environment).
set -euo pipefail

cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"
if ! command -v "$PYTHON" >/dev/null 2>&1; then
    PYTHON="python"
fi

echo "Using Python: $($PYTHON --version 2>&1)"

if "$PYTHON" -c "import pygame" >/dev/null 2>&1; then
    echo "pygame is already installed; skipping dependency install."
else
    echo "Installing dependencies from requirements.txt..."
    if ! "$PYTHON" -m pip install -r requirements.txt; then
        echo "Retrying with --break-system-packages (externally managed Python)..."
        "$PYTHON" -m pip install --break-system-packages -r requirements.txt
    fi
    "$PYTHON" -c "import pygame" >/dev/null 2>&1 || {
        echo "ERROR: pygame could not be imported after installation." >&2
        exit 1
    }
fi

echo "Installation complete. Start the game with: ./run.sh"
