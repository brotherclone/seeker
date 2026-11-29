# Proposal

## Why

Round 4's top survivor, #14 (the Kriegsspiel requiem), shows a prosecutor critique that says the search tool "hit its usage limit" and found nothing. Round 3's #13 says the same. Neither is a new failure. Both are the same critique, made in round 2 (2026-11-16, position 3) with the old filtered search tool, before `fix-prior-art-search` landed. Round 3 carried it as #13 and round 4 carried it again as #14, byte for byte: the same 1,122 input and 787 output tokens, 3 searches, and no `SearchReport`.

The search itself is healthy. Round 4's own prosecutions got results in 10 of 11, with no errors. But a carried idea keeps its parent's debate forever, so an idea whose prior art was never checked can keep winning on novelty, round after round, on a "no prior art found" that no search supports. The Kriegsspiel requiem is round 4's survivor #1, so round 5 carries it a third time, and every later round will too.

## What Changes

- **A carried idea with unchecked prior art is debated again.** When the run's prosecutor searches, a carried parent's debate is copied only if its prior art was checked. Otherwise the run debates that idea afresh, like a child: three critiques and a defense, charged to this run. Prior art counts as unchecked when:
  - the debate has no prosecutor critique;
  - the prosecutor critique has no `SearchReport`, as in every record before `fix-prior-art-search`;
  - its `SearchReport` holds a `SearchError`;
  - or it declared none found from searches that returned no results.
- **Once is enough.** The fresh debate carries a `SearchReport`, so when that idea survives again it is copied as before. It is re-debated again only if that search also failed.
- **The dry run says so.** `seeker-debate --dry-run` names each carried idea it will debate again, renders its prompts, and counts it among the debates.
- **The report says so.** A carried idea debated again shows `carried #N, debated again` as its lineage.

A catalog-only prosecution, one that ran no web search but cited catalog works, is not re-debated. Whether the prosecutor must search at least once is a separate question (NEXT_STEPS, "Prior-art search sometimes isn't used").

## Capabilities

### Modified Capabilities

- `idea-debate`: carried ideas keep their parent's debate only when its prior art was checked.
- `idea-tournament`: the report marks a carried idea that was debated again.

## Impact

- **Engine stage:** the debate stage's handling of carried ideas. No role file changes, so no role digest changes. Only the prosecutor's `max_searches` is read, to decide whether to recheck.
- **Ontology:** no new class, slot or enum. `Debate` gains the derived property `prior_art_unchecked`, computed from slots it already has. `CarriedDebates`, which is not in the schema, gains `rechecked`.
- **Code:** `seeker/ontology/debate.py`, `seeker/debate/carried.py`, `seeker/debate/job.py`, `seeker/debate/cli.py` and `seeker/debate/report.py`.
- **Reproducibility:** a re-debated carried idea's debate has no `carried_from`, so the record shows it was debated in this run, with its own usage, model and search report. The parent run's digest is still checked before any call.
- **Resumability:** a run started before this change that already copied a stale carried debate keeps it on resume, because the runner skips every position already in the record.
- **Cost:** one debate per re-debated idea, about $0.30 at round 4's rates. Round 5 re-debates only #14. Rounds 3 and 4 would each have re-debated one or three.
