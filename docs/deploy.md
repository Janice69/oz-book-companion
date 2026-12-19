# Deploying, staging and rollback

<!-- STARTER: Fill in once the app is hosted. Today it only runs locally, and its AI models need a machine with a few GB of memory, so a static host or serverless Workers can't run it as-is. -->

## Environments
| Environment | URL | Used for | Data |
|---|---|---|---|
| Local | http://127.0.0.1:8000 | Building and testing | Test data only |
| Staging / UAT | <URL> | Checking before release | Test data only |
| Production | <URL> | Real users | Real data |

**Rule:** every change goes to staging first, passes the smoke test, and only then goes to production.

## Settings (names only, never values)
| Setting | Purpose | Where it is set |
|---|---|---|
| <`DATABASE_URL`> | <Database connection> | <Platform's environment settings> |

## Deploy steps
1. Merge the approved pull request into `main`.
2. <How the platform builds and deploys: e.g. "pushing to main deploys automatically">.
3. Run database changes if any (`docs/database-changes.md`).
4. Run the **smoke test** below.
5. Add the release to `CHANGELOG.md`: move items from Unreleased to a dated version.

## Smoke test (after every deploy)
- [ ] Health endpoint `<…/health>` reports healthy
- [ ] Sign in works
- [ ] Main page loads with data
- [ ] Save something, reload, and it's still there
- [ ] No new errors in the logs

`/deploy` runs this checklist with the browser and reports the results.

## Rollback
1. Redeploy the previous working version: <how, e.g. "revert the merge commit and push" or "pick the previous build in the portal">.
2. If a database change can't be undone automatically, follow its rollback step in `docs/database-changes.md`.
3. Run the smoke test again.
4. Open a bug issue describing what went wrong.
