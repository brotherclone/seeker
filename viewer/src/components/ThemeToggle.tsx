"use client";

import { useEffect, useState } from "react";

export const THEME_KEY = "seeker-theme";
type Theme = "light" | "dark";

function current(): Theme {
  return document.documentElement.dataset.theme === "dark" ? "dark" : "light";
}

/** Flips the theme and saves the choice; until one is saved the theme follows the system. */
export function ThemeToggle() {
  const [theme, setTheme] = useState<Theme | null>(null);
  useEffect(() => setTheme(current()), []);
  const next: Theme = theme === "dark" ? "light" : "dark";
  return (
    <button
      type="button"
      className="themeToggle caps"
      aria-label={`Switch to the ${next} theme`}
      data-testid="theme-toggle"
      onClick={() => {
        document.documentElement.dataset.theme = next;
        try {
          localStorage.setItem(THEME_KEY, next);
        } catch {
          // Storage blocked: the choice lasts for this page only.
        }
        setTheme(next);
      }}
    >
      {theme === "dark" ? "light theme" : "dark theme"}
    </button>
  );
}

/** Runs before paint: the saved choice, else the system preference, kept in step with it. */
export const THEME_SCRIPT = `(function(){var k="${THEME_KEY}",d=document.documentElement,m=window.matchMedia("(prefers-color-scheme: dark)");function s(){var t=null;try{t=localStorage.getItem(k)}catch(e){}d.dataset.theme=t==="dark"||t==="light"?t:(m.matches?"dark":"light")}s();m.addEventListener("change",s)})();`;
