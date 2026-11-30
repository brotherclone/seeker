# Proposal

## Why

The round viewer reads only the export in the views folder. The export is refreshed only when a scheduled trigger writes round outputs. On 2026-11-30 Gabe signed off round 6 at 11:31, but the export was from 11:22, so the viewer still showed the review as pending. Restarting the viewer doesn't help. The only fix was to run `seeker-view export` by hand, and nothing pointed to that.

## What Changes

- **`approve` refreshes the export.** After `seeker-schedule approve` writes the `ReviewSignOff`, it runs the round export into the configured views folder, the same export a trigger runs after a round. The viewer then shows the round as signed off on the next page load.
- **The sign-off doesn't depend on the export.** If the export fails, the sign-off stays written and `approve` still exits zero. It prints the export error to stderr, along with the `uv run seeker-view export` command to retry.

Engine stage touched: the scheduled run's review gate (`seeker-schedule approve`). Rounds, debates, prompts and the export's contents don't change.

Ontology: none. `LineageExport` already carries the review state.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `scheduled-run`: signing off the lineage head refreshes the round export.

## Impact

- Code: `seeker/schedule/cli.py` (`_approve`).
- Tests: `tests/test_schedule_cli.py`.
- Docs: `docs/scheduling.md`, `docs/viewing.md`. In the vault, a Decision note.
- Depends on the `round-viewer` change (PR #34), which adds the exporter. This branch is cut from `feature/round-viewer`.
