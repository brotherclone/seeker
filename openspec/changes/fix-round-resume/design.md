# Design

## Context

- **`RoundRunner.advance`** builds a `MutationJob` and calls `mutation.run(model, sink, …)` unconditionally. It then builds the `DebateJob` and resumes `state.in_progress_run` when one exists.
- **`IdeaMutator.mutate`** skips positions where `current.idea_at(position)` is set. Positions that hold a `GenerationFailure` are tried again, and the generation is saved after each child. This is the `idea-mutation` requirement "a failed child is tried again", and it is right for an interrupted mutation.
- **`DebateFile.resume`** compares the recorded `generation_digest` with the current generation's digest and raises `DebateResumeMismatch` on any difference.
- **`LineageState`** already tells the cases apart. `in_progress` is the generation, and `in_progress_run` is its debate run when one exists.

Round 8 on 2026-12-04 combined all three: some children failed, the debate started, and the cap stopped it. Every later trigger re-mutated, the generation changed, and the debate refused.

## Goals / Non-Goals

**Goals:**
- A round stopped mid-debate resumes with no mutation call and no change to the `Generation`.
- Cost and records of an interrupted mutation (no debate yet) behave as before.

**Non-Goals:**
- **Changing the `idea-mutation` resume rule.** The standalone `seeker-mutate` has no notion of a debate, and retrying failures is useful there.
- **Debating failed positions later.** A failure in a debated generation is final for that round. Mutation's retry already gives each child two attempts.
- **Detecting the mismatch earlier, or auto-recovering a broken round.** With mutation skipped, the mismatch can only come from a hand edit, and failing loudly is right.
- **A tool to restart a debate.** Round 8 was recovered by hand (set aside, `discard`, restore the generation). That stays a manual step.

## Decisions

### 1. Skip mutation once a debate run exists

In `RoundRunner.advance`:

```python
mutation = MutationJob(self.config, state.head.path)   # still built: deck set, no API call
sink = GenerationFile(generation_path)
if state.in_progress_run is not None:
    generation = sink.read()                            # frozen: the debate was started on these bytes
    mutation_spent = 0.0
else:
    ... existing mutation.run and BUDGET handling ...
```

The debate, tournament and report steps are unchanged. `MutationJob` is still built because it supplies the `deck_set` the debate and report use, and building it makes no API call.

**Alternatives considered:**
- **Make `IdeaMutator.mutate` refuse to touch a generation with a debate.** Rejected: mutation would need to know about debate files, and the round runner already holds that fact in `LineageState`.
- **Have mutation skip failed positions on resume.** Rejected: it changes the `idea-mutation` contract for the standalone command, and it would stop a mutation interrupted by the cap from retrying a failure.
- **Let the debate tolerate a changed generation**, for example by debating new positions. Rejected: the digest check is what makes a `DebateRun` reproducible, and loosening it hides real mismatches.

### 2. Keying on `in_progress_run`, not on the file

`LineageState.in_progress_run` is set exactly when a debate record exists for the in-progress generation. That is the same fact `debate_path` already uses to pick the resume path, so both decisions read one source.

## Risks / Trade-offs

- **A failure in a debated generation is never retried.** → This was already true for the night the debate started. Before the debate, the cap or a resume still retries failures.
- **A hand-edited generation still fails the debate resume.** → Intended. The error names both digests, and the round can be recovered by hand as round 8 was.

## Migration Plan

1. Merge, then run `seeker-schedule workspace update`.
2. Round 8 is already prepared: its generation has 15 ideas and no debate. The next trigger mutates nothing (every position has an idea) and starts a fresh debate.
3. Reinstall the LaunchAgent (`seeker-schedule install`) only with Gabe's go-ahead.

Rollback: revert the merge. No records change shape.

## Obsidian notes

- Add `Decisions/2026-12-07 A debated generation is frozen.md`, covering the round-8 incident, the decision and the alternatives, and linking [[Seeker]], [[Generation]], [[DebateRun]], [[ScheduledRun]] and `fix-round-resume`.
- No ontology notes change.
