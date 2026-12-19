---
description: Run the whole closed loop (spec → design → plan → build → test → review → document → PR) for one feature, bug or chore. Stops only at the owner's two approvals or when a limit is hit.
argument-hint: <feature folder with an approved spec> | <feature|bug|chore> <short description>
---

Run the SDLC loop for: `$ARGUMENTS`

## Rules for the whole run
- **Two stops for the owner (👤):** approving the spec, and approving the pull request. Everything between runs without asking, unless a limit below is hit.
- **Limits:** `/fix-tests` at most 3 attempts; `/review` at most 2 rounds; and no more than **3 hours** of work or **40 commits** in one run. Hitting a limit → stop and report.
- **Never** push to `main`, merge, skip a failing check, or weaken a test.
- Keep `.scratch/<feature>/run-summary.md` up to date after every stage (template below). It's how the owner sees what happened while they were away.

## Stages

**0. Start.** Run `/prime`. Work out the feature folder (`.scratch/<slug>/`), creating it if needed.

**1. Requirements.** If `spec.md` exists with `Status: approved` (or `ready-for-agent`), skip to 2.
Otherwise, for a **feature**: run the `grilling` skill with the owner, then read `.claude/skills/to-spec/SKILL.md` and follow it, saving to `.scratch/<slug>/spec.md`.
👤 **Stop:** ask the owner to approve the spec. On approval, set `Status: approved`.
For a **bug** or **chore**, write a short `issue.md` instead: what, why, how we'll know it's done. No stop needed unless something is unclear.

**2. Design.** Features only: `/design .scratch/<slug>`.

**3. Plan.** `/plan <type> .scratch/<slug>`.

**4. Build.** `/build .scratch/<slug>`.

**5. Test.** `/test .scratch/<slug>`, then `/test-e2e` if anything visible changed. On failure → `/fix-tests` (limit 3) → retest.

**6. Review.** `/review .scratch/<slug>`. Must-fix findings → fix → `/test` → review again (limit 2 rounds).

**7. Document.** `/document .scratch/<slug>`. Then rerun `/test`, since docs changes can touch examples or settings.

**8. Release.** `/pr .scratch/<slug>`. 👤 **Stop:** the owner reviews and merges.

**9. Learn.** Run `/journal .scratch/<slug>`. Suggest the owner runs `/retro` (only they can start it).

## run-summary.md template

```md
# Run summary: <feature>

| Stage | Result | Notes |
|---|---|---|
| Requirements | ✅ approved <date> | |
| Design | ✅ | ADR 0003 created |
| Plan | ✅ 7 steps | |
| Build | ✅ 12 commits | |
| Test | ✅ after 1 fix | type error in export.ts |
| Review | ✅ round 2 | 1 must-fix fixed |
| Document | ✅ | |
| PR | ⏳ waiting for owner | <link> |

## Needs the owner
- <Anything left open, or "Nothing">

## Explained simply
<3–5 sentences>
```

When the run ends, for any reason, report the run summary.
