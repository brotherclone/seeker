## MODIFIED Requirements

### Requirement: Tournament ontology is published in the LinkML schema
The schema SHALL define the classes `AxisVerdict`, `Comparison`, `Rating` and `Tournament` and the enum `ScoreAxis`. Each SHALL have a description and a matching Python model or enum that passes the conformance test. `ScoreAxis` SHALL have exactly the values `novelty`, `feasibility` and `promise`. `Tournament` SHALL have a `both_orders` slot that defaults to false, and an optional `max_survivors_per_family` slot, so older tournaments still load.

#### Scenario: Ontology lints and conforms
- **WHEN** the schema is linted and the conformance test runs
- **THEN** both pass for every new class and enum

#### Scenario: Older tournaments still load
- **WHEN** `debates/2026-11-14-round-1-literal.yaml`, written without `both_orders`, is loaded
- **THEN** it loads, its tournament has `both_orders` false, and its ratings recompute exactly

#### Scenario: Tournaments without a family cap still load
- **WHEN** `debates/2026-12-16-round-10-literal.yaml`, written without `max_survivors_per_family`, is loaded
- **THEN** it loads with no cap, and its survivors recompute unchanged

### Requirement: Survivors are the top three by promise
The tournament SHALL name as survivors the three entrants with the highest `promise` rating, taking at most `max_survivors_per_family` from one family. Ties SHALL be broken by promise wins, then by position. When the cap leaves slots empty, they SHALL go to the best skipped entrants. With no cap, or fewer than three entrants, the rule is unchanged. Each survivor SHALL be reported with all three axis ratings.

#### Scenario: Survivors chosen
- **WHEN** a 10-entrant tournament with no family cap finishes
- **THEN** the run records exactly three survivor positions, ordered by promise rating

#### Scenario: One family is capped
- **WHEN** a 17-entrant tournament with a cap of 1 finishes, its top five by promise are all of founder round 1 position 10, and the two fresh ideas rank sixth and ninth
- **THEN** the survivors are the top-rated entrant of that family, then the fresh ideas in promise order

#### Scenario: Too few families
- **WHEN** a tournament with a cap of 1 has entrants from only two families
- **THEN** the best of each family survives, and the third slot goes to the best remaining entrant by promise

### Requirement: The report shows each entrant's lineage
For a mutated generation, each entrant in the report SHALL show its `Lineage`, and each child whether it outrated its parent on promise. A carried idea that the run debated afresh SHALL be marked as debated again. A fresh idea SHALL read `fresh draw`. An entrant rated above the lowest survivor but skipped because its family was full SHALL be marked as passed over.

#### Scenario: Report from a mutated round
- **WHEN** the report is rendered for a debate of a mutated generation
- **THEN** every child shows its parent's position, its kind (`reworking` or `card_swap`), and whether its promise rating is above its parent's, and every carried parent is marked `carried`

#### Scenario: Carried idea debated again
- **WHEN** the report is rendered for a run that debated carried position 13 (parent 10) afresh
- **THEN** its lineage reads `carried #10, debated again`

#### Scenario: Fresh and passed-over entrants
- **WHEN** the report is rendered for a run with fresh positions 16 and 17 and a cap that skipped positions 4 and 7
- **THEN** positions 16 and 17 read `fresh draw`, and positions 4 and 7 are marked as passed over for their family

## ADDED Requirements

### Requirement: An entrant's family comes from its founder
For survivor selection, an entrant's family SHALL be its `founder`. An entrant with no `founder` founds its own family, named by its generation's round and its position. A run SHALL record in its `Tournament` the `max_survivors_per_family` from config, default 1, and a resumed run SHALL keep the recorded value.

#### Scenario: Round-1 run
- **WHEN** a round-1 generation is debated with a cap of 1
- **THEN** every entrant is its own family, and the survivors are the top three by promise, as before

#### Scenario: Config changed during a run
- **WHEN** a run stopped at its budget recorded a cap of 1, and config now says 2
- **THEN** the resumed run picks survivors with a cap of 1
