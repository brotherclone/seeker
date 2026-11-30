// The shared encodings from the handoff's "Tokens and encodings" table.
import type { DefenseOutcome, DrawnCard, LineageLink, Rating, ScheduleOutcome, Severity } from "@/types/export";
import { AXIS_LETTER, CRITIC_LETTER, CRITICS, type Critic, lineageText } from "@/lib/format";
import styles from "./marks.module.css";

const GAUGE_SCALE = 250;
const GAUGE_ORIGIN = 1500;

/** One rating as a number with a gauge diverging from the 1500 tick, ±250 full scale. */
export function RatingGauge({ axis, rating, strong = false }: { axis: string; rating: Rating | undefined; strong?: boolean }) {
  if (!rating) {
    return (
      <span className={styles.rating} data-testid={`rating-${axis}`}>
        <span className="caps">{axis.slice(0, 1).toUpperCase()}</span>
        <span className={styles.value}>—</span>
      </span>
    );
  }
  const offset = Math.max(-1, Math.min(1, (rating.rating - GAUGE_ORIGIN) / GAUGE_SCALE));
  const half = 30;
  const width = Math.abs(offset) * half;
  const x = offset >= 0 ? half : half - width;
  return (
    <span className={styles.rating} data-testid={`rating-${axis}`} title={`${axis} ${Math.round(rating.rating)}`}>
      <span className="caps">{axis.slice(0, 1).toUpperCase()}</span>
      <span className={`${styles.value} ${strong ? styles.strong : ""}`}>{Math.round(rating.rating)}</span>
      <svg className={styles.gauge} viewBox="0 0 60 8" width="60" height="8" aria-hidden="true">
        <line x1="0" x2="60" y1="4" y2="4" className={styles.gaugeTrack} />
        <rect x={x} y="1.5" width={width} height="5" className={styles.gaugeBar} />
        <line x1={half} x2={half} y1="0" y2="8" className={styles.gaugeTick} />
      </svg>
    </span>
  );
}

/** An 11 px square: outline for minor, half-filled for serious, solid seal for fatal. */
export function SeverityGlyph({ severity }: { severity: Severity | null }) {
  if (severity === null) {
    return <span className={styles.glyphMissing} aria-label="no valid answer" data-severity="missing">–</span>;
  }
  return (
    <svg className={styles.glyph} viewBox="0 0 11 11" width="11" height="11" role="img" aria-label={severity} data-severity={severity}>
      {severity === "fatal" ? (
        <rect x="0.5" y="0.5" width="10" height="10" className={styles.fatal} />
      ) : (
        <>
          {severity === "serious" && <rect x="0.5" y="5.5" width="10" height="5" className={styles.fill} />}
          <rect x="0.5" y="0.5" width="10" height="10" className={styles.outline} />
        </>
      )}
    </svg>
  );
}

/** P · S · T severities for one debate; a dash for a critic with no valid critique. */
export function SeverityRow({ severities }: { severities: Partial<Record<Critic, Severity>> }) {
  return (
    <span className={styles.severityRow} data-testid="severities">
      {CRITICS.map((critic) => (
        <span key={critic} className={styles.severityItem}>
          <span className="caps">{CRITIC_LETTER[critic]}</span>
          <SeverityGlyph severity={severities[critic] ?? null} />
        </span>
      ))}
    </span>
  );
}

const AXIS_CLASS: Record<string, string> = {
  technique: styles.axT, medium: styles.axM, "historical-artifact": styles.axH, constraint: styles.axC, domain: styles.axD,
};

/** A bracket letter in deck colour: [C] [T] [M] [H] [D]. */
export function AxisTag({ axis }: { axis: string }) {
  return (
    <span className={`${styles.axis} ${AXIS_CLASS[axis] ?? ""}`} title={axis}>
      [{AXIS_LETTER[axis] ?? "?"}]
    </span>
  );
}

export function CardName({ card }: { card: DrawnCard }) {
  return (
    <span className={styles.card}>
      <AxisTag axis={card.card_axis} /> {card.card_name}
    </span>
  );
}

/** "rework ← III#3"; carried gets the double rule. */
export function LineageTag({ link }: { link: LineageLink | null | undefined }) {
  if (!link) return <span className={styles.lineage}>drawn</span>;
  return (
    <span className={`${styles.lineage} ${link.mutation_kind === "carried" ? styles.carried : ""}`} data-kind={link.mutation_kind}>
      {lineageText(link)}
    </span>
  );
}

export function OutcomeWord({ outcome }: { outcome: DefenseOutcome | null | undefined }) {
  if (!outcome) return <span className={styles.outcome}>not debated</span>;
  return <span className={`${styles.outcome} ${outcome === "withdrawn" ? styles.struck : ""}`}>{outcome}</span>;
}

const STATE_CLASS: Record<ScheduleOutcome, string> = {
  advanced: styles.stAdvanced,
  too_soon: styles.stTooSoon,
  awaiting_review: styles.stAwaiting,
  budget: styles.stBudget,
  failed: styles.stFailed,
  locked: styles.stTooSoon,
};

export function ScheduleStateTag({ outcome }: { outcome: ScheduleOutcome }) {
  return <span className={`${styles.state} ${STATE_CLASS[outcome]}`} data-outcome={outcome}>{outcome}</span>;
}

export function MoveTag({ move }: { move: "concede" | "rebut" }) {
  return <span className={`${styles.move} ${move === "rebut" ? styles.rebuts : styles.concedes}`}>{move === "rebut" ? "REBUTS" : "CONCEDES"}</span>;
}
