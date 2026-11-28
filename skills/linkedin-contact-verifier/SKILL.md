---
name: linkedin-contact-verifier
author: hermes-agent
version: "1.0"
tags:
  - linkedin
  - verification
  - web-scraping
  - data-validation
category: autonomous-ai-agents
description: "Verify LinkedIn profiles against contact database."
use_cases:
  - CRM updates
  - Sales prospecting validation
  - Contact information verification
  - Job title and company consistency checks
status: stable

---

# LinkedIn Contact Verifier Skill

Use when you need to verify LinkedIn profiles against a contact database to ensure job titles, companies, and contact information are current.

## Steps

1. **Prepare Input CSV**: Ensure you have a CSV with columns including at least:
   - `Name`
   - `LinkedIn Profile` (URL)
   - `Job Title` (from database)
   - `Company` (from database)
   - `Mobile 1`, `Mobile 2` (phone numbers)
   - `Work Email`, `Private Email`

2. **Run the Skill**: This skill will:
   - Load the CSV (`contact_verification_report.csv` by default)
   - For each LinkedIn URL, scrape the profile using `joeyism/linkedin_scraper`
   - Extract current job title and company
   - Compare with database values
   - Output an updated CSV with verification status columns:
     - `LinkedIn Title Match` (Yes/No)
     - `LinkedIn Company Match` (Yes/No)
     - `LinkedIn Verified` (Timestamp)
     - `Current Title` (from LinkedIn)
     - `Current Company` (from LinkedIn)

3. **Prerequisites**:
   - You must have a valid LinkedIn session file (`linkedin_session.json`) in the skill's `references/` directory or current working directory.
   - To create the session file, run once:
     ```bash
     pip install linkedin-scraper
     playwright install chromium
     python -c "
     from linkedin_scraper.core.browser import BrowserManager
     import asyncio
     async def make_session():
         async with BrowserManager(headless=False) as browser:
             await browser.page.goto('https://www.linkedin.com/login')
             print('Please log in manually in the opened browser...')
             # Wait for login - you can extend this wait
             await browser.page.wait_for_timeout(120000)  # 2 minutes
             await browser.save_session('linkedin_session.json')
             print('Session saved!')
     asyncio.run(make_session())
     ```
   - After creating `linkedin_session.json`, copy it to `~/.hermes/skills/linkedin-contact-verifier/references/`.

4. **Execution**:
   - The skill will process profiles sequentially with delays to avoid rate limiting.
   - Output CSV: `contact_verification_verified.csv`

## Output Columns Added
- `LinkedIn Title Match`: Yes if scraped title contains database title (case-insensitive)
- `LinkedIn Company Match`: Yes if scraped company matches database company (case-insensitive)
- `LinkedIn Verified`: ISO timestamp of verification
- `Current Title`: Title from LinkedIn profile
- `Current Company`: Company from LinkedIn profile

## Notes
- The skill uses headless Chromium via Playwright.
- Rate limiting: 2 seconds between requests.
- If login fails, the skill will stop and instruct you to refresh the session.
- For large lists (>50 profiles), consider running in batches.

## Example
After running, you'll see updated verification statuses and can filter for mismatches to update your CRM or outreach lists.

---
*Skill created for Hermes Agent. Requires linkedin-scraper package and Playwright browsers.*