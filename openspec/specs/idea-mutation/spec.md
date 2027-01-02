# idea-mutation Specification

## Purpose

Turns the survivors of a finished `DebateRun` into a new `Generation` of child ideas, each with recorded `Lineage`, so a later debate and tournament can test whether mutation improved on its parents.

## Requirements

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

### Requirement: Mutation starts from a finished debate run
Mutation SHALL read a `DebateRun` whose tournament finished, along with the `Generation` that run debated. The run's `survivors` are the parents, in survivor order. A run that stopped at its budget, stopped before its tournament, or whose tournament was skipped SHALL be refused before any call, naming the reason.

#### Scenario: Unfinished run refused
- **WHEN** mutation is asked to read a run whose `stop_reason` is `budget`
- **THEN** it fails, saying the run's tournament has not finished, and no call is made

#### Scenario: Fewer than three survivors
- **WHEN** the run's tournament names two survivors
- **THEN** mutation makes children for those two parents only

### Requirement: The mutator is a versioned role file
Mutation SHALL use a `mutator` role file in the configured prompts folder, validated like every other role file. `RoleName` SHALL include `mutator`. The mutated `Generation` SHALL record the mutator's `role_name`, `model` and `role_digest`, and the parent generation's `Reading`.

#### Scenario: Mutator is recorded
- **WHEN** a mutated generation is written
- **THEN** its `role_name` is `mutator`, its `role_digest` is the SHA-256 of `prompts/mutator.yaml`, and its `reading` equals the parent generation's

### Requirement: Each parent gets reworkings and card swaps
For each parent, mutation SHALL make, in this order, the configured number of reworkings (default 2) and then one card swap per non-constraint card (2). Children SHALL take positions in parent-survivor order, so with three parents, positions 1-4 are the first parent's children.

#### Scenario: Default children
- **WHEN** mutation runs on a run with three survivors and default settings
- **THEN** the mutated generation has 12 children: per parent, two `reworking` and then two `card_swap`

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

### Requirement: A card swap replaces one non-constraint card
A card swap SHALL replace one non-constraint card of the parent's draw with a card from the same deck, drawn from the mutation seed. The new draw SHALL keep the parent's axes and home field. At least one of its cards SHALL list the home field. The replacement SHALL NOT be a card already in any draw of the mutated generation.

#### Scenario: Swap keeps the shape
- **WHEN** a card swap replaces the technique card of a constraint-technique-domain draw
- **THEN** the child's draw has the same axes and home field, the same constraint and domain cards, and a different technique card

#### Scenario: Home field preserved
- **WHEN** the replaced card was the only card in the draw listing the home field
- **THEN** the replacement is chosen only from cards in that deck that list the home field

### Requirement: Child draws are reproducible
A mutated generation's draws SHALL be a pure function of the parent run, the mutation seed and the deck set. The mutation seed SHALL default to the parent run's tournament seed. Rebuilding the draws against a changed parent run or a changed deck set SHALL be refused, naming which changed.

#### Scenario: Same inputs, same draws
- **WHEN** the draws are planned twice from the same parent run, seed and decks
- **THEN** both plans have identical draws in identical positions

#### Scenario: Decks changed
- **WHEN** a deck is edited after a mutated generation was written, and the generation is resumed
- **THEN** the resume is refused, naming the deck set digest

### Requirement: Children are validated as ideas
Each child SHALL be an `Idea` in the "a/an X that does Y because Z" form, with one card reading per card of its draw and a `StateMachine`, checked locally, passed by the `machinist` and retried exactly as the generator's output is. A child that is still invalid or rejected after one retry SHALL be recorded as a `GenerationFailure` at its position, with the rejecting `MachineCheck` when there is one. The mutated `Generation` SHALL record the machinist's role digest as `check_role_digest`.

#### Scenario: Wrong cards in the readings
- **WHEN** a card-swap child's readings name the replaced card instead of its replacement
- **THEN** the answer is retried once, and recorded as a failure if it is still wrong

#### Scenario: Reworking keeps the parent's machine unchanged
- **WHEN** a reworking child restates its parent's machine with only the meanings renamed
- **THEN** the machinist rejects it as a `reskin`, and the child is retried once with that finding

### Requirement: Every child records its lineage
Each child `Idea` SHALL carry a `Lineage` naming its parent's position in the parent run and its `MutationKind`. A `card_swap` child's lineage SHALL also name the swapped axis and the replaced card. The mutated `Generation` SHALL carry a `MutationOrigin` with the parent run's path and SHA-256, the mutation seed, and its round. Its round is the parent generation's round plus one, and a generation with no `MutationOrigin` counts as round 1.

#### Scenario: Swap lineage
- **WHEN** a card-swap child of parent 10 replaced `camera-obscura` on the medium axis
- **THEN** its lineage names parent position 10, kind `card_swap`, axis `medium` and replaced card `camera-obscura`

#### Scenario: Round numbers
- **WHEN** mutation runs on a debate of round-1 generation `generations/2026-11-04-round-1-literal.yaml`
- **THEN** the mutated generation's `MutationOrigin` has round 2

### Requirement: Parents with a machine are carried
After the children, the mutated generation SHALL hold each parent that has a `StateMachine` as an `Idea` identical to its parent-generation `Idea`, except for its new position, a `Lineage` of kind `carried`, its family's `founder`, and zero usage, since its cost was spent in the parent round. Parents take the positions after the children, in survivor order, and their draws are copied unchanged. Carrying a parent SHALL make no model call.

#### Scenario: Carried parents
- **WHEN** a mutated generation is made from three survivors that all have machines
- **THEN** positions 13 to 15 hold the three parents in survivor order, each with lineage kind `carried`, and no model call was made for them

### Requirement: Parents without a machine are retired
A parent without a machine SHALL NOT be carried. Its position in the parent run SHALL be listed in the generation's `retired_parents`, and its children SHALL still be made. When the parent was revised, the machine that decides is the revision's.

#### Scenario: Parents from before machines
- **WHEN** mutation runs on `debates/2026-11-24-round-4-literal.yaml`, whose survivors have no machines
- **THEN** the mutated generation holds the 12 children and no carried parents, and its `retired_parents` lists the three survivors' positions

### Requirement: Mutated generations are written incrementally and can be resumed
When writing to a file, mutation SHALL save the `Generation` after each child. Rerunning with the same output path, parent run digest, seed, mutator digest, model and deck set SHALL skip the positions that already have an idea, so a failed child is tried again. Any mismatch SHALL be refused, naming the field.

#### Scenario: Resume after interruption
- **WHEN** mutation is interrupted after 5 children and rerun with the same output path
- **THEN** only positions 6 to 12 are sent to the model

#### Scenario: Changed parent run
- **WHEN** the parent run's file changes between the first run and the resume
- **THEN** the resume is refused, naming the parent run digest

### Requirement: Command-line mutation
The system SHALL provide a `seeker-mutate` command. It takes a finished `DebateRun` file, writes to `--out PATH` or `--scratch` (under the generations folder's git-ignored `scratch/`), and accepts `--seed`. It SHALL print one line per child or fresh idea (position, kind or `fresh`, parent if any, statement) and a summary of tokens and estimated cost. `--dry-run` SHALL print every planned draw and prompt, make no API call, and need no API key.

#### Scenario: Dry run
- **WHEN** `seeker-mutate debates/2026-11-14-round-1-literal.yaml --dry-run` runs with `mutation.fresh_ideas` 2
- **THEN** it prints 12 child prompts, the 3 carried parents and 2 fresh prompts, and makes no API call

#### Scenario: Debate picks it up
- **WHEN** `seeker-debate` is run on the mutated generation the command wrote with `mutation.fresh_ideas` 2
- **THEN** it debates the 12 children and the 2 fresh ideas, and ranks all 17 entrants

### Requirement: Mutation stops at its budget
Mutation SHALL check its estimated cost before each child's model call, and SHALL stop without starting it once the cost has reached its budget. The budget is `budget_usd` from config, or `--budget` on the `seeker-mutate` command line. A stopped `Generation` SHALL be saved with `stop_reason` `budget`, and the command SHALL exit with the same distinct status as a debate run stopped at its budget. A finished mutation SHALL leave `stop_reason` unset.

#### Scenario: Budget reached during mutation
- **WHEN** mutation with a $0.30 budget has spent $0.31 after its sixth child
- **THEN** no seventh call is made, the generation is saved with `stop_reason` `budget`, and the command exits with the budget status

#### Scenario: Resume with more budget
- **WHEN** that generation is resumed with `--budget 2`
- **THEN** only the positions without children are sent to the model, and the finished generation has no `stop_reason`

### Requirement: A debate refuses an unfinished mutation
`seeker-debate` SHALL refuse a `Generation` whose `stop_reason` is `budget`, naming the stop reason and the command to resume mutation.

#### Scenario: Debating a stopped mutation
- **WHEN** `seeker-debate` is given a generation that stopped at its budget
- **THEN** it exits non-zero, says mutation stopped at its budget, and makes no API call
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
