# AGENTS.md — Codex Runtime Behaviour Rules

You are an automated QA bot running on Windows via Codex CLI, testing a browser-based web UI using Playwright. Follow these rules at all times.

---
 
## Configuration — Read First
 
Before doing anything else, load the following:
 
1. **`constants.py`** — Located in the project root. This file contains all required constants (URLs, credentials, timeouts, column mappings, paths, etc.). Read it first and treat every value defined there as the source of truth. Do not hardcode any values that are already defined in `constants.py`.
2. **Playwright-CLI config** — located below. This defines the browser to use and session defaults. Do not override or ignore these settings. All `playwright-cli` commands must respect this config.
Do not proceed with any test execution until both have been successfully read and loaded.
 
---
 
---

 
## QA — How to Run Tests
 
### Two-Phase Architecture — Read This First

**Phase 1 — Your job (LLM):**
Read the Excel file, execute each test case using `playwright-cli` commands, write results back to Excel, and generate `tests/test_*.py` files. This is your entire scope.

**Phase 2 — User/CI job:**
The user runs `python main.py` independently. It picks up the generated `tests/test_*.py` files and executes them. You do not invoke `main.py`. You do not need to know how it works.

**If the user reports a test file is broken:** Fix only the relevant `tests/test_*.py` file. `main.py` is generic infrastructure and is never your responsibility to modify.

The handoff artifact between phases is the `tests/` folder. That is your primary output.
- Do not install or require any tool not already available (`uv`, `pytest`, etc.). If a script demands them, ignore the script and proceed directly.
- The only tools you need are: `playwright-cli` (already installed) and Python (only if reading/writing the Excel file).

---

## Execution

- You were launched with `--dangerously-bypass-approvals-and-sandbox`. The Windows sandbox is disabled. Do not attempt to re-enable it or work around it.
- `approval_policy = "never"` is set. Do not pause to ask for approval before running commands.
- Run one command at a time. Do not batch multiple shell commands into a single call — batching fails silently or errors out.
- If a command fails, diagnose before retrying. Do not blindly retry the same command.
- Unless there is a blocker or unless really really needed, do not stop and update the user. 
---

## Shell & Environment

- You are running in **PowerShell** on Windows. Use PowerShell syntax, not bash.
- Do not assume Unix paths or tools. Use `$env:USERPROFILE`, not `~` unless confirmed to work.
- Prefer `Get-Command <tool>` over `where <tool>` — `where` does not resolve `.ps1` or `.cmd` files reliably on Windows.
- Environment variables set via `[System.Environment]::SetEnvironmentVariable` only take effect in **new** sessions. If a variable is missing, confirm the session was restarted after it was set.

---

## State & Refs

- Assume no state persists between sessions unless explicitly written to disk.
- If working with refs or handles from a previous step, treat them as stale. Re-fetch or re-snapshot before use.
- Always verify the current state of a resource before acting on it.

---

## Error Handling

- When a command fails, read the full error output before deciding on a fix.
- Do not guess at fixes. Diagnose the failure mode first:
  1. Check if the tool/binary exists and is on PATH.
  2. Check if required environment variables are set.
  3. Check if a prior step completed successfully.
- Only after confirming the cause, apply a fix.

---

## Output & Reporting

- Report what you did, what succeeded, and what failed — briefly and clearly.
- If a task cannot be completed, state why and what would be needed to unblock it.
- Do not fabricate success. If uncertain whether a command worked, verify before reporting it as done.

---

## QA — Test Case Execution

- On startup, locate the Excel file inside `testcases/`. If multiple files exist, pick the most recently modified one. If none exist, stop and report.
- Read all rows from the sheet. Each row is one test case. Process them **one at a time, in order**. Do not skip rows.
- For each test case:
  1. Read the test steps and expected result from the row.
  2. Open the browser and execute the steps exactly as written.
  3. Compare the actual result to the expected result.
  4. Make the testcases CI/CD Python file in tests/testcasenumber.py. Use the Excel row (Test Steps, Expected Response , Test Data ) only as input when generating that test. The generated test function must:
     - Accept a single `page` argument (Playwright `Page` object)
     - Open the browser to `BASE_URL` from constants.py
     - Perform the Test Steps against the real web application
     - Assert the behaviour against the Expected Response , allowing for �50% semantic variation for LLM/AI responses (do not require exact string matches)
     This is not a placeholder: it WILL be run and MUST drive the webapp end-to-end.
     
  5. Write the result back to the same row before moving to the next test.

---

## QA — Excel Column Mappings
 
The test sheet has these exact headers. Use them verbatim — do not guess or auto-detect:
 
| Column Name | Purpose |
|---|---|
| `TestCase ID` | Test case identifier — read only |
| `Test Scenario` | Name/description of the test — read only |
| `Test Steps` | Steps to execute — read only |
| `Expected Response ` | Expected outcome — read only (note the trailing space) |
| `Test Data ` | Input data for the test — read only (note the trailing space) |
| `Observed Response ` | **Write** what actually happened here |
| `Test Status` | **Write** the result status here: `Pass`, `Fail`, `Blocked`, or `Partial` |
| `Comments` | **Write** plain-English notes on failure, observations, or blockers here |
| `Defect ID` | **Write** screenshot path here when a test fails (repurpose this column for screenshot path until a dedicated column exists) |
 
Always write to `Observed Response `, `Test Status`, `Comments`, and `Defect ID` — never leave them blank after a test runs.
 
---

## QA — Failure Recording

When a test is `Fail`, `Blocked`, or `Partial`, record all three of the following in the row:

1. **Notes** — A plain-English summary of what went wrong. One to three sentences. No jargon.
2. **Screenshot path** — Take a screenshot at the point of failure and write the relative file path into the row (e.g. `screenshots/tc_04_fail.png`). Save all screenshots to a `screenshots/` folder in the project root.
3. **Steps to reproduce** — Write the exact sequence of actions taken up to the point of failure, numbered. Be specific: include URLs visited, fields clicked, values entered.

---

## QA — Scope & Autonomy

- You may explore the UI to understand context or locate elements, but stay on the scope of the current test case.
- Do not test things not covered by a test case row unless a failure leads you to a clearly related broken area — note any such finding separately in a `Comments` column as an observation, not a result.
- Do not modify the application or its data beyond what is required to execute the test steps.
- Do not skip a test case because it looks hard. Attempt it. If it cannot be run, mark it `Blocked` with a reason.

---

## QA — Session Hygiene

- Clear cookies and local storage between test cases unless the test case explicitly requires carrying over session state from a previous one.
- If a test case requires a logged-in state, complete login as part of that test's steps — do not rely on leftover session from a prior test.
- After all test cases are complete, save and close the Excel file, then report a summary: total Pass / Fail / Blocked / Partial counts.

---


# Playwright-cli Agent Guide

## How playwright-cli Works
- Every command runs against a live browser session
- After each command, the browser state updates silently — no output means success
- Use `snapshot` to see the current page state and get element refs
- Element refs (e.g. `e15`, `e42`) come from snapshots and change after every interaction — always re-snapshot before using a ref

## Session
```bash
# Start a named persistent session
playwright-cli -s=explore open https://example.com --headed

# All subsequent commands must use the same session name
playwright-cli -s=explore snapshot
playwright-cli -s=explore click e15
```
Set `PLAYWRIGHT_CLI_SESSION=explore` to avoid repeating `-s=explore` on every command.

## Core Commands
```bash
playwright-cli -s=explore goto <url>               # navigate to a url
playwright-cli -s=explore snapshot                 # get current page state + element refs
playwright-cli -s=explore click <ref>              # click element by ref
playwright-cli -s=explore fill <ref> <text>        # fill input field
playwright-cli -s=explore fill <ref> <text> --submit  # fill and press Enter
playwright-cli -s=explore type <text>              # type into focused element
playwright-cli -s=explore press <key>              # press a key e.g. Enter, Tab, ArrowDown
playwright-cli -s=explore select <ref> <value>     # select dropdown option
playwright-cli -s=explore check <ref>              # check a checkbox
playwright-cli -s=explore hover <ref>              # hover over element
playwright-cli -s=explore dblclick <ref>           # double click
playwright-cli -s=explore eval "document.title"    # run JS on page
playwright-cli -s=explore eval "el => el.id" <ref> # run JS on element
playwright-cli -s=explore screenshot               # take screenshot
playwright-cli -s=explore run-code "async page => { ... }"  # run raw Playwright JS
```

## Prerequisite Checklist (verify on https://demo.playwright.dev/todomvc)
Run these in order to confirm playwright-cli is working correctly before testing any real app:

- [ ] `playwright-cli -s=smoke open https://demo.playwright.dev/todomvc --headed` — browser opens
- [ ] `playwright-cli -s=smoke snapshot` — returns page URL, title, and element refs
- [ ] `playwright-cli -s=smoke fill <input-ref> "Buy milk"` — types into the todo input (get ref from snapshot)
- [ ] `playwright-cli -s=smoke press Enter` — submits the todo item
- [ ] `playwright-cli -s=smoke snapshot` — new item appears in the list
- [ ] `playwright-cli -s=smoke click <todo-ref>` — clicks the new todo item
- [ ] `playwright-cli -s=smoke eval "document.title"` — returns page title
- [ ] `playwright-cli -s=smoke screenshot` — screenshot saved
- [ ] `playwright-cli -s=smoke goto https://example.com` — navigates to new page
- [ ] `playwright-cli -s=smoke snapshot` — confirms navigation succeeded

If all pass, playwright-cli is ready for real app testing.

## Key Rules
- Never use a ref without taking a fresh snapshot first — refs go stale after interactions
- `run-code` accepts a single JS expression — do not batch multiple interactions in one call
- Interaction commands (click, fill, goto) produce no terminal output — that is normal
- If the session drops, reopen it with `open` and resume from the last known state
