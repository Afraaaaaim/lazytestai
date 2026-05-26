# Lazytestai

LLM-assisted QA for a Playwright-tested web application.

This repo lets an LLM (via `AGENTS.md`) read Excel testcases, explore the UI with `playwright-cli`, and generate real Python tests in `tests/` that are executed with `main.py` using Playwright.

---

## 1. Prerequisites & Installation

- Python 3.11+
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Playwright (Python) and the Playwright CLI
- Node.js (for the global `playwright` / `playwright-cli` tools)
- A modern browser (Chromium is used by default)

Install Python dependencies:

```powershell
uv sync
uv run playwright install
```

---

## 2. Playwright + playwright-cli (Windows notes)

Global tools (Node-based):

```powershell
npm install -g playwright
npm install -g @playwright/cli@latest
```

> `playwright install chromium` (Python) was run successfully, but **do not** use `playwright-cli install-browser` on Windows � it hangs after download due to a broken Node.js zip extractor.

### 2.1 Chromium manual install (recommended on Windows)

Use this instead of `playwright-cli install-browser`:

```powershell
# Download
curl.exe -L "https://cdn.playwright.dev/builds/cft/149.0.7827.3/win64/chrome-win64.zip" -o "$env:TEMP\chrome-win64.zip"

# Extract (use .NET, not Expand-Archive � it can extract incompletely)
Add-Type -AssemblyName System.IO.Compression.FileSystem
Remove-Item -Recurse -Force "$env:USERPROFILE\AppData\Local\ms-playwright\chromium-1224" -ErrorAction SilentlyContinue
[System.IO.Compression.ZipFile]::ExtractToDirectory("$env:TEMP\chrome-win64.zip", "$env:USERPROFILE\AppData\Local\ms-playwright\chromium-1224")
```

### 2.2 Set Chromium as default browser for playwright-cli

```powershell
mkdir "$env:USERPROFILE\.playwright" -ErrorAction SilentlyContinue
'{"browser": {"browserName": "chromium"}}' | Out-File "$env:USERPROFILE\.playwright\cli.config.json" -Encoding utf8
```

### 2.3 Quick verification

```powershell
playwright-cli open https://example.com --headed
```

If this opens a Chromium window to example.com, your CLI/browser wiring is good.

---

## 3. Known Windows Issues & Workarounds

| Issue | Cause | Fix |
|---|---|---|
| `playwright-cli install-browser` hangs | Node.js zip extractor broken on Windows | Use `curl.exe` + `.NET` manual extract (see section 2.1) |
| `where playwright-cli` returns nothing | `where` ignores `.ps1` files | Use `Get-Command playwright-cli` instead |
| `playwright-cli open` fails with "chrome not found" | Defaults to Google Chrome path | Set `~/.playwright/cli.config.json` (or `%USERPROFILE%\.playwright\cli.config.json`) to use `chromium` |
| `Expand-Archive` only extracts ~32 files | PowerShell extractor is unreliable for large zips | Use `[System.IO.Compression.ZipFile]::ExtractToDirectory` instead |

---

## 4. Codex CLI / LLM Integration

Codex CLI is used to run the LLM agent that reads `AGENTS.md` and generates tests.

Install:

```powershell
npm install -g @openai/codex
```

### 4.1 Azure config (`C:\Users\USERPATH\.codex\config.toml`)

```toml

model = "gpt-5.1" 
model_provider = "azure"
model_reasoning_effort = "xhigh"
approval_policy = "never"

[model_providers.azure]
name = "Azure OpenAI"
base_url = "https://api.azure.ai/v1"
env_key = "AZURE_OPENAI_API_KEY"
wire_api = "responses"

[projects.'d:\pathtoprojects\lazytestai']
trust_level = "trusted"


[tui.model_availability_nux]
"gpt-5.5" = 4


```

### 4.2 Azure API key (persistent)

```powershell
[System.Environment]::SetEnvironmentVariable("AZURE_OPENAI_API_KEY", "<your-key>", "User")
```

Then fully restart VS Code (or your terminal) so the environment variable is visible everywhere.

### 4.3 Launch Codex with no sandbox restrictions

```powershell
codex --dangerously-bypass-approvals-and-sandbox
```

This is required on Windows so `playwright-cli run-code` and similar subprocesses work from inside Codex; without it, the Windows sandbox can block process spawning even when `approval_policy = "never"`.

---

## 5. Configuration (`constants.py`)

All runtime test config lives in `constants.py`:

- `BASE_URL` � entry URL for the app under test
- `BROWSER_HEADLESS` � run headless or headed
- `BROWSER_VIEWPORT_WIDTH` / `BROWSER_VIEWPORT_HEIGHT`
- `BROWSER_TIMEOUT` � default Playwright timeout (ms)

Do **not** hardcode values already defined in `constants.py`; tests should always read from there.

---

## 6. Testcases via Excel

- Place your Excel file(s) under `testcases/`.
- The agent picks the **most recently modified** workbook.
- Each row represents a testcase, with columns:
  - `TestCase ID`
  - `Test Scenario`
  - `Test Steps`
  - `Expected Response ` (note the trailing space)
  - `Test Data ` (note the trailing space)
  - `Observed Response `
  - `Test Status`
  - `Comments`
  - `Defect ID`

The LLM uses **Test Steps** and **Expected Response ** as input to generate a Python test in `tests/` named `test_tcXXX_*.py` that:

- Accepts a single `page` argument (Playwright `Page` object)
- Navigates to `BASE_URL`
- Executes the steps against the real webapp
- Asserts behaviour against the expected outcome
- For LLM/AI responses, uses tolerant assertions (�50% semantic match, not brittle exact strings)

The Excel file remains the human-readable spec and record of results; the Python tests are the executable form.

---

## 7. Running Tests

### 7.1 From the custom runner (`main.py`)

`main.py` is a small test harness that:

- Starts Playwright and opens a single browser/page
- Dynamically loads `test_*.py` modules from `tests/`
- Calls each `test_*` function with the shared `page`
- Prints a simple PASS/FAIL summary

Run it with:

```powershell
uv run python main.py
```

> Note: `AGENTS.md` currently instructs the LLM **not** to use `main.py` during autonomous runs; that�s to avoid dependency issues when the environment is not fully prepared. As a human, you can still run `main.py` directly once everything is set up.

### 7.2 Directly with pytest (optional)

You can also run the tests with pytest if useful:

```powershell
uv run pytest -q
```

pytest ignores `main.py` and runs tests in isolation.

---

## 8. LLM Agent Flow (AGENTS.md)

`AGENTS.md` describes how the LLM should behave:

- Read `constants.py` and Playwright CLI config first
- Locate the latest Excel under `testcases/`
- For each row:
  - Use `playwright-cli` to explore and understand the UI
  - Generate a corresponding `tests/test_tcXXX_*.py` that drives the webapp with Playwright (`page` arg)
  - Ensure the test is not a placeholder and can run end-to-end
- Write results (Observed Response , Test Status, Comments, Defect ID) back into Excel when running manual/CLI-driven QA flows

When in doubt, open `AGENTS.md` � that file is the contract for how the LLM and this repo are meant to work together.

---

## 9. Repo Layout

```text
AGENTS.md          # Agent instructions and QA rules
constants.py       # URL, browser settings, timeouts
main.py            # Playwright-based test runner
README.md

.testcases/        # Excel testcases live here
.playwright-cli/   # Snapshots & logs from playwright-cli (ignored)
output/            # Reports / artefacts (ignored)

screenshots/       # Screens captured during manual/agent runs (ignored)
tests/             # Generated Playwright tests (test_tcXXX_*.py)
```

---

## 10. Notes

- Do **not** commit real credentials in `constants.py` or Excel.
- `__pycache__/`, `.venv/`, `.playwright-cli/`, `output/`, and `screenshots/` are ignored via `.gitignore`.
- Tests should be written so humans can read and extend them easily; the LLM is a helper, not a requirement.
