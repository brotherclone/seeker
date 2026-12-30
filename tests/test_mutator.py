"""The mutator end to end against ScriptedModel: children, carried parents, failures, resume."""

import shutil
from pathlib import Path

import pytest

from seeker.config import SeekerConfig
from seeker.debate.runner import GenerationInput
from seeker.decks import DeckDirectory
from seeker.generate import GenerationFile, LoadedRole, ResumeMismatch
from seeker.models import ScriptedModel
from seeker.mutate.mutator import IdeaMutator
from seeker.mutate.plan import MutationPlan, RunInput
from seeker.ontology import DeckSet, Generation, MutationKind, Reading, RoleName, StopReason, Usage
from tests.machine_fixtures import CHECK_CALL, MachinistModel, check_reply, machinist, machinist_role
from tests.mutation_fixtures import machined_run
from tests.test_generator import CALL, answer

ROOT = Path(__file__).resolve().parent.parent
ROUND_ONE = ROOT / "debates" / "2026-11-14-round-1-literal.yaml"
ROUND_FOUR = ROOT / "debates" / "2026-11-24-round-4-literal.yaml"


@pytest.fixture(scope="module")
def machined(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Round 1 with machines on every survivor, so its parents are carried."""
    return machined_run(tmp_path_factory.mktemp("machined") / ROUND_ONE.name)


@pytest.fixture(scope="module")
def config() -> SeekerConfig:
    return SeekerConfig.load(ROOT / "seeker.yaml")


@pytest.fixture(scope="module")
def decks(config: SeekerConfig) -> DeckSet:
    return DeckDirectory(config.paths.decks).load()


@pytest.fixture(scope="module")
def role() -> LoadedRole:
    return LoadedRole.load(ROOT / "prompts" / "mutator.yaml")


def make_plan(decks: DeckSet, run_path: Path, root: Path = ROOT) -> MutationPlan:
    parent = RunInput.read(run_path, root)
    source = GenerationInput.read(ROOT / parent.run.generation_path, ROOT)
    return MutationPlan.build(parent, source, decks, 7, 2, root=ROOT)


def replies(plan: MutationPlan, positions: range | tuple[int, ...] | None = None) -> tuple:
    wanted = set(positions) if positions is not None else {e.position for e in plan.children}
    return tuple(
        answer(e.draw, statement=f"A child {e.position} that hums because paper is a speaker.")
        for e in plan.children
        if e.position in wanted
    )


def mutator(
    role: LoadedRole,
    model: ScriptedModel,
    decks: DeckSet,
    config: SeekerConfig,
    budget_usd: float | None = None,
    checks: MachinistModel | None = None,
) -> IdeaMutator:
    return IdeaMutator(role, model, decks, config.prices, machinist(decks, config, checks), budget_usd=budget_usd)


def test_default_plan_makes_twelve_calls(role, decks, config, machined) -> None:
    plan = make_plan(decks, machined)
    model = ScriptedModel(replies(plan))
    record = mutator(role, model, decks, config).mutate(plan, Reading.LITERAL)
    assert len(model.requests) == 12 and model.remaining == 0
    assert record.role_name is RoleName.MUTATOR
    assert record.mutation == plan.origin and record.round == 2
    assert [i.position for i in record.ideas] == list(range(1, 16))
    assert record.usage == Usage.total((CALL + CHECK_CALL,) * 12)
    assert record.check_role_digest == machinist_role().digest and record.retired_parents == ()
    assert record.estimated_cost_usd > 0
    assert Generation.model_validate(record.model_dump(mode="json")) == record


def test_carried_ideas_equal_their_parents(role, decks, config, machined) -> None:
    plan = make_plan(decks, machined)
    record = mutator(role, ScriptedModel(replies(plan)), decks, config).mutate(plan, Reading.LITERAL)
    for entry in plan.carried:
        idea = record.idea_at(entry.position)
        assert idea.lineage.mutation_kind is MutationKind.CARRIED
        assert idea.lineage.parent_position == entry.parent.position
        same = idea.model_dump(exclude={"position", "lineage", "usage", "founder"})
        assert same == entry.parent.idea.model_dump(exclude={"position", "lineage", "usage", "founder"})
        assert idea.founder == entry.parent.founder
        assert idea.usage == Usage.zero()


def test_second_reworking_is_shown_the_first(role, decks, config, machined) -> None:
    plan = make_plan(decks, machined)
    model = ScriptedModel(replies(plan))
    mutator(role, model, decks, config).mutate(plan, Reading.LITERAL)
    assert "Already taken" not in model.requests[0].prompt
    assert "A child 1 that hums" in model.requests[1].prompt


def test_reading_the_replaced_card_is_retried_then_failed(role, decks, config, machined) -> None:
    plan = make_plan(decks, machined)
    swap = plan.entry_at(3)
    wrong = answer(swap.parent.draw)  # reads the replaced card instead of its replacement
    rest = replies(plan, tuple(p for p in range(1, 13) if p != 3))
    model = ScriptedModel((*rest[:2], wrong, wrong, *rest[2:]))
    record = mutator(role, model, decks, config).mutate(plan, Reading.LITERAL)
    assert model.requests[3].retry is not None
    failure = next(f for f in record.failures if f.position == 3)
    assert "card_readings" in failure.reason
    assert record.idea_at(3) is None and len(record.ideas) == 14


def test_resume_after_five_children(role, decks, config, machined, tmp_path: Path) -> None:
    plan = make_plan(decks, machined)
    sink = GenerationFile(tmp_path / "round-2.yaml")
    first = ScriptedModel(replies(plan, range(1, 6)))
    with pytest.raises(Exception, match="no scripted reply"):
        mutator(role, first, decks, config).mutate(plan, Reading.LITERAL, sink=sink)
    assert [i.position for i in sink.read().ideas] == [1, 2, 3, 4, 5]
    second = ScriptedModel(replies(plan, range(6, 13)))
    record = mutator(role, second, decks, config).mutate(plan, Reading.LITERAL, record=sink.read(), sink=sink)
    assert len(second.requests) == 7
    assert "A child 5 that hums" in second.requests[0].prompt  # position 6 is 6's second reworking
    assert len(record.ideas) == 15


def test_changed_parent_run_is_refused(role, decks, config, machined, tmp_path: Path) -> None:
    plan = make_plan(decks, machined)
    record = mutator(role, ScriptedModel(replies(plan)), decks, config).mutate(plan, Reading.LITERAL)
    copy = tmp_path / ROUND_ONE.name
    shutil.copy(machined, copy)
    copy.write_text(copy.read_text() + "\n# edited\n")
    changed = make_plan(decks, copy, tmp_path)
    with pytest.raises(ResumeMismatch, match="parent run digest"):
        mutator(role, ScriptedModel(()), decks, config).mutate(changed, Reading.LITERAL, record=record)


def test_changed_decks_are_refused(role, decks, config, machined) -> None:
    plan = make_plan(decks, machined)
    record = mutator(role, ScriptedModel(replies(plan)), decks, config).mutate(plan, Reading.LITERAL)
    edited = decks.model_copy(update={"decks": tuple(
        d.model_copy(update={"description": d.description + " (edited)"}) if d.axis == "domain" else d
        for d in decks.decks
    )})
    with pytest.raises(ResumeMismatch, match="deck-set digest"):
        mutator(role, ScriptedModel(()), edited, config).mutate(make_plan(edited, machined), Reading.LITERAL, record=record)


# -- budget -----------------------------------------------------------------------------


def per_call(config: SeekerConfig, role: LoadedRole) -> float:
    """One child: a mutator call and a machinist check."""
    return config.prices.cost(role.role.model, CALL) + config.prices.cost(machinist_role().role.model, CHECK_CALL)


def test_budget_stops_after_the_call_that_crosses_it(role, decks, config, machined, tmp_path: Path) -> None:
    plan = make_plan(decks, machined)
    sink = GenerationFile(tmp_path / "round-2.yaml")
    model = ScriptedModel(replies(plan, range(1, 7)))
    budget = per_call(config, role) * 5.5
    record = mutator(role, model, decks, config, budget_usd=budget).mutate(
        plan, Reading.LITERAL, sink=sink
    )
    assert len(model.requests) == 6
    assert [i.position for i in record.ideas] == [1, 2, 3, 4, 5, 6]
    assert record.stop_reason is StopReason.BUDGET
    assert sink.read().stop_reason is StopReason.BUDGET


def test_resume_with_more_budget_finishes_and_clears_the_stop(role, decks, config, machined, tmp_path: Path) -> None:
    plan = make_plan(decks, machined)
    sink = GenerationFile(tmp_path / "round-2.yaml")
    low = per_call(config, role) * 5.5
    mutator(role, ScriptedModel(replies(plan, range(1, 7))), decks, config, budget_usd=low).mutate(
        plan, Reading.LITERAL, sink=sink
    )
    second = ScriptedModel(replies(plan, range(7, 13)))
    record = mutator(role, second, decks, config, budget_usd=2.0).mutate(
        plan, Reading.LITERAL, record=sink.read(), sink=sink
    )
    assert len(second.requests) == 6
    assert len(record.ideas) == 15
    assert record.stop_reason is None and sink.read().stop_reason is None


def test_no_budget_never_stops(role, decks, config, machined) -> None:
    plan = make_plan(decks, machined)
    record = mutator(role, ScriptedModel(replies(plan)), decks, config).mutate(plan, Reading.LITERAL)
    assert record.stop_reason is None and len(record.ideas) == 15


# -- require-idea-machine 4.1-4.3 ---------------------------------------------------------


@pytest.mark.parametrize("run_path", [ROUND_ONE, ROUND_FOUR], ids=["round-1", "round-4"])
def test_parents_without_machines_are_retired(role, decks, config, run_path: Path) -> None:
    plan = make_plan(decks, run_path)
    survivors = RunInput.read(run_path, ROOT).run.tournament.survivors
    assert plan.carried == () and plan.retired == survivors and len(plan.children) == 12
    model = ScriptedModel(replies(plan))
    record = mutator(role, model, decks, config).mutate(plan, Reading.LITERAL)
    assert [i.position for i in record.ideas] == list(range(1, 13))
    assert record.retired_parents == survivors and all(i.lineage.mutation_kind is not MutationKind.CARRIED for i in record.ideas)
    assert Generation.model_validate(record.model_dump(mode="json")) == record


def test_reworking_prompt_shows_the_parents_machine(role, decks, config, machined) -> None:
    plan = make_plan(decks, machined)
    model = ScriptedModel(replies(plan))
    mutator(role, model, decks, config).mutate(plan, Reading.LITERAL)
    first = model.requests[0].prompt
    assert "Parent machine:" in first and "strip_a_frame_1 --distance--> strip_b_frame_1 / frame" in first
    assert "Its machine:" in model.requests[1].prompt


def test_reworking_prompt_says_an_old_parent_has_no_machine(role, decks, config) -> None:
    plan = make_plan(decks, ROUND_FOUR)
    model = ScriptedModel(replies(plan, (1,)))
    mutator(role, model, decks, config).mutate(plan.model_copy(update={"entries": plan.entries[:1]}), Reading.LITERAL)
    assert "Parent machine: none (recorded before ideas had machines)" in model.requests[0].prompt


def test_a_reskinned_child_is_retried_with_the_finding(role, decks, config, machined) -> None:
    plan = make_plan(decks, machined)
    first = replies(plan, (1,))[0]
    model = ScriptedModel((first, *replies(plan)))
    checks = MachinistModel((check_reply(("reskin", "The parent's machine with new meanings.")),))
    made = mutator(role, model, decks, config, checks=checks)
    record = made.mutate(plan, Reading.LITERAL)
    assert "reskin: The parent's machine with new meanings." in model.requests[1].retry.feedback
    assert record.idea_at(1).machine_check.machine_passed and [d.position for d in made.rejected] == [1]


# --- diversify-lineage 5.3: fresh ideas through the generator ----------------------------


@pytest.fixture(scope="module")
def generator() -> LoadedRole:
    return LoadedRole.load(ROOT / "prompts" / "generator.yaml")


def fresh_plan(decks: DeckSet, run_path: Path) -> MutationPlan:
    parent = RunInput.read(run_path, ROOT)
    source = GenerationInput.read(ROOT / parent.run.generation_path, ROOT)
    return MutationPlan.build(parent, source, decks, 7, 2, fresh_ideas=2, root=ROOT)


def fresh_replies(plan: MutationPlan) -> tuple:
    return tuple(answer(e.draw, statement=f"A fresh {e.position} that hums because paper is a speaker.") for e in plan.fresh)


def with_generator(
    role: LoadedRole, generator: LoadedRole, model: ScriptedModel, decks: DeckSet, config: SeekerConfig,
    budget_usd: float | None = None,
) -> IdeaMutator:
    return IdeaMutator(
        role, model, decks, config.prices, machinist(decks, config), budget_usd=budget_usd, generator=generator
    )


def test_fresh_ideas_are_written_by_the_generator(role, generator, decks, config, machined) -> None:
    from seeker.generate.prompt import DrawPrompt, SystemPrompt

    plan = fresh_plan(decks, machined)
    model = ScriptedModel((*replies(plan), *fresh_replies(plan)))
    record = with_generator(role, generator, model, decks, config).mutate(plan, Reading.LITERAL)
    assert model.remaining == 0 and len(model.requests) == 14
    assert [i.position for i in record.ideas] == list(range(1, 18))
    assert record.fresh_origin.role_digest == generator.digest and record.fresh_origin.role_name is RoleName.GENERATOR
    for entry, request in zip(plan.fresh, model.requests[12:]):
        idea = record.idea_at(entry.position)
        assert idea.lineage is None and idea.founder is None
        assert request.prompt == DrawPrompt(entry.draw, decks).render()
        assert request.system == SystemPrompt(generator.role, Reading.LITERAL).render()
    assert all(record.idea_at(e.position).founder is not None for e in (*plan.children, *plan.carried))
    assert Generation.model_validate(record.model_dump(mode="json")) == record


def test_a_fresh_idea_that_fails_twice_is_recorded(role, generator, decks, config, machined) -> None:
    from seeker.models import ModelReply

    plan = fresh_plan(decks, machined)
    bad = ModelReply(output_json="{}", usage=CALL)
    model = ScriptedModel((*replies(plan), bad, bad, fresh_replies(plan)[1]))
    record = with_generator(role, generator, model, decks, config).mutate(plan, Reading.LITERAL)
    assert record.idea_at(16) is None and [f.position for f in record.failures] == [16]
    assert record.idea_at(17) is not None


def test_budget_is_checked_before_the_fresh_ideas(role, generator, decks, config, machined) -> None:
    plan = fresh_plan(decks, machined)
    children_only = make_plan(decks, machined)
    spent = mutator(role, ScriptedModel(replies(children_only)), decks, config).mutate(children_only, Reading.LITERAL)
    model = ScriptedModel((*replies(plan), *fresh_replies(plan)))
    budget = spent.estimated_cost_usd
    record = with_generator(role, generator, model, decks, config, budget_usd=budget).mutate(plan, Reading.LITERAL)
    assert record.stop_reason is StopReason.BUDGET and len(model.requests) == 12
    assert [i.position for i in record.ideas] == list(range(1, 16))


def test_a_changed_generator_is_refused_on_resume(role, generator, decks, config, machined, tmp_path: Path) -> None:
    plan = fresh_plan(decks, machined)
    sink = GenerationFile(tmp_path / "round-2.yaml")
    with pytest.raises(Exception, match="no scripted reply"):
        with_generator(role, generator, ScriptedModel(replies(plan)), decks, config).mutate(plan, Reading.LITERAL, sink=sink)
    edited = tmp_path / "generator.yaml"
    edited.write_text((ROOT / "prompts" / "generator.yaml").read_text() + "\n# edited\n")
    changed = LoadedRole.load(edited)
    with pytest.raises(ResumeMismatch, match="fresh role_digest"):
        with_generator(role, changed, ScriptedModel(()), decks, config).mutate(plan, Reading.LITERAL, record=sink.read())
