# Running agents while you're away (AFK)

AFK means: you write and approve the request, the agent runs the loop alone, and you come back
to a pull request to review. The **two approvals stay with you**: the spec before, the pull
request after.

## Before any AFK run
- [ ] The spec is approved (`Status: approved` in `.scratch/<feature>/spec.md`), or the issue has clear "Done when" lines.
- [ ] The test commands in `CLAUDE.md` are filled in and pass on `main`.
- [ ] `.claude/settings.json` guardrails are in place, **unchanged**.
- [ ] Only test data is reachable from your machine or the environment.
- [ ] **The folder is trusted:** open Claude Code in it once (`claude`) and accept the trust question. Until then, Claude ignores the project's allow list, and the run stalls on the first command.
- [ ] **The command-line tool is signed in:** `claude auth login`. For long or scheduled unattended runs, `claude setup-token` creates a longer-lasting sign-in.

## Option 1: on your laptop, unattended (works with any repo)

Run it in its own copy of the project (a git **worktree**), so your own work isn't touched:

```bash
git worktree add ../myapp-afk -b feature/<slug>
```

```bash
cd ../myapp-afk && claude -p "/sdlc .scratch/<slug>" --permission-mode acceptEdits --max-budget-usd 10 --mcp-config .mcp.json
```

- `-p` runs without a chat window. The run summary lands in `.scratch/<slug>/run-summary.md`.
- `--max-budget-usd 10` is a hard spending cap: the run stops when it's reached. Pick a figure you're comfortable with.
- `--mcp-config .mcp.json` loads the browser tool that `/test-e2e` needs.
- `acceptEdits` lets it change files without asking. **Commands still follow `.claude/settings.json`**: the allow list runs, the deny list and `guard.py` block, and anything in the `ask` list (e.g. `npm install`, `git push`) stops the run, which is the point.
- **Never** add `--dangerously-skip-permissions`. `guard.py` blocks it anyway.
- To allow pushing the feature branch in AFK runs, add `"Bash(git push -u origin feature/:*)"` to `allow` in your own `.claude/settings.local.json`. Pushing to `main` stays blocked by `guard.py`.

## Option 2: in the cloud (GitHub repos only)

The agent runs in a sandbox away from your laptop, then opens a pull request:
- **Claude GitHub app:** mention `@claude` on an issue that uses the feature, bug or chore template, and ask it to run `/sdlc`.
- **Claude Code cloud sessions or `/schedule`:** start the run from the Claude app.


## Auto-merge, and what still needs you
`.github/workflows/agent-automerge.yml` merges the agent's own pull requests by itself once CI
passes and the Claude review ("Claude review") gives a "pass" verdict.
It never merges:
- **a PR you opened yourself**: you merge those;
- **anything critical** (the "ask the owner first" list, narrowed on 19 Dec 2026):
  - secrets, sign-in and permissions code, and workflow changes that use secrets or add permissions;
  - the safety guardrails themselves: `.claude/hooks/`, `.claude/settings.json`, the auto-merge gate
    and the agent and review workflows;
  - deleting data (`DROP`, `TRUNCATE`, `DELETE FROM`), deleting a repository or changing who can see it;
  - production deployment and hosting files (Dockerfile, compose, Caddyfile, Vercel, Cloudflare,
    deploy workflows, `infra/`);
  - a new dependency or a major version upgrade (minor and patch bumps merge by themselves).
  These get the **`needs-approval`** label, you're assigned, and a comment says why. Review and
  merge them yourself. Anything that costs money is caught by the AI review below, since a diff
  can't show a bill;
- **a PR the AI reviewer flags** as "changes needed" (its check fails) or "owner should decide"
  (it adds `needs-approval`).

The list lives in `.github/scripts/automerge_gate.py` (`SENSITIVE_PATHS`), with tests in
`.github/scripts/tests/`. Files only this repo knows are sensitive go in `EXTRA_SENSITIVE_PATHS`
in `agent-automerge.yml`. Changing either is itself on the list. To switch auto-merge off, disable the
"Agent auto-merge" workflow in the repository's **Actions** tab.

## Limits (from /sdlc)
At most 3 test-fix attempts, 2 review rounds, about 3 hours, or 40 commits per run. Hitting
any limit stops the run and writes what's left to `run-summary.md`.

## When you come back
1. Read `.scratch/<feature>/run-summary.md`. Start with **Needs the owner**.
2. Read the pull request's **Explained simply** section.
3. Check the agent activity log if something looks odd: `logs/agent/<date>-<session>.jsonl`.
4. Approve and merge, or comment and run `/sdlc` again.
