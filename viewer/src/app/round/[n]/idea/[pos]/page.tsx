import Link from "next/link";
import { notFound } from "next/navigation";
import { ProblemPanel } from "@/components/ProblemPanel";
import { AxisTag, LineageTag, MoveTag, OutcomeWord, RatingGauge, SeverityGlyph } from "@/components/marks";
import { ideaHref } from "@/components/round";
import { AXES, CRITICS, CRITIC_NAME, at, ordinal, orderedCards, roman, shortLabel } from "@/lib/format";
import { chainOf, childrenOf, comparisonsOf, exportData, ideaAt, isRound, rankOn, ratingOn } from "@/lib/view";
import type { Critique, Reply } from "@/types/export";
import styles from "./idea.module.css";

export default async function IdeaPage({ params }: { params: Promise<{ n: string; pos: string }> }) {
  const data = exportData();
  if (!data) return null;
  const { n: rawN, pos: rawPos } = await params;
  const n = isRound(rawN);
  const pos = isRound(rawPos);
  const load = n === null ? undefined : data.rounds.get(n);
  if (n === null || pos === null || !load) notFound();
  if (!load.ok) {
    return (
      <main className="page">
        <ProblemPanel title={`Round ${roman(n)} cannot be shown`} message={`${load.file}: ${load.error}`} />
      </main>
    );
  }
  const round = load.round;
  const idea = ideaAt(round, pos);
  if (!idea) notFound();
  const record = idea.idea_record;
  const debate = idea.idea_debate;
  const revision = debate?.defense.revision;
  const statement = debate?.final_statement ?? record.statement;
  const carried = debate?.carried_from != null ? debate.carried_from : null;
  const children = childrenOf(data, n, pos);
  const chain = chainOf(data, n, idea);
  const rulings = comparisonsOf(round, idea);
  const subject = revision?.subject ?? record.subject;
  const behavior = revision?.behavior ?? record.behavior;
  const rationale = revision?.rationale ?? record.rationale;

  return (
    <main className="page">
      <p className="caps">
        <Link href={`/round/${n}`}>Round {roman(n)}</Link> · idea {at(n, pos)} · {shortLabel(idea)}
      </p>
      {carried !== null && idea.lineage_link && (
        <div className={styles.inherited} data-testid="inherited-banner">
          <span className="caps">INHERITED</span> This debate was carried from {at(idea.lineage_link.parent_round, carried)}, not run in
          round {roman(n)}. Its text is shown as recorded; a prosecutor in an older debate may report search failures from before the
          search fix.
        </div>
      )}

      <div className={styles.layout}>
        <article className={styles.main}>
          <header className={styles.statementBlock}>
            <div className={styles.tags}>
              <LineageTag link={idea.lineage_link} />
              <OutcomeWord outcome={debate?.defense.outcome} />
              {idea.survivor_rank != null && <span className="caps">survivor {idea.survivor_rank}</span>}
            </div>
            <h1 className={styles.statement} data-testid="statement">{statement}</h1>
            {statement !== record.statement && (
              <details className={styles.original}>
                <summary className="caps">Original statement</summary>
                <p>{record.statement}</p>
              </details>
            )}
          </header>

          <dl className={styles.xyz}>
            <div><dt className="caps">X · subject</dt><dd>{subject}</dd></div>
            <div><dt className="caps">Y · behavior</dt><dd>{behavior}</dd></div>
            <div><dt className="caps">Z · rationale</dt><dd>{rationale}</dd></div>
          </dl>

          <section>
            <h2 className={styles.section}>The draw</h2>
            <ul className={styles.draw}>
              {orderedCards(idea.idea_cards).map((card) => (
                <li key={card.card}>
                  <span className={styles.cardName}><AxisTag axis={card.card_axis} /> {card.card_name}</span>
                  <span className={styles.reading}>{card.interpretation}</span>
                </li>
              ))}
            </ul>
            <p className="caps">home field · {idea.home_field}</p>
          </section>

          <section>
            <h2 className={styles.section}>The debate</h2>
            {!debate ? (
              <p className={styles.note}>Not debated yet.</p>
            ) : (
              <ol className={styles.pairs}>
                {CRITICS.map((critic, i) => {
                  const critique = debate.critiques.find((c) => c.role_name === critic);
                  const reply = debate.defense.replies.find((r) => r.answers === critic);
                  return (
                    <li key={critic} className={styles.pair}>
                      <span className={styles.knot} aria-hidden="true">{i + 1}</span>
                      {critique ? <CritiqueBlock critique={critique} /> : <MissingCritique critic={CRITIC_NAME[critic]} />}
                      {reply ? <ReplyBlock reply={reply} /> : <div className={styles.replyEmpty} />}
                    </li>
                  );
                })}
              </ol>
            )}
          </section>
        </article>

        <aside className={styles.rail}>
          <section>
            <h2 className={styles.railTitle}>Ratings</h2>
            {(idea.ratings ?? []).length === 0 ? (
              <p className={styles.note}>{debate?.defense.outcome === "withdrawn" ? "Withdrawn: no ratings." : "Not rated."}</p>
            ) : (
              <ul className={styles.ratings}>
                {AXES.map((axis) => {
                  const rank = rankOn(idea, axis);
                  return (
                    <li key={axis}>
                      <RatingGauge axis={axis} rating={ratingOn(idea, axis)} strong={axis === "promise"} />
                      <span className="mono" data-testid={`rank-${axis}`}>
                        {rank ? `${ordinal(rank.rank)} of ${rank.rated_count}` : "not in records"}
                      </span>
                    </li>
                  );
                })}
              </ul>
            )}
          </section>

          <section>
            <h2 className={styles.railTitle}>Rulings</h2>
            {rulings.length === 0 ? (
              <p className={styles.note}>No rulings.</p>
            ) : (
              <details>
                <summary className="caps">{rulings.length} rulings, in the order shown to the judge</summary>
                <ul className={styles.rulings}>
                  {rulings.map((c, i) => (
                    <li key={i}>
                      <p className="mono">
                        <Link href={ideaHref(n, c.first)}>#{c.first}</Link> shown first, then{" "}
                        <Link href={ideaHref(n, c.second)}>#{c.second}</Link>
                      </p>
                      {(c.verdicts ?? []).map((v) => (
                        <p key={v.axis_name} className={styles.ruling}>
                          <span className="caps">{v.axis_name} → #{v.winner}</span> {v.ruling}
                        </p>
                      ))}
                    </li>
                  ))}
                </ul>
              </details>
            )}
          </section>

          <section>
            <h2 className={styles.railTitle}>Lineage</h2>
            <ol className={styles.chain} data-testid="chain">
              {chain.map((link) => (
                <li key={`${link.round}-${link.idea.position}`}>
                  <Link href={ideaHref(link.round, link.idea.position)} className="mono">{at(link.round, link.idea.position)}</Link>{" "}
                  {link.idea.lineage_link ? <LineageTag link={link.idea.lineage_link} /> : <span className="caps">drawn in round I</span>}
                </li>
              ))}
            </ol>
            {idea.root_ancestor && (
              <p className="caps">root {at(idea.root_ancestor.round_number, idea.root_ancestor.position)}
                {idea.held_since && ` · held since ${at(idea.held_since.round_number, idea.held_since.position)}`}</p>
            )}
          </section>

          <section>
            <h2 className={styles.railTitle}>Children in round {roman(n + 1)}</h2>
            {children.length === 0 ? (
              <p className={styles.note}>{data.rounds.has(n + 1) ? "None." : "No next round yet."}</p>
            ) : (
              <ul className={styles.children}>
                {children.map((child) => (
                  <li key={child.position}>
                    <Link href={ideaHref(n + 1, child.position)} className="mono">{at(n + 1, child.position)}</Link>{" "}
                    <LineageTag link={child.lineage_link} />
                  </li>
                ))}
              </ul>
            )}
          </section>
        </aside>
      </div>
    </main>
  );
}

function CritiqueBlock({ critique }: { critique: Critique }) {
  const citations = critique.citations ?? [];
  return (
    <div className={styles.critique} data-testid="critique" data-role={critique.role_name}>
      <p className={styles.critic}>
        <SeverityGlyph severity={critique.severity} />
        <span className="caps">{CRITIC_NAME[critique.role_name as keyof typeof CRITIC_NAME] ?? critique.role_name}</span>
        <span className="mono">{critique.severity}</span>
        <span className="caps">attacks {critique.target}{critique.target_card ? ` · ${critique.target_card}` : ""}</span>
      </p>
      <p className={styles.failure}>{critique.failure}</p>
      <p className={styles.argument}>{critique.argument}</p>
      {critique.role_name === "prosecutor" && (
        citations.length ? (
          <ul className={styles.citations}>
            {citations.map((c, i) => (
              <li key={i}>
                {c.url ? <a href={c.url} rel="noreferrer noopener" target="_blank">{c.title}</a> : <span>{c.title}</span>}
                <span className={styles.note}> {c.relevance}</span>
              </li>
            ))}
          </ul>
        ) : (
          <p className="mono" data-testid="no-citations">
            no citations{critique.none_found ? " · the prosecutor found no prior art" : ""}
            {critique.search && critique.search.results_returned === 0 ? " · search returned nothing" : ""}
          </p>
        )
      )}
    </div>
  );
}

function MissingCritique({ critic }: { critic: string }) {
  return (
    <div className={styles.missing} data-testid="missing-critique">
      <span className="caps">{critic}</span>
      <span className="mono">no valid answer</span>
    </div>
  );
}

function ReplyBlock({ reply }: { reply: Reply }) {
  return (
    <div className={styles.reply} data-testid="reply">
      <p className={styles.critic}><span className="caps">Advocate</span> <MoveTag move={reply.move} /></p>
      <p className={styles.argument}>{reply.argument}</p>
    </div>
  );
}
