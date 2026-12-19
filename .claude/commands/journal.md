---
description: Stage 9. Write the learning-journal entry for a finished feature, and tick off roadmap concepts.
argument-hint: <feature folder, e.g. .scratch/export-pdf>
---

Write a learning-journal entry for the feature in `$ARGUMENTS`.

1. Read `spec.md`, `plan.md`, `run-summary.md` and the code changes.
2. Append to `docs/learning/journal.md`:

```md
## <YYYY-MM-DD>: <feature>
**What we built:** <2 sentences>
**New concepts:** <each with one plain-English line, linked to the glossary>
**What went wrong and how it was fixed:** <from run-summary.md; "Nothing" is fine>
**Questions to explore:** <1–3>
```

3. In `docs/learning/roadmap.md`, tick any concept this feature used for the first time, with the feature's name.
4. Make sure every new term is in `docs/learning/glossary.md`.

Report: the journal entry, and suggest `/quiz $ARGUMENTS` if the owner wants to check their understanding.
