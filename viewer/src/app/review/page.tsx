import { CopyCommand } from "@/components/CopyCommand";
import { SurvivorCard } from "@/components/round";
import { percent, roman, usd } from "@/lib/format";
import { exportData, roundOf, survivorsOf } from "@/lib/view";
import type { RoundExport } from "@/types/export";
import styles from "./review.module.css";

export default function ReviewPage() {
  const data = exportData();
  if (!data) return null;
  const lineage = data.lineage;
  const head = lineage.head_round ?? null;
  const headRound = head != null ? roundOf(data, head) : undefined;
  const rounds = (lineage.round_numbers ?? []).flatMap((n) => {
    const r = roundOf(data, n);
    return r ? [r] : [];
  });
  const command = `uv run seeker-schedule approve ${lineage.approve_path} --note ""`;
  const pending = lineage.schedule_snapshot.review_pending;
  const { forSigning, against } = headRound ? readings(headRound) : { forSigning: [], against: [] };
  return (
    <main className="page">
      <p className="caps">Review · round {head != null ? roman(head) : "?"}</p>
      <h1 className={styles.question}>
        {pending
          ? `Sign off round ${roman(head ?? 0)} and let the lineage go on?`
          : `No review is pending. The next review point is round ${roman(lineage.schedule_snapshot.next_review_round)}.`}
      </h1>

      {headRound && (
        <section>
          <h2 className={styles.section}>The head&apos;s survivors</h2>
          <div className={styles.survivors}>
            {survivorsOf(headRound).map((idea) => <SurvivorCard key={idea.position} round={headRound} idea={idea} />)}
          </div>
        </section>
      )}

      <section>
        <h2 className={styles.section}>Across the rounds</h2>
        <div className={styles.trends}>
          <Trend
            title="Mutation yield"
            caption="children beating their carried parent, within each round"
            rows={rounds.map((r) => ({
              n: r.round_number,
              share: r.children_bred ? (r.children_beating ?? 0) / r.children_bred : null,
              text: r.children_bred != null ? `${r.children_beating} of ${r.children_bred}` : r.round_number === 1 ? "first round" : "not in records",
            }))}
          />
          <Trend
            title="Survivor turnover"
            caption="survivors that are new, not carried"
            rows={rounds.map((r) => ({
              n: r.round_number,
              share: r.survivor_turnover != null && (r.survivors ?? []).length ? r.survivor_turnover / (r.survivors ?? []).length : null,
              text: r.survivor_turnover != null ? `${r.survivor_turnover} of ${(r.survivors ?? []).length}` : r.round_number === 1 ? "first round" : "not in records",
            }))}
          />
          <Trend
            title="Cost per round"
            caption="against the cap"
            rows={rounds.map((r) => ({ n: r.round_number, share: Math.min(1, r.round_cost_usd / r.cap_usd), text: usd(r.round_cost_usd) }))}
          />
        </div>
        <p className={styles.note}>Ratings reset every round, so no rating is compared across rounds.</p>
      </section>

      {headRound && (
        <section className={styles.args}>
          <div>
            <h2 className={styles.section}>For signing off</h2>
            <ul data-testid="for">{forSigning.length ? forSigning.map((t) => <li key={t}>{t}</li>) : <li>Nothing in the records argues for it.</li>}</ul>
          </div>
          <div>
            <h2 className={styles.section}>Against</h2>
            <ul data-testid="against">{against.length ? against.map((t) => <li key={t}>{t}</li>) : <li>Nothing in the records argues against it.</li>}</ul>
          </div>
        </section>
      )}

      <section>
        <h2 className={styles.section}>Sign off</h2>
        <p className={styles.note}>Run this in the Seeker checkout after reading the survivors. Put what to remember in <code>--note</code>.</p>
        <CopyCommand command={command} />
        <p className={styles.lastNote} data-testid="last-note">
          <span className="caps">last note</span>{" "}
          {lineage.last_review_note ? `“${lineage.last_review_note}”` : "none: the last sign-off left no note"}
        </p>
      </section>
    </main>
  );
}

/** Plain statements of exported figures, sorted into the two columns. No figure is scored. */
function readings(round: RoundExport): { forSigning: string[]; against: string[] } {
  const forSigning: string[] = [];
  const against: string[] = [];
  const n = roman(round.round_number);
  if (round.round_status === "complete") forSigning.push(`Round ${n} finished its tournament.`);
  else against.push(`Round ${n} is ${round.round_status.replace(/_/g, " ")}.`);
  const cost = `${usd(round.round_cost_usd)} of ${usd(round.cap_usd)}`;
  (round.round_cost_usd <= round.cap_usd ? forSigning : against).push(`It cost ${cost}.`);
  if (round.children_bred != null) {
    const line = `${round.children_beating} of ${round.children_bred} children beat their parent on promise.`;
    (round.children_beating ? forSigning : against).push(line);
  }
  if (round.survivor_turnover != null) {
    const line = `${round.survivor_turnover} of the survivors are new; the rest were carried.`;
    (round.survivor_turnover ? forSigning : against).push(line);
  }
  const biases = round.judge_health?.axis_biases ?? [];
  if (biases.length) {
    against.push(`The idea shown first won ${biases.map((b) => `${percent(b.a_wins, b.judged)} on ${b.axis_name}`).join(", ")}; 50% is ideal.`);
  }
  const search = round.judge_health?.search_health;
  if (search) forSigning.push(`Prior-art search returned results for ${search.with_results} of ${search.prosecutions} prosecutions.`);
  else against.push("Prior-art search health is not recorded for this round.");
  const failed = (round.round_failures ?? []).length;
  if (failed) against.push(`${failed} ${failed === 1 ? "position" : "positions"} failed to generate.`);
  return { forSigning, against };
}

function Trend({ title, caption, rows }: { title: string; caption: string; rows: { n: number; share: number | null; text: string }[] }) {
  return (
    <figure className={styles.trend}>
      <figcaption>
        <span className={styles.trendTitle}>{title}</span>
        <span className={styles.note}>{caption}</span>
      </figcaption>
      <ol>
        {rows.map((row) => (
          <li key={row.n}>
            <span className="mono">{roman(row.n)}</span>
            <span className={styles.track}>{row.share != null && <span className={styles.fill} style={{ width: `${row.share * 100}%` }} />}</span>
            <span className="mono">{row.text}</span>
          </li>
        ))}
      </ol>
    </figure>
  );
}
