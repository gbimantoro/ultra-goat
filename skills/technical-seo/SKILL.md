---
name: technical-seo
description: "Execute SEO fixes on Odoo via JSON-RPC."
---

# Technical SEO Execution

Execute SEO fixes on a CMS after an audit (e.g. `seo-audit`) has identified the issues. This skill covers the *execution* side: writing meta titles/descriptions, fixing H1 tags, adding structured data, creating redirects, and expanding thin content.

Use when:
- An audit report exists and the user wants fixes applied
- The site runs on Odoo and needs SEO field updates via API
- Content needs to be expanded or restructured for GEO/AI Overview optimization
- The user explicitly says "fix this" or "apply these changes" after an audit

## Trigger order

1. If no audit exists yet → use `seo-audit` first
2. If audit exists but on staging/dev environment → fix staging first, then production
3. If user says "continue all" or "fix everything" → work through the fix list systematically: meta fields → H1 → structured data → redirects → content

## Odoo SEO via JSON-RPC

Odoo exposes a JSON-RPC API at `/web/session/authenticate` and `/web/dataset/call_kw`. For SEO fixes, prefer this over browser automation — it's faster, more reliable, and doesn't require headless Chrome.

### Authentication

```python
import requests

session = requests.Session()
session.post('https://<odoo>/web/session/authenticate', json={
    'jsonrpc': '2.0',
    'params': {'db': '<db>', 'login': '<email>', 'password': '<pass>'}
})
```

### Reading pages

Model: `website.page` — fields: `id`, `url`, `arch`, `website_meta_title`, `website_meta_description`, `website_meta_keywords`

```python
# Read all pages
resp = session.post(f'{ODOO_URL}/web/dataset/call_kw', json={
    'jsonrpc': '2.0',
    'params': {
        'model': 'website.page',
        'method': 'read',
        'args': [[], ['id', 'url', 'website_meta_title', 'website_meta_description', 'arch']],
        'kwargs': {}
    }
})
```

Note: `website.page` uses `read()` not `search_read()` with `fields` kwarg — that raises `ValueError: Invalid field 'fields'`.

### Writing meta fields

```python
session.post(f'{ODOO_URL}/web/dataset/call_kw', json={
    'jsonrpc': '2.0',
    'params': {
        'model': 'website.page',
        'method': 'write',
        'args': [[page_id], {'website_meta_title': '...', 'website_meta_description': '...'}],
        'kwargs': {}
    }
})
```

### Fixing H1 tags in arch

`arch` is an OWL template string. To fix H1s:

**Multiple H1s → keep first, convert rest to H2:**
```python
counter = [0]
def replace_h1(match):
    counter[0] += 1
    if counter[0] == 1:
        return match.group(0)
    return match.group(0).replace('<h1', '<h2', 1).replace('</h1>', '</h2>', 1)
new_arch = re.sub(r'<h1[^>]*>.*?</h1>', replace_h1, arch, flags=re.DOTALL | re.IGNORECASE)
```

**No H1 → add one after `<div id="wrap"`:**
```python
match = re.search(r'(<div id="wrap"[^>]*>)', arch)
if match:
    new_arch = arch[:match.end()] + '<h1 class="display-3">Your H1 Here</h1>' + arch[match.end():]
```

### Adding structured data

Append JSON-LD script before the closing `</t>` tag of the homepage arch:
```python
new_arch = arch.rsplit('</t>', 1)[0] + json_ld_script + '</t>'
```

### Creating redirects

Model: `website.rewrite` — fields: `url_from`, `url_to`, `redirect_type`, `website_id`, `name`, `active`

```python
session.post(f'{ODOO_URL}/web/dataset/call_kw', json={
    'jsonrpc': '2.0',
    'params': {
        'model': 'website.rewrite',
        'method': 'create',
        'args': [{'url_from': '/old', 'url_to': '/new', 'redirect_type': '301', 'website_id': 1, 'name': 'Redirect description', 'active': True}],
        'kwargs': {}
    }
})
```

### Blog posts

Model: `blog.post` — fields include `name`, `blog_id`, `website_published`, `website_meta_title`, `website_meta_description`, `content`, `post_date`, `author_id`, `tag_ids`.

Note: `is_published` is the published flag, not `website_published`.

## Content expansion workflow

When audit shows thin content (< 500 words), create expanded drafts:

1. Fetch existing page text via curl + HTML parser
2. Identify the page's main topic and search intent
3. Draft expanded content (600+ words) with this structure:
   - Opening: 100-word direct answer (optimal for AI citations)
   - Body: sections covering what, why, how, when
   - FAQ section if applicable
   - CTA to WhatsApp/booking

### Bahasa Indonesia health content style

For Indonesian health/medical content:
- Tone: educative, authoritative, accessible (like a doctor explaining to a patient)
- Language: formal but not stiff, avoid excessive jargon
- Structure: problem → explanation → solution/action
- Include: evidence-based claims, practical tips, clear CTAs
- Close with WhatsApp CTA (healthcare users prefer messaging over forms)
- Target: 600+ words per page

### GEO / AI Overview optimization

- First 100 words = direct, concise answer to the likely question
- Use passage-length paragraphs (134-167 words) for quotability
- Add FAQ sections that mirror voice-search queries
- Include author attribution for E-E-A-T signals
- Add "last updated" dates to all content

## Fix priority order

1. **Meta titles** — wrong or missing titles hurt CTR most
2. **Meta descriptions** — unique per page, 50-160 chars
3. **H1 tags** — exactly 1 per page, descriptive and unique
4. **301 redirects** — fix 404s from old URLs
5. **Structured data** — LocalBusiness, Service, Article, FAQPage
6. **Content expansion** — bulk up thin pages
7. **hreflang** — only when translated pages exist

## Verification

After each batch of fixes, re-read the records to confirm changes landed. Don't trust the `result: True` alone — re-fetch and check the actual field values.

## Reference files

- `references/odoo-jsonrpc-patterns.md` — Odoo API gotchas and SEO field reference
- `references/indonesian-health-style.md` — Content style guide for health/medical pages in Bahasa