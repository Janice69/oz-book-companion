---
description: Stage 5. Run every check (type check, lint, unit/integration tests, build, security scans) and report pass or fail in a form the next step can act on.
argument-hint: [feature folder, to save the report there]
---

Run the project's checks in this order, using the commands from `CLAUDE.md`. Run every check, even after a failure.

1. Type check
2. Lint
3. Unit and integration tests
4. Build
5. Dependency vulnerability check (`npm audit --audit-level=high`, or `pip-audit` for Python)
6. Secret scan: search the changed files (`git diff --name-only main`) for keys, tokens, passwords and private keys. Report file and line, **never the value**.

Then write the results as JSON, failures first. If `$ARGUMENTS` is a feature folder, also save it there as `test-report.json`:

```json
[
  {"check": "unit_tests", "passed": false, "command": "npm test", "error": "first useful error lines"},
  {"check": "type_check", "passed": true, "command": "npx tsc --noEmit"}
]
```

After the JSON, one plain-English line: "X of Y checks passed." If something failed, add "Next: /fix-tests".
