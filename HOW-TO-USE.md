# Agentic starter: how to use it

A ready-made setup for building apps with AI agents, from idea to release, as a **closed
loop**: every stage checks its own work, failures loop back to be fixed, and lessons feed into
the next round. It's written for someone who **isn't a software engineer**.

## Start a new app

1. **Copy the pack** into the new app's folder (the `.` copies hidden files too):

   ```bash
   cp -R agentic-starter/. my-new-app/
   ```

2. **Turn on version history**, if the app doesn't have it yet: `git init -b main`
3. **Fill in `CLAUDE.md`**: open Claude Code in the app and say *"Help me fill in CLAUDE.md"*. Every `<...>` needs an answer.
4. Delete the `<!-- STARTER: ... -->` comments as you fill things in.

## Build something

| You want to… | Type |
|---|---|
| Do the whole loop for a feature | `/sdlc feature <what you want>` |
| Fix a bug | `/sdlc bug <what's wrong>` |
| Talk an idea through first | `/grill-me` |
| Run one stage | `/design`, `/plan`, `/build`, `/test`, `/test-e2e`, `/review`, `/document`, `/pr` |
| Deploy | `/deploy staging`, then `/deploy production` |
| Find out what a project is | `/prime` |
| Hunt down a tricky bug | `/diagnosing-bugs` |
| Leave it running while you're away | see `docs/afk.md` |

**You approve twice:** the spec (what will be built) and the pull request (what was built).

## Fix issues from GitHub

Open an issue with the **Bug**, **Feature** or **Chore** template. Those templates add the
`claude` label, which starts `.github/workflows/claude.yml`: Claude reads the issue, works on
a new branch, runs the checks, and opens a pull request for you to review. You can also write
`@claude <what to do>` in any issue or pull request comment. To file an issue *without*
starting the agent, remove the `claude` label before submitting, or use a blank issue.

Only people with write access to the repo can start it, so strangers' issues on a public repo
won't spend your budget.

If CI fails on a pull request Claude opened, `.github/workflows/ci-autofix.yml` asks Claude to
fix it on the same branch, at most 3 times. The whole flow is drawn in `docs/workflow.md`.

**One-time setup per repo:**
1. Install the Claude GitHub app on the repo: <https://github.com/apps/claude>
2. In the repo's **Settings → Secrets and variables → Actions**, add **one** secret:
   - `CLAUDE_CODE_OAUTH_TOKEN`: run `claude setup-token` on your computer and paste the result. Uses your Claude plan.
   - or `ANTHROPIC_API_KEY`: an API key from the Claude Console. Billed per use.
3. Make sure a label called `claude` exists (Issues → Labels).

## Learn as you go

| You want to… | Type |
|---|---|
| Understand a file, term or error | `/explain <it>` |
| "Wait, I'm lost" | `/wait-what` |
| Check you understood a feature | `/quiz` |
| See what you've learned | `docs/learning/journal.md`, `roadmap.md`, `glossary.md` |
| A full course on a topic | `/teach <topic>`, run in a **separate learning folder**, not inside an app (it creates lesson files) |

Claude explains its reasoning as it works (the **Explanatory** style, set in `.claude/settings.json`).
To learn by doing, change `"outputStyle"` there to `"Learning"`: Claude then leaves small, safe parts for you to write.

## What's inside

```
CLAUDE.md                 ← instruction manual for agents (fill in per app)
DEFINITION_OF_DONE.md     ← checklist every change must pass
CODING_STANDARDS.md       ← rules the reviewer checks, incl. logging and security
CHANGELOG.md              ← what changed, in plain English
.scratch/                 ← one work folder per feature: spec → design → plan → review → run summary
docs/
  architecture.md         ← parts of the app and the threat model
  adr/                    ← decision records (created when needed)
  features/  user-guide.md
  deploy.md               ← environments, deploy, smoke test, rollback
  operations.md           ← monitoring, and turning problems into new work
  privacy-checklist.md    ← personal data
  database-changes.md     ← migrations, backup, rollback
  afk.md                  ← running agents while you're away
  learning/  retros/
tests/e2e/                ← plain-English browser tests
.github/                  ← CI, issue templates, PR template
.mcp.json                 ← browser tool for /test-e2e (Playwright, fixed version)
.claude/
  settings.json           ← guardrails: allow / ask / deny lists + hooks
  hooks/guard.py          ← blocks dangerous actions (rm -rf, push to main, reading .env, …)
  hooks/log_activity.py   ← records every agent action in logs/agent/ (secrets masked)
  commands/               ← the stage commands
  skills/                 ← Matt Pocock's skills (MIT), copied unchanged
```

## Safety, in short
- Agents can't read `.env` secrets, delete folders, rewrite history or push to `main`. `guard.py` blocks these, and it can't be edited by agents.
- Installing packages and pushing need your OK (the `ask` list).
- Every agent action is logged in `logs/agent/` (not saved in git).
- CI re-runs every check, plus a secret scan and a vulnerability check, on each pull request.

Where every file came from: `SOURCES.md`.
