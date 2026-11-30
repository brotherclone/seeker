// Pieces of the round view: survivor cards, the ranked rest, failures and the health panel.
import Link from "next/link";
import type { FailureEntry, IdeaEntry, JudgeHealth, RoundExport } from "@/types/export";
import { AXES, CRITICS, CRITIC_LETTER, at, ordinal, orderedCards, percent, roman, shortLabel } from "@/lib/format";
import { finalStatement, rankOn, ratingOn, severities } from "@/lib/view";
import { CardName, LineageTag, OutcomeWord, RatingGauge, SeverityRow } from "./marks";
import styles from "./round.module.css";

export function ideaHref(round: number, position: number): string {
  return `/round/${round}/idea/${position}`;
}

export function Ratings({ idea }: { idea: IdeaEntry }) {
  return (
    <span className={styles.ratings}>
      {AXES.map((axis) => (
        <RatingGauge key={axis} axis={axis} rating={ratingOn(idea, axis)} strong={axis === "promise"} />
      ))}
    </span>
  );
}

export function SurvivorCard({ round, idea }: { round: RoundExport; idea: IdeaEntry }) {
  const inherited = idea.idea_debate?.carried_from != null;
  return (
    <article className={styles.survivor} data-testid="survivor-card">
      <header className={styles.survivorHead}>
        <span className="caps">Survivor {idea.survivor_rank}</span>
        <Link href={ideaHref(round.round_number, idea.position)} className={`mono ${styles.position}`}>
          {at(round.round_number, idea.position)}
        </Link>
        <LineageTag link={idea.lineage_link} />
      </header>
      <p className={styles.statement}>{finalStatement(idea)}</p>
      <p className={styles.cards}>
        {orderedCards(idea.idea_cards).map((card) => (
          <CardName key={card.card} card={card} />
        ))}
      </p>
      <Ratings idea={idea} />
      <footer className={styles.survivorFoot}>
        <SeverityRow severities={severities(idea)} />
        <OutcomeWord outcome={idea.idea_debate?.defense.outcome} />
        {inherited && <span className={styles.inheritedNote}>inherited debate</span>}
      </footer>
    </article>
  );
}

export function RankedTable({ round, ideas }: { round: RoundExport; ideas: IdeaEntry[] }) {
  if (!ideas.length) return <p className={styles.empty}>No other rated ideas.</p>;
  return (
    <table className={styles.ranked} data-testid="ranked">
      <thead>
        <tr>
          <th scope="col" className="caps">#</th>
          <th scope="col" className="caps">Idea</th>
          <th scope="col" className="caps">Lineage</th>
          <th scope="col" className="caps">Ratings (by promise)</th>
          <th scope="col" className="caps">P · S · T</th>
          <th scope="col" className="caps">Outcome</th>
        </tr>
      </thead>
      <tbody>
        {ideas.map((idea) => (
          <tr key={idea.position} data-testid="ranked-row" data-position={idea.position}>
            <td className="mono">
              <Link href={ideaHref(round.round_number, idea.position)}>#{idea.position}</Link>
            </td>
            <td className={styles.labelCell}>
              <Link href={ideaHref(round.round_number, idea.position)} className={styles.clamp}>
                {shortLabel(idea)}
              </Link>
              <span className={styles.clamp}>{finalStatement(idea)}</span>
            </td>
            <td><LineageTag link={idea.lineage_link} /></td>
            <td><Ratings idea={idea} /></td>
            <td><SeverityRow severities={severities(idea)} /></td>
            <td>
              <OutcomeWord outcome={idea.idea_debate?.defense.outcome} />
              {idea.idea_debate?.carried_from != null && <span className={styles.inheritedNote}>inherited</span>}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export function FailureRows({ failures }: { failures: FailureEntry[] }) {
  if (!failures.length) return null;
  return (
    <ul className={styles.failures} data-testid="failures">
      {failures.map((f) => (
        <li key={f.position} className={styles.failure}>
          <span className="mono">#{f.position}</span>
          <span className="caps">generation failed</span>
          {f.lineage_link ? <LineageTag link={f.lineage_link} /> : <span className="caps">lineage not in records</span>}
          <span className={styles.reason}>{f.reason}</span>
        </li>
      ))}
    </ul>
  );
}

export function WithdrawnList({ round, ideas }: { round: RoundExport; ideas: IdeaEntry[] }) {
  if (!ideas.length) return null;
  return (
    <ul className={styles.withdrawn} data-testid="withdrawn">
      {ideas.map((idea) => (
        <li key={idea.position}>
          <Link href={ideaHref(round.round_number, idea.position)} className="mono">#{idea.position}</Link>{" "}
          <span>{shortLabel(idea)}</span> <OutcomeWord outcome="withdrawn" />
          <span className={styles.note}>does not compete; no ratings</span>
        </li>
      ))}
    </ul>
  );
}

export function SearchLine({ health }: { health: JudgeHealth | null | undefined }) {
  const search = health?.search_health;
  if (!search) return <span data-testid="search-health">broken (no data)</span>;
  return (
    <span data-testid="search-health">
      {search.with_results} of {search.prosecutions} with results · {search.with_errors} with errors · {search.citation_count} citations
    </span>
  );
}

export function JudgeLine({ health }: { health: JudgeHealth | null | undefined }) {
  if (!health?.axis_biases?.length) return <span>not in records</span>;
  return (
    <span>
      A wins {health.axis_biases.map((b) => percent(b.a_wins, b.judged)).join(" / ")}
      {health.both_orders && health.axis_biases[0]?.pairs != null
        ? ` · splits ${health.axis_biases.map((b) => b.splits).join("/")} of ${health.axis_biases[0].pairs}`
        : ""}
    </span>
  );
}

export function HealthPanel({ round }: { round: RoundExport }) {
  const health = round.judge_health;
  return (
    <aside className={styles.health} data-testid="health">
      <h2 className={styles.panelTitle}>Judge health</h2>
      {!health ? (
        <p>No tournament yet; not in records.</p>
      ) : (
        <>
          <table className={styles.healthTable}>
            <thead>
              <tr>
                <th scope="col" className="caps">Axis</th>
                <th scope="col" className="caps">First shown won</th>
                <th scope="col" className="caps">Split pairs</th>
              </tr>
            </thead>
            <tbody>
              {(health.axis_biases ?? []).map((bias) => (
                <tr key={bias.axis_name}>
                  <th scope="row">{bias.axis_name}</th>
                  <td className="mono">{percent(bias.a_wins, bias.judged)} <span className={styles.note}>of {bias.judged}</span></td>
                  <td className="mono">{bias.pairs != null ? `${bias.splits} of ${bias.pairs}` : "one order only"}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className={styles.note}>50% is ideal. Split pairs got different winners in the two orders.</p>
          <h3 className="caps">Severities</h3>
          <table className={styles.healthTable}>
            <thead>
              <tr>
                <th scope="col" className="caps">Critic</th>
                <th scope="col" className="caps">minor</th>
                <th scope="col" className="caps">serious</th>
                <th scope="col" className="caps">fatal</th>
              </tr>
            </thead>
            <tbody>
              {CRITICS.map((critic) => (
                <tr key={critic}>
                  <th scope="row" className="mono">{CRITIC_LETTER[critic]}</th>
                  {(["minor", "serious", "fatal"] as const).map((severity) => (
                    <td key={severity} className="mono">
                      {(health.severity_counts ?? []).find((s) => s.critic === critic && s.severity === severity)?.count ?? 0}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
          <p className={styles.note}>
            Outcomes: {(health.outcome_counts ?? []).map((o) => `${o.count} ${o.outcome}`).join(" · ")}. Inherited debates are left out.
          </p>
        </>
      )}
      <h2 className={styles.panelTitle}>Prior-art search</h2>
      <p><SearchLine health={health} /></p>
    </aside>
  );
}

export function RankLine({ idea }: { idea: IdeaEntry }) {
  return (
    <span className="mono">
      {AXES.map((axis) => {
        const rank = rankOn(idea, axis);
        return rank ? `${axis.slice(0, 1).toUpperCase()} ${ordinal(rank.rank)} of ${rank.rated_count}` : null;
      })
        .filter(Boolean)
        .join(" · ") || "not rated"}
    </span>
  );
}

export function RoundTitle({ round }: { round: RoundExport }) {
  return <span className={styles.numeral}>{roman(round.round_number)}</span>;
}
