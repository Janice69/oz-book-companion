---
description: Stage 4. Build from the plan, test-first, on a feature branch.
argument-hint: <feature folder, e.g. .scratch/export-pdf>
---

Build the plan in `$ARGUMENTS/plan.md`.

1. Make sure you're on a branch named after the feature (create `feature/<slug>`, `fix/<slug>` or `chore/<slug>` from `main` if not). Never work on `main`.
2. If `$ARGUMENTS/issues/` has tickets, read `.claude/skills/implement-spec/SKILL.md` and follow it instead. Otherwise follow the steps in order.
3. For each step, use the `tdd` skill: write one failing test at the agreed seam → see it fail → write just enough code → see it pass → next.
4. Write the browser test files the plan lists (`tests/e2e/<name>.md`, using `tests/e2e/README.md`'s format).
5. Run the type check and the affected tests often. At the end, run every command in the plan's **Proof it works**.
6. Commit in small steps with clear messages (`feat: …`, `fix: …`, `chore: …`, `test: …`).
7. Tick the plan's steps as you go. Add new technical terms to `docs/learning/glossary.md`.

Report: what was built (plain English), files changed (`git diff --stat main`), and the result of each proof command.
