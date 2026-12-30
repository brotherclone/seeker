"""Per-axis Elo ladders, recomputed from a tournament's stored comparisons, and its survivors."""

from __future__ import annotations

from typing import ClassVar

from pydantic import ConfigDict, Field

from seeker.ontology import Comparison, Founder, Rating, ScoreAxis, SeekerModel


class Ladder:
    """One axis's ratings, updated comparison by comparison with the standard Elo formula."""

    SCALE: ClassVar[float] = 400.0

    def __init__(self, axis: ScoreAxis, entrants: tuple[int, ...], k_factor: float, initial: float) -> None:
        self.axis = axis
        self.k_factor = k_factor
        self.ratings = {position: initial for position in entrants}
        self.wins = {position: 0 for position in entrants}
        self.losses = {position: 0 for position in entrants}

    def expected(self, position: int, opponent: int) -> float:
        return 1.0 / (1.0 + 10 ** ((self.ratings[opponent] - self.ratings[position]) / self.SCALE))

    def play(self, comparison: Comparison) -> None:
        verdict = comparison.verdict_on(self.axis)
        if comparison.failed or verdict is None:
            return
        winner = verdict.winner
        loser = comparison.second if winner == comparison.first else comparison.first
        gain = self.k_factor * (1.0 - self.expected(winner, loser))
        self.ratings[winner] += gain
        self.ratings[loser] -= gain
        self.wins[winner] += 1
        self.losses[loser] += 1

    def records(self) -> tuple[Rating, ...]:
        return tuple(
            Rating(
                position=position,
                axis_name=self.axis,
                rating=round(self.ratings[position], 6),
                wins=self.wins[position],
                losses=self.losses[position],
            )
            for position in sorted(self.ratings)
        )


class Ratings:
    """All three ladders over the same comparisons, in schedule order."""

    @staticmethod
    def recompute(
        entrants: tuple[int, ...], comparisons: tuple[Comparison, ...], k_factor: float, initial: float
    ) -> tuple[Rating, ...]:
        ladders = [Ladder(axis, entrants, k_factor, initial) for axis in ScoreAxis]
        for comparison in comparisons:
            for ladder in ladders:
                ladder.play(comparison)
        return tuple(rating for ladder in ladders for rating in ladder.records())


class FamilyMember(SeekerModel):
    """One entrant and the founder of its family."""

    model_config = ConfigDict(title="FamilyMember")

    position: int = Field(ge=1, description="The entrant's position.")
    founder: Founder = Field(description="The founder of the entrant's family.")


class Families(SeekerModel):
    """Which family each entrant of a tournament belongs to."""

    model_config = ConfigDict(title="Families")

    members: tuple[FamilyMember, ...] = Field(default=(), description="One per entrant.")

    def of(self, position: int) -> Founder:
        member = next((m for m in self.members if m.position == position), None)
        if member is None:
            raise KeyError(f"entrant {position} has no family")
        return member.founder


class Survivors:
    """The top entrants by promise: highest rating, then most promise wins, then lowest position,
    taking at most ``cap`` from one family. Slots the cap leaves empty go to the best skipped
    entrants. With no cap, or no families, the top three."""

    COUNT: ClassVar[int] = 3

    @classmethod
    def ranked(cls, ratings: tuple[Rating, ...]) -> tuple[int, ...]:
        promise = [r for r in ratings if r.axis_name is ScoreAxis.PROMISE]
        return tuple(r.position for r in sorted(promise, key=lambda r: (-r.rating, -r.wins, r.position)))

    @classmethod
    def pick(
        cls, ratings: tuple[Rating, ...], families: Families | None = None, cap: int | None = None
    ) -> tuple[int, ...]:
        ranked = cls.ranked(ratings)
        if cap is None or families is None:
            return ranked[: cls.COUNT]
        taken: list[int] = []
        skipped: list[int] = []
        held: list[Founder] = []  # one entry per survivor taken, so a family's count is held.count(family)
        for position in ranked:
            if len(taken) == cls.COUNT:
                break
            family = families.of(position)
            if held.count(family) < cap:
                taken.append(position)
                held.append(family)
            else:
                skipped.append(position)
        for position in skipped:
            if len(taken) == cls.COUNT:
                break
            taken.append(position)
        chosen = set(taken)
        return tuple(position for position in ranked if position in chosen)

    @classmethod
    def passed_over(cls, ratings: tuple[Rating, ...], survivors: tuple[int, ...]) -> tuple[int, ...]:
        """Entrants ranked above the lowest survivor that did not survive: skipped for a full family."""
        ranked = cls.ranked(ratings)
        chosen = set(survivors)
        if not chosen:
            return ()
        last = max(ranked.index(p) for p in chosen)
        return tuple(p for p in ranked[:last] if p not in chosen)
