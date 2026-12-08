# Spec Delta

## MODIFIED Requirements

### Requirement: Carried ideas keep their parent's debate
When a mutated `Generation` holds an `Idea` with `Lineage` of kind `carried`, the debate run SHALL copy that parent's `Debate` from the parent run named in the generation's `MutationOrigin`. The copy is identical except for its position and a `carried_from` slot holding the parent position. Copying SHALL make no model call and add no usage. The parent run's file SHALL match the pinned SHA-256, or the run SHALL be refused before any call.

When the run's prosecutor role searches, a parent `Debate` whose prior art is unchecked SHALL NOT be copied. The run SHALL debate that idea afresh, as it debates a child, with no `carried_from`. Prior art is unchecked when the debate has no prosecutor `Critique`, when that critique has no `SearchReport`, when its `SearchReport` holds a `SearchError`, or when it declares no prior art found from searches that returned no results.

#### Scenario: Parent debate copied
- **WHEN** `seeker-debate` runs on a mutated generation whose position 13 carries parent 10, and parent 10's prosecution has a `SearchReport` with results and no errors
- **THEN** the run's debate at position 13 has parent 10's critiques, defense and final statement, `carried_from` 10, and no call is made for it

#### Scenario: Parent search never recorded
- **WHEN** position 14 carries a parent whose prosecutor critique has no `SearchReport`, as the round-2 Kriegsspiel requiem's does
- **THEN** the run debates position 14 with all three critics and the advocate, its debate has no `carried_from`, and its usage is charged to the run

#### Scenario: Parent search failed
- **WHEN** a carried parent's prosecutor `SearchReport` holds a `SearchError` with code `max_uses_exceeded`
- **THEN** that idea is debated afresh rather than copied

#### Scenario: Parent run changed
- **WHEN** the parent run's file no longer matches the digest in the generation's `MutationOrigin`
- **THEN** the debate run is refused, naming the parent run digest, and no call is made

#### Scenario: Dry run counts only children
- **WHEN** `seeker-debate --dry-run` runs on a mutated generation of 12 children and 3 carried parents whose prior art was checked
- **THEN** it renders critic prompts for the 12 children only, and plans the tournament for 15 entrants

#### Scenario: Dry run names carried ideas debated again
- **WHEN** `seeker-debate --dry-run` runs on a mutated generation of 12 children and 3 carried parents whose prior art is unchecked
- **THEN** it names each of the 3 as debated again, renders critic prompts for all 15, and counts 15 debates and 0 carried
