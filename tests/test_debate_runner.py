"""Debate runs: incremental records, resume checks and the budget stop (debate-ideas task 6.6)."""

import json
import shutil
from datetime import date
from pathlib import Path

import pytest
import yaml

from seeker.config import SeekerConfig
from seeker.debate import DebateRoles
from seeker.debate.debater import Debater
from seeker.debate.meter import CostMeter, RunCost
from seeker.debate.record import DebateFile, DebateResumeMismatch
from seeker.debate.runner import DebateRunner, GenerationInput
from seeker.models import ModelReply, ScriptedModel, SearchResult
from seeker.ontology import Reading, RoleName, StopReason, Usage
from seeker.works.catalog import WorkNotes
from vault_fixtures import repo_decks

ROOT = Path(__file__).resolve().parent.parent
GENERATION = ROOT / "generations" / "2026-11-04-round-1-literal.yaml"
PRICES = SeekerConfig.load(ROOT / "seeker.yaml").prices
ROLES_PROMPTS = ROOT / "prompts"
CALL = Usage(input_tokens=10_000, output_tokens=1_000, cache_read_tokens=0, cache_write_tokens=0)
SEARCHED = CALL.model_copy(update={"web_search_requests": 1})


def critique(failure: str, **extra: object) -> str:
    return json.dumps({"target": "behavior", "target_card": "", "severity": "serious", "failure": failure,
                       "argument": "Specific reasons.", **extra})


NOTHING = critique("Searches across NIME, itch.io and Bandcamp turned up only distant cousins of this exact pairing.",
                   severity="minor", citations=[], none_found=True)
SKEPTIC = critique("Fabricating the custom enclosure needs a laser cutter and four weekends of fitting work.")
TASTE = critique("It lands as a museum interactive that people press once, smile at, and walk past.")
DEFENSE = json.dumps({
    "replies": [{"answers": r, "move": "rebut", "argument": "No."} for r in ("prosecutor", "skeptic", "taste_critic")],
    "outcome": "defended", "statement": "", "subject": "", "behavior": "", "rationale": "",
})


def one_round() -> tuple[ModelReply, ...]:
    return (
        ModelReply(output_json=NOTHING, usage=SEARCHED, search_results=(SearchResult(url="https://x.org"),)),
        ModelReply(output_json=SKEPTIC, usage=CALL),
        ModelReply(output_json=TASTE, usage=CALL),
        ModelReply(output_json=DEFENSE, usage=CALL),
    )


def runner(model: ScriptedModel, vault: Path, budget: float = 5.0, prompts: Path = ROOT / "prompts") -> DebateRunner:
    roles = DebateRoles.load(prompts, PRICES)
    works = WorkNotes(folder=vault, deck_set=repo_decks())
    from tests.machine_fixtures import machinist

    config = SeekerConfig.load(ROOT / "seeker.yaml")
    debater = Debater(
        roles, model, repo_decks(), works, Reading.LITERAL, date(2026, 11, 12), machinist(repo_decks(), config)
    )
    return DebateRunner(roles, debater, CostMeter(PRICES, budget))


def source(ideas: int = 12) -> GenerationInput:
    full = GenerationInput.read(GENERATION, ROOT)
    trimmed = full.generation.model_copy(update={"ideas": full.generation.ideas[:ideas]})
    return full.model_copy(update={"generation": trimmed})


def test_full_debate_stage(tmp_path: Path) -> None:
    model = ScriptedModel(one_round() * 12)
    sink = DebateFile(tmp_path / "run.yaml")
    run = runner(model, tmp_path / "vault").debate_all(source(), seed=7, sink=sink).run
    assert [d.position for d in run.debates] == list(range(1, 13))
    assert run.generation_path == "generations/2026-11-04-round-1-literal.yaml"
    assert len(run.role_digests) == 5 and run.digest_of(RoleName.GENERATOR) is None
    assert sink.read() == run
    assert run.usage.web_search_requests == 12 and run.usage.input_tokens == 12 * 4 * 10_000


def test_mixed_model_cost_adds_up(tmp_path: Path) -> None:
    run = runner(ScriptedModel(one_round()), tmp_path).debate_all(source(1), seed=7).run
    run_one = run
    sonnet, haiku, opus = (PRICES.price_for(m) for m in ("claude-sonnet-5-5", "claude-haiku-5-5", "claude-opus-5-5"))
    expected = sonnet.cost(CALL) + 0.01 + haiku.cost(CALL) + sonnet.cost(CALL) + opus.cost(CALL)
    assert RunCost.of(run_one).usd(PRICES) == pytest.approx(expected)
    assert run.estimated_cost_usd == pytest.approx(expected)


def test_resume_after_interruption(tmp_path: Path) -> None:
    sink = DebateFile(tmp_path / "run.yaml")
    first = runner(ScriptedModel(one_round() * 5), tmp_path / "vault", budget=5.0)
    with pytest.raises(Exception):
        first.debate_all(source(), seed=7, sink=sink)
    partial = sink.read()
    assert [d.position for d in partial.debates] == [1, 2, 3, 4, 5]
    model = ScriptedModel(one_round() * 7)
    done = runner(model, tmp_path / "vault").debate_all(source(), seed=7, sink=sink, record=partial).run
    assert [d.position for d in done.debates] == list(range(1, 13)) and model.remaining == 0


def test_changed_role_file_is_refused_by_name(tmp_path: Path) -> None:
    sink = DebateFile(tmp_path / "run.yaml")
    runner(ScriptedModel(one_round()), tmp_path / "vault").debate_all(source(1), seed=7, sink=sink)
    prompts = tmp_path / "prompts"
    shutil.copytree(ROOT / "prompts", prompts)
    (prompts / "skeptic.yaml").write_text((prompts / "skeptic.yaml").read_text() + "# tweak\n")
    with pytest.raises(DebateResumeMismatch, match="skeptic role digest"):
        runner(ScriptedModel(()), tmp_path / "vault", prompts=prompts).debate_all(source(), seed=7, record=sink.read())


def test_changed_seed_is_refused(tmp_path: Path) -> None:
    record = runner(ScriptedModel(one_round()), tmp_path).debate_all(source(1), seed=7).run
    with pytest.raises(DebateResumeMismatch, match="tournament seed"):
        runner(ScriptedModel(()), tmp_path).debate_all(source(1), seed=8, record=record)


def test_budget_stop_then_resume_with_more(tmp_path: Path) -> None:
    one = runner(ScriptedModel(one_round()), tmp_path / "probe").debate_all(source(1), seed=7).run.estimated_cost_usd
    sink = DebateFile(tmp_path / "run.yaml")
    budget = one * 6.5
    model = ScriptedModel(one_round() * 12)
    stopped = runner(model, tmp_path / "vault", budget=budget).debate_all(source(), seed=7, sink=sink).run
    assert stopped.stop_reason is StopReason.BUDGET and len(stopped.debates) == 7
    assert stopped.estimated_cost_usd >= budget and sink.read().stop_reason is StopReason.BUDGET
    resumed = runner(model, tmp_path / "vault", budget=100).debate_all(source(), seed=7, sink=sink, record=sink.read()).run
    assert len(resumed.debates) == 12 and resumed.stop_reason is None and resumed.budget_usd == 100


def test_catalog_change_does_not_block_resume(tmp_path: Path) -> None:
    sink = DebateFile(tmp_path / "run.yaml")
    runner(ScriptedModel(one_round()), tmp_path / "vault").debate_all(source(1), seed=7, sink=sink)
    from vault_fixtures import work_note

    work_note(tmp_path / "vault", "new work")
    record = sink.read()
    resumed = runner(ScriptedModel(one_round()), tmp_path / "vault").debate_all(source(2), seed=7, record=record).run
    assert resumed.catalog_digest == record.catalog_digest


# --- mutate-ideas 5.1: carried debates ----------------------------------------------


def test_carried_debates_are_copied_not_debated(tmp_path: Path) -> None:
    from seeker.debate.carried import CarriedDebates
    from seeker.debate.meter import RunCost
    from seeker.ontology import DebateRun
    from tests.mutation_fixtures import ROUND_ONE_RUN, mutated_generation

    path = mutated_generation(tmp_path / "round-2.yaml")
    mutated = GenerationInput.read(path, ROOT)
    carried = CarriedDebates.for_generation(mutated.generation, ROOT)
    assert sorted(carried.positions) == [13, 14, 15]
    model = ScriptedModel(one_round() * 12)
    run = runner(model, tmp_path / "vault").debate_all(mutated, 7, carried=carried).run
    assert len(model.requests) == 48 and model.remaining == 0
    machined = tmp_path / "machined" / ROUND_ONE_RUN.name
    parent = DebateRun.model_validate(yaml.safe_load(machined.read_text()))
    for position, parent_position in ((13, 10), (14, 6), (15, 3)):
        copy = run.debate_at(position)
        assert copy.carried_from == parent_position
        original = parent.debate_at(parent_position)
        assert copy.model_dump(exclude={"position", "carried_from"}) == original.model_dump(
            exclude={"position", "carried_from"}
        )
    children = run.model_copy(update={"debates": tuple(d for d in run.debates if d.carried_from is None)})
    assert run.usage == RunCost.of(children).usage


def test_tampered_parent_run_is_refused(tmp_path: Path) -> None:

    from seeker.debate.carried import CarriedDebates, ParentRunChanged
    from tests.mutation_fixtures import ROUND_ONE_RUN, machined_run, mutated_generation

    copy = machined_run(tmp_path / ROUND_ONE_RUN.name)
    mutated = GenerationInput.read(mutated_generation(tmp_path / "round-2.yaml", copy, tmp_path), tmp_path)
    copy.write_text(copy.read_text() + "\n# edited\n")
    with pytest.raises(ParentRunChanged, match=ROUND_ONE_RUN.name):
        CarriedDebates.for_generation(mutated.generation, tmp_path)


def test_drawn_generation_carries_nothing() -> None:
    from seeker.debate.carried import CarriedDebates

    assert CarriedDebates.for_generation(source().generation, ROOT).debates == ()


def test_relative_parent_path_cannot_escape_the_root(tmp_path: Path) -> None:
    from seeker.debate.carried import CarriedDebates, ParentRunOutsideRoot
    from seeker.ontology import MutationOrigin

    root = tmp_path / "repo"
    root.mkdir()
    (tmp_path / "secret.yaml").write_text("x: 1\n")
    escaping = MutationOrigin(parent_run_path="../secret.yaml", parent_run_digest="0" * 64, mutation_seed=7, round=2)
    with pytest.raises(ParentRunOutsideRoot, match=r"\.\./secret\.yaml"):
        CarriedDebates.parent_path(escaping, root)
    inside = escaping.model_copy(update={"parent_run_path": "debates/run.yaml"})
    assert CarriedDebates.parent_path(inside, root) == (root / "debates" / "run.yaml").resolve()
    absolute = escaping.model_copy(update={"parent_run_path": str(tmp_path / "secret.yaml")})
    assert CarriedDebates.parent_path(absolute, root) == tmp_path / "secret.yaml"


def test_escaping_parent_path_is_refused_before_reading(tmp_path: Path) -> None:
    from seeker.debate.carried import CarriedDebates, ParentRunOutsideRoot
    from tests.mutation_fixtures import mutated_generation

    generation = GenerationInput.read(mutated_generation(tmp_path / "round-2.yaml"), ROOT).generation
    origin = generation.mutation.model_copy(update={"parent_run_path": "../../etc/passwd"})
    tampered = generation.model_copy(update={"mutation": origin})
    with pytest.raises(ParentRunOutsideRoot):
        CarriedDebates.for_generation(tampered, ROOT)


# --- recheck-carried-prior-art: carried debates with unchecked prior art ----------------


def _carried(tmp_path: Path, report=None, recheck: bool = True):
    from seeker.debate.carried import CarriedDebates
    from tests.mutation_fixtures import (
        ROUND_ONE_RUN,
        machined_run,
        mutated_generation,
        searched_parent_run,
    )

    (tmp_path / "debates").mkdir(exist_ok=True)
    parent = tmp_path / "debates" / ROUND_ONE_RUN.name
    if report is None:
        machined_run(parent)
    else:
        searched_parent_run(parent, report)
    mutated = GenerationInput.read(mutated_generation(tmp_path / "round-2.yaml", parent, tmp_path), tmp_path)
    return mutated, CarriedDebates.for_generation(mutated.generation, tmp_path, recheck_prior_art=recheck)


def test_unrecorded_parent_search_is_debated_again(tmp_path: Path) -> None:
    # The round-1 record predates search outcomes, like round 2's Kriegsspiel requiem.
    _, carried = _carried(tmp_path)
    assert carried.debates == () and carried.rechecked == (13, 14, 15)


def test_without_recheck_unrecorded_parent_is_still_copied(tmp_path: Path) -> None:
    _, carried = _carried(tmp_path, recheck=False)
    assert sorted(carried.positions) == [13, 14, 15] and carried.rechecked == ()


def test_parent_search_with_results_is_copied(tmp_path: Path) -> None:
    from seeker.ontology import SearchReport

    _, carried = _carried(tmp_path, SearchReport(results_returned=9))
    assert sorted(carried.positions) == [13, 14, 15] and carried.rechecked == ()


def test_parent_search_that_failed_is_debated_again(tmp_path: Path) -> None:
    from seeker.ontology import SearchReport
    from tests.mutation_fixtures import LIMIT

    _, carried = _carried(tmp_path, SearchReport(results_returned=9, search_errors=(LIMIT,)))
    assert carried.debates == () and carried.rechecked == (13, 14, 15)


def test_none_found_from_empty_search_is_unchecked(tmp_path: Path) -> None:
    from seeker.ontology import SearchReport
    from tests.mutation_fixtures import searched_parent_run

    parent = DebateFile(searched_parent_run(tmp_path / "run.yaml", SearchReport(results_returned=0))).read()
    for debate in parent.debates:
        prosecution = debate.critique_by(RoleName.PROSECUTOR)
        assert debate.prior_art_unchecked is prosecution.none_found


def test_rechecked_idea_is_debated_and_charged(tmp_path: Path) -> None:
    from seeker.ontology import SearchReport

    report = SearchReport(results_returned=9)
    mutated, carried = _carried(tmp_path, report)
    # Make only parent 10 (carried to position 13) unchecked.
    stale = carried.model_copy(
        update={"debates": tuple(d for d in carried.debates if d.position != 13), "rechecked": (13,)}
    )
    model = ScriptedModel(one_round() * 13)
    run = runner(model, tmp_path / "vault").debate_all(mutated, 7, carried=stale).run
    assert len(model.requests) == 52 and model.remaining == 0
    fresh = run.debate_at(13)
    assert fresh.carried_from is None
    assert fresh.critique_by(RoleName.PROSECUTOR).search.results_returned == 1
    assert run.debate_at(14).carried_from == 6 and run.debate_at(15).carried_from == 3
    own = run.model_copy(update={"debates": tuple(d for d in run.debates if d.carried_from is None)})
    assert run.usage == RunCost.of(own).usage
