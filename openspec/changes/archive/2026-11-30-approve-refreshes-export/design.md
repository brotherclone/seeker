# Design

## Context

`seeker-schedule approve <run>` writes `reviews/<run-stem>.yaml`. The export's `LineageExport.schedule_snapshot` reports `review_pending` and `next_review_round` from those sign-offs. `ScheduleTrigger._export` already refreshes the export after `advanced` and `budget` and turns a failure into a note line, never a raised error.

## Decisions

1. **Export inside `approve`, after the sign-off is written.** The snapshot has to see the new sign-off, so the export runs after the write.
2. **A failed export doesn't fail the sign-off.** The sign-off is the record that matters, and the export can always be rebuilt from the records. `approve` exits zero, reports the error on stderr, and prints the retry command. This matches how a trigger treats a failed export.
3. **Only `approve`.** `discard` changes run records but not the review state or any round the viewer renders, and it runs rarely. Leave it to the next trigger or a manual export.

## Alternatives considered

- **The viewer reads `reviews/` directly.** Rejected. The viewer computes nothing and reads only the export (round-viewer design). Reading records directly would split the source of truth.
- **A file watcher that re-exports when `reviews/` changes.** Rejected. It's a resident process for a change that happens every few days.
