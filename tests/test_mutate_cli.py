"""``seeker-mutate`` end to end with a scripted model (mutate-ideas 7.1)."""

import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from seeker.generate import GenerationFile
from seeker.models import ScriptedModel
from seeker.mutate.cli import MutateCommand
from seeker.mutate.plan import MutationPlan
from seeker.ontology import Generation, MutationKind
from tests.machine_fixtures import MachinistModel
from tests.test_generator import answer

ROOT = Path(__file__).resolve().parent.parent
RUN = ROOT / "debates" / "2026-11-14-round-1-literal.yaml"


@pytest.fixture(autouse=True)
def isolated(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("SEEKER_CONFIG", raising=False)


@pytest.fixture
def config(tmp_path: Path) -> Path:
    """A config rooted in tmp_path that reads the repo's decks, prompts and generations."""
    text = (ROOT / "seeker.yaml").read_text()
    for folder in ("decks", "prompts"):
        text = text.replace(f"{folder}: {folder}", f"{folder}: {ROOT / folder}")
    (tmp_path / "debates").mkdir()
    shutil.copy(RUN, tmp_path / "debates" / RUN.name)
    shutil.copytree(ROOT / "generations", tmp_path / "generations", ignore=shutil.ignore_patterns("scratch"))
    path = tmp_path / "seeker.yaml"
    path.write_text(text)
    return path


def children_script(plan_size: int = 14, start: int = 0) -> ScriptedModel:
    """Replies for the plan's model calls in order: its 12 children, then its 2 fresh ideas."""
    from seeker.config import SeekerConfig
    from seeker.debate.runner import GenerationInput
    from seeker.decks import DeckDirectory
    from seeker.mutate.plan import RunInput

    decks = DeckDirectory(SeekerConfig.load(ROOT / "seeker.yaml").paths.decks).load()
    parent = RunInput.read(RUN, ROOT)
    source = GenerationInput.read(ROOT / parent.run.generation_path, ROOT)
    plan = MutationPlan.build(parent, source, decks, 7, 2, fresh_ideas=2)
    called = (*plan.children, *plan.fresh)
    return ScriptedModel(tuple(answer(e.draw) for e in called[start:plan_size]))


def test_dry_run_needs_no_key(config: Path, tmp_path: Path, capsys) -> None:
    model = ScriptedModel(())
    assert MutateCommand(model, MachinistModel()).run([str(tmp_path / "debates" / RUN.name), "--dry-run", "--config", str(config)]) == 0
    out = capsys.readouterr().out
    assert out.count("=== child ") == 12 and out.count(", no call: ") == 0
    assert out.count("no machine, so not carried") == 3 and "=== machinist system (claude-sonnet-5-5" in out
    assert out.count("=== fresh 1") == 2 and "=== fresh system (" in out
    assert "round 2, 12 children from 3 survivors, 0 carried, 3 retired, 2 fresh" in out and model.requests == []


def test_out_writes_a_mutated_generation(config: Path, tmp_path: Path, capsys) -> None:
    out = tmp_path / "generations" / "round-2.yaml"
    model = children_script()
    assert MutateCommand(model, MachinistModel()).run([str(tmp_path / "debates" / RUN.name), "--out", str(out), "--config", str(config)]) == 0
    record = GenerationFile(out).read()
    assert record.mutation.parent_run_path == f"debates/{RUN.name}" and record.round == 2
    assert MutationKind.CARRIED not in [i.lineage.mutation_kind for i in record.ideas if i.lineage is not None]
    assert record.retired_parents == (10, 6, 3)
    fresh = [i for i in record.ideas if i.lineage is None]
    assert [i.position for i in fresh] == [13, 14] and all(i.founder is None for i in fresh)
    assert record.fresh_origin is not None and record.fresh_origin.role_name.value == "generator"
    children = [i for i in record.ideas if i.lineage is not None]
    assert {(i.founder.founder_round, i.founder.founder_position) for i in children} == {(1, 10), (1, 6), (1, 3)}
    printed = capsys.readouterr().out
    assert "card swap of #10" in printed and "round 2 · 14 ideas" in printed and "fresh" in printed
    assert model.remaining == 0


def test_scratch_lands_in_ignored_folder(config: Path, tmp_path: Path) -> None:
    assert MutateCommand(children_script(), MachinistModel()).run([str(tmp_path / "debates" / RUN.name), "--scratch", "--config", str(config)]) == 0
    (written,) = (tmp_path / "generations" / "scratch").glob("*-round-2-from-*.yaml")
    assert Generation.model_validate(yaml.safe_load(written.read_text())).round == 2
    relative = Path("generations/scratch") / written.name
    result = subprocess.run(["git", "check-ignore", str(relative)], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0


def test_unfinished_run_exits_one(config: Path, tmp_path: Path, capsys) -> None:
    path = tmp_path / "debates" / RUN.name
    raw = yaml.safe_load(path.read_text())
    raw["stop_reason"] = "budget"
    path.write_text(yaml.safe_dump(raw, sort_keys=False))
    model = ScriptedModel(())
    assert MutateCommand(model, MachinistModel()).run([str(path), "--out", str(tmp_path / "r2.yaml"), "--config", str(config)]) == 1
    assert "'budget'" in capsys.readouterr().err and model.requests == []


def test_a_target_is_required(config: Path, tmp_path: Path) -> None:
    with pytest.raises(SystemExit):
        MutateCommand(ScriptedModel(()), MachinistModel()).run([str(tmp_path / "debates" / RUN.name), "--config", str(config)])


def test_missing_claude_fails_before_any_call(config: Path, tmp_path: Path, capsys) -> None:
    status = MutateCommand().run([str(tmp_path / "debates" / RUN.name), "--out", str(tmp_path / "r2.yaml"), "--config", str(config)])
    assert status == 1 and "CLAUDE_BIN" in capsys.readouterr().err


def test_budget_stop_exits_three_and_resumes(config: Path, tmp_path: Path, capsys) -> None:
    out = tmp_path / "generations" / "round-2.yaml"
    run = str(tmp_path / "debates" / RUN.name)
    first = children_script(3)
    status = MutateCommand(first, MachinistModel()).run([run, "--out", str(out), "--budget", "0.007", "--config", str(config)])
    assert status == 3
    printed = capsys.readouterr().out
    assert "not yet made" in printed and "stopped at the $0.01 budget" in printed
    assert GenerationFile(out).read().stop_reason.value == "budget"
    second = children_script(start=3)
    status = MutateCommand(second, MachinistModel()).run([run, "--out", str(out), "--budget", "1", "--config", str(config)])
    assert status == 0 and second.remaining == 0 and len(second.requests) == 11
    assert GenerationFile(out).read().stop_reason is None
