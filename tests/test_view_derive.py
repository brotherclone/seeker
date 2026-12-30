"""The round export's derivations against the real literal rounds 1-4 (round-viewer 4.1-4.5)."""

import hashlib
import shutil
from datetime import datetime, timedelta
from pathlib import Path

import pytest
import yaml

from seeker.config import SeekerConfig
from seeker.decks import DeckDirectory
from seeker.ontology import (
    DefenseOutcome,
    Generation,
    IdeaEntry,
    MutationKind,
    MutationOrigin,
    ReviewSignOff,
    RoleName,
    RoundExport,
    RoundStatus,
    ScheduledRun,
    ScheduleSnapshot,
    ScoreAxis,
    StopReason,
)
from seeker.schedule.log import RunLog
from seeker.view.exporter import LineageExporter
from seeker.view.lineage import LineageWalk
from seeker.view.rounds import RoundBuilder
from tests.schedule_fixtures import ROOT, workspace

ROUND_4_RUN = "debates/2026-11-24-round-4-literal.yaml"


@pytest.fixture(scope="module")
def config(tmp_path_factory) -> SeekerConfig:
    folder = tmp_path_factory.mktemp("lineage")
    return SeekerConfig.load(workspace(folder, rounds=4))


@pytest.fixture(scope="module")
def rounds(config) -> tuple[RoundExport, ...]:
    return LineageExporter(config).rounds()


def at(rounds: tuple[RoundExport, ...], n: int) -> RoundExport:
    return next(r for r in rounds if r.round_number == n)


def add_round_five(config: SeekerConfig) -> Path:
    """A generation mutated from the round-4 head, with no debate run yet."""
    source = Generation.model_validate(yaml.safe_load((ROOT / "generations/2026-11-24-round-4-literal.yaml").read_text()))
    parent = config.root / ROUND_4_RUN
    origin = MutationOrigin(
        parent_run_path=ROUND_4_RUN,
        parent_run_digest=hashlib.sha256(parent.read_bytes()).hexdigest(),
        mutation_seed=7,
        round=5,
    )
    child = source.model_copy(update={"mutation": origin})
    path = config.paths.generations / "2026-11-26-round-5-literal.yaml"
    path.write_text(yaml.safe_dump(child.model_dump(mode="json", exclude_none=True), sort_keys=False))
    return path


# -- 4.1 the lineage walk ----------------------------------------------------------------


def test_walk_returns_rounds_one_to_four_in_order(config) -> None:
    walked = LineageWalk(config).rounds()
    assert [r.round_number for r in walked] == [1, 2, 3, 4]
    assert all(r.run is not None for r in walked)


def test_walk_skips_the_other_reading(tmp_path) -> None:
    config = SeekerConfig.load(workspace(tmp_path, rounds=4))
    shutil.copy(ROOT / "generations/2026-11-04-round-1-metaphorical.yaml", config.paths.generations)
    walked = LineageWalk(config).rounds()
    assert [r.round_number for r in walked] == [1, 2, 3, 4]
    assert walked[0].generation_path.name == "2026-11-04-round-1-literal.yaml"
    assert all("metaphorical" not in str(p) for r in walked for p in r.paths)


def test_a_mutated_generation_without_a_run_is_round_five_running(tmp_path) -> None:
    config = SeekerConfig.load(workspace(tmp_path, rounds=4))
    add_round_five(config)
    built = LineageExporter(config).rounds()
    five = at(built, 5)
    assert [r.round_number for r in built] == [1, 2, 3, 4, 5]
    assert five.round_status is RoundStatus.RUNNING
    assert five.survivors == () and five.round_ideas and all(i.idea_debate is None for i in five.round_ideas)


# -- 4.2 status, cost and idea entries ---------------------------------------------------------


def test_round_four_cost_and_debate_budget(rounds) -> None:
    four = at(rounds, 4)
    assert round(four.round_cost_usd, 2) == 4.64 and four.cap_usd == 5.0
    assert round(four.debate_budget_usd, 2) == 4.12


def test_a_revised_idea_keeps_both_statements(rounds) -> None:
    revised = [i for i in at(rounds, 4).round_ideas if i.idea_debate.defense.outcome is DefenseOutcome.REVISED]
    assert revised
    idea = revised[0]
    revision = idea.idea_debate.defense.revision
    assert idea.idea_record.statement != revision.statement
    assert (revision.subject, revision.behavior, revision.rationale) != (None, None, None)


def test_position_seven_fails_verbatim_with_its_would_be_lineage(rounds) -> None:
    (failure,) = at(rounds, 4).round_failures
    assert failure.position == 7 and failure.reason.startswith("invalid after retry: statement: must be one sentence")
    assert failure.lineage_link.mutation_kind is MutationKind.CARD_SWAP and failure.lineage_link.parent_round == 3


def test_role_failures_name_the_missing_critic(rounds) -> None:
    three = at(rounds, 3)
    assert three.idea_at(1).missing_roles == (RoleName.PROSECUTOR,)
    assert three.idea_at(7).missing_roles == (RoleName.PROSECUTOR,)
    debate = at(rounds, 4).idea_at(14).idea_debate
    no_taste = debate.model_copy(
        update={"critiques": tuple(c for c in debate.critiques if c.role_name is not RoleName.TASTE_CRITIC)}
    )
    assert IdeaEntry.missing_of(no_taste) == (RoleName.TASTE_CRITIC,)


def test_a_budget_stop_is_stopped_at_cap_with_no_survivors(config) -> None:
    records = LineageWalk(config).rounds()[3]
    stopped = records.model_copy(update={"run": records.run.model_copy(update={"stop_reason": StopReason.BUDGET})})
    built = RoundBuilder(config, DeckDirectory(config.paths.decks).load()).build(stopped, None)
    assert built.round_status is RoundStatus.STOPPED_AT_CAP
    assert built.survivors == () and built.comparisons and built.survivor_turnover is None


# -- 4.3 ranks, yields, turnover, roots ---------------------------------------------------------


def test_ranks_are_per_axis_within_the_round(rounds) -> None:
    ranks = {r.axis_name: (r.rank, r.rated_count) for r in at(rounds, 4).idea_at(14).axis_ranks}
    # The handoff's fixture check says 7th and 9th; the round-4 ratings put #14 6th and 8th of 14.
    assert ranks == {ScoreAxis.NOVELTY: (6, 14), ScoreAxis.FEASIBILITY: (8, 14), ScoreAxis.PROMISE: (1, 14)}


def test_children_over_parent_per_round(rounds) -> None:
    assert at(rounds, 1).child_yields == () and at(rounds, 1).children_beating_parent() is None
    assert [at(rounds, n).children_beating_parent() for n in (2, 3, 4)] == [(9, 12), (2, 12), (0, 11)]


def test_survivor_turnover(rounds) -> None:
    assert at(rounds, 1).survivor_turnover is None
    assert [at(rounds, n).survivor_turnover for n in (2, 3, 4)] == [3, 2, 0]


def test_survivors_share_a_root_and_carried_ideas_remember_where_they_were_new(rounds) -> None:
    for n in (2, 3, 4):
        r = at(rounds, n)
        assert {(i.root_ancestor.round_number, i.root_ancestor.position) for i in map(r.idea_at, r.survivors)} == {(1, 10)}
    held = at(rounds, 4).idea_at(14).held_since
    assert (held.round_number, held.position) == (2, 3)
    assert at(rounds, 4).idea_at(1).held_since is None  # a reworking is new, not held


# -- 4.4 the schedule snapshot and review target --------------------------------------------------


NOW = datetime(2026, 11, 27, 9, 0).astimezone()


def trigger(day: int, cost: float, **extra: object) -> ScheduledRun:
    started = datetime(2026, 11, day, 2, 0).astimezone()
    return ScheduledRun(
        started_at=started, ended_at=started + timedelta(minutes=40), schedule_outcome="advanced",
        budget_usd=5.0, estimated_cost_usd=cost, **extra,
    )


def test_snapshot_at_a_pending_review() -> None:
    snapshot = ScheduleSnapshot.of(runs=(), due_at=None, now=NOW, head_round=6, awaiting_review=True, review_every=3)
    assert snapshot.review_pending and snapshot.next_review_round == 6


def test_snapshot_with_no_runs() -> None:
    snapshot = ScheduleSnapshot.of(runs=(), due_at=None, now=NOW, head_round=4, awaiting_review=False, review_every=3)
    assert snapshot.last_run is None and snapshot.total_spent_usd == 0 and snapshot.next_review_round == 6


def test_snapshot_leaves_discarded_runs_out_of_the_total() -> None:
    runs = (trigger(24, 4.64), trigger(26, 4.26, discarded_at=NOW, discard_note="duplicate round 4"))
    snapshot = ScheduleSnapshot.of(runs=runs, due_at=None, now=NOW, head_round=4, awaiting_review=False, review_every=3)
    assert snapshot.total_spent_usd == 4.64 and snapshot.last_run == runs[-1]


def test_snapshot_drops_a_due_time_already_passed() -> None:
    passed = ScheduleSnapshot.of(runs=(), due_at=NOW - timedelta(hours=1), now=NOW, head_round=4, awaiting_review=False, review_every=3)
    ahead = ScheduleSnapshot.of(runs=(), due_at=NOW + timedelta(hours=1), now=NOW, head_round=4, awaiting_review=False, review_every=3)
    assert passed.next_due_at is None and ahead.next_due_at == NOW + timedelta(hours=1)


def test_lineage_index_names_the_approve_path_and_the_last_note(tmp_path) -> None:
    config = SeekerConfig.load(workspace(tmp_path, rounds=4))
    config.paths.reviews.mkdir(parents=True, exist_ok=True)
    shutil.copy(ROOT / "reviews/2026-11-23-round-3-literal.yaml", config.paths.reviews)
    RunLog(config.paths.runs).write(trigger(24, 4.64))
    exporter = LineageExporter(config)
    index = exporter.lineage(exporter.rounds(), now=NOW)
    assert index.approve_path == ROUND_4_RUN and index.head_round == 4
    assert index.last_review_note is None  # the 2026-11-23 sign-off left no note
    assert index.round_numbers == (1, 2, 3, 4) and not index.schedule_snapshot.review_pending
    noted = ReviewSignOff.model_validate(
        yaml.safe_load((ROOT / "reviews/2026-11-23-round-3-literal.yaml").read_text())
    ).model_copy(update={"review_note": "keep the obscura line", "signed_at": NOW})
    (config.paths.reviews / "later.yaml").write_text(yaml.safe_dump(noted.model_dump(mode="json", exclude_none=True)))
    assert exporter.lineage(exporter.rounds(), now=NOW).last_review_note == "keep the obscura line"


# -- 4.5 judge health and comparisons ---------------------------------------------------------------


def test_round_four_comparisons_and_judge_health(rounds) -> None:
    four = at(rounds, 4)
    assert len(four.comparisons) == 126 and four.both_orders
    assert [round(b.a_share * 100) for b in four.judge_health.axis_biases] == [58, 50, 56]
    indexes = four.idea_at(14).comparison_indexes
    assert indexes and all(14 in four.comparisons[i].pair for i in indexes)
    assert len(indexes) == sum(1 for c in four.comparisons if 14 in c.pair)


def test_both_orders_keep_their_own_order(rounds) -> None:
    pairs = [c.pair for c in at(rounds, 4).comparisons]
    assert (13, 14) in pairs and (14, 13) in pairs


def test_search_health_is_absent_before_it_was_recorded(rounds) -> None:
    assert at(rounds, 1).judge_health.search_health is None
    assert at(rounds, 2).judge_health.search_health is None
    assert at(rounds, 3).judge_health.search_health is not None


def test_every_round_validates_as_json(rounds) -> None:
    for r in rounds:
        assert RoundExport.model_validate_json(r.model_dump_json()) == r


def test_review_points_and_sign_offs_are_marked(tmp_path) -> None:
    config = SeekerConfig.load(workspace(tmp_path, rounds=4))
    unsigned = LineageExporter(config).rounds()
    assert [(r.review_point, r.signed_off) for r in unsigned] == [(False, False), (False, False), (True, False), (False, False)]
    config.paths.reviews.mkdir(parents=True, exist_ok=True)
    shutil.copy(ROOT / "reviews/2026-11-23-round-3-literal.yaml", config.paths.reviews)
    assert at(LineageExporter(config).rounds(), 3).signed_off


# -- diversify-lineage 6.2: a fresh idea is its own root -----------------------------------


def test_a_fresh_idea_is_its_own_root(config, rounds) -> None:
    from seeker.ontology import FreshOrigin

    (round_three, round_four) = LineageWalk(config).rounds()[2:4]
    generation = round_four.generation
    survivor = round_four.run.tournament.survivors[0]
    fresh = tuple(
        idea.model_copy(update={"lineage": None, "founder": None}) if idea.position == survivor else idea
        for idea in generation.ideas
    )
    origin = FreshOrigin(role_name=RoleName.GENERATOR, model=generation.model, role_digest=generation.role_digest)
    edited = round_four.model_copy(update={
        "generation": generation.model_copy(update={"ideas": fresh, "fresh_origin": origin}),
    })
    builder = RoundBuilder(config, DeckDirectory(config.paths.decks).load())
    exported = builder.build(edited, at(rounds, 3))
    entry = exported.idea_at(survivor)
    assert entry.lineage_link is None
    assert (entry.root_ancestor.round_number, entry.root_ancestor.position) == (4, survivor)
    others = [i for i in exported.round_ideas if i.position != survivor]
    assert {(i.root_ancestor.round_number, i.root_ancestor.position) for i in others} == {(1, 10)}


def test_a_failed_fresh_idea_has_no_lineage_link(config) -> None:
    from seeker.ontology import FreshOrigin, GenerationFailure, Usage

    round_four = LineageWalk(config).rounds()[3]
    generation = round_four.generation
    batch = generation.draw_batch
    extra = tuple(d.model_copy(update={"position": batch.size + i}) for i, d in enumerate(batch.draws[:2], start=1))
    failure = GenerationFailure(position=batch.size + 1, reason="invalid after retry: statement", usage=Usage.zero())
    origin = FreshOrigin(role_name=RoleName.GENERATOR, model=generation.model, role_digest=generation.role_digest)
    edited = round_four.model_copy(update={"generation": generation.model_copy(update={
        "draw_batch": batch.model_copy(update={"draws": (*batch.draws, *extra)}),
        "failures": (*generation.failures, failure),
        "fresh_origin": origin,
    })})
    builder = RoundBuilder(config, DeckDirectory(config.paths.decks).load())
    failures = {f.position: f for f in builder._failures(edited)}
    assert failures[batch.size + 1].lineage_link is None
    assert failures[7].lineage_link.mutation_kind is MutationKind.CARD_SWAP  # the child failure keeps its link
