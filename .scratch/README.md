# Work folders

The local issue tracker: **one folder per feature, bug or chore**, holding everything about it
from idea to pull request. (The `.scratch` name comes from Matt Pocock's skills. Everything
here **is** saved in git; it's the history of why things were built.)

```
.scratch/<feature>/
├── issue.md          ← the request (bugs and chores; features start with spec.md)
├── spec.md           ← requirements (/to-spec), approved by the owner
├── design.md         ← how it will work (/design)
├── plan.md           ← build steps (/plan)
├── issues/NN-*.md    ← tickets, for big work (/to-tickets)
├── test-report.json  ← latest /test results
├── review.md         ← /review findings
├── pr.md             ← PR description, if it couldn't be opened automatically
└── run-summary.md    ← what happened in each stage, and what needs the owner
```

Each file has a `Status:` line near the top:
`needs-triage` → `ready-for-agent` → `in-progress` → `in-review` → `done` (or `wontfix`).

## Starting a new piece of work

Make the folder and write `issue.md` with this template, or just run `/sdlc <feature|bug|chore> <description>`:

```md
# <feature|bug|chore>: <title>

**Status:** needs-triage

## What and why
<For a bug: what happened, what should happen, steps to make it happen again.>

## Done when
- [ ] <checkable result>

## Personal data involved?
<No / Yes / Not sure>
```
