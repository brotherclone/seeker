// Lookups over the export: finding a round, an idea, its parent or children. These select and
// order fields the exporter wrote; none of them computes a metric.
import type { Comparison, IdeaEntry, Rating, RoundExport, Severity } from "@/types/export";
import { type ExportData, type RoundLoad, loadExport } from "./data";
import type { Axis, Critic } from "./format";

export function roundLoad(data: ExportData, n: number): RoundLoad | undefined {
  return data.rounds.get(n);
}

export function roundOf(data: ExportData, n: number): RoundExport | undefined {
  const load = data.rounds.get(n);
  return load?.ok ? load.round : undefined;
}

export function exportData(): ExportData | null {
  const load = loadExport();
  return load.ok ? load.data : null;
}

export function ideaAt(round: RoundExport, position: number): IdeaEntry | undefined {
  return (round.round_ideas ?? []).find((i) => i.position === position);
}

export function ratingOn(idea: IdeaEntry, axis: Axis): Rating | undefined {
  return (idea.ratings ?? []).find((r) => r.axis_name === axis);
}

export function rankOn(idea: IdeaEntry, axis: Axis) {
  return (idea.axis_ranks ?? []).find((r) => r.axis_name === axis);
}

/** Each critic's severity in this idea's debate; a missing critic has none. */
export function severities(idea: IdeaEntry): Partial<Record<Critic, Severity>> {
  const out: Partial<Record<Critic, Severity>> = {};
  for (const critique of idea.idea_debate?.critiques ?? []) {
    out[critique.role_name as Critic] = critique.severity;
  }
  return out;
}

export function survivorsOf(round: RoundExport): IdeaEntry[] {
  return (round.survivors ?? []).map((p) => ideaAt(round, p)).filter((i): i is IdeaEntry => i !== undefined);
}

export function withdrawn(idea: IdeaEntry): boolean {
  return idea.idea_debate?.defense.outcome === "withdrawn";
}

/** The rated ideas that did not survive, ordered by their promise rating alone. */
export function restByPromise(round: RoundExport): IdeaEntry[] {
  const survivors = new Set(round.survivors ?? []);
  return (round.round_ideas ?? [])
    .filter((i) => !survivors.has(i.position) && !withdrawn(i))
    .sort((a, b) => (ratingOn(b, "promise")?.rating ?? -Infinity) - (ratingOn(a, "promise")?.rating ?? -Infinity) || a.position - b.position);
}

export function withdrawnIdeas(round: RoundExport): IdeaEntry[] {
  return (round.round_ideas ?? []).filter(withdrawn);
}

export function comparisonsOf(round: RoundExport, idea: IdeaEntry): Comparison[] {
  const all = round.comparisons ?? [];
  return (idea.comparison_indexes ?? []).map((i) => all[i]).filter((c): c is Comparison => c !== undefined);
}

export function finalStatement(idea: IdeaEntry): string {
  return idea.idea_debate?.final_statement ?? idea.idea_record.statement;
}

/** The ideas in round n + 1 whose lineage names this one as parent. */
export function childrenOf(data: ExportData, round: number, position: number): IdeaEntry[] {
  const next = roundOf(data, round + 1);
  return (next?.round_ideas ?? []).filter((i) => i.lineage_link?.parent_position === position);
}

export interface ChainLink {
  round: number;
  idea: IdeaEntry;
}

/** This idea and its ancestors, newest first, as far back as the loaded rounds reach. */
export function chainOf(data: ExportData, round: number, idea: IdeaEntry): ChainLink[] {
  const chain: ChainLink[] = [{ round, idea }];
  let current = idea;
  let n = round;
  while (current.lineage_link) {
    const parentRound = roundOf(data, current.lineage_link.parent_round);
    const parent = parentRound ? ideaAt(parentRound, current.lineage_link.parent_position) : undefined;
    if (!parent) break;
    n = current.lineage_link.parent_round;
    chain.push({ round: n, idea: parent });
    current = parent;
  }
  return chain;
}

export function isRound(value: string): number | null {
  return /^\d+$/.test(value) ? Number(value) : null;
}
