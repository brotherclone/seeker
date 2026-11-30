// Presentation only: numerals, labels, money and dates. Nothing here derives a metric.
import type { DrawnCard, IdeaEntry, LineageLink, RoundPosition } from "@/types/export";

const ROMAN: [number, string][] = [
  [1000, "M"], [900, "CM"], [500, "D"], [400, "CD"], [100, "C"], [90, "XC"],
  [50, "L"], [40, "XL"], [10, "X"], [9, "IX"], [5, "V"], [4, "IV"], [1, "I"],
];

export function roman(n: number): string {
  let rest = n;
  let out = "";
  for (const [value, numeral] of ROMAN) {
    while (rest >= value) {
      out += numeral;
      rest -= value;
    }
  }
  return out;
}

/** "III#13": a position in a named round. */
export function at(round: number, position: number): string {
  return `${roman(round)}#${position}`;
}

export function atPosition(p: RoundPosition): string {
  return at(p.round_number, p.position);
}

export function usd(value: number | null | undefined): string {
  return value == null ? "not in records" : `$${value.toFixed(2)}`;
}

export function percent(part: number, whole: number): string {
  return whole ? `${Math.round((part / whole) * 100)}%` : "—";
}

const DAY = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", timeZone: "UTC" });
const DAY_TIME = new Intl.DateTimeFormat("en-GB", {
  day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", hour12: false, timeZone: "UTC",
});

export function day(iso: string | null | undefined): string {
  return iso ? DAY.format(new Date(iso)) : "not in records";
}

export function dayTime(iso: string | null | undefined): string {
  return iso ? `${DAY_TIME.format(new Date(iso))} UTC` : "not in records";
}

export const AXIS_LETTER: Record<string, string> = {
  technique: "T", medium: "M", "historical-artifact": "H", constraint: "C", domain: "D",
};

/** Cards with the constraint first, as the handoff orders them. */
export function orderedCards(cards: DrawnCard[] | null | undefined): DrawnCard[] {
  const all = cards ?? [];
  return [...all.filter((c) => c.card_axis === "constraint"), ...all.filter((c) => c.card_axis !== "constraint")];
}

/** The list label: the two non-constraint card names, "Kriegsspiel · liturgy". */
export function shortLabel(idea: IdeaEntry): string {
  const names = (idea.idea_cards ?? []).filter((c) => c.card_axis !== "constraint").map((c) => c.card_name);
  return names.length ? names.join(" · ") : idea.idea_record.subject;
}

/** "rework ← III#3", "swap·H ← III#3", "carried ← III#13". */
export function lineageText(link: LineageLink): string {
  const parent = at(link.parent_round, link.parent_position);
  switch (link.mutation_kind) {
    case "reworking":
      return `rework ← ${parent}`;
    case "card_swap":
      return `swap·${AXIS_LETTER[link.swapped_axis ?? ""] ?? "?"} ← ${parent}`;
    case "carried":
      return `carried ← ${parent}`;
  }
}

export function ordinal(n: number): string {
  const tens = n % 100;
  if (tens >= 11 && tens <= 13) return `${n}th`;
  const suffix: Record<number, string> = { 1: "st", 2: "nd", 3: "rd" };
  return `${n}${suffix[n % 10] ?? "th"}`;
}

export const CRITICS = ["prosecutor", "skeptic", "taste_critic"] as const;
export type Critic = (typeof CRITICS)[number];
export const CRITIC_LETTER: Record<Critic, string> = { prosecutor: "P", skeptic: "S", taste_critic: "T" };
export const CRITIC_NAME: Record<Critic, string> = {
  prosecutor: "Prosecutor", skeptic: "Skeptic", taste_critic: "Taste critic",
};
export const AXES = ["novelty", "feasibility", "promise"] as const;
export type Axis = (typeof AXES)[number];
