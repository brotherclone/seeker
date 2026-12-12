# idea-debate Specification

## Purpose
Puts every `Idea` of a `Generation` through one round of adversarial debate: three critics argue that it has been done, can't be built, or is boring, and an advocate answers them. Each `Debate` is recorded with its citations, usage and cost, so the tournament judges ideas that have already been attacked and defended.

## Requirements

### Requirement: Debate ontology is published in the LinkML schema
The schema SHALL define:
- the classes `Citation`, `Critique`, `Reply`, `Defense`, `IdeaRevision`, `Debate`, `DebateFailure`, `RoleDigest`, `DebateRun`, `SearchReport` and `SearchError`;
- the enums `CritiqueTarget`, `Severity`, `DefenseMove` and `DefenseOutcome`.

`Debate.carried_from`, `Critique.search`, `IdeaRevision.machine` and `IdeaRevision.machine_check` SHALL be optional. Each element SHALL have a description and a matching Python model or enum that passes the conformance test.

#### Scenario: Ontology lints and conforms
- **WHEN** the schema is linted and the conformance test runs
- **THEN** both pass for every new class and enum

#### Scenario: Debate records are schema instances
- **WHEN** a `DebateRun` record written by the debate command is validated against the schema with `DebateRun` as the target class
- **THEN** validation passes

#### Scenario: Records without search reports still load
- **WHEN** `debates/2026-11-14-round-1-literal.yaml` and `debates/2026-11-16-round-2-literal.yaml` are loaded
- **THEN** both load, and no critique in them has a `search`

#### Scenario: Revisions without machines still load
- **WHEN** `debates/2026-11-24-round-4-literal.yaml` is loaded
- **THEN** it loads, and no revision in it has a machine

### Requirement: Critic roles are versioned YAML files
The roles `prosecutor`, `skeptic` and `taste_critic` SHALL each be defined by a YAML file in `prompts/` that validates as a `Role`. No two critic roles SHALL share both `model` and `persona`.

#### Scenario: Critic roles load
- **WHEN** the three critic role files are loaded
- **THEN** each yields a `Role` with its `role_name`, and the three differ in model or persona

#### Scenario: Identical critics are refused
- **WHEN** the skeptic and taste critic files name the same model and persona
- **THEN** the debate is rejected before any call, naming both files

### Requirement: Every idea faces three critiques
For each `Idea` in the `Generation` that is not carried from a parent run, the debate SHALL obtain exactly one `Critique` from each of `prosecutor`, `skeptic` and `taste_critic`. Each critic SHALL see the idea's statement, its parts, its card readings, its `StateMachine` when it has one, the draw's cards and the `Reading`. It SHALL NOT see the other critiques or the idea's `MachineCheck`.

#### Scenario: Three independent critiques
- **WHEN** a debate runs on an idea
- **THEN** its `Debate` holds one `Critique` per critic role, and no critic's prompt contains another critic's text

#### Scenario: Critics see the machine
- **WHEN** a critic prompt is rendered for an idea with a machine
- **THEN** it contains the machine's substrate and every state, input, output and transition, and none of the machinist's findings

#### Scenario: Idea from an older generation
- **WHEN** a debate runs on a generation recorded before ideas had machines
- **THEN** each critic prompt says the idea has no machine, and the debate runs as before

#### Scenario: One critic fails
- **WHEN** the skeptic's critique is recorded as a `DebateFailure`
- **THEN** the advocate still answers the two remaining critiques, and the idea still enters the tournament; the command output and the survivors report note that it faced only two critiques

#### Scenario: Advocate fails
- **WHEN** the advocate's defense is recorded as a `DebateFailure`
- **THEN** the idea has no `Debate` and does not enter the tournament, and the critiques it faced are kept on the advocate's `DebateFailure` as `discarded_critiques`, so their cost stays recorded

### Requirement: A critique names its target, severity and failure
Each `Critique` SHALL give:
- a `CritiqueTarget`, saying which part of the idea fails: `subject`, `behavior`, `rationale`, `machine`, a card reading, or the constraint;
- a `Severity` (`fatal`, `serious` or `minor`);
- a one-sentence `failure`;
- an `argument`.

A critique whose `failure` is missing, longer than one sentence, or only restates the idea SHALL be rejected and retried once, then recorded as a `DebateFailure`.

#### Scenario: Vague critique is retried
- **WHEN** the skeptic answers with `failure` "This might be hard to build."
- **THEN** the answer is rejected as not naming a specific failure, and the skeptic is asked again with that feedback

#### Scenario: Retry also fails
- **WHEN** the retried answer is still invalid
- **THEN** the debate records a `DebateFailure` for that idea and role, with the reason and the usage spent

### Requirement: A critique targets the machine only when there is one
A critique MAY target `machine` when the idea has a `StateMachine`. A critique targeting `machine` for an idea with no machine SHALL be rejected and retried once, then recorded as a `DebateFailure`, as a vague critique is.

#### Scenario: Critique of the machine
- **WHEN** the skeptic targets `machine`, saying the capacitive strip cannot resolve 64 table positions through a glove
- **THEN** the critique is accepted with target `machine`

### Requirement: The prosecutor reads the catalog before searching
Before calling the model, the prosecutor SHALL run the offline prior-art check for the idea's draw against the vault's works catalog. It SHALL include every hit in its prompt: the `WorkId`, the title, the shared cards, and whether the hit is full.

#### Scenario: Catalog hit is offered
- **WHEN** a captured work links two of the draw's cards
- **THEN** the prosecutor's prompt names that work and its shared cards

#### Scenario: Empty catalog
- **WHEN** the catalog has no works sharing two of the draw's cards
- **THEN** the prompt says the catalog has no prior art for this draw, and the prosecutor still runs

### Requirement: Prosecutor searches are capped and counted
The prosecutor SHALL use web search at most `max_searches` times per idea. The searches made SHALL be recorded in the critique's `Usage` as `web_search_requests`. A role with `max_searches` 0 SHALL NOT be offered the tool.

#### Scenario: Searches are counted
- **WHEN** the prosecutor runs two web searches for an idea
- **THEN** its critique's usage shows `web_search_requests: 2`

#### Scenario: Cap is enforced
- **WHEN** the prosecutor role sets `max_searches: 3`
- **THEN** no prosecutor call is sent with a search limit above 3

### Requirement: The search tool follows the model backend
On the `api` backend, the prosecutor SHALL use the tool version its role file names in `search_tool`, and the prosecutor role file SHALL set `search_tool: basic`. On the `claude-cli` backend, it SHALL use Claude Code's WebSearch tool, whose version Claude Code chooses, and a search past `max_searches` SHALL be refused and recorded as a `SearchError` with `error_code` `max_uses_exceeded`.

#### Scenario: Tool version follows the role file
- **WHEN** the prosecutor role sets `search_tool: basic` on the `api` backend
- **THEN** every prosecutor call offers the basic web search tool, with no code-execution filtering

#### Scenario: Cap is enforced under claude -p
- **WHEN** the prosecutor role sets `max_searches: 3` on the `claude-cli` backend and the model asks for a fourth WebSearch
- **THEN** the fourth is refused, the model answers from the results it has, and the critique's `SearchReport` holds a `SearchError` with `error_code` `max_uses_exceeded`

### Requirement: Prior-art critiques cite their evidence
A prosecutor `Critique` SHALL carry at least one `Citation` (a URL from its searches, or a `WorkId` from the catalog), or SHALL declare that no prior art was found. A critique that declares none SHALL have severity `minor`. Every cited URL SHALL be one the searches returned in that prosecution's calls, the retry included, and every cited `WorkId` SHALL exist in the catalog.

#### Scenario: Uncited claim of prior art
- **WHEN** the prosecutor claims severity `fatal` with no citations
- **THEN** the answer is rejected and retried, with feedback that prior-art claims need evidence

#### Scenario: Invented URL
- **WHEN** a citation's URL was not among the search results of any of that prosecution's calls
- **THEN** the answer is rejected and retried, naming the URL

#### Scenario: Nothing found
- **WHEN** the prosecutor finds no prior art
- **THEN** its critique declares none, carries no citations, and has severity `minor`

#### Scenario: Retry cites the first call's results
- **WHEN** the prosecutor's first answer is rejected, and its retry, which runs no new search, cites a URL that the first call's searches returned
- **THEN** the citation is accepted

### Requirement: Prosecutor findings are cached as works
For each cited URL with no matching `url` in the catalog, the debate SHALL write a new `Work` note to the vault's works folder with:
- `captured_by: prosecutor` and today's `captured_on`;
- the citation's title, its URL, and `kind: other`;
- `cards` limited to the cards of the idea's draw that the citation says the work embodies.

The debate SHALL NOT modify an existing note. A note whose file name is taken SHALL get a numeric suffix.

#### Scenario: New finding is captured
- **WHEN** the prosecutor cites a NIME paper whose URL is not in the catalog
- **THEN** a new note appears in `Works/` that loads as a valid `Work` with `captured_by: prosecutor`, and later catalog checks find it

#### Scenario: Known work is not duplicated
- **WHEN** the cited URL already belongs to a captured work
- **THEN** no note is written and the citation names that work's `WorkId`

#### Scenario: Card links stay inside the draw
- **WHEN** a citation says the work embodies a card that is not in the idea's draw
- **THEN** that card is left out of the note's `cards`

### Requirement: The advocate answers every critique
After the three critiques, the `advocate` role SHALL produce one `Defense` holding exactly one `Reply` per critique. Each `Reply` SHALL give a `DefenseMove` (`concede` or `rebut`) and an argument. The `Defense` SHALL end with one `DefenseOutcome`:
- `defended`: the idea is kept as stated;
- `revised`: an `IdeaRevision` is given;
- `withdrawn`: the advocate gives up the idea.

#### Scenario: Every critique gets a reply
- **WHEN** a defense answers only two of three critiques
- **THEN** it is rejected and retried, naming the critique left unanswered

#### Scenario: Conceding a fatal critique
- **WHEN** the advocate concedes a `fatal` critique and gives no revision
- **THEN** the outcome must be `withdrawn`, and any other outcome is rejected

### Requirement: A revision keeps the idea form and the draw
An `IdeaRevision` SHALL restate the idea in the same "a/an X that does Y because Z" form, with `subject`, `behavior` and `rationale`. It SHALL be validated by the same rules as a generated `Idea`. The revision SHALL still use the same three cards and satisfy the constraint card.

#### Scenario: Revision breaks the form
- **WHEN** a revision's statement is two sentences
- **THEN** the defense is rejected and retried with the form rule as feedback

#### Scenario: Revised idea is what gets judged
- **WHEN** a defense has outcome `revised`
- **THEN** the debated idea's final statement and machine are the revision's, and the original is kept in the record

### Requirement: A revision restates and rechecks the machine
When the debated idea has a machine, the revision SHALL restate its `StateMachine`, changed or not. That machine SHALL pass the local machine checks and the `machinist`, and the passing `MachineCheck` SHALL be recorded on the revision. A revision whose machine fails either SHALL be rejected and the defense retried once with the problems or findings, then recorded as the advocate's `DebateFailure`. The machinist's usage SHALL be counted on the `Defense` or the failure.

#### Scenario: Revision drops the machine
- **WHEN** an idea with a machine is revised and the revision gives none
- **THEN** the defense is rejected and retried, naming `machine`

#### Scenario: Revision reskins
- **WHEN** a revision's machine is passed to the machinist and rejected as a `reskin`
- **THEN** the defense is retried once with that finding, and recorded as the advocate's `DebateFailure` if the retry is rejected too

### Requirement: Debate runs record their provenance
A `DebateRun` SHALL record:
- the path and SHA-256 of the `Generation` file it debated;
- a `RoleDigest` for every role file it used;
- the catalog digest at start;
- the git commit, the start time and the tournament seed;
- every `Debate` and `DebateFailure`, in position order.

Ideas the `Generation` recorded as failures SHALL NOT be debated.

#### Scenario: Provenance is complete
- **WHEN** a debate run finishes
- **THEN** its record names the generation file digest and a `RoleDigest` for each of the five debate roles, and the generator's digest stays readable from the pinned `Generation`

### Requirement: Debate runs are written incrementally and can be resumed
When writing to a file, the run SHALL save the `DebateRun` after each `Debate` and after each `Comparison`. Rerunning with the same output path and the same generation digest, role digests and seed SHALL skip finished work and continue. Any mismatch SHALL be rejected, naming the field. The catalog digest MAY differ on resume, because the run's own captured works change it.

#### Scenario: Resume after interruption
- **WHEN** a run is interrupted after 5 of 12 debates and rerun with the same output path
- **THEN** only ideas 6 to 12 are debated before the tournament starts

#### Scenario: Changed role file
- **WHEN** the skeptic role file is edited between the first run and the resume
- **THEN** the resume is rejected, naming the `skeptic` role digest

### Requirement: Runs stop at their budget
A run SHALL check its estimated cost before starting each debate and each comparison, and SHALL stop without starting it once the cost has reached its budget. The overshoot is therefore at most one debate or comparison, and every call made stays recorded. The budget is `budget_usd` from config, or `--budget` on the command line. A stopped run SHALL be saved with its stop reason and SHALL be resumable with a higher budget.

#### Scenario: Budget reached
- **WHEN** a run with a $1.00 budget has spent $1.02 after its seventh debate
- **THEN** no further call is made, the record says it stopped at the budget, and the command exits with a distinct status

#### Scenario: Resume with more budget
- **WHEN** that run is resumed with `--budget 3`
- **THEN** it continues from debate 8

### Requirement: Debate usage and cost are recorded per model
Each `Critique`, `Defense` and `DebateFailure` SHALL record the `model` it ran on and its `Usage`. The `DebateRun` SHALL carry the total `Usage` and an estimated cost. That cost SHALL be the sum of each record's usage priced at its own model's rates, plus its web searches at the per-search price. Any role whose model is unpriced SHALL be rejected before any call.

#### Scenario: Mixed-model totals
- **WHEN** a run uses Haiku for the skeptic and Opus for the advocate
- **THEN** each call's cost uses its own model's prices, and the run total equals their sum plus searches

### Requirement: Command-line debate
The system SHALL provide a `seeker-debate` command. It takes a recorded `Generation` file, writes to `--out PATH` or `--scratch` (`debates/scratch/`, git-ignored), and accepts `--seed` and `--budget`. It SHALL print one line per debate (outcome and the three severities) and a summary of tokens, searches and estimated cost. `--dry-run` SHALL render every debate prompt, report how many calls and comparisons the run would make, make no API call, and need no API key.

#### Scenario: Dry run
- **WHEN** `seeker-debate generations/2026-11-04-round-1-literal.yaml --dry-run` runs
- **THEN** it prints the critic prompts for all 12 ideas and the planned comparison count, and makes no API call

#### Scenario: Debate only
- **WHEN** it runs with `--no-tournament`
- **THEN** it debates every idea and stops before any comparison, leaving a record that a later run can resume into the tournament

### Requirement: A carried idea copies its parent's debate
When a mutated `Generation` holds an `Idea` with `Lineage` of kind `carried`, the debate run SHALL copy that parent's `Debate` from the parent run named in the generation's `MutationOrigin`. The copy is identical except for its position and a `carried_from` slot holding the parent position. Copying SHALL make no model call and add no usage. The parent run's file SHALL match the pinned SHA-256, or the run SHALL be refused before any call.

#### Scenario: Parent debate copied
- **WHEN** `seeker-debate` runs on a mutated generation whose position 13 carries parent 10, and parent 10's prosecution has a `SearchReport` with results and no errors
- **THEN** the run's debate at position 13 has parent 10's critiques, defense and final statement, `carried_from` 10, and no call is made for it

#### Scenario: Parent run changed
- **WHEN** the parent run's file no longer matches the digest in the generation's `MutationOrigin`
- **THEN** the debate run is refused, naming the parent run digest, and no call is made

#### Scenario: Dry run counts only children
- **WHEN** `seeker-debate --dry-run` runs on a mutated generation of 12 children and 3 carried parents whose prior art was checked
- **THEN** it renders critic prompts for the 12 children only, and plans the tournament for 15 entrants

### Requirement: A carried idea with unchecked prior art is debated again
When the run's prosecutor role searches, a parent `Debate` whose prior art is unchecked SHALL NOT be copied. The run SHALL debate that idea afresh, as it debates a child, with no `carried_from`. Prior art is unchecked when the debate has no prosecutor `Critique`, when that critique has no `SearchReport`, when its `SearchReport` holds a `SearchError`, or when it declares no prior art found from searches that returned no results.

#### Scenario: Parent search never recorded
- **WHEN** position 14 carries a parent whose prosecutor critique has no `SearchReport`, as the round-2 Kriegsspiel requiem's does
- **THEN** the run debates position 14 with all three critics and the advocate, its debate has no `carried_from`, and its usage is charged to the run

#### Scenario: Parent search failed
- **WHEN** a carried parent's prosecutor `SearchReport` holds a `SearchError` with code `max_uses_exceeded`
- **THEN** that idea is debated afresh rather than copied

#### Scenario: Dry run names carried ideas debated again
- **WHEN** `seeker-debate --dry-run` runs on a mutated generation of 12 children and 3 carried parents whose prior art is unchecked
- **THEN** it names each of the 3 as debated again, renders critic prompts for all 15, and counts 15 debates and 0 carried

### Requirement: Each search outcome is recorded
Every critique from a role that searches SHALL carry a `SearchReport`. It gives the number of search results the call returned (`results_returned`), and a `SearchError` for each search that failed. Each `SearchError` gives an `error_code` and an `error_message`. A failure SHALL be recorded, never dropped, whether the search tool returned an error or code running the searches stopped with an error. Critiques from roles that do not search SHALL have no `SearchReport`.

#### Scenario: Results counted
- **WHEN** the prosecutor's two searches return 9 results each
- **THEN** its critique's `SearchReport` shows 18 results returned and no errors

#### Scenario: Search limit exceeded
- **WHEN** a search in the prosecutor's call returns an error with code `max_uses_exceeded`
- **THEN** the critique's `SearchReport` holds a `SearchError` with `error_code` `max_uses_exceeded`

#### Scenario: Search code failed
- **WHEN** code running the prosecutor's searches stops with "Server tool use limit exceeded during code execution."
- **THEN** the critique's `SearchReport` holds a `SearchError` with `error_code` `search_code_failed` whose `error_message` is that text

#### Scenario: Non-searching critic
- **WHEN** the skeptic's critique is recorded
- **THEN** it has no `SearchReport`

### Requirement: A failed searching role keeps its search reports
When a role that searches produces no valid answer, its `DebateFailure` SHALL carry the `SearchReport` of every call it made, the failed call excepted.

#### Scenario: Retry call fails
- **WHEN** the prosecutor's first answer, whose searches returned 9 results and one `max_uses_exceeded` error, is rejected, and the retry's model call fails
- **THEN** the prosecutor's `DebateFailure` has a `SearchReport` showing 9 results returned and that `SearchError`

### Requirement: Search health is printed after a run
The `seeker-debate` run summary SHALL give the number of prosecutions whose searches returned at least one result, out of all prosecutions in the run, and the number that recorded a `SearchError`.

#### Scenario: Summary line
- **WHEN** a run of 12 debates ends in which 11 prosecutions returned results and 1 recorded an error
- **THEN** the summary includes "prior-art search: 11 of 12 with results, 1 with errors"
