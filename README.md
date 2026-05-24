# Lazytestai

An LLM-driven QA framework that explores your web application, generates modular test cases, self-heals failures, and produces a rich HTML report.

---

## Prerequisites

- [Python](https://www.python.org/downloads/) 3.11+
- [uv](https://docs.astral.sh/uv/getting-started/installation/) by Astral
- [Playwright](https://playwright.dev/python/docs/intro) CLI
- VS Code with your preferred LLM extension (Claude Code, GitHub Copilot, Codex)

---

## Setup

1. Clone the repo
2. Install dependencies
   ```
   uv sync
   playwright install
   ```
3. Fill in `constants.py` with your target URL, credentials, and test scenarios

---

## How to Use

Open VS Code, then paste this into your LLM chat to begin:

```
Please read agents.md and start.
```

The agent will take it from there.

---

## Running Tests Manually

After tests are generated:

```
uv run main.py
```

---

## Folder Structure

```
├── agents.md           # Agent instructions, decision flow, checklist
├── constants.py        # Your config — URL, credentials, scenarios
├── main.py             # Test runner entry point
├── README.md
│
├── testcases/          # Drop your Excel test cases here (optional)
│   └── skill.md
│
├── planner/            # LLM writes plan.md here after Run 1
│
├── tests/              # Generated pytest files live here
│   └── skill.md
│
└── output/             # HTML report + assets
    ├── skill.md
    ├── template.html
    └── assets/         # Screenshots and logs (gitignored)
```

---

## Workflow Overview

| Run | Condition | What happens |
|-----|-----------|--------------|
| Run 1 | No Excel in `testcases/` | LLM explores the site, writes `planner/plan.md` |
| — | After Run 1 | Review `planner/plan.md`, then trigger Run 2 manually |
| Run 2 | Excel exists, or plan.md verified | LLM generates tests, runs them, self-heals up to 3 times |

---

## Notes

- `output/assets/` is gitignored — screenshots and logs stay local
- `constants.py` contains sensitive credentials — never commit it
- Tests are modular by design so your QA team can read, edit, and extend them