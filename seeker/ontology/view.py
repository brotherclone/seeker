"""The round-export classes from schema/seeker.yaml: ``RoundPosition``, ``DrawnCard``,
``AxisRank``, ``LineageLink``, ``IdeaEntry``, ``FailureEntry``, ``ChildYield``,
``SourceRecord``, ``RoundExport``, ``ScheduleSnapshot`` and ``LineageExport``, and the
``RoundStatus`` enum.

``seeker-view export`` writes these as JSON for the round viewer, which only renders
them: every value the viewer shows is derived here, from the records. Ratings stay on
separate axes and are never compared across rounds."""

from __future__ import annotations

import hashlib
from datetime import datetime
from pathlib import Path

from pydantic import ConfigDict, Field

from seeker.ontology.base import DescribedStrEnum, SeekerModel
from seeker.ontology.debate import Debate, DebateFailure
from seeker.ontology.deck_set import DeckSet
from seeker.ontology.draw import Draw
from seeker.ontology.fields import CreativeField
from seeker.ontology.generation import Generation, Idea
from seeker.ontology.health import CRITICS, JudgeHealth
from seeker.ontology.mutation import Lineage, MutationKind
from seeker.ontology.reading import Reading, RoleName
from seeker.ontology.run import DebateRun
from seeker.ontology.schedule import ScheduledRun
from seeker.ontology.stop import StopReason
from seeker.ontology.tournament import Comparison, Rating, ScoreAxis, Tournament
from seeker.ontology.types import AxisId, CardId, GitCommit, Sha256Digest


class RoundStatus(DescribedStrEnum):
    """Where one round of a lineage stands, as read from its records. Inferred, never stored
    by the engine."""

    COMPLETE = "complete", "The round's debate run finished and its tournament was not skipped."
    RUNNING = "running", "The round has a generation but its debate run has not finished, or has not started."
    STOPPED_AT_CAP = (
        "stopped_at_cap",
        "The round's debate run stopped at its spend cap; it resumes at the next trigger.",
    )

    @classmethod
    def of(cls, run: DebateRun | None) -> RoundStatus:
        """``running`` for a generation with no debate run yet, or one still under way."""
        if run is None:
            return cls.RUNNING
        if run.stop_reason is StopReason.BUDGET:
            return cls.STOPPED_AT_CAP
        finished = run.stop_reason is StopReason.FINISHED
        if finished and run.tournament is not None and not run.tournament.skipped:
            return cls.COMPLETE
        return cls.RUNNING


class RoundPosition(SeekerModel):
    """One idea's address in a lineage, written III#13 for round 3 position 13."""

    model_config = ConfigDict(title="RoundPosition", json_schema_extra={"class_uri": "seeker:RoundPosition"})

    round_number: int = Field(
        title="round_number",
        ge=1,
        description='The round of the lineage, starting at 1 for the unmutated generation.',
        examples=[4],
        json_schema_extra={"slot_uri": "seeker:roundNumber"},
    )
    position: int = Field(
        title="position",
        ge=1,
        description="The draw's 1-based position within its batch.",
        examples=[14],
        json_schema_extra={"slot_uri": "seeker:position"},
    )


class DrawnCard(SeekerModel):
    """One of an idea's cards, with the deck it came from and how it was read."""

    model_config = ConfigDict(title="DrawnCard", json_schema_extra={"class_uri": "seeker:DrawnCard"})

    card: CardId = Field(
        title="card",
        description='The card being interpreted, referenced by card id.',
        examples=["real-time-only"],
        json_schema_extra={"slot_uri": "seeker:card"},
    )
    card_name: str = Field(
        title="card_name",
        description="The card's display name.",
        examples=['Kriegsspiel'],
        json_schema_extra={"slot_uri": "seeker:cardName"},
    )
    card_axis: AxisId = Field(
        title="card_axis",
        description='The axis, and so the deck, the card was drawn from.',
        examples=['historical-artifact'],
        json_schema_extra={"slot_uri": "seeker:cardAxis"},
    )
    interpretation: str = Field(
        title="interpretation",
        description='One line on how the card was taken in this idea.',
        examples=["The lip sync exists only between living voices."],
        json_schema_extra={"slot_uri": "seeker:interpretation"},
    )

    @classmethod
    def of(cls, draw: Draw, idea: Idea, decks: DeckSet) -> tuple[DrawnCard, ...]:
        """The draw's cards in its axis order, constraint first, each with the idea's reading of it.
        A card the decks no longer hold keeps its id as its name."""
        readings = {reading.card: reading.interpretation for reading in idea.card_readings}
        found: list[DrawnCard] = []
        for axis, card_id in zip(draw.axes, draw.drawn_cards, strict=True):
            card = decks.card(card_id)
            found.append(
                cls(
                    card=card_id,
                    card_name=card.name if card is not None else card_id,
                    card_axis=axis,
                    interpretation=readings.get(card_id, ""),
                )
            )
        return tuple(found)


class AxisRank(SeekerModel):
    """An idea's place on one score axis among its round's rated ideas. Ranks are never combined
    across axes or compared across rounds."""

    model_config = ConfigDict(title="AxisRank", json_schema_extra={"class_uri": "seeker:AxisRank"})

    axis_name: ScoreAxis = Field(
        title="axis_name",
        description='The score axis this verdict or rating is on.',
        examples=["promise"],
        json_schema_extra={"slot_uri": "seeker:axisName"},
    )
    rank: int = Field(
        title="rank",
        ge=1,
        description="The idea's 1-based place on this axis among the round's rated ideas.",
        examples=[7],
        json_schema_extra={"slot_uri": "seeker:rank"},
    )
    rated_count: int = Field(
        title="rated_count",
        ge=1,
        description="How many of the round's ideas were rated on this axis.",
        examples=[14],
        json_schema_extra={"slot_uri": "seeker:ratedCount"},
    )

    @classmethod
    def within(cls, position: int, tournament: Tournament) -> tuple[AxisRank, ...]:
        """The idea's place on each axis among the tournament's rated ideas; empty if unrated.
        Ties share a place, so two ideas level at the top are both 1st."""
        found: list[AxisRank] = []
        for axis in ScoreAxis:
            own = tournament.rating_of(position, axis)
            if own is None:
                continue
            ladder = [r.rating for r in tournament.ratings if r.axis_name is axis]
            above = sum(1 for rating in ladder if rating > own.rating)
            found.append(cls(axis_name=axis, rank=above + 1, rated_count=len(ladder)))
        return tuple(found)


class LineageLink(SeekerModel):
    """An idea's parent in the previous round, and how it was made from it."""

    model_config = ConfigDict(title="LineageLink", json_schema_extra={"class_uri": "seeker:LineageLink"})

    parent_round: int = Field(
        title="parent_round",
        ge=1,
        description='The round the parent idea competed in.',
        examples=[3],
        json_schema_extra={"slot_uri": "seeker:parentRound"},
    )
    parent_position: int = Field(
        title="parent_position",
        ge=1,
        description="The parent idea's position in the parent debate run.",
        examples=[3],
        json_schema_extra={"slot_uri": "seeker:parentPosition"},
    )
    mutation_kind: MutationKind = Field(
        title="mutation_kind",
        description='How the idea was made from its parent.',
        examples=["carried"],
        json_schema_extra={"slot_uri": "seeker:mutationKind"},
    )
    swapped_axis: AxisId | None = Field(
        default=None,
        title="swapped_axis",
        description='For a card swap, the axis whose card was replaced.',
        examples=["medium"],
        json_schema_extra={"slot_uri": "seeker:swappedAxis"},
    )
    replaced_card: CardId | None = Field(
        default=None,
        title="replaced_card",
        description="For a card swap, the parent's card that was replaced, referenced by card id.",
        examples=["camera-obscura"],
        json_schema_extra={"slot_uri": "seeker:replacedCard"},
    )

    @classmethod
    def of(cls, lineage: Lineage, parent_round: int) -> LineageLink:
        return cls(
            parent_round=parent_round,
            parent_position=lineage.parent_position,
            mutation_kind=lineage.mutation_kind,
            swapped_axis=lineage.swapped_axis,
            replaced_card=lineage.replaced_card,
        )

    @property
    def parent(self) -> RoundPosition:
        return RoundPosition(round_number=self.parent_round, position=self.parent_position)

    @property
    def carried(self) -> bool:
        return self.mutation_kind is MutationKind.CARRIED


class IdeaEntry(SeekerModel):
    """One idea of a round as the viewer shows it: the generation's and the debate's records, plus
    its lineage, ranks and survival."""

    model_config = ConfigDict(title="IdeaEntry", json_schema_extra={"class_uri": "seeker:IdeaEntry"})

    position: int = Field(
        title="position",
        ge=1,
        description="The draw's 1-based position within its batch.",
        examples=[14],
        json_schema_extra={"slot_uri": "seeker:position"},
    )
    idea_record: Idea = Field(
        title="idea_record",
        description='The idea as the generation recorded it.',
        json_schema_extra={"slot_uri": "seeker:ideaRecord"},
    )
    idea_debate: Debate | None = Field(
        default=None,
        title="idea_debate",
        description=(
            "The idea's debate as the debate run recorded it. Absent while the round's debate has not"
            ' reached it.'
        ),
        json_schema_extra={"slot_uri": "seeker:ideaDebate"},
    )
    idea_cards: tuple[DrawnCard, ...] = Field(
        default=(),
        title="idea_cards",
        description="The idea's three cards, constraint first, each with its reading.",
        json_schema_extra={"slot_uri": "seeker:ideaCards"},
    )
    home_field: CreativeField = Field(
        title="home_field",
        description=(
            'The creative field this draw is anchored in. At least one of its cards explicitly lists '
            'this field.'
        ),
        examples=["film"],
        json_schema_extra={"slot_uri": "seeker:homeField"},
    )
    lineage_link: LineageLink | None = Field(
        default=None,
        title="lineage_link",
        description='Where the idea came from in the previous round. Absent in round 1.',
        json_schema_extra={"slot_uri": "seeker:lineageLink"},
    )
    ratings: tuple[Rating, ...] = Field(
        default=(),
        title="ratings",
        description="The idea's rating on each score axis, kept separate. Empty when the idea was not rated.",
        json_schema_extra={"slot_uri": "seeker:ratings"},
    )
    axis_ranks: tuple[AxisRank, ...] = Field(
        default=(),
        title="axis_ranks",
        description="The idea's place on each score axis, separately. Empty when the idea was not rated.",
        json_schema_extra={"slot_uri": "seeker:axisRanks"},
    )
    survivor_rank: int | None = Field(
        default=None,
        title="survivor_rank",
        ge=1,
        le=3,
        description="The idea's place among the round's survivors, when it survived.",
        examples=[1],
        json_schema_extra={"slot_uri": "seeker:survivorRank"},
    )
    missing_roles: tuple[RoleName, ...] = Field(
        default=(),
        title="missing_roles",
        description='The critics that gave no valid critique of this idea.',
        examples=['taste_critic'],
        json_schema_extra={"slot_uri": "seeker:missingRoles"},
    )
    comparison_indexes: tuple[int, ...] = Field(
        default=(),
        title="comparison_indexes",
        description="The 0-based indexes of the round's comparisons this idea took part in.",
        examples=[0],
        json_schema_extra={"slot_uri": "seeker:comparisonIndexes"},
    )
    root_ancestor: RoundPosition | None = Field(
        default=None,
        title="root_ancestor",
        description='The founder this idea descends from: a round-1 idea, or a fresh idea of a later round. A founder is its own root.',
        json_schema_extra={"slot_uri": "seeker:rootAncestor"},
    )
    held_since: RoundPosition | None = Field(
        default=None,
        title="held_since",
        description=(
            'For a carried idea, the earliest round of its carried chain: where it last competed as '
            'something new.'
        ),
        json_schema_extra={"slot_uri": "seeker:heldSince"},
    )

    @staticmethod
    def missing_of(debate: Debate) -> tuple[RoleName, ...]:
        """The critics with no valid critique in ``debate``, in prosecutor, skeptic, taste-critic order."""
        given = {critique.role_name for critique in debate.critiques}
        return tuple(role for role in CRITICS if role not in given)


class FailureEntry(SeekerModel):
    """A position that produced no idea, with the reason and the lineage it would have had."""

    model_config = ConfigDict(title="FailureEntry", json_schema_extra={"class_uri": "seeker:FailureEntry"})

    position: int = Field(
        title="position",
        ge=1,
        description="The draw's 1-based position within its batch.",
        examples=[14],
        json_schema_extra={"slot_uri": "seeker:position"},
    )
    reason: str = Field(
        title="reason",
        description='Why no idea was recorded for this draw.',
        examples=["invalid after retry: statement: must be one sentence, but has 2"],
        json_schema_extra={"slot_uri": "seeker:reason"},
    )
    lineage_link: LineageLink | None = Field(
        default=None,
        title="lineage_link",
        description='Where the idea came from in the previous round. Absent in round 1.',
        json_schema_extra={"slot_uri": "seeker:lineageLink"},
    )


class ChildYield(SeekerModel):
    """How one carried parent's children did against it within one round."""

    model_config = ConfigDict(title="ChildYield", json_schema_extra={"class_uri": "seeker:ChildYield"})

    parent_position: int = Field(
        title="parent_position",
        ge=1,
        description="The parent idea's position in the parent debate run.",
        examples=[3],
        json_schema_extra={"slot_uri": "seeker:parentPosition"},
    )
    children: int = Field(
        title="children",
        ge=0,
        description="The parent's non-carried children in this round.",
        examples=[4],
        json_schema_extra={"slot_uri": "seeker:children"},
    )
    beat_parent: int = Field(
        title="beat_parent",
        ge=0,
        description=(
            'How many of those children have a higher promise rating than the parent in this same '
            'round. Ladders reset each round, so this never compares across rounds.'
        ),
        examples=[3],
        json_schema_extra={"slot_uri": "seeker:beatParent"},
    )

    @classmethod
    def of(cls, generation: Generation, tournament: Tournament) -> tuple[ChildYield, ...]:
        """For each carried parent in ``generation``: its non-carried children, and how many have a
        higher promise rating than the parent in this same tournament. Ladders reset each round, so
        nothing here compares across rounds. Empty for an unmutated generation."""
        found: list[ChildYield] = []
        for parent in generation.ideas:
            if parent.lineage is None or parent.lineage.mutation_kind is not MutationKind.CARRIED:
                continue
            kin = parent.lineage.parent_position
            children = [
                idea.position
                for idea in generation.ideas
                if idea.lineage is not None
                and idea.lineage.parent_position == kin
                and idea.lineage.mutation_kind is not MutationKind.CARRIED
            ]
            bar = tournament.rating_of(parent.position, ScoreAxis.PROMISE)
            beat = 0
            if bar is not None:
                for child in children:
                    rating = tournament.rating_of(child, ScoreAxis.PROMISE)
                    beat += rating is not None and rating.rating > bar.rating
            found.append(cls(parent_position=kin, children=len(children), beat_parent=beat))
        return tuple(found)


class SourceRecord(SeekerModel):
    """One record an export was made from, pinned by its digest."""

    model_config = ConfigDict(title="SourceRecord", json_schema_extra={"class_uri": "seeker:SourceRecord"})

    record_path: str = Field(
        title="record_path",
        description="A source record's path, relative to the configuration root.",
        examples=['debates/2026-11-24-round-4-literal.yaml'],
        json_schema_extra={"slot_uri": "seeker:recordPath"},
    )
    record_digest: Sha256Digest = Field(
        title="record_digest",
        description="SHA-256 of the source record's bytes when it was exported.",
        examples=["af98686ccb5018da11b97a8ac981c65169f6fc02b583b35968c82d4dc38150be"],
        json_schema_extra={"slot_uri": "seeker:recordDigest"},
    )

    @classmethod
    def of(cls, path: Path, label: str) -> SourceRecord:
        return cls(record_path=label, record_digest=hashlib.sha256(path.read_bytes()).hexdigest())


class RoundExport(SeekerModel):
    """One round of a lineage, exported for the round viewer with every value it shows already
    derived."""

    model_config = ConfigDict(title="RoundExport", json_schema_extra={"class_uri": "seeker:RoundExport"})

    round_number: int = Field(
        title="round_number",
        ge=1,
        description='The round of the lineage, starting at 1 for the unmutated generation.',
        examples=[4],
        json_schema_extra={"slot_uri": "seeker:roundNumber"},
    )
    reading: Reading = Field(
        title="reading",
        description='How freely the cards may be interpreted.',
        examples=["literal"],
        json_schema_extra={"slot_uri": "seeker:reading"},
    )
    round_status: RoundStatus = Field(
        title="round_status",
        description='Where the round stands, inferred from its records.',
        examples=['complete'],
        json_schema_extra={"slot_uri": "seeker:roundStatus"},
    )
    generated_at: datetime = Field(
        title="generated_at",
        description='When the generation started.',
        examples=["2026-11-24T07:00:05Z"],
        json_schema_extra={"slot_uri": "seeker:generatedAt"},
    )
    debated_at: datetime | None = Field(
        default=None,
        title="debated_at",
        description="When the round's debate run started. Absent before it has.",
        examples=["2026-11-24T07:06:40Z"],
        json_schema_extra={"slot_uri": "seeker:debatedAt"},
    )
    generation_cost_usd: float = Field(
        title="generation_cost_usd",
        ge=0,
        description="The generation's estimated cost, mutation included, in US dollars.",
        examples=[0.880372],
        json_schema_extra={"slot_uri": "seeker:generationCostUsd"},
    )
    debate_cost_usd: float | None = Field(
        default=None,
        title="debate_cost_usd",
        ge=0,
        description="The debate run's estimated cost, tournament included, in US dollars.",
        examples=[3.755016],
        json_schema_extra={"slot_uri": "seeker:debateCostUsd"},
    )
    debate_budget_usd: float | None = Field(
        default=None,
        title="debate_budget_usd",
        ge=0,
        description=(
            'The budget the debate run was given, which is what was left of the cap after the '
            'generation, in US dollars. Not the cap.'
        ),
        examples=[4.119628],
        json_schema_extra={"slot_uri": "seeker:debateBudgetUsd"},
    )
    cap_usd: float = Field(
        title="cap_usd",
        ge=0,
        description='The configured spend cap a round is held to, in US dollars.',
        examples=[5.0],
        json_schema_extra={"slot_uri": "seeker:capUsd"},
    )
    round_cost_usd: float = Field(
        title="round_cost_usd",
        ge=0,
        description=(
            "What the round cost so far: its generation's estimated cost plus its debate run's, in US "
            "dollars, held against cap_usd."
        ),
        examples=[4.640311],
        json_schema_extra={"slot_uri": "seeker:roundCostUsd"},
    )
    round_ideas: tuple[IdeaEntry, ...] = Field(
        default=(),
        title="round_ideas",
        description='Every idea of the round, in position order.',
        json_schema_extra={"slot_uri": "seeker:roundIdeas"},
    )
    round_failures: tuple[FailureEntry, ...] = Field(
        default=(),
        title="round_failures",
        description="The round's generation failures, in position order.",
        json_schema_extra={"slot_uri": "seeker:roundFailures"},
    )
    debate_failures: tuple[DebateFailure, ...] = Field(
        default=(),
        title="debate_failures",
        description='Roles that produced no valid answer, in position then role order.',
        json_schema_extra={"slot_uri": "seeker:debateFailures"},
    )
    comparisons: tuple[Comparison, ...] = Field(
        default=(),
        title="comparisons",
        description='The comparisons made, in schedule order.',
        json_schema_extra={"slot_uri": "seeker:comparisons"},
    )
    both_orders: bool | None = Field(
        default=None,
        title="both_orders",
        description=(
            "True when every scheduled pair is judged twice, as A/B and then as B/A, so the judge's "
            'preference for one position cancels out. Absent in tournaments recorded before two-order'
            ' judging, which means false.'
        ),
        examples=[True],
        json_schema_extra={"slot_uri": "seeker:bothOrders"},
    )
    survivors: tuple[int, ...] = Field(
        default=(),
        title="survivors",
        description='The positions of the top entrants by promise, best first.',
        examples=[14],
        json_schema_extra={"slot_uri": "seeker:survivors"},
    )
    child_yields: tuple[ChildYield, ...] = Field(
        default=(),
        title="child_yields",
        description='For each carried parent, how its children did. Empty in round 1.',
        json_schema_extra={"slot_uri": "seeker:childYields"},
    )
    children_bred: int | None = Field(
        default=None,
        title="children_bred",
        ge=0,
        description=(
            "The non-carried children of the round's carried parents, summed over its child yields. "
            "Absent in round 1 and in a round that is not complete."
        ),
        examples=[11],
        json_schema_extra={"slot_uri": "seeker:childrenBred"},
    )
    children_beating: int | None = Field(
        default=None,
        title="children_beating",
        ge=0,
        description=(
            "Of those children, how many have a higher promise rating than their parent in the same "
            "round. Absent in round 1 and in a round that is not complete."
        ),
        examples=[0],
        json_schema_extra={"slot_uri": "seeker:childrenBeating"},
    )
    survivor_turnover: int | None = Field(
        default=None,
        title="survivor_turnover",
        ge=0,
        description=(
            'The survivors that were not carried, so are new this round. Absent in round 1 and in a '
            'round that is not complete.'
        ),
        examples=[2],
        json_schema_extra={"slot_uri": "seeker:survivorTurnover"},
    )
    review_point: bool = Field(
        title="review_point",
        description=(
            "True when the round is a multiple of the schedule's review_every, so the lineage pauses "
            "after it for a review sign-off."
        ),
        examples=[True],
        json_schema_extra={"slot_uri": "seeker:reviewPoint"},
    )
    signed_off: bool = Field(
        title="signed_off",
        description="True when a review sign-off approves this round's debate run with its current bytes.",
        examples=[False],
        json_schema_extra={"slot_uri": "seeker:signedOff"},
    )
    judge_health: JudgeHealth | None = Field(
        default=None,
        title="judge_health",
        description="The round's judge health. Absent when it has no tournament yet.",
        json_schema_extra={"slot_uri": "seeker:judgeHealth"},
    )
    source_records: tuple[SourceRecord, ...] = Field(
        default=(),
        title="source_records",
        description='Every record the round was exported from, with its digest.',
        json_schema_extra={"slot_uri": "seeker:sourceRecords"},
    )

    def idea_at(self, position: int) -> IdeaEntry | None:
        return next((idea for idea in self.round_ideas if idea.position == position), None)

    def address_of(self, idea: IdeaEntry) -> RoundPosition:
        return RoundPosition(round_number=self.round_number, position=idea.position)

    @staticmethod
    def yield_totals(yields: tuple[ChildYield, ...]) -> tuple[int, int] | None:
        """(children bred, children beating their parent) summed over a round's child yields;
        None when there are none, as in round 1."""
        if not yields:
            return None
        return sum(y.children for y in yields), sum(y.beat_parent for y in yields)

    def children_beating_parent(self) -> tuple[int, int] | None:
        """(beat, children), as exported."""
        if self.children_bred is None or self.children_beating is None:
            return None
        return self.children_beating, self.children_bred


class ScheduleSnapshot(SeekerModel):
    """Where the scheduled run stands when the export is made: the last trigger, when the next
    round is due, and whether a review waits."""

    model_config = ConfigDict(title="ScheduleSnapshot", json_schema_extra={"class_uri": "seeker:ScheduleSnapshot"})

    last_run: ScheduledRun | None = Field(
        default=None,
        title="last_run",
        description='The most recent scheduled trigger. Absent when none is recorded.',
        json_schema_extra={"slot_uri": "seeker:lastRun"},
    )
    next_due_at: datetime | None = Field(
        default=None,
        title="next_due_at",
        description='The earliest time the cadence allows the next round. Absent when the next trigger is due.',
        examples=["2026-11-28T02:00:00+00:00"],
        json_schema_extra={"slot_uri": "seeker:nextDueAt"},
    )
    review_pending: bool = Field(
        title="review_pending",
        description=(
            'True when the head is at a review point and no review sign-off approves it, so the '
            'schedule waits for Gabe.'
        ),
        examples=[False],
        json_schema_extra={"slot_uri": "seeker:reviewPending"},
    )
    next_review_round: int = Field(
        title="next_review_round",
        ge=1,
        description='The next round at which the schedule pauses for a review.',
        examples=[6],
        json_schema_extra={"slot_uri": "seeker:nextReviewRound"},
    )
    total_spent_usd: float = Field(
        title="total_spent_usd",
        ge=0,
        description='The estimated spend of every scheduled trigger that is not discarded, in US dollars.',
        examples=[13.27],
        json_schema_extra={"slot_uri": "seeker:totalSpentUsd"},
    )

    @classmethod
    def of(
        cls,
        runs: tuple[ScheduledRun, ...],
        due_at: datetime | None,
        now: datetime,
        head_round: int | None,
        awaiting_review: bool,
        review_every: int,
    ) -> ScheduleSnapshot:
        """``runs`` oldest first; ``due_at`` is what the cadence allows next, None when due now."""
        if head_round is None:
            next_review = review_every
        elif awaiting_review:
            next_review = head_round
        else:
            next_review = head_round + review_every - head_round % review_every
        return cls(
            last_run=runs[-1] if runs else None,
            next_due_at=due_at if due_at is not None and due_at > now else None,
            review_pending=awaiting_review,
            next_review_round=next_review,
            total_spent_usd=round(sum(r.estimated_cost_usd for r in runs if not r.discarded), 6),
        )


class LineageExport(SeekerModel):
    """The index of a lineage's export: its rounds, the schedule's state, and what a review would
    sign off."""

    model_config = ConfigDict(title="LineageExport", json_schema_extra={"class_uri": "seeker:LineageExport"})

    head_round: int | None = Field(
        default=None,
        title="head_round",
        ge=1,
        description='The round of the lineage head the export starts from.',
        examples=[3],
        json_schema_extra={"slot_uri": "seeker:headRound"},
    )
    reading: Reading = Field(
        title="reading",
        description='How freely the cards may be interpreted.',
        examples=["literal"],
        json_schema_extra={"slot_uri": "seeker:reading"},
    )
    round_numbers: tuple[int, ...] = Field(
        default=(),
        title="round_numbers",
        description="The lineage's exported rounds, oldest first.",
        examples=[1],
        json_schema_extra={"slot_uri": "seeker:roundNumbers"},
    )
    schedule_snapshot: ScheduleSnapshot = Field(
        title="schedule_snapshot",
        description='Where the scheduled run stands.',
        json_schema_extra={"slot_uri": "seeker:scheduleSnapshot"},
    )
    approve_path: str = Field(
        title="approve_path",
        description="The head's debate run path, as seeker-schedule approve takes it.",
        examples=['debates/2026-11-24-round-4-literal.yaml'],
        json_schema_extra={"slot_uri": "seeker:approvePath"},
    )
    last_review_note: str | None = Field(
        default=None,
        title="last_review_note",
        description='The note of the most recent review sign-off, when there is one.',
        examples=['keep the obscura line'],
        json_schema_extra={"slot_uri": "seeker:lastReviewNote"},
    )
    git_commit: GitCommit | None = Field(
        default=None,
        title="git_commit",
        description='The repository commit the export ran from, when known.',
        examples=["c4268dcd188c8aea5675e3fca0e21e439923914b"],
        json_schema_extra={"slot_uri": "seeker:gitCommit"},
    )
    exported_at: datetime = Field(
        title="exported_at",
        description='When the export was written.',
        examples=["2026-11-27T21:00:00Z"],
        json_schema_extra={"slot_uri": "seeker:exportedAt"},
    )


