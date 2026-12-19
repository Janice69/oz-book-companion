# Solve the Case: a Sherlock Holmes detective game

Question the people from three real Sherlock Holmes stories, collect clues in your notebook,
and name the culprit. The characters are played by AI, but they can only draw on what happens
in Arthur Conan Doyle's text, so every clue you find is quoted from the book.

A learning and portfolio project, built with AI agents (see below) and running on Cloudflare.

## How a case plays

1. **Open a case file**: *The Blue Carbuncle*, *The Speckled Band* or *The Red-Headed League*.
2. **Interrogate** the people involved. You have 10 questions. The guilty one lies.
3. **Notebook**: when someone lets a clue slip, it is written down with the line from the story.
4. **Accuse**: name the culprit and say how you know. You score up to 40 for the right person and
   up to 60 for naming the key clues, then see what really happened.

## How it works

```mermaid
flowchart LR
    Book[The Adventures of Sherlock Holmes<br>public domain text] --> Build[build-cases.mjs<br>story up to the reveal, in passages]
    Cases[cases/cases.json<br>suspects, clues, solutions] --> Build
    Build --> Worker
    Player[Player's question] --> Page[Game page<br>public/]
    Page -->|/api/ask| Worker[Cloudflare Worker<br>src/]
    Worker --> Search[Find the 3 most relevant passages<br>BM25 search]
    Search --> Prompt[Character prompt<br>what they know, what they hide]
    Prompt --> AI[Workers AI model]
    AI --> Worker
    Worker -->|answer + clues found| Page
```

- **Retrieval-augmented generation (RAG):** for each question, the Worker searches the story for
  the most relevant passages and gives them to the AI with the character's brief, so answers stay
  grounded in the book. Suspects only see the story *before* Holmes reveals the answer.
- **Deterministic game rules:** clues, the question budget and scoring are plain code with unit
  tests, not AI judgement, so the game is fair and repeatable.
- **Guardrails:** question length limits, a per-visitor rate limit, and characters that refuse
  to step out of role.

## Run it yourself

You need Node.js 22 and a free Cloudflare account (for Workers AI).

```bash
npm install
npx wrangler login   # once
npm run dev          # http://localhost:8787
```

| Command | What it does |
|---|---|
| `npm test` | Unit and API tests (AI replaced by a stand-in; no account needed) |
| `npm run typecheck` / `npm run lint` | TypeScript and ESLint checks |
| `npm run check-deploy` | Builds the Worker and checks its settings without deploying |
| `npm run deploy` | Deploys to Cloudflare (CI does this on every merge to `main`) |

The AI model is a setting (`AI_MODEL` in `wrangler.jsonc`), so it can be swapped for any
[Workers AI text model](https://developers.cloudflare.com/workers-ai/models/).

## Adding a case

Add an entry to `cases/cases.json`: the story's start and end headings, the line where the
reveal begins, the suspects, clues with an exact quote from the story, and the solution. The
build checks that every quote really is in the story.

## Built with AI agents

This repo uses an agentic workflow: guardrails and stage commands for Claude Code in
`.claude/`, the rules agents follow in `CLAUDE.md`, and CI that re-checks every pull request.
Opening a GitHub issue with the `claude` label hands it to an agent, which opens a pull
request for review. See [docs/workflow.md](docs/workflow.md) and [HOW-TO-USE.md](HOW-TO-USE.md).

The earlier version of this repo, a question-answering bot for *The Wonderful Wizard of Oz*
with local models, is in the git history.
