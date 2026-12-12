# Spec Delta

## ADDED Requirements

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

## REMOVED Requirements

### Requirement: Generation ontology is published in the LinkML schema
**Reason**: Longer than 500 characters; split into requirements that each state one behavior.
**Migration**: See "Generation classes are published in the LinkML schema" and the requirements added after it in this delta. No behavior changes.

### Requirement: Locations, prices and credentials come from config
**Reason**: Longer than 500 characters; split into requirements that each state one behavior.
**Migration**: See "Locations and prices come from config" and the requirements added after it in this delta. No behavior changes.

### Requirement: An idea's machine is well formed
**Reason**: Longer than 500 characters; split into requirements that each state one behavior.
**Migration**: See "A machine gives its substrate, states, signals and transitions" and the requirements added after it in this delta. No behavior changes.

### Requirement: The machinist checks every machine
**Reason**: Longer than 500 characters; split into requirements that each state one behavior.
**Migration**: See "Every machine gets a machinist check" and the requirements added after it in this delta. No behavior changes.

### Requirement: Historical cards are read as mechanism or metaphor
**Reason**: Longer than 500 characters; split into requirements that each state one behavior.
**Migration**: See "A historical card is never the subject" and the requirements added after it in this delta. No behavior changes.
