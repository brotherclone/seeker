// What each screen must show, checked on the exported fixtures (round-viewer 8.3, 9.2-9.7).
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { expect, test } from "@playwright/test";
import { type Fixture, folder, url } from "./servers";

function json<T>(fixture: Fixture, file: string): T {
  return JSON.parse(fs.readFileSync(path.join(folder(fixture), file), "utf8")) as T;
}

interface Rating { axis_name: string; rating: number }
interface Idea {
  position: number;
  ratings?: Rating[];
  idea_debate?: { critiques: { argument: string }[]; defense: { replies: { argument: string }[] } };
}
interface Round { survivors?: number[]; round_ideas: Idea[] }

function digest(dir: string): string {
  const hash = crypto.createHash("sha256");
  const walk = (d: string) => {
    for (const entry of fs.readdirSync(d, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
      const p = path.join(d, entry.name);
      if (entry.isDirectory()) walk(p);
      else hash.update(p).update(fs.readFileSync(p));
    }
  };
  walk(dir);
  return hash.digest("hex");
}

test.describe("nav, theme and fonts", () => {
  for (const theme of ["light", "dark"] as const) {
    test(`nav renders in the ${theme} theme`, async ({ page }) => {
      await page.emulateMedia({ colorScheme: theme });
      await page.goto(url("real"));
      await expect(page.locator("html")).toHaveAttribute("data-theme", theme);
      const nav = page.getByRole("navigation", { name: "Main" });
      await expect(nav.getByRole("link", { name: "Lineage" })).toBeVisible();
      await expect(nav.getByRole("link", { name: "Round IV" })).toBeVisible();
      await expect(page.getByTestId("exported-at")).toContainText("27 Nov");
      await expect(page.getByTestId("pending-tag")).toHaveCount(0);
    });
  }

  test("the toggle overrides the system theme and is remembered", async ({ page }) => {
    await page.emulateMedia({ colorScheme: "light" });
    await page.goto(url("real"));
    await page.getByTestId("theme-toggle").click();
    await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
    await page.reload();
    await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  });

  test("with no kit id the fallback faces are used", async ({ page }) => {
    await page.goto(url("real", "/round/4/idea/14"));
    await expect(page.locator('link[href*="typekit"]')).toHaveCount(0);
    const statement = await page.getByTestId("statement").evaluate((el) => getComputedStyle(el).fontFamily);
    expect(statement).toContain("Source Serif 4");
    const figure = await page.locator(".mono").first().evaluate((el) => getComputedStyle(el).fontFamily);
    expect(figure).toContain("IBM Plex Mono");
    await page.evaluate(() => document.fonts.ready);
    expect(await page.evaluate(() => document.fonts.check('16px "Source Serif 4"'))).toBe(true);
  });
});

test.describe("export problems", () => {
  test("an unset folder shows one message naming the variable and the command", async ({ page }) => {
    for (const route of ["/", "/round/4", "/review"]) {
      await page.goto(url("unset", route));
      const problem = page.getByTestId("problem");
      await expect(problem).toContainText("SEEKER_VIEW_DATA");
      await expect(problem).toContainText("uv run seeker-view export");
      await expect(page.locator("main")).toHaveCount(1);
      await expect(page.locator("main section")).toHaveCount(1);
    }
  });

  test("a round file that fails the schema names itself; the others render", async ({ page }) => {
    await page.goto(url("broken", "/round/3"));
    await expect(page.getByTestId("problem")).toContainText("rounds/3.json");
    await expect(page.getByTestId("problem")).toContainText("/round_status");
    await page.goto(url("broken", "/round/4"));
    await expect(page.getByTestId("survivor-card")).toHaveCount(3);
  });
});

test.describe("round view", () => {
  test("round 4: three survivors, the rest by promise, position 7's reason", async ({ page }) => {
    const round = json<Round>("real", "rounds/4.json");
    const survivors = new Set(round.survivors);
    const promise = (i: Idea) => i.ratings?.find((r) => r.axis_name === "promise")?.rating ?? -Infinity;
    const expected = round.round_ideas
      .filter((i) => !survivors.has(i.position) && (i.ratings ?? []).length)
      .sort((a, b) => promise(b) - promise(a))
      .map((i) => String(i.position));
    await page.goto(url("real", "/round/4"));
    await expect(page.getByTestId("survivor-card")).toHaveCount(3);
    const order = await page.getByTestId("ranked-row").evaluateAll((rows) => rows.map((r) => r.getAttribute("data-position")));
    expect(order).toEqual(expected);
    await expect(page.getByTestId("failures")).toContainText("#7");
    await expect(page.getByTestId("failures")).toContainText("invalid after retry: statement: must be one sentence");
    await expect(page.locator("body")).not.toContainText(/overall|average|combined score|total score/i);
    await expect(page.getByTestId("summary")).toContainText("$4.64 of $5.00");
    await expect(page.getByTestId("summary")).toContainText("11 bred · 0 beat their parent");
  });

  test("a withdrawn idea is listed after the rest, struck through, with no ratings", async ({ page }) => {
    await page.goto(url("withdrawn", "/round/4"));
    await expect(page.getByTestId("withdrawn")).toContainText("#1");
    await expect(page.locator('[data-testid="ranked-row"][data-position="1"]')).toHaveCount(0);
    await page.goto(url("withdrawn", "/round/4/idea/1"));
    await expect(page.locator("body")).toContainText("Withdrawn: no ratings.");
  });

  test("search not recorded reads broken, not zero", async ({ page }) => {
    await page.goto(url("real", "/round/1"));
    await expect(page.getByTestId("search-health")).toHaveText("broken (no data)");
    await expect(page.getByTestId("children-yield")).toHaveText("first round, no parents");
  });

  test("stopped at the cap: unfinished, partial rulings, resumes at next trigger, dashed bar", async ({ page }) => {
    await page.goto(url("stopped-at-cap", "/round/4"));
    await expect(page.getByTestId("round-status")).toContainText("unfinished");
    await expect(page.getByTestId("resumes")).toContainText("resumes at next trigger");
    await expect(page.getByTestId("survivor-card")).toHaveCount(0);
    await expect(page.getByTestId("summary")).toContainText("48");
    await page.goto(url("stopped-at-cap", "/"));
    await expect(page.locator('[data-round="4"] [data-testid="column-status"]')).toContainText("resumes at next trigger");
  });

  test("running: ideas so far and no survivors", async ({ page }) => {
    await page.goto(url("running", "/round/5"));
    await expect(page.getByTestId("round-status")).toHaveText("running");
    await expect(page.getByTestId("survivor-card")).toHaveCount(0);
    await expect(page.getByTestId("ranked-row")).toHaveCount(14);
  });
});

test.describe("idea detail", () => {
  test("a carried idea shows INHERITED and its prosecutor text as recorded", async ({ page }) => {
    const round = json<Round>("real", "rounds/4.json");
    const idea = round.round_ideas.find((i) => i.position === 14)!;
    await page.goto(url("real", "/round/4/idea/14"));
    await expect(page.getByTestId("inherited-banner")).toContainText("III#13");
    await expect(page.locator('[data-role="prosecutor"]')).toContainText(idea.idea_debate!.critiques[0].argument.slice(0, 80));
  });

  test("a missing critic leaves a dotted slot reading no valid answer", async ({ page }) => {
    await page.goto(url("role-failure", "/round/4/idea/14"));
    await expect(page.getByTestId("missing-critique")).toContainText("Taste critic");
    await expect(page.getByTestId("missing-critique")).toContainText("no valid answer");
    await expect(page.getByTestId("critique")).toHaveCount(2);
  });

  test("the longest argument is shown in full", async ({ page }) => {
    const round = json<Round>("real", "rounds/4.json");
    let longest = { position: 0, text: "" };
    for (const idea of round.round_ideas) {
      for (const text of [...(idea.idea_debate?.critiques ?? []).map((c) => c.argument), ...(idea.idea_debate?.defense.replies ?? []).map((r) => r.argument)]) {
        if (text.length > longest.text.length) longest = { position: idea.position, text };
      }
    }
    await page.goto(url("real", `/round/4/idea/${longest.position}`));
    const shown = await page.locator("main").innerText();
    expect(shown.replace(/\s+/g, " ")).toContain(longest.text.replace(/\s+/g, " "));
  });

  test("ranks are per axis", async ({ page }) => {
    await page.goto(url("real", "/round/4/idea/14"));
    await expect(page.getByTestId("rank-novelty")).toHaveText("6th of 14");
    await expect(page.getByTestId("rank-feasibility")).toHaveText("8th of 14");
    await expect(page.getByTestId("rank-promise")).toHaveText("1st of 14");
  });
});

test.describe("overview", () => {
  test("a pending review puts the schedule first and PENDING in the nav", async ({ page }) => {
    await page.goto(url("review-pending"));
    await expect(page.getByTestId("pending-tag")).toBeVisible();
    const first = page.locator("main > *").first();
    await expect(first).toHaveAttribute("data-testid", "schedule");
    await expect(page.getByTestId("review-pending")).toContainText("Round III");
    await expect(page.getByTestId("review-pending").getByRole("link")).toHaveAttribute("href", "/review");
  });

  test("round 1 reads first round, no parents, and tree nodes open ideas", async ({ page }) => {
    await page.goto(url("real"));
    await expect(page.locator('[data-round="1"] [data-testid="yield"]')).toHaveText("first round, no parents");
    await expect(page.getByTestId("box-tree")).toBeVisible();
    const node = page.getByTestId("tree-node").first();
    await expect(node).toHaveAttribute("href", /^\/round\/\d+\/idea\/\d+$/);
    await node.click();
    await expect(page).toHaveURL(/\/round\/1\/idea\/\d+$/);
  });

  test("twenty rounds draw the track view with review points marked", async ({ page }) => {
    await page.goto(url("twenty-rounds"));
    await expect(page.getByTestId("track-view")).toBeVisible();
    await expect(page.getByTestId("box-tree")).toHaveCount(0);
    await expect(page.getByTestId("review-mark")).toHaveCount(6);
    await page.setViewportSize({ width: 390, height: 900 });
    await page.reload();
    expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(0);
    const treeScrolls = await page.getByTestId("track-view").evaluate((el) => el.scrollWidth > el.clientWidth);
    expect(treeScrolls).toBe(true);
  });

  test("on a phone the schedule comes first, then the latest survivors, then rounds newest first", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 900 });
    await page.emulateMedia({ colorScheme: "dark" });
    await page.goto(url("real"));
    const tops = await page.evaluate(() => {
      const top = (sel: string) => document.querySelector(sel)!.getBoundingClientRect().top;
      const cols = [...document.querySelectorAll('[data-testid="round-column"]')].map((c) => ({ n: c.getAttribute("data-round"), top: c.getBoundingClientRect().top }));
      return { schedule: top('[data-testid="schedule"]'), survivors: top('section[aria-label="Latest survivors"]'), cols };
    });
    expect(tops.schedule).toBeLessThan(tops.survivors);
    expect(tops.survivors).toBeLessThan(Math.min(...tops.cols.map((c) => c.top)));
    expect([...tops.cols].sort((a, b) => a.top - b.top).map((c) => c.n)).toEqual(["4", "3", "2", "1"]);
  });
});

test.describe("review", () => {
  test("the copy button puts the exact command on the clipboard", async ({ page, context }) => {
    await context.grantPermissions(["clipboard-read", "clipboard-write"]);
    await page.goto(url("real", "/review"));
    await page.getByTestId("copy").click();
    await expect(page.getByTestId("copy")).toHaveText("copied");
    const copied = await page.evaluate(() => navigator.clipboard.readText());
    expect(copied).toBe('uv run seeker-schedule approve debates/2026-11-24-round-4-literal.yaml --note ""');
    await expect(page.getByTestId("last-note")).toContainText("left no note");
  });
});

test.describe("severity glyphs", () => {
  test("minor, serious and fatal stay distinguishable in greyscale", async ({ page }) => {
    await page.goto(url("real", "/round/4"));
    const values = await page.evaluate(async () => {
      const out: Record<string, number> = {};
      for (const severity of ["minor", "serious", "fatal"]) {
        const svg = document.querySelector(`svg[data-severity="${severity}"]`) as SVGSVGElement;
        const clone = svg.cloneNode(true) as SVGSVGElement;
        const originals = svg.querySelectorAll("*");
        clone.querySelectorAll("*").forEach((el, i) => {
          const style = getComputedStyle(originals[i]);
          el.setAttribute("fill", style.fill);
          el.setAttribute("stroke", style.stroke);
          el.setAttribute("stroke-width", style.strokeWidth);
        });
        clone.setAttribute("xmlns", "http://www.w3.org/2000/svg");
        const img = new Image();
        img.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(clone.outerHTML)}`;
        await img.decode();
        const canvas = document.createElement("canvas");
        canvas.width = 44;
        canvas.height = 44;
        const ctx = canvas.getContext("2d")!;
        ctx.fillStyle = "white";
        ctx.fillRect(0, 0, 44, 44);
        ctx.drawImage(img, 0, 0, 44, 44);
        const data = ctx.getImageData(0, 0, 44, 44).data;
        let ink = 0;
        for (let i = 0; i < data.length; i += 4) {
          const grey = 0.2126 * data[i] + 0.7152 * data[i + 1] + 0.0722 * data[i + 2];
          ink += (255 - grey) / 255;
        }
        out[severity] = ink / (44 * 44);
      }
      return out;
    });
    expect(values.serious - values.minor).toBeGreaterThan(0.15);
    expect(values.fatal - values.serious).toBeGreaterThan(0.15);
  });
});

test.describe("read-only", () => {
  test("browsing every route changes no file in the export", async ({ page }) => {
    const before = digest(folder("real"));
    for (const route of ["/", "/review", "/round/1", "/round/2", "/round/3", "/round/4", "/round/4/idea/14", "/round/4/idea/1"]) {
      for (const theme of ["light", "dark"] as const) {
        await page.emulateMedia({ colorScheme: theme });
        await page.goto(url("real", route));
      }
    }
    expect(digest(folder("real"))).toBe(before);
  });
});
