"""``seeker-view export``: write the round viewer's JSON from the lineage's records."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from seeker.config import ConfigError, SeekerConfig
from seeker.schedule.lineage import LineageError
from seeker.schedule.workspace import ScheduleWorkspace
from seeker.view.exporter import LineageExporter


class ViewCommand:
    """The ``seeker-view`` command line."""

    def __init__(self) -> None:
        self.parser = argparse.ArgumentParser(
            prog="seeker-view",
            description=(
                "Export the lineage the scheduler advances as JSON for the round viewer. Reads the "
                "schedule workspace when one is configured; never changes a record."
            ),
        )
        self.parser.add_argument("--config", type=Path, help="seeker.yaml to use (default: found by walking up).")
        commands = self.parser.add_subparsers(dest="command", required=True)
        commands.add_parser("export", help="Write lineage.json and rounds/<n>.json to paths.views.")

    def run(self, argv: Sequence[str] | None = None) -> int:
        args = self.parser.parse_args(argv)
        try:
            config = ScheduleWorkspace.in_workspace(SeekerConfig.load(args.config))
            written = LineageExporter(config).export()
        except (ConfigError, LineageError, OSError) as error:
            print(f"export failed: {error}", file=sys.stderr)
            return 1
        numbers = ", ".join(str(n) for n in written.round_numbers)
        print(f"exported rounds {numbers} to {written.folder}")
        return 0


def main(argv: Sequence[str] | None = None) -> int:
    return ViewCommand().run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
