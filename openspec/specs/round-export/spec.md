# round-export Specification

## Purpose

Turns a lineage's generation, debate, review and scheduled-run records into one validated JSON contract. Every metric the round viewer shows is derived here, once, from the ontology.

## Requirements

### Requirement: The export contract is published in the LinkML schema
The schema SHALL define the classes `LineageExport`, `RoundExport`, `IdeaEntry`, `LineageLink`, `ChildYield`, `AxisRank`, `ScheduleSnapshot`, `JudgeHealth`, `AxisBias`, `SeverityCount`, `OutcomeCount` and `SearchHealth`, and the enum `RoundStatus` with exactly the values `complete`, `running` and `stopped_at_cap`. Each SHALL have a description and a matching Python model or enum that passes the conformance test. A JSON Schema SHALL be generated from the schema.

#### Scenario: Ontology lints, conforms and generates
- **WHEN** the schema is linted, the conformance test runs and the generated files are rebuilt
- **THEN** all pass, and `schema/generated/seeker.schema.json` defines `LineageExport` and `RoundExport`

#### Scenario: Judge health keeps its figures
- **WHEN** `JudgeHealth` is computed for the 2026-11-24 round-4 debate run after the move into the schema
- **THEN** its A-win shares, split pairs and severity counts equal those printed in `reports/2026-11-24-round-4-literal.md`

### Requirement: Export writes one lineage file and one file per round
`seeker-view export` SHALL write a `LineageExport` to `lineage.json` and one `RoundExport` per round to `rounds/<n>.json` in the configured `paths.views` folder. It SHALL create the folder if needed and remove round files for rounds that no longer exist. It SHALL print the folder and the rounds written.

#### Scenario: Four rounds on disk
- **WHEN** the literal lineage has finished rounds 1 to 4 and Gabe runs `uv run seeker-view export`
- **THEN** `lineage.json` and `rounds/1.json` to `rounds/4.json` are written, and each validates against the generated JSON Schema

### Requirement: Export follows one lineage
The export SHALL follow the lineage that ends at the head that `seeker-schedule` finds. It SHALL walk back from the head through each `MutationOrigin.parent_run_path` to round 1, and include each round's `Generation` and `DebateRun`. It SHALL skip records in scratch folders and generations of other readings.

#### Scenario: Round 1's other reading
- **WHEN** `generations/` holds both a literal and a metaphorical round-1 generation and the head is the literal round 4
- **THEN** the export's round 1 is the literal one, and the metaphorical generation appears nowhere

#### Scenario: A round in progress
- **WHEN** a round-5 generation mutated from the round-4 head exists and its debate run has not finished
- **THEN** `rounds/5.json` is written with `RoundStatus` `running`, its ideas and no survivors

### Requirement: Export reads the schedule workspace when one is configured
When a schedule workspace is configured, `seeker-view export` SHALL read the workspace's `seeker.yaml` and records and write to the workspace's `paths.views`, whichever checkout it runs in. Every path SHALL come from config.

#### Scenario: Export from the main checkout
- **WHEN** `SEEKER_SCHEDULE_WORKSPACE` names `~/Sites/seeker-schedule` and Gabe runs the export in the main checkout
- **THEN** the rounds come from the workspace's records, and the files are written under the workspace's views folder

### Requirement: Export is read-only toward the records
The export SHALL never create, change or delete a file outside the configured views folder.

#### Scenario: Records untouched
- **WHEN** an export runs over rounds 1 to 4
- **THEN** every file under the generations, debates, reports, reviews and runs folders is byte-identical before and after

### Requirement: Each idea carries its own record data
Each `IdeaEntry` SHALL hold the following:
- its position;
- the statement and the final statement;
- subject, behavior and rationale, with the revision's when revised;
- its cards, each with axis and `CardReading`;
- its home field and its `Lineage`;
- its three `Rating` values, or none if withdrawn;
- its survivor rank;
- its critiques with citations, and its replies and `DefenseOutcome`;
- `carried_from`.

#### Scenario: A revised idea
- **WHEN** a round-4 idea's defense ended `revised`
- **THEN** its entry holds both the original statement and the revision's statement, subject, behavior and rationale

#### Scenario: A withdrawn idea
- **WHEN** an idea's defense ended `withdrawn`
- **THEN** its entry has no ratings and no survivor rank, and it keeps its debate

### Requirement: Generation and role failures are exported, not dropped
Each `GenerationFailure` SHALL appear in its `RoundExport` with its position, verbatim reason and the `Lineage` it would have had. A debate with fewer than three critiques SHALL list the roles that gave no valid critique.

#### Scenario: Round 4 position 7
- **WHEN** round 4 is exported
- **THEN** its failures include position 7 with the "invalid after retry" reason

#### Scenario: A missing critic
- **WHEN** an idea's debate has prosecutor and skeptic critiques but none from the taste critic
- **THEN** its entry lists `taste_critic` as the role with no valid critique

### Requirement: Round cost is the sum of its records
A `RoundExport`'s cost SHALL be the generation's `estimated_cost_usd` plus the debate run's `estimated_cost_usd`, shown with the configured `budget_usd` as the cap. The debate run's `budget_usd` SHALL be exported as the budget left for the debate, not as the cap.

#### Scenario: Round 4 cost
- **WHEN** round 4 is exported
- **THEN** its cost is $4.64 against a $5.00 cap, and its debate budget is $4.12

### Requirement: Ranks are per axis and within a round
Each rated `IdeaEntry` SHALL carry one `AxisRank` per `ScoreAxis`: its place among that round's rated ideas on that axis alone, and the count of rated ideas. No value SHALL combine ratings across axes, and no rank or rating SHALL be compared across rounds.

#### Scenario: Round 4 position 14
- **WHEN** round 4 is exported
- **THEN** position 14 ranks 6th on novelty, 8th on feasibility and 1st on promise, each of 14

### Requirement: Children over parent is measured within a round
For each carried parent in round n, a `ChildYield` SHALL count that parent's non-carried children in round n and how many have a higher promise rating than the parent in round n. Round 1 SHALL have no `ChildYield`.

#### Scenario: Rounds 2 to 4
- **WHEN** rounds 1 to 4 are exported
- **THEN** the children beating their parent total 9 of 12 in round 2, 2 of 12 in round 3 and 0 of 11 in round 4, and round 1 reports none

### Requirement: Lineage links reach the root and mark held survivors
Each `IdeaEntry` with a `Lineage` SHALL have a `LineageLink` to its parent's round and position. Each survivor SHALL name its root ancestor: its family's founder, a round-1 idea or a fresh idea of a later round. A fresh survivor is its own root. A carried survivor SHALL name the earliest round of its carried chain as held since.

#### Scenario: Survivors since round 2
- **WHEN** rounds 1 to 4 are exported
- **THEN** every survivor from round 2 on has round 1 position 10 as its root ancestor, and round-4 position 14 has been held since round-2 position 3

#### Scenario: Fresh survivor
- **WHEN** round 13's fresh position 16 survives and rounds 1 to 14 are exported
- **THEN** in round 13 it is its own root and has no `LineageLink`, and its round-14 children name round 13 position 16 as their root ancestor

### Requirement: Survivor turnover counts new survivors
Each `RoundExport` after round 1 SHALL count its survivors whose `MutationKind` is not `carried`.

#### Scenario: Rounds 2 to 4
- **WHEN** rounds 1 to 4 are exported
- **THEN** survivor turnover is 3 in round 2, 2 in round 3 and 0 in round 4

### Requirement: Judge health and search health are exported per round
Each `RoundExport` with a tournament SHALL include its `JudgeHealth`, computed exactly as the round report computes it. `SearchHealth` SHALL be absent, not zero, when no prosecution recorded a search report.

#### Scenario: Round 4 judge health
- **WHEN** round 4 is exported
- **THEN** the A-win shares are 58%, 50% and 56% for novelty, feasibility and promise, and 10 to 12 of 63 pairs split

#### Scenario: Search not recorded
- **WHEN** rounds 1 and 2 are exported
- **THEN** their `SearchHealth` is absent

### Requirement: Rulings are exported in display order
Each `RoundExport` SHALL include every non-failed `Comparison` with its first and second positions and per-axis `AxisVerdict`. Each `IdeaEntry` SHALL name the comparisons it took part in.

#### Scenario: Both orders
- **WHEN** round 4, judged in both orders, is exported
- **THEN** it holds 126 comparisons, and a pair judged as 13-then-14 and as 14-then-13 appears as two comparisons with their own order

### Requirement: Round status is inferred from the records
A round's `RoundStatus` SHALL be:
- `complete` when its debate run's `StopReason` is `finished` and the tournament was not skipped;
- `stopped_at_cap` when its `StopReason` is `budget`;
- `running` otherwise.

Survivors SHALL be exported only for a `complete` round.

#### Scenario: Stopped at the cap
- **WHEN** a round's debate run has `stop_reason: budget` and a partial tournament
- **THEN** its status is `stopped_at_cap`, its partial comparisons are exported, and it has no survivors

### Requirement: The schedule snapshot is exported
`LineageExport` SHALL include a `ScheduleSnapshot` with the following:
- the last `ScheduledRun`, with its `ScheduleOutcome`, times and cost, plus any failure message;
- the next due time;
- whether the head waits at a review point without a `ReviewSignOff`;
- the next review round;
- the total estimated spend of all non-discarded `ScheduledRun` records.

#### Scenario: Review pending
- **WHEN** the head is round 6, `review_every` is 3 and no sign-off approves it
- **THEN** the snapshot says a review is pending for round 6

#### Scenario: No scheduled runs
- **WHEN** the runs folder is empty
- **THEN** the snapshot has no last trigger and says so, and the export still succeeds

### Requirement: The review state names the sign-off command
`LineageExport` SHALL include the head's debate run path as the `seeker-schedule approve` argument, and the `review_note` of the most recent `ReviewSignOff`.

#### Scenario: After the round-3 sign-off
- **WHEN** round 4 is the head and round 3 was signed off on 2026-11-23 with no note
- **THEN** the export names `debates/2026-11-24-round-4-literal.yaml`, and has no last review note

#### Scenario: A later sign-off with a note
- **WHEN** a later sign-off records the note "keep the obscura line"
- **THEN** the export carries that note

### Requirement: Export is deterministic and records its provenance
For the same records, the round files SHALL be byte-identical. Each `RoundExport` SHALL record the path and SHA-256 digest of every source record. `LineageExport` SHALL record the git commit and the time of the export.

#### Scenario: Run twice
- **WHEN** the export runs twice with no record changed
- **THEN** every `rounds/<n>.json` is byte-identical, and only `lineage.json`'s export time differs

### Requirement: Unreadable records fail the export loudly
If a record on the lineage fails validation, the export SHALL exit non-zero, name the file and the error count, and leave the previous export in place.

#### Scenario: A corrupt debate run
- **WHEN** the round-3 debate run fails `DebateRun` validation
- **THEN** the export names that file, exits non-zero, and the previous `lineage.json` and round files are unchanged
