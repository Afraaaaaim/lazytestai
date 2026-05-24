#!/bin/bash
# QA Automator - macOS & Linux Setup Script

set -e

echo ""
echo "=== QA Automator Setup ==="

# --- Check uv ---
if command -v uv &> /dev/null; then
    echo "[OK] uv is already installed: $(uv --version)"
else
    echo "[..] Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    # Refresh PATH for current session
    export PATH="$HOME/.local/bin:$PATH"
    if command -v uv &> /dev/null; then
        echo "[OK] uv installed successfully."
    else
        echo "[!!] uv installed but not found in PATH."
        echo "     Please restart your terminal and run this script again."
        exit 1
    fi
fi

# --- Check Playwright CLI ---
if command -v playwright &> /dev/null; then
    echo "[OK] Playwright CLI is already installed."
else
    echo "[..] Installing Playwright CLI via npx..."
    if ! command -v npx &> /dev/null; then
        echo "[!!] npx not found. Please install Node.js from https://nodejs.org and re-run this script."
        exit 1
    fi
    npx playwright install
    echo "[OK] Playwright CLI installed."
fi

# --- Install Python dependencies ---
echo "[..] Installing Python dependencies via uv..."
uv sync
echo "[OK] Dependencies installed."

# --- Install Playwright browsers ---
echo "[..] Installing Playwright browsers..."
uv run playwright install
echo "[OK] Playwright browsers installed."

echo ""
echo "=== Setup complete! ==="
echo "Next: Fill in constants.py, open VS Code, and paste 'Please read agents.md and start.' into your LLM chat."
echo ""