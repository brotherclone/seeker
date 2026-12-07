# Proposal

## Why

Round 7 of the scheduled run (2026-12-02, 2am) spent $2.79 on mutation and then failed when the debate loaded the works catalog. Two notes Gabe had clipped the day before had `kind: "Installation"` and `kind: "RPG"`. The Web Clipper can't offer a dropdown, so `kind` is free text that Gabe edits by hand. A capital letter was enough to stop a paid round, and the failure message didn't name the notes.

## What Changes

- **The clipper picks the kind.** The Web Clipper template fills `kind` with an interpreter prompt. The prompt lists exactly the `WorkKind` values, and its answer is lowercased and trimmed, so a clipped note usually arrives with a valid kind and no hand edit. Gabe can still overwrite it.
- **Loading a work note is lenient about enum spelling.** Enum-valued frontmatter (`kind`, `fields`, `captured_by`) matches case-insensitively and ignores surrounding whitespace. `kind` also accepts aliases declared in the schema, so `RPG`, `tabletop` and `board game` all mean `game`. The loader reads the canonical value and doesn't rewrite the note. A value that matches no permissible value or alias is still a problem.
- **A round checks the works folder before spending.** A scheduled trigger that is about to start or resume a round loads the works folder first. Any problem records `failed` before any model call, and the record names every problem by note, slot and value.
- **A works failure names its problems.** `WorksInvalid`'s message lists each problem, not just the count. The run record, `seeker-schedule status` and the vault run note then show which notes to fix.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `prior-art-works`: work-note validation accepts case variants and declared `WorkKind` aliases, and the Web Clipper template fills `kind` through the interpreter, constrained to `WorkKind`.
- `scheduled-run`: a trigger validates the works folder before any API call and records `failed` with the problems named.

## Impact

- **Engine stage:** prior-art works loading, used by the prosecutor's catalog check, and the scheduled-run trigger. No agent role, prompt or deck changes.
- **Ontology:** `WorkKind` permissible values gain LinkML `aliases`. In Python, `WorkKind` members carry the same aliases, and a conformance test keeps them in step. No classes or slots change.
- **Code:** `capture/seeker-work.clipper.json`, `seeker/ontology/base.py` (`DescribedStrEnum` lookup), `seeker/ontology/work.py`, `seeker/works/catalog.py` (normalization and the `WorksInvalid` message), and `seeker/schedule/trigger.py` (the preflight).
- **Tests:**
  - `tests/test_clipper_template.py`;
  - `tests/test_works_catalog.py`;
  - `tests/test_conformance.py`;
  - the schedule trigger tests.
- **Docs and vault:** `docs/works.md` (capturing a work), the `WorkKind` ontology note, and a decision note.
- **Reproducibility and resumability:**
  - The catalog digest is computed from validated `Work` models. A note written `Installation` now yields the same work, and the same digest, as one written `installation`.
  - Notes that failed before now load, so a catalog that used to raise now has a digest.
  - A preflight failure spends nothing, writes no round output, and leaves an in-progress round to resume on the next trigger after the notes are fixed.
