"""``LineageExporter``: the lineage's rounds and its index, as the round viewer reads them.

``export`` derives everything before it writes anything, writes into a temporary folder beside
``paths.views`` and only then swaps it into place, so an unreadable record or a failed write
leaves the previous export untouched. It never writes outside the views folder's parent."""

from __future__ import annotations

import shutil
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from pydantic import ConfigDict, Field

from seeker.config import SeekerConfig
from seeker.decks import DeckDirectory
from seeker.generate.provenance import GitRepo
from seeker.ontology import LineageExport, RoundExport, ScheduleSnapshot, SeekerModel
from seeker.schedule.cadence import Cadence
from seeker.schedule.lineage import LineageRecords
from seeker.schedule.log import RunLog
from seeker.view.lineage import LineageWalk
from seeker.view.rounds import RoundBuilder


LINEAGE_FILE = "lineage.json"
ROUNDS_FOLDER = "rounds"


class ExportWritten(SeekerModel):
    """What one export wrote."""

    model_config = ConfigDict(title="ExportWritten")

    folder: Path = Field(description="The views folder now holding the export.")
    round_numbers: tuple[int, ...] = Field(description="The rounds written, oldest first.")
    exported_at: datetime = Field(description="When the export ran.")


class LineageExporter:
    """Reads the lineage the scheduler advances and derives every value the viewer shows."""

    def __init__(self, config: SeekerConfig) -> None:
        self.config = config
        self.records = LineageRecords(config)

    def rounds(self) -> tuple[RoundExport, ...]:
        """Oldest first; each round is built with the round before it, for lineage links."""
        builder = RoundBuilder(
            self.config, DeckDirectory(self.config.paths.decks).load(), self.records.sign_offs()
        )
        built: list[RoundExport] = []
        for records in LineageWalk(self.config, self.records).rounds():
            built.append(builder.build(records, built[-1] if built else None))
        return tuple(built)

    def lineage(self, rounds: tuple[RoundExport, ...], now: datetime | None = None) -> LineageExport:
        now = now or datetime.now(UTC)
        state = self.records.state()
        log = RunLog(self.config.paths.runs)
        advanced = log.last_advanced()
        due_at = Cadence(days=self.config.schedule.cadence_days).due_at(advanced.ended_at if advanced else None)
        sign_offs = sorted(self.records.sign_offs(), key=lambda s: s.signed_at)
        return LineageExport(
            head_round=state.head.round,
            reading=state.head.reading,
            round_numbers=tuple(r.round_number for r in rounds),
            schedule_snapshot=ScheduleSnapshot.of(
                runs=tuple(record.run for record in log.all()),
                due_at=due_at,
                now=now,
                head_round=state.head.round,
                awaiting_review=state.in_progress is None and state.awaiting_review,
                review_every=self.config.schedule.review_every,
            ),
            approve_path=state.head.label,
            last_review_note=sign_offs[-1].review_note if sign_offs else None,
            git_commit=GitRepo(self.config.root).commit(),
            exported_at=now,
        )

    def export(self, now: datetime | None = None) -> ExportWritten:
        """Writes ``lineage.json`` and ``rounds/<n>.json`` to ``paths.views``, replacing the previous
        export whole, so round files for rounds that no longer exist are gone. Round files hold no
        export time, so the same records always give the same bytes."""
        rounds = self.rounds()
        index = self.lineage(rounds, now)
        views = self.config.paths.views
        views.parent.mkdir(parents=True, exist_ok=True)
        staging = Path(tempfile.mkdtemp(dir=views.parent, prefix=f".{views.name}-export-"))
        try:
            (staging / ROUNDS_FOLDER).mkdir()
            for built in rounds:
                self._dump(built, staging / ROUNDS_FOLDER / f"{built.round_number}.json")
            self._dump(index, staging / LINEAGE_FILE)
            self._swap(staging, views)
        except BaseException:
            shutil.rmtree(staging, ignore_errors=True)
            raise
        return ExportWritten(folder=views, round_numbers=index.round_numbers, exported_at=index.exported_at)

    @staticmethod
    def _dump(model: SeekerModel, path: Path) -> None:
        path.write_text(model.model_dump_json(indent=2, exclude_none=True) + "\n", encoding="utf-8")

    @staticmethod
    def _swap(staging: Path, views: Path) -> None:
        """Moves the finished export into place. The old folder is renamed aside first and only
        deleted once the new one is in place."""
        if not views.exists():
            staging.rename(views)
            return
        retired = Path(tempfile.mkdtemp(dir=views.parent, prefix=f".{views.name}-export-old-"))
        retired.rmdir()
        views.rename(retired)
        try:
            staging.rename(views)
        except OSError:
            retired.rename(views)
            raise
        shutil.rmtree(retired, ignore_errors=True)
