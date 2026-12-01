# Proposal

## Why

Gabe reads each round as a 160-line Markdown report, which can't show the lineage across rounds. A review, every third round, means reading four or more of these files side by side. Claude Design has delivered a final design for a local round viewer: the "Seeker Round Viewer — build handoff (Next.js)" doc and its canvas. Its handoff puts the data model and every derived metric in TypeScript, which would create a second, unchecked copy of the ontology. This change builds the viewer with the derivations in Python instead: an exporter backed by LinkML classes writes one JSON contract, and the Next.js app only renders it.

## What Changes

- **New `seeker-view export` command.**
  - It reads the lineage's generation, debate, review and scheduled-run records through `SeekerConfig`. When a schedule workspace is configured, it reads the workspace's records.
  - It writes `lineage.json` plus one `rounds/<n>.json` per round into a new configured folder, `paths.views`, which is git-ignored.
  - Every value the design derives is computed here, in Pydantic models:
    - round cost;
    - rank per axis;
    - children over parent;
    - survivor turnover;
    - root ancestor;
    - held since;
    - order bias;
    - split pairs;
    - severity spread;
    - search health;
    - round status;
    - the schedule snapshot.
  - The command is read-only toward every record folder.
- **New LinkML classes for the export contract.** They cover the lineage export, the round export, idea entries, lineage links, children-over-parent yield, axis ranks, the schedule snapshot, and a `RoundStatus` enum. The judge-health report models (`JudgeHealth`, `AxisBias`, `SeverityCount`, `OutcomeCount`, `SearchHealth`) exist today only as Pydantic models in `seeker/debate/health.py`. They move into the schema, because they're now part of a published contract.
- **Generated JSON Schema.** `make schema` also emits `schema/generated/seeker.schema.json`. The viewer generates its TypeScript types from this file and validates each export against it on load.
- **New Next.js app in `viewer/`.**
  - It has four routes: `/`, `/round/[n]`, `/round/[n]/idea/[pos]` and `/review`.
  - It follows the Docket design: tokens, Arno Pro, Galix Mono and IBM Plex with fallbacks, light and dark themes, and phone layouts.
  - It reads only the export folder, named by `SEEKER_VIEW_DATA`.
  - It has no `derive.ts`. It never combines ratings and never writes anywhere.
- **The scheduled trigger refreshes the export.** After a trigger that writes round outputs, it runs the export, so the morning check-in shows last night's round. A failed export is logged in the trigger's note and doesn't fail the trigger.

## Capabilities

### New Capabilities
- `round-export`: the `seeker-view export` command and the JSON contract it writes. This covers which records it reads, every derived value, determinism, schema validity and read-only behaviour.
- `round-viewer`: the local web app that renders the export. This covers its routes, what each screen shows, its edge-case states, the hard display rules, theming and the data location.

### Modified Capabilities
- `scheduled-run`: after a trigger writes round outputs, it SHALL refresh the round export, and a failed export SHALL NOT change the trigger's outcome.

## Impact

- **Engine stage:** this reads the outputs of generation, mutation, debate and tournament, plus the scheduler's records. No agent role, prompt or deck changes.
- **Reproducibility and resumability:** unaffected. The export is derived, git-ignored output. It records the digest of every source record and the git commit it was made with, and the same records always give byte-identical round files. Nothing about a run's inputs changes, and a resumed round is exported the same as any other.
- **Ontology:**
  - new classes: `LineageExport`, `RoundExport`, `IdeaEntry`, `LineageLink`, `ChildYield`, `AxisRank` and `ScheduleSnapshot`;
  - new enum: `RoundStatus` (`complete`, `running`, `stopped_at_cap`);
  - moved into the schema: `JudgeHealth`, `AxisBias`, `SeverityCount`, `OutcomeCount` and `SearchHealth`;
  - no existing slot changes meaning.
- **Code:**
  - new: the `seeker/view/` package, the `seeker-view` entry point in `pyproject.toml`, `paths.views` in config, and a `gen-json-schema` step in the `Makefile`;
  - changed: `seeker/debate/health.py` now imports its models from the ontology, and the scheduled trigger gains an export hook.
- **New toolchain:** Node, in `viewer/` only, with its own `package.json` and lockfile and a pinned Node version. The app uses Next.js, React, TypeScript, `ajv` and `json-schema-to-typescript`. Tests use Vitest and Playwright. The Python environment is unchanged.
- **External:** the Adobe Fonts kit, with its id in `viewer/.env.local`, git-ignored. The app falls back to Google-hosted Source Serif 4 and IBM Plex fonts through `next/font`.
- **Vault:**
  - a new Decision on the viewer's stack and the exporter split;
  - Ontology notes for each new class and enum;
  - an update to `Notes/Round Viewer UI.md`.
