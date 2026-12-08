# Design

## Context

`CarriedDebates.for_generation` (`seeker/debate/carried.py`) copies the parent run's `Debate` for every idea whose `Lineage` is `carried`, renumbered and with `carried_from` set. `DebateRunner.debate_all` copies those first, then debates every idea whose position is not yet in the record. So leaving a position out of `CarriedDebates` is enough to make the runner debate it. `JudgeHealth` and `SearchHealth` count only debates with no `carried_from`, and the cost meter charges only those.

Evidence from the committed records:
- `debates/2026-11-16-round-2-literal.yaml` position 3: the prosecutor's "usage limit" critique, `web_search_requests: 3`, no `SearchReport`.
- Round 3 position 13 (`carried_from: 3`) and round 4 position 14 (`carried_from: 13`): the same critique, with identical usage.
- Round 4's own prosecutions: 10 of 11 with results, 0 with errors.

## Decisions

### 1. Re-debate the whole idea, not only the prosecutor

The advocate's defense answers all three critiques at once, and its revision becomes the final statement. A fresh prosecutor critique under an old defense would leave a defense that answers a critique no longer in the record, which `Debate`'s validator rejects. Debating the idea afresh reuses the existing path with no new record shapes.

Alternative: re-run only the prosecutor and the advocate. That saves two critic calls, about a third of the cost, but needs a new partial-carry record and a rule for which old critiques stay. Not worth it for one idea a round.

### 2. "Unchecked" is defined on `Debate`

`Debate.prior_art_unchecked` is true when the prosecution is missing, has no `SearchReport`, has any `SearchError`, or declared `none_found` from zero results. This follows `SearchReport`'s own description, where a none-found with no results or with errors is unverified.

It is not the same as `not SearchReport.verified`. A prosecution that ran no search but cited catalog works has zero results and is not verified, yet its critique stands on catalog evidence. Re-debating it would also repeat every round the prosecutor skips search. That behaviour is tracked separately.

### 3. Recheck only when the prosecutor searches

`DebateJob` passes `recheck_prior_art=True` when the prosecutor role's `max_searches` is above 0. A role set that cannot search would re-debate the same idea every round for nothing. `for_generation` defaults to `False`, so other callers keep copying.

### 4. No schema change

`prior_art_unchecked` is derived from existing slots, and a re-debated idea is visible in the record already: a carried `Lineage` on the idea, and no `carried_from` on its debate. The report reads exactly that.
