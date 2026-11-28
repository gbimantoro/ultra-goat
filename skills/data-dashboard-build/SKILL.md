---
name: data-dashboard-build
description: Build a dynamic dashboard from a report or data source.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [dashboard, reporting, nextjs, echarts, tanstack-query, auth, sse, design-skills]
    related_skills: [nextjs-workers-deployment, dogfood, impeccable, project-setup]
---

# Build a dynamic data dashboard (source → API → charts → auth → verify)

Turn a report (HTML export, Metabase pull, CSV, API) into an authenticated, filterable,
live-updating dashboard that is *ready to swap onto a production data source* — and ship
it only after an automated pass proves it renders.

## When to Use

- "Create this dashboard from this report/file", "make it dynamic, ready to connect to a
  data source", "add user/admin login", "make it live".
- Extending an existing dashboard with a new metric family or a new theme.
- Anything where the deliverable is a running app with charts, filters, roles and a
  deploy — not a static screenshot or a written analysis.

## Pipeline (order matters)

1. **Extract the source into a typed snapshot.** Pull the embedded JSON straight out of
   the source document (e.g. `<script type="application/json">` blocks in an HTML report)
   rather than scraping rendered text. Write it to `src/lib/data/*.json` (server-only
   import) and record provenance: source system, pull date, row counts, and the source's
   own methodology ("Cara hitung"/how it's calculated) so your numbers match the original.
2. **Define one filter contract** used by *every* endpoint:
   `?covenant=&angkatan=&sel=&bulanFrom=&bulanTo=` (dimension filters + period range).
   Parse it once (`readFilters`) and reuse it; the client mirrors it into the URL so any
   view is a shareable link.
3. **Repository interface + pluggable adapters.** `ReportSource` with one method per table
   (`sesi(f?)`, `jurnal(f?)`, …): a JSON adapter (default, zero deps) and a SQL/Timescale
   adapter where each filter becomes a `WHERE`. All maths lives in **one** `aggregate.ts`
   shared by both adapters, so switching `DATA_SOURCE` cannot change a single number.
   Copyable skeleton: `templates/repository-interface.ts`.
4. **API routes** (`/api/overview|attendance|commitments|…`) that call the repository and
   the aggregators. Keep them boring: parse → fetch → aggregate → JSON.
5. **Client:** TanStack Query hooks keyed by `[path, queryString]`, a filter provider
   whose state *is* the URL (no local state to desync), and guard components
   (`if (!data) return <QueryState …>`) so JSX children are never evaluated without data.
6. **Charts:** wrap ECharts once (`EChart`) and read palette/axis colours from CSS
   variables at render time, re-rendering on theme change — never hardcode hex in chart
   options, or the dark theme ships with light-theme colours.
7. **Design skill first (standing client rule).** Before writing any UI, load the design
   skill the client named (e.g. the typeui style) and build the tokens from it — one CSS
   variable block per theme keyed on `[data-theme]`, mapped into Tailwind v4 via
   `@theme inline`. If a named style is not available locally, use the nearest installed
   style (e.g. `minimal`), state the substitution explicitly, and keep going. Themes are
   data, not forks: same components, `data-theme` on `<html>`, boot script in `<head>`
   to avoid a flash of the wrong theme. **Expose themes as concepts, never as codenames**:
   the control users see is an icon-only dark/light toggle (sun/moon, `aria-label` like
   `Aktifkan mode gelap` / `Aktifkan mode terang`); skin names (`dithered`, `kinetic`, …)
   stay inside `data-theme` and code. Copyable control: `templates/theme-toggle.tsx`;
   token blocks for both themes: `templates/theme-tokens.css`.
8. **Auth + roles:** scrypt password hash, JWT in an httpOnly cookie, `proxy.ts` guard
   (pages → redirect to `/login?next=…`, API → `401` JSON so `fetch` never gets HTML),
   roles (`superadmin|admin|viewer`) enforced server-side, an admin page for account CRUD,
   and an audit log streamed to the UI over SSE.
   Ship **brute-force protection with the login form**, not later: cap body size and
   password length *before* scrypt runs (a 4 KB password is a CPU DoS), validate the
   username format server-side, 5 failed attempts per IP per 60 s → `429` +
   `Retry-After` (Workers rate-limit binding plus a per-IP/per-account lock as the
   fallback — see `nextjs-workers-deployment` for how that binding is resolved), one
   identical `401` for unknown / wrong-password / disabled so accounts can't be
   enumerated, and every attempt audited with **IP + User-Agent**. Put HSTS / CSP /
   `X-Frame-Options: DENY` / `nosniff` / `X-Robots: noindex` on every response via
   `next.config.ts → headers()` and keep an applied-vs-pending security checklist in
   the repo (`SECURITY.md`), since zone-level controls can't be set from code.
9. **Verify before claiming done** — see the pitfall list; the bar is a headless E2E pass
   with `console errors: 0` plus pixel proof that each theme actually rendered.

## Pitfalls (each one cost a debugging round)

| Symptom | Cause | Fix |
|---|---|---|
| Page crashes with `Cannot read properties of undefined (reading 'kpi')` while a guard component is pending | JSX **children are evaluated eagerly**, before `<QueryState>` decides to show a skeleton | early-return before building JSX: `if (!data) return <QueryState query={q}>{null}</QueryState>;` |
| Build fails: `useSearchParams should be wrapped in a suspense boundary` | client component reading search params in a static route | wrap the provider/page in `<Suspense>` |
| Theme toggle flips `data-theme` but the screenshots are byte-identical | stylesheet never made it into the bundle (stale build cache), so the tokens are empty | `search_files` the built CSS chunk (`.next/static/chunks/*.css`) for your selectors; if absent, `rm -rf .next node_modules/.cache` and rebuild — a clean build is the fix, not more CSS |
| `getComputedStyle(document.documentElement).getPropertyValue('--primary')` returns `""` | same as above: only `@font-face` made it through | verify computed token values in a headless probe, not just the DOM attribute |
| Login works locally, 401s in production | per-isolate or per-process identity/state (see `nextjs-workers-deployment`) | identity from the signed session, store only re-checks `active` |
| Console 401 on `/api/stream` at logout | EventSource reconnecting after the cookie is cleared | close the stream and reset query cache *before* the logout request; hard-navigate after it |
| Numbers disagree with the original report | re-deriving metrics instead of copying the report's stated methodology | encode its rules (period start, current-month exclusion, ≥75% = "consistent") as named constants with a comment |
| Percentages look plausible but wrong | storing derived percentages instead of `n`/`t` counts | keep numerators/denominators, compute at render |

## Standing client rules

- Verify the artifact on disk / in the browser after every write; never report success
  from a tool's own "written" message (a denied edit silently leaves the old file).
- Terse status: what shipped, the live URL, and the evidence — then stop.
- Push to the client's repo and deploy when asked, and confirm the remote ref/version id
  rather than assuming the push/deploy landed.
- When the client repeats an instruction ("push … deploy …" sent 2–3×), that is emphasis,
  not a new request: execute it on first receipt, don't wait for the next repeat and don't
  re-confirm the same action.

## Definition of done

`tsc --noEmit` + lint clean, `next build` clean, headless E2E green on **both** the local
build and the deployed URL with `console errors: 0`, both themes pixel-verified, README
documenting the data-source switch and deploy commands, code pushed.
