# Monitoring and turning problems into work

<!-- STARTER: Gap 7. This closes the outer loop: problems in the live app become new issues. -->

## What we watch
| Signal | Where to see it | Alert when |
|---|---|---|
| App errors (`error` logs) | <Platform log viewer> | <Any new error type, or more than N per hour> |
| Health endpoint | <Uptime check> | Fails twice in a row |
| Slow pages | <Logs or monitoring tool> | <e.g. over 3 seconds> |
| User feedback | <Email, form> | Any report |

## When something goes wrong
1. **Is it serious?** Users can't sign in, data is wrong or missing, or a security concern → roll back first (`docs/deploy.md`), then investigate.
2. **Create a bug issue** in `.scratch/` using the bug template. Include when it started, what users see, and the log lines, with personal data removed.
3. Run `/diagnosing-bugs` (or `/sdlc` with the bug issue) to find and fix the cause with a test that proves it.
4. After the fix, add what was learned to `docs/retros/`.

## Weekly check (5 minutes)
- [ ] Any new error types in the logs?
- [ ] Any dependency security alerts?
- [ ] Any user feedback not yet turned into an issue?
