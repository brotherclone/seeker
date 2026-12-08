# Spec Delta

## MODIFIED Requirements

### Requirement: Debate ontology is published in the LinkML schema
The schema SHALL define:
- the classes `Citation`, `Critique`, `Reply`, `Defense`, `IdeaRevision`, `Debate`, `DebateFailure`, `RoleDigest`, `DebateRun`, `SearchReport` and `SearchError`;
- the enums `CritiqueTarget`, `Severity`, `DefenseMove` and `DefenseOutcome`.

`Debate.carried_from`, `Critique.search`, `IdeaRevision.machine` and `IdeaRevision.machine_check` SHALL be optional. Each element SHALL have a description and a matching Python model or enum that passes the conformance test.

#### Scenario: Ontology lints and conforms
- **WHEN** the schema is linted and the conformance test runs
- **THEN** both pass for every new class and enum

#### Scenario: Debate records are schema instances
- **WHEN** a `DebateRun` record written by the debate command is validated against the schema with `DebateRun` as the target class
- **THEN** validation passes

#### Scenario: Records without search reports still load
- **WHEN** `debates/2026-11-14-round-1-literal.yaml` and `debates/2026-11-16-round-2-literal.yaml` are loaded
- **THEN** both load, and no critique in them has a `search`

#### Scenario: Revisions without machines still load
- **WHEN** `debates/2026-11-24-round-4-literal.yaml` is loaded
- **THEN** it loads, and no revision in it has a machine

### Requirement: Every idea faces three critiques
For each `Idea` in the `Generation` that is not carried from a parent run, the debate SHALL obtain exactly one `Critique` from each of `prosecutor`, `skeptic` and `taste_critic`. Each critic SHALL see the idea's statement, its parts, its card readings, its `StateMachine` when it has one, the draw's cards and the `Reading`. It SHALL NOT see the other critiques or the idea's `MachineCheck`.

#### Scenario: Three independent critiques
- **WHEN** a debate runs on an idea
- **THEN** its `Debate` holds one `Critique` per critic role, and no critic's prompt contains another critic's text

#### Scenario: Critics see the machine
- **WHEN** a critic prompt is rendered for an idea with a machine
- **THEN** it contains the machine's substrate and every state, input, output and transition, and none of the machinist's findings

#### Scenario: Idea from an older generation
- **WHEN** a debate runs on a generation recorded before ideas had machines
- **THEN** each critic prompt says the idea has no machine, and the debate runs as before

#### Scenario: One critic fails
- **WHEN** the skeptic's critique is recorded as a `DebateFailure`
- **THEN** the advocate still answers the two remaining critiques, and the idea still enters the tournament; the command output and the survivors report note that it faced only two critiques

#### Scenario: Advocate fails
- **WHEN** the advocate's defense is recorded as a `DebateFailure`
- **THEN** the idea has no `Debate` and does not enter the tournament, and the critiques it faced are kept on the advocate's `DebateFailure` as `discarded_critiques`, so their cost stays recorded

### Requirement: Critiques name a specific failure
Each `Critique` SHALL give:
- a `CritiqueTarget`, saying which part of the idea fails: `subject`, `behavior`, `rationale`, `machine`, a card reading, or the constraint;
- a `Severity` (`fatal`, `serious` or `minor`);
- a one-sentence `failure`;
- an `argument`.

A critique whose `failure` is missing, longer than one sentence, or only restates the idea SHALL be rejected and retried once, then recorded as a `DebateFailure`. A critique targeting `machine` for an idea with no machine SHALL be rejected the same way.

#### Scenario: Vague critique is retried
- **WHEN** the skeptic answers with `failure` "This might be hard to build."
- **THEN** the answer is rejected as not naming a specific failure, and the skeptic is asked again with that feedback

#### Scenario: Retry also fails
- **WHEN** the retried answer is still invalid
- **THEN** the debate records a `DebateFailure` for that idea and role, with the reason and the usage spent

#### Scenario: Critique of the machine
- **WHEN** the skeptic targets `machine`, saying the capacitive strip cannot resolve 64 table positions through a glove
- **THEN** the critique is accepted with target `machine`

### Requirement: Revisions keep the idea form and the draw
An `IdeaRevision` SHALL restate the idea in the same "a/an X that does Y because Z" form, with `subject`, `behavior` and `rationale`. It SHALL be validated by the same rules as a generated `Idea`. The revision SHALL still use the same three cards and satisfy the constraint card.

When the debated idea has a machine, the revision SHALL restate its `StateMachine`, changed or not. That machine SHALL pass the local machine checks and the `machinist`, and the passing `MachineCheck` SHALL be recorded on the revision. A revision whose machine fails either SHALL be rejected and the defense retried once with the problems or findings, then recorded as the advocate's `DebateFailure`. The machinist's usage SHALL be counted on the `Defense` or the failure.

#### Scenario: Revision breaks the form
- **WHEN** a revision's statement is two sentences
- **THEN** the defense is rejected and retried with the form rule as feedback

#### Scenario: Revised idea is what gets judged
- **WHEN** a defense has outcome `revised`
- **THEN** the debated idea's final statement and machine are the revision's, and the original is kept in the record

#### Scenario: Revision drops the machine
- **WHEN** an idea with a machine is revised and the revision gives none
- **THEN** the defense is rejected and retried, naming `machine`

#### Scenario: Revision reskins
- **WHEN** a revision's machine is passed to the machinist and rejected as a `reskin`
- **THEN** the defense is retried once with that finding, and recorded as the advocate's `DebateFailure` if the retry is rejected too
