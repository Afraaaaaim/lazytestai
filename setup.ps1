# QA Automator - Windows Setup Script
# Run this in PowerShell as Administrator if needed

Write-Host "`n=== QA Automator Setup ===" -ForegroundColor Cyan

# --- Check uv ---
if (Get-Command uv -ErrorAction SilentlyContinue) {
    Write-Host "[OK] uv is already installed: $(uv --version)" -ForegroundColor Green
} else {
    Write-Host "[..] Installing uv..." -ForegroundColor Yellow
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    # Refresh PATH for current session
    $env:PATH = [System.Environment]::GetEnvironmentVariable("Path", "User") + ";" + $env:PATH
    if (Get-Command uv -ErrorAction SilentlyContinue) {
        Write-Host "[OK] uv installed successfully." -ForegroundColor Green
    } else {
        Write-Host "[!!] uv installed but not found in PATH. Please restart PowerShell and run this script again." -ForegroundColor Red
        exit 1
    }
}

# --- Check Playwright CLI ---
if (Get-Command playwright -ErrorAction SilentlyContinue) {
    Write-Host "[OK] Playwright CLI is already installed." -ForegroundColor Green
} else {
    Write-Host "[..] Installing Playwright CLI via npx..." -ForegroundColor Yellow
    if (-not (Get-Command npx -ErrorAction SilentlyContinue)) {
        Write-Host "[!!] npx not found. Please install Node.js from https://nodejs.org and re-run this script." -ForegroundColor Red
        exit 1
    }
    npx playwright install
    Write-Host "[OK] Playwright CLI installed." -ForegroundColor Green
}

# --- Install Python dependencies ---
Write-Host "[..] Installing Python dependencies via uv..." -ForegroundColor Yellow
uv sync
Write-Host "[OK] Dependencies installed." -ForegroundColor Green

# --- Install Playwright browsers ---
Write-Host "[..] Installing Playwright browsers..." -ForegroundColor Yellow
uv run playwright install
Write-Host "[OK] Playwright browsers installed." -ForegroundColor Green

Write-Host "`n=== Setup complete! ===" -ForegroundColor Cyan
Write-Host "Next: Fill in constants.py, open VS Code, and paste 'Please read agents.md and start.' into your LLM chat.`n"