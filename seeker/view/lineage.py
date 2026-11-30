"""Which records make up the lineage the scheduler advances, oldest round first.

The walk starts at the head ``seeker-schedule`` finds and follows each generation's
``MutationOrigin.parent_run_path`` back to round 1, so generations of other readings and
scratch records never enter it. A generation mutated from the head, with or without a
debate run, is the round in progress."""

from __future__ import annotations

from pathlib import Path

from pydantic import ConfigDict, Field

from seeker.config import SeekerConfig
from seeker.debate.carried import CarriedDebates
from seeker.ontology import DebateRun, Generation, SeekerModel
from seeker.schedule.lineage import LineageError, LineageRecords


class BrokenLineage(LineageError):
    """A generation's recorded round does not follow its parent's."""


class LineageRound(SeekerModel):
    """One round's records: its generation and, once started, its debate run."""

    model_config = ConfigDict(title="LineageRound")

    round_number: int = Field(ge=1, description="The generation's round.")
    generation_path: Path = Field(description="The generation record.")
    generation: Generation
    run_path: Path | None = Field(default=None, description="The debate run record, once started.")
    run: DebateRun | None = None

    @property
    def paths(self) -> tuple[Path, ...]:
        return (self.generation_path, *((self.run_path,) if self.run_path is not None else ()))


class LineageWalk:
    """Reads the rounds of the lineage that ends at the head."""

    def __init__(self, config: SeekerConfig, records: LineageRecords | None = None) -> None:
        self.config = config
        self.records = records or LineageRecords(config)

    def rounds(self) -> tuple[LineageRound, ...]:
        """Oldest first. Raises a LineageError when there is no single head or a record is unreadable."""
        records = self.records
        head = records.head()
        chain: list[LineageRound] = []
        run_path: Path = head.path
        while True:
            run = records.run_at(run_path)
            generation_path = (self.config.root / run.generation_path).resolve()
            generation = records.generation_at(generation_path)
            chain.append(
                LineageRound(
                    round_number=generation.round, generation_path=generation_path, generation=generation,
                    run_path=run_path.resolve(), run=run,
                )
            )
            if generation.mutation is None:
                break
            run_path = CarriedDebates.parent_path(generation.mutation, self.config.root)
        chain.reverse()
        child = records.child_of(head)
        if child is not None:
            child_run = records.run_of(child)
            generation = records.generation_at(child)
            chain.append(
                LineageRound(
                    round_number=generation.round, generation_path=child.resolve(), generation=generation,
                    run_path=child_run.resolve() if child_run is not None else None,
                    run=records.run_at(child_run) if child_run is not None else None,
                )
            )
        for before, after in zip(chain, chain[1:], strict=False):
            if after.round_number != before.round_number + 1:
                raise BrokenLineage(
                    f"{records.label(after.generation_path)} records round {after.round_number}, "
                    f"but its parent is round {before.round_number}"
                )
        return tuple(chain)
