# How work flows in this repo, end to end

You write what you want; agents build, test and fix it; you approve twice.

```mermaid
flowchart LR
    Idea[You: idea or problem] --> Issue[GitHub issue<br>Bug / Feature / Chore template]
    Issue -->|claude label| Agent[Claude agent<br>claude.yml]
    Agent -->|plan, code, tests| PR[Pull request]
    PR --> CI[CI checks<br>secrets, lint, tests, vulnerabilities]
    CI -->|red| Fix[Claude fixes CI<br>ci-autofix.yml, max 3 tries]
    Fix --> CI
    CI -->|green| Review[Automatic code review]
    Review -->|@claude in a comment| Agent
    Review --> You[You: approve and merge]
    You --> Deploy[Deploy to Cloudflare<br>deploy.yml]
```

| Step | Who | Where |
|---|---|---|
| Describe the work | You | New issue with a template (adds the `claude` label) |
| Build it | Claude | `.github/workflows/claude.yml`, following `CLAUDE.md` and `/sdlc` |
| Check it | GitHub Actions | `.github/workflows/ci.yml` |
| Fix red checks | Claude | `.github/workflows/ci-autofix.yml` (only on `claude/` branches) |
| Review it | Code reviewer bot, then you | The pull request. Write `@claude <change>` to ask for changes |
| Ship it | You, then GitHub Actions | Merge; `.github/workflows/deploy.yml` deploys and smoke-tests |

**Bigger features:** talk them through first on your computer with `/grill-me`, then `/to-spec`
and `/to-tickets` turn the result into GitHub issues the agent can take one at a time.

**Limits that keep costs and risk down:** only people with write access can start an agent;
agents never push to `main` or merge; CI auto-fix stops after 3 tries; each agent run has a
turn limit. Setup steps are in `HOW-TO-USE.md`, "Fix issues from GitHub".
