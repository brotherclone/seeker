# Spec Delta

## MODIFIED Requirements

### Requirement: An unfinished round resumes before a new one
A round is in progress when a `Generation` in the generations folder names the head as its parent run. That holds when its mutation is incomplete or its debate run is missing or unfinished. A finished head with no report SHALL have its report rendered first, which needs no API call. A trigger SHALL resume an in-progress round from its saved records under a fresh cap, whatever the cadence, and SHALL NOT start a new round while one is in progress.

Once a `DebateRun` exists for the in-progress `Generation`, a resume SHALL NOT run mutation. It SHALL make no mutation call and leave the `Generation` unchanged, including positions recorded as a `GenerationFailure`, so that the `DebateRun`'s generation digest still matches. Before a debate run exists, mutation SHALL resume as the `idea-mutation` capability specifies.

#### Scenario: Resume the next night
- **WHEN** Monday's round stopped at the cap with 40 comparisons left, and Tuesday's trigger fires
- **THEN** Tuesday resumes Monday's debate run with a $5 cap, makes only the remaining calls, and records `advanced` once the report is written

#### Scenario: A failed child does not block the debate's resume
- **WHEN** a round's `Generation` holds a `GenerationFailure` at one position, its debate stopped at the cap, and the next trigger fires
- **THEN** the trigger makes no mutation call, the `Generation` file is byte-for-byte unchanged, and the debate run resumes and finishes without a `DebateResumeMismatch`

#### Scenario: A cap reached during mutation still retries
- **WHEN** a round stopped at the cap during mutation, before any debate run was written, and the next trigger fires
- **THEN** mutation resumes, sending only the positions without an idea to the model, and the debate then starts on the completed `Generation`
