# Tasks

## 1. Round runner

- [x] 1.1 In `RoundRunner.advance`, when `state.in_progress_run` is set, read the `Generation` from its sink instead of calling `mutation.run`, with mutation spend 0. Keep building `MutationJob` for its deck set (design decision 1).
- [x] 1.2 Add a test to `tests/test_schedule_round.py`:
  - a round whose mutation records one `GenerationFailure`;
  - a cap reached mid-debate;
  - a resume with a model scripted only with the remaining debate and judge calls.

  Assert that the resume sends no mutator request, that the generation file's bytes are unchanged, and that the round ends `advanced`. Show that the test fails without 1.1.
- [x] 1.3 Confirm that `test_cap_reached_during_mutation` and `test_cap_reached_mid_tournament_then_resumed_next_trigger` still pass unchanged.

## 2. Docs and vault

- [x] 2.1 In `docs/scheduling.md` ("What a trigger does"), say that a round resumed mid-debate does not re-run mutation, and that failed children of a debated generation stay failed.
- [x] 2.2 Add `Decisions/2026-12-07 A debated generation is frozen.md`, linking [[Seeker]], [[Generation]], [[DebateRun]], [[ScheduledRun]] and `fix-round-resume`. Verify it links back to `Seeker.md`.

## 3. Integration

- [x] 3.1 Run the full test suite and `ruff check`, and verify both pass.
- [ ] 3.2 After merge and `seeker-schedule workspace update`, check that `seeker-schedule status` still shows round 8 in progress. Reinstall the LaunchAgent only with Gabe's go-ahead.
