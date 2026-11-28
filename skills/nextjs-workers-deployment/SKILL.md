---
name: nextjs-workers-deployment
description: Deploy Next.js apps to Cloudflare Workers via OpenNext.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [cloudflare, workers, nextjs, opennext, deploy, ssr]
    related_skills: [wrangler, cloudflare, dogfood]
---

# Next.js → Cloudflare Workers (OpenNext)

Next.js does not run on Workers natively. `@opennextjs/cloudflare` rebuilds the
`next build` output into a Worker (`.open-next/worker.js` + static assets) that runs the
Node-flavoured runtime under `nodejs_compat`. `next dev` stays on Node; only the deployed
artifact runs in `workerd`, so **local success proves nothing about production** — always
finish with a verification pass against the live URL.

## When to Use

- Deploying, re-deploying, or debugging a Next.js App Router app on Cloudflare Workers.
- `opennextjs-cloudflare build/deploy` or `wrangler deploy` fails, or the bundle is over
  the gzip budget.
- Production pages hang or 500 while API routes still work (the `cacheComponents` trap).
- Auth, sessions, or file-backed state work locally but fail in production (read-only FS,
  per-isolate module memory).
- You need the post-deploy verification matrix before calling a deploy done.

Deep detail (error transcripts, per-gotcha fixes, verification matrix):
`references/opennext-runtime-gotchas.md`.

## 1. Wire the adapter (once per app)

```bash
pnpm add -D @opennextjs/cloudflare wrangler
```

`wrangler.jsonc` (the adapter generates it if missing — keep it committed):

```jsonc
{
  "$schema": "./node_modules/wrangler/config-schema.json",
  "name": "<worker-name>",
  "main": ".open-next/worker.js",
  "compatibility_date": "<today>",
  "compatibility_flags": ["nodejs_compat"],
  "assets": { "directory": ".open-next/assets", "binding": "ASSETS" },
  // native edge counter for a login route — `simple.period` is only 10 or 60 s
  "ratelimits": [{ "name": "LOGIN_RATE_LIMITER", "namespace_id": "1001", "simple": { "limit": 5, "period": 60 } }],
  "observability": { "enabled": true }
}
```

`open-next.config.ts`:

```ts
import { defineCloudflareConfig } from "@opennextjs/cloudflare";
export default defineCloudflareConfig();
```

Scripts: `"preview": "opennextjs-cloudflare build && opennextjs-cloudflare preview"`,
`"deploy": "opennextjs-cloudflare build && opennextjs-cloudflare deploy"`.

Docs to confirm against (retrieval-first, they move fast):
`https://opennext.js.org/cloudflare`, `https://developers.cloudflare.com/workers/framework-guides/web-apps/opennext`.

## 2. Ship loop

1. `npx opennextjs-cloudflare build` — runs the package.json `build` script, then bundles.
2. `npx wrangler deploy --dry-run` — read `Total Upload: … / gzip: …`; budget ≈3 MiB
   gzip (free) / 10 MiB (paid). Static assets ride the ASSETS binding, not the script.
3. `npx opennextjs-cloudflare deploy` — prints the `*.workers.dev` URL and version id.
4. `npx wrangler secret put SESSION_SECRET < /tmp/secret.file` — file-piped, never as a
   CLI argument; secrets persist across later deploys (check with `wrangler secret list`).
5. Verify (section 4), then commit the config and push.

## 3. Runtime constraints — these are the failure modes

| # | Constraint | What you see | Fix |
|---|---|---|---|
| 1 | `cacheComponents` / `partialPrefetching` depend on `setTimeout` | every **page** hangs or 500s; API routes still work; Next warns `cannot guarantee that Cache Components will run as expected … setTimeout()` | delete both flags from `next.config.ts`, rebuild, redeploy |
| 2 | Node drivers must not be statically bundled | esbuild `Could not resolve "pg-cloudflare"`, or a worker far over budget | load via a non-literal specifier (`["p","g"].join("")`) so it is erased from the bundle; type-only `typeof import("pg")` is free |
| 3 | Filesystem is read-only | file-backed user/audit stores work locally, throw or silently no-op in production | memory-first store + best-effort file mirror in try/catch; real persistence = D1/KV/R2 behind the same interface |
| 4 | Module memory is per isolate | IDs minted in one isolate are invisible in another → auth fails only in production | treat the signed session (JWT) as authoritative; resolve `byId ?? byUsername`; use the store only to re-check `active` |
| 5 | pnpm ≥10 blocks install scripts | `wrangler`/`workerd`/`esbuild` missing at runtime | allowlist in **`pnpm-workspace.yaml`** (`allowBuilds: {esbuild: true, workerd: true}`) — `package.json#pnpm` is ignored by pnpm 12 |
| 6 | Middleware is edge-style only | `WARN Node.js middleware support is experimental` | expected noise for `proxy.ts`/`middleware.ts` without `runtime = "nodejs"`; that Node-middleware mode is unsupported |
| 7 | Env value or binding exists (`wrangler secret list`, deploy banner) but code never sees it | OpenNext's `populateProcessEnv` copies **string** env entries into `process.env`, then fills gaps from build-time `next-env.mjs` with `??=` (secrets win; *object* bindings never appear) | read object bindings from `globalThis[Symbol.for("__cloudflare-context__")].env` — store shape `{ env, ctx, cf }`, **not** a `getStore()` function. Symptom: a rate limiter that stays `401` instead of ever returning `429` |
| 8 | Static assets answer `Cache-Control: no-store, public, max-age=31536000, immutable` | Workers `_headers` **concatenates** duplicate header values across every matching rule | keep `Cache-Control` on the specific rule only (`/_next/static/*`), never on `/*` |
| 9 | `next.config.ts` TS2322 on `headers()`: `Type '{ headers: … }' is missing … length, pop, push` | Next 16 types it `headers?: () => Promise<Header[]> \| Header[]` | return the array directly: `return [{ source: "/(.*)", headers: [...] }]` |

Two more that bite at the edges: `wrangler secret put` on a brand-new worker needs the
worker to exist (deploy code first), and streaming responses (SSE) work — heartbeats via
`setInterval` inside the response stream fire normally — but a client reconnecting while
the auth cookie is being cleared logs a console 401, so close the connection *before*
logout.

## 4. Verification (the step that makes "deployed" true)

Pass only when all of it holds **against the production URL**:

1. Unauth matrix: protected page → `307` to `/login?next=…`; protected `/api/*` → `401`
   **JSON** (a redirect here would hand HTML to `fetch` callers); `/login` → `200`.
2. Login → `200` + cookie; every page and API route with the cookie → `200`; a filtered
   query (`?sel=…`) returns different numbers than the unfiltered one.
3. `curl -N …/api/stream` for ~40 s → `event: hello` then ≥2 heartbeats.
4. Logout → cookie cleared → protected route is `401`/`307` again.
5. Headless end-to-end run — this skill's own `scripts/headless-e2e.js` (the `dogfood`
   skill covers interactive exploration) — ending in
   `console errors: 0`; `net::ERR_ABORTED` on an EventSource closed during navigation is
   expected and not an error.
6. `npx wrangler tail` with `observability.enabled` for anything that fails above —
   `wrangler dev` / `opennextjs-cloudflare preview` reproduces most issues locally in the
   real `workerd` runtime and prints the stack that production hides.
7. **Prove the runtime-only path actually fired.** Env and binding lookups fail *silently*
   (row 7): instrument the capability inside the event it protects — e.g. a
   `login.failed` audit line carrying `rl=aktif|nonaktif`, or a `rateLimiter: on|off`
   flag on `/api/health` — then assert that value after deploy. "No error appeared" is
   not evidence that a rate limiter or secret was wired; the expected `429`/behaviour is.

## 5. Definition of done

Build + `tsc --noEmit` + lint clean, live URL verified by the matrix above, secrets set,
config committed and pushed. Report the URL, the worker version id, and any documented
limitation (e.g. memory-only stores) rather than claiming parity you did not test.
