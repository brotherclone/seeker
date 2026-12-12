# Spec Delta

## ADDED Requirements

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

## REMOVED Requirements

### Requirement: Critiques name a specific failure
**Reason**: Longer than 500 characters; split into requirements that each state one behavior.
**Migration**: See "A critique names its target, severity and failure" and the requirements added after it in this delta. No behavior changes.

### Requirement: The prosecutor's web search is capped and metered
**Reason**: Longer than 500 characters; split into requirements that each state one behavior.
**Migration**: See "Prosecutor searches are capped and counted" and the requirements added after it in this delta. No behavior changes.

### Requirement: Revisions keep the idea form and the draw
**Reason**: Longer than 500 characters; split into requirements that each state one behavior.
**Migration**: See "A revision keeps the idea form and the draw" and the requirements added after it in this delta. No behavior changes.

### Requirement: Carried ideas keep their parent's debate
**Reason**: Longer than 500 characters; split into requirements that each state one behavior.
**Migration**: See "A carried idea copies its parent's debate" and the requirements added after it in this delta. No behavior changes.

### Requirement: Search outcomes are recorded
**Reason**: Longer than 500 characters; split into requirements that each state one behavior.
**Migration**: See "Each search outcome is recorded" and the requirements added after it in this delta. No behavior changes.
