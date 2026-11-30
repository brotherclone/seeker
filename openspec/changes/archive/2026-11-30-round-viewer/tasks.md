# Tasks

## 1. Spike: JSON Schema from LinkML

- [x] 1.1 Generate the JSON Schema from the current schema with `gen-json-schema`. Check three things:
  - `ajv` compiles it (it turned out to be draft 2019-09);
  - `json-schema-to-typescript` turns `$defs/DebateRun` into usable types;
  - a real `debates/2026-11-24-round-4-literal.yaml`, converted to JSON, validates against `#/$defs/DebateRun`.

  Run this in a scratch folder. Record any post-processing it needs in design.md decision 3 before going on.

## 2. Ontology: move the health models into the schema

- [x] 2.1 Add `AxisBias`, `SeverityCount`, `OutcomeCount`, `SearchHealth` and `JudgeHealth` to `schema/seeker.yaml` with their current fields. Give each class and slot a description, examples and a slot URI. Run `make schema`. Verify that `make lint` passes.
- [x] 2.2 Move the five models and their `of` methods into `seeker/ontology/health.py`, with full `Field` metadata, and export them from `seeker.ontology`. Make `seeker/debate/health.py` re-export them. Verify:
  - `tests/test_conformance.py` passes;
  - `tests/test_report.py` passes;
  - a new test shows that `JudgeHealth.of` for the round-4 debate run gives the A-win shares and split pairs printed in `reports/2026-11-24-round-4-literal.md`.
- [x] 2.3 Add vault `Ontology/` notes for the five classes, giving the definition, slots with ranges, and `[[wikilinks]]` to `DebateRun`, `Comparison` and `[[Seeker]]`. Verify that each links back to the hub.

## 3. Ontology: the export contract

- [x] 3.1 Add `RoundStatus`, `AxisRank`, `LineageLink`, `IdeaEntry`, `ChildYield`, `ScheduleSnapshot`, `RoundExport` and `LineageExport` to `schema/seeker.yaml` (design decision 2). Add the `gen-json-schema` step to `make schema`, and commit `schema/generated/seeker.schema.json`. Verify:
  - `make lint` passes;
  - regenerating the schema gives no diff;
  - the JSON Schema defines `$defs/LineageExport` and `$defs/RoundExport`.
- [x] 3.2 Add the Pydantic models in `seeker/ontology/view.py`, with full `Field` metadata, and export them. No derivation code yet. Verify that `tests/test_conformance.py` passes for every new class and enum.
- [x] 3.3 Add vault `Ontology/` notes for the eight new classes and the enum. Verify that each links back to `[[Seeker]]` and to the classes it holds.

## 4. Derivations on the models

- [x] 4.1 Add the lineage walk to `seeker/view/` (design decision 4). It starts from `LineageRecords.head()`, follows `MutationOrigin.parent_run_path` back to round 1, adds the round in progress, and skips scratch records and other readings. Verify with tests on `tests/schedule_fixtures.py` workspaces:
  - rounds 1–4 come out in order;
  - the metaphorical round-1 generation is excluded;
  - a mutated generation with no finished run becomes round 5 `running`.
- [x] 4.2 Add `RoundStatus.of`, round cost, and `IdeaEntry` assembly: statements, revision, cards with readings, lineage link, critiques, replies, `missing_roles` and `carried_from`. Verify with unit tests on the real round-4 records:
  - the cost is $4.64, against a $5.00 cap, with a debate budget of $4.12;
  - a revised idea holds both statements;
  - position 7's failure is exported verbatim;
  - a synthetic debate with no taste-critic critique lists `taste_critic`;
  - a `budget` stop reason gives `stopped_at_cap` with no survivors.
- [x] 4.3 Add `AxisRank`, `ChildYield`, survivor turnover, root ancestor and held since. Verify with unit tests on rounds 1–4:
  - position IV#14 ranks 6th on novelty, 8th on feasibility and 1st on promise (the handoff said 7th and 9th; the records give 6th and 8th of 14);
  - children over parent is 9/12 in round 2, 2/12 in round 3 and 0/11 in round 4, with none in round 1;
  - turnover is 3, 2 and 0;
  - every survivor from round 2 on has the root I#10;
  - IV#14 is held since II#3.

  If a figure differs from the handoff, assert the records' value and note the difference for task 4.6.
- [x] 4.4 Add `ScheduleSnapshot.of`, from the `RunLog`, the `LineageState` and the `Cadence`, plus the approve path and the last review note. Verify with tests:
  - a pending review at round 6;
  - an empty runs folder;
  - discarded records excluded from total spend;
  - after the 2026-11-23 sign-off, the approve path is round 4's debate run. That sign-off has no note, so the note is absent, and a later sign-off's note is carried.
- [x] 4.5 Add per-round `JudgeHealth` and the comparisons in display order, with `comparison_indexes` on each idea. Verify:
  - round 4 exports 126 comparisons;
  - round 4's A-win shares are 58, 50 and 56%;
  - rounds 1–2 have no `SearchHealth`.
- [x] 4.6 **Checkpoint for Gabe:** print the derived figures for rounds 1–4, plus any differences from the handoff's fixture checks, and wait for his go-ahead before any viewer UI work. The handoff requires this stop. Verify that Gabe has replied.

## 5. The export command

- [x] 5.1 Move `in_workspace` into `seeker/schedule/workspace.py` and keep `seeker-schedule` working with it. Add `paths.views` (default `views`) to `SeekerConfig` and `seeker.yaml`, and add `views/` to `.gitignore`. Verify:
  - `tests/test_schedule_cli.py` and `tests/test_schedule_workspace.py` pass;
  - a config test covers the new path.
- [x] 5.2 Add `LineageExporter.export()`: write to a temporary folder, swap it into place, remove stale round files, and dump round files byte-stable. Add `seeker-view export` and the `pyproject.toml` entry point. Verify with CLI tests:
  - rounds 1–4 written, each validating against the generated JSON Schema;
  - two runs give byte-identical round files;
  - every record folder is byte-identical before and after;
  - a corrupt debate run exits non-zero, names the file, and leaves the previous export in place;
  - with a configured workspace, the export reads and writes the workspace.
- [x] 5.3 Document `seeker-view export` and `paths.views` in a new `docs/viewing.md`. Verify that the documented commands run as written against a test workspace.

## 6. The scheduled trigger refreshes the export

- [x] 6.1 In `Scheduler.trigger`, after writing an `advanced` or `budget` record, run the export in its own try. Put an "export refreshed" or "export failed: …" line in the `RunNote` (design decision 5). Verify with trigger tests:
  - an advanced round writes `rounds/<n>.json`;
  - an export failure keeps the outcome `advanced` and exit status 0, and the note names the error;
  - `too_soon` runs no export.
- [x] 6.2 Update `docs/scheduling.md` and the vault `Ontology/ScheduledRun.md` for the export hook. Verify that both mention the views folder and the failure behaviour.

## 7. Viewer fixtures

- [x] 7.1 Add `tests/view_fixtures.py` to build these synthetic record sets: withdrawn, role failure, `stopped_at_cap`, `running`, review pending with nothing new, and 20 rounds. Add `make view-fixtures`, which exports them and real rounds 1–4 into `viewer/fixtures/<case>/`. Verify that every fixture file validates against the JSON Schema in a Python test.

## 8. Viewer scaffold

- [x] 8.1 Scaffold `viewer/` with Next.js App Router, TypeScript, Node 22 pinned in `.nvmrc` and `engines`, npm and `package-lock.json`, plus `.env.local.example` naming `SEEKER_VIEW_DATA` and `ADOBE_KIT_ID`. Verify that `npm ci` and `npm run build` succeed.
- [x] 8.2 Generate `src/types/export.ts` from the JSON Schema. Add the loader: read `SEEKER_VIEW_DATA` with `fs` behind `cache()`, validate with `ajv`, and show the "folder not set" and per-file schema-error states. Verify with Vitest:
  - the real fixture loads;
  - a missing folder gives the named message;
  - an invalid round file shows its first error while the other rounds load;
  - regenerating the types gives no diff.
- [x] 8.3 Add `tokens.css` verbatim from the handoff, the fonts (Adobe kit link plus the `next/font` fallbacks), the theme toggle with its before-paint script, and the top nav with the PENDING tag and `exported_at`. Verify with a Playwright check:
  - the nav renders in both themes;
  - with no kit id, Source Serif 4 and IBM Plex Mono are used;
  - no hex colour appears outside `tokens.css`, checked by a lint script.

## 9. Viewer screens

- [x] 9.1 Build the shared components: rating gauge, severity glyph, axis tag, lineage tag, outcome word and schedule-state tag. Verify with Vitest snapshots, plus a greyscale screenshot check that minor, serious and fatal stay distinguishable.
- [x] 9.2 Build `/round/[n]`: summary strip, survivor cards, the rest by promise, failures, withdrawn ideas, and the health panel. Verify with Playwright on the real fixture:
  - round 4 shows three survivors;
  - its ranking is by promise;
  - position 7's reason is shown;
  - no combined rating appears.
- [x] 9.3 Build `/round/[n]/idea/[pos]`: the statement and its disclosure, X/Y/Z, the draw with readings, critique and reply pairs with knots, and the rail with ranks, rulings, the lineage chain and children. Verify with Playwright:
  - a carried idea shows INHERITED;
  - the role-failure fixture shows "no valid answer";
  - the longest argument is not truncated.
- [x] 9.4 Build `/`: the schedule panel, the round columns and the box tree. Verify with Playwright:
  - the review-pending fixture puts the panel first, with PENDING in the nav;
  - round 1 reads "first round, no parents";
  - tree nodes link to the idea route.
- [x] 9.5 Build the track view for more than six rounds. Verify with Playwright on the 20-round fixture: the track view renders, review points are marked, and nothing but the tree scrolls sideways at 390 px.
- [x] 9.6 Build `/review`: the question, survivors, trend panels, arguments for and against, and the approve command with its copy button and the last note. Verify with Playwright that the clipboard holds `uv run seeker-schedule approve debates/2026-11-24-round-4-literal.yaml --note ""`.
- [x] 9.7 Do the phone layouts at 390 px and the remaining edge-case states: no citations, stopped at the cap, running, search not recorded, long text, and "not in records". Verify that the Playwright smoke suite loads every route of every fixture at 1440 and 390 px in both themes, and that an axe check passes 4.5:1 contrast.
- [x] 9.8 Write `viewer/README.md` (setup, `SEEKER_VIEW_DATA`, fixtures, tests) and link it from `docs/viewing.md`. Verify by following it from a fresh clone of `viewer/` with `npm ci`, `npm run dev` and `/` rendering.

## 10. Decision, notes and integration

- [x] 10.1 Write the vault Decision `Decisions/2026-11-27 Round viewer stack and export.md`. It covers the context, the decision (a Python exporter with a Next.js renderer), the alternatives (TypeScript derivation, an HTTP API, writing during the run), and links to the new concepts and the `round-viewer` change. Update `Notes/Round Viewer UI.md` and the `Seeker.md` hub. Verify that each note links back to `[[Seeker]]`.
- [x] 10.2 Run `make lint`, `make schema` (no diff), `make test`, and `npm test` plus `npx playwright test` in `viewer/`, and check that all pass. Then, with Gabe's go-ahead, export the workspace's real rounds and open the viewer against them. Verify that `/`, `/round/4` and `/review` match the canvas artboards at 1440 px.

## Workflow follow-up

- Open the PR into `develop`. After it merges, run `seeker-schedule workspace update` and `uv sync --project ~/Sites/seeker-schedule`.
- Archive the change with sync.
