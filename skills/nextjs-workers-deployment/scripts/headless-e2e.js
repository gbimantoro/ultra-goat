#!/usr/bin/env node
/**
 * scripts/headless-e2e.js — repeatable post-deploy pass/fail sweep.
 *
 * Dependency: playwright-core (npm i -D playwright-core) plus a Chrome/Chromium
 * binary. No GUI and no manual approval prompts; identical result every deploy.
 *
 * Usage:
 *   BASE=https://app.example.com USER=me PASS=secret \
 *   ROUTES=/,/settings,/admin/users \
 *   node scripts/headless-e2e.js
 *
 * Optional env:
 *   SHOTS=/tmp/shots     screenshot directory (default /tmp/e2e-shots)
 *   LOGIN_PATH=/login    login route (default /login)
 *   HOME_PATH=/          protected route that must redirect (default /)
 *   CHROME=/usr/bin/google-chrome
 *   VIEWPORT=1440x950
 *
 * Pass criteria:
 *   - no assertion throws (exit code 0)
 *   - printed `console errors: 0`. net::ERR_ABORTED from a stream you close
 *     while navigating is expected and is NOT counted as an error.
 *
 * Theme switchers are located SEMANTICALLY first (icon-only dark/light buttons
 * with an aria-label/title), with labelled text variants as fallback — the UI
 * must never expose internal skin codenames, so a `has-text("dithered")`
 * selector alone will silently skip the toggle on a correctly-built app.
 */
const { chromium } = require("playwright-core");
const fs = require("fs");

const BASE = process.env.BASE || "http://localhost:3000";
const SHOTS = process.env.SHOTS || "/tmp/e2e-shots";
const ROUTES = (process.env.ROUTES || "/")
  .split(",")
  .map((s) => s.trim())
  .filter(Boolean);
const USER = process.env.USER || "";
const PASS = process.env.PASS || "";
const LOGIN_PATH = process.env.LOGIN_PATH || "/login";
const HOME_PATH = process.env.HOME_PATH || "/";
const CHROME = process.env.CHROME || "/usr/bin/google-chrome";
const [VW, VH] = (process.env.VIEWPORT || "1440x950").split("x").map(Number);

const results = [];
const assert = (cond, msg) => {
  if (!cond) throw new Error(`ASSERTION FAILED: ${msg}`);
  results.push(`ok  ${msg}`);
};

(async () => {
  fs.mkdirSync(SHOTS, { recursive: true });
  const browser = await chromium.launch({
    executablePath: CHROME,
    headless: true,
    args: ["--no-sandbox", "--disable-dev-shm-usage"],
  });
  const ctx = await browser.newContext({ viewport: { width: VW, height: VH } });
  const page = await ctx.newPage();

  const consoleErrors = [];
  const httpFailures = [];
  page.on("console", (m) => {
    if (m.type() !== "error") return;
    const text = m.text();
    if (text.includes("net::ERR_ABORTED")) return; // deliberate stream close
    consoleErrors.push(text);
  });
  page.on("pageerror", (e) => consoleErrors.push(`pageerror: ${e.message}`));
  page.on("response", (r) => {
    if (r.status() >= 400) httpFailures.push(`${r.status()} ${r.request().method()} ${r.url()}`);
  });

  try {
    // 1 — unauthenticated gate
    await page.goto(BASE + HOME_PATH, { waitUntil: "networkidle" });
    assert(page.url().includes(LOGIN_PATH), `protected route redirects to ${LOGIN_PATH} (got ${page.url()})`);
    await page.screenshot({ path: `${SHOTS}/01-login.png` });

    // 2 — login (skipped when no credentials are supplied: read-only sweep)
    if (USER && PASS) {
      await page.fill('input[autocomplete="username"]', USER);
      await page.fill('input[autocomplete="current-password"]', PASS);
      await page.click('button[type="submit"]');
      await page.waitForURL((u) => !u.pathname.startsWith(LOGIN_PATH), { timeout: 30000 });
      await page.waitForTimeout(2500);
      results.push(`ok  login -> ${page.url()}`);
    }

    // 3 — route walk
    for (const route of ROUTES) {
      await page.goto(BASE + route, { waitUntil: "networkidle" });
      await page.waitForTimeout(1500);
      const h1 = ((await page.locator("h1").first().textContent({ timeout: 15000 })) || "").trim();
      assert(h1.length > 0, `${route} renders an h1 ("${h1.slice(0, 40)}")`);
      const canvases = await page.locator("canvas").count();
      const rows = await page.locator("tbody tr").count();
      results.push(`    ${route}: canvases=${canvases} rows=${rows}`);
      await page.screenshot({ path: `${SHOTS}/route${route.replace(/[^\w]+/g, "_")}.png` });
    }

    // 4 — a control really changes the page (and the URL)
    const before = await page.locator("body").innerText();
    const control = page.locator("select").first();
    if (await control.count()) {
      const options = await control.locator("option").allTextContents();
      const target = options.find((o) => o && !/^semua$|^all$/i.test(o.trim()));
      if (target) {
        await control.selectOption({ label: target });
        await page.waitForTimeout(2000);
        assert(before !== (await page.locator("body").innerText()), "filter changes rendered content");
        assert(page.url().includes("="), "filter state is in the URL (shareable link)");
      }
    }

    // 5 — theme switch repaints the page, and codenames stay out of the copy
    const themeToggle = page
      .locator(
        [
          'button[aria-label*="mode terang" i]',
          'button[aria-label*="mode gelap" i]',
          'button[aria-label*="light mode" i]',
          'button[aria-label*="dark mode" i]',
          'button[title*="Mode" i]',
          'button[aria-label*="theme" i]',
          'button:has-text("dithered")',
          'button:has-text("light")',
        ].join(", ")
      )
      .first();

    if (await themeToggle.count()) {
      const copy = (await page.locator("body").innerText()).toLowerCase();
      const leaked = /dithered|kinetic/.test(copy); // adjust to your own codenames
      results.push(`    theme codenames visible in UI: ${leaked}`);
      assert(!leaked, "UI copy exposes concepts (dark/light), not skin codenames");

      const a = `${SHOTS}/theme-a.png`;
      const b = `${SHOTS}/theme-b.png`;
      await page.screenshot({ path: a });
      await themeToggle.click();
      await page.waitForTimeout(900);
      await page.screenshot({ path: b });
      assert(fs.readFileSync(a).equals(fs.readFileSync(b)) === false, "theme toggle repaints the page");
    } else {
      results.push("    (no theme toggle found — skipped)");
    }

    // 6 — logout closes the door
    const logout = page.locator('button:has-text("keluar"), button:has-text("logout"), button:has-text("Log out")');
    if (await logout.count()) {
      await logout.first().click();
      await page.waitForURL((u) => u.pathname.startsWith(LOGIN_PATH), { timeout: 30000 });
      results.push(`ok  logout -> ${page.url()}`);
      await page.goto(BASE + ROUTES[0], { waitUntil: "networkidle" });
      await page.waitForTimeout(1200);
      assert(page.url().includes(LOGIN_PATH), "protected route again after logout");
    }

    results.push("");
    results.push(`console errors: ${consoleErrors.length}`);
    consoleErrors.slice(0, 10).forEach((e) => results.push(`   - ${e}`));
    if (httpFailures.length) {
      results.push(`http >=400 responses: ${httpFailures.length}`);
      httpFailures.slice(0, 10).forEach((e) => results.push(`   - ${e}`));
    }

    await browser.close();
    console.log(results.join("\n"));
    if (consoleErrors.length) process.exit(1);
  } catch (e) {
    console.log(results.join("\n"));
    console.error(String((e && e.message) || e));
    try {
      await browser.close();
    } catch {
      /* already closed */
    }
    process.exit(1);
  }
})();
