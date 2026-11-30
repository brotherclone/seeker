import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { AxisTag, LineageTag, MoveTag, OutcomeWord, RatingGauge, ScheduleStateTag, SeverityGlyph, SeverityRow } from "@/components/marks";

const html = (node: React.ReactElement) => renderToStaticMarkup(node);

describe("shared marks", () => {
  it("rating gauge diverges from 1500", () => {
    expect(html(<RatingGauge axis="promise" rating={{ axis_name: "promise", rating: 1687, wins: 20, losses: 4, position: 14 }} strong />)).toMatchSnapshot();
    expect(html(<RatingGauge axis="novelty" rating={{ axis_name: "novelty", rating: 1300, wins: 2, losses: 22, position: 9 }} />)).toMatchSnapshot();
    expect(html(<RatingGauge axis="feasibility" rating={undefined} />)).toContain("—");
  });

  it("severity glyphs differ by fill, and a missing critic is a dash", () => {
    const glyphs = (["minor", "serious", "fatal"] as const).map((s) => html(<SeverityGlyph severity={s} />));
    expect(glyphs).toMatchSnapshot();
    expect(new Set(glyphs).size).toBe(3);
    expect(html(<SeverityRow severities={{ prosecutor: "serious", skeptic: "fatal" }} />)).toContain('aria-label="no valid answer"');
  });

  it("axis, lineage, outcome, move and schedule tags", () => {
    expect(html(<AxisTag axis="historical-artifact" />)).toMatchSnapshot();
    expect(html(<LineageTag link={{ mutation_kind: "carried", parent_round: 3, parent_position: 13 }} />)).toMatchSnapshot();
    expect(html(<LineageTag link={null} />)).toContain("drawn");
    expect(html(<OutcomeWord outcome="withdrawn" />)).toMatchSnapshot();
    expect(html(<MoveTag move="concede" />)).toContain("CONCEDES");
    expect(["advanced", "too_soon", "awaiting_review", "budget", "failed"].map((o) => html(<ScheduleStateTag outcome={o as "advanced"} />))).toMatchSnapshot();
  });
});
