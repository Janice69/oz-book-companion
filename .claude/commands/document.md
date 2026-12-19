---
description: Stage 7. Update the docs so they match what was actually built (feature doc, user guide, changelog, settings, architecture).
argument-hint: <feature folder, e.g. .scratch/export-pdf>
---

Update the documentation for the feature in `$ARGUMENTS`. Write from the **actual code** (`git diff main`), not only the plan, so the docs match what was built.

1. **Feature doc:** create or update `docs/features/<feature>.md` from the template in `docs/features/README.md`.
2. **User guide:** if users see a difference, add or update the steps in `docs/user-guide.md`.
3. **Changelog:** add a plain-English line under **Unreleased** in `CHANGELOG.md` (Added, Changed, Fixed or Security).
4. **Settings:** add any new environment variable to `.env.example` (name and comment only, never a value) and to the settings table in `docs/deploy.md`.
5. **Architecture:** update `docs/architecture.md` if parts, outside services or the threat model changed.
6. **Database:** if there's a migration, fill in its rollback row in `docs/database-changes.md`.
7. **Check:** read each updated doc against the code. Every step in the user guide must match the real screen and button names.

Report: each file updated and one line on what changed.
