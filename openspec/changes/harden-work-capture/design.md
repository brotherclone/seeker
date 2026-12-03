# Design

## Context

See proposal.md (Why). The facts that shape the approach:

- **The clipper template** (`capture/seeker-work.clipper.json`) sets `kind` to the fixed text `other`. Web Clipper properties are text, multitext, number, checkbox, date or datetime. None of them is a pick-list, and Obsidian's own property types have no enum either.
- **Loading** happens in `WorkNotes._load_one`:
  - it drops non-`Work` keys and empty values (`_normalized`);
  - then it validates with `Work.model_validate`;
  - so Pydantic's strict enum matching rejects `Installation`.
- **`DescribedStrEnum` members** are declared as `NAME = "value", "description"`. `tests/test_conformance.py` compares each enum's values and descriptions with the schema.
- **`Scheduler._locked_trigger`** runs the output guard, reads the lineage state, applies the review gate and cadence, builds the model, then calls `RoundRunner.advance`. The works catalog is first loaded inside the debate (`DebateJob.works()`), after mutation has already spent.
- **`WorksInvalid`'s message** is `"<n> problem(s) in <folder>"`, and that is all the run record and the status output show.

## Goals / Non-Goals

**Goals:**
- Hand-clipped notes validate without hand-fixing the enum spelling.
- No trigger spends money and then fails on the works folder.
- A works failure tells Gabe which notes to fix, wherever he reads it.

**Non-Goals:**
- Rewriting notes to their canonical spelling. Seeker never owns a whole note, and a lenient read makes a rewrite unnecessary. A `--fix` command could come later.
- Fuzzy matching (`instalation`, `boardgame`). A typo that matches no value or alias is still a problem.
- Skipping bad notes and running on the rest. Silently losing prior art weakens the prosecutor, and the preflight makes failing cheap.
- Prompt, role or deck changes.

## Decisions

### 1. Schema first: aliases on `WorkKind` permissible values

LinkML permissible values support `aliases`. The schema gains these:

```yaml
  WorkKind:
    permissible_values:
      piece:
        description: A finished artwork, composition or comic not better described by another kind.
        aliases: [artwork, artwork piece, composition, comic]
      recording:
        aliases: [album, record, track, video]
      instrument:
        aliases: [synth, synthesizer]
      software:
        aliases: [app, plugin, tool, library, code]
      game:
        aliases: [rpg, ttrpg, tabletop, board game, card game, video game]
      publication:
        aliases: [book, zine, magazine]
      performance:
        aliases: [concert, happening, show]
      installation:
        aliases: [exhibition, sculpture]
      paper:
        aliases: [thesis, report, article]
      product:
        aliases: [kit, device]
```

Aliases are written lowercase, and matching ignores case. No alias may equal another value or another value's alias. A test checks this, since a shared alias would make the meaning of a note's kind depend on declaration order.

Only `WorkKind` gets aliases. `CreativeField` and `CaptureSource` are case-folded only. Their values are short and few, and they're rarely typed freehand: `fields` comes empty from the clipper, and `captured_by` is fixed.

**Alternatives considered:**
- Aliases only in Python. Rejected: the schema is the source of truth, and the OWL and SHACL generated from it should carry them.
- A free-text `kind`. Rejected, because it would lose the coarse grouping the matcher and the viewer use.

### 2. Python mirror: `DescribedStrEnum` carries aliases, and the loader uses a lookup method

- **Aliases on members.** `DescribedStrEnum.__new__` takes an optional third element: `GAME = "game", "A board, card…", ("rpg", "ttrpg", …)`. Members without aliases keep the two-element form.
- **Lookup method.** A classmethod `from_text(text) -> Self | None` matches a stripped, case-folded string against values and then aliases.
- **Conformance.** The conformance test extends `test_enums_match_schema` to compare `{value: aliases}` alongside the descriptions.

The lookup is a named method, not `_missing_`, so lenient matching happens only when reading notes. Strict validation stays strict everywhere else: model answers, YAML records and the exporter. A model answering `"Incoherent"` for a `MachineFault` should still be a schema error.

`WorkNotes._normalized` gains one step. For `kind`, `captured_by` and each `fields` item, when the value is a string and `from_text` finds a member, the canonical value replaces it. Otherwise the raw value passes through, so Pydantic reports it in the usual `WorkProblem`. The note file is never written.

### 3. The clipper asks the interpreter for the kind

The `kind` property becomes a prompt variable:

```
{{"Which one of these best describes the work: piece, recording, instrument, software, game, publication, performance, installation, paper, product, other? Answer with that single word only, or other if unsure."|lower|trim}}
```

- `test_clipper_template.py` parses the prompt and asserts that it names every `WorkKind` value exactly once, and no other kind. It replaces the old `kind == "other"` assertion.
- If Gabe has the interpreter turned off, the prompt variable comes out empty. `_normalized` drops empty values, and the note then fails on a missing `kind`.
- `docs/works.md` will say to keep the interpreter on, or to fill `kind` by hand. Task 5.2 checks how the clipper actually renders a disabled interpreter.

**Alternative considered:** keeping `kind: other` fixed and relying on the lenient read. Rejected because it doesn't remove the hand edit, and `other` loses information the interpreter can supply cheaply.

### 4. Preflight in the trigger, after the gates and before the model

`Scheduler._locked_trigger` calls a new `_check_works()` after the review gate and cadence (or straight away when a round is in progress) and before building the model. It loads `WorkNotes(folder=config.vault().works, deck_set=…)`, using the same deck set the round will use, and raises `WorksInvalid` when the report has problems. The existing `except` then records `failed` with cost $0 and the message.

- Placing it after the gates keeps `too_soon` and `awaiting_review` triggers independent of the vault.
- Placing it before the model keeps a missing API key and a bad works folder separate failures.
- The debate's own load stays as it is. It's cheap and guards the `seeker-debate` command, which has no trigger.

**Alternative considered:** loading the works inside `RoundRunner.advance` before mutation. That's equivalent for the trigger, but `advance` is also the seam tests use to run rounds without a vault. Keeping the check in the trigger matches the output guard, which lives there too.

### 5. `WorksInvalid` names every problem

`WorksInvalid.__init__` builds its message from the report:

```
2 problem(s) in <folder>: The Floating Cinema.md kind 'zine-ish': <message>; All’s Fair.md kind 'larp-ish': <message>
```

It reuses `WorkProblem`'s existing note, slot, value and message fields, which the `seeker-works validate` output already formats. Status and the run note already print `failure_message`, so no change is needed there.

## Risks / Trade-offs

- **The interpreter may answer outside the list.** It might give `video game` or a sentence. → The aliases absorb the common answers, anything else becomes a named problem, and the preflight catches it before spending.
- **An alias may hide a real distinction.** `comic` as `piece` is lossy. → The kinds are deliberately coarse (see the `WorkKind` description), and cards carry the subject.
- **Case-folding changes which notes load.** Notes that failed before now load, so the first catalog after this change has a new digest. → That's expected: the digest tracks the works the prosecutor sees. Runs record the digest they used, so earlier runs remain reproducible from their records.
- **The preflight reads the vault on every trigger that works.** → One scan of about 100 small notes, measured in milliseconds.

## Migration Plan

1. Merge the change, run `seeker-schedule workspace update`, and re-import the clipper template in the Web Clipper settings (**Settings → Templates → Import**).
2. No data migration is needed. Existing notes load unchanged, or now load where they used to fail.
3. Rollback: revert the merge. Notes stay as written, since nothing rewrote them.

## Obsidian notes

- Update `Ontology/WorkKind.md`, adding the aliases per value.
- Add `Decisions/2026-12-03 Lenient work enums and a works preflight.md`, linking [[Seeker]], [[Work]], [[WorkKind]], [[ScheduledRun]] and `harden-work-capture`.
