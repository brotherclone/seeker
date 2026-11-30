# Viewing rounds

`seeker-view export` turns the lineage's records into JSON for the round viewer. The exporter works out every figure the viewer shows: ranks, children over parent, turnover, judge health and the schedule state. The viewer only renders them.

```
uv run seeker-view export     # write lineage.json and rounds/<n>.json to paths.views
```

It prints the rounds it wrote and where:

```
exported rounds 1, 2, 3, 4 to /Users/you/Sites/seeker-schedule/views
```

You rarely need to run it by hand. A trigger that writes round outputs refreshes the export, and so does `seeker-schedule approve`.

## What it reads

The export follows the lineage that ends at the head `seeker-schedule status` reports. It walks back through each generation's parent run to round 1, then adds any round in progress. Other readings' generations and scratch records are never read.

When a schedule workspace is configured (`SEEKER_SCHEDULE_WORKSPACE` in `.env`, or `schedule.workspace` in `seeker.yaml`), the export reads the workspace's records and writes to the workspace's views folder, whichever checkout you run it in. This is the same redirect `seeker-schedule` uses (see `docs/scheduling.md`).

The export never changes a record. It writes only inside the views folder and a temporary folder beside it.

## What it writes

`paths.views` in `seeker.yaml` sets the folder. It defaults to `views`, which is git-ignored:

```
views/
  lineage.json      # LineageExport: rounds, schedule snapshot, review state, git commit, exported_at
  rounds/1.json     # RoundExport, one per round
  rounds/2.json
  ...
```

Both shapes are LinkML classes in `schema/seeker.yaml`. `make schema` generates `schema/generated/seeker.schema.json`, and the viewer validates every file against it.

- **Whole-folder replacement.** Each export writes a fresh folder and swaps it in, so files for rounds that no longer exist are removed.
- **Deterministic round files.** The same records always give byte-identical round files. Only `lineage.json`'s `exported_at` changes from run to run.
- **Provenance.** Each round file records the path and SHA-256 digest of every record it came from.

## When it fails

If a record on the lineage can't be read or fails validation, the export prints the file and the error count, exits 1, and leaves the previous export in place:

```
export failed: /…/debates/2026-11-23-round-3-literal.yaml: not a readable record (1 validation errors as a DebateRun)
```

## The viewer

`viewer/` is the Next.js app that renders the export. Point `SEEKER_VIEW_DATA` in `viewer/.env.local` at the views folder, then run `npm run dev`. [`viewer/README.md`](../viewer/README.md) covers setup, the fonts, the fixtures (`make view-fixtures`) and the tests.
