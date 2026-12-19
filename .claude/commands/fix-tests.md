---
description: Fix failing checks from /test or /test-e2e. Fixes the code, not the test. At most 3 attempts.
argument-hint: <feature folder> (reads test-report.json there) or paste the failures
---

Fix the failures in `$ARGUMENTS`.

Rules:
- Fix the **code**, not the test. Change a test only if it is clearly wrong against the spec, and say why.
- One failure at a time, starting at the top of the list.
- For a failure whose cause isn't obvious, use the `diagnosing-bugs` skill.
- **At most 3 attempts** for the whole set. After each attempt, rerun `/test` (and `/test-e2e` for browser failures).
- If anything still fails after 3 attempts, **stop**. Append to `.scratch/<feature>/run-summary.md`: what failed, what you tried, and your best guess at the cause. Then ask the owner.

Report: each failure → its cause → the fix (plain English), and the final pass/fail count.
