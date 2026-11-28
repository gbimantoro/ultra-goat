---
name: selfhosted-workers-deployment
description: "Deploy self-hosted Workers apps to Cloudflare via wrangler."
---

# Self-Hosted Workers App Deployment (wrangler CLI)

Deploying a repo like Mailflare to Cloudflare: the app declares D1/R2/Queues bindings in `wrangler.jsonc`, has its own DB-migration `/setup` flow, and the one-click "Deploy to Cloudflare" button just wraps what this skill does via CLI.

## Workflow

1. **Clone and read first.** User's fork if they have one, else upstream. Read `docs/deployment.md`, `wrangler.jsonc`, and `AGENTS.md`/`AGENTIC.md` before anything else. All resource names and binding names come from `wrangler.jsonc`.
2. **Auth.** Check `wrangler whoami` — an existing OAuth token may already work. If the user supplies an API token: export `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID` per command, and store the token in a `chmod 600` `.dev.vars`, loading it with `grep KEY .dev.vars | cut -d= -f2`. Never print, log, or pass it as a command argument.
3. **Verify token access** (the `/client/v4/tokens/verify` endpoint 404s — don't rely on it). Probe with `execute_code` + urllib: `GET /client/v4/accounts/{id}` (account read), `GET /client/v4/zones` (zone access), `GET /client/v4/accounts/{id}/workers/scripts/{name}` (404 = name free, 200 = exists).
4. **Provision resources before building**, exact names from config:
   ```bash
   wrangler d1 create <name>          # capture the returned UUID
   wrangler r2 bucket create <name>
   wrangler queues create <name>      # one per queue in config
   ```
   Then add `"database_id": "<uuid>"` to the local `wrangler.jsonc` D1 binding (account-specific — never commit).
5. **npm install — postinstall scripts are blocked by modern npm.** It will warn "install-scripts ... run `npm install-scripts approve`". esbuild and workerd binaries are dead until approved:
   ```bash
   npm install-scripts ls
   npm install-scripts approve esbuild workerd   # approve only what the build needs
   npm install                                    # re-run to execute scripts
   node_modules/.bin/esbuild --version            # verify
   ```
   Deny/skip native dev-only tools (node-gyp packages) the build doesn't need.
6. **Build via the app's own pipeline** (e.g. `npm run build` = migration bundle + framework build). Run in background and `process wait` — builds take minutes and foreground calls time out at ~420s.
7. **Secrets before/after deploy:** `npx wrangler secret put NAME` — if the Worker doesn't exist yet, non-interactive wrangler auto-creates an empty Worker and stores the secret; harmless.
8. **Deploy and verify:** `npx wrangler deploy`, then `curl -s -o /dev/null -w "%{http_code}" -L <url>` and fetch the setup page to confirm HTML renders. Expect harmless warnings about `workers_dev`/`preview_urls` defaults.
9. **Do NOT apply remote D1 migrations manually.** Apps in this class run their migrations through their own `/setup` (or admin "Update database") flow. Follow the app's docs; hand-running `wrangler d1 migrations apply --remote` can desync the app's migration history.

## Pitfalls

- **Oversized inline payloads get hard-blocked** ("command parser limit ... heredocs, giant one-liners"). Multi-line JSON to the CF API → use `execute_code` (urllib) or write a script file first.
- **One token for two roles:** docs for these apps usually ask for a deploy token + a runtime `CF_TOKEN` secret. Users often hand over one scoped token for both — accept it if scopes cover both, but note rotation advice afterward.
- **Long commands:** any `npm install`/build/deploy over ~2 min → `background=true`, then `process action=wait` (clamped to 180s — poll in a loop for long builds).
- **Verify the deployed URL yourself** (HTTP 200 + page content) before reporting success — the deploy log is not proof the app serves.
- App-specific details: `references/mailflare.md`.
