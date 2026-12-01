"""The machinist role: reading one idea's machine and passing it or naming its faults.

The generator, the mutator and the advocate's revisions all go through the same
check. A ``Machinist`` holds its own model client, so a test can script its answers
apart from the role whose drafts it checks."""

from __future__ import annotations

from pydantic import ConfigDict, Field, ValidationError

from seeker.config import PriceTable
from seeker.generate.draft import StrictSchema
from seeker.generate.errors import UnpricedModel
from seeker.generate.prompt import DrawPrompt, SystemPrompt
from seeker.generate.role_file import LoadedRole
from seeker.models import LanguageModel, ModelCallFailed, ModelRequest, OutputSpec, RetryContext
from seeker.ontology import (
    CardReading,
    DeckSet,
    Draw,
    MachineCheck,
    MachineFinding,
    Reading,
    RoleName,
    SeekerModel,
    StateMachine,
    Usage,
)

MACHINIST_ANSWER_INVALID = "machinist answer invalid"
MAX_ATTEMPTS = 2


class MachinistRoleError(Exception):
    """The machinist's role file can't be used for checks."""


class MachinistFailed(Exception):
    """No usable check came back: the call failed, or both answers contradicted
    themselves. Carries the machinist usage spent on the way."""

    def __init__(self, reason: str, usage: Usage) -> None:
        super().__init__(reason)
        self.reason = reason
        self.usage = usage


class MachinistAnswer(SeekerModel):
    """The machinist's answer as the model submits it; model and usage are added locally."""

    model_config = ConfigDict(title="MachinistAnswer")

    machine_passed: bool = Field(description="True exactly when you found no fault.")
    machine_findings: tuple[MachineFinding, ...] = Field(
        description="One finding per fault, each a fault and one sentence about this machine. Empty when it passed."
    )

    @classmethod
    def output_spec(cls) -> OutputSpec:
        return OutputSpec(name="machine_check", json_schema_text=StrictSchema(cls.model_json_schema()).json())


class MachineCandidate(SeekerModel):
    """What the machinist reads: an idea's statement, parts and card readings, and its machine."""

    model_config = ConfigDict(title="MachineCandidate")

    statement: str = Field(description="The idea as one sentence.")
    subject: str = Field(description="X: the thing being made.")
    behavior: str = Field(description="Y: what it does.")
    rationale: str = Field(description="Z: why it works or matters.")
    card_readings: tuple[CardReading, ...] = Field(description="How each card was read.")
    machine: StateMachine = Field(description="The machine to check.")


class CheckPrompt:
    """The draw's cards with their notes, then the idea and its machine."""

    def __init__(self, candidate: MachineCandidate, draw: Draw, deck_set: DeckSet) -> None:
        self.candidate = candidate
        self.draw = draw
        self.deck_set = deck_set

    def render(self) -> str:
        idea = self.candidate
        lines = DrawPrompt(self.draw, self.deck_set).card_lines()
        lines += [
            "",
            f"Idea: {idea.statement}",
            f"X (subject): {idea.subject}",
            f"Y (behavior): {idea.behavior}",
            f"Z (rationale): {idea.rationale}",
            "Card readings:",
            *(f"- {r.card}: {r.interpretation}" for r in idea.card_readings),
            "",
            "Machine:",
            idea.machine.describe(),
            "",
            "Check this machine and answer with the JSON object only.",
        ]
        return "\n".join(lines)


class Machinist:
    """The machinist role with its client, priced and ready to check machines."""

    def __init__(self, role: LoadedRole, model: LanguageModel, deck_set: DeckSet, prices: PriceTable) -> None:
        if role.role.role_name is not RoleName.MACHINIST:
            raise MachinistRoleError(f"{role.path}: role_name is {role.role.role_name.value}, not machinist")
        if prices.price_for(role.role.model) is None:
            raise UnpricedModel(role.role.model)
        self.role = role
        self.model = model
        self.deck_set = deck_set
        self.output = MachinistAnswer.output_spec()

    @property
    def digest(self) -> str:
        return self.role.digest

    def check_independent_of(self, drafting: LoadedRole) -> None:
        """The machinist must not be the drafting role again: it may share a model or a persona, not both."""
        same_model = self.role.role.model == drafting.role.model
        same_persona = " ".join(self.role.role.persona.split()) == " ".join(drafting.role.persona.split())
        if same_model and same_persona:
            raise MachinistRoleError(
                f"{self.role.path}: the machinist shares both its model and its persona with "
                f"{drafting.role.role_name.value}; change one"
            )

    def system(self, reading: Reading) -> str:
        return SystemPrompt(self.role.role, reading).render()

    def check(self, candidate: MachineCandidate, draw: Draw, reading: Reading) -> MachineCheck:
        """One check, retried once if the answer contradicts itself or doesn't parse.

        The check's usage is that of every machinist call it took."""
        prompt = CheckPrompt(candidate, draw, self.deck_set).render()
        system = self.system(reading)
        spent = Usage.zero()
        retry: RetryContext | None = None
        for _attempt in range(MAX_ATTEMPTS):
            request = ModelRequest(
                model=self.role.role.model,
                system=system,
                prompt=prompt,
                output=self.output,
                max_tokens=self.role.role.max_output_tokens,
                effort=self.role.role.effort,
                retry=retry,
            )
            try:
                reply = self.model.reply(request)
            except ModelCallFailed as exc:
                raise MachinistFailed(f"machinist call failed: {exc}", spent) from exc
            spent = spent + reply.usage
            try:
                answer = MachinistAnswer.model_validate_json(reply.output_json)
                return MachineCheck(
                    machine_passed=answer.machine_passed,
                    machine_findings=answer.machine_findings,
                    model=self.role.role.model,
                    usage=spent,
                )
            except ValidationError as error:
                feedback = "; ".join(detail["msg"] for detail in error.errors())
                retry = RetryContext(
                    previous_output=reply.output_json,
                    feedback=(
                        f"That answer was rejected: {feedback}. machine_passed must be true exactly when "
                        "machine_findings is empty. Answer again with the JSON object."
                    ),
                )
        raise MachinistFailed(MACHINIST_ANSWER_INVALID, spent)
