# Spec Delta

## MODIFIED Requirements

### Requirement: Generation ontology is published in the LinkML schema
The schema SHALL define:
- the classes `Idea`, `CardReading`, `Generation`, `GenerationFailure`, `Role`, `ReadingGuidance`, `Usage`, `StateMachine`, `MachineState`, `MachineSignal`, `Transition`, `MachineCheck` and `MachineFinding`;
- the enums `Reading`, `Effort`, `RoleName`, `SearchTool` and `MachineFault`;
- the types `ModelId`, `GitCommit` and `MachineName`.

`RoleName` SHALL name every role. `Usage` counts `web_search_requests` (default 0). `Idea.lineage`, `Idea.machine`, `Idea.machine_check`, `GenerationFailure.machine_check`, `Generation.mutation`, `Generation.check_role_digest`, `Generation.retired_parents` and `Role.search_tool` are optional. Each element SHALL have a description and a matching Python model or type passing the conformance test.

#### Scenario: Ontology lints and conforms
- **WHEN** the schema is linted and the conformance test runs
- **THEN** both pass for every new class, enum and type

#### Scenario: Role names cover every debate role
- **WHEN** `RoleName` is read from the schema
- **THEN** its values are `generator`, `prosecutor`, `skeptic`, `taste_critic`, `advocate`, `judge`, `mutator` and `machinist`

#### Scenario: Generation records are schema instances
- **WHEN** a `Generation` record written by the generate command is validated against the schema with `Generation` as the target class
- **THEN** validation passes

#### Scenario: Older records still load
- **WHEN** `generations/2026-11-04-round-1-literal.yaml`, written without `web_search_requests`, `lineage`, `mutation` or `machine`, is loaded
- **THEN** it loads, every `Usage` in it has `web_search_requests` 0, and no idea has a lineage or a machine

#### Scenario: Search tool values
- **WHEN** `SearchTool` is read from the schema
- **THEN** its values are exactly `basic` (results go straight to the model) and `filtered` (results are filtered by model-written code before the model sees them)

#### Scenario: Machine fault values
- **WHEN** `MachineFault` is read from the schema
- **THEN** its values are exactly `incoherent`, `not_load_bearing`, `trivial`, `human_executed`, `reskin` and `artifact_as_subject`, each with a description

### Requirement: One idea per draw in the X/Y/Z form
For each `Draw`, the generator SHALL produce one `Idea` whose `statement` is a single sentence of at most 60 words. The idea also carries:
- its `subject` (X), `behavior` (Y) and `rationale` (Z);
- the draw's `position`;
- exactly one `CardReading` per drawn card, in the draw's order, each naming the card's `CardId` and giving a non-empty `interpretation`;
- a `StateMachine` whose transitions carry out the `behavior`;
- the `MachineCheck` that passed it.

#### Scenario: Valid idea
- **WHEN** the model returns a one-sentence statement, the three parts, a reading for each of the draw's three cards and a well-formed machine, and the machinist passes it
- **THEN** an `Idea` is recorded at that draw's position with its machine and the passing check

#### Scenario: Two sentences
- **WHEN** the model returns a statement containing two sentences
- **THEN** the response is invalid

#### Scenario: Wrong or missing card
- **WHEN** the card readings omit a drawn card or name a card that isn't in the draw
- **THEN** the response is invalid

#### Scenario: No machine
- **WHEN** the model returns a valid statement, parts and readings but no machine
- **THEN** the response is invalid, naming `machine`

### Requirement: Invalid output is retried once, then recorded as a failure
When a model response is invalid, or the machinist rejects its machine, the generator SHALL retry once, sending back the validation errors or the machinist's findings. The retry SHALL be validated and checked again. If the retry is also invalid or rejected, or a call fails, the generator SHALL record a `GenerationFailure` (the position and the reason, and the rejecting `MachineCheck` when there is one) and continue with the next draw. The generator SHALL make at most two calls per draw.

#### Scenario: Recovered on retry
- **WHEN** the first response has two sentences and the retry is valid and passes the machinist
- **THEN** an `Idea` is recorded, and the usage of all calls made for it, the machinist's included, is counted

#### Scenario: Rejected machine recovered on retry
- **WHEN** the machinist rejects the first draft as a `reskin` and passes the retry
- **THEN** the retry prompt contains the reskin finding, and an `Idea` is recorded with the passing check

#### Scenario: Failed twice
- **WHEN** both responses for draw 4 are invalid
- **THEN** a `GenerationFailure` for position 4 is recorded, and draws 5 onward are still generated

#### Scenario: Rejected twice
- **WHEN** the machinist rejects both drafts for draw 6
- **THEN** a `GenerationFailure` for position 6 is recorded holding the second `MachineCheck` and its findings, and draws 7 onward are still generated

### Requirement: Generations record their provenance
A `Generation` SHALL record:
- the full `DrawBatch` it was generated from;
- the `Reading`, the `RoleName` and the role's `ModelId`;
- the SHA-256 digest of the role file's content;
- the SHA-256 digest of the machinist's role file as `check_role_digest`;
- the git commit when the working tree is a git checkout;
- the time it was generated.

#### Scenario: Pinned inputs
- **WHEN** a generation is written
- **THEN** its record contains the batch's seed and deck-set digest, the reading, the `ModelId`, the role-file digest and the machinist's role-file digest

#### Scenario: Prompt change is visible
- **WHEN** `prompts/generator.yaml` is edited and another generation is run
- **THEN** the two records carry different role-file digests

#### Scenario: Machinist change is visible
- **WHEN** `prompts/machinist.yaml` is edited and another generation is run
- **THEN** the two records carry different `check_role_digest` values

### Requirement: Generations are written incrementally and can be resumed
When writing to a file, the generator SHALL rewrite the `Generation` record after each draw completes. Re-running against an existing record with the same batch, reading, role-file digest and machinist digest SHALL skip the positions that already have an idea and generate only the rest. A mismatch SHALL be rejected rather than mixing inputs.

#### Scenario: Resume after interruption
- **WHEN** a 12-draw generation is interrupted after 5 ideas and rerun with the same output path
- **THEN** only draws 6 to 12 are sent to the model, and the record ends with 12 positions covered

#### Scenario: Mismatched resume
- **WHEN** the same output path is reused with a different reading
- **THEN** the run is rejected, naming the recorded and requested readings

#### Scenario: Machinist changed mid-generation
- **WHEN** `prompts/machinist.yaml` is edited and an interrupted generation is rerun
- **THEN** the run is rejected, naming the recorded and current machinist digests

### Requirement: Command-line generation
The system SHALL provide a command that generates ideas for:
- a recorded `DrawBatch` file, or a fresh batch from a seed and size;
- a `--reading`;
- writing with `--out PATH` or `--scratch` (to `generations/scratch/`, which is git-ignored).

It SHALL print one line per idea and a summary of positions, failures, drafts the machinist rejected, tokens and estimated cost. `--dry-run` SHALL render every generator prompt and the machinist's system prompt, and make no API call.

#### Scenario: Dry run
- **WHEN** the generate command runs with `--dry-run` for a 12-draw batch
- **THEN** it prints the 12 rendered prompts and the machinist's system prompt, makes no API call, and needs no API key

#### Scenario: Scratch output is ignored by git
- **WHEN** a generation is written with `--scratch`
- **THEN** the file lands in `generations/scratch/` and `git check-ignore` reports it ignored

#### Scenario: Rejections are counted
- **WHEN** a generation finishes in which the machinist rejected 3 drafts, 2 of which recovered on retry
- **THEN** the summary reports 3 rejected drafts and 1 failure

## ADDED Requirements

### Requirement: An idea's machine is well formed
A `StateMachine` SHALL give a non-blank `substrate` (what runs the transitions), `states`, an `initial_state`, `inputs`, `outputs` and `transitions`. Each `MachineState` and `MachineSignal` has a `MachineName` and a non-blank `meaning`: what a state is in the piece, where an input comes from, what an output drives. Each `Transition` names a `from_state`, an `on_input`, a `to_state` and the outputs it `emits`.

Before any machinist call, a machine SHALL be checked locally, and every problem reported at once:
- 2 to 16 states, 1 to 12 inputs, 1 to 12 outputs, at most 48 transitions;
- names unique within states and within signals;
- `initial_state` is a declared state;
- every transition's states, input and emitted outputs are declared;
- every state is reachable from `initial_state`;
- every input is the `on_input` of some transition;
- every output is emitted by some transition;
- at most one transition per pair of `from_state` and `on_input`, so the machine is deterministic and chance enters only as an input.

#### Scenario: Unreachable state
- **WHEN** a machine's state `fade` is the `to_state` of no transition and is not the initial state
- **THEN** the draft is invalid, naming `fade` as unreachable

#### Scenario: Undeclared output
- **WHEN** a transition emits `strobe` and no output is named `strobe`
- **THEN** the draft is invalid, naming `strobe`

#### Scenario: Non-deterministic pair
- **WHEN** two transitions leave state `idle` on input `knock`
- **THEN** the draft is invalid, naming `idle` and `knock`, and the feedback says to model chance as an input

#### Scenario: Every problem at once
- **WHEN** a machine has one state, an undeclared input and an unused output
- **THEN** all three problems are reported in one feedback message

### Requirement: The machinist checks every machine
After a draft's local checks pass, the `machinist` role SHALL read the idea and its machine and answer a `MachineCheck`: `machine_passed`, and in `machine_findings` one `MachineFinding` for each fault, giving a `MachineFault` and a one-sentence `finding`. A check SHALL pass, with `machine_passed` true, exactly when `machine_findings` is empty. The machinist SHALL see the idea's statement, parts, card readings and machine, the draw's cards with their notes, and the `Reading`. Its usage SHALL be added to the usage of the `Idea` or `GenerationFailure` it was made for.

The faults are:
- `incoherent`: the transitions do not do what the states, inputs and outputs say;
- `not_load_bearing`: the idea's `behavior` does not come from the machine, so removing the machine leaves the idea unchanged;
- `trivial`: the machine is a single switch or a fixed sequence that no input changes;
- `human_executed`: a person carries out the transitions by following rules; people may supply inputs, but a mechanical, electrical or software machine runs the transitions;
- `reskin`: the machine is a source mechanism's own state machine (usually a card's) with only its meanings renamed;
- `artifact_as_subject`: the idea's `subject` is a historical-artifact card itself, rebuilt, re-staged, screened or performed.

#### Scenario: Passed check
- **WHEN** the machinist answers with empty `machine_findings`
- **THEN** the check is recorded on the idea with `machine_passed` true

#### Scenario: Contradictory answer
- **WHEN** the machinist answers `machine_passed` true with one finding, or false with none
- **THEN** the answer is rejected and the machinist retried once; a second contradictory answer fails the draw's check, recorded with reason `machinist answer invalid`

#### Scenario: A person runs it
- **WHEN** an idea's machine is a Kriegsspiel umpire moving blocks by the rulebook while the congregation answers
- **THEN** the check fails with a `human_executed` finding

### Requirement: A machine must grow its source, not reskin it
When an idea's machine comes from a card's mechanism, the idea SHALL either add a dimension of states the source lacks, or let an input choose among transitions the source runs in a fixed order. A machine whose states, inputs and transitions match the source's, with only the subject or meanings changed, SHALL fail the check with a `reskin` finding. The machinist's system prompt SHALL carry the zoetrope and wavetable case below as its worked example.

#### Scenario: Zoetrope with a new subject is a reskin
- **WHEN** an idea draws `zoetrope` and its machine is N frame states advanced in a fixed cycle by a `rotation` input, emitting the frame under the slit, with a memorial soldier drawn on the strip instead of a horse
- **THEN** the check fails with a `reskin` finding saying the ring counter is unchanged

#### Scenario: Zoetrope given a wavetable axis
- **WHEN** an idea draws `zoetrope` and its machine holds a table of strips, where `rotation` steps the frame within the current strip and a `distance` input from a sensor moves the slit to another strip, so the frame shown depends on both
- **THEN** no `reskin` finding is made, because the machine adds a second dimension of states the way a wavetable synth's table position moves through stored waveforms

#### Scenario: Input-driven branching passes
- **WHEN** an idea's machine keeps a source's states but lets a performer's input choose the next state where the source always stepped to the same one
- **THEN** no `reskin` finding is made

### Requirement: Historical cards are read as mechanism or metaphor
The generator's and mutator's system prompts SHALL say that a historical-artifact card gives a mechanism, an encoding or a metaphor to build with and is never the idea's subject: the idea does not rebuild, re-stage, screen or perform the artifact. Each reading's guidance SHALL say what that means at that reading:
- `literal`: the card means the artifact's actual mechanism (Oramics is an optical waveform drawn on film and read by a photocell), not its story or look;
- `loose`: the mechanism's principle, carried into other material;
- `metaphorical`: what the artifact evokes, while the machine stays the real thing being built.

#### Scenario: Literal guidance names the mechanism
- **WHEN** a generator prompt is rendered with reading `literal`
- **THEN** it contains the rule that a historical card is never the subject and the literal guidance's mechanism wording

#### Scenario: Artifact as subject is rejected
- **WHEN** an idea's subject is "a candlelit church zoetrope" from a draw holding `zoetrope`
- **THEN** the machinist's check fails with an `artifact_as_subject` finding

### Requirement: The machinist is a versioned role file
The `machinist` role SHALL be defined by `prompts/machinist.yaml`, validating as a `Role` with guidance for every `Reading` and `max_searches` 0. Its guidance SHALL say how strictly to read card mechanisms at that reading. The machinist SHALL NOT share both `model` and `persona` with the generator.

#### Scenario: Machinist role loads
- **WHEN** `prompts/machinist.yaml` is loaded
- **THEN** it yields a `Role` named `machinist` with guidance for `literal`, `loose` and `metaphorical`, and `max_searches` 0

#### Scenario: Unpriced machinist
- **WHEN** the machinist names a model with no entry in the price table
- **THEN** the generation is rejected naming the model, and no API call is made
