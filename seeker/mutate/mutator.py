"""The mutator role applied to a plan: one validated child per planned position, parents copied,
and fresh ideas written by the generator from their new draws."""

from __future__ import annotations

from datetime import datetime, timezone

from seeker.config import PriceTable
from seeker.generate.attempts import DraftAttempts, RejectedDraft
from seeker.generate.errors import ResumeMismatch, UnpricedModel
from seeker.generate.machinist import Machinist
from seeker.generate.prompt import DrawPrompt, SystemPrompt
from seeker.generate.record import GenerationSink
from seeker.generate.role_file import LoadedRole
from seeker.models import LanguageModel
from seeker.mutate.plan import MutationPlan, PlannedIdea
from seeker.mutate.prompt import MutationPrompt
from seeker.ontology import (
    DeckSet,
    FreshOrigin,
    Generation,
    GenerationFailure,
    GitCommit,
    Idea,
    MutationKind,
    Reading,
    StopReason,
    Usage,
)


class IdeaMutator:
    """Makes every child of a plan through the mutator role, retried once, copies the carried parents,
    and writes each fresh idea through the generator role, retried once.

    With a ``budget_usd``, it checks the generation's recorded spend before each child's or fresh
    idea's model call and stops cleanly once the spend has reached the budget, saving
    ``stop_reason: budget``."""

    def __init__(
        self,
        role: LoadedRole,
        model: LanguageModel,
        deck_set: DeckSet,
        prices: PriceTable,
        machinist: Machinist,
        budget_usd: float | None = None,
        generator: LoadedRole | None = None,
    ) -> None:
        for loaded in (role, *((generator,) if generator is not None else ())):
            if prices.price_for(loaded.role.model) is None:
                raise UnpricedModel(loaded.role.model)
            machinist.check_independent_of(loaded)
        self.role = role
        self.generator = generator
        self.model = model
        self.deck_set = deck_set
        self.prices = prices
        self.machinist = machinist
        self.budget_usd = budget_usd
        self.rejected: tuple[RejectedDraft, ...] = ()

    def reached(self, current: Generation) -> bool:
        """Whether the generation's recorded spend has reached the budget."""
        return self.budget_usd is not None and current.estimated_cost_usd >= self.budget_usd

    def system(self, reading: Reading) -> str:
        return SystemPrompt(self.role.role, reading).render()

    def mutate(
        self,
        plan: MutationPlan,
        reading: Reading,
        record: Generation | None = None,
        sink: GenerationSink | None = None,
        git_commit: GitCommit | None = None,
    ) -> Generation:
        if record is not None:
            self._check_resume(record, plan, reading)
        current = record or self._empty(plan, reading, git_commit)
        current = current.model_copy(update={"stop_reason": None})
        system = self.system(reading)
        attempts = DraftAttempts(self.role, self.model, self.machinist, reading)
        fresh_attempts = self._fresh_attempts(plan, reading)
        for entry in plan.entries:
            if current.idea_at(entry.position) is not None:
                continue
            if entry.kind is MutationKind.CARRIED:
                outcome: Idea | GenerationFailure = self.carried(entry)
            else:
                if self.reached(current):
                    current = current.model_copy(update={"stop_reason": StopReason.BUDGET})
                    if sink is not None:
                        sink.save(current)
                    return current
                if entry.is_fresh and fresh_attempts is not None:
                    fresh_system = SystemPrompt(self.generator.role, reading).render()
                    outcome = fresh_attempts.one(
                        entry.position, entry.draw, fresh_system, self.fresh_prompt(entry)
                    )
                else:
                    outcome = self._one(attempts, entry, system, self.taken(entry, plan, current))
                self.rejected = (*attempts.rejected, *(fresh_attempts.rejected if fresh_attempts else ()))
            current = self._with(current, outcome)
            if sink is not None:
                sink.save(current)
        return current

    @staticmethod
    def carried(entry: PlannedIdea) -> Idea:
        """The parent itself at its new position, with a carried lineage, its family's founder and
        no usage of its own."""
        return entry.parent.idea.model_copy(
            update={
                "position": entry.position, "lineage": entry.lineage, "founder": entry.founder, "usage": Usage.zero()
            }
        )

    def fresh_prompt(self, entry: PlannedIdea) -> str:
        """A fresh idea's prompt: its draw alone, exactly as the generator sees a drawn batch's."""
        return DrawPrompt(entry.draw, self.deck_set).render()

    def _fresh_attempts(self, plan: MutationPlan, reading: Reading) -> DraftAttempts | None:
        if not plan.fresh:
            return None
        if self.generator is None:
            raise ValueError("a plan with fresh ideas needs the generator role")
        return DraftAttempts(self.generator, self.model, self.machinist, reading)

    @staticmethod
    def taken(entry: PlannedIdea, plan: MutationPlan, current: Generation) -> tuple[Idea, ...]:
        """This parent's earlier reworkings already written."""
        found = (current.idea_at(sibling.position) for sibling in plan.siblings_before(entry))
        return tuple(idea for idea in found if idea is not None)

    # -- one child ---------------------------------------------------------------------

    def _one(
        self, attempts: DraftAttempts, entry: PlannedIdea, system: str, taken: tuple[Idea, ...]
    ) -> Idea | GenerationFailure:
        prompt = MutationPrompt(entry, self.deck_set, taken).render()
        outcome = attempts.one(entry.position, entry.draw, system, prompt)
        if isinstance(outcome, Idea):
            return outcome.model_copy(update={"lineage": entry.lineage, "founder": entry.founder})
        return outcome

    # -- records -----------------------------------------------------------------------

    def _empty(self, plan: MutationPlan, reading: Reading, git_commit: GitCommit | None) -> Generation:
        return Generation(
            draw_batch=plan.batch,
            reading=reading,
            role_name=self.role.role.role_name,
            model=self.role.role.model,
            role_digest=self.role.digest,
            check_role_digest=self.machinist.digest,
            git_commit=git_commit,
            generated_at=datetime.now(timezone.utc),
            usage=Usage.zero(),
            estimated_cost_usd=0.0,
            mutation=plan.origin,
            retired_parents=plan.retired,
            fresh_origin=self._fresh_origin() if plan.fresh else None,
        )

    def _fresh_origin(self) -> FreshOrigin:
        if self.generator is None:
            raise ValueError("a plan with fresh ideas needs the generator role")
        return FreshOrigin(
            role_name=self.generator.role.role_name, model=self.generator.role.model, role_digest=self.generator.digest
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
        updated = Generation.model_validate(
            {
                **current.model_dump(),
                "ideas": [i.model_dump() for i in ideas],
                "failures": [f.model_dump() for f in failures],
                "usage": total.model_dump(),
            }
        )
        return updated.model_copy(update={"estimated_cost_usd": self.prices.generation_cost(updated)})

    def _check_resume(self, record: Generation, plan: MutationPlan, reading: Reading) -> None:
        recorded = record.mutation
        if recorded is None:
            raise ResumeMismatch("mutation origin", "none (a drawn generation)", plan.origin.parent_run_path)
        checks = (
            ("parent run digest", recorded.parent_run_digest[:12], plan.origin.parent_run_digest[:12]),
            ("mutation seed", str(recorded.mutation_seed), str(plan.origin.mutation_seed)),
            ("deck-set digest", record.draw_batch.deck_set_digest[:12], plan.deck_set_digest[:12]),
            ("reading", record.reading.value, reading.value),
            ("role digest", record.role_digest[:12], self.role.digest[:12]),
            ("machinist digest", (record.check_role_digest or "none")[:12], self.machinist.digest[:12]),
            ("model", str(record.model), str(self.role.role.model)),
        )
        for field, was, now in checks:
            if was != now:
                raise ResumeMismatch(field, was, now)
        if plan.fresh:
            fresh = self._fresh_origin()
            recorded_fresh = record.fresh_origin
            if recorded_fresh is None:
                raise ResumeMismatch("fresh origin", "none", fresh.role_name.value)
            for field, was, now in (
                ("role_digest", recorded_fresh.role_digest[:12], fresh.role_digest[:12]),
                ("model", str(recorded_fresh.model), str(fresh.model)),
            ):
                if was != now:
                    raise ResumeMismatch(f"fresh {field}", was, now)
        if record.draw_batch != plan.batch:
            raise ResumeMismatch("draw batch", "the recorded draws", "different draws")
