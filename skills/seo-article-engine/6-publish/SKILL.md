---
name: seo-article-publish
description: Stage 6 of the SEO article engine. Prepares meta title and description, URL slug, internal links, and schema markup, then optionally pushes the article to a CMS or commits it to the site's git repo. Use after the review doc is approved.
---

# Stage 6: Publish (steps 20–21)

Output: `articles/<slug>/publish.md` and the live or committed article.

20. **Publish prep:**
    - Meta title (about 50–60 characters, keyword early) and meta description (about 140–155 characters, written to earn the click).
    - URL slug: short, lowercase, hyphenated, keyword included.
    - Internal links: 3–5 to relevant pages with descriptive anchor text, and 2–3 links from existing pages to the new one.
    - Schema: valid JSON-LD (`Article`, plus `FAQPage` or `HowTo` only if the content truly matches), with author and dates matching what is visible on the page.
    - Canonical, Open Graph image and title, and one H1.
21. **Distribution (optional):** after the user approves:
    - CMS: create the post via its API as a draft first, then publish.
    - Git-built site: write the file to the content folder with front matter, commit on a branch, and open a PR or push per the user's preference.
    - Open the published URL, confirm the intended content, images, links, and schema render, request indexing in Search Console, and log the URL and date.

Record the baseline metrics (position, clicks) so results can be compared in 4–8 weeks. See `../../seo-audit` for follow-up checks.
