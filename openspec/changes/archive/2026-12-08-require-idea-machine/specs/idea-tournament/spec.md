# Spec Delta

## MODIFIED Requirements

### Requirement: Comparisons are blind
The judge SHALL see two debated ideas labelled only `A` and `B`. For each, it sees the final statement, its parts and card readings, its final `StateMachine` (or that it has none), the three objections and the replies to them. Objections SHALL be shown in a seeded shuffled order, with no role names, models or personas. No part of the idea's `MachineCheck` SHALL be shown: not its findings, its model or its usage. Which idea is `A` SHALL be decided by the tournament seed.

#### Scenario: No role names reach the judge
- **WHEN** a comparison prompt is rendered
- **THEN** it contains none of the role names, `ModelId`s or persona texts of the debate roles or the machinist

#### Scenario: Seeded order
- **WHEN** the same debate run's tournament is rendered twice with the same seed
- **THEN** every comparison has the same pairs, the same A/B order and the same objection order

#### Scenario: The judge sees both machines
- **WHEN** a comparison prompt is rendered for two ideas, one revised
- **THEN** it shows the unrevised idea's machine and the revised idea's revision machine

## ADDED Requirements

### Requirement: The survivors report shows each machine
The survivors report SHALL show each survivor's final machine: its substrate, then its transitions as one line each, `from_state --on_input--> to_state` followed by any emitted outputs, with state and signal meanings listed under it. A survivor without a machine SHALL be marked as having none. Rendering SHALL still call no API.

#### Scenario: Survivor with a machine
- **WHEN** the report is rendered for a run whose first survivor has a 4-state machine with 6 transitions
- **THEN** that survivor's section shows its substrate and the 6 transition lines

#### Scenario: Older run
- **WHEN** the report is rendered for `debates/2026-11-24-round-4-literal.yaml`
- **THEN** every survivor is marked as having no machine, and the report is otherwise unchanged
