# Feature docs

`/document` writes one file per feature here: `docs/features/<feature>.md`, using this template.

```md
# <Feature name>

**Status:** <live / in progress> · **Added:** <YYYY-MM-DD> · **Work folder:** `.scratch/<feature>/`

## What it does
<Two or three sentences, plain English, from the user's point of view.>

## How to use it
1. <Step>
2. <Step>

## Rules and limits
- <e.g. "Uploads up to 50,000 rows">

## How it works (for maintainers)
<Which parts of the code, which data, which outside services.>

## Tests that cover it
- Unit and integration: `<path>`
- Browser: `tests/e2e/<name>.md` / `<name>.spec.ts`
```
