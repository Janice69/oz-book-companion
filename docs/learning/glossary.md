# Learning glossary

Technical terms, in plain English. Agents add new terms as they come up. (Terms about *your
app's subject*, such as "member", "claim" or "dashboard", go in `GLOSSARY.md` instead.)

Format: **Term**: what it is, in one sentence. *Like:* an everyday comparison.

**Git**: a tool that saves snapshots of your project, so you can see what changed and go back. *Like:* save points in a game.

**Branch**: a separate copy of the project's history to work on, without touching the main version. *Like:* a draft copy of a document.

**Pull request (PR)**: a request to merge a branch into the main version, where changes get reviewed first. *Like:* sending a draft to your manager for sign-off.

**Test**: code that checks other code does what it should. *Like:* a checklist an inspector ticks off.

**TDD (test-driven development)**: writing the test before the code, so you know exactly what "working" means. *Like:* writing the exam answer key before teaching the lesson.

**CI (continuous integration)**: a machine that re-runs all the checks on every pull request. *Like:* a second inspector who didn't build the thing.

**Environment variable**: a setting given to the app when it starts (like a database address or a secret key), kept out of the code. *Like:* a key handed over at the door instead of written on the wall.

**Hook**: a small script Claude Code runs automatically before or after each action. *Like:* a security guard checking every bag.

**RAG (retrieval-augmented generation)**: before the AI answers, the app looks up the most relevant pieces of a source text and hands them over with the question, so the answer rests on that text. *Like:* letting a witness check their diary before answering.

**BM25**: a classic way to rank passages by how many of the question's rarer words they contain. *Like:* a librarian who notices you said "ventilator", a word few pages use.

**Cloudflare Worker**: a small program that runs on Cloudflare's servers around the world whenever someone visits the site. *Like:* a clerk at every branch office instead of one head office.

**Workers AI**: Cloudflare's service for running AI models next to the Worker, paid per use with a free daily allowance. *Like:* hiring an actor by the scene.

**Rate limit**: a cap on how many requests one visitor can make in a period. *Like:* "one question per person at a time" at a press conference.
