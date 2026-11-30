"""``seeker-view export`` writes the round viewer's JSON (round-viewer 5.2)."""

import hashlib
import json
import shutil
from pathlib import Path

import jsonschema
import pytest

from seeker.view.cli import ViewCommand
from tests.schedule_fixtures import ROOT, workspace

SCHEMA = json.loads((ROOT / "schema/generated/seeker.schema.json").read_text())
RECORD_FOLDERS = ("generations", "debates", "reports", "reviews", "runs")


def validator(definition: str) -> jsonschema.protocols.Validator:
    """Validates against one definition alone; the root schema's own properties are the deck set's."""
    schema = {"$schema": SCHEMA["$schema"], "$defs": SCHEMA["$defs"], "$ref": f"#/$defs/{definition}"}
    cls = jsonschema.validators.validator_for(schema)
    return cls(schema, format_checker=cls.FORMAT_CHECKER)


def export(config: Path) -> int:
    return ViewCommand().run(["--config", str(config), "export"])


def snapshot(root: Path, folders: tuple[str, ...]) -> dict[str, str]:
    """Every file under ``folders``, by path, with its digest."""
    return {
        str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
        for folder in folders
        for path in sorted((root / folder).rglob("*"))
        if path.is_file()
    }


@pytest.fixture
def config(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.delenv("SEEKER_SCHEDULE_WORKSPACE", raising=False)
    path = workspace(tmp_path / "main", rounds=4)
    (tmp_path / "main/reviews").mkdir()
    shutil.copy(ROOT / "reviews/2026-11-23-round-3-literal.yaml", tmp_path / "main/reviews")
    return path


def test_four_rounds_written_and_each_validates(config: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert export(config) == 0
    views = config.parent / "views"
    assert sorted(p.name for p in (views / "rounds").iterdir()) == ["1.json", "2.json", "3.json", "4.json"]
    lineage = json.loads((views / "lineage.json").read_text())
    validator("LineageExport").validate(lineage)
    assert lineage["round_numbers"] == [1, 2, 3, 4]
    rounds = validator("RoundExport")
    for path in (views / "rounds").iterdir():
        rounds.validate(json.loads(path.read_text()))
    out = capsys.readouterr().out
    assert "rounds 1, 2, 3, 4" in out and str(views) in out


def test_two_runs_give_byte_identical_round_files(config: Path) -> None:
    views = config.parent / "views"
    assert export(config) == 0
    first = snapshot(views, ("rounds",))
    first_index = json.loads((views / "lineage.json").read_text())
    assert export(config) == 0
    assert snapshot(views, ("rounds",)) == first
    second_index = json.loads((views / "lineage.json").read_text())
    assert {k: v for k, v in first_index.items() if k != "exported_at"} == {
        k: v for k, v in second_index.items() if k != "exported_at"
    }


def test_records_are_untouched(config: Path) -> None:
    root = config.parent
    before = snapshot(root, RECORD_FOLDERS)
    assert export(config) == 0
    assert snapshot(root, RECORD_FOLDERS) == before
    assert sorted(p.name for p in root.iterdir() if p.name.startswith(".views")) == []


def test_stale_round_files_are_removed(config: Path) -> None:
    views = config.parent / "views"
    assert export(config) == 0
    (views / "rounds/9.json").write_text("{}")
    assert export(config) == 0
    assert not (views / "rounds/9.json").exists()


def test_a_corrupt_debate_run_fails_and_keeps_the_previous_export(
    config: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    views = config.parent / "views"
    assert export(config) == 0
    before = snapshot(views, ("rounds",)) | {"lineage.json": hashlib.sha256((views / "lineage.json").read_bytes()).hexdigest()}
    corrupt = config.parent / "debates/2026-11-23-round-3-literal.yaml"
    corrupt.write_text(corrupt.read_text().replace("stop_reason: finished", "stop_reason: exploded"))
    capsys.readouterr()
    assert export(config) == 1
    err = capsys.readouterr().err
    assert "2026-11-23-round-3-literal.yaml" in err and "validation error" in err
    after = snapshot(views, ("rounds",)) | {"lineage.json": hashlib.sha256((views / "lineage.json").read_bytes()).hexdigest()}
    assert after == before


def test_a_configured_workspace_is_read_and_written(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SEEKER_SCHEDULE_WORKSPACE", raising=False)
    main = workspace(tmp_path / "main", rounds=2)
    scheduled = workspace(tmp_path / "scheduled", rounds=4)
    (main.parent / ".env").write_text(f"SEEKER_SCHEDULE_WORKSPACE={scheduled.parent}\n")
    assert export(main) == 0
    assert not (main.parent / "views").exists()
    written = json.loads((scheduled.parent / "views/lineage.json").read_text())
    assert written["round_numbers"] == [1, 2, 3, 4]
