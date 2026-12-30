"""Builds one ``RoundExport`` from a round's records and the round before it."""

from __future__ import annotations

import hashlib
from pathlib import Path

from seeker.config import SeekerConfig
from seeker.debate.carried import CarriedDebates
from seeker.debate.runner import GenerationInput
from seeker.mutate.plan import FounderTrace, MutationError, MutationPlan, RunInput
from seeker.ontology import (
    AxisRank,
    ChildYield,
    DeckSet,
    DrawnCard,
    FailureEntry,
    GenerationFailure,
    IdeaEntry,
    JudgeHealth,
    LineageLink,
    ReviewSignOff,
    MutationKind,
    RoundExport,
    RoundPosition,
    RoundStatus,
    SourceRecord,
)
from seeker.view.lineage import LineageRound


class RoundBuilder:
    """Turns a ``LineageRound`` into the round the viewer reads."""

    def __init__(self, config: SeekerConfig, decks: DeckSet, sign_offs: tuple[ReviewSignOff, ...] = ()) -> None:
        self.config = config
        self.decks = decks
        self.sign_offs = sign_offs
        self.root = config.root.resolve()
        self.trace = FounderTrace(self.root)  # shared by every replayed plan, so each ancestor is read once

    def label(self, path: Path) -> str:
        resolved = path.resolve()
        return str(resolved.relative_to(self.root)) if resolved.is_relative_to(self.root) else str(resolved)

    def build(self, records: LineageRound, previous: RoundExport | None) -> RoundExport:
        generation, run = records.generation, records.run
        status = RoundStatus.of(run)
        tournament = run.tournament if run is not None else None
        comparisons = tuple(c for c in tournament.comparisons if not c.failed) if tournament is not None else ()
        complete = status is RoundStatus.COMPLETE
        survivors = tuple(tournament.survivors) if complete and tournament is not None else ()
        draws = {draw.position: draw for draw in generation.draw_batch.draws}
        parent_round = records.round_number - 1
        ideas: list[IdeaEntry] = []
        for idea in sorted(generation.ideas, key=lambda i: i.position):
            position = idea.position
            debate = run.debate_at(position) if run is not None else None
            link = LineageLink.of(idea.lineage, parent_round) if idea.lineage is not None else None
            here = RoundPosition(round_number=records.round_number, position=position)
            parent = previous.idea_at(link.parent_position) if previous is not None and link is not None else None
            if link is None:
                root = here
            else:
                root = parent.root_ancestor if parent is not None else None
            held = None
            if link is not None and link.carried:
                held = parent.held_since if parent is not None and parent.held_since is not None else link.parent
            ideas.append(
                IdeaEntry(
                    position=position,
                    idea_record=idea,
                    idea_debate=debate,
                    idea_cards=DrawnCard.of(draws[position], idea, self.decks),
                    home_field=draws[position].home_field,
                    lineage_link=link,
                    ratings=tuple(r for r in tournament.ratings if r.position == position) if tournament else (),
                    axis_ranks=AxisRank.within(position, tournament) if tournament is not None else (),
                    survivor_rank=survivors.index(position) + 1 if position in survivors else None,
                    missing_roles=IdeaEntry.missing_of(debate) if debate is not None else (),
                    comparison_indexes=tuple(i for i, c in enumerate(comparisons) if position in c.pair),
                    root_ancestor=root,
                    held_since=held,
                )
            )
        turnover = None
        if complete and records.round_number > 1:
            by_position = {entry.position: entry for entry in ideas}
            turnover = sum(
                1
                for p in survivors
                if (link := by_position[p].lineage_link) is not None and link.mutation_kind is not MutationKind.CARRIED
            )
        yields = ChildYield.of(generation, tournament) if complete and tournament is not None else ()
        totals = RoundExport.yield_totals(yields)
        return RoundExport(
            round_number=records.round_number,
            reading=generation.reading,
            round_status=status,
            generated_at=generation.generated_at,
            debated_at=run.started_at if run is not None else None,
            generation_cost_usd=generation.estimated_cost_usd,
            debate_cost_usd=run.estimated_cost_usd if run is not None else None,
            debate_budget_usd=run.budget_usd if run is not None else None,
            cap_usd=self.config.budget_usd,
            round_cost_usd=generation.estimated_cost_usd + (run.estimated_cost_usd if run is not None else 0.0),
            round_ideas=tuple(ideas),
            round_failures=self._failures(records),
            debate_failures=tuple(run.debate_failures) if run is not None else (),
            comparisons=comparisons,
            both_orders=bool(tournament and tournament.both_orders),
            survivors=survivors,
            child_yields=yields,
            children_bred=totals[0] if totals else None,
            children_beating=totals[1] if totals else None,
            survivor_turnover=turnover,
            review_point=records.round_number % self.config.schedule.review_every == 0,
            signed_off=self._signed_off(records),
            judge_health=JudgeHealth.of(run) if tournament is not None and not tournament.skipped else None,
            source_records=tuple(SourceRecord.of(path, self.label(path)) for path in records.paths),
        )

    def _signed_off(self, records: LineageRound) -> bool:
        if records.run_path is None or not self.sign_offs:
            return False
        label = self.label(records.run_path)
        digest = hashlib.sha256(records.run_path.read_bytes()).hexdigest()
        return any(s.approves(label, digest) for s in self.sign_offs)

    def _failures(self, records: LineageRound) -> tuple[FailureEntry, ...]:
        failures: tuple[GenerationFailure, ...] = tuple(sorted(records.generation.failures, key=lambda f: f.position))
        plan = self._plan(records) if failures else None
        found: list[FailureEntry] = []
        for failure in failures:
            entry = plan.entry_at(failure.position) if plan is not None else None
            # a fresh idea has no lineage, and the replay leaves fresh positions out, so neither has a link
            link = (
                LineageLink.of(entry.lineage, records.round_number - 1)
                if entry is not None and entry.lineage is not None
                else None
            )
            found.append(FailureEntry(position=failure.position, reason=failure.reason, lineage_link=link))
        return tuple(found)

    def _plan(self, records: LineageRound) -> MutationPlan | None:
        """The mutation plan replayed from the parent run, which gives a failed position the lineage
        it would have had. None for round 1, or when the parent records or decks no longer replay it."""
        origin = records.generation.mutation
        if origin is None:
            return None
        try:
            parent = RunInput.read(CarriedDebates.parent_path(origin, self.root), self.root)
            source = GenerationInput.read(self.root / parent.run.generation_path, self.root)
            return MutationPlan.build(
                parent, source, self.decks, origin.mutation_seed, self.config.mutation.reworkings, trace=self.trace
            )
        except (MutationError, OSError, ValueError):
            return None
