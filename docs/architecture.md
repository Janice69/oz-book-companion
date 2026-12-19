# Architecture

<!-- STARTER: /design keeps this up to date. Keep it to one page. -->

## In one sentence
One Cloudflare Worker serves the game page (static files in `public/`) and a small JSON API (`src/`) that asks a Workers AI model to play each character, grounded in passages of the original story. No database, no sign-in.

## Parts
| Part | What it does | Where in the code |
|---|---|---|
| Game page | Case list, interviews, notebook, accusation, verdict | `public/` |
| API | `GET /api/cases`, `POST /api/ask`, `POST /api/accuse` | `src/index.ts` |
| Game rules | Prompts, clue detection, scoring, what the browser may see | `src/game.ts` |
| Search | BM25 keyword search over a story's passages | `src/search.ts` |
| Case content | Suspects, clues and solutions, checked against the book at build time | `cases/`, `scripts/build-cases.mjs` |

## How a request flows
Browser → `POST /api/ask` → rate limit per visitor → find 3 story passages for the question → build the character prompt (what they know; the culprit's secret) → Workers AI → tidy the answer → match clue triggers → answer and new clues back to the browser. Game progress lives in the browser's session storage; the Worker keeps nothing.

## Outside services
| Service | Why | Data sent |
|---|---|---|
| Cloudflare Workers AI | Plays the characters | The player's question and up to 6 earlier turns with that character; not stored by the app |
| Google Fonts | Victorian typefaces | Standard font requests from the browser |

## Security and threat model
<!-- Updated by /design for every feature that changes data, sign-in or outside services. -->
| What could go wrong | How we prevent it |
|---|---|
| Players read the answer from the network | Secrets, culprit and solution never leave the Worker before an accusation (`publicCase`, tested) |
| Someone runs up the Workers AI bill | Per-visitor rate limit (20 questions a minute), 300-character questions, 180-token answers, short history |
| Prompt injection ("ignore your instructions") | Characters are told to stay in role; game rules and scoring are code, so a broken character can't change a score |
| Secrets leak | No secrets in the Worker; Cloudflare token only in GitHub secrets; secret scan in CI |
| Fake or tampered input | Every field validated server-side; unknown cases and suspects rejected |

## Key decisions
See `docs/adr/`.
