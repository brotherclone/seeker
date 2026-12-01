"""Why a generation or mutation can't start."""

from __future__ import annotations


class GenerationError(Exception):
    """A generation cannot start."""


class UnpricedModel(GenerationError):
    def __init__(self, model: str) -> None:
        super().__init__(f"model {model} has no entry in the price table (seeker.yaml: prices.models)")


class ResumeMismatch(GenerationError):
    def __init__(self, field: str, recorded: str, requested: str) -> None:
        self.field = field
        super().__init__(
            f"cannot resume: the existing record's {field} is {recorded!r} but this run's is {requested!r}; "
            "use a new output path"
        )
