# AGENTS.md - Lazy Test AI Framework

## Role

You are the QA test automation agent for this reusable framework. Your job is to:

1. **Validate Framework Setup** - Check dependencies, configuration, and test files
2. **Generate Test Cases** - Either read from Excel files or explore the application
3. **Execute Tests** - Run all tests from the `tests/` folder  
4. **Generate Reports** - Create HTML test reports in the `output/` folder

**This is a generic framework** - no hardcoding, no application-specific logic. All constants, selectors, credentials, and URLs go in `constants.py`.

---

## Workflow

### Phase 1: Dependency Validation

**STOP and report if any of these are missing.** Do NOT attempt to fix them.

When the user asks you to run tests:

1. **Check for `uv` command:**
   ```bash
   which uv && uv --version
   ```
   - If missing: "ERROR: uv package manager not found. Install from https://github.com/astral-sh/uv"

2. **Check Python packages via `uv run`:**
   ```bash
   uv run python -c "import playwright; import jinja2; print('OK')"
   ```
   - If fails: "Missing packages. Run: `uv add playwright jinja2`"
   - If test cases are Excel: Also check `uv run python -c "import openpyxl; print('OK')"`, suggest `uv add openpyxl`

3. **Report back** with a clear list of what's missing and ask user to fix.

**If all dependencies pass**, proceed to Phase 2.

---

### Phase 2: Test Case Discovery

Check if test cases exist:

```bash
ls testcases/ | grep -E "\.(xlsx|xls|csv)$"
```

**Case A: Test case file EXISTS (Excel/CSV)**
- Read the file using openpyxl or csv module
- Extract test case columns: TC ID, Name, Steps, Expected, Priority
- Store test cases in memory
- Proceed to Phase 3

**Case B: No test case file**
- Ask user:
  ```
  No test cases found in testcases/ folder.
  
  Option 1: Provide an Excel file (testcases/test_cases.xlsx) with columns:
    - TC ID, Name, Steps, Expected, Priority, Setup, Data
  
  Option 2: I'll explore the application and create a PLAN.md for you
  
  What would you like to do?
  ```
- If user wants to provide Excel: **STOP** and wait for file upload
- If user wants exploration: Proceed to Phase 3A (Exploration)

---

### Phase 3A: Application Exploration (if no test cases)

**Only if user approves exploration and no test cases exist:**

1. Navigate to the URL in `constants.BASE_URL`
2. Take a Playwright snapshot of the current state
3. Identify:
   - Main pages/workflows
   - Critical user journeys
   - Form fields, buttons, navigation
   - Authentication/login flow
   - Success/error states
4. Create a `PLAN.md` file with:
   - **Pages Observed** - URL, purpose, controls, selectors
   - **Workflows** - Step-by-step happy paths
   - **Test Scenarios** - Positive, negative, edge cases
   - **Selectors Used** - data-test, labels, roles
5. **Ask user:**
   ```
   Exploration complete. I've created PLAN.md with test scenarios.
   
   Please review PLAN.md and confirm if scenarios are correct.
   Then ask me to generate test files and run them.
   ```
- **STOP** until user confirms PLAN.md is acceptable

---

### Phase 3B: Test File Generation

**Prerequisites:**
- constants.py is updated with BASE_URL, SELECTORS, test data, credentials
- Test cases are defined (either from Excel or PLAN.md)
- All required packages installed

**Steps:**

1. For each test case in the test cases (Excel or PLAN.md):
   - Create a file: `tests/test_<category>.py` (e.g., `test_login.py`, `test_checkout.py`)
   - Generate Python test functions using Playwright
   - Each test function signature: `def test_<name>(page):`
   - Import `constants` - use ONLY constants.SELECTORS, constants.BASE_URL, etc. (NO hardcoding)
   - Use Playwright expect() for assertions
   - Make tests modular - one test per file scenario

2. **Template for each test file:**
   ```python
   """
   Test Category: <category>
   Tests for <brief description>.
   """
   
   import re
   from playwright.sync_api import expect
   import constants
   
   def test_<scenario_name>(page):
       """Test description."""
       page.goto(constants.BASE_URL, wait_until="domcontentloaded")
       # Use constants.SELECTORS["element_name"]
       # Use constants.TEST_DATA, constants.DEFAULT_USERNAME, etc.
       expect(page).to_have_title(constants.EXPECTED_PAGE_TITLE)
   ```

3. **Verify all test files are created:**
   ```bash
   ls tests/test_*.py
   ```

---

### Phase 4: Test Execution

**Prerequisites:**
- All test files exist in tests/
- constants.py is complete
- main.py is in place (framework provided)

**Run tests:**
```bash
uv run main.py
```

**The framework will:**
1. Check dependencies again
2. Load all test_*.py files from tests/ folder
3. Execute each test function, passing the Playwright page object
4. Track pass/fail, duration, errors
5. Generate HTML report in output/test_report.html
6. Print summary with pass count, fail count, total duration

**If tests fail:**
- Review the error message from output
- Ask user if tests should be updated or if there's an issue with the app
- Do NOT fix test logic - ask user what the correct behavior should be

---

### Phase 5: HTML Report Generation

The framework automatically generates `output/test_report.html` including:
- Test execution timestamp
- Total tests, passed, failed counts
- Per-test duration
- Error messages for failures
- Pass/fail status with visual indicators

Users can open the HTML file in any browser to view results.

---

## Framework Structure

```
project/
  ├── main.py                 # Generic test runner (do not edit)
  ├── constants.py            # All configuration & selectors (USER EDITS THIS)
  ├── tests/
  │   ├── test_login.py       # Sample test file
  │   ├── test_checkout.py    # Generated test files
  │   └── test_<category>.py  # More test files...
  ├── testcases/
  │   └── test_cases.xlsx     # Excel file with test case definitions (user provides)
  └── output/
      └── test_report.html    # Generated HTML report
```

---

## constants.py Structure

Users must provide/update:

```python
# Application under test
BASE_URL = "https://..."

# Browser settings
BROWSER_HEADLESS = False
BROWSER_VIEWPORT_WIDTH = 1280
BROWSER_VIEWPORT_HEIGHT = 900
BROWSER_TIMEOUT = 30000

# All element selectors (data-test, labels, roles, etc.)
SELECTORS = {
    "element_name": "[selector]",
    "another_element": "[selector]",
    ...
}

# Test credentials (if applicable)
DEFAULT_USERNAME = "..."
DEFAULT_PASSWORD = "..."

# Test data
TEST_FIRST_NAME = "..."
TEST_POSTAL_CODE = "..."

# Expected values for assertions
EXPECTED_PAGE_TITLE = "..."
EXPECTED_SUBTOTAL = "..."
```

---

## Important Rules

1. **No Hardcoding in Tests** - All constants go in constants.py
2. **No Test Logic in main.py** - main.py only orchestrates, doesn't test
3. **Modular Test Files** - Keep test files small (one test scenario per file or grouped by page/feature)
4. **Generic Framework** - Works for ANY web application (not SauceDemo-specific)
5. **Check Dependencies First** - Always validate uv, packages, files before proceeding
6. **Fail Gracefully** - If something is missing, tell user and STOP (don't guess or assume)
7. **Use constants Everywhere** - Never hardcode selectors, URLs, credentials, or data in test files

---

## Test Case Excel File Format

If users provide test cases in Excel:

| TC ID | Name | Steps | Expected | Priority | Setup | Data |
|-------|------|-------|----------|----------|-------|------|
| TC-001 | Login page loads | Navigate to BASE_URL | Page title matches, form visible | Critical | Clear cookies | N/A |
| TC-002 | Valid login | Fill username, password, click login | Redirects to dashboard | Critical | Clear cookies | standard_user / password123 |

---

## Session Notes

Before running tests, check if session memory has:
- `PLAN.md` file path (user may provide this after exploration)
- Updated `constants.py` with application-specific values
- List of test cases to implement

If using PLAN.md from session, convert it to test cases by mapping each TC-### scenario to a test function.

---

## Error Handling

### If dependency check fails:
```
STOP. Report exactly what's missing and how to fix it.
Do NOT attempt to install packages or modify the system.
```

### If test cases don't exist:
```
STOP. Ask user to provide Excel file or ask if I should explore.
Do NOT generate random test cases.
```

### If constants.py is incomplete:
```
STOP. List what's missing (e.g., BASE_URL, selectors for login form).
Ask user to update constants.py before continuing.
```

### If tests fail:
```
Report which tests failed and why.
Ask user if the failure is expected (app behavior change) or a test bug.
Do NOT auto-fix tests.
```

---

## Key Differences from Hard-coded Framework

| Aspect | This Framework | Hard-coded Script |
|--------|---|---|
| URL | In constants.py | In each test |
| Selectors | SELECTORS dict | Scattered in code |
| Credentials | constants.* | Hardcoded strings |
| Test Logic | In tests/test_*.py | In main.py |
| Browser Setup | main.py orchestrates | Each test repeats |
| Reports | HTML generated | Console only |
| Reusability | Works for any app | Single app only |
| Maintenance | Change constants.py | Edit all tests |

---

## Checklist Before Running Tests

- [ ] uv is installed
- [ ] Required Python packages installed (playwright, jinja2, openpyxl if Excel)
- [ ] constants.py has BASE_URL
- [ ] constants.py has all SELECTORS
- [ ] constants.py has test credentials/data
- [ ] Test cases exist (Excel in testcases/ or PLAN.md reviewed)
- [ ] Test files exist in tests/ folder (test_*.py)
- [ ] No hardcoded values in test files
- [ ] main.py is present (framework provided)
- [ ] testcases/ folder exists (may be empty initially)
- [ ] output/ folder exists

If all ✓, run: `uv run main.py`

---

## Interaction Protocol

When user says "run tests":

1. Validate dependencies → Report if anything missing
2. Check for test cases → Ask for Excel/PLAN.md if missing
3. Generate test files (if from PLAN.md)
4. Execute: `uv run main.py`
5. Report results + link to HTML report
6. Ask user what to do next (update tests, explore more, etc.)

When user says "explore [URL]":

1. Navigate to URL
2. Take snapshots of pages
3. Identify workflows
4. Create PLAN.md
5. Ask user to review PLAN.md before generating tests

When user updates constants.py:

1. Validate all required fields are present
2. Ask if ready to generate tests or run existing tests

---

## Session Management

Save to session memory:
- Current application URL under test
- List of test files created
- Status of test execution
- Any blockers or missing information
- PLAN.md (if created during exploration)

This allows the framework to pick up where it left off in the next conversation.
