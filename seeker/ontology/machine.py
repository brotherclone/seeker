"""The machine classes from schema/seeker.yaml: ``StateMachine``, ``MachineState``,
``MachineSignal``, ``Transition`` and ``MachineFinding``, and the ``MachineFault``
enum. ``MachineCheck`` lives with ``Usage`` in ``generation``.

``MachineDraft`` is a machine as a model writes it, before the size limits hold.
Its ``problems`` reports every local rule a machine breaks at once, so the model
can fix them all in its one retry."""

from __future__ import annotations

from collections import Counter
from typing import ClassVar

from pydantic import ConfigDict, Field

from seeker.ontology.base import DescribedStrEnum, SeekerModel
from seeker.ontology.types import MachineName


class MachineFault(DescribedStrEnum):
    """What the machinist found wrong with an idea's machine. A machine with
    any fault fails its check."""

    INCOHERENT = "incoherent", "The transitions do not do what the states, inputs and outputs say."
    NOT_LOAD_BEARING = (
        "not_load_bearing",
        "The idea's behavior does not come from the machine, so removing the machine leaves the idea unchanged.",
    )
    TRIVIAL = "trivial", "The machine is a single switch or a fixed sequence that no input changes."
    HUMAN_EXECUTED = (
        "human_executed",
        "A person carries out the transitions by following rules. People may supply inputs, but a mechanical, "
        "electrical or software machine must run the transitions.",
    )
    RESKIN = (
        "reskin",
        "The machine is a source mechanism's own state machine, usually a card's, with only its meanings renamed.",
    )
    ARTIFACT_AS_SUBJECT = (
        "artifact_as_subject",
        "The idea's subject is a historical-artifact card itself, rebuilt, re-staged, screened or performed.",
    )


_MEANING = (
    "What a state is in the piece, where an input comes from, or what an output drives."
)


class MachineState(SeekerModel):
    """One state of an idea's machine, with what it means in the piece."""

    model_config = ConfigDict(title="MachineState", json_schema_extra={"class_uri": "seeker:MachineState"})

    state_name: MachineName = Field(
        title="state_name",
        description="The state's name, unique among the machine's states.",
        examples=["strip_2_frame_5"],
        json_schema_extra={"slot_uri": "seeker:stateName"},
    )
    meaning: str = Field(
        title="meaning",
        min_length=1,
        description=_MEANING,
        examples=["the fifth frame of the second strip is under the slit"],
        json_schema_extra={"slot_uri": "seeker:meaning"},
    )


class MachineSignal(SeekerModel):
    """One input or output of an idea's machine: its name, and where it comes
    from (a sensor, a performer, a clock, a die) or what it drives."""

    model_config = ConfigDict(title="MachineSignal", json_schema_extra={"class_uri": "seeker:MachineSignal"})

    signal_name: MachineName = Field(
        title="signal_name",
        description="The signal's name, unique among the machine's inputs and outputs.",
        examples=["distance"],
        json_schema_extra={"slot_uri": "seeker:signalName"},
    )
    meaning: str = Field(
        title="meaning",
        min_length=1,
        description=_MEANING,
        examples=["a dancer's distance from the drum, read by an ultrasonic sensor"],
        json_schema_extra={"slot_uri": "seeker:meaning"},
    )


class Transition(SeekerModel):
    """One move of an idea's machine: from a state, on an input, to a state,
    with the outputs it emits."""

    model_config = ConfigDict(title="Transition", json_schema_extra={"class_uri": "seeker:Transition"})

    from_state: MachineName = Field(
        title="from_state",
        description="The state the transition leaves.",
        examples=["idle"],
        json_schema_extra={"slot_uri": "seeker:fromState"},
    )
    on_input: MachineName = Field(
        title="on_input",
        description="The input that fires the transition.",
        examples=["rotation"],
        json_schema_extra={"slot_uri": "seeker:onInput"},
    )
    to_state: MachineName = Field(
        title="to_state",
        description="The state the transition enters.",
        examples=["frame_2"],
        json_schema_extra={"slot_uri": "seeker:toState"},
    )
    emits: tuple[MachineName, ...] = Field(
        default=(),
        title="emits",
        description="The outputs the transition emits, possibly none.",
        examples=[["frame_flash"]],
        json_schema_extra={"slot_uri": "seeker:emits"},
    )

    @property
    def line(self) -> str:
        """``from --input--> to`` with any emitted outputs, as the report shows it."""
        emitted = f" / {', '.join(self.emits)}" if self.emits else ""
        return f"{self.from_state} --{self.on_input}--> {self.to_state}{emitted}"


class MachineFinding(SeekerModel):
    """One fault the machinist found in a machine, in one sentence."""

    model_config = ConfigDict(title="MachineFinding", json_schema_extra={"class_uri": "seeker:MachineFinding"})

    fault: MachineFault = Field(
        title="fault",
        description="Which fault the finding names.",
        examples=["reskin"],
        json_schema_extra={"slot_uri": "seeker:fault"},
    )
    finding: str = Field(
        title="finding",
        min_length=1,
        description="The fault in this machine, in one sentence.",
        examples=["The drum is still a ring counter of memorial frames; only the drawing changed."],
        json_schema_extra={"slot_uri": "seeker:finding"},
    )

    def __str__(self) -> str:
        return f"{self.fault.value}: {self.finding}"


class MachineProblem(SeekerModel):
    """One local rule a machine breaks, phrased so the model can fix it."""

    model_config = ConfigDict(title="MachineProblem")

    part: str = Field(description="Which part of the machine is wrong, such as states or transitions.")
    message: str = Field(description="What is wrong and how to fix it.")


class MachineDraft(SeekerModel):
    """A machine as a model writes it: the StateMachine's slots without its size
    limits, so a machine with too few states still parses and every problem with
    it can be reported in one answer."""

    model_config = ConfigDict(title="MachineDraft")

    STATE_LIMITS: ClassVar[tuple[int, int]] = (2, 16)
    INPUT_LIMITS: ClassVar[tuple[int, int]] = (1, 12)
    OUTPUT_LIMITS: ClassVar[tuple[int, int]] = (1, 12)
    TRANSITION_LIMITS: ClassVar[tuple[int, int]] = (1, 48)

    substrate: str = Field(
        description=(
            "What runs the transitions: a mechanical, electrical or software machine, "
            "never a person following rules."
        )
    )
    states: tuple[MachineState, ...] = Field(description="The machine's states, 2 to 16.")
    initial_state: str = Field(description="The state the machine starts in; one of its states.")
    inputs: tuple[MachineSignal, ...] = Field(
        description="What moves the machine, 1 to 12, each saying where it comes from (a sensor, a performer, a clock, a die)."
    )
    outputs: tuple[MachineSignal, ...] = Field(description="What the machine drives, 1 to 12, each saying what it drives.")
    transitions: tuple[Transition, ...] = Field(
        description="The machine's moves, at most one per state and input, at most 48."
    )

    @classmethod
    def empty(cls) -> MachineDraft:
        """No machine: what a defense that does not revise sends."""
        return cls(substrate="", states=(), initial_state="", inputs=(), outputs=(), transitions=())

    @property
    def is_empty(self) -> bool:
        return not (self.substrate or self.states or self.initial_state or self.inputs or self.outputs or self.transitions)

    def problems(self) -> tuple[MachineProblem, ...]:
        """Every local rule the machine breaks (design decision 2), all at once."""
        found: list[MachineProblem] = []
        found += self._size_problems()
        found += self._name_problems()
        found += self._reference_problems()
        found += self._graph_problems()
        return tuple(found)

    def machine(self) -> StateMachine:
        """The checked machine; call only when ``problems`` is empty."""
        return StateMachine.model_validate(self.model_dump())

    # -- rules -------------------------------------------------------------------

    def _size_problems(self) -> list[MachineProblem]:
        found: list[MachineProblem] = []
        if not self.substrate.strip():
            found.append(MachineProblem(part="substrate", message="must say what runs the transitions"))
        for part, items, (low, high) in (
            ("states", self.states, self.STATE_LIMITS),
            ("inputs", self.inputs, self.INPUT_LIMITS),
            ("outputs", self.outputs, self.OUTPUT_LIMITS),
            ("transitions", self.transitions, self.TRANSITION_LIMITS),
        ):
            if not low <= len(items) <= high:
                found.append(MachineProblem(part=part, message=f"must have {low} to {high}, but has {len(items)}"))
        return found

    def _name_problems(self) -> list[MachineProblem]:
        found: list[MachineProblem] = []
        for part, names in (
            ("states", [s.state_name for s in self.states]),
            ("inputs and outputs", [s.signal_name for s in (*self.inputs, *self.outputs)]),
        ):
            repeated = sorted(name for name, count in Counter(names).items() if count > 1)
            if repeated:
                found.append(MachineProblem(part=part, message=f"names must be unique; repeated: {', '.join(repeated)}"))
        return found

    def _reference_problems(self) -> list[MachineProblem]:
        found: list[MachineProblem] = []
        states, inputs, outputs = self._state_names, self._input_names, self._output_names
        if self.initial_state not in states:
            found.append(
                MachineProblem(part="initial_state", message=f"{self.initial_state} is not one of the declared states")
            )
        undeclared = {
            "states": sorted({n for t in self.transitions for n in (t.from_state, t.to_state)} - states),
            "inputs": sorted({t.on_input for t in self.transitions} - inputs),
            "outputs": sorted({n for t in self.transitions for n in t.emits} - outputs),
        }
        for kind, names in undeclared.items():
            if names:
                found.append(
                    MachineProblem(
                        part="transitions", message=f"use {kind} that are not declared: {', '.join(names)}"
                    )
                )
        unused_inputs = sorted(inputs - {t.on_input for t in self.transitions})
        if unused_inputs:
            found.append(
                MachineProblem(part="inputs", message=f"never fire a transition: {', '.join(unused_inputs)}")
            )
        unused_outputs = sorted(outputs - {n for t in self.transitions for n in t.emits})
        if unused_outputs:
            found.append(
                MachineProblem(part="outputs", message=f"are never emitted: {', '.join(unused_outputs)}")
            )
        return found

    def _graph_problems(self) -> list[MachineProblem]:
        found: list[MachineProblem] = []
        pairs = Counter((t.from_state, t.on_input) for t in self.transitions)
        for (state, signal), count in sorted(pairs.items()):
            if count > 1:
                found.append(
                    MachineProblem(
                        part="transitions",
                        message=(
                            f"{count} transitions leave {state} on {signal}; keep one per state and input, "
                            "and model chance as an input (a die roll, a noise sample)"
                        ),
                    )
                )
        if self.initial_state in self._state_names:
            unreachable = sorted(self._state_names - self._reachable())
            if unreachable:
                found.append(
                    MachineProblem(
                        part="states",
                        message=f"unreachable from {self.initial_state}: {', '.join(unreachable)}",
                    )
                )
        return found

    def _reachable(self) -> frozenset[str]:
        seen = {self.initial_state}
        frontier = [self.initial_state]
        while frontier:
            state = frontier.pop()
            for transition in self.transitions:
                if transition.from_state == state and transition.to_state not in seen:
                    seen.add(transition.to_state)
                    frontier.append(transition.to_state)
        return frozenset(seen)

    @property
    def _state_names(self) -> frozenset[str]:
        return frozenset(s.state_name for s in self.states)

    @property
    def _input_names(self) -> frozenset[str]:
        return frozenset(s.signal_name for s in self.inputs)

    @property
    def _output_names(self) -> frozenset[str]:
        return frozenset(s.signal_name for s in self.outputs)


class StateMachine(SeekerModel):
    """What an idea computes: the substrate that runs it, its states, the
    inputs that move it and the outputs it drives. A primitive machine
    counts; a person following rules does not."""

    model_config = ConfigDict(title="StateMachine", json_schema_extra={"class_uri": "seeker:StateMachine"})

    substrate: str = Field(
        title="substrate",
        min_length=1,
        description="What carries out the machine's transitions, mechanical, electrical or software.",
        examples=["an RP2040 reading a capacitive strip"],
        json_schema_extra={"slot_uri": "seeker:substrate"},
    )
    states: tuple[MachineState, ...] = Field(
        title="states",
        min_length=2,
        max_length=16,
        description="The machine's states, 2 to 16.",
        json_schema_extra={"slot_uri": "seeker:states"},
    )
    initial_state: MachineName = Field(
        title="initial_state",
        description="The state the machine starts in; one of its states.",
        examples=["idle"],
        json_schema_extra={"slot_uri": "seeker:initialState"},
    )
    inputs: tuple[MachineSignal, ...] = Field(
        title="inputs",
        min_length=1,
        max_length=12,
        description="What moves the machine, 1 to 12, each saying where it comes from.",
        json_schema_extra={"slot_uri": "seeker:inputs"},
    )
    outputs: tuple[MachineSignal, ...] = Field(
        title="outputs",
        min_length=1,
        max_length=12,
        description="What the machine drives, 1 to 12, each saying what it drives.",
        json_schema_extra={"slot_uri": "seeker:outputs"},
    )
    transitions: tuple[Transition, ...] = Field(
        title="transitions",
        min_length=1,
        max_length=48,
        description="The machine's moves, at most one per state and input, at most 48.",
        json_schema_extra={"slot_uri": "seeker:transitions"},
    )

    def problems(self) -> tuple[MachineProblem, ...]:
        """Every local rule the machine breaks; empty for a well-formed machine."""
        return MachineDraft.model_validate(self.model_dump()).problems()

    def describe(self) -> str:
        """The machine as prompts and the report show it: substrate, transition lines, then meanings."""
        lines = [f"Substrate: {self.substrate}", f"Initial state: {self.initial_state}", "Transitions:"]
        lines += [f"  {t.line}" for t in self.transitions]
        lines.append("States:")
        lines += [f"  {s.state_name}: {s.meaning}" for s in self.states]
        lines.append("Inputs:")
        lines += [f"  {s.signal_name}: {s.meaning}" for s in self.inputs]
        lines.append("Outputs:")
        lines += [f"  {s.signal_name}: {s.meaning}" for s in self.outputs]
        return "\n".join(lines)
