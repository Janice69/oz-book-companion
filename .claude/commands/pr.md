---
description: Stage 8. Open a pull request with a full summary, an "Explained simply" section and the Definition of Done. The owner approves and merges.
argument-hint: <feature folder, e.g. .scratch/export-pdf>
---

Open a pull request for the feature in `$ARGUMENTS`.

1. Check `/test` passes and `$ARGUMENTS/review.md` has no open must-fix items. If not, stop and say so.
2. Push the branch. Pushing a feature branch is fine; **never push to `main`**.
3. Write the description using `.github/pull_request_template.md`:
   - **Explained simply:** 3–5 plain-English sentences for a non-engineer: what changed, why, and what to look at when reviewing.
   - **What changed:** grouped by part of the app.
   - **Links:** `$ARGUMENTS/spec.md`, `plan.md`, `review.md`, and the feature doc.
   - **Tests:** the final `/test` and `/test-e2e` results.
   - **Definition of Done:** the ticked checklist.
   - **Run summary:** retries used, anything left for the owner.
4. Create the pull request with the repo's tool (`gh pr create` on GitHub). If no tool is available, save the description to `$ARGUMENTS/pr.md` and tell the owner how to open it.
5. Set the feature's status to `in-review` in its `plan.md`.

**Never merge.** The owner reviews and merges.

Report: the pull request link (or `pr.md` path) and the "Explained simply" text.
