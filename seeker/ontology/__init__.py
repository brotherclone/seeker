"""Pydantic models mirroring the Seeker LinkML schema (schema/seeker.yaml).

The schema is the source of truth; tests/test_conformance.py fails if these
models and the schema drift apart. Change the schema first.
"""

from seeker.ontology.base import DescribedStrEnum, LinkMLString, SeekerModel
from seeker.ontology.card import Card
from seeker.ontology.debate import (
    Citation,
    Critique,
    CritiqueTarget,
    Debate,
    DebateFailure,
    Defense,
    DefenseMove,
    DefenseOutcome,
    IdeaRevision,
    Reply,
    SearchError,
    SearchReport,
    Severity,
)
from seeker.ontology.deck import Deck
from seeker.ontology.deck_set import DeckSet, SharedCardId
from seeker.ontology.draw import Draw, DrawBatch
from seeker.ontology.fields import CreativeField
from seeker.ontology.health import AxisBias, JudgeHealth, OutcomeCount, SearchHealth, SeverityCount
from seeker.ontology.generation import CardReading, Generation, GenerationFailure, Idea, MachineCheck, Usage
from seeker.ontology.machine import (
    MachineDraft,
    MachineFault,
    MachineFinding,
    MachineProblem,
    MachineSignal,
    MachineState,
    StateMachine,
    Transition,
)
from seeker.ontology.mutation import Founder, FreshOrigin, Lineage, MutationKind, MutationOrigin
from seeker.ontology.reading import Effort, Reading, RoleName
from seeker.ontology.role import ReadingGuidance, Role, SearchTool
from seeker.ontology.run import DebateRun, RoleDigest
from seeker.ontology.schedule import ReviewSignOff, ScheduledRun, ScheduleOutcome
from seeker.ontology.stop import StopReason
from seeker.ontology.tournament import AxisVerdict, Comparison, Rating, ScoreAxis, Tournament
from seeker.ontology.types import (
    AxisId,
    CardId,
    GitCommit,
    MachineName,
    ModelId,
    Sha256Digest,
    Synonym,
    Tag,
    Url,
    WorkId,
)
from seeker.ontology.view import (
    AxisRank,
    ChildYield,
    DrawnCard,
    FailureEntry,
    IdeaEntry,
    LineageExport,
    LineageLink,
    RoundExport,
    RoundPosition,
    RoundStatus,
    ScheduleSnapshot,
    SourceRecord,
)
from seeker.ontology.work import CaptureSource, Work, WorkKind

__all__ = [
    "AxisBias",
    "AxisId",
    "AxisRank",
    "AxisVerdict",
    "CaptureSource",
    "Card",
    "CardId",
    "CardReading",
    "ChildYield",
    "Citation",
    "Comparison",
    "CreativeField",
    "Critique",
    "CritiqueTarget",
    "Debate",
    "DebateFailure",
    "DebateRun",
    "Deck",
    "DeckSet",
    "Defense",
    "DefenseMove",
    "DefenseOutcome",
    "DescribedStrEnum",
    "Draw",
    "DrawBatch",
    "DrawnCard",
    "Effort",
    "FailureEntry",
    "Generation",
    "GenerationFailure",
    "GitCommit",
    "Idea",
    "IdeaEntry",
    "IdeaRevision",
    "JudgeHealth",
    "Founder",
    "FreshOrigin",
    "Lineage",
    "LineageExport",
    "LineageLink",
    "LinkMLString",
    "MachineCheck",
    "MachineDraft",
    "MachineFault",
    "MachineFinding",
    "MachineName",
    "MachineProblem",
    "MachineSignal",
    "MachineState",
    "ModelId",
    "MutationKind",
    "MutationOrigin",
    "OutcomeCount",
    "Rating",
    "Reading",
    "ReadingGuidance",
    "Reply",
    "ReviewSignOff",
    "Role",
    "RoleDigest",
    "RoleName",
    "RoundExport",
    "RoundPosition",
    "RoundStatus",
    "ScheduleOutcome",
    "ScheduleSnapshot",
    "ScheduledRun",
    "ScoreAxis",
    "SearchError",
    "SearchHealth",
    "SearchReport",
    "SearchTool",
    "SeekerModel",
    "Severity",
    "SeverityCount",
    "Sha256Digest",
    "SharedCardId",
    "SourceRecord",
    "StateMachine",
    "StopReason",
    "Synonym",
    "Tag",
    "Tournament",
    "Transition",
    "Url",
    "Usage",
    "Work",
    "WorkId",
    "WorkKind",
]
