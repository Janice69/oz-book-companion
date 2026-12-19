# Oz Book Companion

A small local RAG chatbot for *The Wonderful Wizard of Oz*: ask a question, get an answer
from the book with the chapter passage it came from. A learning and portfolio project.

## The owner

The owner is **not a software engineer**. Use plain English, explain a technical term the
first time it appears, and end each stage with a short "what just happened" summary.
Add new technical terms to `docs/learning/glossary.md`.

## Stack and commands

| | |
|---|---|
| Stack | Python 3.12 · FastAPI · sentence-transformers (MiniLM) · Hugging Face transformers (MiniLM SQuAD reader, FLAN-T5) · plain HTML/CSS/JS in `static/` |
| Deploy target | None yet; runs locally. All AI models run on the local CPU. |
| Install | `pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu` |
| Run locally | `./start.ps1` (Windows) or `python split_passages.py && uvicorn app:app` → <http://127.0.0.1:8000> |
| Type check | None (no type checker set up) |
| Lint | `ruff check .` (rules in `ruff.toml`) |
| Unit and API tests | `python -m pytest -q` (uses a stand-in model, fast) |
| Real-model check | `python check_chatbot.py` (downloads and runs the real models; slow, run by hand) |
| Browser tests | Plain-English tests in `tests/e2e/`, run with `/test-e2e` |

Every agent runs **lint and tests** before saying any work is done.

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
- Log with Python's `logging` module, never `print` in app code (`print` is fine in the command-line scripts). Never log personal data or users' questions in full (see `CODING_STANDARDS.md`).
- Ask before adding a new dependency, and say why it's needed. PyTorch is large: never add GPU-only packages.
- Answers must stay grounded in the book: keep the "not enough evidence" refusal working (`check_chatbot.py` tests it).
- When stuck after the retry limit, stop. Write what was tried in `.scratch/<feature>/run-summary.md` and ask.

## Agent skills

### Issue tracker

GitHub issues on this repo, through the `gh` CLI. See `docs/agents/issue-tracker.md`.
Bigger work can still keep its spec, plan and notes in `.scratch/<feature>/`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the repo root, created when first needed. See `docs/agents/domain.md`.
