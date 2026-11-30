---
name: seo-article-publish
description: Stage 6 of the SEO article engine. Prepares meta title and description, URL slug, internal links, and schema markup, then optionally pushes the article to a CMS or commits it to the site's git repo, and sets up post-publish checks and measurement. Use after the review doc is approved.
---

# Stage 6: Publish (steps 20–21)

Output: `articles/<slug>/publish.md` and the live or committed article. Use [onpage-checklist](../references/onpage-checklist.md) and [ai-search](../references/ai-search.md).

20. **Publish prep.**
    - Title tag (about 50–60 characters, query first, a reason to click) using the right pattern; meta description (about 150 characters, with the keyword and a reason to click); slug (short, lowercase, hyphenated, keyword included); H1 consistent with the title.
    - Internal links: 3–5 outgoing with descriptive anchors, and 2–3 links from existing pages to the new one.
    - Schema (JSON-LD): `Article`/`BlogPosting` with author and dates matching the page; `FAQPage` or `HowTo` only if the content truly has them.
    - Canonical, Open Graph title and image, alt text, "Last updated" date, author byline.
21. **Distribution (after the user approves).**
    - CMS: create as a draft via API first; publish after a preview check.
    - Git-built site: write the file with front matter into the content folder, commit on a branch, open a PR or push as the user prefers.
    - **Verify live:** open the URL and confirm content, images, links, schema, canonical, and that it is indexable and in the sitemap; request indexing in Search Console; log URL and date in `LOG.md`.
    - **Distribute:** draft 2 derivative posts (LinkedIn, newsletter, short video) that link back.
    - **Measure:** save baseline position, impressions, and clicks; review at 4 and 8 weeks. Low CTR with good position: rewrite title and meta. Impressions without position: add depth or internal links. Test the target query and 3–5 related prompts in AI assistants monthly and note whether the article is cited.
