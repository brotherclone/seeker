"""Turning every draw of a batch into one validated Idea."""

from __future__ import annotations

from datetime import datetime, timezone

from seeker.config import ModelPrice, PriceTable
from seeker.generate.attempts import DraftAttempts, RejectedDraft
from seeker.generate.errors import GenerationError, ResumeMismatch, UnpricedModel
from seeker.generate.prompt import DrawPrompt, SystemPrompt
from seeker.generate.record import GenerationSink
from seeker.generate.role_file import LoadedRole
from seeker.generate.machinist import Machinist
from seeker.models import LanguageModel
from seeker.ontology import (
    DeckSet,
    Draw,
    DrawBatch,
    Generation,
    GenerationFailure,
    GitCommit,
    Idea,
    Reading,
    Usage,
)

MAX_ATTEMPTS = 2
__all__ = ["GenerationError", "IdeaGenerator", "MAX_ATTEMPTS", "ResumeMismatch", "UnpricedModel"]


class IdeaGenerator:
    """The generator role applied to a batch: one idea per draw, its machine checked
    locally and by the machinist, retried once."""

    def __init__(
        self, role: LoadedRole, model: LanguageModel, deck_set: DeckSet, prices: PriceTable, machinist: Machinist
    ) -> None:
        price = prices.price_for(role.role.model)
        if price is None:
            raise UnpricedModel(role.role.model)
        machinist.check_independent_of(role)
        self.role = role
        self.model = model
        self.deck_set = deck_set
        self.price: ModelPrice = price
        self.prices = prices
        self.machinist = machinist
        self.rejected: tuple[RejectedDraft, ...] = ()

    def prompts(self, batch: DrawBatch, reading: Reading) -> tuple[str, tuple[str, ...]]:
        """The system block and every draw's user prompt, exactly as they would be sent."""
        return SystemPrompt(self.role.role, reading).render(), tuple(
            DrawPrompt(draw, self.deck_set).render() for draw in batch.draws
        )

    def generate(
        self,
        batch: DrawBatch,
        reading: Reading = Reading.LITERAL,
        record: Generation | None = None,
        sink: GenerationSink | None = None,
        git_commit: GitCommit | None = None,
    ) -> Generation:
        if record is not None:
            self._check_resume(record, batch, reading)
        current = record or self._empty(batch, reading, git_commit)
        system = SystemPrompt(self.role.role, reading).render()
        attempts = DraftAttempts(self.role, self.model, self.machinist, reading)
        done = {idea.position for idea in current.ideas}
        for draw in batch.draws:
            if draw.position in done:
                continue
            outcome = self._one(attempts, draw, system)
            current = self._with(current, outcome)
            self.rejected = tuple(attempts.rejected)
            if sink is not None:
                sink.save(current)
        return current

    # -- one draw --------------------------------------------------------------

    def _one(self, attempts: DraftAttempts, draw: Draw, system: str) -> Idea | GenerationFailure:
        return attempts.one(draw.position, draw, system, DrawPrompt(draw, self.deck_set).render())

    # -- records -----------------------------------------------------------------

    def _empty(self, batch: DrawBatch, reading: Reading, git_commit: GitCommit | None) -> Generation:
        return Generation(
            draw_batch=batch,
            reading=reading,
            role_name=self.role.role.role_name,
            model=self.role.role.model,
            role_digest=self.role.digest,
            check_role_digest=self.machinist.digest,
            git_commit=git_commit,
            generated_at=datetime.now(timezone.utc),
            usage=Usage.zero(),
            estimated_cost_usd=0.0,
        )

    def _with(self, current: Generation, outcome: Idea | GenerationFailure) -> Generation:
        ideas = tuple(i for i in current.ideas if i.position != outcome.position)
        failures = tuple(f for f in current.failures if f.position != outcome.position)
        if isinstance(outcome, Idea):
            ideas += (outcome,)
        else:
            failures += (outcome,)
        ideas = tuple(sorted(ideas, key=lambda idea: idea.position))
        failures = tuple(sorted(failures, key=lambda failure: failure.position))
        total = Usage.total(tuple(r.usage for r in (*ideas, *failures)))
        updated = current.model_copy(update={"ideas": ideas, "failures": failures, "usage": total})
        return updated.model_copy(update={"estimated_cost_usd": self.prices.generation_cost(updated)})

    def _check_resume(self, record: Generation, batch: DrawBatch, reading: Reading) -> None:
        recorded_check = record.check_role_digest.short if record.check_role_digest is not None else "none"
        checks = (
            ("batch seed", str(record.draw_batch.seed), str(batch.seed)),
            ("deck-set digest", record.draw_batch.deck_set_digest.short, batch.deck_set_digest.short),
            ("batch size", str(record.draw_batch.size), str(batch.size)),
            ("reading", record.reading.value, reading.value),
            ("role digest", record.role_digest.short, self.role.digest.short),
            ("machinist digest", recorded_check, self.machinist.digest.short),
            ("model", str(record.model), str(self.role.role.model)),
        )
        for field, recorded, requested in checks:
            if recorded != requested:
                raise ResumeMismatch(field, recorded, requested)
        if record.draw_batch != batch:
            raise ResumeMismatch("draw batch", "the recorded draws", "different draws")
