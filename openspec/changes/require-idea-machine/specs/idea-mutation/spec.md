# Spec Delta

## MODIFIED Requirements

### Requirement: A reworking keeps the parent's cards and reads its debate
A reworking child SHALL use the parent's draw unchanged. Its prompt SHALL show the parent's final statement and parts, its final machine when it has one, its card readings, each critique's failure and argument, and the advocate's reply to each. The second reworking's prompt SHALL also show the first reworking's statement and machine and ask for a different subject, behavior or machine.

#### Scenario: Reworking prompt
- **WHEN** a reworking prompt is rendered for a revised parent
- **THEN** it contains the parent's revised statement, its three critiques' failures and the advocate's replies, and the draw's three cards

#### Scenario: Second reworking sees the first
- **WHEN** the second reworking of a parent is prompted
- **THEN** its prompt contains the first reworking's statement and machine

#### Scenario: Reworking prompt shows the machine
- **WHEN** a reworking prompt is rendered for a parent with a machine
- **THEN** it contains the parent's final machine and any critique that targeted it

### Requirement: Children are validated as ideas
Each child SHALL be an `Idea` in the "a/an X that does Y because Z" form, with one card reading per card of its draw and a `StateMachine`, checked locally, passed by the `machinist` and retried exactly as the generator's output is. A child that is still invalid or rejected after one retry SHALL be recorded as a `GenerationFailure` at its position, with the rejecting `MachineCheck` when there is one. The mutated `Generation` SHALL record the machinist's role digest as `check_role_digest`.

#### Scenario: Wrong cards in the readings
- **WHEN** a card-swap child's readings name the replaced card instead of its replacement
- **THEN** the answer is retried once, and recorded as a failure if it is still wrong

#### Scenario: Reworking keeps the parent's machine unchanged
- **WHEN** a reworking child restates its parent's machine with only the meanings renamed
- **THEN** the machinist rejects it as a `reskin`, and the child is retried once with that finding

### Requirement: Parents are carried into the mutated generation
After the children, the mutated generation SHALL hold each parent that has a `StateMachine` as an `Idea` identical to its parent-generation `Idea`, except for its new position, a `Lineage` of kind `carried`, and zero usage, since its cost was spent in the parent round. Parents take the positions after the children, in survivor order, and their draws are copied unchanged. Carrying a parent SHALL make no model call.

A parent without a machine SHALL NOT be carried. Its position in the parent run SHALL be listed in the generation's `retired_parents`, and its children SHALL still be made. When the parent was revised, the machine that decides is the revision's.

#### Scenario: Carried parents
- **WHEN** a mutated generation is made from three survivors that all have machines
- **THEN** positions 13 to 15 hold the three parents in survivor order, each with lineage kind `carried`, and no model call was made for them

#### Scenario: Parents from before machines
- **WHEN** mutation runs on `debates/2026-11-24-round-4-literal.yaml`, whose survivors have no machines
- **THEN** the mutated generation holds the 12 children and no carried parents, and its `retired_parents` lists the three survivors' positions
