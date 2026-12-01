"""A mutated round-2 generation built from the committed round-1 run with a scripted mutator."""

from pathlib import Path

from seeker.config import SeekerConfig
from seeker.debate.record import DebateFile
from seeker.debate.runner import GenerationInput
from seeker.decks import DeckDirectory
from seeker.generate import GenerationFile, LoadedRole
from seeker.models import ScriptedModel
from seeker.mutate.mutator import IdeaMutator
from seeker.mutate.plan import MutationPlan, RunInput
import hashlib

from seeker.ontology import Reading, RoleName, SearchError, SearchReport
from tests.machine_fixtures import machine, machinist
from tests.test_generator import answer

ROOT = Path(__file__).resolve().parent.parent
ROUND_ONE_RUN = ROOT / "debates" / "2026-11-14-round-1-literal.yaml"


def machined_run(run_path: Path) -> Path:
    """Write round 1 to ``run_path`` as if machines had been required: every idea and every
    revision gets a machine, and the run points at a machined copy of its generation written
    beside it. Returns ``run_path``."""
    run = DebateFile(ROUND_ONE_RUN).read()
    source = GenerationInput.read(ROOT / run.generation_path, ROOT).generation
    generation = source.model_copy(
        update={"ideas": tuple(i.model_copy(update={"machine": machine()}) for i in source.ideas)}
    )
    run_path.parent.mkdir(parents=True, exist_ok=True)
    generation_path = run_path.with_name(f"{run_path.stem}-generation.yaml")
    GenerationFile(generation_path).save(generation)
    debates = []
    for debate in run.debates:
        revision = debate.defense.revision
        if revision is not None:
            revision = revision.model_copy(update={"machine": machine()})
        debates.append(debate.model_copy(update={"defense": debate.defense.model_copy(update={"revision": revision})}))
    DebateFile(run_path).save(
        run.model_copy(
            update={
                "debates": tuple(debates),
                "generation_path": str(generation_path.resolve()),
                "generation_digest": hashlib.sha256(generation_path.read_bytes()).hexdigest(),
            }
        )
    )
    return run_path


def mutated_generation(out: Path, run_path: Path | None = None, root: Path = ROOT) -> Path:
    """Write a 15-position mutated generation (12 children, 3 carried) to ``out`` and return it.

    Carrying needs survivors with machines, so by default it mutates a machined copy of round 1
    written beside ``out`` (see ``machined_run``)."""
    run_path = run_path or machined_run(out.parent / "machined" / ROUND_ONE_RUN.name)
    config = SeekerConfig.load(ROOT / "seeker.yaml")
    decks = DeckDirectory(config.paths.decks).load()
    parent = RunInput.read(run_path, root)
    source = GenerationInput.read(ROOT / parent.run.generation_path, ROOT)
    plan = MutationPlan.build(parent, source, decks, parent.run.tournament_seed, 2)
    replies = tuple(
        answer(e.draw, statement=f"A child {e.position} that hums because paper is a speaker.") for e in plan.children
    )
    mutator = IdeaMutator(
        LoadedRole.load(ROOT / "prompts" / "mutator.yaml"), ScriptedModel(replies), decks, config.prices,
        machinist(decks, config),
    )
    mutator.mutate(plan, Reading.LITERAL, sink=GenerationFile(out))
    return out


CHECKED = SearchReport(results_returned=9)


def searched_parent_run(out: Path, report: SearchReport = CHECKED) -> Path:
    """Write the machined round-1 run to ``out`` with ``report`` on every prosecutor critique, as if
    its searches had been recorded, and return it."""
    parent = DebateFile(machined_run(out)).read()
    debates = []
    for debate in parent.debates:
        critiques = tuple(
            c.model_copy(update={"search": report}) if c.role_name is RoleName.PROSECUTOR else c for c in debate.critiques
        )
        debates.append(debate.model_copy(update={"critiques": critiques}))
    DebateFile(out).save(parent.model_copy(update={"debates": tuple(debates)}))
    return out


LIMIT = SearchError(error_code="max_uses_exceeded", error_message="max_uses_exceeded")
