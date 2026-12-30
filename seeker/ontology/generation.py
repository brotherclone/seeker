"""The idea-generation classes from schema/seeker.yaml: ``Usage``,
``CardReading``, ``Idea``, ``GenerationFailure`` and ``Generation``."""

from __future__ import annotations

from datetime import datetime

from pydantic import ConfigDict, Field, model_validator
from pydantic_core import PydanticCustomError

from seeker.ontology.base import SeekerModel
from seeker.ontology.draw import DrawBatch
from seeker.ontology.machine import MachineFinding, StateMachine
from seeker.ontology.mutation import Founder, FreshOrigin, Lineage, MutationOrigin
from seeker.ontology.reading import Reading, RoleName
from seeker.ontology.stop import StopReason
from seeker.ontology.types import CardId, GitCommit, ModelId, Sha256Digest

_COUNT_EXAMPLES = [1200]


class Usage(SeekerModel):
    """Token counts for one or more model calls, split the way they are billed."""

    model_config = ConfigDict(title="Usage", json_schema_extra={"class_uri": "seeker:Usage"})

    input_tokens: int = Field(
        title="input_tokens",
        ge=0,
        description="Uncached input tokens billed at the model's input rate.",
        examples=_COUNT_EXAMPLES,
        json_schema_extra={"slot_uri": "seeker:inputTokens"},
    )
    output_tokens: int = Field(
        title="output_tokens",
        ge=0,
        description="Output tokens billed at the model's output rate.",
        examples=[450],
        json_schema_extra={"slot_uri": "seeker:outputTokens"},
    )
    cache_read_tokens: int = Field(
        title="cache_read_tokens",
        ge=0,
        description="Input tokens served from the prompt cache.",
        examples=[900],
        json_schema_extra={"slot_uri": "seeker:cacheReadTokens"},
    )
    cache_write_tokens: int = Field(
        title="cache_write_tokens",
        ge=0,
        description="Input tokens written to the prompt cache.",
        examples=[900],
        json_schema_extra={"slot_uri": "seeker:cacheWriteTokens"},
    )
    web_search_requests: int = Field(
        default=0,
        title="web_search_requests",
        ge=0,
        description=(
            "Web searches the model ran through the server-side search tool, billed per search on top "
            "of tokens. Absent in records written before searches existed, which means none."
        ),
        examples=[2],
        json_schema_extra={"slot_uri": "seeker:webSearchRequests"},
    )

    @classmethod
    def zero(cls) -> Usage:
        return cls(input_tokens=0, output_tokens=0, cache_read_tokens=0, cache_write_tokens=0)

    def __add__(self, other: Usage) -> Usage:
        return Usage(
            input_tokens=self.input_tokens + other.input_tokens,
            output_tokens=self.output_tokens + other.output_tokens,
            cache_read_tokens=self.cache_read_tokens + other.cache_read_tokens,
            cache_write_tokens=self.cache_write_tokens + other.cache_write_tokens,
            web_search_requests=self.web_search_requests + other.web_search_requests,
        )

    def __sub__(self, other: Usage) -> Usage:
        """This usage without ``other``'s part of it, such as a generation without its machinist calls."""
        return Usage(
            input_tokens=self.input_tokens - other.input_tokens,
            output_tokens=self.output_tokens - other.output_tokens,
            cache_read_tokens=self.cache_read_tokens - other.cache_read_tokens,
            cache_write_tokens=self.cache_write_tokens - other.cache_write_tokens,
            web_search_requests=self.web_search_requests - other.web_search_requests,
        )

    @classmethod
    def total(cls, usages: tuple[Usage, ...]) -> Usage:
        result = cls.zero()
        for usage in usages:
            result = result + usage
        return result


class MachineCheck(SeekerModel):
    """The machinist's answer on one machine: whether it passed, each fault
    found, and the model and tokens the check used."""

    model_config = ConfigDict(title="MachineCheck", json_schema_extra={"class_uri": "seeker:MachineCheck"})

    machine_passed: bool = Field(
        title="machine_passed",
        description="Whether the machine passed; true exactly when there are no findings.",
        examples=[True],
        json_schema_extra={"slot_uri": "seeker:machinePassed"},
    )
    machine_findings: tuple[MachineFinding, ...] = Field(
        default=(),
        title="machine_findings",
        description="Each fault the machinist found, empty when the machine passed.",
        json_schema_extra={"slot_uri": "seeker:machineFindings"},
    )
    model: ModelId = Field(
        title="model",
        description="The Claude model the role runs on.",
        examples=["claude-sonnet-5-5"],
        json_schema_extra={"slot_uri": "seeker:model"},
    )
    usage: Usage = Field(
        title="usage",
        description="Tokens consumed by the model calls this record accounts for.",
        json_schema_extra={"slot_uri": "seeker:usage"},
    )

    @model_validator(mode="after")
    def _passed_means_no_findings(self) -> MachineCheck:
        if self.machine_passed == bool(self.machine_findings):
            raise PydanticCustomError(
                "contradictory_check",
                "a check passes exactly when it has no findings; got passed={passed} with {count} findings",
                {"passed": self.machine_passed, "count": len(self.machine_findings)},
            )
        return self

    def feedback(self) -> str:
        """The findings as a retry prompt states them."""
        listed = "\n".join(f"- {finding}" for finding in self.machine_findings)
        return f"The machinist rejected the machine:\n{listed}"


class CardReading(SeekerModel):
    """How the generator interpreted one drawn card. Under a metaphorical
    reading this is the only record of what a card was taken to mean."""

    model_config = ConfigDict(title="CardReading", json_schema_extra={"class_uri": "seeker:CardReading"})

    card: CardId = Field(
        title="card",
        description="The card being interpreted, referenced by card id.",
        examples=["oramics"],
        json_schema_extra={"slot_uri": "seeker:card"},
    )
    interpretation: str = Field(
        title="interpretation",
        min_length=1,
        description="One line on how the card was taken in this idea.",
        examples=["Drawing as a way of composing: the score is the instrument."],
        json_schema_extra={"slot_uri": "seeker:interpretation"},
    )


class Idea(SeekerModel):
    """One idea generated from one draw: a single sentence of the form "a/an X
    that does Y because Z", its three parts, and how each card was read."""

    model_config = ConfigDict(title="Idea", json_schema_extra={"class_uri": "seeker:Idea"})

    position: int = Field(
        title="position",
        ge=1,
        description="The draw's 1-based position within its batch.",
        examples=[1],
        json_schema_extra={"slot_uri": "seeker:position"},
    )
    statement: str = Field(
        title="statement",
        min_length=1,
        description=(
            'The idea as one sentence of the form "a/an X that does Y because Z", at '
            "most 60 words."
        ),
        examples=["A webcomic that plays a chord as you scroll because panels are bars of time."],
        json_schema_extra={"slot_uri": "seeker:statement"},
    )
    subject: str = Field(
        title="subject",
        min_length=1,
        description="The X of the statement, meaning the thing being made.",
        examples=["a webcomic"],
        json_schema_extra={"slot_uri": "seeker:subject"},
    )
    behavior: str = Field(
        title="behavior",
        min_length=1,
        description="The Y of the statement, meaning what the thing does.",
        examples=["plays a chord as you scroll"],
        json_schema_extra={"slot_uri": "seeker:behavior"},
    )
    rationale: str = Field(
        title="rationale",
        min_length=1,
        description=(
            "The Z of the statement, meaning why the idea works or matters, as a real "
            "reason rather than a restatement."
        ),
        examples=["panels are bars of time"],
        json_schema_extra={"slot_uri": "seeker:rationale"},
    )
    card_readings: tuple[CardReading, ...] = Field(
        title="card_readings",
        min_length=3,
        max_length=3,
        description="How the generator read each drawn card, in the draw's card order.",
        json_schema_extra={"slot_uri": "seeker:cardReadings"},
    )
    usage: Usage = Field(
        title="usage",
        description="Tokens consumed by the model calls this record accounts for.",
        json_schema_extra={"slot_uri": "seeker:usage"},
    )
    lineage: Lineage | None = Field(
        default=None,
        title="lineage",
        description=(
            "Where the idea came from, when it belongs to a mutated generation. Absent for ideas "
            "generated straight from a draw."
        ),
        json_schema_extra={"slot_uri": "seeker:lineage"},
    )
    machine: StateMachine | None = Field(
        default=None,
        title="machine",
        description=(
            "What the idea computes. Required of new ideas; absent on ideas recorded before machines "
            "were required."
        ),
        json_schema_extra={"slot_uri": "seeker:machine"},
    )
    machine_check: MachineCheck | None = Field(
        default=None,
        title="machine_check",
        description="The machinist's check of the machine.",
        json_schema_extra={"slot_uri": "seeker:machineCheck"},
    )
    founder: Founder | None = Field(
        default=None,
        exclude_if=lambda value: value is None,
        title="founder",
        description=(
            "The founder of the family this idea belongs to. Absent on a founder itself (a round-1 "
            "idea or a fresh idea) and on ideas recorded before families, whose founder mutation "
            "traces through their lineage."
        ),
        json_schema_extra={"slot_uri": "seeker:founder"},
    )

    @property
    def cards(self) -> tuple[CardId, ...]:
        return tuple(reading.card for reading in self.card_readings)

    @property
    def is_carried(self) -> bool:
        """A parent carried unchanged into a mutated generation; its cost belongs to the parent round."""
        return self.lineage is not None and self.lineage.mutation_kind.value == "carried"


class GenerationFailure(SeekerModel):
    """A draw for which no valid idea was produced, even after a retry."""

    model_config = ConfigDict(title="GenerationFailure", json_schema_extra={"class_uri": "seeker:GenerationFailure"})

    position: int = Field(
        title="position",
        ge=1,
        description="The draw's 1-based position within its batch.",
        examples=[4],
        json_schema_extra={"slot_uri": "seeker:position"},
    )
    reason: str = Field(
        title="reason",
        min_length=1,
        description="Why no idea was recorded for this draw.",
        examples=["statement has 2 sentences after retry"],
        json_schema_extra={"slot_uri": "seeker:reason"},
    )
    usage: Usage = Field(
        title="usage",
        description="Tokens consumed by the model calls this record accounts for.",
        json_schema_extra={"slot_uri": "seeker:usage"},
    )
    machine_check: MachineCheck | None = Field(
        default=None,
        title="machine_check",
        description="The machinist's check of the machine.",
        json_schema_extra={"slot_uri": "seeker:machineCheck"},
    )


class Generation(SeekerModel):
    """One generator pass over a draw batch: the ideas and failures it
    produced, every input pinned (batch, reading, model, role digest,
    commit), and its token usage and estimated cost."""

    model_config = ConfigDict(title="Generation", json_schema_extra={"class_uri": "seeker:Generation"})

    draw_batch: DrawBatch = Field(
        title="draw_batch",
        description="The batch the ideas were generated from, embedded so the record stands alone.",
        json_schema_extra={"slot_uri": "seeker:drawBatch"},
    )
    reading: Reading = Field(
        title="reading",
        description="How freely the cards may be interpreted.",
        examples=["literal"],
        json_schema_extra={"slot_uri": "seeker:reading"},
    )
    role_name: RoleName = Field(
        title="role_name",
        description="Which role in the pipeline this is.",
        examples=["generator"],
        json_schema_extra={"slot_uri": "seeker:roleName"},
    )
    model: ModelId = Field(
        title="model",
        description="The Claude model the role runs on.",
        examples=["claude-opus-5-5"],
        json_schema_extra={"slot_uri": "seeker:model"},
    )
    role_digest: Sha256Digest = Field(
        title="role_digest",
        description="SHA-256 of the role file's bytes, so any prompt edit is visible.",
        examples=[Sha256Digest.EXAMPLES[0]],
        json_schema_extra={"slot_uri": "seeker:roleDigest"},
    )
    git_commit: GitCommit | None = Field(
        default=None,
        title="git_commit",
        description="The repository commit the generation ran from, when known.",
        examples=[GitCommit.EXAMPLES[0]],
        json_schema_extra={"slot_uri": "seeker:gitCommit"},
    )
    generated_at: datetime = Field(
        title="generated_at",
        description="When the generation started.",
        examples=["2026-11-04T23:00:00-05:00"],
        json_schema_extra={"slot_uri": "seeker:generatedAt"},
    )
    ideas: tuple[Idea, ...] = Field(
        default=(),
        title="ideas",
        description="The ideas produced, in draw position order.",
        json_schema_extra={"slot_uri": "seeker:ideas"},
    )
    failures: tuple[GenerationFailure, ...] = Field(
        default=(),
        title="failures",
        description="Draws that produced no valid idea, in position order.",
        json_schema_extra={"slot_uri": "seeker:failures"},
    )
    usage: Usage = Field(
        title="usage",
        description="Tokens consumed by the model calls this record accounts for.",
        json_schema_extra={"slot_uri": "seeker:usage"},
    )
    estimated_cost_usd: float = Field(
        title="estimated_cost_usd",
        ge=0,
        description=(
            "The total usage priced with the configured price table. It is an "
            "estimate, because prices change and are kept as data."
        ),
        examples=[0.21],
        json_schema_extra={"slot_uri": "seeker:estimatedCostUsd"},
    )
    mutation: MutationOrigin | None = Field(
        default=None,
        title="mutation",
        description=(
            "The debate run this generation was bred from, when it is a mutated generation. Absent "
            "for generations drawn from a batch."
        ),
        json_schema_extra={"slot_uri": "seeker:mutation"},
    )
    stop_reason: StopReason | None = Field(
        default=None,
        title="stop_reason",
        description=(
            'Why the run or mutation last stopped early or finished; absent while it is running, '
            'and on a generation that finished.'
        ),
        examples=["budget"],
        json_schema_extra={"slot_uri": "seeker:stopReason"},
    )
    check_role_digest: Sha256Digest | None = Field(
        default=None,
        title="check_role_digest",
        description=(
            "SHA-256 of the machinist's role file, pinned beside the generator's or mutator's. Absent on "
            "generations made before machines were required."
        ),
        examples=[Sha256Digest.EXAMPLES[0]],
        json_schema_extra={"slot_uri": "seeker:checkRoleDigest"},
    )
    retired_parents: tuple[int, ...] = Field(
        default=(),
        title="retired_parents",
        description=(
            "Positions, in the parent debate run, of survivors not carried because they have no machine. "
            "Their children are still made."
        ),
        examples=[[13, 14, 4]],
        json_schema_extra={"slot_uri": "seeker:retiredParents"},
    )
    fresh_origin: FreshOrigin | None = Field(
        default=None,
        exclude_if=lambda value: value is None,
        title="fresh_origin",
        description=(
            "The generator role that wrote a mutated generation's fresh ideas. Absent when the "
            "generation has none."
        ),
        json_schema_extra={"slot_uri": "seeker:freshOrigin"},
    )

    @model_validator(mode="after")
    def _consistent(self) -> Generation:
        positions = [record.position for record in (*self.ideas, *self.failures)]
        if len(positions) != len(set(positions)):
            raise PydanticCustomError("duplicate_position", "a position has more than one idea or failure")
        if any(p > self.draw_batch.size for p in positions):
            raise PydanticCustomError(
                "position_out_of_batch", "a position exceeds the batch size {size}", {"size": self.draw_batch.size}
            )
        if [i.position for i in self.ideas] != sorted(i.position for i in self.ideas) or [
            f.position for f in self.failures
        ] != sorted(f.position for f in self.failures):
            raise PydanticCustomError("unordered", "ideas and failures must be in position order")
        if self.usage != Usage.total(tuple(r.usage for r in (*self.ideas, *self.failures))):
            raise PydanticCustomError("usage_total", "usage must equal the sum of the ideas' and failures' usage")
        if any(position < 1 for position in self.retired_parents):
            raise PydanticCustomError("retired_parents", "retired parent positions are 1-based")
        if self.retired_parents and self.mutation is None:
            raise PydanticCustomError("retired_parents", "only a mutated generation retires parents")
        mutated = self.mutation is not None
        if self.fresh_origin is not None and not mutated:
            raise PydanticCustomError("fresh_origin", "only a mutated generation has fresh ideas")
        if not mutated and any(idea.lineage is not None for idea in self.ideas):
            raise PydanticCustomError("lineage", "ideas of a drawn generation carry no lineage")
        if mutated and self.fresh_origin is None and any(idea.lineage is None for idea in self.ideas):
            raise PydanticCustomError(
                "lineage", "an idea without a lineage in a mutated generation must be a fresh idea"
            )
        if any(idea.founder is not None and idea.lineage is None for idea in self.ideas):
            raise PydanticCustomError("founder", "a founder records no founder of its own")
        return self

    @property
    def round(self) -> int:
        """1 for a generation drawn from a batch; a mutated generation's recorded round."""
        return self.mutation.round if self.mutation is not None else 1

    def family_of(self, idea: Idea) -> Founder:
        """The founder of ``idea``'s family: its recorded founder, or the idea itself when it has
        none. An inherited idea recorded before families has no founder and counts as its own
        family here; mutation traces such ideas before breeding from them."""
        return idea.founder or Founder(founder_round=self.round, founder_position=idea.position)

    @property
    def covered_positions(self) -> frozenset[int]:
        return frozenset(record.position for record in (*self.ideas, *self.failures))

    @property
    def remaining_positions(self) -> tuple[int, ...]:
        """Positions with neither an idea nor a failure yet."""
        return tuple(d.position for d in self.draw_batch.draws if d.position not in self.covered_positions)

    @property
    def charged_checks(self) -> tuple[MachineCheck, ...]:
        """The machine checks this generation paid for: every recorded check except a carried parent's."""
        records = (*(i for i in self.ideas if not i.is_carried), *self.failures)
        return tuple(r.machine_check for r in records if r.machine_check is not None)

    def idea_at(self, position: int) -> Idea | None:
        return next((idea for idea in self.ideas if idea.position == position), None)
