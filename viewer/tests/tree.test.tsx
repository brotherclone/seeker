import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { FamilyTree } from "@/components/tree";
import { readExport } from "@/lib/data";
import type { RoundExport } from "@/types/export";
import { fixture } from "./fixtures";

function realRounds(): RoundExport[] {
  const load = readExport(fixture("real"));
  if (!load.ok) throw new Error("real fixture did not load");
  return [...load.data.rounds.values()].flatMap((r) => (r.ok ? [r.round] : []));
}

const edges = (html: string) => (html.match(/<g [^>]*data-kind=/g) ?? []).length;

describe("family tree", () => {
  it("draws a fresh survivor with no incoming edge (diversify-lineage 6.2)", () => {
    const rounds = realRounds();
    const before = renderToStaticMarkup(<FamilyTree rounds={rounds} />);
    const last = rounds[rounds.length - 1];
    const fresh = last.survivors![0];
    const edited = rounds.map((round) =>
      round === last
        ? {
            ...round,
            round_ideas: round.round_ideas.map((idea) =>
              idea.position === fresh
                ? { ...idea, lineage_link: null, root_ancestor: { round_number: round.round_number, position: fresh } }
                : idea,
            ),
          }
        : round,
    );
    const after = renderToStaticMarkup(<FamilyTree rounds={edited} />);
    expect((after.match(/data-testid="tree-node"/g) ?? []).length).toBe((before.match(/data-testid="tree-node"/g) ?? []).length);
    expect(edges(after)).toBe(edges(before) - 1);
  });
});
