# Tasks

## 1. Schema

- [x] 1.1 Add `aliases` to the `WorkKind` permissible values in `schema/seeker.yaml` (design decision 1), regenerate `schema/generated/*` and the viewer types (`npm run types`), and verify `linkml-lint` passes.

## 2. Python enums

- [x] 2.1 Let `DescribedStrEnum` members take an optional aliases tuple, add `from_text()`, and give `WorkKind` its aliases (design decision 2). Verify with unit tests: `from_text(" Installation ")` is `INSTALLATION`, `from_text("RPG")` is `GAME`, `from_text("zine-ish")` is None, and `WorkKind("Installation")` still raises.
- [x] 2.2 Extend `tests/test_conformance.py` to compare each enum's aliases with the schema. Add a check that no alias is shared between values or equals a value, and a negative test showing that a dropped alias fails conformance. Verify the conformance suite passes.

## 3. Lenient work loading

- [x] 3.1 In `WorkNotes._normalized`, map `kind`, `captured_by` and each `fields` item through `from_text`, leaving unmatched values raw. Verify with `tests/test_works_catalog.py` cases:
  - `Installation` loads as `installation`, and the note bytes are unchanged;
  - `RPG` loads as `game`;
  - `["Music"]` loads as `music`;
  - `zine-ish` is reported with note, slot and value;
  - two folders differing only in case give the same catalog digest.
- [x] 3.2 Build `WorksInvalid`'s message from every problem (note, slot, value, message), and verify with a test that a two-problem report names both notes.
- [x] 3.3 Update `docs/works.md` (validating works) to say enum values are read ignoring case, and list where the `WorkKind` aliases are defined.

## 4. Preflight in the scheduled trigger

- [x] 4.1 Add the works check to `Scheduler._locked_trigger` after the review gate and cadence, and before building the model (design decision 4). Verify with schedule trigger tests:
  - a due trigger with a bad note records `failed` at $0.00, makes no model call, and writes no outputs;
  - an in-progress round stays in progress and resumes once the note is fixed;
  - an `awaiting_review` trigger is unaffected by a bad note.
- [x] 4.2 Verify with a test that `seeker-schedule status` and the vault run note show each bad note's name, slot and value after a works failure.
- [x] 4.3 Update the scheduled-run section of the docs to describe the works preflight, and how to fix and re-trigger.

## 5. Clipper template

- [x] 5.1 Change the `kind` property in `capture/seeker-work.clipper.json` to the interpreter prompt, filtered by `lower` and `trim` (design decision 3). Update `tests/test_clipper_template.py` to assert the prompt names every `WorkKind` value exactly once, names no other kind, and applies `lower`. Verify the test passes.
- [ ] 5.2 Re-import the template in the Web Clipper and clip one page with the interpreter on and one with it off. Record what `kind` becomes in each case, then confirm both notes pass `uv run seeker-works validate` or that the problem is named.
- [x] 5.3 Update `docs/works.md` (capturing a work): the interpreter picks `kind`, keep the interpreter on or set `kind` by hand, and how to re-import the template.

## 6. Vault

- [x] 6.1 Update `Ontology/WorkKind.md` with each value's aliases, and add `Decisions/2026-12-03 Lenient work enums and a works preflight.md`, linking [[Seeker]], [[Work]], [[WorkKind]], [[ScheduledRun]] and `harden-work-capture`. Verify both notes link back to `Seeker.md`.

## 7. Integration

- [x] 7.1 Run the full test suite, `ruff` and `uv run seeker-works validate` against the real vault, and verify all pass and the catalog loads.
