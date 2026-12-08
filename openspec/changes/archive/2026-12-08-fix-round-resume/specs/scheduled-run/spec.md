# Spec Delta

## ADDED Requirements

### Requirement: A debated generation is frozen on resume
Once a `DebateRun` exists for the in-progress `Generation`, a resume SHALL NOT run mutation. It SHALL make no mutation call and leave the `Generation` unchanged, including positions recorded as a `GenerationFailure`, so that the `DebateRun`'s generation digest still matches. Before a debate run exists, mutation SHALL resume as the `idea-mutation` capability specifies.

#### Scenario: A failed child does not block the debate's resume
- **WHEN** a round's `Generation` holds a `GenerationFailure` at one position, its debate stopped at the cap, and the next trigger fires
- **THEN** the trigger makes no mutation call, the `Generation` file is byte-for-byte unchanged, and the debate run resumes and finishes without a `DebateResumeMismatch`

#### Scenario: A cap reached during mutation still retries
- **WHEN** a round stopped at the cap during mutation, before any debate run was written, and the next trigger fires
- **THEN** mutation resumes, sending only the positions without an idea to the model, and the debate then starts on the completed `Generation`
