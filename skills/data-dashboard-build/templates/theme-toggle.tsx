"use client";

/**
 * Icon-only dark/light toggle — the ONLY theme control users see.
 *
 * Client rule: expose themes as concepts (dark/light), never as codenames.
 * Skin names live in `html[data-theme]` + CSS; this control reports only what
 * the user understands, with an accessible label in the site language, so an
 * automated check can assert the codenames never leak into rendered copy:
 *   expect(body.innerText).not.toMatch(/dithered|kinetic/i)
 *
 * Pair with a provider exposing `{ theme, toggle }` and a boot script in <head>
 * that sets data-theme before first paint (no flash of the wrong theme).
 */
export function ThemeToggle({ dark, onToggle }: { dark: boolean; onToggle: () => void }) {
  return (
    <button
      type="button"
      onClick={onToggle}
      aria-label={dark ? "Aktifkan mode terang" : "Aktifkan mode gelap"}
      title={dark ? "Mode terang" : "Mode gelap"}
      className="panel-quiet flex h-8 w-8 shrink-0 items-center justify-center text-ink-dim transition hover:border-primary hover:text-primary"
    >
      {dark ? <SunIcon /> : <MoonIcon />}
    </button>
  );
}

function SunIcon() {
  return (
    <svg
      width="15"
      height="15"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      aria-hidden="true"
    >
      <circle cx="12" cy="12" r="4.2" />
      <path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.2 5.2l1.6 1.6M17.2 17.2l1.6 1.6M18.8 5.2l-1.6 1.6M6.8 17.2l-1.6 1.6" />
    </svg>
  );
}

function MoonIcon() {
  return (
    <svg
      width="15"
      height="15"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M20.5 13.4A8.6 8.6 0 1 1 10.6 3.5a6.8 6.8 0 0 0 9.9 9.9z" />
    </svg>
  );
}
