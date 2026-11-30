# round-viewer Specification

## Purpose

A local, read-only web app for reading a lineage. It answers two questions: whether last night's round ran and who survived, and, at review time, whether mutation is improving the ideas. It renders only the round export.

## Requirements

### Requirement: The viewer reads only the export
The viewer SHALL read `lineage.json` and `rounds/<n>.json` from the folder named by `SEEKER_VIEW_DATA`, and nothing else on disk. It SHALL validate each file against the generated JSON Schema before rendering. It SHALL compute no metric that the export does not hold.

#### Scenario: Folder not set
- **WHEN** `SEEKER_VIEW_DATA` is unset or names a folder with no `lineage.json`
- **THEN** every route shows one message naming the variable and the `uv run seeker-view export` command, and nothing else

#### Scenario: An export that fails the schema
- **WHEN** `rounds/3.json` does not validate against the JSON Schema
- **THEN** round 3's routes name the file and the first error, and the other rounds still render

### Requirement: The viewer never writes
The viewer SHALL write no file anywhere and offer no control that starts a run, edits a record or approves a round.

#### Scenario: Browsing every route
- **WHEN** every route is loaded in both themes
- **THEN** no file under the Seeker folders or the export folder has changed

### Requirement: Ratings are never combined
No screen SHALL show an overall, average or weighted rating, or sort ideas by anything but one `ScoreAxis`. The default sort SHALL be promise.

#### Scenario: Ranked list
- **WHEN** the round-4 view lists its non-surviving ideas
- **THEN** they are ordered by promise, each shows three separate ratings, and no combined figure appears

### Requirement: The lineage overview opens with the schedule
The `/` route SHALL show the `ScheduleSnapshot` first. After it comes one column per round, with these items for each:
- date;
- cost against the cap;
- three survivors with lineage tags;
- `ChildYield`;
- search and judge one-liners.

Last comes a family tree of survivors. The top navigation SHALL show a PENDING tag whenever a review is pending.

#### Scenario: Review pending
- **WHEN** the snapshot says a review is pending for round 6
- **THEN** the schedule panel is first on screen with the review link, and the nav shows PENDING

#### Scenario: First round
- **WHEN** the overview shows round 1
- **THEN** its children-over-parent slot reads "first round, no parents"

### Requirement: The family tree scales to twenty rounds
Up to six rounds, the tree SHALL draw a column of labelled boxes per round, with curved edges. Each edge's style marks reworking, card swap or carried. Past six rounds, it SHALL switch to the track view: one column per round, one lane per thread, review points marked. Clicking a node SHALL open that idea.

#### Scenario: Twenty rounds
- **WHEN** an export fixture holds 20 rounds
- **THEN** the overview draws the track view, and nothing scrolls sideways at 390 px except the tree

### Requirement: The round view ranks one round
The `/round/[n]` route SHALL show the following:
- previous and next links;
- a summary strip: cost, ideas competing and failed, rulings, and children bred and beating their parent;
- three survivor cards: final statement, cards with axis tags, three rating gauges, severities in prosecutor, skeptic, taste-critic order, outcome, and an inherited note;
- the rest ranked by promise, then generation failures and withdrawn ideas;
- a panel with `JudgeHealth` and `SearchHealth`.

#### Scenario: Round 4
- **WHEN** Gabe opens `/round/4`
- **THEN** it shows three survivor cards and the other rated ideas ranked by promise, then position 7's failure reason and any withdrawn ideas

### Requirement: Idea detail shows the whole debate
The `/round/[n]/idea/[pos]` route SHALL show the following:
- the final statement in full, with the original in a disclosure;
- subject, behavior and rationale;
- each card with its reading;
- each critique beside the reply that answers it;
- each rating with its `AxisRank`, plus the idea's rulings in both orders;
- the lineage chain back to round 1, and its children in the next round.

Text SHALL never be truncated on this route.

#### Scenario: A carried idea
- **WHEN** Gabe opens an idea whose `carried_from` is set
- **THEN** an INHERITED banner names the round it came from, and the prosecutor's original text is shown unaltered

#### Scenario: A missing critic
- **WHEN** an idea lists `taste_critic` as giving no valid critique
- **THEN** a dotted empty slot reading "no valid answer" stands where that critique would be

### Requirement: The review screen frames the sign-off
The `/review` route SHALL show the following:
- the question to decide;
- the head's three survivors;
- trends per round for mutation yield, survivor turnover and cost;
- the arguments for and against signing off;
- the exact `seeker-schedule approve` command with a copy button;
- the last `review_note`.

#### Scenario: Copy the command
- **WHEN** Gabe presses the copy button on `/review` with round 4 as head
- **THEN** the clipboard holds `uv run seeker-schedule approve debates/2026-11-24-round-4-literal.yaml --note ""`

### Requirement: Every edge case has a rendered state
The viewer SHALL render a distinct state for each of these cases:
- a withdrawn idea;
- a generation failure;
- a carried idea;
- a role failure;
- no citations;
- a round stopped at the cap;
- a round still running;
- a review pending with nothing new;
- the first round;
- search not recorded;
- long text.

Where a value is absent from the export, it SHALL say "not in records" rather than invent one.

#### Scenario: Search not recorded
- **WHEN** a round's `SearchHealth` is absent
- **THEN** its search health reads "broken (no data)", not zero

#### Scenario: Stopped at the cap
- **WHEN** a round's status is `stopped_at_cap`
- **THEN** it is marked unfinished, shows its partial rulings and "resumes at next trigger", and its cost bar is dashed

#### Scenario: Running
- **WHEN** a round's status is `running`
- **THEN** it shows its ideas so far and no survivors

### Requirement: The viewer serves desktop and phone, light and dark
Every route SHALL render at 1440 px and at 390 px, in a light and a dark theme. The theme follows `prefers-color-scheme` unless a toggle saved in the browser overrides it. Text SHALL meet 4.5:1 contrast in both themes. Severity glyphs SHALL stay distinguishable in greyscale.

#### Scenario: Phone check-in
- **WHEN** Gabe opens `/` at 390 px in the dark theme
- **THEN** the schedule card comes first, then the latest round's survivors, then the rounds newest first, and nothing scrolls sideways

### Requirement: The viewer works without the font kit
When the Adobe Fonts kit id is missing or the kit fails to load, every route SHALL render in the fallback faces with no layout break.

#### Scenario: No kit id
- **WHEN** the viewer starts with no kit id configured
- **THEN** statements render in Source Serif 4 and figures in IBM Plex Mono
