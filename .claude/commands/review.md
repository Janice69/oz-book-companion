---
description: Stage 6. Review the branch against the spec, coding standards, security, tests and the Definition of Done.
argument-hint: <feature folder, e.g. .scratch/export-pdf>
---

Review everything on this branch since `main`, for the feature in `$ARGUMENTS`.

1. Run the `code-review` skill with fixed point `main` and spec `$ARGUMENTS/spec.md` (falling back to `plan.md`). It covers **Standards** (`CODING_STANDARDS.md`) and **Spec**.
2. Add three more checks, each reported under its own heading:
   - **Security:** run `/security-review` if it's available. Otherwise check for missing server-side permission checks, unvalidated input, string-built SQL, secrets, and personal data in logs.
   - **Tests:** are the plan's behaviours and edge cases actually tested? Would any test still pass if the code were broken? Any browser test missing for a visible change?
   - **Definition of Done:** go through `DEFINITION_OF_DONE.md` and mark each box ✅, ❌ or n/a.
3. Label each finding **must fix** (wrong behaviour, security, missing tests, a broken DoD item) or **consider** (judgement call).
4. Save the full report to `$ARGUMENTS/review.md`.

**Loop:** if there are must-fix findings, fix them, rerun `/test`, then review again. **At most 2 review rounds.** Anything still open after that goes to the owner, listed in `run-summary.md`.

Report: counts of must-fix and consider findings per heading, and the most serious one in plain English.
