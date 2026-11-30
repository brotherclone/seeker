# Design

## Context

- **The design is final.** Claude Design delivered the "Seeker Round Viewer — build handoff (Next.js)" doc (https://claude.ai/artifact/BBP95vrqHebSuxMnVPN9iX) and its canvas (https://claude.ai/artifact/UihZn8RBMUfoiovJXSENdY). They fix the screens, the tokens, the type and the encodings, and they are the source of truth for layout and tone. The handoff's data section asks for the model and every metric in TypeScript. This design replaces that part only. See proposal.md for why.
- **The records are on disk.**
  - Generations, debates, reviews and scheduled-run records are YAML files.
  - They already validate as `Generation`, `DebateRun`, `ReviewSignOff` and `ScheduledRun`.
  - Since pin-schedule-workspace, new rounds land in the schedule workspace, `~/Sites/seeker-schedule`, not the main checkout.
- **Some logic exists already.**
  - `LineageRecords` in `seeker/schedule/lineage.py` finds the head, the round in progress and the sign-offs.
  - `JudgeHealth` in `seeker/debate/health.py` computes position bias, split pairs, severities, outcomes and search health for the Markdown report.
  - `SurvivorReport` in `seeker/debate/report.py` works out lineage tags and children per parent.
- **The handoff's open questions are answered by the real round-4 records:**
  - **Card readings:** `Idea.card_readings[].interpretation`.
  - **Subject, behavior and rationale:** present on every generation idea, and on `IdeaRevision` when an idea is revised.
  - **Full rulings:** `Tournament.comparisons`, each with `first`, `second` and `AxisVerdict`s, plus `both_orders`.
  - **Budget:** `DebateRun.budget_usd` is the budget left for the debate after mutation ($5.00 − $0.88 = $4.12), not the cap.
  - **Round status:** inferred from `stop_reason`.
  - **Schedule state:** the `ScheduledRun` records, plus the cadence and gate that `seeker-schedule` computes.

## Goals / Non-Goals

**Goals:**
- One place for every derived figure: Pydantic models mirroring LinkML, unit-tested in Python against the real rounds 1–4.
- A viewer that cannot drift from the ontology. Its types are generated, and it validates every export.
- Check-ins that work the morning after a round with no manual step.

**Non-Goals:**
- Approving from the UI, or any write path.
- Reaching the viewer from the phone over the network. It runs on the Mac. See Open Questions.
- A static-site deploy. Pages stay statically renderable so it can come later.
- Rendering the `loose` and `metaphorical` lineages. The exporter follows the one lineage the scheduler advances.

## Decisions

### 1. Derivations live in a Python exporter; the viewer only renders

`seeker-view export` writes JSON, and the Next.js app reads it.

**Alternatives considered:**
- **The handoff's TypeScript loader with zod and `derive.ts`.** It would duplicate the ontology in a second language with no conformance test, and re-implement `JudgeHealth` and the lineage walk. It breaks "ontology first".
- **A small Python HTTP API that the app calls.** It needs a second long-running process, and it works against `output: 'export'`.
- **Having the debate runner write the JSON during the run.** That would couple viewing to the engine, and the existing rounds would need a backfill anyway.

### 2. Schema changes, before the models that mirror them

These are added to `schema/seeker.yaml`, each with a description and slot URIs as usual. Names are final, and slot lists are a sketch for the implementer.

- **`RoundStatus` (enum):** `complete`, `running`, `stopped_at_cap`.
- **`AxisBias`, `SeverityCount`, `OutcomeCount`, `SearchHealth`, `JudgeHealth`:** these move from the Pydantic-only models in `seeker/debate/health.py`, keeping their figures. Six fields are renamed where their old names were already slots with other ranges, or would read badly beside an existing slot:
  - `AxisBias.axis` becomes `axis_name`, the existing `ScoreAxis` slot;
  - `JudgeHealth.axes` becomes `axis_biases`, because `axes` holds `AxisId`;
  - `JudgeHealth.severities` becomes `severity_counts`;
  - `JudgeHealth.outcomes` becomes `outcome_counts`;
  - `JudgeHealth.search` becomes `search_health`, because `search` holds `SearchReport`;
  - `SearchHealth.citations` becomes `citation_count`, because `citations` holds `Citation`.

  Kept unchanged: `a_wins`, `judged`, `splits` and `pairs`, and `prosecutions`, `with_results` and `with_errors`.
- **`AxisRank`:** `score_axis`, `rank` (1-based) and `rated_count`.
- **`LineageLink`:** `parent_round`, `parent_position` and `mutation_kind`, plus `swapped_axis` and `replaced_card` when set.
- **`IdeaEntry`:**
  - `position`, `statement`, `final_statement`, `subject`, `behavior`, `rationale` and `revision` (`IdeaRevision`);
  - `drawn_cards`, as `Card` plus axis;
  - `card_readings` (`CardReading`), `home_field` and `lineage` (`LineageLink`);
  - `ratings` (`Rating`, one per axis) and `axis_ranks` (`AxisRank`);
  - `survivor_rank`;
  - `critiques` (`Critique`), `replies` (`Reply`) and `defense_outcome`;
  - `missing_roles` (`RoleName`), `carried_from` and `comparison_indexes`.
- **`ChildYield`:** `parent_position`, `children` and `beat_parent`.
- **`RoundExport`:**
  - `round`, `reading`, `round_status`, `generated_at` and `debated_at`;
  - `generation_cost_usd`, `debate_cost_usd`, `debate_budget_usd` and `cap_usd`;
  - `ideas` (`IdeaEntry`), `failures` (`GenerationFailure` plus the would-be `LineageLink`), `comparisons` (`Comparison`) and `both_orders`;
  - `survivors`, `child_yields` (`ChildYield`), `survivor_turnover`, `root_ancestors`, `held_since` and `judge_health` (`JudgeHealth`);
  - `sources`, as path plus `Sha256Digest` per record.
- **`ScheduleSnapshot`:** `last_run` (`ScheduledRun`), `next_due_at`, `review_pending`, `next_review_round` and `total_spent_usd`.
- **`LineageExport`:**
  - `head_round`, `reading` and `rounds` (round numbers with status and date);
  - `schedule` (`ScheduleSnapshot`);
  - `approve_path`, `last_review_note`, `git_commit` and `exported_at`.

**As built (task 3.1):**
- **`IdeaEntry` holds the records whole.** It keeps `idea_record` (the generation's `Idea`) and `idea_debate` (the run's `Debate`, absent while undebated) instead of copying their slots. That keeps every record field, and avoids the existing `replies` cardinality of 1–3 for ideas not yet debated.
- **Four small classes were added:**
  - `DrawnCard`: card id, `card_name`, `card_axis` and `interpretation`;
  - `RoundPosition`: `round_number` and `position`, used by `root_ancestor` and `held_since`;
  - `FailureEntry`: `position`, `reason` and `lineage_link`;
  - `SourceRecord`: `record_path` and `record_digest`.
- **`round_number` is a new slot,** because the existing `round` has a minimum of 2.
- **The overview loads the round files.** `LineageExport` lists `round_numbers`, and the overview reads each round file rather than a duplicated per-round summary.
- **`slot_usage` overrides:** `git_commit` and `head_round` on `LineageExport`, and `ratings` on `IdeaEntry`, get wording for their export context.
- **`round_cost_usd`, `children_bred` and `children_beating` on `RoundExport`** (added in task 9.2). The round summary shows the round's cost and children over parent; those are sums, so the exporter writes them rather than the viewer adding fields up.
- **`review_point` and `signed_off` on `RoundExport`** (added in task 7.1). The track view marks review points, and the viewer computes nothing, so the export says which rounds are multiples of `review_every` and which a sign-off approves as they are now.

Root ancestor and held since are stored per idea, as round-and-position pairs. Ratings stay `Rating` values on separate axes, and no slot holds a combination.

Python models go in `seeker/ontology/view.py` and `seeker/ontology/health.py`. The derivations are classmethods and properties on those models, like `JudgeHealth.of` today:
- `AxisRank.within(round)`;
- `ChildYield.of(parent, ideas)`;
- `RoundStatus.of(run)`;
- `ScheduleSnapshot.of(log, state, cadence)`.

`seeker/debate/health.py` re-exports the moved models, so `SurvivorReport` doesn't change.

### 3. JSON Schema is generated, and TypeScript types come from it

`make schema` gains `gen-json-schema schema/seeker.yaml > schema/generated/seeker.schema.json`.
- **Types:** `viewer/` runs `json-schema-to-typescript` on it into `viewer/src/types/export.ts`. That file is committed, and a test fails if regenerating it gives a diff.
- **Validation:** at load, `ajv` validates `lineage.json` against `#/$defs/LineageExport` and each round file against `#/$defs/RoundExport`.

**Spike result (task 1.1):** `gen-json-schema` emits draft 2019-09 with every class under `$defs`, and needs no post-processing.
- **Validation:** use `ajv/dist/2019`, with `strict: false` because LinkML adds non-standard keywords such as `metamodel_version`, plus `ajv-formats`. The round-4 `DebateRun`, both as dumped by Pydantic and as raw YAML converted to JSON, validates against `#/$defs/DebateRun`.
- **Types:** `json-schema-to-typescript` needs `unreachableDefinitions: true` to emit every `$defs` entry. It gives one interface per class, such as `DebateRun` and `DebateFailure`.

**Alternative considered:** zod schemas generated from JSON Schema. That adds a generator, and `ajv` covers runtime validation by itself.

### 4. The exporter's shape

The new package `seeker/view/` holds:
- `exporter.py` with `LineageExporter(config)`;
- `cli.py` for `seeker-view export`, with the `seeker-view` entry point in `pyproject.toml`.

What the exporter does:
- **Lineage walk.** It starts from `LineageRecords.head()`. For each `DebateRun` it loads its `Generation`, then follows `MutationOrigin.parent_run_path` back to round 1. A round with no `mutation` is round 1. A round in progress is `LineageRecords.child_of(head)` plus `run_of`.
- **Workspace.** The `in_workspace(config)` redirect moves from `seeker/schedule/cli.py` to `seeker/schedule/workspace.py`, and both CLIs call it.
- **Output.** It writes to a temporary folder beside `paths.views`, then swaps it into place. A failure leaves the previous export in place. Round files dump in model field order with no timestamps, so they're byte-stable, and `exported_at` appears only in `lineage.json`.
- **Config.** `paths.views` defaults to `views` and is git-ignored, like `runs/`.

### 5. The scheduled trigger exports after writing its record

In `Scheduler.trigger`, after the `ScheduledRun` for `advanced` or `budget` is written and before the vault note, `LineageExporter(self.config).export()` runs inside its own try. The snapshot then includes the trigger that just ran. An exception becomes an "export failed: …" line in the `RunNote`, and the outcome and exit status are unchanged.

### 6. The viewer app

`viewer/` is a Next.js App Router app in TypeScript using React Server Components. Data is read with `fs` from `SEEKER_VIEW_DATA` at request time, behind `cache()`. There are no client data fetches and no server actions, so `output: 'export'` stays possible.
- **Styling:** CSS modules plus `src/styles/tokens.css`, with the handoff's tokens verbatim. There are no hex values in components, no Tailwind and no component library.
- **Fonts:**
  - the Adobe Fonts kit, through `<link>`, with `ADOBE_KIT_ID` in `viewer/.env.local`;
  - IBM Plex Sans, Source Serif 4 and IBM Plex Mono through `next/font/google`, as the interface face and the fallbacks.
- **Theme:** `prefers-color-scheme`, plus a toggle in `localStorage` that sets `data-theme` on `<html>`. A small inline script sets it before paint.
- **Toolchain:** Node 22 LTS, pinned in `.nvmrc` and `engines`, with npm and a committed `package-lock.json`.
- **Tests:**
  - Vitest for the loader and validation, and for formatting helpers such as roman numerals, `III#13` and cost formatting;
  - Playwright smoke tests for every route at 1440 and 390 px in both themes, plus a check that the copy button puts the exact command on the clipboard.
- **No derivation module.** Anything that looks like a metric is a bug, and belongs in the exporter.

### 7. Fixtures are made by the exporter

`tests/view_fixtures.py` builds synthetic record sets: a withdrawn idea, a role failure, `stopped_at_cap`, `running`, a review pending, and 20 rounds. `make view-fixtures` exports them, together with real rounds 1–4, into `viewer/fixtures/<case>/`. Every viewer fixture is therefore schema-valid output of the real exporter. The fixtures are git-ignored rather than committed: together they are about 16 MB of derived JSON, mostly the 20-round case. The viewer's tests need `make view-fixtures` run first, and the viewer README says so. The fixture checks from the handoff become Python unit tests against rounds 1–4.

### 8. Obsidian notes

- **New:**
  - `Decisions/2026-11-27 Round viewer stack and export.md`;
  - `Ontology/` notes for `LineageExport`, `RoundExport`, `IdeaEntry`, `LineageLink`, `ChildYield`, `AxisRank`, `ScheduleSnapshot`, `JudgeHealth`, `AxisBias`, `SeverityCount`, `OutcomeCount`, `SearchHealth` and `RoundStatus`.
- **Updated:**
  - `Notes/Round Viewer UI.md`, which links the design and the decision;
  - `Ontology/ScheduledRun.md`, for the export hook;
  - the `Seeker.md` hub.

## Risks / Trade-offs

- **[The handoff's figures may not match the records.]** The fixture checks came from `round-sample.json`, not from the YAML directly. → Tests assert what the records give. Any mismatch is reported to Gabe at the data-layer checkpoint, before any UI work.
- **[`gen-json-schema` output may not suit `ajv` or `json-schema-to-typescript`.]** Examples: how optional slots, enums or multivalued inlined classes come out. → Spike it first (task 1). If needed, post-process only in the Makefile and record it in the Decision.
- **[Node becomes a second toolchain on the Mac.]** → It's confined to `viewer/`. Nothing in the scheduled job needs Node, and the export is pure Python.
- **[A failed export at 02:00 leaves the viewer showing old data.]** → The `RunNote` says so, and `lineage.json`'s `exported_at` is shown in the nav.
- **[Moving the health models could change the round report.]** → They move unchanged, and the report test plus the round-4 figure check guard it.

## Migration Plan

1. Merge to `develop`, then run `workspace update` and `uv sync --project ~/Sites/seeker-schedule`. The `seeker-view` entry point is new.
2. Run `uv run seeker-view export` once and set `SEEKER_VIEW_DATA` in `viewer/.env.local` to the printed folder.
3. Run `npm ci` and `npm run dev` in `viewer/`.

**Rollback:** remove the trigger's export call. The views folder is derived and can be deleted.

## Open Questions

- **Phone check-ins over the LAN or a static export:** deferrable. The pages stay statically renderable either way.
- **The Adobe Fonts kit id:** Gabe supplies it. The fallbacks cover its absence.
