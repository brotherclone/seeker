# Tasks

## 1. Approve refreshes the export

- [x] 1.1 In `seeker/schedule/cli.py`, run `LineageExporter(config).export()` in `_approve` after the sign-off is written. On success, print the rounds and folder. On failure, print the error and `uv run seeker-view export` to stderr and still return 0 (design decisions 1–2).
- [x] 1.2 In `tests/test_schedule_cli.py`, cover the spec's three scenarios: the export refreshed with `review_pending` false; a failed export leaving the sign-off and exit 0; a refused approval writing no export.

## 2. Docs and vault

- [x] 2.1 In `docs/scheduling.md` and `docs/viewing.md`, say that `approve` refreshes the export.
- [x] 2.2 Add the vault Decision note `Decisions/2026-11-30 Approve refreshes the viewer export.md`, linked to `[[Seeker]]` and `[[ReviewSignOff]]`.
