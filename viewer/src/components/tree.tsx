// The family tree of survivors: labelled boxes up to six rounds, the track view past that.
// Layout only: positions come from the exported lineage links; nothing is scored here.
import type { IdeaEntry, RoundExport } from "@/types/export";
import { at, roman, shortLabel } from "@/lib/format";
import { survivorsOf } from "@/lib/view";
import styles from "./tree.module.css";

const BOX_LIMIT = 6;

interface Node {
  round: number;
  idea: IdeaEntry;
  x: number;
  y: number;
}

function key(round: number, position: number): string {
  return `${round}#${position}`;
}

function edgeClass(kind: string | undefined): string {
  if (kind === "carried") return styles.carried;
  if (kind === "card_swap") return styles.swap;
  return styles.rework;
}

/** Rounds that finished with survivors, oldest first. */
function survivingRounds(rounds: RoundExport[]): RoundExport[] {
  return rounds.filter((r) => (r.survivors ?? []).length > 0);
}

export function FamilyTree({ rounds }: { rounds: RoundExport[] }) {
  const shown = survivingRounds(rounds);
  if (!shown.length) return <p className={styles.note}>No survivors yet.</p>;
  return shown.length > BOX_LIMIT ? <TrackView rounds={shown} all={rounds} /> : <BoxTree rounds={shown} />;
}

function hasSurvivingChild(rounds: RoundExport[], index: number, position: number): boolean | null {
  const next = rounds[index + 1];
  if (!next) return null;
  return survivorsOf(next).some((c) => c.lineage_link?.parent_position === position);
}

function BoxTree({ rounds }: { rounds: RoundExport[] }) {
  const col = 230;
  const row = 76;
  const boxW = 170;
  const boxH = 52;
  const nodes = new Map<string, Node>();
  rounds.forEach((round, i) => {
    survivorsOf(round).forEach((idea, j) => {
      nodes.set(key(round.round_number, idea.position), { round: round.round_number, idea, x: i * col, y: 28 + j * row });
    });
  });
  const width = rounds.length * col - (col - boxW) + 24;
  const height = 28 + 3 * row;
  return (
    <div className={styles.scroller} data-testid="box-tree">
      <div className={styles.plot} style={{ width, height }}>
        <svg width={width} height={height} className={styles.edges} aria-hidden="true">
          {[...nodes.values()].map((node) => {
            const link = node.idea.lineage_link;
            const parent = link ? nodes.get(key(link.parent_round, link.parent_position)) : undefined;
            if (!link || !parent) return null;
            const x1 = parent.x + boxW;
            const y1 = parent.y + boxH / 2;
            const x2 = node.x;
            const y2 = node.y + boxH / 2;
            const mid = (x1 + x2) / 2;
            const d = `M${x1},${y1} C${mid},${y1} ${mid},${y2} ${x2},${y2}`;
            return (
              <g key={key(node.round, node.idea.position)} data-kind={link.mutation_kind}>
                {link.mutation_kind === "carried" && <path d={d} className={styles.carriedCore} />}
                <path d={d} className={edgeClass(link.mutation_kind)} />
              </g>
            );
          })}
          {rounds.map((round, i) =>
            survivorsOf(round).map((idea) => {
              if (hasSurvivingChild(rounds, i, idea.position) !== false) return null;
              const node = nodes.get(key(round.round_number, idea.position));
              if (!node) return null;
              return <text key={`x-${node.round}-${idea.position}`} x={node.x + boxW + 6} y={node.y + boxH / 2 + 4} className={styles.end}>✕</text>;
            }),
          )}
        </svg>
        {rounds.map((round, i) => (
          <span key={round.round_number} className={`caps ${styles.colLabel}`} style={{ left: i * col }}>Round {roman(round.round_number)}</span>
        ))}
        {[...nodes.values()].map((node) => (
          <a
            key={key(node.round, node.idea.position)}
            href={`/round/${node.round}/idea/${node.idea.position}`}
            className={`${styles.box} ${node.idea.lineage_link?.mutation_kind === "carried" ? styles.boxCarried : ""}`}
            style={{ left: node.x, top: node.y, width: boxW, height: boxH }}
            data-testid="tree-node"
          >
            <span className="mono">{at(node.round, node.idea.position)}</span>
            <span className={styles.boxLabel}>{shortLabel(node.idea)}</span>
          </a>
        ))}
      </div>
    </div>
  );
}

function TrackView({ rounds, all }: { rounds: RoundExport[]; all: RoundExport[] }) {
  const col = 56;
  const lane = 30;
  const top = 34;
  const lanes = new Map<string, number>();
  let laneCount = 0;
  const nodes: (Node & { lane: number })[] = [];
  rounds.forEach((round, i) => {
    const used = new Set<number>();
    const ordered = [...survivorsOf(round)].sort(
      (a, b) => Number(b.lineage_link?.mutation_kind === "carried") - Number(a.lineage_link?.mutation_kind === "carried"),
    );
    for (const idea of ordered) {
      const link = idea.lineage_link;
      const parentLane = link ? lanes.get(key(link.parent_round, link.parent_position)) : undefined;
      let chosen: number | undefined;
      if (link?.mutation_kind === "carried" && parentLane !== undefined && !used.has(parentLane)) chosen = parentLane;
      for (let d = 0; chosen === undefined; d++) {
        const base = parentLane ?? 0;
        for (const candidate of [base - d, base + d]) {
          if (candidate >= 0 && !used.has(candidate)) {
            chosen = candidate;
            break;
          }
        }
      }
      used.add(chosen);
      laneCount = Math.max(laneCount, chosen + 1);
      lanes.set(key(round.round_number, idea.position), chosen);
      nodes.push({ round: round.round_number, idea, lane: chosen, x: i * col + col / 2, y: top + chosen * lane });
    }
  });
  const byKey = new Map(nodes.map((n) => [key(n.round, n.idea.position), n]));
  const barTop = top + laneCount * lane + 8;
  const barH = 28;
  const width = rounds.length * col;
  const height = barTop + barH + 18;
  const byRound = new Map(all.map((r) => [r.round_number, r]));
  return (
    <div className={styles.scroller} data-testid="track-view">
      <svg width={width} height={height} className={styles.track} role="img" aria-label={`Survivor lineage across ${rounds.length} rounds`}>
        {rounds.map((round, i) => (
          <g key={round.round_number}>
            <text x={i * col + col / 2} y={14} className={styles.numeral} textAnchor="middle">{roman(round.round_number)}</text>
            {byRound.get(round.round_number)?.review_point && (
              <line x1={(i + 1) * col} x2={(i + 1) * col} y1={20} y2={height} className={styles.review} data-testid="review-mark" />
            )}
          </g>
        ))}
        {nodes.map((node) => {
          const link = node.idea.lineage_link;
          const parent = link ? byKey.get(key(link.parent_round, link.parent_position)) : undefined;
          if (!link || !parent) return null;
          return (
            <g key={`e-${key(node.round, node.idea.position)}`}>
              {link.mutation_kind === "carried" && <line x1={parent.x} y1={parent.y} x2={node.x} y2={node.y} className={styles.carriedCore} />}
              <line x1={parent.x} y1={parent.y} x2={node.x} y2={node.y} className={edgeClass(link.mutation_kind)} />
            </g>
          );
        })}
        {nodes.map((node) => (
          <a key={key(node.round, node.idea.position)} href={`/round/${node.round}/idea/${node.idea.position}`} data-testid="tree-node">
            <title>{`${at(node.round, node.idea.position)} ${shortLabel(node.idea)}`}</title>
            <circle cx={node.x} cy={node.y} r={7} className={styles.dot} />
            <circle cx={node.x} cy={node.y} r={14} className={styles.hit} />
          </a>
        ))}
        {rounds.map((round, i) => {
          const bred = round.children_bred;
          const beat = round.children_beating;
          if (bred == null || beat == null || bred === 0) return null;
          const h = (beat / bred) * barH;
          return (
            <g key={`b-${round.round_number}`}>
              <rect x={i * col + 18} y={barTop} width={20} height={barH} className={styles.barTrack} />
              <rect x={i * col + 18} y={barTop + barH - h} width={20} height={h} className={styles.bar} />
            </g>
          );
        })}
      </svg>
      <p className={styles.note}>Columns are rounds; a thread keeps its lane while carried. Dotted rules mark review points; bars show children beating their parent.</p>
    </div>
  );
}
