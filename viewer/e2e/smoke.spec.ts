// Every route of every fixture at 1440 and 390 px, in both themes (round-viewer 9.7).
import fs from "node:fs";
import path from "node:path";
import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";
import { type Fixture, folder, url } from "./servers";

const DATA_FIXTURES: Fixture[] = ["real", "withdrawn", "role-failure", "stopped-at-cap", "running", "review-pending", "twenty-rounds"];
const WIDTHS = [1440, 390];
const THEMES = ["light", "dark"] as const;

interface Lineage { round_numbers: number[] }
interface Round { round_ideas?: { position: number }[] }

function routes(fixture: Fixture): string[] {
  const base = folder(fixture);
  const lineage: Lineage = JSON.parse(fs.readFileSync(path.join(base, "lineage.json"), "utf8"));
  const out = ["/", "/review"];
  for (const n of lineage.round_numbers) out.push(`/round/${n}`);
  const last = lineage.round_numbers[lineage.round_numbers.length - 1];
  const round: Round = JSON.parse(fs.readFileSync(path.join(base, "rounds", `${last}.json`), "utf8"));
  for (const idea of round.round_ideas ?? []) out.push(`/round/${last}/idea/${idea.position}`);
  if (last > 1) out.push(`/round/1/idea/${JSON.parse(fs.readFileSync(path.join(base, "rounds/1.json"), "utf8")).round_ideas[0].position}`);
  return out;
}

for (const fixture of DATA_FIXTURES) {
  for (const width of WIDTHS) {
    for (const theme of THEMES) {
      test(`${fixture} at ${width}px, ${theme}`, async ({ page }) => {
        test.setTimeout(300_000);
        await page.setViewportSize({ width, height: 900 });
        await page.emulateMedia({ colorScheme: theme });
        for (const route of routes(fixture)) {
          const response = await page.goto(url(fixture, route));
          expect(response?.status(), route).toBe(200);
          await expect(page.locator("html")).toHaveAttribute("data-theme", theme);
          await expect(page.getByTestId("problem"), route).toHaveCount(0);
          const sideways = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
          expect(sideways, `${route} scrolls sideways`).toBeLessThanOrEqual(0);
          if (fixture === "real") {
            const axe = await new AxeBuilder({ page }).withRules(["color-contrast"]).analyze();
            expect(axe.violations.map((v) => v.nodes.map((n) => n.target.join(" "))).flat(), `${route} contrast`).toEqual([]);
          }
        }
      });
    }
  }
}
