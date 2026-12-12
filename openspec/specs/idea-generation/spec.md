# idea-generation Specification

## Purpose

Turns each `Draw` of a `DrawBatch` into one structured, validated `Idea` at a chosen `Reading`. Each pass is recorded as a `Generation` with its inputs pinned and its token usage and estimated cost measured, so ideas can be traced and compared across readings, prompts and models.

## Requirements

### Requirement: Generation classes are published in the LinkML schema
The schema SHALL define:
- the classes `Idea`, `CardReading`, `Generation`, `GenerationFailure`, `Role`, `ReadingGuidance` and `Usage`;
- the enums `Reading`, `Effort`, `RoleName` and `SearchTool`;
- the types `ModelId` and `GitCommit`.

`RoleName` SHALL name every role. `Usage` counts `web_search_requests` (default 0). `Idea.lineage`, `Generation.mutation` and `Role.search_tool` are optional. Each element SHALL have a description and a matching Python model or type passing the conformance test.

#### Scenario: Ontology lints and conforms
- **WHEN** the schema is linted and the conformance test runs
- **THEN** both pass for every new class, enum and type

#### Scenario: Role names cover every role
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

### Requirement: Machine ontology is published in the LinkML schema
The schema SHALL define the classes `StateMachine`, `MachineState`, `MachineSignal`, `Transition`, `MachineCheck` and `MachineFinding`, the enum `MachineFault` and the type `MachineName`. `Idea.machine`, `Idea.machine_check`, `GenerationFailure.machine_check`, `Generation.check_role_digest` and `Generation.retired_parents` are optional. Each element SHALL have a description and a matching Python model, enum or type passing the conformance test.

#### Scenario: Machine fault values
- **WHEN** `MachineFault` is read from the schema
- **THEN** its values are exactly `incoherent`, `not_load_bearing`, `trivial`, `human_executed`, `reskin` and `artifact_as_subject`, each with a description

### Requirement: Reading vocabulary
`Reading` SHALL have exactly the values `literal`, `loose` and `metaphorical`, each with a description:
- `literal`: cards mean what they name;
- `loose`: cards may be taken by their spirit;
- `metaphorical`: cards may stand for something they evoke.

#### Scenario: Unknown reading
- **WHEN** a generation is requested with reading `surreal`
- **THEN** it is rejected, naming the three valid readings

### Requirement: Roles are versioned YAML files
A role SHALL be defined by a YAML file in `prompts/` that validates as a `Role`. The file gives the `RoleName`, `ModelId`, persona, system prompt, a positive output-token limit, an `Effort` level, and one `ReadingGuidance` per `Reading` value. It MAY give `max_searches` (default 0). A role with `max_searches` above 0 SHALL give a `search_tool`; a role with 0 SHALL NOT.

#### Scenario: Generator role loads
- **WHEN** `prompts/generator.yaml` is loaded
- **THEN** it yields a `Role` named `generator` with guidance for `literal`, `loose` and `metaphorical`, and `max_searches` 0

#### Scenario: Missing guidance
- **WHEN** a role file omits guidance for `metaphorical`
- **THEN** loading fails, naming the file and the missing reading

#### Scenario: Negative search limit
- **WHEN** a role file sets `max_searches: -1`
- **THEN** loading fails, naming the file and `max_searches`

#### Scenario: Searching role without a tool
- **WHEN** a role file sets `max_searches: 3` and no `search_tool`
- **THEN** loading fails, naming the file and `search_tool`

#### Scenario: Tool without searches
- **WHEN** a role file sets `search_tool: basic` and `max_searches: 0`
- **THEN** loading fails, naming the file and `search_tool`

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

### Requirement: The reading shapes the prompt and is recorded
A generation SHALL use one `Reading`, `literal` by default. The prompt SHALL include the role's guidance for that reading and no other reading's guidance, and the `Generation` SHALL record the reading.

#### Scenario: Metaphorical prompt
- **WHEN** prompts are rendered with reading `metaphorical`
- **THEN** each prompt contains the metaphorical guidance text and neither the literal nor the loose guidance text

#### Scenario: Default reading
- **WHEN** no reading is given
- **THEN** the generation records `literal`

### Requirement: The prompt presents each card fully
Each draw's prompt SHALL present every drawn card with its axis, name, synonyms, creative fields and note when present, plus the draw's home field. This way the generator sees the same meaning a person reading the deck sees.

#### Scenario: Card note reaches the prompt
- **WHEN** a drawn card has a note
- **THEN** the rendered prompt for that draw contains the note text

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

### Requirement: Usage and estimated cost are recorded
Each `Idea` and `GenerationFailure` SHALL carry the `Usage` of every model call made for it: input, output, cache-read and cache-write tokens, and web-search requests. The `Generation` SHALL carry the total `Usage` and an estimated cost in US dollars, computed from the price table in config. Web-search requests SHALL be priced at the table's per-search rate. A generation whose model has no price in config SHALL be rejected before any call is made.

#### Scenario: Totals add up
- **WHEN** a generation finishes
- **THEN** its total usage equals the sum of the usage on all its ideas and failures, and its estimated cost equals the total usage priced at the configured rates

#### Scenario: Unpriced model
- **WHEN** the role names a model with no entry in the price table
- **THEN** the generation is rejected naming the model, and no API call is made

#### Scenario: Searches are priced
- **WHEN** a usage has 3 web-search requests and the table's per-search price is $0.01
- **THEN** its estimated cost includes $0.03 for searches on top of its tokens

### Requirement: Locations and prices come from config
Seeker SHALL read from the repository's `seeker.yaml`, resolving relative paths against it:
- the decks, batches, generations, debates, reports and vault locations;
- the model price table, including the per-search price;
- the run budget `budget_usd` (default 5.00);
- `mutation.reworkings` (default 2);
- `model_backend` (default `claude-cli`) and `claude_cli` (the CLI's location and per-call timeout).

No API key or login token SHALL come from `seeker.yaml`.

#### Scenario: Key in seeker.yaml is refused
- **WHEN** `seeker.yaml` contains an `api_key` entry
- **THEN** loading the config fails, saying keys belong in the environment or `.env`

#### Scenario: Budget default
- **WHEN** `seeker.yaml` sets no `budget_usd`
- **THEN** the loaded config's budget is 5.00

#### Scenario: Mutation default
- **WHEN** `seeker.yaml` has no `mutation` section
- **THEN** the loaded config asks for 2 reworkings per parent

### Requirement: The claude CLI is found before any call
With `model_backend: claude-cli`, every model call SHALL run through `claude -p`. The `claude` executable SHALL come from `CLAUDE_BIN` in the environment or the git-ignored `.env`, else `claude_cli.binary`, else `PATH`, else the usual install folders. A missing CLI SHALL be reported before any call is made.

#### Scenario: Missing CLI
- **WHEN** a generation runs on the `claude-cli` backend and no `claude` executable is found
- **THEN** it fails with an error explaining where the CLI is looked for, and no call is made

### Requirement: The claude-cli backend never bills an API key
On the `claude-cli` backend, calls SHALL run on the Claude subscription login. The child process SHALL NOT receive `ANTHROPIC_API_KEY` or any other credential that routes the call to an API key or another provider, and a call whose process reports an API key source SHALL be stopped before its request is sent. An API key's presence SHALL NOT select the API backend.

#### Scenario: Key set, subscription used
- **WHEN** `ANTHROPIC_API_KEY` is set and `seeker.yaml` sets no `model_backend`
- **THEN** calls run through `claude -p`, and its process's environment has no `ANTHROPIC_API_KEY`

#### Scenario: CLI would bill a key
- **WHEN** the `claude -p` process's init event reports an `apiKeySource` other than `none`
- **THEN** the process is stopped before its model request, and the call fails naming the source

### Requirement: The api backend reads its key from the environment
With `model_backend: api`, the API key SHALL come from `ANTHROPIC_API_KEY` in the environment, the Keychain or the git-ignored `.env`. A missing key SHALL be reported before any call is made.

#### Scenario: Missing key on the API backend
- **WHEN** a generation runs with `model_backend: api` and no API key
- **THEN** it fails with an error explaining where the key is read from, and no call is made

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

### Requirement: A machine gives its substrate, states, signals and transitions
A `StateMachine` SHALL give a non-blank `substrate` (what runs the transitions), `states`, an `initial_state`, `inputs`, `outputs` and `transitions`. Each `MachineState` and `MachineSignal` has a `MachineName` and a non-blank `meaning`: what a state is in the piece, where an input comes from, what an output drives. Each `Transition` names a `from_state`, an `on_input`, a `to_state` and the outputs it `emits`.

#### Scenario: Well-formed machine
- **WHEN** a machine gives every part, and its states, inputs, outputs and transitions meet every local check
- **THEN** no problem is reported

### Requirement: A machine's parts are declared and in range
Before any machinist call, a machine SHALL be checked locally, and every problem SHALL be reported at once. Its parts SHALL be declared and in range:
- 2 to 16 states, 1 to 12 inputs, 1 to 12 outputs, at most 48 transitions;
- names unique within states and within signals;
- `initial_state` is a declared state;
- every transition's states, input and emitted outputs are declared.

#### Scenario: Undeclared output
- **WHEN** a transition emits `strobe` and no output is named `strobe`
- **THEN** the draft is invalid, naming `strobe`

#### Scenario: Every problem at once
- **WHEN** a machine has one state, an undeclared input and an unused output
- **THEN** all three problems are reported in one feedback message

### Requirement: A machine is connected and deterministic
The local checks SHALL also require that:
- every state is reachable from `initial_state`;
- every input is the `on_input` of some transition;
- every output is emitted by some transition;
- there is at most one transition per pair of `from_state` and `on_input`, so the machine is deterministic and chance enters only as an input.

#### Scenario: Unreachable state
- **WHEN** a machine's state `fade` is the `to_state` of no transition and is not the initial state
- **THEN** the draft is invalid, naming `fade` as unreachable

#### Scenario: Non-deterministic pair
- **WHEN** two transitions leave state `idle` on input `knock`
- **THEN** the draft is invalid, naming `idle` and `knock`, and the feedback says to model chance as an input

### Requirement: Every machine gets a machinist check
After a draft's local checks pass, the `machinist` role SHALL read the idea and its machine and answer a `MachineCheck`: `machine_passed`, and in `machine_findings` one `MachineFinding` for each fault, giving a `MachineFault` and a one-sentence `finding`. A check SHALL pass, with `machine_passed` true, exactly when `machine_findings` is empty. Its usage SHALL be added to the usage of the `Idea` or `GenerationFailure` it was made for.

#### Scenario: Passed check
- **WHEN** the machinist answers with empty `machine_findings`
- **THEN** the check is recorded on the idea with `machine_passed` true

#### Scenario: Contradictory answer
- **WHEN** the machinist answers `machine_passed` true with one finding, or false with none
- **THEN** the answer is rejected and the machinist retried once; a second contradictory answer fails the draw's check, recorded with reason `machinist answer invalid`

### Requirement: The machinist sees the idea, its machine and its draw
The machinist SHALL see the idea's statement, parts, card readings and machine, the draw's cards with their notes, and the `Reading`.

#### Scenario: Machinist prompt
- **WHEN** the machinist is called for a draft at reading `loose`
- **THEN** its prompt holds the draft's statement, parts and machine and each drawn card's id and note, and its system prompt names the reading and holds the machinist's guidance for it

### Requirement: A machine must do the idea's work
The machinist SHALL find these faults:
- `incoherent`: the transitions do not do what the states, inputs and outputs say;
- `not_load_bearing`: the idea's `behavior` does not come from the machine, so removing the machine leaves the idea unchanged;
- `trivial`: the machine is a single switch or a fixed sequence that no input changes.

`reskin` and `artifact_as_subject` are defined with sources and historical cards.

#### Scenario: Findings name their faults
- **WHEN** the machinist rejects a draft with a `reskin` finding and a `human_executed` finding
- **THEN** the retry's feedback lists each fault with its one-sentence finding

### Requirement: A person never runs the machine
The machinist SHALL find `human_executed` when a person carries out the transitions by following rules. People may supply inputs, but a mechanical, electrical or software machine SHALL run the transitions.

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

### Requirement: A historical card is never the subject
The generator's and mutator's system prompts SHALL say that a historical-artifact card gives a mechanism, an encoding or a metaphor to build with and is never the idea's subject: the idea does not rebuild, re-stage, screen or perform the artifact. An idea whose `subject` is a historical-artifact card itself SHALL fail the machinist's check with an `artifact_as_subject` finding.

#### Scenario: Artifact as subject is rejected
- **WHEN** an idea's subject is "a candlelit church zoetrope" from a draw holding `zoetrope`
- **THEN** the machinist's check fails with an `artifact_as_subject` finding

### Requirement: Each reading says what a historical card gives
Each reading's guidance SHALL say what a historical-artifact card means at that reading:
- `literal`: the card means the artifact's actual mechanism (Oramics is an optical waveform drawn on film and read by a photocell), not its story or look;
- `loose`: the mechanism's principle, carried into other material;
- `metaphorical`: what the artifact evokes, while the machine stays the real thing being built.

#### Scenario: Literal guidance names the mechanism
- **WHEN** a generator prompt is rendered with reading `literal`
- **THEN** it contains the rule that a historical card is never the subject and the literal guidance's mechanism wording

### Requirement: The machinist is a versioned role file
The `machinist` role SHALL be defined by `prompts/machinist.yaml`, validating as a `Role` with guidance for every `Reading` and `max_searches` 0. Its guidance SHALL say how strictly to read card mechanisms at that reading. The machinist SHALL NOT share both `model` and `persona` with the generator.

#### Scenario: Machinist role loads
- **WHEN** `prompts/machinist.yaml` is loaded
- **THEN** it yields a `Role` named `machinist` with guidance for `literal`, `loose` and `metaphorical`, and `max_searches` 0

#### Scenario: Unpriced machinist
- **WHEN** the machinist names a model with no entry in the price table
- **THEN** the generation is rejected naming the model, and no API call is made
