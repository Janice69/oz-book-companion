# Deploying, staging and rollback

## Environments
| Environment | URL | Used for | Data |
|---|---|---|---|
| Local | http://localhost:8787 (`npm run dev`) | Building and testing | No stored data |
| Production | `https://sherlock-solve-the-case.<your-subdomain>.workers.dev` | Public portfolio | No stored data |

There is no staging environment yet: CI runs every test and a build check on each pull request
before anything reaches `main`.

## One-time setup (owner)
1. Create a free Cloudflare account and open **Workers & Pages** once, which picks your `workers.dev` subdomain.
2. Create an API token: **My Profile → API Tokens → Create Token → "Edit Cloudflare Workers"** template.
3. In GitHub: **Settings → Secrets and variables → Actions**, add the secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` (the account ID is on the Workers & Pages overview).
4. Add the repository **variable** `WORKERS_SUBDOMAIN` with your subdomain, so the smoke test checks the right address.

## Settings (names only, never values)
| Setting | Purpose | Where it is set |
|---|---|---|
| `AI_MODEL` | Workers AI model that plays the characters | `wrangler.jsonc` (`vars`) |
| `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` | Let GitHub Actions deploy | GitHub repo secrets |

## Deploy steps
1. Merge the approved pull request into `main`.
2. `.github/workflows/deploy.yml` installs, runs the tests, and runs `wrangler deploy`.
3. It then runs the smoke test below.
4. Add the release to `CHANGELOG.md`.

## Smoke test (after every deploy)
- [ ] `/api/cases` lists the three cases (automatic in the deploy workflow)
- [ ] The home page loads and a case opens
- [ ] A question to a suspect gets an in-character answer
- [ ] No new errors in **Workers & Pages → sherlock-solve-the-case → Logs**

## Costs
Workers (100,000 requests a day) and Workers AI (a daily free allowance of "neurons") have free
tiers. Each question uses one AI call. The rate limit in `wrangler.jsonc` caps each visitor at
20 questions a minute. Check usage under **AI → Workers AI** in the dashboard.

## Rollback
1. In the dashboard: **Workers & Pages → sherlock-solve-the-case → Deployments**, choose the previous version and **Rollback**. Or run `npx wrangler rollback`.
2. Then revert the merge on GitHub so `main` matches what is live.
3. Run the smoke test again, and open a bug issue describing what went wrong.
