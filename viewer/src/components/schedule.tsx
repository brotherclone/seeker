import Link from "next/link";
import type { LineageExport } from "@/types/export";
import { dayTime, roman, usd } from "@/lib/format";
import { ScheduleStateTag } from "./marks";
import styles from "./schedule.module.css";

export function SchedulePanel({ lineage }: { lineage: LineageExport }) {
  const snapshot = lineage.schedule_snapshot;
  const last = snapshot.last_run;
  const head = lineage.head_round;
  return (
    <section className={`${styles.panel} ${snapshot.review_pending ? styles.pending : ""}`} data-testid="schedule">
      <div className={styles.row}>
        <h2 className={styles.title}>Schedule</h2>
        {last ? <ScheduleStateTag outcome={last.schedule_outcome} /> : <span className="caps">no trigger yet</span>}
      </div>
      {snapshot.review_pending && (
        <p className={styles.review} data-testid="review-pending">
          Round {head != null ? roman(head) : "?"} waits for your sign-off; nothing new runs until then.{" "}
          <Link href="/review">Review it →</Link>
        </p>
      )}
      <dl className={styles.facts}>
        <div>
          <dt className="caps">Last trigger</dt>
          <dd className="mono">
            {last ? `${dayTime(last.started_at)} · ${usd(last.estimated_cost_usd)} of ${usd(last.budget_usd)}` : "none recorded"}
          </dd>
        </div>
        <div>
          <dt className="caps">Next round due</dt>
          <dd className="mono">
            {snapshot.review_pending ? "after sign-off" : snapshot.next_due_at ? dayTime(snapshot.next_due_at) : "at the next trigger"}
          </dd>
        </div>
        <div>
          <dt className="caps">Next review</dt>
          <dd className="mono">round {roman(snapshot.next_review_round)}</dd>
        </div>
        <div>
          <dt className="caps">Total spent</dt>
          <dd className="mono">{usd(snapshot.total_spent_usd)}</dd>
        </div>
      </dl>
      {last?.failure_message && <p className={styles.failure}>{last.failure_message}</p>}
    </section>
  );
}
