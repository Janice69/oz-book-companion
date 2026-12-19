# Browser tests (end-to-end)

Each `.md` file here is one browser test, written in plain English so anyone can read it.
`/test-e2e` runs them in a real browser and takes screenshots as proof. Screenshots go to
`tests/e2e/screenshots/`, which is not saved in git.

For tests that CI should also run, the most important journeys can be turned into
Playwright code (`tests/e2e/<name>.spec.ts`). See the comment at the end of this file.

## Format

```md
# Browser test: <name>

## User story
As a <type of user>, I want to <goal>, so that <benefit>.

## Before starting
- Signed in as: <test account role>, never a real person's account
- Test data: <what must exist>

## Steps
1. Go to <page>
2. Take a screenshot of the starting page
3. Click <button name>
4. Type "<text>" into <field label>
5. **Verify** <what should be visible>
6. Take a screenshot of the result

## Success criteria
- <Checkable outcome>
- No errors in the browser console
- The page can be used with the keyboard alone
```

<!--
Coded version (optional, for CI): npm i -D @playwright/test@1 @axe-core/playwright@4.14.1
then write tests/e2e/<name>.spec.ts. Include an accessibility check:
  import AxeBuilder from '@axe-core/playwright';
  const results = await new AxeBuilder({ page }).analyze();
  expect(results.violations).toEqual([]);
-->
