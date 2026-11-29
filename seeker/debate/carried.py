"""Debates copied from the parent run for the ideas a mutated generation carries forward."""

from __future__ import annotations

import hashlib
from pathlib import Path

import yaml
from pydantic import ConfigDict, Field

from seeker.ontology import Debate, DebateRun, Generation, MutationKind, MutationOrigin, SeekerModel


class CarryError(Exception):
    """A mutated generation's carried debates cannot be copied from its parent run."""


class ParentRunChanged(CarryError):
    def __init__(self, path: str) -> None:
        super().__init__(
            f"cannot carry debates: {path} no longer matches the parent run digest the generation recorded"
        )


class ParentRunOutsideRoot(CarryError):
    def __init__(self, path: str) -> None:
        super().__init__(
            f"cannot carry debates: parent run path {path!r} leads outside the repository; "
            "a relative parent path must stay inside it"
        )


class CarriedDebates(SeekerModel):
    """The parent's debates, renumbered to the positions their ideas hold in the mutated generation.

    A carried idea whose parent debate has unchecked prior art is not copied when prior art is
    rechecked: its position is listed in ``rechecked`` and the run debates it afresh."""

    model_config = ConfigDict(title="CarriedDebates")

    debates: tuple[Debate, ...] = Field(default=(), description="In position order, each with carried_from set.")
    rechecked: tuple[int, ...] = Field(
        default=(),
        description="Positions of carried ideas debated afresh because the parent's prior art was unchecked.",
    )

    @classmethod
    def for_generation(cls, generation: Generation, root: Path, recheck_prior_art: bool = False) -> CarriedDebates:
        """Nothing for a drawn generation; for a mutated one, the parent's debates, checked against its digest.
        With ``recheck_prior_art``, a parent debate whose prior art is unchecked is left out and its
        position listed in ``rechecked``, so the run debates that idea again."""
        origin = generation.mutation
        carried = [i for i in generation.ideas if i.lineage is not None and i.lineage.mutation_kind is MutationKind.CARRIED]
        if origin is None or not carried:
            return cls()
        data = cls.parent_path(origin, root).read_bytes()
        if hashlib.sha256(data).hexdigest() != origin.parent_run_digest:
            raise ParentRunChanged(origin.parent_run_path)
        parent = DebateRun.model_validate(yaml.safe_load(data.decode("utf-8")))
        debates = []
        rechecked = []
        for idea in carried:
            source = parent.debate_at(idea.lineage.parent_position)
            if source is None:
                raise CarryError(
                    f"cannot carry idea {idea.position}: the parent run has no debate at position "
                    f"{idea.lineage.parent_position}"
                )
            if recheck_prior_art and source.prior_art_unchecked:
                rechecked.append(idea.position)
                continue
            debates.append(
                source.model_copy(update={"position": idea.position, "carried_from": idea.lineage.parent_position})
            )
        return cls(debates=tuple(debates), rechecked=tuple(rechecked))

    @staticmethod
    def parent_path(origin: MutationOrigin, root: Path) -> Path:
        """Where the parent run lives. A relative path must resolve inside ``root``; an absolute one,
        which seeker-mutate records only for a run outside the repository, is taken as given."""
        path = Path(origin.parent_run_path)
        if path.is_absolute():
            return path
        resolved = (root / path).resolve()
        if not resolved.is_relative_to(root.resolve()):
            raise ParentRunOutsideRoot(origin.parent_run_path)
        return resolved

    @property
    def positions(self) -> frozenset[int]:
        return frozenset(debate.position for debate in self.debates)
