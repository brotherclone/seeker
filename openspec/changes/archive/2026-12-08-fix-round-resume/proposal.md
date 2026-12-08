# Proposal

## Why

Round 8 stopped at the $5 cap during its debate on 2026-12-04. It could not be resumed on any of the next three nights; each trigger failed with `DebateResumeMismatch`.

`RoundRunner.advance` always runs mutation before the debate. Mutation's resume, by its spec, retries every position that holds a `GenerationFailure`. Round 8's generation had failed children, so each resume:
1. retried them;
2. rewrote the `Generation`;
3. changed its digest;
4. had the debate refuse the `DebateRun` written against the old digest.

The 12-06 trigger spent an estimated $2.92 refilling those positions and then failed anyway. The schedule is paused until this is fixed. Round 8 has been recovered by hand: its debate was set aside and its trigger record discarded.

## What Changes

- **A debated generation is frozen.** When the round in progress already has a `DebateRun`, a trigger resumes the debate only. It makes no mutation call and leaves the `Generation` exactly as written, failed positions included.
- Mutation still resumes, and still retries failed children, while no debate has started. That covers a cap reached during mutation.
- **A test covers the round-8 case:** a generation with a failed child, a cap reached mid-debate, and a resume that makes no mutation call and finishes the debate.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `scheduled-run`: resuming a round whose debate has started skips mutation and leaves the `Generation` unchanged.

## Impact

- **Engine stage:** the scheduled round (`seeker/schedule/round.py`, `RoundRunner.advance`).
  - Mutation, debate and tournament behaviour are unchanged.
  - No agent role, prompt or deck changes.
  - The standalone `seeker-mutate` and `seeker-debate` commands are unchanged.
- **Ontology:** no classes, slots or enums change.
- **Resumability:**
  - A round that stops mid-debate now resumes from its saved records, as the `scheduled-run` spec already promises ("makes only the remaining calls").
  - The `Generation` digest recorded in the `DebateRun` stays valid for the life of the round.
  - A failed child in a debated generation stays a `GenerationFailure`. It is not debated, exactly as on the night the debate started.
- **Reproducibility:** the debate, the tournament and the report all read the same `Generation` bytes.
- **Cost:** a resume no longer re-spends on mutation after the debate has started.
