"""Machines and machinist answers shared by the generation, mutation and debate tests."""

from __future__ import annotations

import json
from pathlib import Path

from seeker.config import SeekerConfig
from seeker.generate import LoadedRole
from seeker.generate.machinist import Machinist
from seeker.models import LanguageModel, ModelCallFailed, ModelReply, ModelRequest
from seeker.ontology import DeckSet, StateMachine, Usage

ROOT = Path(__file__).resolve().parent.parent
MACHINIST_PATH = ROOT / "prompts" / "machinist.yaml"
CHECK_CALL = Usage(input_tokens=400, output_tokens=60, cache_read_tokens=0, cache_write_tokens=0)


def machine_body() -> dict:
    """A small well-formed machine: a drum whose sensor picks the strip while rotation steps the frame."""
    return {
        "substrate": "a stepper-driven drum with an RP2040 moving the slit",
        "states": [
            {"state_name": "strip_a_frame_1", "meaning": "strip A, frame 1 under the slit"},
            {"state_name": "strip_a_frame_2", "meaning": "strip A, frame 2 under the slit"},
            {"state_name": "strip_b_frame_1", "meaning": "strip B, frame 1 under the slit"},
            {"state_name": "strip_b_frame_2", "meaning": "strip B, frame 2 under the slit"},
        ],
        "initial_state": "strip_a_frame_1",
        "inputs": [
            {"signal_name": "rotation", "meaning": "the drum turning one frame"},
            {"signal_name": "distance", "meaning": "a dancer's distance, from an ultrasonic sensor"},
        ],
        "outputs": [{"signal_name": "frame", "meaning": "the frame lit under the slit"}],
        "transitions": [
            {"from_state": "strip_a_frame_1", "on_input": "rotation", "to_state": "strip_a_frame_2", "emits": ["frame"]},
            {"from_state": "strip_a_frame_2", "on_input": "rotation", "to_state": "strip_a_frame_1", "emits": ["frame"]},
            {"from_state": "strip_b_frame_1", "on_input": "rotation", "to_state": "strip_b_frame_2", "emits": ["frame"]},
            {"from_state": "strip_b_frame_2", "on_input": "rotation", "to_state": "strip_b_frame_1", "emits": ["frame"]},
            {"from_state": "strip_a_frame_1", "on_input": "distance", "to_state": "strip_b_frame_1", "emits": ["frame"]},
            {"from_state": "strip_b_frame_1", "on_input": "distance", "to_state": "strip_a_frame_1", "emits": ["frame"]},
        ],
    }


def machine() -> StateMachine:
    return StateMachine.model_validate(machine_body())


def check_reply(*findings: tuple[str, str], usage: Usage = CHECK_CALL) -> ModelReply:
    """A machinist answer: passed when no findings are given, else rejected with them."""
    body = {
        "machine_passed": not findings,
        "machine_findings": [{"fault": fault, "finding": text} for fault, text in findings],
    }
    return ModelReply(output_json=json.dumps(body), usage=usage)


def contradictory_reply() -> ModelReply:
    return ModelReply(
        output_json=json.dumps({"machine_passed": True, "machine_findings": [{"fault": "trivial", "finding": "A switch."}]}),
        usage=CHECK_CALL,
    )


class MachinistModel(LanguageModel):
    """Answers machinist requests: scripted replies first, then a pass for every request after.
    Records every request so tests can read what the machinist saw."""

    def __init__(self, replies: tuple[ModelReply | ModelCallFailed, ...] = ()) -> None:
        self._replies = list(replies)
        self.requests: list[ModelRequest] = []

    def reply(self, request: ModelRequest) -> ModelReply:
        self.requests.append(request)
        if self._replies:
            scripted = self._replies.pop(0)
            if isinstance(scripted, ModelCallFailed):
                raise scripted
            return scripted
        return check_reply()


def machinist_role() -> LoadedRole:
    return LoadedRole.load(MACHINIST_PATH)


def machinist(deck_set: DeckSet, config: SeekerConfig, model: LanguageModel | None = None) -> Machinist:
    return Machinist(machinist_role(), model or MachinistModel(), deck_set, config.prices)
