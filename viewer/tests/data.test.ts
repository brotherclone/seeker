import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { problemMessage, readExport } from "@/lib/data";
import { fixture } from "./fixtures";

describe("readExport", () => {
  it("loads the real rounds 1 to 4", () => {
    const load = readExport(fixture("real"));
    expect(load.ok).toBe(true);
    if (!load.ok) return;
    expect(load.data.lineage.round_numbers).toEqual([1, 2, 3, 4]);
    expect([...load.data.rounds.values()].every((r) => r.ok)).toBe(true);
    const four = load.data.rounds.get(4);
    expect(four?.ok && four.round.survivors).toEqual([14, 13, 15]);
  });

  it("names the variable when it is unset", () => {
    const load = readExport(undefined);
    expect(load.ok).toBe(false);
    if (load.ok) return;
    expect(problemMessage(load.problem)).toContain("SEEKER_VIEW_DATA is not set");
    expect(problemMessage(load.problem)).toContain("uv run seeker-view export");
  });

  it("names the folder and the command when there is no export", () => {
    const empty = fs.mkdtempSync(path.join(os.tmpdir(), "seeker-view-"));
    const load = readExport(empty);
    expect(load.ok).toBe(false);
    if (load.ok) return;
    expect(load.problem.kind).toBe("missing");
    const message = problemMessage(load.problem);
    expect(message).toContain(empty);
    expect(message).toContain("uv run seeker-view export");
  });

  it("reports an invalid round file's first error and still loads the others", () => {
    const copy = fs.mkdtempSync(path.join(os.tmpdir(), "seeker-view-"));
    fs.cpSync(fixture("real"), copy, { recursive: true });
    const file = path.join(copy, "rounds/3.json");
    const round = JSON.parse(fs.readFileSync(file, "utf8"));
    round.round_status = "exploded";
    fs.writeFileSync(file, JSON.stringify(round));
    const load = readExport(copy);
    expect(load.ok).toBe(true);
    if (!load.ok) return;
    const three = load.data.rounds.get(3);
    expect(three?.ok).toBe(false);
    if (three && !three.ok) {
      expect(three.file).toBe(file);
      expect(three.error).toContain("/round_status");
    }
    expect([1, 2, 4].every((n) => load.data.rounds.get(n)?.ok)).toBe(true);
  });
});

describe("generated types", () => {
  it("match the JSON Schema", () => {
    const out = execFileSync("node", [path.resolve(__dirname, "../scripts/gen-types.mjs"), "--check"], { encoding: "utf8" });
    expect(out).toContain("up to date");
  });
});
