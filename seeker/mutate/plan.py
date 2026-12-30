"""What a mutation round will make: every child's draw and lineage, then the carried parents,
then the fresh ideas.

A plan is a pure function of the parent run, its generation, the deck set, the
mutation seed, the number of reworkings and the number of fresh ideas. Card swaps
draw from a SHA-256 counter stream salted ``mutation`` and fresh draws from one
salted ``fresh``, so a plan replays identically. Each child and carried parent
records its family's founder; a parent recorded before families is traced back
through its ancestors' records to find it.
"""

from __future__ import annotations

import functools
import hashlib
from pathlib import Path

import yaml
from pydantic import ConfigDict, Field

from seeker.debate.runner import GenerationInput
from seeker.debate.schedule import TournamentStream
from seeker.debate.carried import CarriedDebates
from seeker.decks import DeckSetDigest
from seeker.draw.drawer import BatchDrawer
from seeker.draw.shapes import CONSTRAINT
from seeker.ontology import (
    AxisId,
    Card,
    CardId,
    Debate,
    DebateRun,
    DeckSet,
    Draw,
    DrawBatch,
    Founder,
    Generation,
    Idea,
    Lineage,
    MutationKind,
    MutationOrigin,
    SeekerModel,
    Sha256Digest,
    StateMachine,
    StopReason,
)

STREAM_SALT = "mutation"
FRESH_SALT = "fresh"


class MutationError(Exception):
    """A mutation cannot be planned or resumed."""


class UnfinishedRun(MutationError):
    def __init__(self, path: str, reason: str) -> None:
        super().__init__(f"cannot mutate {path}: {reason}; finish its tournament first")


class ParentGenerationChanged(MutationError):
    def __init__(self, path: str) -> None:
        super().__init__(f"{path} no longer matches the generation digest its debate run recorded")


class NoReplacement(MutationError):
    def __init__(self, parent: int, axis: str) -> None:
        super().__init__(f"no unused card is left on the {axis} deck to swap into parent {parent}'s draw")


class FounderNotFound(MutationError):
    def __init__(self, path: str, reason: str) -> None:
        super().__init__(f"cannot trace a parent's founder: {path} {reason}")


class RunInput(SeekerModel):
    """A debate-run record as mutation reads it: where it is, its bytes' digest, and its content."""

    model_config = ConfigDict(title="RunInput")

    label: str = Field(description="The path recorded as the parent, relative to the repository when inside it.")
    digest: Sha256Digest = Field(description="SHA-256 of the file's bytes.")
    run: DebateRun

    @classmethod
    def read(cls, path: Path, root: Path) -> RunInput:
        data = path.read_bytes()
        resolved = path.resolve()
        label = str(resolved.relative_to(root)) if resolved.is_relative_to(root) else str(resolved)
        run = DebateRun.model_validate(yaml.safe_load(data.decode("utf-8")))
        return cls(label=label, digest=hashlib.sha256(data).hexdigest(), run=run)


class Parent(SeekerModel):
    """One survivor as mutation sees it: its idea, its debate and its draw, at its parent-run position."""

    model_config = ConfigDict(title="Parent")

    idea: Idea
    debate: Debate
    draw: Draw
    founder: Founder = Field(description="The founder of the survivor's family.")

    @property
    def position(self) -> int:
        return self.idea.position

    @property
    def final_machine(self) -> StateMachine | None:
        """The machine the survivor was judged with: its revision's when it was revised."""
        revision = self.debate.defense.revision
        return revision.machine if revision is not None else self.idea.machine


class PlannedIdea(SeekerModel):
    """One position of a mutated generation: its draw, and for a child or carried parent its lineage,
    the parent it came from and its family's founder. A fresh idea has only its draw."""

    model_config = ConfigDict(title="PlannedIdea")

    draw: Draw
    lineage: Lineage | None = Field(default=None, description="Absent for a fresh idea.")
    parent: Parent | None = Field(default=None, description="Absent for a fresh idea.")
    attempt: int = Field(default=1, ge=1, description="For a reworking, which of the parent's reworkings this is.")

    @property
    def position(self) -> int:
        return self.draw.position

    @property
    def is_fresh(self) -> bool:
        return self.lineage is None

    @property
    def kind(self) -> MutationKind | None:
        """How the idea is made from its parent; None for a fresh idea."""
        return self.lineage.mutation_kind if self.lineage is not None else None

    @property
    def founder(self) -> Founder | None:
        """The founder the idea records: its parent's family's. None for a fresh idea, which founds its own."""
        return self.parent.founder if self.parent is not None else None

    @property
    def new_card(self) -> CardId | None:
        """The card a swap brought in, or None."""
        if self.lineage.swapped_axis is None:
            return None
        return self.draw.card_for(self.lineage.swapped_axis)


class MutationPlan(SeekerModel):
    """Every position of the next round, children first, then the carried parents.
    A survivor without a machine is retired instead of carried; its children are still made."""

    model_config = ConfigDict(title="MutationPlan")

    origin: MutationOrigin
    deck_set_digest: Sha256Digest
    entries: tuple[PlannedIdea, ...] = Field(description="Children, then carried parents, then fresh ideas.")
    retired: tuple[int, ...] = Field(
        default=(),
        description="Parent-run positions of survivors not carried because they have no machine.",
    )

    @classmethod
    def build(
        cls,
        parent: RunInput,
        source: GenerationInput,
        deck_set: DeckSet,
        seed: int,
        reworkings: int,
        fresh_ideas: int = 0,
        root: Path | None = None,
        trace: FounderTrace | None = None,
    ) -> MutationPlan:
        """``root`` is where ancestors' records are read from when a parent recorded before families
        must be traced to its founder; without it such a parent is refused. Pass one ``trace`` to
        several builds, as the round export does, to read each ancestor's records once."""
        run = parent.run
        cls._check_finished(parent)
        if source.digest != run.generation_digest:
            raise ParentGenerationChanged(source.label)
        parents = cls._parents(run, source, trace if trace is not None else FounderTrace(root))
        origin = MutationOrigin(
            parent_run_path=parent.label,
            parent_run_digest=parent.digest,
            mutation_seed=seed,
            round=source.generation.round + 1,
        )
        used = {card for draw in source.generation.draw_batch.draws for card in draw.drawn_cards}
        stream = TournamentStream(seed, STREAM_SALT)
        entries: list[PlannedIdea] = []
        for survivor in parents:
            for attempt in range(1, reworkings + 1):
                entries.append(cls._reworking(survivor, len(entries) + 1, attempt))
            for axis in survivor.draw.axes:
                if axis == CONSTRAINT:
                    continue
                swap = cls._swap(survivor, axis, len(entries) + 1, deck_set, used, stream)
                used.update(swap.draw.drawn_cards)
                entries.append(swap)
        retired: list[int] = []
        for survivor in parents:
            if survivor.final_machine is None:
                retired.append(survivor.position)
            else:
                entries.append(cls._carried(survivor, len(entries) + 1))
        if fresh_ideas:
            for draw in cls._carried_draws(entries):
                used.update(draw.drawn_cards)
            fresh = BatchDrawer(deck_set).draw_from(
                TournamentStream(seed, FRESH_SALT), fresh_ideas, first_position=len(entries) + 1, excluded=frozenset(used)
            )
            entries.extend(PlannedIdea(draw=draw) for draw in fresh)
        return cls(
            origin=origin,
            deck_set_digest=DeckSetDigest.of(deck_set).sha256,
            entries=tuple(entries),
            retired=tuple(retired),
        )

    # -- views -------------------------------------------------------------------------

    @property
    def batch(self) -> DrawBatch:
        return DrawBatch(
            seed=self.origin.mutation_seed,
            deck_set_digest=self.deck_set_digest,
            draws=tuple(entry.draw for entry in self.entries),
        )

    @property
    def children(self) -> tuple[PlannedIdea, ...]:
        return tuple(e for e in self.entries if not e.is_fresh and e.kind is not MutationKind.CARRIED)

    @property
    def carried(self) -> tuple[PlannedIdea, ...]:
        return tuple(e for e in self.entries if e.kind is MutationKind.CARRIED)

    @property
    def fresh(self) -> tuple[PlannedIdea, ...]:
        return tuple(e for e in self.entries if e.is_fresh)

    def entry_at(self, position: int) -> PlannedIdea | None:
        return next((e for e in self.entries if e.position == position), None)

    def siblings_before(self, entry: PlannedIdea) -> tuple[PlannedIdea, ...]:
        """Earlier reworkings of the same parent."""
        return tuple(
            e
            for e in self.entries
            if e.kind is MutationKind.REWORKING
            and e.parent.position == entry.parent.position
            and e.attempt < entry.attempt
        )

    # -- internals ---------------------------------------------------------------------

    @staticmethod
    def _check_finished(parent: RunInput) -> None:
        run = parent.run
        if run.stop_reason is not StopReason.FINISHED or run.tournament is None:
            reason = run.stop_reason.value if run.stop_reason is not None else "still running"
            raise UnfinishedRun(parent.label, f"the run stopped with reason {reason!r}")
        if run.tournament.skipped:
            raise UnfinishedRun(parent.label, "its tournament was skipped")
        if not run.tournament.survivors:
            raise UnfinishedRun(parent.label, "its tournament names no survivors")

    @staticmethod
    def _parents(run: DebateRun, source: GenerationInput, trace: FounderTrace) -> tuple[Parent, ...]:
        generation = source.generation
        draws = {draw.position: draw for draw in generation.draw_batch.draws}
        parents = []
        for position in run.tournament.survivors if run.tournament else ():
            idea = generation.idea_at(position)
            debate = run.debate_at(position)
            if idea is None or debate is None:
                raise MutationError(f"survivor {position} has no idea or no debate in the parent records")
            founder = trace.founder_of(idea, generation, source.label)
            parents.append(Parent(idea=idea, debate=debate, draw=draws[position], founder=founder))
        return tuple(parents)

    @staticmethod
    def _carried_draws(entries: list[PlannedIdea]) -> tuple[Draw, ...]:
        return tuple(e.draw for e in entries if e.kind is MutationKind.CARRIED)

    @staticmethod
    def _at(draw: Draw, position: int, cards: tuple[CardId, ...] | None = None) -> Draw:
        return Draw(
            position=position, axes=draw.axes, home_field=draw.home_field, drawn_cards=cards or draw.drawn_cards
        )

    @classmethod
    def _reworking(cls, parent: Parent, position: int, attempt: int) -> PlannedIdea:
        lineage = Lineage(parent_position=parent.position, mutation_kind=MutationKind.REWORKING)
        return PlannedIdea(draw=cls._at(parent.draw, position), lineage=lineage, parent=parent, attempt=attempt)

    @classmethod
    def _carried(cls, parent: Parent, position: int) -> PlannedIdea:
        lineage = Lineage(parent_position=parent.position, mutation_kind=MutationKind.CARRIED)
        return PlannedIdea(draw=cls._at(parent.draw, position), lineage=lineage, parent=parent)

    @classmethod
    def _swap(
        cls,
        parent: Parent,
        axis: AxisId,
        position: int,
        deck_set: DeckSet,
        used: set[CardId],
        stream: TournamentStream,
    ) -> PlannedIdea:
        draw = parent.draw
        replaced = draw.card_for(axis)
        deck = deck_set.deck(axis)
        if replaced is None or deck is None:
            raise MutationError(f"parent {parent.position}'s draw has no {axis} card to swap")
        candidates = [card for card in deck.cards if card.id not in used]
        if cls._only_home_card(draw, replaced, deck_set):
            candidates = [card for card in candidates if card.lists_field(draw.home_field)]
        if not candidates:
            raise NoReplacement(parent.position, axis)
        chosen: Card = candidates[stream.below(len(candidates))]
        cards = tuple(chosen.id if card == replaced else card for card in draw.drawn_cards)
        lineage = Lineage(
            parent_position=parent.position,
            mutation_kind=MutationKind.CARD_SWAP,
            swapped_axis=axis,
            replaced_card=replaced,
        )
        return PlannedIdea(draw=cls._at(draw, position, cards), lineage=lineage, parent=parent)

    @staticmethod
    def _only_home_card(draw: Draw, replaced: CardId, deck_set: DeckSet) -> bool:
        """True when ``replaced`` is the only card of ``draw`` that lists its home field."""
        listing = [
            card_id
            for card_id in draw.drawn_cards
            if (card := deck_set.card(card_id)) is not None and card.lists_field(draw.home_field)
        ]
        return listing == [replaced]


class FounderTrace:
    """Finds the founder of an idea's family. An idea with a recorded founder names it; an idea
    with no lineage is a founder; an idea recorded before families is followed back, record by
    record with digest checks, to the first ancestor with no lineage."""

    def __init__(self, root: Path | None) -> None:
        self.root = root
        # each record is read once per trace; a trace shared by several plans shares the reads
        self._run = functools.cache(self._read_run)
        self._generation = functools.cache(self._read_generation)

    def founder_of(self, idea: Idea, generation: Generation, label: str) -> Founder:
        while True:
            if idea.founder is not None:
                return idea.founder
            if idea.lineage is None:
                return Founder(founder_round=generation.round, founder_position=idea.position)
            origin = generation.mutation
            if origin is None:
                raise FounderNotFound(label, "has an idea with a lineage but no mutation origin")
            if self.root is None:
                raise FounderNotFound(label, "was recorded before families, and no repository root was given")
            run_path = CarriedDebates.parent_path(origin, self.root)
            run = self._run(run_path)
            if run.digest != origin.parent_run_digest:
                raise FounderNotFound(run.label, "no longer matches the digest its child generation recorded")
            generation_path = self.root / run.run.generation_path
            parent_source = self._generation(generation_path)
            if parent_source.digest != run.run.generation_digest:
                raise FounderNotFound(parent_source.label, "no longer matches the digest its debate run recorded")
            parent = parent_source.generation.idea_at(idea.lineage.parent_position)
            if parent is None:
                raise FounderNotFound(parent_source.label, f"has no idea at position {idea.lineage.parent_position}")
            idea, generation, label = parent, parent_source.generation, parent_source.label

    def _read_run(self, path: Path) -> RunInput:
        if not path.is_file():
            raise FounderNotFound(str(path), "is missing")
        return RunInput.read(path, self.root or path.parent)

    def _read_generation(self, path: Path) -> GenerationInput:
        if not path.is_file():
            raise FounderNotFound(str(path), "is missing")
        return GenerationInput.read(path, self.root or path.parent)
