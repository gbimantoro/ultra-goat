---
name: ai-website-checklist
description: Audit, plan, or verify a website launch or redesign using a comprehensive checklist covering core pages, conversion flows, CRM follow-up, analytics tracking, technical SEO, AI agent readiness (llms.txt, structured data, crawlability), accessibility, security, and launch QA. Use when the user asks to audit a website, prepare a website launch checklist, review a landing page or funnel before going live, check AI/GEO/AIO readiness, or verify tracking, SEO, and CRM integrations.
file_names:
    - SKILL.md
---
# AI Website Checklist

A structured audit and launch-readiness framework for modern websites, landing pages, and digital funnels. Covers conversion architecture, CRM automation, tracking, SEO, AI search/agent discoverability, accessibility, security, and cutover verification.

## When to Use

- Auditing an existing website, landing page, or funnel for conversion, SEO, or AI readiness
- Preparing a pre-launch and post-launch QA checklist for a new site or migration
- Reviewing technical requirements before handing off a site to marketing, sales, or engineering
- Checking whether a site is properly structured for LLM crawlers and AI answer engines

## Workflow

1. **Determine Scope:** Ask or infer whether the user is auditing a live URL, reviewing specs/copy before build, or running a final launch QA. Tailor output to the relevant sections rather than dumping irrelevant items if they only asked about one area (e.g., AI readiness or tracking).
2. **Audit Against Pillars:** Evaluate the site or plan across the 8 pillars below. Mark each item as **Pass**, **Needs Fix**, **Missing**, or **Verify Manually** when reviewing a specific URL or codebase.
3. **Prioritize Fixes:** Group findings by impact:
   - **P0 (Blocker):** Broken forms, missing SSL, blocked indexing, broken checkout/lead capture, privacy violations.
   - **P1 (High Impact):** Missing conversion tracking, missing schema/llms.txt, weak CTA hierarchy, unconfigured CRM follow-up.
   - **P2 (Polish):** Minor accessibility contrast tweaks, secondary internal links, edge-case browser polish.

## The 8-Pillar Checklist

### 1. Core Pages & Conversion Architecture

- **Homepage:** Clear value proposition above the fold (who it is for, problem solved, primary outcome), single dominant CTA, social proof (logos, testimonials, metrics), and intuitive top navigation.
- **Offer / Service / Product Pages:** Specific pain points addressed, concrete deliverables or features, objection-handling FAQ section, clear pricing or next-step mechanism, and repeated CTAs.
- **About & Credibility Page:** Founder/team credentials, mission, verifiable proof of expertise, and trust signals.
- **Contact & Booking Page:** Multiple friction-free contact paths (form, calendar embed, direct email/WhatsApp/phone where appropriate) with expected response times.
- **Thank-You / Confirmation Pages:** Dedicated post-submission URLs (essential for reliable conversion tracking), clear confirmation of what happens next, and a secondary engagement action (resource download, calendar booking, or community link).
- **Legal & Compliance Pages:** Privacy Policy, Terms of Service, Cookie Policy, and relevant regulatory/medical/financial disclaimers linked in the footer.
- **Custom 404 Page:** Branded error page with search or links back to top-converting pages so dead links do not leak traffic.

### 2. Forms, CRM & Automated Follow-Up

- **Minimal Form Friction:** Ask only for fields needed at the current funnel stage; validate email/phone formats inline with clear error messages.
- **Spam Protection:** Invisible CAPTCHA / Turnstile or honeypot fields enabled without blocking legitimate mobile users.
- **CRM Contact Creation & Tagging:** Every form submission, booking, and checkout creates or updates a CRM record with source/campaign tags and lifecycle stage.
- **Instant Lead Notification:** Internal alert (email, Slack, or WhatsApp) routed to the right owner with full submission context.
- **Automated Confirmation & Nurture:** Immediate confirmation email/message delivered within 60 seconds, followed by a multi-step onboarding or nurture sequence.
- **Calendar & Handoff Sync:** Booking links respect buffer times, time zones, and automated reminders (24h and 1h prior).

### 3. Analytics, Tagging & Attribution Tracking

- **Tag Manager & Base Pixels:** Google Tag Manager (or clean first-party script loader), GA4, and relevant ad pixels installed once without duplicate firing.
- **Conversion Events:** Dedicated events configured for form submits, calendar bookings, button clicks, outbound link clicks, and purchases (verified via Preview/Debug mode).
- **UTM Persistence:** Hidden form fields capture `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`, and `utm_term` across multi-page sessions into the CRM.
- **Search Console & Webmaster Tools:** Domain verified in Google Search Console and Bing Webmaster Tools with XML sitemap submitted.
- **Session & Funnel Visibility:** Heatmap/session recording or funnel drop-off tracking configured on key landing and checkout pages.

### 4. Technical & On-Page SEO

- **Crawlability & Indexing:** `robots.txt` allows important pages and blocks admin/staging/thank-you paths; no accidental `noindex` tags on production pages.
- **XML Sitemap:** Clean, auto-updating `sitemap.xml` listing only canonical 200-status URLs.
- **Canonical Tags & URL Structure:** Self-referencing canonical tags on all indexable pages; lowercase, hyphen-separated, readable URLs; trailing-slash consistency.
- **Title Tags & Meta Descriptions:** Unique title tags (50-60 chars) with primary keyword front-loaded; compelling meta descriptions (140-155 chars) written for click-through.
- **Heading Hierarchy:** Exactly one `H1` per page matching search intent, followed by logical `H2` and `H3` subheadings.
- **Internal Linking & Media Optimization:** Descriptive anchor text between pillar and supporting pages; compressed modern image formats (WebP/AVIF) with descriptive `alt` attributes and explicit width/height dimensions.
- **Redirect Map:** 301 redirects configured for all legacy URLs prior to any domain or slug migration (zero redirect chains).

### 5. AI Agent & Generative Search Readiness (GEO / AIO)

- **AI Crawler Access:** Review `robots.txt` policies for AI search and assistant bots (such as `OAI-SearchBot`, `Claude-SearchBot`, `PerplexityBot`, `Google-Extended`) so intentional discovery is permitted while private paths stay protected.
- **`llms.txt` & `llms-full.txt`:** Provide a clean `/llms.txt` markdown index at the site root summarizing site purpose, core offerings, canonical documentation/pages, and contact details for AI agents.
- **Rich JSON-LD Schema Markup:** Validated `Organization`, `WebSite`, `Person`, `Service`/`Product`, `FAQPage`, and `Article` structured data linking entities cleanly via `@id`.
- **Extractable Answer Blocks:** Key definitions, comparisons, pricing tiers, and FAQs written in clear, self-contained paragraphs, bullet lists, or HTML tables that LLMs can cite accurately without parsing heavy JS.
- **Semantic HTML & Server-Rendered Content:** Primary copy rendered in initial HTML (`<main>`, `<article>`, `<section>`, `<nav>`) rather than hidden behind client-side hydration or interactive tabs.
- **Entity Consistency:** Brand name, founder names, social handles, locations, and core descriptions match across website copy, JSON-LD `sameAs` links, and external profiles.

### 6. Accessibility (WCAG) & UX Polish

- **Keyboard Navigation & Focus States:** All menus, modals, accordions, and forms operate via keyboard (`Tab`, `Enter`, `Esc`) with visible focus rings.
- **Color Contrast & Typography:** Text meets WCAG AA contrast ratios (at least 4.5:1 for body text, 3:1 for large text); legible font sizes (16px+ base) and comfortable line height.
- **Form Labels & ARIA:** Every input has an explicit `<label>` (not placeholder-only), descriptive button text, and proper ARIA attributes for dynamic states.
- **Responsive Breakpoints:** Tested across mobile (375px), tablet (768px), and desktop (1440px+) with zero horizontal overflow or overlapping sticky elements.

### 7. Security, Privacy & Performance

- **HTTPS & Security Headers:** Valid SSL certificate with HTTP-to-HTTPS redirect, HSTS, `X-Content-Type-Options`, `X-Frame-Options` / CSP frame-ancestors, and `Referrer-Policy`.
- **Consent & Cookie Governance:** Region-appropriate cookie consent banner integrated with Google Consent Mode v2 so tracking tags respect user choice.
- **Core Web Vitals:** LCP under 2.5s, INP under 200ms, CLS under 0.1; critical CSS inlined, non-critical scripts deferred, and CDN caching enabled.
- **Backups & Uptime Monitoring:** Automated daily backups configured and external uptime monitoring alerting on 5xx errors or SSL expiry.

### 8. Pre-Launch, Cutover & Post-Launch Verification

- **Staging Environment Lockdown:** Staging/preview subdomains protected via password/auth and `noindex` so duplicate environments never get indexed.
- **End-to-End Live Test:** Submit real test leads and test payments in production; verify CRM record creation, UTM capture, email/WhatsApp delivery, and GA4/pixel events.
- **Cross-Browser & Device Smoke Test:** Verify layout and interactive scripts on Chrome, Safari (iOS/macOS), Firefox, and Edge.
- **Post-Launch Monitoring (First 72 Hours):** Check Google Search Console coverage errors, 404 logs, server error rates, and conversion funnel drop-offs daily for the first 3 days.

## Gotchas

- **Do not treat AI readiness as just blocking or allowing bots:** Without clean semantic HTML, JSON-LD entity links, and extractable factual blocks, AI answer engines still misquote or skip the site.
- **Never test forms only on staging:** Webhook URLs, CRM API keys, and thank-you page redirects frequently break during production cutover. Always run a live end-to-end submission check after DNS switches.
- **Avoid checklist bloat for narrow requests:** If the user asks to audit a single landing page or specific pillar, apply only the matching sections and summarize prioritized fixes clearly.
