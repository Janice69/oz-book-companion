# Where each file came from

| Path | Source | Version | Changes | Licence |
|---|---|---|---|---|
| `.claude/skills/` (19 skills: `grill-me`, `grilling`, `grill-with-docs`, `domain-modeling`, `to-spec`, `to-tickets`, `implement`, `implement-spec`, `tdd`, `codebase-design`, `code-review`, `diagnosing-bugs`, `retro`, `writing-for-agents`, `handoff`, `teach`, `wait-what`, `setup-matt-pocock-skills`, `git-guardrails-claude-code`) | [mattpocock/skills](https://github.com/mattpocock/skills) | Commit `349eb107553f051004ac8fb48323ba4e0e804193` (2026-12-18) | **None.** Copied unchanged; `agents/openai.yaml` files left out. All files read before adding: no hooks, no tracking, no install scripts. | MIT (`.claude/MATT-POCOCK-LICENSE.txt`) |
| `docs/agents/issue-tracker.md`, `docs/agents/domain.md` | Matt Pocock's `setup-matt-pocock-skills` templates (local-markdown tracker, single context) | Same commit | None | MIT |
| `.claude/commands/plan.md`, `test.md`, `test-e2e.md`, `fix-tests.md`, `prime.md`, `pr.md`, and the plain-English browser-test format | **Ideas** from IndyDevDan's Tactical Agentic Coding course (tac-5): plan templates with validation commands, JSON test reports, an auto-fix loop, and markdown browser tests | — | **Rewritten in our own words.** No course text copied, because the course is paid and private. | Own work |
| `.claude/hooks/guard.py` | Idea from tac-5's `pre_tool_use.py` and Matt Pocock's `git-guardrails-claude-code` | — | Rewritten. Actually blocks (no `\|\| true`), allows feature-branch pushes, blocks pushes to `main`. Tested against 19 cases. | Own work |
| `.claude/hooks/log_activity.py` | Idea from tac-5's activity logging | — | Rewritten. Masks secrets and never records file contents. | Own work |
| Everything else (`CLAUDE.md`, `/sdlc`, `/design`, `/build`, `/review`, `/document`, `/deploy`, `/explain`, `/quiz`, `/journal`, docs templates, CI, issue templates) | New | — | — | Own work |

Pinned outside tools: `@playwright/mcp@0.0.88` (`.mcp.json`), gitleaks `v8.30.1` (CI),
`@axe-core/playwright@4.14.1` (suggested in `tests/e2e/README.md`).

**Updating Matt Pocock's skills:** compare against a newer commit, read what changed, then
copy the new files and update the commit above.
