"""Every viewer fixture is schema-valid output of the real exporter (round-viewer 7.1)."""

import json
from pathlib import Path

import pytest

from tests.test_view_cli import validator
from tests.view_fixtures import CASES, export_all

EXPECTED_ROUNDS = {
    "real": [1, 2, 3, 4],
    "withdrawn": [1, 2, 3, 4],
    "role-failure": [1, 2, 3, 4],
    "stopped-at-cap": [1, 2, 3, 4],
    "running": [1, 2, 3, 4, 5],
    "review-pending": [1, 2, 3],
    "twenty-rounds": list(range(1, 21)),
}


@pytest.fixture(scope="module")
def fixtures(tmp_path_factory: pytest.TempPathFactory) -> Path:
    into = tmp_path_factory.mktemp("fixtures")
    export_all(into, tmp_path_factory.mktemp("records"))
    return into


def test_every_case_is_exported(fixtures: Path) -> None:
    assert sorted(p.name for p in fixtures.iterdir()) == sorted(case.name for case in CASES)
    for name, rounds in EXPECTED_ROUNDS.items():
        index = json.loads((fixtures / name / "lineage.json").read_text())
        assert index["round_numbers"] == rounds
        assert sorted(int(p.stem) for p in (fixtures / name / "rounds").iterdir()) == rounds


def test_every_fixture_file_validates(fixtures: Path) -> None:
    lineage, rounds = validator("LineageExport"), validator("RoundExport")
    for case in fixtures.iterdir():
        lineage.validate(json.loads((case / "lineage.json").read_text()))
        for path in (case / "rounds").iterdir():
            rounds.validate(json.loads(path.read_text()))


def idea(fixtures: Path, case: str, n: int, position: int) -> dict:
    found = json.loads((fixtures / case / "rounds" / f"{n}.json").read_text())
    return next(i for i in found["round_ideas"] if i["position"] == position)


def test_each_case_shows_its_state(fixtures: Path) -> None:
    def round_file(case: str, n: int) -> dict:
        return json.loads((fixtures / case / "rounds" / f"{n}.json").read_text())

    def index(case: str) -> dict:
        return json.loads((fixtures / case / "lineage.json").read_text())

    gave_up = idea(fixtures, "withdrawn", 4, 1)
    assert gave_up["idea_debate"]["defense"]["outcome"] == "withdrawn" and not gave_up["ratings"]
    assert "survivor_rank" not in gave_up
    assert idea(fixtures, "role-failure", 4, 14)["missing_roles"] == ["taste_critic"]
    stopped = round_file("stopped-at-cap", 4)
    assert stopped["round_status"] == "stopped_at_cap" and stopped["comparisons"] and not stopped["survivors"]
    assert round_file("running", 5)["round_status"] == "running"
    assert index("review-pending")["schedule_snapshot"]["review_pending"] is True
    marks = [(r["review_point"], r["signed_off"]) for r in map(lambda n: round_file("twenty-rounds", n), (18, 20))]
    assert marks == [(True, True), (False, False)]
