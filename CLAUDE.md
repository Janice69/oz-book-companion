# Solve the Case: a Sherlock Holmes game

A detective game on *The Adventures of Sherlock Holmes* (public domain): players question
AI-played characters, collect clues quoted from the book, and accuse the culprit. A learning and
portfolio project, deployed on Cloudflare Workers.

## The owner

The owner is **not a software engineer**. Use plain English, explain a technical term the
first time it appears, and end each stage with a short "what just happened" summary.
Add new technical terms to `docs/learning/glossary.md`.

## Stack and commands

| | |
|---|---|
| Stack | TypeScript Cloudflare Worker (`src/`) · Workers AI · plain HTML/CSS/JS page (`public/`) · Vitest |
| Game content | `cases/cases.json` (suspects, clues, solutions) + `cases/adventures-of-sherlock-holmes.txt`, built into `src/generated/` by `scripts/build-cases.mjs` |
| Deploy target | Cloudflare Workers, by `.github/workflows/deploy.yml` on merge to `main`. See `docs/deploy.md`. |
| Install | `npm ci` |
| Run locally | `npm run dev` → <http://localhost:8787> (needs `npx wrangler login` for Workers AI) |
| Type check | `npm run typecheck` |
| Lint | `npm run lint` (and `ruff check .claude` for the Python safety hooks) |
| Unit and API tests | `npm test` (Workers AI is replaced by a stand-in) |
| Build check | `npm run check-deploy` (builds the Worker without deploying) |
| Browser tests | Plain-English tests in `tests/e2e/`, run with `/test-e2e` |

Every agent runs **type check, lint and tests** before saying any work is done.

## How work flows (the SDLC loop)

Run `/sdlc` for the whole loop, or each stage on its own:

1. **Requirements**: `/grill-me`, then `/to-spec` → `.scratch/<feature>/spec.md` · 👤 owner approves
2. **Design**: `/design` → `.scratch/<feature>/design.md` (+ `docs/adr/` when a decision is hard to reverse)
3. **Plan**: `/plan` → `.scratch/<feature>/plan.md` (+ tickets via `/to-tickets` for big work)
4. **Build**: `/build`, test-first with the `tdd` skill
5. **Test**: `/test`, then `/test-e2e`. Failures → `/fix-tests`, **max 3 tries**, then stop and ask.
6. **Review**: `/review`. Findings → fix → re-review, **max 2 rounds**.
7. **Document**: `/document`
8. **Release**: `/pr` · 👤 owner approves and merges
9. **Learn**: `/journal` and `/retro`

Everything for one feature lives in **one folder**: `.scratch/<feature>/`.
The rules every change must meet are in `DEFINITION_OF_DONE.md`.

**Work started from a GitHub issue** (the `claude` label or an `@claude` comment, see
`.github/workflows/claude.yml`): the issue body is the approved request. Use the issue
number in the folder name, `.scratch/<number>-<slug>/`, and link the issue in the PR.

## Rules

- Never read, print or commit secrets. `.env*` files are off-limits; use `.env.example` for names only.
- Never weaken a test to make it pass. Fix the code, or explain why the test is wrong.
- Never push to `main`. Work on a branch and open a pull request.
- Log with `console.error`/`console.warn` in the Worker only for failures, never questions or answers (see `CODING_STANDARDS.md`).
- Ask before adding a new dependency, and say why it's needed.
- Game rules (clues, budget, scoring) stay deterministic code with tests. The AI only plays characters.
- Never put a suspect's secret, the culprit or the solution in anything sent to the browser before the accusation (`publicCase` in `src/game.ts`, tested).
- Every clue and solution quote must be exact text from the story; `npm run build:cases` checks it.
- When stuck after the retry limit, stop. Write what was tried in `.scratch/<feature>/run-summary.md` and ask.

## Agent skills

### Issue tracker

GitHub issues on this repo, through the `gh` CLI. See `docs/agents/issue-tracker.md`.
Bigger work can still keep its spec, plan and notes in `.scratch/<feature>/`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the repo root, created when first needed. See `docs/agents/domain.md`.
