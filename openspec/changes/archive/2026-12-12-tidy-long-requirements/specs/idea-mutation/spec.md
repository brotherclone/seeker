# Spec Delta

## ADDED Requirements

### Requirement: Parents with a machine are carried
After the children, the mutated generation SHALL hold each parent that has a `StateMachine` as an `Idea` identical to its parent-generation `Idea`, except for its new position, a `Lineage` of kind `carried`, and zero usage, since its cost was spent in the parent round. Parents take the positions after the children, in survivor order, and their draws are copied unchanged. Carrying a parent SHALL make no model call.

#### Scenario: Carried parents
- **WHEN** a mutated generation is made from three survivors that all have machines
- **THEN** positions 13 to 15 hold the three parents in survivor order, each with lineage kind `carried`, and no model call was made for them

### Requirement: Parents without a machine are retired
A parent without a machine SHALL NOT be carried. Its position in the parent run SHALL be listed in the generation's `retired_parents`, and its children SHALL still be made. When the parent was revised, the machine that decides is the revision's.

#### Scenario: Parents from before machines
- **WHEN** mutation runs on `debates/2026-11-24-round-4-literal.yaml`, whose survivors have no machines
- **THEN** the mutated generation holds the 12 children and no carried parents, and its `retired_parents` lists the three survivors' positions

## REMOVED Requirements

### Requirement: Parents are carried into the mutated generation
**Reason**: Longer than 500 characters; split into requirements that each state one behavior.
**Migration**: See "Parents with a machine are carried" and the requirements added after it in this delta. No behavior changes.
