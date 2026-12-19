# Coding standards

Read by `/review` (the `code-review` skill). These rules win over the review's general "code smell" checklist.

## General
- Small, clearly named functions and files. A name should say what the thing does.
- Follow the patterns already in the codebase. Don't introduce a second way of doing the same thing.
- No code that isn't used, and no "just in case" options the spec didn't ask for.

## Logging (app logs)
- Use the app's logger (one shared logger module), never `print` or `console.log` in app code.
- Levels: `error` (something failed and needs attention), `warn` (unexpected but handled), `info` (key business events: sign-in, record saved, export done), `debug` (local development only).
- Every error log says **what failed, where, and an ID to trace it** (request or record ID). Not the data itself.
- **Never log**: passwords, tokens, API keys, cookies, NRIC/FIN, full names with personal details, emails, financial data, or full request bodies. Log *that* a value was present (`email_present=true`), not the value.
- Errors are logged once, where they are handled. Don't log the same error at every level.

## Security
- Validate all input on the server, even if the browser already checks it.
- Database access through parameterised queries or the ORM. Never build SQL from strings.
- Secrets come from environment variables only. Names go in `.env.example`.
- Settings that change between environments are runtime environment variables, not values baked into the Docker image.
- Check permissions on the server for every action, not only by hiding buttons.

## Front end
- Every input has a label. Every button has text or an `aria-label`.
- Usable by keyboard alone. Visible focus.
- Colour is never the only way information is shown. Contrast meets WCAG 2.1 AA.
- No external fonts, scripts or CDNs if the app runs in a private network.

## Tests
- Test behaviour through public interfaces (see the `tdd` skill).
- Expected values come from the spec or a worked example, not recomputed the way the code does.
- A test name says what the user or caller can do ("user can export a dashboard as PDF").
