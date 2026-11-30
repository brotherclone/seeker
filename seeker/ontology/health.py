"""The judge-health classes from schema/seeker.yaml: ``AxisBias``, ``SeverityCount``,
``OutcomeCount``, ``SearchHealth`` and ``JudgeHealth``.

How healthy a run's judging and debating looked: position bias, split pairs, severities,
outcomes and prior-art search. Everything is counted from the record, with no API call.
Carried debates belong to the parent run, so the severity, outcome and search counts
leave them out."""

from __future__ import annotations

from collections import Counter

from pydantic import ConfigDict, Field

from seeker.ontology.base import SeekerModel
from seeker.ontology.debate import DefenseOutcome, Severity
from seeker.ontology.reading import RoleName
from seeker.ontology.run import DebateRun
from seeker.ontology.tournament import Comparison, ScoreAxis

CRITICS = (RoleName.PROSECUTOR, RoleName.SKEPTIC, RoleName.TASTE_CRITIC)


class AxisBias(SeekerModel):
    """On one axis: how often the idea shown as A won, and how often a pair's two orders disagreed."""

    model_config = ConfigDict(title="AxisBias", json_schema_extra={"class_uri": "seeker:AxisBias"})

    axis_name: ScoreAxis = Field(
        title="axis_name",
        description="The score axis this verdict or rating is on.",
        examples=["promise"],
        json_schema_extra={"slot_uri": "seeker:axisName"},
    )
    a_wins: int = Field(
        title="a_wins",
        ge=0,
        description="Comparisons won by the idea shown first, as A.",
        examples=[73],
        json_schema_extra={"slot_uri": "seeker:aWins"},
    )
    judged: int = Field(
        title="judged",
        ge=0,
        description="Comparisons with a verdict on this axis.",
        examples=[126],
        json_schema_extra={"slot_uri": "seeker:judged"},
    )
    splits: int | None = Field(
        default=None,
        title="splits",
        ge=0,
        description="Pairs whose two orders named different winners. Absent when each pair was judged once.",
        examples=[12],
        json_schema_extra={"slot_uri": "seeker:splits"},
    )
    pairs: int | None = Field(
        default=None,
        title="pairs",
        ge=0,
        description="Pairs judged in both orders. Absent when each pair was judged once.",
        examples=[63],
        json_schema_extra={"slot_uri": "seeker:pairs"},
    )

    @property
    def a_share(self) -> float:
        return self.a_wins / self.judged if self.judged else 0.0

    @classmethod
    def of(cls, axis: ScoreAxis, comparisons: tuple[Comparison, ...], both_orders: bool) -> AxisBias:
        verdicts = [(c, v) for c in comparisons if (v := c.verdict_on(axis)) is not None]
        a_wins = sum(1 for c, v in verdicts if v.winner == c.first)
        if not both_orders:
            return cls(axis_name=axis, a_wins=a_wins, judged=len(verdicts))
        keys = {frozenset(comparison.pair) for comparison, _ in verdicts}
        found = [tuple(v.winner for c, v in verdicts if frozenset(c.pair) == key) for key in keys]
        complete = [winners for winners in found if len(winners) == 2]
        splits = sum(1 for first, second in complete if first != second)
        return cls(axis_name=axis, a_wins=a_wins, judged=len(verdicts), splits=splits, pairs=len(complete))


class SeverityCount(SeekerModel):
    """How many critiques one critic gave at one severity."""

    model_config = ConfigDict(title="SeverityCount", json_schema_extra={"class_uri": "seeker:SeverityCount"})

    critic: RoleName = Field(
        title="critic",
        description="The critic role these critiques came from.",
        examples=["skeptic"],
        json_schema_extra={"slot_uri": "seeker:critic"},
    )
    severity: Severity = Field(
        title="severity",
        description="How badly the critic says the idea fails.",
        examples=["serious"],
        json_schema_extra={"slot_uri": "seeker:severity"},
    )
    count: int = Field(
        title="count",
        ge=0,
        description="How many there were.",
        examples=[9],
        json_schema_extra={"slot_uri": "seeker:count"},
    )


class OutcomeCount(SeekerModel):
    """How many debates ended with one defense outcome."""

    model_config = ConfigDict(title="OutcomeCount", json_schema_extra={"class_uri": "seeker:OutcomeCount"})

    outcome: DefenseOutcome = Field(
        title="outcome",
        description="What the advocate did with the idea.",
        examples=["revised"],
        json_schema_extra={"slot_uri": "seeker:outcome"},
    )
    count: int = Field(
        title="count",
        ge=0,
        description="How many there were.",
        examples=[10],
        json_schema_extra={"slot_uri": "seeker:count"},
    )


class SearchHealth(SeekerModel):
    """How the run's own prosecutions fared at web search: how many got results,
    how many hit errors, and how many URLs they cited."""

    model_config = ConfigDict(title="SearchHealth", json_schema_extra={"class_uri": "seeker:SearchHealth"})

    prosecutions: int = Field(
        title="prosecutions",
        ge=0,
        description="Prosecutor critiques in the run's own debates.",
        examples=[11],
        json_schema_extra={"slot_uri": "seeker:prosecutions"},
    )
    with_results: int = Field(
        title="with_results",
        ge=0,
        description="Prosecutions whose searches returned at least one result.",
        examples=[10],
        json_schema_extra={"slot_uri": "seeker:withResults"},
    )
    with_errors: int = Field(
        title="with_errors",
        ge=0,
        description="Prosecutions that recorded at least one search error.",
        examples=[0],
        json_schema_extra={"slot_uri": "seeker:withErrors"},
    )
    citation_count: int = Field(
        title="citation_count",
        ge=0,
        description="URL citations across the run's own prosecutions.",
        examples=[23],
        json_schema_extra={"slot_uri": "seeker:citationCount"},
    )

    @classmethod
    def of(cls, run: DebateRun) -> SearchHealth | None:
        """None when no prosecution in the run's own debates recorded a search report,
        as in runs written before search outcomes were recorded."""
        own = tuple(
            c for d in run.debates if d.carried_from is None for c in d.critiques if c.role_name is RoleName.PROSECUTOR
        )
        if not any(c.search is not None for c in own):
            return None
        return cls(
            prosecutions=len(own),
            with_results=sum(1 for c in own if c.search is not None and c.search.results_returned > 0),
            with_errors=sum(1 for c in own if c.search is not None and c.search.search_errors),
            citation_count=sum(1 for c in own for citation in c.citations if citation.url is not None),
        )

    @property
    def line(self) -> str:
        return (
            f"prior-art search: {self.with_results} of {self.prosecutions} with results, "
            f"{self.with_errors} with errors"
        )


class JudgeHealth(SeekerModel):
    """A run's position bias per axis, plus the spread of its critics' severities and the advocate's outcomes."""

    model_config = ConfigDict(title="JudgeHealth", json_schema_extra={"class_uri": "seeker:JudgeHealth"})

    both_orders: bool = Field(
        default=False,
        title="both_orders",
        description=(
            "True when every scheduled pair is judged twice, as A/B and then as B/A, so the judge's "
            "preference for one position cancels out. Absent in tournaments recorded before two-order "
            "judging, which means false."
        ),
        examples=[True],
        json_schema_extra={"slot_uri": "seeker:bothOrders"},
    )
    axis_biases: tuple[AxisBias, ...] = Field(
        default=(),
        title="axis_biases",
        description="Position bias on each score axis, in axis order.",
        json_schema_extra={"slot_uri": "seeker:axisBiases"},
    )
    severity_counts: tuple[SeverityCount, ...] = Field(
        default=(),
        title="severity_counts",
        description=(
            "Each critic's count at each severity, in prosecutor, skeptic, taste critic order. "
            "Carried debates are left out."
        ),
        json_schema_extra={"slot_uri": "seeker:severityCounts"},
    )
    outcome_counts: tuple[OutcomeCount, ...] = Field(
        default=(),
        title="outcome_counts",
        description="How many of the run's own debates ended with each defense outcome.",
        json_schema_extra={"slot_uri": "seeker:outcomeCounts"},
    )
    search_health: SearchHealth | None = Field(
        default=None,
        title="search_health",
        description=(
            "How the run's own prosecutions fared at web search. Absent when no prosecution recorded a "
            "search report, as in runs written before search outcomes were recorded."
        ),
        json_schema_extra={"slot_uri": "seeker:searchHealth"},
    )

    @classmethod
    def of(cls, run: DebateRun) -> JudgeHealth:
        tournament = run.tournament
        comparisons = tuple(c for c in (tournament.comparisons if tournament else ()) if not c.failed)
        both = bool(tournament and tournament.both_orders)
        own = tuple(d for d in run.debates if d.carried_from is None)
        tally = Counter((c.role_name, c.severity) for d in own for c in d.critiques)
        ends = Counter(d.defense.outcome for d in own)
        return cls(
            both_orders=both,
            axis_biases=tuple(AxisBias.of(axis, comparisons, both) for axis in ScoreAxis),
            severity_counts=tuple(
                SeverityCount(critic=role, severity=severity, count=tally[(role, severity)])
                for role in CRITICS
                for severity in Severity
            ),
            outcome_counts=tuple(OutcomeCount(outcome=outcome, count=ends[outcome]) for outcome in DefenseOutcome),
            search_health=SearchHealth.of(run),
        )

    def severity_count(self, critic: RoleName, severity: Severity) -> int:
        return next((s.count for s in self.severity_counts if s.critic is critic and s.severity is severity), 0)

    def bias_on(self, axis: ScoreAxis) -> AxisBias:
        return next(a for a in self.axis_biases if a.axis_name is axis)
