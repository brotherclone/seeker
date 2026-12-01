"""The machine ontology: StateMachine's local rules, MachineCheck, and the new enum
values (require-idea-machine 2.1-2.3)."""

from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from seeker.ontology import (
    CritiqueTarget,
    DebateRun,
    Generation,
    MachineCheck,
    MachineDraft,
    MachineFault,
    MachineName,
    RoleName,
    StateMachine,
    Usage,
)

ROOT = Path(__file__).resolve().parent.parent
USAGE = Usage(input_tokens=900, output_tokens=200, cache_read_tokens=0, cache_write_tokens=0)


def wavetable_zoetrope() -> dict:
    """The design's worked case: rotation steps the frame, distance picks the strip."""
    states = [{"state_name": f"s{strip}_f{frame}", "meaning": f"strip {strip}, frame {frame}"} for strip in (1, 2) for frame in (1, 2)]
    transitions = []
    for strip in (1, 2):
        for frame in (1, 2):
            here = f"s{strip}_f{frame}"
            transitions.append({"from_state": here, "on_input": "rotation", "to_state": f"s{strip}_f{3 - frame}", "emits": ["frame"]})
            transitions.append({"from_state": here, "on_input": "distance", "to_state": f"s{3 - strip}_f{frame}", "emits": ["frame"]})
    return {
        "substrate": "a stepper-driven drum with an RP2040 moving the slit",
        "states": states,
        "initial_state": "s1_f1",
        "inputs": [
            {"signal_name": "rotation", "meaning": "the drum turning one frame"},
            {"signal_name": "distance", "meaning": "a dancer's distance, from an ultrasonic sensor"},
        ],
        "outputs": [{"signal_name": "frame", "meaning": "the frame lit under the slit"}],
        "transitions": transitions,
    }


def draft(**changes: object) -> MachineDraft:
    return MachineDraft.model_validate({**wavetable_zoetrope(), **changes})


def messages(machine: MachineDraft) -> str:
    return "\n".join(f"{p.part}: {p.message}" for p in machine.problems())


# -- schema values ---------------------------------------------------------------------


def test_role_names_cover_every_role() -> None:
    assert [r.value for r in RoleName] == [
        "generator", "prosecutor", "skeptic", "taste_critic", "advocate", "judge", "mutator", "machinist"
    ]


def test_machine_fault_values() -> None:
    assert [f.value for f in MachineFault] == [
        "incoherent", "not_load_bearing", "trivial", "human_executed", "reskin", "artifact_as_subject"
    ]
    assert all(f.description for f in MachineFault)


def test_critique_target_has_machine() -> None:
    assert CritiqueTarget("machine") is CritiqueTarget.MACHINE


def test_machine_names_are_snake_case() -> None:
    assert MachineName("strip_2") == "strip_2"
    for bad in ("Strip", "2strip", "strip-2", "s" * 41):
        with pytest.raises(ValueError):
            StateMachine.model_validate({**wavetable_zoetrope(), "initial_state": bad})


# -- older records -----------------------------------------------------------------------


def test_older_generation_loads_without_machines() -> None:
    record = Generation.model_validate(yaml.safe_load((ROOT / "generations/2026-11-04-round-1-literal.yaml").read_text()))
    assert record.ideas and all(i.machine is None and i.machine_check is None for i in record.ideas)
    assert record.check_role_digest is None and record.retired_parents == ()


def test_revisions_without_machines_still_load() -> None:
    run = DebateRun.model_validate(yaml.safe_load((ROOT / "debates/2026-11-24-round-4-literal.yaml").read_text()))
    revisions = [d.defense.revision for d in run.debates if d.defense.revision is not None]
    assert revisions and all(r.machine is None for r in revisions)


# -- local rules (design decision 2) ------------------------------------------------------


def test_a_well_formed_machine_has_no_problems() -> None:
    assert draft().problems() == ()
    machine = draft().machine()
    assert isinstance(machine, StateMachine) and machine.problems() == ()


def test_unreachable_state() -> None:
    machine = wavetable_zoetrope()
    machine["states"].append({"state_name": "fade", "meaning": "the lamp dimming"})
    assert "unreachable from s1_f1: fade" in messages(MachineDraft.model_validate(machine))


def test_undeclared_output() -> None:
    machine = wavetable_zoetrope()
    machine["transitions"][0]["emits"] = ["strobe"]
    assert "outputs that are not declared: strobe" in messages(MachineDraft.model_validate(machine))


def test_non_deterministic_pair() -> None:
    machine = wavetable_zoetrope()
    machine["transitions"].append({"from_state": "s1_f1", "on_input": "rotation", "to_state": "s2_f2", "emits": []})
    text = messages(MachineDraft.model_validate(machine))
    assert "2 transitions leave s1_f1 on rotation" in text and "model chance as an input" in text


def test_every_problem_at_once() -> None:
    """One state, an undeclared input and an unused output, all in one report."""
    machine = draft(
        states=[{"state_name": "idle", "meaning": "waiting"}],
        initial_state="idle",
        inputs=[{"signal_name": "knock", "meaning": "a knock on the case"}],
        outputs=[
            {"signal_name": "chime", "meaning": "a chime"},
            {"signal_name": "lamp", "meaning": "a lamp"},
        ],
        transitions=[{"from_state": "idle", "on_input": "tap", "to_state": "idle", "emits": ["chime"]}],
    )
    text = messages(machine)
    assert "states: must have 2 to 16, but has 1" in text
    assert "inputs that are not declared: tap" in text
    assert "outputs: are never emitted: lamp" in text


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        ({"initial_state": "nowhere"}, "nowhere is not one of the declared states"),
        ({"substrate": "  "}, "substrate: must say what runs the transitions"),
        ({"inputs": [{"signal_name": "rotation", "meaning": "turning"}, {"signal_name": "distance", "meaning": "a"}, {"signal_name": "clap", "meaning": "a clap"}]}, "never fire a transition: clap"),
        ({"outputs": [{"signal_name": "frame", "meaning": "lit"}, {"signal_name": "frame", "meaning": "again"}]}, "repeated: frame"),
    ],
)
def test_each_local_rule(change: dict, expected: str) -> None:
    assert expected in messages(draft(**change))


def test_the_ontology_machine_enforces_its_sizes() -> None:
    with pytest.raises(ValidationError):
        StateMachine.model_validate({**wavetable_zoetrope(), "states": [{"state_name": "only", "meaning": "one"}]})


def test_describe_lists_transitions_and_meanings() -> None:
    text = draft().machine().describe()
    assert "Substrate: a stepper-driven drum" in text
    assert "s1_f1 --distance--> s2_f1 / frame" in text
    assert "distance: a dancer's distance" in text


# -- MachineCheck (2.3) --------------------------------------------------------------------


def test_a_passed_check_has_no_findings() -> None:
    check = MachineCheck(machine_passed=True, model="claude-sonnet-5-5", usage=USAGE)
    assert check.machine_findings == ()


@pytest.mark.parametrize(
    "answer",
    [
        {"machine_passed": True, "machine_findings": [{"fault": "trivial", "finding": "It is a switch."}]},
        {"machine_passed": False, "machine_findings": []},
    ],
)
def test_a_contradictory_check_is_rejected(answer: dict) -> None:
    with pytest.raises(ValidationError, match="passes exactly when it has no findings"):
        MachineCheck.model_validate({**answer, "model": "claude-sonnet-5-5", "usage": USAGE})


def test_rejecting_check_feedback_names_each_fault() -> None:
    check = MachineCheck(
        machine_passed=False,
        machine_findings=[
            {"fault": "reskin", "finding": "The ring counter is unchanged."},
            {"fault": "human_executed", "finding": "Sidesmen crank it."},
        ],
        model="claude-sonnet-5-5",
        usage=USAGE,
    )
    assert "- reskin: The ring counter is unchanged." in check.feedback()
    assert "- human_executed: Sidesmen crank it." in check.feedback()
