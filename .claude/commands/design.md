---
description: Stage 2. Turn an approved spec into a short design, with a threat model and decision records.
argument-hint: <feature folder, e.g. .scratch/export-pdf>
---

Write the design for the feature in `$ARGUMENTS`.

1. Read `$ARGUMENTS/spec.md`, `docs/architecture.md`, `CODING_STANDARDS.md`, `GLOSSARY.md` and any related `docs/adr/`. Explore the code the feature will touch.
2. Write `$ARGUMENTS/design.md`:

```md
# Design: <feature>

## Approach
<How it will work, in plain English. Which parts of the app change.>

## Changes by part
| Part | Change |
|---|---|

## Data
<New or changed tables and fields. Does existing data move? → follow docs/database-changes.md.>

## Security and privacy
| What could go wrong | How we prevent it |
|---|---|
Personal data involved: <yes/no>. If yes → complete `docs/privacy-checklist.md`.

## Testing approach
<Which public interfaces (seams) get tested, and which user journeys get browser tests.>

## Options considered
<Only if there was a real choice.>
```

3. If a decision is **hard to reverse, surprising, and a real trade-off**, record it in `docs/adr/` using the `domain-modeling` skill's ADR format.
4. Update `docs/architecture.md` if the parts, outside services or threat model changed.
5. Check the design covers every user story and acceptance criterion in the spec. List any gaps.

Report: a 3–5 line plain-English summary of the design, any ADR created, and any gaps.
