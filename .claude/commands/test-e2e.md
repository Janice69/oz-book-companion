---
description: Stage 5. Run the plain-English browser tests in tests/e2e/ against the running app, with screenshots and an accessibility check.
argument-hint: [test file or folder, default tests/e2e/] [app URL, default http://localhost:3000]
---

Run browser (end-to-end) tests like a real user would.

1. Make sure the app is running locally (start it with the run command in `CLAUDE.md` if needed). Use test data only.
2. For each test file in `$ARGUMENTS` (default: every `.md` in `tests/e2e/` except README):
   - Read its **user story**, then do each **step** in the browser (Playwright browser tools).
   - Check every **Verify** line and every success criterion.
   - Take the screenshots it asks for. Save them to `tests/e2e/screenshots/<test-name>/` (git-ignored).
   - **Accessibility:** on each page visited, check that inputs have labels, buttons have names, the page works with the keyboard (Tab through it), and nothing relies on colour alone.
3. If a test fails, stop that test and record exactly which step failed and what you saw.
4. If the project has coded browser tests (`playwright.config.*`), also run `npx playwright test`.

Report as JSON, failures first:

```json
[{"test": "upload-csv", "passed": false, "failed_step": "4. Verify the table shows 12 rows", "saw": "table shows 0 rows", "screenshots": ["…"]}]
```

Then one plain-English line: "X of Y browser tests passed."
