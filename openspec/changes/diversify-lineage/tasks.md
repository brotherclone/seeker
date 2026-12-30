# Tasks

## 1. Schema

- [x] 1.1 Add `Founder` and `FreshOrigin`, the slots `founder_round`, `founder_position`, `founder`, `fresh_origin` and `max_survivors_per_family`, and the new slots on `Idea`, `Generation` and `Tournament` to `schema/seeker.yaml`, each with a description (design: LinkML schema changes).
- [x] 1.2 Regenerate SHACL, OWL and the JSON Schema. Run `linkml-lint` and verify it passes.

## 2. Models and config

- [x] 2.1 Add the Pydantic models `Founder` and `FreshOrigin`, and the optional fields `Idea.founder`, `Generation.fresh_origin` and `Tournament.max_survivors_per_family`. Each needs title, description, examples and slot URI.
- [x] 2.2 Run the conformance test and verify it passes. Load `generations/2026-12-16-round-10-literal.yaml` and `debates/2026-12-16-round-10-literal.yaml` and verify neither gains a field when dumped back.
- [x] 2.3 Add `MutationConfig.fresh_ideas` (default 2, ≥ 0) and `TournamentConfig.max_survivors_per_family` (default 1, or null for no cap) to `seeker/config.py`, with commented entries in `seeker.yaml`.

## 3. Survivor pick

- [x] 3.1 Give `Survivors.pick` a family map and a cap: walk the sorted ratings, skip entrants whose family is full, then fill empty slots from the skipped entrants. Test that no cap gives the old result, that one family is capped, and the too-few-families case.
- [x] 3.2 In `TournamentRunner`, build each entrant's family from its `founder`, or from (generation round, position) when it has none. Record the cap on the first save and keep the recorded cap on resume. Test that a resumed run ignores a changed config.
- [x] 3.3 Recompute the survivors of every recorded tournament in `debates/` and verify all are unchanged.

## 4. Founders

- [x] 4.1 In mutation, give every child and carried idea its parent's `founder`, or the parent itself when the parent is a founder.
- [x] 4.2 For a parent with a `Lineage` but no `founder`, walk back through `parent_run_path` with digest checks, resolving each parent path as the export and carried debates do (`CarriedDebates.parent_path`). Refuse before any model call, naming the file, when a record is missing or changed.
- [x] 4.3 Test that a plan from `debates/2026-12-16-round-10-literal.yaml` (the latest round in the repo; rounds 11–12 live in the schedule workspace) gives every inherited position `founder` round 1, position 10.

## 5. Fresh ideas

- [x] 5.1 Add a `BatchDrawer` method that makes `n` draws from a given stream, excluding a given card set, with the batch's shape and home-field rules. Test that it excludes the cards and replays identically.
- [x] 5.2 In `MutationPlan.build`, append `fresh_ideas` fresh entries after the carried parents, from `TournamentStream(seed, "fresh")`, excluding every card in the generation. Make `PlannedIdea`'s parent and lineage optional. Test the positions, that no card is shared, and that `fresh_ideas: 0` gives today's plan.
- [x] 5.3 In `MutationJob`, write fresh positions through the generator's single-draw path with the machinist and one retry, and record `fresh_origin`. Meter the budget before each fresh call. Resume by skipping filled positions, and refuse a changed generator `role_digest` or `model`, naming it.
- [x] 5.4 Make `seeker-mutate` print fresh lines and fresh prompts in `--dry-run`. Test the dry run on round 1: 12 children, 3 carried and 2 fresh.

## 6. Report and export

- [x] 6.1 Make the survivors report show `fresh draw` for fresh entrants, and mark entrants passed over for a full family. Test both.
- [x] 6.2 Make the round export name a fresh idea as its own root, with no `LineageLink`, and name it as the root of its descendants. Check that the round viewer's tree draws a fresh node with no incoming edge. Test both with a fixture.

## 7. Verify and document

- [x] 7.1 Run `openspec validate diversify-lineage --strict` and the full test suite, and verify both pass.
- [x] 7.2 Do a scratch dry run with `seeker-mutate debates/2026-12-25-round-12-literal.yaml --scratch --dry-run` from the schedule workspace's records. Verify 12 children, 3 carried with founder round 1 position 10, and 2 fresh draws sharing no card.
- [x] 7.3 Vault:
  - add `Ontology/Founder.md` and `Ontology/FreshOrigin.md`;
  - update `Ontology/Idea.md`, `Ontology/Generation.md`, `Ontology/Tournament.md` and `Ontology/Lineage.md`;
  - add `Decisions/2026-12-30 Diversify the lineage.md`.

  Verify each links back to `Seeker.md`.
