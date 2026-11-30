"""Record sets for the round viewer's fixtures, each exported by the real exporter (round-viewer 7.1).

Every case starts from copies of the committed literal rounds 1-4 and changes only what it
is about. ``python -m tests.view_fixtures <folder>`` exports every case into ``<folder>/<case>/``;
``make view-fixtures`` runs it into ``viewer/fixtures``.

The cases:
- ``real``: rounds 1-4 as recorded, with the round-3 sign-off and one scheduled trigger;
- ``withdrawn``: round-4 position 1 withdrawn, so it has a debate but no ratings;
- ``role-failure``: round-4 position 14's taste critic gave no valid critique;
- ``stopped-at-cap``: round 4's debate stopped at the cap partway through its tournament;
- ``running``: round 5 mutated from round 4, not yet debated;
- ``review-pending``: round 3 waits for its sign-off and nothing newer exists;
- ``twenty-rounds``: round 4 copied forward to round 20, signed off at every review point."""

from __future__ import annotations

import hashlib
import sys
import tempfile
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

import yaml

from seeker.config import SeekerConfig
from seeker.ontology import (
    DebateRun,
    DefenseOutcome,
    Generation,
    Lineage,
    MutationOrigin,
    ReviewSignOff,
    RoleName,
    ScheduledRun,
    StopReason,
)
from seeker.schedule.log import RunLog
from seeker.view.exporter import ExportWritten, LineageExporter
from tests.schedule_fixtures import ROOT, workspace

NOW = datetime(2026, 11, 27, 9, 0, tzinfo=UTC)
ROUND_3 = "debates/2026-11-23-round-3-literal.yaml"
ROUND_4 = "debates/2026-11-24-round-4-literal.yaml"
ROUND_4_GENERATION = "generations/2026-11-24-round-4-literal.yaml"
SURVIVORS_3_TO_4 = {3: 14, 13: 13, 4: 15}  # round 3's survivors and the round-4 survivor at each rank


def read_yaml(path: Path) -> object:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def write_yaml(path: Path, model: Generation | DebateRun | ReviewSignOff) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(model.model_dump(mode="json", exclude_none=True), sort_keys=False))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class FixtureCase:
    """One record set, built in a throwaway folder and exported."""

    def __init__(self, name: str, build: Callable[[Path], SeekerConfig]) -> None:
        self.name = name
        self.build = build

    def export(self, scratch: Path, into: Path) -> ExportWritten:
        config = self.build(scratch / self.name)
        config = config.model_copy(update={"paths": config.paths.model_copy(update={"views": into / self.name})})
        return LineageExporter(config).export(now=NOW)


# -- shared steps ----------------------------------------------------------------------------


def lineage(folder: Path, rounds: int = 4) -> SeekerConfig:
    return SeekerConfig.load(workspace(folder, rounds=rounds))


def sign_off(config: SeekerConfig, label: str, signed_at: datetime, note: str | None = None) -> None:
    signed = ReviewSignOff(
        reviewed_run_path=label,
        reviewed_run_digest=digest(config.root / label),
        signed_at=signed_at,
        review_note=note,
    )
    write_yaml(config.paths.reviews / f"{Path(label).stem}.yaml", signed)


def triggered(config: SeekerConfig, started: datetime, cost: float, outcome: str = "advanced") -> None:
    RunLog(config.paths.runs).write(
        ScheduledRun(
            started_at=started, ended_at=started + timedelta(minutes=41), schedule_outcome=outcome,
            budget_usd=5.0, estimated_cost_usd=cost,
        )
    )


def edit_run(config: SeekerConfig, label: str, change: Callable[[DebateRun], DebateRun]) -> None:
    path = config.root / label
    write_yaml(path, change(DebateRun.model_validate(read_yaml(path))))


def signed_lineage(folder: Path) -> SeekerConfig:
    config = lineage(folder)
    sign_off(config, ROUND_3, datetime(2026, 11, 23, 18, 0, tzinfo=UTC))
    triggered(config, datetime(2026, 11, 24, 2, 0, tzinfo=UTC), 4.64)
    return config


# -- the cases -------------------------------------------------------------------------------


def real(folder: Path) -> SeekerConfig:
    return signed_lineage(folder)


def withdrawn(folder: Path) -> SeekerConfig:
    config = signed_lineage(folder)

    def withdraw(run: DebateRun) -> DebateRun:
        debates = tuple(
            d.model_copy(update={"defense": d.defense.model_copy(update={"outcome": DefenseOutcome.WITHDRAWN, "revision": None})})
            if d.position == 1 else d
            for d in run.debates
        )
        t = run.tournament
        tournament = t.model_copy(
            update={
                "entrants": tuple(p for p in t.entrants if p != 1),
                "ratings": tuple(r for r in t.ratings if r.position != 1),
                "comparisons": tuple(c for c in t.comparisons if 1 not in c.pair),
            }
        )
        return DebateRun.model_validate({**run.model_dump(), "debates": debates, "tournament": tournament})

    edit_run(config, ROUND_4, withdraw)
    return config


def role_failure(folder: Path) -> SeekerConfig:
    config = signed_lineage(folder)

    def fail_taste(run: DebateRun) -> DebateRun:
        debate = run.debate_at(14)
        critique = next(c for c in debate.critiques if c.role_name is RoleName.TASTE_CRITIC)
        kept = tuple(c for c in debate.critiques if c.role_name is not RoleName.TASTE_CRITIC)
        replies = tuple(r for r in debate.defense.replies if r.answers is not RoleName.TASTE_CRITIC)
        changed = debate.model_copy(
            update={"critiques": kept, "defense": debate.defense.model_copy(update={"replies": replies})}
        )
        recorded = DebateRun.model_validate(read_yaml(ROOT / ROUND_3)).debate_failures[0]
        failure = recorded.model_copy(
            update={
                "position": 14,
                "role_name": RoleName.TASTE_CRITIC,
                "model": critique.model,
                "failure_reason": "invalid after retry: argument: must name the work it is measured against",
            }
        )
        return DebateRun.model_validate(
            {
                **run.model_dump(),
                "debates": tuple(changed if d.position == 14 else d for d in run.debates),
                "debate_failures": (*run.debate_failures, failure),
            }
        )

    edit_run(config, ROUND_4, fail_taste)
    return config


def stopped_at_cap(folder: Path) -> SeekerConfig:
    config = signed_lineage(folder)

    def stop(run: DebateRun) -> DebateRun:
        t = run.tournament
        partial = t.model_copy(update={"comparisons": t.comparisons[:48], "survivors": ()})
        return DebateRun.model_validate(
            {**run.model_dump(), "stop_reason": StopReason.BUDGET, "tournament": partial}
        )

    edit_run(config, ROUND_4, stop)
    triggered(config, datetime(2026, 11, 26, 2, 0, tzinfo=UTC), 5.01, outcome="budget")
    return config


def running(folder: Path) -> SeekerConfig:
    config = signed_lineage(folder)
    source = Generation.model_validate(read_yaml(ROOT / ROUND_4_GENERATION))
    origin = MutationOrigin(
        parent_run_path=ROUND_4, parent_run_digest=digest(config.root / ROUND_4), mutation_seed=7, round=5
    )
    child = source.model_copy(update={"mutation": origin, "generated_at": source.generated_at + timedelta(days=2)})
    write_yaml(config.paths.generations / "2026-11-26-round-5-literal.yaml", child)
    return config


def review_pending(folder: Path) -> SeekerConfig:
    config = lineage(folder, rounds=3)
    triggered(config, datetime(2026, 11, 23, 2, 0, tzinfo=UTC), 4.69)
    triggered(config, datetime(2026, 11, 25, 2, 0, tzinfo=UTC), 0.0, outcome="awaiting_review")
    return config


def twenty_rounds(folder: Path) -> SeekerConfig:
    """Round 4's records copied forward as rounds 5 to 20, each mutated from the one before,
    with its lineage remapped onto the copied survivors and every review point signed off."""
    config = signed_lineage(folder)
    generation = Generation.model_validate(read_yaml(ROOT / ROUND_4_GENERATION))
    run = DebateRun.model_validate(read_yaml(ROOT / ROUND_4))
    remap = SURVIVORS_3_TO_4

    def relinked(idea_lineage: Lineage) -> Lineage:
        return idea_lineage.model_copy(update={"parent_position": remap[idea_lineage.parent_position]})

    parent = ROUND_4
    day = datetime(2026, 11, 24, tzinfo=UTC)
    for n in range(5, 21):
        shift = timedelta(days=2 * (n - 4))
        stem = f"{(day + shift):%Y-%m-%d}-round-{n}-literal"
        origin = MutationOrigin(
            parent_run_path=parent, parent_run_digest=digest(config.root / parent), mutation_seed=n, round=n
        )
        ideas = tuple(
            i.model_copy(update={"lineage": relinked(i.lineage)}) if i.lineage is not None else i
            for i in generation.ideas
        )
        child = generation.model_copy(
            update={"mutation": origin, "ideas": ideas, "generated_at": generation.generated_at + shift}
        )
        generation_label = f"generations/{stem}.yaml"
        write_yaml(config.root / generation_label, child)
        debates = tuple(
            d.model_copy(update={"carried_from": remap[d.carried_from]}) if d.carried_from is not None else d
            for d in run.debates
        )
        copied = run.model_copy(
            update={
                "generation_path": generation_label,
                "generation_digest": digest(config.root / generation_label),
                "started_at": run.started_at + shift,
                "debates": debates,
            }
        )
        parent = f"debates/{stem}.yaml"
        write_yaml(config.root / parent, copied)
        if n % config.schedule.review_every == 0:
            sign_off(config, parent, run.started_at + shift + timedelta(hours=12))
        triggered(config, datetime(2026, 11, 24, 2, 0, tzinfo=UTC) + shift, 4.64)
    return config


CASES = (
    FixtureCase("real", real),
    FixtureCase("withdrawn", withdrawn),
    FixtureCase("role-failure", role_failure),
    FixtureCase("stopped-at-cap", stopped_at_cap),
    FixtureCase("running", running),
    FixtureCase("review-pending", review_pending),
    FixtureCase("twenty-rounds", twenty_rounds),
)


def export_all(into: Path, scratch: Path) -> tuple[ExportWritten, ...]:
    into.mkdir(parents=True, exist_ok=True)
    return tuple(case.export(scratch, into) for case in CASES)


def main(argv: list[str]) -> int:
    into = Path(argv[0]) if argv else ROOT / "viewer/fixtures"
    with tempfile.TemporaryDirectory(prefix="seeker-view-fixtures-") as scratch:
        for written in export_all(into.resolve(), Path(scratch)):
            numbers = ", ".join(str(n) for n in written.round_numbers)
            print(f"{written.folder.name}: rounds {numbers}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
