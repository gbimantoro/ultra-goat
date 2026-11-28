---
name: joc-web
description: Use for JoyofCare joyofcare-net or joyofcare-web site work.
---

# joc-web — JoyofCare website operations

Joy of Care (JoC) = Indonesian home healthcare (Jakarta/Tangerang/BSD). Brand green `#2D9C4A`, accent orange `#FC9000`, WhatsApp `628811118911` (display 08811-118-911). Two repos under `/home/gobeam/Projects/`:

| Repo | Role | Path |
|---|---|---|
| `joyofcare-net` | CONTENT MASTER: final article .txt + strategy/audit docs + generation scripts | `/home/gobeam/Projects/joyofcare-net` |
| `joyofcare-web` | SITE: static HTML site that actually deploys | `/home/gobeam/Projects/joyofcare-web` |

## 1. Where content actually lives (single source of truth)

**Truth = `joyofcare-net/articles-final-37/*.txt` + `articles-new-final-100/*.txt`** (137 final, Kompas-style rewritten, frontmatter YAML + markdown body). All other copies are derived artifacts — DO NOT hand-edit them, regenerate instead:

- `joyofcare-web/pages/blog/<category>/<slug>.html` — **the deployable article pages (168)**.
- `joyofcare-web/src/content/articles/*.mdx` (142) — Astro CMS experiment. **Astro build FAILS on these** (broken YAML frontmatter, e.g. `category: "fisioterapi-rumah` unclosed quote at line 7 of `3-jenis-latihan...-35.mdx`). Treat as dead code until fixed; never edit by hand.
- `joyofcare-web/content-source/articles/` — stale txt mirror (141). Regenerate, don't hand-sync.
- `joyofcare-web/pages/blog/index.json` — **STALE: only 37 entries vs 168 articles**. Must be regenerated with the build script.
- `dist/` = local build output, gitignored.

## 2. Canonical build + publish pipeline

```bash
# 1) Regenerate article HTML from net txt masters (uses pages/blog + templates)
cd /home/gobeam/Projects/joyofcare-web
python3 scripts/build_articles.py        # builds pages/blog/<cat>/<slug>.html

# 2) Regenerate hub index.json, sitemaps, feed
python3 pages/templates/generate_sitemap.py   # (verify it reads ALL categories)

# 3) Deploy (Cloudflare Pages)
#    project: new-joy-of-care  →  custom domain: new.joyof.care
#    build: static output of pages/ (NOT astro build)
wrangler pages deploy pages/ --project-name new-joy-of-care   # or via CF dashboard
```

**Deploy verification (MANDATORY — never trust a teammate's "done"):**
```bash
curl -sI https://new.joyof.care/            # expect 200, not 404
curl -s https://new.joyof.care/blog/ | head # expect article hub content
curl -s -o /dev/null -w "%{http_code}\n" https://new.joyof.care/blog/<category>/<slug>.html
```
Known live-state trap (as of 2026-09-06): `joyofcare.net` STILL serves Odoo, `new-joy-of-care.pages.dev` does not resolve, `new.joyof.care` returns 404 on every path (no prod deployment). A "deployed" claim is false until curl passes on the real domain.
**Canonical domain DECIDED 2026-09-06: `https://new.joyof.care`** — use ONE SITE_URL constant everywhere (canonical, OG, sitemap, robots, llms). Do NOT use www.joyofcare.net in canonicals; joyofcare.net (Odoo) to be migrated/redirected later.

## 3. Category map (12 active) — names MUST match build script exactly

`perawatan-lansia`(38), `fisioterapi-rumah`(22), `panggil-dokter`(15), `osteoporosis`(15), `studi-luar-negeri`(14), `vaksinasi-rumah`(13), `parkinson`(12), `perawat-homecare`(10), `kesehatan-umum`(9), `antar-jemput-rs`(5), `home-lab`(5), `infus-vitamin`(5).
Legacy EMPTY dirs that must not be repopulated or linked: `healthy-aging`, `pengalaman`, `vaksinasi` (stub index.html only). Category label map lives at top of `scripts/build_articles.py` (`CATEGORIES` dict).

## 4. Article content standard (user-verified requirements)

- **One H1 only.** Current bug: template injects title H1 AND body has its own H1 → 164/168 have 2 H1s. Fix template or strip body H1, never both.
- Info-box heading: **"Penting dipahami"** (NOT "Poin Kunci"); **"Highlights"** if English, NEVER "Ringkasan Eksekutif". Green rounded-corner boxes for info sections.
- CTA: exactly one box, wording **"📲 Hubungi WhatsApp Resmi Joy of Care"**, link only, NO double wording.
- WhatsApp URL: `https://api.whatsapp.com/send/?phone=628811118911&text=Hi,%20...` — **`&text=`, never `?text=`** (WA_LINK already ends in `?phone=`; appending `?text=` makes a broken double-`?` URL — was present in 168/168 files).
- JSON-LD required: Article (with `datePublished`/`dateModified` ISO 8601 — currently MISSING), FAQPage (FAQ H2 exists in 153 articles but FAQPage schema = 0), Organization/Breadcrumb. `reviewedBy` medical reviewer (dr. Sarah Wijaya, Sp.FR or similar) + medical disclaimer footer.
- Min 800 words (target 1000+), Kompas-style health journalism, NO AI slop, NO fake case studies (no invented "Rina, 65" patients), NO prices/price tables (removed by client order), Indonesian-first.
- Internal links: category hub link `/blog/<cat>/` + 2 links to service pages, absolute URLs must use the ONE canonical domain decided at deploy time.

## 5. Canonical/SEO hygiene (current drift — pick ONE domain and apply everywhere)

Drift found: article canonicals → `new.joyof.care`, hub/blog + sitemaps + robots + llms → `www.joyofcare.net` (which is still Odoo), service-page OG images relative. Sitemap `pages/sitemap.xml` lists old Odoo-era URLs (`/artikel/healthy-aging-3`, `/layanan-kami`, `/walk-in-promo`, `/tindakan-perawat-di-rumah`) that no longer exist. `sitemap-articles.xml` has 274 locs vs 168 real files. `robots.txt`/`llms.txt` reference `www.joyofcare.net`. After choosing the final domain: regenerate sitemaps, fix all canonicals, add `_redirects` for `/artikel/*` → `/blog/`.

## 6. Git / repo discipline (rules born from incidents)

- **Never commit build artifacts, secrets, tokens.** Both repos previously had GitHub PAT (`ghp_…`) embedded in `origin` remote URL — use `gh auth` / ssh / credential helper only. `git remote set-url origin` to scrub.
- **Never leave work uncommitted when reporting "done".** Found: joyofcare-web 179 modified files, joyofcare-net 141 modified + 4 untracked, both unreported.
- `.gitignore` must include: `dist/`, `.wrangler/`, `node_modules/`, `.astro/`, `temp_*.md`, `cms/node_modules`. Do NOT track `.wrangler/state`.
- Delete junk before commit: `pages/temp_*.md` (7 files were tracked), `pages/artikel/` stub, stray category stubs.
- Old article dirs in net (`articles`, `articles-new`, `articles-overhauled`, `drive_articles`) were archived to `archive-articles-2026-09.zip` — don't recreate.

## 7. Verification checklist before ANY "done"

1. `grep -c '<h1' pages/blog/*/*.html` → exactly 1 per file (2 = bug).
2. `grep -l '?phone=628811118911?text=' pages/blog/*/*.html` → 0 matches.
3. `grep -c 'FAQPage' pages/blog/*/*.html` and datePublished ISO presence.
4. Counts agree: 168 HTML = index.json = sitemap-articles locs = blog hub cards.
5. `curl -I` the LIVE domain: 200 + correct content (never infer from file presence).
6. `git status --short` clean in both repos after commit + push.

## 8. Failure history (never repeat)

- Teammates reported "markdown fixed" 3× while raw markdown still rendered → ALWAYS read/curl actual output.
- Content copied across 5 parallel stores (net txt, content-source, mdx, blog html, dist) → drifted counts (137/141/142/162/168/274 all seen). One master, regenerate rest.
- Astro + Next/Keystatic CMS + static HTML built in parallel in one repo → unbuildable hybrid. Pick the static pipeline (it works) or fully commit to Astro and FIX the mdx.
- Deploy claimed but domain 404 / DNS never switched → deployment = curl on the real domain, or it didn't happen.
- Stale SOP docs (publishing-workflow.md lists 4 old categories + old URL scheme) — keep docs in sync with `scripts/build_articles.py` reality.
