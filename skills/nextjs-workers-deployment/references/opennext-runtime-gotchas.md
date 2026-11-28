# OpenNext on Workers — runtime gotchas, transcripts, fixes

Condensed from a real Next.js 16 App Router deployment (Tailwind v4 + Apache ECharts +
TanStack Query + SSE + JWT/cookie auth) shipped with `@opennextjs/cloudflare@1.20` and
`wrangler@4`. Retrieval-first: re-check flags against `https://opennext.js.org/cloudflare`
and the Cloudflare framework guide before relying on them.

## Feature support (as of the adapter used)

App Router, Route Handlers, dynamic routes, SSG, SSR, response streaming, edge
middleware, PPR and Composable Caching are advertised as supported — but Composable
Caching **hangs in practice** (below). Node-in-middleware (`runtime = "nodejs"`) is not
supported. The build prints
`WARN Node.js middleware support is experimental in cloudflare` for ordinary
edge-style middleware: expected noise, not a failure.

## Failure 1 — every page hangs or 500s (API routes still fine)

Observed sequence:

```
GET /login  -> 500 (432 bytes)   then   GET /login -> hang until timeout
Error: The Workers runtime canceled this request because it detected that your
Worker's code had hung and would never generate a response.
```

Build/runtime warning naming the cause:

```
Next.js cannot guarantee that Cache Components will run as expected due to the
current runtime's implementation of `setTimeout()`.
```

Cause: `cacheComponents: true` (and `partialPrefetching: true`) in `next.config.ts`.
Fix: delete both flags, rebuild, redeploy. Because API routes kept returning 200 the
whole time, this presents as a page-rendering bug rather than a config bug — the
Next warning in the preview log is what gives it away.

Local repro (fast, prints stacks production hides):

```bash
npx wrangler dev --log-level=debug > /tmp/wdev.log 2>&1   # after opennextjs-cloudflare build
curl -s -o /tmp/body.html -w '%{http_code}\n' http://localhost:8787/login
```

## Failure 2 — bundle step dies on a Node driver

```
✘ [ERROR] Could not resolve "pg-cloudflare"
  .open-next/server-functions/default/node_modules/…/pg/lib/stream.js:41:41
```

Static `import pg from "pg"` is bundled into the server function. Fix: keep the import
non-analysable so it resolves only at runtime on Node, and normalise CJS interop:

```ts
async function loadPg() {
  const specifier = ["p", "g"].join("");      // not a literal → esbuild leaves it out
  const mod = await import(specifier);
  return mod.default ?? mod;
}
type Pool = typeof import("pg").Pool;        // type-only: erased, costs nothing
```

Size check after wiring: `npx wrangler deploy --dry-run` prints
`Total Upload: 8228 KiB / gzip: 1654 KiB` (a 600 KB report JSON that the Worker really
uses belongs in the bundle; the driver that it never touches does not).

## State, identity, storage

| Need | Node (local/VM) | Workers |
| --- | --- | --- |
| Read/write `.data/*.json` | works | read-only → memory-first store, file mirror inside try/catch |
| Append-only audit log | append to file | same pattern: memory ring buffer (capped) + best-effort mirror |
| Resolve "who is this" | `store.byId(id)` from the session | store is **per isolate**: a fresh isolate seeds a different UUID for the same account, so `byId` misses → `401` despite a valid JWT. Resolve `byId ?? byUsername`; treat the signed session as authoritative and use the store only to re-check `active` |
| Persistent accounts | file/Postgres | D1 or KV behind the same store interface; document memory-only behaviour if you ship without it |

SSE works: `event: hello` then `setInterval` heartbeats inside the response stream
(verified 2 ticks in 40 s). Keep the client-side rule: close the `EventSource` **before**
clearing the auth cookie, otherwise the reconnect logs `GET /api/stream 401` in the
console right at logout.

## pnpm ≥ 10 install-script allowlist

Symptom: `wrangler` fails because `workerd`/`esbuild` binaries never installed
(`ERR_PNPM_IGNORED_BUILDS`). pnpm 12 reads the allowlist from **`pnpm-workspace.yaml`**;
`package.json#pnpm.onlyBuiltDependencies` is ignored with a warning:

```yaml
allowBuilds:
  esbuild: true
  sharp: false
  unrs-resolver: false
  workerd: true
```

## Secrets

`npx wrangler secret put SESSION_SECRET < /tmp/secret.file` — file-piped (never pass a
secret as an argument or through `echo`). The worker must already exist, so deploy code
first. Verify with `npx wrangler secret list`; secrets persist across later deploys.

## Post-deploy verification matrix

| # | Check | Expected |
|---|---|---|
| 1 | `GET /protected-page` unauth | `307` → `/login?next=…` |
| 2 | `GET /api/anything` unauth | `401` **JSON** (not a redirect — `fetch` must not receive HTML) |
| 3 | `POST /api/auth/login` | `200` + `Set-Cookie` |
| 4 | every page + API route with cookie | `200` |
| 5 | filtered query (`?sel=X`) vs unfiltered | different numbers (proves filters reach the handler) |
| 6 | `curl -N /api/stream` ~40 s | `event: hello` then ≥2 `event: tick` |
| 7 | logout, then protected route | `307`/`401` again |
| 8 | headless E2E (see `dogfood` skill, `scripts/headless-e2e.js`) | `console errors: 0` |

`REQFAIL … net::ERR_ABORTED` on an EventSource you deliberately closed during navigation
is expected and is not a failure.

## Git hygiene for the deploy

`.gitignore` must cover `.open-next/`, `.wrangler/`, `.dev.vars`, `.data/` and `.env*`
(keep `.env.example`). Commit `wrangler.jsonc`, `open-next.config.ts`, the pnpm
allowlist, and README deploy notes — the next session should be able to redeploy from a
clean clone with `pnpm install && pnpm run deploy`.
