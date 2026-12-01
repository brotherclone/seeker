"""``seeker-generate``: turn a draw batch into ideas with the generator role."""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Sequence
from datetime import date
from pathlib import Path

import yaml

from seeker.config import ConfigError, SeekerConfig
from seeker.decks import DeckDirectory, DeckValidationFailed
from seeker.draw import BatchDrawer, DrawError
from seeker.generate.attempts import RejectedDraft
from seeker.generate.generator import GenerationError, IdeaGenerator
from seeker.generate.machinist import Machinist, MachinistRoleError
from seeker.generate.prompt import DrawPrompt, SystemPrompt
from seeker.generate.provenance import GitRepo
from seeker.generate.record import GenerationFile
from seeker.generate.role_file import LoadedRole, RoleFileError
from seeker.models import AnthropicModel, LanguageModel
from seeker.ontology import DeckSet, DrawBatch, Generation, Reading

ROLE_FILE = "generator.yaml"
MACHINIST_FILE = "machinist.yaml"
LABEL = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")


class GenerateCommand:
    """The ``seeker-generate`` command line. ``model`` (and, apart from it, ``machinist_model``)
    can be injected (tests); otherwise the real Anthropic model is built, which needs an API key."""

    def __init__(self, model: LanguageModel | None = None, machinist_model: LanguageModel | None = None) -> None:
        self.model = model
        self.machinist_model = machinist_model
        self.parser = argparse.ArgumentParser(
            prog="seeker-generate", description="Generate one idea per draw with the generator role."
        )
        commands = self.parser.add_subparsers(dest="command", required=True)
        run = commands.add_parser("run", help="Generate ideas for a batch.")
        source = run.add_mutually_exclusive_group(required=True)
        source.add_argument("--batch", type=Path, help="A recorded DrawBatch YAML file.")
        source.add_argument("--seed", type=int, help="Draw a fresh batch with this seed.")
        run.add_argument("--size", type=int, default=12, help="Batch size with --seed (default: 12).")
        run.add_argument(
            "--reading",
            default=Reading.LITERAL.value,
            help=f"How freely to read the cards: {', '.join(r.value for r in Reading)} (default: literal).",
        )
        run.add_argument("--role", type=Path, help=f"Role file (default: <prompts>/{ROLE_FILE}).")
        run.add_argument("--config", type=Path, help="seeker.yaml to use (default: found by walking up).")
        target = run.add_mutually_exclusive_group()
        target.add_argument("--out", type=Path, help="Write (or resume) the Generation record at this path.")
        target.add_argument(
            "--label",
            type=self._label,
            help="Write to <generations>/<date>-<label>.yaml (committed). Letters, digits, '.', '_' and '-' only.",
        )
        target.add_argument("--scratch", action="store_true", help="Write under <generations>/scratch/ (git-ignored).")
        run.add_argument("--dry-run", action="store_true", help="Print every prompt; make no API call.")

    @staticmethod
    def _label(value: str) -> str:
        """A label must be one plain filename component, so it can't escape <generations>/."""
        if not LABEL.fullmatch(value) or ".." in value:
            raise argparse.ArgumentTypeError(
                f"{value!r} is not a valid label: use letters, digits, '.', '_' and '-' "
                "(no slashes or '..'), starting with a letter or digit"
            )
        return value

    def run(self, argv: Sequence[str] | None = None) -> int:
        args = self.parser.parse_args(argv)
        try:
            reading = Reading(args.reading)
        except ValueError:
            self.parser.error(f"--reading must be one of {', '.join(r.value for r in Reading)}; got {args.reading!r}")
        try:
            config = SeekerConfig.load(args.config)
            deck_set = DeckDirectory(config.paths.decks).load()
            batch = self._batch(args, deck_set)
            role = LoadedRole.load(args.role or config.paths.prompts / ROLE_FILE)
            check_role = LoadedRole.load(config.paths.prompts / MACHINIST_FILE)
            if args.dry_run:
                return self._dry_run(role, check_role, deck_set, batch, reading)
            model = self.model or AnthropicModel(api_key=config.api_key())
            machinist = Machinist(check_role, self.machinist_model or model, deck_set, config.prices)
            generator = IdeaGenerator(role, model, deck_set, config.prices, machinist)
            sink = self._sink(args, config, batch, reading)
            record = sink.read() if sink is not None and sink.exists() else None
            if record is not None:
                print(f"resuming {sink.path}: {len(record.ideas)} of {batch.size} draws have ideas")
            result = generator.generate(batch, reading, record=record, sink=sink, git_commit=GitRepo(config.root).commit())
        except DeckValidationFailed as failed:
            for problem in failed.report.errors:
                print(problem, file=sys.stderr)
            return 1
        except (ConfigError, RoleFileError, GenerationError, DrawError, MachinistRoleError) as error:
            print(error, file=sys.stderr)
            return 1
        self._print(deck_set, result, generator.rejected)
        if sink is not None:
            print(f"wrote {sink.path}")
        return 0

    # -- inputs and outputs ------------------------------------------------------

    @staticmethod
    def _batch(args: argparse.Namespace, deck_set: DeckSet) -> DrawBatch:
        drawer = BatchDrawer(deck_set)
        if args.batch is None:
            return drawer.draw(args.seed, args.size)
        recorded = DrawBatch.model_validate(yaml.safe_load(args.batch.read_text(encoding="utf-8")))
        return drawer.replay(recorded)

    @staticmethod
    def _sink(
        args: argparse.Namespace, config: SeekerConfig, batch: DrawBatch, reading: Reading
    ) -> GenerationFile | None:
        today = date.today().isoformat()
        if args.out is not None:
            return GenerationFile(args.out)
        if args.label:
            return GenerationFile(config.paths.generations / f"{today}-{args.label}.yaml")
        if args.scratch:
            return GenerationFile(config.paths.generations / "scratch" / f"{today}-{batch.seed}-{reading.value}.yaml")
        return None

    @staticmethod
    def _dry_run(
        role: LoadedRole, check_role: LoadedRole, deck_set: DeckSet, batch: DrawBatch, reading: Reading
    ) -> int:
        print(f"=== system ({role.role.model}, {reading.value}, role {role.digest.short}) ===")
        print(SystemPrompt(role.role, reading).render())
        print(f"\n=== machinist system ({check_role.role.model}, {reading.value}, role {check_role.digest.short}) ===")
        print(SystemPrompt(check_role.role, reading).render())
        for draw in batch.draws:
            print(f"\n=== draw {draw.position} ===")
            print(DrawPrompt(draw, deck_set).render())
        print(f"\ndry run: {batch.size} prompts, no API calls")
        return 0

    @staticmethod
    def print_rejected(rejected: tuple[RejectedDraft, ...]) -> None:
        """Every draft the machinist turned down, with its findings."""
        if not rejected:
            return
        print("rejected by the machinist:")
        for draft in rejected:
            print(f"  {draft.position}  {draft.statement}")
            for finding in draft.findings:
                print(f"       {finding}")

    @classmethod
    def _print(cls, deck_set: DeckSet, result: Generation, rejected: tuple[RejectedDraft, ...]) -> None:
        draws = result.draw_batch.draws
        rows = sorted(
            [(i.position, f"[{draws[i.position - 1].home_field.value}]  {i.statement}") for i in result.ideas]
            + [(f.position, f"FAILED  {f.reason}") for f in result.failures]
        )
        width = len(str(result.draw_batch.size))
        for position, text in rows:
            print(f"{position:>{width}}  {text}")
        usage = result.usage
        cls.print_rejected(rejected)
        print(
            f"{len(result.ideas)} ideas · {len(result.failures)} failures · {len(rejected)} rejected drafts · "
            f"{usage.input_tokens:,} in / {usage.output_tokens:,} out / {usage.cache_read_tokens:,} cache-read tokens · "
            f"est. ${result.estimated_cost_usd:.2f} ({result.model}, {result.reading.value})"
        )


def main(argv: Sequence[str] | None = None) -> int:
    return GenerateCommand().run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
