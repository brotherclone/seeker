# Spec Delta

## ADDED Requirements

### Requirement: A trigger checks the works folder before spending
A trigger that is about to start or resume a round SHALL load the vault's works folder against the current decks before any model call. If any work note has a problem, the trigger SHALL record `failed`, make no model call, write no generation, debate or report, and exit non-zero. A trigger that would skip (too soon, or awaiting review) SHALL NOT need a valid works folder.

#### Scenario: Bad note at 2am
- **WHEN** a due trigger fires and one work note has `kind: zine-ish`
- **THEN** the trigger records `failed` with an estimated cost of $0.00, makes no model call, and writes no round output

#### Scenario: In-progress round waits for the fix
- **WHEN** a round's generation is written but its debate has not started, and a work note has a problem
- **THEN** the trigger records `failed` and leaves the round in progress, so the next trigger after the note is fixed resumes it

#### Scenario: Skipped trigger ignores the works folder
- **WHEN** the lineage is awaiting review and a work note has a problem
- **THEN** the trigger records `awaiting_review`, not `failed`

### Requirement: A works failure names its problems
When a trigger fails because the works folder has problems, its failure message SHALL list every problem by note, slot and offending value, not just a count. The message SHALL appear in the `ScheduledRun` record, `seeker-schedule status` and the vault run note.

#### Scenario: Two bad kinds
- **WHEN** a trigger fails because `The Floating Cinema.md` has `kind: zine-ish` and `All’s Fair.md` has `kind: larp-ish`
- **THEN** `seeker-schedule status` shows both note names, the `kind` slot and both values
