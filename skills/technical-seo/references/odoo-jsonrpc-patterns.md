# Odoo JSON-RPC Patterns for SEO

Proven patterns from joyofcare.net Odoo 19.0+e fixes (2026-09-02).

## Authentication

```python
import requests

ODOO_URL = 'https://joc-web.odoo.com'
DB = 'joc-web'

session = requests.Session()
session.post(f'{ODOO_URL}/web/session/authenticate', json={
    'jsonrpc': '2.0',
    'params': {'db': DB, 'login': '<email>', 'password': '<pass>'}
})
```

## Common Mistakes

### 1. search_read with fields kwarg

**WRONG** — raises `ValueError: Invalid field 'fields' on 'website.page'`
```python
session.post(f'{ODOO_URL}/web/dataset/call_kw', json={
    'jsonrpc': '2.0',
    'params': {'model': 'website.page', 'method': 'search_read',
               'args': [[], ['id', 'url']], 'kwargs': {}}
})
```

**CORRECT** — use `read()` with positional args
```python
session.post(f'{ODOO_URL}/web/dataset/call_kw', json={
    'jsonrpc': '2.0',
    'params': {'model': 'website.page', 'method': 'read',
               'args': [[], ['id', 'url']], 'kwargs': {}}
})
```

### 2. website.rewrite requires `name` field

**WRONG** — raises `ValidationError: Missing required value for the field 'Name'`
```python
{'url_from': '/old', 'url_to': '/new', 'redirect_type': '301'}
```

**CORRECT**
```python
{'url_from': '/old', 'url_to': '/new', 'redirect_type': '301',
 'website_id': 1, 'name': 'Redirect /old to /new', 'active': True}
```

### 3. nonlocal in nested functions

**WRONG** — `SyntaxError: no binding for nonlocal 'count' found`
```python
def fix():
    def replace():
        nonlocal count  # ERROR: no binding
        count += 1
```

**CORRECT** — use mutable container
```python
def fix():
    counter = [0]
    def replace():
        counter[0] += 1  # Works
```

## Field Reference

### website.page
- `id`, `url`, `arch`, `website_meta_title`, `website_meta_description`
- `website_meta_keywords`, `active`, `website_published`
- `arch` is OWL template string — use regex for tag manipulation

### website.rewrite
- `url_from`, `url_to`, `redirect_type` ('301' or '302')
- `website_id`, `name` (required!), `active`

### blog.post
- `name`, `blog_id`, `content`, `website_meta_title`, `website_meta_description`
- `is_published` (not `website_published`), `post_date`, `author_id`, `tag_ids`

### website (config)
- `default_lang_id`, `language_ids`, `domain`
- `auto_redirect_lang` (bool)

## H1 Fix Pattern

```python
import re

def fix_h1s(arch):
    h1s = re.findall(r'<h1[^>]*>.*?</h1>', arch, re.DOTALL | re.IGNORECASE)
    if len(h1s) > 1:
        counter = [0]
        def replace_h1(match):
            counter[0] += 1
            if counter[0] == 1:
                return match.group(0)
            return match.group(0).replace('<h1', '<h2', 1).replace('</h1>', '</h2>', 1)
        return re.sub(r'<h1[^>]*>.*?</h1>', replace_h1, arch, flags=re.DOTALL | re.IGNORECASE)
    elif len(h1s) == 0:
        match = re.search(r'(<div id="wrap"[^>]*>)', arch)
        if match:
            h1 = '<h1 class="display-3">Your H1</h1>'
            return arch[:match.end()] + h1 + arch[match.end():]
    return arch
```

## Structured Data Injection

```python
# Append JSON-LD before closing </t> in homepage arch
json_ld = '''<script type="application/ld+json">{"@context": "https://schema.org", ...}</script>'''
new_arch = arch.rsplit('</t>', 1)[0] + json_ld + '</t>'
```

## Verification Pattern

```python
# After write, re-read to confirm
resp = session.post(f'{ODOO_URL}/web/dataset/call_kw', json={
    'jsonrpc': '2.0',
    'params': {'model': 'website.page', 'method': 'read',
               'args': [[page_id], ['website_meta_title']], 'kwargs': {}}
})
assert resp.json()['result'][0]['website_meta_title'] == expected_title
```