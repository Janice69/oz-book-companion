# Changelog

What changed in each release, in plain English. Newest first. `/document` adds entries under **Unreleased**.

## Unreleased

### Added
- Auto-merge for the agent's pull requests (`agent-automerge.yml`): they merge by themselves once CI passes and the Claude review says "pass". Changes to workflows, agent rules and hooks, secrets and sign-in, deployment, database or data deletion, dependencies and the licence get a `needs-approval` label and wait for the owner.
- Agentic starter pack: agent guardrails, SDLC commands and skills, CI checks on every pull request, and a GitHub workflow where an issue labelled `claude` is picked up by an agent that opens a pull request.
### Changed
### Fixed
### Security
- The push-to-main guard (`.claude/hooks/guard.py`) now also blocks `git push origin feature main`, chained pushes such as `git push origin feature && git push origin main`, `--all`/`--mirror`, and `git -C <folder> push` to main.
- The agent activity log (`.claude/hooks/log_activity.py`) now hides the token in `Authorization: Bearer <token>`, not just the word "Bearer".
- Tests for both hooks in `.claude/hooks/tests/`, run by CI on every pull request.
