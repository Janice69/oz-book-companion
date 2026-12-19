---
description: Deploy to staging or production following docs/deploy.md, then run the smoke test and report. Never deploys to production without the owner's go-ahead.
argument-hint: <staging|production>
---

Deploy to `$ARGUMENTS` (default: staging).

1. Read `docs/deploy.md`. If it still has `<...>` placeholders for this environment, stop and ask the owner to fill them in.
2. **Production:** ask the owner to confirm first, and check that staging passed its smoke test for the same version.
3. Check: on `main`, everything committed, CI passing.
4. Apply database changes if any, following `docs/database-changes.md` (back up first).
5. Deploy using the steps in `docs/deploy.md`.
6. Run the **smoke test** checklist from `docs/deploy.md` in the browser. Take screenshots.
7. If the smoke test fails: tell the owner straight away and offer the rollback steps from `docs/deploy.md`. Don't roll back production without their go-ahead.
8. On success: move `CHANGELOG.md`'s Unreleased items under a dated version heading.

Report: the environment, the version (commit), each smoke-test item ✅/❌, and the next step.
