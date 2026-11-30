import Link from "next/link";
import { LineageTag } from "@/components/marks";
import { JudgeLine, SearchLine, SurvivorCard, ideaHref } from "@/components/round";
import { SchedulePanel } from "@/components/schedule";
import { FamilyTree } from "@/components/tree";
import { at, day, roman, shortLabel, usd } from "@/lib/format";
import { exportData, survivorsOf } from "@/lib/view";
import type { RoundExport } from "@/types/export";
import styles from "./overview.module.css";

export default function Overview() {
  const data = exportData();
  if (!data) return null;
  const loads = (data.lineage.round_numbers ?? []).map((n) => ({ n, load: data.rounds.get(n) }));
  const rounds = loads.flatMap(({ load }) => (load?.ok ? [load.round] : []));
  const latestComplete = [...rounds].reverse().find((r) => (r.survivors ?? []).length > 0);
  return (
    <main className="page">
      <SchedulePanel lineage={data.lineage} />

      {latestComplete && (
        <section className={styles.phoneOnly} aria-label="Latest survivors">
          <h2 className={styles.section}>Round {roman(latestComplete.round_number)} survivors</h2>
          {survivorsOf(latestComplete).map((idea) => (
            <SurvivorCard key={idea.position} round={latestComplete} idea={idea} />
          ))}
        </section>
      )}

      <section>
        <h2 className={styles.section}>Rounds</h2>
        <ol className={styles.columns} data-testid="round-columns">
          {loads.map(({ n, load }) => (
            <li key={n} className={styles.column} data-testid="round-column" data-round={n}>
              {load?.ok ? <RoundColumn round={load.round} /> : (
                <>
                  <Link href={`/round/${n}`} className={styles.numeral}>{roman(n)}</Link>
                  <p className={styles.bad}>{load ? `${load.file}: ${load.error}` : "not in records"}</p>
                </>
              )}
            </li>
          ))}
        </ol>
      </section>

      <section>
        <h2 className={styles.section}>Family tree</h2>
        <FamilyTree rounds={rounds} />
      </section>
    </main>
  );
}

function RoundColumn({ round }: { round: RoundExport }) {
  const n = round.round_number;
  const share = Math.min(1, round.round_cost_usd / round.cap_usd);
  const survivors = survivorsOf(round);
  return (
    <>
      <div className={styles.columnHead}>
        <Link href={`/round/${n}`} className={styles.numeral}>{roman(n)}</Link>
        <span className="caps">{day(round.generated_at)}</span>
        {round.review_point && <span className={styles.reviewMark}>{round.signed_off ? "reviewed" : "review"}</span>}
      </div>
      <div className={styles.cost}>
        <span className={`${styles.costBar} ${round.round_status === "stopped_at_cap" ? styles.costDashed : ""}`}>
          <span className={styles.costFill} style={{ width: `${share * 100}%` }} />
        </span>
        <span className="mono">{usd(round.round_cost_usd)} / {usd(round.cap_usd)}</span>
      </div>
      {round.round_status !== "complete" && (
        <p className={styles.state} data-testid="column-status">
          {round.round_status === "running" ? "running · no survivors yet" : "stopped at cap · resumes at next trigger"}
        </p>
      )}
      <ol className={styles.survivors}>
        {survivors.map((idea) => (
          <li key={idea.position}>
            <Link href={ideaHref(n, idea.position)} className="mono">{at(n, idea.position)}</Link>
            <span className={styles.label}>{shortLabel(idea)}</span>
            <LineageTag link={idea.lineage_link} />
          </li>
        ))}
      </ol>
      <div className={styles.yield} data-testid="yield">
        {n === 1 ? (
          <span className="caps">first round, no parents</span>
        ) : (round.child_yields ?? []).length ? (
          (round.child_yields ?? []).map((y) => (
            <span key={y.parent_position} className={styles.yieldRow} title={`${y.beat_parent} of ${y.children} children of ${at(n, y.parent_position)} beat it`}>
              <span className="mono">{at(n, y.parent_position)}</span>
              {Array.from({ length: y.children }, (_, i) => (
                <span key={i} className={i < y.beat_parent ? styles.dotBeat : styles.dot} />
              ))}
            </span>
          ))
        ) : (
          <span className="caps">children over parent not in records</span>
        )}
      </div>
      <p className={styles.oneLiner}><span className="caps">search</span> <SearchLine health={round.judge_health} /></p>
      <p className={styles.oneLiner}><span className="caps">judge</span> <JudgeLine health={round.judge_health} /></p>
    </>
  );
}
