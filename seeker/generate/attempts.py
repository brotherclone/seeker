"""One draw's way to an Idea: draft, local checks, machinist, and the one retry.

The generator and the mutator both make ideas this way; only their prompts and
roles differ. At most two calls of the drafting role are made per draw. The
machinist's usage is added to the idea's or failure's, and the recorded check
accounts for every machinist call made for the draw, so the two models can be
priced apart."""

from __future__ import annotations

from pydantic import ConfigDict, Field

from seeker.generate.draft import DraftProblem, IdeaDraft
from seeker.generate.machinist import MachineCandidate, Machinist, MachinistFailed
from seeker.generate.role_file import LoadedRole
from seeker.models import LanguageModel, ModelCallFailed, ModelRequest, RetryContext
from seeker.ontology import Draw, GenerationFailure, Idea, MachineCheck, MachineFinding, Reading, SeekerModel, Usage

MAX_ATTEMPTS = 2
GROW_THE_MACHINE = (
    "Answer again with one corrected idea as the JSON object. Change the machine or the idea so that no "
    "finding still holds: a machine that reskins its source must add a dimension of states or let an input "
    "choose transitions the source runs in a fixed order."
)


class RejectedDraft(SeekerModel):
    """A draft the machinist rejected during this run, kept for the command's summary."""

    model_config = ConfigDict(title="RejectedDraft")

    position: int = Field(ge=1, description="The draw's position.")
    statement: str = Field(description="The rejected draft's statement.")
    findings: tuple[MachineFinding, ...] = Field(description="Why the machinist rejected it.")


class DraftAttempts:
    """Drafts one idea per draw with a role, checks it locally and with the machinist,
    and retries once. Remembers every machinist rejection for the summary."""

    def __init__(self, role: LoadedRole, model: LanguageModel, machinist: Machinist, reading: Reading) -> None:
        self.role = role
        self.model = model
        self.machinist = machinist
        self.reading = reading
        self.output = IdeaDraft.output_spec()
        self.rejected: list[RejectedDraft] = []

    def one(self, position: int, draw: Draw, system: str, prompt: str) -> Idea | GenerationFailure:
        drafted = Usage.zero()
        checked = Usage.zero()
        last_check: MachineCheck | None = None
        retry: RetryContext | None = None
        reason = ""
        for _attempt in range(MAX_ATTEMPTS):
            try:
                reply = self.model.reply(self._request(system, prompt, retry))
            except ModelCallFailed as exc:
                return self._failure(position, f"model call failed: {exc}", drafted, checked, last_check)
            drafted = drafted + reply.usage
            draft, problems = IdeaDraft.parse(reply.output_json)
            if draft is not None:
                problems = draft.problems_for(draw)
            if problems:
                reason = "invalid after retry: " + "; ".join(str(problem) for problem in problems)
                retry = RetryContext(previous_output=reply.output_json, feedback=DraftProblem.feedback(problems))
                continue
            try:
                check = self.machinist.check(self._candidate(draft), draw, self.reading)
            except MachinistFailed as failed:
                checked = checked + failed.usage
                return self._failure(position, failed.reason, drafted, checked, last_check)
            checked = checked + check.usage
            if check.machine_passed:
                return draft.to_idea(position, drafted + checked, check.model_copy(update={"usage": checked}))
            last_check = check
            self.rejected.append(RejectedDraft(position=position, statement=draft.statement, findings=check.machine_findings))
            reason = "machine rejected after retry: " + "; ".join(str(f) for f in check.machine_findings)
            retry = RetryContext(
                previous_output=reply.output_json, feedback=f"{check.feedback()}\n{GROW_THE_MACHINE}"
            )
        return self._failure(position, reason, drafted, checked, last_check)

    def _request(self, system: str, prompt: str, retry: RetryContext | None) -> ModelRequest:
        return ModelRequest(
            model=self.role.role.model,
            system=system,
            prompt=prompt,
            output=self.output,
            max_tokens=self.role.role.max_output_tokens,
            effort=self.role.role.effort,
            retry=retry,
        )

    @staticmethod
    def _candidate(draft: IdeaDraft) -> MachineCandidate:
        return MachineCandidate(
            statement=draft.statement,
            subject=draft.subject,
            behavior=draft.behavior,
            rationale=draft.rationale,
            card_readings=draft.card_readings,
            machine=draft.machine.machine(),
        )

    @staticmethod
    def _failure(
        position: int, reason: str, drafted: Usage, checked: Usage, last_check: MachineCheck | None
    ) -> GenerationFailure:
        kept = last_check.model_copy(update={"usage": checked}) if last_check is not None else None
        return GenerationFailure(position=position, reason=reason, usage=drafted + checked, machine_check=kept)
