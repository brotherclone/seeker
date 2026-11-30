import { describe, expect, it } from "vitest";
import { at, lineageText, ordinal, orderedCards, roman, usd } from "@/lib/format";

describe("format", () => {
  it("writes rounds in roman numerals", () => {
    expect([1, 4, 9, 14, 20, 40].map(roman)).toEqual(["I", "IV", "IX", "XIV", "XX", "XL"]);
  });

  it("names a position in a round", () => {
    expect(at(3, 13)).toBe("III#13");
  });

  it("formats money and missing values", () => {
    expect(usd(4.635388)).toBe("$4.64");
    expect(usd(null)).toBe("not in records");
  });

  it("writes ordinals", () => {
    expect([1, 2, 3, 4, 11, 12, 13, 21, 22].map(ordinal)).toEqual(["1st", "2nd", "3rd", "4th", "11th", "12th", "13th", "21st", "22nd"]);
  });

  it("labels each lineage kind", () => {
    expect(lineageText({ mutation_kind: "reworking", parent_round: 3, parent_position: 3 })).toBe("rework ← III#3");
    expect(lineageText({ mutation_kind: "card_swap", parent_round: 3, parent_position: 3, swapped_axis: "historical-artifact" })).toBe("swap·H ← III#3");
    expect(lineageText({ mutation_kind: "carried", parent_round: 3, parent_position: 13 })).toBe("carried ← III#13");
  });

  it("puts the constraint card first", () => {
    const cards = [
      { card: "a", card_axis: "domain", card_name: "liturgy", interpretation: "" },
      { card: "b", card_axis: "constraint", card_name: "real-time only", interpretation: "" },
    ];
    expect(orderedCards(cards).map((c) => c.card_name)).toEqual(["real-time only", "liturgy"]);
  });
});
