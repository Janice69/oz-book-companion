# Architecture

<!-- STARTER: /design keeps this up to date. Keep it to one page. -->

## In one sentence
A FastAPI web server that serves a plain HTML/JS chat page and answers questions with local AI models over passages from one public domain book. No database, no sign-in, no outside AI service.

## Parts
| Part | What it does | Where in the code |
|---|---|---|
| <Web front end> | <Pages people use> | `<src/app/>` |
| <API> | <Reads and saves data, checks permissions> | `<src/app/api/>` |
| <Database> | <Stores records> | `<prisma/schema.prisma>` |
| <Sign-in> | <Who the user is> | `<…>` |

## How a request flows
<Browser → sign-in check → API route → database → response. Note anything unusual.>

## Outside services
| Service | Why | Data sent |
|---|---|---|
| Hugging Face Hub | Downloads the model files on first run | Nothing from users; only model download requests |

## Security and threat model
<!-- Updated by /design for every feature that changes data, sign-in or outside services. -->
| What could go wrong | How we prevent it |
|---|---|
| Someone sees data they shouldn't | <Server-side permission check on every route> |
| Secrets leak | <Environment variables only; secret scan in CI> |
| Fake or tampered input | <Server-side validation> |
| <…> | <…> |

## Key decisions
See `docs/adr/`.
