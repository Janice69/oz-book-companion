---
description: Stage 3. Write a step-by-step build plan (feature, bug or chore) that an agent can follow without asking questions.
argument-hint: <feature|bug|chore> <feature folder or short description>
---

Write a plan. Do **not** build anything yet.

Input: `$ARGUMENTS`. The first word is the type: `feature`, `bug` or `chore`. The rest is a
`.scratch/<feature>/` folder or a short description. With only a description, create
`.scratch/<slug>/` and write the description to `issue.md` first.

1. Read the folder's `spec.md` and `design.md` (if they exist), `CLAUDE.md` and `CODING_STANDARDS.md`, then explore the relevant code. Follow existing patterns.
2. **Bug:** reproduce or locate the bug first. Find the root cause, and plan the smallest fix that solves it.
   **Chore:** keep the plan short.
3. Write `.scratch/<feature>/plan.md`, replacing every `<...>`:

```md
# Plan (<feature|bug|chore>): <name>

**Status:** ready-for-agent

## What and why
<Plain English. For a bug: what happens, what should happen, the root cause.>

## Acceptance criteria
- [ ] <Specific, checkable result>

## Files
<Existing files to change, and why. New files under "New".>

## Steps
<Numbered, in order. Foundations first. Each step names the test to write first (tdd).>

## Tests
- Unit and integration: <behaviours to prove, at which seams>
- Edge cases: <empty input, too large, no permission, …>
- Browser: <user journeys> → `tests/e2e/<name>.md`
  (Write a browser test for any change people can see or click.)

## Proof it works
<Exact commands, every one must pass. Always include the type check, lint and tests from CLAUDE.md, plus /test-e2e for UI changes.>

## Risks and notes
<New dependencies (and why), database changes, settings to add to .env.example.>
```

4. For large work (more than about a day, or several independent parts), also read `.claude/skills/to-tickets/SKILL.md` and follow it to split it into tickets in `.scratch/<feature>/issues/`.

Report: the plan's path, the number of steps, and anything that needs the owner's decision.
