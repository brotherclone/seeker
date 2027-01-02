## MODIFIED Requirements

### Requirement: Mutation ontology is published in the LinkML schema
The schema SHALL define the classes `Lineage`, `MutationOrigin`, `Founder` and `FreshOrigin` and the enum `MutationKind`, whose values are exactly `reworking`, `card_swap` and `carried`. `Idea` SHALL have an optional `founder` slot and `Generation` an optional `fresh_origin` slot, so generations recorded before families still load. Each class and enum SHALL have a description and a matching Python model or enum that passes the conformance test.

#### Scenario: Ontology lints and conforms
- **WHEN** the schema is linted and the conformance test runs
- **THEN** both pass for `Lineage`, `MutationOrigin`, `Founder`, `FreshOrigin` and `MutationKind`

#### Scenario: Mutated generations are schema instances
- **WHEN** a `Generation` written by the mutate command is validated against the schema with `Generation` as the target class
- **THEN** validation passes

#### Scenario: Older generations still load
- **WHEN** `generations/2026-12-16-round-10-literal.yaml`, written without `founder` or `fresh_origin`, is loaded
- **THEN** it loads, and none of its ideas has a `founder`

### Requirement: Command-line mutation
The system SHALL provide a `seeker-mutate` command. It takes a finished `DebateRun` file, writes to `--out PATH` or `--scratch` (under the generations folder's git-ignored `scratch/`), and accepts `--seed`. It SHALL print one line per child or fresh idea (position, kind or `fresh`, parent if any, statement) and a summary of tokens and estimated cost. `--dry-run` SHALL print every planned draw and prompt, make no API call, and need no API key.

#### Scenario: Dry run
- **WHEN** `seeker-mutate debates/2026-11-14-round-1-literal.yaml --dry-run` runs with `mutation.fresh_ideas` 2
- **THEN** it prints 12 child prompts, the 3 carried parents and 2 fresh prompts, and makes no API call

#### Scenario: Debate picks it up
- **WHEN** `seeker-debate` is run on the mutated generation the command wrote with `mutation.fresh_ideas` 2
- **THEN** it debates the 12 children and the 2 fresh ideas, and ranks all 17 entrants

### Requirement: Parents with a machine are carried
After the children, the mutated generation SHALL hold each parent that has a `StateMachine` as an `Idea` identical to its parent-generation `Idea`, except for its new position, a `Lineage` of kind `carried`, its family's `founder`, and zero usage, since its cost was spent in the parent round. Parents take the positions after the children, in survivor order, and their draws are copied unchanged. Carrying a parent SHALL make no model call.

#### Scenario: Carried parents
- **WHEN** a mutated generation is made from three survivors that all have machines
- **THEN** positions 13 to 15 hold the three parents in survivor order, each with lineage kind `carried`, and no model call was made for them

## ADDED Requirements

### Requirement: A mutated generation adds fresh ideas
After the carried parents, a mutated generation SHALL hold `mutation.fresh_ideas` fresh ideas (default 2), each made from a new draw rather than from a parent. A fresh idea SHALL have no `Lineage`. With `fresh_ideas` 0, no fresh idea is made and the generation has no `fresh_origin`.

#### Scenario: Fresh ideas follow the carried parents
- **WHEN** a mutated generation is made from three survivors with machines and `fresh_ideas` 2
- **THEN** positions 1 to 12 hold the children, 13 to 15 the carried parents, and 16 and 17 the fresh ideas, neither with a `Lineage`

#### Scenario: Fresh ideas turned off
- **WHEN** the same generation is made with `fresh_ideas` 0
- **THEN** it holds 15 ideas and no `fresh_origin`, exactly as before this change

### Requirement: A fresh draw shares no card with its generation
Each fresh draw SHALL have a shape and home field chosen as in a drawn batch, using a stream seeded from the mutation seed with its own salt. None of its cards SHALL appear in any other draw of the mutated generation, including other fresh draws. Fresh draws SHALL be part of the generation's draws, and so a pure function of the parent run, the mutation seed and the deck set.

#### Scenario: No shared card
- **WHEN** a mutated generation with two fresh ideas is made
- **THEN** no card of positions 16 or 17 appears in any of positions 1 to 15, or in the other fresh draw

#### Scenario: Fresh draws replay
- **WHEN** the plan is rebuilt from the same parent run, seed and deck set
- **THEN** the fresh draws are identical

### Requirement: Fresh ideas are written by the generator
A fresh idea SHALL be written by the `generator` role from its draw alone, in the parent generation's `Reading`, and SHALL be checked locally, passed by the `machinist` and retried exactly as a drawn generation's ideas are. A fresh idea still invalid or rejected after one retry SHALL be a `GenerationFailure` at its position. The generation's `fresh_origin` SHALL record the generator's `role_name`, `model` and `role_digest`.

#### Scenario: Generator writes a fresh idea
- **WHEN** position 16 is a fresh idea
- **THEN** its prompt holds its draw and the reading, names no parent and shows no debate, and the generation's `fresh_origin` names `generator`

#### Scenario: Fresh idea fails its check
- **WHEN** the machinist rejects a fresh idea twice
- **THEN** a `GenerationFailure` is recorded at its position with the rejecting `MachineCheck`, and the other positions are unaffected

### Requirement: Every idea records its family's founder
A family is the descendants of one founder: a round-1 idea or a fresh idea. A child or carried idea SHALL carry a `founder` naming its family's founder by round and position, copied from its parent's `founder`. When the parent is itself a founder, the child's `founder` SHALL name the parent. A founder SHALL have no `founder` slot.

#### Scenario: Children of a fresh idea
- **WHEN** round 14 is mutated from a run whose survivor is round-13 fresh position 16
- **THEN** that survivor's children and its carried copy have `founder` round 13, position 16

#### Scenario: Children of a round-1 idea
- **WHEN** round 2 is mutated from round 1 and survivor 10 has children
- **THEN** those children have `founder` round 1, position 10

### Requirement: A parent recorded without a founder is traced to one
When a parent has a `Lineage` but no `founder`, mutation SHALL find its founder by following each `Lineage` and `MutationOrigin.parent_run_path` back until it reaches an idea with no `Lineage`. A record missing from that path, or one whose digest no longer matches, SHALL refuse the mutation, naming the file.

#### Scenario: Round 13 from round 12
- **WHEN** round 13 is mutated from `debates/2026-12-25-round-12-literal.yaml`, whose ideas have no `founder`
- **THEN** every child and carried parent of round 13 has `founder` round 1, position 10

#### Scenario: Missing ancestor
- **WHEN** a parent run on the path back to round 1 has been deleted
- **THEN** mutation is refused before any model call, naming the missing file

### Requirement: Fresh ideas are metered and resumed
Mutation SHALL check its budget before each fresh idea's model call, as it does before each child's. A resume SHALL skip fresh positions that already have an idea and retry failed ones. A resume whose generator `role_digest` or `model` differs from the recorded `fresh_origin` SHALL be refused, naming the field.

#### Scenario: Budget reached before the fresh ideas
- **WHEN** mutation reaches its budget after the twelfth child
- **THEN** no fresh idea is started, and the generation is saved with `stop_reason` `budget`

#### Scenario: Generator changed between runs
- **WHEN** the generator role file changes between a stopped mutation and its resume
- **THEN** the resume is refused, naming `role_digest`
