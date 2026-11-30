import Link from "next/link";
import { notFound } from "next/navigation";
import { ProblemPanel } from "@/components/ProblemPanel";
import { FailureRows, HealthPanel, RankedTable, SurvivorCard, WithdrawnList } from "@/components/round";
import { day, roman, usd } from "@/lib/format";
import { exportData, isRound, restByPromise, survivorsOf, withdrawnIdeas } from "@/lib/view";
import styles from "../round.module.css";

export default async function RoundPage({ params }: { params: Promise<{ n: string }> }) {
  const data = exportData();
  if (!data) return null;
  const n = isRound((await params).n);
  const load = n === null ? undefined : data.rounds.get(n);
  if (n === null || !load) notFound();
  if (!load.ok) {
    return (
      <main className="page">
        <ProblemPanel title={`Round ${roman(n)} cannot be shown`} message={`${load.file}: ${load.error}`} />
      </main>
    );
  }
  const round = load.round;
  const numbers = data.lineage.round_numbers ?? [];
  const index = numbers.indexOf(n);
  const prev = index > 0 ? numbers[index - 1] : null;
  const next = index >= 0 && index < numbers.length - 1 ? numbers[index + 1] : null;
  const survivors = survivorsOf(round);
  const rest = restByPromise(round);
  const competing = (round.round_ideas ?? []).filter((i) => i.idea_debate?.defense.outcome !== "withdrawn").length;
  const unfinished = round.round_status !== "complete";
  return (
    <main className="page">
      <div className={styles.head}>
        <div>
          <p className="caps">Round · {round.reading} · {day(round.generated_at)}</p>
          <h1 className={styles.title}>
            {roman(n)}
            {unfinished && (
              <span className={styles.status} data-testid="round-status">
                {round.round_status === "running" ? "running" : "stopped at cap · unfinished"}
              </span>
            )}
          </h1>
        </div>
        <nav className={styles.pager} aria-label="Rounds">
          {prev !== null ? <Link href={`/round/${prev}`}>← Round {roman(prev)}</Link> : <span className="caps">first round</span>}
          {next !== null ? <Link href={`/round/${next}`}>Round {roman(next)} →</Link> : <span className="caps">latest</span>}
        </nav>
      </div>

      <dl className={styles.strip} data-testid="summary">
        <div><dt className="caps">Cost</dt><dd className="mono">{usd(round.round_cost_usd)} of {usd(round.cap_usd)}</dd></div>
        <div><dt className="caps">Ideas</dt><dd className="mono">{competing} competing · {(round.round_failures ?? []).length} failed</dd></div>
        <div><dt className="caps">Rulings</dt><dd className="mono">{(round.comparisons ?? []).length}{round.both_orders ? " · both orders" : ""}</dd></div>
        <div>
          <dt className="caps">Children</dt>
          <dd className="mono" data-testid="children-yield">
            {round.children_bred != null ? `${round.children_bred} bred · ${round.children_beating} beat their parent` : n === 1 ? "first round, no parents" : "not in records"}
          </dd>
        </div>
      </dl>
      {round.round_status === "stopped_at_cap" && (
        <p className={styles.notice} data-testid="resumes">Stopped at the cap with a partial tournament; resumes at next trigger.</p>
      )}
      {round.round_status === "running" && (
        <p className={styles.notice}>Still running: ideas so far, no survivors until the tournament ends.</p>
      )}

      <div className={styles.layout}>
        <div className={styles.main}>
          {survivors.length > 0 && (
            <section>
              <h2 className={styles.section}>Survivors</h2>
              <div className={styles.survivors}>
                {survivors.map((idea) => <SurvivorCard key={idea.position} round={round} idea={idea} />)}
              </div>
            </section>
          )}
          <section>
            <h2 className={styles.section}>{survivors.length ? "The rest, by promise" : "Ideas, by promise"}</h2>
            <RankedTable round={round} ideas={rest} />
          </section>
          {(round.round_failures ?? []).length > 0 && (
            <section>
              <h2 className={styles.section}>Generation failures</h2>
              <FailureRows failures={round.round_failures ?? []} />
            </section>
          )}
          {withdrawnIdeas(round).length > 0 && (
            <section>
              <h2 className={styles.section}>Withdrawn</h2>
              <WithdrawnList round={round} ideas={withdrawnIdeas(round)} />
            </section>
          )}
        </div>
        <HealthPanel round={round} />
      </div>
    </main>
  );
}
