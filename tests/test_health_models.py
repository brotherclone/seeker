"""The judge-health models in the ontology reproduce what the round-4 report printed
(round-viewer 2.2)."""

from pathlib import Path

import yaml

from seeker.ontology import DebateRun, DefenseOutcome, JudgeHealth, RoleName, ScoreAxis, Severity

ROOT = Path(__file__).resolve().parent.parent
ROUND_4 = ROOT / "debates" / "2026-11-24-round-4-literal.yaml"


def health() -> JudgeHealth:
    return JudgeHealth.of(DebateRun.model_validate(yaml.safe_load(ROUND_4.read_text())))


def test_round_four_position_bias_matches_the_report() -> None:
    found = {b.axis_name: (b.a_wins, b.judged, b.splits, b.pairs) for b in health().axis_biases}
    assert found == {
        ScoreAxis.NOVELTY: (73, 126, 12, 63),
        ScoreAxis.FEASIBILITY: (63, 126, 10, 63),
        ScoreAxis.PROMISE: (71, 126, 12, 63),
    }
    assert [round(b.a_share * 100) for b in health().axis_biases] == [58, 50, 56]


def test_round_four_severities_outcomes_and_search_match_the_report() -> None:
    h = health()
    assert [h.severity_count(RoleName.SKEPTIC, s) for s in (Severity.FATAL, Severity.SERIOUS, Severity.MINOR)] == [2, 9, 0]
    assert [h.severity_count(RoleName.PROSECUTOR, s) for s in (Severity.FATAL, Severity.SERIOUS, Severity.MINOR)] == [0, 8, 3]
    assert {o.outcome: o.count for o in h.outcome_counts} == {
        DefenseOutcome.DEFENDED: 1, DefenseOutcome.REVISED: 10, DefenseOutcome.WITHDRAWN: 0,
    }
    search = h.search_health
    assert (search.prosecutions, search.with_results, search.with_errors, search.citation_count) == (11, 10, 0, 23)


def test_health_round_trips_through_json() -> None:
    h = health()
    assert JudgeHealth.model_validate_json(h.model_dump_json()) == h
