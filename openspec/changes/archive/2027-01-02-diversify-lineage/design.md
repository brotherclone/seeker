# Design

## Context

See proposal.md for why. The current mechanics this design builds on:

- **The mutation plan.** `MutationPlan.build` (`seeker/mutate/plan.py`) lays out every position of a mutated generation: per parent, reworkings then card swaps, then the carried parents. Card swaps draw from `TournamentStream(seed, "mutation")`, and the `used` set keeps a swap from reusing any card already in the generation. `MutationJob` (`seeker/mutate/job.py`) runs the mutator and machinist per position, saves after each one, and resumes by skipping filled positions.
- **Drawn batches.** `BatchDrawer` (`seeker/draw/drawer.py`) makes a batch from a seed:
  - a balanced schedule of `DrawShape`s;
  - home fields rotated from a seeded offset;
  - cards taken from per-axis pools without replacement, with one card listing the home field.
- **The tournament.** `TournamentRunner.play` (`seeker/debate/tournament.py`) ends with `Survivors.pick(ratings)` (`seeker/debate/elo.py`), which sorts promise ratings by (rating, wins, position) and takes the first 3. The pick sees ratings only, not ideas.
- **The round export.** The export (`seeker/view/`) already walks `MutationOrigin.parent_run_path` back to round 1 to name each survivor's root ancestor.
- **The scheduled run.** It calls mutation, debate and the tournament with config from `seeker.yaml`, so the new settings reach it without changes to `seeker/schedule/`.

## Goals / Non-Goals

**Goals:**
- From the first round mutated on the new code, no one family can hold every survivor slot, and new families enter every round.
- Every new behavior can be turned off in config (`fresh_ideas: 0`, `max_survivors_per_family: null`). Old records load and recompute byte-identically.

**Non-Goals:**
- No change to any role file. The generator, mutator, machinist, critics, advocate and judge prompts stay as they are, so their digests don't change.
- No change to the 60-word cap, the critics' severity calibration, the judge's order bias or `max_comparisons`. Those were findings of the exploration, but they belong to separate changes.
- No crossover between families, and no wider card swaps.
- No absolute, cross-round quality measure.

## Decisions

### 1. Family = founder, recorded on the idea

A family is all the descendants of one founder. A founder is an idea with no `Lineage`: a round-1 idea or a fresh idea. `Idea` gets an optional `founder` (a `Founder`: `founder_round`, `founder_position`).
- Mutation sets `founder` on every child and carried idea.
- Founders themselves leave it unset.

The tournament then reads families from the one generation it is ranking, with no file walking.

Alternatives considered:
- **Family = parent in the previous round.** Rejected. All three of round 12's parents are cousins from round-7 #3 and round-1 #10, so a per-parent cap would change nothing.
- **Family = ancestor at a fixed depth, for example the round-7 ancestor.** Rejected. The depth is arbitrary, and it still leaves one family.
- **Derive the family in the tournament by walking files.** Rejected. It would make ranking depend on files outside the run and its generation, and every resume would repeat the walk.

### 2. Legacy parents are traced once, at mutation time

Ideas in rounds 2–12 have a `Lineage` but no `founder`. When mutation reads a parent like that, it follows `Lineage.parent_position` and `MutationOrigin.parent_run_path` back. At each step it checks each run's digest and its generation's digest, as `CarriedDebates` already does. It stops at an idea with no `Lineage`.

After the first new round, every idea carries its founder and the walk never runs again. The walk shares its stepping logic with the export's existing root-ancestor walk. It isn't a second copy.

For round 13, the walk gives `founder` round 1, position 10 for all 15 inherited positions. That is what makes the cap bite right away.

### 3. Fresh draws: a salted stream and an exclusion set

`BatchDrawer` gets a method that makes `n` draws from a given stream while excluding a given set of cards.
- Its shapes and home fields are chosen the same way as in a batch: a balanced shape schedule of size `n` and a seeded home-field offset.
- Each axis pool starts without the excluded cards.

`MutationPlan.build` calls it after the carried parents:
- the stream is `TournamentStream(seed, "fresh")`;
- the exclusion set is the `used` set after all swaps, plus the carried parents' cards.

The fresh draws become the last entries of the plan's `DrawBatch`, so the existing replay check covers them. Entries for fresh positions have no lineage and no parent. `PlannedIdea` gets an optional parent and lineage, and a `fresh` flag.

Alternative considered: draw a full batch from the existing `BatchDrawer.draw` and drop any draw whose cards collide with the generation. Rejected: the number of draws dropped depends on the decks, and the replay would be more fragile.

If excluding cards leaves an axis or home field unsatisfiable, the plan raises the existing `UnsatisfiableHomeField` or `NoReplacement`. Mutation is then refused, naming the axis.

### 4. Fresh ideas reuse the generator path

`MutationJob` sends fresh positions through the existing `IdeaGenerator` single-draw attempt (`_one`): the generator role, the same local checks, the machinist and one retry. This is the same path round 1 uses. No mutator prompt is involved.
- `Generation.fresh_origin` (a `FreshOrigin` that reuses `role_name`, `model` and `role_digest`) records the generator.
- `Generation.role_*` keeps naming the mutator.
- On resume, `fresh_origin` is compared against the loaded generator role, as the mutator's digest already is.

### 5. Survivor pick with a family cap

`Survivors.pick` takes the entrants' families and a cap as well as the ratings:
1. Sort as today.
2. Walk the sorted list, taking an entrant unless its family already holds `cap` survivors.
3. If fewer than 3 are taken, fill the remaining slots from the skipped entrants in sorted order.
4. With `cap=None`, the result is identical to today's.

`TournamentRunner` builds the family map from `Entrant.idea.founder`, falling back to `(generation round, position)` for an idea that has no founder.

`Tournament.max_survivors_per_family` is written when the tournament is first saved. On resume the recorded value wins over config, matching how `both_orders` is handled today. A tournament without the slot is treated as no cap, so old runs recompute unchanged.

Alternative considered: a niche or crowding scheme that rescales ratings by family size. Rejected: it blends a diversity term into promise, while the specs keep the axes separate and unblended.

### 6. Positions: fresh ideas after the carried parents

The fresh ideas take positions 16 and 17, after the carried parents at 13 to 15. The existing position rules stay true: children are 1–12, and parents follow the children. The scheduled run's resume checks, which compare the recorded positions of carried ideas, are untouched.

## LinkML schema changes (before the Python models)

```yaml
classes:
  Founder:
    class_uri: seeker:Founder
    description: >-
      The idea a family descends from: a round-1 idea or a fresh idea of a
      later round, named by its generation's round and its position there.
    slots: [founder_round, founder_position]
  FreshOrigin:
    class_uri: seeker:FreshOrigin
    description: >-
      The role that wrote a mutated generation's fresh ideas from new
      draws: always the generator, pinned by model and role digest.
    slots: [role_name, model, role_digest]
  Idea:        # add
    slots: [..., founder]
  Generation:  # add
    slots: [..., fresh_origin]
  Tournament:  # add
    slots: [..., max_survivors_per_family]
slots:
  founder_round:    {range: integer, required: true, minimum_value: 1, slot_uri: seeker:founderRound}
  founder_position: {range: integer, required: true, minimum_value: 1, slot_uri: seeker:founderPosition}
  founder:          {range: Founder, slot_uri: seeker:founder}             # absent: the idea founds its family
  fresh_origin:     {range: FreshOrigin, slot_uri: seeker:freshOrigin}     # absent: no fresh ideas
  max_survivors_per_family:
    range: integer
    minimum_value: 1
    slot_uri: seeker:maxSurvivorsPerFamily
    description: >-
      The most survivors one family may hold; absent means no cap, as in
      tournaments recorded before families.
```

All of them carry `description`, and `examples` where they help. Once the schema is updated:
- the Pydantic models follow: `Founder` and `FreshOrigin` in `seeker/ontology/`, and the new optional fields on `Idea`, `Generation` and `Tournament`;
- `MutationConfig.fresh_ideas` (int, ≥ 0, default 2) and `TournamentConfig.max_survivors_per_family` (int ≥ 1 or None, default 1) are added to `seeker/config.py` and `seeker.yaml`;
- SHACL, OWL and JSON Schema are regenerated;
- the conformance test, `linkml-lint` and the round-export JSON Schema must pass.

## Roles

No role file changes. Fresh ideas use `prompts/generator.yaml` with its current model, persona and digest.

## Obsidian notes

- New: `Ontology/Founder.md` and `Ontology/FreshOrigin.md`.
- Updated:
  - `Ontology/Idea.md` (`founder`);
  - `Ontology/Generation.md` (`fresh_origin`);
  - `Ontology/Tournament.md` (`max_survivors_per_family`);
  - `Ontology/Lineage.md` (a link to `Founder`, and a note that fresh ideas have no lineage).
- New: `Decisions/2026-12-30 Diversify the lineage.md`, recording the single-founder finding, the decision and its alternatives, with links to [[Seeker]] and this change.

## Risks / Trade-offs

- **Cost.** Two more ideas per round mean two more generator and machinist calls and two more debates, about +18% debate usage. Rounds already take about four nights. → Accept for now, and watch the nightly log. `fresh_ideas` can be lowered to 1.
- **Thinner tournaments.** 132 comparisons over 17 entrants cover 66 of 136 pairs, about 7.8 per idea, down from 8.4. That adds noise at the cutoff. → Leave `max_comparisons` as is. The cap makes the cutoff matter less, because the old family can now win only one slot.
- **Weak fresh ideas survive by default.** A fresh idea can take a slot just because it is the only member of its family, even when it rates low. → Intended for a broad search. If it is bad, its family ends at the next round, because its children get no slot. The report marks passed-over entrants, so the trade is visible at review.
- **Families multiply.** Every survivor's family survives only through its best entrant, so the population doesn't collapse, but families also can't build up depth. → `max_survivors_per_family: 2` is the middle setting if that becomes a problem.
- **Legacy walk fails.** The walk needs every record from round 1 to 12, which are now in develop (rounds 1–10) and in the schedule workspace (11–12). → It refuses loudly, naming the file, before any model call.
- **The schedule workspace runs old code.** → Update the workspace (`seeker-schedule workspace update`) after merging, and before signing off round 12.

## Migration Plan

1. Merge the change into develop.
2. Run `seeker-schedule workspace update` so the job runs the new code. This also drops the workspace's untracked copies of rounds 5–10.
3. Sign off round 12. The next trigger mutates round 13 with 2 fresh ideas and caps the tournament at one survivor per family.
4. **Rollback:** set `fresh_ideas: 0` and `max_survivors_per_family: null` in `seeker.yaml`. No record needs changing.
