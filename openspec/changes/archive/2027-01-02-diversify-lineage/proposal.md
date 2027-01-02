# Proposal

## Why

The literal lineage has stopped exploring: since round 3, every idea descends from a single round-1 idea, #10 (a camera obscura tent holding an evensong litany). Since round 10, all three survivors also share one round-7 ancestor.

The pool has converged:
- 15 of 15 ideas in round 11 are films or cinemas;
- 8 of 15 in round 12 use a Mellotron;
- statements average 56–58 words against a 60-word cap.

Children beating their parents fell from 5 and 5 (rounds 8 and 9) to 1, 0 and 1 (rounds 10–12).

The loop has nothing that keeps it diverse:
- survivors are the top three by promise, from any family;
- every idea after round 1 is a mutation of a survivor;
- each child keeps at least two of its parent's three cards.

The goal is now a broad search that keeps finding new kinds of ideas, not better versions of one family.

## What Changes

- **Fresh ideas each round.** Every mutated generation also gets newly drawn ideas, 2 by default (`mutation.fresh_ideas`). They come after the children and the carried parents.
  - Each fresh idea gets a full new draw from the decks, seeded from the mutation seed. None of its cards may appear in any other draw of the generation.
  - Each is written by the `generator` role from its draw alone, with no parent, and is machine-checked and retried like a round-1 idea.
  - A fresh idea is debated and judged like any other entrant.
- **Families.** Every idea belongs to the family of its founder: a round-1 idea or a fresh idea.
  - A founder starts its own family.
  - Every child and carried parent records its family's founder, inherited from its parent.
  - For parents recorded before this change, mutation finds the founder by walking `MutationOrigin.parent_run_path` back to round 1, so the first diversified round already counts the current population as one family.
- **At most one survivor per family.** The tournament still ranks by promise, with the same tie-breaks, but takes at most `tournament.max_survivors_per_family` survivors (default 1) from any one family.
  - If too few families have entrants to fill three slots, the remaining slots go to the best skipped entrants by promise.
  - The tournament records the cap it used. Tournaments recorded before this change have no cap, and their survivors recompute unchanged.
- **The report and export show families.** In the survivors report:
  - fresh entrants read `fresh draw`;
  - an entrant passed over because its family already had a survivor is marked as such.

  In the round export, each survivor's root is its founder, which can be a fresh idea in a later round rather than always a round-1 idea.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `idea-mutation`:
  - fresh ideas in a mutated generation;
  - families and their founders;
  - the mutation ontology gains `Founder` and `FreshOrigin`.
- `idea-tournament`:
  - survivors are capped per family;
  - `Tournament` records the cap;
  - the report marks fresh entrants and passed-over entrants.
- `round-export`: a survivor's root is its founder, a round-1 idea or a fresh idea.

## Impact

- **Agent roles and engine stages:**
  - mutation (`seeker/mutate/plan.py`, `seeker/mutate/job.py`) now also runs the `generator` role and the `machinist` for fresh ideas;
  - the tournament's survivor pick changes (`Survivors.pick` in `seeker/debate/elo.py`);
  - the report and the round export change as described above.
  - No role file or deck changes, and the mutator's prompt is unchanged.
- **Ontology:**
  - a new class `Founder`, with slots `founder_round` and `founder_position`;
  - a new class `FreshOrigin`, which reuses `role_name`, `model` and `role_digest`;
  - a new `Idea` slot, `founder`;
  - a new `Generation` slot, `fresh_origin`;
  - a new `Tournament` slot, `max_survivors_per_family`.
  - `MutationKind` and `Lineage` are unchanged: a fresh idea has no `Lineage`, like a round-1 idea.
- **Config:** `mutation.fresh_ideas` (default 2) and `tournament.max_survivors_per_family` (default 1). Setting `fresh_ideas: 0` and `max_survivors_per_family: null` (no cap) gives today's behavior.
- **Reproducibility and resumability:**
  - Fresh draws are a pure function of the parent run, the mutation seed and the deck set, like child draws.
  - A mutation resume skips fresh positions that already have an idea, and refuses one whose generator digest or model changed.
  - Older generations and tournaments load and recompute unchanged.
- **Cost:** two more ideas per round, written, checked, debated and judged. With 17 entrants, 132 two-order comparisons cover 66 of 136 pairs, down from 63 of 105. Rounds already take about four nights at the $5 nightly cap, so this adds roughly a fifth to each round's usage.
- **Scheduled run:** unchanged. The change takes effect from the first round mutated on the new code. Round 12 is waiting at the review gate, so signing it off after this merges makes round 13 the first diversified round.
