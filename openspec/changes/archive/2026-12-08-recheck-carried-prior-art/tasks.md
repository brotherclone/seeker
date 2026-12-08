# Tasks

## 1. Debate

- [x] 1.1 Add `Debate.prior_art_unchecked` to `seeker/ontology/debate.py` (design decision 2). Verify that a debate whose none-found prosecution returned 0 results is unchecked and its catalog-citing siblings are not.
- [x] 1.2 Give `CarriedDebates.for_generation` a `recheck_prior_art` flag and a `rechecked` field. Verify that:
  - a parent run with no `SearchReport`s yields no copies and rechecks 13, 14 and 15;
  - the same parent without the flag is copied as before;
  - a parent whose prosecutions returned results is copied;
  - a parent whose search recorded a `SearchError` is rechecked.
- [x] 1.3 Pass the flag from `DebateJob` when the prosecutor's `max_searches` is above 0 (design decision 3).
- [x] 1.4 Verify that a rechecked idea is debated, has no `carried_from`, carries a `SearchReport`, and is charged, while the other carried ideas are still copied.

## 2. Dry run and report

- [x] 2.1 In `seeker-debate --dry-run`, name each carried idea debated again, render its prompts, and count it. Verify against the round-1 parent: 15 debates, 0 carried, 3 debated again, 60 calls.
- [x] 2.2 Mark a carried idea debated again as `carried #N, debated again` in the report's lineage. A carried idea that is debated again can now fail, so the Lineage section shows its own statement, marked not debated, instead of crashing on the missing debate.
- [x] 2.3 Update the pipeline and schedule tests built on the committed records: round 1's carried ideas and round 3's Kriegsspiel requiem are now debated again, so they script one more debate each.

## 3. Docs and vault

- [x] 3.1 Update `docs/debating.md` on carried debates.
- [x] 3.2 Vault: add `Decisions/2026-11-29 Recheck carried prior art.md`, linking [[Seeker]], [[Debate]], [[SearchReport]] and this change.
- [x] 3.3 Run round 5's or 6's dry run on the Mac and check that the Kriegsspiel requiem is listed as debated again. Superseded (2026-12-08): rounds 5 and 6 ran on `e76eb1d`, before PR #33 merged, and round 7 retired the requiem as a parent without a machine (`require-idea-machine`), so no live run can show it rechecked. The behaviour is covered by the 1.2, 1.4 and 2.1 tests.
