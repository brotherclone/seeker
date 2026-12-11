# Spec Delta

## ADDED Requirements

### Requirement: A finished run renders a survivors report
A finished run SHALL render as a Markdown report in the configured reports folder, giving for each survivor:
- the final statement, and the original if revised;
- its three axis ratings and cards;
- each critique's failure and its reply;
- each citation and its link.

It SHALL also list non-survivors' ratings and the run's provenance and cost. Rendering SHALL call no API.

#### Scenario: Report from a finished run
- **WHEN** `seeker-debate report debates/2026-11-12-round-1.yaml` runs
- **THEN** a report appears in `reports/` naming three survivors with their ratings, critiques, replies and citations, and no API call is made

### Requirement: The report shows each entrant's lineage
For a mutated generation, each entrant in the report SHALL show its `Lineage`, and each child whether it outrated its parent on promise. A carried idea that the run debated afresh SHALL be marked as debated again.

#### Scenario: Report from a mutated round
- **WHEN** the report is rendered for a debate of a mutated generation
- **THEN** every child shows its parent's position, its kind (`reworking` or `card_swap`), and whether its promise rating is above its parent's, and every carried parent is marked `carried`

#### Scenario: Carried idea debated again
- **WHEN** the report is rendered for a run that debated carried position 13 (parent 10) afresh
- **THEN** its lineage reads `carried #10, debated again`

## REMOVED Requirements

### Requirement: Survivors report
**Reason**: Longer than 500 characters; split into requirements that each state one behavior.
**Migration**: See "A finished run renders a survivors report" and the requirements added after it in this delta. No behavior changes.
