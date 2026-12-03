# Spec Delta

## MODIFIED Requirements

### Requirement: Work ontology is published in the LinkML schema
The schema SHALL define the class `Work`, the enums `WorkKind` and `CaptureSource`, and the type `WorkId`, each with descriptions, with a matching Python model, enums and type that pass the conformance test. A `Work` has:
- `id` (a `WorkId`), `title`, `creators`, `year`, `url`, `kind`, `summary`;
- `fields` (`CreativeField` values);
- `cards` (references to `Card` by `CardId`);
- `captured_by` (a `CaptureSource`) and `captured_on` (a date).

`WorkKind` permissible values SHALL declare `aliases` for the names a captured work is commonly given, such as `RPG`, `tabletop` and `board game` for `game`. The Python enum SHALL carry the same aliases, and the conformance test SHALL compare them.

#### Scenario: Ontology lints and conforms
- **WHEN** the schema is linted and the conformance test runs
- **THEN** both pass for `Work`, `WorkKind`, `CaptureSource` and `WorkId`

#### Scenario: Aliases conform
- **WHEN** a `WorkKind` permissible value declares an alias in the schema that its Python member lacks
- **THEN** the conformance test fails, naming the value and the alias

### Requirement: Work notes are validated against the decks
Loading the works folder SHALL report every problem at once, each naming the note and the field:
- frontmatter that does not validate as a `Work`;
- a `cards` entry that is not a card in the current deck set;
- two notes that reduce to the same `WorkId`.

A folder with no problems SHALL produce a `WorkCatalog`.

#### Scenario: Unknown card
- **WHEN** a work note lists `[[granular-synth]]`
- **THEN** validation reports the note, `cards`, and `granular-synth` as an unknown card

#### Scenario: Problems in two notes
- **WHEN** one note has `year: soon` and another lists an unknown card
- **THEN** one validation run reports both problems

#### Scenario: Unmatched kind
- **WHEN** a work note has `kind: zine-ish`, which is neither a `WorkKind` value nor an alias
- **THEN** validation reports the note, `kind` and `zine-ish`

### Requirement: Web Clipper capture template
The repository SHALL include an Obsidian Web Clipper template that creates a `Work` note in the works folder. Its properties are limited to `type` and `Work` slots. It sets `type: work` and `captured_by: gabe`. It fills `kind` with an interpreter prompt that lists exactly the `WorkKind` values and tells the interpreter to answer `other` when none fits, and it lowercases and trims the answer, so a freshly clipped note passes work validation.

#### Scenario: Template matches the ontology
- **WHEN** the template's property names are compared with the `Work` slots
- **THEN** every property is `type` or a `Work` slot, and the note path is the configured works folder

#### Scenario: Kind prompt lists the kinds
- **WHEN** the template's `kind` property is read
- **THEN** it is an interpreter prompt that names every `WorkKind` value exactly once, names no other kind, and is filtered to lowercase

## ADDED Requirements

### Requirement: Enum-valued work frontmatter is read leniently
When loading a work note, the values of `kind`, `fields` and `captured_by` SHALL match their enum's permissible values ignoring letter case and surrounding whitespace. A `kind` SHALL also match a `WorkKind` alias the same way. The loaded `Work` SHALL hold the canonical value. The note itself SHALL NOT be rewritten.

#### Scenario: Capitalised kind
- **WHEN** a work note has `kind: "Installation"`
- **THEN** it loads as a `Work` with `kind` `installation`, and the note file is unchanged

#### Scenario: Alias kind
- **WHEN** a work note has `kind: "RPG"`
- **THEN** it loads as a `Work` with `kind` `game`

#### Scenario: Capitalised field
- **WHEN** a work note lists `fields: ["Music"]`
- **THEN** it loads with the `CreativeField` `music`

#### Scenario: Same digest either way
- **WHEN** two otherwise identical works folders differ only in one note writing `Installation` and the other `installation`
- **THEN** both produce the same catalog digest
