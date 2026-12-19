# Database changes (migrations) and backup

<!-- STARTER: Gap 9. Only needed when the app has a database. Fill in the commands for your stack. -->

A **migration** is a small script that changes the database's structure: adding a table or a column, for example.

## Every database change
1. **Plan it** in the feature's `plan.md`: what changes, and whether existing data needs to move.
2. **Prefer changes that can't break the running app.** Add new columns or tables first; remove old ones in a later release, once nothing uses them.
3. **Write the migration** with the project's tool: `<npx prisma migrate dev --name <change>>`.
4. **Test it** locally on a copy of realistic test data.
5. **Back up** staging, then apply: `<command>`. Smoke test.
6. **Back up** production, then apply: `<command>`. Smoke test.
7. **Write the rollback step** below *before* applying to production.

## This change's rollback
| Migration | How to undo it | Data that could be lost |
|---|---|---|
| <name> | <command or steps> | <none / what> |

## Backups
- Where: <platform backup feature / location>
- How often: <…>
- How to restore: <steps>. **Test a restore at least once**, before you need it.
