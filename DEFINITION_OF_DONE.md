# Definition of Done

A change is done only when **every** box is ticked. `/review` and `/pr` check this list.

## Built right
- [ ] Matches the approved spec (`.scratch/<feature>/spec.md`) and its acceptance criteria
- [ ] Nothing extra was built that the spec didn't ask for
- [ ] Follows `CODING_STANDARDS.md`

## Tested
- [ ] New behaviour has unit or integration tests, written test-first where possible
- [ ] Type check, lint and all tests pass locally
- [ ] Browser (end-to-end) tests pass for any change people can see or click
- [ ] Accessibility checked for UI changes (keyboard, labels, contrast)
- [ ] CI passes on the pull request

## Safe
- [ ] No secrets in code, logs, tests or commits
- [ ] No personal data in logs
- [ ] Dependency check shows no high or critical vulnerabilities (or each is explained)
- [ ] `/review` found no serious issues, or each is explained
- [ ] Privacy checklist reviewed if the change touches personal data (`docs/privacy-checklist.md`)
- [ ] Database change follows `docs/database-changes.md`, if there is one

## Documented
- [ ] `CHANGELOG.md` updated
- [ ] Feature doc in `docs/features/` added or updated
- [ ] `docs/user-guide.md` updated if users see a difference
- [ ] New settings listed in `.env.example`, with names only

## Reviewed by a person
- [ ] Pull request has an "Explained simply" section
- [ ] 👤 Owner approved the pull request, or it was the agent's own PR and `agent-automerge.yml` merged it (see "Auto-merge" in `docs/afk.md`)
